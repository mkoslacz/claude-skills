# Implementation guide — 16.12.13 round 2: the wave-gate reader reads every agent entry's cards through the plan reader's one shared entry reading, so the bound spa-24 entry is not cardless there (target-IV replan of IV-01)

**Toolkit version:** 16.12.12
**Source:** `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md`
**Generated:** 2026-11-14 08:06 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261113-2219.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-delivery-20261113-2219.md`, for delivery round 2 of bound 5. It replaces `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219.md` as the cycle's current guide, in the same Goal package. At the guide base `7414b709d4784fe50bb21b5afea5873d1cf3dfa4`, `python3 tools/round_close.py resume --root . --guide docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219.md --verification docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md --ledger docs/cycle-state/review-cycle-delivery-20261113-2219-ledger-20261113-2307.md` exits 0. It prints `next_action` `target-IV replan required: admit a new guide sourcing this verification head`, `next_attempt` 2, `spent_rounds` 1, `round_bound` 5, `dirty` empty, `verified` the first guide's `IMPL-1`, and one `open_target_ivs` entry, the source's `IV-01`.

`python3 references/finding_guard.py open --root .` at the guide base reads `open findings: 57 / 1752`. It lists `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01` as `unplanned`, 💡 low, and no longer lists v83 `CR-01`. The severity filter is `low`, so `IV-01` clears it. It becomes this guide's one card, IMPL-1, whose Source is that IV. Nothing else enters.

None of the other 56 open refs is a recurrence of its subject. Each one's findings row and expected-effects row were read from its own report and matched case-insensitively against `wave_gate_status_errors`, `report_preflight`, `agent_card_list`, `bound_agent_lines`, `entry_cards`, `cardless`, `not attempted`, `wave gate`, `read_plan`, `selective repair`, `selective-repair`, `agent entry` and `agent line`. Three rows matched, and none is on this subject:
- `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04` (`wave gate`, `agent line`) is `collect`'s ownership boundary for a writer no agent names;
- `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04` (`wave gate`) is the worker wave gate admitting a sequential re-delivery;
- `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08` (`wave gate`) is a worker terminal receipt that was never produced.

Triage of `IV-01`:
- Its Problem cell reads `Reach: reachable`. So it is neither proposed `rejected` (`synthetic` or `none`) nor routed to the next release (`pipeline`).
- Its work has not landed as a direct commit: its own reading, re-run at the guide base under `#### Reading at guide time`, still prints its value at emission. No `landed` row is proposed.
- The operator chose this round. As the coordinator relays it, Mateusz answered "Repair round for IV-01 first" (AskUserQuestion, 2026-11-14), before 16.12.13 is released. No committed register row carries that answer at the guide base; the coordinator records it in the cycle's register with this guide. This guide proposes no decision and writes no decision row.

Attempted cycles on the subject, derived from `git log -S` over `tools/report_preflight.py` and from the source's lineage. The subject is the wave-gate reader taking an agent entry's cards from `AGENT_CARD_LIST` itself, not through the plan reader. An attempted cycle wrote a card for the subject, executed it and recorded an outcome, and the subject still did not close.

| Earlier cycle that named or touched it | Card ref and recorded outcome | Attempted |
|---|---|---|
| 16.4.0, `269474ec` (2026-10-19), added `wave_gate_status_errors` with its own `AGENT_CARD_LIST` read | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-21`, whose subject is a supplement written through a same-attempt successor; it names no unreadable or bound line | 0 |
| 16.4.0, `efec0478` (2026-10-19), added the selective-repair `not attempted` rule and its cardless refusal | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-24`, whose subject is proving `not attempted` waves; it names no unreadable or bound line | 0 |
| 16.12.13 round 1, `d3da2e48`, bound the spa-24 entry in `read_plan` | `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219.md#IMPL-1`, `verified` in the source. Its Scope excluded `tools/report_preflight.py`, its implementation report named this reader unmeasured (Warnings item 4), and its verification measured it and emitted `IV-01`. No card was written for the wave-gate reader | 0 |

No subject reaches three attempted cycles, or two that each ended in a fresh finding, so the non-converging gate does not fire. Every listed cycle changed `tools/` or `tests/`, so no paperwork cycle precedes this one, and the paperwork gate does not fire either.

The stamp `0732` is the coordinator's run identity, given in this planner's brief. It is not a clock reading: this planner wrote the guide on 2026-11-14 from 07:34 CET.

Planning base and evidence:
- The guide base is `7414b709d4784fe50bb21b5afea5873d1cf3dfa4`, round 1's `O(1)` observation. Every planning reading ran there, in two `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/iv01/`:
  - `clone` is the staged-gate clone, left in place.
  - `probe` holds the planned bytes in its working tree. `git diff --numstat` there reads `37 0 tests/test_report_preflight.py`, `1 6 tools/report_preflight.py` and `18 9 tools/tier_honouring.py`. The diff is `iv01/measure/planned.patch`, SHA-256 `2974b7a7debe40fd85369d6098737dfa5622a5b90aa0e60f008eaebff69bf73e`. It is planning evidence, not a deliverable.
