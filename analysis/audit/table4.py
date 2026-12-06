import glob, json, os, collections
g = collections.defaultdict(list)
for f in sorted(glob.glob("tasks/t*.json")):
    if "_" in os.path.basename(f):
        continue
    t = json.load(open(f, encoding="utf-8"))
    g[t["type"]].append(t)
print("=== Table IV rows ===")
for k, v in g.items():
    tools = sorted({x for t in v for x in t.get("tools", [])})
    print(f"{k} | n={len(v)} | ids: {', '.join(t['id'] for t in v)} | tools: {', '.join(tools)}")
    print("    example:", v[0]["id"], v[0]["instruction"][:110])
