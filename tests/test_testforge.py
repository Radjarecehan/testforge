"""TestForge's own tests (stdlib unittest, no dependencies)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from testforge.cli import forge, forge_all
from testforge.diffparse import parse_diff
from testforge.generator import Candidate, generate
from testforge.report import render_html, render_test_file
from testforge.runner import BUG, ERROR, PASS, Result, run_all
from testforge.scoring import select

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "demo"
DEMO2 = ROOT / "demo2"


class TestDiffParse(unittest.TestCase):
    def test_changed_function_from_context(self):
        diff = (ROOT / "examples" / "pricing-change.diff").read_text()
        result = parse_diff(diff)
        self.assertEqual(result.changed_functions, [("pricing.py", "apply_discount")])


class TestGeneratorRunner(unittest.TestCase):
    def test_bug_captured_on_buggy_module(self):
        source = (DEMO / "pricing.py").read_text()
        results = run_all(DEMO / "pricing.py", generate(source, "apply_discount"))
        statuses = [r.status for r in results]
        self.assertIn(BUG, statuses)
        self.assertIn(PASS, statuses)

    def test_all_pass_on_fixed_module(self):
        source = (DEMO / "pricing_fixed.py").read_text()
        results = run_all(
            DEMO / "pricing_fixed.py", generate(source, "apply_discount")
        )
        self.assertTrue(results)
        self.assertTrue(all(r.status == PASS for r in results))


class TestScoring(unittest.TestCase):
    def _result(self, name, code, origin, status):
        return Result(Candidate(name, code, origin), status, "detail")

    def test_bug_outranks_pass_and_error_filtered(self):
        kept, stats = select([
            self._result("a", "assert f(1) == 2", "spec-example", BUG),
            self._result("b", "assert f(2) == 2", "spec-example", PASS),
            self._result("c", "boom(", "fireworks-model", ERROR),
        ])
        self.assertEqual([s.result.candidate.name for s in kept], ["a", "b"])
        self.assertEqual(stats["errors_filtered"], 1)
        self.assertEqual(stats["bugs_caught"], 1)

    def test_duplicates_collapsed(self):
        kept, stats = select([
            self._result("a", "assert f(1) == 2", "spec-example", PASS),
            self._result("b", "assert  f(1) == 2  # restated", "fireworks-model", PASS),
        ])
        self.assertEqual(len(kept), 1)
        self.assertEqual(stats["duplicates_removed"], 1)


class TestReportExport(unittest.TestCase):
    def test_html_and_test_file_from_demo2(self):
        results, targets = forge_all(DEMO2 / "checkout.py")
        kept, stats = select(results)
        self.assertEqual(stats["bugs_caught"], 4)
        page = render_html("checkout.py", kept, stats)
        self.assertIn("4 bug tertangkap", page)
        self.assertIn("price_with_tax(550)", page)
        test_file = render_test_file("checkout.py", kept)
        self.assertIn("MENANGKAP BUG", test_file)
        compile(test_file, "test_checkout_forged.py", "exec")  # valid Python

    def test_demo2_fixed_is_clean(self):
        results, _ = forge_all(DEMO2 / "checkout_fixed.py")
        kept, stats = select(results)
        self.assertEqual(stats["bugs_caught"], 0)
        self.assertTrue(all(s.result.status == PASS for s in kept))


class TestCliForge(unittest.TestCase):
    def test_forge_exit_codes_and_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            report_path = tmp / "report.html"
            tests_path = tmp / "test_forged.py"
            code = forge(
                DEMO2 / "checkout.py",
                report_path=report_path,
                tests_path=tests_path,
            )
            self.assertEqual(code, 1)
            self.assertTrue(report_path.exists())
            self.assertTrue(tests_path.exists())
        self.assertEqual(forge(DEMO2 / "checkout_fixed.py"), 0)


if __name__ == "__main__":
    unittest.main()
