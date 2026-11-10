"""Scenario 002, option C: ramp-over stacker. Nothing stops.

x is the direction of travel, y is across the line (left lane is +y), z is up.

Sequence: two boxes ride in side by side -> skewed rollers spread them against the
outer rails (the "split") -> the left box climbs an inclined belt to a deck one box
height up -> the right box carries on at floor level and is steered sideways by
skewed wheels until it runs under the deck, against the same left wall the upper
box is running along -> a speed-trim zone nudges the lower box so the two noses line
up -> the upper box runs off the thin end of the deck onto the lower box, which is
moving at the same speed -> the stack carries on to the destination and stops.

The upper lane (incline and deck) is a belt with a thin (16 mm) nose, modelled as a
moving surface (see belt_xml in sim/conveyor.py). A first attempt used closely spaced
small rollers; the box's leading edge jammed against them at the foot of the incline. Everything in P is
a knob. Rollers are kinematic (see sim/conveyor.py). Sensing is perfect.
"""
import math, os, sys
import numpy as np
import mujoco

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "sim"))
from conveyor import R, PITCH, roller_xml, wheel_row_xml, belt_xml, Zones

P = dict(
    L=0.40, W=0.30, H=0.25,      # box length (along travel), width, height, m
    mass_top=8.0, mass_bot=8.0,  # kg. "top" is the left box, which ends on top
    gap=0.010,                   # starting gap between the boxes, m
    belt_z=0.75,                 # roller top height, m
    v=0.30,                      # conveyor speed, m/s
    accel=1.0,                   # conveyor speed ramp, m/s^2
    mu_roller=0.40,              # box on roller
    mu_belt=0.60,                # box on the upper lane (belt)
    mu_box=0.40,                 # box on box
    mu_steel=0.25,               # box on rails
    skew=5.0,                    # skew of the splitting rollers, degrees
    cross_skew=25.0,             # skew of the wheels that steer the lower box under the deck
    rail_gap=0.020,              # each box ends this far from the centre line after the split, m
    angle=12.0,                  # incline, degrees
    clear=0.010,                 # underside of the deck above the lower box top, m
    trim=1.0,                    # 1 = speed-trim the lower box to line up; 0 = no correction
    trim_dist=0.40,              # distance over which the correction is applied, m
    lead=-0.010,                 # timing offset: aim the upper box this far ahead at hand-over, m.
                                 # -10 mm cancels the 10 mm the box gains tipping off the nose
                                 # (found from the first clean run, as at commissioning)
    dest=3.0,                    # destination zone starts this far past the deck end, m
    err_top=(0.0, 0.0, 0.0), err_bot=(0.0, 0.0, 0.0), stagger=0.0,
    tol_xy=0.025, tol_yaw=5.0,
)
N_SKEW = 10         # splitting rollers (0.75 m)
NOSE = 0.016        # thickness of the upper belt at its nose, m
ZONE_LEN = 0.70
DT = 0.002


def layout(p):
    a = math.radians(p["angle"])
    z_deck = p["belt_z"] + p["H"] + p["clear"] + NOSE
    rise = z_deck - p["belt_z"]
    x_r0 = N_SKEW * PITCH
    x_r1 = x_r0 + rise / math.tan(a)
    i_c = math.ceil(x_r1 / PITCH)                      # first cross row
    cross = (p["W"] + 2 * p["rail_gap"]) / math.tan(math.radians(p["cross_skew"])) + 0.25
    i_s = i_c + math.ceil(cross / PITCH)               # first sync roller
    i_h = i_s + 13                                     # first hand-over roller
    x_deck_end = i_h * PITCH + 0.30
    i_o = math.ceil((x_deck_end + 0.6) / PITCH)        # first outfeed roller
    x_dest = x_deck_end + p["dest"]
    n = math.ceil((x_dest + ZONE_LEN + 0.1) / PITCH)
    lane_len = p["W"] + 0.04
    return dict(a=a, z_deck=z_deck, rise=rise, x_r0=x_r0, x_r1=x_r1, i_c=i_c, i_s=i_s, i_h=i_h, i_o=i_o, n=n,
                x_c0=i_c * PITCH, x_s0=i_s * PITCH, x_h0=i_h * PITCH, x_deck_end=x_deck_end, x_dest=x_dest,
                x_end=n * PITCH, lane_len=lane_len, lane_y=p["rail_gap"] - 0.015 + lane_len / 2,
                rail_y=p["rail_gap"] + p["W"], step=p["clear"] + NOSE)


