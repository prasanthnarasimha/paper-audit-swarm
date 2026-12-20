#!/usr/bin/env python3
"""Build a dependency graph, check acyclicity (Kahn DAG), and scan escape hatches.

Supports Lean 4 (`--mode lean4`) and generic Python/codebase trees (`--mode codebase`).
Outputs a JSON summary suitable for agents to query in < 0.1s.
"""

from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path
import re
import sys
from typing import Dict, List, Optional, Set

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


def scan_lean(repo: Path, entry: Optional[str]) -> Dict:
    files = sorted(repo.rglob("*.lean"))
    mod_map: Dict[str, Path] = {}
    for f in files:
        rel = f.relative_to(repo).with_suffix("")
        mod_map[".".join(rel.parts)] = f

    edges: Dict[str, List[str]] = {}
    indeg: Dict[str, int] = {m: 0 for m in mod_map}
    lines_map: Dict[str, int] = {}
    flags: Dict[str, Dict[str, int]] = {}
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

    return {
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


def scan_codebase(repo: Path, entry: Optional[str]) -> Dict:
    exts = {".py", ".js", ".ts", ".rs", ".go", ".jl", ".cpp", ".c"}
    files = sorted(f for f in repo.rglob("*") if f.is_file() and f.suffix in exts and ".git" not in f.parts)
    total_lines = 0
    flags: Dict[str, Dict[str, int]] = {}
    for f in files:
        text = f.read_text(encoding="utf-8", errors="ignore")
        total_lines += text.count("\n") + 1
        hit_counts = {}
        for name, pat in ESCAPE_PATTERNS["codebase"].items():
            cnt = len(pat.findall(text))
            if cnt:
                hit_counts[name] = cnt
        if hit_counts:
            flags[str(f.relative_to(repo))] = hit_counts
    return {
        "mode": "codebase",
        "repo": str(repo),
        "entry": entry,
        "total_files": len(files),
        "total_lines": total_lines,
        "escape_hatch_hits": flags,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build dependency graph & escape-hatch scan.")
    parser.add_argument("--repo", required=True, type=Path, help="Target repo or source root")
    parser.add_argument("--entry", default=None, help="Optional entry module name (for lean4 mode)")
    parser.add_argument("--mode", choices=["lean4", "codebase"], default="lean4")
    parser.add_argument("--out", default=Path("formal_graph.json"), type=Path, help="Output JSON file")
    args = parser.parse_args()

    if not args.repo.exists():
        print(f"Error: repo path not found: {args.repo}", file=sys.stderr)
        return 1

    data = scan_lean(args.repo, args.entry) if args.mode == "lean4" else scan_codebase(args.repo, args.entry)
    args.out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Wrote {args.out} ({data.get('total_modules', data.get('total_files'))} items, {data['total_lines']} lines).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