- The planning scripts are under `iv01/measure/`, with these SHA-256 values:
  - `iv01_effect.py`: `e56fb21377e87684ea5790c06407ae156a6233d1cf28f6396fdf2baaa4bf4edc`;
  - `iv01_attempted.py`: `77123f0af23af4f6119f9f9473fe6a9e227e6289925cf2bdff7515378ef8f16c`;
  - `whoreads.py`: `db5a0e399ca6a2ed154dabb6ba8d8cf41bf6c241576da58a475ce2315d5005c9`;
  - `whocalls.py`: `2cc3c1e0f9875a415155da06669deebbd8357518709ad8df61cd9246e1a8b4de`;
  - `corpus.py`: `c0aa6913ac787f0b56ece244c08063b5171bdf28194975109dae0dec7f63b881`.
  The first v83 planner's `plan/measure/effect.py` (`77125fe8973f7b935aa2fe65a2238376e5a1f9f062e7b54a90c80772443ca9b9`), `judgment.py` (`c8e746a9bcd8b7f22a2b216a690fee583561e1a274aa183ac61d96d92a010b05`), `corpus.py` (`9595a6acb5028083c55fe5cd34f00284a516a342cdfd94e695cbce35b8039f6d`) and `sweeps.py` (`d118ecee7dc2538559d780b652f44ed857416359ffb6bcfb0e3d627f767c46ab`) were re-run unchanged.
- The toolkit reads `16.12.12` from `version.txt`, and that is the version recorded above.
- The consumer bytes. This planner's brief forbids touching `/Users/botmateusz/workspaces/szallas-apps-master`, so no consumer clone was made. The cell's expression ran over the v83 reviewer's retained copy, `v83/fixed/lv2/target/docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md` under the evidence root, read without running `git` there. It hashes in Python to git blob `52c7c1dd617a6a03c199269643c3709e7bedd0ec`, the blob the cell's commit and path name. It is 38,576 bytes, SHA-256 `be6d4efe6ad0c7880fffef9047d52c12a59f46ed6db77ead4edc0826b1ae6cb6`.
- The coordinator's prototype is `iv01/prototype.patch`, SHA-256 `e6f7bc39e906fa98cb9f37077badaa7a2b2bbed09eb07952a4300df9f159cdee`: `tools/report_preflight.py` +5. `git apply --cached --check` exits 0 for it at the guide base. It is evidence for planning, and `## Triage notes` says why the card takes another form.
- The whole-tree baseline is round 1's integrated run of record, `Ran 6000 tests in 4675.9s across 124 modules (0 failed)`, by `python3 tools/concurrent_test_run.py` at `d3da2e487d11a99aba45a64dedc8db69f04457f5`. `~/.local/state/plumbrule/gate-timings.jsonl` holds its 124 module rows (the run ending 2026-11-14T01:24:05Z), 6,000 tests in all, none exiting non-zero.
  - From `d3da2e48` to the guide base only four lifecycle files changed: round 1's implementation report, its verification report, the ledger and the `O(1)` open-refs record.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured d3da2e487d11a99aba45a64dedc8db69f04457f5 --head 7414b709d4784fe50bb21b5afea5873d1cf3dfa4` exits 1 with `"reusable": false`. Its changed gate inputs are the two `docs/cycle-state/` files of the `O(1)` commit. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261113-2216-v83-scope-and-v81-v82-outcomes.md#G-228`: v83 `CR-01` built as proposed, keyed by the agent entry's SHA-256 alone, and delivered, verified and released as 16.12.13.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. This planning run's environment carries that same session id (`CLAUDE_CODE_SESSION_ID`).
- Mateusz's "Repair round for IV-01 first" (2026-11-14, relayed by the coordinator), which puts this round before the 16.12.13 release.

