# 跨软件输出可比合同

适用于把商业软件、开源实现或自编程序的字段逐项对照、复算或迁移。它只控制“哪些字段可比较、允许怎样表述”，不证明算法正确、临床有效或两个软件可互换。

## 先建字段清单

每个请求字段单独一行，至少记录：原字段名与本地字段名、用途、measurand（拟测量量）、单位、靶区/部位/ROI、聚合层级、方法/推导/方程、输入与采集/重建/预处理、分母与缺失规则、软件/模型/版本，以及定义来源的版本、定位和实际读取范围。另列已知差异、允许用途、失败信号和停止规则。标签或单位相同不能代替这些定义。

对依赖分割、人工确认或编辑后重算的字段，还须冻结结果血缘：分析时点、输入与分割版本/哈希、分割确认状态、手工调整记录、调整后重新计算状态、输出生成时点与输出哈希。使用通用审计状态 `AUTO_UNREVIEWED`、`CONFIRMED_UNCHANGED`、`MANUAL_EDITED_RECOMPUTED`、`MANUAL_EDITED_NOT_RECOMPUTED` 或 `UNKNOWN_RESULT_PROVENANCE`；这些状态不是供应商界面标签，实际映射必须有软件记录或操作文档支持。

实现状态与可比状态分开记录：

- `IMPLEMENTED` / `NOT_IMPLEMENTED` / `NOT_APPLICABLE`：本地是否产生该字段；叙述、审计或界面字段不应硬转为数值复算。
- `EXACT_DEFINITION_MATCH`：上述定义与处理条件有证据逐项一致；仍须另做预先定义容差的数值一致性检验，不能直接宣称等价。
- `CONDITIONAL_COMPARISON`：measurand 一致，但存在已知采集、重建、预处理、算法、结果血缘或版本差异；只允许回答预先写明的比较问题，并把差异当作复现条件，不得称一一复现或可互换。
- `HOLD_DEFINITION`：供应商定义、单位、ROI/聚合、推导或必要处理条件未知/冲突；不得进入配对数值一致性分析。
- `HOLD_RESULT_PROVENANCE`：分割确认/编辑/重算状态、输入或输出版本未知，或手工调整后仍引用调整前结果；不得把这些数值作为同版本结果进入一致性分析。

若本地未实现，实施状态优先报告 `NOT_IMPLEMENTED`；若源字段定义或结果血缘也未知，同时保留相应 `HOLD`，不要把多种缺口合并成“结果不一致”。

## 最小验证与停止规则

1. 先核对定义与结果血缘，再核对实现，最后才比较数值。每次只改变一个可区分解释：字段定义、ROI/聚合、输入处理、算法/版本、分割确认/编辑/重算状态或数值实现。
2. 用隔离的合成或获授权输入做最小试验；正常例应能进入比较，至少包含同名同单位但聚合不同的边界例、手工调整后未重算的旧结果例、结果血缘未知例、非数值/不适用例和定义未知的未见字段。
3. 只有 `IMPLEMENTED`、结果血缘可追溯，且状态为 `EXACT_DEFINITION_MATCH` 或已声明比较问题的 `CONDITIONAL_COMPARISON` 才可进入数值比较。相关性不能替代一致性；比较方法、容差和失败判据须在看结果前冻结。
4. 若两份输出的确认或人工编辑状态不同，只有在比较问题预先定义为“人工调整影响”且两边版本均可追溯时，才可作 `CONDITIONAL_COMPARISON`；不得标为精确定义匹配。
5. 任一必需定义未知、实现缺失、版本不可重建、结果血缘未知/过期或最小试验失败时，停止“一一复现、等价、可互换”声明；保留已验证字段和部分产物，列出解除 `HOLD` 所需的文档、授权输入、重新计算或实现。
6. 独立复核者或领域专家确认定义、容差与用途边界。作者自己的脚本 `PASS` 只能证明合同结构和合成分流符合预期，不能认证科学正确。

## 依据、版本与重查

- DICOM PS3.16 2026d，TID 1500/1501 与 TID 300（PDF 页 165–172、125–127）：测量组与测量项显式容纳测量概念、单位、方法、推导、部位、方程、算法识别和参考依据。适用于影像测量语义记录，不代表供应商私有字段自动符合 DICOM。<https://dicom.nema.org/medical/dicom/current/output/pdf/part16.pdf>
- NIST *Metrological Traceability: Frequently Asked Questions and NIST Policy*，读取 §3.2、§5.1.1、§5.1.4、§5.1.7（访问 2026-12-14）：可追溯性属于测量结果；需明确 measurand 和完整测量系统；可追溯不自动保证适用或无错误。这里只借用定义与记录边界，不宣称 NIST 认证。<https://www.nist.gov/metrology/metrological-traceability>
- Sullivan et al., *Quantitative Imaging Biomarkers: A Review of Statistical Methods for Technical Performance Assessment*，2015，读取摘要及 repeatability/reproducibility、bias/agreement/linearity 段：同名指标可能定义不同；软件、算法、扫描仪等条件影响可重复性。适用于定量影像性能评价。<https://pmc.ncbi.nlm.nih.gov/articles/PMC5574197/>
- Bland & Altman, 1986，读取 summary、introduction、inappropriate use of correlation、discussion：高相关不等于两种测量方法一致。适用于同一 measurand 的方法一致性问题，不解决定义不同的字段。<https://www-users.york.ac.uk/~mb55/meas/ba.htm>
- 东软医疗系统股份有限公司《NeuLungCARE-QA 肺部 CT 影像处理软件操作手册》，文件 NPD-CA-1308 Rev.D，软件发布版本 1，修订日期 2023-07-25；本轮实际读取“关于本手册”及 1.5、3.7–3.8、4.3.5–4.3.6.1（PDF 页 2–3、8、13、30–33）。获授权副本显示肺实质百分比依赖用户输入阈值和确认后的分割，肺叶/气道手工调整会触发重新计算。这里只支持冻结结果血缘与输入限制，不公开手册、不反推私有算法，也不把产品说明当临床有效性证据。

当 DICOM、NIST/VIM、QIBA 术语或目标软件版本变化，供应商发布字段字典/算法说明，或比较目的、输入管线、ROI/聚合、单位、算法版本、分割确认/编辑状态或重新计算链发生变化时重查；在此之前不得把旧清单外推到新版本。
