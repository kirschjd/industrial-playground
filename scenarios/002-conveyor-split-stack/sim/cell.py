"""Scenario 002, option D: lift-and-push stacker on a two-lane roller conveyor.

x is the direction of travel, y is across the line (left lane is +y), z is up.

Sequence: two boxes ride in side by side -> skewed rollers spread them against the
outer guide rails (the "split") -> both stop at a pop-up gate -> the left lane's
last section is a lift and raises the left box just above the right box -> a side
pusher slides it across onto the right box, against the tall right rail -> gate
drops, the stack drives out on the right lane and stops in the destination zone.

Everything in P is a knob. run(P-overrides) returns a metrics dict and can write a
video. Actuators (lift, pusher, gate) are stiff position servos following a smooth
path; rollers are kinematic (see sim/conveyor.py). Sensing is perfect.
"""
import math, os, sys
import numpy as np
import mujoco

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "sim"))
from conveyor import R, PITCH, roller_xml, Zones, smooth

P = dict(
    L=0.40, W=0.30, H=0.25,      # box length (along travel), width, height, m
    mass_top=8.0, mass_bot=8.0,  # kg. "top" is the left box, which ends on top
    gap=0.010,                   # starting gap between the boxes, m
    belt_z=0.75,                 # roller top height, m
    v=0.30,                      # conveyor speed, m/s
    accel=1.0,                   # conveyor speed ramp, m/s^2
    mu_roller=0.40,              # box on roller
    mu_box=0.40,                 # box on box
    mu_steel=0.25,               # box on rails, gate, pusher
    skew=5.0,                    # skew of the splitting rollers, degrees
    rail_gap=0.020,              # each box ends this far from the centre line, m
    clear=0.015,                 # lifted box underside above the lower box top, m
    lift_speed=0.30, push_speed=0.40,   # peak actuator speeds, m/s
    settle=0.30,                 # wait at the gate before lifting, s
    overpush=0.0,                # pusher stops this far past flush (+) or short (-), m
    dest=3.0,                    # destination zone starts this far past the gate, m
    # starting errors: [dx, dy, yaw_deg] per box, and extra lead of the left box
    err_top=(0.0, 0.0, 0.0), err_bot=(0.0, 0.0, 0.0), stagger=0.0,
    tol_xy=0.025, tol_yaw=5.0,   # success limits
)
N_IN = 14           # rollers before the station (1.05 m); the first N_SKEW are skewed
N_SKEW = 10
ZONE_LEN = 0.70     # destination zone length, m
DT = 0.002


def layout(p):
    n_lift = math.ceil((p["L"] + 0.05) / PITCH)
    k_gate = N_IN + n_lift
    x_gate = k_gate * PITCH
    x_dest = x_gate + p["dest"]
    n_right = math.ceil((x_dest + ZONE_LEN + 0.1) / PITCH)
    lane_len = p["W"] + 0.04
    lane_y = p["rail_gap"] - 0.015 + lane_len / 2
    rail_y = p["rail_gap"] + p["W"]
    return dict(n_lift=n_lift, k_gate=k_gate, x_gate=x_gate, x_dest=x_dest, n_right=n_right,
                lane_len=lane_len, lane_y=lane_y, rail_y=rail_y, x_end=n_right * PITCH,
                lift_h=p["H"] + p["clear"], x_box=x_gate - 0.004 - p["L"] / 2,
                push_home=rail_y + 0.015, push_stroke=rail_y + 0.015 + p["rail_gap"] + p["overpush"])


