import glob, json, random
rng = random.Random(4242)
fam = {}
for f in sorted(glob.glob("tasks_gen/g*.json")):
    t = json.load(open(f, encoding="utf-8"))
    fam.setdefault(t["meta"]["family"], []).append(t["id"])
dev, test = [], []
for k in sorted(fam):
    ids = fam[k][:]
    rng.shuffle(ids)
    dev += ids[:5]
    test += ids[5:]
json.dump({"seed": 4242, "dev": sorted(dev), "test": sorted(test)}, open("benchgen/split.json", "w"), indent=1)
print(len(dev), "dev,", len(test), "test")
