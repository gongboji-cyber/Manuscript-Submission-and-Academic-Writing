"""Regression for the Round 25 verification command under both Python modes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
CONTRACT = Path("方法学/统计学指导/references/cross-software-output-contract.md")


class ProvenanceReplay(unittest.TestCase):
    def check_replay(self, change):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "evals/workflow-entry/round25"
            run_dir.mkdir(parents=True)
            for name in ("cases.json", "rubric.json", "verify_result_provenance.py"):
                shutil.copyfile(HERE / name, run_dir / name)
            (root / CONTRACT).parent.mkdir(parents=True)
            shutil.copyfile(HERE.parents[2] / CONTRACT, root / CONTRACT)
            if change in {"unknown_state", "null_state"}:
                cases_path = run_dir / "cases.json"
                rows = json.loads(cases_path.read_text(encoding="utf-8"))
                rubric_path = run_dir / "rubric.json"
                expected = json.loads(rubric_path.read_text(encoding="utf-8"))
                if change == "unknown_state":
                    row = dict(next(case for case in rows if case["id"] == "P01"))
                    row["source_state"] = row["local_state"] = "UNRECOGNIZED"
                else:
                    row = dict(next(case for case in rows if case["id"] == "P05"))
                    row["local_state"] = None
                row["id"] = "synthetic_invalid_state"
                cases_path.write_text(json.dumps([*rows, row]), encoding="utf-8")
                expected[row["id"]] = "HOLD_RESULT_PROVENANCE"
                rubric_path.write_text(json.dumps(expected), encoding="utf-8")
            elif change == "duplicate_ids":
                cases = run_dir / "cases.json"
                rows = json.loads(cases.read_text(encoding="utf-8"))
                original = next(case for case in rows if case["id"] == "P01")
                conflict = dict(original, local_state="UNKNOWN_RESULT_PROVENANCE")
                cases.write_text(json.dumps([conflict, *rows]), encoding="utf-8")
            elif change == "empty_fixture":
                (run_dir / "cases.json").write_text("[]", encoding="utf-8")
                (run_dir / "rubric.json").write_text("{}", encoding="utf-8")
            elif change == "rubric":
                rubric = run_dir / "rubric.json"
                data = json.loads(rubric.read_text(encoding="utf-8"))
                data[next(iter(data))] = "NOT_A_MATCH"
                rubric.write_text(json.dumps(data), encoding="utf-8")
            elif change == "contract":
                contract = root / CONTRACT
                data = contract.read_text(encoding="utf-8")
                token = "HOLD_RESULT_PROVENANCE"
                self.assertIn(token, data)
                contract.write_text(data.replace(token, "removed-token"), encoding="utf-8")

            for mode in ([], ["-O"]):
                with self.subTest(change=change, mode=mode):
                    result = subprocess.run(
                        [sys.executable, "-E", "-B", *mode, str(run_dir / "verify_result_provenance.py")],
                        capture_output=True, text=True, timeout=10,
                    )
                    if change is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout)["cases_passed"], 5)
                        self.assertEqual(json.loads(result.stdout)["tokens_present"], 7)
                    elif change in {"unknown_state", "null_state"}:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        report = json.loads(result.stdout)
                        self.assertEqual(report["cases_passed"], 6)
                        self.assertEqual(report["decisions"]["synthetic_invalid_state"], "HOLD_RESULT_PROVENANCE")
                    else:
                        self.assertNotEqual(result.returncode, 0, result.stdout)
                        self.assertEqual(result.stdout, "")
                        marker = {
                            "duplicate_ids": '"duplicate_ids": ["P01"]',
                            "empty_fixture": '"fixture_error": "no cases or rubric entries"',
                            "rubric": "NOT_A_MATCH",
                            "contract": "HOLD_RESULT_PROVENANCE",
                        }[change]
                        self.assertIn(marker, result.stderr)

    def test_original(self):
        self.check_replay(None)

    def test_unrecognized_matching_states_hold(self):
        self.check_replay("unknown_state")

    def test_null_state_holds_despite_named_comparison(self):
        self.check_replay("null_state")

    def test_rubric_mismatch(self):
        self.check_replay("rubric")

    def test_duplicate_case_id_cannot_hide_a_conflicting_row(self):
        self.check_replay("duplicate_ids")

    def test_contract_token_missing(self):
        self.check_replay("contract")

    def test_empty_fixture_is_not_a_successful_replay(self):
        self.check_replay("empty_fixture")


if __name__ == "__main__":
    unittest.main()
