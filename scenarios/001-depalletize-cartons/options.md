# 001: Options (paper stage)

Written 2026-11-10. No simulation has been run. No source was looked up for this
file: every equipment spec, price and rate below is `EST`, from Claude's general
knowledge. Use the figures to compare options with each other, not to budget.

## Short version

- Every option can do this job. Unloading identical rigid cartons is a solved,
  everyday problem. The question here is cost and space, not feasibility.
- At the assumed pace of 6 cartons a minute, the smallest sensible automated setup is
  a single collaborative robot arm ("cobot") with a vacuum gripper, at roughly
  $80k to $150k installed, in about the floor space of two pallets.
- A person with a lift-assist device does the same job for roughly a tenth of the
  equipment cost. Automation pays back only if this would otherwise be someone's
  full-time job.
- Simulation is worth running on the cobot option, to get its real rate, check that
  it reaches every carton, and measure how much carton misplacement it tolerates
  without a camera.

## What the assumed rate means

At 6 cartons a minute, one pallet takes 7.5 minutes. Over 7 working hours that is
2,520 cartons, or 56 pallets a shift (`ASSUMED`, calculated from the scenario's values).
That is a busy single dock, not a high-volume warehouse.

## Options

| | A. Manual | B. Cobot cell | C. Industrial robot cell | D. Layer depalletizer |
|---|---|---|---|---|
| What it is | A person, ideally with a vacuum lift-assist | One collaborative arm, vacuum gripper, on a pedestal | One fast industrial arm inside a fence | A machine that takes a whole layer at once, then lines the cartons up |
| Rate, cartons/min | 6 to 10 | 6 to 10 | 10 to 25 | 20 to 40 or more |
| Equipment cost, installed | $0, or $10k to $20k with lift-assist | $80k to $150k | $150k to $300k | $150k to $400k or more |
| Floor space | about 2.5 x 2.5 m | about 2.5 x 3 m | about 4 x 4 m | about 4 x 8 m |
| Running cost | One person's wage, about $45k a year per shift | Power, upkeep, someone swapping pallets | Same as B | Same as B |
| Riskiest step | Injury and fatigue, not the task | Reaching the far bottom corners; payload at 12 kg | Cost and space, not the task | Lining a layer up into single file |
| Fit for this scenario | Cheapest | Best automated fit | More speed than needed | Far more than needed |

All figures `EST`.

### A. Keep it manual

A person lifts each carton to the conveyor. An 8 kg carton is within normal lifting
limits, but the bottom layer (near the floor) and the top layer (chest height and
above, at arm's length) are the awkward ones, and 2,500 lifts a shift is heavy,
repetitive work (`EST`). A vacuum tube lift-assist takes the weight and costs
roughly $10k to $20k (`EST`).

### B. Cobot cell

A collaborative arm of the 20 kg payload, 1.7 m reach class, with a vacuum gripper
that picks each carton from the top. Cobots are allowed to work near people at
reduced speed, so the cell needs area scanners rather than a full fence, which keeps
it small. The arm alone is roughly $55k to $65k; gripper, pedestal, safety scanners,
programming and installation bring it to $80k to $150k (`EST`).

Two things are tight:

- **Payload.** The heaviest carton variation (12 kg) plus a gripper of 2 to 3 kg is
  about 15 kg. That rules out the common 10 to 12 kg class of cobot (`EST`).
- **Reach.** The far bottom corner of the pallet is about 1.45 m from the arm's base
  horizontally, and the arm must also reach from 0.4 m to 1.4 m in height
  (`ASSUMED`, calculated from the scenario's dimensions with the base 0.3 m from the
  pallet edge). That is close to the limit of a 1.7 m arm.

### C. Industrial robot cell

A faster, stronger arm of the 50 kg or more payload class, with about 2 m reach.
It must be fenced or guarded by light curtains because it moves too fast to share
space with people, which is where the extra floor space goes. It can use a wider
gripper to take two or three cartons at once. It only makes sense if the rate
needed is well above 6 a minute.

### D. Layer depalletizer (the commodity machine)

Purpose-built machines exist that lift or push an entire layer off the pallet onto a
table, then feed the cartons out in single file. They are fast and are the standard
answer at high volume. For 56 pallets a shift it is too much machine and too much floor.

## Rough payback (`EST`)

If unloading is one person's whole job for one shift, a cobot cell at $80k to $150k
replaces about $45k a year of wages, less the time someone still spends swapping
pallets and removing wrap. Payback is roughly 2 to 4 years on one shift and about
half that on two. If unloading is only part of someone's day, it does not pay back.

## Known pattern versus camera

John asked what difference this makes.

- **Known pattern (the baseline here).** The robot goes to pre-programmed positions.
  It is cheaper and faster, but it depends on every pallet being built the same way
  and arriving undisturbed. Real pallets shift in transit, so this works best when
  the pallets come from your own upstream process.
- **Camera.** A 3D camera above the pallet finds each carton before the pick. It
  adds roughly $15k to $50k for camera and software and about half a second to a
  second of looking time per pick or per layer (`EST`). It copes with shifted
  cartons, mixed patterns and missing cartons. It brings its own failures: identical
  cartons packed tightly are hard to tell apart, and glossy tape confuses depth cameras.
- **What simulation can say about this.** A simulated camera sees perfectly, so
  simulation cannot tell us how reliable real vision would be. What it can tell us is
  how far a carton can be out of place before the blind approach fails. That number
  says when a camera becomes necessary.

## Claims worth testing

Only option B is worth simulating. A and D are settled on paper. C can reuse B's
tests with a different arm if it becomes interesting.

| # | Claim | Rung | What the result will and will not mean |
|---|---|---|---|
| 1 | A 1.7 m arm on a pedestal reaches all 45 cartons and the conveyor without hitting anything | `SIM-K` | Reliable. Also gives the best base position and pedestal height. |
| 2 | The achievable rate, as a summary statistic | `SIM-K`, then `SIM-P` with the load | Reliable for motion time. Does not include gripper on/off delays or safety slow-downs, which will be added as `EST`. |
| 3 | How far a carton can be misplaced before a blind pick fails or disturbs its neighbours | `SIM-P` | A rough guide. The vacuum grip is faked in simulation, so the real tolerance is likely smaller. |
| 4 | The stack stays put as cartons are lifted away from tight neighbours | `SIM-P` | Depends on the friction value, which is a guess. Will be run across a range. |
| 5 | The floor space of the cell, drawn to scale | `SIM-K` | Reliable for the equipment. Safety clearances are `EST`. |

## What no rung of the ladder will tell us

- Whether the vacuum cups seal on real cardboard, and whether the tape on the top
  flaps holds a 12 kg carton hanging from it. These need a physical trial.
- Real prices. Those need vendor quotes.
- How often it jams or faults over thousands of cycles.
