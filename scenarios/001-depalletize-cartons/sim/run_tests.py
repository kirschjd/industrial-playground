"""Tests 2-5 for scenario 001. Usage: python run_tests.py <runs_dir>

Writes <runs_dir>/results.json, nominal.mp4 and layout.png.
"""
import json, os, sys, pickle
from multiprocessing import Pool
import numpy as np
import mujoco
from cell import Planner, run, build, N

D, H = 0.45, 0.9          # robot placement chosen from sweep.py (middle of the workable region)
PLAN = None

def init(plan_file):
    global PLAN
    PLAN = Planner(D, H).plan()

def one(cfg):
    cfg = dict(d=D, h=H, **cfg)
    return run(cfg, PLAN)

def configs(out):
    c = [dict(name="nominal", group="nominal", video=os.path.join(out, "nominal.mp4"))]
    # scenario variations: 10 mm layer shift, 1 degree layer twist, weight and friction ranges
    s = 0
    for mass in (4.0, 8.0, 12.0):
        for mu in (0.2, 0.4, 0.7):
            s += 1
            c.append(dict(name=f"var m{mass:g} mu{mu:g}", group="variations", mass=mass, mu=mu,
                          shift=0.010, yaw=1.0, seed=s))
    c.append(dict(name="slippery pad", group="variations", mass=12.0, mu=0.2, mu_pad=0.3, shift=0.010, yaw=1.0, seed=20))
    c.append(dict(name="missing carton", group="variations", missing=40, shift=0.010, yaw=1.0, seed=21))
    # misplacement sweep: how far can layers be shifted before blind picking fails
    for shift in (0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.10):
        for seed in (101, 102, 103):
            c.append(dict(name=f"shift {shift*1000:.0f} mm s{seed}", group="misplacement", shift=shift, seed=seed))
    # twist sweep
    for yaw in (1.0, 2.0, 3.0, 5.0):
        for seed in (201, 202):
            c.append(dict(name=f"twist {yaw:g} deg s{seed}", group="twist", yaw=yaw, seed=seed, exact_yaw=True))
    return c

def layout(out):
    m, _ = build(D, H)
    d = mujoco.MjData(m)
    d.qpos[:6] = PLAN["q_home"]
    mujoco.mj_forward(m, d)
    r = mujoco.Renderer(m, 960, 1280)
    cam = mujoco.MjvCamera()
    cam.lookat[:] = [0.6, -0.35, 0.5]; cam.distance = 5.2; cam.azimuth = 90; cam.elevation = -89
    r.update_scene(d, cam)
    import imageio
    imageio.imwrite(os.path.join(out, "layout.png"), r.render())

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    cfgs = configs(out)
    with Pool(8, initializer=init, initargs=(None,)) as p:
        res = p.map(one, cfgs, chunksize=1)
    for c, r in zip(cfgs, res):
        r["group"] = c["group"]
    json.dump(res, open(os.path.join(out, "results.json"), "w"), indent=1, default=float)
    init(None); layout(out)
    for r in res:
        errs = [v["place_err_mm"] for v in r["per_carton"].values() if v["result"] in ("ok", "misplaced")]
        print(f'{r["name"]:22s} {"PASS" if r["success"] else "FAIL"} {r["counts"]} disturbed={len(r["disturbed"])} '
              f'multi={len(r["multi_grab"])} place_err mean/max={np.mean(errs) if errs else 0:.0f}/{max(errs) if errs else 0:.0f} mm '
              f'drift={r["max_unpicked_drift_mm"]} trk={r["max_tracking_err_deg"]} tq={max(r["max_torque_fraction"])} sat={r["torque_saturated_fraction"]}')
