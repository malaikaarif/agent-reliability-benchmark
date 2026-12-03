import glob, json, os, re, sys
import pandas as pd
sys.path.insert(0, os.getcwd())
sys.path.insert(0, "analysis")
from tasks.checkers.checkers import run_checker
from paired_stats import paired_diff

BAD = {"t12","t13","t29","t31","t32","t39","t40","t41","t42","t43","t44","t45","t46","t47"}
PAT = re.compile(r"(t\d+)_(langgraph|autogen|crewai)_r(\d+)_(\d{8})_(\d{6})\.json$")

def norm(s):
    return re.sub(r"\s+", " ", str(s).casefold().strip())

def strict_ok(ans, tp):
    task = json.load(open(tp, encoding="utf-8"))
    if task.get("checker") == "exact_match":
        return norm(ans).strip("\"'` .") == norm(task["expected"]).strip("\"'` .")
    return run_checker(tp, ans, "eq1")["success"]

rows = []
for f in glob.glob("logs/**/t*_*_r*_*.json", recursive=True):
    if "archive" in f:
        continue
    m = PAT.match(os.path.basename(f))
    if not m or m.group(1) in BAD:
        continue
    tid, fw = m.group(1), m.group(2)
    tp = f"tasks/{tid}.json"
    if not os.path.exists(tp):
        continue
    try:
        log = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    ans = str(log.get("final_answer", ""))
    rows.append(dict(task=tid, system=fw, condition="arw" if log.get("arw_retries") is not None else "base",
                     legacy=int(run_checker(tp, ans, "legacy")["success"]),
                     eq1=int(run_checker(tp, ans, "eq1")["success"]),
                     strict=int(strict_ok(ans, tp))))
d = pd.DataFrame(rows)
R = ["legacy", "eq1", "strict"]

print("ACCURACY BY SCORING RULE (task means, 31 unchanged tasks)")
for (s, c), g in d.groupby(["system", "condition"]):
    t = g.groupby("task")[R].mean().mean() * 100
    print(f"{s:10}{c:5} tasks={g.task.nunique():3} runs={len(g):5}   legacy {t.legacy:5.1f}   eq1 {t.eq1:5.1f}   strict {t.strict:5.1f}")

b = d[d.condition == "base"]
common = set.intersection(*[set(b[b.system == s].task) for s in ["langgraph", "autogen", "crewai"]])
print(f"\nBASELINE ON THE {len(common)} TASKS THAT ALL THREE FRAMEWORKS HAVE")
for s in ["langgraph", "autogen", "crewai"]:
    t = b[(b.system == s) & b.task.isin(common)].groupby("task")[R].mean().mean() * 100
    print(f"{s:10}   legacy {t.legacy:5.1f}   eq1 {t.eq1:5.1f}   strict {t.strict:5.1f}")

print("\nARW MINUS BASELINE (paired, task level)")
for rule in R:
    x = d.assign(passed=d[rule])
    for s in ["langgraph", "crewai"]:
        r = paired_diff(x, s, "base", "arw")
        if r:
            print(f"{rule:7}{s:10} tasks={r['n_tasks']:3}  delta {100*r['delta']:+6.1f}  CI [{100*r['ci_lo']:+.1f}, {100*r['ci_hi']:+.1f}]  p={r['p']:.3f}")
