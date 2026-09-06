# Outcome Review — operator findings 20260905-1922, delegation routing and admission coverage (second pass, `OP-03`)

## Review moment
- **Date:** 2026-09-06 04:10:11 +0200
- **Branch:** main
- **Commit:** `594712d4dbb6f8e47d401953066a1778ac93c291` — chore: stage table records round 6 verified (all five cards closed) and its IV-01
- **Source report:** `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md`
- **Guide:** `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930.md`, read from the closing report's `## Handoff` `Source:` field and never assumed. That field lists three entries — one guide, one implementation report (`…-impl-report-20260906-0314.md`) and one earlier verification report (`…-verify-report-20260905-2320.md`) — so exactly one guide is named and no disambiguation was needed. It agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 5 in source — 1 measured, 4 excluded (measured by the first outcome review of this same source report: 4)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent
- **Toolkit version:** 12.0.1
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, primary checkout, read-only until this report is written`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=max(standard/promoted, strongest closing rung)` — the closing report's own record reads `verifier_resolved_model=claude-opus-5`, `verifier_resolved_effort=xhigh`, so this run sits at that floor and is not downshifted, and `never economy` holds; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` (both read from this run's own native launch receipt, never from a report); `workspace_mode=primary checkout, no probe worktree allocated`; `expected_base=594712d4dbb6f8e47d401953066a1778ac93c291`; `started_head=594712d4dbb6f8e47d401953066a1778ac93c291`; `recovered_head=594712d4dbb6f8e47d401953066a1778ac93c291` (no recovery was needed, so started, recovered and admitted HEAD are one commit); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `head_tree=b8966cb3b85c70c1b4a2962bdd58d33189a88112`; `index_tree=b8966cb3b85c70c1b4a2962bdd58d33189a88112` (equal, read with `git rev-parse HEAD^{tree}` and `git write-tree`); `staged_paths=[]`, `tracked_worktree_diff=[]`, `untracked_paths=[]` — `git status --porcelain` printed 0 lines at admission; `no_history_run_id=a362f710de4ed1e9a` (this run's own `agentId`, distinct from the parent `sessionId` `f748a809-216c-47b0-9c7b-f3949655d274` a no-history run exists to exclude); `no_history_semantic_inputs=` the two ordered argument paths of this invocation, plus `references/untrusted-content.md` and the ban on reading implementation reasoning as evidence; `mechanical_launch_envelope=` the `direct_launch_receipt` reproduced verbatim below; `writer_terminal_evidence=` two duplicate-free terminal writers, `01a07431-5fcd-7183-a20c-824e4c282cb3` (`complete`, `clean`, `final_head` `81d644e90bb79d1af1ab1eba37e22ce0eb050e6c`, card `IMPL-3`) and `orchestrator:integration` (`complete`, `clean`, base `5197c0d63d0a8f5075037a9d12be970783ed2079` → `final_head` `594712d4dbb6f8e47d401953066a1778ac93c291`), each carrying its own `worker-terminal-receipt-v1`; `execution_owner=outcome-review:a362f710de4ed1e9a`; `verdict_owner=outcome-review:a362f710de4ed1e9a`; `fallback=none taken`; `escalation=none`. Admission is **granted**: every coordinate resolved from a code-owned artifact, none was typed from memory, and nothing was `not read` before semantic reading began.
- **Routing receipt:** source `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`; closing report `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md`. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 181 / 1026`, exit 0; **none** of this source report's five refs appears in it, so all five are closed and the still-open exclusion the first pass used no longer applies to `#OP-03`. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability `outcome measurement`; rung `claude-opus-5`/`xhigh`, at the `max(standard/promoted, strongest closing rung)` floor and never economy. Expected base `594712d4dbb6f8e47d401953066a1778ac93c291`; started HEAD the same commit; workspace the primary checkout with no managed probe worktree allocated and no commit, stage, stash, checkout, branch or reset performed by this run beyond staging its own report. Execution owner and verdict owner are both `outcome-review:a362f710de4ed1e9a`, which a direct fresh protected verifier may hold — neither is any admitted writer. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `0 collisions`
- **Cost vector:** tokens — read from this run's own native record and not estimated: 178 uncached input, 338,767 cache-creation input, 11,959,522 cache-read input, 18,248 output, summed over the 89 records that carry a `usage` object. Money — `unavailable`, not estimated; no pricing is recorded in the native record. Wall clock — admission issued `2026-09-06T01:58:24.160Z`; first repository read 03:58 local; admission derived, produced and validated 04:01–04:02 local; the `OP-03` `Read how` re-reading, its stale-control re-run and the supplementary substring census 04:02–04:03 local; the contract blame and refusal-name census 04:04 local; the new row's negative control and discrimination demonstration 04:05 local; Step 6 reading 04:06 local; report written 04:07–04:10 local; whole review about 12 minutes, no single reading longer than about two seconds. Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 aborted readings, 0 permission refusals. Counts — 3 admission tool invocations (`admitted-state`, `--state`, `--validate`), 1 open-set derivation, 1 published `Read how` cell executed verbatim, 1 re-run of that cell's own declared negative control, 1 substring census over the subject file, 1 CommonMark render of the source report's `## Expected effects` table, 2 `git log`/blame readings, 1 tracked-file sweep for the new row's control candidates, 1 negative control and 1 discrimination run for the new row, 1 Step 6 reading; 0 test suites, 0 installs, 0 builds, 0 mutations, 0 probe worktrees. Prompt/context bytes — launch brief 3,826 B; artifacts opened on disk: source report 23,274 B, closing report 49,902 B, guide 42,022 B, the first outcome review 36,243 B, `outcome-review/SKILL.md` 31,241 B, `references/untrusted-content.md` 3,421 B, for 186,103 B across the six files.

### Recomputed admission record, verbatim tool output

Derived, not copied. `python3 tools/round_evidence.py admitted-state --root . --collected <the round-6
collection whose writer union reaches HEAD> --runtime claude --native <this run's own agent JSONL>
--execution-owner outcome-review:a362f710de4ed1e9a --verdict-owner outcome-review:a362f710de4ed1e9a
--output <state.json>` exited 0; that state was passed **unchanged** to `python3
tools/protected_runtime_record.py --state <state.json> --runtime claude --native <same JSONL>`,
which exited 0 and printed the object below; `python3 tools/protected_runtime_record.py --validate
<that object> --runtime claude --native <same JSONL>` printed `valid` and exited 0. The native
record is this run's own launch receipt at
`~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/subagents/workflows/wf_de692d58-810/agent-a362f710de4ed1e9a.jsonl`;
its first `assistant` record carries `message.model` `claude-opus-5`, top-level `effort` `xhigh` and
`timestamp` `2026-09-06T01:58:24.160Z`, which is the `issued_at`/`admission_started_at` below.

```json
{"admission_started_at":"2026-09-06T01:58:24.160Z","admitted_writer_rows":[{"final_head":"81d644e90bb79d1af1ab1eba37e22ce0eb050e6c","joined_at":"2026-09-06T01:00:08.170484+00:00","owner":"01a07431-5fcd-7183-a20c-824e4c282cb3","terminal_receipt":{"actual_changed_paths":["tests/test_codex_thread.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"9960114b50e36c7439e31ff14be89833b1731a18","final_head":"81d644e90bb79d1af1ab1eba37e22ce0eb050e6c","owner":"01a07431-5fcd-7183-a20c-824e4c282cb3","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"594712d4dbb6f8e47d401953066a1778ac93c291","joined_at":"2026-09-06T01:58:04.037561+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round6-wave2-agent3-workstream-C-repair.md","docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-impl-report-20260906-0314.md","docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md"],"cards":[],"collector_status":"normal","expected_base":"5197c0d63d0a8f5075037a9d12be970783ed2079","final_head":"594712d4dbb6f8e47d401953066a1778ac93c291","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["01a07431-5fcd-7183-a20c-824e4c282cb3","orchestrator:integration"],"execution_owner":"outcome-review:a362f710de4ed1e9a","expected_base":"594712d4dbb6f8e47d401953066a1778ac93c291","issued_at":"2026-09-06T01:58:24.160Z","no_history_run_id":"a362f710de4ed1e9a","verdict_owner":"outcome-review:a362f710de4ed1e9a"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

The round-6 writer's producing commit is `81d644e90bb79d1af1ab1eba37e22ce0eb050e6c`, tree-equal to
the round's `W6` `5197c0d63d0a8f5075037a9d12be970783ed2079`; the orchestrator's integration writer
carries base `5197c0d63d0a8f5075037a9d12be970783ed2079` and final head
`594712d4dbb6f8e47d401953066a1778ac93c291`, which is the admitted HEAD and the commit every reading
below was taken at.

## Measurable set

This is the **second** outcome review of the same source report. The first,
`docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md`,
measured `#OP-01`, `#OP-02` and `#OP-04` as `achieved` and `#OP-05` as class C (emitting its
`#EFF-01`), and excluded `#OP-03` because `finding_guard.py open` still listed it — the closing
report of that round marked `IMPL-3` `partial`. Round 6 repaired `IMPL-3` and its verification
records the card `verified`, so `#OP-03` is the one finding this pass measures.

