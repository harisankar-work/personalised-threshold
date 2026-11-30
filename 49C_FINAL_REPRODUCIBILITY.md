# 49-C reproduction guide

## Version and scope

The model and decision-rule checkpoint is `8a2b8e632e425e024fa5ac37e296ee557c59561b`. The public research evidence package was merged at `b7a61be0372af9db191d1b5ca01985f8619732f7`. The subsequent layout and public-interface repairs culminated in application checkpoint [`87363b2`](https://github.com/harisankar-work/personalised-threshold/commit/87363b2cf1dc4a8cf90c582f54487a48095efe58), verified on 30 November 2026 as the source of production deployment `dpl_9swyAAyyaceGCD5xz1L46fEp6Wbx`. These later repairs changed runtime presentation and retired the former demonstration route; they did not change the published study artifact or decision rules. [PR #14](https://github.com/harisankar-work/personalised-threshold/pull/14) reports 250 matching representative decision responses, 93 passing regression tests and 87 passing subtests. The deployment ID is a dated checkpoint, not a claim that later documentation commits cannot trigger a rebuild. Identify the exact checkout with `git rev-parse HEAD`; compare its runtime paths against `87363b2` and check the current Vercel production source SHA against GitHub main.

See the [README](README.md) for signed-out app installation and smoke testing. These are software checks using public aggregate assets and fictional test inputs. Running the research scripts below against an authorized copy checks numerical reproduction. Neither is an independent validation of participant collection.

## Supplementary study reproduction

Use the [input schema and feature manifest](research/repeated/SCHEMA.md). Obtain the four original CSVs through the project team and hold them outside the repo. The team reports participant provenance and confirmed permission to release aggregates and fitted coefficients. The original form exports, assignment issuance, finalized terms and original model freeze are independently unverified. The known generated practice workbooks are distinct and are ineligible as input.

Use the public evidence checkout and Python 3.14.6 in PowerShell. The research dependencies are isolated from the application pins. Change the input directory to the authorized location.

```powershell
python -m venv .venv-research
$py = ".\.venv-research\Scripts\python.exe"
& $py -m pip install -r research/repeated/requirements.txt
$data = "C:\path\to\authorized-csvs"
$out = Join-Path $env:TEMP "kiwadoi-49c-reproduction"
New-Item -ItemType Directory -Force $out | Out-Null
$env:OPENBLAS_NUM_THREADS = "1"

& $py research/repeated/analyze.py --data-dir "$data" --output "$out/stats.json"
& $py research/repeated/evaluate_grouped.py --data-dir "$data" --output "$out/grouped.json"

git show f0f3ed723e38165c65e166ed26e2b3d4b38f8826:results/primary287_population_v2.json |
  Set-Content -Encoding utf8 "$out/historical-source.json"
& $py research/repeated/evaluate_frozen.py --data-dir "$data" --historical-artifact "$out/historical-source.json" --output "$out/frozen.json"

& $py research/repeated/assemble.py --statistics "$out/stats.json" --grouped "$out/grouped.json" --frozen "$out/frozen.json" --output "$out/evidence.json"
& $py research/repeated/verify.py "$out/evidence.json" 49C_FINAL_RESEARCH_EVIDENCE.json
& $py research/repeated/figures.py --evidence "$out/evidence.json" --output-dir "$out/figures"
```

Use a non-shallow clone or explicitly fetch the historical source SHA for `git show`. The historical artifact is a versioned aggregate lookup. Commands create separate temporary outputs and read source tables without modifying them. The original and fixed grouped analysis emit no respondent keys or row predictions. Fixed validation reruns the earlier fold fits for reproduction and calibration binning. It does not search hyperparameters, select thresholds or refit the shipped Ridge model.

| Empirical table or figure | Reproduction source | Expected check |
| --- | --- | --- |
| Intake, means, CIs and high counts, figures 01–03 | audit.py and analyze.py | 148 retained, 740 observations; L4 intrusion 5.4662; 68/64/16 cutoff-6 intrusion patterns |
| Adjusted comparisons, sensitivity and measurement | analyze.py | Adjusted L4–L0 intrusion +3.2933 and discomfort +2.9607; within-person alpha 0.9314 |
| Grouped MAE, risk, profiles and calibration, figures 04–05 | evaluate_grouped.py | Joint relevance MAE 0.7288; 38 intrusion and 32 discomfort misses; fixed 0.25 cutoff |
| Historical descriptor replay | evaluate_frozen.py | 444/740 supported descriptor rows and no verified exact compatibility |
| Business scenarios and figure 06 | assemble.py invokes scenarios.py and the frozen runtime | L0 through L4 and four abstention cases, 400 hypothetical budget headroom |
| Complete reference and figures | assemble.py, verify.py, figures.py | Exact schema, counts and decisions. Floating values rtol 1e-6 and atol 1e-8. Graphical contents should match, while renderer and font differences can change bytes. |

Figures are exported as 400 DPI PNG and vector PDF for manuscript use. The [statistics report](49C_FINAL_STATISTICAL_ANALYSIS.md) defines intervals, significance tests, screening boundaries and limitations.

## Historical evidence and access

Historical tables below are source-specific. Their saved aggregates are publicly inspectable. This clean replay did not rerun the historical development workspace. To recover an entry point, use `git show ab7a53f576056fce1e7296c5fb99365493be04bb:SCRIPT` from a full clone and save only that script in a scratch workspace with writable `results` and `models` folders. Recover any imported sibling scripts at the same ref. Do not export the archived source data wholesale. Use the official source under its terms and the expected paths below. Prior replay used exact historical local archives and stricter tolerances. A newer file or an unavailable archive may prevent an exact match.

| Published evidence | Original entry point and authorized input | Status |
| --- | --- | --- |
| UPAD interaction audit and baseline | `analysis.py` with original UPAD interaction, profile and ad export tables and recorded repair rules. See [Phase 5 validation](PHASE5_MODEL_VALIDATION_REPORT.md) and the [Zenodo source](https://zenodo.org/records/15717451). | Saved baseline available. Full historical data preparation and source hashes were not reverified. |
| Romano–Han V1/V2/V3 and Gen Z | Run `python survey_phase_v1.py`, `python survey_phase_v2.py`, and `python survey_phase_v3_uncertainty.py` with the original SAV and XLSX in a folder named `try these dataset`. Install historical SAV and XLSX readers as needed. [Romano–Han](https://data.mendeley.com/datasets/zcp5httw5c/1) · [Gen Z](https://data.mendeley.com/datasets/czgx8b793m/1) | Original fixed experiments documented in Phase 5. No equivalence to supplementary rating tasks. |
| Consumer group distributions | `python phase7_segmentation.py --output results/phase7_segmentation_v1.json` using the same SAV and XLSX. | Saved aggregate available. Descriptive cohorts. |
| Criteo visit/uplift | Place the licensed raw archive at `secondary_data/criteo-uplift/criteo-research-uplift-v2.1.csv.gz`. Run `python criteo_uplift_prepare.py`, `python criteo_visit_uplift.py --split feature-group` and `python criteo_uplift_validation.py` in the isolated historical workspace. [Dataset](https://huggingface.co/datasets/criteo/criteo-uplift) | Requires original archive and source preparation. Visit benchmark only. |
| Ad blockers | `python ad_blockers_intrusion_v1.py` with `secondary_data/research_candidates/redondo_aznar_ad_blockers_2018.xlsx`. [Dataset](https://data.mendeley.com/datasets/89nk3kp8tg/1) | Saved aggregate available. Questionnaire outcome. |
| Vietnam privacy and trust | `python vietnam_privacy_trust_v1.py`. See its SOURCE constant for exact filename and directory. [Dataset](https://data.mendeley.com/datasets/2x8xnfbsfd/2) | Saved resampled associations. No intrusion target. |
| Location specificity and transparency | Use the supplied [Verenkotte–Spann article and replication](https://doi.org/10.1080/00218499.2026.2709216), with local authorized source workbooks and `location_condition_research_v1.py` from the internal research workspace. | [Source audit and prior evaluation](CORE_DATASET_RESOLUTION_AND_MODEL_RESULTS.md). Restricted scripts or source artifacts may be needed. |
| Original 287-person survey | Source access through the project team. The aggregate lookup can be extracted at the historical commit above. Full raw-data evaluation and instrument administration remain restricted. | Descriptor-only reproduction in this package. |
| Synthetic demonstration | Freely available fitted demo and source under `synthetic_demo/`. | Software and simulation; generated responses are separate from survey evidence. |

Earlier case-level research data and development records are not part of this package. See [Phase 5](PHASE5_MODEL_VALIDATION_REPORT.md) for its named replay entry points and documented limitations.

## Historical clean-checkout verification (research package)

The scientific package was checked from a fresh checkout at `c58c85095609cd9ca8ebc308e3f5e23acc4509ef`. A later documentation-only commit records this verification. Its code, data-derived outputs and figures are identical to that checkout.

| Check | Actual result |
| --- | --- |
| Runtime comparison | Zero changes to the Vercel build config, application, web assets, runtime dependencies, application models or served results relative to `8a2b8e6`. |
| Fresh app environment | Python 3.14.6, pip-installed app requirements with NumPy 2.3.5, pandas 3.0.1 and Pillow 12.3.0. Node 24.22.1 and npm 11.19.1. `npm ci` installed the locked Node dependencies. |
| Regression and local Chrome | `python -m pytest -q` gave 90 passing tests and 79 passing subtests. Local Chrome verified the default comparison, model inference and fallback, permission and budget decisions, fictional simulation, mobile layout, planner, OCR correction and restricted-path denial. |
| Clean research dependency installation | All pinned dependencies installed. Windows Application Control blocked one pandas DLL when importing it from the new environment. |
| Clean checkout research rerun | The same commands succeeded using the existing Anaconda Python 3.14.6 installation with the pinned research versions in a fresh checkout. The aggregate reference matched within the documented tolerance and all 12 figure files regenerated. |
| Source preservation and publication | The analysis rechecked source inputs by hash before and after reading. The staged path set includes only documentation, permitted aggregate results, scripts, dependency pins and aggregate figures. |

This was a reproduction by the project assistant on the existing Windows host, before the subsequent public-interface repairs. The test counts and workflow descriptions in this table refer to that historical research-package checkout, not the current public interface. The original historical experiments were not all rerun as part of this verification.
