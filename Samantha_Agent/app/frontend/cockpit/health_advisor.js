(() => {
  const sectionTitles = {
    possibilities: 'Možná vysvětlení',
    next_steps: 'Co udělat teď',
    examinations: 'Vyšetření k probrání s lékařem',
    warning_signs: 'Kdy vyhledat pomoc dřív',
    questions: 'Co ještě upřesnit',
  };
  const medicineTitles = {
    check: 'Kontrolovaný přípravek',
    home: 'Z domácí lékárny k ověření',
    pharmacy: 'Volně prodejná možnost k ověření v lékárně',
    doctor: 'Možnost na předpis k probrání s lékařem',
  };
  const sourceHosts = new Set(['www.nzip.cz', 'sukl.gov.cz', 'prehledy.sukl.cz']);
  const element = id => document.getElementById('advice-' + id);

  function add(container, tag, text) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    container.append(node);
    return node;
  }

  function linkedSource(container, label, address) {
    if (!address) return;
    const url = new URL(address);
    if (url.protocol !== 'https:' || !sourceHosts.has(url.hostname)) return;
    const link = add(container, 'a', label);
    link.href = url.href;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
  }

  function action(container, text, run) {
    const button = add(container, 'button', text);
    button.type = 'button';
    button.addEventListener('click', run);
    return button;
  }

  function boxCard(container, item, number, handlers) {
    const card = add(container, 'div');
    card.className = 'package';
    const head = add(card, 'div');
    head.className = 'row';
    if (item.photo) {
      const photo = add(head, 'img');
      photo.loading = 'lazy';
      photo.alt = 'Krabička ' + item.name;
      photo.addEventListener('error', () => photo.hidden = true);
      photo.src = '/api/health-records/advice/photo?' + new URLSearchParams({profile: handlers.profile, ref: item.ref});
    }
    const label = add(head, 'div');
    label.className = 'grow';
    const heading = item.inventory_only || !item.kind ? 'Domácí evidence · vhodnost nepotvrzena' : medicineTitles[item.kind];
    add(label, 'small', heading);
    add(label, 'h4', number + '. ' + [item.name, item.strength, item.form].filter(Boolean).join(' · '));
    if (item.substance) add(label, 'div', item.substance);
    if (item.location) add(label, 'div', 'Uložení · ' + item.location);
    if (item.expiry_state) {
      const expiry = item.expiry_state === 'unknown' ? 'Expirace není ověřená'
        : (item.expiry_state === 'expired' ? 'Prošlé balení · ' : 'Expirace · ') + item.expiry;
      if (item.expiry_state !== 'valid') add(label, 'div', expiry).className = 'attention';
      else add(label, 'div', expiry);
    }
    if (item.for_profile === false) add(card, 'p', 'Balení není přiřazené tomuto profilu.').className = 'attention';
    if (item.prescription) add(card, 'p', 'Výdej na předpis · k probrání s lékařem.');
    if (item.also_pharmacy) add(card, 'p', 'Stejný přípravek je vedený jako volně prodejný.');
    if (item.reason) add(card, 'p', item.reason);
    if (item.caution) add(card, 'p', item.caution).className = 'attention';
    if (item.checks?.length) add(card, 'p', 'Ověř ' + item.checks.join(', ') + '.');
    if (item.verify_package) add(card, 'p', 'Ověř původní obal, název, sílu a expiraci.').className = 'attention';
    if (item.package_confirmed) add(card, 'p', 'Obal potvrzený pro tento rozhovor.');
    if (item.package || item.source || item.sukl_code) {
      const details = add(card, 'details');
      add(details, 'summary', 'Podrobnosti o přípravku');
      if (item.package) add(details, 'p', item.package);
      if (item.sukl_code || item.code) add(details, 'p', 'Kód SÚKL ' + (item.sukl_code || item.code));
      if (item.source) linkedSource(details, 'Příbalová informace · SÚKL', item.source);
    }
    if (handlers.choose && item.for_profile && item.expiry_state !== 'expired') {
      action(card, 'Prověřit přípravek', () => handlers.choose(item));
    }
    if (handlers.confirm && item.can_confirm_package && !item.package_confirmed) {
      const details = add(card, 'details');
      add(details, 'summary', 'Mám krabičku');
      const field = add(add(details, 'label', 'Expirace na obalu (MM/RRRR nebo RRRR-MM-DD)'), 'input');
      field.placeholder = 'MM/RRRR';
      field.maxLength = 10;
      const file = add(details, 'input');
      file.type = 'file';
      file.accept = 'image/jpeg,image/png,image/heic,image/heif';
      file.hidden = true;
      const scan = action(details, 'Přečíst expiraci z fotky', () => file.click());
      const status = add(details, 'p');
      status.setAttribute('role', 'status');
      file.onchange = async () => {
        if (!file.files[0]) return;
        const photo = file.files[0];
        file.value = '';
        scan.disabled = true;
        field.value = '';
        box.checked = false;
        next.disabled = true;
        status.textContent = 'Čtu expiraci na Macu…';
        try {
          const guess = await handlers.scan(photo, () => details.isConnected);
          if (!guess || !details.isConnected) return;
          box.checked = false;
          next.disabled = true;
          if (guess.expiry) field.value = guess.expiry;
          status.textContent = guess.expiry ? 'Zkontroluj přečtené datum podle obalu.'
            : 'Jednoznačnou expiraci jsem nenašel. Zadej ji ručně.';
        } catch (error) {
          status.textContent = error.message;
        } finally {
          scan.disabled = false;
        }
      };
      const label = add(details, 'label');
      label.className = 'row';
      const box = add(label, 'input');
      box.type = 'checkbox';
      add(label, 'span', 'Souhlasí název, síla, forma, expirace i kód SÚKL ' + item.sukl_code + '.').className = 'grow';
      add(details, 'p', 'Jen pro tento rozhovor. Sklad se nezmění.').className = 'quiet';
      const next = action(details, 'Pokračovat s balením', () => handlers.confirm(item, field.value.trim()));
      next.disabled = true;
      field.oninput = box.onchange = () => next.disabled = !field.value.trim() || !box.checked;
      action(details, 'Nemám ji u sebe', () => { details.open = false; handlers.skip(item); }).className = 'link';
    }
  }

  function showAnswer(container, turn, openRecord, previous, handlers) {
    const answer = turn.answer;
    const message = add(container, 'article');
    message.dataset.urgency = answer.urgency;
    add(message, 'p', turn.question).className = 'asked';
    const showAction = !answer.compact || answer.urgency !== previous?.urgency
      || answer.urgency === 'today' || answer.urgency === 'emergency';
    if (showAction && answer.urgency !== 'doctor') add(message, 'h3', answer.action);
    if (answer.urgency === 'emergency') {
      add(message, 'a', 'Zavolat 155').href = 'tel:155';
    }
    if (answer.urgency !== 'doctor' && answer.summary) add(message, 'p', answer.summary);
    const rows = [...answer.medicines, ...(answer.inventory_matches || [])];
    if (rows.length) {
      const check = rows[0].kind === 'check';
      add(message, 'h4', check ? 'Kontrola podle příbalových informací' : 'Výsledek Lékárníka');
      rows.forEach((item, index) => boxCard(message, item, index + 1, handlers));
    }
    if (answer.medicine_notice) add(message, 'p', answer.medicine_notice).className = 'notice';
    if (answer.excluded?.length) {
      const omitted = add(message, 'details');
      add(omitted, 'summary', 'Proč jsem některé možnosti vyřadil?');
      for (const reason of new Set(answer.excluded)) add(omitted, 'p', reason);
    }
    if (turn.products.length && handlers.restore && !['today', 'emergency'].includes(answer.urgency)) {
      action(message, 'Upravit zadané přípravky', () => handlers.restore(turn));
    }
    if (answer.urgency === 'doctor') {
      if (showAction) add(message, 'h3', answer.action);
      if (answer.summary) add(message, 'p', answer.summary);
    }
    if (answer.compact) {
      const lines = new Set(Object.keys(sectionTitles).flatMap(field => answer[field]));
      for (const line of lines) if (line !== answer.summary) add(message, 'p', line);
    } else {
      for (const [field, title] of Object.entries(sectionTitles)) {
        if (!answer[field].length) continue;
        add(message, 'h4', title);
        const list = add(message, 'ul');
        for (const line of answer[field]) add(list, 'li', line);
      }
    }
    if (answer.reports.length) {
      const reports = add(message, 'details');
      add(reports, 'summary', 'Použité zprávy');
      const list = add(reports, 'ul');
      for (const report of answer.reports) {
        const button = add(add(list, 'li'), 'button',
          ['[' + report.reference + ']', report.exam_date, report.title].filter(Boolean).join(' '));
        button.type = 'button';
        button.addEventListener('click', () => openRecord(report.id));
      }
    }
    const sources = add(message, 'details');
    add(sources, 'summary', 'Veřejné zdroje');
    const list = add(sources, 'ul');
    for (const source of answer.sources) linkedSource(add(list, 'li'), source.title, source.url);
  }

  function create({profile, request, openRecord, readContent}) {
    const chats = new Map();
    let mode = 'pharmacist';
    let page = mode;
    let localVersion = 0;
    let photoVersion = 0;
    let photoUrl = '';
    function clearScan() {
      photoVersion++;
      if (photoUrl) URL.revokeObjectURL(photoUrl);
      photoUrl = '';
      element('ocr').hidden = true;
      element('ocr-preview').removeAttribute('src');
      element('ocr-preview').hidden = true;
      element('ocr-text').textContent = '';
    }
    const chatKey = () => profile.value + '/' + mode;
    const state = () => {
      const key = chatKey();
      if (!chats.has(key)) chats.set(key, {turns: [], stage: '', status: '', task: 'symptoms', products: [], draft: ''});
      return chats.get(key);
    };
    const question = element('question');
    const form = element('form');
    const review = element('review');
    const profileEditor = element('medical-details');
    const profileSave = element('profile-save');
    let profileVersion = 0;
    function showProfile(data) {
      const stamp = data.confirmed_on ? 'Profil potvrzen ' + data.confirmed_on.split('-').reverse().join('. ')
        : 'Zdravotní profil zatím nebyl potvrzen.';
      element('confirmed').textContent = element('freshness').textContent = stamp;
      element('birth').value = data.birth_date;
      element('medication').value = data.medication;
      element('risks').value = data.risks;
      element('profile-age').textContent = data.age === null ? 'Věk zatím není známý.'
        : 'Věk ' + data.age + ' let' + (data.age_source === 'calendar' ? ' podle rodinného kalendáře.' : '.');
      const select = element('person');
      select.replaceChildren();
      add(select, 'option', 'Automatické přiřazení nebo vlastní datum').value = '';
      for (const person of data.calendar_choices) add(select, 'option', person.label).value = person.id;
      select.value = data.person_id;
      element('calendar-row').hidden = data.calendar_choices.length < 2 && !data.person_id;
      profileSave.disabled = false;
    }

    async function loadProfile() {
      const version = ++profileVersion;
      profileSave.disabled = true;
      element('profile-form').reset();
      element('profile-age').textContent = '';
      element('profile-status').textContent = 'Načítám profil.';
      try {
        const data = await request('advice/profile?' + new URLSearchParams({profile: profile.value}));
        if (version !== profileVersion) return;
        showProfile(data);
        element('profile-status').textContent = '';
      } catch (error) {
        if (version === profileVersion) element('profile-status').textContent = element('freshness').textContent = error.message;
      }
    }

    element('profile-form').addEventListener('submit', async event => {
      event.preventDefault();
      if (profileSave.disabled) return;
      profileSave.disabled = true;
      const version = profileVersion;
      try {
        const data = await request('advice/profile', {
          birth_date: element('birth').value, person_id: element('person').value,
          medication: element('medication').value, risks: element('risks').value,
        });
        if (version !== profileVersion) return;
        showProfile(data);
        element('profile-status').textContent = 'Profil je uložený.';
        for (const [key, chat] of chats) {
          if (!key.startsWith(profile.value + '/')) continue;
          if (chat.stage === 'review') {
            chat.snapshot = null;
            chat.stage = '';
            chat.status = 'Profil je aktualizovaný. Připrav dotaz znovu.';
          }
        }
        draw(state(), true);
      } catch (error) {
        if (version !== profileVersion) return;
        profileSave.disabled = false;
        element('profile-status').textContent = error.message;
      }
    });
    function showReview(chat) {
      const stock = element('stock');
      stock.replaceChildren();
      if (!chat.snapshot) return;
      element('review-title').textContent = 'Podklady · ' + profile.selectedOptions[0].textContent;
      add(stock, 'p', chat.snapshot.pharmacy_ready ? 'Domácí evidence · ' + chat.snapshot.stock_count + ' položek'
        : 'Domácí lékárna není dostupná.');
      if (chat.snapshot.missing.length) {
        add(stock, 'p', 'Pro posouzení léků doplň ' + chat.snapshot.missing.join(', ') + '.').className = 'attention';
        action(stock, 'Doplnit profil', () => panel('profile'));
      }
    }

    function updateTask(chat) {
      const local = chat.task === 'stock';
      const products = ['product', 'combination'].includes(chat.task);
      element('local').hidden = !local;
      element('boxes').hidden = !products;
      element('box-title').textContent = chat.task === 'combination' ? 'Kombinace přípravků' : 'Údaje z krabičky';
      element('label').textContent = chat.turns.length ? 'Navázat na odpověď' : 'Tvůj dotaz';
      element('question').placeholder = mode === 'advisor' ? 'Popiš potíže nebo se zeptej na výsledky a prevenci…'
        : 'Popiš potíže nebo se zeptej na léky…';
      for (const button of element('actions').querySelectorAll('button')) {
        button.setAttribute('aria-pressed', String(chat.task === button.dataset.task));
        button.disabled = !!chat.stage;
      }
      element('confirmation').hidden = !chat.package;
      element('confirmation').replaceChildren();
      if (chat.package) {
        add(element('confirmation'), 'span', 'Potvrzení obalu · ' + chat.package.expiry);
        action(element('confirmation'), 'Zrušit potvrzení', () => task('symptoms')).className = 'link';
      }
      element('add').disabled = chat.products.length >= 3;
    }

    function productRows(chat) {
      const list = element('products');
      list.replaceChildren();
      if (!['product', 'combination'].includes(chat.task)) return;
      chat.products.forEach((row, i) => {
        const group = add(list, 'div');
        for (const [key, label] of [['name', 'Název'], ['strength', 'Síla'], ['form', 'Forma']]) {
          const field = add(add(group, 'label', label), 'input');
          field.value = row[key] || '';
          field.maxLength = 160;
          // Validate the product server-side after the local urgent-symptom check.
          if (key === 'strength') field.placeholder = 'Opiš z obalu';
          field.oninput = () => row[key] = field.value;
        }
        action(group, 'Odebrat', () => {
          chat.products.splice(i, 1);
          if (!chat.products.length) task('symptoms');
          else { productRows(chat); updateTask(chat); }
        }).setAttribute('aria-label', 'Odebrat přípravek ' + (i + 1));
      });
    }

    async function searchStock() {
      const version = ++localVersion;
      const results = element('local-results');
      const count = element('local-count');
      results.replaceChildren();
      count.textContent = 'Hledám v evidenci…';
      try {
        const data = await request('advice/inventory', {query: element('term').value, expiry: element('expiry').value});
        if (version !== localVersion) return;
        count.textContent = 'Nalezená balení · ' + data.items.length;
        data.items.forEach((row, i) => boxCard(results, row, i + 1, {
          profile: profile.value, choose: item => task('product', item),
        }));
      } catch (error) {
        if (version === localVersion) count.textContent = error.message;
      }
    }

    function task(name, item) {
      const chat = state();
      if (chat.stage) return;
      if (!item && chat.task === name && chat.products.length) {
        element('products').querySelector('input').focus();
        return;
      }
      clearScan();
      chat.task = name;
      chat.package = null;
      if (name === 'product' || name === 'combination') {
        chat.products = item ? [{name: item.name, strength: item.strength, form: item.form}]
          : (name === 'product' ? [{}] : [{}, {}]);
        question.value = name === 'product' ? 'Prověř tento přípravek vzhledem k mému profilu.'
          : 'Prověř kombinaci těchto přípravků a mých aktuálních léků.';
      } else {
        chat.products = [];
        if (question.value === chat.prefill) question.value = '';
      }
      chat.prefill = chat.products.length ? question.value : '';
      chat.draft = question.value;
      productRows(chat);
      updateTask(chat);
      if (name === 'stock') { searchStock(); element('term').focus(); }
      else if (chat.products.length) element('products').querySelector('input').focus();
      else question.focus();
    }

    element('search').onsubmit = event => { event.preventDefault(); searchStock(); };
    element('expiry').onchange = searchStock;
    for (const button of element('actions').querySelectorAll('button')) button.onclick = () => task(button.dataset.task);
    element('add').onclick = () => {
      const chat = state();
      if (chat.products.length >= 3) return;
      if (question.value === chat.prefill) {
        question.value = chat.draft = chat.prefill = 'Prověř kombinaci těchto přípravků a mých aktuálních léků.';
      }
      chat.products.push({});
      chat.task = 'combination';
      productRows(chat);
      updateTask(chat);
    };
    async function readPackage(file, active) {
      if (file.size > 6 * 1024 * 1024) throw Error('Fotka může mít nejvýše 6 MiB.');
      const content = await readContent(file);
      if (active()) return request('advice/inspect-package', {content});
    }

    element('scan').onclick = () => element('file').click();
    element('file').onchange = async () => {
      const file = element('file').files[0];
      if (!file) return;
      element('file').value = '';
      clearScan();
      const version = photoVersion;
      const chat = state();
      const message = element('ocr-message');
      const text = element('ocr-text');
      element('ocr').hidden = false;
      text.textContent = '';
      message.textContent = 'Čtu fotografii na Macu…';
      try {
        const guess = await readPackage(file, () => version === photoVersion && !chat.stage);
        if (!guess || version !== photoVersion || chat.stage) return;
        if (['image/jpeg', 'image/png'].includes(file.type)) {
          photoUrl = URL.createObjectURL(file);
          element('ocr-preview').src = photoUrl;
          element('ocr-preview').hidden = false;
        }
        const empty = chat.products.find(row => !row.name && !row.strength && !row.form);
        if (empty) {
          Object.assign(empty, {name: guess.name, strength: '', form: guess.form});
          productRows(chat);
        }
        message.textContent = guess.warning || (empty ? 'Zkontroluj název a formu. Sílu opiš z obalu, čísla v přepisu mohou být chybná.' : 'Přepis z fotky · vyplněné údaje zůstaly zachované.');
        text.textContent = guess.text;
      } catch (error) {
        if (version === photoVersion) message.textContent = error.message;
      }
    };

    function followBox(chat, row, expiry) {
      if (chat.stage || chat !== state()) return;
      task('symptoms');
      chat.package = expiry ? {ref: row.ref, confirmed: true, expiry} : null;
      question.value = [row.name, row.strength, row.form].filter(Boolean).join(' · ') +
        (expiry ? ' — obal souhlasí. Co ještě potřebuji ověřit?' : ' — balení teď nemám u sebe. Jaké jsou další možnosti?');
      chat.draft = chat.prefill = question.value;
      updateTask(chat);
      question.focus();
    }

    function draw(chat, refresh = false) {
      if (chat !== state()) return;
      updateTask(chat);
      element('reset').disabled = !!chat.stage && chat.stage !== 'review';
      element('status').textContent = chat.status;
      element('fields').disabled = !!chat.stage;
      element('review').hidden = chat.stage !== 'review';
      element('check').hidden = chat.stage !== 'verify';
      element('selected').hidden = !chat.record;
      element('selected').textContent = chat.record ? chat.record.title : '';
      if (refresh) {
        const answers = element('answers');
        answers.replaceChildren();
        let older;
        for (let index = chat.turns.length - 1; index >= 0; index--) {
          if (index < chat.turns.length - 1 && !older) {
            older = add(answers, 'details');
            add(older, 'summary', 'Dřívější odpovědi v tomto rozhovoru · ' + (chat.turns.length - 1));
          }
          const handlers = {profile: profile.value, scan: readPackage};
          if (!chat.stage && index === chat.turns.length - 1) {
            handlers.restore = turn => {
              task(turn.products.length > 1 ? 'combination' : 'product');
              chat.products = turn.products.map(row => ({...row}));
              question.value = chat.draft = turn.question;
              productRows(chat);
              updateTask(chat);
              element('products').querySelector('input').focus();
            };
            handlers.confirm = (row, expiry) => followBox(chat, row, expiry);
            handlers.skip = row => followBox(chat, row, '');
          }
          showAnswer(older || answers, chat.turns[index], openRecord, chat.turns[index - 1]?.answer, handlers);
        }
        showReview(chat);
      }
    }

    function result(chat, response) {
      chat.stage = '';
      chat.status = response.message || '';
      const id = chat.snapshot?.review_id;
      chat.snapshot = null;
      if (response.state === 'done') {
        chat.previous = id;
        chat.package = null;
        chat.task = 'symptoms';
        chat.turns.push({question: chat.question, answer: response, products: chat.products});
        chat.products = [];
        chat.draft = '';
        if (chat === state()) { productRows(chat); clearScan(); }
        if (chat.turns.length > 8) chat.turns.splice(1, 1);
        chat.record = null;
        if (chat === state()) question.value = '';
      }
      draw(chat, true);
      if (response.state === 'done' && chat === state() && page === mode) {
        element('answers').scrollIntoView({block: 'start'});
      }
    }

    form.addEventListener('submit', async event => {
      event.preventDefault();
      const chat = state();
      if (chat.stage) return;
      chat.stage = 'prepare';
      chat.status = 'Načítám profil a domácí lékárnu.';
      chat.question = question.value.trim();
      draw(chat);
      try {
        const response = await request('advice/prepare', {
          question: chat.question, record_id: chat.record?.id ?? null,
          mode, previous_review_id: chat.previous, package: chat.package, products: chat.products,
        });
        if (response.state === 'done') {
          result(chat, response);
          return;
        }
        chat.snapshot = response;
        chat.stage = 'review';
        chat.status = '';
      } catch (error) {
        chat.stage = '';
        chat.status = error.message;
      }
      draw(chat, true);
      if (chat === state() && chat.stage === 'review' && page === mode) review.scrollIntoView({block: 'nearest'});
    });

    async function check(chat, key, initial) {
      try {
        const payload = initial ? {
          review_id: chat.snapshot.review_id, confirmed: true,
          report_scope: 'profile', packages: [],
        } : null;
        const params = new URLSearchParams({profile: key, review_id: chat.snapshot.review_id});
        const read = () => request('advice/status?' + params);
        chat.stage = 'processing';
        chat.status = 'Poradce posuzuje dotaz.';
        draw(chat);
        let response = payload ? await request('advice/start', payload) : await read();
        for (let attempt = 0; response.state === 'running' && attempt < 75; attempt++) {
          if (response.stage === 'pharmacist') {
            chat.status = 'Lékárník posuzuje ověřené přípravky.';
            draw(chat);
          }
          await new Promise(resolve => setTimeout(resolve, 1200));
          response = await read();
        }
        if (response.state === 'prepared') {
          chat.stage = 'review';
          chat.status = 'Dotaz je připravený k odeslání.';
          draw(chat, true);
          return;
        }
        if (response.state !== 'running') {
          result(chat, response);
          return;
        }
      } catch (error) {
        if (error.status === 400) {
          result(chat, {state: 'failed', message: error.message});
          return;
        }
      }
      chat.stage = 'verify';
      chat.status = 'Výsledek zatím není k dispozici. Zkontroluj stav původního dotazu.';
      draw(chat);
    }

    element('send').addEventListener('click', () => {
      const chat = state();
      if (chat.stage === 'review') check(chat, profile.value, true);
    });
    element('check').addEventListener('click', () => {
      const chat = state();
      if (chat.stage === 'verify') check(chat, profile.value, false);
    });
    element('edit').addEventListener('click', () => {
      const chat = state();
      chat.stage = '';
      chat.snapshot = null;
      question.value = chat.question;
      draw(chat, true);
      question.focus();
    });
    function panel(name) {
      page = name;
      for (const button of document.querySelectorAll('[data-panel]')) {
        button.setAttribute('aria-pressed', String(name === button.dataset.panel));
      }
      profileEditor.hidden = name !== 'profile';
      document.getElementById('records-panel').hidden = name !== 'records';
      document.getElementById('health-advisor').hidden = !['advisor', 'pharmacist'].includes(name);
      document.getElementById('status').hidden = name !== 'records';
      if (name === 'records' || name === 'profile') return;
      if (mode !== name) {
        mode = name;
        clearLocal();
      }
      const chat = state();
      const pharma = mode === 'pharmacist';
      document.getElementById('advisor-heading').textContent = pharma ? 'Lékárník' : 'Zdravotní poradce';
      element('intro').textContent = pharma ? 'Co dnes potřebuješ zjistit?' : 'Zeptej se na potíže, výsledky vyšetření nebo prevenci.';
      element('actions').hidden = !pharma;
      question.value = chat.stage ? chat.question : chat.draft;
      productRows(chat);
      draw(chat, true);
      if (chat.task === 'stock') searchStock();
    }

    function clearLocal() {
      localVersion++;
      clearScan();
      element('search').reset();
      element('local-results').replaceChildren();
      element('local-count').textContent = '';
      element('file').value = '';
    }

    question.oninput = () => { state().draft = question.value; };
    for (const button of document.querySelectorAll('[data-panel]')) button.onclick = () => panel(button.dataset.panel);
    element('back').onclick = () => panel(mode);
    element('update').onclick = () => panel('profile');
    element('reset').onclick = () => {
      chats.delete(chatKey());
      clearLocal();
      panel(mode);
      question.focus();
    };
    profile.addEventListener('change', () => {
      const lastPage = page;
      clearLocal();
      element('confirmed').textContent = element('freshness').textContent = '';
      loadProfile();
      panel(mode);
      if (lastPage !== mode) panel(lastPage);
    });
    loadProfile();
    panel(mode);
    return {panel, forRecord(record) {
      panel('advisor');
      document.getElementById('health-advisor').scrollIntoView();
      const chat = state();
      if (chat.stage) return;
      chat.record = record;
      if (!question.value) question.value = 'Vysvětli tuto zprávu a co mám probrat s lékařem.';
      chat.draft = question.value;
      draw(chat);
      question.focus();
    }};
  }

  window.SamanthaHealthAdvisor = {create};
})();
