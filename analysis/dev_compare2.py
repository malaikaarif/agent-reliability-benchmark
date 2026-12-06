import collections, glob, json, os, re, sys
sys.path.insert(0, os.getcwd())
from tasks.checkers.checkers import run_checker

def norm(s):
    return re.sub(r"\s+", " ", str(s).casefold().strip())

def strict(ans, tp):
    t = json.load(open(tp, encoding="utf-8"))
    if t.get("checker") == "exact_match":
        return norm(ans).strip("\"'` .") == norm(t["expected"]).strip("\"'` .")
    return run_checker(tp, ans, "eq1")["success"]

def load(folder):
    runs = []
    for f in sorted(glob.glob(os.path.join(folder, "t*_*_r*_*.json"))):
        m = re.match(r"(t\d+)_", os.path.basename(f))
        log = json.load(open(f, encoding="utf-8"))
        tid = m.group(1)
        tp = f"tasks/{tid}.json"
        ans = str(log.get("final_answer", ""))
        to = log.get("status") == "timeout"
        runs.append(dict(task=tid, rep=log.get("repeat"), to=to, ans=ans.replace("\n", " ")[:50],
                         eq1=(not to) and run_checker(tp, ans, "eq1")["success"],
                         strict=(not to) and strict(ans, tp), t=log.get("time_taken") or 0,
                         pv=log.get("prompt_version"), var=log.get("adapter_variant")))
    return runs

A, B = load(sys.argv[1]), load(sys.argv[2])
for name, R in ((sys.argv[1], A), (sys.argv[2], B)):
    print(name, "prompt_version:", dict(collections.Counter(r["pv"] for r in R)), "adapter_variant:", dict(collections.Counter(r["var"] for r in R)))
print(f"\n{'task':6}{'A pass/fin (timeouts)':>26}{'B pass/fin (timeouts)':>26}")
tasks = sorted({r["task"] for r in A + B})
def cell(R, t):
    x = [r for r in R if r["task"] == t]
    fin = [r for r in x if not r["to"]]
    return f"{sum(r['strict'] for r in fin)}/{len(fin)} ({len(x) - len(fin)})" if x else "-"
for t in tasks:
    print(f"{t:6}{cell(A, t):>26}{cell(B, t):>26}")
print()
for name, R in (("A", A), ("B", B)):
    fin = [r for r in R if not r["to"]]
    n = len(R)
    print(f"{name}: runs {n}, finished {len(fin)}, timeouts {n - len(fin)} | pass among finished: strict {sum(r['strict'] for r in fin)}/{len(fin)}, eq1 {sum(r['eq1'] for r in fin)}/{len(fin)} | with timeouts as failures: strict {sum(r['strict'] for r in R)}/{n} | mean time of finished runs {sum(r['t'] for r in fin) / max(len(fin), 1):.1f} s")
print("\nsame task and repeat, different answer (A vs B):")
for ra in A:
    for rb in B:
        if ra["task"] == rb["task"] and ra["rep"] == rb["rep"] and not ra["to"] and not rb["to"] and norm(ra["ans"]) != norm(rb["ans"]):
            print(f"  {ra['task']} r{ra['rep']}: A {ra['ans']!r} | B {rb['ans']!r}")
