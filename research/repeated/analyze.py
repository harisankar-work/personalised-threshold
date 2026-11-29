"""Fixed repeated-measures analysis and aggregate-only exports."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from audit import LEVELS, OUTCOMES, load

SEED = 49302
BOOT = 4000
RISK = ["intrusiveness_score", "discomfort_score"]
ITEMS = ["intrusiveness_score", "intrusion_interfering", "intrusion_distracting"]
ROOT = Path(__file__).resolve().parents[2]


def fit(data, outcome, within=True, carryover=False):
    terms = ["personalization_level", "creative_family_id", "presentation_order"]
    if data.presentation_order.nunique() == 1:
        terms.remove("presentation_order")
    x = pd.get_dummies(data[terms].astype(str), drop_first=True, dtype=float)
    if carryover:
        for code in LEVELS[1:]:
            x["previous_"+code] = data.previous.eq(code).astype(float)
    y = data[outcome].astype(float)
    group = data.respondent_id
    n_groups = group.nunique()
    if within:
        x = x - x.groupby(group).transform("mean")
        y = y - y.groupby(group).transform("mean")
    else:
        x.insert(0,"intercept",1.)
    matrix = x.to_numpy()
    beta, *_ = np.linalg.lstsq(matrix,y,rcond=None)
    errors = y.to_numpy() - matrix@beta
    weighted = matrix*errors[:,None]
    u = pd.DataFrame(weighted,index=data.index).groupby(group).sum().to_numpy()
    inv = np.linalg.pinv(matrix.T@matrix)
    rank = np.linalg.matrix_rank(matrix)
    assert rank == matrix.shape[1]
    n = len(data)
    df = n_groups-1
    residual_df = n-rank-(n_groups if within else 0)
    cov = (inv@(u.T@u)@inv) * n_groups/df * (n-1)/residual_df
    critical = stats.t.ppf(.975,df)
    if within:
        # Paired standardization uses the SD of unadjusted within-person differences.
        wide = data.pivot(index="respondent_id",columns="personalization_level",values=outcome)
    comparisons = {}
    indexes = [x.columns.get_loc("personalization_level_"+k) for k in LEVELS[1:]]
    for k,i in zip(LEVELS[1:],indexes):
        se = float(np.sqrt(max(0,cov[i,i])))
        effect = float(beta[i])
        paired_sd = float((wide[k]-wide["A"]).std(ddof=1)) if within else 0
        comparisons[k] = {"difference_vs_A":effect,"ci95":[effect-critical*se,effect+critical*se],
                          "p":float(2*stats.t.sf(abs(effect/se),df)) if se else None,
                          "paired_standardized_difference":effect/paired_sd if paired_sd else None}
    valid = [r for r in comparisons.values() if r["p"] is not None]
    if valid:
        for row,p in zip(valid,multipletests([r["p"] for r in valid],method="holm")[1]):
            row["p_holm_within_outcome"]=float(p)
    b = beta[indexes]
    joint_cov = cov[np.ix_(indexes,indexes)]
    f = float(b@np.linalg.pinv(joint_cov)@b/len(indexes))
    order = {}
    for name in x.columns:
        if name.startswith(("presentation_order_", "previous_")):
            i = x.columns.get_loc(name)
            half = critical * np.sqrt(max(0,cov[i,i]))
            order[name] = {"estimate":float(beta[i]),"ci95":[float(beta[i]-half),float(beta[i]+half)]}
    return {"n_exposures":n,"n_respondents":n_groups,"condition_joint_p":float(stats.f.sf(f,len(indexes),df)),
            "order_and_carryover_effects":order,
            "comparisons":comparisons}


def categorize(high):
    if high.all(): return "high_throughout"
    if not high.any(): return "none"
    if np.all(np.diff(high.astype(int))>=0): return "single"
    return "non_monotonic"


def profile(data, outcome, cutoff, draws):
    wide = data.pivot(index="respondent_id",columns="personalization_level",values=outcome).to_numpy()
    high = wide >= cutoff
    labels = np.array(list(map(categorize,high)))
    first = Counter(LEVELS[row.argmax()] for row in high[labels=="single"])
    combinations = Counter("".join(l for l,v in zip(LEVELS,row) if v) or "none" for row in high)
    # Publish common combinations and one pooled remainder.
    common = {k:int(v) for k,v in combinations.items() if v>=5}
    common["rare_patterns_pooled"] = sum(v for v in combinations.values() if v<5)
    traits = data.groupby("respondent_id").agg(privacy=("privacy_concern","first"),
                                                product_interest=("product_interest","mean"))
    privacy = traits.privacy.to_numpy()>=5
    interested = traits.product_interest.to_numpy()>=4
    associations = {}
    for name,groups in [("privacy_5_to_7",privacy),("mean_interest_at_least_4",interested)]:
        # Difference in any-high risk retains useful counts without fine-grained cross-tabs.
        event = high.any(axis=1)
        delta = event[groups].mean()-event[~groups].mean()
        sampled, outcome_sample = groups[draws], event[draws]
        boot = ((sampled & outcome_sample).sum(axis=1)/sampled.sum(axis=1)
                - (~sampled & outcome_sample).sum(axis=1)/(~sampled).sum(axis=1))
        associations[name] = {"n_high_group":int(groups.sum()),"any_high_share_difference":float(delta),
                              "ci95":np.quantile(boot,[.025,.975]).tolist()}
    return {"n":len(wide),"patterns":dict(Counter(labels.tolist())),
            "first_single_crossing":dict(first),"high_condition_sets":common,
            "raw_rating_any_drop":int((np.diff(wide)<0).any(axis=1).sum()),
            "raw_rating_drop_ge2":int((np.diff(wide)<=-2).any(axis=1).sum()),
            "exploratory_associations":associations}


def composite(data, draws):
    fields = ITEMS+["discomfort_score","surveillance_score","avoidance_intent"]
    ordered = data.sort_values(["respondent_id","personalization_level"])
    panel = ordered[fields].to_numpy().reshape(len(draws[0]),5,len(fields)).astype(float)
    centered = panel-panel.mean(axis=1,keepdims=True)
    within = centered.reshape(-1,len(fields))
    def alpha(values):
        variances = values.var(axis=-2,ddof=1)
        return 1.5*(1-variances.sum(axis=-1)/values.sum(axis=-1).var(axis=-1,ddof=1))
    alpha_est = float(alpha(within[:,:3]))
    boot = alpha(centered[draws,:,:3].reshape(len(draws),-1,3))
    residual = data[fields].astype(float)-data.groupby("respondent_id")[fields].transform("mean")
    residual -= residual.groupby(data.personalization_level).transform("mean")
    matrix = np.corrcoef(within.T)
    secondary = np.corrcoef(residual.to_numpy().T)
    return {"item_counts": {key:{str(v):int((data[key]==v).sum()) for v in range(1,8)} for key in ITEMS},
            "fields":fields,"within_person_correlation":matrix.tolist(),
            "within_person_and_condition_centered_correlation":secondary.tolist(),
            "within_person_alpha":alpha_est,"alpha_respondent_bootstrap_95":np.quantile(boot,[.025,.975]).tolist(),
            "composite_formula_max_absolute_export_rounding_delta":float(
                (data[ITEMS].mean(axis=1)-data.intrusiveness_composite).abs().max())}


def pareto(data, draws):
    within = data.pivot(index="respondent_id",columns="personalization_level",
                        values=["intrusiveness_score","relevance_score"])
    ratings = within.to_numpy().reshape(len(within),2,5)
    means = ratings.mean(axis=0)
    samples = ratings[draws].mean(axis=1)
    def dominated(x):
        d = (x[...,0,:,None]<=x[...,0,None,:]) & (x[...,1,:,None]>=x[...,1,None,:])
        strict = (x[...,0,:,None]<x[...,0,None,:]) | (x[...,1,:,None]>x[...,1,None,:])
        return (d & strict).any(axis=-2)
    return {"frontier":[k for k,b in zip(LEVELS,dominated(means)) if not b],
            "frontier_bootstrap_fraction":dict(zip(LEVELS,(1-dominated(samples).mean(axis=0)).tolist())),
            "paired_relevance_differences":{
                f"{a}_vs_{b}":{"difference":float(means[1,i]-means[1,j]),
                               "ci95":np.quantile(samples[:,1,i]-samples[:,1,j],[.025,.975]).tolist()}
                for (i,a),(j,b) in combinations(enumerate(LEVELS),2)}}


def run(data_dir):
    all_rows,audit = load(data_dir)
    data = all_rows.loc[~all_rows.excluded].copy()
    for d in (data,all_rows):
        d.sort_values(["respondent_id","presentation_order"],inplace=True)
        d["previous"] = d.groupby("respondent_id").personalization_level.shift().fillna("first")
    draws = np.random.default_rng(SEED).integers(148,size=(BOOT,148))
    artifact = json.loads((ROOT/"results/repeated_evidence_v1.json").read_text())
    release_levels=dict(zip(LEVELS,artifact["levels"]))
    for level,group in data.groupby("personalization_level"):
        for key,rating in zip(("intrusion","discomfort","relevance"),OUTCOMES[:3]):
            assert abs(group[rating].mean()-release_levels[level][key]["mean"]) < 1e-10
    primary = {k:fit(data,k) for k in OUTCOMES}
    sensitivity = {}
    for key in OUTCOMES[:3]:
        sensitivity[key]={
            "including_double_failures":fit(all_rows,key),
            "first_only":fit(data.loc[data.presentation_order.eq(1)],key,within=False),
            "previous_condition_adjusted":fit(data,key,carryover=True),
            "leave_one_family_differences":{
                family:{level:val["difference_vs_A"] for level,val in fit(data.loc[data.creative_family_id.ne(family)],key)["comparisons"].items()}
                for family in sorted(data.creative_family_id.unique())}}
    observed = {k:{str(c):profile(data,k,c,draws) for c in (5,6)} for k in RISK}
    assert observed[RISK[0]]["6"]["patterns"] == {"single":68,"none":64,"non_monotonic":16}
    return {"audit":audit,"bootstrap":{"draws":BOOT,"seed":SEED,"unit":"respondent"},
            "study_estimates":release_levels,"adjusted_contrasts":primary,"pareto":pareto(data,draws),
            "profiles":observed,"measurement":composite(data,draws),"sensitivity":sensitivity,
            "additional_outcome_means":{k:{code:float(group[k].mean()) for code,group in data.groupby("personalization_level")}
                                        for k in OUTCOMES[3:]}}


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--data-dir",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(run(args.data_dir),indent=2,allow_nan=False)+"\n",encoding="utf-8")
