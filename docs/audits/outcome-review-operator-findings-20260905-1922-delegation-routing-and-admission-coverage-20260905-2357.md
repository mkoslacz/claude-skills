# Outcome Review — operator findings 20260905-1922, delegation routing and admission coverage

## Review moment
- **Date:** 2026-09-05 23:57:00 +0200
- **Branch:** main
- **Commit:** `c47b3ec5361664534278168c803cf21878fd616c` — ledger: O(5) — 183 open, left empty against O(4), four round-5 targets closed inside the round, stall 1 of 2, continue under D-12
- **Source report:** `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md`
- **Guide:** `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930.md`, read from the closing report's `## Handoff` `Source:` field. That field lists three entries — one guide, one implementation report (`…-impl-report-20260905-2229.md`) and the literal `none` — so exactly one guide is named and no disambiguation was needed. It agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 5 in source — 4 measured, 1 excluded (still open: 1)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent
- **Toolkit version:** 12.0.1
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, primary checkout, read-only until the report is written`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=max(standard/promoted, strongest closing rung)` — the closing report's own record reads `verifier_resolved_model=claude-opus-5`, `verifier_resolved_effort=xhigh`, so this run sits at that floor and is not downshifted; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` (both read from this run's own native launch receipt, never from a report); `workspace_mode=primary checkout, no probe worktree allocated`; `expected_base=c47b3ec5361664534278168c803cf21878fd616c`; `started_head=c47b3ec5361664534278168c803cf21878fd616c`; `recovered_head=c47b3ec5361664534278168c803cf21878fd616c` (no recovery was needed, so started, recovered and admitted HEAD are one commit); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=c47b3ec5361664534278168c803cf21878fd616c`; `head_tree=6d02c4912cb5d706d38320b3df6ffee36c07a59e`; `index_tree=6d02c4912cb5d706d38320b3df6ffee36c07a59e` (equal, read with `git rev-parse HEAD^{tree}` and `git write-tree`); `staged_paths=[]`, `tracked_worktree_diff=[]`, `untracked_paths=[]` — `git status --porcelain` printed 0 lines at admission; `no_history_run_id=afa397a6a6299b271` (this run's own `agentId`, distinct from the parent `sessionId` `f748a809-216c-47b0-9c7b-f3949655d274` a no-history run exists to exclude); `no_history_semantic_inputs=` the two ordered argument paths of this invocation plus `references/untrusted-content.md` and the ban on reading implementation reasoning as evidence; `mechanical_launch_envelope=` the `direct_launch_receipt` reproduced verbatim below; `writer_terminal_evidence=` two duplicate-free terminal writers, `01a0730c-83a0-7391-b92f-fb9f616b8929` (`complete`, `clean`, `final_head` `fa6c60ae3293d3c434bc536df82d1689203fcc02`, cards `IMPL-2`/`IMPL-5`) and `orchestrator:integration` (`complete`, `clean`, `final_head` `c47b3ec5361664534278168c803cf21878fd616c`), each carrying its own `worker-terminal-receipt-v1`; `execution_owner=outcome:outcome-review-20260905-2346`; `verdict_owner=outcome:outcome-review-20260905-2346`; `fallback=none taken`; `escalation=none`. Admission is **granted**: every coordinate resolved from a code-owned artifact, none was typed from memory, and nothing was `not read` before semantic reading began.
- **Routing receipt:** source `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`; closing report `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md`. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 183 / 1021`, exit 0; of this source report's five refs exactly one, `#OP-03`, appears in it, and `#OP-01`, `#OP-02`, `#OP-04`, `#OP-05` do not. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability `outcome measurement`; rung `claude-opus-5`/`xhigh`, at the `max(standard/promoted, strongest closing rung)` floor and never economy. Expected base `c47b3ec5361664534278168c803cf21878fd616c`; started HEAD the same commit; workspace the primary checkout with no managed probe worktree allocated and no commit, stage, stash, checkout, branch or reset performed by this run beyond staging its own report. Execution owner and verdict owner are both `outcome:outcome-review-20260905-2346`, which a direct fresh protected verifier may hold — neither is any admitted writer. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `0 collisions`
- **Cost vector:** tokens — runtime-reported uncached/cached input and output counts are `unavailable` to this session and are not estimated. Money — `unavailable`, not estimated. Wall clock — admission issued `2026-09-05T21:45:45.034Z`; first repository read 23:45 local; admission derived, produced and validated 23:47–23:53 local; the three admissible `Read how` re-readings 23:50 local; the supplementary raw-source reading and the new row's reading and negative control 23:50–23:54 local; the discrimination demonstration 23:51–23:54 local; Step 6 reading 23:52 local; report written 23:55–23:57 local; whole review about 12 minutes, no single reading longer than about two seconds. Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 aborted readings, 1 permission refusal (one compound Bash call was denied and was re-issued as three smaller calls; no reading was lost or changed). Counts — 3 admission tool invocations (`admitted-state`, `--state`, `--validate`), 1 open-set derivation, 3 published `Read how` cells executed verbatim, 1 supplementary raw-source reading, 1 new-row reading, 1 negative control, 2 discrimination runs against a scratch copy outside the repository, 1 Step 6 reading; 0 test suites, 0 installs, 0 builds, 0 mutations, 0 probe worktrees. Prompt/context bytes — launch brief `outcome-prompt.final.md` 3,371 B; artifacts opened on disk: source report 23,274 B, closing report 77,646 B, guide 42,022 B, `outcome-review/SKILL.md` 31,241 B, `references/untrusted-content.md` 3,421 B, for 180,975 B across the six files.

