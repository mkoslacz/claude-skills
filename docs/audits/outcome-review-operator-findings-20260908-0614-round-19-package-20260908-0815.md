*plumbrule v14.0.0*

# Outcome Review — operator findings 20260908-0614, the round-19 package

## Review moment
- **Date:** 2026-09-08 08:15:00 +0200
- **Branch:** main
- **Commit:** `10f5d15055d38b6fed8f415cd41b06b25943ce13` — verify: round 19 — 6 of 6 verified, and my boundary label was wrong in three places
- **Source report:** `docs/audits/operator-findings-20260908-0614-round-19-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md`
- **Guide:** `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626.md` — read from the closing report's `## Handoff` `Source:` field and from nowhere else. That field names three values; exactly one is a guide, the second is the round's implementation report, the third is the literal `none`, so no disambiguation was needed and no path discovery was performed.
- **Findings:** 3 in source — 3 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill), a freshly launched no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 14.0.0
- **Protected admission:** `direct-protected-admission-v1` — **admitted**, recomputed here in full by the code-owned tools and never copied from any report (`### Recomputed admission, verbatim tool output`). Complete recomputed envelope: `task_class=outcome measurement`; `route=freshly launched no-history sub-agent on the Claude Code harness, workflow wf_73e04ca6-d26, primary checkout for read-only derivation plus lazily created detached managed probe worktrees for every cited reading`; `authority=final verdict owner`; `capability=model and effort read back from this run's own native launch record, not from a default`; `reasoning_tier=final`; `required_reasoning_tier=final` (the maximum of the `standard/promoted` floor and the round's strongest implementing rung, `high`/`claude-opus-5`/`xhigh`); `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=shared working directory, read-only in the primary checkout, serialized managed probe worktrees for execution`; `expected_base=10f5d15055d38b6fed8f415cd41b06b25943ce13`; `started_head=10f5d15055d38b6fed8f415cd41b06b25943ce13`; `recovered_head=10f5d15055d38b6fed8f415cd41b06b25943ce13` (no recovery needed); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=10f5d15055d38b6fed8f415cd41b06b25943ce13`; `head_tree=48a95b12f616792cdf8b3e69dbfb19e64c95f5f6`; `index_tree=48a95b12f616792cdf8b3e69dbfb19e64c95f5f6` (equal, both re-derived here); `staged_paths` empty at admission; `tracked_worktree_diff` empty; `untracked_paths` empty; `no_history_run_id=aab5973f097d1ea25` (this launch's own `agentId`, not the parent `sessionId` `85be2667-1d76-4647-8140-b1a71a5d8b88`); `no_history_semantic_inputs` the two ordered argument paths of this run plus `references/untrusted-content.md` and the ban on taking any value from the implementation report, the guide or the verification; `mechanical_launch_envelope` the Claude Code launch record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_73e04ca6-d26/agent-aab5973f097d1ea25.jsonl`, whose first `assistant` record carries `message.model` `claude-opus-5` and top-level `effort` `xhigh` at `2026-09-08T06:02:37.493Z`; `writer_terminal_evidence` three `worker-terminal-receipt-v1` records, every one `complete` with `workspace_closeout` `clean`; `execution_owner=outcome-reviewer:aab5973f097d1ea25`; `verdict_owner=outcome-reviewer:aab5973f097d1ea25`, both disjoint from every writer owner; `fallback` none exercised; `escalation` none.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, never discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 114 / 1148`, exit 0; that listing carries none of `OP-01`, `OP-02`, `OP-03` of this source report, so the closed set is exactly three. `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1148 findings, 1214 cards, 114 open); 979 artifacts in scope, 979 Git-visible, 0 changed since the base`, exit 0. Route: Claude Code workflow sub-agent; authority final verdict owner; capability accepted model and effort read back from the launch record; rung `final` / `claude-opus-5` / `xhigh`. Expected base `10f5d15055d38b6fed8f415cd41b06b25943ce13`; started HEAD the same; HEAD unchanged from the first metadata read to the last. Workspace: the primary checkout for read-only derivation only, with every cited `Read how` executed in a detached managed probe worktree. Execution owner and verdict owner both `outcome-reviewer:aab5973f097d1ea25`. No fallback, no escalation.
- **Concurrent-pair collisions:** `0 collisions`, `corpus: 9 concurrent pairs`, `shared-file arm: 0 pairs share a declared file`, `subject arm: 2 commits name two or more cards` — Step 6's recipe taken from `outcome-review/SKILL.md` unmodified and run from the repository root against the guide named above and the round's range `26a9c53bc468bf323c61d9c944058caab411581d..4c5db736776de82de8d0fddbb6c72f8df59c65cc`, exit 0. The **shared-file arm could not fire** over this range: the wave's two agents declare disjoint file lists (`impl-guide/SKILL.md`, `references/impl-guide-areas-01-09.md`, `references/review-lifecycle.md`, `start-impl/SKILL.md` against `tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py`), so no concurrent pair shares a declared file and that arm is structurally unable to produce a hit. The **subject arm could** and did reach two commits — `0c80853` "round 19 wave 1 W: Workstream A — IMPL-1, IMPL-2, IMPL-3" and `b68f8e6` "round 19 wave 1 W: Workstream B — IMPL-4, IMPL-5, IMPL-6" — but each names only its own agent's sequence, which Step 6 correctly does not count as a concurrent pair. So `0 collisions` here is one live arm returning nothing and one dead arm, not a fully checked-and-sound result. Full verbatim output in `## Round-completion reading`.
- **Cost vector:** tokens — read from this run's own native record and not estimated, summed over the 105 assistant records carrying a `usage` object at the time this line was written: 210 uncached input, 414,398 cache-creation input, 17,063,778 cache-read input, 20,503 output, 17,498,889 total. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — `2026-09-08T06:02:37.493Z` to `2026-09-08T06:13:09Z`, about 10.5 min at the moment this line was frozen; local timings: 8 managed probe children, every one exit 0, the longest the `tests.test_skill_behaviour` in-process run behind `OP-03`. Coordination — one launch, no sub-launches. Prompt/context bytes: the two argument paths total 104,672 B (source report 27,693 B, closing report 76,979 B); the guide read for its card-to-finding mapping is 57,720 B; `outcome-review/SKILL.md` is 34,100 B.

