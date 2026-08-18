# Implementation Report — checker refs, dispatch contract, and the report-cell class

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Source report:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md`, `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- **Result commit:** `610c40f3928318886ffd5b4ef7a08c63989a8323`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code, `Workflow` launch call — chosen over `Agent` because the plan spans two tiers and only `Workflow` carries a per-agent `effort`; the parent Review Cycle's `run` directive supplied the multi-agent opt-in. Isolated Git worktree per agent, orchestrator integrating by cherry-pick.
- **Reasoning tier applied:** waves 1 and 3 `standard`/`default` → **Sonnet 5**, effort **`xhigh`**, per-agent; wave 2 `high` → **Opus 5**, effort **`xhigh`**, per-agent. No tier degraded, no mixed bundle, no card escalated a rung. One agent was lost to an API 500 and re-dispatched at the same rung — an infrastructure failure, not a card failure, and not an escalation.
- **Agent bases:** waves 1 and 3 agents read the expected base directly. Wave 2's two agents and the re-dispatched `IMPL-03` agent each read an older ancestor, confirmed a clean tree and ancestry, fast-forwarded under the authorised recovery, and reported doing so — the recovery `IMPL-04` encodes, exercised on `IMPL-04` itself.
- **Baseline tests:** Python 985; Node 310 (306 pass / 4 skipped)
- **Final tests:** Python **1019** (+34); Node **310** (306 pass / 0 fail / 4 skipped)
- **Branch coverage (changed files):** `references/finding_guard.py` **93.3600%** (floor 91); `tools/*` **87.1895%** (floor 83); the other two floors unchanged and passing
- **Mutation score (changed files):** N/A — no mutation harness. Non-inertness measured by revert probes (`## Probe results`).
- **Managed-probe capacity evidence:** `not applicable` — no managed production probe was allocated.
- **Managed-probe owner closeout:** `not applicable`.
- **Source-integrity evidence:** measured at the result commit, not asserted: `0` worktrees beyond the primary checkout (`git worktree list | tail -n +2 | wc -l`); `0` `impl-save` tags (`git tag -l 'impl-save/*' | wc -l`); `0` `worktree-wf` branches (`git branch --list 'worktree-wf_*' | wc -l`). `git status --porcelain` empty. No shared or local Git configuration, hooks, or object maintenance modified.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `ok (603 findings, 353 cards, 221 open); compared 588 of 588 artifacts against the base`.
- **Total cards:** 7 | ✅ 7 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-01` | implemented | `98a5378`; the scope error names the ref, the role and the owning card; revert probe reddens exactly 2 of 200 |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-02` | implemented | `72777e8`; the reported four-ref line resolves to 4, two antecedents refuse, corpus A/B re-run by the agent over 586 artifacts with `analyze()` identical |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | implemented | `454a89f`; `references/committed-artifact-repair.md` added, 79 B pointer on the mandatory path; a fourth decision verb proposed and deliberately not shipped |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-04` | implemented | `19d6bd6`; pre-dispatch verification and one authorised recovery, both pinned; the whole-suite prohibition closed by inversion; the verifier carve-out pinned as an agreement between two skills |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-05` | implemented | `311a6fe`; 27 mandated cells derived from the template, 17 measurable / 10 narrative, an unclassified cell fails by name, plus the `Total cards` checker |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-06` | implemented | `60d5f0b`; the template-shaped cell with no command now narrates; both real reports still pass; 11/11 floors unmoved |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-07` | implemented | `6e14d05`; `re-run the full test suite` reads 0 in both skills, the imperative `unstage` reads 1 in both, paragraphs byte-identical at 400 B |

