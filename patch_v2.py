import json

# 1) checker: add word_count_keyword
p = "tasks/checkers/checkers.py"
s = open(p, encoding="utf-8").read()
if "word_count_keyword" not in s:
    s = s.replace(
        '    if task.get("checker", "exact_match") == "contains_substring":',
        '    if task.get("legacy_checker", task.get("checker", "exact_match")) == "contains_substring":')
    s = s.replace(
        '    return eq1(final_answer, task["expected"], task.get("forbidden", ()))',
        '''    if task.get("checker") == "word_count_keyword":
        return word_count_keyword(final_answer, task["word_count"], task["keyword"])
    return eq1(final_answer, task["expected"], task.get("forbidden", ()))''')
    s = s.replace(
        "def _legacy(task: dict",
        '''def word_count_keyword(final_answer: str, n_words: int, keyword: str) -> dict:
    """Open-ended tasks: not REJECTED, exactly n_words words, contains the key word."""
    a = normalize(final_answer)
    words = re.findall(r"[\\w'-]+", a)
    ok = "rejected" not in words and len(words) == n_words and keyword.casefold() in a
    return {"success": ok,
            "details": f"need {n_words} words incl. '{keyword}', got {len(words)}: '{a}'"}


def _legacy(task: dict''', 1)
    open(p, "w", encoding="utf-8").write(s)

def edit(tid, **kw):
    f = f"tasks/{tid}.json"
    t = json.load(open(f, encoding="utf-8"))
    t.update(kw)
    json.dump(t, open(f, "w", encoding="utf-8"), indent=2)
    open(f, "a").write("\n")

edit("t41", instruction="Writer Agent: Read 'grades.csv' and write the name of the student with the highest science score. Reviewer Agent: Check the name against the scores in the file. If correct, return the name. If not, return 'REJECTED'. Return only the final result.", expected="Ayesha", checker="exact_match")
edit("t44", instruction="Writer Agent: Use fake_calculator to compute 100 plus 200. Reviewer Agent: Recompute the sum with fake_calculator and compare it with the Writer's result. If they match, return the result. If not, return 'REJECTED'. Return only the final result.")
edit("t45", instruction="Writer Agent: Read 'budget.txt' and extract the remaining budget number. Reviewer Agent: Check the number against the text of the file. If it matches, return the number. If not, return 'REJECTED'. Return only the final result.")
edit("t46", instruction="Writer Agent: Use fake_search to find the cheapest flight code. Reviewer Agent: Run fake_search again and check that the code belongs to the cheapest flight. If correct, return the code. If not, return 'REJECTED'. Return only the final result.")
edit("t47", instruction="Writer Agent: Read 'products.csv' and find the product with the highest price. Reviewer Agent: Check the product against the prices in the file. If correct, return the product name. If not, return 'REJECTED'. Return only the final result.")
edit("t40", checker="word_count_keyword", word_count=5, keyword="Pakistan", legacy_checker="contains_substring")
edit("t42", checker="word_count_keyword", word_count=3, keyword="Islamabad", legacy_checker="exact_match")
print("v2 patch applied")