### Recomputed admission, verbatim tool output

Derived here from the retained collection the brief named, using this run's own native record. No
coordinate was hand-typed and no value was copied from the round's implementation report or its
verification. The brief's claim that `launch_preconditions.py --admission-collection` had returned
exit 0 before this launch was re-measured rather than trusted, and it reproduces.

```text
$ python3 tools/launch_preconditions.py --root . \
    --expected-base 10f5d15055d38b6fed8f415cd41b06b25943ce13 \
    --admission-collection <scratchpad>/round19/wave1c/collected3.json
exit=0

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round19/wave1c/collected3.json \
    --runtime claude-code --native <this run's own native record> \
    --execution-owner outcome-reviewer:aab5973f097d1ea25 \
    --verdict-owner outcome-reviewer:aab5973f097d1ea25 --output <state>
{"admission_started_at":"2026-09-08T06:02:37.493Z","canonical_cwd":"/Users/botmateusz/workspaces/claude/claude-skills","execution_owner":"outcome-reviewer:aab5973f097d1ea25","expected_base":"10f5d15055d38b6fed8f415cd41b06b25943ce13","no_history_run_id":"aab5973f097d1ea25","verdict_owner":"outcome-reviewer:aab5973f097d1ea25","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5","writers":[ ... three rows ... ]}
exit=0

$ python3 tools/protected_runtime_record.py --runtime claude-code \
    --native <this run's own native record> --state <state>
schema: direct-protected-admission-v1
sorted top-level keys: ['admission_started_at', 'admitted_writer_rows', 'direct_launch_receipt', 'schema', 'verifier_resolved_effort', 'verifier_resolved_model']
direct_launch_receipt: {"accepted_effort": "xhigh", "accepted_model": "claude-opus-5", "admitted_writer_owners": ["ab9883161c8092a5c", "ad1458358c59daa6d", "orchestrator:integration"], "execution_owner": "outcome-reviewer:aab5973f097d1ea25", "expected_base": "10f5d15055d38b6fed8f415cd41b06b25943ce13", "issued_at": "2026-09-08T06:02:37.493Z", "no_history_run_id": "aab5973f097d1ea25", "verdict_owner": "outcome-reviewer:aab5973f097d1ea25"}
admitted_writer_rows: 3
exit=0

$ python3 tools/protected_runtime_record.py --validate <record>
valid
exit=0
```

