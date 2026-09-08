*plumbrule v14.0.0*

# Outcome Review — operator findings 20260908-0419, the round-18 package

## Review moment
- **Date:** 2026-09-08 06:08:25 +0200
- **Branch:** main
- **Commit:** `e766534d71ce0d7db63cb278b354197b4e1f826b` — fix: the round-18 provenance states the arithmetic the diff shows
- **Source report:** `docs/audits/operator-findings-20260908-0419-round-18-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md`
- **Guide:** `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md` — read from the closing report's `## Handoff` `Source:` field and from nowhere else. That field names three values; exactly one is a guide, the second is the round's implementation report, the third is the literal `none`, so no disambiguation was needed and no discovery was performed.
- **Findings:** 4 in source — 4 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill), a freshly launched no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 14.0.0
- **Protected admission:** `direct-protected-admission-v1` — **admitted**, recomputed here in full by the code-owned tools and never copied from a report (`### Recomputed admission, verbatim tool output`). Complete recomputed envelope: `task_class=outcome measurement`; `route=freshly launched no-history sub-agent on the Claude harness, workflow wf_130fa704-175, primary checkout for reading plus one managed detached probe worktree for the pre-round tree`; `authority=final verdict owner`; `capability=accepted_model claude-opus-5 / accepted_effort xhigh, proven by this run's own native record and not by prose`; `reasoning_tier=final`; `required_reasoning_tier=final` (floor `standard/promoted` raised by the closing-rung rule); `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=read-only on the primary checkout, one lazily created detached managed worktree pinned to the full pre-round SHA for the forward half`; `expected_base=e766534d71ce0d7db63cb278b354197b4e1f826b`; `started_head=e766534d71ce0d7db63cb278b354197b4e1f826b`; `recovered_head=e766534d71ce0d7db63cb278b354197b4e1f826b`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=e766534d71ce0d7db63cb278b354197b4e1f826b`; `head_tree=6a91cf43b476ae0019bc29b25c3f8def76bd2368`; `index_tree=6a91cf43b476ae0019bc29b25c3f8def76bd2368` (equal); `staged_paths=[]`, `tracked_worktree_diff=[]`, `untracked_paths=[]` — all three dirty sets empty at admission; `no_history_run_id=ad38fddab1f372b3e`; `no_history_semantic_inputs=` the launch brief's ordered invocation, the two exact report paths, the untrusted-content rule and the ban on reading implementation reasoning, carried in one 7,109 B record; `mechanical_launch_envelope=` the `direct_launch_receipt` below; `writer_terminal_evidence=` four duplicate-free `worker-terminal-receipt-v1` receipts, every one `terminal_state: complete` with `workspace_closeout: clean`; `execution_owner=outcome-reviewer:ad38fddab1f372b3e`; `verdict_owner=outcome-reviewer:ad38fddab1f372b3e`; `fallback=none taken`; `escalation=none`. `tools/protected_runtime_record.py --validate` prints `valid` and exits 0.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, never discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 113 / 1141`, exit 0; that listing carries none of `OP-01`..`OP-04` of this source report, so the closed set is exactly four. `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1141 findings, 1208 cards, 113 open); 974 artifacts in scope, 974 Git-visible, 0 changed since the base`, exit 0. Route `claude-code` no-history sub-agent; authority final verdict owner; capability `accepted_model=claude-opus-5` / `accepted_effort=xhigh` proven by this run's own native record; rung `final`. Expected base `e766534d71ce0d7db63cb278b354197b4e1f826b`; started HEAD identical; workspace: the primary checkout read-only, plus one managed detached probe worktree at `27d449607cfd8d476a31c88c10edfa41792df442`, closed and audited clean. Execution owner and verdict owner are both `outcome-reviewer:ad38fddab1f372b3e`, and neither is any admitted writer. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `0 collisions`, `corpus: 11 concurrent pairs`, `shared-file arm: 0 pairs share a declared file`, `subject arm: 2 commits name two or more cards` — Step 6's recipe extracted from `outcome-review/SKILL.md` unmodified (2,633 B) and run from the repository root against the guide named above and the round's range `27d449607cfd8d476a31c88c10edfa41792df442..523a96f1226331ee48f95ca1446b0c0d5401f6cb`, exit 0. The shared-file arm could not fire over this range: the three agents' declared file lists are pairwise disjoint, so no concurrent pair shares a declared file. The subject arm had two candidate commits and neither could fire either — `0372493` names `IMPL-1`, `IMPL-2`, `IMPL-3` and `b2fde3b` names `IMPL-4`, `IMPL-5`, and in both cases every card named ran in **one** agent, which is not a concurrent pair. `0 collisions` here therefore records that nothing collided over a corpus neither arm could reach, and is not evidence that packing was checked and found sound. Full output in `## Round-completion reading`.
- **Cost vector:** tokens — read from this run's own native record and not estimated, summed over the 102 assistant records carrying a `usage` object at the time this line was written: 204 uncached input, 353,079 cache-creation input, 14,311,098 cache-read input, 19,228 output, 14,683,609 total. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — 2026-09-08T04:00:20.287Z to 04:07:50.052Z, 7.5 min at the moment this line was frozen, over 226 records and 62 tool uses. Coordination — 0 relaunches, 0 retries, 0 handoffs; one managed probe owner with four read-only children. Prompt/context bytes — the launch brief is one 7,109 B record.

