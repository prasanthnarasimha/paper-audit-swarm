# Parameterized Post-Phase-`N` Final Adjudication Prompts

Runs **once** after all `N` phases are complete and approved.

---

## Step 0 — Master Risk & Evidence Dossier (`scratch/postN_risk_dossier.md`)
Compile one verified dossier covering:
1. Full paper physical/page accounting and citation/dependency totals.
2. Per-phase and cumulative risk table (`F1.1–FN.k`).
3. *(If `formal_verification.enabled`)* Whole-closure trust base, verbatim top-level statement fidelity, `5`-category resolution totals, major refactors, omitted sections, and static-scan vs. live-build caveat.
4. *(If `obfuscation_audit.enabled`)* Consolidated `OBF-01..OBF-k` summary, Rosetta Stone highlights, telemetry from `build_formal_graph.py --obfuscation-signals`, and draft `docs/obfuscation-audit.md` verdict.

---

## Pass 1 (`PostN-R1`) — Concern-by-Concern Satisfaction Audit
> All active reviewers read `scratch/postN_risk_dossier.md`, ALL debates, ALL failure analyses, and ALL formal audits (if enabled). Reply ONLY to `@coordinator`:
> 1. **Concern-by-Concern Audit:** For every key risk (`F1.1–FN.k`) you raised across Phases `1..N`, rate **`AGREE`**, **`PARTIAL`**, or **`DISAGREE`** on whether it is genuinely resolved (distinguishing direct proof vs. refactored bypass vs. static-scan caveat vs. non-constructive/omitted). Ask 1–2 sharp factual questions if `formal_verification.enabled`.
> 2. **Initial Prose / Monograph Verdict** (paper alone, from active `verdict_scale`).
> 3. *(If `formal_verification.enabled`)* **Initial Formal / Code Verdict** — state BOTH *(a) As Statically Audited Today* AND *(b) Conditional on Live Build / Test / Kernel Replay*.
> 4. **Genuine Mistake / Fatal Flaw Ruling:** Explicit **`NO`** or **`YES`** + concise rationale.

---

## Pass 2 (`PostN-Formal-Response`) — Technical Rebuttal *(Only if `formal_verification.enabled`)*
> `formal-analyzer` verifies every factual question from Pass 1 directly against the repository at pinned `HEAD` with exact 1-based line citations, and lists candid concessions clearly.

---

## Pass 3 (`PostN-R2`) — Rebuttals, Concessions & Locked Final Verdicts
> All active reviewers review Pass 1 tallies + Pass 2 technical rebuttal (if any) and reply ONLY to `@coordinator`:
> 1. **Response & Concessions:** Note any rating upgrades/downgrades and reply to at least one peer stance.
> 2. **Final Satisfaction Rating:** `AGREE` | `PARTIAL` | `DISAGREE`.
> 3. **LOCKED FINAL Paper Verdict** (from `verdict_scale`).
> 4. *(If `formal_verification.enabled`)* **LOCKED FINAL Formal / Code Verdict** — *(a) Static Today* AND *(b) Conditional on Live Build/Replay*.
> 5. **Final Genuine Mistake / Fatal Flaw Ruling** (`NO Genuine Mistake Found` or `Flagged Mistake: ...`) + 1-sentence capstone quote.

Freeze exact tallies in `scratch/standardization_spec.md` before writing `docs/final-forensic-audit.md`, `docs/formal-verdict.md` (if enabled), and `docs/obfuscation-audit.md` (if `obfuscation_audit.enabled`).
