# Parameterized Reviewer Council Prompts

Works identically whether `config/evaluation.json` selects **2 technical reviewers** (`minimal-technical`, zero philosophy) or **16+ philosophical/domain reviewers** (`math-philosophy-16` or custom).

---

## Active Roster Filtering Rule (Coordinator)
Before launching a round:
1. Load `config/reviewers/<preset>.json`.
2. Drop any reviewer with `category == "philosophical"` when `review_panel.include_philosophy == false`.
3. Drop any ID in `review_panel.disabled_reviewers` and append `review_panel.extra_reviewers`.
4. If `obfuscation_audit.enabled == true` and `obfuscation_audit.add_reviewer_persona == true`, auto-append `obfuscation_audit.reviewer_id` (default `rev-obfuscation-forensics`) from `config/reviewers/obfuscation-forensics.json` (do NOT drop it when `include_philosophy == false`, because its category is `"forensics"`).
5. Use the active preset's `verdict_scale` verbatim (and let `rev-obfuscation-forensics` additionally record its obfuscation severity rating from `obfuscation-forensics.json`).

---

## Round 1 Prompt (`P<XX>-R1` — Opening Audits)

> **Phase `<XX>` Review — Round 1 (`P<XX>-R1`)**
> Active reviewers: `@<id-1> @<id-2> ...`
>
> **Required Reading (Cumulative Memory):**
> 1. `docs/phase-<XX>-<slug>.md` (current phase walkthrough)
> 2. ALL prior debates (`docs/phase-01..(<XX>-1)-debate.md`) and ALL prior failure analyses (`docs/phase-01..(<XX>-1)-failure-analysis.md`)
> 3. *(If `formal_verification.enabled`)* All prior formal audits (`docs/formal-audit-*.md`)
>
> **Reply ONLY to `@coordinator`** (anti-loop rule; concise, evidence-based) with:
> 1. **Expertise-Lens Assessment:** Apply your `expertise` and `focus_questions` strictly to Phase `<XX>`'s content. Highlight what genuinely works and every concrete weakness, edge case, hidden assumption, or unverified dependency.
> 2. **Tracked Risk Updates (`F1.*`–`F<XX-1>.*`):** Which prior open risks passed, worsened, or remain open in this phase?
> 3. **New Candidate Failure Risks:** Propose concrete candidate fault lines (with exact page/equation/section references) for `docs/phase-<XX>-failure-analysis.md`.
> 4. **Opening Verdict:** Choose exactly ONE verdict from the active `verdict_scale` + 1-sentence rationale.

---

## Round 2 Prompt (`P<XX>-R2` — Rebuttals, Concessions & Final Phase Verdicts)

> **Phase `<XX>` Review — Round 2 (`P<XX>-R2`)**
> Active reviewers: `@<id-1> @<id-2> ...`
>
> Read the Round 1 summary & key clashes (`#seq_start–#seq_end`). **Reply ONLY to `@coordinator`** with:
> 1. **Rebuttals & Concessions:** Address at least one peer reviewer's Round 1 critique — state where you concede and where you maintain dissent.
> 2. **Final Phase `<XX>` Verdict:** Choose ONE verdict from `verdict_scale` (note any upgrade/downgrade from Round 1).
> 3. **Concrete Verification / Falsification Tests:** Name 1–2 exact checks for the next phase (and/or `formal-audit-phase-<XX>.md` Clash D probes if formal verification is enabled).

---

## Coordinator Anti-Stall Safeguard
After broadcasting a round, check worker status. If the round pauses below `N/N` replies, immediately ping any reviewer whose status is `waiting`/`idle` and has not posted after the broadcast sequence number.
