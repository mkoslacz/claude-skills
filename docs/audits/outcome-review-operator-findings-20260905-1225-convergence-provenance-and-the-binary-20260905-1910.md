# Outcome Review — operator findings 20260905-1225, convergence, provenance and the binary

## Review moment
- **Date:** 2026-09-05 19:10:00 +0200
- **Branch:** main
- **Commit:** `2f090d77264fd2998c23796b93cae980e84480e0` — ledger: O(4) = ee4ae011… · 180 — four refs left, three entered; the first admitted verification of the cycle
- **Source report:** `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md`
- **Guide:** `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md`, read from the closing report's `## Handoff` `Source:` field. That field lists three paths — one guide, one implementation report (`…-impl-report-20260905-1736.md`) and one earlier verification report (`…-verify-report-20260905-1748.md`) — so exactly one guide is named and no disambiguation was needed. It agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 4 in source — 3 measured, 1 excluded (still open: 1)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent
- **Toolkit version:** 12.0.1
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, primary checkout, read-only`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=max(standard/promoted, strongest closing rung)` — the closing report's own recomputed record reads `verifier_resolved_model=claude-opus-5`, `verifier_resolved_effort=xhigh`, so this run is at the floor and is not downshifted; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=primary checkout, read-only, no mutation, no managed probe`; `expected_base=2f090d77264fd2998c23796b93cae980e84480e0`; `started_head=2f090d77264fd2998c23796b93cae980e84480e0`; `recovered_head=2f090d77264fd2998c23796b93cae980e84480e0`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=2f090d77264fd2998c23796b93cae980e84480e0`; `head_tree=index_tree=4cfa103a082875a26699b7242634e7bfe8557000`; `staged_paths=0`; `tracked_worktree_diff=0`; `untracked_paths=0`; `no_history_run_id=a26643e8627a1a43f`; `no_history_semantic_inputs=the two ordered artifact paths above, the guide read from the closing report's Handoff, the untrusted-content rule of references/untrusted-content.md, and the ban on reading implementation meaning before admission — nothing from the implementing or verifying sessions reached this run's context`; `mechanical_launch_envelope=workflow sub-agent launch recorded at ~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/subagents/workflows/wf_f5c20348-035/agent-a26643e8627a1a43f.jsonl, whose own records carry the accepted model and effort; started head equals expected base, so no fast-forward, reset, checkout or branch operation ran`; `writer_terminal_evidence=two duplicate-free writer rows, both terminal_state=complete and workspace_closeout=clean, whose union reaches the admitted head`; `execution_owner=outcome-review:a26643e8627a1a43f`; `verdict_owner=outcome-review:a26643e8627a1a43f`; `fallback=none`; `escalation=none`. Not `BLOCKED`: every coordinate resolved and the code-owned validator returned `valid`.
- **Routing receipt:** source `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`; closing report `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md`. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 180 / 1014`, exit 0; of this source report's four refs exactly one, `#OP-04`, appears in it, and `#OP-01`, `#OP-02`, `#OP-03` do not. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability `outcome measurement`; rung `claude-opus-5`/`xhigh`. Expected base, started HEAD, recovered HEAD and admitted HEAD are all `2f090d77264fd2998c23796b93cae980e84480e0`; head tree equals index tree at `4cfa103a082875a26699b7242634e7bfe8557000`; staged, tracked-diff and untracked path sets were all empty at admission. Workspace: the primary checkout, read-only — every reading below is a `python3 -c` one-liner, a `git` read, or a parse of a runtime record, and every scratch file this run wrote lives under the session scratchpad outside the checkout. Execution owner and verdict owner are the same fresh protected reviewer, which the direct route permits; neither is a writer. No fallback and no escalation fired.
- **Concurrent-pair collisions:** `0 collisions`
- **Cost vector:** tokens — runtime-reported uncached/cached input and output counts are `unavailable` to this session and are not estimated. Money — `unavailable`, not estimated. Wall clock — admission issued `2026-09-05T16:57:16.507Z`; admission derived and validated `2026-09-05T16:59`–`17:00Z`; last measurement reading `2026-09-05T17:05Z`; report written `2026-09-05T17:10Z`; whole review under 15 minutes, no single reading longer than a few seconds. Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 refusals, 0 aborted actions. Suites/baselines/mutations — **this run started no test suite, no baseline and no mutation, and that is a property of the three measured rows rather than a shortcut**: none of the three `Read how` cells names one, and the closing report's own gate block is deliberately not re-read here because it is conformance evidence by construction. Readers — 3 finding readings in their reader-visible form, 3 raw-byte diagnostic re-runs, 1 CommonMark cell extraction, 1 open-set derivation, 1 admitted-state derivation, 1 record production, 1 record validation, 1 concurrent-pair reading, 2 corroborating source reads. **Prompt/context bytes**, live-derived at this commit from `invocation_bytes()` against the recorded ceilings: `delivery` **194,584 B** (ceiling 255,000 B), `review` **161,265 B** (214,000 B), `experience` **136,339 B** (154,000 B), `memory` **91,980 B** (123,000 B), `design` **51,416 B** (57,000 B). This review touches no mandatory invocation path — it adds one report under `docs/audits/` — so its own delta is **0 B** in every family.

