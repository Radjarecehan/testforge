"""HTML report + commit-ready test file export.

The report is a single self-contained HTML file (inline CSS, no
external assets) a reviewer can open from a PR comment or CI artifact:
diff context -> candidates -> execution verdicts -> bugs caught.

The exported test file is plain unittest, ready to commit: passing
tests pin behaviour, bug-catching tests are included too (they fail
until the bug is fixed — that is the point) and clearly marked.
Error candidates never reach the file.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

from .runner import BUG, PASS
from .scoring import ScoredResult

_ICON = {PASS: "🟢", BUG: "🔴"}
_LABEL = {PASS: "lulus", BUG: "menangkap bug"}


def render_html(
    module_name: str,
    scored: list[ScoredResult],
    stats: dict,
    diff_text: str | None = None,
) -> str:
    rows = []
    for s in scored:
        r = s.result
        rows.append(
            "<tr>"
            f"<td>{_ICON.get(r.status, '⚠️')} {_LABEL.get(r.status, r.status)}</td>"
            f"<td><code>{html.escape(r.candidate.name)}</code></td>"
            f"<td>{html.escape(r.candidate.origin)}</td>"
            f"<td class='score'>{s.score}</td>"
            f"<td>{html.escape(s.reason)}</td>"
            f"<td><pre>{html.escape(r.candidate.code)}</pre>"
            f"<div class='detail'>{html.escape(r.detail)}</div></td>"
            "</tr>"
        )
    diff_block = ""
    if diff_text:
        diff_block = (
            "<h2>Diff yang ditargetkan</h2>"
            f"<pre class='diff'>{html.escape(diff_text)}</pre>"
        )
    bugs = stats.get("bugs_caught", 0)
    verdict = (
        f"🔴 {bugs} bug tertangkap sebelum merge."
        if bugs
        else "🟢 Tidak ada bug tertangkap; test lulus mengunci perilaku."
    )
    return f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<title>TestForge report — {html.escape(module_name)}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:980px;margin:2rem auto;padding:0 1rem;color:#1a1a1a}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ddd;padding:.5rem;text-align:left;vertical-align:top}}
th{{background:#f5f5f5}} pre{{margin:0;white-space:pre-wrap;font-size:.85em}}
.diff{{background:#f8f8f8;padding:1rem;overflow-x:auto}}
.score{{font-weight:700;text-align:center}} .detail{{color:#555;font-size:.85em;margin-top:.3rem}}
.verdict{{font-size:1.15rem;font-weight:700}} .stats{{color:#444}}
</style></head><body>
<h1>🔨 TestForge report — <code>{html.escape(module_name)}</code></h1>
<p class="verdict">{verdict}</p>
<p class="stats">{stats.get('total', 0)} kandidat dijalankan di sandbox ·
{stats.get('duplicates_removed', 0)} duplikat dibuang ·
{stats.get('errors_filtered', 0)} error disaring ·
{stats.get('kept', 0)} test bermakna ditampilkan (skor kebermaknaan).</p>
{diff_block}
<h2>Test bermakna (terurut skor)</h2>
<table><tr><th>Hasil</th><th>Nama</th><th>Asal</th><th>Skor</th>
<th>Kenapa bermakna</th><th>Kode + detail eksekusi</th></tr>
{''.join(rows) if rows else '<tr><td colspan="6">Tidak ada test bermakna.</td></tr>'}
</table>
<p class="stats">Dihasilkan TestForge — kandidat ditulis (rule-based /
model Fireworks), dijalankan di sandbox terisolasi, dan dipilih
berdasarkan hasil eksekusi, bukan tebakan.</p>
</body></html>
"""


def _test_method_name(candidate_name: str, taken: set[str]) -> str:
    base = "test_" + re.sub(r"[^A-Za-z0-9_]", "_", candidate_name)
    name, i = base, 2
    while name in taken:
        name = f"{base}_{i}"
        i += 1
    taken.add(name)
    return name


def render_test_file(module_name: str, scored: list[ScoredResult]) -> str:
    """Commit-ready unittest file from meaningful results only."""
    stem = Path(module_name).stem
    taken: set[str] = set()
    methods = []
    for s in scored:
        r = s.result
        if r.status not in (PASS, BUG):
            continue
        name = _test_method_name(r.candidate.name, taken)
        marker = (
            "  # 🔴 MENANGKAP BUG — gagal sampai bug diperbaiki"
            if r.status == BUG
            else ""
        )
        body = "\n".join(
            "        " + line if line.strip() else ""
            for line in r.candidate.code.splitlines()
        )
        methods.append(
            f"    def {name}(self):{marker}\n"
            f"        \"\"\"{s.reason} (skor {s.score}, asal {r.candidate.origin}).\"\"\"\n"
            f"{body}\n"
        )
    return (
        f'"""Tests forged by TestForge for {stem}.py — review before commit.\n\n'
        "Every test here was executed in an isolated sandbox before being\n"
        "written. Bug-catching tests fail until the bug is fixed.\n"
        '"""\n'
        "import unittest\n\n"
        f"from {stem} import *  # noqa: F401,F403\n\n\n"
        f"class TestForged{stem.title().replace('_', '')}(unittest.TestCase):\n"
        + ("\n".join(methods) if methods else "    pass\n")
        + "\n\nif __name__ == \"__main__\":\n    unittest.main()\n"
    )
