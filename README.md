# Kiwadoi · The Personalization Threshold

49-C is a marketer-facing academic web app. Screen ad copy or an image, compare five personalization mechanisms, and check campaign options against declared permissions, costs and budget. [Open Kiwadoi](https://kiwadoi.vercel.app/)

The frozen hybrid runtime is commit [8a2b8e6](https://github.com/harisankar-work/personalised-threshold/commit/8a2b8e632e425e024fa5ac37e296ee557c59561b). Later evidence-only changes can produce a new deployment SHA while serving the same runtime files. See the [reproduction guide](49C_FINAL_REPRODUCIBILITY.md) for the release relationship, data access and exact commands.

## Project team

- **Harisankar S** — repository owner.
- **Upamanyu M** — project collaborator. Improved hosted OCR, transcript correction, campaign permission checks and regression tests. [PR #1](https://github.com/harisankar-work/personalised-threshold/pull/1)
- **Risaal K P** — project collaborator. Refined planner results and mobile options and updated branding and the score guide. [PR #5](https://github.com/harisankar-work/personalised-threshold/pull/5) · [PR #7](https://github.com/harisankar-work/personalised-threshold/pull/7)

## Run locally

Windows PowerShell with Python 3.14.6, Node.js 24 and npm. The hosted build selects Python 3.12. English language data is included. GitHub sign-in, API keys and paid services are unnecessary to run the public app.

```powershell
git clone https://github.com/harisankar-work/personalised-threshold.git
cd personalised-threshold
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pytest==9.0.3
npm.cmd ci
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe marketer_app.py --no-browser --port 8765
```

Open [localhost](http://127.0.0.1:8765/). To run the frozen app snapshot specifically, check out the runtime SHA before installation. Research scripts are available on the evidence release. Use a separate research environment for their pinned dependencies.

## Use and interpret the app

1. In **Campaign planner**, paste an ad or upload an English creative image. Review the matched privacy and pressure cues. Correct the OCR transcript before reanalysis as needed. The score is a screening rubric for visible cues. Local uploads support up to 10 MB, and hosted uploads up to 3 MB. Avoid submitting private customer records.
2. In **Consumers & segments**, the study comparison opens by default. L0 is generic, L1 uses approximate city, L2 recent browsing, L3 purchase history, and L4 combines city, browsing and purchase data.
3. Observed intrusion and discomfort summaries come from 148 retained respondents rating five ads each. High shares count ratings of 6 or 7. The optional questionnaire drives exploratory Ridge relevance estimates, with observed population relevance as fallback.
4. The comparison selects the least-complex condition meeting the declared population bounds, permissions and cost limits or abstains with an explanation. The campaign planner has a separate A–E strategy workflow. Costs and break-even use declared figures, and the app does not estimate actual ROI.
5. Choose **Synthetic demo** for fictional segments and simulated outcomes. **Research evidence** presents earlier source-specific findings. The scientific status of an individual threshold is `insufficient_evidence`.

Survey provenance is user-reported and has not been independently verified. The data support a bounded comparison of the five study conditions. The individual risk models missed high ratings under grouped internal validation and are not used to clear targeting.

## Research evidence

- [Final statistical analysis](49C_FINAL_STATISTICAL_ANALYSIS.md)
- [Faculty feedback resolution](49C_FINAL_FACULTY_FEEDBACK_RESOLUTION.md)
- [Reproduction guide and data access](49C_FINAL_REPRODUCIBILITY.md)
- [Machine-readable aggregate findings](49C_FINAL_RESEARCH_EVIDENCE.json)
- [Figures](research/figures)

The historical [completion report](49C_FINAL_PROJECT_REPORT.md), [model documentation](MODEL_README.md) and [Phase 5 validation](PHASE5_MODEL_VALIDATION_REPORT.md) describe earlier snapshots. Their numbers apply to those specific tasks and datasets.

## Licence

Project-authored code is under the [MIT License](LICENSE). Research datasets and third-party materials keep their source-specific terms. Restricted survey exports are excluded from Git and Vercel.