### Recomputed admission, verbatim tool output

Derived here from the retained collection the brief named, using this run's own native record. No
coordinate was hand-typed and no value was copied from the round's implementation report or its
verification. The brief's claim that `launch_preconditions.py --admission-collection` had returned
exit 0 before this launch was re-measured rather than trusted, and it reproduces.

```text
$ python3 tools/launch_preconditions.py --root . \
    --expected-base e766534d71ce0d7db63cb278b354197b4e1f826b \
    --admission-collection <scratchpad>/round18/wave1c/collected3.json
exit=0

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round18/wave1c/collected3.json \
    --runtime claude --native <this run's own native record> \
    --execution-owner outcome-reviewer:ad38fddab1f372b3e \
    --verdict-owner outcome-reviewer:ad38fddab1f372b3e --output <state>
{"admission_started_at":"2026-09-08T04:00:22.683Z","canonical_cwd":"/Users/botmateusz/workspaces/claude/claude-skills","execution_owner":"outcome-reviewer:ad38fddab1f372b3e","expected_base":"e766534d71ce0d7db63cb278b354197b4e1f826b","no_history_run_id":"ad38fddab1f372b3e","verdict_owner":"outcome-reviewer:ad38fddab1f372b3e","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5","writers":[ ... four rows ... ]}
exit=0

$ python3 tools/protected_runtime_record.py --runtime claude \
    --native <this run's own native record> --state <state>
schema: direct-protected-admission-v1
sorted top-level keys: ['admission_started_at', 'admitted_writer_rows', 'direct_launch_receipt', 'schema', 'verifier_resolved_effort', 'verifier_resolved_model']
direct_launch_receipt: {"accepted_effort": "xhigh", "accepted_model": "claude-opus-5", "admitted_writer_owners": ["aa4c6ba16be8919d6", "ab0bd361898baebd9", "ab61203891c0a6141", "orchestrator:integration"], "execution_owner": "outcome-reviewer:ad38fddab1f372b3e", "expected_base": "e766534d71ce0d7db63cb278b354197b4e1f826b", "issued_at": "2026-09-08T04:00:22.683Z", "no_history_run_id": "ad38fddab1f372b3e", "verdict_owner": "outcome-reviewer:ad38fddab1f372b3e"}
admitted_writer_rows: 4
exit=0

$ python3 tools/protected_runtime_record.py --validate <record> \
    --runtime claude --native <this run's own native record> --state <state>
valid
exit=0
```

The four admitted writers, each with its own code-owned `worker-terminal-receipt-v1`, all
`terminal_state: complete` and `workspace_closeout: clean`:

