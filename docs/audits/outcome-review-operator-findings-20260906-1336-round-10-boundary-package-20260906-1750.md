# Outcome Review — operator findings 20260906-1336, the round-10 boundary package

## Review moment
- **Date:** 2026-09-06 17:50:10 +0200
- **Branch:** main
- **Commit:** `8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21` — verify: round 10 verified 19 of 20 cards — IMPL-3 partial, the whole tree red at HEAD by the round's own report, five IV rows
- **Source report:** `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md`
- **Guide:** `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md` — read from the closing report's `## Handoff` `Source:` field and never assumed. That field lists three entries: the guide, the implementation report `…-impl-report-20260906-1619.md`, and the literal `none`. Exactly one guide is named, so no disambiguation was needed, and it agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 6 in source — 5 measured, 1 excluded (still open, its only card `partial`: 1)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 13.0.0
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, Claude harness Workflow subagent at spawn depth 1, primary checkout, read-only until this report is written`; `authority=final`; `capability=independent effect measurement of Python and Markdown lifecycle artifacts`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=max(standard/promoted floor, strongest closing rung)` — the closing report's own code-owned record reads `verifier_resolved_model=claude-opus-5` and `verifier_resolved_effort=xhigh`, so this run sits at that floor, is not downshifted, and `never economy` holds; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` (both resolved by the code-owned tool from this run's own native record at `…/subagents/workflows/wf_0f45d52c-26b/agent-a51512ef1fda50a41.jsonl`, never from any report); `workspace_mode=primary checkout, no managed probe worktree allocated, no mutation`; `expected_base=8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21`; `started_head=8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21`; `recovered_head=head=8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21` (equal, no recovery); `head_tree=index_tree=7aa9c000b95b25dd4217cced22abe08d4bb5213e`; `staged_paths`, `tracked_worktree_diff` and `untracked_paths` all empty at admission (`git status --porcelain` printed nothing); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `no_history_run_id=a51512ef1fda50a41` (this run's own `agentId` from its journal, distinct from the parent `sessionId` `f748a809-216c-47b0-9c7b-f3949655d274` that a no-history run exists to exclude); `no_history_semantic_inputs=` this run's launching brief — the two exact ordered paths under test, `references/untrusted-content.md` as the first read, and the ban on implementation reasoning before admission; `mechanical_launch_envelope=` the Workflow launch record named above, carrying base/recovery, routing, owners, workspace, fallback and escalation; `admission_started_at=issued_at=2026-09-06T15:43:39.952Z`; `writer_terminal_evidence=` nine duplicate-free writers, every one `terminal_state: complete` with `workspace_closeout: clean`, each carrying its own `worker-terminal-receipt-v1`; `execution_owner=outcome:a51512ef1fda50a41`; `verdict_owner=outcome:a51512ef1fda50a41`; `fallback=none taken`; `escalation=none`. Admission is **granted**: every coordinate resolved from a code-owned artifact, none was hand-typed, and nothing was `not read` before semantic reading began. The complete recomputed envelope is reproduced verbatim below.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, not discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 165 / 1064`, exit 0; of this source report's six refs exactly one (`#OP-03`) appears in it, so the closed set is the other five. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability independent effect measurement; rung `claude-opus-5`/`xhigh`, at the `max(standard/promoted, strongest closing rung)` floor and never economy. Expected base `8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21`; started HEAD the same commit; workspace the primary checkout, no managed probe worktree allocated, and no commit, stage, stash, checkout, branch or reset performed by this run beyond staging this report by its exact path. Execution owner and verdict owner are both `outcome:a51512ef1fda50a41`, which a direct fresh protected verifier may hold — neither is any admitted writer, and neither is the closing report's `verifier:ae75cdfe1d4fe8c99`. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `3 collisions` / `  f4c7c29 IMPL-1+IMPL-3` / `  f4c7c29 IMPL-2+IMPL-3` / `  f4c7c29 IMPL-3+IMPL-4` — the Step 6 output verbatim, with the reading's own defect named in `## Round-completion reading` below; `f4c7c29` is **round 8's** wave-1 integration-writer commit, its `IMPL-n` tokens are round-8 identifiers, and it is neither a repair commit nor a commit of this round.
- **Cost vector:** tokens — read from this run's own native record and not estimated: 120 uncached input, 481,223 cache-creation input, 7,099,332 cache-read input, 14,912 output, 7,595,587 total, summed over the 60 assistant records carrying a `usage` object at the time this line was written. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-06T15:43:37.981Z`, admission issued `2026-09-06T15:43:39.952Z`, report written 17:50 local; about 7 minutes, no single reading longer than about 2 seconds. Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 aborted readings, 0 permission refusals. Counts — 2 admission CLI invocations (`round_evidence.py admitted-state`, `protected_runtime_record.py --state`), 2 open-set derivations, 5 published `Read how` cells extracted from the source report's own bytes and executed verbatim, 5 independent structural confirmations of the delivered mechanism (source-text reads, not re-runs of the cells), 1 Step 6 reading plus 1 `git log`/`git show --stat` read of the commit it named, 1 `git rev-list` read of the supplied range; 0 test suites, 0 builds, 0 mutations, 0 probe worktrees, 0 installs. Prompt/context bytes — launch brief 3,366 B; this run's own native record 394,085 B; artifacts opened on disk: source report 17,827 B, closing report 109,840 B, guide 73,003 B, `outcome-review/SKILL.md` 31,241 B, `references/untrusted-content.md` 3,421 B, `references/review-lifecycle.md`, `references/runtime-execution.md`, `references/version-display.md` (each read in part).

### Recomputed admission record, verbatim tool output

Derived here, not copied from any report. `python3 tools/round_evidence.py admitted-state --root .
--collected /private/tmp/claude-501/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/scratchpad/round10/outcome/collected-head.json
--runtime claude --native <this run's own native record> --execution-owner
outcome:a51512ef1fda50a41 --verdict-owner outcome:a51512ef1fda50a41 --output <state>` exited 0, and
its output was passed **unchanged** to `python3 tools/protected_runtime_record.py --runtime claude
--native <the same native record> --state <state>`, which exited 0 with empty stderr.

```json
{"admission_started_at":"2026-09-06T15:43:39.952Z","admitted_writer_rows":[{"final_head":"850d8bc866b777468df3af0d2b086d93711d4351","joined_at":"2026-09-06T13:59:07.563204+00:00","owner":"a0dabc7c04074079f","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-13"],"collector_status":"no-op","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"850d8bc866b777468df3af0d2b086d93711d4351","owner":"a0dabc7c04074079f","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"daa50e42a57a24f8c4cfb06dc070a1595c6f5dc1","joined_at":"2026-09-06T13:59:06.628672+00:00","owner":"a30df58added3fc30","terminal_receipt":{"actual_changed_paths":["references/review-lifecycle.md","tests/test_falsifiable_card_contract.py"],"cards":["IMPL-10","IMPL-7","IMPL-8"],"collector_status":"normal","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"daa50e42a57a24f8c4cfb06dc070a1595c6f5dc1","owner":"a30df58added3fc30","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"cd0c7f45beb997291355a45eff45820fe6f14d3a","joined_at":"2026-09-06T13:59:09.046015+00:00","owner":"a31c4eb50d544b694","terminal_receipt":{"actual_changed_paths":["tests/gate_scope.py","tests/test_concurrent_test_run.py","tests/test_gate_scope.py","tools/concurrent_test_run.py"],"cards":["IMPL-19","IMPL-20"],"collector_status":"normal","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"cd0c7f45beb997291355a45eff45820fe6f14d3a","owner":"a31c4eb50d544b694","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"1553874aac7372c625aac8b27d074bc0f183a964","joined_at":"2026-09-06T13:59:02.355103+00:00","owner":"a4d7d0196ce0af696","terminal_receipt":{"actual_changed_paths":["references/runtime-execution.md","references/worker-execution-protocol.md","start-impl/SKILL.md","tests/test_codex_wave.py","tests/test_lightweight_contract.py","tests/test_runtime_execution_contract.py","tools/codex_wave.py"],"cards":["IMPL-1","IMPL-11","IMPL-18","IMPL-2","IMPL-4"],"collector_status":"normal","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"1553874aac7372c625aac8b27d074bc0f183a964","owner":"a4d7d0196ce0af696","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"850d8bc866b777468df3af0d2b086d93711d4351","joined_at":"2026-09-06T13:59:08.212296+00:00","owner":"a73825cfbdc9af793","terminal_receipt":{"actual_changed_paths":[],"cards":["IMPL-16","IMPL-17"],"collector_status":"no-op","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"850d8bc866b777468df3af0d2b086d93711d4351","owner":"a73825cfbdc9af793","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"b84545e3546ee3a047bd0a66efdfd9b09bf384b5","joined_at":"2026-09-06T13:59:03.521830+00:00","owner":"a7deda982c1068634","terminal_receipt":{"actual_changed_paths":["tests/test_gate_reader_scope_contract.py","tests/test_report_content_contract.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"b84545e3546ee3a047bd0a66efdfd9b09bf384b5","owner":"a7deda982c1068634","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"7423961736c888f799328289a9cf4c3235863340","joined_at":"2026-09-06T13:59:04.527022+00:00","owner":"a988e6c40e4b4d82b","terminal_receipt":{"actual_changed_paths":["tests/test_lifecycle_gate_dispatch.py","tools/lifecycle_gate_dispatch.py"],"cards":["IMPL-5"],"collector_status":"normal","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"7423961736c888f799328289a9cf4c3235863340","owner":"a988e6c40e4b4d82b","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"03d940da5b962efb5beb4accaf8673e03529eb77","joined_at":"2026-09-06T13:59:05.578291+00:00","owner":"ab3c4c40f641a1418","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/worker-reports/README-round10-eff01.md","guide-me/SKILL.md","tests/test_skill_behaviour.py"],"cards":["IMPL-6","IMPL-9"],"collector_status":"normal","expected_base":"850d8bc866b777468df3af0d2b086d93711d4351","final_head":"03d940da5b962efb5beb4accaf8673e03529eb77","owner":"ab3c4c40f641a1418","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21","joined_at":"2026-09-06T15:42:58.703956+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/README-round10-iv09-1301.md","docs/cycle-state/worker-reports/README-round10-op01-1404.md","docs/cycle-state/worker-reports/README-round10-op04-2119.md","docs/cycle-state/worker-reports/round10-wave1-agent1-workstream-A.md","docs/cycle-state/worker-reports/round10-wave1-agent2-workstream-B.md","docs/cycle-state/worker-reports/round10-wave1-agent3-workstream-C.md","docs/cycle-state/worker-reports/round10-wave1-agent4-workstream-D.md","docs/cycle-state/worker-reports/round10-wave1-agent5-workstream-E.md","docs/cycle-state/worker-reports/round10-wave1-agent6-workstream-I.md","docs/cycle-state/worker-reports/round10-wave1-agent7-workstream-J.md","docs/cycle-state/worker-reports/round10-wave1-agent8-workstream-K.md","docs/cycle-state/worker-reports/round10-wave2-agent1-workstream-H.md","docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-impl-report-20260906-1619.md","docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_foreign_repo_gate.py","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"a3ff0b32152e9c5558a584a67e841d13c4c1e04a","final_head":"8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a0dabc7c04074079f","a30df58added3fc30","a31c4eb50d544b694","a4d7d0196ce0af696","a73825cfbdc9af793","a7deda982c1068634","a988e6c40e4b4d82b","ab3c4c40f641a1418","orchestrator:integration"],"execution_owner":"outcome:a51512ef1fda50a41","expected_base":"8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21","issued_at":"2026-09-06T15:43:39.952Z","no_history_run_id":"a51512ef1fda50a41","verdict_owner":"outcome:a51512ef1fda50a41"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

The writer union in the collection reaches this checkout's HEAD by construction, not by assertion:
the eight wave-1 writers run from `850d8bc8…` to their own final heads, and
`orchestrator:integration` runs `a3ff0b32…` -> `8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21`, which
`git rev-parse HEAD` confirms is this checkout's HEAD at the moment admission was derived and still
was when this report was written. The launching brief named the wave-1 writer union and
`orchestrator:integration` as the collection's reach; the tool derived nine rows from the collection
itself and I did not hand-type a single coordinate.

## Measurable set

`python3 references/finding_guard.py open --root .` exited 0 and printed `open findings: 165 / 1064`.
Grepping its 170-line table for `operator-findings-20260906-1336-round-10-boundary-package.md#`
returns exactly one row:

```text
| verification open | 2026-09-06 | high | `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-03` | docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md:partial |
```

So `OP-03` is still open and out of scope; `OP-01`, `OP-02`, `OP-04`, `OP-05` and `OP-06` are closed
and are the measurable set. That is 5 measured plus 1 excluded against the source report's 6 findings,
and no finding of that report is in neither list.

The card that claimed each closed finding, and the outcome the closing report gave that card, were
read from the guide's own `**Source:**` lines and from the closing report's `## Card verification`
table:

| Finding | Card(s) claiming it | Closing outcome |
|---|---|---|
| `#OP-01` | `…-impl-guide-20260906-1410.md#IMPL-1`, `…#IMPL-18` | `verified`, `verified` |
| `#OP-02` | `…#IMPL-2` | `verified` |
| `#OP-03` | `…#IMPL-3` | `partial` — **not a closure** |
| `#OP-04` | `…#IMPL-4` | `verified` |
| `#OP-05` | `…#IMPL-5` | `verified` |
| `#OP-06` | `…#IMPL-6` | `verified` |

## How the `Read how` cells were resolved

Every cell was taken from the source report's own bytes, never retyped: the file was read, split on
`## Expected effects`, each row split on the cell delimiter, and the command extracted as the first
double-backtick span of the third cell. The four-cell shape holds for all six rows. No cell in this
report's source carries a literal bar or a `\|` alternation, so the bar-splitting and
literal-bar-regex defects the lifecycle rubric names do not arise here; every command was then run
verbatim from the repository root at `8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21`.

All five measured rows are **admissible**: four cells each, an executable `Read how` that returns
rather than raises, a declared `proxy:` and a `negative control:` with the control's result recorded
at emission, and a `Value at emission` that differs from the value read now — which is the
discrimination the rubric asks for, demonstrated by the readings themselves. The clause requiring a
negative control's substituted input to reach *every* printed key, or to name the unreached ones as
`unreached: {…}`, landed inside this very round (`#IMPL-7`, at `5dbd2a2`) and is prospective, so it
does not reach rows committed at `86218b8` before it existed; those rows nevertheless say in their own
words which keys their control moves. No row is class C.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-01` | `achieved` | whether `start-impl/SKILL.md` says the whole tree runs once at the round's final integration and whether the per-wave whole-tree sentence is gone from both files | `{False, False, True}` | `{True, True, True}` | the source report's `#OP-01` `Read how` cell, run verbatim — full text in `### OP-01` below |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-02` | `achieved` | whether `start-impl/SKILL.md` has more than 1,000 B of headroom under `TARGET_BYTES` and whether the contract carries the `close --integration` invocation | `{False, False, True}` | `{True, True, True}` | the source report's `#OP-02` `Read how` cell, run verbatim — full text in `### OP-02` below |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-04` | `achieved` | whether the contract names the pruning rule beside the verification commit and whether the close tool has a `--prune` step | `{False, False, True}` | `{True, True, True}` | the source report's `#OP-04` `Read how` cell, run verbatim — full text in `### OP-04` below |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-05` | `achieved` | whether `_commit_gated_plan` checks the capture output's existence before the commit, against the post-commit refusal that exists today | `{False, True}` | `{True, True}` | the source report's `#OP-05` `Read how` cell, run verbatim — full text in `### OP-05` below |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-06` | `achieved` | whether the `guide-me` template heads a block with the decision number alone | `{False, True}` | `{True, True}` | the source report's `#OP-06` `Read how` cell, run verbatim — full text in `### OP-06` below |

This table is **not** parsed by the lossless checker and mints no identity. All five rows are
`achieved`, so all five carry nothing forward and none emits an `EFF-nn`.

### `OP-01` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib;s=pathlib.Path('start-impl/SKILL.md').read_text();w=pathlib.Path('references/worker-execution-protocol.md').read_text();print({'start_impl_takes_the_whole_tree_once_at_the_final_integration':any(p in s for p in ('once, at the round','once at the round','once per round')),'wave_verdict_no_longer_whole_tree_per_wave':('The whole-tree run is the gate that decides a wave' not in s) and ('The whole-tree run is the gate that decides a wave' not in w),'control_start_impl_read':len(s)>40000})"
{'start_impl_takes_the_whole_tree_once_at_the_final_integration': True, 'wave_verdict_no_longer_whole_tree_per_wave': True, 'control_start_impl_read': True}
```

Exit 0. Emission `{False, False, True}`, now `{True, True, True}`: both substantive keys moved and the
control is unchanged.

The reading is a declared substring proxy, so it was not trusted on its own. `start-impl/SKILL.md`
carries the rule twice — at Step 6 reconciliation (line 304) as "**The whole-tree run decides the
round once, at its final integration — never once per wave.** A wave's own verdict is its cards'
named modules plus the wave gate below; a card that needs more records the reason in its own text and
the wave report names it", and again at line 433 in the implementation-report precondition as "One
whole-tree run satisfies it per round, taken once at the round's final integration commit — never once
per wave." `references/worker-execution-protocol.md` line 187 carries the same paragraph. Both files
also carry the late-regression attribution the finding asked for: "attributed to its wave by diffing
`tools/concurrent_test_run.py`'s own failing-record-set block against each wave's own block (round 7
`IMPL-3`), never by re-running the whole tree at an earlier wave." The withdrawn sentence "The
whole-tree run is the gate that decides a wave" is absent from both files. The operator's rule — every
target repository, not this one only — is present at line 317: "in a target repository it is that
repository's own whole-tree command."

### `OP-02` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_bytes();t=pathlib.Path('tools/skill_payload_budget.py').read_text();m=re.search(r'TARGET_BYTES = ([0-9_]+)',t);target=int(m.group(1).replace('_',''));r=pathlib.Path('references/runtime-execution.md').read_text();print({'start_impl_headroom_over_1000_bytes':target-len(s)>1000,'runtime_execution_carries_the_close_integration_invocation':'close --integration' in r,'control_target_read':target>40000})"
{'start_impl_headroom_over_1000_bytes': True, 'runtime_execution_carries_the_close_integration_invocation': True, 'control_target_read': True}
```

Exit 0. Emission `{False, False, True}`, now `{True, True, True}`.

Independently of the boolean, the same two inputs read directly: `start-impl/SKILL.md` is 42,497 B
against `TARGET_BYTES` 43,900, so the headroom is **1,403 B**, up from the 86 B the source report
recorded at emission. The wave-close text is where the finding asked for it —
`references/runtime-execution.md` line 194 opens "**Wave close.** Close the wave with `python3
<resolved-toolkit>/tools/codex_wave.py close --guide …`" and line 199 continues "After the
orchestrator's own integration commit, re-run it as `close --integration …`" — and `start-impl`'s
Step 6 keeps exactly the one pointing sentence: "Close the wave, and close it again after your own
integration commit: both `codex_wave.py close` invocations, their order, and the `retained-clean` rule
live in `references/runtime-execution.md` → `### Generated round inputs`."

### `OP-04` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();w=pathlib.Path('tools/codex_wave.py').read_text();print({'contract_names_the_pruning_rule':any(re.search(r'prun[^.]{0,240}'+w,r) for w in ('verification commit','patch-equivalent')),'close_tool_has_a_prune_step':'--prune' in w,'control_tool_read':'close' in w})"
{'contract_names_the_pruning_rule': True, 'close_tool_has_a_prune_step': True, 'control_tool_read': True}
```

Exit 0. Emission `{False, False, True}`, now `{True, True, True}`. (The cell rebinds `w` inside the
generator expression, so the outer `w` — the tool's text — is what the second and third keys read;
the regex alternates over the tuple, not over a bar. It runs and returns, which is what the rubric
requires of it.)

The delivered mechanism read directly: `references/runtime-execution.md` line 216 states
"**Wave-close pruning.** Once the round's verification commit lands, `codex_wave.py close --prune …`"
and line 218 gives the rule — a writer checkout or a `worktree-wf_*` branch "whose commit is an
ancestor of `main` or patch-equivalent to" it. `tools/codex_wave.py` defines `prune_writers` at line
934 and registers the `--prune` argument at line 1088, with `close --prune takes no other close
argument` guarding the invocation. `tests/test_codex_wave.py` drives it from a real one-commit
fixture repository (`_prune_repository_fixture`, line 997) across the ancestor, patch-equivalent,
unique and orphaned-`worktree-wf_*` cases.

### `OP-05` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib;t=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();i=t.index('def _commit_gated_plan');f=t[i:];j=f.index('capture failed after commit');print({'dispatcher_refuses_an_existing_capture_output_before_the_commit':('exists()' in f[:j]) and ('capture_output' in f[:j]),'control_post_commit_refusal_present':'capture failed after commit' in f})"
{'dispatcher_refuses_an_existing_capture_output_before_the_commit': True, 'control_post_commit_refusal_present': True}
```

Exit 0. Emission `{False, True}`, now `{True, True}`: the substantive key moved and the control key,
which asserts the genuine post-commit refusal still exists, is unchanged — so the repair added a check
rather than trading one refusal for another.

Read directly, `_commit_gated_plan` now refuses `CAPTURE_OUTPUT_EXISTS: {path}` and
`CAPTURE_OUTPUT_PARENT_MISSING: {path}` **before** `derive_staged_gate_plan` and before the
`git commit` call, and the code carries the measured reason in a comment naming `F-32`. The
post-commit `capture failed after commit` refusal survives below it for genuine capture failures.

### `OP-06` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib;g=pathlib.Path('guide-me/SKILL.md').read_text();print({'heading_template_carries_no_option_code':('### D1 — ' in g) and ('### D1-A — ' not in g),'control_skill_read':len(g)>5000})"
{'heading_template_carries_no_option_code': True, 'control_skill_read': True}
```

Exit 0. Emission `{False, True}`, now `{True, True}`.

Read directly, `guide-me/SKILL.md` line 93 now reads `### D1 — what is being decided, in one line`,
and the option codes moved to the `Code:` line at line 100 — "Code: the full codes this block
displays, in order — D1-A, D1-B, D1-C — one of which is the whole reply" — with the parser rule at
line 191 unchanged. The operator's complaint at emission, that a block headed `### D1-A — …` "wygląda
jakby już była wybrana opcja A", no longer has a heading to attach to.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-03` | still open: its only card `…-impl-guide-20260906-1410.md#IMPL-3` is `partial` in the closing report, which is not a closure, so there is no claimed effect to measure | `python3 references/finding_guard.py open --root .` lists it as `verification open` with evidence `…-verify-report-20260906-1707.md:partial`; the closing report's `## Card verification` row for `IMPL-3` reads `partial` |

Nothing else is excluded. Six findings, five measured, one excluded — the counts reconcile against
this one source report's finding list, and no finding of it falls outside both lists.

`#OP-03`'s own `Read how` was deliberately **not** run here. It is out of scope by the skill's own
boundary, and running it would produce a number that looks like a measurement of work the lifecycle
still carries as open.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and all five of its members classified
`achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case, and
**not** an empty eligible set: five measurements were made and this report is the record of the
readings. `Scope:` is therefore `none` rather than a deferral row.

Nothing here closes, reopens or edits anything. `OP-01`, `OP-02`, `OP-04`, `OP-05` and `OP-06` were
already closed by the independent verification; this report adds only the reading that their purposes,
and not merely their cards, landed. What this round left open stays exactly where the graph has it:
`#OP-03` is open with its card `partial`, and the closing report's `#IV-01` … `#IV-05` are open and
unplanned. None of them is touched here.

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No rows are emitted because no finding is. A finding with no admissible expected effect is a defect of
the finding, per `references/review-lifecycle.md`; all five rows measured this round were admissible
and all five were re-read verbatim against the current tree.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still lists the two historical-only EFFs emitted
before the mutable-locus rule. They are not edited, reclassified, or consented to here, no
`## Finding decisions` section accompanies them, and they stay out of this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

Both refs remain open until an operator confirms; a live card still blocks rejection, and this
proposal cannot override planned work.

## Round-completion reading

Run from the repository root against the guide and the range supplied to this run,
`3c56408..57749725ee874f98082ddfff76328a8fb22bc3de`, using Step 6's script unmodified. Output
verbatim:

```text
3 collisions
  f4c7c29 IMPL-1+IMPL-3
  f4c7c29 IMPL-2+IMPL-3
  f4c7c29 IMPL-3+IMPL-4
```

The reading is recorded as it printed, and it is wrong about what it names — for two independent
reasons, both read here rather than assumed.

**The range is not this round's.** `git rev-list --count 3c56408..5774972` is **37** commits, and
`git log -1 3c56408` is `chore: stage table records the round-8 boundary guide in flight`
(2026-09-06 08:36). The range therefore spans rounds 8, 9 and 10. Round 10's own commits begin at
`850d8bc` (`chore: stage table records the round-10 boundary guide in flight`); its card commits are
`c86d9a4` (`IMPL-1`, `IMPL-2`, `IMPL-4`, `IMPL-11`, `IMPL-18` — one agent in sequence), `098715f`
(`IMPL-3`), `1cc5461` (`IMPL-5`), `d53d74a` (`IMPL-6`, `IMPL-9`), `5dbd2a2` (`IMPL-7`, `IMPL-8`,
`IMPL-10`), `a3ff0b3` (`IMPL-19`, `IMPL-20`) and `d03f916` (`IMPL-12`, `IMPL-14`, `IMPL-15`).

**The commit it names belongs to round 8, and is not a repair commit.** `f4c7c29` is
`chore: round 8 wave 1 — the integration writer's commit: context budget re-recorded, worker reports,
stage row`. Its body carries the sentence "Agent 1 (Sonnet 5 at xhigh, the D-15 default tier)
delivered IMPL-1, IMPL-2 and IMPL-4; Agent 2 (Opus 5 at xhigh, the ratified third attempt) delivered
IMPL-3" — a summary of who ran what in **round 8's** guide, and the entire source of the three pairs.
Those `IMPL-n` tokens name round-8 cards; the script matches a bare `IMPL-\d+` and has no notion of
which guide a token belongs to, nor of "repair". `git show --stat f4c7c29` touches `CLAUDE.md`, the
cycle stage table, two round-8 worker reports, `tests/fixtures/skill-behaviour/context-budget.json`
and `tests/test_skill_behaviour.py` — the context-budget re-record — and not one file owned by round
10's `IMPL-1`, `IMPL-2`, `IMPL-3` or `IMPL-4` (`start-impl/SKILL.md`,
`references/worker-execution-protocol.md`, `references/runtime-execution.md`, `tools/codex_wave.py`,
`tests/test_gate_reader_scope_contract.py`, `tests/test_report_content_contract.py`).

