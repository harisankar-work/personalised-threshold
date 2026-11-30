"""Small synthetic schema smoke pipeline. Never reproduces the empirical results."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from analyze import fit,pareto,profile

HERE=Path(__file__).resolve().parent

def generate(directory):
    directory.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(49101)
    respondents=[];sessions=[];ads=[];responses=[]
    # Entirely invented records. No IDs, covariates or responses are copied from research inputs.
    for family in range(5):
        for level,code in enumerate('ABCDE'):
            flags=[int(level in (1,4)),int(level in (2,4)),int(level in (3,4))]
            ads.append(dict(ad_id=f'DEMO_F{family}_{code}',creative_family_id=f'DEMO_F{family}',
                personalization_level=code,disclosure_present=1,uses_location_context=flags[0],
                uses_browsing_history=flags[1],uses_purchase_history=flags[2],number_of_data_sources=sum(flags)))
    for i in range(50):
        rid=f'SYNTHETIC_{i:03d}';sid=f'DEMO_SESSION_{i:03d}'
        traits=rng.integers(1,8,3)
        respondents.append(dict(respondent_id=rid,consent_given='I agree to take part',eligible_18plus='Yes',
            prior_amlbt_participation='No',is_pilot=0,attention_check_passed=1,
            privacy_concern=int(traits[0]),personalization_preference=int(traits[1]),data_sharing_willingness=int(traits[2])))
        sessions.append(dict(session_id=sid,respondent_id=rid,wave=1,assignment_slot=i+1,
            attention_check_passed=1,final_count_check=5,final_count_check_passed=1))
        shift=(i//5)%5;reverse=(i//25)%2
        order=np.roll(np.arange(5),shift)
        if reverse:order=order[::-1]
        for pos,level in enumerate(order,1):
            family=(int(level)+i%5)%5;code='ABCDE'[level]
            interest,involvement=map(int,rng.integers(1,8,2))
            intr=int(np.clip(np.rint(2+.55*level+.15*(traits[0]-4)+rng.normal(0,1.2)),1,7))
            disc=int(np.clip(np.rint(1.8+.45*level+rng.normal(0,1.3)),1,7))
            rel=int(np.clip(np.rint(3+.4*interest-.1*level+rng.normal(0,1.0)),1,7))
            interfering=int(np.clip(intr+rng.integers(-1,2),1,7));distracting=int(np.clip(intr+rng.integers(-1,2),1,7))
            responses.append(dict(session_id=sid,respondent_id=rid,wave=1,presentation_order=pos,
                ad_id=f'DEMO_F{family}_{code}',creative_family_id=f'DEMO_F{family}',personalization_level=code,
                intrusiveness_score=intr,discomfort_score=disc,relevance_score=rel,acceptability_score=8-intr,
                trust_score=int(rng.integers(1,8)),avoidance_intent=intr,product_selected_binary=int(rng.integers(0,2)),
                high_intrusion=int(intr>=6),high_discomfort=int(disc>=6),intrusion_interfering=interfering,
                intrusion_distracting=distracting,intrusiveness_composite=round((intr+interfering+distracting)/3,2),
                surveillance_score=intr,product_interest=interest,product_involvement=involvement))
    for name,records in [('respondents.csv',respondents),('sessions.csv',sessions),('advertisements.csv',ads),('ad_responses (1).csv',responses)]:
        pd.DataFrame(records).to_csv(directory/name,index=False,lineterminator='\n')
    manifest={'synthetic':True,'purpose':'Schema and numerical software smoke test only; never empirical evidence.',
              'seed':49101,'people':50,'ratings':250,
              'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.glob('*.csv')}}
    (directory/'SYNTHETIC_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')

def load_demo(directory):
    manifest=json.loads((directory/'SYNTHETIC_MANIFEST.json').read_text())
    assert manifest['synthetic'] is True
    # Git may check text CSVs out as CRLF on Windows; verify their canonical LF bytes.
    for name,h in manifest['sha256'].items():
        content=(directory/name).read_bytes().replace(b'\r\n',b'\n')
        assert hashlib.sha256(content).hexdigest()==h
    people=pd.read_csv(directory/'respondents.csv');sessions=pd.read_csv(directory/'sessions.csv')
    ads=pd.read_csv(directory/'advertisements.csv');r=pd.read_csv(directory/'ad_responses (1).csv')
    assert people.respondent_id.str.startswith('SYNTHETIC_').all()
    assert (len(people),len(sessions),len(ads),len(r))==(50,50,25,250)
    assert people.respondent_id.is_unique and sessions.session_id.is_unique and ads.ad_id.is_unique
    d=r.merge(people,on='respondent_id',validate='many_to_one')
    d=d.merge(sessions.drop(columns=['attention_check_passed']),on=['session_id','respondent_id','wave'],validate='many_to_one')
    assert len(d.merge(ads,on=['ad_id','creative_family_id','personalization_level'],validate='many_to_one'))==250
    assert d.groupby('respondent_id').size().eq(5).all()
    for field in ['personalization_level','creative_family_id','presentation_order']:assert d.groupby('respondent_id')[field].nunique().eq(5).all()
    for field in ['intrusiveness_score','discomfort_score','relevance_score']:assert d[field].isin(range(1,8)).all()
    assert d.high_intrusion.eq(d.intrusiveness_score.ge(6)).all()
    assert d.high_discomfort.eq(d.discomfort_score.ge(6)).all()
    return d

def run(directory,output):
    d=load_demo(directory);draws=np.random.default_rng(49102).integers(50,size=(400,50))
    result={'synthetic':True,'scope':'Software smoke output only. Not the paper\'s empirical result or an independent scientific validation.',
        'people':50,'ratings':250,'adjusted_contrasts':{k:fit(d,k) for k in ['intrusiveness_score','discomfort_score','relevance_score']},
        'pareto':pareto(d,draws),'intrusion_profiles':profile(d,'intrusiveness_score',6,draws)}
    x=pd.get_dummies(d[['personalization_level']],drop_first=True,dtype=float).to_numpy()
    x=np.column_stack([x,d[['privacy_concern','personalization_preference','data_sharing_willingness','product_interest','product_involvement']].to_numpy()-4])
    y=d.relevance_score.to_numpy();pred=np.full(250,np.nan);folds=0
    for tr,te in GroupKFold(5).split(d,groups=d.respondent_id):
        for family in sorted(d.creative_family_id.unique()):
            train=tr[d.creative_family_id.iloc[tr].to_numpy()!=family];test=te[d.creative_family_id.iloc[te].to_numpy()==family]
            assert set(d.respondent_id.iloc[train]).isdisjoint(d.respondent_id.iloc[test])
            assert set(d.creative_family_id.iloc[train]).isdisjoint(d.creative_family_id.iloc[test])
            model=make_pipeline(StandardScaler(),Ridge(alpha=20));model.fit(x[train],y[train]);pred[test]=model.predict(x[test]).clip(1,7);folds+=1
    assert np.isfinite(pred).all()
    result['joint_prediction']={'folds':folds,'relevance_MAE':float(abs(y-pred).mean())}
    output.mkdir(parents=True,exist_ok=True);(output/'synthetic-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    means=d.groupby('personalization_level')[['intrusiveness_score','relevance_score']].mean()
    fig,ax=plt.subplots(figsize=(4,3));ax.scatter(means.iloc[:,0],means.iloc[:,1])
    for code,row in means.iterrows():ax.annotate(code,(row.iloc[0],row.iloc[1]))
    ax.set(xlabel='Synthetic intrusion',ylabel='Synthetic relevance',title='SYNTHETIC SOFTWARE TEST')
    fig.tight_layout();fig.savefig(output/'synthetic-tradeoff.pdf');plt.close(fig)
    print('Synthetic pipeline passed: 50 invented people, 250 ratings, joins, FE contrasts, profiles, bootstrap, 25 grouped folds and figure. No empirical reproduction claimed.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,default=HERE/'demo')
    p.add_argument('--output',type=Path,required=True);p.add_argument('--generate-fixture',action='store_true')
    args=p.parse_args()
    if args.generate_fixture:generate(args.input)
    run(args.input,args.output)
