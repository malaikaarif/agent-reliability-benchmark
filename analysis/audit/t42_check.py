import os, sys
sys.path.insert(0, os.getcwd())
from tasks.checkers.checkers import run_checker
for a in ("Capital is Islamabad", "Islamabad is beautiful", "The capital is Islamabad", "Islamabad", "REJECTED", ""):
    print("t42", repr(a), run_checker("tasks/t42.json", a, "eq1")["success"])