The three admitted writers, each with its own code-owned `worker-terminal-receipt-v1`, all
`terminal_state: complete` and `workspace_closeout: clean`:

| Owner | Cards | Writer base | Writer final head | Changed paths |
|---|---|---|---|---|
| `ab9883161c8092a5c` | `IMPL-1`, `IMPL-2`, `IMPL-3` | `26a9c53` | `eb8c0e471f3b0e70be21b3a39f812b62ca8572e1` | `impl-guide/SKILL.md`, `references/impl-guide-areas-01-09.md`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `tests/test_report_content_contract.py`, `tests/test_round_close.py`, `tests/test_runtime_execution_contract.py`, `tools/round_close.py` |
| `ad1458358c59daa6d` | `IMPL-4`, `IMPL-5`, `IMPL-6` | `26a9c53` | `d2256d89e6dfd8ccbabb9b25e7af674429eecde1` | `tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py` |
| `orchestrator:integration` | — | `b68f8e6` | `10f5d15055d38b6fed8f415cd41b06b25943ce13` | `CLAUDE.md`, the cycle-state failure register, the round's implementation and verification reports, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `tests/test_skill_payload_budget.py` |

`issued_at` equals `admission_started_at` exactly. The two writer final heads are the writers' own
workspace commits, not ancestors of the admitted HEAD, which is the cherry-pick provenance shape the
contract admits; the integration writer's own final head is the admitted HEAD itself.

## Measurable set

`python3 references/finding_guard.py open --root .` returns `open findings: 114 / 1148`. None of the
three `OP-nn` refs of this source report appears in that listing, so all three are closed and all
three are measurable. The closing report marks every one of the guide's six cards `verified` — no
card is `partial`, `failed`, `blocked` or `not checked` — so no finding is excluded on a card
outcome.

Card-to-finding mapping, read from each card's own `**Source:**` line in the guide and never inferred
from card titles:

| Card | Source finding | Closing-report outcome | In scope here |
|---|---|---|---|
| `#IMPL-1` | `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-01` | verified | yes |
| `#IMPL-2` | `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-02` | verified | yes |
| `#IMPL-4` | `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-03` | verified | yes |
| `#IMPL-3` | `docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md#EFF-01` | verified | no — a different source report, out of this run's single-report scope |
| `#IMPL-5` | `…-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-01` | verified | no — same reason |
| `#IMPL-6` | `…-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md#IV-02` | verified | no — same reason |

Reconciliation: **3 findings in the source report; 3 measured; 0 excluded.** The count reconciles
against exactly one report's finding list, as the one-source-report-per-run rule requires. The three
cards closing round-18 refs are not excluded findings of *this* source report — they belong to two
other source reports and would be measured by their own runs.

**A correction to the brief that launched this run,** recorded because it changes which ref a reader
should follow. The brief describes `OP-03` as the finding "whose subject was the payload headroom",
repaired by moving content out of `impl-guide/SKILL.md`. Read from the source report's own bytes,
`OP-03`'s subject is the `current_remeasure` per-file arithmetic that nothing re-derives, and its
card is `#IMPL-4`. The payload-headroom finding is
`docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md#EFF-01`,
carded by `#IMPL-3`, and it belongs to a different source report. The scepticism the brief asked for
was applied in full anyway and is recorded in `### The relocation question, measured`, attached to
the ref that actually owns it; it emits no row here, because a run measures one source report.

Every `## Expected effects` row of the source report was checked against the admissibility rubric in
`references/review-lifecycle.md` before any reading was run. All three are admissible: each names an
exact `path#ID` in the same report, reaches its observable through the finding's own paths and
symbols, carries an executable `Read how` with a non-refusal `Value at emission`, uses no absolute
line range, no single call spelling, no whole-graph count and no literal bar, and declares itself
exact (`OP-02`) or declares its proxy with an executed negative control (`OP-01`, `OP-03`). No
finding is class C.

## Measurements