### Recomputed admission record, verbatim tool output

Derived, not copied: `python3 tools/round_evidence.py admitted-state --root . --collected <the wave-5 collection> --runtime claude-code --native <this run's own agent JSONL> --execution-owner outcome-review:a26643e8627a1a43f --verdict-owner outcome-review:a26643e8627a1a43f --output <state.json>` exited 0; that unchanged state was passed to `python3 tools/protected_runtime_record.py --state <state.json> --runtime claude-code --native <same JSONL>`, which exited 0; `python3 tools/protected_runtime_record.py --validate <record.json> --runtime claude-code --native <same JSONL>` printed `valid` and exited 0. No field was hand-typed.

```json
{
  "admission_started_at": "2026-09-05T16:57:16.507Z",
  "admitted_writer_rows": [
    {
      "final_head": "ec96d179f42878901701b674a90fa366c3308e4b",
      "joined_at": "2026-09-05T14:40:49.262627+00:00",
      "owner": "01a071e0-988a-75a2-b978-cfe8f68dfc30",
      "terminal_receipt": {
        "actual_changed_paths": [
          "guide-me/SKILL.md",
          "impl-guide/SKILL.md",
          "references/continuous-mode.md",
          "references/goal-loop.md",
          "review-cycle/SKILL.md",
          "tests/test_continuous_mode_contract.py",
          "tests/test_goal_loop_contract.py",
          "tests/test_report_content_contract.py"
        ],
        "cards": ["IMPL-7", "IMPL-8"],
        "collector_status": "normal",
        "expected_base": "6ff5626000241e16760b433f3d7c848bd5093cf0",
        "final_head": "ec96d179f42878901701b674a90fa366c3308e4b",
        "owner": "01a071e0-988a-75a2-b978-cfe8f68dfc30",
        "schema": "worker-terminal-receipt-v1",
        "terminal_state": "complete",
        "workspace_closeout": "clean"
      },
      "terminal_state": "complete",
      "workspace_closeout": "clean"
    },
    {
      "final_head": "2f090d77264fd2998c23796b93cae980e84480e0",
      "joined_at": "2026-09-05T16:56:07.624949+00:00",
      "owner": "orchestrator:integration",
      "terminal_receipt": {
        "actual_changed_paths": [
          "CLAUDE.md",
          "docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md",
          "docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md",
          "docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md",
          "docs/cycle-state/worker-reports/round4-wave5-workstream-E.md",
          "docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-impl-report-20260905-1736.md",
          "docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1748.md",
          "docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md",
          "impl-guide/SKILL.md",
          "start-impl/SKILL.md",
          "tests/fixtures/skill-behaviour/context-budget.json",
          "tests/test_runtime_execution_contract.py",
          "tests/test_scratch_workspace_contract.py",
          "tests/test_skill_behaviour.py"
        ],
        "cards": [],
        "collector_status": "normal",
        "expected_base": "ec96d179f42878901701b674a90fa366c3308e4b",
        "final_head": "2f090d77264fd2998c23796b93cae980e84480e0",
        "owner": "orchestrator:integration",
        "schema": "worker-terminal-receipt-v1",
        "terminal_state": "complete",
        "workspace_closeout": "clean"
      },
      "terminal_state": "complete",
      "workspace_closeout": "clean"
    }
  ],
  "direct_launch_receipt": {
    "accepted_effort": "xhigh",
    "accepted_model": "claude-opus-5",
    "admitted_writer_owners": [
      "01a071e0-988a-75a2-b978-cfe8f68dfc30",
      "orchestrator:integration"
    ],
    "execution_owner": "outcome-review:a26643e8627a1a43f",
    "expected_base": "2f090d77264fd2998c23796b93cae980e84480e0",
    "issued_at": "2026-09-05T16:57:16.507Z",
    "no_history_run_id": "a26643e8627a1a43f",
    "verdict_owner": "outcome-review:a26643e8627a1a43f"
  },
  "schema": "direct-protected-admission-v1",
  "verifier_resolved_effort": "xhigh",
  "verifier_resolved_model": "claude-opus-5"
}
```

