# Offline workflow regression replay — 2026-12-26

From the repository root run:

```bash
python -E -B evals/workflow-entry/run_offline_regressions.py
```

The previous ad hoc `python -E -B -m unittest discover -s evals/workflow-entry -v` exits 0 with only the top-level converter test; it does not enter the non-package Round 22–26 directories. The new entry point explicitly starts seven separate test groups: converters, each of Round 22–26, and the topic-selection gate ledger. Missing and empty groups fail the run. Existing tests, evaluation inputs and scoring are unchanged. This is a maintained subset, not a replacement for historical snapshot checks, optional numerical experiments, Word rendering, or independent model evaluation. Update the explicit group list when the maintained suites are changed.

Source: [Python 3.12.16 unittest documentation, Test Discovery](https://docs.python.org/3.12/library/unittest.html#test-discovery), read discovery options and the Python 3.11 change on regular vs namespace packages. Recheck on interpreter/discovery changes.

## Observed replay

Input snapshot `e3cf5ff34b94a55a6cfc416ad66db23e366a9a1a`: all 35 test/support files were retrieved by commit and matched the tree's blob IDs. Commands ran in an isolated reconstructed directory under CPython 3.12.16, standard library only. Baseline raw summary: `Ran 1 test`, `OK`, exit 0 (3.557 s). New runner group counts: 1, 1, 1, 1, 5, 6, 11; each `OK`, exit 0 (5.140 s). This is expanded execution coverage (1 → 26 unittest tests), not a comparison of pass rates or efficiency. A separate injection of one missing and one empty directory produced `ERROR: missing test directory missing`, `ERROR: no tests found`, `Failed or empty groups: missing, empty`, exit 1. No new model calls, test dependencies, or scientific review.

## 2026-12-26: distinguish skipped from executed groups

At `259ed24e4b3ee701cbc3401e823a4e4c3d3c8e37`, a discovered group consisting entirely of skipped tests exited 0. The runner now tracks top-level tests that start and are not themselves skipped. A skipped subtest does not erase execution of its parent. This leaves ordinary failure and partial-skip behavior unchanged; it does not measure which assertions an executed test reached. Recheck after changing test loading or result reporting.

Replay: `python -E -B evals/workflow-entry/test_run_offline_regressions.py -v`. CPython 3.12.16; independent temporary synthetic test groups, same input and expectations for both runners. Fully executed, mixed run/skip, skipped subtest with an executed parent, and empty groups behaved as expected for both. All-skipped group: baseline exited 0 with `OK (skipped=1)`; candidate exited 1 with `ERROR: no non-skipped tests ran`. Expected outcomes 4/5 → 5/5; outer test 1 → 0 exit code. Single wall-clock samples 0.654 s / 0.506 s do not establish an efficiency change. The revised runner also replayed the existing seven groups (26 tests) against the previously retrieved pinned support files, all OK. This is technical regression only, with no independent agent behavior or scientific evaluation.

## 2026-12-26: run the runner's self-test by default

Baseline `44a9897c0f7e26a8334fce37483176f8165e9714` required a separate command for its all-skipped regression, so the maintained entry point could stay green if that guard disappeared. Add the existing self-test as an explicit group; its harness overrides the group list with a single temporary synthetic group, so it does not recurse. No test inputs or expected outcomes changed.

Run the command above in separately reconstructed directories on CPython 3.12.16 with identical blob-verified baseline support files. For the fault-injection replay only, remove the `if not result.started:` check and its `raise SystemExit` line from both versions:

| Runner | Unmodified guard | Guard removed (synthetic fault injection) |
| --- | --- | --- |
| Baseline | Seven groups, 26 tests; exit 0 | Seven groups, 26 tests; exit 0 |
| Candidate | Eight groups, 27 tests; exit 0 | Other seven groups remained green; self-test surfaced `AssertionError: 0 != 1` for the all-skipped case; entry point exited 1 |

Single concurrent wall-clock samples for the unmodified runs: 5.853 / 6.376 s; not an efficiency benchmark. No model calls, scientific reassessment or Word/figure rendering. Recheck the fault injection if group registration or skip handling changes.

## 2026-12-27: reject conflicting duplicate Round 25 case IDs

Baseline `6b5500c30819632433c6c9cca61d9dea41a6e843` keyed decisions by case ID before comparison with the rubric. A synthetic copy of P01 with unknown local provenance, inserted before the original P01, disappeared from the decision map: the verifier exited 0 and printed `"cases_passed": 5` and `"P01": "EXACT_DEFINITION_MATCH"` despite six input rows. Reject repeated input IDs before comparing decisions; preserve the frozen inputs, rubric and decision rules. This covers duplicate IDs across case rows, not duplicate keys inside raw JSON objects or whether the rubric is scientifically correct.

Source: [Python 3.12.16 language reference, §6.2.7 Dictionary displays](https://docs.python.org/3.12/reference/expressions.html#dictionary-displays), specifically the dictionary-comprehension insertion and duplicate-key behavior. Recheck if case loading or indexing changes.

Replayed `python3 -E -B evals/workflow-entry/run_offline_regressions.py` under CPython 3.12.16 in two isolated trees, with the same new synthetic regression test added to both. Baseline verifier gave the false pass in both default and `-O` modes (outer suite exit 1, two failing subtests). Candidate verifier reported `{"duplicate_ids": ["P01"]}` to stderr, no success stdout, and exited nonzero in both modes; outer suite exit 0. Existing normal, unknown/null provenance, not-applicable fixture, rubric mismatch and missing token checks remained unchanged. The seven other groups passed in both trees. Single concurrent wall times were 3.227 s and 3.238 s; not an efficiency measurement. No model calls or independent scientific review.

## 2026-12-27: detect dropped Round 23 cases

At `f898150915f41fc91d9aa5994b7632eb3344ccf3`, Round 23 only compared rows still present in the fixture. Removing `unseen_vendor_field` from the synthetic case array while keeping the rubric unchanged returned exit 0 with `"cases": 4, "passed": 4, "failures": []`. The verifier now reports rubric IDs missing from the input and exits nonzero. The existing Round 24 fixture check is the repository precedent for this coverage check; recheck if fixtures and rubrics are no longer paired by ID. Frozen cases, rubric, classifier and scientific rules are unchanged. This is a missing-case check, not a duplicate-ID check or independent evaluator.

Run `python3 -E -B evals/workflow-entry/run_offline_regressions.py` in two isolated copies of the same 37 blob-verified support files (CPython 3.12.16), with the same dropped-row subtest added to both. Baseline failed only that subtest with `AssertionError: 0 == 0`; candidate identified `missing_case_ids: ["unseen_vendor_field"]` and the verifier returned nonzero as expected. Normal and absent/null-pipeline subtests and the seven other groups were green on both versions. Outer suite exits 1 and 0, respectively; 28 tests retained. Single concurrent wall samples 3.166 s and 3.155 s are not an efficiency benchmark. No model calls or scientific review.
