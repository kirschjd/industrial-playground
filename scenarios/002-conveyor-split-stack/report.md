# 002: Conveyor splitter and stacker. Report

Written 2026-11-10. Evidence labels are defined in `docs/SOURCES.md`.

## Summary

- **Can it be done?** Yes, several ways. Two were simulated and both stacked the
  boxes within the 25 mm limit in 30 of 30 randomised runs (`SIM-P`).
- **Recommended: lift and push** (stop both boxes at a gate, raise one, slide it
  onto the other) when the line may pause for about 3 seconds. It is the cheapest
  ($25k to $45k installed, `EST`), the shortest (about 1.5 m, `SIM-K`) and the most
  accurate (worst offset 3 mm, `SIM-P`), because it squares the boxes against hard
  stops instead of relying on timing.
- **Choose the ramp-over** (one lane climbs and feeds its box onto the other) when
  the line must never stop or the rate must go well above 13 pairs a minute. It
  costs more ($35k to $70k, `EST`), needs 5.0 m (`SIM-K`), and depends on timing two
  moving boxes within 83 ms (`SIM-P`).
- **Biggest uncertainty:** real cardboard. The simulated boxes are rigid and smooth.
  Scuffing as one box slides across another, tape catching, and a soft box sagging
  over the ramp-over's belt nose cannot be seen in simulation. Every cost is an
  estimate, not a quote.

## Comparison

| | A. Manual | B. Bought case stacker | C. Ramp-over | D. Lift and push | E. Suction gantry |
|---|---|---|---|---|---|
| Tested by | paper | paper | simulation | simulation | paper |
| Installed cost (`EST`) | wages, about $45k a year per shift | $50k to $100k | $35k to $70k | $25k to $45k | $30k to $60k |
| Line length used | 1.5 m (`EST`) | 3 to 4 m (`EST`) | 5.0 m (`SIM-K`) | 1.5 m (`SIM-K`) | 1.5 m (`EST`) |
| Line stops per pair | yes | briefly | never | 3.4 s (`SIM-P`) | about 3 s (`EST`) |
| Rate at 0.3 m/s, pairs/min | 8 to 12 (`EST`) | 10 to 20 (`EST`) | 12.2 (`SIM-K`) | 9.0 (`SIM-P`) | 10 to 15 (`EST`) |
| Rate at 0.5 m/s, pairs/min | | | 20 (`SIM-K`) | 13.0 (`SIM-P`) | |
| Worst stack offset, limit 25 mm | by eye | not tested | 11 mm (`SIM-P`) | 3 mm (`SIM-P`) | not tested |
| Top box drops | placed | lowered | 26 mm (`SIM-P`) | 15 mm (`SIM-P`) | lowered |
| Moving parts beyond conveyor | none | clamps, lift | none | lift, pusher, gate | 2 axes, suction |
| Weak point | fatigue at 10 lifts a minute | needs single file first | timing; length | top box dragged across the lower one | suction on a taped top |

The 10 pairs a minute reference rate is `ASSUMED`. At the baseline 0.3 m/s, D falls
just short of it and C clears it. Both clear it at 0.5 m/s.

## Evidence

**What was simulated.** MuJoCo 4.0.0, one pair of rigid 8 kg, 400 x 300 x 250 mm
boxes (`ASSUMED`) per run. Details and reproduction commands are in `tests.md`.

- **Both machines pass the perfect case** with about 1 mm of offset (`SIM-P`).
- **Both pass 30 of 30 randomised cases** drawing every variation at once: position
  within 10 mm, twist within 3 degrees, stagger within 50 mm, each box 2 to 12 kg,
  friction 0.2 to 0.7 (`SIM-P`). Worst offsets: D 3 mm, C 11 mm.
- **Both pass the one-at-a-time extremes**, including a 12 kg box onto a 2 kg box
  and friction as low as 0.1. C comes close to its limits at friction 0.1: 14 mm
  across and 4 degrees of twist (`SIM-P`).
- **D's forces are small.** Peak push 155 N and peak lift 334 N at baseline, 222 N
  and 392 N with a 12 kg top box (`SIM-P`). Ordinary small air cylinders cover
  this (`EST`).
- **C needs its timing correction.** Without it the lower box arrives 150 mm late
  and the upper box tumbles off the deck. With it, the final offset follows any
  remaining timing error one for one: 20 mm out passes, 40 mm fails (`SIM-P`).
- **C's drop is 26 mm, not the 15 mm assumed on paper**, because the belt nose has
  thickness (16 mm, `ASSUMED`).
- **C can be shortened.** An 18 or 25 degree incline still passes with belt friction
  0.6; 25 degrees saves about 0.7 m (`SIM-P`).
- **Costs** are all `EST` from Claude's general knowledge, with no source checked.
  The difference between C and D is mostly conveyor length: C adds 8 to 10
  lane-metres at roughly $2k to $4k a metre, D adds $3k to $6k of actuators. Controls
  and engineering, roughly $15k to $25k, are common to both.

Videos: `media/first_look.mp4` (D) and `media/ramp_first_look.mp4` (C).

## What this does not tell you

- **How real boxes behave.** Simulated boxes do not scuff, snag, crush or sag. D
  drags the top box across the lower one's top face. C tips it over a belt nose.
  Printed, glossy, taped or under-filled boxes may object to either.
- **How accurate real sensors are.** The simulated photo-eyes are perfect. C's
  accuracy depends on them; D's does not.
- **A stream of pairs.** One pair was simulated at a time. Rates are worked out from
  one pair's timing (D) or from the layout (C). Back-to-back pairs, and what happens
  when one arrives early, were not run.
- **Whether drives and actuators are strong enough.** They are as strong as needed
  in simulation. D's reported forces are small, so this is a minor gap.
- **Options A, B and E** were judged on paper only. B and E depend on grip (clamps,
  suction), which the simulator fakes.
- **Reliability.** Jams that happen once in a thousand cycles do not appear.
- **Real prices.** Estimates are for comparing options with each other.

## What would change the answer

- **The line must not stop, or the rate must exceed about 13 pairs a minute:** the
  ramp-over, or a bought stacker, becomes the choice.
- **The box surface must not be rubbed** (print, gloss, labels): the suction gantry
  or a bought stacker, which lower the top box instead of sliding it.
- **Box sizes change often:** the gantry (a setting) beats both simulated machines
  (mechanical resets).
- **Stacks may grow beyond two high:** a bought case stacker, which builds from the
  bottom up.
- **The line has to cover 5 m anyway:** most of the ramp-over's extra cost goes away.
- **Low volume or short-lived job:** stay manual.

## Suggested next step

If this were real: mock up the lift-and-push slide by hand before buying anything.
Put one real box on a table 15 mm above another and push it across at about 0.4 m/s.
That tests the one thing the simulation cannot: whether real cardboard scuffs or
catches. Then ask two conveyor integrators to quote both a lift-and-push station and
a catalogue case stacker, to replace the estimates here with prices.
