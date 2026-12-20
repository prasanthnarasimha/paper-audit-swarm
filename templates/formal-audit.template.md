[Home](index.md) · [Plan](plan.md) · [Formal Graph](formal-graph.md) · **Formal P<XX>** · [Formal Verdict](formal-verdict.md) · [Final Audit](final-forensic-audit.md)

# Formal / Code Verification Audit — Phase `<XX>` (`F<XX>.1`–`F<XX>.k`)

> [!IMPORTANT]
> **Static-Scan vs. Live-Build Caveat.** Record exact repository path, pinned commit `HEAD`, toolchain/version, and explicitly state whether this audit is a **static source & dependency-graph scan** or backed by a **live build / test / kernel replay**. State exact allowed axioms / escape-hatch scan settings.

---

## Executive Summary

Summarize how the companion formalization or codebase maps onto Phase `<XX>`'s sections and risks.

### Verdict Distribution (`F<XX>.1`–`F<XX>.k` and Cumulative)

| Exact Resolution Verdict | Phase `<XX>` | Prior | **Cumulative** | Share |
| :--- | :---: | :---: | :---: | :---: |
| **`Solved by Formalization / Code`** | 0 | 0 | **0** | 0% |
| **`Reframed / Bypassed`** | 0 | 0 | **0** | 0% |
| **`Philosophical / Classical Only`** | 0 | 0 | **0** | 0% |
| **`Open — Axiomatized / Sorry'd / Stubbed`** | 0 | 0 | **0** | 0% |
| **`Formalization Gap / Genuine Mismatch`** | 0 | 0 | **0** | 0% |
| **Total** | **0** | **0** | **0** | **100%** |

---

## Part I — Architecture, Import & Trust-Base Scan

Exact module count, line count, directed import edges, cycle check (`is_dag`), escape-hatch grep results (distinguishing real code vs. docstrings), and external/companion imports.

---

## Part II — Detailed Answers to All Clash D Probes

### Probe 1 — `<Exact probe title from debate Clash D>`
### Probe 2 — `<Exact probe title>`
### Probe 3 — `<Exact probe title>`
### Probe 4 — `<Exact probe title>`

---

## Part III — Risk-by-Risk Verification Table

| Risk ID | Monograph Seam | Primary Source Location(s) | Exact Resolution Verdict | Verification Takeaway |
| :---: | :--- | :--- | :--- | :--- |
| **`F<XX>.1`** | `<seam>` | `<file:line>` | `<verdict>` | `<1-line verified finding>` |

---

## Part IV — Implications & Capstone Links

Document any **errata/corrections** to earlier audits, open caveats for the next phase, any new/updated `OBF-*` signals *(if `obfuscation_audit.enabled` — see [Obfuscation Audit](obfuscation-audit.md))*, and links to **[Formal Verdict](formal-verdict.md)** and **[Final Forensic Audit](final-forensic-audit.md)**.
