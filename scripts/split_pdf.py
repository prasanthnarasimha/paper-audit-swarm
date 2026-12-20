#!/usr/bin/env python3
"""Split any PDF into chapters (via JSON spec), fixed-size chunks, or equal parts.

Uses `pypdf` / `PyPDF2` when installed and automatically falls back to
Ghostscript (`gs`), requiring zero external Python packages.

Example chapter JSON (`scratch/chapters.json`):
[
  {"filename": "01_introduction.pdf", "start": 1, "end": 12},
  {"filename": "02_background.pdf", "start": 13, "end": 48, "shared_end": null}
]
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Dict, List, Optional, Tuple


def load_pypdf():
    for name in ("pypdf", "PyPDF2"):
        try:
            return __import__(name)
        except ImportError:
            continue
    return None


def find_gs() -> Optional[str]:
    return shutil.which("gs") or shutil.which("gswin64c") or shutil.which("gswin32c")


def _ps_escape(path_str: str) -> str:
    """Escape a filesystem path for a PostScript string literal `(...)`."""
    return path_str.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def get_page_count(pdf_path: Path, pypdf_mod, gs_bin: Optional[str]) -> int:
    if pypdf_mod is not None:
        reader = pypdf_mod.PdfReader(str(pdf_path))
        return len(reader.pages)
    if gs_bin is not None:
        escaped = _ps_escape(pdf_path.as_posix())
        cmd = [
            gs_bin, "-q", "-dNODISPLAY", "-dNOSAFER", "-c",
            f"({escaped}) (r) file runpdfbegin pdfpagecount = quit",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        for line in res.stdout.strip().splitlines()[::-1]:
            if line.strip().isdigit():
                return int(line.strip())
    raw = pdf_path.read_bytes()
    matches = re.findall(rb"/Type\s*/Page\b(?!s)", raw)
    if matches:
        return len(matches)
    raise RuntimeError("Could not determine PDF page count (install pypdf or Ghostscript).")


def split_range_pypdf(reader, out_path: Path, start: int, end: int, pypdf_mod) -> None:
    writer = pypdf_mod.PdfWriter()
    for p in range(start - 1, end):
        writer.add_page(reader.pages[p])
    with out_path.open("wb") as fh:
        writer.write(fh)


def split_range_gs(pdf_path: Path, out_path: Path, start: int, end: int, gs_bin: str) -> None:
    cmd = [
        gs_bin, "-sDEVICE=pdfwrite", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-q",
        f"-dFirstPage={start}", f"-dLastPage={end}",
        f"-sOutputFile={out_path}", str(pdf_path),
    ]
    subprocess.run(cmd, check=True)


def build_jobs(
    mode: str, total_pages: int, chunk_size: int, parts: int, chapters_json: Optional[Path]
) -> List[Tuple[str, int, int]]:
    if mode == "chapters" or (mode == "auto" and chapters_json is not None):
        if chapters_json is None:
            raise ValueError("--chapters-json is required when --mode chapters")
        data: List[Dict] = json.loads(chapters_json.read_text(encoding="utf-8"))
        jobs = []
        for idx, item in enumerate(data, 1):
            fname = item.get("filename") or f"{idx:02d}_part.pdf"
            if Path(fname).name != fname or fname in {".", ".."}:
                raise ValueError(f"Unsafe filename in chapters JSON (must be a basename): {fname!r}")
            start = int(item["start"])
            end = int(item["end"])
            if start < 1 or end > total_pages or start > end:
                raise ValueError(f"Invalid range {start}-{end} for {fname} (total={total_pages})")
            jobs.append((fname, start, end))
        return jobs

    if mode == "parts":
        if parts < 1:
            raise ValueError("--parts must be >= 1")
        size = math.ceil(total_pages / parts)
        jobs = []
        for i in range(parts):
            start = i * size + 1
            if start > total_pages:
                break
            end = min((i + 1) * size, total_pages)
            jobs.append((f"{i + 1:02d}_pages_{start}-{end}.pdf", start, end))
        return jobs

    # Default / auto fallback: fixed-size chunks
    if chunk_size < 1:
        raise ValueError("--chunk-size must be >= 1")
    jobs = []
    idx = 1
    for start in range(1, total_pages + 1, chunk_size):
        end = min(start + chunk_size - 1, total_pages)
        jobs.append((f"{idx:02d}_pages_{start}-{end}.pdf", start, end))
        idx += 1
    return jobs


def main() -> int:
    parser = argparse.ArgumentParser(description="Split a PDF into chapters, chunks, or equal parts.")
    parser.add_argument("--input", required=True, type=Path, help="Path to source PDF")
    parser.add_argument("--output", default=Path("paper/parts"), type=Path, help="Output directory")
    parser.add_argument("--mode", choices=["auto", "chapters", "chunks", "parts"], default="auto")
    parser.add_argument("--chapters-json", type=Path, default=None, help="JSON list of {filename,start,end}")
    parser.add_argument("--chunk-size", type=int, default=50, help="Pages per chunk (chunks/auto mode)")
    parser.add_argument("--parts", type=int, default=4, help="Number of equal parts (parts mode)")
    parser.add_argument("--workers", type=int, default=4, help="Parallel worker threads for gs")
    parser.add_argument("--dry-run", action="store_true", help="Print split plan without writing PDFs")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: input PDF not found: {args.input}", file=sys.stderr)
        return 1

    pypdf_mod = load_pypdf()
    gs_bin = find_gs()
    if pypdf_mod is None and gs_bin is None:
        print("Error: install `pypdf` or Ghostscript (`gs`) to split PDFs.", file=sys.stderr)
        return 1

    total = get_page_count(args.input, pypdf_mod, gs_bin)
    jobs = build_jobs(args.mode, total, args.chunk_size, args.parts, args.chapters_json)
    print(f"Source: {args.input} ({total} pages) -> {len(jobs)} parts in {args.output}")
    for fname, start, end in jobs:
        print(f"  {fname}: pp. {start}-{end} ({end - start + 1} pp.)")

    if args.dry_run:
        return 0

    args.output.mkdir(parents=True, exist_ok=True)
    if pypdf_mod is not None:
        reader = pypdf_mod.PdfReader(str(args.input))
        for fname, start, end in jobs:
            split_range_pypdf(reader, args.output / fname, start, end, pypdf_mod)
    else:
        assert gs_bin is not None
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futs = [
                pool.submit(split_range_gs, args.input, args.output / fname, start, end, gs_bin)
                for fname, start, end in jobs
            ]
            for fut in as_completed(futs):
                fut.result()

    print(f"Done. Wrote {len(jobs)} PDFs (sum = {sum(e - s + 1 for _, s, e in jobs)} pages).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