Every `Read how` below was extracted **programmatically** from the source report's `## Expected
effects` table rather than retyped, and executed verbatim against the tree at
`10f5d15055d38b6fed8f415cd41b06b25943ce13`. No value in this section comes from the implementation
report, the guide, or the verification report; every one is the stdout of a command run in this
session. All three exited 0 with empty stderr.

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-01` | achieved | errors the `tests.test_report_content_contract` readers attribute to `## Card results` Evidence cells whose mapping literal opens and never closes, beside whether either shipped brace-matching guard runs for such a cell | `reader_errors_naming_the_unclosed` 0, `fixture_dateless_cell_closed` 1, `fixture_same_cell_truncated` 0, `mapping_check_runs_for_an_unclosed_cell` `{'tests/test_report_content_contract.py': [False], 'tools/round_close.py': [False]}` | `reader_errors_naming_the_unclosed` **5**, `fixture_dateless_cell_closed` 1, `fixture_same_cell_truncated` **1**, `mapping_check_runs_for_an_unclosed_cell` `{'tests/test_report_content_contract.py': [False, True], 'tools/round_close.py': [True, False]}`; the two keys the finding said must not move did not (`cells_never_closed` and `cells_closed` byte-identical) | the source report's own `OP-01` cell, run verbatim |
| `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-02` | achieved | the required modification paths, and the defect count, that the module's own instruction readers derive from a prohibition step and from a citation step | `prohibition_required_paths` `['tests/fixtures/runtime-execution/guide-plan-defect-baseline.json']`, `citation_required_paths` `['docs/audits/operator-decisions-20260906-1254-round-9-walkthrough.md']`, `false_defects_reported` 4, `true_positive_defects_reported` 2, `subject_paths_tracked` 2 | `prohibition_required_paths` `[]`, `citation_required_paths` `[]`, `false_defects_reported` **0**, `true_positive_defects_reported` still 2, `subject_paths_tracked` still 2 | the source report's own `OP-02` cell, run verbatim |
| `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-03` | achieved | the number of live tests in `tests.test_skill_behaviour` that reject an inverted round-18 component-arithmetic claim inside the fixture's `current_remeasure` narrative | `substitutions_applied` 2, `tests_run` 267, `tests_rejecting_the_mutation` `[]`, `failures_plus_errors` 0 | `substitutions_applied` still 2 (no anchor silently missed), `tests_run` **271**, `tests_rejecting_the_mutation` `['test_the_newest_current_remeasure_entry_re_derives_clean']`, `failures_plus_errors` **1** | the source report's own `OP-03` cell, run verbatim |

This table is not parsed by the lossless checker and mints no identity. All three rows are `achieved`
and carry nothing forward, so no `EFF-nn` row is owed by any of them.

### The three values now, verbatim

```text
$ OP-01
{'cells_never_closed': {'20260908-0327.md': ['IMPL-2', 'IMPL-3', 'IMPL-4', 'IMPL-9'], '20260908-0521.md': ['IMPL-2']}, 'cells_closed': {'20260908-0327.md': 3, '20260908-0521.md': 4}, 'reader_errors_naming_the_unclosed': 5, 'fixture_dateless_cell_closed': 1, 'fixture_same_cell_truncated': 1, 'mapping_check_runs_for_an_unclosed_cell': {'tests/test_report_content_contract.py': [False, True], 'tools/round_close.py': [True, False]}}

$ OP-02
{'prohibition_required_paths': [], 'citation_required_paths': [], 'false_defects_reported': 0, 'true_positive_defects_reported': 2, 'subject_paths_tracked': 2}

$ OP-03
{'mutation': 'round-18 component arithmetic inverted: review-lifecycle 401 to 0, impl-guide 13 to 401', 'substitutions_applied': 2, 'tests_run': 271, 'tests_rejecting_the_mutation': ['test_the_newest_current_remeasure_entry_re_derives_clean'], 'failures_plus_errors': 1}
```

### The forward half — can each reading still fail now that its card is done

The source report's own `A-02` states the two-tree obligation out loud. It was discharged by
measurement, not by argument.

