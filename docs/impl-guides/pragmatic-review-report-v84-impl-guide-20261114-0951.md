# Implementation guide — 16.12.13: the committed-report copy check reads which commits carry a report's blob from object IDs alone and never lazily fetches, so `observe` completes on a blob:none partial clone (pragmatic review v84)

**Toolkit version:** 16.12.12
**Source:** `docs/audits/pragmatic-review-report-v84.md`
**Generated:** 2026-11-14 10:58 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v84-impl-guide-20261114-0951-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v84-impl-guide-20261114-0951.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261114-0951.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the second 16.12.13 package. It covers one source, `docs/audits/pragmatic-review-report-v84.md`, and its one finding, `CR-01` (❌ crit.). Mateusz answered on 2026-11-14 "Hold 16.12.13 and bundle v84": v84 is delivered in its own package, under its own parent cycle, and released together with the v83 package as one 16.12.13. He also accepted v84 Q2, the stricter merge rule. `## Triage notes` lists both answers and where they are recorded.

The package stamp `0951` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote this guide on 2026-11-14 from 09:55 CET.

The severity filter is `low`, the floor the coordinator set for this package. `CR-01` clears it and gets one card: IMPL-1 plans v84 `CR-01`.

`python3 references/finding_guard.py open --root .` at the planning base lists 57 refs of 1,752 findings. v84 is not committed at the planning base, so `CR-01` is not among them; the coordinator commits the report before this package. None of the 57 is a recurrence of the subject. Each ref's own finding row and expected-effects row were matched, case-insensitively, against the subject's keywords (`measure/recurrence.py` below): `find-object`, `remerge`, `lazy`, `partial clone`, `partial-clone`, `blob:none`, `promisor`, `no_lazy_fetch`, `committed_report_errors`, `committedreport`, `committed-report`, `committed report`, `copy check`, `_identity_git`, `_commit_list`, `rewrite, copy or move`, `occurs outside`, `worker_terminal_record` and `fetch`. Two rows matched, both on `worker_terminal_record` alone, and neither is on this subject:
- `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04` measures the wave gate's `collect_receipts` over a sequential re-delivery;
- `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08` names a round that never invoked the wave gate.

Before it became a card, the subject's lineage was walked through `git log -S` on the copy check's strings in `tools/worker_terminal_record.py`, and through every finding row in `docs/audits/` and `docs/impl-guides/` that names the mechanism. The subject is the committed-report copy check's whole-history walk and the Git environment its identity reads run in. No subject cycle was attempted, so the convergence gate does not fire. Every earlier change on the subject changed `tools/` and `tests/`, so no cycle was a paperwork cycle and the paperwork gate does not fire either:
- `5cae18e9` (2026-09-29) built `CommittedReport`, `committed_report_errors`, `_identity_git`, `_commit_list` and the `--find-object` copy walk. It was a direct repair recorded in `docs/diagnostics/20260929-1100-portable-admission-provenance-codex-tier-calibration.md`; no guide card planned it and no lifecycle artifact cites that record. Not attempted.
- `8ec4376c` (2026-09-29) added `--diff-merges=remerge` after the record's confirmatory re-run found that a copy of a report a merge commit itself created was accepted. Same record, no card. Not attempted.
- `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-01` (2026-08-17) closed the lazy-fetch and hook classes for `references/finding_guard.py`'s own Git calls. It was verified by `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`: converged, and it never named `tools/worker_terminal_record.py`. It is the precedent IMPL-1 follows, not an attempt on this reader.
- `docs/audits/tests-review-report-v2.md` (2026-10-04) records, under "Out of scope, routed elsewhere", that `validate_record` given a `CommittedReport` costs about 1.6 s per committed verification report. It is an observation without a finding identity, about speed, not fetching. Not attempted.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". IMPL-1's Definition of Done therefore ends in a production effect: v84 `CR-01`'s own reading builds a tiny `blob:none` partial clone, runs the real reader on an untouched report, and prints the blobs fetched and the refusals. It prints `6 []` at the planning base and `0 []` with the planned bytes. The reading reads no consumer repository, so the final close runs it in its own clean clone (`## Execution plan`). The consumer's own `observe` rerun after the release is the consumer's act (`## Open at planning`).

IMPL-1's four new tests each fail against the planning base, so reverting the fix turns them red.

Planning base and evidence:
- The planning base is `846f7a751f2eab60d1566655f3b1e06267e1c07b`, the v84 review's own commit. Every planning reading ran there, in shared clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/v84plan/`:
  - `clone` is the staged-gate clone, left in place.
  - `probe` is a second clone of the same base. Its working tree holds the planned bytes: `git diff --numstat` there reads `141 0 tests/test_worker_terminal_record.py` and `72 14 tools/worker_terminal_record.py`. That diff is saved as `measure/planned.diff`, SHA-256 `7b95eb5954aa317044825fe5356360039aec8eae832e749f69dc0b3e8e590fbb`, and `git apply --check` exits 0 for it at the planning base. It is planning evidence, not a deliverable.
  - The planning scripts are under `measure/`, and each states in its docstring what it measures: `parity.py` (SHA-256 `8e5082c47edee0f6dc65fc6cde4b5d3192a85269fd92534765219d89cd571ce2`), `shapes.py` (`8a40472b52ca7d4f7d72a80f11e20549e92cf20dbee2298de0533bae5688d3c5`), `octopus.py` (`39098faefcba1115e869abb9cd5f7bdc66296e9c965851a3d513cbc8ca9008c7`), `treeless.py` (`eeaa26d5cdd1aa18d50dcaa6535c49503f4f6f3bfd55dcf80b7cddb6d942b04f`), `e2e.py` (`a6dd63f36218b01652906a651ea24932e5a77cd3267689cfe044e58018c7091b`), `whoreads.py` (`834454e020ec249066b6f05653ed8567ac6882af379774154cc79a4461e160db`), `sweeps.py` (`9b9fae6708d45c8bb28b450ef9cbeb5a43303c75291dd0210cfb5f75bc901079`) and `recurrence.py` (`13bf8a8fe57c3ec5d59fc48b9ceb83bf093f5675af1f0f08d8cf9f72fce2728b`). `measure/readhow.sh` (`1d5498473e15d8552012378ec1c0c883064e05638672ec9a311bbc0d7f729fdf`) holds the source cell's command, extracted from the report's table, not retyped. IMPL-1 records each reading they gave.
  - The toolkit read `16.12.12` from `version.txt`, and that is the version recorded above.
