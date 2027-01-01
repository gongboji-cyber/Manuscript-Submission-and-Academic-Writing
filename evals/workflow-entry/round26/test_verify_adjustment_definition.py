"""Exercise Round 26 fixture integrity separately from skill behavior."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class FixtureIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
        self.rubric = json.loads((HERE / "rubric.json").read_text(encoding="utf-8"))

    def check(self, cases=None, rubric=None):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            # Empty skill keeps contract-text checks out of this fixture-only test.
            (d / "skill.md").touch()
            (d / "cases.json").write_text(json.dumps(cases or self.cases), encoding="utf-8")
            (d / "rubric.json").write_text(json.dumps(rubric or self.rubric), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(HERE / "verify_adjustment_definition.py"),
                 "--skill", str(d / "skill.md"), "--cases", str(d / "cases.json"),
                 "--rubric", str(d / "rubric.json")],
                capture_output=True, text=True, encoding="utf-8", check=False,
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        return json.loads(result.stdout)["checks"]

    def test_untouched_fixtures(self):
        checks = self.check()
        self.assertTrue(checks["four_raw_cases"])
        self.assertTrue(checks["rubric_separate"])

    def test_repeated_case_id(self):
        cases = copy.deepcopy(self.cases)
        rows = cases["cases"]
        rows[-1]["id"] = rows[0]["id"]
        self.assertFalse(self.check(cases=cases)["four_raw_cases"])

    def test_rubric_points_to_unknown_case(self):
        rubric = copy.deepcopy(self.rubric)
        next(row for row in rubric["criteria"] if row["case_id"] != "all")["case_id"] = "A99"
        self.assertFalse(self.check(rubric=rubric)["rubric_separate"])

    def test_repeated_rubric_criterion_id(self):
        rubric = copy.deepcopy(self.rubric)
        rubric["criteria"][-1]["id"] = rubric["criteria"][0]["id"]
        self.assertFalse(self.check(rubric=rubric)["rubric_separate"])

    def test_missing_rubric_criterion_id(self):
        rubric = copy.deepcopy(self.rubric)
        del rubric["criteria"][0]["id"]
        self.assertFalse(self.check(rubric=rubric)["rubric_separate"])

    def test_raw_prompt_has_expected_answer_field(self):
        cases = copy.deepcopy(self.cases)
        cases["cases"][0]["expected"] = "synthetic answer"
        self.assertFalse(self.check(cases=cases)["four_raw_cases"])


if __name__ == "__main__":
    unittest.main()
