# Decisions

Newest last. Each entry: what, why, who decided.

## 2026-11-10

- **The workflow is the product.** Individual scenarios matter less than having a
  pipeline that is repeatable, useful, and usable by both John and Claude. (John)
- **John directs, Claude operates the tools.** John will not run MuJoCo himself. He
  needs enough understanding to judge whether results are accurate and actionable,
  so every result states its source and reliability. (John)
- **Fidelity ladder.** Paper analysis, then layout and kinematics, then MuJoCo
  physics for the risky step only. Most cost and space questions are answered before
  any physics. (Claude proposed, John did not object)
- **MuJoCo as the simulator.** It runs on the Mac Mini. NVIDIA Isaac Sim needs
  NVIDIA hardware. (Claude)
- **First scenario: depalletizing rigid cartons onto a conveyor.** Chosen because
  MuJoCo handles it well, so it tests the pipeline rather than the simulator. The
  folded-cardboard scenario comes second. (Claude proposed, John agreed)
- **Evidence labels** `SPEC`, `SIM-K`, `SIM-P`, `EST`, `ASSUMED` on every figure.
  (Claude, in response to John's requirement to know his sources)
