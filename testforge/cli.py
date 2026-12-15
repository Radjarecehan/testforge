"""CLI: python3 -m testforge.cli --module path.py [--diff change.diff]

Without --diff, every function in the module is targeted. With --diff,
only functions touched by the diff are targeted.
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

from .diffparse import parse_diff
from .generator import generate
from .runner import BUG, ERROR, PASS, run_all

ICON = {PASS: "🟢", BUG: "🔴", ERROR: "⚠️"}


def forge(module_path: Path, diff_text: str | None = None) -> int:
    source = module_path.read_text()
    if diff_text:
        targets = [fn for _, fn in parse_diff(diff_text).changed_functions]
    else:
        targets = [
            n.name for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)
        ]
    if not targets:
        print("Tidak ada fungsi target.")
        return 2
    bugs = 0
    for fn in targets:
        candidates = generate(source, fn)
        print(f"\n== {module_path.name}::{fn} — {len(candidates)} kandidat ==")
        for r in run_all(module_path, candidates):
            print(f"{ICON[r.status]} [{r.status}] {r.candidate.name} "
                  f"({r.candidate.origin}) — {r.detail}")
            bugs += r.status == BUG
    print(f"\nRingkasan: {bugs} test menangkap bug sebelum merge.")
    return 1 if bugs else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="testforge")
    ap.add_argument("--module", required=True, help="path modul Python target")
    ap.add_argument("--diff", help="path file unified diff (opsional)")
    args = ap.parse_args(argv)
    diff_text = Path(args.diff).read_text() if args.diff else None
    return forge(Path(args.module), diff_text)


if __name__ == "__main__":
    sys.exit(main())
