# Outcome Review — operator findings 20260906-0828, the round-8 boundary package

## Review moment
- **Date:** 2026-09-06 10:06:00 +0200
- **Branch:** main
- **Commit:** `7cffbdce96cb0bcf76c63a212cac229b372b5274` — verify: round 8 — all five cards verified by a fresh verifier; two target IVs emitted (the sweep rule's blind spot, the misnamed control keys)
- **Source report:** `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
- **Guide:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md` — read from the closing report's `## Handoff` `Source:` field and never assumed. That field lists three entries: the guide, the implementation report `…-impl-report-20260906-0919.md`, and the literal `none`. Exactly one guide is named, so no disambiguation was needed, and it agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 5 in source — 5 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 12.0.1
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, primary checkout, read-only until this report is written`; `authority=final`; `capability=independent effect measurement of Python and Markdown lifecycle artifacts`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=max(standard/promoted, strongest closing rung)` — the closing report's own code-owned record reads `verifier_resolved_model=claude-opus-5` and `verifier_resolved_effort=xhigh`, so this run sits at that floor, is not downshifted, and `never economy` holds; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` (both read from this run's own native launch receipt at `…/subagents/workflows/wf_bcfafa83-108/agent-a30e6a99f53150bbf.jsonl`, never from any report); `workspace_mode=primary checkout, no managed probe worktree allocated`; `expected_base=7cffbdce96cb0bcf76c63a212cac229b372b5274`; `started_head=7cffbdce96cb0bcf76c63a212cac229b372b5274`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `no_history_run_id=a30e6a99f53150bbf` (this run's own `agentId`, distinct from the parent `sessionId` `f748a809-216c-47b0-9c7b-f3949655d274` that a no-history run exists to exclude); `admission_started_at=2026-09-06T07:57:18.724Z`; `writer_terminal_evidence=` two duplicate-free terminal writers, `ab89f4b45b176ada5` (`complete`, `clean`, `expected_base` `f4c7c2972ab5c2e2f7ee8b2b481ffb92ce1f3e85` -> `final_head` `84f25d488a4f49977fd12eec47b40fedbbc50b38`, card `IMPL-5`) and `orchestrator:integration` (`complete`, `clean`, `84f25d48…` -> `7cffbdce96cb0bcf76c63a212cac229b372b5274`), each carrying its own `worker-terminal-receipt-v1`; `execution_owner=reviewer:a30e6a99f53150bbf`; `verdict_owner=reviewer:a30e6a99f53150bbf`; `fallback=none taken`; `escalation=none`. Admission is **granted**: every coordinate resolved from a code-owned artifact, none was hand-typed, and nothing was `not read` before semantic reading began. The complete recomputed envelope is reproduced verbatim below.
- **Routing receipt:** source `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md`; closing report `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`. Open set re-derived here by `python3 "/Users/botmateusz/.claude/skills/outcome-review/references/finding_guard.py" open --root .` -> `open findings: 175 / 1049`, exit 0; of this source report's five refs **none** appears in it, so the closed set is all five. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability independent effect measurement; rung `claude-opus-5`/`xhigh`, at the `max(standard/promoted, strongest closing rung)` floor and never economy. Expected base `7cffbdce96cb0bcf76c63a212cac229b372b5274`; started HEAD the same commit; workspace the primary checkout, no managed probe worktree allocated, and no commit, stage, stash, checkout, branch or reset performed by this run beyond staging this report by its exact path. Execution owner and verdict owner are both `reviewer:a30e6a99f53150bbf`, which a direct fresh protected verifier may hold — neither is any admitted writer. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `3 collisions` / `  f4c7c29 IMPL-1+IMPL-3` / `  f4c7c29 IMPL-2+IMPL-3` / `  f4c7c29 IMPL-3+IMPL-4` — the Step 6 output verbatim, with the reading's own defect named in `## Round-completion reading` below; `f4c7c29` is the wave-1 **integration writer's** commit, not a repair commit, and it touched no card-owned file.
- **Cost vector:** tokens — read from this run's own native record and not estimated: 166 uncached input, 319,504 cache-creation input, 11,097,193 cache-read input, 13,306 output, summed over the 83 records carrying a `usage` object at the time this line was written. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-06T07:57:16.460Z`, admission issued `2026-09-06T07:57:18.724Z`, report written 10:06 local; about 9 minutes, no single reading longer than about 3 seconds. Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 aborted readings, 0 permission refusals. Counts — 3 admission CLI invocations (`admitted-state`, `--state`, `--validate`) plus 1 in-process `launch_coordinates` read of this run's own native record, 2 open-set derivations, 5 published `Read how` cells executed verbatim, 5 independent structural confirmations of the delivered mechanism (source-text reads, not re-runs of the cells), 1 Step 6 reading, 1 live re-derivation of `lifecycle_glob_selector_offenders` over every tracked `tests/test_*.py`; 0 test suites, 0 builds, 0 mutations, 0 probe worktrees, 0 installs. Prompt/context bytes — launch brief 3,374 B; artifacts opened on disk: source report 22,778 B, closing report 62,023 B, guide 29,708 B, `outcome-review/SKILL.md` 31,241 B, `references/untrusted-content.md` 3,421 B, `references/review-lifecycle.md` 37,639 B, `references/runtime-execution.md` 71,342 B, for 258,152 B across the seven files (each read in part or whole; the figure is file size, not tokens).

### Recomputed admission record, verbatim tool output

Derived here, not copied from any report. `python3 tools/round_evidence.py admitted-state --root .
--collected <the orchestrator's collection> --runtime claude --native <this run's own native record>
--execution-owner reviewer:a30e6a99f53150bbf --verdict-owner reviewer:a30e6a99f53150bbf --output
<state>` exited 0, its output was passed **unchanged** to `python3
tools/protected_runtime_record.py --state <state> --runtime claude --native <the same native
record>`, which exited 0, and `python3 tools/protected_runtime_record.py --validate <envelope>`
printed `valid` and exited 0.

```json
{"admission_started_at":"2026-09-06T07:57:18.724Z","admitted_writer_rows":[{"final_head":"84f25d488a4f49977fd12eec47b40fedbbc50b38","joined_at":"2026-09-06T07:12:23.387171+00:00","owner":"ab89f4b45b176ada5","terminal_receipt":{"actual_changed_paths":["tests/test_falsifiable_card_contract.py"],"cards":["IMPL-5"],"collector_status":"normal","expected_base":"f4c7c2972ab5c2e2f7ee8b2b481ffb92ce1f3e85","final_head":"84f25d488a4f49977fd12eec47b40fedbbc50b38","owner":"ab89f4b45b176ada5","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"7cffbdce96cb0bcf76c63a212cac229b372b5274","joined_at":"2026-09-06T07:56:48.097170+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round8-wave2-agent1-workstream-C.md","docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-0919.md","docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md"],"cards":[],"collector_status":"normal","expected_base":"84f25d488a4f49977fd12eec47b40fedbbc50b38","final_head":"7cffbdce96cb0bcf76c63a212cac229b372b5274","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["ab89f4b45b176ada5","orchestrator:integration"],"execution_owner":"reviewer:a30e6a99f53150bbf","expected_base":"7cffbdce96cb0bcf76c63a212cac229b372b5274","issued_at":"2026-09-06T07:57:18.724Z","no_history_run_id":"a30e6a99f53150bbf","verdict_owner":"reviewer:a30e6a99f53150bbf"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

The writer union in the collection reaches this checkout's HEAD by construction, not by assertion:
`ab89f4b45b176ada5` runs `f4c7c297…` -> `84f25d48…` and `orchestrator:integration` runs `84f25d48…`
-> `7cffbdce…`, which `git rev-parse HEAD` confirms is the checkout's HEAD at the moment admission
was derived and still was when this report was written.

## Measurable set

`python3 "/Users/botmateusz/.claude/skills/outcome-review/references/finding_guard.py" open --root .`
exited 0 and printed `open findings: 175 / 1049`. Grepping its 180-line table for
`operator-findings-20260906-0828-round-8-boundary-package.md#` returns **0** rows: not one of this
source report's five findings is still open, so all five are closed and all five are measurable.

The closing report gives every card of the guide the outcome `verified` (Dashboard: 5 total, 5
implemented, 0 partial, 0 not implemented; `## Card verification` records `verified` on each of
`IMPL-1`..`IMPL-5`), so no card is excluded for being `partial`, `failed`, `blocked` or
`not checked`. The guide's own `**Source:**` lines map the cards to the findings:

| Card | Closes | Closing report's outcome |
|---|---|---|
| `#IMPL-1` | `#OP-01` | verified |
| `#IMPL-2` | `#OP-02` | verified |
| `#IMPL-3` | `#OP-03` (plus two refs owned by other source reports) | verified |
| `#IMPL-4` | `#OP-04` | verified |
| `#IMPL-5` | `#OP-05` (plus one ref owned by another source report) | verified |

`IMPL-3` and `IMPL-5` also name additional `**Source:**` refs in
`docs/audits/operator-findings-20260906-0418-boundary-package.md` and
`docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`. Those belong
to other source reports and are out of scope here under the skill's one-source-report-per-run rule;
this run reconciles exactly the five refs of the named source report.

Reconciliation: **5 in source = 5 measured + 0 excluded.** No finding of this report is unaccounted
for.

## How the `Read how` cells were resolved

Every cell was extracted from the source report's `## Expected effects` table by splitting the row on
` | ` and taking the command text the cell wraps in double backticks, up to the trailing
proxy declaration, so the bytes executed are the report's own and never a retyping. Each was written to its own file and run with
`bash <file>` from the repository root. None of the five contains a literal `|`, a `\|` alternation,
an absolute line range, or a whole-graph count, and each declares its proxy and a negative control
executed at emission, as the report's own preamble to the table states.

Applying the rubric of `references/review-lifecycle.md` `## Expected effects`, all five rows are
**admissible**: four cells each, an exact `path#ID` subject in the same report, an executable
observable, and a `Value at emission` a third party can compare against without reading the finding's
prose. Two rows deserve the argument written out rather than assumed:

- **`#OP-03`** is the weakest reading of the five. Its first key is
  `bool(re.search(r'metadata\.get\((.)guide', f))` over a 3,000-character window, and its second is a
  substring set over the whole of `tools/codex_thread.py` — one spelling of a call standing near a
  behavioural subject, which the rubric bans *where the behaviour and not the spelling is the
  subject*. The row survives because its own `Observable` cell declares the narrower claim it
  actually makes — "whether `record_launch` **has a branch that reads `guide` optionally**", a
  structural property of the source, not a runtime behaviour — and because it declares its proxy and
  carries a negative control that discriminates. It is admitted on that reading, and this report did
  not rest the verdict on it: the delivered branch was also read structurally (below), so the proxy
  is not load-bearing here.
- **`#OP-02`** and **`#OP-05`** each carry a third dict key spelled `control_…` that is the
  observable's own complement rather than a control, so it necessarily moves with the repair. That is
  a defect of the reading, and it is **already carried forward** as
  `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-02`,
  which `finding_guard.py open` lists as open. It is not re-emitted here. It does not make either row
  inadmissible: the rubric's declared negative control is the one written after `negative control:` in
  the cell, and in both rows that control is a different named input which discriminates.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-01` | `achieved` | whether `impl-guide/SKILL.md` names the directory-boundary form for a minute-stamped artifact and the ownership reader's docstring names the admitted forms | `{False, False, True}` | `{True, True, True}` | the source report's `#OP-01` `Read how` cell, run verbatim — full text in `### OP-01` below |
| `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-02` | `achieved` | whether `launch_pair` refuses a Claude call carrying the harness alias `opus` and still records the canonical `claude-opus-5` | `{False, True, ('opus', 'xhigh')}` | `{True, True, "refused: DECLARED_MODEL_IS_AN_ALIAS: 'opus' is a harness alias, not t"}` | the source report's `#OP-02` `Read how` cell, run verbatim — full text in `### OP-02` below |
| `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-03` | `achieved` | whether `record_launch` has a branch that reads `guide` optionally and whether the client or the recorder allocates the `calls` inventory when the context names none | `{False, False, True}` | `{True, True, True}` | the source report's `#OP-03` `Read how` cell, run verbatim — full text in `### OP-03` below |
| `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-04` | `achieved` | whether the tier section's default reads `standard` and names a recorded failure or an architectural reason as the condition for `high` | `{False, False, True}` | `{True, True, True}` | the source report's `#OP-04` `Read how` cell, run verbatim — full text in `### OP-04` below |
| `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-05` | `achieved` | whether `IMPL-14`'s selector names the exact guide path and whether a reader sweeps `tests/` for lifecycle-globbing selectors | `{False, False, True}` | `{True, True, False}` | the source report's `#OP-05` `Read how` cell, run verbatim — full text in `### OP-05` below |

This table is **not** parsed by the lossless checker and mints no identity. All five rows are
`achieved`, so all five carry nothing forward and none emits an `EFF-nn`.

### `OP-01` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tools/round_evidence.py').read_text();i=t.index('def plan_ownership');doc=t[i:i+1600];print({'impl_guide_names_the_directory_boundary_form':bool(re.search(r'minute-stamped[^.]{0,300}trailing slash',g,re.I)),'ownership_reader_docstring_names_the_admitted_forms':bool(re.search(r'trailing slash',doc,re.I)),'control_reader_admits_a_prefix_today':'p.startswith(boundary)' in t})"
{'impl_guide_names_the_directory_boundary_form': True, 'ownership_reader_docstring_names_the_admitted_forms': True, 'control_reader_admits_a_prefix_today': True}
```

Exit 0. Emission `{False, False, True}`, now `{True, True, True}`: both substantive keys moved and the
control is unchanged, which is what the finding's Outcome named.

The reading was not trusted on its own. `impl-guide/SKILL.md` carries the sentence twice, once in each
place the finding asked for — line 267 (Step 3, the files rule) reads "with a trailing slash
(`docs/audits/`), never a `YYYYMMDD-HHMM` placeholder no writer can produce", and lines 309-310 (Step
4, the agent lines) read "that same trailing slash directory boundary (`docs/audits/`), never the
`YYYYMMDD-HHMM` placeholder — the ownership reader admits exactly the two forms, an exact path or a
trailing slash prefix." `plan_ownership`'s docstring now opens "A boundary admits exactly two forms:
an exact path, or a directory boundary ending in a trailing slash that admits every path it
prefixes," and states the minute-stamped rule outright. The admission the sentences describe is the
one the reader actually performs — `tools/round_evidence.py:465` is
`p == boundary or (boundary.endswith("/") and p.startswith(boundary))` inside the writer-ownership
check of `generate_round`, the exact expression the finding cited as already present and undocumented.
The finding's purpose — a planner can declare a not-yet-existing minute-stamped artifact and the
writer's capture is not refused — landed.

### `OP-02` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import sys;sys.path.insert(0,'.');from tools import round_evidence as r;exec('def pair(c):\n try: return r.launch_pair(c)\n except r.RoundEvidenceError as e: return '+chr(34)+'refused: '+chr(34)+'+str(e)[:60]');a={'runtime':'claude','arguments':{'model':'opus','effort':'xhigh'}};k={'runtime':'claude','arguments':{'model':'claude-opus-5','effort':'xhigh'}};print({'declare_refuses_a_harness_alias':str(pair(a)).startswith('refused'),'declare_records_the_canonical_id':pair(k)==('claude-opus-5','xhigh'),'control_alias_pair_today':pair(a)})"
{'declare_refuses_a_harness_alias': True, 'declare_records_the_canonical_id': True, 'control_alias_pair_today': "refused: DECLARED_MODEL_IS_AN_ALIAS: 'opus' is a harness alias, not t"}
```

Exit 0. The one substantive key that could move, `declare_refuses_a_harness_alias`, moved `False` ->
`True`; `declare_records_the_canonical_id` was already `True` at emission and still is, so the
conjunction the observable names now holds.

The refusal was read in full rather than at the cell's 60-character truncation, by calling
`launch_pair` directly on the same alias call: `DECLARED_MODEL_IS_AN_ALIAS: 'opus' is a harness
alias, not the canonical runtime identifier the Claude adapter reads from the transcript
(claude-<family>-<version>, e.g. claude-opus-5, claude-sonnet-5, claude-fable-5-1); declare the exact
transcript id — no alias table, no translation`. It names the alias and the canonical form and
translates nothing, which is exactly what the finding's repair shape required and what its
`What must not be built` clause forbade going beyond. The finding's purpose — a harness alias can no
longer be declared and then read as `mismatch` against every transcript — landed.

The third key moved with the repair because it is the observable restated, not a control. That is
`#IV-02`'s subject, already open, and is not re-emitted here.

### `OP-03` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib,re;t=pathlib.Path('tools/launch_preconditions.py').read_text();i=t.index('def record_launch');f=t[i:i+3000];c=pathlib.Path('tools/codex_thread.py').read_text();print({'record_launch_has_a_guide_less_probe_branch':bool(re.search(r'metadata\.get\((.)guide',f)),'client_allocates_the_calls_inventory_when_absent':any(w in c+f for w in ('mkstemp','NamedTemporaryFile',chr(46)+'get('+chr(34)+'calls'+chr(34),chr(46)+'get('+chr(39)+'calls'+chr(39))),'control_probe_class_exists':'PROBE_TASK_CLASS' in t})"
{'record_launch_has_a_guide_less_probe_branch': True, 'client_allocates_the_calls_inventory_when_absent': True, 'control_probe_class_exists': True}
```

Exit 0. Emission `{False, False, True}`, now `{True, True, True}`.

Because this reading is the weakest of the five (see the admissibility section above), the
delivered mechanism was read structurally as well, from the same 3,000-character window the cell
takes. `record_launch` now reads

- `guide = metadata.get("guide")` and `named = metadata.get("calls")`,
- `probe = guide is None and metadata.get("task_class") == PROBE_TASK_CLASS`,
- `if guide is None and not probe: raise KeyError("guide")` — a context that merely lost its guide is
  still refused, which is what keeps the branch from being a hole,
- `"agent": metadata.get("agent") if probe else metadata["agent"]`,
- `if probe: call["provenance"] = PROBE_TASK_CLASS`,
- a `mkstemp(prefix="launch-calls-", suffix=".json", dir=context.parent)` allocation when no inventory
  path is named, against `Path(named), "x"` when one is — so the pre-created-file `File exists`
  refusal the finding measured cannot recur on the probe path, and
- `if probe:` returning before `declare(Path(guide), metadata["wave"], read_calls(calls_path), …)`, so
  a probe skips the wave declaration rather than failing it.

The finding's purpose — a probe or a read-only listing launches outside every guide wave — landed, and
it landed as behaviour, not only as a spelling.

### `OP-04` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();i=g.index('## REASONING TIER');s=g[i:i+4000];print({'default_tier_is_standard':bool(re.search(r'Default:\s*'+chr(96)+'standard'+chr(96),s)),'high_needs_a_recorded_failure_or_an_architectural_reason':any(w in s for w in ('recorded '+chr(96)+'failed'+chr(96),'architectural reason')),'control_section_found':len(s)>1000})"
{'default_tier_is_standard': True, 'high_needs_a_recorded_failure_or_an_architectural_reason': True, 'control_section_found': True}
```

Exit 0. Emission `{False, False, True}`, now `{True, True, True}`; the control is unchanged.

The section itself was read rather than inferred from the two booleans. It now says **Assign
`standard` for most cards** — "This is the rung a card gets absent either condition below" — and
**Assign `high` only when EITHER of these is true**, the two conditions being a card that "repeats one
that recorded `failed` or `partial` in an earlier round" and a card "whose own triage line names the
architectural change". The three phrases the finding named as no longer sufficient are struck by name:
"Creates a pattern", "touches more than three files" and "redesigns a guard" alone do not select it.
The escalation path is named as "the promoted rung and the retry ladder of
`references/runtime-execution.md`", and the `economy` block is unchanged. **Default: `standard`**
closes the section. The finding's purpose — a planner following the toolkit no longer over-tiers by
construction — landed, and this package's own guide was its first measurement: the guide tiers four of
five cards `standard` and only `IMPL-3`, the ratified third attempt on a subject with a recorded
`partial`, `high`.

### `OP-05` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ python3 -c "import pathlib,re;t=pathlib.Path('tests/test_falsifiable_card_contract.py').read_text();ts=list(pathlib.Path('tests').glob('test_*.py'));sweep=any(re.search(r'def test_[a-z_]*'+w+'[a-z_]*glob',p.read_text()) for p in ts for w in ('lifecycle','selector'));print({'impl14_selector_is_the_exact_guide_path':'boundary-package-impl-guide-*.md' not in t and 'boundary-package-impl-guide-20260906-0421.md' in t,'a_reader_sweeps_test_selectors_that_glob_lifecycle_paths':sweep,'control_glob_present_today':'boundary-package-impl-guide-*.md' in t})"
{'impl14_selector_is_the_exact_guide_path': True, 'a_reader_sweeps_test_selectors_that_glob_lifecycle_paths': True, 'control_glob_present_today': False}
```

Exit 0. Both substantive keys moved `False` -> `True`. The third key moved too, because it is the
first key's own complement rather than a control — `#IV-02`'s subject again, open and not re-emitted.

Read structurally as well: `tests/test_falsifiable_card_contract.py:3837` now names
`operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md` as an exact path
component, the glob is gone, and `lifecycle_glob_selector_offenders` (line 3915) plus
`LifecycleGlobSelectorSweepTests` (line 3971) are the sweep. Re-derived here over every tracked
`tests/test_*.py`, the offender list is `[]`. The finding's purpose — no test selector reads a
lifecycle report as a guide, and a reader names any that would — landed for the class the finding
described.

The sweep's rule is narrower than the class `#OP-05` named, and that residue is already carried
forward as
`docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01`,
which `finding_guard.py open` lists as open. Under this skill's boundary it is not re-measured, not
re-litigated, and not re-emitted here; it is named so that a reader of this report is not misled into
thinking the class is fully closed.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| — | none | all five findings of the source report were measured; `finding_guard.py open` lists none of them |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and all five of its members classified
`achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case, and
**not** an empty eligible set: five measurements were made and this report is the record of the
readings. `Scope:` is therefore `none` rather than a deferral row.

Nothing here closes, reopens or edits anything. `OP-01` through `OP-05` were already closed by the
independent verification; this report adds only the reading that their purposes, and not merely their
cards, landed. The two residues this round left — the sweep's narrower rule and the two misnamed
`control_` keys — are `#IV-01` and `#IV-02` of the closing report, both already open in the graph, and
both stay exactly where the graph has them.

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

Run from the repository root against the guide and the round's range
`3c56408..3afe70d0cee11934509c53cc5d16836745ac44ae`, using Step 6's script unmodified. Output
verbatim:

```text
3 collisions
  f4c7c29 IMPL-1+IMPL-3
  f4c7c29 IMPL-2+IMPL-3
  f4c7c29 IMPL-3+IMPL-4
```

The reading is recorded as it printed, and it is wrong about what it names. Its stated subject is "a
later **repair** commit touching both", and the script has no notion of repair: it splits every commit
body in the range on `IMPL-\d+` and pairs whatever it finds. `f4c7c29` is the wave-1 **integration
writer's** commit — `chore: round 8 wave 1 — the integration writer's commit: context budget
re-recorded, worker reports, stage row`. Its body carries the sentence "Agent 1 (Sonnet 5 at xhigh,
the D-15 default tier) delivered IMPL-1, IMPL-2 and IMPL-4; Agent 2 (Opus 5 at xhigh, the ratified
third attempt) delivered IMPL-3", which is a summary of who ran what, and that one sentence is the
entire source of the three pairs. `git show --stat f4c7c29` touches `CLAUDE.md`, the cycle stage
table, two worker reports, `tests/fixtures/skill-behaviour/context-budget.json` and
`tests/test_skill_behaviour.py` — the context-budget re-record — and not one card-owned product file
that a repair of `IMPL-1`, `IMPL-2`, `IMPL-3` or `IMPL-4` would have to touch.

The round's actual card commits are `dbc329e` (`IMPL-1`, `IMPL-2`, `IMPL-4`, one agent in sequence,
which Step 6 correctly does not count as a concurrent pair), `fb08770` (`IMPL-3` alone) and `84f25d4`
(`IMPL-5`, wave 2). No commit in the range repairs a pair of cards that ran in different agents of the
same wave.

This is a defect of the Step 6 reading, not of the round's packing, and it is **not** an `EFF-nn`: no
finding of the source report is about it, and this skill's boundary sends a defect noticed while
reading to the skill that owns that lens. It is recorded here so that the verbatim `3 collisions` line
above is not read, by this cycle or a later one, as an orchestrator packing error it is not.

## Next step

`none`

## Handoff
- Source: `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `7cffbdce96cb0bcf76c63a212cac229b372b5274`; the five `Read how` cells of the source report's `## Expected effects`, each extracted from the report's own bytes and run verbatim from the repository root, all exit 0, reproduced in full in `## Measurements`; the open set from `python3 "/Users/botmateusz/.claude/skills/outcome-review/references/finding_guard.py" open --root .` -> `open findings: 175 / 1049`, exit 0, containing none of this report's five refs; the structural re-reads of `impl-guide/SKILL.md` lines 267 and 309-310, `tools/round_evidence.py` `plan_ownership` and line 465, the full `launch_pair` alias refusal, the `record_launch` probe branch, the `## REASONING TIER AND CAPABILITY REQUIREMENTS` section, and `lifecycle_glob_selector_offenders` returning `[]` over every tracked `tests/test_*.py`; the Step 6 reading over `3c56408..3afe70d0cee11934509c53cc5d16836745ac44ae` and `git show --stat f4c7c29`; the recomputed protected-admission envelope from `tools/round_evidence.py admitted-state` -> `tools/protected_runtime_record.py --state` -> `--validate` (`valid`), all exit 0
- Next: `none`
