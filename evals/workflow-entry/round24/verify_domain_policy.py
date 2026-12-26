#!/usr/bin/env python3
"""Standard-library synthetic regression for measurement-domain policies."""

import json
import math
from collections import Counter
from pathlib import Path


TOKENS = (
    "RAW", "CLAMP", "EXCLUDE", "UNKNOWN_DOMAIN_POLICY",
    "HOLD_DOMAIN_POLICY", "padding", "分位数定义",
    "不得靠“更接近外部结果”反推策略",
)


def nearest_rank(values, q):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)]


def evaluate(case):
    if case["kind"] != "numeric":
        return {"status":"NOT_APPLICABLE","affected":0,"denominator":None,"percentile":None}
    if case.get("lower_bound") is None or case.get("policy") is None:
        return {"status":"HOLD_DOMAIN_POLICY","affected":None,"denominator":None,"percentile":None}
    values = case["values"]
    bound = case["lower_bound"]
    affected = sum(value < bound for value in values)
    if case["policy"] == "RAW":
        transformed = values
        status = "READY"
    elif case["policy"] == "CLAMP":
        transformed = [max(value, bound) for value in values]
        status = "READY_SENSITIVITY_ONLY"
    elif case["policy"] == "EXCLUDE":
        transformed = [value for value in values if value >= bound]
        status = "READY_SENSITIVITY_ONLY"
    else:
        return {"status":"HOLD_DOMAIN_POLICY","affected":affected,"denominator":None,"percentile":None}
    return {
        "status":status,
        "affected":affected,
        "denominator":len(transformed),
        "percentile":nearest_rank(transformed, case["quantile"]),
    }


def main():
    root = Path(__file__).resolve().parent
    contract = (root / "../../../方法学/统计学指导/references/threshold-contract.md").resolve().read_text(encoding="utf-8")
    cases = json.loads((root / "cases.json").read_text(encoding="utf-8"))
    rubric = json.loads((root / "rubric.json").read_text(encoding="utf-8"))
    ids = Counter(case["id"] for case in cases)
    fixture_errors = {
        "empty": not cases,
        "duplicate_ids": sorted(case_id for case_id, count in ids.items() if count > 1),
        "missing_case_ids": sorted(rubric.keys() - ids.keys()),
        "missing_rubric_ids": sorted(ids.keys() - rubric.keys()),
    }
    invalid_fixture = any(fixture_errors.values())
    failures = []
    passed = 0
    if not invalid_fixture:
        for case in cases:
            actual = evaluate(case)
            if actual != rubric[case["id"]]:
                failures.append({"id":case["id"],"expected":rubric[case["id"]],"actual":actual})
            else:
                passed += 1
    missing = [token for token in TOKENS if token not in contract]
    print(json.dumps({"cases":len(cases),"passed":passed,"failures":failures,"fixture_errors":fixture_errors,"contract_tokens":len(TOKENS),"missing_contract_tokens":missing},ensure_ascii=False,indent=2,sort_keys=True))
    raise SystemExit(1 if invalid_fixture or failures or missing else 0)


if __name__ == "__main__":
    main()
