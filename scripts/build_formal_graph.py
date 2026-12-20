#!/usr/bin/env python3
"""Build a dependency graph, check acyclicity (Kahn DAG), and scan escape hatches.

Supports Lean 4 (`--mode lean4`) and generic Python/codebase trees (`--mode codebase`).
Outputs a JSON summary suitable for agents to query in < 0.1s.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import json
from pathlib import Path
import re
import sys
from typing import Dict, List, Optional, Set, Tuple

# Curated heuristic lexicon flagging potentially metaphorical / non-mathematical
# namespace segments for manual verification in Section 4 (Rosetta Stone).
# Hits are indicators only — NEVER automatic proof of obfuscation.
METAPHOR_LEXICON: Tuple[str, ...] = (
    "aero", "ballet", "barometer", "berth", "booth", "cabin", "carriage",
    "cash", "chime", "cipher", "coffer", "courier", "deck", "desk", "dice",
    "dock", "fees", "fiscal", "fridge", "jar", "ledger", "lobby", "mask",
    "pan", "puzzle", "reef", "rig", "route", "shadow", "silk", "spool",
    "spray", "stove", "toll", "torque", "turn", "vault",
)

OPAQUE_DECL_RE = re.compile(r"^\s*(?:private\s+|protected\s+)?opaque\s+([A-Za-z0-9_'.]+)", re.M)
NONCOMPUTABLE_RE = re.compile(r"\bnoncomputable\b")

ESCAPE_PATTERNS = {
    "lean4": {
        "sorry": re.compile(r"\bsorry\b"),
        "admit": re.compile(r"\badmit\b"),
        "custom_axiom": re.compile(r"^\s*axiom\s+\w+", re.M),
        "unsafe": re.compile(r"\bunsafe\b"),
        "implemented_by": re.compile(r"@\[implemented_by"),
        "extern": re.compile(r"@\[extern"),
        "native_decide": re.compile(r"\bnative_decide\b"),
    },
    "codebase": {
        "TODO": re.compile(r"\bTODO\b"),
        "FIXME": re.compile(r"\bFIXME\b"),
        "NotImplementedError": re.compile(r"\bNotImplementedError\b"),
        "pass_stub": re.compile(r"^\s*pass\s*$", re.M),
    },
}


def strip_lean_comments(src: str) -> str:
    src = re.sub(r"/-.*?-/", "", src, flags=re.S)
    return re.sub(r"--[^\n]*", "", src)


def _line_stats(values: List[int]) -> Dict[str, object]:
    if not values:
        return {"min": 0, "median": 0, "p95": 0, "max": 0, "tiny_modules_lt_30_lines": 0}
    s = sorted(values)
    n = len(s)
    mid = n // 2
    median = s[mid] if n % 2 == 1 else (s[mid - 1] + s[mid]) / 2
    p95_idx = min(n - 1, int(0.95 * (n - 1)))
    return {
        "min": s[0],
        "median": median,
        "p95": s[p95_idx],
        "max": s[-1],
        "tiny_modules_lt_30_lines": sum(1 for v in s if v < 30),
    }


def _metaphor_hits(names: List[str]) -> Dict[str, Dict[str, object]]:
    hits: Dict[str, List[str]] = {}
    for name in names:
        segs = {seg.lower() for seg in re.split(r"[./\\_-]+", name) if seg}
        for kw in METAPHOR_LEXICON:
            if kw in segs:
                hits.setdefault(kw, []).append(name)
    return {
        kw: {"count": len(mods), "sample_modules": mods[:10]}
        for kw, mods in sorted(hits.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    }


def _top_segments(names: List[str], limit: int = 25) -> List[Dict[str, object]]:
    counts: Counter[str] = Counter()
    for name in names:
        for seg in re.split(r"[./\\]+", name):
            if seg and seg not in {"OAI", "Mathlib", "Lean", "Std"}:
                counts[seg] += 1
    return [{"segment": seg, "count": cnt} for seg, cnt in counts.most_common(limit)]


def collect_obfuscation_signals(
    mode: str,
    names: List[str],
    lines_map: Dict[str, int],
    reachable: Optional[Set[str]] = None,
    opaque_with_body: int = 0,
    opaque_bodyless: int = 0,
    noncomputable_count: int = 0,
) -> Dict[str, object]:
    unreachable: List[str] = []
    if reachable is not None and reachable:
        unreachable = sorted(n for n in names if n not in reachable)
    signals: Dict[str, object] = {
        "heuristic_note": "Heuristic indicators only; verify every item against paper anchors and exact source lines.",
        "mode": mode,
        "granularity_line_stats": _line_stats(list(lines_map.values())),
        "top_segments": _top_segments(names),
        "metaphor_lexicon_hits": _metaphor_hits(names),
        "unreachable_module_count": len(unreachable) if reachable is not None else None,
        "unreachable_sample": unreachable[:50] if reachable is not None else [],
    }
    if mode == "lean4":
        signals["opaque_with_body"] = opaque_with_body
        signals["opaque_bodyless"] = opaque_bodyless
        signals["opaque_total"] = opaque_with_body + opaque_bodyless
        signals["noncomputable_occurrences"] = noncomputable_count
    return signals


def _count_lean_opaque(clean: str) -> Tuple[int, int]:
    """Heuristically split Lean `opaque` declarations into with-body (`:=`) vs bodyless."""
    with_body = 0
    bodyless = 0
    for m in OPAQUE_DECL_RE.finditer(clean):
        tail = clean[m.end():]
        # Inspect up to the next top-level blank line or declaration boundary
        snippet_end = len(tail)
        next_decl = re.search(r"\n\s*(?:theorem|lemma|def|abbrev|structure|class|inductive|opaque|axiom|section|namespace|end|#|\@\[)", tail)
        if next_decl:
            snippet_end = next_decl.start()
        snippet = tail[:snippet_end]
        if ":=" in snippet:
            with_body += 1
        else:
            bodyless += 1
    return with_body, bodyless


def scan_lean(repo: Path, entry: Optional[str], obfuscation_signals: bool = False) -> Dict:
    files = sorted(repo.rglob("*.lean"))
    mod_map: Dict[str, Path] = {}
    for f in files:
        rel = f.relative_to(repo).with_suffix("")
        mod_map[".".join(rel.parts)] = f

    edges: Dict[str, List[str]] = {}
    indeg: Dict[str, int] = {m: 0 for m in mod_map}
    lines_map: Dict[str, int] = {}
    flags: Dict[str, Dict[str, int]] = {}
    opaque_with_body = 0
    opaque_bodyless = 0
    noncomputable_count = 0
    import_re = re.compile(r"^\s*import\s+([A-Za-z0-9_.]+)", re.M)

    for mod, f in mod_map.items():
        text = f.read_text(encoding="utf-8", errors="ignore")
        clean = strip_lean_comments(text)
        lines_map[mod] = text.count("\n") + 1
        targets = sorted({t for t in import_re.findall(clean) if t in mod_map})
        edges[mod] = targets
        for t in targets:
            indeg[t] = indeg.get(t, 0) + 1
        hit_counts = {}
        for name, pat in ESCAPE_PATTERNS["lean4"].items():
            cnt = len(pat.findall(clean))
            if cnt:
                hit_counts[name] = cnt
        if hit_counts:
            flags[mod] = hit_counts
        if obfuscation_signals:
            wb, bl = _count_lean_opaque(clean)
            opaque_with_body += wb
            opaque_bodyless += bl
            noncomputable_count += len(NONCOMPUTABLE_RE.findall(clean))

    # Kahn topological sort for cycle detection
    q = deque([m for m, d in indeg.items() if d == 0])
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in edges.get(u, []):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    reachable: Set[str] = set()
    if entry and entry in mod_map:
        stack = [entry]
        while stack:
            u = stack.pop()
            if u in reachable:
                continue
            reachable.add(u)
            for v in edges.get(u, []):
                if v not in reachable:
                    stack.append(v)

    result: Dict[str, object] = {
        "mode": "lean4",
        "repo": str(repo),
        "entry": entry,
        "total_modules": len(mod_map),
        "reachable_modules": len(reachable) if reachable else len(mod_map),
        "total_lines": sum(lines_map.values()),
        "total_edges": sum(len(v) for v in edges.values()),
        "is_dag": visited == len(mod_map),
        "kahn_visited": visited,
        "escape_hatch_hits": flags,
        "edges": edges,
    }
    if obfuscation_signals:
        result["obfuscation_signals"] = collect_obfuscation_signals(
            mode="lean4",
            names=sorted(mod_map.keys()),
            lines_map=lines_map,
            reachable=reachable if (entry and entry in mod_map) else None,
            opaque_with_body=opaque_with_body,
            opaque_bodyless=opaque_bodyless,
            noncomputable_count=noncomputable_count,
        )
    return result


def scan_codebase(repo: Path, entry: Optional[str], obfuscation_signals: bool = False) -> Dict:
    exts = {".py", ".js", ".ts", ".rs", ".go", ".jl", ".cpp", ".c"}
    files = sorted(f for f in repo.rglob("*") if f.is_file() and f.suffix in exts and ".git" not in f.parts)
    total_lines = 0
    lines_map: Dict[str, int] = {}
    flags: Dict[str, Dict[str, int]] = {}
    rel_names: List[str] = []
    for f in files:
        rel = str(f.relative_to(repo))
        rel_names.append(rel)
        text = f.read_text(encoding="utf-8", errors="ignore")
        line_cnt = text.count("\n") + 1
        lines_map[rel] = line_cnt
        total_lines += line_cnt
        hit_counts = {}
        for name, pat in ESCAPE_PATTERNS["codebase"].items():
            cnt = len(pat.findall(text))
            if cnt:
                hit_counts[name] = cnt
        if hit_counts:
            flags[rel] = hit_counts
    result: Dict[str, object] = {
        "mode": "codebase",
        "repo": str(repo),
        "entry": entry,
        "total_files": len(files),
        "total_lines": total_lines,
        "escape_hatch_hits": flags,
    }
    if obfuscation_signals:
        result["obfuscation_signals"] = collect_obfuscation_signals(
            mode="codebase",
            names=rel_names,
            lines_map=lines_map,
            reachable=None,
        )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Build dependency graph & escape-hatch scan.")
    parser.add_argument("--repo", required=True, type=Path, help="Target repo or source root")
    parser.add_argument("--entry", default=None, help="Optional entry module name (for lean4 mode)")
    parser.add_argument("--mode", choices=["lean4", "codebase"], default="lean4")
    parser.add_argument(
        "--obfuscation-signals",
        action="store_true",
        help="Include heuristic obfuscation telemetry (opaque defs, noncomputable count, unreachable modules, granularity stats, metaphor lexicon hits).",
    )
    parser.add_argument("--out", default=Path("formal_graph.json"), type=Path, help="Output JSON file")
    args = parser.parse_args()

    if not args.repo.exists():
        print(f"Error: repo path not found: {args.repo}", file=sys.stderr)
        return 1

    data = (
        scan_lean(args.repo, args.entry, obfuscation_signals=args.obfuscation_signals)
        if args.mode == "lean4"
        else scan_codebase(args.repo, args.entry, obfuscation_signals=args.obfuscation_signals)
    )
    args.out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    extra = " (+ obfuscation_signals)" if args.obfuscation_signals else ""
    print(f"Wrote {args.out} ({data.get('total_modules', data.get('total_files'))} items, {data['total_lines']} lines){extra}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