### Recomputed admission record, verbatim tool output

Derived, not copied. `python3 tools/round_evidence.py admitted-state --root . --collected <the round-5 collection whose writer union reaches HEAD> --runtime claude --native <this run's own agent JSONL> --execution-owner outcome:outcome-review-20260905-2346 --verdict-owner outcome:outcome-review-20260905-2346 --output <state.json>` exited 0; that state was passed **unchanged** to `python3 tools/protected_runtime_record.py --runtime claude --native <same JSONL> --state <state.json>`, which exited 0 and printed the object below; `python3 tools/protected_runtime_record.py --validate <that object> --runtime claude --native <same JSONL>` printed `valid` and exited 0. The native record is this run's own launch receipt at `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/subagents/workflows/wf_6e0e829f-baa/agent-afa397a6a6299b271.jsonl`; its first `assistant` record carries `message.model` `claude-opus-5`, top-level `effort` `xhigh` and `timestamp` `2026-09-05T21:45:45.034Z`, which is the `issued_at`/`admission_started_at` below.

```json
{"admission_started_at":"2026-09-05T21:45:45.034Z","admitted_writer_rows":[{"final_head":"fa6c60ae3293d3c434bc536df82d1689203fcc02","joined_at":"2026-09-05T20:12:55.616195+00:00","owner":"01a0730c-83a0-7391-b92f-fb9f616b8929","terminal_receipt":{"actual_changed_paths":["impl-verify/SKILL.md","references/runtime-execution.md","start-impl/SKILL.md","tests/test_codex_wave.py","tests/test_lightweight_contract.py","tests/test_runtime_execution_contract.py","tools/codex_wave.py"],"cards":["IMPL-2","IMPL-5"],"collector_status":"normal","expected_base":"e6966575f7670bba9b3843798d0a2522f00047f9","final_head":"fa6c60ae3293d3c434bc536df82d1689203fcc02","owner":"01a0730c-83a0-7391-b92f-fb9f616b8929","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c47b3ec5361664534278168c803cf21878fd616c","joined_at":"2026-09-05T21:45:17.428950+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round5-wave3-agent4-workstream-B.md","docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-impl-report-20260905-2229.md","docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"6e026bdff558284137953bdc7156df491c47585f","final_head":"c47b3ec5361664534278168c803cf21878fd616c","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["01a0730c-83a0-7391-b92f-fb9f616b8929","orchestrator:integration"],"execution_owner":"outcome:outcome-review-20260905-2346","expected_base":"c47b3ec5361664534278168c803cf21878fd616c","issued_at":"2026-09-05T21:45:45.034Z","no_history_run_id":"afa397a6a6299b271","verdict_owner":"outcome:outcome-review-20260905-2346"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

The wave-3 writer's own commit is `fa6c60ae3293d3c434bc536df82d1689203fcc02`; the orchestrator's
integration writer carries base `6e026bdff558284137953bdc7156df491c47585f` and final head
`c47b3ec5361664534278168c803cf21878fd616c`, which is the admitted HEAD and the commit every reading
below was taken at.

## Measurable set

The source report emits five findings, `OP-01` … `OP-05`. Membership was decided by two readings and
by nothing else:

1. `python3 references/finding_guard.py open --root .` (exit 0, `open findings: 183 / 1021`) lists
   `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-03`
   as `verification open`, severity `medium`, evidence
   `…-verify-report-20260905-2320.md:partial`. It lists none of the other four. `OP-03` is therefore
   still open and out of scope.
2. The closing report's `## Card verification` table gives `IMPL-1` `verified`, `IMPL-2` `verified`,
   `IMPL-3` `partial`, `IMPL-4` `verified`, `IMPL-5` `verified`. The guide's per-card `**Source:**`
   lines map `IMPL-1 → OP-01`, `IMPL-2 → OP-02`, `IMPL-3 → OP-03` (plus a second source,
   `…-verify-report-20260905-1840.md#IV-02`), `IMPL-4 → OP-04`, `IMPL-5 → OP-05`. The two readings
   agree: the one card the closing report did not close is the one card whose finding is still open.