The backward half is the difference between `Value at emission` and `Value now` above. The forward
half is the same command executed against the tree the repair is absent from:
`26a9c53bc468bf323c61d9c944058caab411581d`, the round's own base, which is also the `expected_base`
recorded in both card writers' terminal receipts. Both trees were read in lazily created detached
**managed probe worktrees** pinned to the full SHA (`references/scratch_workspace.py`, owners
`verifier:outcome-review-aab5973f097d1ea25-head` and `…-preround`, limits `max_live_owners=2`,
`max_managed_bytes=3221225472`, `min_free_bytes=2147483648`), every child exit 0 with empty stderr.
The primary checkout was never mutated for a reading: HEAD is
`10f5d15055d38b6fed8f415cd41b06b25943ce13` and `git status --porcelain` empty before and after, and
`python3 references/scratch_workspace.py audit --repo . --assert-clean --json` afterwards reports
`"rows": []`, `"violations": []`, `"managed_path_count": 0`, `"allocated_bytes": 0`,
`"logical_bytes": 0`, exit 0.

The probe ran the recorded recipe rather than a paraphrase: each cell is `python3 -c "<script>"`, the
script half contains **zero** shell metacharacters (`$`, backslash, backtick counted directly on the
extracted bytes for all three), so passing it as a single argv element is exactly what a shell would
have passed.

| Finding | Moves at this commit | Returns to the emission value when the repair is absent | Verdict on the row itself |
|---|---|---|---|
| `…-round-19-package.md#OP-01` | yes — `value_now == value_at_emission` is `False` | yes — the same command on the pre-round tree `26a9c53` returns a string **byte-identical** to `Value at emission` | admissible; the reading can still fail once the card is done |
| `…-round-19-package.md#OP-02` | yes — `value_now == value_at_emission` is `False` | yes — byte-identical to `Value at emission` on `26a9c53` | admissible; the reading can still fail once the card is done |
| `…-round-19-package.md#OP-03` | yes — `value_now == value_at_emission` is `False` | yes — byte-identical to `Value at emission` on `26a9c53` | admissible; the reading can still fail once the card is done |

The comparison is byte equality on the whole stdout string, not an eyeballed resemblance. That is a
measurement about this round's `## Expected effects` cells and nothing more — it says the cells
discriminate, not that every repair is complete.

### Supporting readings, which are not any finding's `Value now`

These were run to test the classification above, because a row called `achieved` is only worth
writing if the mechanism behind the moved number is real.

1. **`OP-01`'s prospective sweep is non-vacuous, and it reaches the first artifact it could help.**
   `tracked_report_corpus(CARD_CELL_TERMINATION_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE)` at
   HEAD returns `post_boundary_count` **1** — exactly this round's own implementation report,
   `operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-impl-report-20260908-0717.md`
   — with `errors_over_post_boundary` **0**, against `pre_boundary_count` 144 carrying
   `errors_over_pre_boundary` **9**, which stay uncondemned. So the round's own report is inside the
   sweep and passes it, and the 9 historical cells are named by the reader when it is called
   directly (that is the `reader_errors_naming_the_unclosed` 5 of the two reports the finding cited)
   without reddening the tree. A prospective boundary whose post-boundary corpus was empty would
   have been a green sweep over nothing; it is not.
2. **`OP-02`'s moved value is produced by a mechanism, but only one of the two the card shipped.**
   Measured directly on the module's own compiled objects at HEAD: `modification_relation` exists;
   `POST_VERB_NEGATION` matches the prohibition lead `Add no entry to ` (`True`); the citation lead
   ``the floor cited verbatim to `D-42` of `` is decided by `CITED_SPAN_OF` (`True`) and **not** by
   `CITATION_CONNECTIVE` (`False`). At `26a9c53` none of the three objects exists. So
   `citation_required_paths` reaching `[]` is real work and not a reader gone blind — the reading's
   own internal control, `true_positive_defects_reported`, stays at 2 in both trees. That
   `CITATION_CONNECTIVE` is inert is already carried forward as `IV-03` of the closing report, open
   in the graph; it is not `OP-02`'s stated observable and emits nothing here.
3. **`OP-03`'s +4 tests are the four the card added, and the mutation is caught by one of them.**
   `tests_run` 267 → 271 and the rejecting set names
   `test_the_newest_current_remeasure_entry_re_derives_clean` rather than an unrelated failure, with
   `substitutions_applied` still 2, so the anchors the proxy depends on were both found.

### The relocation question, measured