Fix level: inline (1 occ.) for every card.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A1` | `…#IMPL-01` | `references/finding_guard.py` | the module restored to its pre-card content, new tests kept | `python3 -m unittest tests.test_finding_guard` | match | `test_a_decision_report_scope_lists_every_decided_ref`, `test_scope_ref_mismatch_names_the_role_and_the_owning_card` |
| `PROBE-B1` | `…#IMPL-02` | `references/finding_guard.py` | `_scan_refs(text, *, continuations: bool = True)` → `= False` | `python3 -m unittest tests.test_finding_guard` | match | `test_an_abbreviated_card_source_plans_every_finding_it_names`, `test_an_abbreviated_ref_takes_the_path_before_it_on_its_line`, `test_an_abbreviation_after_two_paths_is_refused_by_name`, `test_an_abbreviation_resolves_across_the_wrap_a_guide_already_uses`, `test_an_outcome_row_naming_two_cards_records_neither`, `test_masking_one_abbreviation_leaves_the_same_token_bare_elsewhere` |
| `PROBE-B2` | `…#IMPL-02` | `references/finding_guard.py` | the `_blank_spans` character loop → a global `str.replace` over the same spans | `python3 -m unittest tests.test_finding_guard` | match | `test_masking_one_abbreviation_leaves_the_same_token_bare_elsewhere` |
| `PROBE-B3` | `…#IMPL-02` | `references/finding_guard.py` | `None if pattern is PLAIN_REF else path` → `path` | `python3 -m unittest tests.test_finding_guard` | match | `test_an_unbackticked_ref_cannot_be_an_antecedent` |
| `PROBE-B4` | `…#IMPL-02` | `references/finding_guard.py` | `if previous_blank or BLOCK_OPENER.match(line):` → `if previous_blank or line:` | `python3 -m unittest tests.test_finding_guard` | match | `test_an_abbreviation_resolves_across_the_wrap_a_guide_already_uses` |
| `PROBE-B5` | `…#IMPL-02` | `references/finding_guard.py` | `scan = _scan_refs(visible, continuations=False)` → `continuations=True` | `python3 -m unittest tests.test_finding_guard` | match | `test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused` |
| `PROBE-B6` | `…#IMPL-02` | `references/finding_guard.py` | the whole `if len(refs) > 1:` block in `_parse_outcomes` → empty | `python3 -m unittest tests.test_finding_guard` | match | `test_an_outcome_row_naming_two_cards_records_neither` |
| `PROBE-D1` | `…#IMPL-04` | `references/runtime-execution.md` | the pre-dispatch verification step removed from `## Mandatory HEAD precondition` | `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_the_head_precondition_prescribes_pre_dispatch_verification_and_recovery` |
| `PROBE-D2` | `…#IMPL-04` | `references/runtime-execution.md` | the authorised-recovery step removed from the same section | `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_the_head_precondition_prescribes_pre_dispatch_verification_and_recovery` |
| `PROBE-D3` | `…#IMPL-04` | `start-impl/SKILL.md` | the actor-scoped testing instruction reverted to its unconditional form | `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_the_copied_executor_block_scopes_every_testing_instruction` |
| `PROBE-E1` | `…#IMPL-05` | `tests/test_report_content_contract.py` | `return total != card_results_row_count(text)` → `return False` | `python3 -m unittest tests.test_report_content_contract` | match | `TotalCardsAgreesWithCardResultsInImplementationReportsTests.test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, `TotalCardsAgreesWithCardResultsInImplementationReportsTests.test_the_predicate_reads_agreeing_and_disagreeing_and_absent_cells` |
| `PROBE-F1` | `…#IMPL-06` | `tests/test_report_content_contract.py` | `_RESIDUE_COMMAND_SPAN` restored to `` re.compile(r"`[^`]*`") `` | `python3 -m unittest tests.test_report_content_contract` | match | `SourceIntegrityGitResidueInImplementationReportsTests.test_the_predicate_reads_measured_narrated_and_partial_cells` |

`PROBE-B5` returned **`mismatch` on its first run and the runner was right**. The fixture put the
abbreviation alone in the naming cell, so with no antecedent inside that cell both settings read it
as a bare ID and the test passed either way — an inert guard asserting nothing. Workstream B rebuilt
the fixtures so a two-guide report names a second card of the same guide by abbreviation, and re-ran
all six. This is the first time in this cycle's history that a probe caught an inert test rather than
a defective fix, and it is the reason the probe convention exists.

`IMPL-03` and `IMPL-07` carry no revert-probe bullet in their DoD and none is owed. `IMPL-07`'s
non-inertness is carried by the two reconciled contract tests described below; `IMPL-03`'s by two
pre-existing generic reference contracts, which is the deviation its workstream flagged.

## Integrator reconciliation

