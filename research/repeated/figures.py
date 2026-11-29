"""Regenerate manuscript-sized figures from permitted aggregate evidence."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.ticker import PercentFormatter
import numpy as np

p=argparse.ArgumentParser()
p.add_argument("--evidence",type=Path,required=True)
p.add_argument("--output-dir",type=Path,required=True)
a=p.parse_args()
e=json.loads(a.evidence.read_text(encoding="utf-8"))
s=e["statistical_analysis"]
ml=e["fixed_evaluation"]["designs"]["joint_disjoint"]["targets"]
a.output_dir.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({"font.size":8,"axes.spines.top":False,"axes.spines.right":False,
                     "pdf.fonttype":42,"figure.dpi":140,"axes.labelsize":8})
BLUE,ORANGE,TEAL="#315f9a","#ba542b","#087f70"
levels=[f"L{i}" for i in range(5)]
values=list(s["study_estimates"].values())


def save(fig, name):
    for suffix in ("png","pdf"):
        fig.savefig(a.output_dir/f"{name}.{suffix}",dpi=400,metadata={"Creator":"49-C",
                    **({"CreationDate":None,"ModDate":None} if suffix=="pdf" else {})},bbox_inches="tight")
    plt.close(fig)


def outcome(key):
    m=np.array([r[key]["mean"] for r in values])
    b=np.array([r[key]["interval"] for r in values]).T
    return m,np.vstack((m-b[0],b[1]-m))


fig, axes=plt.subplots(1,3,figsize=(7,2.45),sharey=True,layout="constrained")
for ax,key,color in zip(axes,("intrusion","discomfort","relevance"),(BLUE,ORANGE,TEAL)):
    m,err=outcome(key)
    ax.errorbar(levels,m,yerr=err,fmt="o",color=color,capsize=3)
    ax.set(title=key.capitalize(),ylim=(1,7))
    ax.grid(axis="y",alpha=.24)
axes[0].set_ylabel("Mean rating (1–7)")
fig.supxlabel("95% mean intervals · 148 participants per condition · five observed families",fontsize=7)
save(fig,"01-condition-ratings")

fig,ax=plt.subplots(figsize=(3.45,2.75),layout="constrained")
x,xe=outcome("intrusion")
y,ye=outcome("relevance")
front=[i for i,l in enumerate("ABCDE") if l in s["pareto"]["frontier"]]
ax.plot(x[front],y[front],color=TEAL,alpha=.65)
ax.errorbar(x,y,xerr=xe,yerr=ye,fmt="o",color=BLUE,capsize=3)
for i,label in enumerate(levels):
    ax.annotate(label,(x[i],y[i]),xytext=(1,6),textcoords="offset points",ha="center")
ax.set(xlabel="Mean intrusion (lower is better)",ylabel="Mean relevance (higher is better)",
       title="Observed relevance–intrusion frontier",ylim=(4.2,5.5))
save(fig,"02-pareto")

fig,ax=plt.subplots(figsize=(3.45,2.45),layout="constrained")
patterns=[("none","No crossing",BLUE),("single","Single crossing",TEAL),
          ("non_monotonic","Non-monotonic",ORANGE),("high_throughout","High throughout","#656565")]
cohorts=[s["profiles"][k][c]["patterns"] for k in ("intrusiveness_score","discomfort_score") for c in ("6","5")]
left=np.zeros(4)
for key,label,color in patterns:
    nums=np.array([v.get(key,0) for v in cohorts])
    ax.barh(np.arange(4),nums,left=left,label=label,color=color)
    for i,num in enumerate(nums):
        if num>=10: ax.text(left[i]+num/2,i,str(num),ha="center",va="center",color="white")
    left+=nums
ax.set(yticks=range(4),yticklabels=["Intrusion ≥6","Intrusion ≥5","Discomfort ≥6","Discomfort ≥5"],
       xlabel="Respondents (n=148)")
ax.invert_yaxis()
ax.legend(ncol=2,loc="upper center",bbox_to_anchor=(.5,1.24),frameon=False,fontsize=7)
save(fig,"03-crossing-profiles")

fig,axes=plt.subplots(1,2,figsize=(7,2.85),layout="constrained")
for ax,key in zip(axes,("high_intrusion","high_discomfort")):
    ax.plot([0,1],[0,1],ls=":",color="#777777")
    for model,label,color,marker in [("condition","Condition baseline",BLUE,"s"),("additive","Logistic",ORANGE,"o")]:
        bins=ml[key][model]["reliability_bins"]
        ax.plot([b["mean_probability"] for b in bins],[b["observed_share"] for b in bins],
                marker=marker,color=color,label=label,lw=1)
        for b in bins:
            ax.annotate(str(b["n"]),(b["mean_probability"],b["observed_share"]),xytext=(3,4 if model=="additive" else -9),
                        textcoords="offset points",color=color,fontsize=6)
    r=ml[key]["additive"]
    ax.set(xlim=(-.015,1),ylim=(-.06,1.07),title=key.replace("_"," ").capitalize(),
           xlabel="Mean predicted probability")
    ax.text(.05,.78,f'Recall {r["recall"]:.1%}\nFalse negatives: {r["confusion"]["fn"]}',transform=ax.transAxes,fontsize=7)
axes[0].set_ylabel("Observed high-rating share")
axes[1].legend(loc="lower right",fontsize=6,frameon=False)
fig.supxlabel("Joint respondent/family holdout · labels give bin counts · recall at fixed cutoff 0.25",fontsize=7)
save(fig,"04-risk-calibration")

fig,axes=plt.subplots(1,2,figsize=(7,2.42),layout="constrained")
for ax,keys,metric in [
    (axes[0],["intrusiveness_score","discomfort_score","relevance_score"],"mae"),
    (axes[1],["high_intrusion","high_discomfort"],"brier")]:
    coords=np.arange(len(keys))
    for j,(name,label,color) in enumerate([("condition","Condition baseline",BLUE),("additive","Consumer-conditioned",TEAL)]):
        heights=[ml[k][name][metric] for k in keys]
        ax.bar(coords+(.34*j-.17),heights,.32,label=label,color=color)
    ax.set(xticks=coords,xticklabels=[k.replace("_score","").replace("intrusiveness","intrusion").replace("_"," ").title() for k in keys],
           ylabel="MAE (rating points)" if metric=="mae" else "Brier score")
handles,labels=axes[0].get_legend_handles_labels()
fig.legend(handles,labels,loc="outside upper center",ncols=2,frameon=False,fontsize=7)
fig.supxlabel("Held-out respondents and held-out families · lower is better",fontsize=7)
save(fig,"05-model-comparison")

fig,ax=plt.subplots(figsize=(3.45,2.72),layout="constrained")
grid=e["campaign_scenarios"]["risk_budget_grid"]
rs=sorted({r["maximum_high_intrusion_share"] for r in grid})
bs=sorted({r["headroom"] for r in grid})
options=[None,*levels]
cells=np.array([options.index(r["option"]) for r in grid]).reshape(len(rs),len(bs))
ax.imshow(cells,origin="lower",cmap=ListedColormap(["#e0e0e0","#a1c9f4","#8bd6ca","#d5b4ef","#f3bd8b","#f0e39b"]),
          vmin=0,vmax=5,aspect="auto")
for i,row in enumerate(cells):
    for j,value in enumerate(row):
        ax.text(j,i,options[value] or "—",ha="center",va="center",fontsize=7)
ax.set(xticks=range(len(bs)),xticklabels=bs,yticks=range(len(rs)),yticklabels=[f"{r:.0%}" for r in rs],
       xlabel="Declared campaign headroom (currency units)",ylabel="Maximum high-intrusion share",title="Scenario choices with location permission unknown")
save(fig,"06-campaign-sensitivity")
