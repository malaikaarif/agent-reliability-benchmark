import subprocess, sys, itertools
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "analysis")
from paired_stats import paired_diff

BAD = ["t12","t13","t29","t31","t32","t39","t40","t41","t42","t43","t44","t45","t46","t47"]
rows = []
for mode, latest in itertools.product(["eq1", "legacy"], [0, 2]):
    subprocess.run([sys.executable, "-X", "utf8", "analysis/logs_to_csv.py", "--mode", mode,
                    "--latest", str(latest), "--out", "tmp.csv"], check=True, stdout=subprocess.DEVNULL)
    full = pd.read_csv("tmp.csv")
    for tasks, d in [("45 tasks", full), ("31 unchanged", full[~full.task.isin(BAD)])]:
        for s in ["langgraph", "crewai"]:
            x = d[d.system == s]
            arw = x[x.condition == "arw"]
            base = x[(x.condition == "base") & x.task.isin(arw.task.unique())]
            r = paired_diff(d, s, "base", "arw")
            common = dict(system=s, scoring=mode, arw_runs="all" if latest == 0 else "latest 2", tasks=tasks)
            rows.append(dict(common, agg="task-mean", delta=100 * r["delta"], lo=100 * r["ci_lo"], hi=100 * r["ci_hi"]))
            rows.append(dict(common, agg="pooled", delta=100 * (arw.passed.mean() - base.passed.mean()), lo=np.nan, hi=np.nan))
res = pd.DataFrame(rows).round(1)
res.to_csv("analysis/audit/multiverse.csv", index=False)
print(res.to_string(index=False))
print(res.groupby(["system", "agg"]).delta.agg(["min", "max"]))

fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, s in zip(axes, ["langgraph", "crewai"]):
    d = res[res.system == s].sort_values("delta").reset_index(drop=True)
    for i, r in d.iterrows():
        if r["agg"] == "task-mean":
            ax.plot([i, i], [r["lo"], r["hi"]], color="gray")
            ax.plot(i, r["delta"], "ko")
        else:
            ax.plot(i, r["delta"], "k^")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_title(s)
    ax.set_xlabel("analysis choice (sorted)")
axes[0].set_ylabel("ARW minus baseline (pp)")
plt.tight_layout()
plt.savefig("analysis/audit/multiverse.png", dpi=200)
