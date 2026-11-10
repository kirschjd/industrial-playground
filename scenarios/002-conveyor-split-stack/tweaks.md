# 002: Tweaks

What-ifs run with `sim/tweak.py`. Two machines: option D, lift and push (default)
and option C, ramp-over (`machine=ramp`). Full variation tests are in `tests.md`.

## D. Lift and push

Baseline: two 8 kg,
400 x 300 x 250 mm boxes starting 10 mm apart, conveyor 0.3 m/s, friction 0.4 on
rollers and box-on-box, lift 0.3 m/s, pusher 0.4 m/s, nothing misplaced. All results
`SIM-P`: boxes are perfectly rigid, actuators are as strong as they need to be,
sensing is perfect, and friction values are `ASSUMED`. Actuator and conveyor speeds
are `ASSUMED`. The available knobs are listed at the top of `sim/tweak.py`.

First look sent to John 2026-11-10 (`media/first_look.mp4`, `media/first_look_frames.png`).

Perfect-case errors, explained: the top box ends 1 mm off along travel and 0.4 mm
off across (contact softness, not a mechanism error). It tilts 4.5 degrees for a
moment as it crosses the 15 mm step down onto the lower box, then lands at 0.26 m/s.

| Date | Asked by | Change | Outcome | What changed against baseline |
|---|---|---|---|---|
| 2026-11-10 | Claude (tool check) | none (baseline) | pass | Offset 1 mm, station cycle 6.7 s (9.0 pairs/min, short of the 10 reference), stopped 3.4 s, peak push 155 N, peak lift 334 N |
| 2026-11-10 | Claude (tool check) | conveyor 0.5 m/s, lift 0.5 m/s, pusher 0.6 m/s | pass | Cycle 4.6 s, 13.0 pairs/min; push force 223 N; offset 1.4 mm |
| 2026-11-10 | Claude (tool check) | friction 0.2 on rollers and box-on-box | pass | No meaningful change |
| 2026-11-10 | Claude (tool check) | 12 kg box onto a 2 kg box | pass | Push force 222 N, lift 392 N; offset 1 mm |
| 2026-11-10 | Claude (tool check) | boxes start 10 mm off, twisted 3 degrees opposite ways, left one 50 mm ahead | pass | Cycle 6.9 s (waits for the trailing box); offset under 1 mm |

## C. Ramp-over

Built 2026-11-10 at John's request ("Sure, build it out"). Baseline: same boxes and
frictions, belt friction 0.6, 12 degree incline, speed trim on, timing offset -10 mm
(calibrated from the first clean run). Same caveats as above. First look sent
2026-11-10 (`media/ramp_first_look.mp4`, `media/ramp_first_look_frames.png`).

| Date | Asked by | Change | Outcome | What changed against baseline |
|---|---|---|---|---|
| 2026-11-10 | Claude (tool check) | none (baseline) | pass | Offset 1 mm, never stops, 12.2 pairs/min by layout, stacker 5.0 m long, top box drops 26 mm and lands at 0.38 m/s |
| 2026-11-10 | Claude (tool check) | speed trim off | fail | Lower box arrives 150 mm late; upper box tumbles off the deck |
| 2026-11-10 | Claude (tool check) | timing left 20 mm out, then 40 mm out | pass, then fail | Offset follows the timing error one for one |
| 2026-11-10 | Claude (tool check) | conveyor 0.5 m/s | pass | 20 pairs/min by layout |
| 2026-11-10 | Claude (tool check) | conveyor 0.8 m/s | fail | Stack is fine but overruns the destination zone |
| 2026-11-10 | Claude (tool check) | incline 18, then 25 degrees | pass | Shorter machine; top box tilts as far as the incline |
