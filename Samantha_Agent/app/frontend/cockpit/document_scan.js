(() => {
  "use strict";
  function createDocumentScanner(doc, fetcher, openProcessor) {
    const el = id => doc.getElementById(id);
    const status = el("scanStatus"), save = el("scanSave"), pagesEl = el("scanPages");
    const state = {pages: [], pdf: null, pdfUrl: "", id: "", busy: false, reviewing: false, committed: false};
    let replaceTarget = null;
    let committedId = "";
    const hasDraft = () => !state.committed && Boolean(state.pdf || state.pages.length);
    const pageCount = count => `${count} ${count === 1 ? "strana" : count >= 2 && count <= 4 ? "strany" : "stran"}`;
    function preview(url, title, image = false) {
      el("scanPreviewTitle").textContent = title || "Náhled PDF";
      el("scanPreviewFrame").hidden = image;
      el("scanPreviewImage").hidden = !image;
      const viewer = el(image ? "scanPreviewImage" : "scanPreviewFrame");
      if (image) viewer.alt = title;
      viewer.src = url;
      el("scanPreviewDialog").showModal();
    }
    el("scanPreviewBack").onclick = () => el("scanPreviewDialog").close();
    el("scanPreviewDialog").onclose = () => {
      el("scanPreviewFrame").removeAttribute("src");
      el("scanPreviewImage").removeAttribute("src");
    };
    el("scanPdfFullPreview").onclick = event => {
      event.preventDefault();
      preview(state.pdfUrl, el("scanTitle").value);
    };
    function identifier() {
      const bytes = new Uint8Array(16);
      crypto.getRandomValues(bytes);
      return Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
    }
    function render() {
      pagesEl.replaceChildren();
      state.pages.forEach((page, index) => {
        const li = doc.createElement("li"), img = doc.createElement("img");
        const title = `Strana ${index + 1}`;
        const zoom = doc.createElement("button");
        zoom.type = "button";
        zoom.className = "scan-page-preview";
        zoom.setAttribute("aria-label", `Zvětšit náhled strany ${index + 1}`);
        img.src = page.url;
        img.alt = "";
        zoom.append(img);
        zoom.onclick = () => preview(page.url, title, true);
        const label = doc.createElement("strong");
        label.textContent = title;
        const actions = doc.createElement("div");
        actions.className = "scan-page-actions";
        const replace = doc.createElement("button");
        replace.type = "button";
        replace.textContent = "Přefotit";
        replace.setAttribute("aria-label", `Přefotit stranu ${index + 1}`);
        replace.disabled = state.busy;
        replace.onclick = () => {
          replaceTarget = page;
          el("scanReplaceInput").click();
        };
        actions.append(replace);
        [["Posunout vpřed", -1], ["Posunout vzad", 1], ["Odebrat", 0]].forEach(([text, step]) => {
          const button = doc.createElement("button"); button.type = "button"; button.textContent = text;
          button.disabled = state.busy || (step !== 0 && (index + step < 0 || index + step >= state.pages.length));
          button.onclick = () => {
            if (step === 0) URL.revokeObjectURL(state.pages.splice(index, 1)[0].url);
            else [state.pages[index], state.pages[index + step]] = [state.pages[index + step], state.pages[index]];
            if (!state.pages.length) state.reviewing = false;
            showPageCount();
            render();
          };
          actions.append(button);
        });
        li.append(zoom, label, actions);
        pagesEl.append(li);
      });
      el("scanCamera").textContent = state.pages.length ? "Přidat další stranu" : "Vyfotit první stranu";
      el("scanCaptureActions").hidden = state.committed || Boolean(state.pdf);
      el("scanReviewBtn").hidden = !state.pages.length || state.reviewing;
      el("scanReview").hidden = !state.reviewing || state.committed;
      el("scanReset").hidden = !hasDraft() && !state.committed;
      el("scanReset").textContent = state.committed ? "Nový sken" : "Začít znovu";
      el("scanFileInVault").hidden = !state.committed;
      ["scanCamera", "scanFiles", "scanPdf", "scanReset", "scanTitle", "scanReviewBtn", "scanFileInVault"].forEach(id => {
        el(id).disabled = state.busy;
      });
      save.textContent = state.pdf ? "Uložit PDF" : "Uložit sken";
      el("scanReviewTitle").textContent = state.pdf ? "Zkontrolovat PDF" : "Zkontrolovat sken";
      save.hidden = !state.reviewing || state.committed;
      save.disabled = save.hidden || state.busy || !hasDraft();
      el("scanPdfPreview").hidden = !state.pdf;
      el("scanPdfFullPreview").hidden = !state.pdf;
      el("scanPdfFullPreview").href = state.pdfUrl;
      if (state.pdfUrl && el("scanPdfPreview").getAttribute("src") !== state.pdfUrl) {
        el("scanPdfPreview").src = state.pdfUrl;
      }
    }
    function showPageCount() {
      status.textContent = state.pages.length
        ? `${pageCount(state.pages.length)} · ${state.reviewing ? "Zkontroluj čitelnost a pořadí." : "Přidej další stranu nebo otevři kontrolu."}`
        : "Vyfoť první stranu nebo vyber hotové PDF.";
    }

    function review() {
      state.reviewing = true;
      render();
      el("scanReviewTitle").focus();
    }

    function reset() {
      state.pages.forEach(page => URL.revokeObjectURL(page.url));
      if (state.pdfUrl) URL.revokeObjectURL(state.pdfUrl);
      replaceTarget = null;
      committedId = "";
      Object.assign(state, {pages: [], pdf: null, pdfUrl: "", id: identifier(), reviewing: false, committed: false});
      el("scanPdfPreview").removeAttribute("src"); el("scanTitle").value = "";
      showPageCount();
      render();
    }
    async function photo(file) {
      const url = URL.createObjectURL(file), img = new Image();
      try {
        await new Promise((resolve, reject) => {img.onload = resolve; img.onerror = reject; img.src = url;});
        const scale = Math.min(1, 1800 / Math.max(img.naturalWidth, img.naturalHeight));
        const canvas = doc.createElement("canvas");
        canvas.width = Math.round(img.naturalWidth * scale); canvas.height = Math.round(img.naturalHeight * scale);
        canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
        const data = canvas.toDataURL("image/jpeg", 0.9);
        const bytes = Uint8Array.from(atob(data.split(",")[1]), character => character.charCodeAt(0));
        const blob = new Blob([bytes], {type: "image/jpeg"});
        return {data: data.split(",")[1], url: URL.createObjectURL(blob)};
      } finally {URL.revokeObjectURL(url);}
    }
    async function addPhotos(files) {
      if (!files.length || state.busy || state.committed) return;
      if (state.pdf || state.pages.length + files.length > 30) {
        status.textContent = "Pro další dokument vyber Nový sken. Jeden sken může mít až 30 stran."; return;
      }
      state.busy = true; render();
      try {
        for (const file of files) state.pages.push(await photo(file));
        showPageCount();
      } catch (_) {status.textContent = "Fotografii se nepodařilo načíst. Zkus ji přidat znovu.";}
      finally {state.busy = false; render();}
    }
    async function replacePage(file, page) {
      const index = state.pages.indexOf(page);
      if (!file || index < 0 || state.committed || state.busy) return;
      state.busy = true;
      render();
      try {
        state.pages[index] = await photo(file);
        URL.revokeObjectURL(page.url);
        status.textContent = `Strana ${index + 1} je přefocená. ${pageCount(state.pages.length)} celkem.`;
      } catch (_) {
        status.textContent = `Stranu ${index + 1} se nepodařilo přefotit. Původní strana je v náhledu.`;
      } finally {state.busy = false; render();}
    }
    async function processSaved(scanId, button) {
      if (state.busy) return;
      if (hasDraft()) {
        status.textContent = "Nejdřív ulož nebo ukonči rozpracovaný sken.";
        return;
      }
      button.disabled = true;
      state.busy = true;
      render();
      try {
        await openProcessor(scanId);
      } catch (error) {
        status.textContent = error.message;
      } finally {
        button.disabled = false;
        state.busy = false;
        render();
      }
    }
    async function saved() {
      const response = await fetcher("/api/documents/scans"), data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.message || "Seznam skenů není dostupný.");
      el("scanSaved").replaceChildren();
      data.items.forEach(item => {
        const row = doc.createElement("div"), title = doc.createElement("p");
        title.textContent = `${item.title} · ${pageCount(item.pages)}`; row.append(title);
        const link = doc.createElement("a");
        link.textContent = "Otevřít PDF"; link.href = `/documents/scans/read?scan_id=${encodeURIComponent(item.scan_id)}`;
        link.onclick = event => {
          event.preventDefault();
          preview(`/api/documents/scans/pdf?scan_id=${encodeURIComponent(item.scan_id)}`, item.title);
        };
        row.append(link);
        const button = doc.createElement("button");
        button.type = "button"; button.textContent = "Zařadit do trezoru";
        button.onclick = () => processSaved(item.scan_id, button); row.append(button);
        const trash = doc.createElement("button");
        trash.type = "button"; trash.textContent = "Přesunout sken do koše";
        trash.onclick = async () => {
          try {
            if (await SamanthaDocumentLifecycle.apply("scan", item.scan_id, "trash", trash)) {
              if (item.scan_id === committedId) reset();
              status.textContent = "Sken je v koši. Případný dokument v trezoru zůstal zachovaný.";
              await saved();
            }
          } catch (error) {status.textContent = error.message;}
        };
        row.append(trash);
        el("scanSaved").append(row);
      });
    }
    function openScanner() {
      el("documentScanner").open = true;
      el("documentScanner").scrollIntoView({block: "start", behavior: "smooth"});
    }
    function canPickPdf() {
      if (state.busy) return false;
      if (!hasDraft()) return true;
      status.textContent = "Před načtením dalšího PDF ulož rozpracovaný dokument nebo zvol Začít znovu.";
      return false;
    }
    el("documentScanBtn").onclick = () => {
      openScanner();
      saved().catch(err => {status.textContent = err.message;});
    };
    el("scanPdf").onclick = () => {
      openScanner();
      if (canPickPdf()) el("scanPdfInput").click();
    };
    [["scanCamera", "scanCameraInput"], ["scanFiles", "scanFilesInput"]].forEach(([button, input]) => {
      el(button).onclick = () => el(input).click();
    });
    ["scanCameraInput", "scanFilesInput"].forEach(id => {
      el(id).onchange = async event => {await addPhotos(Array.from(event.target.files)); event.target.value = "";};
    });
    el("scanReplaceInput").onchange = async event => {
      const file = event.target.files[0], page = replaceTarget;
      replaceTarget = null;
      event.target.value = "";
      await replacePage(file, page);
    };
    el("scanReviewBtn").onclick = () => {
      review();
      showPageCount();
    };
    el("scanPdfInput").onchange = async event => {
      const file = event.target.files[0]; event.target.value = "";
      if (!file || !canPickPdf()) return;
      if (file.size > 24 * 1024 * 1024) {status.textContent = "PDF musí mít nejvýše 24 MB."; return;}
      state.busy = true;
      render();
      status.textContent = "Načítám náhled PDF…";
      try {
        if (await file.slice(0, 5).text() !== "%PDF-") {
          status.textContent = "Vybraný soubor není čitelné PDF.";
          return;
        }
        // File providers may supply no MIME type. Keep the original file for saving.
        const previewFile = file.type === "application/pdf" ? file : file.slice(0, file.size, "application/pdf");
        const pdfUrl = URL.createObjectURL(previewFile);
        if (state.committed) reset();
        state.pdf = file; state.pdfUrl = pdfUrl;
        if (!el("scanTitle").value) el("scanTitle").value = file.name.replace(/\.pdf$/i, "").trim().slice(0, 160) || "Dokument PDF";
        status.textContent = "Zkontroluj náhled a název PDF.";
        review();
      } catch (_) {
        status.textContent = "PDF se nepodařilo načíst ze zařízení. Zkus soubor vybrat znovu.";
      } finally {
        state.busy = false;
        render();
      }
    };
    save.onclick = async () => {
      if (save.disabled) return;
      const title = el("scanTitle").value.trim();
      if (!title) {status.textContent = "Doplň název dokumentu."; el("scanTitle").focus(); return;}
      state.busy = true; render(); status.textContent = "Ukládám dokument…";
      try {
        let response;
        if (state.pdf) {
          const params = new URLSearchParams({scan_id: state.id, title});
          response = await fetcher(`/api/documents/scans/pdf?${params}`, {
            method: "POST", headers: {"Content-Type": "application/pdf", "X-Confirm-Save": "yes"}, body: state.pdf});
        } else {
          const body = JSON.stringify({scan_id: state.id, title, pages: state.pages.map(p => p.data), confirmed: true});
          if (new Blob([body]).size > 9 * 1024 * 1024) throw new Error("Fotografie jsou příliš velké. Rozděl dokument nebo vyber menší fotografie.");
          response = await fetcher("/api/documents/scans", {method: "POST", headers: {"Content-Type": "application/json"}, body});
        }
        const data = await response.json();
        if (!response.ok || !data.ok) throw new Error(data.message || "Uložení není potvrzené.");
        committedId = data.scan.scan_id;
        state.committed = true;
        status.textContent = `${state.pdf ? "PDF" : "Sken"} je uložený · ${pageCount(data.scan.pages)}. Teď ho můžeš zařadit do trezoru.`;
        void saved().catch(() => { /* The individual save is already confirmed. */ });
      } catch (err) {
        status.textContent = `${err.message} Zkus uložit znovu se stejným názvem. Ověřený přenos nevytvoří další kopii.`;
      } finally {state.busy = false; render();}
    };
    el("scanFileInVault").onclick = () => processSaved(committedId, el("scanFileInVault"));
    el("scanReset").onclick = () => {
      if (!hasDraft() || window.confirm("Zahodit rozpracovaný sken a začít znovu?")) reset();
    };
    reset();
    return {state, reset, saved};
  }
  globalThis.createDocumentScanner = createDocumentScanner;
})();
