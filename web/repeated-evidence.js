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
    const wrapper = element('div', 'simulation-field');
    wrapper.append(label, input);
    el(group).append(wrapper);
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

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function reasonList(reasons) {
    const list = element('ul');
    for (const reason of reasons) list.append(element('li', '', reason));
    return list;
  }

  function updateStatus(title, explanation = '', shared = []) {
    el('repeated-status').textContent = title;
    const detail = el('repeated-status-detail');
    detail.textContent = explanation;
    detail.hidden = !explanation;
    const checks = el('repeated-shared-checks');
    checks.hidden = !shared.length;
    checks.open = false;
    el('repeated-shared-reasons').replaceChildren(...reasonList(shared).children);
  }

  function rating(label, value, detail) {
    const block = element('div', 'simulation-rating');
    const bar = element('meter');
    bar.min = 1;
    bar.max = 7;
    bar.value = value;
    bar.setAttribute('aria-label', label);
    block.append(element('span', 'simulation-rating-label', label),
      element('strong', 'simulation-rating-value', score(value)),
      bar, element('small', 'simulation-rating-detail', detail));
    return block;
  }

  function uncertainty(level) {
    const details = element('details', 'simulation-uncertainty');
    details.append(element('summary', '', 'Uncertainty and study counts'));
    const list = element('ul');
    for (const [key, label] of [['intrusion', 'Intrusion'], ['discomfort', 'Discomfort'], ['relevance', 'Relevance']]) {
      const data = level[key];
      list.append(element('li', '', label + ' survey mean ' + score(data.mean) +
        ', 95% interval ' + span(data.interval, score) +
        ', family means ' + span(data.family_means, score) + '.'));
      const risk = level['high_' + key];
      if (risk) list.append(element('li', '', 'High ' + label.toLowerCase() + ' ' +
        risk.count + '/' + level.n + ', 95% interval ' + span(risk.interval, percent) + '.'));
    }
    list.append(element('li', '', level.n + ' evaluations across ' + level.families + ' creative families.'));
    details.append(list);
    return details;
  }

  function checkLabel(reason) {
    if (reason.startsWith('Confirm data availability')) return 'Permission required';
    if (reason.startsWith('Cost exceeds')) return 'Budget exceeded';
    if (reason.startsWith('Population evidence exceeds')) return 'Risk limit exceeded';
    if (reason.startsWith('Population relevance')) return 'Relevance below minimum';
    if (reason.startsWith('Confirm a comparable')) return 'Additional evidence required';
    if (reason.startsWith('Set ') || reason.startsWith('Enter ')) return 'Awaiting campaign inputs';
    return '';
  }

  function levelCard(level, shared, selected, submitted) {
    const row = element('li', 'simulation-level');
    const header = element('div', 'simulation-level-heading');
    const identity = element('div');
    identity.append(element('h3', '', level.level + ' · ' + level.name),
      element('p', 'field-hint', level.sources.join(', ') || 'No personal data required'));
    header.append(identity);
    if (submitted && (selected || level.eligible)) {
      header.append(element('span', 'simulation-match', selected ? 'Recommended option' : 'Eligible option'));
    }
    const scores = element('div', 'simulation-scores');
    scores.append(
      rating('Intrusion', level.intrusion.mean, 'High ratings ' + percent(level.high_intrusion.share)),
      rating('Discomfort', level.discomfort.mean, 'High ratings ' + percent(level.high_discomfort.share)),
      rating('Relevance', level.exploratory_relevance ?? level.relevance.mean,
        level.exploratory_relevance === null ? 'Survey mean' : 'Exploratory Ridge estimate'),
    );
    row.append(header, scores);

    const reasons = submitted ? level.reasons.filter(reason => !shared.includes(reason)) : [];
    if (reasons.length) {
      const line = element('p', 'simulation-level-reason');
      const label = checkLabel(reasons[0]);
      if (label) line.append(element('strong', '', label), document.createTextNode(' · '));
      line.append(document.createTextNode(reasons[0]));
      row.append(line);
      if (reasons.length > 1) {
        const extra = element('details', 'simulation-extra-checks');
        extra.append(element('summary', '', 'Additional checks (' + (reasons.length - 1) + ')'),
          reasonList(reasons.slice(1)));
        row.append(extra);
      }
    }
    if (level.cost !== null) {
      row.append(element('p', 'field-hint', 'Incremental cost ' + level.cost.toLocaleString()));
    }
    row.append(uncertainty(level));
    return row;
  }

  function render(result, submitted) {
    const shared = result.levels[0].reasons.filter(reason =>
      result.levels.every(level => level.reasons.includes(reason)),
    );
    const awaiting = shared.some(reason => checkLabel(reason) === 'Awaiting campaign inputs');
    const missingScope = shared.some(reason => checkLabel(reason) === 'Additional evidence required');
    if (!submitted) {
      updateStatus('Enter your campaign requirements to compare eligible personalization options.');
    } else if (result.exploratory_option) {
      updateStatus('Exploratory campaign option: ' + result.exploratory_option,
        'This is the least complex level that meets your declared constraints.');
    } else if (awaiting || missingScope) {
      const actions = [];
      if (missingScope) actions.push('Confirm a comparable study scenario.');
      if (awaiting) actions.push('Fill in the missing limits, costs or budget.');
      updateStatus(awaiting ? 'Awaiting campaign inputs' : 'Additional evidence required',
        actions.join(' '), shared);
    } else {
      updateStatus('No level meets your campaign limits', shared[0] || 'See the specific checks on each level.',
        shared.slice(1));
    }
    el('repeated-rows').replaceChildren(...result.levels.map(level =>
      levelCard(level, shared, level.level === result.exploratory_option, submitted),
    ));
  }

  let generation = 0;
  async function compare(payload, submitted = true) {
    const version = ++generation;
    updateStatus('Comparing study conditions…');
    try {
      const response = await fetch(endpoint, {
        method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'Study comparison unavailable.');
      if (version === generation) render(result, submitted);
    } catch (error) {
      if (version === generation) {
        el('repeated-rows').replaceChildren();
        updateStatus(error.message);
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
    try {
      const campaign = JSON.parse(sessionStorage.getItem('49c-campaign') || 'null');
      if (campaign && [campaign.total_budget, campaign.committed_spend].every(value =>
        value !== undefined && value !== null && String(value).trim() !== '' && Number.isFinite(Number(value)),
      )) {
        budget.value = Math.max(0, campaign.total_budget - campaign.committed_spend);
      }
    } catch {}
    for (let i = 0; i < 5; i++) {
      numberField('repeated-costs', 'cost' + i, 'L' + i + ' incremental cost', 0, 1e12, 'any');
    }
    const form = el('repeated-form');
    form.addEventListener('input', () => {
      generation++;
      el('repeated-rows').replaceChildren();
      updateStatus('Inputs changed', 'Select Compare L0–L4 to refresh the results.');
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
    compare({}, false);
  }

  enable();
})();
