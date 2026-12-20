[Home](index.md) · [Plan](plan.md) · [P<XX>](phase-<XX>-<slug>.md) · **P<XX> Debate** · [P<XX> Audit](phase-<XX>-failure-analysis.md) · [Final Audit](final-forensic-audit.md)

# Phase <XX> Review Debate — <PHASE_TITLE>

> **Active Panel:** `<PRESET>` (`<N>` reviewers · `include_philosophy: <true|false>` · `<R>` rounds).  
> **Scope:** [Phase <XX>](phase-<XX>-<slug>.md) (`pp. <range>`). Cumulative memory loaded from all prior debates and failure analyses.

---

## 1. Executive Summary & Verdict Trajectory

Concise 3–5 sentence summary of what passed, what remains contested, and any upgrades/downgrades.

### Verdict Distribution

| Verdict | `P1` | … | `P<XX>-R1` | **`P<XX>-R2` Final** |
| :--- | :---: | :---: | :---: | :---: |
| **`Accept`** | 0 | … | 0 | **0** |
| **`Conditional Accept`** | 0 | … | 0 | **0** |
| **`Suspend Judgment`** | 0 | … | 0 | **0** |
| **`Reject — Methodological / Scope Gap`** | 0 | … | 0 | **0** |
| **`Reject — Potential Flaw`** | 0 | … | 0 | **0** |

### Reviewer Trajectory Table

| Reviewer | `P1` | … | `P<XX>-R1` | **`P<XX>-R2` Final** | Core Rationale |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`<reviewer-id>`** | — | … | — | — | `<one-line rationale>` |

> [!IMPORTANT]
> **Companion Formal Verification Verdict Summary *(Include ONLY when `formal_verification.enabled: true`)*:**
> - **Phase `<XX>`:** `Solved: X / Reframed: Y / Phil.: Z / Open: 0 / Mismatch: 0` (Cumulative: `…`).
> - **Key Finding:** `<1-line summary>`.
> - **Caveat:** Static source scan at `<HEAD>` vs. live build/replay.
> - **Links:** [Formal Audit (Phase <XX>)](formal-audit-phase-<XX>.md) · [Formal Verdict](formal-verdict.md) · [Final Audit](final-forensic-audit.md).

---

## 2. Core Architecture & Fault-Line Map

```mermaid
flowchart TD
    CORE["Phase Core Result"]
    RISK["Key Open Risk(s)"]
    VER["Panel Verdict"]
    CORE --> RISK --> VER
```

---

## 3. The Four Clashes

### Clash A — `<Primary Evidence / Independence / Two-Proof Split>`
### Clash B — `<Key Technical Seams & Quantitative Bounds>`
### Clash C — `<Methodology / Constructivity / Scope>`
### Clash D — Consolidated Probes *(1-to-1 with Failure Analysis & Optional Formal Audit)*
1. **Probe 1:** `<exact target>`
2. **Probe 2:** `<exact target>`
3. **Probe 3:** `<exact target>`
4. **Probe 4:** `<exact target>`

---

## 4. Concise Digest of All Reviewers' Round 1 & Round 2 Arguments

Group each active reviewer's opening position, peer engagement, concessions, and final rationale (preserving board/transcript message IDs if applicable).

---

## 5. Concrete Verification & Falsification Checklist

- [ ] `<Actionable falsifiable test 1>`
- [ ] `<Actionable falsifiable test 2>`