The writer union is what makes this round admissible at all: two writers, two commits, one admitted
head. `6ff5626 → ec96d17` is the wave-5 writer's own bytes; `ec96d17 → 2f090d7` is the integration
writer's. That shape is the subject of `OP-03` and is re-measured below on its own terms.

## Measurable set

The guide binds cards to source findings on each card's own `**Source:**` line
(`docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md`,
lines 98, 231, 314, 412, 589–591, 772):

| Finding | Cards claiming it | Outcome in **this** closing report | In the open set now? | Disposition here |
|---|---|---|---|---|
| `OP-01` | `IMPL-8` | `verified` | no | **measured** |
| `OP-02` | `IMPL-2`, `IMPL-6` | `verified`, `verified` | no | **measured** |
| `OP-03` | `IMPL-1`, `IMPL-6` | `verified`, `verified` | no | **measured** |
| `OP-04` | `IMPL-3`, `IMPL-4`, `IMPL-6` | `verified`, **`partial`**, `verified` | yes | excluded — still open |

`IMPL-5` and `IMPL-7` carry `**Source:**` refs into other reports
(`…-20260904-0559-guards-that-look-alive.md#OP-03` and
`…-merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01`) and are not this
source report's business; one source report per run.

The source report carries no `## Finding decisions` section, so nothing is excluded on a `rejected`
or `landed` ground, and no `landed` row's `Read how` / `Value at decision` cells fall due here.

Three measured, one excluded — the two counts reconcile against the source report's own four-row
`## Findings` table (`OP-01` … `OP-04`).

## How the `Read how` cells were resolved

All four cells write their regex alternations as `\|`. That matters, because taken as raw file bytes
into a Python raw string `\|` is an **escaped bar** that matches a literal `|` and can never match an
alternation — the exact failure `OP-02`'s own cell records having hit and corrected once already. So
the form was not assumed; it was measured, two ways, and both readings are recorded here.

**1. The toolkit's own CommonMark reader resolves the cell to a plain bar.** The cells were extracted
with `markdown-it-py` — the same implementation `references/finding_guard.py` derives its graph
with — in `commonmark` mode with tables enabled, and the `code_inline` content of each `Read how`
cell comes back carrying `|`, not `\|`. In a GFM table cell `\|` *is* the escape for a bar, so the
reader-visible command is the alternation form.

**2. The row's own recorded emission value proves which form the author executed.** `OP-02`'s cell
records `files_saying_stage_by_exact_path: 2` as its negative control, "executed at emission, and it
returns 2". Run now as raw bytes that same sub-reading returns **0**; run in its reader-visible form
it returns **2**. Only one of the two forms can have produced the recorded control value, and it is
the reader-visible one. The same conclusion was reached independently by
`docs/audits/outcome-review-code-review-report-v15-20260827-0755.md`, which noted of a different cell
that "the cell writes the pipe as the Markdown escape `\|`; the executed text is a plain pipe".

