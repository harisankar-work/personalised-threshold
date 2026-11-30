# Kiwadoi | The Personalization Threshold

**When does more personalized advertising stop being useful and start feeling intrusive?**

Kiwadoi is a marketer-facing academic project (49-C, AMLBT, Goa Institute of Management). It combines survey-based advertising research, machine learning and a practical comparison of personalization options subject to campaign constraints.

[**Open the live application**](https://kiwadoi.vercel.app/) · [Research evidence](https://kiwadoi.vercel.app/research) · [Reproduce the results](49C_FINAL_REPRODUCIBILITY.md) · [Faculty feedback resolution](49C_FINAL_FACULTY_FEEDBACK_RESOLUTION.md)

## 1. Research at a glance

| Study coverage | Count |
| --- | ---: |
| Respondent records supplied | 150 |
| Respondents retained after quality checks | 148 |
| Retained ad evaluations | 740 |
| Advertisement variants | 25 |
| Creative families | 5 |

Each retained respondent rated all five personalization conditions, with a different product/creative family at each condition. Across the panel, every creative family covers every condition. The study uses disclosed mock shopping advertisements; the collection provenance is reported by the project team and has not been independently verified.

### Main findings

- **Browsing history (L2):** relevance is 0.55 points higher than generic advertising (95% CI 0.27–0.83), with 1.76 points greater intrusion (1.52–2.01).
- **Combined targeting (L4):** intrusion is 3.29 points higher (3.07–3.52) and discomfort is 2.96 points higher (2.72–3.20), without a clear relevance gain.
- **Consumer variation:** 68 respondents showed one high-intrusion crossing, 64 showed none and 16 had non-monotonic high-intrusion patterns in the observed session.
- **Machine learning:** consumer-conditioned Ridge relevance MAE is 0.729 versus 0.985 for the condition-only baseline, a 26% reduction under joint respondent- and creative-family-disjoint internal validation.

![Intrusion, discomfort and relevance by personalization condition, with uncertainty intervals](research/figures/01-condition-ratings.png)

These are within-study comparisons. They do not establish verified randomized causal effects or a permanent personal threshold.

## 2. Five personalization options

| Level | Targeting mechanism | Intrusion / 7 | Discomfort / 7 | Relevance / 7 | High intrusion | High discomfort |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| L0 | Generic | 2.18 | 1.94 | 4.57 | 0/148 | 0/148 |
| L1 | Approximate city | 2.98 | 2.54 | 4.68 | 0/148 | 2/148 |
| L2 | Recent browsing | 3.94 | 3.37 | 5.13 | 20/148 | 7/148 |
| L3 | Purchase history | 4.45 | 3.73 | 4.79 | 32/148 | 13/148 |
| L4 | City, browsing and purchase | 5.47 | 4.90 | 4.56 | 75/148 | 54/148 |

Ratings are observed means on a 1–7 scale. High ratings are 6 or 7. Zero observed high ratings do not imply zero underlying risk. Intervals and family sensitivity are available in the [statistical report](49C_FINAL_STATISTICAL_ANALYSIS.md).

## 3. What the application does

| Page | Purpose | Evidence used |
| --- | --- | --- |
| [Campaign Planner](https://kiwadoi.vercel.app/) | Review copy, upload an English ad image, correct OCR and evaluate A–E strategy options, permission and budget | Observable privacy and pressure cues; declared campaign inputs |
| [Consumers & Segments](https://kiwadoi.vercel.app/simulation) | Compare L0–L4 and enter optional consumer/product preferences | Study population ratings, observed risk shares, conservative bounds and exploratory fitted Ridge relevance |
| [Research Evidence](https://kiwadoi.vercel.app/research) | Inspect study findings, predictive results, uncertainty and supporting studies | Separate aggregate research sources |

The comparison selects the least-complex eligible condition meeting declared rating/risk limits, available targeting data, permissions and budget, or explains why no option qualifies. Conditions are checked independently. The exploratory Ridge estimate informs the comparison display; campaign eligibility uses population bounds, including population relevance. Missing or unsupported questionnaire inputs return the observed relevance mean.

The creative score is a screening rubric, not a prediction of a consumer's reaction to an uploaded ad. The planner's A–E strategy options are separate from the study's five conditions. Break-even calculations use supplied costs and margins; they do not forecast conversion uplift or ROI.

## 4. Model evaluation and limitations

| Outcome | Condition-only MAE | Consumer-conditioned Ridge MAE |
| --- | ---: | ---: |
| Intrusion | 1.012 | 0.974 |
| Discomfort | 1.062 | 0.993 |
| Relevance | 0.985 | **0.729** |

| High-risk endpoint | Baseline Brier | Logistic Brier | Recall at 0.25 cutoff | Missed high ratings |
| --- | ---: | ---: | ---: | ---: |
| Intrusion | 0.1097 | 0.0968 | 70.1% | 38/127 |
| Discomfort | 0.0766 | 0.0646 | 57.9% | 32/76 |

Validation crosses five respondent folds with five creative-family folds, excluding both held-out people and held-out families from training. The fixed-effects analysis adjusts for respondent, creative family and presentation position, uses respondent-clustered uncertainty and Holm-adjusted comparisons. The protocol's planned ordinal mixed model was not fitted; the analysis treats ratings as scored points.

The high-risk classifiers are not used to approve individual targeting. Stable personal thresholds and independent prospective validation remain unsupported. The historical overlap replay is exploratory, and collection, assignment, instrument equivalence and model-freeze chronology are not independently established. Financial impact has not been measured. Earlier research datasets are analyzed separately, not pooled into the supplementary study.

## 5. Reproducibility and release

| Item | Reference |
| --- | --- |
| Verified application source checkpoint | [87363b2cf1dc4a8cf90c582f54487a48095efe58](https://github.com/harisankar-work/personalised-threshold/commit/87363b2cf1dc4a8cf90c582f54487a48095efe58) |
| Production deployment verified on 30 Nov 2026 | `dpl_9swyAAyyaceGCD5xz1L46fEp6Wbx` |
| Live application | [kiwadoi.vercel.app](https://kiwadoi.vercel.app/) |
| Research evidence reference | [b7a61be0372af9db191d1b5ca01985f8619732f7](https://github.com/harisankar-work/personalised-threshold/commit/b7a61be0372af9db191d1b5ca01985f8619732f7) |

GitHub main and the live Vercel source matched at the application checkpoint above. Later documentation commits may trigger a new deployment SHA. Use `git rev-parse HEAD` to record the exact checkout and compare application files with the checkpoint. Do not treat historical version numbers as the current live deployment.

### Run the application

Windows PowerShell with Python 3.14.6, Node.js 24 and npm. The hosted build selects Python 3.12. English OCR language data and the public model coefficients are included. No raw survey data, API keys, paid services or GitHub sign-in are required to launch the public application.

```powershell
git clone https://github.com/harisankar-work/personalised-threshold.git
cd personalised-threshold
git rev-parse HEAD
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pytest==9.0.3
npm.cmd ci
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe marketer_app.py --no-browser --port 8765
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/). For the exact verified application checkpoint, run `git checkout 87363b2cf1dc4a8cf90c582f54487a48095efe58` before installing dependencies.

Local image uploads support up to 10 MB; hosted uploads support up to 3 MB and are processed on Vercel. Avoid submitting private customer records. OCR is English text extraction, not visual-object recognition.

### Reproduce the research

1. Read the [reproduction guide](49C_FINAL_REPRODUCIBILITY.md) and [input schema and feature manifest](research/repeated/SCHEMA.md).
2. Obtain authorized copies of the four study CSVs from the project team. Store them outside the repository.
3. Install the pinned dependencies in [research/repeated/requirements.txt](research/repeated/requirements.txt) in a separate research environment.
4. Follow the guide to rerun the audit, adjusted statistics, fixed grouped evaluation, historical overlap replay, aggregate verification and figure generation.

The public package contains aggregate statistics, model coefficients, evaluation scripts, expected numerical tolerances and six figures in PNG/PDF. Participant records are restricted. The supplementary results were reproduced from a clean checkout with the pinned Anaconda environment; Windows Application Control prevented a fresh research environment from importing a pandas DLL. Older source-specific experiments were not all rerun. See the guide for access and reproduction gaps.

### Verification record

- PR [#14](https://github.com/harisankar-work/personalised-threshold/pull/14) reports 93 passing regression tests, 87 passing subtests and full-page local Chrome checks from 1920 px to 360 px.
- The same PR reports that 250 representative study decision responses matched the previous release exactly.
- The evidence package records successful signed-out cloning, clean-checkout numerical reproduction and regeneration of all 12 figure files. These are project verification results, not independent third-party scientific validation.

## 6. Research materials

| Resource | Contents |
| --- | --- |
| [Statistical analysis](49C_FINAL_STATISTICAL_ANALYSIS.md) | Adjusted contrasts, intervals, response heterogeneity, robustness and model results |
| [Faculty feedback resolution](49C_FINAL_FACULTY_FEEDBACK_RESOLUTION.md) | All seven V2 rubric criteria and remaining limitations |
| [Reproduction guide](49C_FINAL_REPRODUCIBILITY.md) | Exact commands, dependencies, source access and historical replay |
| [Aggregate evidence](49C_FINAL_RESEARCH_EVIDENCE.json) | Machine-readable research outputs |
| [Evaluation scripts](research/repeated/) | Audit, analysis, model evaluation, scenarios and figure generation |
| [Figures](research/figures/) | Publication-ready charts |
| [Historical validation](PHASE5_MODEL_VALIDATION_REPORT.md) | Earlier source-specific experiments, not current model metrics |

## 7. Project team and contributions

**Harisankar S — Core development, research modelling and release integration**

- Established the research codebase and marketer-facing application, including the creative-screening pipeline, campaign decision support and Vercel deployment architecture.
- Integrated the survey-derived L0–L4 comparison, fitted Ridge relevance model, population-risk bounds and evidence-aware recommendation workflow. [Hybrid model integration](https://github.com/harisankar-work/personalised-threshold/commit/8a2b8e632e425e024fa5ac37e296ee557c59561b)
- Developed and consolidated the statistical analysis, grouped model evaluation, research figures and reproducibility package. [PR #11](https://github.com/harisankar-work/personalised-threshold/pull/11)
- Maintained the repository, coordinated release integration and delivered the final research dashboard, responsive interface repairs and public application updates. [PR #12](https://github.com/harisankar-work/personalised-threshold/pull/12) · [PR #13](https://github.com/harisankar-work/personalised-threshold/pull/13) · [PR #14](https://github.com/harisankar-work/personalised-threshold/pull/14)

**Risaal K P — User experience, branding and research communication**

- Improved planner result clarity, mobile campaign-option cards, Kiwadoi branding and score guidance. [PR #5](https://github.com/harisankar-work/personalised-threshold/pull/5) · [PR #7](https://github.com/harisankar-work/personalised-threshold/pull/7)
- Enhanced onboarding, example-ad workflows, research takeaways, source-snapshot documentation and hosted-processing disclosures. [PR #3](https://github.com/harisankar-work/personalised-threshold/pull/3) · [PR #8](https://github.com/harisankar-work/personalised-threshold/pull/8) · [PR #9](https://github.com/harisankar-work/personalised-threshold/pull/9)

**Upamanyu M — OCR reliability, permission safeguards and regression testing**

- Improved hosted image review, editable OCR transcripts, error recovery and campaign permission consistency. [PR #1](https://github.com/harisankar-work/personalised-threshold/pull/1) · [PR #2](https://github.com/harisankar-work/personalised-threshold/pull/2)
- Enforced hosted upload limits and prevented stale recommendations after input or permission changes, with regression coverage. [PR #4](https://github.com/harisankar-work/personalised-threshold/pull/4) · [PR #6](https://github.com/harisankar-work/personalised-threshold/pull/6)

These contribution summaries describe the work documented in repository commits and pull requests. Kiwadoi remains a collaborative academic project; the order here does not specify manuscript authorship order.

## Licence and data use

Project-authored code is released under the [MIT License](LICENSE). Research datasets and third-party material retain their source-specific terms. Repository access does not grant permission to reuse restricted participant data.