Supplementary, and clearly not the mandated line: the same unmodified script against the guide and
round 10's **own** range `850d8bc..57749725ee874f98082ddfff76328a8fb22bc3de` prints

```text
0 collisions
```

with the plan parsed as wave 1 = eight agents (`IMPL-1`/`IMPL-2`/`IMPL-4`/`IMPL-11`/`IMPL-18`;
`IMPL-3`; `IMPL-5`; `IMPL-6`/`IMPL-9`; `IMPL-7`/`IMPL-8`/`IMPL-10`; `IMPL-13`; `IMPL-16`/`IMPL-17`;
`IMPL-19`/`IMPL-20`) and wave 2 = one agent (`IMPL-12`/`IMPL-14`/`IMPL-15`) — so the tags are present,
`unmeasurable` does not apply, and no repair commit in this round touched a concurrent pair. Both
readings are recorded; the `## Review moment` line carries the mandated one verbatim, as Step 6
requires.

This paragraph emits no finding. It is a defect of a reading this skill performs, not of any finding
the source report closed, and inventing an `EFF-nn` for it would give the row a `Closed finding` cell
nothing could fill.

## Next step

`none`

## Handoff
- Source: `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21`; the five `Read how` cells of the source report's `## Expected effects` for `OP-01`, `OP-02`, `OP-04`, `OP-05` and `OP-06`, each extracted from the report's own bytes and run verbatim from the repository root, all exit 0, reproduced in full in `## Measurements`; the open set from `python3 references/finding_guard.py open --root .` -> `open findings: 165 / 1064`, exit 0, containing `#OP-03` and none of the other five; the independent structural re-reads of `start-impl/SKILL.md` lines 304 and 433, `references/worker-execution-protocol.md` line 187, `references/runtime-execution.md` lines 194, 199 and 216, `tools/codex_wave.py` `prune_writers` and its `--prune` registration, `tests/test_codex_wave.py`'s prune fixtures, `tools/lifecycle_gate_dispatch.py` `_commit_gated_plan`'s pre-commit refusals, and `guide-me/SKILL.md` lines 93, 100 and 191; the measured `start-impl/SKILL.md` payload 42,497 B against `TARGET_BYTES` 43,900 (headroom 1,403 B); the Step 6 reading over `3c56408..57749725ee874f98082ddfff76328a8fb22bc3de` plus `git log -1`/`git show --stat` on `f4c7c29` and `git rev-list --count` on the range, and the supplementary Step 6 reading over `850d8bc..57749725ee874f98082ddfff76328a8fb22bc3de`; the recomputed protected-admission envelope from `tools/round_evidence.py admitted-state` -> `tools/protected_runtime_record.py --state`, both exit 0
- Next: `none`
