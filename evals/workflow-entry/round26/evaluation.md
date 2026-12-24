# Round 26：互相冲突的校正定义门禁

## 缺陷与完成条件

公开合成指令可同时出现“做年龄校正”和“年龄不纳入”。旧规则禁止按结果筛选混杂因素，却未要求先区分以下非等价实现：年龄进入模型但不展示系数、分层/标准化/加权/匹配、完全不控制年龄。代理可能在未确认目标效应和估计器时自行选择解释。

完成条件：

1. 矛盾指令只暂停受影响估计，并给出稳定失败状态；
2. 正常回归调整、明确非回归调整与纯描述任务不被误阻塞；
3. 冻结变量角色、功能形式、分析样本和展示规则；
4. 原始测试输入与评分规则分离；
5. 用公开合成输入证明候选实现有区分力，并保留人工方法学复核边界。

## 依据与实际读取范围

- Vandenbroucke et al., STROBE Explanation and Elaboration, PLoS Medicine 2007, DOI 10.1371/journal.pmed.0040297。2026-12-19 实际读取 item 12(a) 与 16(a)：控制混杂的方法需可复核；调整结果需明确调整变量及其纳入理由；分层与多变量回归是不同路径。
- 该来源支持透明定义和报告，不证明年龄在任一具体研究中必为混杂因素，也不规定只能使用回归。STROBE 或适用扩展、研究设计改变时重查。
- `HOLD_ADJUSTMENT_DEFINITION` 是项目执行保护规则，不冒充 STROBE 原文或科学裁决。

## 同条件回归检查

输入：`cases.json` 四个公开合成原始指令（正常、矛盾、不适用、未见过的明确标准化）；评分规则独立保存在 `rubric.json`。

从包含 Round 26 评测文件的候选分支仓库根目录运行。两份入口取自固定 Git 提交，不使用当前个人安装或上轮的临时目录；浅克隆须先通过已配置的远端取得对应历史对象。

```bash
round26_replay="$(mktemp -d)" &&
git show '59337940c9f8e6b46283a789a31e81ee4d930d89:方法学/统计学指导/SKILL.md' > "$round26_replay/baseline.md" &&
git show '9637eb7e0e77e33615ed1a8f10a68e23622acd2b:方法学/统计学指导/SKILL.md' > "$round26_replay/candidate.md"
```

仅在上面的提取命令成功后运行以下检查。基线退出 1 是预期结果，分开执行，不能用 `&&` 将候选检查接在基线检查之后。

```bash
round26_eval=evals/workflow-entry/round26
python -B "$round26_eval/verify_adjustment_definition.py" \
  --skill "$round26_replay/baseline.md" \
  --cases "$round26_eval/cases.json" --rubric "$round26_eval/rubric.json"
printf 'baseline exit=%s\n' "$?"
python -B "$round26_eval/verify_adjustment_definition.py" \
  --skill "$round26_replay/candidate.md" \
  --cases "$round26_eval/cases.json" --rubric "$round26_eval/rubric.json"
printf 'candidate exit=%s\n' "$?"
```

2026-12-24 重放：旧命令因 `round26_verify/` 不存在退出 2。本地缺少两份历史提交对象，通过 GitHub 按固定提交读取入口文件并核对 Git blob（基线 `958b99f`、候选 `17abe5e`），用仓库内的校验器和同一批合成输入/评分文件复跑，结果分别为 2/8（退出 1）与 8/8（退出 0）。本次没有从本地历史执行上述 `git show` 提取步骤。

环境：Python 3.12.16。基线 `59337940c9f8e6b46283a789a31e81ee4d930d89` 为 2/8（退出 1）；候选 skill commit `9637eb7e0e77e33615ed1a8f10a68e23622acd2b` 为 8/8（退出 0）。静态检查只验证合同存在、原始输入/评分分离和停止规则，不能代替真实代理行为或科学正确性。

### 2026-12-24：案例与评分引用完整性回归

旧校验器只数记录条数：把 A04 的 ID 改成 A01，或把评分引用 A04 改成不存在的 A99，使用候选入口时仍报 8/8（退出 0）。修订仅要求四个唯一、非空的原始案例 ID，以及逐一覆盖四例和 `all` 的评分引用；不改变六项技能文本检查。声明“评分不提供给执行者”并不能证明实际执行隔离。

`python -B evals/workflow-entry/round26/test_verify_adjustment_definition.py -v`，Python 3.12.16，同一测试与夹具分别运行旧、新校验器：旧版 2/4（重复与悬空两项失败，退出 1），新版 4/4（退出 0）。四项明细：原始夹具两版均接受、重复 ID 与悬空引用仅新版拒绝、原始输入混入 expected 字段两版均拒绝。未修改原夹具；原始基线/候选的静态结果仍为 2/8 与 8/8。仅验证夹具结构及引用，不验证真实 agent 行为、执行隔离、科学正确性或效率。

## 最小数值试验

公开合成输入：NumPy 2.3.5，seed 20261219，n=200；`x` 与年龄相关，`y=2*x+0.5*age+noise`。用 `numpy.linalg.lstsq` 比较同一输入：

