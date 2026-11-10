# Information sources and how far to trust them

John needs to know where each piece of information came from and how reliable it is.
This file defines the labels used throughout the project and records what each tool
can and cannot tell us. Add to it whenever a scenario teaches something new.

> Status: the tool notes below were written from Claude's general knowledge on
> 2026-11-10 and have not yet been checked against the MuJoCo documentation. That
> check is a task in `docs/PLAN.md`.

## Evidence labels

Every number or claim in a scenario carries exactly one of these.

| Label | Meaning | Trust |
|---|---|---|
| `SPEC` | A published figure: vendor datasheet, standard, price list. Cite it. | High for what it states. Datasheets describe ideal conditions. |
| `SIM-K` | Result of a geometry or kinematics check: reach, collision, travel time. | High. This is geometry and arithmetic. Wrong only if the dimensions fed in are wrong. |
| `SIM-P` | Result of a MuJoCo physics run. | Depends on the task. See below. Always state the caveat next to the result. |
| `EST` | Claude's estimate from general knowledge, no source checked. | Low to medium. Good for order of magnitude. Verify before spending money. |
| `ASSUMED` | A value chosen so work could proceed. Not a finding. | None. It is an input, and the result depends on it. |

A conclusion is only as strong as its weakest input. A `SIM-P` result built on an
`ASSUMED` friction value is reported as depending on that assumption.

## MuJoCo

A free, open-source physics simulator, now maintained by Google DeepMind and widely
used in robotics research. It runs on the Mac Mini's CPU.

**What it models well**

- Rigid bodies connected by joints: robot arms, conveyors, grippers, boxes.
- Gravity, inertia, motor torque limits. So: can this arm lift this load, how fast
  can it move it, does the stack fall over.
- Contact between simple solid shapes.

**Where it is weak or silent**

- **Flexible material.** It is primarily a rigid-body simulator. Cardboard flaps,
  film, bags, cables and cloth are approximated at best. Results involving them are
  rough guides.
- **Friction.** The friction value is something we type in, and real friction varies
  with dust, humidity and wear. Any result that depends on grip is sensitive to it.
  Test across a range of values.
- **Contact detail.** Contacts are slightly soft, and complex shapes are simplified
  to convex outlines. Tight fits and insertions with small clearances are unreliable.
- **Suction.** Vacuum cups are usually faked by sticking the object to the gripper.
  It does not model seal quality, porosity, or air leaks.
- **Sensing.** Simulated sensors and cameras are perfect. Real ones are noisy.
  Finding the object is often harder in real life than moving it.
- **Reliability over time.** It will not show wear, jams that happen once in a
  thousand cycles, or maintenance needs.

**Lessons from scenarios**

- *001, gripping.* Holding a carton with MuJoCo's adhesion force alone let it slide
  about 20 mm across the gripper on every transfer, although friction should have
  held it easily. Solver and friction settings made no difference. Suction is now
  faked by rigidly attaching the carton at pick time. Consequence: a simulated grip
  never slips or drops, so nothing about grip security can be read from a run.
- *001, checking for artefacts.* The sliding showed up as a 21 mm placement error
  in a run with nothing misplaced. Always run the perfect, zero-variation case first
  and explain any error in it before trusting the varied runs.
- *001, paper versus simulation.* The paper stage picked the wrong risk (far bottom
  corners) and an unworkable pedestal height. The reach check took seconds and
  corrected both. Geometry checks are cheap and worth running on every scenario.

- *002, conveyors.* Two ways to model one. A roller conveyor is real spinning
  cylinders: realistic, including the gaps. A belt is a slab that is given the
  belt's speed but held in place every step, so contacts see a moving surface.
  Faking a belt with small rollers failed: a rigid box edge butts against each
  roller at the foot of an incline and stalls, where a real belt would carry it up.
  Both kinds are driven as hard as needed, so drive torque is never the limit in a run.
- *002, hard stops versus timing.* A machine that squares the load against stops
  (gate, rail) came out ten times more accurate in simulation than one that relies
  on timing. The simulated sensors are perfect, so the real gap is likely wider.

**How to read a MuJoCo result**

- "It failed in simulation with generous settings" is strong evidence the idea is hard.
- "It worked in simulation" means the idea is not ruled out. It is not proof.
- A result that holds across the scenario's variations and a range of friction values
  is much stronger than a single successful run.

## Cost figures

- A robot's list price is a fraction of the installed cost. Guarding, grippers,
  conveyors, controls, programming and commissioning commonly cost more than the
  robot itself (`EST`).
- Component prices in `catalog/` carry their own label and date. `EST` prices are
  for comparing options against each other, not for budgeting.

## Controllers

Robots in this project follow scripted motions unless a scenario says otherwise. A
scripted success shows the motion is physically possible. It does not show that the
robot could find and adapt to the objects by itself; that needs sensing, which is
labelled separately.
