import glob, json, collections
for t in ["t06","t24","t29","t36","t42","t46","t23"]:
    d = json.load(open(f"tasks/{t}.json", encoding="utf-8"))
    extra = {k: v for k, v in d.items() if k not in ("id","type","checker","expected","instruction")}
    print(t, "|", d.get("type"), "|", d.get("checker"), "| expected:", d.get("expected"), "| extra:", extra)
    print("   ", d["instruction"][:400])
print()
for k in ("old_prompt", "v2"):
    c = collections.Counter(json.load(open(f, encoding="utf-8")).get("prompt_version") for f in glob.glob(f"dev_runs/{k}/*.json"))
    print(k, "prompt_version:", dict(c))
for f in ("dev_runs/old_prompt/t13_langgraph_r1_20261203_004828.json", "dev_runs/v2/t13_langgraph_r1_20261203_070047.json"):
    print("\n=====", f)
    for k, v in json.load(open(f, encoding="utf-8")).items():
        print(f"  {k}: {json.dumps(v, ensure_ascii=False)[:300]}")
