*plumbrule v13.0.0*

# Outcome Review — operator findings 20260906-1952, the round-12 package

## Review moment
- **Date:** 2026-09-07 09:08:46 +0200
- **Branch:** main
- **Commit:** `017e2f83095b8bc210873270ece7b4c1d0219394` — verify: round 12 — 71 of 78 cards verified, 6 partial, 1 failed by measurement; four IV rows
- **Source report:** `docs/audits/operator-findings-20260906-1952-round-12-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`
- **Guide:** `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md` — read from the closing report's `## Handoff` `Source:` field and never assumed. That field lists three entries: the guide, the implementation report `…-impl-report-20260907-0649.md`, and `none` for the previous verification-chain head. Exactly one of the three is a guide, so no disambiguation was needed; it agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 10 in source — 10 measured, 0 excluded (no exclusion applies; see `## Measurable set`)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 13.0.0
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, Claude harness Workflow subagent at spawn depth 1, workflow wf_990f013f-2fb, primary checkout, read-only until this report is written`; `authority=final`; `capability=independent effect measurement of Python and Markdown lifecycle artifacts`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=max(standard/promoted floor, strongest closing rung)` — the closing report's own code-owned record reads `verifier_resolved_model=claude-opus-5` and `verifier_resolved_effort=xhigh`, so this run sits at that floor, is not downshifted, and is never `economy`; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` (both resolved by the code-owned tool from this run's own native record at `…/subagents/workflows/wf_990f013f-2fb/agent-abbe60834efc45745.jsonl`, 88 assistant records at the time this line was written, every one `claude-opus-5`; never from any report); `workspace_mode=primary checkout, no managed probe worktree allocated, no mutation, no commit`; `expected_base=017e2f83095b8bc210873270ece7b4c1d0219394`; `started_head=017e2f83095b8bc210873270ece7b4c1d0219394`; `recovered_head=head=017e2f83095b8bc210873270ece7b4c1d0219394` (equal, no recovery); `head_tree=e7cb66db170312dc900c5d619663f48d4fd2facc`; `index_tree=e7cb66db170312dc900c5d619663f48d4fd2facc` (`git write-tree`, equal to the head tree); `staged_paths=[]`; `tracked_worktree_diff=[]`; `untracked_paths=[]` — all three dirty sets empty at admission; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `no_history_run_id=abbe60834efc45745`; `no_history_semantic_inputs=` this run's launching brief — the two exact ordered paths under test in that order, the `references/untrusted-content.md` rule, the ban on reading implementation meaning before admission, the named collection whose writer union reaches HEAD, the Step 6 range, and the prohibition on committing, staging anything but this report, stashing, checking out, branching or resetting; `mechanical_launch_envelope=` the Workflow launch record named above, whose code-owned `issued_at` `2026-09-07T06:58:57.937Z` exactly equals `admission_started_at`; `writer_terminal_evidence=` the round's own collection, seventeen duplicate-free writers — sixteen wave-1 writers on the Claude harness (`D-14`) plus `orchestrator:integration` — every one terminal `complete` with a clean closeout, the integration writer's `final_head` equal to this checkout's HEAD; `execution_owner=outcome-reviewer:abbe60834efc45745`; `verdict_owner=outcome-reviewer:abbe60834efc45745`, neither of them an admitted writer and neither the closing report's `verifier:ada62d79ce5195024`; `fallback=none`; `escalation=none`.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, not discovered. Open set re-derived here by `python3 "<skill-dir>/references/finding_guard.py" open --root .` → `open findings: 112 / 1083`, exit 0; of this source report's ten refs, exactly zero appear in it, so the closed set is all ten. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability independent effect measurement; rung `claude-opus-5`/`xhigh`, at the `max(standard/promoted, strongest closing rung)` floor and never economy. Expected base `017e2f83095b8bc210873270ece7b4c1d0219394`; started HEAD the same commit, still HEAD when this report was written; workspace the primary checkout, no managed probe worktree allocated, and no commit, stash, checkout, branch or reset performed by this run — the only index operation is staging this report by its exact path. Execution owner and verdict owner are both `outcome-reviewer:abbe60834efc45745`, which a direct fresh protected verifier may hold. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `10 collisions`, then `c3190d1 IMPL-3+IMPL-8`, `ca5bf8e IMPL-17+IMPL-3`, `ca5bf8e IMPL-18+IMPL-3`, `ca5bf8e IMPL-19+IMPL-3`, `b5e8ee8 IMPL-11+IMPL-2`, `b5e8ee8 IMPL-12+IMPL-2`, `b5e8ee8 IMPL-13+IMPL-2`, `2b7033e IMPL-12+IMPL-2`, `2b7033e IMPL-12+IMPL-3`, `2b7033e IMPL-12+IMPL-4` — Step 6's script run unmodified against the guide and the range supplied to this run, `dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1..3bebd46f964f4d651b94c5829521a628c53f9838`. The full output is reproduced verbatim in `## Round-completion reading`, together with what the four named commits actually are.
- **Cost vector:** tokens — read from this run's own native record and not estimated: 176 uncached input, 441,948 cache-creation input, 13,912,247 cache-read input, 14,276 output, 14,368,647 total, summed over the 88 assistant records carrying a `usage` object at the time this line was written. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-07T06:58:55.714Z`, admission issued `2026-09-07T06:58:57.937Z`, report written 09:08 local; about 10 minutes, every published reading returning in under two seconds and the whole-tree level census (the one derived confirmation that loads all 62 test modules) in about 20 s. Coordination — 0 sub-agent launches by this run, 0 delegated runtimes, 0 handoffs, 0 retries, 0 managed probe batches, 0 aborted readings, 0 permission refusals. Counts — 2 admission CLI invocations (`round_evidence.py admitted-state`, `protected_runtime_record.py --state`) plus 1 `--validate`, 2 open-set derivations (`open`, `check`), 10 published `Read how` cells extracted from the source report's own bytes and executed verbatim from the repository root, 5 independent structural confirmations of the delivered mechanism, 1 Step 6 reading plus 4 `git` reads of the range it was given. Prompt/context bytes — the launching brief is 3,381 B; this run's own native record file is 570,971 B at the time of reading.

