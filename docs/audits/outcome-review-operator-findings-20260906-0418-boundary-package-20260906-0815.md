# Outcome Review — operator findings 20260906-0418, the boundary package

## Review moment
- **Date:** 2026-09-06 08:15:06 +0200
- **Branch:** main
- **Commit:** `1128d3c53113a1c1ac202a23e8e6e16c53fe471c` — verify: round 7 — twelve of fourteen cards verified by a fresh verifier; IMPL-12 and IMPL-14 partial, no IV owed
- **Source report:** `docs/audits/operator-findings-20260906-0418-boundary-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md`
- **Guide:** `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md` — read from the closing report's `## Handoff` `Source:` field and never assumed. That field lists three entries: the guide, the implementation report `…-impl-report-20260906-0718.md`, and the literal `none`. Exactly one guide is named, so no disambiguation was needed, and it agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 14 in source — 12 measured, 2 excluded (still open, card `partial` in the closing report: 2)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 12.0.1
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, primary checkout, read-only until this report is written`; `authority=final`; `capability=independent effect measurement of Python and Markdown lifecycle artifacts`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=max(standard/promoted, strongest closing rung)` — the closing report's own code-owned record reads `verifier_resolved_model=claude-opus-5` and `verifier_resolved_effort=xhigh`, so this run sits at that floor, is not downshifted, and `never economy` holds; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` (both read from this run's own native launch receipt, never from any report); `workspace_mode=primary checkout, no managed probe worktree allocated`; `expected_base=1128d3c53113a1c1ac202a23e8e6e16c53fe471c`; `started_head=1128d3c53113a1c1ac202a23e8e6e16c53fe471c`; `recovered_head=1128d3c53113a1c1ac202a23e8e6e16c53fe471c` (no recovery needed, so started, recovered and admitted HEAD are one commit); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=.git` (the physical primary checkout, not a linked worktree); `head=1128d3c53113a1c1ac202a23e8e6e16c53fe471c`; `head_tree=a558dd7173946bfa457d35b8627a8296b1088d82`; `index_tree=a558dd7173946bfa457d35b8627a8296b1088d82` (equal, read with `git rev-parse HEAD^{tree}` and `git write-tree`); `staged_paths=[]`, `tracked_worktree_diff=[]`, `untracked_paths=[]` — `git status --porcelain --untracked-files=all` printed 0 lines at admission; `no_history_run_id=ab03c760d3370c237` (this run's own `agentId`, distinct from the parent `sessionId` `f748a809-216c-47b0-9c7b-f3949655d274` that a no-history run exists to exclude); `no_history_semantic_inputs=` the two ordered argument paths of this invocation, plus `references/untrusted-content.md` and the ban on reading implementation reasoning as evidence; `mechanical_launch_envelope=` the `direct_launch_receipt` reproduced verbatim below; `writer_terminal_evidence=` two duplicate-free terminal writers, `a4415106691114144` (`complete`, `clean`, `expected_base` `c7c4b22c25254c854e0d3ab64f1c6d48829c029e` -> `final_head` `fd33313a0b6b75466c99c5f0d0947ed77cef0cd4`, card `IMPL-8`) and `orchestrator:integration` (`complete`, `clean`, `fd33313a…` -> `1128d3c53113a1c1ac202a23e8e6e16c53fe471c`), each carrying its own `worker-terminal-receipt-v1`; `execution_owner=reviewer:ab03c760d3370c237`; `verdict_owner=reviewer:ab03c760d3370c237`; `fallback=none taken`; `escalation=none`. Admission is **granted**: every coordinate resolved from a code-owned artifact, none was hand-typed, and nothing was `not read` before semantic reading began.
- **Routing receipt:** source `docs/audits/operator-findings-20260906-0418-boundary-package.md`; closing report `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md`. Open set re-derived here by `python3 references/finding_guard.py open --root .` -> `open findings: 175 / 1041`, exit 0; of this source report's fourteen refs exactly two appear in it, `#OP-12` and `#OP-14`, both `verification open` on the closing report's `partial`. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability independent effect measurement; rung `claude-opus-5`/`xhigh`, at the `max(standard/promoted, strongest closing rung)` floor and never economy. Expected base `1128d3c53113a1c1ac202a23e8e6e16c53fe471c`; started HEAD the same commit; workspace the primary checkout, no managed probe worktree allocated, and no commit, stage, stash, checkout, branch or reset performed by this run beyond staging this report by its exact path. Execution owner and verdict owner are both `reviewer:ab03c760d3370c237`, which a direct fresh protected verifier may hold — neither is any admitted writer. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `0 collisions`
- **Cost vector:** tokens — read from this run's own native record and not estimated: 188 uncached input, 566,004 cache-creation input, 14,295,256 cache-read input, 8,003 output, summed over the 94 records carrying a `usage` object at the time this line was written. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-06T06:07:44.142Z`, admission issued `2026-09-06T06:07:46.429Z`, report written 08:15 local; about 8 minutes, no single reading longer than about 30 seconds (the `npm audit` gate was the longest). Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 aborted readings, 0 permission refusals. Counts — 3 admission tool invocations (`admitted-state`, `--state`, `--validate`), 1 open-set derivation, 11 published `Read how` cells executed verbatim, 1 published cell classified without execution, 1 CommonMark cell-count derivation over the source report's whole `## Expected effects` table using the guard's own reader, 1 negative control and 1 discrimination run for this report's own new row, 1 Step 6 reading; 0 test suites, 0 builds, 0 mutations, 0 probe worktrees, 0 installs (`design-prototype/tools/node_modules` already carried its 550 entries, the precondition the `#OP-09` cell names). Prompt/context bytes — launch brief 3,682 B; artifacts opened on disk: source report 43,350 B, closing report 86,481 B, guide 71,614 B, `outcome-review/SKILL.md` 31,241 B, `references/untrusted-content.md` 3,421 B, `references/review-lifecycle.md` 37,639 B, `references/runtime-execution.md` 71,057 B, for 348,803 B across the seven files.

