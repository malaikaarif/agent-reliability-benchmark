import glob, json, os, re, sys
sys.path.insert(0, os.getcwd())
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tasks.checkers.checkers import run_checker

PAT = re.compile(r"(t\d+)_(langgraph|autogen|crewai)_r(\d+)_(\d{8})_(\d{6})\.json$")
CRASH = re.compile(r"Invalid response from LLM call|ValueError|Traceback|Event pairing|Crew Execution Failed|NoneType", re.I)

rows = []
for f in glob.glob("logs/**/t*_*_r*_*.json", recursive=True):
    if "archive" in f:
        continue
    m = PAT.match(os.path.basename(f))
    if not m:
        continue
    tid, fw, rep, day, tm = m.groups()
    tp = f"tasks/{tid}.json"
    if not os.path.exists(tp):
        continue
    try:
        log = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    ans = log.get("final_answer")
    a = "" if ans is None else str(ans)
    leg = run_checker(tp, a, "legacy")["success"]
    e1 = run_checker(tp, a, "eq1")["success"]
    if a.startswith("[ARW_FALLBACK]"):
        base_cat = "fallback"
    elif a.strip() == "":
        base_cat = "empty"
    elif CRASH.search(a):
        base_cat = "crash"
    else:
        base_cat = None
    c_leg = "pass" if leg else (base_cat or ("format only" if e1 else "wrong"))
    c_eq1 = "pass" if e1 else (base_cat or "wrong")
    rows.append(dict(task=tid, fw=fw, cond="arw" if log.get("arw_retries") is not None else "base",
                     ts=day + tm, legacy=c_leg, eq1=c_eq1, ans=a.replace("\n", " ")[:60]))
d = pd.DataFrame(rows).sort_values("ts")
arw = d[d.cond == "arw"].groupby(["fw", "task"]).tail(2)
use = pd.concat([d[d.cond == "base"], arw])

for rule in ("legacy", "eq1"):
    print(f"\n=== failure categories, {rule} rule (percent of runs; ARW = latest two runs per task) ===")
    t = use.groupby(["fw", "cond"])[rule].value_counts().unstack(fill_value=0)
    n = t.sum(axis=1)
    pct = (t.div(n, axis=0) * 100).round(1)
    pct.insert(0, "runs", n)
    print(pct.to_string())
    pct.to_csv(f"failure_breakdown_{rule}.csv")

print("\n=== counts to reconcile with the paper (baseline, legacy rule) ===")
b = use[use.cond == "base"]
for fw in ("langgraph", "autogen", "crewai"):
    x = b[b.fw == fw]
    print(fw, "runs", len(x), "| empty", (x.legacy == "empty").sum(), "| crash", (x.legacy == "crash").sum(), "| wrong", (x.legacy == "wrong").sum())
print("\n=== sample answers classified as crash ===")
print(use[use.legacy == "crash"].ans.value_counts().head(8).to_string())

cats = ["pass", "wrong", "format only", "empty", "crash", "fallback"]
hatch = {"pass": "", "wrong": "///", "format only": "...", "empty": "xx", "crash": "\\\\", "fallback": "--"}
shade = {"pass": "0.95", "wrong": "0.55", "format only": "0.75", "empty": "0.35", "crash": "0.15", "fallback": "0.65"}
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True)
for ax, rule in zip(axes, ("legacy", "eq1")):
    t = b.groupby("fw")[rule].value_counts().unstack(fill_value=0)
    pct = t.div(t.sum(axis=1), axis=0) * 100
    bottom = np.zeros(len(pct))
    for c in cats:
        if c in pct.columns:
            ax.bar(pct.index, pct[c], bottom=bottom, color=shade[c], edgecolor="black", hatch=hatch[c], label=c, lw=0.6)
            bottom += pct[c].to_numpy()
    ax.set_title(f"{rule} rule", fontsize=9, family="serif")
    ax.tick_params(labelsize=8)
axes[0].set_ylabel("percent of baseline runs", fontsize=8, family="serif")
axes[1].legend(fontsize=7, loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False)
plt.tight_layout()
plt.savefig("fig6_failures.png", dpi=220)
print("\nwrote fig6_failures.png and the two csv files")