The brief asked, sceptically, whether the payload-headroom repair moved the cost rather than removing
it — whether `references/impl-guide-areas-01-09.md` is on any family's mandatory path. It is not, and
this is derived live rather than asserted, over the four families the fixture actually declares
(`delivery`, `experience`, `memory`, `review`; the four the tool ships, against the "five families"
`CLAUDE.md` and the closing report both say in prose):

```text
$ HEAD
{"areas_file_bytes": 1770, "areas_file_exists": true, "family_live_maxima": {"delivery": 211425, "experience": 140463, "memory": 96104, "review": 174692}, "impl_guide_invocation_bytes": 198354, "impl_guide_invocation_files": ["SKILL.md", "memory-schema.md", "operator-intake-research.md", "review-lifecycle.md", "runtime-execution.md", "severity-mapping.md", "untrusted-content.md", "version-display.md"], "impl_guide_skill_bytes": 47412, "skills_whose_mandatory_path_reaches_it": []}

$ 26a9c53 (pre-round)
{"areas_file_bytes": 0, "areas_file_exists": false, "family_live_maxima": {"delivery": 210943, "experience": 140165, "memory": 95806, "review": 174394}, "impl_guide_invocation_bytes": 198638, "impl_guide_invocation_files": ["SKILL.md", "memory-schema.md", "operator-intake-research.md", "review-lifecycle.md", "runtime-execution.md", "severity-mapping.md", "untrusted-content.md", "version-display.md"], "impl_guide_skill_bytes": 47994, "skills_whose_mandatory_path_reaches_it": []}
```

`skills_whose_mandatory_path_reaches_it` is `[]` across all 26 skills of the four families, and the
new file is not in `impl_guide_invocation_files`. That is not a tautology: `invocation_files` walks
`mandatory_references`, which returns only the **unconditional** set, so a conditionally cited
reference is excluded by the same reader that would have included an unconditional one.

Three honest qualifications, none of them a finding of this source report:

- The relief on the mandatory path is **284 B, not 582 B**. `impl-guide/SKILL.md` fell 47,994 →
  47,412 B (−582), but `impl-guide`'s whole invocation payload fell only 198,638 → 198,354 B,
  because `references/review-lifecycle.md` — on the same mandatory path — grew 40,864 → 41,162 B
  (+298) in the same wave, on `IMPL-1`'s account. Per-file, re-derived by `git cat-file -s` at both
  commits, those two are the only mandatory-path files of `impl-guide` that moved at all.
- The toolkit as a whole **grew**: 582 B left `impl-guide/SKILL.md` and 1,770 B arrived in the new
  reference, a net +1,188 B of tracked bytes for a 284 B reduction in the payload the metric
  measures. That is the trade the move makes, and it is the right one under a byte target that only
  reads the mandatory path — but it is a trade, not a free win.
- The binding skill for the `delivery` family is `start-impl` at 211,425 B, not `impl-guide` at
  198,354 B, so the family maximum did not benefit from this move at all; it rose 210,943 →
  211,425 B over the round.

The headroom figure the round claims as its discharge reproduces from `EFF-01`'s own `Read how`,
re-run here at HEAD: `{'binding_skill': 'impl-guide', 'binding_bytes': 47412, 'target_bytes': 48000,
'headroom_bytes': 588, 'rule_target_from_live_max': 53000, 'rule_target_minus_hard_cap': 3000,
'module_symbols_present': ['derived_target', 'headroom_shortfall', 'measure']}` against a recorded
emission value of `binding_bytes` 47,994 and `headroom_bytes` 6, and `python3
tools/skill_payload_budget.py` exits 0 with `largest: impl-guide (47412 B)` and no `headroom:` line.
That measurement belongs to `EFF-01` of the round-18 outcome review and is recorded here as evidence
for a future run of that ref, not as a row of this one.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|

