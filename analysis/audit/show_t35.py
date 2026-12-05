import glob, json
def latest(arw):
    fs = sorted(f for f in glob.glob("logs/**/t35_crewai_r*_*.json", recursive=True) if "archive" not in f)
    fs = [f for f in fs if (json.load(open(f, encoding="utf-8")).get("arw_retries") is not None) == arw]
    return fs[-1] if fs else None
for name, arw in [("BASELINE", False), ("ARW", True)]:
    f = latest(arw)
    print("\n=====", name, f)
    if not f:
        continue
    log = json.load(open(f, encoding="utf-8"))
    print("keys:", list(log.keys()))
    for k, v in log.items():
        print(f"  {k}: {json.dumps(v, ensure_ascii=False)[:500]}")
