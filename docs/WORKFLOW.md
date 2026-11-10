# The scenario pipeline

Every scenario goes through the same five stages. Each stage produces one file in the
scenario folder. The `Status` block at the top of `scenario.md` always says which
stage the scenario is in and what happens next, so a fresh session can continue
without any chat history.

John's involvement is two short check-ins (gates), both answerable from a phone.

| Stage | Who | Output | Gate |
|---|---|---|---|
| 0. Brief | John | `brief.md` | |
| 1. Frame | Claude | `scenario.md` | **Gate 1**: John answers the key questions or says "go with assumptions" |
| 2. Options | Claude | `options.md` | |
| 3. Test | Claude | `runs/`, `tests.md` | |
| 3b. First look and tweaks | Both | `tweaks.md` | Open-ended back-and-forth. John ends it by asking for the report |
| 4. Report | Claude | `report.md` | **Gate 2**: John reads the summary and gives a usefulness verdict |
| 5. Retro | Claude | lines in `docs/WORKFLOW_NOTES.md` | |

## Starting a scenario

John sends a few sentences: the situation and the goal. Claude then:

1. Copies `scenarios/_template/` to `scenarios/NNN-short-name/` (next free number).
2. Saves John's words verbatim in `brief.md`. Never edit them afterwards.
3. Runs stage 1.

## Stage 1: Frame

Turn the brief into something testable. Write `scenario.md` from the template:

- **Task steps.** The job broken into physical steps, in order.
- **Assumptions.** Every gap in the brief filled with a concrete value, labelled
  `ASSUMED`. Pick ordinary, realistic values.
- **Success criteria.** Measurable, so a run can pass or fail without a human.
- **Variations.** What changes between runs (size tolerance, misplacement, weight).
  A solution only counts if it survives these.
- **Key questions.** At most five, ordered by how much the answer would change the
  result. Each one states the assumption that will be used if John does not answer.

Then stop at Gate 1 and send John the key questions only, not the whole file.

## Stage 2: Options (paper)

Write `options.md`. No simulation yet.

- Two to four candidate setups, always including "keep it manual" and, where one
  exists, "buy the commodity machine".
- For each: equipment list, rough cost, footprint, cycle time, and the **riskiest
  step** (the one most likely to make it fail).
- End with a short list of **claims worth testing**: the specific things that paper
  analysis cannot settle, and which rung of the ladder would settle each.

If paper analysis already answers the scenario, skip stage 3 and say so.

## Stage 3: Test

Only for the claims listed in stage 2. Use the lowest rung that settles each claim:

1. **Layout and kinematics.** Can it reach, does it collide, how long does a cycle
   take, how much floor does it need.
2. **Physics (MuJoCo).** Does the risky step work with forces, contact and gravity,
   and does it survive the variations.

Every run is headless and scripted. Each run saves its settings, its metrics, and a
short video or still images to `runs/` (not in git). Copy one short video and any
key images into the scenario's `media/` folder, which is in git, and link them from
the report. Also send the video and images to John in the chat. `tests.md` records what was run,
the result, and the caveats, with evidence labels.

Iterate without John here. Stop iterating when a claim is settled either way, or
after three attempts at the same claim without progress; then report what blocked it.

## Stage 3b: First look and tweaks

Added 2026-11-10 after John found the loop too long: he approved a spec, waited
through the build, and received a large report with no chance to steer.

As soon as one run of the scenario works end to end, before the variation tests:

1. **Send a first look.** The video, five or so headline numbers, and the list of
   knobs John can turn, in plain words. Keep it to one phone screen. Do not wait for
   the full test set.
2. **Take tweaks in plain language.** "What if the cartons were 16 kg?", "move the
   robot back", "put the conveyor on the other side". Each tweak comes back as a
   short card: pass or fail, the numbers that changed against the baseline, a video
   if it helps, and one line on how far to trust it. Aim for minutes, not a session.
3. **Build for this.** Every scenario's simulation must expose its main dimensions
   and settings as knobs, with a `tweak.py` like scenario 001's, so a tweak is a
   command and not a rewrite. If John asks for something that is not a knob yet, say
   so, add it, and say how long it took.
4. **Log every tweak** in the scenario's `tweaks.md`: what John asked, the card, and
   anything learned. This keeps the back-and-forth out of chat history.
5. **Run the heavy tests in parallel.** The variation tests and the report do not
   wait for the tweaking to finish, but the report is only sent when John asks for
   it or the tweaking goes quiet. A tweak John likes can become the new baseline;
   record that in `scenario.md`.

## Stage 4: Report

Write `report.md`:

1. **Summary, one phone screen.** The answer, the recommended setup, cost and
   footprint ranges, and the single biggest uncertainty.
2. **Comparison table** of the options.
3. **Evidence.** Each figure with its label and source.
4. **What this does not tell you.** The limits of the tools and assumptions used.
5. **What would change the answer.**
6. **Suggested next step**, if John wanted to take it further in real life.

John cannot open GitHub during work hours (weekdays, roughly 7:00 to 15:30), so never
rely on a link. Paste the whole report into the chat, in a phone-friendly form, and
attach the media. Then ask for the Gate 2 verdict: was this useful, and what was
missing or was noise?

## Stage 5: Retro

Add to `docs/WORKFLOW_NOTES.md`: John's verdict, what slowed things down, and any
change made to this file or the template as a result. Add new components to
`catalog/` and new tool lessons to `docs/SOURCES.md`.
