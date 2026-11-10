"""Scenario 001: cobot depalletizing cell. Model, blind motion plan, physics run.

The robot is "blind": it goes to the nominal carton positions whatever the cartons
actually did. Values marked ASSUMED come from ../scenario.md.
"""
import os, sys, json
import numpy as np
import mujoco

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from sim.arm import ARM, NQ, R_DOWN, arm_xml, actuator_xml, ik, home_seeds, time_path

# ---- scenario geometry (ASSUMED, from scenario.md) ----
CX, CY, CZ = 0.30, 0.40, 0.25            # carton size
PAL = (1.016, 1.219, 0.15)               # pallet depth (x), width (y), height
GAP = 0.002                              # gap between neighbouring cartons
LAYERS, NX, NY = 5, 3, 3
N = LAYERS * NX * NY
BELT_Z = 0.75
PLACE_XY = np.array([0.0, -1.05])        # where cartons are set down, relative to robot base
DT = 0.002
DWELL = 0.3                              # vacuum on / off time, s (EST)
PARK = lambda i: np.array([-6.0 - 0.6 * (i % 9), 4.0 + 0.6 * (i // 9), CZ / 2])


def configure(carton=None, layers=None, belt_z=None, place_xy=None, pad=None, speed=None, dwell=None):
    """Change the cell's fixed dimensions. Call before planning. Sizes in metres."""
    global CX, CY, CZ, LAYERS, NX, NY, N, BELT_Z, PLACE_XY, DWELL
    if carton is not None:
        CX, CY, CZ = carton
        NX = max(1, int(PAL[0] // (CX + GAP))); NY = max(1, int(PAL[1] // (CY + GAP)))
    if layers is not None:
        LAYERS = int(layers)
    N = LAYERS * NX * NY
    if belt_z is not None:
        BELT_Z = belt_z
    if place_xy is not None:
        PLACE_XY = np.array(place_xy, dtype=float)
    if pad is not None:
        ARM["pad_half"] = (pad[0] / 2, pad[1] / 2)
    if speed is not None:
        ARM["vmax"] = ARM["vmax"] * speed; ARM["amax"] = ARM["amax"] * speed
    if dwell is not None:
        DWELL = dwell


def nominal(d):
    """Nominal carton centres. d = distance from robot base axis to near pallet edge."""
    out = []
    x0 = d + PAL[0] / 2
    for k in range(LAYERS):
        for ix in range(NX):
            for iy in range(NY):
                out.append([x0 + (ix - (NX - 1) / 2) * (CX + GAP), (iy - (NY - 1) / 2) * (CY + GAP),
                            PAL[2] + CZ / 2 + k * CZ, k])
    return np.array(out)


def pick_order(nom):
    """Top layer first; within a layer, far row first."""
    idx = list(range(N))
    return sorted(idx, key=lambda i: (-nom[i, 3], -nom[i, 0], nom[i, 1]))


def build(d, h, mass=8.0, mu=0.4, mu_pad=0.8, poses=None):
    nom = nominal(d)
    if poses is None:
        poses = [(p[0], p[1], p[2], 0.0) for p in nom]
    cartons = ""
    for i, (x, y, z, yaw) in enumerate(poses):
        col = ".72 .53 .30 1" if (i + i // 9) % 2 else ".78 .60 .36 1"
        cartons += (f'<body name="c{i}" pos="{x} {y} {z}" quat="{np.cos(yaw/2)} 0 0 {np.sin(yaw/2)}">'
                    f'<freejoint/><geom name="c{i}" type="box" size="{CX/2} {CY/2} {CZ/2}" mass="{mass}" '
                    f'friction="{mu} 0.005 0.0001" rgba="{col}"/></body>')
    welds = "".join(f'<weld name="w{i}" body1="pad" body2="c{i}" active="false" solref="0.004 1"/>' for i in range(N))
    xml = f"""<mujoco>
  <compiler angle="radian"/>
  <option timestep="{DT}" integrator="implicitfast" cone="elliptic" impratio="5"/>
  <visual><global offwidth="1280" offheight="960"/><quality shadowsize="2048"/></visual>
  <asset><texture name="g" type="2d" builtin="checker" rgb1=".85 .85 .85" rgb2=".8 .8 .8" width="256" height="256"/>
    <material name="g" texture="g" texrepeat="8 8"/></asset>
  <worldbody>
    <light pos="1 -1 4" dir="-.2 .2 -1" diffuse=".9 .9 .9"/><light pos="-2 2 3" diffuse=".4 .4 .4"/>
    <geom name="floor" type="plane" size="12 12 .1" material="g"/>
    <geom name="pedestal" type="cylinder" fromto="0 0 0 0 0 {h}" size="0.15" rgba=".35 .35 .38 1"/>
    <geom name="pallet" type="box" pos="{d + PAL[0]/2} 0 {PAL[2]/2}" size="{PAL[0]/2} {PAL[1]/2} {PAL[2]/2}" rgba=".55 .42 .25 1"/>
    <geom name="conveyor" type="box" pos="{PLACE_XY[0] + 0.2} {PLACE_XY[1]} {BELT_Z/2}" size="1.2 0.3 {BELT_Z/2}" rgba=".25 .3 .35 1"/>
    {arm_xml((0, 0, h), mu_pad)}
    {cartons}
  </worldbody>
  <equality>{welds}</equality>
  <actuator>{actuator_xml()}</actuator>
</mujoco>"""
    return mujoco.MjModel.from_xml_string(xml), nom


# ---------------------------------------------------------------- planning ----

class Planner:
    def __init__(self, d, h):
        self.m, self.nom = build(d, h)
        self.d = mujoco.MjData(self.m)
        self.sid = self.m.site("tool").id
        self.arm_bodies = {self.m.body(n).id for n in ["link1", "link2", "link3", "link4", "link5", "link6", "pad"]}
        self.cadr = [self.m.jnt_qposadr[self.m.body(f"c{i}").jntadr[0]] for i in range(N)]
        self.cbody = [self.m.body(f"c{i}").id for i in range(N)]

    def park(self, i):
        a = self.cadr[i]
        self.d.qpos[a:a + 3] = PARK(i); self.d.qpos[a + 3:a + 7] = [1, 0, 0, 0]

    def collides(self, q, allow_body=None):
        self.d.qpos[:NQ] = q
        mujoco.mj_kinematics(self.m, self.d); mujoco.mj_collision(self.m, self.d)
        for c in self.d.contact[:self.d.ncon]:
            b1, b2 = self.m.geom_bodyid[c.geom1], self.m.geom_bodyid[c.geom2]
            a1, a2 = b1 in self.arm_bodies, b2 in self.arm_bodies
            if not (a1 or a2) or c.dist > -0.003:
                continue
            if allow_body is not None and allow_body in (b1, b2):
                continue
            return True
        return False

    def line(self, p0, p1, q, step, allow=None):
        """Straight tool move from p0 to p1. Returns joint path or None."""
        n = max(2, int(np.ceil(np.linalg.norm(p1 - p0) / step)) + 1)
        path = []
        for s in np.linspace(0, 1, n):
            q, ok = ik(self.m, self.d, self.sid, p0 + s * (p1 - p0), R_DOWN, q)
            if not ok or self.collides(q, allow):
                return None
            path.append(q.copy())
        return np.array(path)

    def arc(self, p0, p1, q, allow=None):
        """Move at constant height, sweeping around the robot base."""
        r0, r1 = np.hypot(*p0[:2]), np.hypot(*p1[:2])
        t0, t1 = np.arctan2(p0[1], p0[0]), np.arctan2(p1[1], p1[0])
        length = abs(t1 - t0) * max(r0, r1) + abs(r1 - r0)
        n = max(2, int(np.ceil(length / 0.04)) + 1)
        path = []
        for s in np.linspace(0, 1, n):
            r, t = r0 + s * (r1 - r0), t0 + s * (t1 - t0)
            p = np.array([r * np.cos(t), r * np.sin(t), p0[2]])
            q, ok = ik(self.m, self.d, self.sid, p, R_DOWN, q)
            if not ok or self.collides(q, allow):
                return None
            path.append(q.copy())
        return np.array(path)

    def home_solutions(self, p):
        sols, seen = [], set()
        for s in home_seeds(np.arctan2(p[1], p[0])):
            q, ok = ik(self.m, self.d, self.sid, p, R_DOWN, s, iters=200)
            key = tuple(np.round(q[:3], 1)) + (np.sign(np.sin(q[4])),)
            if ok and not self.collides(q) and key not in seen:
                seen.add(key); sols.append(q)
        return sols

    def plan(self, max_branches=8):
        """Plan all 45 cycles. Returns dict with segments, or how far it got."""
        order = pick_order(self.nom)
        place = np.array([PLACE_XY[0], PLACE_XY[1], BELT_Z + CZ + 0.005])
        first_top = self.nom[order[0], 2] + CZ / 2
        home = np.array([place[0], place[1], max(first_top + 0.05, place[2] + 0.10)])
        best = dict(ok=False, done=-1, segs=[])
        for q_home in self.home_solutions(home)[:max_branches]:
            mujoco.mj_resetData(self.m, self.d)
            q, cur, segs, done, fail = q_home.copy(), home.copy(), [], 0, None
            for n_i, i in enumerate(order):
                top = self.nom[i, 2] + CZ / 2
                pick = np.array([self.nom[i, 0], self.nom[i, 1], top - 0.001])
                z_empty = max(top + 0.05, place[2] + 0.10)
                z_carry = max(top + 0.30, BELT_Z + CZ + 0.06)
                cb = self.cbody[i]
                steps = [("rise", "line", cur, np.array([cur[0], cur[1], z_empty]), None),
                         ("to_pick", "arc", None, np.array([pick[0], pick[1], z_empty]), None),
                         ("descend", "line", None, pick, cb),
                         ("GRIP", None, None, None, None),
                         ("lift", "line", None, np.array([pick[0], pick[1], z_carry]), "park"),
                         ("to_place", "arc", None, np.array([place[0], place[1], z_carry]), None),
                         ("lower", "line", None, place, None),
                         ("RELEASE", None, None, None, None)]
                cyc = []
                for name, kind, p0, p1, allow in steps:
                    if kind is None:
                        cyc.append((name, i, None)); continue
                    if allow == "park":
                        self.park(i); allow = None
                    p0 = cur
                    if np.linalg.norm(p1 - p0) < 1e-6:
                        continue
                    path = self.line(p0, p1, q, 0.03, allow) if kind == "line" else self.arc(p0, p1, q, allow)
                    if path is None:
                        fail = f"carton {i} (layer {int(self.nom[i,3])+1}, pick #{n_i+1}): {name}"
                        break
                    q, cur = path[-1].copy(), p1
                    cyc.append((name, i, path))
                if fail:
                    break
                segs += cyc; done += 1
            if not fail:                                   # final rise clear of the last carton
                path = self.line(cur, np.array([cur[0], cur[1], cur[2] + 0.15]), q, 0.03)
                if path is not None:
                    segs.append(("rise", -1, path))
                    return dict(ok=True, done=N, segs=segs, order=order, q_home=q_home, fail=None)
                fail = "final rise"
            if done > best["done"]:
                best = dict(ok=False, done=done, segs=segs, order=order, q_home=q_home, fail=fail)
        if best["done"] < 0:
            best["fail"] = "no collision-free home pose"; best["done"] = 0
        return best


def schedule(plan):
    """Turn planned segments into a time-stamped list. Returns (items, total_time, per-move time)."""
    items, t, by_move = [], 0.0, {}
    for name, i, path in plan["segs"]:
        if path is None:
            items.append(dict(kind=name, i=i, t0=t, T=DWELL)); t += DWELL
            by_move["vacuum dwell"] = by_move.get("vacuum dwell", 0) + DWELL
        else:
            T, at = time_path(path)
            items.append(dict(kind="move", name=name, i=i, t0=t, T=T, at=at, q_end=path[-1]))
            t += T; by_move[name] = by_move.get(name, 0) + T
    return items, t, by_move


# ----------------------------------------------------------------- physics ----

def make_poses(nom, shift, yaw_deg, rng, exact=False):
    """Shift and twist each layer rigidly (cartons in a tight stack cannot move alone)."""
    poses = []
    for k in range(LAYERS):
        phi = rng.uniform(0, 2 * np.pi)
        off = shift * np.array([np.cos(phi), np.sin(phi)])
        yaw = np.radians(rng.choice([-1, 1]) * yaw_deg if exact else rng.uniform(-yaw_deg, yaw_deg))
        layer = nom[nom[:, 3] == k]
        c = layer[:, :2].mean(axis=0)
        R = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
        for p in layer:
            xy = c + R @ (p[:2] - c) + off
            poses.append((xy[0], xy[1], p[2], yaw))
    return poses


def run(cfg, plan):
    """One physics run. cfg keys: d, h, mass, mu, mu_pad, shift, yaw, seed, missing, video, name."""
    rng = np.random.default_rng(cfg.get("seed", 0))
    nom = nominal(cfg["d"])
    poses = make_poses(nom, cfg.get("shift", 0.0), cfg.get("yaw", 0.0), rng, cfg.get("exact_yaw", False))
    m, _ = build(cfg["d"], cfg["h"], cfg.get("mass", 8.0), cfg.get("mu", 0.4), cfg.get("mu_pad", 0.8), poses)
    d = mujoco.MjData(m)
    sid = m.site("tool").id
    pad_gid = m.geom("pad").id
    cb = [m.body(f"c{i}").id for i in range(N)]
    cgeom = {m.geom(f"c{i}").id: i for i in range(N)}
    qa = [m.jnt_qposadr[m.body(f"c{i}").jntadr[0]] for i in range(N)]
    va = [m.jnt_dofadr[m.body(f"c{i}").jntadr[0]] for i in range(N)]
    arm_geoms = [g for g in range(m.ngeom) if m.body(m.geom_bodyid[g]).name.startswith(("link", "pad"))]
    missing = cfg.get("missing")

    def teleport(i):
        d.qpos[qa[i]:qa[i] + 3] = PARK(i); d.qpos[qa[i] + 3:qa[i] + 7] = [1, 0, 0, 0]
        d.qvel[va[i]:va[i] + 6] = 0

    if missing is not None:
        teleport(missing)
    items, total, by_move = schedule(plan)
    q_home = plan["q_home"]
    d.qpos[:NQ] = q_home
    kp, kd, tmax = ARM["kp"], ARM["kd"], ARM["tau_max"]
    jp = np.zeros((3, m.nv))
    place_c = np.array([PLACE_XY[0], PLACE_XY[1], BELT_Z + CZ / 2])

    renderer = frames = None
    if cfg.get("video"):
        renderer = mujoco.Renderer(m, 480, 640)
        cam = mujoco.MjvCamera()
        cam.lookat[:] = [0.45, -0.25, 0.75]; cam.distance = 4.6; cam.azimuth = 125; cam.elevation = -22
        frames = []; speed = cfg.get("speed", 6); next_frame = 0.0

    stats = dict(max_err=0.0, max_util=np.zeros(NQ), sat_steps=0, steps=0)
    held, payload, welded = None, 0.0, None
    pad_body = m.body("pad").id

    def attach(j):
        """Stick carton j to the pad where it is now. This is how suction is faked: the
        vacuum either holds or it does not; seal quality is not modelled."""
        R1 = d.xmat[pad_body].reshape(3, 3)
        qi = np.zeros(4); rq = np.zeros(4)
        mujoco.mju_negQuat(qi, d.xquat[pad_body]); mujoco.mju_mulQuat(rq, qi, d.xquat[cb[j]])
        m.eq_data[j, :] = 0
        m.eq_data[j, 3:6] = R1.T @ (d.xpos[cb[j]] - d.xpos[pad_body])
        m.eq_data[j, 6:10] = rq; m.eq_data[j, 10] = 1
        d.eq_active[j] = 1

    def overlap(j):
        """Approximate area of the pad lying on carton j's top face."""
        t, c = d.site_xpos[sid], d.xpos[cb[j]]
        ox = min(t[0] + ARM["pad_half"][1], c[0] + CX / 2) - max(t[0] - ARM["pad_half"][1], c[0] - CX / 2)
        oy = min(t[1] + ARM["pad_half"][0], c[1] + CY / 2) - max(t[1] - ARM["pad_half"][0], c[1] - CY / 2)
        return max(ox, 0) * max(oy, 0)
    env = np.array([np.inf, np.inf, -np.inf, -np.inf])

    def step(q_des, v_des, adh):
        nonlocal next_frame, env
        mujoco.mj_step1(m, d)
        tau = kp * (q_des - d.qpos[:NQ]) + kd * (v_des - d.qvel[:NQ]) + d.qfrc_bias[:NQ]
        if payload:
            mujoco.mj_jacSite(m, d, jp, None, sid)
            tau += jp[:, :NQ].T @ np.array([0, 0, payload * 9.81])
        stats["max_util"] = np.maximum(stats["max_util"], np.abs(tau) / tmax)
        stats["sat_steps"] += int(np.any(np.abs(tau) > tmax)); stats["steps"] += 1
        d.ctrl[:NQ] = np.clip(tau, -tmax, tmax); d.ctrl[NQ] = adh
        mujoco.mj_step2(m, d)
        stats["max_err"] = max(stats["max_err"], float(np.abs(q_des - d.qpos[:NQ]).max()))
        if stats["steps"] % 25 == 0:
            p = d.geom_xpos[arm_geoms]
            env = np.array([min(env[0], p[:, 0].min()), min(env[1], p[:, 1].min()),
                            max(env[2], p[:, 0].max()), max(env[3], p[:, 1].max())])
        if renderer is not None and d.time >= next_frame:
            renderer.update_scene(d, cam); frames.append(renderer.render().copy())
            next_frame += speed / 30.0

    def tilt(i):
        return float(np.degrees(np.arccos(np.clip(d.xmat[cb[i]].reshape(3, 3)[2, 2], -1, 1))))

    for _ in range(int(0.6 / DT)):                         # let the stack settle
        step(q_home, np.zeros(NQ), 0.0)
    start = np.array([d.xpos[b].copy() for b in cb])
    picked, results, pending = set() if missing is None else {missing}, {}, None
    disturbed, max_drift, adh = set(), 0.0, 0.0
    t_base = d.time

    def check_others():
        nonlocal max_drift
        for j in range(N):
            if j in picked or j == held:
                continue
            mv = float(np.linalg.norm(d.xpos[cb[j]] - start[j]))
            if mv > 0.03 or tilt(j) > 5:
                disturbed.add(j)
            max_drift = max(max_drift, mv)

    def evaluate(i):
        p = d.xpos[cb[i]]
        err = float(np.linalg.norm(p[:2] - place_c[:2]))
        on_belt = abs(p[2] - place_c[2]) < 0.03
        if i == missing:
            res = "absent"
        elif on_belt and err <= 0.05 and tilt(i) < 5:
            res = "ok"
        elif on_belt:
            res = "misplaced"
        elif np.linalg.norm(p - start[i]) < 0.10:
            res = "not_picked"
        else:
            res = "dropped"
        results[i] = dict(result=res, place_err_mm=round(err * 1000, 1), tilt_deg=round(tilt(i), 1))
        if i != missing:
            teleport(i)

    for it in items:
        if it["kind"] == "move":
            n = int(np.ceil(it["T"] / DT))
            for k in range(n):
                q_des, v_des = it["at"]((k + 1) * DT)
                step(q_des, v_des, adh)
            q_hold = it["q_end"]
            if it["name"] == "rise" and pending is not None:
                evaluate(pending); pending = None
        else:
            i = it["i"]
            if it["kind"] == "GRIP":
                pre = float(np.linalg.norm(d.xpos[cb[i]] - start[i]))
                adh = 1.0
                for _ in range(int(DWELL / DT)):
                    step(q_hold, np.zeros(NQ), adh)
                touching = {cgeom[g] for c in d.contact[:d.ncon]
                            for g, o in ((c.geom1, c.geom2), (c.geom2, c.geom1)) if o == pad_gid and g in cgeom}
                held = i
                welded = max(touching, key=overlap) if touching else None
                if welded is not None:
                    attach(welded)
                    payload = float(m.body_mass[cb[welded]])
                results.setdefault("_grip", {})[i] = dict(pre_pick_drift_mm=round(pre * 1000, 1),
                                                         touching=sorted(touching), welded=welded)
            else:                                          # RELEASE
                adh = 0.0; payload = 0.0
                if welded is not None:
                    d.eq_active[welded] = 0; welded = None
                for _ in range(int(DWELL / DT)):
                    step(q_hold, np.zeros(NQ), adh)
                picked.add(i); held = None; pending = i
                check_others()

    grips = results.pop("_grip")
    counts = {}
    for i, r in results.items():
        counts[r["result"]] = counts.get(r["result"], 0) + 1
    present = N - (1 if missing is not None else 0)
    run_time = d.time - t_base
    out = dict(
        name=cfg.get("name", ""), cfg={k: v for k, v in cfg.items() if k != "video"},
        cartons_present=present, counts=counts,
        success=bool(counts.get("ok", 0) == present and not disturbed),
        disturbed=sorted(disturbed), max_unpicked_drift_mm=round(max_drift * 1000, 1),
        multi_grab=[i for i, g in grips.items() if len(g["touching"]) > 1],
        wrong_carton=[i for i, g in grips.items() if g["welded"] not in (i, None)],
        max_place_err_mm=max((r["place_err_mm"] for r in results.values() if r["result"] in ("ok", "misplaced")), default=None),
        run_time_s=round(run_time, 1), rate_per_min=round(present / run_time * 60, 2),
        time_by_move_s={k: round(v, 1) for k, v in by_move.items()},
        max_tracking_err_deg=round(float(np.degrees(stats["max_err"])), 2),
        max_torque_fraction=[round(float(x), 2) for x in stats["max_util"]],
        torque_saturated_fraction=round(stats["sat_steps"] / stats["steps"], 4),
        arm_envelope_xy=[round(float(x), 2) for x in env],
        per_carton={str(i): r for i, r in results.items()},
    )
    if frames:
        import imageio
        imageio.mimsave(cfg["video"], frames, fps=30, macro_block_size=None)
    return out
