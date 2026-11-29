# 49-C final statistical evidence

The supplementary export contains 150 respondent records and 750 ad evaluations. Under the protocol, 11 single-check failures were retained and two double-check failures were excluded, leaving 148 people and 740 evaluations. Before exclusions each of 25 condition-by-family and condition-by-position cells had 30 records. All exposure keys joined, the ratings and high-risk flags passed validation, and each retained person contributed all five conditions. The source is user-reported. The supplied files and protocol do not independently verify recruitment, administered forms, consent documentation, allocation or model-freeze chronology. The comparisons below are associations within the supplied panel.

## Condition comparisons

The protocol prioritizes global intrusion and the L4–L0 contrast. Its ordinal mixed model was not run. The reproducible alternative treats the seven response categories as scored points and fits condition, family and presentation-position indicators with respondent fixed effects and respondent-clustered CR1 standard errors. This removes stable individual level differences without assuming a normally distributed random intercept. It conditions inference on the five observed families. It estimates mean-point differences, with no ordinal odds-ratio interpretation. The shortlist outcome uses the analogous linear probability model. Omnibus condition tests use four restrictions. Holm adjustment covers the four reference contrasts within each outcome. The intervals are pointwise 95% intervals. Non-intrusion endpoints, Pareto analysis, subgroup contrasts and sensitivity checks are secondary or exploratory.

| Condition | Intrusion mean | Discomfort mean | Relevance mean | High intrusion | High discomfort |
| --- | ---: | ---: | ---: | ---: | ---: |
| L0 generic | 2.18 | 1.94 | 4.57 | 0/148 | 0/148 |
| L1 city | 2.98 | 2.54 | 4.68 | 0/148 | 2/148 |
| L2 browsing | 3.94 | 3.37 | 5.13 | 20/148 | 7/148 |
| L3 purchase | 4.45 | 3.73 | 4.79 | 32/148 | 13/148 |
| L4 combined | 5.47 | 4.90 | 4.56 | 75/148 | 54/148 |

High means 6 or 7. The Wilson upper 95% limit is about 2.5% when zero of 148 are observed. Mean intervals, family ranges, model diagnostics and every individual condition contrast are in the aggregate JSON. Figure 01 plots the means and intervals.

| Adjusted contrast vs L0 | Intrusion | Discomfort | Relevance |
| --- | ---: | ---: | ---: |
| L1 | +0.80 [0.58, 1.02] | +0.60 [0.38, 0.81] | +0.10 [−0.22, 0.43] |
| L2 | +1.76 [1.52, 2.01] | +1.43 [1.19, 1.68] | +0.55 [0.27, 0.83] |
| L3 | +2.27 [2.03, 2.52] | +1.79 [1.56, 2.03] | +0.21 [−0.08, 0.51] |
| L4 | +3.29 [3.07, 3.52] | +2.96 [2.72, 3.20] | −0.01 [−0.31, 0.29] |

Every intrusion and discomfort contrast was supported after Holm adjustment (p < 0.001). For relevance only the L2–L0 contrast passed that correction (p = 0.00077). The JSON provides differences divided by the raw paired-difference SD as supplementary standardized effect sizes. L4–L0 acceptability decreased by 2.87 points [−3.09, −2.64], trust by 0.74 [−0.99, −0.49], and avoidance intention increased by 2.42 [2.16, 2.68]. The shortlist contrast was −6.0 percentage points [−18.3, 6.4], with omnibus p = 0.765. Shortlisting was a study action. It does not estimate conversion.

## Relevance–intrusion frontier

The sample-mean frontier retains L0, L1 and L2. L2 had the highest relevance and was less intrusive than L3 and L4. In 4,000 whole-person bootstrap draws, L0 and L2 remained on the frontier in 100%, L1 in 75.0%, L3 in 0.4% and L4 in 0%. The paired relevance advantage of L2 over L4 was 0.57 points [0.32, 0.83]. These exploratory, unadjusted frontier diagnostics are conditional on the five mock-ad families and two outcome definitions. They do not rank profitability or establish a universal policy. Figure 02 shows marginal mean intervals. It does not display a joint confidence region.

## Response heterogeneity and measurement

At cutoff 6, intrusion profiles comprised 68 single crossings, 64 without a high rating and 16 non-monotonic high-risk sets. Among single crossings, 10 first crossed at L2, 14 at L3 and 44 at L4. Sixteen binary reversals compare with 80 people who showed any raw decrease and 23 who showed a drop of at least two points. Discomfort had 50 single crossings, 93 without a high rating and five non-monotonic high-risk sets. At cutoff 5 the intrusion counts changed to 105 single, 23 none, 19 non-monotonic and one high throughout. The corresponding discomfort counts were 78, 49, 20 and one. Each person saw a different creative family for each condition in one session. Neither a crossing nor a reversal demonstrates a stable trait.

The exploratory any-high intrusion share was 34.1 percentage points higher for privacy-concern ratings 5–7 than for 1–4 (person-bootstrap interval 18.8–49.9 points). The difference by mean interest ≥4 was −0.7 points [−17.1, 15.8]. These unadjusted associations can reflect other differences and do not define validated segments. The JSON reports common condition sets with rare patterns pooled and includes parallel discomfort estimates.