The reader-visible form is therefore the reading of record for all three measured findings. Every
raw-byte re-run is recorded beside it as a diagnostic, never as the value.

| Finding | Reader-visible form (reading of record) | Raw-byte form (diagnostic only) |
|---|---|---|
| `OP-01` | `{'counts_a_round_that_declined_to_card': False, 'mentions_a_window_or_reset': True, 'mentions_convergence_clearing_it': True, 'control_the_section_was_found': True}` | `{'counts_a_round_that_declined_to_card': False, 'mentions_a_window_or_reset': False, 'mentions_convergence_clearing_it': False, 'control_the_section_was_found': True}` |
| `OP-02` | `{'files_saying_stage_by_exact_path': 2, 'files_forbidding_a_commit_while_foreign_work_is_staged': 3, 'control_all_three_files_were_read': True}` | `{'files_saying_stage_by_exact_path': 0, 'files_forbidding_a_commit_while_foreign_work_is_staged': 0, 'control_all_three_files_were_read': True}` |
| `OP-03` | `{'resolve_requires_exact_equality': True, 'mentions_an_integrator_or_repair_writer': True, 'control_the_resolver_exists': True}` | `{'resolve_requires_exact_equality': True, 'mentions_an_integrator_or_repair_writer': False, 'control_the_resolver_exists': True}` |

All six invocations exited 0; none raised. Each row's own declared control held in both forms
(`control_the_section_was_found` `True`, `control_all_three_files_were_read` `True`,
`control_the_resolver_exists` `True`), so no reading was taken over a subject the slice or the split
had failed to find.

The rows are admissible under the rubric in `references/review-lifecycle.md`: each names an
observable, each was executed here without raising, each returned a value comparable to its
`Value at emission`, and each **discriminated** — every one of them moved off its emission value in
at least one cell. None carries an absolute line range, a whole-graph count, or a literal bar that
splits its row, and the repository's own reader for the remaining rubric clause,
`proxy_reading_defects` in `tests/test_falsifiable_card_contract.py`, returns `0` defects over this
source report.

**One limitation, stated rather than smoothed.** `OP-01`'s and `OP-03`'s recorded emission values are
consistent with *both* forms, and their declared controls return `True` in both, so neither row can
tell a future reader which form produced its emission number. Only `OP-02`'s control discriminates
between the two. That is a weakness of the two rows' controls, not of the readings taken here — both
readings ran, both discriminated, and both were corroborated against the artifact itself below. It is
recorded because it is the kind of thing a later reader of this round would otherwise have to
rediscover.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-01` | `achieved` | whether the recurrence count admits non-attempts and whether anything clears it | `{True, False, False, True}` | `{False, True, True, True}` | the source report's `#OP-01` `Read how` cell, run verbatim in its reader-visible form — full text in `### OP-01` below |
| `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-02` | `achieved` | whether any delivery contract forbids a commit while foreign work is staged | `{2, 0, True}` | `{2, 3, True}` | the source report's `#OP-02` `Read how` cell, run verbatim in its reader-visible form — full text in `### OP-02` below |
| `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-03` | `achieved` | whether the provenance resolver admits a delivery whose bytes reach the head through more than one commit | `{True, False, True}` | `{True, True, True}` | the source report's `#OP-03` `Read how` cell, run verbatim in its reader-visible form — full text in `### OP-03` below |

This table is **not** parsed by the lossless checker and mints no identity. All three rows are
`achieved`, so all three carry nothing forward and none emits an `EFF-nn`.

### `OP-01` — achieved

Command run now, verbatim from the source report's `Read how` cell in its reader-visible form:

```text
$ python3 -c "import pathlib,re;t=pathlib.Path('impl-guide/SKILL.md').read_text();sec=t[t.index('7. **Count the cycles'):t.index('### Step 2')];print({'counts_a_round_that_declined_to_card':'declined to card it consumed' in sec,'mentions_a_window_or_reset':bool(re.search(r'since the last|reset|window',sec,re.I)),'mentions_convergence_clearing_it':bool(re.search(r'converg\w+[^.]{0,80}(clear|reset|retire)',sec,re.I)),'control_the_section_was_found':len(sec)>800})"
{'counts_a_round_that_declined_to_card': False, 'mentions_a_window_or_reset': True, 'mentions_convergence_clearing_it': True, 'control_the_section_was_found': True}
```

