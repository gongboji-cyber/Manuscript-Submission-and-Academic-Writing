# Round 24 evaluation

## Defect and acceptance rule

An authorized QCT validation run showed that RAW, CLAMP, EXCLUDE and bounded-source handling can produce different lower-tail statistics on the same CT input. The prior contract named truncation and preprocessing but only required threshold-point regression; it did not require a named domain policy, padding handling, pre/post boundary counts, denominator changes or a stop state for an unknown vendor policy.

Accept the candidate only if it: (1) preserves a read-only raw-derived record; (2) separates padding, value transformation, measurement domain and scientific analysis policy; (3) reports affected counts and denominators; (4) blocks inference of a vendor policy from numerical resemblance; and (5) routes an unknown policy to `HOLD_DOMAIN_POLICY` while retaining named sensitivity analyses.

Pre-change blob `e9bb35497cc24c7179be0625994fde57b07ba4f2` contained 0/8 frozen domain-policy tokens; this is a narrow static baseline, not an agent-behavior score.

## Frozen run

Raw synthetic inputs are in `cases.json`; decisions are isolated in `rubric.json`. The cases cover in-domain normal input, CLAMP and EXCLUDE boundary policies, a non-applicable narrative field and an unseen unknown policy. No case identifier, patient value, external workbook value or private formula is included.

```bash
python -B evals/workflow-entry/round24/verify_domain_policy.py
```

Observed on 2026-12-14: exit 0; 5/5 case decisions passed; 8/8 required contract tokens present; shell built-in elapsed time 0.055 s. The environment did not expose model-token, monetary-call or comparable agent-run cost.

This deterministic check validates contract presence and synthetic routing only. It does not establish a universal HU lower bound, identify a vendor algorithm, reproduce clinical Perc15, compare agent behavior or certify scientific validity. An independent imaging-methods reviewer must decide the admissible domain and primary policy for each intended use.