### Recomputed admission record, verbatim tool output

Derived here, not copied from any report. `python3 tools/round_evidence.py admitted-state --root .
--collected /private/tmp/claude-501/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/scratchpad/round11/outcome/collected-head.json
--runtime claude --native <this run's own native record> --execution-owner
outcome-reviewer:abbe60834efc45745 --verdict-owner outcome-reviewer:abbe60834efc45745 --output
<state>` exited 0, and its output was passed **unchanged** to `python3
tools/protected_runtime_record.py --runtime claude --native <the same native record> --state
<state>`, which exited 0 with empty stderr; `python3 tools/protected_runtime_record.py --validate
<that record>` printed `valid` and exited 0. The record's own coordinates, with the seventeen
`admitted_writer_rows` elided only in this prose summary and present in full in the tool output:

```json
{"admission_started_at":"2026-09-07T06:58:57.937Z","direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a0cfc36f6512fc334","a0eceeec6cf32aef6","a18d98ededbe2ba9d","a2eee6cdcd7a5d8cc","a2f5b0aba43abc26e","a33b7480ad3a38fa5","a3f5783cb4aadee30","a6d159b519a836836","a7da00ff066925c98","a85a619eb594f4a17","a87c9c759b69f3d62","a9b53bcfb98b06d0b","aab7266bb8fc1e647","aaeffe61fc826ff56","ae38d892911c83630","af3f08ad4e61af8e4","orchestrator:integration"],"execution_owner":"outcome-reviewer:abbe60834efc45745","expected_base":"017e2f83095b8bc210873270ece7b4c1d0219394","issued_at":"2026-09-07T06:58:57.937Z","no_history_run_id":"abbe60834efc45745","verdict_owner":"outcome-reviewer:abbe60834efc45745"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

The writer union in the collection reaches this checkout's HEAD by construction, not by assertion:
the sixteen wave-1 writers all carry `expected_base` `dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1`, and
`orchestrator:integration` runs `c3190d12bd1d61b25e88b4c8f6e1d72c49998c17` →
`017e2f83095b8bc210873270ece7b4c1d0219394`, which `git rev-parse HEAD` confirms was this checkout's
HEAD when admission was derived and still was when this report was staged. Every coordinate above
was produced by the two tools from the collection and this run's own native record; none was
hand-typed.

## Measurable set

`python3 "<skill-dir>/references/finding_guard.py" open --root .` exited 0 and printed
`open findings: 112 / 1083`. Grepping its 114-row table for
`operator-findings-20260906-1952-round-12-package.md#` returns **no** row. So none of `OP-01` …
`OP-10` is open, and all ten are closed: the measurable set is the whole source report. That is 10
measured plus 0 excluded against the source report's 10 findings, and no finding of that report is
in neither list. `python3 references/finding_guard.py check --root . --base HEAD` exited 0 the same
way — `1083 findings, 1092 cards, 112 open; 942 artifacts in scope, 942 Git-visible, 0 changed since
the base` — so the graph the open set is derived from is intact at this commit.

