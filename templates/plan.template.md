[Home](index.md) · **Plan** · [P0](phase-00-primer.md) · [Final Audit](final-forensic-audit.md)

# Walkthrough & Audit Plan: *<PAPER_TITLE>*

**Source paper:** `<AUTHORS>`, *`<PAPER_TITLE>`* (`<TOTAL_PAGES>` pages, split into `<NUM_PARTS>` PDFs in `paper/parts/`).  
**Active configuration:** Preset `<PRESET>` · `include_philosophy: <true|false>` · `failure_analysis: true` · `formal_verification: <true|false>` (`<mode>`).  
**Target audience:** `<ASSUMED_BACKGROUND>` (zero unstated specialized prerequisites).

---

## 1. Status Tracker

| Phase | Title | Output File | Source File(s) | Unique pp. | Status | Companion Audits |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- |
| **0** | Primer & Foundations | [phase-00-primer.md](phase-00-primer.md) | `<parts>` | `<n>` | Planned | — |
| **1** | `<Phase 1 Title>` | `docs/phase-01-<slug>.md` | `<parts>` | `<n>` | Planned | Debate · Failure Analysis |
| **Post-N** | Final Forensic Audit | `docs/final-forensic-audit.md` | All Phases `0–N` | — | Planned | *(Optional Formal Verdict)* |
| **Total** | **`N+1` walkthrough phases** | — | **`<NUM_PARTS>` PDFs** | **`<TOTAL_PAGES>`** | | |

---

## 2. Source Inventory (`paper/parts/`)

| # | Filename | Section / Chapter Title | Start p. | Unique Span | Unique pp. | Shared Boundary Note | Phase |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| 1 | `01_intro.pdf` | Introduction | 1 | 1–12 | 12 | — | 0 |

---

## 3. Architecture & Dependency Flow

```mermaid
flowchart TD
    P0["Phase 0: Primer & Foundations"]
    P1["Phase 1: Core Reduction"]
    PN["Phase N: Main Conclusion"]
    FINAL["Post-N: Final Forensic Audit"]

    P0 --> P1
    P1 --> PN
    PN --> FINAL
```

---

## 4. Active Reviewer Panel & Locked Templates

- **Active reviewers:** List every active reviewer ID, category, and expertise from `config/evaluation.json` + `config/reviewers/<preset>.json`.
- **Canonical templates enforced (`templates/`):**
  - Debate (`docs/phase-XX-debate.md`): 5-section template (`## 1`–`## 5`) + optional Formal Verification Verdict Summary box.
  - Failure Analysis (`docs/phase-XX-failure-analysis.md`): 4-part template (`Part A`–`Part D`) + optional Part D Formal Verdict columns.
  - Formal Audit (`docs/formal-audit-phase-XX.md`, if enabled): 5-section template (`Executive Summary` + `Part I`–`Part IV`).
  - Obfuscation Audit (`docs/obfuscation-audit.md`, if `obfuscation_audit.enabled`): 6-section template (`## 1`–`## 6`) tracking `OBF-01..OBF-k` and the Rosetta Stone glossary.

---

## 5. Phased Walkthrough Specifications

### Phase 0 — Primer & Foundations
- **Output:** `docs/phase-00-primer.md`
- **Goal:** Establish all foundational definitions, notation, main claims, and dependency roadmap.
- **Approval gate:** Pause for user approval before Phase 1.

*(Repeat one block per Phase `1 … N`, recording exact source files, sub-chunking plan if >100 pp., prerequisites, and approval gates.)*

---

## 6. Next Action

Update this section after each completed phase so resuming after `/compact` is instant and unambiguous.
