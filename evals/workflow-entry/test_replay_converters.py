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
