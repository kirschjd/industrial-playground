"""Shared roller-conveyor pieces for MuJoCo scenes.

A roller conveyor is modelled as a row of real cylinders ("rollers"), each on a hinge. The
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


def roller_xml(name, x, y, z_top, length, mu, skew_deg=0.0, segments=3, rgba="0.55 0.57 0.6 1",
               radius=R, normal=(0.0, 0.0, 1.0)):
    """One roller, axis along y (rotated by skew about z). Split into segments so a
    box gets contact points across its width and cannot rock on a single line.
    (x, z_top) is the point where the load touches it; normal is the surface normal
    there, so rollers can be laid along a slope."""
    seg = length / segments
    geoms = "".join(
        f'<geom type="cylinder" size="{radius} {seg/2 - 0.001}" pos="0 {(-length/2 + seg*(k+0.5)):.4f} 0" '
        f'euler="{math.pi/2} 0 0" friction="{mu} 0.005 0.0001" priority="1" contype="0" conaffinity="1" rgba="{rgba}"/>'
        for k in range(segments))
    cx, cz = x - radius * normal[0], z_top - radius * normal[2]
    return (f'<body name="{name}" pos="{cx:.4f} {y:.4f} {cz:.4f}" euler="0 0 {math.radians(skew_deg):.5f}">'
            f'<joint name="{name}" type="hinge" axis="0 1 0" armature="0.5"/>'
            f'<inertial pos="0 0 0" mass="1" diaginertia="0.001 0.001 0.001"/>{geoms}</body>')


def wheel_row_xml(name, x, y0, y1, z_top, mu, skew_deg, n, rgba="0.45 0.6 0.5 1"):
    """A row of n short skewed rollers across y0..y1, each on its own axle. Used for
    steep skew angles, where one long skewed roller would stick out of its zone.
    Returns (xml, joint names)."""
    w = (y1 - y0) / n
    names = [f"{name}_{k}" for k in range(n)]
    xml = "".join(roller_xml(nm, x, y0 + w * (k + 0.5), z_top, w - 0.012, mu, skew_deg, segments=1, rgba=rgba)
                  for k, nm in enumerate(names))
    return xml, names


def belt_xml(name, x0, z0, x1, z1, y, width, mu, thickness=0.016, rgba="0.2 0.22 0.25 1"):
    """A flat belt whose carrying surface runs from (x0, z0) to (x1, z1). It is a slab
    on a slide joint along its own length. Zones holds the slab in place and gives it
    the belt's speed every step, so contacts see a moving surface that never goes
    anywhere (the usual MuJoCo conveyor trick). Unlike a row of rollers it is a
    continuous surface, so a box edge cannot catch between rollers."""
    ln = math.hypot(x1 - x0, z1 - z0)
    a = math.atan2(z1 - z0, x1 - x0)
    cx = (x0 + x1) / 2 + math.sin(a) * thickness / 2
    cz = (z0 + z1) / 2 - math.cos(a) * thickness / 2
    return (f'<body name="{name}" pos="{cx:.4f} {y:.4f} {cz:.4f}" euler="0 {-a:.5f} 0">'
            f'<joint name="{name}" type="slide" axis="1 0 0" armature="1000"/>'
            f'<inertial pos="0 0 0" mass="1" diaginertia="0.01 0.01 0.01"/>'
            f'<geom type="box" size="{ln/2:.4f} {width/2:.4f} {thickness/2:.4f}" friction="{mu} 0.005 0.0001" '
            f'priority="1" contype="0" conaffinity="1" rgba="{rgba}"/></body>')


class Zones:
    """Named groups of rollers, each with a commanded surface speed and an
    acceleration limit. Call step() once per physics step, before mj_step.
    radius: one value, or a dict of zone -> roller radius.
    belts: names of zones whose members are belt_xml slabs, not rollers."""

    def __init__(self, model, groups, accel, radius=R, belts=()):
        import mujoco
        jid = lambda n: mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, n)
        self.dofs = {z: [model.jnt_dofadr[jid(n)] for n in names] for z, names in groups.items()}
        self.qadr = {z: [model.jnt_qposadr[jid(n)] for n in groups[z]] for z in belts}
        self.r = {z: (radius.get(z, R) if isinstance(radius, dict) else radius) for z in groups}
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
            if z in self.qadr:
                data.qpos[self.qadr[z]] = 0.0
                data.qvel[dofs] = self.v[z]
            else:
                data.qvel[dofs] = self.v[z] / self.r[z]


def smooth(s):
    """Smoothstep 0..1; peak speed is 1.5 x the average."""
    s = max(0.0, min(1.0, s))
    return s * s * (3 - 2 * s)
