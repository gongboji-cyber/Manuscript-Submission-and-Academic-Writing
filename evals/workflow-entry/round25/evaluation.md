# Round 25 evaluation

## Defect and acceptance rule

An authorized vendor manual documents that pulmonary parenchyma percentages depend on a user-entered CT threshold and confirmed segmentation, and that manual lung-lobe or airway adjustment triggers recomputation. The prior cross-software contract froze field definition, ROI, preprocessing and software version but did not explicitly freeze confirmation/edit/recomputation state or prevent a stale pre-edit output from being compared with a post-edit output.

Accept the candidate only if it records result provenance (analysis time, input/segmentation version or hash, confirmation state, manual edits, recomputation state, output time/hash), routes unknown or stale lineage to `HOLD_RESULT_PROVENANCE`, and permits a manual-editing comparison only as a predeclared `CONDITIONAL_COMPARISON`.

## Source and license boundary

Read on 2026-12-15: Neusoft Medical Systems, *NeuLungCARE-QA Pulmonary CT Image Processing Software Operation Manual*, file NPD-CA-1308 Rev.D, software release 1, revision 2023-07-25. Actual ranges: “About this manual” and §§1.5, 3.7–3.8, 4.3.5–4.3.6.1 (PDF pages 2–3, 8, 13, 30–33). The authorized copy states that copying/modification is restricted, so the repository stores only bibliographic identity, a narrow factual summary and synthetic cases; it does not redistribute the manual, screenshots, private formulas, patient data or workbook values. Product documentation supports workflow provenance requirements, not clinical validity or equivalence.

## Frozen synthetic run

Raw cases are in `cases.json`; expected decisions are isolated in `rubric.json`. They cover a normal confirmed result, a stale result after manual editing, unknown provenance, a nonnumeric/not-applicable field and a predeclared manual-editing comparison.

```bash
python -B evals/workflow-entry/round25/verify_result_provenance.py
```

Acceptance requires 5/5 routing decisions and 7/7 frozen contract tokens. This deterministic check does not compare agent behavior, validate vendor algorithms, reproduce clinical measurements or certify scientific correctness. A domain reviewer must still confirm the mapping from actual software logs/UI states to the generic audit states.

Observed with Python 3.12.16 on 2026-12-15: exit 0; 5/5 routing decisions matched; 7/7 tokens present; shell built-in elapsed time 0.040 s. `/usr/bin/time` was absent (exit 127), so no dependency was installed. The pre-change blob `bd94e1ae97e81b222aaf1cefb26f428f41b23b26` contained 0/7 frozen tokens. The environment did not expose model-token, monetary-call or comparable agent-run cost.

## 2026-12-24：优化模式下的验收脚本回归

基线 `d8e5324e14e6519fade4869d5d0100e22133e6a7` 的两个验收条件使用 Python 语句 `assert`。阅读 [Python 3.12.16 语言参考 §7.3](https://docs.python.org/3.12/reference/simple_stmts.html#the-assert-statement) 的 `__debug__` 等价式和优化说明，确认 CPython 在 `-O` 下不生成断言代码；解释器、启动选项或校验实现改变时重查。候选以显式失败分支替换这两个断言，不更改路由、原始夹具或合同，且保留原有成功输出。通过条件：原始夹具两种模式均退出 0；评分不符或合同缺少标记时，两种模式均非零退出、不打印成功计数，并提供失败信息。

命令（仓库根目录）：`python -B evals/workflow-entry/round25/test_verify_result_provenance.py -v`。同一测试、CPython 3.12.16、同一公开合成夹具，各自复制到临时目录；每组子进程分别使用 `-E -B` 与 `-E -B -O`，避免从外部环境继承 Python 选项。评分标准独立于 cases.json，测试只在临时副本中注入错误。

| 输入 | 基线默认 / -O 退出码 | 候选默认 / -O 退出码 |
|---|---|---|
| 未改动夹具 | 0 / 0 | 0 / 0 |
| 单个预期路由改为不匹配值 | 1 / 0（误报通过） | 1 / 1 |
| 缺少一个合同标记 | 1 / 0（误报通过） | 1 / 1 |

运行输出中的关键原文（基线两项各出现一次）：

~~~text
AssertionError: 0 == 0 : {"cases_passed": 5, "decisions": {"P01": "EXACT_DEFINITION_MATCH", "P02": "HOLD_RESULT_PROVENANCE", "P03": "HOLD_RESULT_PROVENANCE", "P04": "NOT_APPLICABLE", "P05": "CONDITIONAL_COMPARISON"}, "tokens_present": 7}
~~~

外层测试基线退出 1（默认与优化共 4/6 个子场景符合预期，墙钟 0.691 s），候选退出 0（6/6，0.646 s）。单次耗时只用于重放记录，不支持效率变化结论。未运行代理行为对照、未提供模型用量，不证明科学正确性。

## 2026-12-24：结果血缘状态未识别时暂停

基线 `7d1afe29a1bfa470ef836319437d711125a09ab6` 对两个已知失败状态做排除，但遇到未识别的值时仍可落入比较分支。仓库同版本的跨软件合同「先建字段清单」「最小验证与停止规则」§3–5 要求两侧结果血缘可追溯。本次只将合成验证器改为先核对两侧是否属于该夹具的可用状态，再应用原有判断。不更改合同、原夹具或科学规则。触发范围是字段存在且值为状态字符串或 JSON null；这不验证真实软件状态映射、完整版本血缘或比较定义。状态词表或夹具模式变化时重新验证。

重放：`python -E -B evals/workflow-entry/round25/test_verify_result_provenance.py -v`，CPython 3.12.16、标准库；相同原始合成夹具、规则和测试，临时副本中把新原始行与新增评分分别存放。每种输入运行默认和 `-O` 两种子进程。

| 输入 | 基线判定（两种模式一致） | 候选判定（两种模式一致） |
|---|---|---|
| 原始 5 个案例 | 5/5 | 5/5 |
| 相同的未识别状态 | EXACT_DEFINITION_MATCH | HOLD_RESULT_PROVENANCE |
| 有预先声明的比较，但本地状态为 null | CONDITIONAL_COMPARISON | HOLD_RESULT_PROVENANCE |
| 评分不符、缺合同标记（既有保护） | 均退出非零 | 均退出非零 |

基线两种错误状态的新增案例均与评分不符，脚本退出 1（诊断含 `"synthetic_invalid_state": "EXACT_DEFINITION_MATCH"` 或 `"synthetic_invalid_state": "CONDITIONAL_COMPARISON"`）；候选正确暂停，新增夹具各 6/6，脚本退出 0。外层基线 `FAILED (failures=4)`、退出 1；候选 `OK`、退出 0。符合预期子场景 6/10 → 10/10；单次墙钟 1.131 s / 1.023 s 不支持效率结论。未做独立 agent 行为对照、真实软件比较或科学复核。