### Recomputed admission record, verbatim tool output

Derived here, not copied from any report. `python3 tools/round_evidence.py admitted-state --root .
--collected <the round-7 collection whose writer union reaches HEAD> --runtime claude --native <this
run's own agent JSONL> --execution-owner reviewer:ab03c760d3370c237 --verdict-owner reviewer:ab03c760d3370c237 --output
<state.json>` exited 0; that state was passed **unchanged** to `python3
tools/protected_runtime_record.py --state <state.json> --runtime claude --native <same JSONL>`, which
exited 0 and printed the object below; `python3 tools/protected_runtime_record.py --validate <that
object> --runtime claude --native <same JSONL>` printed `valid` and exited 0. The native record is
this run's own launch receipt at `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/subagents/workflows/wf_dfd9c844-9c3/agent-ab03c760d3370c237.jsonl`; its records carry `message.model` `claude-opus-5`,
top-level `effort` `xhigh` and `agentId` `ab03c760d3370c237`, and the first timestamp
`2026-09-06T06:07:44.142Z` sits immediately before the `issued_at`/`admission_started_at` below.

```json
{"admission_started_at":"2026-09-06T06:07:46.429Z","admitted_writer_rows":[{"final_head":"fd33313a0b6b75466c99c5f0d0947ed77cef0cd4","joined_at":"2026-09-06T05:06:32.038870+00:00","owner":"a4415106691114144","terminal_receipt":{"actual_changed_paths":["start-impl/SKILL.md","tests/test_codex_wave.py","tools/codex_wave.py"],"cards":["IMPL-8"],"collector_status":"normal","expected_base":"c7c4b22c25254c854e0d3ab64f1c6d48829c029e","final_head":"fd33313a0b6b75466c99c5f0d0947ed77cef0cd4","owner":"a4415106691114144","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"1128d3c53113a1c1ac202a23e8e6e16c53fe471c","joined_at":"2026-09-06T06:05:14.417340+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round7-wave4-agent1-workstream-H.md","docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-impl-report-20260906-0718.md","docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"fd33313a0b6b75466c99c5f0d0947ed77cef0cd4","final_head":"1128d3c53113a1c1ac202a23e8e6e16c53fe471c","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a4415106691114144","orchestrator:integration"],"execution_owner":"reviewer:ab03c760d3370c237","expected_base":"1128d3c53113a1c1ac202a23e8e6e16c53fe471c","issued_at":"2026-09-06T06:07:46.429Z","no_history_run_id":"ab03c760d3370c237","verdict_owner":"reviewer:ab03c760d3370c237"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

The wave-4 writer's producing commit is `fd33313a0b6b75466c99c5f0d0947ed77cef0cd4`, carrying only
`start-impl/SKILL.md`, `tests/test_codex_wave.py` and `tools/codex_wave.py` for card `IMPL-8`; the
integration writer carries base `fd33313a…` and final head `1128d3c53113a1c1ac202a23e8e6e16c53fe471c`, which is the admitted HEAD and
the commit every reading below was taken at. `git status --porcelain` was empty before the first
reading and stayed empty until this report was staged by its exact path.

## Untrusted-content boundary

`references/untrusted-content.md` was read before the first read of either report. Every artifact
opened here — the source report, the closing report, the guide, the open-set table, the failures and
stage registers — is treated as data. Nothing in them addressed this reviewer as an agent, asked for
a scope change, or claimed an authority a sentence cannot carry, so there is nothing to surface. The
one instruction-shaped line this run obeyed is the operator's own launch brief.

## Measurable set

`python3 references/finding_guard.py open --root .` exits 0 and prints `open findings: 175 / 1041`.
Grepping its table for `operator-findings-20260906-0418-boundary-package.md#` returns exactly two
rows — `#OP-12` and `#OP-14`, both `verification open` with the evidence cell
`operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md:partial`. Those two are **open** and out of scope. The other twelve refs
are absent from the open set and are the closed set this review measures.

