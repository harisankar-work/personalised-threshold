"""Exercise the released decision engine on explicitly hypothetical inputs."""
from copy import deepcopy
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from repeated_evidence import evaluate
from stp_advisory import evaluate as planner


def run():
    common={"comparable":True,"headroom":200,"permissions":{"location":"yes","browsing":"yes","purchase":"yes"},
            "limits":{"intrusion":7,"discomfort":7,"relevance":1,"high_intrusion":1,"high_discomfort":1},
            "costs":[20,30,60,70,140]}
    cases={}
    for i in range(5):
        payload=deepcopy(common)
        # Prior scenarios require more than available headroom under these hypothetical implementation costs.
        payload["costs"][:i]=[250]*i
        cases[f"first_feasible_L{i}"]=payload
    for label, edit in {
        "zero_risk_tolerance":lambda p:p["limits"].update(high_intrusion=0,high_discomfort=0),
        "unknown_purchase_permission":lambda p:p["permissions"].update(purchase="unknown"),
        "insufficient_budget":lambda p:p.update(headroom=10),
        "missing_risk_limit":lambda p:p["limits"].pop("high_discomfort"),
    }.items():
        payload=deepcopy(common if label!="unknown_purchase_permission" else cases["first_feasible_L3"])
        if label=="unknown_purchase_permission":
            payload["costs"][4]=250
        edit(payload)
        cases[label]=payload
    output={}
    for name,payload in cases.items():
        result=evaluate(payload)
        output[name]={"inputs":payload,"option":result["exploratory_option"],
                      "eligibility":[r["eligible"] for r in result["levels"]],
                      "reasons":[r["reasons"] for r in result["levels"]]}
    assert [output[f"first_feasible_L{i}"]["option"] for i in range(5)]==[f"L{i}" for i in range(5)]
    assert all(output[k]["option"] is None for k in list(cases)[5:])
    grid=[]
    for risk in [.01,.03,.10,.20,.35,.60]:
        for budget in [0,50,60,90,120,200]:
            payload=deepcopy(common)
            payload["costs"]=[120,30,60,50,140]
            payload["permissions"]["location"]="unknown"
            payload["headroom"]=budget
            payload["limits"]["high_intrusion"]=risk
            grid.append({"maximum_high_intrusion_share":risk,"headroom":budget,"option":evaluate(payload)["exploratory_option"]})
    stp=planner({"total_budget":1000,"committed_spend":600,"targeting_cost":120,
                 "revision_cost":60,"management_cost":30,"segmentation_cost":20,
                 "variant_cost":70,"variant_count":2,"contribution_margin":30}, {})
    return {"scope":"Hypothetical declared campaign constraints; no conversions, revenue or ROI observed.",
            "scenarios":output,"risk_budget_grid":grid,"grid_other_inputs":{
                "costs":[120,30,60,50,140],"limits_other_than_intrusion_risk":{k:v for k,v in common["limits"].items() if k!="high_intrusion"},
                "permissions":{**common["permissions"],"location":"unknown"}},
            "break_even_example":{"headroom":stp["available_budget_headroom"],"margin":30,
                "options":[{k:o[k] for k in ("key","incremental_implementation_cost","break_even_incremental_conversions")} for o in stp["options"]]}}
