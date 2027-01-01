"""Check that Round 24 cannot pass with incomplete synthetic coverage."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
CONTRACT = Path("方法学/统计学指导/references/threshold-contract.md")


class CoverageReplay(unittest.TestCase):
    def test_replay(self):
        for change, field in (
            ("original", None),
            ("missing", "missing_case_ids"),
            ("duplicate", "duplicate_ids"),
            ("empty", "empty"),
        ):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                work = root / "evals/workflow-entry/round24"
                work.mkdir(parents=True)
                (root / CONTRACT).parent.mkdir(parents=True)
                shutil.copyfile(HERE.parents[2] / CONTRACT, root / CONTRACT)
                for name in ("verify_domain_policy.py", "rubric.json"):
                    shutil.copyfile(HERE / name, work / name)
                cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
                if change == "missing":
                    cases.pop()
                elif change == "duplicate":
                    cases.append(cases[0])
                elif change == "empty":
                    cases.clear()
                    (work / "rubric.json").write_text("{}", encoding="utf-8")
                (work / "cases.json").write_text(json.dumps(cases), encoding="utf-8")
                run = subprocess.run(
                    [sys.executable, "-E", "-B", str(work / "verify_domain_policy.py")],
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(run.returncode, 0 if field is None else 1, run.stdout or run.stderr)
                report = json.loads(run.stdout)
                if field is None:
                    self.assertEqual(report["passed"], 5)
                    self.assertEqual(report["missing_contract_tokens"], [])
                else:
                    self.assertTrue(report["fixture_errors"][field])
                    self.assertEqual(report["passed"], 0)


if __name__ == "__main__":
    unittest.main()