def build(p):
    g = layout(p)
    z = p["belt_z"]
    part = 'contype="0" conaffinity="1" priority="2" friction="%g 0.005 0.0001"' % p["mu_steel"]
    rx = lambda i: PITCH * (i + 0.5)
    rollers, zones = [], dict(in_L=[], in_R=[], st_R=[], st_L=[], out=[])
    for i in range(N_IN):
        sk = p["skew"] if i < N_SKEW else 0.0
        col = "0.45 0.6 0.5 1" if sk else "0.55 0.57 0.6 1"
        rollers.append(roller_xml(f"L{i}", rx(i), g["lane_y"], z, g["lane_len"], p["mu_roller"], sk, rgba=col))
        zones["in_L"].append(f"L{i}")
    for i in range(g["n_right"]):
        sk = -p["skew"] if i < N_SKEW else 0.0
        col = "0.45 0.6 0.5 1" if sk else "0.55 0.57 0.6 1"
        rollers.append(roller_xml(f"R{i}", rx(i), -g["lane_y"], z, g["lane_len"], p["mu_roller"], sk, rgba=col))
        zones["in_R" if i < N_IN else "st_R" if i < g["k_gate"] else "out"].append(f"R{i}")
    lift_rollers = []
    for i in range(N_IN, g["k_gate"]):
        lift_rollers.append(roller_xml(f"L{i}", rx(i), g["lane_y"], z, g["lane_len"], p["mu_roller"], rgba="0.85 0.6 0.2 1"))
        zones["st_L"].append(f"L{i}")
    xs0, xs1 = N_IN * PITCH, g["x_gate"]
    xm, xh = (xs0 + xs1) / 2, (xs1 - xs0) / 2
    ry, xe = g["rail_y"] + 0.005, g["x_end"]

    def box(name, side, mass, err, lead, rgba):
        y = side * (p["W"] / 2 + p["gap"] / 2) + err[1]
        return (f'<body name="{name}" pos="{0.3 + err[0] + lead:.4f} {y:.4f} {z + p["H"]/2 + 0.001:.4f}" '
                f'euler="0 0 {math.radians(err[2]):.5f}"><freejoint name="{name}"/>'
                f'<geom name="{name}" type="box" size="{p["L"]/2} {p["W"]/2} {p["H"]/2}" mass="{mass}" '
                f'friction="{p["mu_box"]} 0.005 0.0001" rgba="{rgba}"/></body>')

    xml = f"""
<mujoco model="lift_push_stacker">
  <compiler angle="radian"/>
  <option timestep="{DT}" integrator="implicitfast" cone="elliptic" impratio="10"><flag multiccd="enable"/></option>
  <visual><global offwidth="960" offheight="720"/><quality shadowsize="2048"/><map znear="0.02"/></visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1=".93 .95 .98" rgb2=".6 .66 .75" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1=".82 .83 .85" rgb2=".76 .77 .8" width="256" height="256"/>
    <material name="floor" texture="grid" texrepeat="12 12" reflectance="0.05"/>
  </asset>
  <worldbody>
    <light pos="2 2 4" dir="-0.2 -0.4 -1" diffuse=".8 .8 .8"/><light pos="4 -2 3" dir="0 0.4 -1" diffuse=".4 .4 .4"/>
    <geom type="plane" size="12 6 0.1" material="floor" contype="0" conaffinity="1"/>
    {"".join(rollers)}
    <!-- guide rails. Right rail is tall at the station: it is the backstop for the push. -->
    <geom type="box" size="{xe/2} 0.005 0.04" pos="{xe/2} {-ry} {z+0.045}" rgba=".3 .35 .5 1" {part}/>
    <geom type="box" size="{xh+0.03} 0.005 {p["H"]+0.03}" pos="{xm} {-ry} {z+0.005+p["H"]+0.03}" rgba=".3 .35 .5 0.35" {part}/>
    <geom type="box" size="{xs0/2} 0.005 0.04" pos="{xs0/2} {ry} {z+0.045}" rgba=".3 .35 .5 1" {part}/>
    <!-- frame legs, visual only -->
    <geom type="box" size="{xe/2} {g["rail_y"]+0.03} 0.01" pos="{xe/2} 0 {z-2*R-0.02}" rgba=".25 .25 .28 1" contype="0" conaffinity="0"/>
    <body name="lift" pos="0 0 0">
      <joint name="lift" type="slide" axis="0 0 1" damping="50"/>
      <inertial pos="{xm} {g["lane_y"]} {z-0.05}" mass="15" diaginertia="1 1 1"/>
      <geom type="box" size="{xh} {g["lane_len"]/2} 0.008" pos="{xm} {g["lane_y"]} {z-2*R-0.012}" rgba=".85 .6 .2 1" contype="0" conaffinity="0"/>
      <geom type="cylinder" size="0.03 {z/2-0.04}" pos="{xm} {g["lane_y"]} {z/2-0.04}" rgba=".7 .7 .72 1" contype="0" conaffinity="0"/>
      {"".join(lift_rollers)}
    </body>
    <body name="pusher" pos="{xm} {g["push_home"]+0.005} {z+g["lift_h"]+p["H"]/2+0.01}">
      <joint name="pusher" type="slide" axis="0 -1 0" damping="20"/>
      <inertial pos="0 0 0" mass="3" diaginertia="0.1 0.1 0.1"/>
      <geom type="box" size="{p["L"]/2-0.02} 0.005 {p["H"]/2-0.02}" rgba=".8 .25 .2 1" {part}/>
      <geom type="cylinder" size="0.015 0.25" pos="0 0.255 0" euler="{math.pi/2} 0 0" rgba=".7 .7 .72 1" contype="0" conaffinity="0"/>
    </body>
    <body name="gate" pos="{g["x_gate"]} 0 {z+0.03}">
      <joint name="gate" type="slide" axis="0 0 -1" damping="20"/>
      <inertial pos="0 0 0" mass="2" diaginertia="0.1 0.1 0.1"/>
      <geom type="box" size="0.004 {g["rail_y"]} 0.03" rgba=".8 .25 .2 1" {part}/>
    </body>
    <!-- destination zone marker, visual only -->
    <geom type="box" size="{ZONE_LEN/2} {g["lane_len"]/2} 0.002" pos="{g["x_dest"]+ZONE_LEN/2} {-g["lane_y"]} {z-2*R-0.005}" rgba=".2 .7 .3 1" contype="0" conaffinity="0"/>
    {box("top", +1, p["mass_top"], p["err_top"], p["stagger"], "0.80 0.62 0.40 1")}
    {box("bot", -1, p["mass_bot"], p["err_bot"], 0.0, "0.62 0.46 0.30 1")}
  </worldbody>
  <actuator>
    <position name="lift" joint="lift" kp="300000" kv="6000" forcerange="-5000 5000"/>
    <position name="pusher" joint="pusher" kp="100000" kv="1500" forcerange="-2000 2000"/>
    <position name="gate" joint="gate" kp="50000" kv="800" forcerange="-2000 2000"/>
  </actuator>
</mujoco>"""
    return xml, g, zones


