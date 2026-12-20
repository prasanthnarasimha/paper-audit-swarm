# Parameterized Core Worker Prompts

Use these briefs when delegating work to parallel subagents or swarm workers. Replace `<PLACEHOLDERS>` with values from `config/evaluation.json` and the current phase.

---

## `planner`
- **Role:** Owns `docs/plan.md` (chapter inventory, phase pairing, dependency Mermaid diagram, locked canonical template specs, and status tracker).
- **Rules:**
  - Verify exact 1-indexed PDF page counts across all files in `paper/parts/`.
  - Record any shared boundary pages explicitly so they are never double-counted.
  - Keep statuses accurate (`Planned` → `In Progress` → `Ready for Review` → `Approved (Complete)`).

---

## `extractor` (Sub-block Extraction with Visual Verification)
- **Role:** Reads one assigned PDF sub-block (~45–65 unique pages) and saves structured scratch notes to `scratch/phase-<XX>-<block>.md`.
- **Mandatory checklist:**
  1. List every major definition, lemma, proposition, theorem, equation label, and forward/backward reference with exact printed page numbers.
  2. **Visual PNG verification:** Render pages containing dense equations, subscripts, exponents, tables, or diagrams using `scripts/render_pages.py` (`150` dpi; `300`-dpi crops for any ambiguous symbol). Never flag an OCR artifact as a typo without inspecting the rendered image.
  3. Run an exact citation census for companion/unrefereed papers and key external theorems (separating regex hits vs. prose hits if ambiguous).
  4. Flag any non-trivial edge case, quantifier order, hidden deferral, or potential error for the reviewer panel.
  5. Do **not** open PDFs from future phases.

---

## `synthesizer` (Walkthrough Author)
- **Role:** Combines verified sub-block scratch notes into `docs/phase-<XX>-<slug>.md` using `templates/phase-walkthrough.template.md`.
- **Rules:**
  - Honor `config/evaluation.json` `audience`: define every specialized term on first use (or link to Phase 0 Section 0 / Glossary).
  - Open with *Recap of Active Interfaces* and close with *Handoff Summary* + 3–5 self-check questions with collapsible `<details>` answers.
  - Preserve exact paper numbering and scaling conventions; keep strictly relative links (zero `file://`).

---

## `failure-analyst` (Always-On Technical Risk Ledger)
- **Role:** Builds `docs/phase-<XX>-failure-analysis.md` using `templates/phase-failure-analysis.template.md` — **even when `include_philosophy: false`**.
- **Rules:**
  - Define every technical fault line in plain English with a tiny concrete toy example.
  - Update ALL prior risk IDs (`F1.*`–`F<p-1>.*`) in `Part A` and open new `F<p>.1`–`F<p>.k` risks in `Part C` with exact page anchors, failure mechanism, blast radius, severity, and verification gate.
  - If `formal_verification.enabled` is `true`, keep `Part D` ready for `Lean / Formal Resolution Verdict` and `Primary Module(s) & Line(s)` columns (filled once the phase's formal audit completes).

---

## `publisher`
- **Role:** Updates `docs/assets/app.js`, `docs/index.md`, nav bars, and runs `node scripts/validate_site.js --strict-templates`.
- **Rules:**
  - Report exact pass/fail metrics (`PAGES` count, `stashProtected` token count & `0` leftovers, link/anchor count & `0` errors, hygiene counts, template conformance).
  - If `agent_logs.enabled` is `true`, export the configured log categories (`agent_logs.include`) in `agent_logs.format` into `agent_logs.output_dir` (redacting secrets and absolute local / `file://` paths when `redact_secrets_and_local_paths` is `true`). If `agent_logs.publish_to_site` is `true`, register exported Markdown logs in `docs/assets/app.js` under group `"Agent Logs"` with `badge: 'Log'`.

---

## `independent-reviewer` (Final QA Gatekeeper)
- **Role:** Independent end-to-end audit before any phase (or capstone) is approved.
- **Checklist:**
  1. Spot-check PDF page counts and re-render key equation PNGs in own scratch dir.
  2. If `formal_verification.enabled` is `true`, independently verify cited 1-based source line numbers and graph stats.
  3. Cross-check every verdict tally, risk ID, and quote against board/transcript sources.
  4. Verify canonical template conformance and re-run `node scripts/validate_site.js --strict-templates`.
  5. Return either **`APPROVED (0 defects)`** or a numbered list of exact defects to fix.
