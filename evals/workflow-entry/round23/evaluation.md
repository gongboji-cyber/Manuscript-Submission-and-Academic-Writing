# Round 23 evaluation

## Defect and completion condition

Failure evidence: a requested commercial-software workbook exposes 61 columns, while the current engine only partially reproduces them. The candidate workflow froze samples, metrics, preprocessing and versions, but did not prevent same-label fields from being treated as the same measurand or unsupported fields from being described as reproduced.

Complete when a field-level contract separates implementation from semantic comparability; blocks numeric comparison for a same-label/different-aggregation boundary, a non-numeric field and an unseen undefined vendor field; permits an exact case and a declared-condition case without claiming one-to-one equivalence.

## Run

Environment: Python standard library only. Command:

```bash
python -B evals/workflow-entry/round23/verify_cross_software_contract.py
```

Observed on 2026-12-14: exit 0; 5/5 case decisions passed; 7/7 required contract tokens present; no missing token. Shell built-in elapsed time was 0.032 s. `/usr/bin/time` was absent (exit 127), so no package was installed and the run was repeated with the shell built-in timer. The environment did not expose model-token or monetary-call cost.

The raw prompts are in `cases.json`; expected decisions are isolated in `rubric.json`. The five synthetic cases cover normal, same-label boundary, known condition difference, not applicable and unseen/undefined input. No patient data, private workbook value or vendor formula is included.

## Acceptance and boundary

Accept only if all five deterministic decisions match the separate rubric and the contract retains the stop rule against one-to-one/equivalence claims. This checks routing logic, not agent behavior, numerical agreement, vendor correctness or clinical validity. No independent model run or domain-expert review was available in this round; those remain required before scientific use.

## 2026-12-24: unknown local processing pipeline

Baseline `566aadd59b2a40cc519d97906b4b3f1d4830698f`: the synthetic classifier checks required fields only on the source; a missing/null local pipeline falls into the known-difference branch and enables numeric comparison. The repository's [cross-software contract at this baseline](../../../%E6%96%B9%E6%B3%95%E5%AD%A6/%E7%BB%9F%E8%AE%A1%E5%AD%A6%E6%8C%87%E5%AF%BC/references/cross-software-output-contract.md) distinguishes known differences from unknown required processing conditions. The checker now checks both records for missing/null values before comparing them. Neither contract, original fixtures, nor scientific requirements changed. This check covers the synthetic schema's absent/null encoding, not arbitrary textual placeholders, full result provenance, or evidence that a declared condition actually applies. Recheck when the schema, verifier or contract changes.

Replay: `python -E -B evals/workflow-entry/round23/test_verify_cross_software_contract.py -v` (CPython 3.12.16, standard library). Same runner, contract and original fixtures; only temporary copies append the extra case and separate expected routing.

| Scenario | Baseline verifier exit / matched | Candidate verifier exit / matched |
|---|---|---|
| Original normal, boundary, not-applicable and unseen cases | 0 / 5 of 5 | 0 / 5 of 5 |
| Local pipeline omitted | 1 / 5 of 6 | 0 / 6 of 6 |
| Local pipeline explicit null | 1 / 5 of 6 | 0 / 6 of 6 |
| Source pipeline omitted (existing protection) | 0 / 6 of 6 | 0 / 6 of 6 |

Baseline's two failing verifier reports contained `"comparability": "CONDITIONAL_COMPARISON", "numeric_comparison": true` in the actual decision, while the rubric required `HOLD_DEFINITION` and false. Runner verdicts: baseline `FAILED (failures=2)`, exit 1; candidate `OK`, exit 0. Expected scenarios 2/4 → 4/4. Single wall-clock readings 0.474 s / 0.413 s do not establish efficiency. No model calls, blind agent evaluation, software-equivalence test or scientific review.