- The reviewer's tree is the planning base: v84's `Review moment` names `846f7a75`.
- The prototype is evidence for planning, not a deliverable. It is `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/v84/fix.patch`, SHA-256 `a2f36e4b61cc46d06aa08b5458c2b8f3735a6de64e7b4bbbaaf1b8a853aafefa`, with `tools/worker_terminal_record.py` +77/−14 and `tests/test_worker_terminal_record.py` +57/−0. `git apply --check` exits 0 for it at the planning base. Beside it are `test.log` (SHA-256 `76c61494c07688322424af82d90b47691d5912d7554c00c552924a62c61089eb`) and `gate.log` (`3c833f906384fab15f750727c7a79f602146eed549e01596560aefe2a452520e`). The card keeps the prototype's object-ID walk, its `GIT_NO_LAZY_FETCH` environment and its test, and changes what `## Triage notes` lists.
- The whole-tree baseline is the 16.12.13 round-1 close-round gate, `Ran 6000 tests in 4675.9s across 124 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `d3da2e487d11a99aba45a64dedc8db69f04457f5`, as the coordinator's brief records it. `~/.local/state/plumbrule/gate-timings.jsonl` holds two runs at that commit; the later one has 124 module rows, 6,000 tests in all, none exiting non-zero.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured d3da2e487d11a99aba45a64dedc8db69f04457f5 --head 846f7a751f2eab60d1566655f3b1e06267e1c07b` exits 1 with `"reusable": false` and 7 changed gate inputs: `tools/tier_honouring.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, the round-2 guide `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261114-0732.md`, the G-230 register and two ledger files. So no run is reused. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- Mateusz, AskUserQuestion, 2026-11-14: "Hold 16.12.13 and bundle v84". v84 `CR-01` is delivered as its own package, this guide under `docs/impl-guides/review-cycle-delivery-20261114-0951.md`, and 16.12.13 is released once, after both the v83 package and this one are verified.
- Mateusz, AskUserQuestion, 2026-11-14, v84 Q2: "Accept (Recommended)". The merge rule may count a merge whose clean textual auto-merge produces exactly the report's bytes on a path neither parent held, which `remerge` did not count. That case fails closed.
- The coordinator records both answers as a decision-register row before it commits this package. The row does not exist at the planning base, so this guide quotes the answers and cites no row (`## Open at planning`).
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

The source's operator questions, and what answers each:
- v84 Q1 is the first answer above: the full route, one card, in its own package, released with the v83 package as one 16.12.13.
- v84 Q2 is the second answer above.
- v84 Q3 stays open. Whether the consumer reclaims its `.git/objects/pack` is the consumer's act on its own repository, and this guide changes nothing in the consumer.
- v84 Q4 stays open. The bounded observations of v84's brief question 3 (a) to (c) carry no finding identity, and this guide cards none of them.

