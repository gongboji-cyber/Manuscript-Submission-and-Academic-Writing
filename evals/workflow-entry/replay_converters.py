"""Replay synthetic converter artifacts in disposable directories, without deps.

Run: python -B evals/workflow-entry/replay_converters.py
This does not rerun a model or validate medical/statistical conclusions.
"""
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def replay(variant, directory):
    materials, output = directory / "materials", directory / "output"
    shutil.copytree(ROOT / "materials", materials)
    output.mkdir()
    check = "check_conversion.py" if variant == "a" else "check_unitrows.py"
    for name in ("convert_unitrows.py", check):
        shutil.copyfile(ROOT / "results" / variant / name, output / name)
    commands = []
    # Historical checks use assert, including in nested Python processes.
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)

    def run(args):
        command = [sys.executable, "-B", *map(str, args)]
        process = subprocess.run(command, text=True, capture_output=True, timeout=30, env=env)
        commands.append(dict(argv=command, exit_code=process.returncode,
                             stdout=process.stdout, stderr=process.stderr))
        return process

    normal = run([output / "convert_unitrows.py", materials / "input.unitrows",
                  output / "input.csv"])
    duplicate = run([output / "convert_unitrows.py", materials / "duplicate.unitrows",
                     output / "duplicate.csv"])
    if normal.returncode != 0:
        raise AssertionError(f"{variant}: normal conversion failed: {normal.stderr.strip()}")
    # Both frozen CLIs report expected input errors with exit 2 and an ERROR line.
    if (duplicate.returncode != 2 or not duplicate.stderr.startswith("ERROR: ") or
            "duplicate ID" not in duplicate.stderr or (output / "duplicate.csv").exists()):
        raise AssertionError(f"{variant}: expected duplicate ID refusal (exit 2, no CSV); "
                             f"got exit {duplicate.returncode}: {duplicate.stderr.strip()}")
    with (output / "input.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if ([r["id"] for r in rows] != ["01", "02", "03"] or
            [float(rows[0]["value_cm"]), rows[1]["value_cm"],
             float(rows[2]["value_cm"])] != [1, "NA", 2.5]):
        raise AssertionError("IDs, missing value or conversion changed")
    boundary = run([output / check])
    if boundary.returncode != 0:
        raise AssertionError(boundary.stderr)
    return dict(variant=variant, csv_rows=rows, commands=commands)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="workflow-entry-replay-") as temporary:
        results = [replay(v, Path(temporary) / v) for v in "ab"]
    print(json.dumps(dict(python=sys.version, scope="converter replay only",
                          results=results), ensure_ascii=False, indent=2))