| Owner | Cards | Writer base | Writer final head | Changed paths |
|---|---|---|---|---|
| `ab61203891c0a6141` | `IMPL-1`, `IMPL-2`, `IMPL-3` | `27d4496` | `8ca929deec5e14cd4c12c2eb7668210e6a1cd3af` | `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_payload_budget.py`, `tools/skill_payload_budget.py` |
| `ab0bd361898baebd9` | `IMPL-4`, `IMPL-5` | `27d4496` | `dd6898193f3712ce6a8c2e8d02b7f4e6d389e79d` | `references/review-lifecycle.md`, `start-impl/SKILL.md`, `tests/test_round_close.py` |
| `aa4c6ba16be8919d6` | `IMPL-6` | `27d4496` | `2e76cc05ab20ac32517d3bda85912b3f7cd31fe9` | `tests/test_context_budget_rerecord.py`, `tests/test_lightweight_contract.py` |
| `orchestrator:integration` | — | `eb3053b` | `e766534d71ce0d7db63cb278b354197b4e1f826b` | `CLAUDE.md`, the cycle-state failure register, the round's implementation and verification reports, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` |

## Measurable set

`python3 references/finding_guard.py open --root .` returns `open findings: 113 / 1141`. None of the
four `OP-nn` refs of this source report appears in that listing, so all four are closed and all four
are measurable. The closing report marks every one of the guide's six cards `verified` — no card is
`partial`, `failed`, `blocked` or `not checked` — so no finding is excluded on a card outcome.

Card-to-finding mapping, read from each card's own `**Source:**` line in the guide and never
inferred from card titles:

| Card | Source finding | Closing-report outcome | In scope here |
|---|---|---|---|
| `#IMPL-1` | `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-01` | verified | yes |
| `#IMPL-2` | `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02` | verified | yes |
| `#IMPL-3` | `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-04` | verified | yes |
| `#IMPL-6` | `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-03` | verified | yes |
| `#IMPL-4` | `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06` | verified | no — a different source report, out of this run's single-report scope |
| `#IMPL-5` | `…-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01` | verified | no — same reason |

Reconciliation: **4 findings in the source report; 4 measured; 0 excluded.** The count reconciles
against exactly one report's finding list, as the one-source-report-per-run rule requires. The two
cards closing round-17 refs are not excluded findings of *this* source report — they belong to two
other source reports and would be measured by their own runs.

Every `## Expected effects` row of the source report was checked against the admissibility rubric in
`references/review-lifecycle.md` before any reading was run. All four are admissible: each names a
concrete observable, an executable `Read how` with its arguments, and a `Value at emission`; each
declares itself exact or declares its proxy with an executed negative control. No finding is class C.

## Measurements

Every `Read how` below was extracted **programmatically** from the source report's `## Expected
effects` table rather than retyped, and executed verbatim from the repository root at
`e766534d71ce0d7db63cb278b354197b4e1f826b`. No value in this section comes from the implementation
report, the guide, or the verification report; every one is the stdout of a command run in this
session. All four exited 0 with empty stderr.

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-01` | achieved | the card template's last Definition-of-Done bullet, and whether any reader in `tests/test_falsifiable_card_contract.py` responds to that bullet being appended to a card DoD | `template_last_dod_bullet` `- [ ] Linting / CI passes`, `readers_exercised` 8, `readers_responding_to_the_bullet` `[]` | `template_last_dod_bullet` `- [ ] Local gate block passes`, `readers_exercised` 9, `readers_responding_to_the_bullet` `['unsatisfiable_gate_dod_defects']` | the source report's own `OP-01` cell, run verbatim from the repository root |
| `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02` | achieved | the tracked paths a guide card's source finding names that its `#### Scope` omits, how many of those a live guide reader names, and whether each `*_BOUNDARY_COMMIT` sits on a commit adding a guide its own sweep skips | `omitted_paths_a_live_reader_names` 1, `readers_naming_one` 1, `live_guide_readers` 5, `boundaries` 3, `module_functions_reading_a_boundary_constant` `[]` | `omitted_paths_a_live_reader_names` 3 (all three), `readers_naming_one` 2, `live_guide_readers` 6, `boundaries` 4, `module_functions_reading_a_boundary_constant` `['boundary_skipped_guide_defects']` | the source report's own `OP-02` cell, run verbatim with its two positional arguments |
| `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-03` | achieved | the live-tree-tuned byte literals `tests/test_context_budget_rerecord.py` hands `self.grow` against a named skill file, and the margin before that literal breaches the family ceiling | `literal_bytes` 29,891, `live_max` 173,993, `margin_before_the_literal_breaches_the_ceiling` 10,116 | `literal_bytes` 1, `live_max` 174,394, `margin_before_the_literal_breaches_the_ceiling` 39,605 | the source report's own `OP-03` cell, run verbatim from the repository root |
| `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-04` | B | the live headroom under the `SKILL.md` payload target, the target the module's own recorded rule asks for when re-applied to that live maximum, and whether the module performs that derivation in code at all | `headroom_bytes` 19, `rule_target_from_live_max` 53,000, `rule_target_minus_hard_cap` 3,000, `module_symbols_present` `['measure']` | `headroom_bytes` **6**, `rule_target_from_live_max` 53,000, `rule_target_minus_hard_cap` 3,000, `module_symbols_present` `['derived_target', 'headroom_shortfall', 'measure']` | the source report's own `OP-04` cell, run verbatim from the repository root |