Re-derived here, not carried over: `python3 references/finding_guard.py open --root .` exits 0 and
prints `open findings: 181 / 1026`. Grepping its table for
`operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#` returns **0** rows,
so every one of `#OP-01`…`#OP-05` is closed. The closing report's `## Card verification` gives
`IMPL-3` the outcome `verified`; the other four cards are `not checked` **in this report only**,
each an explicit abstention over a card already `verified` on the previous chain head, and the
report's `## Verification chain` records the cumulative verified set as all five cards. So the
closed set is all five, and the exclusion below is not a lifecycle exclusion but a
**do-not-measure-twice** one: four of the five already have a measurement of record in the first
pass, and nothing they carry forward is lost — `#OP-05`'s class C travels forward as
`docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md#EFF-01`,
which this run's own open-set reading still lists as open (`unplanned`, `⚠️ med.`).

Reconciliation: 5 findings in the source report; 1 measured; 4 excluded with the reason named per
ref; 5 accounted for; 0 in neither list.

## How the `#OP-03` `Read how` cell was resolved

The row was rendered through CommonMark before it was run, because a published cell — not the
source line an author typed — is what a third party re-reads, and the first pass found `#OP-05`'s
row splitting on literal bars. Rendering `## Expected effects` with `MarkdownIt('commonmark')` and
the table plugin enabled:

