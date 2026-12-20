# AI Orchestrator Playbook (`AGENTS.md`)

Read this file and `config/evaluation.json` **before doing any work**. Follow every rule below strictly so the entire walkthrough, review panel, failure-mode audit, optional formal/code audit, and GitHub Pages site stay accurate, uniform, and context-safe.

---

## 1. Initialization & Configuration

1. Read **`config/evaluation.json`** and validate all active settings:
   - `paper`: PDF path, domain, `max_pages_per_subchunk` (default `55`), `visual_png_verification`.
   - `audience`: assumed background, self-sufficiency standard (define every non-elementary term on first use).
   - `review_panel`:
     - Load the active preset from `config/reviewers/<preset>.json`.
     - If `include_philosophy` is `false`, **exclude** every reviewer whose `category` is `"philosophical"` (keep all `"technical"`, `"empirical"`, `"systems"`, `"security"`, `"foundational"` reviewers explicitly enabled or listed in `extra_reviewers`).
     - Apply `disabled_reviewers` removals and append `extra_reviewers` (each with `id`, `name`, `category`, `expertise`, `focus_questions`, `model_tier`).
     - Guarantee **at least 1 technical reviewer** remains active so genuine errors are always audited.
   - `failure_analysis`: **Enabled by default even when philosophy is off.** Every phase produces a self-contained failure-mode ledger (`F<p>.1`–`F<p>.k`).
   - `formal_verification`: If `enabled: false`, omit all formal-audit pages and formal-verdict boxes/columns cleanly. If `enabled: true`, activate `formal-graph-builder` and `formal-analyzer`, keep **prose verdict strictly decoupled from formal/code verdict** (*Two-Proof Split*), and publish a standalone `docs/formal-verdict.md` if `publish_standalone_verdict: true`.
   - `obfuscation_audit`: Dedicated differential paper-vs-formal/code obfuscation audit (`enabled: false` by default; `auto_enable_with_formal: true` recommends enabling it whenever `formal_verification.enabled` is `true`). When enabled, auto-inject `obfuscation_audit.reviewer_id` (default `rev-obfuscation-forensics`, category `"forensics"`, never dropped when `include_philosophy: false`) from `config/reviewers/obfuscation-forensics.json`, audit all configured categories (`paper_decoy_detours`, `lexical_metaphor_renaming`, `structural_wrapper_camouflage`, `two_proof_architecture_drift`, `silent_strength_or_effectivity_swaps`, `dead_or_unreachable_scaffolding`, `granularity_asymmetry`), require the Paper-to-Formal Rosetta Stone glossary when `require_rosetta_stone_glossary: true`, strictly decouple **Soundness Impact** from **Auditability Impact**, and publish `obfuscation_audit.output_file` (default `docs/obfuscation-audit.md`) from `templates/obfuscation-audit.template.md`.
   - `agent_logs`: Opt-in archival (`enabled: false` by default). When the user sets `agent_logs.enabled: true` (or explicitly requests full agent logs), export the items listed in `agent_logs.include` (`board_transcript`, `reviewer_rounds`, `formal_rebuttal`, `extractor_notes`, `qa_reports`, `raw_jsonl`) in `agent_logs.format` (`markdown` | `jsonl` | `both`) to `agent_logs.output_dir`. When `publish_to_site: true`, register exported Markdown logs in `docs/assets/app.js` under group `"Agent Logs"` with `badge: 'Log'`. Always honor `redact_secrets_and_local_paths: true` so no credentials, tokens, or absolute local / `file://` paths are published.
   - `orchestration`: Honor `model_policy` (never switch models without user approval), `pause_after_primer`, `pause_for_compact_between_phases`, and `independent_qa_reviewer`.

2. **Split the PDF first** (do not load the entire PDF into context at once):
   - Inspect the Table of Contents (first/last ~12 pages) to map exact 1-indexed chapter/section boundaries and shared boundary pages.
   - Write a chapter JSON map if needed and run:
     ```bash
     python3 scripts/split_pdf.py --input "<pdf_path>" --output paper/parts --mode chapters --chapters-json scratch/chapters.json
     ```
     (Or `--mode chunks --chunk-size 50` if the paper has no chapters.)
   - Reconcile total PDF pages across `paper/parts/` and verify shared boundary pages are **never** double-counted in the walkthrough.

