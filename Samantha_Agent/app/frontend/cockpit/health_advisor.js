(() => {
  const sectionTitles = {
    possibilities: 'Možná vysvětlení',
    next_steps: 'Co udělat teď',
    examinations: 'Vyšetření k probrání s lékařem',
    warning_signs: 'Kdy vyhledat pomoc dřív',
    questions: 'Co ještě upřesnit',
  };
  const medicineTitles = {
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
    const url = new URL(address);
    if (url.protocol !== 'https:' || !sourceHosts.has(url.hostname)) return;
    const link = add(container, 'a', label);
    link.href = url.href;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
  }

  function checkbox(container, value, label, checked = false) {
    const row = add(container, 'label');
    const input = add(row, 'input');
    input.type = 'checkbox';
    input.value = value;
    input.checked = checked;
    add(row, 'span', label);
    return input;
  }

  function showAnswer(container, turn, openRecord, previous) {
    const answer = turn.answer;
    const message = add(container, 'article');
    message.dataset.urgency = answer.urgency;
    add(message, 'p', turn.question);
    const showAction = !answer.compact || answer.urgency !== previous?.urgency
      || answer.urgency === 'today' || answer.urgency === 'emergency';
    if (showAction && answer.urgency !== 'doctor') add(message, 'h3', answer.action);
    if (answer.urgency === 'emergency') {
      add(message, 'a', 'Zavolat 155').href = 'tel:155';
    }
    if (answer.urgency !== 'doctor' && answer.summary) add(message, 'p', answer.summary);
    if (answer.medicines.length) add(message, 'h4', 'Posouzení Lékárníka');
    for (const medicine of answer.medicines) {
      add(message, 'h4', medicine.inventory_only ? 'Evidováno doma · vhodnost nepotvrzena' : medicineTitles[medicine.kind]);
      add(message, 'p', [medicine.name, medicine.strength, medicine.package].filter(Boolean).join(' · '));
      if (medicine.location) add(message, 'p', 'Umístění v lékárně — ' + medicine.location);
      if (medicine.also_pharmacy) add(message, 'p', 'Stejný přípravek je vedený jako volně prodejný.');
      if (medicine.verify_package && !medicine.inventory_only) add(message, 'p', 'Před použitím ověř původní obal, název, sílu a expiraci.');
      add(message, 'p', medicine.reason);
      add(message, 'p', medicine.caution);
      linkedSource(message, 'Příbalová informace · SÚKL', medicine.source);
    }
    if (answer.inventory_matches?.length) {
      add(message, 'h4', 'Z domácí evidence');
      add(message, 'p', 'Evidované přípravky ze související kategorie. Před použitím ověř vhodnost u lékárníka a zkontroluj balení a expiraci.');
      const list = add(message, 'ul');
      for (const item of answer.inventory_matches) {
        const row = add(list, 'li', [item.name, item.strength, item.form, item.location].filter(Boolean).join(' · '));
        if (item.checks?.length) add(row, 'span', ' — Ověř ' + item.checks.join(', ') + '.');
      }
    }
    if (answer.medicine_notice) add(message, 'p', answer.medicine_notice);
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

  function create({profile, request, openRecord}) {
    const chats = new Map();
    const question = element('question');
    const form = element('form');
    const review = element('review');
    const profileEditor = element('medical-details');
    const profileSave = element('profile-save');
    let profileVersion = 0;
    function showProfile(data) {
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

    profileEditor.addEventListener('toggle', async () => {
      if (!profileEditor.open) return;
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
        if (version === profileVersion) element('profile-status').textContent = error.message;
      }
    });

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
      } catch (error) {
        if (version !== profileVersion) return;
        profileSave.disabled = false;
        element('profile-status').textContent = error.message;
      }
    });
    const state = () => {
      if (!chats.has(profile.value)) chats.set(profile.value, {turns: [], stage: '', status: ''});
      return chats.get(profile.value);
    };

    function showReview(chat) {
      const stock = element('stock');
      stock.replaceChildren();
      if (!chat.snapshot) return;
      const inventory = add(stock, 'details');
      add(inventory, 'summary', !chat.snapshot.pharmacy_ready ? 'Domácí lékárna není dostupná.'
        : 'Domácí lékárna · ' + chat.snapshot.stock.length + ' položek');
      for (const item of chat.snapshot.stock) {
        const expiry = item.expiry_state === 'expired' ? 'prošlé' : item.expiry_state === 'valid' ? item.expiry : 'chybí ověřená expirace';
        add(inventory, 'p', [item.name, item.strength, item.form, expiry].filter(Boolean).join(' · '));
        if (item.can_confirm_package) {
          checkbox(inventory, item.ref, 'Mám původní balení a ověřil jsem název, sílu, expiraci a kód SÚKL ' + item.sukl_code + '.');
        }
      }
      if (!chat.snapshot.medication_context_complete) {
        add(stock, 'p', 'Pokud chceš návrh léku, doplň chybějící údaje v části Upravit zdravotní profil.');
      }
    }

    function draw(chat, refresh = false) {
      if (chat !== state()) return;
      element('status').textContent = chat.status;
      element('fields').disabled = !!chat.stage;
      element('review').hidden = chat.stage !== 'review';
      element('check').hidden = chat.stage !== 'verify';
      element('selected').hidden = !chat.record;
      element('selected').textContent = chat.record ? chat.record.title : '';
      if (refresh) {
        const answers = element('answers');
        answers.replaceChildren();
        for (let index = chat.turns.length - 1; index >= 0; index--) {
          showAnswer(answers, chat.turns[index], openRecord, chat.turns[index - 1]?.answer);
        }
        showReview(chat);
      }
    }

    function result(chat, response) {
      chat.stage = '';
      chat.status = response.message || '';
      chat.snapshot = null;
      if (response.state === 'done') {
        chat.turns.push({question: chat.question, answer: response});
        chat.turns = chat.turns.slice(-8);
        chat.record = null;
        if (chat === state()) question.value = '';
      }
      draw(chat, true);
      if (response.state === 'done' && chat === state()) {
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
          history: chat.turns.slice(-3).map(({question, answer}) => [
            question.replace(/\s+/g, ' ').slice(0, 600), answer.summary,
            ...Object.keys(sectionTitles).flatMap(field => answer[field]),
          ].filter(Boolean).join('\n').slice(0, 1600)),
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
    });

    function selected(container) {
      return Array.from(element(container).querySelectorAll('input:checked'), row => row.value);
    }

    async function check(chat, key, initial) {
      try {
        const payload = initial ? {
          review_id: chat.snapshot.review_id, confirmed: true,
          report_scope: 'profile', packages: selected('stock'),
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
    profile.addEventListener('change', () => {
      profileVersion++;
      profileEditor.open = false;
      profileSave.disabled = true;
      element('profile-form').reset();
      form.reset();
      question.value = state().stage ? state().question : '';
      draw(state(), true);
    });
    return {forRecord(record) {
      document.getElementById('health-advisor').scrollIntoView();
      const chat = state();
      if (chat.stage) return;
      chat.record = record;
      if (!question.value) question.value = 'Vysvětli tuto zprávu a co mám probrat s lékařem.';
      draw(chat);
      question.focus();
    }};
  }

  window.SamanthaHealthAdvisor = {create};
})();