| Finding | Row renders as | Third cell | Verdict |
|---|---|---|---|
| `#OP-03` | 4 cells | closed code span, 589 B | admissible |

The command survives rendering intact, the fourth cell is the recorded dict rather than a fragment
of a regex, and a third party can follow the cell and compare. The row also carries the proxy
declaration the shared contract requires — `proxy: substrings and a bounded-window regex; negative
control: tools/codex_thread.py → adapter_reads_child_threads: False`, executed at emission. Under
`references/review-lifecycle.md`, a negative control the reading *does* match is a defect **at
emission**; at emission this one did not match, so the row was admissible when committed and is
admissible now. What that control reads *today* is a measurement of this round and is recorded
under `## Measurements`, not a retroactive reclassification of the row.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-03` | A | whether the codex adapter reads child threads **and** whether the contract binds child evidence | `{'adapter_reads_child_threads': False, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}` | `{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}` | the row's own cell, extracted from the source line between `` `python3 -c `` and `` ` — proxy `` and run verbatim — reproduced below |

### `#OP-03` — the code half moved, the contract half did not

The cell was extracted from the source report's own line rather than retyped, then executed from the
repository root:

```text
$ python3 -c "import pathlib,re;p=pathlib.Path('tools/protected_runtime_record.py').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'adapter_reads_child_threads':any(k in p for k in ('subAgent','spawn_agent','parentThreadId')),'contract_documents_spawn_agent':'spawn_agent' in r,'contract_binds_child_evidence':any(re.search(r'child[^\n]{0,100}'+w,r) for w in ('rollout','evidence','record')),'control_adapter_read':len(p)>0})"
{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}
```