Choices the source left to the planner, taken here and not operator decisions:
- **The merge rule reads `--diff-merges=combined`, not `--diff-merges=separate`.** Both give one answer per blob, and they are the same answer; `combined` only prints less. `separate` prints every merge's whole diff against each parent, so a history with one merge per merge request repeats each request's changes and every parent's drift since its fork, and the parse holds the whole output in memory. `combined` prints only the paths that differ from every parent, which is exactly where the rule looks. Measured at the planning base with `measure/parity.py`, from `measure/`, against the `probe` clone: over all 2,688 distinct blobs of the planning base's tree, the prototype's `separate` rule and the planned `combined` rule count the same commits for every blob (`blobs where separate != combined: 0`). The walk printed 3,043,678 bytes under `separate` and 2,619,523 under `combined` over this repository's 3,500 commits and 16 merges, and one merge's own share fell from 1,146 NUL-separated tokens to 8. On a synthetic history with every merge shape below (`measure/shapes.py`), the two rules again agree on every blob.
- **What changes against the stock walk, measured.** Over the same 2,688 blobs, stock `remerge --find-object` and the planned rule differ for 3 blobs, all at merge `24cbb6935ac7a092a5bdbd0c66b8742b4ff9a4ba` ("merge: bring hotfix 16.3.2 into the delegation, readiness and cost cycle"): `tools/terminal_recovery.py`, `tools/codex_thread.py` and `tests/test_codex_thread.py`, each a clean textual auto-merge of two parent versions that the planned rule counts and `remerge` does not. That is v84 Q2's accepted case. No lifecycle report's blob differs, so the answer for every committed report at the planning base is unchanged. `measure/e2e.py` reads nine committed reports through the real reader, the eight v84 names plus `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md`, and stock and planned both return `('846f7a751f…', [])` for each.
- **Octopus merges, a correction of the source.** `--diff-merges=remerge` skips octopus merges and prints `diff: warning: Skipping remerge-diff for octopus merges.` into its standard output. Stock `_commit_list` splits that line into words and reads them as commit IDs, so stock refuses every untouched report whose history holds an octopus merge with the copy refusal. `measure/octopus.py` shows it: a report committed after one 4-parent octopus merge reads `['docs/report.md: its blob occurs outside the commit that added it (a rewrite, copy or move)']` through the planning base's module and `[]` through the planned one. The planned rule counts a blob an octopus merge creates and none it carries in (`measure/shapes.py`), as the claim's own docstring states. v84 says the fix "adds no admission"; it does add this one class, and for this class the stock refusal was a parse defect, not a guarantee. This repository's 16 merges hold no octopus merge, so nothing here moves. IMPL-1's octopus test pins both halves.
- **The named refusal uses the source's wording.** v84's Proposed subtraction names `the history of <C> is not readable here without fetching`. The prototype appended "(a partial clone missing a tree or commit)". IMPL-1 uses the source's wording with the `{path}: ` prefix every other refusal of `committed_report_errors` carries, because the same refusal also covers a history missing a tree object for any other reason, which IMPL-1's third new test builds.
- **Three tests beyond the prototype's.** The prototype's test pins one of v84's three claims: a `blob:none` clone fetches nothing. The other two, and the planned parse's N-parent branch, had no test:
  - `GIT_NO_LAZY_FETCH=1` on `_identity_git`: in a treeless (`--filter=tree:0`) partial clone the planned reader refuses and fetches nothing, where the planning base fetches the trees and admits (`measure/treeless.py`: `tree:0 missing before 6 fetched 0` planned, `fetched 6` stock). With the object-ID walk kept and the environment removed, the test fails, so it is what holds the environment in place.
  - The named refusal: a history missing one tree object outside the report's directory refuses by name, where the planning base returns the copy refusal.
  - Octopus merges, above.
- **Tier.** IMPL-1 is `standard`.
  - It is not `economy`. The copy check decides, for every reader of committed history, whether a writer head is re-read or only recorded. The new parse must keep that answer for merge shapes the tests and the parity measurement enumerate, and its new tests must pass the whole-tree censuses that parse every test module. That is cross-module judgment.
  - Under X-10, `economy` and `standard` both run on Codex Luna at its strongest accepted effort, so this choice changes no launch.
  - It is not `high`. No card on this subject recorded `failed` or `partial`, and one reader's walk is no contract rewrite across modules. ❌ severity selects no tier.
