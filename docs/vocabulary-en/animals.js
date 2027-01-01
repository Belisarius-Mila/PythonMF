"use strict";
globalThis.VocabularyAnimals = (() => {
  // Start the audio context in the tap itself. All four sounds use its clock,
  // so an iPhone does not have to approve another play() after the pause.
  function player(win, onDone) {
    let context, current;
    const cache = new Map();

    function stop() {
      const old = current;
      current = null;
      if (!old) return;
      win.clearTimeout(old.timeout);
      for (const source of old.nodes) {
        source.onended = null;
        source.stop();
        source.disconnect();
      }
    }

    function decode(path) {
      if (!cache.has(path)) {
        const promise = win.fetch(new URL("../" + path, win.location.href))
          .then(response => {
            if (!response.ok) throw new Error("Audio " + response.status);
            return response.arrayBuffer();
          })
          .then(bytes => context.decodeAudioData(bytes));
        cache.set(path, promise);
        promise.catch(() => { if (cache.get(path) === promise) cache.delete(path); });
      }
      return cache.get(path);
    }

    async function play(name, question, voice) {
      stop();
      const session = {nodes: []};
      current = session;
      function finish(error) {
        if (current !== session) return;
        stop();
        onDone(error);
      }
      session.timeout = win.setTimeout(() => {
        cache.clear();
        finish(true);
      }, 18000);
      try {
        context ??= new (win.AudioContext || win.webkitAudioContext)();
        const [, word, ask, sound] = await Promise.all([
          context.resume(), decode(name), decode(question), decode(voice)
        ]);
        if (current !== session) return;
        win.clearTimeout(session.timeout);
        let start = context.currentTime + 0.04;
        for (const [buffer, gap] of [[word, 0.18], [word, 0.28], [ask, 2], [sound, 0]]) {
          const source = context.createBufferSource();
          source.buffer = buffer;
          source.connect(context.destination);
          if (!gap) source.onended = () => finish(false);
          source.start(start);
          session.nodes.push(source);
          start += buffer.duration + gap;
        }
      } catch (_) {
        finish(true);
      }
    }
    return {play, stop, reset() { stop(); cache.clear(); }};
  }

  function create({doc, win, items, wordAudio, load}) {
    const byId = id => doc.getElementById(id);
    const prev = byId("animalsPrev"), next = byId("animalsNext"), halt = byId("animalsStop");
    const status = byId("animalsStatus"), cards = byId("animalCards"), sources = byId("animalsSources");
    const title = byId("animalsTitle"), count = byId("animalsCount");
    const inventory = new Map(items.filter(item => item.topicIds?.includes("topic-06")).map(item => [item.uid, item]));
    const idle = "Ťukni na zvířátko.";
    let groups, index = 0, selected, visit = 0;
    const audio = player(win, failed => stop(failed ? "Zvuk se nepodařilo načíst. Zkus to znovu." : idle));

    function stop(message = idle) {
      audio.stop();
      if (selected) selected.classList.remove("is-sounding");
      selected = null;
      halt.disabled = true;
      status.textContent = message;
    }
    function credit(entry) {
      const line = doc.createElement("li");
      function link(label, url) {
        const node = doc.createElement(url ? "a" : "span");
        node.textContent = label;
        if (url) {
          node.href = url;
          node.target = "_blank";
          node.rel = "noopener noreferrer";
        }
        return node;
      }
      line.append(link(entry.cz + " · " + entry.title, entry.url), " — " + entry.author + " · ",
        link(entry.license, entry.licenseUrl));
      return line;
    }
    function card(entry) {
      const item = inventory.get(entry.uid);
      const button = doc.createElement("button"), image = doc.createElement("img");
      const label = doc.createElement("span");
      button.type = "button";
      button.className = "animal-card";
      button.setAttribute("aria-label", "Přehrát zvířátko " + item.cz);
      image.alt = "";
      image.src = new URL("../" + item.image, win.location.href).href;
      image.addEventListener("error", () => { image.hidden = true; });
      label.textContent = item.cz;
      button.append(image, label);
      button.addEventListener("click", () => {
        stop();
        const name = wordAudio(item);
        if (!name) {
          status.textContent = "Výslovnost zatím není dostupná. Zkus to za chvíli.";
          return;
        }
        selected = button;
        selected.classList.add("is-sounding");
        halt.disabled = false;
        status.textContent = "Jak dělá " + item.cz + "?";
        const base = "vocabulary-en/animal-sounds/" + entry.uid;
        void audio.play(name, base + "-ask.mp3", base + "-call.mp3");
      });
      return button;
    }
    function show(i) {
      if (!groups?.[i]) return;
      stop();
      audio.reset();
      index = i;
      const group = groups[i];
      count.textContent = "Zvířátka · " + (i + 1) + " / " + groups.length;
      title.textContent = group.title;
      prev.disabled = i === 0;
      next.disabled = i === groups.length - 1;
      cards.replaceChildren(...group.cards.map(card));
      sources.replaceChildren(...group.cards.map(credit));
    }
    async function open() {
      const token = ++visit;
      prev.disabled = next.disabled = true;
      status.textContent = "Chystám obrázky…";
      try {
        if (!groups) {
          const data = await load();
          if (token !== visit) return;
          const available = data.groups.map(group => ({
            title: group.title, cards: group.cards.filter(entry => {
              const item = inventory.get(entry.uid);
              return item?.image && item.cz === entry.cz;
            })
          })).filter(group => group.cards.length);
          if (!available.length) throw new Error("Empty animal list");
          groups = available;
        }
        show(0);
      } catch (_) {
        if (token !== visit) return;
        title.textContent = "Zvířátka";
        status.textContent = "Zvířátka se nepodařilo načíst.";
        const retry = doc.createElement("button");
        retry.type = "button";
        retry.textContent = "Zkusit znovu";
        retry.addEventListener("click", open);
        cards.replaceChildren(retry);
      }
    }
    function leave() {
      visit++;
      stop();
      audio.reset();
    }
    prev.addEventListener("click", () => show(index - 1));
    next.addEventListener("click", () => show(index + 1));
    halt.addEventListener("click", () => stop());
    doc.addEventListener("visibilitychange", () => { if (doc.hidden) stop(); });
    return {open, leave, stop};
  }
  return {create, player};
})();