exit 0.

**What was delivered.** `adapter_reads_child_threads` moved `False` → `True`, and it moved for a real
reason rather than through the substring proxy going soft. Counted in the subject file now:

```text
$ python3 -c "import pathlib;p=pathlib.Path('tools/protected_runtime_record.py').read_text();print({k:p.count(k) for k in ('subAgent','spawn_agent','parentThreadId')})"
{'subAgent': 7, 'spawn_agent': 6, 'parentThreadId': 5}
```

exit 0. The adapter carries named machinery behind those counts — `_codex_spawned_thread_ids`,
`_codex_child_lineage`, `_codex_bound_rollouts`, `_delegated_children_unreadable` — and the bind
branch is the one wired live. The closing report's `PROBE-01` neutralised the adapter's
`parentThreadId` comparison and reddened `test_child_binding_refuses_missing_parent_path_or_readable_file`,
which is an independent demonstration that the binding is load-bearing rather than inert. This
review takes none of those values from that report: the counts above are its own reading, and the
probe row is cited only as the prior evidence it is.

**What did not move.** `contract_binds_child_evidence` reads `False` at emission and `False` now.
That is not an artifact of the bounded-window regex missing a soft wrap; the contract genuinely does
not bind a delegated child's evidence. `references/runtime-execution.md` contains exactly two lines
carrying the word `child`:

```text
$ grep -n 'child' references/runtime-execution.md
426:reasoning selectors, resolve and record both for each child rather than inheriting a wave-wide pair.
720:token accepted at launch. A Codex in-session multi-agent launch may expose child `model` and
```

exit 0. Line 720 continues, two lines on: *"…leaving room for the code-owned resolver, grants, and
evidence contract that own their eventual admission."* The contract still describes child admission
as future work. Meanwhile the refusal the shipped code raises by name appears in no reference or
skill file at all:

```text
$ git grep -n 'DELEGATED_CHILDREN_UNREADABLE\|bound_rollouts\|child rollout' -- references/ start-impl/ impl-verify/
```

exit 1, no output.

The order is measured, not inferred. The "eventual admission" sentence was landed by round 4's
`IMPL-6` in `7a1c48e` (`2026-09-05 15:56:20 +0200`); the adapter's child reading landed in `a804598`
(`2026-09-05 21:25:11 +0200`), and `git merge-base --is-ancestor 7a1c48e a804598` exits 0. The
sentence predates the code by about five and a half hours and was never revised, because `IMPL-3`'s
declared scope does not include `references/runtime-execution.md`.

**Why this is class A and not `achieved`.** The row's Observable names two questions and its
`Value at emission` records both answers. One answer changed; one did not, and the one that did not
is the half `CLAUDE.md` makes `references/runtime-execution.md` the sole owner of — "Runtime
task-class routes, authority/capability floors, … and fail-closed fallback are owned solely by
`references/runtime-execution.md`". The direction is stated plainly rather than averaged away: the
finding's own `## Execution preview` success check names only `adapter_reads_child_threads`, the
card's DoD line 3 inherited exactly that, and both were met — this is not an accusation against the
card or its verification, and `IMPL-3` conformed. What a conformance closure cannot express is that
the contract half of the same reading is unchanged, so the `EFF-01` row below carries it, and the
row's subject is that surviving gap alone.

**The row's declared negative control no longer discriminates.** Re-run now with
`tools/codex_thread.py` substituted for the subject file, exactly as the cell's control names:

```text
$ python3 -c "import pathlib,re;p=pathlib.Path('tools/codex_thread.py').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'adapter_reads_child_threads':any(k in p for k in ('subAgent','spawn_agent','parentThreadId')),'contract_documents_spawn_agent':'spawn_agent' in r,'contract_binds_child_evidence':any(re.search(r'child[^\n]{0,100}'+w,r) for w in ('rollout','evidence','record')),'control_adapter_read':len(p)>0})"
{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}
```

