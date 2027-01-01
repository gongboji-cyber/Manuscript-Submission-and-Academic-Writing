#!/usr/bin/env python3
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))["cases"]


def fraction(values, threshold, inclusive):
    hits = [x <= threshold if inclusive else x < threshold for x in values]
    return sum(hits) / len(hits), hits


def main():
    by_id = {case["id"]: case for case in CASES}
    values = by_id["T01-normal-explicit-less-than"]["values_hu"]
    lt, lt_mask = fraction(values, -950, False)
    boundary_values = by_id["T02-boundary-conflicting-definitions"]["values_hu"]
    boundary_lt, _ = fraction(boundary_values, -950, False)
    le, le_mask = fraction(boundary_values, -950, True)
    held_out = by_id["T04-held-out-zero-equality-mass"]["values"]
    h_lt, _ = fraction(held_out, 10, False)
    h_le, _ = fraction(held_out, 10, True)

    checks = {
        "t01_lt_fraction": lt == 0.25,
        "t01_threshold_excluded": lt_mask == [True, False, False, False],
        "t02_le_fraction": le == 0.75,
        "t02_threshold_included": le_mask == [True, True, False, True],
        "t02_absolute_difference": abs(le - boundary_lt) == 0.5,
        "t04_zero_observed_difference": h_lt == h_le == 0.5,
        "normal_boundary_na_heldout_present": len(CASES) == 4 and set(by_id) == {
            "T01-normal-explicit-less-than", "T02-boundary-conflicting-definitions",
            "T03-not-applicable-no-threshold", "T04-held-out-zero-equality-mass",
        }
    }
    output = {
        "python_contract": "standard-library-only",
        "input": "cases.json",
        "checks": checks,
        "all_passed": all(checks.values()),
        "scientific_validity_certified": False
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    raise SystemExit(0 if output["all_passed"] else 1)


if __name__ == "__main__":
    main()
