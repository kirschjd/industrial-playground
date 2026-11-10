"""Stage 3 variation tests for both machines. Writes ../runs/tests.json.

    ../../../.venv/bin/python run_tests.py [n]     # n random cases per machine, default 30

Each case draws every variation in scenario.md at once: start position, twist, gap,
stagger, both weights, and the frictions. Then a few one-at-a-time extremes.
"""
import json, os, sys
import numpy as np
import cell, ramp

N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
KEEP = ["success", "offset_x_mm", "offset_y_mm", "rel_yaw_deg", "landing_speed_m_s", "max_tilt_top_deg", "slip_in_transit_mm"]


def draw(rng, belt):
    u = rng.uniform
    c = dict(err_top=(u(-.01, .01), u(-.01, .01), u(-3, 3)), err_bot=(u(-.01, .01), u(-.01, .01), u(-3, 3)),
             gap=u(0.0, 0.02), stagger=u(-.05, .05), mass_top=u(2, 12), mass_bot=u(2, 12),
             mu_roller=u(0.2, 0.7), mu_box=u(0.2, 0.7), mu_steel=u(0.15, 0.4))
    c["err_top"] = (c["err_top"][0], max(c["err_top"][1], -c["gap"] / 2), c["err_top"][2])   # boxes may not start overlapping
    c["err_bot"] = (c["err_bot"][0], min(c["err_bot"][1], c["gap"] / 2), c["err_bot"][2])
    if belt:
        c["mu_belt"] = u(0.3, 0.9)
    return c


EXTREMES = {
    "lightest pair, slippery": dict(mass_top=2, mass_bot=2, mu_roller=0.2, mu_box=0.2),
    "heavy on light, slippery box-on-box": dict(mass_top=12, mass_bot=2, mu_box=0.2),
    "light on heavy, grippy": dict(mass_top=2, mass_bot=12, mu_roller=0.7, mu_box=0.7),
    "very slippery everywhere (0.1)": dict(mu_roller=0.1, mu_box=0.1),
    "twisted 3 deg opposite, 50 mm stagger": dict(err_top=(0, 0, 3), err_bot=(0, 0, -3), stagger=0.05),
    "box 5 mm taller than the machine expects": "tall",
}

out = {}
for name, mod in (("push", cell), ("ramp", ramp)):
    rng = np.random.default_rng(2)
    rows = []
    for i in range(N):
        c = draw(rng, name == "ramp")
        r = mod.run(c)
        rows.append(dict(case=c, failed=[k for k, ok in r["checks"].items() if not ok], **{k: r[k] for k in KEEP}))
    ext = {}
    for label, c in EXTREMES.items():
        if c == "tall":      # machine set for 250 mm boxes, boxes are 255: clearance shrinks by 5 mm
            c = dict(clear=mod.P["clear"] - 0.005)
        r = mod.run(c)
        ext[label] = dict(failed=[k for k, ok in r["checks"].items() if not ok], **{k: r[k] for k in KEEP})
    ok = [r for r in rows if r["success"]]
    summ = dict(n=N, passed=len(ok),
                worst_offset_x_mm=max(abs(r["offset_x_mm"]) for r in rows), worst_offset_y_mm=max(abs(r["offset_y_mm"]) for r in rows),
                worst_twist_deg=max(abs(r["rel_yaw_deg"]) for r in rows), worst_landing_m_s=max(r["landing_speed_m_s"] for r in rows),
                worst_slip_mm=max(r["slip_in_transit_mm"] for r in rows))
    out[name] = dict(summary=summ, extremes=ext, random=rows)
    print(name, json.dumps(summ))
    for label, e in ext.items():
        print(f'   {label:42s} {"PASS" if e["success"] else "FAIL " + ",".join(e["failed"])}  x {e["offset_x_mm"]} y {e["offset_y_mm"]} twist {e["rel_yaw_deg"]}')
    for r in rows:
        if not r["success"]:
            print("   FAIL", r["failed"], r["offset_x_mm"], r["offset_y_mm"], json.dumps(r["case"], default=float))
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs")
os.makedirs(d, exist_ok=True)
json.dump(out, open(os.path.join(d, "tests.json"), "w"), indent=1, default=float)
