"""Fixed-model grouped validation. Artifacts contain aggregates only."""
import json
from pathlib import Path
import argparse

import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (average_precision_score, balanced_accuracy_score, confusion_matrix,
                             f1_score, r2_score, roc_auc_score, roc_curve)
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from audit import load

SEED = 49302
BASE = ['privacy_concern', 'personalization_preference', 'data_sharing_willingness']
PRODUCT = ['product_interest', 'product_involvement']
TARGETS = ('intrusiveness_score', 'discomfort_score', 'relevance_score', 'high_intrusion', 'high_discomfort')
RISK_CUT = .25
MIN_RECALL = .90
MIN_SPECIFICITY = .50

parser = argparse.ArgumentParser()
parser.add_argument("--data-dir",type=Path,required=True)
parser.add_argument("--output",type=Path,required=True)
args = parser.parse_args()
data, _ = load(args.data_dir)
data = data.loc[~data.excluded].reset_index(drop=True)
person = data.respondent_id.to_numpy()
family = data.creative_family_id.to_numpy()
condition = data.personalization_level.to_numpy()
conditions = sorted(set(condition))
families = sorted(set(family))
people_indices = [np.flatnonzero(person==r) for r in sorted(set(person))]
panels_index = np.array([idx[np.argsort(condition[idx])] for idx in people_indices])
assert panels_index.shape == (148,5)
rng = np.random.default_rng(SEED)
bootstrap = rng.integers(len(panels_index), size=(2000,len(panels_index)))
levels = np.column_stack([condition==c for c in conditions[1:]]).astype(float)
consumer = data[BASE+PRODUCT].to_numpy(dtype=float)-4
assert np.all(abs(consumer) <= 3)
matrices = {
    'consumer_only': consumer,
    'additive': np.column_stack([levels,consumer]),
    'interaction': np.column_stack([levels,consumer,
        np.einsum('ij,ik->ijk',levels,consumer[:,:3]).reshape(len(data),-1)]),
}
person_splits = list(GroupKFold(5, shuffle=True, random_state=SEED).split(data,groups=person))
family_splits = [(np.flatnonzero(family!=f),np.flatnonzero(family==f)) for f in families]
joint = [(tr[family[tr]!=f],te[family[te]==f]) for tr,te in person_splits for f in families]
splits = {'person_disjoint':person_splits,'family_disjoint':family_splits,'joint_disjoint':joint}
for design,folds in splits.items():
    assert np.array_equal(np.sort(np.concatenate([te for _,te in folds])),np.arange(len(data)))
    for tr,te in folds:
        assert set(condition[te])==set(conditions) and set(condition[tr])==set(conditions)
        if design != 'family_disjoint':
            assert set(person[tr]).isdisjoint(person[te])
        if design != 'person_disjoint':
            assert set(family[tr]).isdisjoint(family[te])

def ratio(a,b):
    return float(a/b) if b else None

def evaluate(y,p,binary):
    if not binary:
        err=p-y
        return {'mae':float(np.abs(err).mean()),'rmse':float(np.sqrt((err**2).mean())),
                'r2':float(r2_score(y,p)) if len(y)>1 and np.ptp(y) else None,
                'signed_error':float(err.mean()),
                'signed_error_for_ratings_ge6':float(err[y>=6].mean()) if np.any(y>=6) else None}
    flag = p>=RISK_CUT
    tn,fp,fn,tp=map(int,confusion_matrix(y,flag,labels=[0,1]).ravel())
    varies = np.ptp(y)>0
    metrics={'brier':float(((p-y)**2).mean()), 'prevalence':float(y.mean()),
             'recall':ratio(tp,tp+fn),'precision':ratio(tp,tp+fp),'specificity':ratio(tn,tn+fp),
             'f1':float(f1_score(y,flag,zero_division=0)),
             'balanced_accuracy':float(balanced_accuracy_score(y,flag)) if varies else None,
             'roc_auc':float(roc_auc_score(y,p)) if varies else None,
             'pr_auc_average_precision':float(average_precision_score(y,p)) if varies else None,
             'confusion':{'tn':tn,'fp':fp,'fn':fn,'tp':tp}}
    if varies and np.ptp(p)>1e-12:
        cal=LogisticRegression(C=1e6).fit(logit(np.clip(p,1e-6,1-1e-6)).reshape(-1,1),y)
        metrics['calibration_intercept']=float(cal.intercept_[0])
        metrics['calibration_slope']=float(cal.coef_[0,0])
    return metrics

def pattern(flags):
    if not np.any(flags):
        return 'none'
    if np.all(flags):
        return 'already_high'
    return 'single' if np.all(np.diff(flags.astype(int))>=0) else 'non_monotonic'

def profiles(y,p):
    truth=y[panels_index].astype(bool)
    pred=p[panels_index]>=RISK_CUT
    actual=np.array(list(map(pattern,truth)))
    guess=np.array(list(map(pattern,pred)))
    pairs=(actual=='single')&(guess=='single')
    return {'exact_high_set_accuracy':float(np.all(truth==pred,axis=1).mean()),
            'classification_accuracy':float((actual==guess).mean()),
            'category_recall':{k:ratio(np.sum((actual==k)&(guess==k)),np.sum(actual==k))
                               for k in ('none','single','non_monotonic','already_high')},
            'crossing_both_single_n':int(pairs.sum()),'total_profiles':len(actual),
            'crossing_level_mae':float(np.abs(truth[pairs].argmax(axis=1)-pred[pairs].argmax(axis=1)).mean())
                                  if pairs.any() else None}

