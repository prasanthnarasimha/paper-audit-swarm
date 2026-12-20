#!/usr/bin/env python3
"""Build a dependency graph, check acyclicity (Kahn DAG), and scan escape hatches.

Supports Lean 4.x / 4.34+ (`--mode lean4`, including `module`, `public/private/meta import`,
`import all`, nested block comments, string literals, and modified `axiom`/`opaque` decls)
and generic Python/codebase trees (`--mode codebase`).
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

EXCLUDED_DIRS = {".git", ".lake", "build", "node_modules", "__pycache__"}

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

# Lean declaration modifiers (including attributes and Lean 4.34 visibility modifiers).
DECL_MODS = (
    r"(?:@\[[^\]]*\]\s*)*"
    r"(?:(?:public|private|protected|noncomputable|partial|unsafe|meta|scoped|local)\s+)*"
)

IMPORT_RE = re.compile(
    r"^\s*(?:(?:public|private|meta)\s+)*import\s+(?:all\s+)?([A-Za-z0-9_.']+)",
    re.M,
)
NAMESPACE_RE = re.compile(r"^\s*namespace\s+([A-Za-z0-9_.']+)", re.M)
OPAQUE_DECL_RE = re.compile(rf"^\s*{DECL_MODS}opaque\s+([A-Za-z0-9_.']+)", re.M)
NEXT_DECL_RE = re.compile(
    r"\n[ \t]*(?:@\[|"
    r"(?:(?:public|private|protected|noncomputable|partial|unsafe|meta|scoped|local)\s+)*"
    r"(?:theorem|lemma|def|abbrev|structure|class|inductive|opaque|axiom|instance|example|"
    r"section|namespace|end|variable|open|set_option)\b|#)"
)
NONCOMPUTABLE_RE = re.compile(r"\bnoncomputable\b")

ELABORATOR_OVERRIDE_PATTERNS = {
    "allowUnsafeReducibility": re.compile(r"\bset_option\s+allowUnsafeReducibility\s+true\b"),
    "respectTransparency_false": re.compile(
        r"\bset_option\s+backward\.isDefEq\.respectTransparency\s+false\b"
    ),
}

ESCAPE_PATTERNS = {
    "lean4": {
        "sorry": re.compile(r"\bsorry\b"),
        "sorryAx": re.compile(r"\bsorryAx\b"),
        "admit": re.compile(r"\badmit\b"),
        "custom_axiom": re.compile(rf"^\s*{DECL_MODS}axiom\s+[A-Za-z0-9_.']+", re.M),
        "unsafe": re.compile(r"\bunsafe\b"),
        "implemented_by": re.compile(r"@\[[^\]]*\bimplemented_by\b"),
        "extern": re.compile(r"@\[[^\]]*\bextern\b"),
        "native_decide": re.compile(r"\bnative_decide\b"),
    },
    "codebase": {
        "TODO": re.compile(r"\bTODO\b"),
        "FIXME": re.compile(r"\bFIXME\b"),
        "NotImplementedError": re.compile(r"\bNotImplementedError\b"),
        "pass_stub": re.compile(r"^\s*pass\s*$", re.M),
    },
}


def strip_lean_comments_and_strings(src: str) -> str:
    """Single-pass Lean lexer stripping nested `/- ... -/`, `-- ...`, and string contents.

    Preserves newline characters so line structure stays exact for line-anchored regexes.
    """
    out: List[str] = []
    n = len(src)
    i = 0
    block_depth = 0
    in_line_comment = False
    in_string = False

    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append("\n")
            else:
                out.append(" ")
            i += 1
            continue

        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                out.append("  ")
                i += 2
            elif ch == "\n":
                out.append("\n")
                i += 1
            else:
                out.append(" ")
                i += 1
            continue

        if in_string:
            if ch == "\\" and i + 1 < n:
                if nxt == "\n":
                    out.append(" \n")
                else:
                    out.append("  ")
                i += 2
            elif ch == '"':
                in_string = False
                out.append('"')
                i += 1
            elif ch == "\n":
                out.append("\n")
                i += 1
            else:
                out.append(" ")
                i += 1
            continue

        # Normal code state
        if ch == "-" and nxt == "-":
            in_line_comment = True
            out.append("  ")
            i += 2
        elif ch == "/" and nxt == "-":
            block_depth = 1
            out.append("  ")
            i += 2
        elif ch == '"':
            in_string = True
            out.append('"')
            i += 1
        else:
            out.append(ch)
            i += 1

    return "".join(out)


def strip_lean_comments(src: str) -> str:
    """Backward-compatible wrapper around `strip_lean_comments_and_strings`."""
    return strip_lean_comments_and_strings(src)


def _is_excluded(path: Path) -> bool:
    return any(part in EXCLUDED_DIRS for part in path.parts)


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


def _count_lean_opaque(clean: str) -> Tuple[int, int]:
    """Heuristically split Lean `opaque` declarations into with-body (`:=`/`where`) vs bodyless."""
    with_body = 0
    bodyless = 0
    for m in OPAQUE_DECL_RE.finditer(clean):
        tail = clean[m.end():]
        next_decl = NEXT_DECL_RE.search(tail)
        snippet = tail[:next_decl.start()] if next_decl else tail
        if ":=" in snippet or re.search(r"\bwhere\b", snippet):
            with_body += 1
        else:
            bodyless += 1
    return with_body, bodyless


def _check_namespace_mismatch(mod: str, clean: str) -> Optional[str]:
    """Return the first declared top-level namespace if it diverges from the module prefix."""
    m = NAMESPACE_RE.search(clean)
    if not m:
        return None
    ns = m.group(1)
    mod_dir = mod.rsplit(".", 1)[0] if "." in mod else mod
    # Relative sub-namespace (e.g., `namespace Foo` inside `A.B.Bar`) is normal.
    if "." not in ns:
        return None
    # Treat mismatch as a full dotted namespace that neither matches nor prefixes/extends the module path.
    if mod == ns or mod_dir == ns or mod_dir.startswith(ns + ".") or ns.startswith(mod_dir + ".") or ns.startswith(mod + "."):
        return None
    return ns


def collect_obfuscation_signals(
    mode: str,
    names: List[str],
    lines_map: Dict[str, int],
    reachable: Optional[Set[str]] = None,
    opaque_with_body: int = 0,
    opaque_bodyless: int = 0,
    noncomputable_count: int = 0,
    elaborator_override_hits: Optional[Dict[str, Dict[str, int]]] = None,
    namespace_mismatches: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, object]:
    unreachable: List[str] = []
    has_reach = reachable is not None
    if has_reach:
        unreachable = sorted(n for n in names if n not in reachable)

    metaphor_all = _metaphor_hits(names)
    signals: Dict[str, object] = {
        "heuristic_note": "Heuristic indicators only; verify every item against paper anchors and exact source lines.",
        "mode": mode,
        "granularity_line_stats": _line_stats(list(lines_map.values())),
        "top_segments": _top_segments(names),
        "metaphor_lexicon_hits": {
            "all": metaphor_all,
            "reachable": _metaphor_hits(sorted(reachable)) if has_reach else None,
        },
        "unreachable_module_count": len(unreachable) if has_reach else None,
        "unreachable_sample": unreachable[:50] if has_reach else [],
    }
    if has_reach:
        live_lines = [lines_map[n] for n in reachable if n in lines_map]
        signals["live_granularity_line_stats"] = _line_stats(live_lines)
    if mode == "lean4":
        signals["opaque_with_body"] = opaque_with_body
        signals["opaque_bodyless"] = opaque_bodyless
        signals["opaque_total"] = opaque_with_body + opaque_bodyless
        signals["noncomputable_occurrences"] = noncomputable_count
        signals["elaborator_override_hits"] = elaborator_override_hits or {}
        signals["namespace_path_mismatch_count"] = len(namespace_mismatches or [])
        signals["namespace_path_mismatch_sample"] = (namespace_mismatches or [])[:25]
    return signals


def scan_lean(
    repo: Path,
    entry: Optional[str],
    obfuscation_signals: bool = False,
    subdirs: Optional[List[str]] = None,
    module_prefix: str = "",
) -> Dict[str, object]:
    search_roots = [repo / s for s in subdirs] if subdirs else [repo]
    files_set: Set[Path] = set()
    for root in search_roots:
        if not root.exists():
            print(f"Warning: --subdir path does not exist: {root}", file=sys.stderr)
            continue
        for f in root.rglob("*.lean"):
            rel = f.relative_to(repo)
            if not _is_excluded(rel):
                files_set.add(f)
    files = sorted(files_set)

    prefix_norm = module_prefix.strip(".")
    mod_map: Dict[str, Path] = {}
    for f in files:
        rel = f.relative_to(repo).with_suffix("")
        mod_name = ".".join(rel.parts)
        if prefix_norm:
            mod_name = f"{prefix_norm}.{mod_name}"
        mod_map[mod_name] = f

    edges: Dict[str, List[str]] = {}
    indeg: Dict[str, int] = {m: 0 for m in mod_map}
    lines_map: Dict[str, int] = {}
    flags: Dict[str, Dict[str, int]] = {}
    opaque_with_body = 0
    opaque_bodyless = 0
    noncomputable_count = 0
    elaborator_hits: Dict[str, Dict[str, int]] = {}
    ns_mismatches: List[Dict[str, str]] = []

    for mod, f in mod_map.items():
        text = f.read_text(encoding="utf-8", errors="ignore")
        clean = strip_lean_comments_and_strings(text)
        lines_map[mod] = len(text.splitlines())
        targets = sorted({t for t in IMPORT_RE.findall(clean) if t in mod_map})
        edges[mod] = targets
        for t in targets:
            indeg[t] = indeg.get(t, 0) + 1
        hit_counts: Dict[str, int] = {}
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
            el_counts: Dict[str, int] = {}
            for name, pat in ELABORATOR_OVERRIDE_PATTERNS.items():
                cnt = len(pat.findall(clean))
                if cnt:
                    el_counts[name] = cnt
            if el_counts:
                elaborator_hits[mod] = el_counts
            mismatch = _check_namespace_mismatch(mod, clean)
            if mismatch:
                ns_mismatches.append({"module": mod, "namespace": mismatch})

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

    is_dag = visited == len(mod_map)
    cycle_nodes = sorted(m for m, d in indeg.items() if d > 0)[:50] if not is_dag else []

    entry_found: Optional[bool] = None
    reachable: Optional[Set[str]] = None
    if entry:
        if entry in mod_map:
            entry_found = True
            reachable = set()
            stack = [entry]
            while stack:
                u = stack.pop()
                if u in reachable:
                    continue
                reachable.add(u)
                for v in edges.get(u, []):
                    if v not in reachable:
                        stack.append(v)
        else:
            entry_found = False
            reachable = set()
            print(
                f"Warning: --entry '{entry}' was not found among {len(mod_map)} scanned modules "
                "(check --repo, --subdir, or --module-prefix).",
                file=sys.stderr,
            )

    result: Dict[str, object] = {
        "mode": "lean4",
        "repo": str(repo),
        "entry": entry,
        "entry_found": entry_found,
        "total_modules": len(mod_map),
        "reachable_modules": len(reachable) if reachable is not None else len(mod_map),
        "total_lines": sum(lines_map.values()),
        "total_edges": sum(len(v) for v in edges.values()),
        "is_dag": is_dag,
        "kahn_visited": visited,
        "cycle_nodes": cycle_nodes,
        "escape_hatch_hits": flags,
        "edges": edges,
    }
    if obfuscation_signals:
        result["obfuscation_signals"] = collect_obfuscation_signals(
            mode="lean4",
            names=sorted(mod_map.keys()),
            lines_map=lines_map,
            reachable=reachable,
            opaque_with_body=opaque_with_body,
            opaque_bodyless=opaque_bodyless,
            noncomputable_count=noncomputable_count,
            elaborator_override_hits=elaborator_hits,
            namespace_mismatches=ns_mismatches,
        )
    return result


def scan_codebase(
    repo: Path,
    entry: Optional[str],
    obfuscation_signals: bool = False,
    subdirs: Optional[List[str]] = None,
) -> Dict[str, object]:
    exts = {".py", ".js", ".ts", ".rs", ".go", ".jl", ".cpp", ".c"}
    search_roots = [repo / s for s in subdirs] if subdirs else [repo]
    files_set: Set[Path] = set()
    for root in search_roots:
        if not root.exists():
            print(f"Warning: --subdir path does not exist: {root}", file=sys.stderr)
            continue
        for f in root.rglob("*"):
            if f.is_file() and f.suffix in exts:
                rel = f.relative_to(repo)
                if not _is_excluded(rel):
                    files_set.add(f)
    files = sorted(files_set)

    total_lines = 0
    lines_map: Dict[str, int] = {}
    flags: Dict[str, Dict[str, int]] = {}
    rel_names: List[str] = []
    for f in files:
        rel = str(f.relative_to(repo))
        rel_names.append(rel)
        text = f.read_text(encoding="utf-8", errors="ignore")
        line_cnt = len(text.splitlines())
        lines_map[rel] = line_cnt
        total_lines += line_cnt
        hit_counts: Dict[str, int] = {}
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
    parser.add_argument("--repo", required=True, type=Path, help="Lean source root (e.g. math/lean) or repo root")
    parser.add_argument(
        "--subdir",
        action="append",
        default=None,
        help="Optional relative subdirectory under --repo to scan while preserving full module names (repeatable).",
    )
    parser.add_argument(
        "--module-prefix",
        default="",
        help="Optional dotted prefix prepended to derived Lean module names when --repo is already a subtree.",
    )
    parser.add_argument("--entry", default=None, help="Optional entry module name (for lean4 mode)")
    parser.add_argument("--mode", choices=["lean4", "codebase"], default="lean4")
    parser.add_argument(
        "--obfuscation-signals",
        action="store_true",
        help="Include heuristic obfuscation telemetry (opaque defs, noncomputable count, unreachable modules, granularity stats, metaphor lexicon hits, elaborator overrides, namespace mismatches).",
    )
    parser.add_argument("--out", default=Path("formal_graph.json"), type=Path, help="Output JSON file")
    args = parser.parse_args()

    if not args.repo.exists():
        print(f"Error: repo path not found: {args.repo}", file=sys.stderr)
        return 1

    data = (
        scan_lean(
            args.repo,
            args.entry,
            obfuscation_signals=args.obfuscation_signals,
            subdirs=args.subdir,
            module_prefix=args.module_prefix,
        )
        if args.mode == "lean4"
        else scan_codebase(
            args.repo,
            args.entry,
            obfuscation_signals=args.obfuscation_signals,
            subdirs=args.subdir,
        )
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    extra = " (+ obfuscation_signals)" if args.obfuscation_signals else ""
    print(f"Wrote {args.out} ({data.get('total_modules', data.get('total_files'))} items, {data['total_lines']} lines){extra}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
