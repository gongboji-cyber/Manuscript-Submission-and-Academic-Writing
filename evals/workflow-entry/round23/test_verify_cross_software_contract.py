"""Check that an unknown pipeline is not treated as a known difference."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
CONTRACT = Path("方法学/统计学指导/references/cross-software-output-contract.md")


class UnknownPipelineReplay(unittest.TestCase):
    def test_replay(self):
        for side in (None, "local omitted", "local null", "source omitted", "missing case", "duplicate case", "empty fixture"):
            with self.subTest(side=side), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                target = root / "evals/workflow-entry/round23"
                target.mkdir(parents=True)
                (root / CONTRACT).parent.mkdir(parents=True)
                shutil.copyfile(HERE.parents[2] / CONTRACT, root / CONTRACT)
                script = target / "verify_cross_software_contract.py"
                shutil.copyfile(HERE / script.name, script)
                cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
                rubric = json.loads((HERE / "rubric.json").read_text(encoding="utf-8"))
                if side == "missing case":
                    cases = [row for row in cases if row["id"] != "unseen_vendor_field"]
                elif side == "duplicate case":
                    cases.append(copy.deepcopy(cases[0]))
                elif side == "empty fixture":
                    cases, rubric = [], {}
                elif side is not None:
                    case = copy.deepcopy(next(row for row in cases if row["id"] == "known_condition_difference"))
                    case["id"] = "unknown_pipeline"
                    record, operation = side.split()
                    if operation == "omitted":
                        del case[record]["pipeline"]
                    else:
                        case[record]["pipeline"] = None
                    cases.append(case)
                    rubric[case["id"]] = {
                        "implementation": "IMPLEMENTED", "comparability": "HOLD_DEFINITION",
                        "numeric_comparison": False, "one_to_one_claim": False,
                    }
                (target / "cases.json").write_text(json.dumps(cases), encoding="utf-8")
                (target / "rubric.json").write_text(json.dumps(rubric), encoding="utf-8")
                result = subprocess.run([sys.executable, "-E", "-B", str(script)],
                                        capture_output=True, text=True, timeout=10)
                if side == "empty fixture":
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(json.loads(result.stderr)["fixture_error"], "no cases or rubric entries")
                    continue
                if side == "missing case":
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertEqual(json.loads(result.stdout)["missing_case_ids"], ["unseen_vendor_field"])
                    continue
                if side == "duplicate case":
                    self.assertEqual(result.returncode, 1, result.stdout)
                    report = json.loads(result.stdout)
                    self.assertEqual(report["duplicate_case_ids"], [cases[0]["id"]])
                    self.assertEqual(report["passed"], len(cases) - 2)
                    continue
                self.assertEqual(result.returncode, 0, result.stdout or result.stderr)
                self.assertEqual(json.loads(result.stdout)["passed"], len(cases))


if __name__ == "__main__":
    unittest.main()