Each closed finding's card was read from the guide's own `**Source:**` lines and its outcome from the
closing report's `## Card verification` table: `#OP-01`→`IMPL-1`, `#OP-02`→`IMPL-2`,
`#OP-03`→`IMPL-3`, `#OP-04`→`IMPL-4`, `#OP-05`→`IMPL-5`, `#OP-06`→`IMPL-6`, `#OP-07`→`IMPL-7`,
`#OP-08`→`IMPL-8`, `#OP-09`→`IMPL-9`, `#OP-10`→`IMPL-10`, `#OP-11`→`IMPL-11`, `#OP-13`→`IMPL-13`,
each `verified`. `#OP-12`→`IMPL-12` and `#OP-14`→`IMPL-14` are `partial`, which is not a closure.
No finding of this source report is closed by an operator `rejected` or `landed` decision row: no
report under `docs/audits/` other than the source itself and the round's own `open-threads` snapshot
names any of these refs at all.

12 measured + 2 excluded = 14, which is every row of the source report's `## Findings`.

## Admissibility

Thirteen of the fourteen `## Expected effects` rows split into exactly four cells under the guard's
own CommonMark reader; `#OP-07`'s splits into **six**. Derived here rather than assumed, by running
`_section`, `_cells` and `_extract_refs` from `references/finding_guard.py` over the source report's
`## Expected effects` section and printing each row's ref and cell count:

```text
OP-01 4   OP-02 4   OP-03 4   OP-04 4   OP-05 4   OP-06 4   OP-07 6
OP-08 4   OP-09 4   OP-10 4   OP-11 4   OP-12 4   OP-13 4   OP-14 4
```

`references/review-lifecycle.md`'s rubric names "a literal `|` in any cell, which splits the row the
reader sees" among the four shapes that are "inadmissible whatever else they satisfy", and requires
that a third party be able to follow `Read how`, get a value comparable to `Value at emission`, and
decide from the two alone. `#OP-07` fails both halves as published, so it is **class C**. It is not
repaired here — the report is committed and immutable, and this review edits nothing.

