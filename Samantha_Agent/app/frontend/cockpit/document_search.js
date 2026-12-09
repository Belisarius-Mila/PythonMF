(() => {
  "use strict";

  function createDocumentSearchFrontend(dependencies) {
    const {documentSearchInput, documentSearchBtn, documentSearchStatus,
      documentSearchResults, documentSearchPagination, documentSearchPreviousBtn,
      documentSearchNextBtn, documentSearchRange, documentSearchTrashLink} = dependencies.elements;
    const {fetch, readingStatusOptions, openDocumentForReading,
      openPurchaseForReading, printDocument, archiveDocument, trashDocument,
      setDocumentReadingStatus} = dependencies;

    const PAGE_SIZE = 8;
    let requestVersion = 0;
    let pendingPage = null;
    let activeQuery = "";
    let pageOffset = 0;
    let nextOffset = null;

    function updatePageButtons(busy = false) {
      documentSearchPreviousBtn.disabled = busy || pageOffset === 0;
      documentSearchNextBtn.disabled = busy || nextOffset === null;
    }

    function resetSearch() {
      requestVersion++;
      pendingPage = null;
      activeQuery = "";
      pageOffset = 0;
      nextOffset = null;
      documentSearchResults.innerHTML = "";
      documentSearchStatus.textContent = "";
      documentSearchTrashLink.hidden = true;
      documentSearchRange.textContent = "";
      documentSearchPagination.classList.toggle("hidden", true);
      documentSearchBtn.disabled = false;
      updatePageButtons();
    }

    async function loadSearchPage(query, offset, force = false) {
      if (!force && pendingPage?.query === query && pendingPage.offset === offset) return;
      const version = ++requestVersion;
      pendingPage = {query, offset};
      documentSearchBtn.disabled = true;
      updatePageButtons(true);
      documentSearchStatus.textContent = "Hledám v indexu dokumentů...";
      try {
        const res = await fetch(`/api/documents/search?q=${encodeURIComponent(query)}&limit=${PAGE_SIZE}&offset=${offset}`);
        const data = await res.json();
        if (version !== requestVersion) return;
        if (res.ok === false || data.ok === false || !Array.isArray(data.results)) {
          throw new Error(data.message || "Výsledky nejsou dostupné.");
        }
        const total = Number(data.total_count ?? data.results.length);
        const receivedOffset = Number(data.offset ?? offset);
        const following = data.has_more === true ? Number(data.next_offset) : null;
        if (!Number.isSafeInteger(total) || total < 0 || receivedOffset !== offset
            || data.results.length > PAGE_SIZE || (data.results.length > 0 && total < offset + data.results.length)
            || (following !== null && (!Number.isSafeInteger(following) || following <= offset))) {
          throw new Error("Neplatná odpověď stránkování.");
        }
        activeQuery = query;
        pageOffset = offset;
        nextOffset = following;
        renderDocumentSearchResults(data.results);
        documentSearchStatus.textContent = !data.results.length && offset > 0
          ? "Tato stránka už nemá výsledky. Vrať se na předchozí stránku."
          : data.message || "";
        documentSearchRange.textContent = data.results.length
          ? `${offset + 1}–${offset + data.results.length} z ${total}`
          : `0 z ${total}`;
        documentSearchPagination.classList.toggle("hidden", total === 0 && offset === 0);
        return data.results.length;
      } catch (err) {
        if (version === requestVersion) documentSearchStatus.textContent = `Chyba hledání: ${err}`;
      } finally {
        if (version === requestVersion) {
          pendingPage = null;
          documentSearchBtn.disabled = false;
          updatePageButtons();
        }
      }
    }

    async function searchDocuments() {
      const query = documentSearchInput.value.trim();
      if (pendingPage?.query === query && pendingPage.offset === 0) return;
      resetSearch();
      if (query.length < 2) {
        documentSearchStatus.textContent = "Zadej aspoň dvě písmena nebo číslice.";
        return;
      }
      await loadSearchPage(query, 0);
    }

    async function refreshAfterTrash() {
      documentSearchTrashLink.hidden = false;
      if (pendingPage || activeQuery) {
        const {query, offset} = pendingPage || {query: activeQuery, offset: pageOffset};
        const count = await loadSearchPage(query, offset, true);
        if (count === undefined || query !== activeQuery || pendingPage) return;
        if (count === 0 && offset > 0) {
          if (await loadSearchPage(query, Math.max(0, offset - PAGE_SIZE)) === undefined) return;
        }
      }
      documentSearchStatus.textContent = "Dokument je v koši. Můžeš ho obnovit.";
    }

    async function trashResult(reference, button) {
      try {
        if (await trashDocument(reference, button)) {
          button.disabled = true;
          await refreshAfterTrash();
        }
      } catch (error) {
        documentSearchStatus.textContent = error.message;
      }
    }

    documentSearchInput.addEventListener("input", resetSearch);
    documentSearchPreviousBtn.addEventListener("click", () => {
      if (!documentSearchPreviousBtn.disabled) return loadSearchPage(activeQuery, Math.max(0, pageOffset - PAGE_SIZE));
    });
    documentSearchNextBtn.addEventListener("click", () => {
      if (!documentSearchNextBtn.disabled && nextOffset !== null) return loadSearchPage(activeQuery, nextOffset);
    });

    function renderDocumentSearchResults(results) {
      documentSearchResults.innerHTML = "";
      if (!results || results.length === 0) {
        return;
      }
      results.forEach((item) => {
        const documentRef = item.document_ref || item.document_id;
        const sourceType = item.source_type || "document";
        const isPurchase = sourceType === "purchase";
        const card = document.createElement("div");
        card.className = "search-result";
        const head = document.createElement("div");
        head.className = "search-result-head";
        const summary = document.createElement("div");
        const title = document.createElement("div");
        title.className = "search-title";
        title.textContent = item.title || item.original_filename || item.document_id || "Dokument bez názvu";
        const meta = document.createElement("div");
        meta.className = "search-meta";
        const sourceLabel = item.source_label || (isPurchase ? "Nákup / záruka" : "Dokument");
        meta.textContent = `${sourceLabel} | ${item.domain || "other"} / ${item.document_type || "document"} | ${item.counterparty || "protistrana nezjištěna"} | ${item.related_asset || "věc nezjištěna"}`;
        const toggle = document.createElement("button");
        toggle.className = "secondary";
        toggle.type = "button";
        toggle.textContent = "Rozbalit";
        const headOpenBtn = document.createElement("button");
        headOpenBtn.className = "primary";
        headOpenBtn.type = "button";
        headOpenBtn.textContent = isPurchase ? "Otevřít PDF" : "Otevřít / číst";
        const headActions = document.createElement("div");
        headActions.className = "search-result-head-actions";
        headActions.appendChild(headOpenBtn);
        headActions.appendChild(toggle);
        const detail = document.createElement("div");
        detail.className = "search-detail hidden";
        const id = document.createElement("div");
        id.className = "search-meta";
        id.textContent = `ID: ${item.document_id || ""}`;
        const path = document.createElement("div");
        path.className = "search-meta";
        path.textContent = `Cesta: ${item.stored_path || ""}`;
        const lifecycle = document.createElement("div");
        lifecycle.className = "search-meta";
        lifecycle.textContent = `Stav: ${item.lifecycle_status || "active"}`;
        const readingStatus = document.createElement("div");
        readingStatus.className = "search-meta";
        readingStatus.textContent = isPurchase ? "Stav: nákupní evidence" : `Stav čtení: ${item.reading_status_label || "k revizi"}`;
        const statusRow = document.createElement("div");
        statusRow.className = "status-select-row";
        const statusLabel = document.createElement("label");
        statusLabel.textContent = "Stav čtení";
        const statusSelect = document.createElement("select");
        readingStatusOptions.forEach(([value, label]) => {
          const option = document.createElement("option");
          option.value = value;
          option.textContent = label;
          option.selected = value === (item.reading_status || "needs_review");
          statusSelect.appendChild(option);
        });
        if (!isPurchase) {
          statusSelect.addEventListener("change", () => setDocumentReadingStatus(documentRef, statusSelect.value));
          statusRow.appendChild(statusLabel);
          statusRow.appendChild(statusSelect);
        }
        const snippet = document.createElement("div");
        snippet.className = "search-snippet";
        snippet.textContent = item.snippet || "";
        const actions = document.createElement("div");
        actions.className = "actions";
        const openBtn = document.createElement("button");
        openBtn.className = "primary";
        openBtn.type = "button";
        openBtn.textContent = isPurchase ? "Otevřít nákupní PDF" : "Otevřít / číst PDF";
        const printBtn = document.createElement("button");
        printBtn.className = "secondary";
        printBtn.type = "button";
        printBtn.textContent = "Tisknout";
        const archiveBtn = document.createElement("button");
        archiveBtn.className = "secondary";
        archiveBtn.type = "button";
        archiveBtn.textContent = "Archivovat";
        const trashBtn = document.createElement("button");
        trashBtn.className = "danger-soft";
        trashBtn.type = "button";
        trashBtn.textContent = "Přesunout do koše";
        if (!isPurchase) {
          headOpenBtn.addEventListener("click", () => openDocumentForReading(documentRef, headOpenBtn));
          openBtn.addEventListener("click", () => openDocumentForReading(documentRef, openBtn));
          printBtn.addEventListener("click", () => printDocument(documentRef));
          archiveBtn.addEventListener("click", () => archiveDocument(documentRef));
          if (item.document_ref) {
            trashBtn.addEventListener("click", () => trashResult(item.document_ref, trashBtn));
            headActions.appendChild(trashBtn);
          }
          actions.appendChild(openBtn);
          actions.appendChild(printBtn);
          actions.appendChild(archiveBtn);
        } else {
          headOpenBtn.addEventListener("click", () => openPurchaseForReading(documentRef, headOpenBtn));
          openBtn.addEventListener("click", () => openPurchaseForReading(documentRef, openBtn));
          actions.appendChild(openBtn);
        }
        summary.appendChild(title);
        summary.appendChild(meta);
        head.appendChild(summary);
        head.appendChild(headActions);
        detail.appendChild(id);
        detail.appendChild(path);
        detail.appendChild(lifecycle);
        detail.appendChild(readingStatus);
        if (!isPurchase) {
          detail.appendChild(statusRow);
        }
        detail.appendChild(snippet);
        detail.appendChild(actions);
        toggle.addEventListener("click", () => {
          const isHidden = detail.classList.toggle("hidden");
          toggle.textContent = isHidden ? "Rozbalit" : "Sbalit";
        });
        card.appendChild(head);
        card.appendChild(detail);
        documentSearchResults.appendChild(card);
      });
    }

    return Object.freeze({searchDocuments, refreshAfterTrash});
  }

  window.SamanthaDocumentSearch = Object.freeze({create: createDocumentSearchFrontend});
})();
