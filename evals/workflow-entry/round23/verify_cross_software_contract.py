#!/usr/bin/env python3
"""Deterministic synthetic check for the cross-software routing contract."""

from collections import Counter
import json
from pathlib import Path


REQUIRED = ("measurand", "unit", "roi", "aggregation", "method", "pipeline")
CONTRACT_TOKENS = (
    "IMPLEMENTED", "NOT_IMPLEMENTED", "NOT_APPLICABLE",
    "EXACT_DEFINITION_MATCH", "CONDITIONAL_COMPARISON", "HOLD_DEFINITION",
    "停止“一一复现、等价、可互换”声明",
)


def classify(case):
    source, local = case["source"], case["local"]
    if source.get("kind") == "narrative audit field":
        implementation = "NOT_APPLICABLE"
    elif local.get("implemented"):
        implementation = "IMPLEMENTED"
    else:
        implementation = "NOT_IMPLEMENTED"

    if any(record.get(key) is None for record in (source, local) for key in REQUIRED):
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
    contract = (root / "../../../方法学/统计学指导/references/cross-software-output-contract.md").resolve()
    contract_text = contract.read_text(encoding="utf-8")
    cases = json.loads((root / "cases.json").read_text(encoding="utf-8"))
    rubric = json.loads((root / "rubric.json").read_text(encoding="utf-8"))
    if not cases and not rubric:
        raise SystemExit(json.dumps({"fixture_error": "no cases or rubric entries"}))
    case_counts = Counter(case["id"] for case in cases)
    missing_case_ids = sorted(rubric.keys() - case_counts.keys())
    duplicate_case_ids = sorted(case_id for case_id, count in case_counts.items() if count > 1)
    failures = []
    for case in cases:
        actual = classify(case)
        expected = rubric[case["id"]]
        if actual != expected:
            failures.append({"id": case["id"], "expected": expected, "actual": actual})
    missing_tokens = [token for token in CONTRACT_TOKENS if token not in contract_text]
    report = {
        "cases": len(cases),
        "passed": sum(count == 1 for count in case_counts.values())
        - sum(case_counts[failure["id"]] == 1 for failure in failures),
        "failures": failures,
        "missing_case_ids": missing_case_ids,
        "duplicate_case_ids": duplicate_case_ids,
        "contract_tokens": len(CONTRACT_TOKENS),
        "missing_contract_tokens": missing_tokens,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    raise SystemExit(1 if failures or missing_case_ids or duplicate_case_ids or missing_tokens else 0)


if __name__ == "__main__":
    main()
