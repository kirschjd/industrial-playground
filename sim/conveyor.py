"""Shared roller-conveyor pieces for MuJoCo scenes.

A conveyor is modelled as a row of real cylinders ("rollers"), each on a hinge. The
rollers are driven kinematically: every step the caller sets each roller's spin to
the zone's commanded surface speed (see Zones). A large armature makes the rollers
ignore the load, so the drive is infinitely strong; only friction limits what a box
does. This matches a zoned motor-driven-roller (MDR) line in layout, not in torque.

Collision convention used here: moving goods have contype=1 conaffinity=1; machine
parts have contype=0 conaffinity=1, so parts touch goods but never each other.
"""
import math

R = 0.025        # roller radius, m (50 mm rollers)
PITCH = 0.075    # roller spacing, m


def roller_xml(name, x, y, z_top, length, mu, skew_deg=0.0, segments=3, rgba="0.55 0.57 0.6 1"):
    """One roller, axis along y (rotated by skew about z). Split into segments so a
    box gets contact points across its width and cannot rock on a single line."""
    seg = length / segments
    geoms = "".join(
        f'<geom type="cylinder" size="{R} {seg/2 - 0.001}" pos="0 {(-length/2 + seg*(k+0.5)):.4f} 0" '
        f'euler="{math.pi/2} 0 0" friction="{mu} 0.005 0.0001" priority="1" contype="0" conaffinity="1" rgba="{rgba}"/>'
        for k in range(segments))
    return (f'<body name="{name}" pos="{x:.4f} {y:.4f} {z_top - R:.4f}" euler="0 0 {math.radians(skew_deg):.5f}">'
            f'<joint name="{name}" type="hinge" axis="0 1 0" armature="0.5"/>'
            f'<inertial pos="0 0 0" mass="1" diaginertia="0.001 0.001 0.001"/>{geoms}</body>')


class Zones:
    """Named groups of rollers, each with a commanded surface speed and an
    acceleration limit. Call step() once per physics step, before mj_step."""

    def __init__(self, model, groups, accel):
        import mujoco
        self.dofs = {z: [model.jnt_dofadr[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in names]
                     for z, names in groups.items()}
        self.v = {z: 0.0 for z in groups}
        self.cmd = {z: 0.0 for z in groups}
        self.accel = accel

    def set(self, zone, speed, now=False):
        self.cmd[zone] = speed
        if now:
            self.v[zone] = speed

    def step(self, data, dt):
        for z, dofs in self.dofs.items():
            dv = self.cmd[z] - self.v[z]
            lim = self.accel * dt
            self.v[z] += max(-lim, min(lim, dv))
            data.qvel[dofs] = self.v[z] / R


def smooth(s):
    """Smoothstep 0..1; peak speed is 1.5 x the average."""
    s = max(0.0, min(1.0, s))
    return s * s * (3 - 2 * s)
