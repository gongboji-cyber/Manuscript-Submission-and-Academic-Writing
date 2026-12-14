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