def candidate_predictions(y,binary,folds):
    names=['overall','condition','condition_median',*matrices] if not binary else ['overall','condition',*matrices]
    pred={k:np.full(len(y),np.nan) for k in names}
    for tr,te in folds:
        for idx in te:
            p=y[tr[condition[tr]==condition[idx]]]
            pred['overall'][idx]=y[tr].mean()
            pred['condition'][idx]=p.mean()
            if 'condition_median' in pred:
                pred['condition_median'][idx]=np.median(p)
        for k,x in matrices.items():
            clf=make_pipeline(StandardScaler(),LogisticRegression(C=.2,random_state=SEED) if binary
                               else Ridge(alpha=35 if k=='interaction' else 20))
            clf.fit(x[tr],y[tr])
            pred[k][te]=clf.predict_proba(x[te])[:,1] if binary else clf.predict(x[te]).clip(1,7)
    assert all(np.isfinite(p).all() for p in pred.values())
    return pred

result={'operating_cutoff':RISK_CUT,'minimum_recall':MIN_RECALL,'minimum_specificity':MIN_SPECIFICITY,
        'scope':'Development only. Administration unverified. Gain intervals are conditional on fitted folds and observed families.',
        'abstention':{'individual_recommendation_coverage':0,'reason':'No independently verified deployment support'},
        'designs':{}}
for design,folds in splits.items():
    out={'fold_sizes':[{'train':len(tr),'test':len(te),'train_people':len(set(person[tr])),
                       'test_people':len(set(person[te])),'train_families':len(set(family[tr])),
                       'test_families':len(set(family[te]))} for tr,te in folds],'targets':{}}
    for target in TARGETS:
        y=data[target].to_numpy(dtype=int)
        binary=target.startswith('high_')
        predictions=candidate_predictions(y,binary,folds)
        baseline=predictions['condition']
        loss=lambda p:(p-y)**2 if binary else np.abs(p-y)
        target_output={}
        for name,p in predictions.items():
            entry=evaluate(y,p,binary)
            gain=loss(baseline)-loss(p)
            entry['gain_vs_condition']=float(gain.mean())
            entry['person_bootstrap_gain_95']=np.quantile(gain[panels_index].mean(axis=1)[bootstrap].mean(axis=1),[.025,.975]).tolist()
            entry['family_gain']={k:float(gain[family==k].mean()) for k in families}
            entry['by_condition']={k:evaluate(y[condition==k],p[condition==k],binary) for k in conditions}
            entry['by_family']={k:evaluate(y[family==k],p[family==k],binary) for k in families}
            if name in ('condition','additive'):
                privacy=data.privacy_concern.to_numpy(dtype=int)
                entry['by_privacy_concern']={
                    label:{'people':len(set(person[mask])),'exposures':int(mask.sum()),
                           **evaluate(y[mask],p[mask],binary)}
                    for label,mask in [('1_to_4',privacy<=4),('5_to_7',privacy>=5)]}
            if binary:
                if design == 'joint_disjoint' and name in ('condition','additive'):
                    bins=np.minimum(4,np.floor(5*p).astype(int))
                    entry['reliability_bins']=[
                        {'bounds':[b/5,(b+1)/5], 'n':int(mask.sum()),
                         'mean_probability':float(p[mask].mean()),'observed_share':float(y[mask].mean())}
                        for b in range(5) for mask in [bins==b] if mask.any()]
                fpr,tpr,_=roc_curve(y,p)
                entry['recall_at_fpr_at_most_0_25_descriptive']=float(np.max(tpr[fpr<=.25]))
                relevant=np.stack([((p>=RISK_CUT)&(y==1))[panels_index].sum(axis=1),
                                   (y==1)[panels_index].sum(axis=1)])
                boot=relevant[:,bootstrap].sum(axis=2)
                entry['person_bootstrap_recall_95']=np.quantile(boot[0]/boot[1],[.025,.975]).tolist()
            if design=='person_disjoint':
                entry['profile']=profiles(y,p) if binary else {
                    'mean_person_mae':float(loss(p)[panels_index].mean(axis=1).mean()),
                    'median_person_mae':float(np.median(loss(p)[panels_index].mean(axis=1)))}
            target_output[name]=entry
        out['targets'][target]=target_output
    result['designs'][design]=out

# Paired contrasts account for the respondent intercept by differencing.
# Family and position differ by condition within a respondent.
paired = {}
for target in (*TARGETS, 'acceptability_score'):
    y=data[target].to_numpy(dtype=int)[panels_index]
    delta=y-y[:,:1]
    paired[target]={
        c:{'mean':float(y[:,i].mean()),
           'difference_vs_generic':float(delta[:,i].mean()),
           'respondent_bootstrap_difference_95':np.quantile(
               delta[:,i][bootstrap].mean(axis=1),[.025,.975]).tolist()}
        for i,c in enumerate(conditions)}
    if target.startswith('high_'):
        paired[target]['people_with_positive']=int((y==1).any(axis=1).sum())
        paired[target]['people_with_negative']=int((y==0).any(axis=1).sum())
result['paired_descriptive_contrasts']=paired

dest=args.output
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
for design,out in result['designs'].items():
    print(design, len(out['fold_sizes']))
    for target,models in out['targets'].items():
        print(target, {k:[round(v.get('mae',v.get('brier')),4),v.get('recall'),v.get('specificity')]
                       for k,v in models.items()})