The card that claimed each closed finding, and the outcome the closing report gave that card, were
read from the guide's own `**Source:**` lines and from the closing report's `## Card verification`
table:

| Finding | Card claiming it | Outcome in this closing report | Closure of record |
|---|---|---|---|
| `#OP-01` | `…-impl-guide-20260906-2147.md#IMPL-1` | `verified` | this closing report |
| `#OP-02` | `…#IMPL-2` | `verified` | this closing report |
| `#OP-03` | `…#IMPL-3` | `verified` | this closing report |
| `#OP-04` | `…#IMPL-4` | `verified` | this closing report |
| `#OP-05` | `…#IMPL-5` | `verified` | this closing report |
| `#OP-06` | `…#IMPL-6` | `verified` | this closing report |
| `#OP-07` | `…#IMPL-7` | `verified` | this closing report |
| `#OP-08` | `…#IMPL-8` | `verified` | this closing report |
| `#OP-09` | `…#IMPL-9` | `verified` | this closing report |
| `#OP-10` | `…#IMPL-10` | `verified` | this closing report |

The card-to-finding map is derived, not assumed: splitting the guide on its `### IMPL-nn:` headings
and collecting each card's references to `operator-findings-20260906-1952-round-12-package.md#OP-nn`
returns exactly one OP ref for each of `IMPL-1` … `IMPL-10` and none for any other card, with one
apparent exception that is not one — `IMPL-78`'s body names all ten, but its own `**Source:**` line
is `…-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-05`, so
it claims none of them.

No card of this closing report that claims an `OP-nn` of this source report is `partial`, `failed`,
`blocked` or `not checked`. The seven cards the closing report leaves dirty (`IMPL-14`, `IMPL-15`,
`IMPL-41`, `IMPL-50`, `IMPL-53`, `IMPL-60`, `IMPL-62`) all claim refs of **other** source reports,
which is why the exclusion list below is empty while the round is still a `partial` delivery.

## How the `Read how` cells were resolved

Each of the ten cells was extracted from the source report's own bytes — the row split on the
Markdown cell separator, the command taken from inside its double-backtick fence — and executed
verbatim from the repository root, never retyped. None of the ten reaches an alternation through
`\|`, so the literal-bar trap the rubric names does not apply to this report; each cell either
declares its proxy with a negative control executed at emission, or declares itself exact
(`OP-05`). No value below is taken from the implementation report, the guide, the card DoDs, or the
closing report.

