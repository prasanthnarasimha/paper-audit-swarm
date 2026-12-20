[Home](index.md) · [Plan](plan.md) · [Formal Graph](formal-graph.md) · [Formal Verdict](formal-verdict.md) · **Obfuscation Audit** · [Final Audit](final-forensic-audit.md)

# Paper-vs-Formal Obfuscation Audit — *<PAPER_TITLE>*

> [!IMPORTANT]
> **Methodology & Evidence Standard.** This report audits **obvious** and **non-obvious** divergences between *<PAPER_TITLE>* and `<repo_path>` (commit `<HEAD>`, toolchain `<version>`, scope: `<static scan | live build>`). Verifiable structural observations are strictly separated from intent: any deliberateness rating (`High` / `Medium` / `Low`) is an evidence-based signal, not a mind-reading claim. **Soundness Impact** is strictly decoupled from **Auditability Impact**.

---

## 1. Executive Obfuscation Dashboard

- **Headline Verdict (`rev-obfuscation-forensics`):** `<Clean Alignment | Incidental Ergonomic Drift | Moderate Structural Obfuscation | Pervasive Lexical & Architectural Obfuscation | Semantic Mismatch — Audit Blocker>`
- **Total Tracked Findings:** `<K>` (`<n_obv>` Obvious · `<n_non>` Non-Obvious)
- **Soundness vs. Auditability Split:** `<n_sound>` findings affecting soundness/statement fidelity · `<n_audit>` affecting human auditability only.

### Counts by Category (7-Category Taxonomy)

| Category | Obvious | Non-Obvious | Total | Max Soundness Impact | Max Auditability Impact |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`paper_decoy_detours`** | 0 | 0 | **0** | `None` | `—` |
| **`lexical_metaphor_renaming`** | 0 | 0 | **0** | `None` | `—` |
| **`structural_wrapper_camouflage`** | 0 | 0 | **0** | `None` | `—` |
| **`two_proof_architecture_drift`** | 0 | 0 | **0** | `None` | `—` |
| **`silent_strength_or_effectivity_swaps`** | 0 | 0 | **0** | `None` | `—` |
| **`dead_or_unreachable_scaffolding`** | 0 | 0 | **0** | `None` | `—` |
| **`granularity_asymmetry`** | 0 | 0 | **0** | `None` | `—` |
| **Total** | **0** | **0** | **0** | — | — |

---

## 2. Obvious Obfuscations Ledger (Paper Decoys & Surface Camouflage)

| ID | Category | Direction | Paper Anchor | Formal Location / Proof | Deliberateness Signal | Soundness Impact | Auditability Impact |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`OBF-01`** | `paper_decoy_detours` | `Paper → Formal` | `<ch/lem/page>` | `<file:line or 0-hit grep>` | `<High/Medium/Low>` | `<None/Drift/Flaw>` | `<Low/Medium/High/Severe>` |

### Detailed Finding Notes
- **`OBF-01` — `<Short title>`:** Contrast what the paper presents verbatim with what actually appears in the formal artifact, citing exact line numbers and grep output.

---

## 3. Non-Obvious & Structural Obfuscations Ledger

| ID | Category | Direction | Paper Claim / Anchor | Formal Reality / Line(s) | Deliberateness Signal | Soundness Impact | Auditability Impact |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`OBF-02`** | `structural_wrapper_camouflage` | `Formal → Paper` | `<section/claim>` | `<file:line>` | `<High/Medium/Low>` | `<None/Drift/Flaw>` | `<Low/Medium/High/Severe>` |

### Detailed Structural Findings
Document opaque anti-unfolding barriers, abstract interface wrappers, cross-part import DAG leaks contradicting claimed independence, silent constructive→classical swaps, omitted/stubbed applications, unreachable scaffolding, and granularity asymmetry.

---

## 4. Paper-to-Formal Rosetta Stone (Deobfuscation Glossary)

| Formal Namespace / Identifier | Apparent Metaphor | Real Mathematical / Technical Concept | Paper Anchor | Exact Source Line(s) |
| :--- | :--- | :--- | :--- | :--- |
| `<Namespace.Module.def>` | `<surface label>` | `<real meaning>` | `<ch/sec/def>` | `<file:line>` |

---

## 5. Quantitative Obfuscation Telemetry & Architecture Comparison

```mermaid
flowchart LR
    subgraph PAPER["Claimed Paper Architecture"]
        PA["Part I (Claimed Independent)"] --> PM["Main Theorem"]
        PB["Part II (Claimed Independent)"] --> PM
    end
    subgraph FORMAL["Actual Formal Import DAG"]
        FA["Formal Part I"] --> FM["Entrypoint"]
        FB["Formal Part II"] --> FM
        FA -. "Actual cross-import?" .-> FB
    end
```

### Automated Telemetry (`scripts/build_formal_graph.py --obfuscation-signals`)

| Metric | Value | Notes |
| :--- | :---: | :--- |
| Total scanned modules / files | `0` | — |
| Reachable from `target_entry` | `0` | — |
| Unreachable modules / files | `0` | Candidate dead/decoy scaffolding |
| `opaque` defs (`with body` / `bodyless`) | `0 / 0` | Anti-unfolding barriers vs. real postulates |
| `noncomputable` occurrences | `0` | Classical / non-constructive footprint |
| Module line-count (`min` / `median` / `p95` / `max`) | `—` | Micro-sharding vs. monolith check |
| Tiny modules (`< 30` lines) | `0` | Granularity asymmetry indicator |
| Heuristic metaphor-lexicon hits | `0` | Manually verified in Section 4 above |

---

## 6. Reviewer Verdict & Reproducible Forensic Queries

- **Reviewer:** `rev-obfuscation-forensics` *(Cross-Artifact Forensics & Anti-Obfuscation Auditor)*
- **Final Rating:** `<Verdict from config/reviewers/obfuscation-forensics.json>`
- **Summary Ruling:** `<1–2 concise sentences separating soundness from auditability>`

### Reproducible Verification Commands
```bash
# Replace placeholders with the repo path, entry module, and keyword probes
python3 scripts/build_formal_graph.py --repo <repo_path> --entry <target_entry> --mode <mode> --obfuscation-signals --out formal_graph.json
git -C <repo_path> grep -n -i "<paper_keyword>" HEAD -- <target_subtree>
```