Emission `{True, False, False, True}`, now `{False, True, True, True}`. Every one of the three
non-control cells moved, and each moved in the direction the finding's Outcome named.

The number was not trusted on its own. The 4,714-byte slice the reading takes was printed in full and
read: the section now defines an attempted cycle as one "in which a card for this subject was written
into a guide, executed, and had an outcome recorded, and the subject still did not close", says in
its own words that a round which "recorded the subject as prose, declined to card it, planned a card
nobody executed, or only decided about it in a decision report is *not attempted*: it gets its line
and counts zero", states "Convergence clears the count", makes the operator's answer "a ratification
… until the attempted count grows", and gives paperwork spinning its own numbered gate with its own
verdict and its own self-clearing rule. That is the operator's own distinction — work attempted and
not landing versus work never attempted — carried in the text, not only in the boolean. The `True`
values are therefore the rules the finding asked for and not an incidental word match.

### `OP-02` — achieved

Command run now, verbatim from the source report's `Read how` cell in its reader-visible form:

```text
$ python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();v=pathlib.Path('impl-verify/SKILL.md').read_text();l=pathlib.Path('references/review-lifecycle.md').read_text();print({'files_saying_stage_by_exact_path':sum(1 for t in (s,v,l) if re.search(r'[Ss]tage (this|the) report by exact path',t)),'files_forbidding_a_commit_while_foreign_work_is_staged':sum(1 for t in (s,v,l) if re.search(r'commit[^.]{0,90}(foreign|another artifact|unrelated)[^.]{0,40}stag',t,re.I)),'control_all_three_files_were_read':min(len(s),len(v),len(l))>1000})"
{'files_saying_stage_by_exact_path': 2, 'files_forbidding_a_commit_while_foreign_work_is_staged': 3, 'control_all_three_files_were_read': True}
```

Emission `{2, 0, True}`, now `{2, 3, True}`. The count that was `0` — the number of delivery
contracts forbidding a commit while foreign work is staged — is now `3` of `3`, and the declared
control is unchanged at `2`, so the move is a change in the subject and not in the reader.

Corroborated by reading the matched text rather than the count: all three of `start-impl/SKILL.md`,
`impl-verify/SKILL.md` and `references/review-lifecycle.md` now carry the sentence "Commit exactly
what this gate passed and nothing else: never commit while foreign or unrelated work is staged, and
re-derive the plan immediately before committing, because a path added, removed or re-staged since
the gate — an integrator repair to a writer's file included — is its own staged gate". That is the
rule the finding said did not exist, stated where an integrator reads it.

### `OP-03` — achieved

Command run now, verbatim from the source report's `Read how` cell in its reader-visible form:

```text
$ python3 -c "import pathlib,re;t=pathlib.Path('tools/round_evidence.py').read_text();print({'resolve_requires_exact_equality':'if changed == entries:' in t,'mentions_an_integrator_or_repair_writer':bool(re.search(r'integrator|repair',t,re.I)),'control_the_resolver_exists':'def resolve_produced_commit' in t})"
{'resolve_requires_exact_equality': True, 'mentions_an_integrator_or_repair_writer': True, 'control_the_resolver_exists': True}
```

Emission `{True, False, True}`, now `{True, True, True}`. `resolve_requires_exact_equality` staying
`True` is the finding's own instruction honoured, not a miss: its Handoff says widening the resolver
to accept any commit "would destroy exactly what round 2 delivered", so the byte-exact equality had to
survive while the *model around it* learned the two-commit shape.