All ten cells ran and returned (exit 0 each), and all ten read the finding's own subject paths:
`tools/round_close.py` and `start-impl/SKILL.md` for `OP-01`; `impl-guide/SKILL.md` and `tests/` for
`OP-02`; `start-impl/SKILL.md` and `impl-guide/SKILL.md` for `OP-03`;
`references/worker-execution-protocol.md` for `OP-04`; the two named test modules for `OP-05`;
`references/review-lifecycle.md` and `tests/` for `OP-06`; `docs/cycle-state/evidence/` and
`references/runtime-execution.md` for `OP-07`; `CLAUDE.md` for `OP-08`; `tests/test_*.py` for
`OP-09`; `references/runtime-execution.md` and `start-impl/SKILL.md` for `OP-10`. So all ten are
admissible under `references/review-lifecycle.md` and no row is class C.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-01` | achieved | whether `tools/round_close.py` exists and `start-impl/SKILL.md` names it | `{'round_close_tool_exists': False, 'start_impl_names_the_round_close_tool': False, 'control_wave_close_tool_exists': True}` | `{'round_close_tool_exists': True, 'start_impl_names_the_round_close_tool': True, 'control_wave_close_tool_exists': True}` | the source report's own `OP-01` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-02` | achieved | whether Step 4 derives agent lines from cards and whether a reader checks the coverage | `{'impl_guide_derives_agent_lines_from_cards': False, 'a_reader_checks_agent_lines_cover_card_files': False, 'control_skill_read': True}` | `{'impl_guide_derives_agent_lines_from_cards': True, 'a_reader_checks_agent_lines_cover_card_files': True, 'control_skill_read': True}` | the source report's own `OP-02` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-03` | achieved | whether the brief rule names measured module wall clocks and the baseline line names seconds | `{'brief_carries_measured_module_wall_clocks': False, 'guide_baseline_carries_named_module_seconds': False, 'control_skill_read': True}` | `{'brief_carries_measured_module_wall_clocks': True, 'guide_baseline_carries_named_module_seconds': True, 'control_skill_read': True}` | the source report's own `OP-03` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-04` | achieved | whether the protocol tells a restarted agent to read its worktree first | `{'protocol_tells_a_restarted_agent_to_read_its_worktree_first': False, 'control_protocol_read': True}` | `{'protocol_tells_a_restarted_agent_to_read_its_worktree_first': True, 'control_protocol_read': True}` | the source report's own `OP-04` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-05` | achieved | the two modules' line counts and whether sibling shards exist | `{'report_content_module_lines': 15298, 'finding_guard_module_lines': 11231, 'report_content_split_into_shards': False, 'finding_guard_split_into_shards': False}` | `{'report_content_module_lines': 7514, 'finding_guard_module_lines': 6811, 'report_content_split_into_shards': True, 'finding_guard_split_into_shards': True}` | the source report's own `OP-05` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-06` | achieved | whether the rubric says a reading reads the subject and whether a reader flags a standalone reproduction | `{'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction': False, 'a_reader_flags_a_standalone_reproduction': True, 'control_reference_read': True}` | `{'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction': True, 'a_reader_flags_a_standalone_reproduction': True, 'control_reference_read': True}` | the source report's own `OP-06` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-07` | achieved | whether `docs/cycle-state/evidence/` exists and the contract names it | `{'evidence_directory_exists': False, 'contract_names_evidence_retention': False, 'control_contract_read': True}` | `{'evidence_directory_exists': True, 'contract_names_evidence_retention': True, 'control_contract_read': True}` | the source report's own `OP-07` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-08` | achieved | whether `CLAUDE.md` still carries the open-decision paragraph | `{'claude_md_still_calls_the_reserved_modules_an_open_decision': True, 'claude_md_records_the_prospective_boundary': True, 'control_read': True}` | `{'claude_md_still_calls_the_reserved_modules_an_open_decision': False, 'claude_md_records_the_prospective_boundary': True, 'control_read': True}` | the source report's own `OP-08` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-09` | achieved | how many test modules declare a `test_level` | `{'modules_declaring_a_test_level': 2, 'total_test_modules': 59}` | `{'modules_declaring_a_test_level': 7, 'total_test_modules': 62}` | the source report's own `OP-09` cell, run verbatim |
| `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-10` | achieved | whether the contract's `### Generated round inputs` and `start-impl/SKILL.md` describe the repair's `--cards` form | `{'contract_describes_the_repair_subset_form': False, 'start_impl_names_the_repair_declaration': False, 'control_section_read': True}` | `{'contract_describes_the_repair_subset_form': True, 'start_impl_names_the_repair_declaration': True, 'control_section_read': True}` | the source report's own `OP-10` cell, run verbatim |

Every row's class is `achieved`, which the shared contract exempts from emitting an `EFF-nn`: the
observable moved as the expected effect said. Nothing here is lost work.

### `OP-01` — achieved

`tools/round_close.py` is 903 lines at this commit and entered the tree at `a25e9fc`
(`feat: the close tool and evidence retention [IMPL-1, IMPL-7]`); `start-impl/SKILL.md` names it.
Both keys moved `False` → `True` and the control stayed `True`, which is what makes the reading a
measurement rather than a tautology — the control names a different, pre-existing tool
(`tools/codex_wave.py`), so a reading that could not tell the two apart would have shown it.

### `OP-02` — achieved

Both keys moved `False` → `True`. Confirmed structurally beyond the two proxies: the sentence the
first regex matches in `impl-guide/SKILL.md` reads: an agent line's files field is the union of
its cards, and the reader the second regex finds is
`test_this_guides_own_agent_lines_cover_every_card_file` in
`tests/test_runtime_execution_contract.py`.

### `OP-03` — achieved

Both keys moved `False` → `True`. The matched brief clause in `start-impl/SKILL.md` reads: wall clocks, and explicit
bounds above the harness default, with the brief naming each module the card's DoD runs at its
measured seconds, and `impl-guide/SKILL.md:431`'s `Test baseline` template line now documents the optional
`modules: name seconds, …` tail. The finding asked for the measured number rather than the category,
and the delivered text carries the number.

### `OP-04` — achieved

The key moved `False` → `True`. The matched sentence in `references/worker-execution-protocol.md`
reads: a restarted agent — one whose worktree already carries uncommitted edits or a partial worker
report — reads its worktree first, which is the sentence the finding's repair shape asked for and
not a nearby mention of the word `restart`.