This table is not parsed by the lossless checker and mints no identity. Three rows are `achieved` and
carry nothing forward; the fourth is class B and has its matching `EFF-01` row below.

### The four values now, verbatim

```text
$ OP-01
{'template_last_dod_bullet': '- [ ] Local gate block passes', 'template_dod_bullet_count': 4, 'appended_bullet': '- [ ] Linting / CI passes', 'readers_exercised': 9, 'readers_responding_to_the_bullet': ['unsatisfiable_gate_dod_defects']}

$ OP-02
{'card': 'IMPL-8', 'source': 'operator-findings-20260908-0227-round-17-package.md#OP-06', 'area_paths': ['references/review-lifecycle.md', 'start-impl/SKILL.md', 'tests/test_report_content_contract.py', 'tests/test_round_close.py', 'tools/round_close.py'], 'scope_paths': ['tests/test_report_content_contract.py', 'tools/round_close.py'], 'area_paths_the_scope_omits': ['references/review-lifecycle.md', 'start-impl/SKILL.md', 'tests/test_round_close.py'], 'omitted_paths_a_live_reader_names': ['references/review-lifecycle.md', 'start-impl/SKILL.md', 'tests/test_round_close.py'], 'readers_naming_one': ['card_required_modification_path_defects', 'card_source_finding_path_defects'], 'live_guide_readers': 6, 'boundaries': ['GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT', 'GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT', 'GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT', 'GUIDE_START_PROFILE_BOUNDARY_COMMIT'], 'boundaries_set_on_a_guide_adding_commit': {'GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT': ['20260907-1549.md'], 'GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT': ['20260908-0241.md'], 'GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT': ['20260908-0438.md']}, 'defects_live_readers_report_on_those_guides': {'20260907-1549.md': 0, '20260908-0241.md': 10, '20260908-0438.md': 5}, 'those_guides_inside_their_own_sweep': [], 'module_functions_reading_a_boundary_constant': ['boundary_skipped_guide_defects']}

$ OP-03
{'module': 'tests/test_context_budget_rerecord.py', 'test_functions': 20, 'literal_growth_against_a_skill_file': {'test_existing_acknowledgement_is_not_silently_rewritten': {'family': 'review', 'literal_bytes': 1, 'live_max': 174394, 'ceiling': 214000, 'margin_before_the_literal_breaches_the_ceiling': 39605}}}

$ OP-04
{'binding_skill': 'impl-guide', 'binding_bytes': 47994, 'target_bytes': 48000, 'headroom_bytes': 6, 'rule_target_from_live_max': 53000, 'rule_target_minus_hard_cap': 3000, 'module_symbols_present': ['derived_target', 'headroom_shortfall', 'measure']}
```

### The forward half — can each reading still fail now that its card is done

Round 17's outcome review put every one of its cells to both halves on two trees, and this round's
`A-02` says out loud that the same two-tree measurement is owed here. It was performed, by
measurement rather than by argument.