Choices the source left to the planner, taken here and not operator decisions:
- **One shared entry reading, not the prototype's second lookup.** IV-01 asks for "one shared reading, not a second copy of the table", in a reader that stays "tolerant of entries `read_plan` would refuse". Three forms were weighed, and two were measured in the probe clone:
  - The prototype reads `tier_honouring.BOUND_AGENT_LINES`, but it derives the key itself, beside the wave gate's own `AGENT_CARD_LIST` parse. Its IV-01 reading prints `[]`, and the card's new test passes with it. But its structural reading (the card's second lead) prints `{'wave_gate': ['AGENT_CARD_LIST', 'BOUND_AGENT_LINES', 'WAVE_HEADING', '_agent_entries_by_wave', 'normalise_card'], 'read_plan': ['AGENT_CARD_LIST', 'BOUND_AGENT_LINES']}`. That is two readers, each with its own copy of the list parse and of the digest rule G-228 binds.
  - A helper for the table lookup alone would still leave the wave gate's own list parse beside `read_plan`'s.
  - The card's form is one function in `tools/tier_honouring.py` that returns one entry's cards: its own list when `AGENT_CARD_LIST` reads one, else the cards bound to its digest, else `()`. Both `read_plan` and `wave_gate_status_errors` take an entry's cards only from it. The structural reading then prints `{'wave_gate': ['WAVE_HEADING', '_agent_entries_by_wave', 'entry_cards'], 'read_plan': ['entry_cards']}`. The wave gate loses its own parse (`1 6`), and the plan reader gains the function and loses its inline expression (`18 9`).
  The function reads one entry and never raises, so the wave gate keeps reading entry by entry and never calls `read_plan`. That is what keeps it tolerant: `read_plan` refuses the wave gate's own test fixture (the reading in `#### Reading at guide time`).
- **The name is minted from the scope stem.** The coordinator's brief suggested a name chained from the source's whole basename. `impl-guide/SKILL.md` Step 6 mints `{scope-stem}-impl-guide-YYYYMMDD-HHMM.md`, and `references/review-lifecycle.md` `## Artifact names` defines the stem as the source's basename with every trailing role group removed: `pragmatic-review-report-v83`. Lineage is carried by `**Source:**` and the Handoff, which name the verification report exactly. With this guide committed in the probe clone (a scratch commit, since removed), the guide base's `python3 tools/round_close.py resume --root <probe> --guide docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261114-0732.md --verification docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md --ledger docs/cycle-state/review-cycle-delivery-20261113-2219-ledger-20261113-2307.md` exits 0 with `next_action` `admitted target-IV replan: first attempt of the new guide`, `next_attempt` 2 and `phase` `implement`, and its `guide_chain` links this guide to the source. `round_close.py progress` reads it with the first guide as its chain root and the source as its chain head, exit 0.
- **Tier.** IMPL-1 is `standard`.
  - It is not `economy`. It changes the one plan reader that 18 call sites in 8 modules read, and a readiness reader that draft preflight, before-verifier readiness and every protected `/impl-verify` payload apply. A readiness reader is verification-related work, which never goes below `standard`. Its new test must also pass the whole-tree censuses that parse every test module.
  - Under X-10, `economy` and `standard` both run on Codex Luna at its strongest accepted effort, so this choice changes no launch.
  - It is not `high`. No card on this subject recorded `failed` or `partial`, and one shared function is no contract rewrite. 💡 severity selects no tier.
- **One agent, one wave.** IMPL-1 is the only card, and its files are one component.
- **The four wave relations, derived.** With one card, no pair exists for relations 1, 2 and 4. For relation 3, no value recorded elsewhere moves:
  - The context-budget one-liner, in its list form, prints `[]` for all four Scope files.
  - With the planned bytes in the probe clone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` prints exactly the guide base's output (`diff` exits 0).
  - No fixture pins the size or digest of a Scope file. `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` names `tools/tier_honouring.py` only inside a committed guide's defect text.
  - The source's probe payloads V-01 and V-02 name `read_plan`'s current text. `report_payload_violations` in `tests/test_report_content_contract_2.py` replays a committed report's payload against the target's blob at that report's own result commit, so moving that text into the new function moves no recorded value.
- **Scope floor, derived.** IV-01's findings table has no `Area` column. Its Location names `tools/report_preflight.py` `wave_gate_status_errors`, whose own tests are `tests/test_report_preflight.py` `WaveGateStatusTests`. The shared reading lives where `read_plan` reads, so `tools/tier_honouring.py` joins. `git grep` over tracked `tests/*.py` then gives the test modules:
  - no module names `report_preflight.py` as a path;
  - `tests/test_tier_honouring.py` names `tools/tier_honouring.py`, and its `MatrixFreedomTests` asserts that module's bytes, so it joins the Scope and stays byte-unchanged;
  - the other modules naming it assert none of its bytes: `tests/test_codex_wave.py` and `tests/test_wave_driver.py` name it in comments, and `tests/test_continuous_mode_contract.py` and `tests/test_runtime_execution_contract.py` assert `references/` text that names it.
- **Whole-tree readers, measured.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So the classes that read the four Scope files were measured, at the guide base and with the planned bytes alike, with `iv01/measure/whoreads.py`. It records every `open` of a Scope file after every named module, and the four modules themselves, are imported, attributing class fixtures to themselves. A read made by a child process is not observed, and an import does not count as a read.
  - `tools/report_preflight.py` is read by `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_report_preflight.ImplementationReadinessReaderParityTests.test_preflight_names_the_resume_report_readers` and `tests.test_round_evidence.ReceiptRoleCensusTests` (its `setUpClass`).
  - `tools/tier_honouring.py` is read by the same tests except the readiness parity test, and by `tests.test_tier_honouring.MatrixFreedomTests`.
  - `tests/test_report_preflight.py` and `tests/test_tier_honouring.py` are read by `ReceiptRoleCensusTests` again, and by `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
  - `tests.test_round_close.MechanicalReportDraftTests`, the other class the 16.12.10 close tripped on, reads none of the four files. `iv01/measure/whocalls.py` shows it calls `wave_gate_status_errors` 0 times in-process, and its 12 tests read `OK` with the planned bytes.
- **Corpus sweep, derived.** `plan/measure/sweeps.py` covered the `corpus-sweep` declarations of the eleven reader modules `GATE_COMMANDS` runs, at the guide base. One sweep's enumeration reaches a Scope file: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, which reads `tracked_records("tests/*.py")`. No corpus sweep enumerates `tools/*.py`. No Scope file is a module a gate command runs as a whole `markdown-*` reader, so IMPL-1 carries no `**Gate reader:**` row.
- **BC-3 is a count.** The Goal doc's BC-3 reads `Ran 14 tests` for `tests.test_tier_honouring.PlanReadingTests`, `tests.test_tier_honouring.MatrixFreedomTests` and v81's test. So the card adds no test to those two classes, and `tests/test_tier_honouring.py` stays byte-unchanged. `PlanReadingTests.test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards` already pins `read_plan` through the shared function (planning mutation 1).
- **No consumer reading at planning.** The cell's expression ran over the retained bytes of the same blob, identified by blob id. `## Open at planning` gives the integration owner's route to the committed blob.

Source assumptions carried into the card:
- IMPL-1: the consumer's guide at `ff85a2605f` stays committed and reachable (v83 Q3, the consumer's act). Its blob stays `52c7c1dd617a6a03c199269643c3709e7bedd0ec`, whose wave-2 Agent 3 entry is the one `BOUND_AGENT_LINES` binds.

## Open at planning

- The coordinator commits this guide, and the register row that records Mateusz's answer, and prepares the wave, only with no other wave, close-round or protected owner in flight. No commit lands between the wave's cut and its close. If a commit changes a Scope file before the wave is prepared, the writer starts from the then-current HEAD and re-runs the card's leads before editing.
- This guide's first dispatch is fed by its replan source (`references/execution-cost-controls.md`; measured on a consumer in v78). Its execution budget names `"feedback"` as `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md`, and `prepare` passes `--verification` with the same path. A verification feedback without `--verification` is refused with `INNER_REDISPATCH: feedback differs from the admitted attempt`.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the agent natively at its tier. The plan below is otherwise unchanged.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- The production-effect readings read the consumer. The integration owner, and later the verifier, run them from a clean clone of the round's result commit as the toolkit root.
  - IV-01's own cell makes its consumer clone itself: `C="$PWD.iv01-consumer"`, a `git clone -q --shared --no-checkout` of `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp` beside the toolkit root. `git clone` refuses a destination that exists and is not empty, so each run of the cell, and each variant, starts from a path that does not exist yet.
  - v83 `CR-01`'s cell runs with its `git -C` path set to that `C`, and nothing else changed.
  - The owner records `git -C "$C" rev-parse ff85a2605f1aa455135433a08cf39bdd04372b8b:docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md`, which must print `52c7c1dd617a6a03c199269643c3709e7bedd0ec`.
  - The clone checks out no file, so nothing is written in the consumer.
- `ff85a2605f` must stay reachable in the consumer until the closing outcome reads `CR-01` (v83 Q3, the consumer's act).
- Round 1's first close lost two `tests.test_host_gate_lock` tests to host load. Two modules ran between 1,396 s and 1,464 s at the baseline (`tests.test_asystent_round16_flow` and `tests.test_asystent_round18_flow_2`), against the 1,800 s module bound. A timeout under load, or that module's errors under load, is no card's failure. The gate owner reruns the whole-tree gate on a quiet host and records the failure beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.13) and `CHANGELOG.md` change at the release step, after this round's IMPL-1 is verified and `CLAUDE.md`'s readers run (G-228 and Mateusz's answer).
- There is one closing outcome, for the one root `docs/audits/pragmatic-review-report-v83.md`, at the closing verification-chain head. It re-reads `CR-01` and BC-1 to BC-5. IV-01 closes by this card's verification.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the guide base;
- `tests/test_runtime_execution_contract.py`'s own copy of the card-list pattern, which reads this repository's guides for its guide readers and never a consumer's plan;
- the consumer's own continuation, including any selective repair on its guide (G-228).

So IMPL-1 changes no file but its Scope files. In particular it changes none of these: `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/context_packet.py`, `tools/launch_preconditions.py`, `tools/round_close.py`, any `references/` file, any `SKILL.md`, `CLAUDE.md`, anything under `tests/fixtures/`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01` | `tools/report_preflight.py` `wave_gate_status_errors`, owned by IMPL-1, Agent 1. `implementation_readiness_errors` applies it for `draft_errors` (`tools/round_close.py`'s `preflight` command and its `report` and `report_author`), for `verifier_readiness_errors` (`tools/round_close.py` `preflight --before-verifier`, and `tools/launch_preconditions.py` `assert_verifier_readiness` in `launch-verify`) and for `tools/context_packet.py` `protected_payload` (every `/impl-verify` payload). Its entry reading moves into `tools/tier_honouring.py` `entry_cards`, which `read_plan` and its 18 call sites share | IV-01's reading and its IMPL-3 variant over the consumer blob, IMPL-1's structural lead, and its two test leads | Orchestrator integration owner |

Every leg of the finding is code, from the committed guide's bytes to the error list the readiness readers return. Two legs are not code:
- the consumer writing a selective-repair implementation report on its guide (G-228), which is the consumer's act;
- the consumer keeping `ff85a2605f` reachable (v83 Q3), which is also the consumer's.

IMPL-1's Edge cases names both.

## Cards

### IMPL-1: The wave-gate reader reads every agent entry's cards through the plan reader's one shared entry reading, so the bound spa-24 entry reads its four cards there too

**Source:** `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01`
**Severity/Priority:** 💡 low
**Workstream:** A — one shared entry reading for the plan reader and the wave-gate reader
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6000 tests in 4675.9s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d3da2e487d11a99aba45a64dedc8db69f04457f5`, round 1's integrated run of record. Only four lifecycle files changed from that commit to the guide base `7414b709`, but two of them are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. The seconds below are read from `~/.local/state/plumbrule/gate-timings.jsonl` (the run ending 2026-11-14T01:24:05Z) and are retained only to size the run; those modules ran 53, 90, 228, 179, 180, 132, 169, 216, 79, 1, 25 and 32 tests, in the order listed. modules: tests.test_report_preflight 124.5 s, tests.test_tier_honouring 15.9 s, tests.test_round_evidence 521.4 s, tests.test_round_close 514.1 s, tests.test_finding_guard 513.2 s, tests.test_lightweight_contract 92.1 s, tests.test_probe_runner 54.6 s, tests.test_falsifiable_card_contract 53.1 s, tests.test_protected_runtime_record 38.2 s, tests.test_finding_prefix_census 34.5 s, tests.test_gate_reader_scope_contract 14.7 s, tests.test_version_consistency 1.7 s

#### Context

`tools/report_preflight.py` `wave_gate_status_errors` checks an implementation report's `**Wave gate exit status:**` field against the guide's execution plan. A selective repair may mark a wave `not attempted` only when the wave holds cards and none of them is attempted, so the reader builds each wave's card set. It takes each `_agent_entries_by_wave` entry's cards from `tier_honouring.AGENT_CARD_LIST` itself, and it never consults `BOUND_AGENT_LINES`.

Round 1's IMPL-1 bound the consumer spa-24 guide's committed Agent 3 entry in `read_plan` (G-228), so every `read_plan` caller reads it as IMPL-4, IMPL-5, IMPL-3, IMPL-6. The wave gate does not call `read_plan`, so it still reads that guide's wave 2 as a cardless integration wave. IV-01's reading below shows both effects on a selective-repair report over the consumer's committed guide:
- a report that attempts IMPL-1 and records `wave 2: not attempted` gets ``['wave 2: a cardless integration wave cannot be `not attempted`']``;
- a report that attempts IMPL-3 and marks wave 2 `not attempted` gets that same list, instead of the error naming IMPL-3.

The reader runs wherever an implementation report is checked. `implementation_readiness_errors` applies it for draft preflight and publication, for before-verifier readiness and `launch-verify`, and for every protected `/impl-verify` payload. So the refusal stops such a repair before its verifier launches.

The wave gate tolerates plans that `read_plan` refuses: `read_plan` refuses the wave gate's own test fixture guide, which carries no `**Start profile:**` (the reading below). So the gate must keep reading entry by entry. IV-01 asks for one shared reading of an entry's cards, not a second copy of the table. The inherited requirement is v83 `CR-01`'s: exactly the one bound entry reads its four cards in plan order, and every other unreadable entry still reads no cards.

#### Reading at guide time

`docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01` — Read how: From the toolkit root under measurement run `C="$PWD.iv01-consumer"; git clone -q --shared --no-checkout /Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp "$C" && python3 -c "import subprocess,sys;sys.path.insert(0,'.');from pathlib import Path;from tools import report_preflight as rp;q=chr(96);b=chr(124);gp='docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md';g=subprocess.run(['git','-C',sys.argv[1],'show','ff85a2605f1aa455135433a08cf39bdd04372b8b:'+gp],capture_output=True,check=True,text=True).stdout;t=chr(10).join(['# Implementation Report','','**Source:** '+q+gp+q+', '+q+'x'+q,'','## Summary','','- **Attempted card subset:** '+q+gp+'#IMPL-1'+q,'- **Wave gate exit status:** wave 1: 0 (marker present, log 10B); wave 2: not attempted; wave 3: not attempted; wave 4: 0 (marker present, log 10B)','','## Card results','',b+' Card '+b+' Outcome '+b+' Evidence '+b,b+' --- '+b+' --- '+b+' --- '+b,b+' '+q+gp+'#IMPL-1'+q+' '+b+' implemented '+b+' x '+b,'']);print(rp.wave_gate_status_errors(t,root=Path('.').resolve(),artifact_path=gp[:-3]+'-impl-report-20261120-1000.md',guide=g))" "$C"`. It prints the whole error list. This is an exact structural reading, not a substring match; `C` is a fresh no-checkout shared clone beside the toolkit root, and nothing is written in the consumer

Value at emission: ``['wave 2: a cardless integration wave cannot be `not attempted`']`` at `eb68779b2ae4f84c93a01523f0c211d095f302ce`, and the same at the wave base `c17418a59067c5e1aabf2bf56118170cb03e2622`

The cell's own line leads with prose, so `close-round --final` records it as a manual row and runs nothing. It reads the consumer's repository, so the integration owner runs it (`## Open at planning`). These three leads carry the card's own checks, and the final close runs all three:

`tests/test_report_preflight.py` — From the repository root run `python3 -m unittest tests.test_report_preflight.WaveGateStatusTests`. This is an exact structural reading: the exit status of the wave gate's own class, which holds the card's new test.

`tools/report_preflight.py` — From the repository root run `python3 -c 'import ast,inspect,sys;sys.path.insert(0,".");from tools import report_preflight as r,tier_honouring as t;g=ast.parse(inspect.getsource(r.wave_gate_status_errors));p=ast.parse(inspect.getsource(t.read_plan));print({"wave_gate":sorted({n.attr for n in ast.walk(g) if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=="tier_honouring"}),"read_plan":sorted({n.id for n in ast.walk(p) if isinstance(n,ast.Name) and n.id in ("AGENT_CARD_LIST","BOUND_AGENT_LINES","entry_cards")})})'`. This is an exact structural reading: it prints the `tier_honouring` names `wave_gate_status_errors` reads, and which of the three entry readings `read_plan` names.

`tools/tier_honouring.py` — From the repository root run `python3 -m unittest tests.test_tier_honouring.PlanReadingTests tests.test_tier_honouring.MatrixFreedomTests tests.test_round_evidence.RoundEvidenceTests.test_the_dry_run_refuses_an_agent_line_prepare_cannot_read`. This is an exact structural reading: the exit status and test count of the Goal doc's BC-3 command, which pins the plan reader, the bound entry and its two controls, the module's vocabulary and v81's refusal.

Re-run at the guide base `7414b709`:
- The cell's command was not run by this planner, because it clones `/Users/botmateusz/workspaces/szallas-apps-master`, which this planner's brief forbids touching. Its expression was run from the guide base's toolkit root over the retained bytes of blob `52c7c1dd617a6a03c199269643c3709e7bedd0ec`, with `python3 iv01/measure/iv01_effect.py <retained guide>`, which prints the blob id it read first. It prints ``['wave 2: a cardless integration wave cannot be `not attempted`']``, exit 0, the cell's value at emission.
- `iv01/measure/iv01_attempted.py <retained guide> IMPL-3`, the same expression attempting IMPL-3, prints ``['wave 2: a cardless integration wave cannot be `not attempted`']``. Attempting IMPL-8, a card of wave 3's readable Agent 4 line, it prints ``['wave 2: a cardless integration wave cannot be `not attempted`', 'wave 3: `not attempted` includes attempted cards IMPL-8']``.
- The leads:
  - the first reads `Ran 4 tests`, `OK`;
  - the second prints `{'wave_gate': ['AGENT_CARD_LIST', 'WAVE_HEADING', '_agent_entries_by_wave', 'normalise_card'], 'read_plan': ['AGENT_CARD_LIST', 'BOUND_AGENT_LINES']}`;
  - the third reads `Ran 14 tests`, `OK`.
- `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_preflight import WaveGateStatusTests as W;from tools import tier_honouring as t;t.read_plan(W.guide(None))"` raises `tools.tier_honouring.TierHonouringError: guide states no single mandatory Start profile`.

With the planned bytes in the probe clone:
- the cell's expression prints `[]`, exit 0. Attempting IMPL-3 it prints ``['wave 2: `not attempted` includes attempted cards IMPL-3']``, and attempting IMPL-8 ``['wave 3: `not attempted` includes attempted cards IMPL-8']``;
- round 1's three consumer readings keep their verified values: v83 `CR-01`'s expression (`plan/measure/effect.py`) prints `[('Agent 3', 2, ('IMPL-4', 'IMPL-5', 'IMPL-3', 'IMPL-6'))]`, the judgment reading (`plan/measure/judgment.py`) prints `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}`, and `python3 tools/round_evidence.py plan-admission --guide <retained guide> --wave 2` exits 0 with `{"agents":["Agent 3"],"refusals":[],"schema":"guide-plan-admission-v1","wave":2}`;
- the three leads read `Ran 5 tests` `OK`, `{'wave_gate': ['WAVE_HEADING', '_agent_entries_by_wave', 'entry_cards'], 'read_plan': ['entry_cards']}`, and `Ran 14 tests` `OK`;
- `iv01/measure/corpus.py` reads 577 agent entries in the 139 tracked guide-shaped files under `docs/` that hold any. None reads differently between the guide base's wave-gate parse and the shared reading. `plan/measure/corpus.py` reads 122 guide-shaped files, and none gives a different `read_plan` result with the table cleared;
- with the guide base's `tools/report_preflight.py` and `tools/tier_honouring.py`, the new test reads `FAILED (failures=1)`: its bound `[]` claim gets ``['wave 2: a cardless integration wave cannot be `not attempted`']``;
- mutation 1 makes the new function return `()` where it reads the table. It fails both the new test and IMPL-1's `test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards`;
- mutation 2 restores the guide base's wave-gate parse beside the new function. It fails the new test alone;
- mutation 3 makes the new function consult the table before the entry's own list. It fails IMPL-1's test on its readable-line control, `Tuples differ: ('IMPL-9',) != ('IMPL-1',)`;
- all three mutations were restored, and the probe diff's SHA-256 read `2974b7a7…` again;
- the prototype's form also passes the new test and prints `[]` for the cell's expression. The second lead tells the two forms apart (`## Triage notes`).

Planning checks, run under the published gate's interpreter in the probe clone with the planned bytes, one class or test at a time, each `OK`:
- `tests.test_report_preflight` `WaveGateStatusTests` (5 tests), `ImplementationReadinessReaderParityTests` (2), `ImplementationReadinessPackageTests` (5), `AttemptedCardSubsetDraftTests` (6) and `VerifierReadinessTests` (22), with `tests.test_round_close.MechanicalReportDraftTests` (12): 52 tests, 0 failures. Only the new test hands the wave gate a plan with an unreadable entry;
- `tests.test_tier_honouring` whole: `Ran 90 tests`;
- the whole-tree readers `## Triage notes` lists, with v81's test and `MechanicalReportDraftTests`: 30 tests, 0 failures;
- `python3 -m ruff format --check` and `python3 -m ruff check` over the three changed files, and `python3 -m mypy`: `Success: no issues found in 50 source files`.

#### What to do

1. In `tools/tier_honouring.py`, add one public function `entry_cards(entry: str) -> tuple[str, ...]`, just above `read_plan`. It returns the cards one agent entry names, in plan order:
   - the entry's own list when `AGENT_CARD_LIST` reads one, normalised as `read_plan` normalises it today;
   - otherwise the cards `BOUND_AGENT_LINES` binds to the SHA-256 hex digest of the exact entry;
   - otherwise `()`.
   It reads only the entry it is handed and never raises. Its docstring says it is the one reading of an entry's cards.
2. In `read_plan`, take each entry's cards from `entry_cards(entry)` and from nothing else, so the inline `AGENT_CARD_LIST` and `BOUND_AGENT_LINES` expression goes. Keep unchanged: `read_plan`'s signature and its name, duplicate, tier and profile readings; `AGENT_CARD_LIST`; `BOUND_AGENT_LINES`, its one entry and its comment; `_agent_entries_by_wave`; the imports.
3. In `tools/report_preflight.py` `wave_gate_status_errors`, replace the entry loop's own `AGENT_CARD_LIST` parse with `tier_honouring.entry_cards(entry)`, for every `_agent_entries_by_wave` entry. Keep reading entry by entry, and never call `read_plan` there. Keep every refusal text, the `not attempted` rules and the rest of the function as they are. Add no import.
4. In `tests/test_report_preflight.py` `WaveGateStatusTests`, add `test_a_bound_unreadable_agent_line_reads_its_bound_cards`:
   - Its guide is the class's own guide with Agent 2's card cell written `IMPL-2 (in this order)`, which `AGENT_CARD_LIST` cannot read.
   - Its negative control comes first. Unbound, a report attempting IMPL-1 with the statuses `wave 1: 0 (marker present, log 12B); wave 2: not attempted` gets exactly ``["wave 2: a cardless integration wave cannot be `not attempted`"]``.
   - Under `patch.dict(tier_honouring.BOUND_AGENT_LINES, …)`, binding the SHA-256 of that exact entry to `("IMPL-2",)`, the same report gets exactly `[]`. The same statuses on a report attempting IMPL-2 get exactly ``["wave 2: `not attempted` includes attempted cards IMPL-2"]``.
   - Compare whole lists with `assertEqual`. The test uses the class's temporary root and reads no repository file. Add `import hashlib` and `from tools import tier_honouring` to the module's imports.
5. Leave `tests/test_tier_honouring.py` byte-unchanged. Its `test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards` pins `read_plan` through the new function, and the Goal doc's BC-3 counts `PlanReadingTests` and `MatrixFreedomTests`. Add no CLI flag, overlay or grammar and no entry to `BOUND_AGENT_LINES`. Change no `read_plan` caller and not `plan_admission`. Edit no committed lifecycle artifact.

Follow the pattern in: `tests/test_tier_honouring.py` `test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards`, which patches a fixture entry's digest into the table, and `WaveGateStatusTests.test_attempted_and_cardless_waves_cannot_be_marked_not_attempted`. The probe clone's diff, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/iv01/measure/planned.patch` (SHA-256 `2974b7a7debe40fd85369d6098737dfa5622a5b90aa0e60f008eaebff69bf73e`), carries steps 1 to 4. It is evidence, and the steps above are what the card delivers. The coordinator's prototype, `iv01/prototype.patch`, is not the form to deliver (`## Triage notes`).

`MatrixFreedomTests` reads the whole of `tools/tier_honouring.py`, and these fail it:
- the substrings `claude` and `codex`, case-folded, so an absolute path under `workspaces/claude` fails too;
- the words `low`, `medium`, `minimal`, `xhigh`, `xlow` and `verylow`;
- the name of any vendor model family;
- a tier word used as a mapping key.
Write the new docstring with no path in it.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_evidence`, `tests.test_round_close`, `tests.test_finding_guard`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract` or `tests.test_probe_runner` whole. Run the named classes and tests. Never read or write `/Users/botmateusz/workspaces/szallas-apps-master`: the consumer readings are the integration owner's.

#### Scope
- Files: `tools/tier_honouring.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tools/tier_honouring.py` defines `entry_cards(entry: str) -> tuple[str, ...]`, and both `read_plan` and `wave_gate_status_errors` read an entry's cards only through it. At the round's result commit the second lead prints exactly `{'wave_gate': ['WAVE_HEADING', '_agent_entries_by_wave', 'entry_cards'], 'read_plan': ['entry_cards']}`, where the guide base prints `{'wave_gate': ['AGENT_CARD_LIST', 'WAVE_HEADING', '_agent_entries_by_wave', 'normalise_card'], 'read_plan': ['AGENT_CARD_LIST', 'BOUND_AGENT_LINES']}`.
- [ ] `entry_cards` returns an entry's own list when `AGENT_CARD_LIST` reads one, else the cards `BOUND_AGENT_LINES` binds to the entry's digest, else `()`, and it never raises. `BOUND_AGENT_LINES` still holds exactly its one entry, as IMPL-1's whole-table assertion reads it. No import is added to `tools/tier_honouring.py` or `tools/report_preflight.py`.
- [ ] `WaveGateStatusTests.test_a_bound_unreadable_agent_line_reads_its_bound_cards` exists and passes, asserting the three claims of step 4. With the guide base's `tools/report_preflight.py` and `tools/tier_honouring.py` it fails: its bound `[]` claim gets ``["wave 2: a cardless integration wave cannot be `not attempted`"]``.
- [ ] Unchanged tests pass by name: in `tests.test_report_preflight`, the other four `WaveGateStatusTests`, `ImplementationReadinessReaderParityTests` (2 tests), `ImplementationReadinessPackageTests` (5), `AttemptedCardSubsetDraftTests` (6) and `VerifierReadinessTests` (22); `tests.test_tier_honouring` whole (90 tests); `tests.test_round_close.MechanicalReportDraftTests` (12); and the third lead, which prints `Ran 14 tests` and `OK`.
- [ ] `tests/test_tier_honouring.py` is byte-unchanged at the round's result commit.
- [ ] The whole-tree readers measured to read a Scope file pass: `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests), `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_report_preflight.ImplementationReadinessReaderParityTests.test_preflight_names_the_resume_report_readers`, `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`, `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test` and `tests.test_tier_honouring.MatrixFreedomTests` (5 tests).
- [ ] The corpus sweep whose live subject holds a Scope file passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`. At the guide base, the census of the `corpus-sweep` declarations in the eleven `GATE_COMMANDS` reader modules derives it as the one sweep whose enumeration (`tests/*.py`) reaches a Scope file.
- [ ] The round changes no file outside the four Scope files. No committed lifecycle artifact is edited, the consumer's guide included.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit as the toolkit root, the integration owner runs IV-01's own Read how verbatim, and it prints exactly `[]`, where the guide base prints the cell's value at emission. The same command with `C="$PWD.iv01-consumer-3"` and both `'#IMPL-1'` literals replaced by `'#IMPL-3'` prints exactly ``['wave 2: `not attempted` includes attempted cards IMPL-3']``, where the guide base prints ``['wave 2: a cardless integration wave cannot be `not attempted`']``. v83 `CR-01`'s own Read how, with its `git -C` path set to the first `C`, still prints exactly `[('Agent 3', 2, ('IMPL-4', 'IMPL-5', 'IMPL-3', 'IMPL-6'))]`. The implementation report records the three printed lines, their exit statuses, the toolkit commit, and `git -C "$C" rev-parse` of the cell's commit and path, which is `52c7c1dd617a6a03c199269643c3709e7bedd0ec`.

#### Edge cases
- A bound entry reads the same cards in the wave gate as in `read_plan`, because both take them from `entry_cards`. The second lead checks the sharing, and the production-effect bullet checks the consumer's entry.
- An entry one byte away from a bound one reads no cards in the wave gate, so a selective repair marking its wave `not attempted` keeps the cardless refusal. The new test's negative control checks the unbound case.
- A readable line reads its own list and never the table, in the wave gate as in `read_plan`. IMPL-1's readable-line control fails if the shared function consults the table first (planning mutation 3).
- The wave gate still reads a plan that `read_plan` refuses. The class's fixture guide has no `**Start profile:**`, and the four existing `WaveGateStatusTests` pass with the planned bytes.
- No tracked guide of this repository reads differently in the wave gate or in `read_plan`. At planning, 0 of 577 entries and 0 of 122 files differed.
- A wave that holds an attempted card and is marked `not attempted` names that card, for a bound entry as for a readable one. The production-effect bullet's IMPL-3 variant checks the bound entry.
- `plan-admission`, `prepare` and `judgment_tier_fields` read the consumer's entry exactly as round 1 verified. The planning readings record the three unchanged values.
- Not testable here, and why: whether the consumer writes a selective-repair implementation report on its guide and passes draft preflight with it. That is the consumer's act (G-228), on records this toolkit does not hold.
- Not testable here, and why: whether `ff85a2605f` stays reachable until the closing outcome reads `CR-01` (v83 Q3). That is the consumer's.

#### Test scenarios
- **Unit:** with Agent 2's entry `IMPL-2 (in this order)` bound to `("IMPL-2",)`, `wave_gate_status_errors` returns `[]` for a report attempting IMPL-1 with `wave 2: not attempted`, and ``["wave 2: `not attempted` includes attempted cards IMPL-2"]`` for one attempting IMPL-2. Unbound, the first returns ``["wave 2: a cardless integration wave cannot be `not attempted`"]``. With the guide base's two modules, the bound `[]` claim fails.
- **Integration:** over the consumer's committed blob, IV-01's reading returns `[]`, and its IMPL-3 variant returns ``['wave 2: `not attempted` includes attempted cards IMPL-3']``. At the guide base both return ``['wave 2: a cardless integration wave cannot be `not attempted`']``.
- **Integration:** over the same blob, v83 `CR-01`'s reading still returns `[('Agent 3', 2, ('IMPL-4', 'IMPL-5', 'IMPL-3', 'IMPL-6'))]`, and `round_evidence.py plan-admission --wave 2` still exits 0 with `"refusals":[]`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One shared entry reading: an agent entry's cards are read only through one function, its own list when the pattern reads one, else the cards bound to its digest | IMPL-1 | `tools/tier_honouring.py` `entry_cards` | `read_plan` and `tools/report_preflight.py` `wave_gate_status_errors` |

A reader that needs an entry's cards calls this function and never parses the entry or the table itself.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: one shared entry reading for the plan reader and the wave-gate reader** — IMPL-1 — files: `tools/tier_honouring.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_tier_honouring.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the card's own leads plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely, for IMPL-1:
- `tests.test_report_preflight` whole, the card's own test module (53 tests at the baseline);
- `tests.test_tier_honouring` whole (90 tests at the baseline), and the third lead;
- the second lead;
- `tests.test_round_evidence.ReceiptRoleCensusTests`, `tests.test_round_close.MechanicalReportDraftTests` and `tests.test_finding_prefix_census.FindingPrefixCensusTests` as classes;
- the other whole-tree readers by name:
  - `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`;
  - `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`;
  - `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`;
  - `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`;
  - `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`;
  - `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`;
  - `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
- then `python3 -m ruff format --check` and `python3 -m ruff check` over the Scope files, and `python3 -m mypy`.
Never run the cell's command in a writer sandbox, because it reads the consumer.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed. Run no `evidence_retention.py prune --apply` or `sweep --apply` over it before then: the retained consumer copy under `v83/` and this guide's `iv01/` evidence are its planning evidence.
- Wave 1. The delegated run `c27-161213-r2-w1` is prepared with `--cards IMPL-1`, `--verification docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md` and `--execution-budget` naming `{"record":"docs/cycle-state/review-cycle-delivery-20261113-2219-ledger-20261113-2307.md","feedback":"docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md","kind":"planned","cycle":0,"dispatch":"c27-161213-r2-w1"}`. Feedback and `--verification` name the same replan source (`## Open at planning`). It is closed by `close-round 1 c27-161213-r2-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`.
- Consumer readings. After the writer is integrated, the integration owner runs the card's production-effect readings. The toolkit root is a clean clone of the round's final integration commit, and `C` is as `## Open at planning` describes. The implementation report records each printed line, its exit status and the blob id `C` reads.
- Context re-record. None is owed, because relation 3 derived no moved value. All four Scope files print `[]` in the context-budget one-liner. With the planned bytes applied, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
  - After the writer is integrated, the integration owner runs that command once.
  - If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by `CLAUDE.md`'s two-pass route, each pass its own commit: first `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD writes the interim outputs, which are committed, and then a second `apply --advance-provenance` advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs IMPL-1's three leads in its clean clone. The source cell's own line leads with prose and is recorded as a manual row beside them.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. With this round's IMPL-1 verified, the coordinator releases 16.12.13 (G-228 and Mateusz's answer). `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/pragmatic-review-report-v83.md` re-runs `CR-01`'s reading through its own fresh `C` (BC-1), and records the judgment reading beside the verdict (BC-2).

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md`
- Scope: `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-verify-report-20261114-0345.md#IV-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `7414b709d4784fe50bb21b5afea5873d1cf3dfa4`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261114-0732.md`
