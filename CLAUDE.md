# Industrial Playground: context for Claude

Read this file first, every session. Then read, in order:

1. `docs/WORKFLOW.md`: the scenario pipeline. Follow it exactly.
2. `docs/SOURCES.md`: evidence labels and what each information source can and cannot tell us.
3. `docs/PLAN.md`: project phases and the current task list.
4. `docs/DECISIONS.md`: what has been decided and why.
5. The scenario folder you are working on, starting with its `scenario.md`.

## The project in one paragraph

A workbench for quickly exploring industrial automation problems. Each problem is a
**scenario**: a rough description and a goal (for example, "take a pallet of folded
cardboard boxes, depalletize them, unfold them, and stand them on a platform"). For
each scenario we work out how much machinery it would take, whether it is possible at
all, and what it would cost in money and floor space. Simulation (MuJoCo) is one tool
for this, used only where it answers a question paper analysis cannot.

## What John wants from it

1. To learn about MuJoCo, digital twins, robotics, and how modern automation systems
   are put together.
2. To judge tasks: how much mechanisation a task needs, or whether it can be done.
3. To judge setups: cost, space, and similar practical measures.

John directs the work from a distance, usually from his phone. He does not run the
tools himself. He needs to know them well enough to judge whether a result is
accurate and actionable.

## The three tests the workflow must pass

John stated these on 2026-11-10. If the workflow fails any one, the project will not
get used. Judge every change to the workflow against them.

1. **Useful.** A scenario's output must tell John something he can act on or learn
   from. Claude cannot fully judge this, so ask John for a usefulness verdict at the
   end of every scenario and record it in `docs/WORKFLOW_NOTES.md`.
2. **Usable for John.** Starting a scenario takes a few sentences typed on a phone.
   Claude fills in the gaps with labelled assumptions rather than asking long lists
   of questions. Outputs lead with a one-screen summary.
3. **Usable for Claude.** A scenario's outcome must not depend on earlier
   conversation. Everything needed to continue lives in the repo. A fresh session
   with no chat history must be able to pick up any scenario from its files.

## Starting a new scenario from a fresh chat

John will give a few sentences: a situation and a goal. Do this, in order:

1. Read `docs/WORKFLOW.md` and `docs/SOURCES.md` fully. They are short.
2. Copy `scenarios/_template/` to `scenarios/NNN-short-name/` and save John's words
   in `brief.md`.
3. Write `scenario.md` (stage 1), commit, and send John only the key questions.
4. Carry on through the stages. Do not skip the paper stage (`options.md`).
5. As soon as one simulated run works, send John the first look (stage 3b) rather
   than finishing every test first.

Scenario 001 is a complete worked example of every file. Read its files for the
expected length and tone, and its `sim/` folder for how a simulation is laid out.

## Practical notes

- **Python.** Use `.venv/bin/python` in the repo root (Python 3.12, MuJoCo 4.0.0).
  If `.venv` is missing: `/opt/homebrew/bin/uv venv --python 3.12 .venv` then
  `/opt/homebrew/bin/uv pip install --python .venv/bin/python -r requirements.txt`.
- **Reuse.** `sim/arm.py` has a generic 20 kg cobot arm, inverse kinematics and
  motion timing. `scenarios/001-depalletize-cartons/sim/cell.py` shows planning, a
  physics run with pass/fail checks, and video rendering. `tweak.py` there shows the
  what-if tool every scenario needs. Copy and adapt; move shared pieces into `sim/`.
- **MuJoCo angles** default to degrees. Put `<compiler angle="radian"/>` in models.
- **Run the perfect case first.** Before any variation, run with nothing misplaced
  and explain every error in it. Scenario 001's gripping artefact was found this way.
- **Gripping** is faked by rigidly attaching the object to the gripper (see
  `docs/SOURCES.md`). Say so in every result that involves a grip.
- **Delivering to John.** He usually cannot open GitHub. Paste reports and cards
  into the chat. Send videos and images as files in the chat; the tool may report
  "not delivered" even though John receives them, so send anyway and ask him.
- **Commit and push** after each stage, so work survives the session ending.

## Rules

- **Every number and claim in a scenario carries an evidence label** from
  `docs/SOURCES.md`. No unlabelled figures. If Claude made it up to keep moving, it
  is labelled `ASSUMED` or `EST`, never dressed up as a result.
- **Write it down before the turn ends.** Anything John decides or corrects in chat
  goes into the scenario's files (or `docs/DECISIONS.md` if it is project-wide) in
  the same turn.
- **Keep the loop short.** John wants back-and-forth, not one big report at the
  end. See stage 3b in `docs/WORKFLOW.md`.
- **Climb the fidelity ladder only as far as needed.** Paper first, then layout and
  kinematics, then physics for the risky step only. Say why each climb is needed.
- **Always include the boring options.** Every scenario's option list includes
  "keep it manual" and "buy the commodity machine" where one exists.
- **Explain the tool when it matters.** When a result depends on a limitation of a
  tool (MuJoCo treating things as rigid, a friction value that was guessed), say so
  next to the result, in plain language. Add anything new to `docs/SOURCES.md`.
- **Improve the workflow, not just the scenario.** When something was awkward or
  wasted John's time, change `docs/WORKFLOW.md` or the template and note it in
  `docs/WORKFLOW_NOTES.md`.
- Tasks are tagged `[claude]`, `[remote]`, `[home]` as in John's global instructions.
- Generated output (videos, large logs) stays out of git. See `.gitignore`.

## Layout

```
CLAUDE.md            this file
docs/                workflow, sources, plan, decisions, workflow notes
scenarios/_template/ copy this to start a scenario
scenarios/NNN-slug/  one folder per scenario
catalog/             components (arms, grippers, conveyors) with specs and prices
sim/                 shared simulation code (created when first needed)
```
