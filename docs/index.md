# Paper Walkthrough & Forensic Audit

> [!NOTE]
> **Template Ready.** Replace this placeholder after placing your PDF in `paper/`, editing `config/evaluation.json`, and running Phase 0 (`docs/phase-00-primer.md`).

---

## Quick Links

- **[Walkthrough Plan](plan.md)** — chapter inventory, active reviewer panel, dependency graph, and phase status tracker.

---

## Walkthrough Progress

| Phase | Title | Source Files | Unique pp. | Status | Companion Audits |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **0** | Primer & Foundations | — | — | Planned | — |
| **Post-N** | Final Forensic Audit | All Phases `0–N` | — | Planned | — |

---

## How This Site Works

- **Zero-build GitHub Pages:** Enable **Settings → Pages → Deploy from branch → `main` / `/docs`**. `docs/.nojekyll` prevents Jekyll from altering `$...$` LaTeX math.
- **Local preview:** Run `node scripts/serve_docs.js` and open `http://localhost:8000`.
- **QA check:** Run `node scripts/validate_site.js --strict-templates` after every phase.
