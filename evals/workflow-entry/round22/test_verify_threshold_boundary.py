"""Verify that Round 22 reads its boundary fixture and requires all case IDs."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class FixtureBinding(unittest.TestCase):
    def test_replay(self):
        for change, check in (
            (None, None),
            ("T02", "t02_le_fraction"),
            ("T03", "normal_boundary_na_heldout_present"),
            ("T04", "t04_zero_observed_difference"),
        ):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                script = Path(tmp) / "verify_threshold_boundary.py"
                shutil.copyfile(HERE / script.name, script)
                fixture = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
                if change == "T02":
                    fixture["cases"][1]["values_hu"] = [-951, -949, -949, -949]
                elif change == "T03":
                    fixture["cases"][2]["id"] = "T05-unexpected-case"
                elif change == "T04":
                    fixture["cases"][3]["values"] = [8, 9, 10, 12]
                (script.parent / "cases.json").write_text(json.dumps(fixture), encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, "-E", "-B", str(script)],
                    capture_output=True, text=True, timeout=10,
                )
                report = json.loads(result.stdout)
                self.assertEqual(result.returncode, 0 if check is None else 1, result.stdout)
                self.assertEqual(report["all_passed"], check is None)
                if check is not None:
                    self.assertFalse(report["checks"][check])


if __name__ == "__main__":
    unittest.main()