The backward half is the difference between `Value at emission` and `Value now` above. The forward
half is the same command executed against the tree the repair is absent from: `27d4496`, the round's
own base, which is also the `expected_base` of all three card writers. It was run in one lazily
created detached **managed probe worktree** pinned to that full SHA
(`references/scratch_workspace.py`, owner `verifier:ad38fddab1f372b3e`, limits
`max_live_owners=1`, `max_managed_bytes=1073741824`, `min_free_bytes=2147483648`), one owner, four
read-only children, every child exit 0 with empty stderr. The primary checkout was never mutated:
HEAD and `git status --porcelain` are identical before and after, and
`python3 references/scratch_workspace.py audit --repo . --assert-clean --json` afterwards reports
`"rows": []`, `"violations": []`, `"managed_path_count": 0`, `"logical_bytes": 0`, exit 0.

The commands executed in the probe are the same commands, converted from their shell form to argv by
`shlex.split` and proven equivalent first: for all four, running the argv form at HEAD produces
stdout **byte-identical** to running the shell form at HEAD. So the probe measured the recorded
recipe, not a paraphrase of it.

| Finding | Moves at this commit | Returns to the emission value when the repair is absent | Verdict on the row itself |
|---|---|---|---|
| `…-round-18-package.md#OP-01` | yes — the value now differs from the recorded emission value | yes — the same command on the pre-round tree `27d4496` returns a string byte-identical to `Value at emission` | admissible; the reading can still fail once the card is done |
| `…-round-18-package.md#OP-02` | yes — the value now differs from the recorded emission value | yes — byte-identical to `Value at emission` on `27d4496` | admissible; the reading can still fail once the card is done |
| `…-round-18-package.md#OP-03` | yes — the value now differs from the recorded emission value | yes — byte-identical to `Value at emission` on `27d4496` | admissible; the reading can still fail once the card is done |
| `…-round-18-package.md#OP-04` | yes — the value now differs from the recorded emission value, on both the `module_symbols_present` half and the `headroom_bytes` half | yes — byte-identical to `Value at emission` on `27d4496` | admissible; the reading can still fail once the card is done |

The comparison is byte equality on the whole stdout string, not an eyeballed resemblance: for all
four, `value_now == value_at_emission` is `False` and `value_at_27d4496 == value_at_emission` is
`True`. That is a measurement about this round's `## Expected effects` cells and nothing more — it
says the cells discriminate, not that every repair is complete.

### Supporting readings, which are not any finding's value

These were run to test the classification above, not to supply any row's `Value now`. They are
recorded because a class-B row is only worth writing if the cost it names is real.

1. **The payload gate still exits 0, and `TARGET_BYTES` never moved.** `python3
   tools/skill_payload_budget.py` → **exit 0**, stderr **0 bytes**, and one new stdout line:
   `headroom: impl-guide leaves 6 B under the 48000 B target, under the 500 B floor; the recorded
   rule re-derives 53000 B, over the 50000 B hard cap, which has no waivers — re-deriving the target
   is unavailable`. `python3 tools/skill_payload_budget.py --json` → exit 0, a 30-element JSON list
   that parses, and **zero** occurrences of the headroom line, so the machine-readable path is
   unpolluted. `grep -n '^TARGET_BYTES\|^HARD_CAP_BYTES'` reads `TARGET_BYTES = 48_000` and
   `HARD_CAP_BYTES = 50_000`; `git diff 27d4496..e766534 -- tools/skill_payload_budget.py` contains
   no `+`/`-` line touching either constant. The finding was that the bound is exhausted, not that
   the gate should fail, and the gate's behaviour is exactly what the finding asked for.
2. **The bound is now 6 B, and a breach is exit 1.** `main` returns `1 if over_target or over_cap or
   stale else 0`, and `impl-guide` measures 47,994 B against a 48,000 B target. Seven more bytes in
   that file turn the gate red, and the module's own recorded rule re-derives 53,000 B — 3,000 B
   above a hard cap the module states three times has no waivers. The remaining routes are a
   reviewed `TARGET_EXEMPTIONS` entry (the list is currently empty) or moving checklist detail into
   a contiguous `references/impl-guide-areas-NN-NN.md` file, which is `D-42`'s second branch.
3. **`D-42` is open and, by its own trigger, now due.** Its `Read how` in
   `docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md` reads: *"a value
   under 500 B means this decision is due, and a non-zero exit means it is overdue"*. The live value
   is 6 B. `IMPL-3` made the tool say so; nothing makes it stop.
