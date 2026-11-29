"""Merge aggregate-only results and record unchanged release lineage."""
import argparse
import json
from pathlib import Path

from scenarios import run

p=argparse.ArgumentParser()
for arg in ("statistics","grouped","frozen","output"):
    p.add_argument("--"+arg,type=Path,required=True)
a=p.parse_args()

def read(name):
    return json.loads(getattr(a,name).read_text(encoding="utf-8-sig"))

stats=read("statistics")
ml=read("grouped")
# Preserve all fixed-model scores, full-panel and family diagnostics, and fold sizes.
def clean_output(design):
    targets=design["targets"]
    return {"fold_sizes":design["fold_sizes"],"targets":{
        name:{model: entry for model,entry in candidates.items() if model in ("condition","additive")}
        for name,candidates in targets.items()}}

output={"schema_version":1,"project":"49C",
        "frozen_application_commit":"8a2b8e632e425e024fa5ac37e296ee557c59561b",
        "survey_provenance":"user-reported; not independently verified",
        "statistical_analysis":stats,"historical_replay":read("frozen"),
        "fixed_evaluation":{**{k: v for k,v in ml.items() if k!="designs"},
                            "designs":{name:clean_output(design) for name,design in ml["designs"].items()}},
        "campaign_scenarios":run()}
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps(output,indent=2,allow_nan=False)+"\n",encoding="utf-8")