Two tests in `tests/test_runtime_execution_contract.py` pinned the exact sentence `IMPL-07` removed —
`test_start_impl_stages_its_own_report_before_re_running_gates` and its `impl-verify` twin. Neither
agent could see the collision: the test file belonged to wave 2's `IMPL-04`, and the prose changed in
wave 3. The integrator updated both pins to the new rule and its failure path and refreshed the
stale `IV-06` rationale comment. **The pins were updated, not weakened** — each still asserts an exact
sentence, and the second now pins the unstage-and-re-run path that did not exist before.

## Byte cascade — applied once, by the integrator, owned by no card

`references/review-lifecycle.md` grew **+82 B** across two cards (`IMPL-02` +3 B, `IMPL-03` +79 B).
That file is on the mandatory path of four of the five family maxima, so the integrator re-measured
every family live and updated `tests/fixtures/skill-behaviour/context-budget.json`,
`DELIVERY_REMEASUREMENT_HISTORY`, and both rationale prose blocks together:

| Family | Maximum skill | Before | After |
|---|---|---|---|
| review | extended-code-review | 66,483 | 66,565 |
| delivery | review-cycle | 95,891 | 95,973 |
| experience | conversion-review | 117,996 | 118,078 |
| memory | vault-review | 65,192 | 65,274 |
| design | design-prototype | 50,993 | **unmoved** |

Exactly the four families whose maximum reads that file moved, each by the same +82 B, and `design`
did not — the derived set rather than a listed one. **No ceiling was raised.** Delivery now holds
**27 B**. A raise was available under the operator's standing permission and was declined: nothing is
breached, and raising a ceiling to "current usage plus a round number" is the shape that permission
explicitly forbids. The fixture records that the next edit to that file owes the raise.

## Architectural changes

- **Abbreviated card-source ref grammar** with named refusals (`references/finding_guard.py`).
- **Pre-dispatch base verification plus one authorised recovery** (`references/runtime-execution.md`).
- **Whole-suite prohibition closed by inversion**, not by a phrase denylist (`start-impl/SKILL.md`,
  `tests/test_runtime_execution_contract.py`).
- **Template-derived, floored classification of the report's mandated cells**
  (`tests/test_report_content_contract.py`).
- **New on-demand reference** `references/committed-artifact-repair.md`.

## Warnings

- **`IMPL-05`'s measurable/narrative split is the agent's judgment**, not the card's. It recorded its
  criterion in the module comment — measurable means checkable later against a permanent fact,
  narrative means an execution-time event not independently re-derivable — so a later round can
  refine it rather than guess. 17 measurable / 10 narrative of 27.
- **`IMPL-03` wrote no new test**, grounding its checkability in two pre-existing generic reference
  contracts instead, because its file ownership and the card's own Scope named no test file. Its
  workstream flagged this as a deviation from a literal reading of the DoD rather than reinterpreting
  it silently. This is for the verifier to judge.
- **A fourth decision verb was proposed and not shipped.** `IMPL-03` offers `stranded` with a
  three-cell structural tail mirroring `landed`'s bar, for the case where the artifact is defective
  and the work is sound. CLAUDE.md requires a new closure word to have its own measured failure
  first, and one instance is observed. It awaits an operator decision and is implemented nowhere.
- **Delivery holds 27 B of headroom.** The next edit to `references/review-lifecycle.md` breaches it.

## Deviations from plan

- `IMPL-03`'s workstream was lost to an **API 500** on its first dispatch and re-dispatched at the
  same rung. Infrastructure, not a card failure; no escalation was taken.
- `IMPL-03` measured its own headroom and found this guide's figure stale: 106 B, not 109 B, because
  a sibling card had already spent 3 B. It trimmed its pointer from 99 B to 79 B accordingly.
- `IMPL-01` of the sibling probe guide added a **third** reuse condition (differing target) that the
  source finding's prose only implied, and said so.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2001.md`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- Scope: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- State: `implemented`
- Evidence: `610c40f3928318886ffd5b4ef7a08c63989a8323`; Python `Ran 1019 tests`, `OK`; four coverage floors rc 0 (`finding_guard.py` 93.3600%, `tools/*` 87.1895%); guard ok (603 findings, 353 cards, 221 open); Node block green under `timeout 900` — `npm run test` rc 0 in 104 s with 310 tests / 306 pass / 0 fail; twelve revert probes, all `match`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2001.md`
