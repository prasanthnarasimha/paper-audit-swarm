[Home](index.md) · **Plan**

# Walkthrough Plan *(Template Starter)*

> [!NOTE]
> Populate this file from `templates/plan.template.md` during **Phase 0** once `paper/` contains your PDF and `scripts/split_pdf.py` has split it into `paper/parts/`.

## Active Configuration

Edit `config/evaluation.json` before starting:

- **Default reviewer panel:** `minimal-technical` (**2 technical reviewers, zero philosophy**)
- **Optional philosophy:** set `review_panel.include_philosophy: true` and `preset: "math-philosophy-16"`
- **Failure-mode analysis:** enabled by default (`F<p>.1–k` every phase)
- **Optional formal/code verification:** set `formal_verification.enabled: true` (`lean4`, `coq`, `isabelle`, or `codebase`)

## Next Action

1. Place source PDF in `paper/`.
2. Edit `config/evaluation.json`.
3. Hand `AGENTS.md` + `PROMPT.md` to your AI agent to generate **Phase 0**.
