import pandas as pd
bad = ["t12","t13","t29","t31","t32","t39","t40","t41","t42","t43","t44","t45","t46","t47"]
d = pd.read_csv("runs_eq1_v2.csv")
d = d[(d.condition == "base") & ~d.task.isin(bad)]
for s, x in d.groupby("system"):
    g = x.groupby("task").passed.agg(["mean", "count"])
    g = g[g["count"] >= 3]
    mixed = ((g["mean"] > 0) & (g["mean"] < 1)).mean()
    print(s, len(g), "tasks with 3+ runs;", round(100 * mixed), "% have mixed pass/fail outcomes")
