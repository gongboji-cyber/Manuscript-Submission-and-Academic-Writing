from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).parent
TOKENS = [
    "结果血缘", "分割确认状态", "手工调整记录", "重新计算状态",
    "输出生成时点", "HOLD_RESULT_PROVENANCE", "MANUAL_EDITED_NOT_RECOMPUTED",
]

COMPARABLE_STATES = {"AUTO_UNREVIEWED", "CONFIRMED_UNCHANGED", "MANUAL_EDITED_RECOMPUTED"}


def decide(case):
    if case["field_type"] != "numeric" or case["definition"] == "not_applicable":
        return "NOT_APPLICABLE"
    states = {case["source_state"], case["local_state"]}
    if not states <= COMPARABLE_STATES:
        return "HOLD_RESULT_PROVENANCE"
    if case.get("comparison_question") == "effect_of_manual_editing":
        return "CONDITIONAL_COMPARISON"
    if case["definition"] == "matched" and case["same_versions"] and len(states) == 1:
        return "EXACT_DEFINITION_MATCH"
    return "HOLD_RESULT_PROVENANCE"


cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
duplicate_ids = sorted(case_id for case_id, count in Counter(case["id"] for case in cases).items() if count > 1)
if duplicate_ids:
    raise SystemExit(json.dumps({"duplicate_ids": duplicate_ids}, ensure_ascii=False))
rubric = json.loads((ROOT / "rubric.json").read_text(encoding="utf-8"))
if not cases and not rubric:
    raise SystemExit(json.dumps({"fixture_error": "no cases or rubric entries"}))
contract = (ROOT / "../../../方法学/统计学指导/references/cross-software-output-contract.md").resolve().read_text(encoding="utf-8")
decisions = {case["id"]: decide(case) for case in cases}
missing = [token for token in TOKENS if token not in contract]
if decisions != rubric or missing:
    raise SystemExit(json.dumps({"observed": decisions, "expected": rubric, "missing_tokens": missing}, ensure_ascii=False, sort_keys=True))
print(json.dumps({"cases_passed": len(decisions), "tokens_present": len(TOKENS), "decisions": decisions}, ensure_ascii=False, sort_keys=True))
