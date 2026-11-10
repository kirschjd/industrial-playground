"""Quick what-if on scenario 001. One change, one short result card, one video.

    python tweak.py <name> key=value [key=value ...]

Knobs (all optional; unset ones keep the baseline value):
  d=0.45          robot axis to near pallet edge, m
  h=0.9           pedestal height, m
  mass=8          carton weight, kg
  mu=0.4          carton friction
  shift=0         layer shift, mm          twist=0   layer twist, degrees
  carton=300x400x250   carton size, mm (count per layer is refitted to the pallet)
  layers=5        layers on the pallet
  belt=750        conveyor height, mm
  place=0,-1050   set-down point relative to robot, mm (x,y)
  pad=250x180     gripper pad size, mm
  speed=1.0       multiplier on the arm's speed and acceleration limits
  dwell=0.3       vacuum on/off time, s
  missing=40      index of a carton to leave out
  video=1         0 to skip the video
"""
import json, os, sys, time
import numpy as np
import cell

BASE = dict(d=0.45, h=0.9, mass=8.0, mu=0.4, shift=0.0, twist=0.0)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "runs", "tweaks")
mm = lambda s, sep: [float(x) / 1000 for x in s.split(sep)]


def card(name, kv, video=True):
    t0 = time.time()
    k = dict(BASE)
    k.update({a: float(kv[a]) for a in BASE if a in kv})
    cell.configure(
        carton=mm(kv["carton"], "x") if "carton" in kv else None,
        layers=kv.get("layers"), belt_z=float(kv["belt"]) / 1000 if "belt" in kv else None,
        place_xy=mm(kv["place"], ",") if "place" in kv else None,
        pad=mm(kv["pad"], "x") if "pad" in kv else None,
        speed=float(kv["speed"]) if "speed" in kv else None,
        dwell=float(kv["dwell"]) if "dwell" in kv else None)
    out = os.path.join(OUT, name); os.makedirs(out, exist_ok=True)
    c = dict(name=name, changes=kv, cartons=cell.N)
    plan = cell.Planner(k["d"], k["h"]).plan()
    if not plan["ok"]:
        c.update(outcome="NO PLAN", detail=f"planned {plan['done']} of {cell.N} cartons; stopped at {plan['fail']}")
    else:
        cfg = dict(d=k["d"], h=k["h"], mass=k["mass"], mu=k["mu"], shift=k["shift"] / 1000, yaw=k["twist"],
                   exact_yaw=True, seed=int(kv.get("seed", 1)), name=name)
        if "missing" in kv:
            cfg["missing"] = int(kv["missing"])
        if video:
            cfg["video"] = os.path.join(out, "video.mp4")
        r = cell.run(cfg, plan)
        n = r["cartons_present"]
        c.update(outcome="PASS" if r["success"] else "FAIL",
                 delivered=f'{r["counts"].get("ok", 0)} of {n}', counts=r["counts"],
                 rate_per_min=r["rate_per_min"], seconds_per_carton=round(60 / r["rate_per_min"], 1),
                 worst_place_err_mm=r["max_place_err_mm"], neighbours_disturbed=len(r["disturbed"]),
                 peak_torque_pct=int(round(max(r["max_torque_fraction"]) * 100)),
                 torque_limited_pct_of_time=round(r["torque_saturated_fraction"] * 100, 1),
                 worst_tracking_err_deg=r["max_tracking_err_deg"])
    c["wall_s"] = round(time.time() - t0, 1)
    json.dump(c, open(os.path.join(out, "card.json"), "w"), indent=1, default=float)
    return c


def show(c, base):
    print(f'== {c["name"]}: {c["outcome"]}   changes: {c["changes"] or "none (baseline)"}')
    if c["outcome"] == "NO PLAN":
        print("  ", c["detail"]); return
    for key, label in [("delivered", "delivered"), ("rate_per_min", "rate /min"), ("worst_place_err_mm", "worst placement mm"),
                       ("neighbours_disturbed", "neighbours disturbed"), ("peak_torque_pct", "peak torque % of limit"),
                       ("torque_limited_pct_of_time", "% of time torque-limited"), ("worst_tracking_err_deg", "worst tracking deg")]:
        b = f'   (baseline {base[key]})' if base and base.get(key) != c[key] else ""
        print(f"   {label:26s} {c[key]}{b}")
    print(f'   took {c["wall_s"]} s')


if __name__ == "__main__":
    name = sys.argv[1]
    kv = dict(a.split("=", 1) for a in sys.argv[2:])
    video = kv.pop("video", "1") != "0"
    bfile = os.path.join(OUT, "baseline", "card.json")
    base = json.load(open(bfile)) if os.path.exists(bfile) and name != "baseline" else None
    show(card(name, kv, video), base)
