[Home](index.md) · [Plan](plan.md) · [P<XX>](phase-<XX>-<slug>.md) · [P<XX> Debate](phase-<XX>-debate.md) · **P<XX> Audit** · [Final Audit](final-forensic-audit.md)

# Phase <XX> Technical Failure-Mode Analysis *(<SECTION_RANGE>)*

> **Purpose & Scope:** Self-contained forensic ledger updating all prior risks (`F1.*`–`F<XX-1>.*`) and cataloging new technical fault lines (`F<XX>.1`–`F<XX>.k`) discovered in [Phase <XX>](phase-<XX>-<slug>.md) and [Phase <XX> Review Debate](phase-<XX>-debate.md). Always enabled regardless of whether philosophical reviewers are active.

---

## Part A — Cross-Phase Seam Continuity Tracker

| Risk ID | Prior Status | Status After Phase `<XX>` | Key Evidence (`pp. <range>`) |
| :--- | :--- | :--- | :--- |
| **`F1.1`** | `<prior>` | `<updated>` | `<evidence>` |

---

## Part B — Blast-Radius Map

```mermaid
flowchart TD
    F1["F<XX>.1: Primary Risk"] --> T1["Phase <XX> Main Result"]
    T1 --> NEXT["Downstream Theorem / Phase"]
```

---

## Part C — Canonical Phase `<XX>` Failure-Risk Ledger (`F<XX>.1`–`F<XX>.k`)

### `F<XX>.1` — `<Short Descriptive Title>` *(<Severity Class>)*
- **Plain-English Concept & Toy Example:** `<Explain from scratch with a tiny concrete example.>`
- **Exact Source Anchors:** `<Section, theorem/lemma/eq, exact printed page(s).>`
- **Failure Mechanism & Blast Radius:** `<How this fails if wrong, and which downstream claims break.>`
- **Severity & Independence Impact:** `<Critical / High / Medium / Low / Downstream Only.>`
- **Verification Gate:** `<Exact test, bound check, or Clash D probe required to close it.>`

---

## Part D — Summary Table & Optional Formal Verdict

| ID | Short Title | Key Printed Pages | Severity / Status | Formal Resolution Verdict *(if enabled)* | Primary Module(s) & Line(s) *(if enabled)* |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`F<XX>.1`** | `<title>` | `pp. X–Y` | `<severity>` | `—` | `—` |

> [!IMPORTANT]
> **Formal Verification Verdict Summary *(Include ONLY when `formal_verification.enabled: true`)*:**
> - **Phase `<XX>`:** `Solved: X / Reframed: Y / Phil.: Z / Open: 0 / Mismatch: 0` (Cumulative: `…`).
> - **Caveat:** Static source scan at `<HEAD>` vs. live build/replay.
> - **Links:** [Formal Audit (Phase <XX>)](formal-audit-phase-<XX>.md) · [Formal Verdict](formal-verdict.md) · [Final Audit](final-forensic-audit.md).
