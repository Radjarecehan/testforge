"""TestForge's own tests (stdlib unittest, no dependencies)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from testforge.diffparse import parse_diff
from testforge.generator import generate
from testforge.runner import BUG, PASS, run_all

DEMO = Path(__file__).resolve().parent.parent / "demo"


class TestDiffParse(unittest.TestCase):
    def test_changed_function_from_context(self):
        diff = (DEMO.parent / "examples" / "pricing-change.diff").read_text()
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


if __name__ == "__main__":
    unittest.main()