Measured: `OP-01`, `OP-02`, `OP-04`, `OP-05`. Excluded: `OP-03`. 4 + 1 = 5, the source report's whole
finding list; nothing measurable was skipped.

No finding of this source report was closed by an operator `rejected` or `landed` decision row —
`docs/audits/operator-decisions-*.md` carries no row naming any of the five — so no decision-row
`Read how` was re-read here.

## How the `Read how` cells were resolved

The source report carries a complete `## Expected effects` section with one row per finding, so the
class-C "no section at all" path does not apply and each row was judged on its own.

Every command below was taken from the report's own cell, run from the repository root at
`c47b3ec5361664534278168c803cf21878fd616c`, and its output recorded verbatim. No value was taken
from the guide, the implementation report or the closing report; those are conformance evidence by
construction and reading them again would measure the same thing twice.

The rows were read through the repository's own CommonMark implementation (`markdown_it`, the
runtime dependency `CLAUDE.md` names), not by eye — which is how the `OP-05` row's defect surfaced.
Four of the five rows yield four cells whose third cell is a closed code span; `OP-05`'s does not.

| Finding | Row renders as | Third cell | Verdict |
|---|---|---|---|
| `#OP-01` | 4 cells | closed code span, 661 B | admissible |
| `#OP-02` | 4 cells | closed code span, 619 B | admissible |
| `#OP-03` | 4 cells | closed code span, 458 B | not read here — the finding is excluded as still open |
| `#OP-04` | 4 cells | closed code span, 309 B | admissible |
| `#OP-05` | 8 source cells collapsed into the table's 4 columns | unterminated code span, truncated at the first literal bar | inadmissible — class C |

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-01` | achieved | whether any tool resolves a tier to a pair, whether the advisory table routes `high` to Sol, and how many distinct models the delegated grants pin | `{'tools_resolve_a_tier_to_a_pair': False, 'advisory_table_routes_high_to_sol': True, 'distinct_models_pinned_by_grants': ['gpt-6-astra'], 'control_grants_exist': True}` | `{'tools_resolve_a_tier_to_a_pair': True, 'advisory_table_routes_high_to_sol': True, 'distinct_models_pinned_by_grants': ['gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-6-astra'], 'control_grants_exist': True}` | the row's own cell, run verbatim — reproduced under `OP-01` below |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-02` | achieved | whether any delivery text names launching several delegated agents of one wave concurrently, against the collector that already accepts many captures | `{'start_impl_names_one_thread_or_worktree_per_agent': False, 'contract_names_parallel_delegated_agents': False, 'collect_accepts_many_captures': True, 'control_start_impl_read': True}` | `{'start_impl_names_one_thread_or_worktree_per_agent': True, 'contract_names_parallel_delegated_agents': True, 'collect_accepts_many_captures': True, 'control_start_impl_read': True}` | the row's own cell, run verbatim — reproduced under `OP-02` below |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-04` | achieved | whether the dispatcher's commit path takes or requires an integration capture | `{'then_commit_takes_a_capture': False, 'then_commit_exists': True, 'control_dispatcher_read': True}` | `{'then_commit_takes_a_capture': True, 'then_commit_exists': True, 'control_dispatcher_read': True}` | the row's own cell, run verbatim — reproduced under `OP-04` below |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-05` | C | none readable — the published row's fourth cell is a regex fragment and its third cell is an unterminated code span | inadmissible | inadmissible | this skill's admissibility check, plus the CommonMark render reproduced under `OP-05` below |

