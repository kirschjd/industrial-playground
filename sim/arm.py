"""Generic 6-axis collaborative arm of the 20 kg payload, 1.75 m reach class.

Shared by scenarios. Everything numeric in ARM is EST: link lengths, masses, speed
and torque limits are Claude's recollection of the Universal Robots UR20 datasheet,
not checked against it. Treat the arm as "a cobot of roughly this size".
"""
import numpy as np
import mujoco

ARM = dict(
    d1=0.2363, a2=0.862, a3=0.7287, d5=0.1593, d6=0.1543,   # link geometry, m
    vmax=np.radians([120, 120, 150, 210, 210, 210]),         # joint speed limits, rad/s
    amax=np.array([3.0, 3.0, 4.0, 6.0, 6.0, 6.0]),           # joint accel limits, rad/s^2 (ASSUMED)
    tau_max=np.array([730.0, 730.0, 430.0, 105.0, 105.0, 105.0]),  # joint torque limits, Nm
    kp=np.array([30000.0, 30000.0, 15000.0, 3000.0, 3000.0, 1500.0]),
    kd=np.array([3400.0, 3400.0, 950.0, 150.0, 150.0, 77.0]),
    gripper_mass=2.5,
    pad_half=(0.125, 0.09),                                   # vacuum pad half-size, m
    suction_force=600.0,                                      # N (EST)
)
NQ = 6


def arm_xml(base_xyz, mu_pad=0.8):
    """MJCF for the arm, as a body to place inside <worldbody>."""
    A = ARM
    x, y, z = base_xyz
    px, pz = A["pad_half"]
    tip = A["d6"] + 0.10
    return f"""
    <body name="link1" pos="{x} {y} {z}">
      <joint name="j1" axis="0 0 1" range="-6.283 6.283" armature="5"/>
      <geom type="cylinder" fromto="0 0 0 0 0 {A['d1']}" size="0.10" mass="8" rgba=".75 .78 .82 1"/>
      <geom type="capsule" fromto="0 0 {A['d1']} 0 0.20 {A['d1']}" size="0.09" mass="6" rgba=".3 .5 .8 1"/>
      <body name="link2" pos="0 0.26 {A['d1']}">
        <joint name="j2" axis="0 1 0" range="-6.283 6.283" armature="5"/>
        <geom type="capsule" fromto="0 0 0 {A['a2']} 0 0" size="0.075" mass="20" rgba=".75 .78 .82 1"/>
        <body name="link3" pos="{A['a2']} -0.20 0">
          <joint name="j3" axis="0 1 0" range="-3.1416 3.1416" armature="3"/>
          <geom type="capsule" fromto="0 0 0 {A['a3']} 0 0" size="0.06" mass="12" rgba=".75 .78 .82 1"/>
          <body name="link4" pos="{A['a3']} 0 0">
            <joint name="j4" axis="0 1 0" range="-6.283 6.283" armature="1"/>
            <geom type="capsule" fromto="0 0.04 0 0 0.141 0" size="0.05" mass="5" rgba=".3 .5 .8 1"/>
            <body name="link5" pos="0 0.141 0">
              <joint name="j5" axis="0 0 1" range="-6.283 6.283" armature="1"/>
              <geom type="capsule" fromto="0 0 0 0 0 {-A['d5']}" size="0.05" mass="4" rgba=".75 .78 .82 1"/>
              <body name="link6" pos="0 0 {-A['d5']}">
                <joint name="j6" axis="0 1 0" range="-6.283 6.283" armature="1"/>
                <geom type="cylinder" fromto="0 0.02 0 0 {A['d6']} 0" size="0.05" mass="2" rgba=".3 .5 .8 1"/>
                <geom type="cylinder" fromto="0 {A['d6']} 0 0 {tip} 0" size="0.03" mass="0.5" rgba=".2 .2 .2 1"/>
                <body name="pad" pos="0 {tip + 0.01} 0">
                  <geom name="pad" type="box" size="{px} 0.01 {pz}" mass="{A['gripper_mass'] - 0.5}"
                        friction="{mu_pad} 0.005 0.0001" margin="0.004" gap="0.004" rgba=".1 .1 .1 1"/>
                  <site name="tool" pos="0 0.01 0" quat="0.70710678 -0.70710678 0 0" size="0.01"/>
                </body>
              </body>
            </body>
          </body>
        </body>
      </body>
    </body>"""