exit 0 — `adapter_reads_child_threads` reads `True` where the cell recorded `False`. The control file
is *correct* to read `True`: `IMPL-3`'s own `What to do` item 2 put the children's thread ids and
rollout paths into `tools/codex_thread.py`, so the repair moved its own control. This is the
`CLAUDE.md` gotcha "an expected-effect observable can be invalidated by a *sibling card in its own
package*", in its cheapest form yet — invalidated by the **same** card. It is recorded here as a
reading, not as a reclassification: the control's status is fixed at emission, the row stays
admissible, and no `EFF-nn` is emitted for it, because the finding it belongs to is closed and its
committed row is immutable. The practical consequence is narrow and worth naming once: a third pass
re-reading `#OP-03` gets no discrimination from that control and must, as this pass did, count the
substrings in the subject file instead.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-01` | already measured — `achieved` in the first outcome review of this source report | `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md` `## Measurements`; re-measuring it here would produce a second reading of the same closure and reconcile against no report |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-02` | already measured — `achieved` in the first outcome review of this source report | as above |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-04` | already measured — `achieved` in the first outcome review of this source report | as above |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-05` | already measured — class C in the first outcome review, which emitted `#EFF-01` for it | that report's `#EFF-01` is still open in this run's own reading of `python3 references/finding_guard.py open --root .` (`unplanned`, `⚠️ med.`), so the defect travels forward and nothing is lost by not re-measuring it |

No finding of the source report is excluded as still open: this run's open-set reading returns zero
rows for the report. No finding is excluded as `rejected`, `not checked`, `partial`, `failed` or
`blocked`.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | A | ⚠️ med. | `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-03` | `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930.md#IMPL-3` | The card conformed and its code half landed — the adapter binds a spawned child's rollout to the root's writer row, and a mutation of that binding reddens a named test. The second half of the finding's own observable did not move: `contract_binds_child_evidence` reads `False` at emission and `False` now, and the reason is substantive rather than a proxy miss. `references/runtime-execution.md` — which `CLAUDE.md` names the sole owner of delegated-execution rules — still says child admission is owned by a "code-owned resolver, grants, and evidence contract that own their **eventual** admission", a sentence landed by `7a1c48e` five and a half hours **before** `a804598` landed the binding and never revised, because `IMPL-3`'s declared scope excludes that file. The refusal the shipped code raises by name, `DELEGATED_CHILDREN_UNREADABLE`, appears in no file under `references/`, `start-impl/` or `impl-verify/`. The contract therefore contradicts the system it owns: a reader planning delegated work is told child evidence is future work, while the code already binds it and fail-closes without it. This repository has already paid for exactly this failure mode in exactly this file — `#OP-01`'s entire premise was a stale dated section of `references/runtime-execution.md` that pinned every tier to one model for three rounds with nothing able to redden. | Write the landed rule into `references/runtime-execution.md` beside the delegated-launch text it already owns: a delegated root's spawned children each carry their own writer row bound by `parentThreadId`, with their own accepted model and effort recorded beside the root's, and a root whose children cannot be read is refused by name (`DELEGATED_CHILDREN_UNREADABLE`) rather than admitted. Replace the "eventual admission" clause, which is now false. Pin the sentence with a reader in `tests/test_runtime_execution_contract.py` in the shape that file already uses, so deleting it reddens by name — the delivered code is not self-documenting to a planner who reads only the contract. This is prose plus one reader, not a second mechanism: no new state store, no second evidence contract, and no change to the shipped binding or its refusal. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260906-0410.md#EFF-01` | the `contract_binds_child_evidence` key of `#OP-03`'s own reading — whether `references/runtime-execution.md` binds a delegated child's evidence — with the other three keys retained as inherited context | `python3 -c "import pathlib,re;p=pathlib.Path('tools/protected_runtime_record.py').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'adapter_reads_child_threads':any(k in p for k in ('subAgent','spawn_agent','parentThreadId')),'contract_documents_spawn_agent':'spawn_agent' in r,'contract_binds_child_evidence':any(re.search(r'child[^\n]{0,100}'+w,r) for w in ('rollout','evidence','record')),'control_adapter_read':len(p)>0})"` — run from the repository root; inherited verbatim from the finding this row measures. proxy: a bounded 100-character window after the word `child`, matched against three words; negative control: `references/worker-execution-protocol.md` substituted for the contract (a tracked contract file that names children twice and binds no child evidence) → `contract_binds_child_evidence: False`, executed at emission, exit 0 — the reading does not match it. Discrimination, also executed at emission: the same command with `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930.md` substituted for the contract returns `contract_binds_child_evidence: True`, exit 0, so the recorded `False` is a reading and not a constant. | `{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}` |

