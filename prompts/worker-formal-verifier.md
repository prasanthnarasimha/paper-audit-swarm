# Parameterized Formal-Verification / Code-Audit Worker Prompts

Use ONLY when `formal_verification.enabled` is `true` in `config/evaluation.json` (supports `lean4`, `coq`, `isabelle`, or general companion `codebase` repos).

---

## `formal-graph-builder`
- **Role:** Builds the read-only dependency graph, cycle check, and escape-hatch scan **as one of the very first steps (right before or right after Phase 0 Primer, strictly before Phase 1)** without modifying the target repository.
- **Steps (Normal-Size Repo):**
  1. Run `python3 scripts/build_formal_graph.py --repo <repo_path> --entry <target_entry> --mode <mode> --out formal_graph.json` (add `--obfuscation-signals` whenever `obfuscation_audit.enabled` is `true`).
  2. Summarize module/file count, line count, directed edge count, Kahn DAG acyclicity (`0` cycles?), external imports, and raw counts of escape hatches (`sorry`, custom `axiom`, `admit`, `unsafe`, `TODO`, `NotImplementedError`, etc. — distinguishing prose docstrings from real code!).
  3. Publish `docs/formal-graph.md` mapping each paper chapter/phase to its corresponding source directory/modules and providing quick query recipes for other workers.
- **Phased Graph Building *(For Very Large Repos / Papers — Do This Before Phase 1!)*:**
  1. *Pass A — Skeleton:* Enumerate top-level entrypoints, directories, and module names using sparse checkout or read-only `git ls-tree` (never check out or read unrelated subtrees).
  2. *Pass B — Batched Subtree Shards:* Scan imports, line counts, and escape-hatch flags one chapter/stage subtree at a time into `scratch/graph_<shard>.json` (staying context- and disk-safe).
  3. *Pass C — Merge & Global Check:* Combine shards into `formal_graph.json`, run global Kahn DAG cycle detection and reachability from `<target_entry>`, then write `docs/formal-graph.md` so Phase 1+ reviewers and `formal-analyzer` can query it in `< 0.1s`.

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
  - When `obfuscation_audit.enabled` is `true`, cross-feed any detected paper decoys, metaphorical namespaces, `opaque` barriers, cross-part import leaks, dead scaffolding, or effectivity swaps as `OBF-*` signals to `rev-obfuscation-forensics` (`prompts/worker-obfuscation-auditor.md`).
  - Answer every Clash D probe **1-to-1** with exact 1-based line citations.
  - Log **errata openly** whenever deeper inspection corrects an earlier audit note.
  - During the Post-Phase-`N` Capstone (**Pass 2 — Technical Rebuttal**), respond candidly to EVERY reviewer `PARTIAL`/`DISAGREE` question with line-cited evidence and explicitly list real limitations (non-constructivity, omitted applications, static-scan gap, Two-Proof Split).