def build(p):
    g = layout(p)
    z = p["belt_z"]
    part = 'contype="0" conaffinity="1" priority="2" friction="%g 0.005 0.0001"' % p["mu_steel"]
    rx = lambda i: PITCH * (i + 0.5)
    grey, green, belt = "0.55 0.57 0.6 1", "0.45 0.6 0.5 1", "0.25 0.27 0.3 1"
    out, zones = [], dict(infeed=[], cross=[], sync=[], hand=[], out=[], upper=[])
    for i in range(N_SKEW):                                  # split: both lanes, skewed outward
        for side, nm in ((+1, "L"), (-1, "R")):
            out.append(roller_xml(f"{nm}{i}", rx(i), side * g["lane_y"], z, g["lane_len"], p["mu_roller"], side * p["skew"], rgba=green))
            zones["infeed"].append(f"{nm}{i}")
    for i in range(N_SKEW, g["i_c"]):                        # right lane carries straight on
        out.append(roller_xml(f"R{i}", rx(i), -g["lane_y"], z, g["lane_len"], p["mu_roller"], rgba=grey))
        zones["infeed"].append(f"R{i}")
    for i in range(g["i_c"], g["i_s"]):                      # cross: skewed wheels, full width
        x, names = wheel_row_xml(f"X{i}", rx(i), -g["rail_y"] - 0.02, g["rail_y"] + 0.02, z, p["mu_roller"], p["cross_skew"], 6)
        out.append(x); zones["cross"] += names
    for i in range(g["i_s"], g["n"]):                        # lower lane, now under the deck line
        zn = "sync" if i < g["i_h"] else "hand" if i < g["i_o"] else "out"
        col = "0.85 0.6 0.2 1" if zn == "sync" else grey
        out.append(roller_xml(f"B{i}", rx(i), g["lane_y"], z, g["lane_len"], p["mu_roller"], rgba=col))
        zones[zn].append(f"B{i}")
    # upper lane: an inclined belt, then a level deck belt with a thin nose
    a = g["a"]
    out.append(belt_xml("U_incline", g["x_r0"] - 0.03 * math.cos(a), z - 0.03 * math.sin(a), g["x_r1"], g["z_deck"],
                        g["lane_y"], g["lane_len"], p["mu_belt"], thickness=NOSE))
    out.append(belt_xml("U_deck", g["x_r1"], g["z_deck"], g["x_deck_end"], g["z_deck"],
                        g["lane_y"], g["lane_len"], p["mu_belt"], thickness=NOSE))
    zones["upper"] += ["U_incline", "U_deck"]
    ry, xe = g["rail_y"] + 0.005, g["x_end"]
    wall_x0, wall_x1 = g["x_r0"], g["x_deck_end"] + 0.5
    wall_h = (g["rise"] + p["H"] + 0.05) / 2

    def box(name, side, mass, err, lead, rgba):
        y = side * (p["W"] / 2 + p["gap"] / 2) + err[1]
        return (f'<body name="{name}" pos="{0.3 + err[0] + lead:.4f} {y:.4f} {z + p["H"]/2 + 0.001:.4f}" '
                f'euler="0 0 {math.radians(err[2]):.5f}"><freejoint name="{name}"/>'
                f'<geom name="{name}" type="box" size="{p["L"]/2} {p["W"]/2} {p["H"]/2}" mass="{mass}" '
                f'friction="{p["mu_box"]} 0.005 0.0001" rgba="{rgba}"/></body>')

    xml = f"""
<mujoco model="ramp_over_stacker">
  <compiler angle="radian"/>
  <option timestep="{DT}" integrator="implicitfast" cone="elliptic" impratio="10"><flag multiccd="enable"/></option>
  <visual><global offwidth="960" offheight="720"/><quality shadowsize="2048"/><map znear="0.02"/></visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1=".93 .95 .98" rgb2=".6 .66 .75" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1=".82 .83 .85" rgb2=".76 .77 .8" width="256" height="256"/>
    <material name="floor" texture="grid" texrepeat="12 12" reflectance="0.05"/>
  </asset>
  <worldbody>
    <light pos="3 -2 4" dir="-0.1 0.4 -1" diffuse=".8 .8 .8"/><light pos="6 2 3" dir="0 -0.4 -1" diffuse=".4 .4 .4"/>
    <geom type="plane" size="14 6 0.1" material="floor" contype="0" conaffinity="1"/>
    {"".join(out)}
    <!-- left wall: low at the split, tall from the incline to past the deck end. Datum for both boxes. -->
    <geom type="box" size="{xe/2} 0.005 0.04" pos="{xe/2} {ry} {z+0.045}" rgba=".3 .35 .5 1" {part}/>
    <geom type="box" size="{(wall_x1-wall_x0)/2} 0.005 {wall_h}" pos="{(wall_x0+wall_x1)/2} {ry} {z+0.005+wall_h}" rgba=".3 .35 .5 0.35" {part}/>
    <!-- right rail: only as far as the cross zone -->
    <geom type="box" size="{g["x_c0"]/2} 0.005 0.04" pos="{g["x_c0"]/2} {-ry} {z+0.045}" rgba=".3 .35 .5 1" {part}/>
    <geom type="box" size="{xe/2} {g["rail_y"]+0.03} 0.01" pos="{xe/2} 0 {z-2*R-0.02}" rgba=".25 .25 .28 1" contype="0" conaffinity="0"/>
    <geom type="box" size="{ZONE_LEN/2} {g["lane_len"]/2} 0.002" pos="{g["x_dest"]+ZONE_LEN/2} {g["lane_y"]} {z-2*R-0.005}" rgba=".2 .7 .3 1" contype="0" conaffinity="0"/>
    {box("top", +1, p["mass_top"], p["err_top"], p["stagger"], "0.80 0.62 0.40 1")}
    {box("bot", -1, p["mass_bot"], p["err_bot"], 0.0, "0.62 0.46 0.30 1")}
  </worldbody>
</mujoco>"""
    return xml, g, zones