4. **`OP-02`'s two new readers are live, not merely present.** `boundary_skipped_guide_defects()`
   returns defects for **3** guides, and both it and `card_source_finding_path_defects` are asserted
   by named tests in `tests/test_runtime_execution_contract.py`. The AST half of the `OP-02` cell is
   a name-presence reading, so this was checked separately rather than assumed from it.
5. **Hypothesis, labelled as one, not a finding.** `OP-04`'s cell computes
   `rule_target_from_live_max` with its own `math.ceil(top.bytes*1.10/1000)*1000` rather than by
   calling the module's new `derived_target`. Now that the module owns the arithmetic, that half of
   the cell no longer discriminates whether the module's derivation agrees with the recorded rule —
   the two happen to agree at 47,994 B, and the module uses `Decimal` where the cell uses binary
   float. This is a hypothesis about the cell's future sharpness, not a measured defect: the cell
   remains admissible, its `module_symbols_present` half moved, and inventing a replacement
   observable now would be re-deriving the recommendation, which this skill does not do.

## Excluded from measurement

None. All four findings of the source report were measured.

| Finding | Reason | Evidence |
|---|---|---|
| — | — | — |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | B | ⚠️ med. | `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-04` | `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md#IMPL-3` | The closure is legitimate and the accepted trade was stated in the finding itself — the derivation became executable, the exit status stayed 0 and `TARGET_BYTES` did not move — but the cost the finding was about is unchanged and tighter: `impl-guide` now leaves **6 B** under the 48,000 B target (19 B at emission), the module's own rule still re-derives 53,000 B against a 50,000 B hard cap with no waivers, and the gate still exits 0. Once `OP-04` closed, nothing in the open set carried that fact; `D-42`'s own trigger reads "a value under 500 B means this decision is due", and the live value is 6 B. | Nothing here asks for `IMPL-3` to be revisited — it delivered what was asked. Keep the fact addressable and act on it through `D-42`'s two stated branches: shrink `impl-guide/SKILL.md` back under a 500 B floor by moving checklist detail into a contiguous `references/impl-guide-areas-NN-NN.md` file, or record a reviewed `TARGET_EXEMPTIONS` entry with its measurement. A fifth target raise is not a branch: the recorded rule's own answer, 53,000 B, is 3,000 B above an unwaivable cap. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md#EFF-01` | the live headroom under the `SKILL.md` payload target, the target the module's own recorded derivation rule asks for when re-applied to that live maximum, and whether the module performs that derivation in code at all | ``python3 -c "import sys,math,pathlib;sys.path.insert(0,'.');from tools import skill_payload_budget as bud;m=[bud.measure(p) for p in bud.discover(pathlib.Path('.').resolve()) if p.parent.name not in bud.TARGET_EXEMPTIONS];top=max(m,key=lambda i:i.bytes);rule=math.ceil(top.bytes*1.10/1000)*1000;print({'binding_skill':top.skill,'binding_bytes':top.bytes,'target_bytes':bud.TARGET_BYTES,'headroom_bytes':bud.TARGET_BYTES-top.bytes,'rule_target_from_live_max':rule,'rule_target_minus_hard_cap':rule-bud.HARD_CAP_BYTES,'module_symbols_present':sorted(n for n in ('derived_target','headroom_shortfall','measure') if hasattr(bud,n))})"`` — run from the repository root; inherited verbatim from `OP-04`, whose correction locus is a live mutable reading of `tools/skill_payload_budget.py` over the current tree rather than a committed lifecycle artifact. exact: the module's own `discover` and `measure` readers over the given root, its `TARGET_BYTES`, `HARD_CAP_BYTES` and `TARGET_EXEMPTIONS` constants, and attribute presence on the imported module object — no substring match, no regex, no ordinal occurrence | ``{'binding_skill': 'impl-guide', 'binding_bytes': 47994, 'target_bytes': 48000, 'headroom_bytes': 6, 'rule_target_from_live_max': 53000, 'rule_target_minus_hard_cap': 3000, 'module_symbols_present': ['derived_target', 'headroom_shortfall', 'measure']}`` |