def actuator_xml():
    t = ARM["tau_max"]
    s = "".join(
        f'<motor name="m{i+1}" joint="j{i+1}" ctrllimited="true" ctrlrange="{-t[i]} {t[i]}"/>'
        for i in range(NQ))
    s += f'<adhesion name="suction" body="pad" ctrlrange="0 1" gain="{ARM["suction_force"]}"/>'
    return s


# Tool pointing straight down, pad long side along world y.
R_DOWN = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])


def ik(m, d, sid, pos, R, q0, iters=80):
    """Damped least-squares inverse kinematics. Returns (q, converged)."""
    q = np.array(q0, dtype=float)
    lo, hi = m.jnt_range[:NQ, 0], m.jnt_range[:NQ, 1]
    jp = np.zeros((3, m.nv)); jr = np.zeros((3, m.nv))
    quat = np.zeros(4); er = np.zeros(3)
    for _ in range(iters):
        d.qpos[:NQ] = q
        mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
        ep = pos - d.site_xpos[sid]
        Re = R @ d.site_xmat[sid].reshape(3, 3).T
        mujoco.mju_mat2Quat(quat, Re.flatten())
        mujoco.mju_quat2Vel(er, quat, 1.0)
        if np.linalg.norm(ep) < 2e-4 and np.linalg.norm(er) < 2e-3:
            return q, True
        mujoco.mj_jacSite(m, d, jp, jr, sid)
        J = np.vstack([jp[:, :NQ], jr[:, :NQ]])
        e = np.concatenate([ep, er])
        dq = J.T @ np.linalg.solve(J @ J.T + 1e-4 * np.eye(6), e)
        n = np.linalg.norm(dq)
        if n > 0.3:
            dq *= 0.3 / n
        q = np.clip(q + dq, lo, hi)
    return q, False


def home_seeds(theta):
    """Starting guesses covering the arm's different postures for a tool-down pose."""
    seeds = []
    for q2, q3 in [(-1.2, 1.8), (-0.8, 1.4), (-1.8, 2.2), (-2.0, -1.4)]:
        for S in (-np.pi / 2, np.pi / 2):
            for q5 in (np.pi / 2, -np.pi / 2):
                for q6 in (0.0, np.pi / 2, -np.pi / 2, np.pi):
                    seeds.append([theta, q2, q3, S - q2 - q3, q5, q6])
    return np.array(seeds)


def time_path(Q):
    """Trapezoidal timing along a dense joint path so no joint exceeds its speed or
    acceleration limit. Conservative: one limit for the whole move. Returns duration
    and a function t -> (q, qdot)."""
    Q = np.asarray(Q)
    n = len(Q) - 1
    dq = np.abs(np.diff(Q, axis=0)) * n                 # |dq/ds| per segment
    peak = np.maximum(dq.max(axis=0), 1e-9)
    sd = float(np.min(ARM["vmax"] / peak))
    sdd = float(np.min(ARM["amax"] / peak))
    ta = sd / sdd
    if sdd * ta * ta >= 1.0:                             # never reaches cruise speed
        ta = np.sqrt(1.0 / sdd); tc = 0.0; sd = sdd * ta
    else:
        tc = (1.0 - sdd * ta * ta) / sd
    T = 2 * ta + tc

    def at(t):
        t = min(max(t, 0.0), T)
        if t < ta:
            s, v = 0.5 * sdd * t * t, sdd * t
        elif t < ta + tc:
            s, v = 0.5 * sdd * ta * ta + sd * (t - ta), sd
        else:
            r = T - t
            s, v = 1.0 - 0.5 * sdd * r * r, sdd * r
        u = min(s * n, n - 1e-9)
        k = int(u)
        seg = Q[k + 1] - Q[k]
        return Q[k] + (u - k) * seg, seg * n * v
    return T, at
