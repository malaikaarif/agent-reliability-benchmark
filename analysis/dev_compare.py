import collections, glob, json, os, re, sys
sys.path.insert(0, os.getcwd())
from tasks.checkers.checkers import run_checker

def load(folder):
    res, timeouts = collections.defaultdict(list), 0
    for f in glob.glob(os.path.join(folder, "**", "t*_*_r*_*.json"), recursive=True):
        m = re.match(r"(t\d+)_", os.path.basename(f))
        if not m:
            continue
        log = json.load(open(f, encoding="utf-8"))
        tid = m.group(1)
        if log.get("status") == "timeout":
            ok, timeouts = 0, timeouts + 1
        else:
            ok = int(run_checker(f"tasks/{tid}.json", str(log.get("final_answer", "")), "eq1")["success"])
        res[tid].append(ok)
    return res, timeouts

old, to_old = load(sys.argv[1])
new, to_new = load(sys.argv[2])
print(f"{'task':6}{'old':>8}{'v2':>8}")
for t in sorted(set(old) | set(new)):
    o = f"{sum(old[t])}/{len(old[t])}" if old[t] else "-"
    n = f"{sum(new[t])}/{len(new[t])}" if new[t] else "-"
    flag = "  <- v2 worse" if old[t] and new[t] and sum(new[t]) / len(new[t]) < sum(old[t]) / len(old[t]) else ""
    print(f"{t:6}{o:>8}{n:>8}{flag}")
mo = sum(sum(v) / len(v) for v in old.values()) / max(len(old), 1)
mn = sum(sum(v) / len(v) for v in new.values()) / max(len(new), 1)
print(f"\ntask-mean pass: old {100*mo:.1f}%  v2 {100*mn:.1f}%")
print(f"timeouts: old {to_old}  v2 {to_new}")