The adapted global/interference/distraction short composite had within-person alpha 0.931 [0.922, 0.939] under whole-person resampling. After respondent and condition centering, the global item correlated 0.72 with interference, 0.65 with distraction, 0.37 with discomfort, 0.35 with surveillance and 0.52 with avoidance. The centered correlations are descriptive and residualize condition means only. Common method variance and treatment-driven covariance remain plausible. The primary endpoint remains the global intrusion item. The three-item composite does not inherit the validation of the full instrument. [Li, Edwards and Lee scale development](https://doi.org/10.1080/00913367.2002.10673665)

## Sensitivity

For L4–L0, keeping both failed sessions gave +3.30 intrusion and +2.99 discomfort. Adjusting for the previous condition gave +3.30 and +3.00. Restricting to the first ad gave +2.93 [2.33, 3.53] and +2.57 [1.88, 3.26]. Leaving out each family in turn gave intrusion differences from 3.15 to 3.40 and discomfort differences from 2.91 to 3.07. No family exclusion moved the L4–L0 relevance estimate beyond ±0.06. The JSON also includes presentation-position and carryover coefficients, complete first-exposure contrasts, subgroup uncertainty and the cutoff-5 analysis. These checks reduce sensitivity to single design choices within this sample. They cannot confirm actual randomized assignment, remove selective recruitment, or generalize to unseen markets.

## Predictive evidence and abstention

The fixed out-of-fold pipeline reproduced the existing model results without changing the deployed model. The joint evaluation crosses five respondent folds with five held-out creative families. Each test intersection contains 29–30 exposures, and its training complement excludes all matching people and families (472–476 exposures). This is internal validation. Respondent-only holds out people with shared families. Family-only holds out creatives with shared people. Full-profile measures use respondent-only splits.

| Rating | Baseline MAE / RMSE | Additive Ridge MAE / RMSE | MAE gain [95% respondent bootstrap] |
| --- | ---: | ---: | ---: |
| Intrusion | 1.012 / 1.244 | 0.974 / 1.180 | 0.038 [0.001, 0.076] |
| Discomfort | 1.062 / 1.310 | 0.993 / 1.224 | 0.069 [0.019, 0.117] |
| Relevance | 0.985 / 1.210 | 0.729 / 0.909 | 0.256 [0.212, 0.297] |

Relevance MAE was 26.0% lower. Ridge predictions underpredicted observed ratings ≥6 by 1.30 intrusion points and 1.67 discomfort points on average. The best-supported deployment use is an exploratory relevance estimate, with population fallback. Individual prediction intervals and domain transfer remain unverified.

| High outcome | Baseline / logistic Brier | Recall [95% person bootstrap] | Precision / specificity | ROC-AUC / PR-AUC | TN / FP / FN / TP | Calibration intercept / slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Intrusion | 0.1097 / 0.0968 | 70.1% [62.7%, 77.4%] | 47.6% / 84.0% | 0.880 / 0.617 | 515 / 98 / 38 / 89 | 0.166 / 1.151 |
| Discomfort | 0.0766 / 0.0646 | 57.9% [47.8%, 68.5%] | 46.8% / 92.5% | 0.885 / 0.568 | 614 / 50 / 32 / 44 | 0.156 / 1.080 |

The scores use any fixed cutoff only where applicable. Confusion metrics use 0.25. Retrospective recall at FPR ≤25% was 82.7% vs 71.7% for intrusion and 86.8% vs 76.3% for discomfort. These ROC comparisons do not validate an operating point. Figure 04 labels reliability-bin counts. One family reversed the intrusion Brier gain. High-discomfort ratings occurred in 55 distinct people and accounted for 76 evaluations. The fixed model missed 32 of those evaluations. Exact condition-set matches were 30.4% versus 29.7% for intrusion and 52.7% versus 25.7% for discomfort. Individual clearance coverage is zero by policy. Exploratory campaign option coverage in the scenarios is a different quantity.

Frozen historical population lookup replay evaluated 444/740 rows under descriptor-overlap conditions L0, L2 and L3. The three historical rating MAEs were 0.977, 0.995 and 1.133. The cutoff-5 Brier scores were 0.1734 and 0.1377. L1/L4 sources differ, questionnaire and disclosure equivalence are incomplete and freeze chronology remains unverified. This is partial historical replay. Genuine prospective validation has not been completed.

## Business contribution and claim boundaries

The unchanged deployed rule chose each of L0–L4 when earlier options failed the explicitly hypothetical cost constraints and the chosen option met the remaining bounds. It abstained when the high-risk limit was zero, a required permission was unknown, headroom was insufficient, or a risk limit was missing. A bounded risk-budget grid shows decisions conditional on fixed illustrative costs and permissions. The planner's break-even arithmetic is separate and uses the ceiling of incremental cost divided by the supplied contribution margin. The example uses 400 units of headroom and a margin of 30. Actual incremental conversions, revenue and ROI were not measured.

Prior work develops intrusion measures, studies reactance to personalized email and manipulates location-targeting specificity and disclosure. 49-C contributes the specific combination of five mocked ad mechanisms in one respondent panel, quantified relevance–intrusion trade-offs and reversals, joint internal holdouts, and a working permission- and budget-aware comparison with abstention. Its creative scoring remains a separate observable-cue rubric. No historical respondents were pooled. [Li, Edwards and Lee](https://doi.org/10.1080/00913367.2002.10673665) · [White et al.](https://doi.org/10.1007/s11002-007-9027-9) · [Verenkotte and Spann](https://doi.org/10.1080/00218499.2026.2709216)