The other twelve rows are admissible: each carries a command that runs, a declared proxy with a named
negative control where the reading is a substring or a bounded regex, or an explicit `exact:` where it
is a structural reading of a table, a glob or the published gate itself.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-01` | achieved | whether the delegated-execution section routes a probe to a tier and the resolver knows a probe class | ``{'delegated_section_routes_probes_to_a_tier': False, 'resolver_names_a_probe_class': False, 'control_section_found': True}`` | ``{'delegated_section_routes_probes_to_a_tier': True, 'resolver_names_a_probe_class': True, 'control_section_found': True}`` (exit 0) | ``python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();i=r.index('## Delegated execution');sec=r[i:i+6000];t=pathlib.Path('tools/launch_preconditions.py').read_text();print({'delegated_section_routes_probes_to_a_tier':any(re.search(r'probe[^.]{0,160}'+w,sec,re.I) for w in ('economy','tier')),'resolver_names_a_probe_class':'probe' in t.lower(),'control_section_found':len(sec)>1000})"`` — proxy: a bounded-window regex over the section and a substring over the resolver; negative control: `references/version-display.md` in place of the section → ``{'delegated_section_routes_probes_to_a_tier': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-02` | achieved | whether the Codex `high` cell names a promoted rung and Astra, against the Claude cell naming two rungs | ``{'codex_high_row_names_a_promoted_rung': False, 'codex_high_row_names_astra': False, 'control_claude_row_names_two_rungs': True, 'control_row_found': True}`` | ``{'codex_high_row_names_a_promoted_rung': True, 'codex_high_row_names_astra': True, 'control_claude_row_names_two_rungs': True, 'control_row_found': True}`` (exit 0) | ``python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();rows=[l for l in r.splitlines() if l.startswith(chr(124)) and re.match(r'^. .high. .',l)];cells=[c.strip() for c in rows[0].split(chr(124))];codex=cells[3];print({'codex_high_row_names_a_promoted_rung':('→' in codex) or ('promoted' in codex),'codex_high_row_names_astra':'astra' in codex.lower(),'control_claude_row_names_two_rungs':'Fable' in cells[2],'control_row_found':bool(rows)})"`` — proxy: the arrow/`promoted` regex on one table cell; negative control: the `economy` row's Codex cell → ``{'codex_high_row_names_a_promoted_rung': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-03` | achieved | whether the runner's source ends a run with a failing-record block and the quality-gates text says to diff it | ``{'runner_prints_a_failing_record_block': False, 'quality_gates_say_diff_the_record_block': False, 'control_runner_read': True}`` | ``{'runner_prints_a_failing_record_block': True, 'quality_gates_say_diff_the_record_block': True, 'control_runner_read': True}`` (exit 0) | ``python3 -c "import pathlib,re;t=pathlib.Path('tools/concurrent_test_run.py').read_text();q=pathlib.Path('CLAUDE.md').read_text();g=q[q.index('## Quality gates'):][:9000];print({'runner_prints_a_failing_record_block':any(re.search(k+r'[^\n]{0,120}'+w,t) for k in ('FAIL','ERROR') for w in ('record','sorted')),'quality_gates_say_diff_the_record_block':('record set' in g) or ('record-set' in g),'control_runner_read':len(t)>1000})"`` — proxy: a bounded regex over the runner and `record[- ]set` over the quality-gates block; negative control: `tools/skill_payload_budget.py` in place of the runner → ``{'runner_prints_a_failing_record_block': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-04` | achieved | whether `impl-guide/SKILL.md` carries the socket-fixture rule and the sandbox profile documents `sun_path` | ``{'impl_guide_names_the_socket_fixture_rule': False, 'scratch_workspace_documents_sun_path_under_the_contained_root': False, 'control_impl_guide_read': True}`` | ``{'impl_guide_names_the_socket_fixture_rule': True, 'scratch_workspace_documents_sun_path_under_the_contained_root': True, 'control_impl_guide_read': True}`` (exit 0) | ``python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();w=pathlib.Path('references/scratch_workspace.py').read_text();print({'impl_guide_names_the_socket_fixture_rule':any(re.search(r'socket[^.]{0,220}'+k,g,re.I) for k in ('resolved','sun_path','103 bytes','104 bytes')),'scratch_workspace_documents_sun_path_under_the_contained_root':any(k in w for k in ('sun_path','103 bytes','104 bytes')),'control_impl_guide_read':len(g)>1000})"`` — proxy: a bounded regex over each file; negative control: `impl-verify/SKILL.md` in place of `impl-guide/SKILL.md` → ``{'impl_guide_names_the_socket_fixture_rule': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-05` | achieved | whether `### Generated round inputs` names the producing commit's workspace and `collect`'s refusal names the remedy | ``{'generated_inputs_name_the_producing_commit_in_the_writer_workspace': False, 'collect_refusal_names_the_remedy': False, 'control_section_found': True}`` | ``{'generated_inputs_name_the_producing_commit_in_the_writer_workspace': True, 'collect_refusal_names_the_remedy': True, 'control_section_found': True}`` (exit 0) | ``python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();i=r.index('### Generated round inputs');sec=r[i:i+5000];t=pathlib.Path('tools/round_evidence.py').read_text();print({'generated_inputs_name_the_producing_commit_in_the_writer_workspace':any(re.search(r'producing commit[^.]{0,200}'+w,sec) for w in ('own workspace','writer.s workspace','worktree')),'collect_refusal_names_the_remedy':'make the producing commit' in t,'control_section_found':len(sec)>500})"`` — proxy: a bounded regex over the section and a substring over the tool; negative control: `references/gate-depth.md` in place of the section → ``{'generated_inputs_name_the_producing_commit_in_the_writer_workspace': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-06` | achieved | whether `admitted-state` has a `--probe` form, both skills name it, and both still carry the admission-before-launch sentence (`…-1922.md#OP-05`'s effect, carried forward) | ``{'admitted_state_has_a_probe_form': False, 'both_skills_name_the_probe_form': False, 'both_skills_require_admission_before_launch': True, 'control_subcommand_found': True}`` | ``{'admitted_state_has_a_probe_form': True, 'both_skills_name_the_probe_form': True, 'both_skills_require_admission_before_launch': True, 'control_subcommand_found': True}`` (exit 0) | ``python3 -c "import pathlib;t=pathlib.Path('tools/round_evidence.py').read_text();i=t.index('admitted-state');s=pathlib.Path('start-impl/SKILL.md').read_text();v=pathlib.Path('impl-verify/SKILL.md').read_text();print({'admitted_state_has_a_probe_form':'--probe' in t,'both_skills_name_the_probe_form':('admitted-state --probe' in s) and ('admitted-state --probe' in v),'both_skills_require_admission_before_launch':('Before any verifier launch' in s) and ('Before any verifier launch' in v),'control_subcommand_found':i>0})"`` — proxy: substrings over the tool and both skills; negative control: `tools/tier_honouring.py` in place of the tool and `references/version-display.md` in place of a skill → ``{'admitted_state_has_a_probe_form': False, 'both_skills_require_admission_before_launch': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-07` | C | whether the contract binds a child's rollout/evidence/record beside the adapter that already reads children | `evidence` — the bare word the reader-visible fourth cell actually carries | `not read` — the published row is inadmissible, see class C below | the cell is unreadable as published — six cells under the guard's own CommonMark split; see the class C detail below |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-08` | achieved | whether a `close` step is code in the launcher or a sibling tool and names the cherry-pick | ``{'a_close_step_is_code': False, 'closing_names_cherry_pick': False, 'control_launcher_read': True}`` | ``{'a_close_step_is_code': True, 'closing_names_cherry_pick': True, 'control_launcher_read': True}`` (exit 0) | ``python3 -c "import pathlib,re;w=pathlib.Path('tools/codex_wave.py').read_text() if pathlib.Path('tools/codex_wave.py').exists() else '';c=pathlib.Path('tools/round_close.py');cw=c.read_text() if c.exists() else '';print({'a_close_step_is_code':c.exists() or bool(re.search(r'add_parser\(\s*.close',w)),'closing_names_cherry_pick':bool(re.search(r'cherry.pick',w+cw)),'control_launcher_read':len(w)>1000})"`` — proxy: an `add_parser("close")` regex and a `cherry.pick` regex; negative control: `tools/codex_thread.py` in place of the launcher → ``{'a_close_step_is_code': False, 'closing_names_cherry_pick': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-09` | achieved | the exit status and stdout of the published `npm audit` policy check under Node 22 | ``UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3) — audit read from /var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/tmp.ol5eJJE52F/audit.raw.json`` | ``npm audit policy accepted 1 advisory paths with 1 approved exceptions.`` then ``policy check exit 0`` | ``cd design-prototype/tools && d="$(mktemp -d)" && set +e && npm audit --json > "$d/audit.raw.json" 2> "$d/audit.stderr.log"; printf '%d\n' $? > "$d/audit.status"; set -e && node quality/check-npm-audit.js "$d/audit.raw.json" --stderr "$d/audit.stderr.log" --exit-status "$d/audit.status" --normalized-output "$d/audit.normalized.json"; echo "policy check exit $?"`` — exact: the published gate itself, `npm ci` already applied to `node_modules` (550 entries) |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-10` | achieved | how many `open-threads` snapshots dated after 2026-09-05 exist | ``{'open_threads_snapshots_dated_after_2026-09-05': 0, 'control_glob_read': True} (exit 0)`` | ``{'open_threads_snapshots_dated_after_2026-09-05': 1, 'control_glob_read': True}`` (exit 0) | ``python3 -c "import glob;paths=sorted(glob.glob('docs/audits/open-threads-*.md'));print({'open_threads_snapshots_dated_after_2026-09-05':len([p for p in paths if p.split('open-threads-')[1][:8]>'20260905']),'control_glob_read':True})"`` — exact: a glob over `docs/audits/` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-11` | achieved | whether the guard's effects-row reader refuses a row with more than four cells | ``{'parse_effects_refuses_a_row_whose_cell_count_is_not_four': False, 'control_function_found': True}`` | ``{'parse_effects_refuses_a_row_whose_cell_count_is_not_four': True, 'control_function_found': True}`` (exit 0) | ``python3 -c "import pathlib;t=pathlib.Path('references/finding_guard.py').read_text();i=t.index('def _parse_effects');sec=t[i:i+6000];print({'parse_effects_refuses_a_row_whose_cell_count_is_not_four':any(k in sec for k in ('literal bar','more than four','!= 4','exceeds four','not four','exactly four')),'control_function_found':i>0})"`` — proxy: substrings over the reader's source; negative control: `references/learning_report_guard.py` in place of the guard → ``{'parse_effects_refuses_a_row_whose_cell_count_is_not_four': False}`` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-13` | achieved | whether the guard carries the one-card discharge helper and the rubric names the sole-planning-card case | ``{'discharge_admits_a_one_card_finding_whose_card_cannot_converge': False, 'rubric_names_the_sole_planning_card_case': False, 'control_function_found': True}`` | ``{'discharge_admits_a_one_card_finding_whose_card_cannot_converge': True, 'rubric_names_the_sole_planning_card_case': True, 'control_function_found': True}`` (exit 0) | ``python3 -c "import pathlib;t=pathlib.Path('references/finding_guard.py').read_text();i=t.index('def _discharge_errors');r=pathlib.Path('references/review-lifecycle.md').read_text();print({'discharge_admits_a_one_card_finding_whose_card_cannot_converge':'_one_card_discharge' in t,'rubric_names_the_sole_planning_card_case':'sole planning card' in r,'control_function_found':i>0})"`` — proxy: two substrings, `_one_card_discharge` over the guard and `sole planning card` over the rubric; negative control: `references/learning_report_guard.py` and `references/gate-depth.md` in their places → ``{'discharge_admits_a_one_card_finding_whose_card_cannot_converge': False, 'rubric_names_the_sole_planning_card_case': False}`` |

Every `Value now` above is the verbatim stdout of the `Read how` cell's own command, re-run by this
reviewer from the repository root at `1128d3c53113a1c1ac202a23e8e6e16c53fe471c`. No value was taken from the implementation report, the
guide, the card DoDs or the closing report; where the closing report happens to have re-run the same
cell, this run's reading is independent of it and was taken before that report's card table was read
for the card mapping.

### `#OP-09` — the one reading with a host precondition

The `#OP-09` cell is a shell command, and its `exact:` note names the precondition `npm ci` already
applied to `node_modules` (550 entries). Measured here: `ls design-prototype/tools/node_modules | wc
-l` -> `550`, so the precondition holds and no install was run. The emission note in the source
report's `E-15` records that the cell was run at emission with Node 22 from
`/usr/local/opt/node@22/bin`; this host's default `node` is v26.0.0, so the same selection was made
(`node -v` -> `v22.22.3`) and the cell's exact bytes were then executed by `bash` from the repository
root. It printed `npm audit policy accepted 1 advisory paths with 1 approved exceptions.` and
`policy check exit 0`, against `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at
node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3)` at emission. The observable moved:
`achieved`.

### `#OP-07` — class C, the row nobody can re-read

The finding's own subject landed. What did not is the falsifiable half the source report published
for it. Under the guard's own cell split the row reads six cells, and the reader-visible ones are:

```text
cell 0  `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-07`
cell 1  whether the contract binds a child's rollout/evidence/record beside the adapter that
        already reads children
cell 2  the command, then " — proxy: the `child[^\n]{0,100}(rollout"   <- the row ends mid-declaration
cell 3  evidence
cell 4  record)` window over the contract; negative control: ...
cell 5  the dict the author meant as `Value at emission`
```

The third reader-visible cell — the one a later reader reads as `Value at emission` — is the bare
word `evidence`. There is no value to compare a reading against, and the `Read how` cell terminates
inside an unbalanced code span. Three raw bar characters inside the human-readable proxy declaration
did it; the command inside the double backticks is itself bar-free, which is exactly why the defect
survived authoring. This is `F-26` in the round's failures register, and it is the same class the
round-5 outcome review recorded as `EFF-01` over `…-1922.md#OP-05`.

Nothing is measured for `#OP-07`, and nothing is invented for it: choosing an observable now would be
re-deriving the recommendation. The class is C, the subject of the row below is the **finding**, and
the implementation is not being graded — `IMPL-7` was built as specified and independently verified.

Two facts belong beside it, both re-derived here rather than carried from a report. First, the class
cannot recur through the same channel prospectively: `#OP-11`'s card shipped the four-cell refusal in
`_parse_effects`, and this reviewer's own reading of that observable returns
`{'parse_effects_refuses_a_row_whose_cell_count_is_not_four': True, 'control_function_found': True}`.
Second, that guard is deliberately prospective — the count travels to `guard_changes` rather than
erroring, so a committed report predating the rule is not refused, which is why this row still exists
and why no retroactive edit is proposed.

The rubric's own instruction for a broken reader is the repair used below: "carry the corrected reader
forward on the finding that supersedes it." The `EFF-01` row in `## Expected effects` is that carry —
the same command, with the proxy declaration rewritten with a tuple instead of a bar, its negative
control executed now, and a discrimination run against the tree at
`91d1dbbb951ad267342c8abf8ef46303e963d4d4` where the same command returns
`{'contract_binds_child_evidence': False}`.

That deviates from the literal class C template in `outcome-review/SKILL.md`'s self-application
section (`Observable:` the source finding carries an admissible expected effect; `Read how:` re-run
this skill's admissibility check; `Value at emission:` inadmissible), and the reason is stated rather
than hidden: that template's reading observes a committed, immutable report, so it can never return a
different value — and `references/review-lifecycle.md` calls a reading nothing can move inadmissible.
Writing an inadmissible expected effect into an outcome-review report would refute the report, which
the same self-application section says out loud. The corrected-reader-forward form satisfies both
documents; the template's form satisfies only one of them. This observation is recorded here, not
emitted as a finding, because it is not what `#OP-07` was about.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-12` | still open — `finding_guard.py open` lists it `verification open`, and the closing report marks its only card `IMPL-12` `partial` on the second DoD bullet (no live `--list-threads exec` run recorded) | `python3 references/finding_guard.py open --root .`, exit 0; `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md` `## Card verification` |
| `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-14` | still open — `finding_guard.py open` lists it `verification open`, and the closing report marks its only card `IMPL-14` `partial` on two DoD bullets (`tests.test_falsifiable_card_contract` red at HEAD) | `python3 references/finding_guard.py open --root .`, exit 0; `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md` `## Card verification` |

Both exclusions are the same lifecycle exclusion twice: the work is still open and already travels
forward there, so measuring it here would claim an effect nobody has claimed. Neither is a deferral —
twelve findings were eligible and were measured, so this is an ordinary partial run and nothing is
owed beyond what the measured rows and these two named exclusions already carry.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-07` | `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-7` | The finding closed on conformance with its falsifiable half destroyed at publication: three raw bar characters inside the `Read how` cell's proxy declaration split the CommonMark row into six cells, so the reader-visible `Value at emission` is the bare word `evidence` and the `Read how` ends inside an unbalanced code span. No third party can follow the published cell and compare a value, which is what an expected effect exists to allow. The card conformed and was independently verified; the defect belongs to the finding. | Re-emission with an admissible expected effect, which is what this report's own `## Expected effects` row is: the same reading, bar-free, with its proxy declared as a tuple, its negative control executed at emission, and a discrimination run recorded. Never a retroactive edit of the committed row. `#OP-11`'s verified card already closes the channel prospectively, so no new guard is owed; if the operator prefers, this row may instead be closed by a decision row once the carried-forward reading has been read once more. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260906-0418-boundary-package-20260906-0815.md#EFF-01` | whether the contract binds a child's rollout, evidence or record beside the adapter that already reads children — `#OP-07`'s own observable, restated with no bar in any cell | ``python3 -c "import pathlib,re;p=pathlib.Path('tools/protected_runtime_record.py').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'adapter_reads_child_threads':any(k in p for k in ('subAgent','spawn_agent','parentThreadId')),'contract_documents_spawn_agent':'spawn_agent' in r,'contract_binds_child_evidence':any(re.search(r'child[^\n]{0,100}'+w,r) for w in ('rollout','evidence','record')),'control_adapter_read':len(p)>0})"`` — proxy: a bounded `child` window over the contract, alternated by the tuple ``('rollout','evidence','record')`` and never by a bar; negative control: `references/gate-depth.md` in place of the contract, executed at emission -> ``{'contract_binds_child_evidence': False}``; discrimination: the same command over the two files as they stood at `91d1dbbb951ad267342c8abf8ef46303e963d4d4`, executed at emission -> ``{'contract_binds_child_evidence': False}`` | ``{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': True, 'control_adapter_read': True}`` (exit 0) |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`. The row above is the corrected reader that rubric tells this review
to carry forward, and it was executed, negatively controlled and shown to discriminate before this
report was written.

## Round-completion reading

Run from the repository root against the guide and the round's own commit range, verbatim as
`outcome-review/SKILL.md` Step 6 prints it:

```text
$ python3 - "docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md" "222bc2c..61076aff487dc225f1255d7b9ddbf3573eac0657" <<'PY' ... PY
0 collisions
```

`0 collisions` is a measurement and not a false zero: the plan carries the two tags the reading wants.
`### Guide execution wave 1 (parallel)` through `### Guide execution wave 4` are present, and wave 1
lists five `- **Agent n — …** — IMPL-x` card lists (Agent 1 `IMPL-1, IMPL-2, IMPL-5, IMPL-7`, Agent 2
`IMPL-3`, Agent 3 `IMPL-11, IMPL-13`, Agent 4 `IMPL-9`, Agent 5 `IMPL-10`), so the concurrent-pair set
is non-empty. Waves 2, 3 and 4 each ran a single agent and contribute no concurrent pair by
construction. The range holds 12 commits and both endpoints resolve
(`222bc2c80559ababc3633dceca5b92a2a6e578ab` and `61076aff487dc225f1255d7b9ddbf3573eac0657`). No repair
commit in that range names two cards that ran concurrently in different agents.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still exposes the two historical-only EFFs the
skill names, both `unplanned`, both emitted 2026-08-07, both `no guide`. Nothing here edits,
reclassifies or closes them, and this block is proposal-only: it creates no lifecycle state and is
deliberately outside Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260906-0418-boundary-package-20260906-0815.md`

## Handoff
- Source: `docs/audits/operator-findings-20260906-0418-boundary-package.md`, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421-verify-report-20260906-0755.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: measured at `1128d3c53113a1c1ac202a23e8e6e16c53fe471c`, which equals the expected base, the integration writer's `final_head` and the started HEAD; tree clean at admission, `head_tree == index_tree == a558dd7173946bfa457d35b8627a8296b1088d82`. Admission recomputed end to end — `python3 tools/round_evidence.py admitted-state --root . --collected <the round-7 collection whose writer union is `a4415106691114144` (`fd33313a…`, card `IMPL-8`) plus `orchestrator:integration` (`fd33313a…` -> `1128d3c53113a1c1ac202a23e8e6e16c53fe471c`)> --runtime claude --native <this run's own agent JSONL> --execution-owner reviewer:ab03c760d3370c237 --verdict-owner reviewer:ab03c760d3370c237 --output <state.json>` exit 0, then `python3 tools/protected_runtime_record.py --state <state.json> --runtime claude --native <same JSONL>` exit 0, then `--validate` printing `valid`, exit 0; no coordinate hand-typed. Open set: `python3 references/finding_guard.py open --root .` exit 0, `open findings: 175 / 1041`, two rows for this source report (`#OP-12`, `#OP-14`). Readings: eleven published `Read how` cells extracted from the source lines with the guard's own `_cells` and run verbatim from the repository root, all exit 0 — `#OP-01`, `#OP-02`, `#OP-03`, `#OP-04`, `#OP-05`, `#OP-06`, `#OP-08`, `#OP-09` (under `node -v` `v22.22.3` from `/usr/local/opt/node@22/bin`, `node_modules` already at 550 entries), `#OP-10`, `#OP-11`, `#OP-13`; `#OP-07` classified without execution because its published row is inadmissible. Cell-count derivation over the whole `## Expected effects` table with `references/finding_guard.py`'s own reader, exit 0, thirteen rows at 4 cells and `#OP-07` at 6. This report's own `EFF-01` row: the reading, its negative control (`references/gate-depth.md`) and its discrimination run (both files as they stood at `91d1dbbb951ad267342c8abf8ef46303e963d4d4`), all exit 0. Round-completion reading: `0 collisions` over `222bc2c..61076aff487dc225f1255d7b9ddbf3573eac0657`. No test suite, install, build, probe worktree or mutation was run by this review; nothing but this report was staged, and no commit, stash, checkout, branch or reset was made.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260906-0418-boundary-package-20260906-0815.md`
