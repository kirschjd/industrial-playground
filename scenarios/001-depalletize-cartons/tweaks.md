# 001: Tweaks

What-ifs run with `sim/tweak.py`. Baseline: robot 0.45 m from the pallet on a 0.9 m
pedestal, 8 kg cartons, friction 0.4, nothing misplaced. All results `SIM-P` and
subject to the caveats in `tests.md`. The available knobs are listed at the top of
`sim/tweak.py`.

| Date | Asked by | Change | Outcome | What changed against baseline |
|---|---|---|---|---|
| 2026-11-10 | Claude (tool check) | none (baseline) | pass, 45 of 45 | 10.1 per minute, worst placement 7 mm, peak torque 88% of limit |
| 2026-11-10 | Claude (tool check) | cartons 16 kg | pass, 45 of 45 | Controller asked for up to 191% of the torque limit and was capped for 0.9% of the time; tracking error doubled to 1.0 degree. It still worked, but the arm is overloaded |
| 2026-11-10 | Claude (tool check) | cartons 250 x 300 x 200 mm, 6 layers (96 cartons) | pass, 96 of 96 | Rate unchanged at 10.1 per minute; peak torque 97% |
| 2026-11-10 | Claude (tool check) | pedestal 0.6 m | no plan | Cannot lift the first top-layer carton clear |
| 2026-11-10 | Claude (tool check) | arm speed and acceleration limits x1.5 | pass, 45 of 45 | 12.1 per minute; peak torque 102% |