This table is not parsed by the lossless checker and mints no identity. Three rows are `achieved` —
a measured no-finding outcome — and the fourth has its matching `EFF-01` row below, so nothing here
is lost work.

### `OP-01` — achieved

Command, exactly the bytes of the row's `Read how` cell:

```bash
python3 -c "import json,pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();t=pathlib.Path('tools/tier_honouring.py').read_text()+pathlib.Path('tools/launch_preconditions.py').read_text();a=json.loads(pathlib.Path('.claude/settings.json').read_text())['permissions']['allow'];g=[x for x in a if 'codex' in x and '--model' in x];print({'tools_resolve_a_tier_to_a_pair':any(('def resolve_'+n) in t for n in ('codex_pair','pair','tier')),'advisory_table_routes_high_to_sol':bool(re.search(r'.high. .[^\n]*Sol',r)),'distinct_models_pinned_by_grants':sorted({re.search(r'--model (\S+)',x).group(1) for x in g}),'control_grants_exist':len(a)>0})"
```

Output, exit 0:

```text
{'tools_resolve_a_tier_to_a_pair': True, 'advisory_table_routes_high_to_sol': True, 'distinct_models_pinned_by_grants': ['gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-6-astra'], 'control_grants_exist': True}
```

Both keys the finding was about moved. `tools_resolve_a_tier_to_a_pair` was `False` at emission and
is `True` now: something in `tools/tier_honouring.py` or `tools/launch_preconditions.py` now defines
a resolver the reading recognises, which is the mechanism `OP-01` said was missing — "no function in
`tools/` resolves a tier to a pair". `distinct_models_pinned_by_grants` was the single-element
`['gpt-6-astra']` and is now the four models the advisory table routes to, which is the second half
of what `OP-01` asked for — "one exact grant per routed model, never a wildcard" — with no wildcard
in the reading. `advisory_table_routes_high_to_sol` was already `True` at emission and is unchanged,
exactly as the row intended; `control_grants_exist` is the row's own liveness control and stays
`True`.

The purpose behind the finding, and not only its card, landed: the single pinned pair the operator
objected to is gone from the observable the finding named.

One fact belongs beside this reading and deliberately does **not** become a row here. The closing
report emits `…-verify-report-20260905-2320.md#IV-01`, which records that the eight delivered grants
carry one sandbox per routed model, so no model the table routes to can be launched read-only. That
ref is already in the open set as `unplanned`, so the cost is addressable and travels forward on its
own identity; minting a second one here would duplicate it. It is named only so a later reader is
not left to rediscover that `OP-01`'s effect landed with a consequence already under management.

### `OP-02` — achieved

Command, exactly the bytes of the row's `Read how` cell:

```bash
python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();t=pathlib.Path('tools/round_evidence.py').read_text();print({'start_impl_names_one_thread_or_worktree_per_agent':any(re.search(r'one (delegated )?'+w+' per agent',s) for w in ('thread','launch','worktree','workspace')),'contract_names_parallel_delegated_agents':bool(re.search(r'parallel[^\n]{0,120}delegated',r) or re.search(r'delegated[^\n]{0,120}parallel',r)),'collect_accepts_many_captures':bool(re.search(r'--capture.{0,40}append',t)),'control_start_impl_read':len(s)>0})"
```

