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
