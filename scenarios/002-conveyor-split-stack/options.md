# 002: Options (paper stage)

Written 2026-11-10. No simulation has been run. No source was looked up for this
file: every equipment spec, price and rate below is `EST`, from Claude's general
knowledge. Use the figures to compare options with each other, not to budget.

## Short version

- Stacking one rigid box on another is an everyday job. Every option below can do
  it. The differences are cost, floor space, how gently the top box lands, and
  whether the line has to stop.
- The cheapest automated answer is probably **D, lift and push**: stop both boxes
  at a gate, raise one by a box height, shove it sideways onto the other. Two short
  actuators and a gate, roughly $25k to $45k installed, in about 1.5 m of line.
- The answer closest to John's wording ("the conveyor splits them and puts one on
  the other") is **C, ramp-over**: one lane climbs and feeds its box onto the other
  box as it passes underneath. Nothing stops, but it needs about 4 to 5 m of line
  and precise timing.
- "Split" turns out to mean different things. C and D only need the two boxes on
  separately driven lanes. B needs them in single file. E needs no split at all.
- D is simulated first, because its risky step (sliding a box onto another box) is
  exactly what a physics simulator can test. C is the natural second build.
- Update, same day: both D and C were built and tested. See `tests.md`. One paper
  detail was wrong: C steers the lower box under the deck at floor level, rather
  than carrying the upper box sideways at deck level. The timing claim held up.

## What the assumed rate means

10 pairs a minute is one pair every 6 seconds: 20 boxes a minute in, 10 stacks a
minute out, 4,200 stacks over 7 working hours (`ASSUMED`, calculated). That is a
moderate packaging-line pace.

## Options

| | A. Manual | B. Bought case stacker | C. Ramp-over | D. Lift and push | E. Pick and place |
|---|---|---|---|---|---|
| What it is | A person lifts one box onto the other | A catalogue machine: clamps and lifts the first box, the second drives in underneath | One lane climbs a box height and feeds its box onto the other box moving below | Both stop at a gate; a short lift raises one, a pusher slides it across | Both stop at a gate; a 2-axis gantry (or a robot arm) with suction cups lifts one over |
| What "split" means here | Nothing | Side by side becomes single file | Two separately driven lanes | Two separately driven lanes | Not needed |
| Does the line stop? | Yes, or the person walks with it | Yes, briefly | No | Yes, about 3 s | Yes, about 3 s |
| Rate, pairs/min | 8 to 12, tiring | 10 to 20 | 20 or more | 10 to 15 | 10 to 15 (gantry), 6 to 10 (cobot) |
| Equipment cost, installed | $0 | $50k to $100k including the single-file section | $35k to $70k | $25k to $45k | $30k to $60k gantry, $80k to $150k cobot |
| Length of line used | 1.5 m plus standing room | 3 to 4 m | 4 to 5 m | 1.5 m | 1.5 m |
| How the top box lands | Placed by hand | Lowered, gentle | Slides off a deck with a small drop | Slides across with a small drop | Lowered, gentle |
| Riskiest step | Fatigue and injury | Clamp grip on the box sides | Timing the two boxes to meet; grip on the incline | The slide across: dragging, catching an edge, ending square | Suction on a taped box top |
| Handles a different box size | Yes | Usually adjustable | Needs the deck height reset | Needs lift height and stroke reset | Easily (a setting) |

All figures `EST`.

### A. Keep it manual

One 8 kg lift to knee-to-waist height every 6 seconds is 4.8 tonnes moved per hour
(`ASSUMED`, calculated). The single lift is easy. The repetition is not: at 10 lifts
a minute all shift, ergonomic lifting guidelines would put the recommended weight
well below 8 kg (`EST`). Fine as a short-term or low-volume answer, about $45k a
year per shift in wages (`EST`).

### B. Buy the commodity machine

Inline case and tote stackers are catalogue items from conveyor makers. The usual
kind takes boxes in single file: side clamps grip the first box and raise it, the
next box drives in underneath, the clamps lower and release. It builds stacks from
the bottom up, so it will also do three or four high. It needs the pair turned into
single file first, which is its own conveyor section (run one lane faster, then
merge). Best choice if the stack might grow or the job must come with a warranty.

