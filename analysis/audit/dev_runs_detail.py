import glob, json, os, re, sys
from datetime import datetime
sys.path.insert(0, os.getcwd())
from tasks.checkers.checkers import run_checker
for k in ("old_prompt", "v2"):
    print("=====", k)
    fs = sorted(glob.glob(f"dev_runs/{k}/*.json"), key=lambda f: re.search(r"_(\d{8}_\d{6})\.json", f).group(1))
    prev = None
    for f in fs:
        ts = datetime.strptime(re.search(r"_(\d{8}_\d{6})\.json", f).group(1), "%Y%m%d_%H%M%S")
        if prev and (ts - prev).total_seconds() > 1200:
            print(f"   --- gap of {(ts - prev).total_seconds() / 60:.0f} min ---")
        prev = ts
        log = json.load(open(f, encoding="utf-8"))
        tid = os.path.basename(f).split("_")[0]
        if log.get("status") == "timeout":
            res = "TIMEOUT"
        else:
            res = "pass" if run_checker(f"tasks/{tid}.json", str(log.get("final_answer", "")), "eq1")["success"] else "FAIL"
        print(f"{tid} r{log.get('repeat')} {res:8} {round(log.get('time_taken') or 0):4}s  {str(log.get('final_answer', ''))[:50]!r}")
