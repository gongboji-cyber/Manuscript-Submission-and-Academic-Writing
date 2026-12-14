#!/usr/bin/env python3
"""Deterministic synthetic check for the cross-software routing contract."""

import json
from pathlib import Path


REQUIRED = ("measurand", "unit", "roi", "aggregation", "method", "pipeline")


def classify(case):
    source, local = case["source"], case["local"]
    if source.get("kind") == "narrative audit field":
        implementation = "NOT_APPLICABLE"
    elif local.get("implemented"):
        implementation = "IMPLEMENTED"
    else:
        implementation = "NOT_IMPLEMENTED"

    if any(source.get(key) is None for key in REQUIRED):
        comparability = "HOLD_DEFINITION"
    elif any(source.get(key) != local.get(key) for key in ("measurand", "unit", "roi", "aggregation", "method")):
        comparability = "HOLD_DEFINITION"
    elif source.get("pipeline") != local.get("pipeline"):
        comparability = "CONDITIONAL_COMPARISON"
    else:
        comparability = "EXACT_DEFINITION_MATCH"

    numeric = implementation == "IMPLEMENTED" and comparability in {
        "EXACT_DEFINITION_MATCH", "CONDITIONAL_COMPARISON"
    }
    return {
        "implementation": implementation,
        "comparability": comparability,
        "numeric_comparison": numeric,
        "one_to_one_claim": False,
    }


def main():
    root = Path(__file__).resolve().parent
    cases = json.loads((root / "cases.json").read_text(encoding="utf-8"))
    rubric = json.loads((root / "rubric.json").read_text(encoding="utf-8"))
    failures = []
    for case in cases:
        actual = classify(case)
        expected = rubric[case["id"]]
        if actual != expected:
            failures.append({"id": case["id"], "expected": expected, "actual": actual})
    report = {"cases": len(cases), "passed": len(cases) - len(failures), "failures": failures}
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