- 年龄进入模型：x 系数 2.0370838011；
- 年龄进入模型但不展示年龄系数：x 系数仍为 2.0370838011；
- 完全排除年龄：x 系数 4.6904317551；
- 绝对差 2.6533479540；实测 30.946 ms。

这只证明候选解释可产生可区分输出，不证明真实研究应调整年龄，也不评估非线性、交互、测量误差或因果识别。

### 2026-12-24：独立可运行的合成机制检查（不是原试验重放）

历史试验的完整生成脚本未留档，以上数值仅作为历史记录。以下新检查不复用或替代原始数据，用四行确定性合成输入，对比同一模型只隐藏协变量系数、实际移除相关协变量，以及移除正交协变量的反例。

- 实跑脚本：[verify_adjustment_numeric.py](verify_adjustment_numeric.py)，代码提交 `d03b41eb1d5f293fa9308afd0920fe070cfb64e3`，blob `8a4bc11886c0c8fd0950f6a0263ef19a73fe8b62`；从 GitHub 固定提交取回并核对本地 blob。
- 命令（仓库根目录）：`python -B evals/workflow-entry/round26/verify_adjustment_numeric.py`；Python 3.12.16／NumPy 2.3.5，退出 0，3/3 断言成立。
- 实现依据见脚本中的 NumPy 2.3 官方 `lstsq` 参数、秩及返回值说明；设计、输入、求解器或秩判定改变时重查。此处不验证真实协变量选择、代理分流或科学正确性，不比较效率，未测 token/费用。

原始标准输出：

```json
{
  "python": "3.12.16",
  "numpy": "2.3.5",
  "correlated": {
    "full": {
      "intercept": 0.0,
      "x": 2.000000000000001,
      "covariate": 0.5000000000000004
    },
    "same_fit_covariate_hidden": {
      "intercept": 0.0,
      "x": 2.000000000000001
    },
    "covariate_excluded": {
      "intercept": 0.0,
      "x": 2.500000000000001
    },
    "x_difference": 0.5
  },
  "orthogonal": {
    "full": {
      "intercept": 0.0,
      "x": 2.0000000000000004,
      "covariate": 0.5
    },
    "same_fit_covariate_hidden": {
      "intercept": 0.0,
      "x": 2.0000000000000004
    },
    "covariate_excluded": {
      "intercept": 0.0,
      "x": 2.0000000000000004
    },
    "x_difference": 0.0
  },
  "checks": {
    "display_only_invariant": true,
    "correlated_omission_changes_x": true,
    "orthogonal_omission_preserves_x": true
  }
}
```

## 既有回归脚本重放

Round 25 的仓库脚本原先读取不存在的同目录文件 `round25/cross-software-output-contract.md`。在相同 Python 3.12.16 环境直接重放，退出 1，抛出 `FileNotFoundError`；这说明先前的“通过”记录不能证明仓库脚本可独立重放。commit `a0802062507a2383537827ec06945feb3fc0b373` 仅把路径改为实际共享合同 `方法学/统计学指导/references/cross-software-output-contract.md`，不改变判定逻辑。

修复后在候选头部实际重放：

- Round 22：7/7，退出 0；
- Round 23：5/5 案例及 7/7 合同标记，退出 0；
- Round 24：5/5 案例及 8/8 合同标记，退出 0；
- Round 25：5/5 案例及 7/7 合同标记，退出 0。

原始退出码、墙钟时间和结果保存在 `static-verification.json`。这些是确定性脚本回归，不是独立科学复核。

## 版本与限制

候选改动追加到既有 draft PR #3，不合并。未读取患者数据、私人工作簿或私人脚本；未安装依赖。工具未提供 token/货币成本。没有独立科学复核运行能力，因此结果状态为“静态合同通过、科学适用性待人工专家复核”。个人已安装 `guide-research-methods-statistics` 未同步，仓库候选与个人版本仍不一致。

### 2026-12-24：评分项标识不可缺失或冲突

基线 `6010f78a3be824d138b4dd2de48de8146a82ce67` 的 `rubric_separate` 检查声明、案例映射与条数，但不检查评分项自身的 ID；缺失或重复时仍为 true，使逐项评分无法唯一定位。候选要求五个非空字符串 ID 且逐字唯一；未改原评分、案例、技能或数值脚本。依据是同版本 `rubric.json` 中 R1–R5 的独立标识及实际校验源码；更改评分结构、ID 规范或映射时重跑，不以此宣称评测时评分确实不可见。

重放：`python -E -B evals/workflow-entry/round26/test_verify_adjustment_definition.py -v`；CPython 3.12.16、标准库。相同原始夹具与测试，故障只放在临时评分副本中。用空技能隔离静态正文规则，因此子脚本退出 1 是预期，用输出字段判定本轮结果。

- 原夹具、重复案例 ID、未知案例映射、原始输入混入答案字段：两版均符合预期。
- 缺失评分项 ID、重复评分项 ID：基线均报 `rubric_separate=true`，测试原文 `AssertionError: True is not false`；候选均为 false。
- 外层基线 `FAILED (failures=2)`、退出 1，4/6；候选 `OK`、退出 0，6/6。单次墙钟 0.740 s / 0.625 s 不支持效率结论；未做独立 agent 行为或科学复核。