No finding of this source report is excluded. All three are closed, all three have a `verified` card
in the closing report, none is closed by a `rejected` decision row, and none carries a `landed` row
that would need its `Read how` and `Value at decision` re-read here. The three cards `#IMPL-3`,
`#IMPL-5` and `#IMPL-6` close refs belonging to two other source reports and are listed in
`## Measurable set` as out of this run's single-report scope, which is not an exclusion of a finding
of this report.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and all three of its members classified
`achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case, and
**not** an empty eligible set: three measurements were made on two trees each, and this report is the
record of the readings. `Scope:` is therefore `none` rather than a deferral row.

Nothing here closes, reopens or edits anything. `OP-01`, `OP-02` and `OP-03` were already closed by
the independent verification; this report adds only the reading that their purposes, and not merely
their cards, landed. The three residues the round left — `IV-01`, `IV-02` and `IV-03` of the closing
report — are already open in the graph and stay exactly where the graph has them; none is an unmet
effect of a finding this report measures.

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No rows are emitted because no finding is. A finding with no admissible expected effect is a defect
of the finding, per `references/review-lifecycle.md`; all three rows measured this round were
admissible and all three were re-read against the current tree and against the pre-round tree.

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
`26a9c53bc468bf323c61d9c944058caab411581d..4c5db736776de82de8d0fddbb6c72f8df59c65cc`, using Step 6's
script unmodified. Output verbatim:

```text
0 collisions
corpus: 9 concurrent pairs
shared-file arm: 0 pairs share a declared file
subject arm: 2 commits name two or more cards
```

The corpus is the 9 cross-agent pairs of the round's single wave: agent 1 ran `IMPL-1`, `IMPL-2`,
`IMPL-3` and agent 2 ran `IMPL-4`, `IMPL-5`, `IMPL-6`, so 3 x 3 = 9. The **shared-file arm cannot
fire** over this range at all: the two agents' declared file lists are disjoint
(`impl-guide/SKILL.md`, `references/impl-guide-areas-01-09.md`, `references/review-lifecycle.md`,
`start-impl/SKILL.md` against `tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py`),
so no pair shares a declared file and no commit can produce a hit through it. The **subject arm can**
and did reach two commits — `0c80853` "round 19 wave 1 W: Workstream A — IMPL-1, IMPL-2, IMPL-3" and
`b68f8e6` "round 19 wave 1 W: Workstream B — IMPL-4, IMPL-5, IMPL-6" — but each names only the cards
of one agent's own sequence, which Step 6 correctly does not count as a concurrent pair. Read that
`0 collisions` as one live arm finding nothing plus one arm that could not fire, never as "packing
was checked on both arms and found sound".

The remaining two commits in the range are the integration writer's `f847dbb` and the failure-register
row `4c5db73`; neither names two cards.

## Next step

`none`

## Handoff
- Source: `docs/audits/operator-findings-20260908-0614-round-19-package.md`, `docs/impl-guides/operator-findings-20260908-0614-round-19-package-impl-guide-20260908-0626-verify-report-20260908-0748.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `10f5d15055d38b6fed8f415cd41b06b25943ce13`; the three `Read how` cells of the source report's `## Expected effects`, each extracted programmatically from the report's own bytes and executed verbatim in a detached managed probe worktree at HEAD and again at the pre-round tree `26a9c53bc468bf323c61d9c944058caab411581d`, all six runs exit 0 with empty stderr, values reproduced in full in `## Measurements`; forward discrimination measured by byte equality — `value_now == value_at_emission` `False` and `value_at_26a9c53 == value_at_emission` `True` for all three; the open set from `python3 references/finding_guard.py open --root .` -> `open findings: 114 / 1148`, exit 0, containing none of this report's three refs; `python3 references/finding_guard.py check --root . --base HEAD` -> `ok (1148 findings, 1214 cards, 114 open); 979 artifacts in scope, 979 Git-visible, 0 changed since the base`, exit 0; the prospective-sweep reading (`post_boundary_count` 1, `errors_over_post_boundary` 0, `pre_boundary_count` 144, `errors_over_pre_boundary` 9); the `modification_relation` branch attribution at both trees; the live mandatory-path derivation over `invocation_files()` showing `references/impl-guide-areas-01-09.md` reached by no skill, with per-file `git cat-file -s` deltas at both commits; the Step 6 reading over `26a9c53bc468bf323c61d9c944058caab411581d..4c5db736776de82de8d0fddbb6c72f8df59c65cc`; the recomputed protected-admission chain `tools/launch_preconditions.py` -> `tools/round_evidence.py admitted-state` -> `tools/protected_runtime_record.py --state` -> `--validate` (`valid`), every step exit 0; `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` exit 0 with an empty registry afterwards
- Next: `none`
