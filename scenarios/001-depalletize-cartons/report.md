# 001: Report

2026-11-10. Depalletizing identical rigid cartons onto a conveyor. Made-up scenario,
used as the first test of the workflow.

## Summary

- **Can it be automated?** Yes, easily. This is a solved problem and every option
  considered can do it.
- **Recommended automated setup:** one collaborative robot arm of the 20 kg,
  1.75 m class with a vacuum gripper, on a 0.9 m pedestal, 0.45 m from the pallet.
- **Rate:** 10 cartons a minute in simulation (`SIM-K`, `SIM-P`). Expect less in
  practice once safety slow-downs are included.
- **Cost:** $80k to $150k installed (`EST`, not from quotes).
- **Floor space:** equipment fits in 2.5 x 2.0 m (`SIM-K`); about 3.5 x 3 m with
  access and safety space (`EST`).
- **Without a camera:** works as long as layers are within about 40 mm of where the
  robot expects them (`SIM-P`).
- **Cheapest answer overall:** a person with a lift-assist device, at $10k to $20k
  (`EST`). The robot only pays back if unloading is a full-time job.
- **Biggest uncertainty:** whether vacuum cups hold real cartons. Simulation cannot
  test this.

## See it

- Video of the nominal run at 6x speed, 45 seconds: [`media/nominal.mp4`](media/nominal.mp4)
- Top view of the cell: [`media/layout.png`](media/layout.png)

The cartons lined up in the background of the video are ones already taken off the
conveyor.

## Options compared

| | Manual + lift-assist | Cobot cell | Industrial robot cell | Layer depalletizer |
|---|---|---|---|---|
| Rate, cartons/min | 6 to 10 `EST` | 10 `SIM-P` | 10 to 25 `EST` | 20 to 40+ `EST` |
| Installed cost | $10k to $20k `EST` | $80k to $150k `EST` | $150k to $300k `EST` | $150k to $400k+ `EST` |
| Floor space | 2.5 x 2.5 m `EST` | 3.5 x 3 m `SIM-K` + `EST` | 4 x 4 m `EST` | 4 x 8 m `EST` |
| Simulated? | no | yes | no | no |

Detail on each option is in `options.md`.

## What simulation added to the paper analysis

1. **It corrected the layout.** The paper stage assumed a 0.7 m pedestal 0.3 m from
   the pallet. That fails: the arm hits the top cartons. The pedestal needs to be
   0.9 m, or the robot further back. The paper stage worried about the far bottom
   corners, which turned out to be fine.
2. **It gave a rate.** 10.1 cartons a minute, at the top of the paper estimate of 6 to 10.
3. **It put a number on the camera question.** Blind picking works up to about 40 mm
   of layer shift, limited by placement accuracy. Past about 60 mm it fails
   physically. If pallets arrive within 40 mm, no camera is needed.
4. **It confirmed the payload concern.** 12 kg cartons take the shoulder joint to
   its estimated torque limit.

Full results and caveats are in `tests.md`.

## What this does not tell you

- **Whether suction works.** The grip is faked: the carton is simply stuck to the
  pad. Seal on real cardboard, and whether tape holds a hanging 12 kg carton, need a
  physical trial.
- **Anything exact about this arm.** It is a generic arm built from remembered
  figures, not a verified model of a real product.
- **Real prices.** Every dollar figure is an estimate.
- **Reliability.** 47 runs is not thousands of cycles. Rare jams do not show up.
- **How a camera would perform.** Only when one becomes necessary.
- **Soft carton behaviour.** Cartons were perfectly rigid boxes.

## What would change the answer

- Pallets that arrive shifted by more than 40 mm, or mixed patterns: add a camera
  ($15k to $50k, `EST`).
- Cartons much over 12 kg: a larger, fenced industrial robot.
- A required rate well above 10 a minute: an industrial robot or a layer depalletizer.
- Unloading that is only an occasional task: stay manual.

## Suggested next step if this were real

Get the datasheet for a specific arm and gripper and replace the estimated figures,
then ask a vendor to trial the gripper on the actual cartons.
