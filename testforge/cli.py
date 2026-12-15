"""CLI: python3 -m testforge.cli --module path.py [--diff change.diff]
       [--report report.html] [--write-tests test_forged.py] [--all]

Without --diff, every function in the module is targeted. With --diff,
only functions touched by the diff are targeted. Candidates are executed
in the sandbox, deduped and scored (scoring.py); by default only
meaningful tests are shown (--all shows everything, errors included).
Exit code 1 when a bug is caught, 0 when clean, 2 on usage errors.
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

from .diffparse import parse_diff
from .generator import generate
from .report import render_html, render_test_file
from .runner import BUG, ERROR, PASS, Result, run_all
from .scoring import DEFAULT_MIN_SCORE, ScoredResult, score_result, select

ICON = {PASS: "🟢", BUG: "🔴", ERROR: "⚠️"}


def forge_all(
    module_path: Path, diff_text: str | None = None
) -> tuple[list[Result], list[str]]:
    """Generate + execute candidates for every targeted function."""
    source = module_path.read_text()
    if diff_text:
        targets = [fn for _, fn in parse_diff(diff_text).changed_functions]
    else:
        targets = [
            n.name
            for n in ast.walk(ast.parse(source))
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
    # Preserve order, drop repeats (diff may name a function twice).
    targets = list(dict.fromkeys(targets))
    results: list[Result] = []
    for fn in targets:
        results.extend(run_all(module_path, generate(source, fn)))
    return results, targets


def forge(
    module_path: Path,
    diff_text: str | None = None,
    report_path: Path | None = None,
    tests_path: Path | None = None,
    min_score: int = DEFAULT_MIN_SCORE,
    show_all: bool = False,
) -> int:
    results, targets = forge_all(module_path, diff_text)
    if not targets:
        print("Tidak ada fungsi target.")
        return 2
    kept, stats = select(results, min_score=min_score)
    shown: list[ScoredResult] = (
        sorted(
            (score_result(r) for r in results),
            key=lambda s: (-s.score, s.result.candidate.name),
        )
        if show_all
        else kept
    )
    print(f"\n== {module_path.name} — fungsi target: {', '.join(targets)} ==")
    for s in shown:
        r = s.result
        print(
            f"{ICON[r.status]} [{r.status}] {r.candidate.name} "
            f"({r.candidate.origin}, skor {s.score}) — {r.detail}"
        )
    print(
        f"\n{stats['total']} kandidat dijalankan · "
        f"{stats['duplicates_removed']} duplikat dibuang · "
        f"{stats['errors_filtered']} error disaring · "
        f"{stats['kept']} test bermakna."
    )
    print(f"Ringkasan: {stats['bugs_caught']} test menangkap bug sebelum merge.")
    if report_path is not None:
        report_path.write_text(render_html(module_path.name, kept, stats, diff_text))
        print(f"Laporan HTML: {report_path}")
    if tests_path is not None:
        tests_path.write_text(render_test_file(module_path.name, kept))
        print(f"File test siap-commit: {tests_path}")
    return 1 if stats["bugs_caught"] else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="testforge")
    ap.add_argument("--module", required=True, help="path modul Python target")
    ap.add_argument("--diff", help="path file unified diff (opsional)")
    ap.add_argument("--report", help="tulis laporan HTML ke path ini")
    ap.add_argument("--write-tests", help="tulis file test siap-commit ke path ini")
    ap.add_argument(
        "--min-score",
        type=int,
        default=DEFAULT_MIN_SCORE,
        help=f"skor kebermaknaan minimum (default {DEFAULT_MIN_SCORE})",
    )
    ap.add_argument("--all", action="store_true", help="tampilkan semua kandidat")
    args = ap.parse_args(argv)
    diff_text = Path(args.diff).read_text() if args.diff else None
    return forge(
        Path(args.module),
        diff_text,
        report_path=Path(args.report) if args.report else None,
        tests_path=Path(args.write_tests) if args.write_tests else None,
        min_score=args.min_score,
        show_all=args.all,
    )


if __name__ == "__main__":
    sys.exit(main())