def run(overrides=None, video=None, t_max=60.0):
    p = dict(P); p.update(overrides or {})
    xml, g, zone_names = build(p)
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    zones = Zones(m, zone_names, p["accel"], belts=("upper",))
    bid = {n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n) for n in ("top", "bot")}
    vadr = {n: m.jnt_dofadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in ("top", "bot")}
    for n in ("top", "bot"):
        d.qvel[vadr[n]] = p["v"]
    for zn in zones.v:
        zones.set(zn, p["v"], now=True)
    mujoco.mj_forward(m, d)
    pos = lambda n: d.xpos[bid[n]]
    rot = lambda n: d.xmat[bid[n]].reshape(3, 3)
    yaw = lambda n: math.degrees(math.atan2(rot(n)[1, 0], rot(n)[0, 0]))
    tilt = lambda n: math.degrees(math.acos(max(-1.0, min(1.0, rot(n)[2, 2]))))
    front = lambda n: pos(n)[0] + p["L"] / 2
    v = p["v"]

    renderer, frames, cam = None, [], None
    if video:
        renderer = mujoco.Renderer(m, 720, 960)
        cam = mujoco.MjvCamera(); cam.type = mujoco.mjtCamera.mjCAMERA_FREE
        cam.distance, cam.azimuth, cam.elevation = 3.0, 140, -27

    def frame():
        c = (pos("top") + pos("bot")) / 2
        cam.lookat[:] = [c[0] + 0.15, 0, p["belt_z"] + 0.2]
        renderer.update_scene(d, cam)
        return renderer.render().copy()

    ev = {}
    mt = dict(max_tilt_top=0.0, max_tilt_bot=0.0, land_speed=0.0, min_z=9.9, slip=0.0, max_yaw_bot=0.0, max_yaw_top=0.0)
    state, t_state, trim_until, e_seen, rel0 = "run", 0.0, None, None, None
    for k in range(int(t_max / DT)):
        t = k * DT
        # ---------- controller: two photo-eyes at the start of the sync zone ----------
        if "eye_top" not in ev and front("top") >= g["x_s0"]:
            ev["eye_top"] = t                                   # upper box nose
        if "eye_bot" not in ev and pos("bot")[0] - p["L"] / 2 >= g["x_s0"]:
            ev["eye_bot"] = t                                   # lower box tail: it is now fully on the sync zone
        if e_seen is None and "eye_top" in ev and "eye_bot" in ev:
            top_nose = g["x_s0"] + v * (t - ev["eye_top"])
            bot_nose = g["x_s0"] + p["L"] + v * (t - ev["eye_bot"])
            e_seen = top_nose - bot_nose                        # + means the lower box is behind
            if p["trim"]:
                corr = e_seen - p["lead"]
                vt = min(1.6 * v, max(0.4 * v, v * (1 + corr / p["trim_dist"])))
                zones.set("sync", vt); trim_until = t + p["trim_dist"] / v
        if trim_until is not None and t >= trim_until:
            zones.set("sync", v); trim_until = None
        if "handover" not in ev and pos("top")[0] >= g["x_deck_end"]:
            ev["handover"] = t
        if "stacked" not in ev and "handover" in ev and pos("top")[0] - p["L"] / 2 > g["x_deck_end"] + 0.05:
            ev["stacked"] = t
            rel0 = pos("top")[:2] - pos("bot")[:2]
        if state == "run" and front("bot") >= g["x_dest"] + ZONE_LEN - 0.15:
            zones.set("out", 0.0); state, t_state = "stopping", t
        elif state == "stopping":
            sp = max(np.abs(d.qvel[vadr["top"]:vadr["top"] + 3]).max(), np.abs(d.qvel[vadr["bot"]:vadr["bot"] + 3]).max())
            if t - t_state > 0.6 and sp < 0.005:
                ev["arrived"] = t; state, t_state = "done", t
        elif state == "done" and t - t_state > 0.5:
            break
        zones.step(d, DT)
        mujoco.mj_step(m, d)
        # ---------- measurements ----------
        mt["max_tilt_top"] = max(mt["max_tilt_top"], tilt("top"))
        mt["max_tilt_bot"] = max(mt["max_tilt_bot"], tilt("bot"))
        mt["max_yaw_bot"] = max(mt["max_yaw_bot"], abs(yaw("bot")))
        mt["max_yaw_top"] = max(mt["max_yaw_top"], abs(yaw("top")))
        mt["min_z"] = min(mt["min_z"], pos("top")[2], pos("bot")[2])
        if "handover" in ev and "stacked" not in ev or ("stacked" in ev and t - ev["stacked"] < 0.3):
            mt["land_speed"] = max(mt["land_speed"], -d.qvel[vadr["top"] + 2])
        if rel0 is not None:
            mt["slip"] = max(mt["slip"], float(np.linalg.norm(pos("top")[:2] - pos("bot")[:2] - rel0)))
        if video and k % int(round(1 / 30 / DT)) == 0:
            frames.append(frame())
        if not np.isfinite(d.qpos).all() or min(pos("top")[2], pos("bot")[2]) < 0.3:
            ev["fell"] = t; break

    rel = pos("top") - pos("bot")
    c, s = math.cos(math.radians(yaw("bot"))), math.sin(math.radians(yaw("bot")))
    off_x, off_y = c * rel[0] + s * rel[1], -s * rel[0] + c * rel[1]
    rel_yaw = (yaw("top") - yaw("bot") + 180) % 360 - 180
    x0, x1 = g["x_dest"], g["x_dest"] + ZONE_LEN
    in_zone = all(x0 <= pos(n)[0] - p["L"] / 2 and pos(n)[0] + p["L"] / 2 <= x1 for n in ("top", "bot"))
    checks = dict(
        arrived_and_at_rest="arrived" in ev,
        in_destination_zone=bool(in_zone),
        stacked=bool(abs(rel[2] - p["H"]) < 0.01),
        offset_within_tol=bool(abs(off_x) <= p["tol_xy"] and abs(off_y) <= p["tol_xy"]),
        yaw_within_tol=bool(abs(rel_yaw) <= p["tol_yaw"]),
        upright=bool(tilt("top") < 3 and tilt("bot") < 3),
        stayed_on_conveyor=bool(mt["min_z"] > p["belt_z"]),
    )
    spacing = (g["x_h0"] - g["x_s0"]) + p["L"] + 0.1      # one pair at a time in the sync zone
    res = dict(
        success=all(checks.values()), checks=checks, stuck_in_state=None if state == "done" else state,
        offset_x_mm=round(off_x * 1000, 1), offset_y_mm=round(off_y * 1000, 1), rel_yaw_deg=round(rel_yaw, 2),
        stack_yaw_deg=round(yaw("bot"), 2),
        timing_error_seen_mm=None if e_seen is None else round(e_seen * 1000, 1),
        total_time_s=round(ev.get("arrived", float("nan")), 2),
        time_to_stacked_s=round(ev["stacked"], 2) if "stacked" in ev else None,
        min_pair_spacing_m=round(spacing, 2), max_rate_pairs_per_min=round(60 * v / spacing, 1),
        landing_speed_m_s=round(mt["land_speed"], 3),
        max_tilt_top_deg=round(mt["max_tilt_top"], 1), max_tilt_bot_deg=round(mt["max_tilt_bot"], 1),
        max_yaw_top_deg=round(mt["max_yaw_top"], 1), max_yaw_bot_deg=round(mt["max_yaw_bot"], 1),
        slip_in_transit_mm=round(mt["slip"] * 1000, 1),
        events={k_: round(v_, 2) for k_, v_ in ev.items()},
        stacker_length_m=round(g["x_deck_end"] + 0.6, 2), deck_height_above_belt_mm=round(g["rise"] * 1000),
        step_down_mm=round(g["step"] * 1000), footprint_m=[round(g["x_end"], 2), round(2 * g["rail_y"] + 0.06, 2)],
    )
    if video and frames:
        import imageio
        os.makedirs(os.path.dirname(os.path.abspath(video)), exist_ok=True)
        imageio.mimsave(video, frames, fps=30, macro_block_size=None)
    return res


if __name__ == "__main__":
    import json
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs")
    os.makedirs(out, exist_ok=True)
    r = run(video=os.path.join(out, "ramp_nominal.mp4"))
    json.dump(r, open(os.path.join(out, "ramp_nominal.json"), "w"), indent=1)
    print(json.dumps(r, indent=1))
