# Starter Prompts (`PROMPT.md`)

Copy and paste the variant that matches your task after placing your paper in `paper/` and editing `config/evaluation.json`.

---

## Variant 1 — Default Technical Audit (Fast, No Philosophy, 2 Reviewers)

> Read `AGENTS.md` and `config/evaluation.json` (using `minimal-technical`, `include_philosophy: false`). Split the PDF in `paper/` into parts via `scripts/split_pdf.py`, map the Table of Contents, and draft `docs/plan.md` plus **Phase 0 (Primer & Foundations)** in `docs/phase-00-primer.md`. Make Phase 0 completely self-sufficient for the target audience in `config/evaluation.json`. Run `node scripts/validate_site.js` and **wait for my approval** before starting Phase 1. Keep every later phase strictly one at a time, pausing for `/compact` approval between phases, and keep the Failure-Mode Analysis (`F<p>.1–k`) active in every phase so real technical issues are always caught.

---

## Variant 2 — Full Custom Council (With Optional Philosophy)

> Read `AGENTS.md`, `config/evaluation.json`, and the active reviewer roster under `config/reviewers/` (set `include_philosophy: true` and `preset: "math-philosophy-16"` or your custom preset). Use our active multi-agent swarm (keeping all workers alive until the final audit completes). First split the PDF, build `docs/plan.md`, and complete **Phase 0 (Primer)**; stop for my approval. Then for each phase: compact (ask me first), extract with visual PNG verification (`scripts/render_pages.py`), synthesize walkthrough, run the full configurable reviewer debate with cumulative memory of all prior debates and failure analyses, write the self-contained Failure-Mode Analysis, publish & validate (`node scripts/validate_site.js --strict-templates`), and run independent reviewer sign-off. After Phase `N`, run the 3-pass Final Forensic Audit (`docs/final-forensic-audit.md`).

---

## Variant 3 — Paper + Formal Proof / Codebase Dual Audit (e.g., Lean 4, Coq, ML Repo)

> Read `AGENTS.md` and `config/evaluation.json` with `formal_verification.enabled: true` (`mode`, `repo_path`, `target_entry`, `publish_standalone_verdict: true`). First split the PDF in `paper/`, create `docs/plan.md`, and build the formal/code dependency graph (`formal_graph.json` + `docs/formal-graph.md`) via `scripts/build_formal_graph.py` **before or right after Phase 0 (Primer) and strictly before Phase 1** — if the paper or formal repo is very large, build the graph **in phases/batches first** (skeleton → subtree shards → merged DAG) rather than loading everything into context at once. Deliver **Phase 0 (Primer)** and stop for my approval. For each phase, keep the **prose verdict strictly decoupled from the formal/code verdict** (*Two-Proof Split*), cross-check every `F<p>.k` risk directly against exact 1-based source line numbers (clearly distinguishing static scan vs. live build/tests), and at the end run the 3-pass adjudication (`PostN-R1` → `PostN-Formal-Response` → `PostN-R2`) publishing both `docs/final-forensic-audit.md` and standalone `docs/formal-verdict.md`.

---

## Optional Add-On — Include Full Agent Logs

Append this sentence to any variant above when you want full agent/swarm logs preserved or published:

> Also set `agent_logs.enabled: true` (and `publish_to_site: true` if you want them browsable on GitHub Pages) in `config/evaluation.json`, exporting the requested logs (`board_transcript`, `reviewer_rounds`, `formal_rebuttal`, `extractor_notes`, `qa_reports`, `raw_jsonl`) to `agent_logs.output_dir` with secrets and absolute local / `file://` paths redacted.

---

## Optional Add-On — Differential Paper-vs-Formal Obfuscation Audit

Append this sentence to Variant 3 (or any formal/code-audit run) to actively hunt obvious and non-obvious deliberate obfuscations between the paper and formal repo:

> Also set `obfuscation_audit.enabled: true` in `config/evaluation.json` (auto-injecting `rev-obfuscation-forensics` from `config/reviewers/obfuscation-forensics.json`, even with `include_philosophy: false`). Run `scripts/build_formal_graph.py --obfuscation-signals`, track `OBF-01..OBF-k` across all 7 categories (paper decoys such as Busy-Beaver cutoffs, lexical metaphor renaming, opaque/wrapper camouflage, architecture DAG drift, effectivity swaps, dead scaffolding, granularity asymmetry), strictly separate Soundness Impact from Auditability Impact, and publish `docs/obfuscation-audit.md` (with the Paper-to-Formal Rosetta Stone glossary and reproducible queries) from `templates/obfuscation-audit.template.md`.
