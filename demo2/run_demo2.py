"""End-to-end demo #2: money-math bugs the existing tests miss.

Run from repo root: python3 demo2/run_demo2.py
Writes demo2/report.html and demo2/test_checkout_forged.py as artifacts.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from testforge.cli import forge  # noqa: E402


def banner(text):
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


banner("1) Test lama checkout — semua hijau, dua bug lolos")
proc = subprocess.run(
    [sys.executable, "-c",
     "import test_checkout_existing as t; "
     "[getattr(t, n)() for n in dir(t) if n.startswith('test_')]; "
     "print('2 test lama: LULUS semua')"],
    cwd=ROOT / "demo2", capture_output=True, text=True)
print(proc.stdout.strip() or proc.stderr.strip())

banner("2) TestForge pada checkout berbiji bug — MERAH + laporan + file test")
code_red = forge(
    ROOT / "demo2" / "checkout.py",
    report_path=ROOT / "demo2" / "report.html",
    tests_path=ROOT / "demo2" / "test_checkout_forged.py",
)
print(f"(exit code {code_red} = bug tertangkap)")

banner("3) Sesudah fix (round-half-up + floor) — HIJAU")
code_green = forge(ROOT / "demo2" / "checkout_fixed.py")
print(f"(exit code {code_green} = bersih)")

banner("Kesimpulan")
print("Bug pembulatan pajak + poin loyalitas tertangkap sebelum merge;")
print("laporan HTML dan file test siap-commit ada di demo2/.")
sys.exit(0 if code_red == 1 and code_green == 0 else 1)
