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