### `OP-05` — achieved

The two modules fell from 15,298 and 11,231 lines to 7,514 and 6,811, and both shard globs now
match. The row's observable is the line counts and the shards; it does not include the whole-tree
wall clock, so this run did not read the wall clock and makes no claim about it in either direction.

Two facts about this repair belong beside the reading and neither is measured here, because neither
is this finding's observable: the split moved public names out of the two parent modules, and the
closing report emitted `…-verify-report-20260907-0845.md#IV-02` for the recorded readings that no
longer resolve. That ref is open in the set derived above and travels forward on its own identity;
this report neither closes, restates, nor re-measures it.

### `OP-06` — achieved

The first key moved `False` → `True`; the second was already `True` at emission and is unchanged,
which the source report itself recorded. The matched rubric text in `references/review-lifecycle.md`
reads: a Read how never reproduces the finding's defect standalone; it reads the observable from the
finding's own subject. The closing report separately emitted `#IV-04` about how tightly that bullet is pinned;
that is a property of the reader, not of this row's observable, and it stays open on its own ref.

### `OP-07` — achieved

`docs/cycle-state/evidence/` exists as a tracked directory (`docs/cycle-state/evidence/README.md` is
in `git ls-files`), and `references/runtime-execution.md` names the path. Both keys moved
`False` → `True`.

### `OP-08` — achieved

The first key moved `True` → `False`, which is the direction the source report's own execution
preview named for this finding. Read from disk at this commit rather than from any injected copy of
`CLAUDE.md`: lines 650–656 now call the two modules **prospective**, cite `D5-A` and round 10's `IMPL-3`, and
name the green result commit `5774972` and the staged-role gate as the guard. The open-decision paragraph the
finding was about is gone.

### `OP-09` — achieved

`modules_declaring_a_test_level` moved 2 → 7 of 62 modules. The row's own proxy declaration warns
that its regex matches `test_level(` anywhere in a module's text, including a comment, so the five
new modules were checked against that warning: `test_concurrent_test_run.py`, `test_finding_guard.py`,
`test_finding_guard_2.py`, `test_gate_scope.py`, `test_lifecycle_gate_dispatch.py`,
`test_managed_probe_entrypoint_contract.py` and `test_scratch_workspace_contract.py` each carry real
`@test_level(...)` decorators, not mentions. The finding's own problem statement — that the runner's
census reads `e2e=0` against the review's 493 — was confirmed separately by loading every
`tests/test_*.py` module and running `tests.gate_scope.level_census` over the collected cases:
`{'e2e': 501, 'integration': 2590, 'unit': 2}`. That derived confirmation is recorded as context and
is not this row's observable.

### `OP-10` — achieved

Both keys moved `False` → `True`; `references/runtime-execution.md`'s `### Generated round inputs`
now carries the paragraph saying a dirty repair's declaration, collection and tier-honouring report
take `--cards IMPL-a,IMPL-b` beside the wave form, and `start-impl/SKILL.md` names the option too.

### One observation outside every finding's subject

Step 6's reading returned ten collisions whose commits are the round's own wave-1 producing commits
rather than later repair commits. That is a property of the Step 6 recipe, not of any finding in the
source report, so it mints no `EFF-nn` here; it is set out in `## Round-completion reading` so a
later reader is not left to rediscover it.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|

No finding of the source report is excluded. All ten are closed in the open set derived above, none
is closed by an operator `rejected` decision row, and no card claiming one of them is `partial`,
`failed`, `blocked` or `not checked` in the closing report. 10 measured + 0 excluded = the source
report's 10 findings.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and all ten of its members classified
`achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case and
**not** an empty eligible set: ten measurements were made and this report is the record of the
readings. `Scope:` is therefore `none` rather than a deferral row.

Nothing here closes, reopens or edits anything. All ten findings were already closed by independent
verification; this report adds only the reading that their purposes, and not merely their cards,
landed. What the round left open stays exactly where the graph has it — the closing report's four
target IVs (`…-verify-report-20260907-0845.md#IV-01` … `#IV-04`) are open and unplanned, its seven
dirty cards remain on its own guide, and none of them is touched here.

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No rows are emitted because no finding is. A finding with no admissible expected effect is a defect
of the finding, per `references/review-lifecycle.md`; all ten rows measured this round were
admissible and all ten were re-read verbatim against the current tree.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still lists the two historical-only EFFs emitted
before the mutable-locus rule. They are not edited, reclassified, or consented to here, no
`## Finding decisions` section accompanies them, and they stay out of this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

