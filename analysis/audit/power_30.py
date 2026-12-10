import sys
import pandas as pd
sys.path.insert(0, "analysis")
from paired_stats import task_rates, power
bad = ["t12","t13","t29","t31","t32","t39","t40","t41","t42","t43","t44","t45","t46","t47"]
d = pd.read_csv("runs_eq1_v2.csv")
d = d[~d.task.isin(bad)]
p0 = task_rates(d, "langgraph", "base").to_numpy()
print(len(p0), "tasks")
for delta in (0.05, 0.10, 0.20):
    print(f"  true effect {delta:+.2f}: power {power(p0, delta, 3):.2f}")
