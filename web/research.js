const put = (id, value) => { document.getElementById(id).textContent = String(value); };
const fixed = (value, places = 3) => Number(value).toFixed(places);
const interval = (bounds, places = 3) => `[${fixed(bounds[0], places)}, ${fixed(bounds[1], places)}]`;

const percent = (value, places = 1) => fixed(value * 100, places) + '%';
const percentInterval = (bounds) => bounds.map(value => percent(value)).join('–');

function tableRow(label, values) {
  const row = document.createElement('tr');
  const heading = document.createElement('th');
  heading.scope = 'row';
  heading.textContent = label;
  row.append(heading);
  for (const value of values) {
    const cell = document.createElement('td');
    cell.textContent = typeof value === 'string' ? value : value.main;
    if (typeof value !== 'string') {
      const note = document.createElement('small');
      note.className = 'study-cell-note';
      note.textContent = value.detail;
      cell.append(note);
    }
    row.append(cell);
  }
  return row;
}

function renderSupplementary(study) {
  const sample = study.sample;
  put('study-people', sample.retained);
  put('study-exposures', sample.retained_exposures);
  put('study-variants', sample.variants);
  put('study-families', sample.families);

  const levelRows = study.levels.map(level => {
    const ratings = ['intrusion', 'discomfort', 'relevance'].map(key => ({
      main: fixed(level[key].mean, 2),
      detail: interval(level[key].interval, 2),
    }));
    const highShares = ['high_intrusion', 'high_discomfort'].map(key => ({
      main: percent(level[key].share) + ' · ' + level[key].count + '/' + level.n,
      detail: percentInterval(level[key].interval),
    }));
    return tableRow(level.level + ' · ' + level.name, [...ratings, ...highShares]);
  });
  document.getElementById('study-levels').replaceChildren(...levelRows);

  const differences = study.adjusted_differences;
  const contrast = entry => fixed(entry.difference_vs_A, 2) + ' ' + interval(entry.ci95, 2);
  const browsingRelevance = contrast(differences.relevance_score.L2);
  const browsingIntrusion = contrast(differences.intrusiveness_score.L2);
  const combinedIntrusion = contrast(differences.intrusiveness_score.L4);
  const combinedRelevance = contrast(differences.relevance_score.L4);
  put('study-tradeoff', 'Browsing-history ads (L2) had the highest observed relevance. Relative to generic ads, the adjusted difference was +' + browsingRelevance + ' points for relevance and +' + browsingIntrusion + ' for intrusion. Brackets show 95% intervals.');
  put('study-combined', 'Combined cues (L4) had the highest observed intrusion. Relative to generic ads, intrusion increased by ' + combinedIntrusion + ' points. The relevance difference was ' + combinedRelevance + ' points.');
  const frontier = study.pareto.filter(level => level.on_frontier);
  const dominated = study.pareto.filter(level => !level.on_frontier).map(level => level.level).join(' and ');
  put('study-frontier', 'The mean-based Pareto frontier includes ' + frontier.map(level => level.level).join(', ') + '. Browsing (L2) was more relevant and less intrusive than ' + dominated + ' in this sample.');
  put('study-frontier-stability', 'Frontier membership across respondent bootstrap draws: ' + frontier.map(level => level.level + ' ' + percent(level.bootstrap_share, 0)).join(', ') + '. This comparison is conditional on the five studied families.');

  const patterns = [
    ['single', 'Single crossing'],
    ['none', 'No high rating'],
    ['non_monotonic', 'Non-monotonic'],
  ];
  document.getElementById('study-patterns').replaceChildren(...patterns.map(([key, label]) =>
    tableRow(label, ['high_intrusion', 'high_discomfort'].map(outcome =>
      String(study.crossing_patterns[outcome][key]))),
  ));

  const ratings = study.rating_validation;
  const relevance = ratings.relevance_score;
  put('study-relevance-mae', fixed(relevance.baseline_mae) + ' → ' + fixed(relevance.ridge_mae));
  put('study-relevance-gain', percent(1 - relevance.ridge_mae / relevance.baseline_mae, 0) +
    ' lower mean absolute error on the 1–7 relevance scale.');
  const ratingLabels = {intrusiveness_score: 'Intrusion', discomfort_score: 'Discomfort', relevance_score: 'Relevance'};
  document.getElementById('study-ratings').replaceChildren(...Object.entries(ratingLabels).map(([key, label]) => {
    const item = ratings[key];
    return tableRow(label, [fixed(item.baseline_mae), fixed(item.ridge_mae), interval(item.mae_gain_interval)]);
  }));

  const riskLabels = {high_intrusion: 'High intrusion', high_discomfort: 'High discomfort'};
  const risks = Object.entries(riskLabels).map(([key, label]) => [study.risk_validation[key], label]);
  document.getElementById('study-risks').replaceChildren(...risks.map(([item, label]) => tableRow(label, [
    fixed(item.baseline_brier, 4) + ' → ' + fixed(item.logistic_brier, 4),
    {main: percent(item.recall), detail: percentInterval(item.recall_interval)},
    item.false_negatives + '/' + item.positive_n,
  ])));
  put('study-profile-performance', 'Exact condition-set matches on respondent-only holdouts (baseline → model): ' +
    risks.map(([item, label]) => label.toLowerCase() + ' ' + percent(item.baseline_exact_profile) + ' → ' +
      percent(item.logistic_exact_profile)).join('; ') + '.');
}