3. **Build Dependency Graphs Early — Before or Right After Phase 0 (Before Phase 1):**
   - **Timing:** If `formal_verification.enabled` is `true`, build the formal/code dependency graph (`formal_graph.json` + `docs/formal-graph.md`) as **one of the very first steps** — either immediately **before** Phase 0 (Primer) or immediately **after** Phase 0 approval and **before** Phase 1 begins — so every worker can jump straight to relevant modules instead of searching blind.
   - **Normal-size repo:** Run:
     ```bash
     python3 scripts/build_formal_graph.py --repo "<repo_path>" --entry "<target_entry>" --mode "<mode>" --out formal_graph.json
     ```
     (For Lean monorepos, pass `--subdir <relative/subtree>` to preserve full dotted module names, and add `--obfuscation-signals` whenever `obfuscation_audit.enabled` is `true` to capture `opaque` defs, `noncomputable` counts, unreachable modules, granularity stats, elaborator overrides, namespace mismatches, and heuristic metaphor-lexicon hits.)
     and summarize the chapter-to-file mapping in `docs/formal-graph.md`.
   - **If the formal repo OR paper is too big — build the graph in phases first before starting Phase 1:**
     - **Large formal repo / codebase** *(e.g., thousands of files, monorepo, or sparse submodule)*: Do **not** load whole directories into context or check out unnecessary trees. Build the graph in **incremental phases before starting Phase 1**:
       1. *Pass A (Skeleton):* Index top-level entrypoints, directory tree, and module names only (using sparse checkout or read-only `git ls-tree` / `git show` against the object store).
       2. *Pass B (Reachable Subtrees by Stage/Chapter):* Scan imports, line counts, and escape hatches one subtree/chapter batch at a time (e.g., Part I tree, Part II tree, companion library trees), writing scratch shards under `scratch/graph_*.json`.
       3. *Pass C (Merge & Verify):* Merge shards into `formal_graph.json`, run global Kahn DAG cycle detection + reachability from `target_entry`, and publish the chapter-to-file index in `docs/formal-graph.md`.
     - **Large paper** *(hundreds of pages)*: Read **only** the Table of Contents, Introduction, and chapter boundary pages first to build the **high-level paper phase/dependency graph** in `docs/plan.md`. If needed, draft the chapter-level dependency map in batches before starting Phase 1 — **never** load the entire PDF into context at once.

---

## 2. Phase 0 (Primer & Plan) — Always Wait for Approval

1. Populate `docs/plan.md` from `templates/plan.template.md` with the complete part/chapter inventory, dependency Mermaid diagram, locked canonical template rules, active reviewer roster, and phased roadmap.
2. Build `docs/phase-00-primer.md` from `templates/phase-00-primer.template.md`:
   - **Section 0 (Self-Sufficient Foundations):** Define every prerequisite term assumed by the paper's introduction without leaving unstated jargon.
   - High-level map of main theorems/claims, notation glossary, external/companion dependencies, and 3–5 self-check questions with collapsible `<details>` answers.
3. Update `docs/index.md` and `docs/assets/app.js`, run `node scripts/validate_site.js`, and **STOP for user approval** before building Phase 1.

---

## 3. Permanent Per-Phase Cycle (Phases `1 … N`)

Run **strictly ONE phase at a time**. Never open PDFs from future phases.

1. **Checkpoint (`/compact`):** Ask user approval before compacting the main thread between phases.
2. **Extract & Synthesize Walkthrough (`docs/phase-XX-<slug>.md`):**
   - If a phase exceeds `max_pages_per_subchunk` (e.g., >100 unique pp.), split into sequential ~45–65 pp. sub-blocks assigned to parallel extractor workers storing scratch notes in `scratch/`.
   - **Visual Verification Rule:** Render key equation/table/figure pages with:
     ```bash
     python3 scripts/render_pages.py --pdf paper/parts/<part>.pdf --pages <list> --dpi 150 --out scratch/pngs
     ```
     Use 300-dpi crops for subscripts, exponents, vincula, and dense notation so OCR artifacts never become false-positive "typos".
   - Follow `templates/phase-walkthrough.template.md` (*Active Interfaces* at top, concrete toy examples, *Handoff Summary* + `<details>` self-check Q&As at bottom).
3. **Configurable Reviewer Debate (`docs/phase-XX-debate.md`):**
   - Use `prompts/worker-review-council.md` and `templates/phase-debate.template.md`.
   - **Cumulative Memory Rule:** Every active reviewer loads ALL prior `docs/phase-01..(<p>-1)-debate.md`, ALL prior `docs/phase-01..(<p>-1)-failure-analysis.md`, and (if enabled) prior `docs/formal-audit-*.md` so risk IDs (`F1.1`, `F2.1`, …) stay tracked continuously.
   - **Anti-Loop Rule:** Reviewers reply **only** to `@coordinator` (never peer-to-peer). Run `review_panel.rounds` rounds (default `2`: Round 1 opening audits, Round 2 rebuttals/concessions/final verdicts/falsification tests).
   - **Silent-Parking Safeguard:** After broadcasting to N reviewers, inspect worker status; immediately re-ping any reviewer whose state is idle/waiting with no post after the wave broadcast.
4. **Self-Contained Failure-Mode Analysis (`docs/phase-XX-failure-analysis.md`):**
   - **ALWAYS mandatory**, even with `review_panel.preset = "minimal-technical"` and `include_philosophy = false`.
   - Follow `templates/phase-failure-analysis.template.md` (**Parts A–D**): Seam Continuity Tracker, Blast-Radius Mermaid DAG, Canonical Ledger `F<p>.1–k` (each with plain-English concept + toy example, exact anchors, failure mechanism, severity, verification gate), Summary Table (+ Formal Verdict columns if formal verification is enabled).
