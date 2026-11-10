"""Quick what-if on scenario 002. One result card, one video.

    ../../../.venv/bin/python tweak.py <name> key=value [key=value ...]

machine=push (default) is option D, lift and push (cell.py). Baseline card: "baseline".
machine=ramp is option C, ramp-over (ramp.py). Baseline card: "ramp-baseline".

Knobs for machine=ramp (others as below where they apply):
  angle=12            incline, degrees
  cross_skew=25       angle of the wheels that steer the lower box under the deck, degrees
  mu_belt=0.6         friction, box on the upper belt
  clear=10            underside of the deck above the lower box top, mm
  trim=1              0 switches the speed-trim correction off
  trim_dist=400       distance the correction is spread over, mm
  lead=-10            timing offset: aim the upper box this far ahead, mm (-10 is the calibrated baseline)

Knobs for machine=push (all optional; unset ones keep the baseline value in cell.P):
  box=400x300x250     box length x width x height, mm (the machine is resized to fit)
  mass_top=8  mass_bot=8     kg; "top" is the left box, which ends on top
  gap=10              starting gap between the boxes, mm
  v=0.3   accel=1.0   conveyor speed m/s and speed ramp m/s^2
  mu_roller=0.4  mu_box=0.4  mu_steel=0.25   friction: box on roller, box on box, box on rail/pusher
  skew=5              angle of the splitting rollers, degrees
  rail_gap=20         how far the split moves each box from the centre line, mm
  clear=15            lifted box underside above the lower box top, mm
  lift_speed=0.3  push_speed=0.4   peak actuator speeds, m/s
  settle=0.3          wait at the gate before lifting, s
  overpush=0          pusher stops past flush (+) or short (-), mm
  dest=3.0            distance from the gate to the destination zone, m
  err_top=dx,dy,yaw   starting error of the left box, mm, mm, degrees (same for err_bot)
  stagger=0           left box starts this far ahead, mm
  video=1             0 to skip the video
"""
import json, os, sys, time
import cell, ramp

MM = {"gap", "rail_gap", "clear", "overpush", "stagger", "lead", "trim_dist"}
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "runs", "tweaks")
SHOW = [("offset_x_mm", "top box offset along travel, mm"), ("offset_y_mm", "top box offset across, mm"),
        ("rel_yaw_deg", "top box twist, deg"), ("station_cycle_s", "station cycle, s"),
        ("max_rate_pairs_per_min", "max rate, pairs/min"), ("stop_time_s", "time stopped at gate, s"),
        ("total_time_s", "start to destination, s"), ("peak_push_N", "peak push force, N"),
        ("peak_lift_N", "peak lift force, N"), ("landing_speed_m_s", "landing speed, m/s"),
        ("max_tilt_top_deg", "top box worst tilt, deg"), ("slip_in_transit_mm", "slip in transit, mm")]
SHOW_RAMP = [("offset_x_mm", "top box offset along travel, mm"), ("offset_y_mm", "top box offset across, mm"),
             ("rel_yaw_deg", "top box twist, deg"), ("timing_error_seen_mm", "timing error before trim, mm"),
             ("max_rate_pairs_per_min", "max rate (from layout), pairs/min"), ("time_to_stacked_s", "start to stacked, s"),
             ("total_time_s", "start to destination, s"), ("landing_speed_m_s", "landing speed, m/s"),
             ("max_tilt_top_deg", "top box worst tilt, deg"), ("max_yaw_bot_deg", "lower box worst twist, deg"),
             ("slip_in_transit_mm", "slip in transit, mm")]


def parse(kv, mod=cell):
    o = {}
    for k, v in kv.items():
        if k == "box":
            o["L"], o["W"], o["H"] = [float(x) / 1000 for x in v.split("x")]
        elif k in ("err_top", "err_bot"):
            a = [float(x) for x in v.split(",")]
            o[k] = (a[0] / 1000, a[1] / 1000, a[2])
        elif k in MM:
            o[k] = float(v) / 1000
        elif k in mod.P:
            o[k] = float(v)
        else:
            raise SystemExit(f"unknown knob: {k}")
    return o


def card(name, kv, video=True):
    t0 = time.time()
    out = os.path.join(OUT, name); os.makedirs(out, exist_ok=True)
    kv = dict(kv)
    machine = kv.pop("machine", "push")
    mod = ramp if machine == "ramp" else cell
    r = mod.run(parse(kv, mod), video=os.path.join(out, "video.mp4") if video else None)
    c = dict(name=name, machine=machine, changes=kv, outcome="PASS" if r["success"] else "FAIL",
             failed=[k for k, ok in r["checks"].items() if not ok], **r)
    c["wall_s"] = round(time.time() - t0, 1)
    json.dump(c, open(os.path.join(out, "card.json"), "w"), indent=1, default=float)
    return c


def show(c, base):
    print(f'== {c["name"]}: {c["outcome"]}   changes: {c["changes"] or "none (baseline)"}')
    if c["failed"]:
        print("   failed checks:", ", ".join(c["failed"]), "| stuck in:", c["stuck_in_state"])
    for key, label in (SHOW_RAMP if c.get("machine") == "ramp" else SHOW):
        b = f'   (baseline {base[key]})' if base and base.get(key) != c[key] else ""
        print(f"   {label:34s} {c[key]}{b}")
    print(f'   took {c["wall_s"]} s')


if __name__ == "__main__":
    name = sys.argv[1]
    kv = dict(a.split("=", 1) for a in sys.argv[2:])
    video = kv.pop("video", "1") != "0"
    bname = "ramp-baseline" if kv.get("machine") == "ramp" else "baseline"
    bfile = os.path.join(OUT, bname, "card.json")
    base = json.load(open(bfile)) if os.path.exists(bfile) and name != bname else None
    show(card(name, kv, video), base)
