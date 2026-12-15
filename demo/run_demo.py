"""End-to-end demo: existing tests pass, TestForge goes red, fix goes green.

Run from repo root: python3 demo/run_demo.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from testforge.cli import forge  # noqa: E402


def banner(text):
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


banner("1) Test lama repo demo — semua hijau, bug lolos")
proc = subprocess.run(
    [sys.executable, "-c",
     "import test_pricing_existing as t; "
     "[getattr(t, n)() for n in dir(t) if n.startswith('test_')]; "
     "print('4 test lama: LULUS semua')"],
    cwd=ROOT / "demo", capture_output=True, text=True)
print(proc.stdout.strip() or proc.stderr.strip())

banner("2) TestForge pada kode berbiji bug (target dari diff) — MERAH")
diff = (ROOT / "examples" / "pricing-change.diff").read_text()
code_red = forge(ROOT / "demo" / "pricing.py", diff)
print(f"(exit code {code_red} = bug tertangkap)")

banner("3) Sesudah fix satu karakter (> menjadi >=) — HIJAU")
code_green = forge(ROOT / "demo" / "pricing_fixed.py", diff)
print(f"(exit code {code_green} = bersih)")

banner("Kesimpulan")
print("Bug batas yang lolos dari test lama tertangkap TestForge sebelum merge,")
print("dan test yang sama membuktikan fix-nya. Merah -> hijau terbukti.")
sys.exit(0 if code_red == 1 and code_green == 0 else 1)
