# Gate ledger CSV shape regression — 2026-12-25

Baseline: `31476872a23da042f4cd15304fca0d223a352d5f` (validator source identical to `main@5ea8e12a9f7aa40463f9215e2cc133d5bd5a6715`). The CLI previously checked only required-column presence. Duplicate headers and extra cells could report success; a truncated row could raise `AttributeError`. At the CSV boundary, require unique column names and the same number of cells as the header, before testing decision logic. Existing named optional columns and explicitly blank cells are not rejected by this shape check; scientific rules and the shipped synthetic ledger are unchanged.

Source: [CPython 3.12.16 csv documentation, DictReader](https://docs.python.org/3.12/library/csv.html#csv.DictReader), read the signature and fieldname/restkey/restval behavior. Extra and missing cells use the default `None` sentinel in different positions. Recheck when the parser, reader options, or ledger schema changes.

Replay: `python -E -B -m unittest discover -s research-topic-selection/tests -v`. Same CPython 3.12.16 standard library, test suite and public synthetic example; CSV mutations only in temporary copies. The baseline and candidate each ran ten existing policy tests and four CSV subcases.

| CSV input | Baseline CLI | Candidate CLI |
|---|---|---|
| Original 18 rows / 3 topics | 0, PASS | 0, PASS |
| Duplicate status header | 0, PASS | 2, duplicate-column error |
| Unlabelled extra cell | 0, PASS | 2, row-width error |
| Truncated row | 1, traceback | 2, row-width error |

Baseline raw excerpts: `PASS 18 gate rows / 3 topics` for duplicate/extra; `AttributeError: 'NoneType' object has no attribute 'strip'` for the truncated row; suite `FAILED (failures=3)`, exit 1. Candidate suite `Ran 11 tests`, `OK`, exit 0. Expected outcomes: CSV 1/4 → 4/4; existing decision tests 10/10 in both. One wall-clock measurement per suite (0.485 s and 0.362 s) is not an efficiency comparison. No independent agent run, external-source validation, or scientific adjudication was performed.
