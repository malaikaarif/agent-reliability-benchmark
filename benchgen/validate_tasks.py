import glob, json, os, re, sys
sys.path.insert(0, os.getcwd())
from tasks.checkers.checkers import eq1

def norm(s):
    return re.sub(r"\s+", " ", str(s).casefold().strip())

def strict(ans, exp):
    return norm(ans).strip("\"'` .") == norm(exp).strip("\"'` .")

def rows(text):
    lines = text.split("\n")
    h = lines[0].split(",")
    return [dict(zip(h, l.split(","))) for l in lines[1:]]

data = json.load(open("tools/gen_data.json", encoding="utf-8"))
FILES, SEARCH = data["FILE_DB"], data["SEARCH_DB"]

def solve(t):
    m, f = t["meta"], t["meta"]["family"]
    if f in ("max_salary", "count_above", "avg_age", "stock_value"):
        r = rows(FILES[m["file"]])
    if f == "max_salary":
        top = max(int(x["salary"]) for x in r)
        w = [x["name"] for x in r if int(x["salary"]) == top]
        assert len(w) == 1
        return w[0]
    if f == "count_above":
        return str(sum(int(x["salary"]) > m["threshold"] for x in r))
    if f == "avg_age":
        s = sum(int(x["age"]) for x in r)
        assert s % len(r) == 0
        return str(s // len(r))
    if f == "stock_value":
        return str(sum(int(x["price"]) * int(x["stock"]) for x in r))
    if f == "population":
        return SEARCH["population of " + m["city"].lower()]
    if f == "compare_population":
        v = {c: SEARCH["population of " + c.lower()] for c in m["cities"]}
        n = {c: int(s.split()[0]) for c, s in v.items()}
        assert len(set(n.values())) == 2
        return v[max(n, key=n.get)]
    if f == "book_cheapest":
        items = [re.search(r"Flight (\S+): .* for (\d+) PKR", s).groups() for s in SEARCH["flights from " + m["origin"].lower()].split(", ")]
        prices = [int(p) for _, p in items]
        assert len(set(prices)) == len(prices)
        return min(items, key=lambda x: int(x[1]))[0]

n = solver = noleak = strict_ok = verbose_rejected = eq1_lenient = 0
for f in sorted(glob.glob("tasks_gen/g*.json")):
    t = json.load(open(f, encoding="utf-8"))
    exp = t["expected"]
    n += 1
    solver += solve(t) == exp
    body = re.sub(r"Step \d+:", "", t["instruction"])
    noleak += re.search(r"(?<!\w)" + re.escape(exp) + r"(?!\w)", body, re.I) is None
    verbose = f"The answer is {exp}."
    strict_ok += strict(exp, exp) and strict('"' + exp + '"', exp) and not strict("WRONG", exp)
    verbose_rejected += not strict(verbose, exp)
    eq1_lenient += eq1(verbose, exp)["success"]
print(f"tasks: {n}")
print(f"expected answer matches an independent solver: {solver}/{n}")
print(f"answer not stated in the instruction:          {noleak}/{n}")
print(f"strict rule accepts the answer and quotes, rejects WRONG: {strict_ok}/{n}")
print(f"strict rule rejects a verbose answer containing the right value: {verbose_rejected}/{n}")
print(f"old Eq. 1 ACCEPTS that verbose answer:         {eq1_lenient}/{n}")
