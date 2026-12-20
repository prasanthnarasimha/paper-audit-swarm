# Paper Forensic Walkthrough & Audit Template

A reusable, **GitHub Pages–ready**, **multi-agent template** for producing a self-sufficient phased walkthrough, configurable expert review debates, technical failure-mode ledgers, optional formal-verification / code audits, and a final one-shot forensic audit for any long technical paper or monograph (mathematics, computer science, ML, physics, cryptography, economics, etc.).

## Key Features

- **Configurable Reviewer Panel (`config/evaluation.json`):** Use just **2 technical reviewers** by default (`minimal-technical` — zero philosophy), switch to **pure-math technical**, **CS/ML/Systems**, **Physics**, a custom domain panel, or opt into the full **16-tradition math-philosophy council** (`include_philosophy: true`).
- **Always-On Technical Issue Detection:** Even with philosophy disabled, every phase builds a self-contained **Failure-Mode Analysis (`F<p>.1–k`)** with plain-English toy examples, blast-radius DAGs, and cross-phase risk tracking.
- **Optional Formal-Verification / Code Audit Layer:** Point `formal_verification` at a Lean 4, Coq, Isabelle, or companion codebase repo to cross-check every flagged risk against source code, build a dependency DAG, run a Pass 2 technical rebuttal, and publish a standalone **Formal Verdict** page decoupled from the prose verdict.
- **Dedicated Paper-vs-Formal Obfuscation Audit (`obfuscation_audit`):** Disabled by default (`auto_enable_with_formal: true`). Detects obvious paper decoys and lexical metaphor camouflage plus non-obvious structural obfuscations (`opaque` barriers, import-DAG drift, effectivity swaps, unreachable scaffolding, granularity asymmetry), auto-injects `rev-obfuscation-forensics` (`config/reviewers/obfuscation-forensics.json`), collects heuristic telemetry via `scripts/build_formal_graph.py --obfuscation-signals`, and publishes `docs/obfuscation-audit.md` with a Paper-to-Formal Rosetta Stone glossary.
- **Opt-In Agent Logs (`agent_logs`):** Disabled by default; toggle `agent_logs.enabled: true` (and optionally `publish_to_site: true`) to archive and/or publish full swarm transcripts, round-by-round reviewer messages, formal rebuttals, extractor notes, and QA reports with automatic secret and local-path redaction.
- **Context-Safe Phased Execution:** Splits large PDFs into chapters or chunks, sub-chunks chapters over 100 pages, visually renders dense pages to PNG to defeat OCR errors, enforces locked canonical templates from Phase 1 onward, and pauses for `/compact` between phases.
- **Zero-Build GitHub Pages Site (`docs/`):** Static Markdown + KaTeX + Mermaid SPA shell with dark/light mode, auto-TOC, math-safe pre-parsing, race-safe fetching with timeout, and zero build tooling.

## Quickstart

1. **Create a repo from this template** on GitHub (Settings → **Template repository**).
2. **Add your paper** to `paper/` (e.g., `paper/my-paper.pdf`).
3. **Edit `config/evaluation.json`:**
   - Set `paper.title`, `paper.authors`, `paper.domain`, and `paper.pdf_path`.
   - Pick a reviewer preset under `review_panel.preset` (or define `extra_reviewers` / custom file in `config/reviewers/`).
   - Set `review_panel.include_philosophy` to `true` or `false`.
   - Optionally enable `formal_verification` (`enabled: true`, `mode: "lean4" | "coq" | "isabelle" | "codebase"`, `repo_path`, `target_entry`).
   - Optionally enable `obfuscation_audit` (`enabled: true`, `publish_standalone_report: true`) to detect obvious and non-obvious paper-vs-formal obfuscations with `rev-obfuscation-forensics` and publish `docs/obfuscation-audit.md` (with `prompts/worker-obfuscation-auditor.md` and `templates/obfuscation-audit.template.md`).
   - Optionally enable `agent_logs` (`enabled: true`, `publish_to_site: true`) to archive/publish full agent transcripts and reviewer round logs (secrets and local paths redacted automatically).
4. **Hand `AGENTS.md` + `PROMPT.md` to your AI coding agent** (Claude/Gemini/Codex/Swarm). Start with **Phase 0 (Primer & Plan)** and approve before advancing phase by phase.
5. **Preview locally** with the HTTP/1.1 Node server (recommended on WSL2/Windows):
   ```bash
   node scripts/serve_docs.js
   ```
   Open `http://localhost:8000`.
6. **Validate before publishing:**
   ```bash
   node scripts/validate_site.js --strict-templates
   ```
7. **Publish on GitHub Pages:** Settings → Pages → Deploy from branch → `main` / `/docs`. (`docs/.nojekyll` disables Jekyll so `$...$` LaTeX renders untouched.)

## Repository Layout

```text
.
├── AGENTS.md                  # Master AI orchestrator playbook (read first!)
├── PROMPT.md                  # Copy-paste starter prompts (3 modes)
├── config/
│   ├── evaluation.json        # Active paper, reviewer & feature configuration
│   ├── evaluation.schema.json # JSON Schema for validation & editor hints
│   └── reviewers/             # Swappable reviewer presets (zero-philo to 16-bee)
├── prompts/                   # Parameterized swarm/subagent worker role briefs
├── templates/                 # Locked canonical Markdown templates for all docs
├── scripts/                   # PDF split, PNG render, formal graph, server, QA
├── docs/                      # Zero-build GitHub Pages site (docs/.nojekyll)
└── paper/                     # Drop source PDF(s) here
```

## License

Replace this notice with your preferred license when instantiating your repository.
