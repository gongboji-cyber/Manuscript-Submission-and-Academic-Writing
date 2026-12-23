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

## 最小数值试验

公开合成输入：NumPy 2.3.5，seed 20261219，n=200；`x` 与年龄相关，`y=2*x+0.5*age+noise`。用 `numpy.linalg.lstsq` 比较同一输入：

- 年龄进入模型：x 系数 2.0370838011；
- 年龄进入模型但不展示年龄系数：x 系数仍为 2.0370838011；
- 完全排除年龄：x 系数 4.6904317551；
- 绝对差 2.6533479540；实测 30.946 ms。

这只证明候选解释可产生可区分输出，不证明真实研究应调整年龄，也不评估非线性、交互、测量误差或因果识别。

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
