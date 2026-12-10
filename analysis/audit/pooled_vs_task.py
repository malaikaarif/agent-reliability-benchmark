import sys, pandas as pd
d = pd.read_csv(sys.argv[1])
for s in ["langgraph", "crewai"]:
    x = d[d.system == s]
    arw = x[x.condition == "arw"]
    base = x[(x.condition == "base") & x.task.isin(arw.task.unique())]
    pb, pa = base.passed.mean(), arw.passed.mean()
    tb = base.groupby("task").passed.mean().mean()
    ta = arw.groupby("task").passed.mean().mean()
    n = base.groupby("task").size()
    print(f"{s}: tasks={arw.task.nunique()} base runs={len(base)} (per task {n.min()}-{n.max()}) arw runs={len(arw)}")
    print(f"  pooled   base {100*pb:.1f} arw {100*pa:.1f} delta {100*(pa-pb):+.1f}")
    print(f"  task-mean base {100*tb:.1f} arw {100*ta:.1f} delta {100*(ta-tb):+.1f}")
