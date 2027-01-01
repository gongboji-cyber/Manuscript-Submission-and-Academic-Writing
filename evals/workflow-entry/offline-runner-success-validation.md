# Offline runner: require a passing test or subtest (2027-01-02)

Baseline: `ce2f9570f2a2f8d751090d8159ce6ec9edc94696` on draft PR #3. Candidate changes only the offline runner, its synthetic unit test, and this log. No research or runtime skill rule changed.

**Acceptance:** report a group as successful only if at least one test or subtest passed and unittest reports no unexpected failures/errors. A mixture of pass and skip or expected failure is permitted; an empty group or a group with no actual pass is not.

Reference: [Python 3.12.16 unittest documentation, TestResult callbacks](https://docs.python.org/3.12/library/unittest.html#unittest.TestResult), read the addSuccess/addSkip/addExpectedFailure/addUnexpectedSuccess/addSubTest entries on 2027-01-02. Recheck callbacks and rerun the fixtures if the supported version or result class changes.

Python 3.12.16. For the direct comparison, run `python -E -B test_exit_contract.py` with the same synthetic fixture harness adjacent to each runner. The harness is the checked-in `test_run_offline_regressions.py` with its diagnostic substring assertion relaxed to the common outer summary (`Failed or empty groups: synthetic`) so the comparison does not depend on wording; fixtures and exit assertions are unchanged. 8/10 baseline and 10/10 candidate. The two baseline failures were false exit 0.

Baseline exit 1:
```text
FF
======================================================================
FAIL: test_execution_coverage (__main__.OfflineRunnerTests.test_execution_coverage) (label='expected failure only')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<scratch>/baseline/test_exit_contract.py", line 48, in test_execution_coverage
    self.assertEqual(result.returncode, expected, result.stderr)
AssertionError: 0 != 1 : test_xfail (test_sample.Example.test_xfail) ... expected failure

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK (expected failures=1)


======================================================================
FAIL: test_execution_coverage (__main__.OfflineRunnerTests.test_execution_coverage) (label='only skipped subtest')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<scratch>/baseline/test_exit_contract.py", line 48, in test_execution_coverage
    self.assertEqual(result.returncode, expected, result.stderr)
AssertionError: 0 != 1 : test_run (test_sample.Example.test_run) ... 
  test_run (test_sample.Example.test_run) (<subtest>) ... skipped 'synthetic'

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK (skipped=1)


----------------------------------------------------------------------
Ran 1 test in 0.607s

FAILED (failures=2)
```

Candidate exit 0:
```text
.
----------------------------------------------------------------------
Ran 1 test in 0.578s

OK
```

Existing suite: `time python -E -B evals/workflow-entry/run_offline_regressions.py`, paired scratch copies of the pinned repository files; the candidate differs only in the runner and self-test. Both exit 0, eight groups and 30 test methods. These single concurrent wall-clock observations are not efficiency estimates. No model calls, independent agent behavior evaluation, or scientific validation.

Baseline:
```text
== evals/workflow-entry (test_run_offline_regressions.py) ==
test_execution_coverage (test_run_offline_regressions.OfflineRunnerTests.test_execution_coverage) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.291s

OK
== evals/workflow-entry (test_replay_converters.py) ==
test_boundary_assertions_stay_enabled (test_replay_converters.ConverterReplay.test_boundary_assertions_stay_enabled) ... ok
test_duplicate_cli_failure_must_report_duplicate_id (test_replay_converters.ConverterReplay.test_duplicate_cli_failure_must_report_duplicate_id) ... ok

----------------------------------------------------------------------
Ran 2 tests in 3.418s

OK
== evals/workflow-entry/round22 (test_*.py) ==
test_replay (test_verify_threshold_boundary.FixtureBinding.test_replay) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.081s

OK
== evals/workflow-entry/round23 (test_*.py) ==
test_replay (test_verify_cross_software_contract.UnknownPipelineReplay.test_replay) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.153s

OK
== evals/workflow-entry/round24 (test_*.py) ==
test_replay (test_verify_domain_policy.CoverageReplay.test_replay) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.089s

OK
== evals/workflow-entry/round25 (test_*.py) ==
test_contract_token_missing (test_verify_result_provenance.ProvenanceReplay.test_contract_token_missing) ... ok
test_duplicate_case_id_cannot_hide_a_conflicting_row (test_verify_result_provenance.ProvenanceReplay.test_duplicate_case_id_cannot_hide_a_conflicting_row) ... ok
test_empty_fixture_is_not_a_successful_replay (test_verify_result_provenance.ProvenanceReplay.test_empty_fixture_is_not_a_successful_replay) ... ok
test_null_state_holds_despite_named_comparison (test_verify_result_provenance.ProvenanceReplay.test_null_state_holds_despite_named_comparison) ... ok
test_original (test_verify_result_provenance.ProvenanceReplay.test_original) ... ok
test_rubric_mismatch (test_verify_result_provenance.ProvenanceReplay.test_rubric_mismatch) ... ok
test_unrecognized_matching_states_hold (test_verify_result_provenance.ProvenanceReplay.test_unrecognized_matching_states_hold) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.701s

OK
== evals/workflow-entry/round26 (test_*.py) ==
test_missing_rubric_criterion_id (test_verify_adjustment_definition.FixtureIntegrityTests.test_missing_rubric_criterion_id) ... ok
test_raw_prompt_has_expected_answer_field (test_verify_adjustment_definition.FixtureIntegrityTests.test_raw_prompt_has_expected_answer_field) ... ok
test_repeated_case_id (test_verify_adjustment_definition.FixtureIntegrityTests.test_repeated_case_id) ... ok
test_repeated_rubric_criterion_id (test_verify_adjustment_definition.FixtureIntegrityTests.test_repeated_rubric_criterion_id) ... ok
test_rubric_points_to_unknown_case (test_verify_adjustment_definition.FixtureIntegrityTests.test_rubric_points_to_unknown_case) ... ok
test_untouched_fixtures (test_verify_adjustment_definition.FixtureIntegrityTests.test_untouched_fixtures) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.158s

OK
== research-topic-selection/tests (test_validate_gate_ledger.py) ==
test_access_hold_is_not_scientific_stop (test_validate_gate_ledger.GateLedgerTests.test_access_hold_is_not_scientific_stop) ... ok
test_csv_cli_rejects_ambiguous_columns (test_validate_gate_ledger.GateLedgerTests.test_csv_cli_rejects_ambiguous_columns) ... ok
test_false_go_on_unread_competitor (test_validate_gate_ledger.GateLedgerTests.test_false_go_on_unread_competitor) ... ok
test_false_go_when_missing_independent_data (test_validate_gate_ledger.GateLedgerTests.test_false_go_when_missing_independent_data) ... ok
test_false_stop_based_on_title_similarity (test_validate_gate_ledger.GateLedgerTests.test_false_stop_based_on_title_similarity) ... ok
test_full_study_requires_actual_pilot (test_validate_gate_ledger.GateLedgerTests.test_full_study_requires_actual_pilot) ... ok
test_missing_gate_or_conflicting_decisions (test_validate_gate_ledger.GateLedgerTests.test_missing_gate_or_conflicting_decisions) ... ok
test_positive_pilot_and_hold_and_evidenced_stop (test_validate_gate_ledger.GateLedgerTests.test_positive_pilot_and_hold_and_evidenced_stop) ... ok
test_stop_without_failed_gate (test_validate_gate_ledger.GateLedgerTests.test_stop_without_failed_gate) ... ok
test_unsubstantiated_pass (test_validate_gate_ledger.GateLedgerTests.test_unsubstantiated_pass) ... ok
test_valid_full_study_positive_control (test_validate_gate_ledger.GateLedgerTests.test_valid_full_study_positive_control) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.099s

OK

real	0m5.385s
user	0m4.355s
sys	0m1.043s
```

Candidate:
```text
== evals/workflow-entry (test_run_offline_regressions.py) ==
test_execution_coverage (test_run_offline_regressions.OfflineRunnerTests.test_execution_coverage) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.580s

OK
== evals/workflow-entry (test_replay_converters.py) ==
test_boundary_assertions_stay_enabled (test_replay_converters.ConverterReplay.test_boundary_assertions_stay_enabled) ... ok
test_duplicate_cli_failure_must_report_duplicate_id (test_replay_converters.ConverterReplay.test_duplicate_cli_failure_must_report_duplicate_id) ... ok

----------------------------------------------------------------------
Ran 2 tests in 3.454s

OK
== evals/workflow-entry/round22 (test_*.py) ==
test_replay (test_verify_threshold_boundary.FixtureBinding.test_replay) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.084s

OK
== evals/workflow-entry/round23 (test_*.py) ==
test_replay (test_verify_cross_software_contract.UnknownPipelineReplay.test_replay) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.145s

OK
== evals/workflow-entry/round24 (test_*.py) ==
test_replay (test_verify_domain_policy.CoverageReplay.test_replay) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.082s

OK
== evals/workflow-entry/round25 (test_*.py) ==
test_contract_token_missing (test_verify_result_provenance.ProvenanceReplay.test_contract_token_missing) ... ok
test_duplicate_case_id_cannot_hide_a_conflicting_row (test_verify_result_provenance.ProvenanceReplay.test_duplicate_case_id_cannot_hide_a_conflicting_row) ... ok
test_empty_fixture_is_not_a_successful_replay (test_verify_result_provenance.ProvenanceReplay.test_empty_fixture_is_not_a_successful_replay) ... ok
test_null_state_holds_despite_named_comparison (test_verify_result_provenance.ProvenanceReplay.test_null_state_holds_despite_named_comparison) ... ok
test_original (test_verify_result_provenance.ProvenanceReplay.test_original) ... ok
test_rubric_mismatch (test_verify_result_provenance.ProvenanceReplay.test_rubric_mismatch) ... ok
test_unrecognized_matching_states_hold (test_verify_result_provenance.ProvenanceReplay.test_unrecognized_matching_states_hold) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.720s

OK
== evals/workflow-entry/round26 (test_*.py) ==
test_missing_rubric_criterion_id (test_verify_adjustment_definition.FixtureIntegrityTests.test_missing_rubric_criterion_id) ... ok
test_raw_prompt_has_expected_answer_field (test_verify_adjustment_definition.FixtureIntegrityTests.test_raw_prompt_has_expected_answer_field) ... ok
test_repeated_case_id (test_verify_adjustment_definition.FixtureIntegrityTests.test_repeated_case_id) ... ok
test_repeated_rubric_criterion_id (test_verify_adjustment_definition.FixtureIntegrityTests.test_repeated_rubric_criterion_id) ... ok
test_rubric_points_to_unknown_case (test_verify_adjustment_definition.FixtureIntegrityTests.test_rubric_points_to_unknown_case) ... ok
test_untouched_fixtures (test_verify_adjustment_definition.FixtureIntegrityTests.test_untouched_fixtures) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.166s

OK
== research-topic-selection/tests (test_validate_gate_ledger.py) ==
test_access_hold_is_not_scientific_stop (test_validate_gate_ledger.GateLedgerTests.test_access_hold_is_not_scientific_stop) ... ok
test_csv_cli_rejects_ambiguous_columns (test_validate_gate_ledger.GateLedgerTests.test_csv_cli_rejects_ambiguous_columns) ... ok
test_false_go_on_unread_competitor (test_validate_gate_ledger.GateLedgerTests.test_false_go_on_unread_competitor) ... ok
test_false_go_when_missing_independent_data (test_validate_gate_ledger.GateLedgerTests.test_false_go_when_missing_independent_data) ... ok
test_false_stop_based_on_title_similarity (test_validate_gate_ledger.GateLedgerTests.test_false_stop_based_on_title_similarity) ... ok
test_full_study_requires_actual_pilot (test_validate_gate_ledger.GateLedgerTests.test_full_study_requires_actual_pilot) ... ok
test_missing_gate_or_conflicting_decisions (test_validate_gate_ledger.GateLedgerTests.test_missing_gate_or_conflicting_decisions) ... ok
test_positive_pilot_and_hold_and_evidenced_stop (test_validate_gate_ledger.GateLedgerTests.test_positive_pilot_and_hold_and_evidenced_stop) ... ok
test_stop_without_failed_gate (test_validate_gate_ledger.GateLedgerTests.test_stop_without_failed_gate) ... ok
test_unsubstantiated_pass (test_validate_gate_ledger.GateLedgerTests.test_unsubstantiated_pass) ... ok
test_valid_full_study_positive_control (test_validate_gate_ledger.GateLedgerTests.test_valid_full_study_positive_control) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.097s

OK

real	0m5.718s
user	0m4.591s
sys	0m1.141s
```