Both refs remain open until an operator confirms; a live card still blocks rejection, and this
proposal cannot override planned work. Their rows in the open set were re-read here at
`017e2f83095b8bc210873270ece7b4c1d0219394` and are unchanged.

## Round-completion reading

Run from the repository root against the guide and the range supplied to this run,
`dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1..3bebd46f964f4d651b94c5829521a628c53f9838`, using Step 6's
script unmodified. Output verbatim:

```text
10 collisions
  c3190d1 IMPL-3+IMPL-8
  ca5bf8e IMPL-17+IMPL-3
  ca5bf8e IMPL-18+IMPL-3
  ca5bf8e IMPL-19+IMPL-3
  b5e8ee8 IMPL-11+IMPL-2
  b5e8ee8 IMPL-12+IMPL-2
  b5e8ee8 IMPL-13+IMPL-2
  2b7033e IMPL-12+IMPL-2
  2b7033e IMPL-12+IMPL-3
  2b7033e IMPL-12+IMPL-4
```

It is a measurement, not a tagless fallback: the plan carries both tags the script wants, and
re-deriving the pair set from the same plan gives 16 agents in wave 1, 1 in wave 2, 1 in wave 3, 2
in wave 4 and 1 in wave 5, for 910 distinct concurrent pairs. The range holds 19 commits, all
ancestors of this HEAD.

What the four named commits are, read from `git log`:

| Commit | Subject | Kind |
|---|---|---|
| `c3190d1` | `feat: the CLAUDE.md paragraph [IMPL-8]` | wave-1 producing commit |
| `ca5bf8e` | `feat: Workstream E [IMPL-17, IMPL-18, IMPL-19]` | wave-1 producing commit |
| `b5e8ee8` | `feat: Workstream C [IMPL-11, IMPL-12, IMPL-13]` | wave-1 producing commit |
| `2b7033e` | `feat: the planner's agent lines, the brief's wall clocks and the restarted agent [IMPL-2, IMPL-3, IMPL-4]` | wave-1 producing commit |

None of the four is a later repair commit, which is what Step 6 defines a collision as
(`a later repair commit touching both`). Each is a wave-1 writer's own verbatim bytes, and in each
case the extra card id the script paired on comes from the commit **body's** prose rather than from
the commit's changed files: `c3190d1`'s `IMPL-8` paragraph cites `round 10 IMPL-3` (a card of a
different guide entirely), `ca5bf8e`'s `IMPL-19` paragraph assigns its repair to `#IMPL-3`,
`b5e8ee8`'s `IMPL-13` paragraph assigns its repair to `#IMPL-2`, and `2b7033e`'s `IMPL-2` paragraph
names `IMPL-12`'s omitted README path. The script derives its card set from `git log --format=%B`,
so a writer that documents why a repair belongs to another agent's card reads as a collision with
that card.

This is stated, not acted on: it is a property of Step 6's recipe in `outcome-review/SKILL.md`, not
of any finding in the source report, and this skill's own boundary keeps a defect noticed while
reading out of an `EFF-nn` row. The reading's scope is also the range it was given, not the whole
round: a collision recorded against another range of the same guide is a separate reading and is not
restated, corrected or closed here.

## Next step

`none` — no `EFF-nn` row is emitted, so there is nothing for `/impl-guide` to plan from this report.

## Handoff
- Source: `docs/audits/operator-findings-20260906-1952-round-12-package.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `017e2f83095b8bc210873270ece7b4c1d0219394`; the open set `python3 "<skill-dir>/references/finding_guard.py" open --root .` → `open findings: 112 / 1083`, exit 0, no row naming the source report, and `python3 references/finding_guard.py check --root . --base HEAD` → exit 0 (`1083 findings, 1092 cards, 112 open`); the ten `Read how` cells of `docs/audits/operator-findings-20260906-1952-round-12-package.md` extracted from its own bytes and executed verbatim from the repository root, each exit 0, values recorded per finding in `## Measurements`; Step 6's script unmodified over the guide and `dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1..3bebd46f964f4d651b94c5829521a628c53f9838` → `10 collisions`, the four commits identified in `## Round-completion reading`; admission recomputed by `python3 tools/round_evidence.py admitted-state …` and `python3 tools/protected_runtime_record.py --state …`, both exit 0, `--validate` printing `valid`, the record embedded above
- Next: `none`
