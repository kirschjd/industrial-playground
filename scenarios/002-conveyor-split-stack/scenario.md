# 002: Conveyor splitter and stacker

## Status

- **Stage:** 4 Report written and sent to John (`report.md`). Stopped at Gate 2.
  Tweaks remain open for both machines (`sim/tweak.py`, logged in `tweaks.md`).
- **Next action:** John gives the usefulness verdict: was it useful, what was
  missing or noise. Claude records it in `docs/WORKFLOW_NOTES.md` and does the retro.
- **Waiting on:** John
- **Last updated:** 2026-11-10

## Goal

Two identical boxes travel side by side on a conveyor. Separate them, put one on top
of the other, and deliver the two-high stack, upright and square, to a destination
further down the line, with no person touching the boxes.

## Task steps

1. Two boxes arrive side by side: at the same point along the belt, one on the left
   and one on the right.
2. **Split.** The boxes are separated so each can be handled alone. Whether that
   means moving them apart sideways (two lanes), or one ahead of the other, depends
   on the option and is decided in stage 2.
3. **Lift.** One box (call it the top box) is raised by at least one box height.
4. **Stack.** The top box is brought over the other box (the bottom box) and set
   down on it.
5. **Deliver.** The stack travels to the destination and stops there, still stacked.

Step 4 is the likely risky step: the top box has to land square on a box that may
itself be moving, and stay there.

## Assumptions

Values chosen to fill gaps in the brief. All `ASSUMED` unless John confirmed them.

| Item | Value | Label |
|---|---|---|
| Boxes | Two identical closed, taped, rigid cartons, 400 x 300 x 250 mm (same carton as scenario 001) | `ASSUMED` |
| Box weight | 8 kg each | `ASSUMED` |
| Start pose | Long side along the direction of travel, side faces touching or up to 20 mm apart, centred on the belt | `ASSUMED` |
| Infeed conveyor | Belt, 700 mm wide, top 750 mm above the floor, 0.3 m/s | `ASSUMED` |
| Which box goes on top | Does not matter. The left box goes on the right box | `ASSUMED` |
| Stack orientation | Top box sits the same way round as the bottom box | `ASSUMED` |
| Destination | A marked stop zone on the conveyor, 3 m downstream of the stacking point | `ASSUMED` |
| Flow | A steady stream of pairs, one pair at a time in the machine. Reference rate 10 pairs per minute, for sizing only | `ASSUMED` |
| Sensing | Photo-eyes that see a box edge are allowed. No camera | `ASSUMED` |
| What counts as a solution | Any stacking method. Trade-offs compared in `options.md` | John, 2026-11-10 |

## Success criteria

Measurable. A run passes or fails on these without a human judging it.

- Both boxes end inside the destination zone, one resting on the other, at rest.
- The top box is offset from the bottom box by no more than 25 mm in either
  horizontal direction, and rotated by no more than 5 degrees.
- Both boxes are upright (the face that started on top is still on top).
- Neither box leaves the conveyor system or touches the floor at any time.

Reported as summary statistics, not pass/fail: time from start to destination for one
pair, the highest rate the layout allows in pairs per minute, floor space, and the
hardest impact either box takes (drop height and landing speed).

## Variations

A solution must pass across all of these.

- Start position of each box off by up to 10 mm, and rotated by up to 3 degrees.
- Starting gap between the boxes from 0 (touching) to 20 mm.
- Box weight from 2 kg to 12 kg, including mismatched pairs (heavy on light and
  light on heavy).
- Friction between box and belt, and between box and box, across a low-to-high range.
- One box arriving up to 50 mm ahead of the other.

## Out of scope

- Mixed box sizes, and stacks more than two high.
- How the boxes came to be side by side, and what happens to the stack after the
  destination.
- Soft, crushable or open-topped boxes.
- Safety guarding design, beyond counting its cost and floor space.

## Key questions for John (Gate 1)

At most five, most important first. Each states what will be used if unanswered.

1. Must the conveyor itself do the stacking (ramps, lifts, diverters, pushers), or
   is a robot arm or gantry picking one box onto the other a fair answer?
   *If unanswered:* conveyor-type mechanisms are simulated; an arm or gantry is
   compared on paper only.
2. Is this one pair at a time, or a steady stream of pairs where rate matters?
   *If unanswered:* a steady stream, 10 pairs per minute used for sizing, rate
   reported but not pass/fail.
3. May the boxes stop while one is put on the other, or must everything keep moving?
   *If unanswered:* stopping is allowed. Stacking on the move is noted as an extension.
4. Is this made up, so ordinary values are fine (two identical 8 kg cartons, 400 x
   300 x 250 mm), or is there a real product in mind? *If unanswered:* made up.
5. How neat must the stack be? *If unanswered:* top box within 25 mm of square on
   the bottom box.

## Decisions log

Dated notes of anything John decided or corrected for this scenario.

- 2026-11-10: John started this scenario from a fresh chat. It takes the number 002;
  the folded-cardboard scenario planned as 002 in `docs/PLAN.md` moves to a later
  number.
- 2026-11-10, Gate 1 answers from John:
  1. "Any stacking solution is acceptable, but you should compare tradeoffs."
  2. A stream of pairs.
  3. The boxes may stop during stacking.
  4. Made up. Ordinary values are fine.
  5. The default stack neatness (25 mm, 5 degrees) is fine.
- 2026-11-10: John asked why the ramp-over was estimated dearer than lift and push
  when it "seems simpler". Answer recorded in `options.md`. He then asked for the
  ramp-over to be built ("Sure, build it out"). Done the same day.
- 2026-11-10: John asked for the report.