### C. Ramp-over (the all-conveyor answer)

Each box rides its own lane. The right lane stays level. The left lane climbs an
incline to a deck just above box height, then crosses over the right lane. The top
box runs off the end of the deck at the same speed as the bottom box passing below,
and transfers onto it like a box crossing between two conveyors. Nothing stops, so
the rate is high, and there are no actuators beyond the conveyor drives. The costs
are length (a 12 degree incline needs about 1.3 m to gain 265 mm, `ASSUMED`
geometry), a sideways crossing at the upper level, and timing: 25 mm of allowed
offset at 0.3 m/s is 83 milliseconds (`ASSUMED`, calculated). Rollers lose grip on an
incline at low friction, so the incline would be a belt.

### D. Lift and push

Both boxes run to a gate and stop, which also squares them up. The left box is
sitting on a short section of conveyor that is also a lift. It rises until the box's
underside is just above the right box's top. A side pusher slides the left box
across the lift's rollers onto the right box until it meets a guide rail. The lift
drops, the gate opens, the stack drives out. Two short strokes (about 270 mm up, 320
mm across), simple air or electric cylinders. Compact and cheap. The line stops, and
the top box is dragged across the bottom box's top face, which may scuff printed or
glossy boxes.

### E. Pick and place

Same gate, but the left box is lifted by suction cups on a two-axis gantry, carried
across and lowered. Gentlest handling and the easiest to change over. Its weak point
is the one simulation cannot test: suction on a taped, possibly dusty box top. A
cobot arm does the same job at two to three times the cost and is only worth it if
the cell must do other tasks too. Scenario 001's arm could be reused to check it.

## Why C is estimated dearer than D

Added 2026-11-10 after John asked ("It seems simpler?"). C is simpler in moving
parts. Its estimate is higher because of conveyor length, and the ranges overlap.

- Both need controls, sensors, guarding and engineering: roughly $15k to $25k, the
  largest single piece either way (`EST`).
- D adds two short cylinders with guides and valves, and a gate: roughly $3k to $6k
  of hardware, in about 0.5 m of line (`EST`).
- C adds an inclined belt, an upper deck, a steering section and a speed-trim zone,
  all separately driven: 8 to 10 lane-metres at roughly $2k to $4k a metre (`EST`).
  The simulation later put the stacker at 5.0 m long (`SIM-K`).
- If the line has to cover that distance anyway, most of C's extra cost disappears.
  C also has no cylinders, no air supply and never stops, so it wins on upkeep and rate.

## Claims worth testing

| # | Claim | Option | Rung | What the result will and will not mean |
|---|---|---|---|---|
| 1 | The pushed box ends square on the bottom box, within 25 mm and 5 degrees, without tipping or shoving the bottom box away | D | `SIM-P` | A fair test: rigid boxes and sliding contact are what MuJoCo does well. Depends on friction, which is a guess, so it is run across a range. |
| 2 | The stack stays together when the conveyor restarts and when it stops at the destination | D (and all) | `SIM-P` | Same caveat. Also gives the hardest start and stop the stack tolerates. |
| 3 | Cycle time and the rate it allows | D | `SIM-P` timing | Reliable for the motions modelled. Actuator speeds are `ASSUMED`. |
| 4 | It survives the variations: misplaced, twisted, staggered, light, heavy, mismatched | D | `SIM-P` | Stronger than a single pass, still not proof. |
| 5 | The two boxes can be timed to meet within 25 mm on the move, and the top box rides on | C | `SIM-P` | Only if John wants C built. A second simulation, about as much work as D. |

A, B and E are settled on paper. B and E hinge on grip (clamps, suction), which the
simulator fakes, so simulating them would show little beyond timing.

## What no rung of the ladder will tell us

- Whether real cardboard scuffs, snags on tape or flap edges, or crushes at a corner
  during the slide. The simulated boxes are perfectly rigid, smooth blocks.
- Real prices. Those need vendor quotes.
- How often it jams over thousands of cycles.