The observable's locus is `references/runtime-execution.md`, a live mutable reference file, not a
committed lifecycle artifact, so the row satisfies the mutable-post-emission-locus rule and needs no
baseline-only treatment.

## Round-completion reading

Step 6 was run from the repository root against the guide and the round's range `9960114..9c88986`,
and its output is recorded verbatim:

```text
0 collisions
```

That is a measurement and not an abstention. The guide's `## Execution plan` carries both tags the
reading needs — three `### Guide execution wave N` headings and `- **Agent n — …** — IMPL-x` card
lists — so the reading resolved concurrent pairs rather than printing `unmeasurable - no per-wave
agent card tags`. Exactly one concurrent pair exists in the plan: wave 1 ran `IMPL-1` in Agent 1 and
`IMPL-4` in Agent 2. Waves 2 and 3 carry a single agent each, so their cards are sequential and by
definition not concurrent pairs. The two commits in the range are `5197c0d` (`[IMPL-3 repair]`) and
`9c88986` (the integration writer's commit); neither names both `IMPL-1` and `IMPL-4`, so no repair
commit of this round had to fix a packing error.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still exposes the two historical-only EFFs the
skill names. Nothing here edits, reclassifies or closes them, and this block is proposal-only: it
creates no lifecycle state and is deliberately outside Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260906-0410.md`

## Handoff
- Source: `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`, `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: measured at `594712d4dbb6f8e47d401953066a1778ac93c291`, which equals the expected base, the integration writer's `final_head` and the started HEAD; tree clean at admission, `head_tree == index_tree == b8966cb3b85c70c1b4a2962bdd58d33189a88112`. Admission recomputed end to end — `python3 tools/round_evidence.py admitted-state …` exit 0 over the round-6 collection whose writer union is `01a07431-5fcd-7183-a20c-824e4c282cb3` (`81d644e…`, card `IMPL-3`, tree-equal to `W6` `5197c0d…`) plus `orchestrator:integration` (`5197c0d…` → `594712d…`), then `python3 tools/protected_runtime_record.py --state <state.json> --runtime claude --native <this run's own agent JSONL>` exit 0, then `--validate` printing `valid`, exit 0; no coordinate hand-typed. Open set: `python3 references/finding_guard.py open --root .` exit 0, `open findings: 181 / 1026`, zero rows for this source report, so all five refs are closed. Readings: the `#OP-03` `Read how` cell extracted from the source line and run verbatim from the repository root, exit 0; its declared negative control re-run, exit 0; the subject file's substring census, exit 0; `grep -n 'child' references/runtime-execution.md`, exit 0; `git grep` for the refusal name across `references/`, `start-impl/` and `impl-verify/`, exit 1 with no output; `git log -1` on `7a1c48e` and `a804598` and `git merge-base --is-ancestor 7a1c48e a804598`, exit 0; the new `EFF-01` row's negative control (`references/worker-execution-protocol.md`) and its discrimination run (the guide substituted), both exit 0. Round-completion reading: `0 collisions` over `9960114..9c88986`. No test suite, install, build, probe worktree or mutation was run by this review, and nothing but this report was staged.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260906-0410.md`
