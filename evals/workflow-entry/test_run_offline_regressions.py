"""Check that the offline runner distinguishes executed and skipped tests."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).resolve().with_name("run_offline_regressions.py")
HARNESS = """
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("runner", sys.argv[1])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.ROOT = Path(sys.argv[2])
module.GROUPS = (("synthetic", "test_*.py"),)
raise SystemExit(module.main())
"""


class OfflineRunnerTests(unittest.TestCase):
    def test_execution_coverage(self):
        for label, methods, expected in (
            ("executed", "    def test_run(self): pass\n", 0),
            ("all skipped", "    @unittest.skip('synthetic')\n    def test_skip(self): pass\n", 1),
            ("mixed", "    def test_run(self): pass\n    @unittest.skip('synthetic')\n    def test_skip(self): pass\n", 0),
            ("skipped subtest", "    def test_run(self):\n        with self.subTest(): self.skipTest('synthetic')\n        with self.subTest(): self.assertTrue(True)\n", 0),
            ("expected failure only", "    @unittest.expectedFailure\n    def test_xfail(self): self.fail()\n", 1),
            ("only skipped subtest", "    def test_run(self):\n        with self.subTest(): self.skipTest('synthetic')\n", 1),
            ("success and expected failure", "    def test_pass(self): pass\n    @unittest.expectedFailure\n    def test_xfail(self): self.fail()\n", 0),
            ("successful subtest only", "    def test_run(self):\n        with self.subTest(): self.assertTrue(True)\n", 0),
            ("success and unexpected failure", "    def test_pass(self): pass\n    def test_fail(self): self.fail()\n", 1),
            ("empty", "    pass\n", 1),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                group = Path(directory) / "synthetic"
                group.mkdir()
                (group / "test_sample.py").write_text(
                    "import unittest\nclass Example(unittest.TestCase):\n" + methods,
                    encoding="utf-8",
                )
                result = subprocess.run(
                    [sys.executable, "-E", "-B", "-c", HARNESS, str(RUNNER), directory],
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(result.returncode, expected, result.stderr)
                if label in {"all skipped", "expected failure only", "only skipped subtest"}:
                    self.assertIn("no tests or subtests passed", result.stderr)


if __name__ == "__main__":
    unittest.main()