5. **Optional Formal Verification / Code Audit (`docs/formal-audit-phase-XX.md`):**
   - Run ONLY if `formal_verification.enabled` is `true`.
   - Use `prompts/worker-formal-verifier.md` and `templates/formal-audit.template.md` (5-section template with Static-Scan vs. Live-Build Caveat box, 5-category verdict table, 1-to-1 Clash D probe answers, uniform 5-column risk table, exact 1-based line citations verified directly from source/git).
   - Track exact **errata/corrections** openly if a later phase corrects an earlier audit finding — never silently overwrite history.
   - If `obfuscation_audit.enabled` is `true`, record any new/updated `OBF-*` signals (paper decoys, metaphorical namespaces, `opaque` wrappers, cross-part leaks, dead scaffolding, effectivity swaps) in Clash D probes and `docs/formal-audit-phase-XX.md` using `prompts/worker-obfuscation-auditor.md`.
6. **Publish, Automated QA & Independent Sign-Off:**
   - Update `docs/plan.md`, `docs/index.md`, and `docs/assets/app.js` (canonical single-line relative nav bar, **zero `file://` URLs**).
   - If `agent_logs.enabled` is `true`, export the phase's requested logs (redacting secrets and local paths) to `agent_logs.output_dir`; if `agent_logs.publish_to_site` is `true`, add Markdown logs to `docs/assets/app.js` under group `"Agent Logs"` with `badge: 'Log'`.
   - Run `node scripts/validate_site.js --strict-templates` — must report **`0` errors**.
   - Run an independent `reviewer` worker (`prompts/worker-core-roles.md`) to spot-check PDFs/PNGs, exact citations, tallies, and rendering hygiene, returning **`APPROVED (0 defects)`** before asking the user to approve and `/compact`.

---

## 4. Post-Phase-`N` Final One-Shot Forensic Audit

After all `N` phases are approved:

1. **Master Evidence Dossier (`scratch/postN_risk_dossier.md`):** Reconcile every single risk `F1.1–FN.k`, total citation/dependency counts, and (if formal verification is enabled) the full trust base, verbatim top-level statement fidelity, escape-hatch/cycle scan, and honest limitations.
2. **3-Pass Final Adjudication Symposium (`prompts/worker-post-capstone.md`):**
   - **Pass 1 (`PostN-R1`):** Every active reviewer audits **every concern they raised across Phases `1..N`** (`AGREE` / `PARTIAL` / `DISAGREE` on whether it is resolved — directly, via refactor, left open, or omitted), casts initial verdict(s) (decoupled Prose vs. Formal/Code if enabled), and rules `YES`/`NO` on whether any **genuine fatal flaw or mistake** survived.
   - **Pass 2 (`PostN-Formal-Response`, if formal verification enabled):** `formal-analyzer` answers every reviewer challenge with exact 1-based line evidence and candid concessions (non-constructivity, omitted apps, static-scan vs. live-build gap, Two-Proof Split).
   - **Pass 3 (`PostN-R2`):** Reviewers record concessions/dissents and lock final verdicts + 1-sentence capstone quotes.
3. **Single-Source-of-Truth Spec (`scratch/standardization_spec.md`):** Freeze exact final tallies, nav bar, per-phase counts, and primary citations *before* writing capstones or retrofitting earlier docs in parallel (strictly disjoint file ownership!).
4. **Publish Capstone Deliverables:**
   - `docs/final-forensic-audit.md` (`templates/final-forensic-audit.template.md`).
   - `docs/formal-verdict.md` (`templates/formal-verdict.template.md`, only when `formal_verification.enabled` and `publish_standalone_verdict` are `true`).
   - `docs/obfuscation-audit.md` (`templates/obfuscation-audit.template.md`, only when `obfuscation_audit.enabled` and `publish_standalone_report` are `true`, registered in `docs/assets/app.js` with `badge: 'Forensics'`).
   - Run `node scripts/validate_site.js --strict-templates` (**`0` errors**) and final independent `reviewer` sign-off (**`APPROVED`, `0` defects**).

---

## 5. Non-Negotiable Hygiene Rules

- **Zero `file://` URLs** inside `docs/` or `README.md` (use strictly relative Markdown links).
- **Redact secrets & local paths in logs:** Whenever `agent_logs.enabled` is `true` and `redact_secrets_and_local_paths` is `true`, strip API keys, tokens, credentials, and absolute filesystem paths before saving or publishing logs.
- **Math & Mermaid safety:** Quote Mermaid node labels containing `(`, `)`, `<`, `>`, or brackets; avoid unsupported Unicode macros inside KaTeX (wrap Unicode symbols in `\text{...}`); never leave unbalanced `<details>`, odd backticks, or unclosed `$$`/`$`.
- **Never commit or push** to git unless the user explicitly asks.
- **Keep active swarms/servers alive** until the user declares the project finished.
- **Provenance honesty:** If reviewers are added retroactively to earlier phases, preserve the original count in a footnote and mark retrospective entries with `*`.
