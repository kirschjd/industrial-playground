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

- [x] Python 3.12 and MuJoCo 4.0.0 in `.venv` (made with `uv`, installed via Homebrew). Rebuild: `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt` `[claude]`
- [x] Smoke test: headless physics run and offscreen video render work on the Mac Mini `[claude]`
- [ ] Shared run harness in `sim/` that saves settings, metrics and a video per run `[claude]`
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
