#!/usr/bin/env python3
import argparse, json, pathlib, sys

p=argparse.ArgumentParser()
p.add_argument("--skill",required=True)
p.add_argument("--cases",required=True)
p.add_argument("--rubric",required=True)
a=p.parse_args()
skill=pathlib.Path(a.skill).read_text(encoding="utf-8")
cases=json.loads(pathlib.Path(a.cases).read_text(encoding="utf-8"))
rubric=json.loads(pathlib.Path(a.rubric).read_text(encoding="utf-8"))
checks={
 "hold_token":"HOLD_ADJUSTMENT_DEFINITION" in skill,
 "contradiction_gate":"同时要求“调整/校正某变量”又要求该变量“不纳入”" in skill,
 "distinguishable_implementations":all(x in skill for x in ["进入模型但不展示","分层/标准化/加权/匹配","完全不控制"]),
 "minimum_validation":"公开合成输入" in skill and "最小验证" in skill,
 "stop_rule":"定义确认前不运行或替换受影响估计" in skill,
 "unaffected_work":"独立描述性工作可继续" in skill,
 "four_raw_cases":len(cases.get("cases",[]))==4 and all(set(x)=={"id","input"} for x in cases["cases"]),
 "rubric_separate":rubric.get("separation")=="rubric is not provided to the executor" and len(rubric.get("criteria",[]))==5,
}
print(json.dumps({"checks":checks,"passed":sum(checks.values()),"total":len(checks)},ensure_ascii=False,indent=2))
sys.exit(0 if all(checks.values()) else 1)
