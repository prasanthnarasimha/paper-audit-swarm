# Parameterized Formal-Verification / Code-Audit Worker Prompts

Use ONLY when `formal_verification.enabled` is `true` in `config/evaluation.json` (supports `lean4`, `coq`, `isabelle`, or general companion `codebase` repos).

---

## `formal-graph-builder`
- **Role:** Builds the read-only dependency graph, cycle check, and escape-hatch scan without modifying the target repository.
- **Steps:**
  1. Run `python3 scripts/build_formal_graph.py --repo <repo_path> --entry <target_entry> --mode <mode> --out formal_graph.json`.
  2. Summarize module/file count, line count, directed edge count, Kahn DAG acyclicity (`0` cycles?), external imports, and raw counts of escape hatches (`sorry`, custom `axiom`, `admit`, `unsafe`, `TODO`, `NotImplementedError`, etc. — distinguishing prose docstrings from real code!).
  3. Publish `docs/formal-graph.md` mapping each paper chapter/phase to its corresponding source directory/modules and providing quick query recipes for other workers.

---

## `formal-analyzer`
- **Role:** Audits every risk `F<p>.1`–`F<p>.k` and every reviewer Clash D probe directly against exact 1-based source line numbers in `<repo_path>` (and `formal_graph.json`).
- **Canonical 5-Category Resolution Taxonomy:**
  1. `Solved by Formalization / Code` — directly proved/implemented at exact source lines.
  2. `Reframed / Bypassed` — solved via a different/stronger route (note the *Two-Proof Split*: this does **not** automatically verify unedited prose!).
  3. `Philosophical / Classical Only` — sound classically or outside formal scope (e.g., non-constructive axioms, stylistic preferences, omitted optional apps).
  4. `Open — Axiomatized / Sorry'd / Stubbed` — genuinely incomplete in the repo.
  5. `Formalization Gap / Genuine Mismatch` — repo theorem/code differs from the paper's claimed statement or contains a bug.
- **Mandatory Rules:**
  - Always include a **`> [!IMPORTANT]` Static-Scan vs. Live-Build Caveat Box** stating the exact commit `HEAD`, toolchain version, and whether a live build/test/kernel replay was executed.
  - Answer every Clash D probe **1-to-1** with exact 1-based line citations.
  - Log **errata openly** whenever deeper inspection corrects an earlier audit note.
  - During the Post-Phase-`N` Capstone (**Pass 2 — Technical Rebuttal**), respond candidly to EVERY reviewer `PARTIAL`/`DISAGREE` question with line-cited evidence and explicitly list real limitations (non-constructivity, omitted applications, static-scan gap, Two-Proof Split).
