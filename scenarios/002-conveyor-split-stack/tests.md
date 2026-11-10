# 002: Tests (stage 3)

Run 2026-11-10 with MuJoCo 4.0.0. Two machines were simulated: option D (lift and
push, `sim/cell.py`) and option C (ramp-over, `sim/ramp.py`). Reproduce from
`scenarios/002-conveyor-split-stack/sim/`:

```
../../../.venv/bin/python tweak.py baseline                    # D, with video, about 15 s
../../../.venv/bin/python tweak.py ramp-baseline machine=ramp  # C, with video, about 30 s
../../../.venv/bin/python run_tests.py 30                      # both, about 1 minute
```

Outputs land in `runs/` (not in git). The two baseline videos are in `media/`.

## What was modelled, and what was not

- **Boxes.** Perfectly rigid, smooth blocks with evenly spread weight. No flaps, tape,
  crushing or scuffing.
- **Roller conveyor.** Real cylinders, driven as hard as needed: only friction limits
  what a box does. Speeds 0.3 m/s, ramp 1 m/s^2 (`ASSUMED`).
- **Belt (C's incline and deck).** A flat moving surface, 16 mm thick at the nose
  (`ASSUMED`).
- **Actuators (D's lift, pusher, gate).** Follow a smooth path with as much force as
  needed; the force used is reported. Speeds `ASSUMED`.
- **Sensing.** Perfect. C's two photo-eyes report the exact instant an edge passes.
- **Friction.** `ASSUMED` 0.4 box on roller and box on box, 0.6 on belt, 0.25 on
  steel. Varied in the tests.
- **One pair at a time.** A stream of pairs was not simulated. Rates are worked out
  from one pair's timing (D) or from the layout (C).

## Perfect case first

| | D. Lift and push | C. Ramp-over |
|---|---|---|
| Result | pass | pass |
| Top box offset along travel / across | 1.0 / 0.4 mm | 1.0 / 1.3 mm |
| Top box twist | 0.03 deg | 0.35 deg |
| Worst tilt of the top box on the way | 4.5 deg, crossing the 15 mm step | 12.4 deg, on the 12 degree incline |
| Landing speed of the top box | 0.26 m/s | 0.38 m/s |
| Step the top box drops | 15 mm | 26 mm (10 mm clearance plus the 16 mm belt nose) |
| Line stopped | 3.4 s per pair | never |
| Rate at 0.3 m/s | 9.0 pairs/min, from a 6.7 s station cycle | 12.2 pairs/min, from 1.48 m minimum spacing |
| Length of the stacker itself | about 1.5 m (1.05 m split, 0.45 m station) | 5.0 m |
| Peak actuator force | push 155 N, lift 334 N | none |

All `SIM-P`, except C's rate, which is `SIM-K` (geometry: one pair in the trim zone at a time).

Errors explained:

- **D, 1 mm.** Contact softness in the simulator. Not a mechanism error.
- **C, twist of the lower box.** It turns up to 7.6 degrees as it crosses onto the
  steering wheels, because its front is pushed sideways before its back. The left
  wall squares it again before the hand-over.
- **C, timing.** With no correction the lower box reaches the hand-over 150 mm late,
  because it travels diagonally while steering under the deck. With the correction
  off, the upper box runs off the deck with nothing under its nose and tumbles
  (fail). The speed-trim zone removes this. A further fixed 10 mm, gained as the
  upper box tips off the nose, is cancelled by a timing offset found from the first
  clean run, the way it would be set at commissioning.

## Test 1 (D claims 1, 2, 4; C claim 5): all variations at once

30 random cases per machine. Each draws every variation in `scenario.md` together:
start position within 10 mm, twist within 3 degrees, gap 0 to 20 mm, stagger within
50 mm, each box 2 to 12 kg, friction 0.2 to 0.7 on rollers and box on box, 0.15 to
0.4 on steel, 0.3 to 0.9 on the belt.

| | D. Lift and push | C. Ramp-over |
|---|---|---|
| Passed | 30 of 30 | 30 of 30 |
| Worst offset along travel (limit 25) | 1.7 mm | 11.2 mm |
| Worst offset across (limit 25) | 3.0 mm | 3.0 mm |
| Worst twist (limit 5) | 0.13 deg | 0.83 deg |
| Worst landing speed | 0.30 m/s | 0.41 m/s |
| Worst slip of the stack in transit | 0.2 mm | 5.4 mm |

`SIM-P`. D lands on hard stops (gate and rail), so its accuracy barely moves. C's
accuracy depends on friction and timing, and uses about half its 25 mm allowance.

## Test 2: extremes, one at a time

| Case | D | C |
|---|---|---|
| Two 2 kg boxes, friction 0.2 | pass, under 1 mm | pass, 5 mm |
| 12 kg onto 2 kg, box-on-box friction 0.2 | pass, 2 mm | pass, 6 mm |
| 2 kg onto 12 kg, friction 0.7 | pass, 2 mm | pass, 12 mm |
| Friction 0.1 on rollers and box on box | pass, 2 mm | pass, but 14 mm across and 4 deg twist: close to the limits |
| Twisted 3 deg opposite ways, 50 mm stagger | pass, 2 mm | pass, 2 mm |
| Boxes 5 mm taller than the machine is set for | pass | pass (5 mm of clearance left) |

`SIM-P`.

## Test 3 (C claim 5): how much timing error C tolerates

Leaving a deliberate timing error in: the final offset follows it one for one. An
upper box 20 mm early or late still passes; 40 mm fails the 25 mm limit (the stack
still forms, just crooked). At 0.3 m/s the 25 mm allowance is 83 ms (`SIM-P`). With
real photo-eyes and motor-driven rollers, a few milliseconds of sensor delay and a
few millimetres of slip are normal (`EST`), so this looks achievable but is the
thing to prove on real hardware.

## Test 4 (claim 3): speed

| Case | D | C |
|---|---|---|
| Conveyor 0.5 m/s (D also lift 0.5, pusher 0.6 m/s) | pass, 13.0 pairs/min | pass, 20 pairs/min by layout, offset 8 mm before calibration |
| Conveyor 0.8 m/s | not run | stack forms, but overruns the destination zone: the stop needs more room |

`SIM-P` for pass and fail, `SIM-K` for C's rate.

## Other things learned

- **C, incline angle.** 18 and 25 degrees both pass with belt friction 0.6. A
  steeper incline shortens the machine (25 degrees saves about 0.7 m) at the price
  of a bigger tilt (`SIM-P`).
- **A belt cannot be faked with small rollers.** The first model of C's incline was
  closely spaced 16 mm rollers. The box's leading edge butted against them at the
  foot of the incline and stalled for seconds, then the timing was so far out that
  the box tumbled. A real box edge on a real belt slides up. Now in `docs/SOURCES.md`.

## Caveats that apply to every result here

- A pass means "not ruled out", not "proven". Both machines pass easily, which says
  the geometry and timing are sound. It says nothing about scuffing, tape snagging
  on the slide (D) or on the belt nose (C), or a soft box sagging over the nose.
- Friction values are guesses. The results hold across 0.2 to 0.7, which is the
  reason to trust them more than a single run.
- Actuators and drives are infinitely strong here. The forces reported for D are
  small, so this is unlikely to matter.
