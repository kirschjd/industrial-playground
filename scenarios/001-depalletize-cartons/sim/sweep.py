"""Test 1 (SIM-K): which robot placements can plan all 45 cycles without collision."""
import json, sys, time
from multiprocessing import Pool
import numpy as np
from cell import Planner, schedule, N

def one(dh):
    d, h = dh
    t = time.time()
    plan = Planner(d, h).plan()
    out = dict(d=d, h=h, ok=plan["ok"], cartons_planned=plan["done"], fail=plan["fail"])
    if plan["ok"]:
        _, total, _ = schedule(plan)
        out["rate_per_min"] = round(N / total * 60, 2)
    out["plan_s"] = round(time.time() - t, 1)
    return out

if __name__ == "__main__":
    grid = [(d, h) for d in (0.15, 0.30, 0.45, 0.60) for h in (0.3, 0.5, 0.7, 0.9, 1.1, 1.3)]
    with Pool(8) as p:
        res = p.map(one, grid)
    json.dump(res, open(sys.argv[1], "w"), indent=1)
    for r in res:
        print(r)