function render(data) {
  renderSupplementary(data.supplementary);
  const upad = data.engagement.upad;
  put('upad-n', upad.holdout_n.toLocaleString());
  put('upad-base-auc', fixed(upad.constant_auc));
  put('upad-model-auc', fixed(upad.logistic_auc));
  put('upad-base-brier', fixed(upad.constant_brier, 5));
  put('upad-model-brier', fixed(upad.logistic_brier, 5));

  const criteo = data.engagement.criteo;
  put('criteo-n', criteo.holdout_n.toLocaleString());
  put('criteo-c-base', fixed(criteo.control.constant.brier, 5));
  put('criteo-c-model', fixed(criteo.control.logistic.brier, 5));
  put('criteo-t-base', fixed(criteo.treatment.constant.brier, 5));
  put('criteo-t-model', fixed(criteo.treatment.logistic.brier, 5));
  put('criteo-auuc', fixed(criteo.auuc_gain, 5));
  put('criteo-ci', `95% bootstrap interval ${interval(criteo.auuc_gain_interval, 5)}`);

  const survey = data.intrusiveness.romano_han;
  put('survey-n', survey.respondents.toLocaleString());
  put('survey-test-n', survey.holdout_n);
  put('survey-base', fixed(survey.baseline_mae));
  put('survey-v1', fixed(survey.v1_mae));
  put('survey-v2', fixed(survey.v2_mae));
  put('survey-v1-high', `${survey.high_below_5_v1} / ${survey.high_n}`);
  put('survey-v2-high', `${survey.high_below_5_v2} / ${survey.high_n}`);
  put('survey-overlap', fixed(survey.privacy_intrusion_pearson));
  put('interval-overall', `${survey.overall_interval_covered} / ${survey.overall_interval_n}`);
  put('interval-low', `${survey.low_interval_covered} / ${survey.low_n}`);
  put('interval-high', survey.high_upper_below_5);

  const independent = data.intrusiveness.independent_web_ads;
  put('independent-n', independent.respondents.toLocaleString());
  put('independent-test-n', independent.holdout_n);
  put('independent-base', fixed(independent.baseline_mae));
  put('independent-model', fixed(independent.model_mae));
  put('independent-negative', fixed(independent.negative_mae));
  put('independent-negative-n', independent.negative_n);

  const vietnam = data.privacy_trust.vietnam;
  put('vietnam-rho', fixed(vietnam.trust_purchase_rho));
  put('vietnam-n', vietnam.respondents);
  put('vietnam-ci', interval(vietnam.trust_purchase_interval));
  const genz = data.privacy_trust.genz;
  put('genz-rho', fixed(genz.personalization_privacy_rho));
  put('genz-n', genz.respondents);
  put('genz-purchase', fixed(genz.personalization_purchase_rho));

  put('threshold-value', data.threshold.status);
  document.getElementById('dashboard-loading').hidden = true;
  document.getElementById('dashboard-content').hidden = false;
}

fetch('/api/research', {cache: 'no-store'})
  .then(async (response) => {
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Research results are unavailable.');
    render(data);
  })
  .catch((error) => {
    document.getElementById('dashboard-loading').hidden = true;
    const box = document.getElementById('dashboard-error');
    box.textContent = error.message || 'Research results are unavailable.';
    box.hidden = false;
  });
