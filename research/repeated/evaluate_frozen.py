"""Historical primary287 replay with unchanged, published aggregate lookup."""
import argparse
import json
from pathlib import Path
from statistics import mean

from audit import load

parser=argparse.ArgumentParser()
parser.add_argument("--data-dir",type=Path,required=True)
parser.add_argument("--historical-artifact",type=Path,required=True)
parser.add_argument("--output",type=Path,required=True)
args=parser.parse_args()
population=json.loads(args.historical_artifact.read_text(encoding="utf-8-sig"))
assert population["version"]=="primary287_population_v2"
data,_=load(args.data_dir)
eligible=data.loc[~data.excluded]
overlap=eligible.loc[eligible.personalization_level.isin(["A","C","D"])]
levels=[population["levels"]["L"+str("ABCDE".index(x))] for x in overlap.personalization_level]
result={"eligible_exposures":len(eligible),"descriptor_overlap":len(overlap),
        "strictly_verified_compatible_exposures":0,
        "scope":"Exploratory descriptor overlap only. Instrument and freeze chronology unverified."}
for outcome in ("intrusiveness_score","discomfort_score","relevance_score"):
    error=[r["rating_median"][outcome]-y for r,y in zip(levels,overlap[outcome],strict=True)]
    result[outcome]={"mae":mean(map(abs,error)),"rmse":mean(e*e for e in error)**.5}
for outcome,risk in (("intrusiveness_score","high_intrusion_ge5"),
                     ("discomfort_score","high_discomfort_ge5")):
    observed=overlap[outcome].ge(5)
    result[risk]={"prevalence":float(observed.mean()),
                  "brier":mean((r["mean"][risk]-int(y))**2 for r,y in zip(levels,observed,strict=True))}
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