- **One agent, one wave.** IMPL-1 is the only card, and its two files are one component.
- **The four wave relations, derived.** With one card, no pair exists for relations 1, 2 and 4. For relation 3, no value recorded elsewhere moves:
  - the context-budget one-liner, in its list form, prints `[]` for both Scope files;
  - with the planned bytes in the `probe` clone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`;
  - `python3 tools/skill_payload_budget.py` prints exactly the planning base's output there (`diff` exits 0);
  - no fixture pins the size or digest of either Scope file. `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` names both paths only inside committed guides' defect texts.
- **Scope floor, derived.** The source's Location cell names `tools/worker_terminal_record.py` and the test home `tests/test_worker_terminal_record.py`. Its Area cell is the number 8, which names no path. `git grep -l -e 'worker_terminal_record\.py' -- 'tests/*.py'` finds either path in seven more modules, and none asserts the module's bytes, so none joins the Scope:
  - `tests/test_wave_driver.py` and `tests/test_wave_driver_2.py` assert the tool name in recorded argv;
  - `tests/test_runtime_execution_contract.py`, `tests/test_continuous_mode_contract.py` and `tests/test_round_evidence.py` assert text that names the path or one of its test classes;
  - `tests/test_falsifiable_card_contract.py` carries the path inside a fixture string;
  - `tests/test_report_content_contract_2.py` names the test module in a docstring.
  Other modules import names, not paths. `tests/test_protected_runtime_record.py` imports `PrunedWriterHistory` and `WriterHistory` from the test module, and `tests/test_report_content_contract_2.py` imports `PrunedWriterHistory`, `live_wave_gate_field_sweep`, `wave_gate_field_ceiling` and `wave_gate_field_ceiling_failures` from it. The tools and tests that import from `tools/worker_terminal_record.py` take `CommittedReport`, `committed_report_errors`, `collect_receipts`, `validate_writer_provenance`, `git_changed_paths`, `parse_changed_paths`, `lifecycle_record`, `lifecycle_apart`, `validate_harness_constraint`, `HarnessConstraintError`, `WorkerReceiptError`, `FULL_SHA`, `INTEGRATION_BOUNDARY`, `canonical_json`, `clear_writer_provenance_cache` and `_READ_MEMO`. IMPL-1 renames and removes none of them, and none of them patches `_identity_git`, `_commit_list` or `_git_bytes`.
- **Whole-tree readers, measured.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So the classes that read IMPL-1's two files were measured in the `probe` clone with the planned bytes, with `measure/whoreads.py`. Each candidate test ran under an audit hook that records every `open` of either file after the test's modules are imported, and every copy walk run over this checkout's own history. Class fixtures were attributed to themselves. A read made by a child process is not observed, and an import does not count as a read. The candidates are every test whose body enumerates `tools/*.py` or `tests/*.py`, found by `git grep`, plus the classes the 16.12.10 close tripped on. All 46 passed.
  - The source of `tools/worker_terminal_record.py` is read by `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_finding_prefix_census.FindingPrefixCensusTests.test_all_finding_prefix_lists_match_the_guard`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay` and `tests.test_round_evidence.ReceiptRoleCensusTests` (its `setUpClass`).
  - The source of `tests/test_worker_terminal_record.py` is read by `ReceiptRoleCensusTests` again, and by `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
  - `tests.test_round_close.MechanicalReportDraftTests`, the other class the 16.12.10 close tripped on, reads neither file and runs no live copy walk (12 tests, `OK`).
  - One candidate runs the copy walk over this repository's own history: `tests.test_report_content_contract_2.DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` ran 105 live copy walks with the planned bytes and passed. Its neighbour `test_a_committed_report_reads_its_pruned_writers_as_recorded_history` imports `PrunedWriterHistory` from IMPL-1's test module and passed too. The two took 988.8 s together on a loaded host, so they belong to the whole-tree gate, not to a worker. No other candidate ran a live copy walk.
- **Corpus sweep, derived.** The census covered the `corpus-sweep` declarations in the eleven reader modules `GATE_COMMANDS` runs, at the planning base (`measure/sweeps.py`, from the `clone`). One sweep's subject holds a Scope file: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, which reads `tracked_records("tests/*.py")`. A second, `tests.test_report_content_contract_2.LiveWaveGateFieldTests.test_the_live_post_rule_reports_fit_their_per_report_ceiling`, sweeps live implementation reports and imports its three helpers from IMPL-1's test module, so it runs beside the card's own checks. The other sweeps that name `tools/`, `tests/` or `.py` name one reference file or a fixture string. Neither Scope file is a module a gate command runs as a whole `markdown-*` reader, so IMPL-1 carries no `**Gate reader:**` row.
- **No consumer reading at planning.** This planner's brief forbids touching `/Users/botmateusz/workspaces/szallas-apps-master`. v84's own reading is synthetic and needs no consumer, so it ran as written. The consumer's blocker record (`~/.local/share/plumbrule/delivery-evidence/spacz_web_corp-mr2-review-20261113/blocker-observe-partial-clone.md`) was read as data with `cat`.

Source assumptions carried into the card:
- IMPL-1: Git 2.44 or later honours `GIT_NO_LAZY_FETCH`, and Git 2.31 or later reads `--diff-merges=combined`. This host runs `git version 2.50.1 (Apple Git-155)`. On an older Git the object-ID walk still needs no blob, but the treeless test fails. The suite already relies on the same variable in `tests/test_foreign_repo_gate.py`'s promisor test.

## Open at planning

- The coordinator records Mateusz's two answers of 2026-11-14 as a decision-register row, and commits `docs/audits/pragmatic-review-report-v84.md`, before it commits this package. The report is its own commit: staged beside this guide in the planning clone, the dispatcher refused the set with `staged set mixes lifecycle roles: docs/audits/pragmatic-review-report-v84.md -> source, docs/impl-guides/pragmatic-review-report-v84-impl-guide-20261114-0951.md -> guide-goal-plan`.
- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight, the v83 package's round-2 close-round and its verification included. No commit lands between the wave's cut and its close. The v83 round-2 writer changes `tools/tier_honouring.py`, `tools/report_preflight.py` and `tests/test_report_preflight.py`, none of IMPL-1's files. If a commit changes either Scope file before the wave is prepared, the writer starts from the then-current HEAD and re-runs the card's reading before editing.
- The parent cycle plan `docs/impl-guides/review-cycle-delivery-20261114-0951.md` and this package's live ledger are the coordinator's, written after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. This planning run's environment carries that same session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the agent natively at its tier. The plan below is otherwise unchanged.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- The consumer's continuation is the consumer's act, after the release: install 16.12.13, keep `GIT_NO_LAZY_FETCH=1` exported, and rerun the same `observe --phase outcome … --iter 3 --delivery-round 2` command (v84 brief question 4). No toolkit command runs against the consumer for this package. Whether the consumer reclaims its pack is v84 Q3, open.
- Six modules of the whole-tree gate ran between 1,055 s and 1,463 s at the baseline (`tests.test_asystent_round18_flow_2`, `tests.test_asystent_round16_flow`, `tests.test_round_close_outcome_recovery`, `tests.test_round_close_outcome_recovery_2`, `tests.test_asystent_round18_flow` and `tests.test_report_content_contract_2`), against the 1,800 s module bound. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host and records the timeout beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.13) and `CHANGELOG.md` change at the one 16.12.13 release step, after both packages are verified and `CLAUDE.md`'s readers run.
- This round's own `close-round --final` has no earlier collection, so it runs no `operator-acts` step. It runs IMPL-1's readings in its clean clone, v84 `CR-01`'s own reading among them.
- There is one closing outcome, for the one root.

Outside this guide's scope, and named so their absence is not read as completion:
- the 57 refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of v84: the copy check itself, the path-limited "added exactly once" walk, `round_close._history`, and the `git show` reads of lifecycle artifacts;
- every dropped additive recommendation of v84: memoising the walk per `(root, commit)`, `GIT_NO_LAZY_FETCH=1` on every toolkit Git call reachable from `observe`, `resume` and `launch-outcome`, and refusing a partial clone outright;
- v84 brief question 3's observations (a) to (c), v84 Q4;
- the refusal text of the steps before the copy walk: a treeless clone refuses at `_regular_blob` with `… is not one regular blob at …`, unchanged;
- the consumer's pack and its continuation (v84 Q3 and question 4).

So IMPL-1 changes no file but its two Scope files. In particular it changes none of these: `tools/protected_runtime_record.py`, `tools/round_close.py`, `tools/round_evidence.py`, `references/finding_guard.py`, `tests/test_protected_runtime_record.py`, `tests/test_report_content_contract_2.py`, any `references/` file, any `SKILL.md`, `CLAUDE.md`, anything under `tests/fixtures/`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v84.md#CR-01` | `tools/worker_terminal_record.py` `committed_report_errors` and `_identity_git`, owned by IMPL-1, Agent 1. Their callers inherit the change, and none changes: `tools/protected_runtime_record.py` `_committed_context`, reached from `validate_record` and `validate_record_bytes` with `committed=CommittedReport(...)`; that is built by `tools/round_close.py` `_replay_scoped_outcome` and `_replay_outcome_group` (`_ClosingOutcomeReplay.replay` ← `resume_machine` ← `_validate_observation_targets` ← `observe`) and `_guide_links`, by `tools/round_evidence.py`, `tools/durable_projection.py` `project_artifact`, `tools/outcome_measurement_recovery.py` `_admission`, `tools/reader_dependencies.py` `_committed_report` and `tools/reader_adjudications.py` `validate_historical_attestation` | v84 `CR-01` reading, IMPL-1's four new tests and its reading leads | Orchestrator integration owner |

Every leg of the finding is code, from the consumer's `observe` to the one Git walk. One leg is not code: the consumer installing 16.12.13 and rerunning its own `observe`, which is the consumer's act. IMPL-1's Edge cases names it.

## Cards

### IMPL-1: The committed-report copy check reads which commits carry a report's blob from object IDs alone, runs every identity read under `GIT_NO_LAZY_FETCH=1`, and names an unreadable history

**Source:** `docs/audits/pragmatic-review-report-v84.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — the committed-report copy check, one owner of `tools/worker_terminal_record.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6000 tests in 4675.9s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d3da2e487d11a99aba45a64dedc8db69f04457f5`, the 16.12.13 round-1 close-round gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_worker_terminal_record` 50.9 s (70 tests), `tests.test_protected_runtime_record` 38.2 s (79 tests), `tests.test_report_content_contract_2` 1054.6 s (130 tests), `tests.test_round_evidence` 521.4 s (228 tests), `tests.test_finding_guard` 513.2 s (180 tests), `tests.test_lightweight_contract` 92.1 s (132 tests), `tests.test_probe_runner` 54.6 s (169 tests), `tests.test_falsifiable_card_contract` 53.1 s (216 tests), `tests.test_finding_prefix_census` 34.5 s (1 test), `tests.test_gate_reader_scope_contract` 14.7 s (25 tests), `tests.test_version_consistency` 1.7 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/worker_terminal_record.py` `committed_report_errors` proves a reader's claim that its bytes are a report committed unchanged. Its last step asks whether the report's blob occurs in any commit of `C`'s history other than the one that added it. It answers with `_commit_list(root, "--diff-merges=remerge", "--no-patch", f"--find-object={blob}", commit)`. v84 finds that Git prefetches the blobs of every diff pair whenever a pickaxe option such as `--find-object` is set, and that `remerge` reads every merge's contents too, so in a partial clone the walk downloads every blob in history. v84 quotes the consumer's blocker record: its `.git/objects/pack` grew from 1.2 to 10 GiB and the disk filled twice before the call was killed, so the consumer's `O(3)` observation and terminal ledger are unwritten. `_identity_git` runs these calls without `GIT_NO_LAZY_FETCH`, and with that variable exported the walk exits 128 and the reader reports the misleading copy refusal. The reading below reproduces the fetch on a synthetic clone.

The question needs object IDs only. `CR-01` reads them from one `git log --raw --no-abbrev -z` walk with no pickaxe, runs every identity read under `GIT_NO_LAZY_FETCH=1`, and names an unreadable history. The guarantee stays: a rewrite, copy or move, a merged branch's report, a merge re-adding the path, a root-commit copy and a copy of a blob a merge itself created all read as before. This card reads the merge rule from `--diff-merges=combined` (`## Triage notes`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v84.md#CR-01` — From the toolkit root under measurement: `python3 -c "import os,shutil,subprocess as s,sys,tempfile;sys.path.insert(0,'.');from pathlib import Path;from tools.worker_terminal_record import committed_report_errors as e,CommittedReport as C;d=Path(tempfile.mkdtemp());g=lambda *a,c=d/'r':s.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;s.run(['git','init','-q','-b','main',str(d/'r')],check=True);g('config','user.email','t@t');g('config','user.name','t');g('config','uploadpack.allowFilter','true');[((d/'r'/f'f{i}').write_text(f'{i}\n'),g('add','-A'),g('commit','-qm',str(i))) for i in range(5)];(d/'r'/'rep.md').write_text('# r\n');g('add','-A');g('commit','-qm','r');s.run(['git','clone','-q','--no-checkout','--filter=blob:none','file://'+str(d/'r'),str(d/'p')],check=True);os.environ.pop('GIT_NO_LAZY_FETCH',None);m=lambda:sum(l.startswith('?') for l in g('rev-list','--objects','--all','--missing=print',c=d/'p').splitlines());b=m();r=e(d/'p',C('rep.md',b'# r\n'));print(b-m(),r[1]);shutil.rmtree(d)"`. This is an exact structural reading: it runs the real reader and prints an integer and the whole refusal list, with no substring, regex or ordinal match

Value at emission: `6 []` at `846f7a75`, meaning all 6 missing blobs were fetched and the report was admitted. With `fix.patch` applied it prints `0 []` (`test.log`)

The line above is the source cell, verbatim, behind its ref. `close-round --final` runs its command in its clean clone. The first printed value is the key IMPL-1 moves; the second, the refusal list, stays `[]` and guards admission: with only `GIT_NO_LAZY_FETCH=1` added and the stock walk kept, the same reading prints `0 ['rep.md: its blob occurs outside the commit that added it (a rewrite, copy or move)']`. These two leads carry the tests that pin the card, and the final close runs both:

`tests/test_worker_terminal_record.py` — From the repository root run `python3 -m unittest tests.test_worker_terminal_record.CommittedReportIdentityTests`. This is an exact structural reading: the exit status of the class that holds every claim of the copy check, the four new tests included.

`tools/worker_terminal_record.py` — From the repository root run `python3 -m unittest tests.test_protected_runtime_record.CommittedReportAdmissionTests tests.test_report_content_contract_2.LiveWaveGateFieldTests`. This is an exact structural reading: the exit status of the admission reader that consumes the claim, and of the corpus sweep that imports IMPL-1's test module.

Re-run at the planning base `846f7a75`:
- The cell's command, run verbatim from the `clone` through `/bin/sh -c` as `close-round` runs it, prints `6 []`, exit 0, the cell's value at emission.
- The first lead reads `Ran 11 tests`, `OK`: the four new tests do not exist there. With IMPL-1's four new tests over the planning base's `tools/worker_terminal_record.py`, the four read `FAILED (failures=4)` (`measure/stock-new-tests.log`): the `blob:none` test with `AssertionError: 0 != 7`, the treeless test with `AssertionError: '<commit>' is not None`, the unreadable-history test with the copy refusal in place of the named one, and the octopus test with the untouched report refused.
- The second lead reads `Ran 5 tests`, `OK`.

With the planned bytes in the `probe` clone:
- the cell's command prints `0 []`, exit 0;
- the first lead reads `Ran 15 tests`, `OK`, and the whole module `tests.test_worker_terminal_record` reads `Ran 74 tests`, `OK`;
- the second lead reads `Ran 5 tests`, `OK`;
- `measure/parity.py` prints `blobs where separate != combined: 0` and `blobs where stock != combined: 3`, all three at merge `24cbb693`;
- `measure/e2e.py` returns `('846f7a751f…', [])` for each of its nine committed reports, as the planning base's module does;
- mutation 1 reads merges with `--diff-merges=first-parent`. It fails `test_a_report_added_on_a_merged_branch_is_the_report_that_was_added`;
- mutation 2 slices a merge's objects as if every merge had two parents. It fails the octopus test;
- mutation 3 keeps the object-ID walk and drops `GIT_NO_LAZY_FETCH` from `_identity_git`. It fails the treeless test, because the clone then fetches its trees and admits;
- mutation 4 keeps the stock `remerge --find-object` walk and adds only `GIT_NO_LAZY_FETCH`, v84's "3-line subset". The cell prints `0 ['rep.md: its blob occurs outside the commit that added it (a rewrite, copy or move)']`, and the `blob:none` test fails;
- every mutation was restored, and the first lead reads `OK` again.

Planning checks, run under the published gate's interpreter in the `probe` clone, one class or test at a time, each `OK`: the two leads, the whole-tree readers `## Triage notes` lists (46 tests), `python3 -m ruff format --check` and `python3 -m ruff check` over both Scope files, and `python3 -m mypy`: `Success: no issues found in 50 source files`.

#### What to do

1. In `tools/worker_terminal_record.py`, make `_identity_git` run every call with `GIT_NO_LAZY_FETCH=1` added to the inherited environment, keeping `--no-replace-objects` and `--literal-pathspecs`, as the prototype does. Add `import os`. Extend its comment: every fact it reads is an object ID, so a missing object fails the call instead of downloading it.
2. Add `_blob_commits(root, commit, blob)`, which returns the commits in the history of `commit` whose own change carries `blob`, in log order without repeats, or `None` when the history cannot be read. Read them from one `_identity_git(root, "log", "--root", "--no-show-signature", "--no-color", "--no-renames", "--diff-merges=combined", "--raw", "--no-abbrev", "-z", "--format=%x01%H", commit)` call, parsed token by token on NUL:
   - a token starting `\x01` names the current commit; strip a leading newline from every token first;
   - a token starting with `:` is one raw entry, and the next token is its path. Its number of leading colons is the commit's parent count `n`, and after them it holds `n + 1` modes, `n + 1` object IDs and one status, `2n + 3` fields;
   - a non-merge entry (one colon) carries `blob` when either object ID is `blob`;
   - a merge entry (two or more colons) is a path that differs from every parent, and it carries `blob` when the merge's own object ID is `blob`, or every parent's object ID is;
   - a non-zero exit, a field count other than `2n + 3`, an entry before any commit, a missing path or any other non-empty token returns `None`.
3. In `committed_report_errors`, replace the `remerge --find-object` call with `_blob_commits(root, commit, blob)`. When it returns `None`, return `(None, [f"{path}: the history of {commit} is not readable here without fetching"])`. When it differs from `added`, return the existing copy refusal, byte for byte. Delete the `remerge` comment and say in one line that a blob a merge commit itself created is seen there too.
4. In `tests/test_worker_terminal_record.py` `CommittedReportIdentityTests`, add four tests, with these names, because the Goal doc's criteria run them by name. Each builds its history on the class's `PrunedWriterHistory`:
   - `test_a_blob_none_partial_clone_proves_the_claim_without_fetching`, the prototype's test, unchanged, with `import os`;
   - `test_a_treeless_partial_clone_is_refused_without_fetching`: a treeless partial clone (`--filter=tree:0 --no-checkout`) of the fixture, read with `GIT_NO_LAZY_FETCH` removed from the environment. The fixture's report is refused (no commit returned, one reason) and the missing-object count is unchanged;
   - `test_a_history_git_cannot_read_here_is_refused_by_name`: commit a file under a new directory, check the fixture's report reads `(head, [])`, delete that directory's loose tree object, and assert the whole return value is the named refusal;
   - `test_an_octopus_merge_counts_a_blob_it_creates_and_none_it_carries`: three branches from the report commit merged at once with `--no-commit`, plus a report the merge itself creates. After a commit copying that report, the fixture's report reads `(head, [])` and the copy reads the copy refusal.
5. Leave these unchanged:
   - `CommittedReport`, `committed_report_errors`' signature and docstring, every other refusal text, `_regular_blob`, `_local_history_state`, the `hash-object` call and the "added exactly once" walk;
   - `_commit_list` and `_git_bytes`, which other reads still use;
   - `PrunedWriterHistory`, `WriterHistory`, `live_wave_gate_field_sweep`, `wave_gate_field_ceiling`, `wave_gate_field_ceiling_failures` and every other test of the module.
   Add no cache, memo, CLI flag or partial-clone refusal. Edit no committed lifecycle artifact.

Follow the pattern in: `references/finding_guard.py` `_HOST_GIT_ENVIRONMENT`, which closes lazy fetch for the guard's own Git calls, and `tools/round_evidence.py` `_staged_gate_commit_proof`, which reads one commit's `--raw --no-abbrev -z` object IDs. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/v84/fix.patch` (SHA-256 `a2f36e4b61cc46d06aa08b5458c2b8f3735a6de64e7b4bbbaaf1b8a853aafefa`) carries steps 1 and 4's first test, and step 2 and 3's walk with `--diff-merges=separate`. It is evidence. The steps above are what the card delivers: step 2's merge rule, step 3's refusal text and step 4's other three tests differ from it, and a writer that cannot read it follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_evidence`, `tests.test_finding_guard`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_probe_runner` or `tests.test_report_content_contract_2` whole. Run the named classes and tests.

#### Scope
- Files: `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `committed_report_errors`' copy step calls `_blob_commits`, and no Git call in `tools/worker_terminal_record.py` passes `--find-object` or `--diff-merges=remerge` any more. `_blob_commits` reads one `git log --root --no-show-signature --no-color --no-renames --diff-merges=combined --raw --no-abbrev -z --format=%x01%H <commit>` through `_identity_git` and applies step 2's rule: a non-merge counts when the blob is either side of a changed path; a merge counts when, at a path that differs from every parent, the blob is the merge's own object or every parent's object.
- [ ] `_identity_git` runs every call with `GIT_NO_LAZY_FETCH=1` in its environment, and still passes `--no-replace-objects` and `--literal-pathspecs`.
- [ ] A history the walk cannot read refuses with exactly `{path}: the history of {commit} is not readable here without fetching`. Every other refusal of `committed_report_errors` is unchanged, byte for byte.
- [ ] `tests.test_worker_terminal_record.CommittedReportIdentityTests` holds the four new tests of step 4, by those names, and passes (`Ran 15 tests`). Against the planning base's `tools/worker_terminal_record.py`, each of the four fails.
- [ ] Unchanged tests pass by name: the other 11 `CommittedReportIdentityTests`, `tests.test_protected_runtime_record.CommittedReportAdmissionTests` (4 tests), and the whole module `tests.test_worker_terminal_record`.
- [ ] The whole-tree readers measured to read a Scope file pass: `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests), `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] The reader that runs the copy walk over this repository's own committed reports passes at the round's result commit: `tests.test_report_content_contract_2.DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record`, and beside it `test_a_committed_report_reads_its_pruned_writers_as_recorded_history`, which imports `PrunedWriterHistory` from IMPL-1's test module. The integrated whole-tree gate runs both.
- [ ] The corpus sweep whose live subject holds a Scope file passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`. So does `tests.test_report_content_contract_2.LiveWaveGateFieldTests.test_the_live_post_rule_reports_fit_their_per_report_ceiling`, which imports its helpers from IMPL-1's test module.
- [ ] The round changes no file outside the two Scope files. No committed lifecycle artifact is edited, and no cache, memo, CLI flag or partial-clone refusal is added.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit as the toolkit root, v84 `CR-01`'s own Read how, run verbatim, prints exactly `0 []` with exit 0, where the planning base prints `6 []`, the cell's value at emission. The implementation report records the printed line, its exit status and the toolkit commit.

#### Edge cases
- A merge never counts a blob one parent already holds at the same path, because the combined listing holds only paths that differ from every parent. `test_a_report_added_on_a_merged_branch_is_the_report_that_was_added` reads a report added on a merged branch as admitted, and planning mutation 1 fails it.
- A blob a merge commit itself creates counts, so a later copy of it is refused. `test_a_copy_of_a_blob_a_merge_itself_created_is_refused` checks this through the new walk.
- A clean textual auto-merge that produces the blob at a path both parents changed counts, where `remerge` did not (v84 Q2, accepted). At the planning base it happens for three code files at merge `24cbb693` and for no lifecycle report.
- An octopus merge counts a blob it creates and none it carries in, and its history no longer refuses an untouched report. The new octopus test checks both, and planning mutation 2 fails it.
- A commit that adds the report and the same bytes at a second path counts once, so the report is still admitted, as under the stock walk.
- A history missing a tree or commit object refuses by name and downloads nothing. The unreadable-history test checks the name, and the treeless test checks that nothing is fetched.
- Output the parse does not recognise refuses by name; it is never read as commit IDs, which is how the stock walk refused every report after an octopus merge.
- Not testable here, and why: whether the consumer's `observe --phase outcome` completes on its own `blob:none` clone after it installs 16.12.13. That is the consumer's act, on a repository this package does not touch. v84's reading reproduces its mechanism on a synthetic clone.
- Not testable here, and why: the walk's memory and time on a history far larger than this repository's. It prints one raw entry per changed path of a non-merge commit and only the paths that differ from every parent of a merge: 2,619,523 bytes over this repository's 3,500 commits.

#### Test scenarios
- **Unit:** over a `blob:none` clone, `committed_report_errors` returns the full clone's answers for the fixture's report and a copy of a merge-created report, and the missing-object count is unchanged; with the planning base's module 7 blobs are fetched (`0 != 7`).
- **Unit:** over a `tree:0` clone with lazy fetch allowed by the environment, the fixture's report returns no commit and one reason, and nothing is fetched; with `GIT_NO_LAZY_FETCH` dropped from `_identity_git`, the trees are fetched and the report is admitted.
- **Unit:** with one tree object deleted outside the report's directory, the fixture's report returns `(None, ["<report>: the history of <head> is not readable here without fetching"])`; with the intact tree it returns `(<head>, [])`.
- **Unit:** after an octopus merge from the report commit, the fixture's report returns `(<head>, [])` and a copy of the merge-created report returns the copy refusal; with the planning base's module the fixture's report is refused.
- **Integration:** through `protected_runtime_record.validate_record` with `committed=CommittedReport(...)`, the four `CommittedReportAdmissionTests` keep their verdicts.
- **Integration:** v84 `CR-01`'s reading prints `0 []` at the result commit, where the planning base prints `6 []`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A whole-history object-ID walk: one `git log --raw --no-abbrev -z --no-renames --diff-merges=combined` read token by token under `GIT_NO_LAZY_FETCH=1`, with a merge counted from the paths that differ from every parent | IMPL-1 | `tools/worker_terminal_record.py` `_blob_commits` | IMPL-1 |

Its precedents are `references/finding_guard.py` `_HOST_GIT_ENVIRONMENT` for the environment and `tools/round_evidence.py` `_staged_gate_commit_proof` for the raw reading.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the committed-report copy check, one owner of `tools/worker_terminal_record.py`** — IMPL-1 — files: `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the card's own reading leads plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely, for IMPL-1:
- `tests.test_worker_terminal_record` whole, the card's own module (70 tests at the baseline);
- `tests.test_protected_runtime_record.CommittedReportAdmissionTests` and `tests.test_report_content_contract_2.LiveWaveGateFieldTests` as classes;
- `tests.test_round_evidence.ReceiptRoleCensusTests` and `tests.test_finding_prefix_census.FindingPrefixCensusTests` as classes;
- the other whole-tree readers by name:
  - `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`;
  - `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`;
  - `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`;
  - `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`;
  - `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`;
  - `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`;
  - `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
- v84 `CR-01`'s own reading, from the repository root;
- not in a worker: `tests.test_report_content_contract_2.DirectProtectedAdmissionInVerificationReportsTests`, whose live sweep took about 16 minutes at planning. The whole-tree gate runs it;
- then `python3 -m ruff format --check` and `python3 -m ruff check` over both Scope files, and `python3 -m mypy`.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it. Disk is tight on this host: every test and reading builds its repositories under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after both 16.12.13 packages reach `cycle_complete` and their closing outcomes are committed. Run no `evidence_retention.py prune --apply` or `sweep --apply` over it before then, because `v84/` and `v84plan/` are this guide's planning evidence.
- Wave 1. The delegated run `c27-v84-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c27-v84-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`.
- Context re-record. None is owed, because relation 3 derived no moved value. Both Scope files print `[]` in the context-budget one-liner, and with the planned bytes `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
  - After the writer is integrated, the integration owner runs that command once.
  - If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by CLAUDE.md's two-pass route, each pass its own commit. First, `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD writes the interim outputs, which are committed. Then a second `apply --advance-provenance` advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs IMPL-1's three readings in its clean clone: v84 `CR-01`'s own command and the two leads.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. Under Mateusz's "Hold 16.12.13 and bundle v84", the coordinator releases 16.12.13 once, after IMPL-1 and the v83 package are verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/pragmatic-review-report-v84.md` re-runs `CR-01`'s reading (BC-1) and records the BC-2 and BC-3 test runs beside the verdict.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v84.md`
- Scope: `docs/audits/pragmatic-review-report-v84.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `846f7a751f2eab60d1566655f3b1e06267e1c07b`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it, on top of a local commit of the v84 report, as the coordinator commits the report before the package
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v84-impl-guide-20261114-0951.md`
