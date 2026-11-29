(() => {
  const endpoint = '/api/repeated-evidence';
  const el = id => document.getElementById(id);
  const profile = {
    privacy_concern: 'I am concerned about how companies use my personal information online.',
    personalization_preference: 'I prefer online ads that are tailored to my interests.',
    data_sharing_willingness: 'I am willing to let companies use some of my information to tailor online ads.',
    product_interest: 'How interested are you in products in this category right now?',
    product_involvement: 'If you were choosing a product in this category, how important would it be to compare your options carefully?',
  };
  const limits = {
    intrusion: 'Maximum intrusion (1–7)',
    discomfort: 'Maximum discomfort (1–7)',
    relevance: 'Minimum relevance (1–7)',
    high_intrusion: 'Maximum high-intrusion share (%)',
    high_discomfort: 'Maximum high-discomfort share (%)',
  };
  const sources = {location: 'Approximate city', browsing: 'Browsing history', purchase: 'Purchase history'};

  function field(group, id, text, input) {
    const label = document.createElement('label');
    label.className = 'field-label';
    label.textContent = text;
    label.htmlFor = id;
    input.id = id;
    el(group).append(label, input);
    return input;
  }

  function numberField(group, key, text, min, max, step) {
    const input = document.createElement('input');
    Object.assign(input, {type: 'number', min, max, step});
    return field(group, 'repeated-' + key, text, input);
  }

  const read = key => {
    const value = el('repeated-' + key).value;
    return value === '' ? null : Number(value);
  };
  const percent = n => (100*n).toFixed(1) + '%';
  const score = n => n.toFixed(2);
  const span = (values, format) => values.map(format).join('–');

  function cell(row, title, detail) {
    const td = document.createElement('td');
    td.textContent = title;
    if (detail) {
      const note = document.createElement('small');
      note.className = 'field-hint';
      note.textContent = detail;
      td.append(document.createElement('br'), note);
    }
    row.append(td);
    return td;
  }

  function render(result) {
    el('repeated-status').textContent = result.exploratory_option
      ? 'Exploratory campaign option: ' + result.exploratory_option + '. Review the evidence and constraints before acting.'
      : 'No exploratory campaign option. Open the requirements for each condition.';
    el('repeated-rows').replaceChildren(...result.levels.map(level => {
      const row = document.createElement('tr');
      cell(row, level.level + ' · ' + level.name,
        (level.sources.join(', ') || 'No personal data required') + ' · n=' + level.n + ' · ' + level.families + ' families');
      for (const key of ['intrusion', 'discomfort']) {
        const rating = level[key];
        const risk = level['high_' + key];
        cell(row, score(rating.mean) + '/7 · ' + risk.count + '/' + level.n + ' high (' + percent(risk.share) + ')',
          '95% intervals: ' + span(rating.interval, score) + ' and ' + span(risk.interval, percent) +
          '. Family mean range: ' + span(rating.family_means, score) + '.');
      }
      const relevanceText = level.exploratory_relevance === null
        ? score(level.relevance.mean) + '/7 · Population fallback'
        : score(level.exploratory_relevance) + '/7 · Exploratory relevance prediction';
      cell(row, relevanceText, 'Survey estimate ' + score(level.relevance.mean) + '/7 · 95% interval ' +
        span(level.relevance.interval, score));
      const status = cell(row, level.eligible ? 'Meets declared limits' : 'Review required',
        (level.permission_eligible ? 'Data and permission confirmed or unnecessary' : 'Data or permission unresolved') +
        ' · ' + (level.budget_feasible ? 'Within budget' : 'Budget check unresolved or exceeded') +
        (level.cost === null ? '' : ' · cost ' + level.cost));
      if (level.reasons.length) {
        const details = document.createElement('details');
        const summary = document.createElement('summary');
        const list = document.createElement('ul');
        summary.textContent = 'Requirements';
        for (const reason of level.reasons) {
          const item = document.createElement('li');
          item.textContent = reason;
          list.append(item);
        }
        details.append(summary, list);
        status.append(details);
      }
      return row;
    }));
  }

  let generation = 0;
  async function compare(payload) {
    const version = ++generation;
    el('repeated-status').textContent = 'Comparing study conditions…';
    try {
      const response = await fetch(endpoint, {
        method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'Study comparison unavailable.');
      if (version === generation) render(result);
    } catch (error) {
      if (version === generation) {
        el('repeated-rows').replaceChildren();
        el('repeated-status').textContent = error.message;
      }
    }
  }

  function enable() {
    for (const [key, text] of Object.entries(profile)) {
      numberField('repeated-profile', key, text, 1, 7, 1);
    }
    Object.entries(limits).forEach(([key, text]) => {
      const risk = key.startsWith('high_');
      numberField('repeated-limits', key, text, risk ? 0 : 1, risk ? 100 : 7, 'any');
    });
    for (const [key, text] of Object.entries(sources)) {
      const input = document.createElement('select');
      input.add(new Option('Unknown', 'unknown'));
      input.add(new Option('Yes, both confirmed', 'yes'));
      input.add(new Option('No', 'no'));
      field('repeated-permissions', 'repeated-permission-' + key, text + ' data available and permitted', input);
    }
    const budget = numberField('repeated-costs', 'headroom', 'Available incremental budget', 0, 1e12, 'any');
    if (el('headroom').value !== '') budget.value = el('headroom').value;
    for (let i = 0; i < 5; i++) {
      numberField('repeated-costs', 'cost' + i, 'L' + i + ' incremental cost', 0, 1e12, 'any');
    }
    function show(synthetic) {
      el('repeated-comparison').hidden = synthetic;
      el('synthetic-comparison').hidden = !synthetic;
      el('show-repeated').setAttribute('aria-pressed', String(!synthetic));
      el('show-synthetic').setAttribute('aria-pressed', String(synthetic));
    }
    el('show-repeated').onclick = () => show(false);
    el('show-synthetic').onclick = () => show(true);
    el('comparison-mode-controls').hidden = false;
    show(false);
    const form = el('repeated-form');
    form.addEventListener('input', () => {
      generation++;
      el('repeated-rows').replaceChildren();
      el('repeated-status').textContent = 'Inputs changed. Run Compare L0–L4 again.';
    });
    form.addEventListener('submit', event => {
      event.preventDefault();
      compare({
        comparable: el('repeated-scope').checked,
        headroom: read('headroom'),
        costs: [0,1,2,3,4].map(i => read('cost' + i)),
        profile: Object.fromEntries(Object.keys(profile).map(key => [key, read(key)])),
        limits: Object.fromEntries(Object.keys(limits).map(key => {
          const value = read(key);
          return [key, key.startsWith('high_') && value !== null ? value/100 : value];
        })),
        permissions: Object.fromEntries(Object.keys(sources).map(key =>
          [key, el('repeated-permission-' + key).value])),
      });
    });
    compare({});
  }

  enable();
})();
