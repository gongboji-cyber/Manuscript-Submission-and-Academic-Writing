"""Run the maintained synthetic workflow checks; no model calls."""
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
GROUPS = (
    ("evals/workflow-entry", "test_run_offline_regressions.py"),
    ("evals/workflow-entry", "test_replay_converters.py"),
    *((f"evals/workflow-entry/round{n}", "test_*.py") for n in range(22, 27)),
    ("research-topic-selection/tests", "test_validate_gate_ledger.py"),
)
DISCOVER = """
import sys
import unittest

suite = unittest.TestLoader().discover(sys.argv[1], pattern=sys.argv[2])
if not suite.countTestCases():
    raise SystemExit("ERROR: no tests found")
class CoverageResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.started = set()

    def startTest(self, test):
        self.started.add(id(test))
        super().startTest(test)

    def addSkip(self, test, reason):
        self.started.discard(id(test))
        super().addSkip(test, reason)


result = unittest.TextTestRunner(verbosity=2, resultclass=CoverageResult).run(suite)
if not result.started:
    raise SystemExit("ERROR: no non-skipped tests ran")
raise SystemExit(0 if result.wasSuccessful() else 1)
"""


def main():
    failed = []
    for directory, pattern in GROUPS:
        print(f"== {directory} ({pattern}) ==", flush=True)
        path = ROOT / directory
        if not path.is_dir():
            print(f"ERROR: missing test directory {directory}", file=sys.stderr)
            failed.append(directory)
            continue
        run = subprocess.run(
            [sys.executable, "-E", "-B", "-c", DISCOVER, str(path), pattern],
            cwd=ROOT,
        )
        if run.returncode:
            failed.append(directory)
    if failed:
        print("Failed or empty groups: " + ", ".join(failed), file=sys.stderr)
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
