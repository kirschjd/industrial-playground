# 001: Tests (stage 3)

Run 2026-11-10 with MuJoCo 4.0.0. Only option B (cobot cell) was simulated.
Reproduce from `scenarios/001-depalletize-cartons/sim/`:

```
../../../.venv/bin/python sweep.py ../runs/sweep.json     # test 1, about 5 seconds
../../../.venv/bin/python run_tests.py ../runs            # tests 2 to 5, about 6 minutes
```

Outputs land in `runs/` (not in git): `sweep.json`, `results.json`, `nominal.mp4`,
`layout.png`.

## What was modelled

- **Arm.** A generic 6-axis cobot of the 20 kg, 1.75 m class (`sim/arm.py`). Link
  lengths, masses, joint speed limits and torque limits are `EST`, recalled from the
  UR20 datasheet and not checked. Acceleration limits are `ASSUMED`.
- **Gripper.** A flat 250 x 180 mm vacuum pad, 2.5 kg (`ASSUMED`).
- **Suction.** Faked. At pick time, whichever carton lies most under the pad is
  rigidly stuck to it, and released at the conveyor. Seal quality is not modelled.
- **Robot behaviour.** Blind and scripted. It goes to the nominal carton positions
  whatever the cartons actually did. It stops at every corner of its path.
- **Conveyor.** A fixed table. Each carton is checked where it lands, then removed.
- **Misplacement.** Applied per layer (the whole layer shifted or twisted), because
  cartons in a tight stack cannot move independently.

## Test 1: Reach (`SIM-K`)

Can the robot plan all 45 pick-and-place cycles without hitting anything, for a given
base position? Distance is from the robot's axis to the near edge of the pallet.

| Distance \ Pedestal height | 0.3 m | 0.5 m | 0.7 m | 0.9 m | 1.1 m | 1.3 m |
|---|---|---|---|---|---|---|
| 0.15 m | no | no | no | no | no | no |
| 0.30 m | no | no | no | yes | yes | yes |
| 0.45 m | no | no | yes | yes | yes | yes |
| 0.60 m | no | no | no | yes | yes | yes |

- The far bottom corners, which the paper stage flagged, were not the problem.
- The failures were at the **top layer**: on a low pedestal the upper arm collides
  with the near top cartons, or the arm cannot lift a carton clear.
- The paper stage's assumed placement (0.30 m away, 0.7 m pedestal) does not work.
- Caveat: "no" means this simple planner found no path. A smarter planner might.
  "Yes" is reliable for these dimensions.

Chosen for the remaining tests: 0.45 m away on a 0.9 m pedestal, the middle of the
workable region.

## Test 2: Rate (`SIM-K` timing, confirmed in `SIM-P`)

- **10.1 cartons per minute**: 45 cartons in 267 seconds, 5.9 seconds per carton.
- Time split: moving between pallet and conveyor 49%, vertical moves 41%, vacuum
  on/off 10% (0.3 s each, `EST`).
- The physics run followed the planned motion within 0.6 degrees at every joint,
  so the timing is physically achievable with the estimated motors.
- Depends on: the `EST` joint speed limits and `ASSUMED` acceleration limits. Not
  included: any slow-down a real cobot applies when people are nearby (`EST`: could
  cut the rate substantially), pallet changeover time, or path blending, which would
  make it faster.

## Test 3: Scenario variations (`SIM-P`)

11 runs with every layer shifted 10 mm in a random direction and twisted up to 1 degree.

| Variation | Result |
|---|---|
| Weight 4, 8, 12 kg x carton friction 0.2, 0.4, 0.7 (9 runs) | 45 of 45 in every run |
| Slippery gripper pad, 12 kg, low friction | 45 of 45 |
| One carton missing from the top layer | 44 of 44 present; robot goes through the motions for the absent one |

- Worst placement error on the conveyor: 23 mm (limit 50 mm).
- At 12 kg the shoulder joint reaches 98% to 103% of its `EST` torque limit. The
  heaviest carton is at the edge of what this class of arm can move at these speeds.
- Caveat: because the grip is faked, pad friction cannot cause a drop in this model.
  The "slippery pad" pass says nothing about real suction.

## Test 4: How much misplacement blind picking tolerates (`SIM-P`)

Layer shift, 3 random runs each:

| Shift | Result | Worst placement error |
|---|---|---|
| 0 mm | pass | 7 mm |
| 10 mm | pass | 16 mm |
| 20 mm | pass | 26 mm |
| 30 mm | pass | 35 mm |
| 40 mm | pass | 45 mm |
| 50 mm | fail: cartons land more than 50 mm off target | 55 mm |
| 60 mm | fail: same, and the pad starts touching a neighbouring carton | 65 mm |
| 70 mm and up | fail: neighbours dragged off the stack, cartons dropped | |

Layer twist, 2 runs each: 1, 2, 3 and 5 degrees all pass (worst error 48 mm at 5 degrees).

- A blind robot carries the carton's position error straight to the conveyor. The
  placement error is the shift plus about 5 mm.
- So there are two limits. Up to about 40 mm, everything works. Past about 60 mm,
  the pad overlaps the next carton and the pick physically goes wrong. That second
  limit is set by pad size against carton size.
- Caveat: a real vacuum pad hanging off-centre may lose its seal sooner. Treat 60 mm
  as an upper bound.

## Test 5: Stack stability and floor space

- **Stack (`SIM-P`).** In every passing run, no waiting carton moved more than 7 mm
  as its neighbours were removed. Lifting straight up from a tight stack did not
  drag neighbours, across friction 0.2 to 0.7. Caveat: real cartons bulge and can
  stick to each other; rigid boxes cannot.
- **Floor space (`SIM-K`).** Pallet, pedestal and a 2.4 m stretch of conveyor fit in
  2.5 x 2.0 m, about 5 square metres. The arm stayed inside that rectangle
  throughout. Space for pallet-jack access and a safety zone is extra (`EST`: about
  3.5 x 3 m in total).

## A modelling problem found and fixed

The first version held cartons with MuJoCo's built-in adhesion force alone. Cartons
slid about 20 mm across the pad during each transfer, even though friction should
have held them with a tenfold margin. Changing friction or solver settings made no
difference, so it was a contact-model artefact, not physics. It made the misplacement
tolerance look like 20 mm instead of 40 mm. The fix was the rigid attach described
above. The cause of the sliding was not fully identified.
