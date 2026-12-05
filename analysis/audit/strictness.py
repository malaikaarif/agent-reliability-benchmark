import glob, json, os, re, sys, collections
sys.path.insert(0, os.getcwd())
from tasks.checkers.checkers import run_checker
BAD = {"t12","t13","t29","t31","t32","t39","t40","t41","t42","t43","t44","t45","t46","t47"}
PAT = re.compile(r"(t\d+)_(langgraph|autogen|crewai)_r(\d+)_(\d{8}_\d{6})\.json$")
def norm(s): return re.sub(r"\s+", " ", str(s).casefold().strip())
def unq(s): return norm(s).strip("\"'` .")
cnt, ex = collections.defaultdict(collections.Counter), []
for f in glob.glob("logs/**/t*_*_r*_*.json", recursive=True):
    if "archive" in f: continue
    m = PAT.match(os.path.basename(f))
    if not m or m.group(1) in BAD: continue
    tid, fw = m.group(1), m.group(2)
    task = json.load(open(f"tasks/{tid}.json", encoding="utf-8"))
    if task.get("checker") in ("contains_substring", "word_count_keyword"): continue
    log = json.load(open(f, encoding="utf-8"))
    ans = str(log.get("final_answer", ""))
    ok = run_checker(f"tasks/{tid}.json", ans, "eq1")["success"]
    cond = "arw" if log.get("arw_retries") is not None else "base"
    if not ok: c = "fail"
    elif norm(ans) == norm(task["expected"]): c = "exact"
    elif unq(ans) == unq(task["expected"]): c = "quotes/punct only"
    else:
        c = "VERBOSE pass"
        if len(ex) < 12 and len(ans) > 3 * len(str(task["expected"])):
            ex.append((fw, cond, tid, ans.replace("\n", " ")[:90]))
    cnt[(fw, cond)][c] += 1
print("\nEq.1 outcome types (tasks with exact_match/eq1 checkers, 31 unchanged tasks)")
for k, c in sorted(cnt.items()):
    n = sum(c.values())
    print(k, n, {a: f"{100*b/n:.0f}%" for a, b in c.items()})
print("\nexamples of verbose passes:")
for e in ex: print(" ", e)
