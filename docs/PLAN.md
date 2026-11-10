# Plan

The goal of the early phases is the workflow, not the scenario. Scenario 001 is the
test piece. See the three tests in `CLAUDE.md`.

## Phase 0: Scaffold (done 2026-11-10)

- [x] Repo, `CLAUDE.md`, workflow, sources guide, scenario template `[claude]`

## Phase 1: Scenario 001 on paper

Exercises stages 0 to 2 with no tooling, to find out early whether the output is useful.

- [x] Frame scenario 001 `[claude]`
- [x] Gate 1: John answered the key questions (recorded in the scenario's decisions log) `[remote]`
- [x] Write `options.md` for 001 `[claude]`
- [x] John's reaction to `options.md`: useful (see `docs/WORKFLOW_NOTES.md`) `[remote]`

## Phase 2: Tooling

- [x] Python 3.12 and MuJoCo 4.0.0 in `.venv` (made with `uv`, installed via Homebrew). Rebuild: `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt` `[claude]`
- [x] Smoke test: headless physics run and offscreen video render work on the Mac Mini `[claude]`
- [x] Shared arm model, inverse kinematics and motion timing in `sim/arm.py` `[claude]`
- [ ] Pull the run loop, video and results writing out of scenarios 001 and 002 into `sim/` (002 added `sim/conveyor.py` but has its own run loop) `[claude]`
- [ ] Check `docs/SOURCES.md` MuJoCo notes against the MuJoCo documentation `[claude]`
- [x] Delivery route: GitHub is not reachable for John at work. Reports are pasted into the chat; video and images sent in the chat display fine (John, 2026-11-10) `[remote]`

## Phase 3: Scenario 001 tested and reported

- [x] Stage 3 tests for the claims listed in `options.md` `[claude]`
- [x] `report.md` `[claude]`
- [x] Gate 2: John's verdict: useful, but the loop is too long and he wants back-and-forth (see `docs/WORKFLOW_NOTES.md`) `[remote]`
- [x] Tweak loop: stage 3b in `docs/WORKFLOW.md`, `tweak.py` for scenario 001 `[claude]`
- [ ] John tries the tweak loop on scenario 001 and says whether it is the kind of control he wanted `[remote]`
- [ ] Replace the `EST` arm figures in `sim/arm.py` with datasheet values (`SPEC`) and start `catalog/` `[claude]`

## Phase 4: Prove it repeats

- [x] Retro on 001; workflow changed `[claude]`
- [ ] Cold-start test: John is running this himself from a separate chat with a smaller model, starting 2026-11-10. Record what went wrong in `docs/WORKFLOW_NOTES.md` and fix the docs `[remote]`
- [x] Scenario 002 (conveyor splitter and stacker, John's brief of 2026-11-10): framed `[claude]`
- [x] Scenario 002, Gate 1: John answered (recorded in the scenario's decisions log) `[remote]`
- [x] Scenario 002: `options.md` `[claude]`
- [x] Scenario 002: option D simulated, first look sent 2026-11-10 `[claude]`
- [x] Scenario 002: option C (ramp-over) built at John's request; variation tests for C and D in `tests.md` `[claude]`
- [x] Scenario 002: `report.md` written and sent 2026-11-10 `[claude]`
- [ ] Scenario 002, Gate 2: John's usefulness verdict. blocks: scenario 002 retro `[remote]`
- [ ] Scenario 002: retro in `docs/WORKFLOW_NOTES.md` `[claude]`
- [ ] Scenario 003: folded cardboard boxes (John's original example), which stresses the limits of simulation `[claude]`

## Ongoing

- Component catalog grows as scenarios need parts. No up-front catalog build.