class Move:
    """A smooth point-to-point actuator move with a given peak speed."""
    def __init__(self, t0, a, b, vpeak):
        self.t0, self.a, self.b = t0, a, b
        self.T = max(1.5 * abs(b - a) / vpeak, 1e-3)
    def at(self, t):
        return self.a + (self.b - self.a) * smooth((t - self.t0) / self.T)
    def done(self, t):
        return t >= self.t0 + self.T


def run(overrides=None, video=None, still=None, t_max=40.0):
    p = dict(P); p.update(overrides or {})
    xml, g, zone_names = build(p)
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    zones = Zones(m, zone_names, p["accel"])
    bid = {n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n) for n in ("top", "bot", "pusher")}
    qadr = {n: m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in ("top", "bot")}
    vadr = {n: m.jnt_dofadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in ("top", "bot")}
    act = {n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, n) for n in ("lift", "pusher", "gate")}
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

    renderer, frames, cam = None, [], None
    if video or still:
        renderer = mujoco.Renderer(m, 720, 960)
        cam = mujoco.MjvCamera(); cam.type = mujoco.mjtCamera.mjCAMERA_FREE
        cam.distance, cam.azimuth, cam.elevation = 2.7, -140, -30

    def frame():
        c = (pos("top") + pos("bot")) / 2
        cam.lookat[:] = [c[0] + 0.15, 0, p["belt_z"] + 0.15]
        renderer.update_scene(d, cam)
        return renderer.render().copy()

    state, t_state = "infeed", 0.0
    moves = {}
    ctrl = dict(lift=0.0, pusher=0.0, gate=0.0)
    ev, stills = {}, {}
    mt = dict(max_tilt_top=0.0, max_tilt_bot=0.0, peak_push_N=0.0, peak_lift_N=0.0, land_speed=0.0,
              min_z=9.9, bot_shove=0.0, slip_after_stack=0.0)
    rel0 = None
    x_entry = N_IN * PITCH
    nsteps = int(t_max / DT)
    for k in range(nsteps):
        t = k * DT
        # ---------- controller (perfect sensing) ----------
        if "enter" not in ev and max(front("top"), front("bot")) >= x_entry:
            ev["enter"] = t
        if state == "infeed":
            if min(front("top"), front("bot")) >= g["x_gate"] - 0.004 - 0.004:
                state, t_state = "settle", t; ev["at_gate"] = t
        elif state == "settle":
            if t - t_state >= p["settle"]:
                zones.set("st_L", 0.0, now=True); zones.set("st_R", 0.0, now=True)
                bot_y0 = pos("bot")[1]
                moves["lift"] = Move(t, 0.0, g["lift_h"], p["lift_speed"]); state = "lift"
        elif state == "lift":
            if moves["lift"].done(t) and t - moves["lift"].t0 - moves["lift"].T >= 0.05:
                moves["pusher"] = Move(t, 0.0, g["push_stroke"], p["push_speed"]); state = "push"; ev["push_start"] = t
        elif state == "push":
            mt["peak_push_N"] = max(mt["peak_push_N"], abs(d.actuator_force[act["pusher"]]))
            mt["land_speed"] = max(mt["land_speed"], -d.qvel[vadr["top"] + 2])
            if moves["pusher"].done(t) and t - moves["pusher"].t0 - moves["pusher"].T >= 0.15:
                mt["bot_shove"] = abs(pos("bot")[1] - bot_y0)
                rel0 = pos("top")[:2] - pos("bot")[:2]
                moves["pusher"] = Move(t, g["push_stroke"], 0.0, p["push_speed"])
                moves["gate"] = Move(t, 0.0, 0.075, 0.5)
                moves["lift"] = Move(t, g["lift_h"], 0.0, p["lift_speed"])
                state = "release"; ev["stacked"] = t
                if still: stills["stacked"] = frame()
        elif state == "release":
            if moves["gate"].done(t):
                zones.set("st_R", p["v"]); zones.set("out", p["v"]); state = "outfeed"; ev["depart"] = t
        elif state == "outfeed":
            if "clear" not in ev and min(pos("top")[0], pos("bot")[0]) - p["L"] / 2 > g["x_gate"] + 0.02:
                ev["clear"] = t
                moves["gate"] = Move(t, 0.075, 0.0, 0.5)
            if front("bot") >= g["x_dest"] + ZONE_LEN - 0.15:
                zones.set("out", 0.0); state, t_state = "stopping", t
        elif state == "stopping":
            sp = max(np.abs(d.qvel[vadr["top"]:vadr["top"] + 3]).max(), np.abs(d.qvel[vadr["bot"]:vadr["bot"] + 3]).max())
            if t - t_state > 0.6 and sp < 0.005:
                ev["arrived"] = t; state = "done"; t_state = t
        elif state == "done":
            if t - t_state > 0.5:
                break
        if "clear" in ev and "station_free" not in ev and all(mv.done(t) for mv in moves.values()):
            ev["station_free"] = t
            zones.set("st_L", p["v"])
        for n, mv in moves.items():
            ctrl[n] = mv.at(t)
        for n in ctrl:
            d.ctrl[act[n]] = ctrl[n]
        zones.step(d, DT)
        mujoco.mj_step(m, d)
        # ---------- measurements ----------
        if state in ("lift",):
            mt["peak_lift_N"] = max(mt["peak_lift_N"], abs(d.actuator_force[act["lift"]]))
        mt["max_tilt_top"] = max(mt["max_tilt_top"], tilt("top"))
        mt["max_tilt_bot"] = max(mt["max_tilt_bot"], tilt("bot"))
        mt["min_z"] = min(mt["min_z"], pos("top")[2], pos("bot")[2])
        if rel0 is not None:
            mt["slip_after_stack"] = max(mt["slip_after_stack"], float(np.linalg.norm(pos("top")[:2] - pos("bot")[:2] - rel0)))
        if video and k % int(round(1 / 30 / DT)) == 0:
            frames.append(frame())
        if not np.isfinite(d.qpos).all():
            ev["blew_up"] = t; break

    # ---------- evaluation ----------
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
    cycle = ev["station_free"] - ev["enter"] if "station_free" in ev and "enter" in ev else None
    res = dict(
        success=all(checks.values()), checks=checks, stuck_in_state=None if state in ("done",) else state,
        offset_x_mm=round(off_x * 1000, 1), offset_y_mm=round(off_y * 1000, 1), rel_yaw_deg=round(rel_yaw, 2),
        stack_yaw_deg=round(yaw("bot"), 2),
        total_time_s=round(ev.get("arrived", float("nan")), 2),
        station_cycle_s=round(cycle, 2) if cycle else None,
        max_rate_pairs_per_min=round(60 / cycle, 1) if cycle else None,
        stop_time_s=round(ev["depart"] - ev["at_gate"], 2) if "depart" in ev else None,
        peak_push_N=round(mt["peak_push_N"]), peak_lift_N=round(mt["peak_lift_N"]),
        landing_speed_m_s=round(mt["land_speed"], 3),
        max_tilt_top_deg=round(mt["max_tilt_top"], 1), max_tilt_bot_deg=round(mt["max_tilt_bot"], 1),
        bottom_box_shoved_mm=round(mt["bot_shove"] * 1000, 1),
        slip_in_transit_mm=round(mt["slip_after_stack"] * 1000, 1),
        events={k_: round(v_, 2) for k_, v_ in ev.items()},
        footprint_m=[round(g["x_end"], 2), round(2 * g["rail_y"] + 0.06 + 0.5, 2)],
        lift_stroke_mm=round(g["lift_h"] * 1000), push_stroke_mm=round(g["push_stroke"] * 1000),
    )
    if video and frames:
        import imageio
        os.makedirs(os.path.dirname(os.path.abspath(video)), exist_ok=True)
        imageio.mimsave(video, frames, fps=30, macro_block_size=None)
    if still:
        import imageio
        stills["end"] = frame()
        for nm, im in stills.items():
            imageio.imwrite(still.replace(".png", f"_{nm}.png"), im)
    return res


if __name__ == "__main__":
    import json
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs")
    os.makedirs(out, exist_ok=True)
    r = run(video=os.path.join(out, "nominal.mp4"), still=os.path.join(out, "nominal.png"))
    json.dump(r, open(os.path.join(out, "nominal.json"), "w"), indent=1)
    print(json.dumps(r, indent=1))
