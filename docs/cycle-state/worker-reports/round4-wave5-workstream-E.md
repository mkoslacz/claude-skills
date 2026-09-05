*plumbrule v12.0.1*

# Workstream report — round 4, wave 5, Workstream E

Returned verbatim by the delegated Codex runtime (standalone codex-cli 0.153.4, **gpt-5.6-sol at ultra** per `D-09`), run as a daemon-hosted thread through `tools/codex_thread.py` (thread `01a071e0-988a-75a2-b978-cfe8f68dfc30`, `turn/completed` after 2255.6 s, 14,562,254 tokens of which 14,155,904 cached input and 60,846 output). Every figure is a claim the orchestrator re-measured before any card outcome was written; the round's implementation report carries the re-measurement.

```text
```text
Workstream E: the two red modules — complete
Base: 6ff5626000241e16760b433f3d7c848bd5093cf0
Commit: not committed — orchestrator integrates

IMPL-7: OK
  Root cause/Fix: Repaired four false-positive readers: added the missing claim boundary; parsed only the first Installation evidence segment; evaluated report-artifact requirements within their containing conditional sentence; admitted `absent` as a no-baseline value. Also paired the wave-4 `Integration writer` template field with its measurable classification.
  Remaining FAIL lines in tests.test_report_content_contract:
    FAIL: test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit (tests.test_report_content_contract.CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit) (report='docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md')
    FAIL: test_every_post_rule_confirmation_claim_carries_checkable_evidence (tests.test_report_content_contract.ConfirmationEvidenceInReportsTests.test_every_post_rule_confirmation_claim_carries_checkable_evidence) (report='docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md', occurrence=0)
    FAIL: test_the_reading_finds_no_defective_carrier_on_the_current_tree (tests.test_report_content_contract.CostVectorReadingTests.test_the_reading_finds_no_defective_carrier_on_the_current_tree)
    FAIL: test_every_post_boundary_report_states_its_prompt_context_number (tests.test_report_content_contract.CostVectorStatesItsNumberTests.test_every_post_boundary_report_states_its_prompt_context_number) (report='docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md')
    FAIL: test_the_recorded_exception_still_names_a_live_defect (tests.test_report_content_contract.CostVectorStatesItsNumberTests.test_the_recorded_exception_still_names_a_live_defect)
    FAIL: test_every_post_rule_verification_report_has_one_valid_direct_record (tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record) (report='docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md')
    FAIL: test_the_recorded_admission_exception_still_names_a_live_defect (tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_the_recorded_admission_exception_still_names_a_live_defect)
    FAIL: test_the_committed_corpus_is_scoped_at_the_rule_commit (tests.test_report_content_contract.InstallationEvidenceFieldTests.test_the_committed_corpus_is_scoped_at_the_rule_commit)
    FAIL: test_every_post_rule_report_names_the_model_its_tier_resolved_to (tests.test_report_content_contract.NamedModelInReportsTests.test_every_post_rule_report_names_the_model_its_tier_resolved_to) (report='docs/impl-guides/merged-operator-findings-20260904-1913-1952-impl-guide-20260904-1955-impl-report-20260904-2020.md')
    FAIL: test_every_post_rule_report_names_the_model_its_tier_resolved_to (tests.test_report_content_contract.NamedModelInReportsTests.test_every_post_rule_report_names_the_model_its_tier_resolved_to) (report='docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md')
    FAIL: test_the_recorded_exception_still_names_a_live_defect (tests.test_report_content_contract.NamedModelInReportsTests.test_the_recorded_exception_still_names_a_live_defect)
    FAIL: test_the_committed_corpus_is_scoped_at_the_rule_commit (tests.test_report_content_contract.ProbeRowPerDodNamedProbeTests.test_the_committed_corpus_is_scoped_at_the_rule_commit)
    FAIL: test_each_role_has_a_nonvacuous_clean_post_rule_corpus (tests.test_report_content_contract.ProducedReportSectionContractTests.test_each_role_has_a_nonvacuous_clean_post_rule_corpus) (role='verification')
    FAIL: test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets (tests.test_report_content_contract.ProducedReportSectionContractTests.test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets) (role='verification')
  DoD: 6/6 at residual-family level | Tests: 4 new | Files: tests/test_report_content_contract.py

IMPL-8: OK
  Root cause/Fix: Recurrence now counts executed attempts with recorded outcomes; paperwork spinning is a separate sixth gate; ratification holds until the attempted count increases. Continuous mode keeps non-convergence as `stops` and paperwork as `defers`.
  the ≥9-char trim you chose in goal-loop.md: removed `binarną pętlę ` (15 characters); filled fence is 3994/4000.
  DoD: 9/9 | Tests: 2 new | Files: impl-guide/SKILL.md, review-cycle/SKILL.md, references/continuous-mode.md, references/goal-loop.md, guide-me/SKILL.md, tests/test_report_content_contract.py, tests/test_continuous_mode_contract.py, tests/test_goal_loop_contract.py
  Reading re-run: {'counts_a_round_that_declined_to_card': False, 'defines_attempted': True, 'ratification_clears_it': True, 'paperwork_has_its_own_gate': True, 'control_section_found': True}

Summary: 2 implemented, 0 failed | Tests: +6 new
Gates:
  unittest: exit 1 — Ran 522 tests in 303.395s; 14 immutable-artifact FAIL records, 1 skipped; …0424.md remains exactly 2
  skill_payload_budget.py: exit 0 — 31 skills, total 553670 B
  ruff format --check: exit 0 — 207 files formatted
  ruff check: exit 0 — all checks passed
  mypy: exit 0 — 22 source files
  context_budget_rerecord.py check: exit 1 as expected — mandatory_path_bytes 688063→690267; distinct_bytes 332844→335048
  left to integration: context-budget re-record, whole-tree run, wave gate, commit, independent verification

Changed paths:
  guide-me/SKILL.md
  impl-guide/SKILL.md
  references/continuous-mode.md
  references/goal-loop.md
  review-cycle/SKILL.md
  tests/test_continuous_mode_contract.py
  tests/test_goal_loop_contract.py
  tests/test_report_content_contract.py

Terminal state: complete
Workspace closeout: HEAD unchanged; exactly eight owned files modified and unstaged; no commit or untracked files; diff check clean; all 18 *_RULE_COMMIT values and every PRE_RULE_*_FLOOR/*_EXCEPTIONS block unchanged.
Deviations:
  - The real conditional requirement begins in the second sentence of a step, so conditionality is checked per containing sentence.
  - Raw unittest output contains 14 FAIL records rather than the brief’s “eight methods”; they map to the enumerated immutable-artifact families, including paired liveness/control tests and duplicate report subtests. They were reported verbatim and not silenced.
  - The source OP-01 regex remains inadmissible as described in the brief; the supplied structural replacement reading was used.
Blocked:
  - Implementation: none.
  - Shared-memory V3 note: not written. The configured vault exists, but the sandbox rejected the required local write with `patch rejected: writing outside of the project; rejected by user approval settings`; `openclaw_memory` is not configured. No Bot/Inbox fallback was created.
```
```