`EFF-01` is a standard repairable class B, so it inherits `OP-04`'s observable and read procedure,
and its `Value at emission` is the value this report just read — the unmoved, tighter one. A later
run of the same command decides whether the row landed, with no prose to re-read. It is not a settled
historical baseline: the reading observes the live tree through an executable module, not a committed
report, so the historical-only rule in `references/review-lifecycle.md` does not apply and no
prospective-guard refs are owed.

## Round-completion reading

Step 6's recipe was extracted from `outcome-review/SKILL.md` unmodified — 2,633 B, the heredoc body
between `<<'PY'` and `PY` — and run from the repository root against the guide named in the closing
report's Handoff and the round's own commit range. Exit 0.

```text
$ python3 <step6.py> "docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md" \
    "27d449607cfd8d476a31c88c10edfa41792df442..523a96f1226331ee48f95ca1446b0c0d5401f6cb"
0 collisions
corpus: 11 concurrent pairs
shared-file arm: 0 pairs share a declared file
subject arm: 2 commits name two or more cards
```

The corpus is 11 because guide execution wave 1 ran three agents — Agent 1 with `IMPL-1`, `IMPL-2`,
`IMPL-3`; Agent 2 with `IMPL-4`, `IMPL-5`; Agent 3 with `IMPL-6` — giving 3x2 + 3x1 + 2x1 = 11
cross-agent pairs. Said out loud, as the contract requires: **neither arm could fire over this
range.** The shared-file arm reads 0 because the three agents' declared file lists are pairwise
disjoint, so no concurrent pair shares a declared file at all. The subject arm reads 2, but both
candidate commits name cards from a single agent — `0372493` names `IMPL-1`, `IMPL-2`, `IMPL-3`
(Agent 1) and `b2fde3b` names `IMPL-4`, `IMPL-5` (Agent 2) — and two cards one agent ran in sequence
are not a concurrent pair. So `0 collisions` is true and is **not** evidence that packing was checked
and found sound; it records that nothing collided over a corpus the two arms structurally could not
reach.

The five commits in the range are `0372493`, `b2fde3b`, `eb3053b` (the three writer commits),
`9a05b21` and `523a96f` (the two integration commits). None of them is a repair commit touching two
cards from different agents.

## Legacy historical-only EFF proposal

`finding_guard.py open --root .` still exposes the two historical-only EFFs emitted before the
mutable-locus rule. They are not edited, reclassified, or given a `## Finding decisions` section
here, and they stay out of Handoff Scope. This block creates no lifecycle state and infers no
operator consent.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

Until the operator confirms, both refs remain open. A live card still blocks rejection; this proposal
cannot override planned work.

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md`

## Handoff
- Source: `docs/audits/operator-findings-20260908-0419-round-18-package.md`, `docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: measured at `e766534d71ce0d7db63cb278b354197b4e1f826b`, worktree clean, `head_tree == index_tree`. Four `Read how` cells extracted programmatically from the source report and run verbatim from the repository root, all exit 0, stderr empty; the same four run in one managed detached probe worktree at the pre-round commit `27d449607cfd8d476a31c88c10edfa41792df442`, all exit 0, every one byte-identical to its recorded `Value at emission`; `references/scratch_workspace.py audit --repo . --assert-clean --json` exit 0 with `"rows": []` and `"violations": []` afterwards. Supporting: `python3 tools/skill_payload_budget.py` exit 0 with 0-byte stderr; `--json` exit 0 and unpolluted; `TARGET_BYTES = 48_000` and `HARD_CAP_BYTES = 50_000` unchanged across `27d4496..e766534`. `python3 references/finding_guard.py open --root .` → `open findings: 113 / 1141`; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (1141 findings, 1208 cards, 113 open)`, exit 0. Step 6 → `0 collisions`, `corpus: 11`, `shared-file arm: 0`, `subject arm: 2`, neither arm able to fire. Protected admission recomputed by `tools/launch_preconditions.py`, `tools/round_evidence.py admitted-state` and `tools/protected_runtime_record.py --validate`, all exit 0, `valid`.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260908-0419-round-18-package-20260908-0608.md`
