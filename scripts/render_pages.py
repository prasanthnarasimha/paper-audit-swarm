#!/usr/bin/env python3
"""Render selected PDF pages to PNG via Ghostscript for visual equation verification.

Usage:
  python3 scripts/render_pages.py --pdf paper/parts/01_intro.pdf --pages 1-5,8 --dpi 150 --out scratch/pngs
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from typing import List


def parse_pages(spec: str) -> List[int]:
    pages: List[int] = []
    for part in spec.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            a_str, b_str = token.split("-", 1)
            a, b = int(a_str), int(b_str)
            if a > b or a < 1:
                raise ValueError(f"Invalid page range: {token}")
            pages.extend(range(a, b + 1))
        else:
            p = int(token)
            if p < 1:
                raise ValueError(f"Invalid page number: {token}")
            pages.append(p)
    return sorted(set(pages))


def main() -> int:
    parser = argparse.ArgumentParser(description="Render PDF pages to PNG images via Ghostscript.")
    parser.add_argument("--pdf", required=True, type=Path, help="Input PDF file")
    parser.add_argument("--pages", required=True, help="1-indexed pages/ranges, e.g. 1-4,7,10-12")
    parser.add_argument("--dpi", type=int, default=150, help="Resolution in DPI (use 300 for dense crops)")
    parser.add_argument("--out", default=Path("scratch/pngs"), type=Path, help="Output directory")
    parser.add_argument("--prefix", default="", help="Optional filename prefix")
    args = parser.parse_args()

    gs_bin = shutil.which("gs") or shutil.which("gswin64c") or shutil.which("gswin32c")
    if gs_bin is None:
        print("Error: Ghostscript (`gs`) is not installed.", file=sys.stderr)
        return 1
    if not args.pdf.is_file():
        print(f"Error: PDF not found: {args.pdf}", file=sys.stderr)
        return 1

    if args.dpi < 36:
        print(f"Error: --dpi must be >= 36 (got {args.dpi}).", file=sys.stderr)
        return 1

    page_list = parse_pages(args.pages)
    if not page_list:
        print("Error: --pages produced an empty page list.", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.prefix or args.pdf.stem

    for p in page_list:
        out_file = args.out / f"{stem}_p{p:04d}_{args.dpi}dpi.png"
        cmd = [
            gs_bin, "-sDEVICE=png16m", f"-r{args.dpi}",
            "-dNOPAUSE", "-dBATCH", "-dSAFER", "-q",
            f"-dFirstPage={p}", f"-dLastPage={p}",
            f"-sOutputFile={out_file}", str(args.pdf),
        ]
        subprocess.run(cmd, check=True)
        if not out_file.is_file() or out_file.stat().st_size == 0:
            raise RuntimeError(f"Ghostscript did not produce output for page {p}: {out_file} (out of range?)")
        print(out_file)

    print(f"Rendered {len(page_list)} page(s) at {args.dpi} DPI.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