This is the one row whose subject can be read behaviourally rather than lexically, and it was: **this
report's own admission is the demonstration.** The round that produced the tree under measurement
lands through two commits by two named producers — `6ff5626 → ec96d17` owned by the wave-5 writer
`01a071e0-…`, then `ec96d17 → 2f090d7` owned by `orchestrator:integration` — and the admission this
review derived from that collection exited 0 at every stage, with `validate_writer_provenance`
accepting the union and `protected_runtime_record.py --validate` printing `valid`. Under the model
`OP-03` describes, `collect` exited 1 with "has no commit matching its captured output" and no round
with an integrator repair could be admitted at all. The word match is therefore not a proxy standing
in for the capability; the capability itself was exercised end to end by this run, from outside the
delivering lineage, and it held.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04` | still open | `python3 references/finding_guard.py open --root .` lists it as `verification open`, severity `high`, with card evidence naming `…-verify-report-20260905-1840.md:partial` beside two `verified` rows. The `partial` is `IMPL-4`, whose fourth DoD bullet the closing report records as not holding — the live daemon call it requires was recorded with a different filter and no `status` values. Under the skill's Step 1.4 a `partial` card is not a closure, and the ref travels forward at the lifecycle level where the closing report's own `Next` already sends it: `/start-impl … IMPL-4,IMPL-7 …` |

Nothing measurable was skipped: 3 measured + 1 excluded = the source report's 4 findings.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and all three of its members classified
`achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case, and
**not** an empty eligible set: three measurements were made and this report is the record of the
readings. `Scope:` is therefore `none` rather than a deferral row.

Nothing here closes, reopens or edits anything. `OP-01`, `OP-02` and `OP-03` were already closed by
the independent verification; this report adds only the reading that their purposes, and not merely
their cards, landed. `OP-04` stays exactly where the graph has it.

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No rows are emitted because no finding is. A finding with no admissible expected effect is a defect
of the finding, per `references/review-lifecycle.md`; all three rows measured this round were
admissible and all three were re-read against the current tree.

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

Step 6 was run from the repository root against the guide and the round's range `896e199..2e0a7aa`,
and its output is recorded verbatim:

```text
0 collisions
```

That is a measurement and not an abstention: the guide's `## Execution plan` carries both tags the
reading needs — `### Guide execution wave N` headings and `- **Agent n - …** - IMPL-x, IMPL-y` card
lists — so the reading resolved concurrent pairs and found no repair commit in the range touching
two cards that ran in different agents of the same wave.

## Next step

`none`

## Handoff
- Source: `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md`
- Scope: `none`
- State: `reviewed`
- Evidence: measured at `2f090d77264fd2998c23796b93cae980e84480e0`, which equals the expected base, the integration writer's `final_head` and the started HEAD; tree clean at admission, `head_tree == index_tree == 4cfa103a082875a26699b7242634e7bfe8557000`. Admission recomputed end to end — `round_evidence.py admitted-state` exit 0 over the wave-5 collection whose writer union is `01a071e0-…` (`ec96d17`) plus `orchestrator:integration` (`2f090d7`), `protected_runtime_record.py --state` exit 0, `--validate` `valid`. `OP-01`: the source cell's reader-visible reading over `impl-guide/SKILL.md` Step 1.7 returns `{'counts_a_round_that_declined_to_card': False, 'mentions_a_window_or_reset': True, 'mentions_convergence_clearing_it': True, 'control_the_section_was_found': True}` against `{True, False, False, True}` at emission, corroborated by reading the 4,714-byte section in full. `OP-02`: the source cell returns `{'files_saying_stage_by_exact_path': 2, 'files_forbidding_a_commit_while_foreign_work_is_staged': 3, 'control_all_three_files_were_read': True}` against `{2, 0, True}` at emission, corroborated by reading the matched sentence in all three files. `OP-03`: the source cell returns `{'resolve_requires_exact_equality': True, 'mentions_an_integrator_or_repair_writer': True, 'control_the_resolver_exists': True}` against `{True, False, True}` at emission, corroborated behaviourally by this run's own two-commit admission. Raw-byte re-runs of all three cells are recorded as diagnostics and are not the values. Open set from `python3 references/finding_guard.py open --root .` = `open findings: 180 / 1014`, exit 0. Step 6 concurrent-pair reading over `896e199..2e0a7aa` = `0 collisions`. No test suite, baseline or mutation was required by any `Read how` and none was run
- Next: `none`
