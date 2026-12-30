"""Replay the frozen converters with and without inherited optimization."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class ConverterReplay(unittest.TestCase):
    def test_duplicate_cli_failure_must_report_duplicate_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(HERE / "replay_converters.py", root / "replay_converters.py")
            shutil.copytree(HERE / "materials", root / "materials")
            for variant, checker in (("a", "check_conversion.py"), ("b", "check_unitrows.py")):
                target = root / "results" / variant
                target.mkdir(parents=True)
                for name in ("convert_unitrows.py", checker):
                    shutil.copyfile(HERE / "results" / variant / name, target / name)
            script = target / "convert_unitrows.py"
            source = script.read_text(encoding="utf-8")
            anchor = "    args = parser.parse_args()\n"
            self.assertEqual(source.count(anchor), 1)
            for action in ('raise RuntimeError("synthetic CLI interruption")',
                           'parser.exit(2, "ERROR: unrelated input failure\\n")'):
                with self.subTest(action=action):
                    script.write_text(source.replace(anchor, anchor +
                        '    if args.input.name == "duplicate.unitrows":\n' +
                        f"        {action}\n"), encoding="utf-8")
                    run = subprocess.run([sys.executable, "-E", "-B", str(root / "replay_converters.py")],
                                         capture_output=True, text=True, timeout=30)
                    self.assertEqual(run.returncode, 1, run.stdout[-500:] + run.stderr)
                    self.assertIn("b: expected duplicate ID refusal", run.stderr)

    def test_boundary_assertions_stay_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(HERE / "replay_converters.py", root / "replay_converters.py")
            shutil.copytree(HERE / "materials", root / "materials")
            for variant, checker in (("a", "check_conversion.py"), ("b", "check_unitrows.py")):
                target = root / "results" / variant
                target.mkdir(parents=True)
                for name in ("convert_unitrows.py", checker):
                    shutil.copyfile(HERE / "results" / variant / name, target / name)
            checker = root / "results/b/check_unitrows.py"
            for altered in (False, True):
                if altered:
                    source = checker.read_text(encoding="utf-8")
                    old = 'actual[0] == ["id", "value_cm"]'
                    self.assertIn(old, source)
                    checker.write_text(source.replace(old, 'actual[0] == ["id", "wrong_unit"]', 1),
                                       encoding="utf-8")
                for optimize in (False, True):
                    with self.subTest(altered=altered, optimize=optimize):
                        env = os.environ.copy()
                        env.pop("PYTHONOPTIMIZE", None)
                        if optimize:
                            env["PYTHONOPTIMIZE"] = "1"
                        run = subprocess.run([sys.executable, "-E", "-B", str(root / "replay_converters.py")],
                                             env=env, capture_output=True, text=True, timeout=30)
                        self.assertEqual(run.returncode, int(altered), run.stdout[-500:] + run.stderr)
                        if altered:
                            self.assertIn("CSV header and exactly 3 rows", run.stderr)


if __name__ == "__main__":
    unittest.main()