Output, exit 0:

```text
{'start_impl_names_one_thread_or_worktree_per_agent': True, 'contract_names_parallel_delegated_agents': True, 'collect_accepts_many_captures': True, 'control_start_impl_read': True}
```

Both prose keys moved `False` → `True`, which is what the source report's own `Execution preview`
said success would look like. `collect_accepts_many_captures` was already `True` — the evidence side
always accepted N writers, and the finding's whole point was that the launch side did not say how N
agents are started — and `control_start_impl_read` is the liveness control. The observable moved in
the direction the finding wanted, so the class is `achieved`.

### `OP-04` — achieved

Command, exactly the bytes of the row's `Read how` cell:

```bash
python3 -c "import pathlib;t=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();i=t.index('def _commit_gated_plan');body=t[i:i+3000];print({'then_commit_takes_a_capture':('round_evidence' in body) or ('capture' in body),'then_commit_exists':'--then-commit' in t,'control_dispatcher_read':len(t)>0})"
```

Output, exit 0:

```text
{'then_commit_takes_a_capture': True, 'then_commit_exists': True, 'control_dispatcher_read': True}
```

`then_commit_takes_a_capture` was `False` at emission and is `True` now, inside the commit
function's own body — the mechanism `OP-04` named as missing, the one whose absence made the next
admission refuse by construction. `then_commit_exists` and `control_dispatcher_read` are the row's
controls and are unchanged.

### `OP-05` — C, the finding's own expected-effect row is inadmissible

The published row carries four literal bar characters inside its `Read how` cell: the regex
alternations separating `before` from `prior to`, and `launch` from `verifier`, each written twice.
In a Markdown table a raw bar ends the cell — a code span does not protect it, because the row is
split into cells before inline parsing runs — so the row a reader sees is not the row the author
wrote. Read with the repository's own CommonMark implementation:

```bash
python3 -c "import pathlib;from markdown_it import MarkdownIt;t=pathlib.Path('docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md').read_text();md=MarkdownIt('commonmark').enable('table');cells=[x.content for x in md.parse('## Expected effects'+t.split('## Expected effects')[1].split('## Execution preview')[0]) if x.type=='inline'];i=[n for n,c in enumerate(cells) if c.count('#OP-05')][0];print(repr(cells[i+2][:96]));print(repr(cells[i+3]))"
```

Output, exit 0:

