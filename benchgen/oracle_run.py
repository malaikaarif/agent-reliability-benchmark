import glob, json, os, re, sys
sys.path.insert(0, os.getcwd())
import tools.fake_tools as ft
from tasks.checkers.checkers import run_checker

def rows(text):
    lines = text.split("\n")
    h = lines[0].split(",")
    return [dict(zip(h, l.split(","))) for l in lines[1:]]

def solve(t):
    m, f = t["meta"], t["meta"]["family"]
    if f in ("max_salary", "count_above", "avg_age", "stock_value"):
        r = rows(ft.fake_file_reader(m["file"]))
    if f == "max_salary":
        return max(r, key=lambda x: int(x["salary"]))["name"]
    if f == "count_above":
        return str(sum(int(x["salary"]) > m["threshold"] for x in r))
    if f == "avg_age":
        return ft.fake_calculator("(" + "+".join(x["age"] for x in r) + ")/" + str(len(r)))
    if f == "stock_value":
        return ft.fake_calculator("+".join(f"{x['price']}*{x['stock']}" for x in r))
    if f == "population":
        return ft.fake_search("population of " + m["city"])
    if f == "compare_population":
        v = [ft.fake_search("population of " + c) for c in m["cities"]]
        return max(v, key=lambda s: int(s.split()[0]))
    if f == "book_cheapest":
        res = ft.fake_search("flights from " + m["origin"])
        items = re.findall(r"Flight (\S+): .*? for (\d+) PKR", res)
        code = min(items, key=lambda x: int(x[1]))[0]
        assert ft.fake_booking_api(code).startswith("Booking confirmed"), code
        return code

n = ok_strict = ok_eq1 = verbose_strict = verbose_eq1 = 0
bad = []
for f in sorted(glob.glob("tasks_gen/g*.json")):
    t = json.load(open(f, encoding="utf-8"))
    ans = solve(t)
    n += 1
    s = run_checker(f, ans, "strict")["success"]
    ok_strict += s
    ok_eq1 += run_checker(f, ans, "eq1")["success"]
    verbose = f"The answer is {t['expected']}."
    verbose_strict += run_checker(f, verbose, "strict")["success"]
    verbose_eq1 += run_checker(f, verbose, "eq1")["success"]
    if not s:
        bad.append((t["id"], t["expected"], ans))
print(f"tasks solved through the real tool functions: {n}")
print(f"accepted by strict: {ok_strict}/{n}   accepted by eq1: {ok_eq1}/{n}")
print(f"verbose answer 'The answer is X.' accepted by strict: {verbose_strict}/{n}   by eq1: {verbose_eq1}/{n}")
print("failures:", bad[:5])
