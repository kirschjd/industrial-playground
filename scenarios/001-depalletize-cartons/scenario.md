# 001: Depalletize cartons onto a conveyor

## Status

- **Stage:** 1 Frame, at Gate 1
- **Next action:** John answers the key questions below or says "go with
  assumptions". Then Claude writes `options.md` (stage 2).
- **Waiting on:** John
- **Last updated:** 2026-11-10

## Goal

Unload a full pallet of identical closed cartons onto an outfeed conveyor, one carton
at a time, upright and undamaged, with no person lifting.

## Task steps

1. A loaded pallet is placed in the unload position (by forklift or pallet jack).
2. The system locates the next carton to take.
3. It grips the carton.
4. It lifts the carton clear of its neighbours.
5. It moves the carton to the conveyor and releases it upright.
6. Repeat until the pallet is empty.
7. The empty pallet is removed and a new one brought in.

## Assumptions

| Item | Value | Label |
|---|---|---|
| Carton size | 400 x 300 x 250 mm, closed and taped, rigid | `ASSUMED` |
| Carton weight | 8 kg | `ASSUMED` |
| Pallet | 48 x 40 in (1219 x 1016 mm), 150 mm high | `ASSUMED` |
| Stack | 9 cartons per layer, 5 layers, 45 cartons, all facing the same way | `ASSUMED` |
| Top of stack | about 1.4 m above the floor | `ASSUMED` (follows from the above) |
| Stretch wrap and straps | Already removed by a person | `ASSUMED` |
| Slip sheets between layers | None | `ASSUMED` |
| Stack pattern | Known in advance, so no camera is needed to find cartons | `ASSUMED` |
| Carton placement accuracy | Each carton within 10 mm of its nominal position | `ASSUMED` |
| Target rate | 6 cartons per minute (one pallet in 7.5 minutes) | `ASSUMED` |
| Conveyor | Already exists, belt top 750 mm high, beside the pallet | `ASSUMED` |
| Pallet swap | Done by a person with a pallet jack | `ASSUMED` |

## Success criteria

- 45 of 45 cartons end up on the conveyor.
- Each lands upright, within 50 mm of the target spot.
- No carton is dropped, and no other carton is knocked off the stack.
- Average rate is at least the target rate.

## Variations

- Carton position off by up to 10 mm in any direction, and rotated by up to 3 degrees.
- Carton weight from 4 kg to 12 kg.
- Friction between cartons, and between carton and gripper, across a low-to-high range.
- One carton missing from a layer.

## Out of scope

- Removing stretch wrap.
- Mixed carton sizes on one pallet.
- What happens to cartons after the conveyor.
- Safety guarding design, beyond counting its cost and floor space.

## Key questions for John (Gate 1)

1. Is this a made-up exercise where ordinary values are fine, or do you have a real
   product or situation in mind? *If unanswered:* made-up, use the values above.
2. Should the system have to find the cartons with a camera, or may it assume a known
   stack pattern? This is the biggest single difference in difficulty and cost.
   *If unanswered:* known pattern, with camera-based finding noted as an extension.
3. Does the rate matter? *If unanswered:* 6 cartons per minute, a modest pace.
4. Is there a budget or floor-space ceiling that should rule options out?
   *If unanswered:* none; report cost and space for every option.

## Decisions log

- 2026-11-10: Scenario chosen as the workflow's first test. John is more interested
  in the workflow than in this scenario's particular answer.
