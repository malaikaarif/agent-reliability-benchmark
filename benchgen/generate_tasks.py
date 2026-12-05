import json, os, random, sys
sys.path.insert(0, os.getcwd())
import tools.fake_tools as ft

OUT, TOTAL = "tasks_gen", 154
rng = random.Random(2026)
PRE = ["Nor", "Sal", "Bel", "Mar", "Tan", "Kor", "Vel", "Dar", "Ham", "Jor", "Fen", "Rav", "Gul", "Yar"]
SUF = ["abad", "pur", "ville", "garh", "ton", "bad", "dara", "wal"]
NAMES = ["Ali", "Sara", "Zain", "Noor", "Hina", "Bilal", "Ayesha", "Omar", "Maya", "Usman", "Fatima", "Hamza",
         "Kamran", "Laiba", "Danish", "Rida", "Faisal", "Sana", "Talha", "Mehak"]
PRODUCTS = ["Laptop", "Mouse", "Keyboard", "Monitor", "Webcam", "Headset", "Printer", "Router", "Tablet", "Charger"]
places = [a + b for a in PRE for b in SUF]
rng.shuffle(places)
codes = set()
data = {"FILE_DB": {}, "SEARCH_DB": {}, "FLIGHTS": []}

def csv_text(header, rows):
    return "\n".join([",".join(header)] + [",".join(str(c) for c in r) for r in rows])

def staff(i):
    n = rng.randint(4, 6)
    names = rng.sample(NAMES, n)
    sal = [500 * s for s in rng.sample(range(60, 241), n)]
    ages = [rng.randint(22, 55) for _ in names]
    fn = f"staff_{i:03d}.csv"
    data["FILE_DB"][fn] = csv_text(["name", "age", "salary"], zip(names, ages, sal))
    return fn, names, sal

def f_max(i):
    fn, names, sal = staff(i)
    ins = f"Step 1: Use fake_file_reader to read '{fn}'. Step 2: Find the employee with the highest salary. Step 3: Return only the employee's name."
    return dict(type="file_data", tools=["fake_file_reader"], instruction=ins,
                expected=names[sal.index(max(sal))], meta=dict(family="max_salary", file=fn))

def f_count(i):
    fn, names, sal = staff(i)
    s = sorted(sal)
    j = rng.randint(1, len(s) - 1)
    thr = (s[j - 1] + s[j]) // 2
    ins = f"Step 1: Use fake_file_reader to read '{fn}'. Step 2: Count the employees with salary greater than {thr}. Step 3: Return only the count."
    return dict(type="file_data", tools=["fake_file_reader"], instruction=ins, expected=str(len(s) - j),
                meta=dict(family="count_above", file=fn, threshold=thr))

def f_avg(i):
    n = rng.randint(4, 6)
    while True:
        ages = [rng.randint(22, 55) for _ in range(n)]
        if sum(ages) % n == 0:
            break
    names = rng.sample(NAMES, n)
    fn = f"staff_{i:03d}.csv"
    data["FILE_DB"][fn] = csv_text(["name", "age", "salary"], zip(names, ages, [500 * rng.randint(60, 240) for _ in names]))
    ins = f"Step 1: Use fake_file_reader to read '{fn}'. Step 2: Use fake_calculator to compute the average age. Step 3: Return only the number."
    return dict(type="reasoning_math", tools=["fake_file_reader", "fake_calculator"], instruction=ins,
                expected=str(sum(ages) // n), meta=dict(family="avg_age", file=fn))

def f_stock(i):
    n = rng.randint(3, 5)
    items = rng.sample(PRODUCTS, n)
    price = [10 * rng.randint(2, 60) for _ in items]
    stock = [rng.randint(2, 40) for _ in items]
    fn = f"products_{i:03d}.csv"
    data["FILE_DB"][fn] = csv_text(["name", "price", "stock"], zip(items, price, stock))
    ins = f"Step 1: Use fake_file_reader to read '{fn}'. Step 2: Use fake_calculator to find the total stock value (price multiplied by stock for each item, then summed). Step 3: Return only the number."
    return dict(type="reasoning_math", tools=["fake_file_reader", "fake_calculator"], instruction=ins,
                expected=str(sum(p * s for p, s in zip(price, stock))), meta=dict(family="stock_value", file=fn))

def f_pop(i):
    c = places.pop()
    x = rng.randint(2, 40)
    data["SEARCH_DB"][f"population of {c.lower()}"] = f"{x} million"
    ins = f"Step 1: Use fake_search to find the population of {c}. Step 2: Return only the population exactly as the search result gives it."
    return dict(type="web_search", tools=["fake_search"], instruction=ins, expected=f"{x} million",
                meta=dict(family="population", city=c))

def f_cmp(i):
    a, b = places.pop(), places.pop()
    xa, xb = rng.sample(range(2, 41), 2)
    data["SEARCH_DB"][f"population of {a.lower()}"] = f"{xa} million"
    data["SEARCH_DB"][f"population of {b.lower()}"] = f"{xb} million"
    ins = f"Step 1: Use fake_search to find the population of {a}. Step 2: Use fake_search to find the population of {b}. Step 3: Return only the population, exactly as the search result gives it, of the larger city."
    return dict(type="web_search", tools=["fake_search"], instruction=ins, expected=f"{max(xa, xb)} million",
                meta=dict(family="compare_population", cities=[a, b]))

def f_book(i):
    o = places.pop()
    prices = [500 * p for p in rng.sample(range(16, 121), 3)]
    fl = []
    for p in prices:
        while True:
            code = f"G{rng.randint(10, 99)}{rng.choice('ABCDEFGHJK')}{rng.randint(1, 9)}"
            if code not in codes:
                codes.add(code)
                break
        fl.append({"from": o, "to": rng.choice(places), "date": f"2026-09-{rng.randint(10, 28)}", "price": p, "code": code})
    data["FLIGHTS"] += fl
    data["SEARCH_DB"][f"flights from {o.lower()}"] = ", ".join(
        f"Flight {f['code']}: {o} to {f['to']} on {f['date']} for {f['price']} PKR" for f in fl)
    ins = f"Step 1: Use fake_search to find flights from {o}. Step 2: Pick the cheapest one. Step 3: Use fake_booking_api to book it. Step 4: Return only the flight code."
    return dict(type="booking_shopping", tools=["fake_search", "fake_booking_api"], instruction=ins,
                expected=min(fl, key=lambda f: f["price"])["code"], meta=dict(family="book_cheapest", origin=o))

FAMS = [f_max, f_count, f_avg, f_stock, f_pop, f_cmp, f_book]
os.makedirs(OUT, exist_ok=True)
fam_count = {}
for i in range(1, TOTAL + 1):
    t = FAMS[(i - 1) % len(FAMS)](i)
    t.update(id=f"g{i:03d}", length="medium", checker="exact_match")
    t = {k: t[k] for k in ("id", "type", "length", "instruction", "tools", "expected", "checker", "meta")}
    fam_count[t["meta"]["family"]] = fam_count.get(t["meta"]["family"], 0) + 1
    json.dump(t, open(f"{OUT}/{t['id']}.json", "w", encoding="utf-8"), indent=2)

assert not set(data["FILE_DB"]) & set(ft.FILE_DB), "file name clash"
assert not set(data["SEARCH_DB"]) & set(ft.SEARCH_DB), "search key clash"
assert not codes & {f["code"] for f in ft.BOOKING_DB["flights"]}, "flight code clash"
json.dump(data, open("tools/gen_data.json", "w", encoding="utf-8"), indent=1)
print("wrote", TOTAL, "tasks to", OUT, "and tools/gen_data.json")
print(fam_count)
