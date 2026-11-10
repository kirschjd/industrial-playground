# Workflow notes

One entry per finished scenario, plus anything noticed along the way. Record John's
usefulness verdict in his own words.

<!-- Entry format:
## NNN scenario name (date)
- John's verdict:
- What was useful:
- What was noise or missing:
- What slowed things down:
- Changes made to WORKFLOW.md or the template:
-->

## Running notes

- 2026-11-10, John on the paper stage of 001 (`options.md`): "This paper is
  interesting, and it is the kind of thing I am interested in. I'd also like to see
  what the simulation results are." So the paper stage is useful on its own, and it
  does not replace the simulation stage for him.

## 001 Depalletize cartons (2026-11-10)

- John's verdict: "This is useful and informative."
- What was missing, in his words: "I have relatively little input in terms of
  customization, follow-up, or control... the loop is relatively large (as in, you
  make a spec, ok it with me, spend a fair bit of time making/testing the scenario,
  then finally come back to me with a large report)... it would be nice to be able
  to have some back-and-forth on the scene, be able to tweak something and see a new
  scenario."
- Claude's reading: this does not conflict with his three tests. "Usable for Claude"
  means no dependence on chat history, not no conversation. The fix is a short
  interactive loop whose state is written to the repo.
- What slowed things down: a gripping artefact took several rounds to diagnose; the
  first delivery relied on GitHub links John could not open at work.
- Changes made: stage 3b (first look and tweaks) added to `WORKFLOW.md`; `tweak.py`
  added to scenario 001 (a tweak takes 20 to 80 seconds); reports are pasted into chat.
