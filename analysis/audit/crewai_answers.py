import glob, json, os, re, collections
PAT = re.compile(r"(t\d+)_crewai_r(\d+)_(\d{8})_(\d{6})\.json$")
want = {"t03","t06","t07","t08","t23","t24","t26","t30","t35"}
base, arw = collections.defaultdict(list), collections.defaultdict(list)
for f in glob.glob("logs/**/t*_crewai_r*_*.json", recursive=True):
    if "archive" in f:
        continue
    m = PAT.match(os.path.basename(f))
    if not m or m.group(1) not in want:
        continue
    log = json.load(open(f, encoding="utf-8"))
    ans = str(log.get("final_answer", "")).replace("\n", " ")[:40]
    (arw if log.get("arw_retries") is not None else base)[m.group(1)].append(ans)
for t in sorted(want):
    print(t, "| expected:", json.load(open(f"tasks/{t}.json", encoding="utf-8"))["expected"])
    print("   baseline:", collections.Counter(base[t]).most_common(4))
    print("   arw     :", collections.Counter(arw[t]).most_common(4))