```text
'`python3 -c "import pathlib,re;v=pathlib.Path(\'impl-verify/SKILL.md\').read_text();s=pathlib.Path'
'prior to)[^.]{0,80}(launch'
```

The third cell — `Read how` — is truncated mid-string at the first bar, and its opening backtick
never closes, so it does not even render as code. The fourth cell — `Value at emission`, the cell
this skill compares against — is the regex fragment `prior to)[^.]{0,80}(launch`. Everything after
it, the real recorded dict included, falls into columns five through eight that the table's header
does not have, and the renderer drops it. The other four rows of the same section render as four
cells each, so this is one row's defect and not the section's shape.

`references/review-lifecycle.md` `## Expected effects` names this as one of four shapes that are
inadmissible whatever else they satisfy: a literal bar in any cell, which splits the row the reader
sees, and whose prescribed fix is the entity `&#124;`. Both halves of that section's admissibility
definition fail here: a third party cannot follow the `Read how` — it is a syntactically invalid
fragment — and cannot get a value comparable to `Value at emission`, because a regex fragment is not
a value. The defect belongs to the finding, not to the implementation, which is class C.

The toolkit's own checker does not catch it. `references/finding_guard.py` `_validate_effects`
refuses a row with **fewer** than four cells and refuses an empty observable, read-how or value
cell; an eight-cell row whose fourth cell happens to be non-empty passes both tests:

```bash
python3 -c "import pathlib,sys;sys.path.insert(0,'references');import finding_guard as G;print(G.parse_artifact(pathlib.Path('.'),pathlib.Path('docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md')).errors)"
```

```text
[]
```

**Recorded, and deliberately not used to change the class.** The command reconstructed from the
report's raw bytes — the one the author meant, before the table split it — was also run from the
repository root and returned, exit 0:

```text
{'impl_verify_requires_admission_before_launch': True, 'start_impl_requires_admission_before_launch': True, 'control_both_read': True}
```

against `{'impl_verify_requires_admission_before_launch': False, 'start_impl_requires_admission_before_launch': False, 'control_both_read': True}` at emission. So the substance `OP-05` asked for is on
the tree. That reading is supplementary evidence about the subject and is **not** the row's reading:
getting it required reconstructing a cell from source bytes the rendered table does not carry, which
is exactly the work an admissible row exists to make unnecessary. The class stays `C`, because the
class is a property of the row, not of the tree — and a later reader who trusts the published fourth
cell will compare a regex fragment against whatever the reading returns and conclude nothing.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-03` | still open | `python3 references/finding_guard.py open --root .` (exit 0) lists it as `verification open`, severity `medium`, evidence `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md:partial`. The closing report's `## Card verification` row for `IMPL-3` is `partial` — its DoD line 4 first half does not hold — and a `partial` is not a closure, so there is no effect claim to measure. The work travels forward at the lifecycle level: the closing report's `## Recommendation` names the exact repair set `IMPL-3` on the same guide. |

Nothing measurable was skipped: 4 measured + 1 excluded = the source report's 5 findings. No finding
of this report was closed by an operator `rejected` or `landed` decision row — no
`docs/audits/operator-decisions-*.md` names any of the five refs — so no decision row's `Read how`
and `Value at decision` cells were owed a re-reading here.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-05` | `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930.md#IMPL-5` | The finding's `## Expected effects` row carries four raw bar characters inside its `Read how` cell, so CommonMark splits the row before inline parsing and the published fourth cell — the `Value at emission` this skill compares against — reads `prior to)[^.]{0,80}(launch` instead of the recorded dict, while the third cell is a truncated, unterminated code span that cannot be run. `references/review-lifecycle.md` names a literal bar in any cell as inadmissible whatever else the row satisfies. The implementation is not the subject: the substance did land, and the supplementary reconstructed reading returns `True`/`True`. The subject is that the row cannot be re-read as published, so the closure carries no falsifiable claim forward. The shipped checker does not see it — `_validate_effects` refuses fewer than four cells and empty cells, and an eight-cell row with a non-empty fourth cell passes both. | Two moves, neither of which edits the committed row. (1) Re-emit the `OP-05` effect on a fresh source finding with the alternation bars written as the entity `&#124;`, or with a reading that carries no bar at all; the corrected reader travels forward on the new finding exactly as the shared contract prescribes for a broken reader in an immutable report. (2) Close the class where it can be closed: make `_validate_effects` in `references/finding_guard.py` refuse an `## Expected effects` row whose CommonMark cell count exceeds four, naming the ref. Measured here against a scratch copy outside the repository: a four-line addition at that site turns this row's `guard_report_errors` from `[]` into `['## Expected effects: …#OP-05 row carries a literal bar']`, and repairing only the bars inside the source row's code span turns `op05_rendered_value_at_emission` into the recorded dict — so both halves of the reading below move, and neither needs the immutable report to change. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md#EFF-01` | the `Value at emission` cell CommonMark yields for the `OP-05` row of the source report, and the complete error list the shipped `finding_guard.parse_artifact` returns for that report | `python3 -c "import pathlib,sys;sys.path.insert(0,'references');import finding_guard as G;from markdown_it import MarkdownIt;p=pathlib.Path('docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md');t=p.read_text();md=MarkdownIt('commonmark').enable('table');cells=[x.content for x in md.parse('## Expected effects'+t.split('## Expected effects')[1].split('## Execution preview')[0]) if x.type=='inline'];i=[n for n,c in enumerate(cells) if c.count('#OP-05')][0];print({'op05_rendered_value_at_emission':cells[i+3],'guard_report_errors':G.parse_artifact(pathlib.Path('.'),p).errors})"` — run from the repository root. proxy: the row is located by the substring `#OP-05` in a rendered cell and then read at ordinal offset 3; negative control: `#OP-99` substituted for it, executed at emission → `IndexError: list index out of range`, exit 1 — the locator refuses a ref that is not there rather than selecting a neighbouring row. | `{'op05_rendered_value_at_emission': 'prior to)[^.]{0,80}(launch', 'guard_report_errors': []}` |

The row's mutable post-emission locus is the second key: `_validate_effects` in
`references/finding_guard.py` is live, tracked code, and the recommendation's move (2) is what turns
`guard_report_errors` into a named refusal. The first key reads a committed lifecycle artifact and
is retained as **baseline evidence only**, never as the sole observable — it is what makes the
comparison legible, and it moves only if the class is repaired at emission on a future report rather
than here. Both halves were shown to discriminate before this row was written: against a scratch
copy of `references/finding_guard.py` carrying the four-line refusal, the second key returned
`['## Expected effects: docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-05 row carries a literal bar', '## Expected effects: every emitted finding needs one row; missing: …#OP-05']`;
against a scratch copy of the report whose code-span bars are written as the entity, the first key
returned `` `{'impl_verify_requires_admission_before_launch': False, 'start_impl_requires_admission_before_launch': False, 'control_both_read': True}` ``, the dict the author recorded. Neither scratch copy
is in the repository and nothing in the working tree was modified to obtain them.

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still lists the two historical-only EFFs emitted
before the mutable-locus rule. They are not edited, reclassified, or consented to here, no
`## Finding decisions` section accompanies them, and they stay out of this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

Both refs remain open until an operator confirms and a later session writes a new timestamped
decision report under `docs/audits/`. A live card still blocks rejection; this proposal cannot
override planned work.

## Round-completion reading

Step 6 was run from the repository root against the guide and the round's range `64075b7..7776305`,
and its output is recorded verbatim:

```text
0 collisions
```

That is a measurement and not an abstention. The guide's `## Execution plan` carries both tags the
reading needs — three `### Guide execution wave N` headings and `- **Agent n — …** — IMPL-x` card
lists — so the reading resolved concurrent pairs rather than printing `unmeasurable - no per-wave
agent card tags`. Exactly one concurrent pair exists in the plan: wave 1 ran `IMPL-1` in Agent 1 and
`IMPL-4` in Agent 2. Waves 2 and 3 carry a single agent each, so the cards inside them are sequential
and by definition not concurrent pairs. No commit in the seven-commit range names both `IMPL-1` and
`IMPL-4`, so no repair commit had to fix a packing error.

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md`

## Handoff
- Source: `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`, `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: measured at `c47b3ec5361664534278168c803cf21878fd616c`, which equals the expected base, the integration writer's `final_head` and the started HEAD; tree clean at admission, `head_tree == index_tree == 6d02c4912cb5d706d38320b3df6ffee36c07a59e`. Admission recomputed end to end — `python3 tools/round_evidence.py admitted-state …` exit 0 over the round-5 collection whose writer union is `01a0730c-83a0-7391-b92f-fb9f616b8929` (`fa6c60ae…`, cards `IMPL-2`/`IMPL-5`) plus `orchestrator:integration` (`6e026bdf…` → `c47b3ec5…`), then `python3 tools/protected_runtime_record.py --runtime claude --native <this run's own agent JSONL> --state <state.json>` exit 0, then `--validate` printing `valid`, exit 0; no coordinate hand-typed. Open set: `python3 references/finding_guard.py open --root .` exit 0, `open findings: 183 / 1021`, `#OP-03` present and the other four absent. Readings: the `OP-01`, `OP-02` and `OP-04` `Read how` cells run verbatim from the repository root (outputs reproduced above, all exit 0); the `OP-05` row rendered through `markdown_it` and its guard parse, both reproduced above; the new `EFF-01` reading and its `#OP-99` negative control executed at emission; both halves of that reading shown to discriminate against scratch copies held outside the repository. Round-completion reading: `0 collisions` over `64075b7..7776305`. No test suite, install, build, probe worktree or mutation was run by this review, and nothing but this report was staged.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md`
