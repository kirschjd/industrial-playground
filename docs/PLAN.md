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
- [ ] John's reaction to `options.md`: useful, or noise? `[remote]`

## Phase 2: Tooling

- [ ] Install a current Python and MuJoCo in a project virtual environment (system Python is 3.9) `[claude]`
- [ ] Headless run that saves metrics and a video John can open on his phone `[claude]`
- [ ] Check `docs/SOURCES.md` MuJoCo notes against the MuJoCo documentation `[claude]`
- [ ] Decide how John receives videos and reports on his phone `[remote]`

## Phase 3: Scenario 001 tested and reported

- [ ] Stage 3 tests for the claims listed in `options.md` `[claude]`
- [ ] `report.md` `[claude]`
- [ ] Gate 2: John's usefulness verdict `[remote]`

## Phase 4: Prove it repeats

- [ ] Retro on 001; fix the workflow and template `[claude]`
- [ ] Cold-start test: a fresh session with no chat history takes a new brief through the pipeline using only the repo `[claude]`
- [ ] Scenario 002: folded cardboard boxes (John's original example), which stresses the limits of simulation `[claude]`

## Ongoing

- Component catalog grows as scenarios need parts. No up-front catalog build.
