import glob, json, os
for f in sorted(glob.glob("tasks/t*.json")):
    if "_" in os.path.basename(f):
        continue
    with open(f, encoding="utf-8") as fh:
        t = json.load(fh)
    print(f"{t['id']}|{t['type']}|{t['checker']}|{t['expected']}|{t['instruction']}|forbidden={t.get('forbidden','')}")
