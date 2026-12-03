import glob, json, os, re, sys
import pandas as pd
sys.path.insert(0, os.getcwd())
from tasks.checkers.checkers import run_checker
BAD = {"t12","t13","t29","t31","t32","t39","t40","t41","t42","t43","t44","t45","t46","t47"}
PAT = re.compile(r"(t\d+)_crewai_r(\d+)_(\d{8})_(\d{6})\.json$")
rows = []
for f in glob.glob("logs/**/t*_crewai_r*_*.json", recursive=True):
    if "archive" in f:
        continue
    m = PAT.match(os.path.basename(f))
    if not m or m.group(1) in BAD:
        continue
    log = json.load(open(f, encoding="utf-8"))
    tid = m.group(1)
    ans = str(log.get("final_answer", ""))
    ok = int(run_checker(f"tasks/{tid}.json", ans, "eq1")["success"])
    arw = log.get("arw_retries") is not None
    rows.append(dict(task=tid, day=m.group(3), arw=arw, retries=log.get("arw_retries") or 0, ok=ok, ans=ans.replace("\n", " ")[:70]))
d = pd.DataFrame(rows)
b = d[~d.arw]
a = d[d.arw]
print("BASELINE pass rate by day")
print(b.groupby("day").ok.agg(["count", "mean"]).round(2))
print("\nARW runs: first attempt clean (True) vs retried (False)")
print(a.assign(clean=a.retries == 0).groupby("clean").ok.agg(["count", "mean"]).round(2))
a0 = a[a.retries == 0]
tb = b.groupby("task").ok.mean()
ta = a0.groupby("task").ok.mean()
t = tb.index.intersection(ta.index)
print(f"\nfirst-attempt-only ARW vs baseline, {len(t)} tasks: base {100*tb[t].mean():.1f}% arw {100*ta[t].mean():.1f}% delta {100*(ta[t]-tb[t]).mean():+.1f} pp")
good = set(tb[tb >= 0.8].index)
print("\nARW failures on tasks where the baseline passes at least 80%:")
print(a[(a.ok == 0) & a.task.isin(good)][["task", "retries", "ans"]].to_string(index=False))
