*plumbrule v12.0.1*

# Implementation Report — three guards that passed without checking what they were written to check

**Delivery round:** `none` — see `Goal doc` below; this guide declares no Goal package
**Source:** `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md`
- **Source report:** `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc' docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md` returns nothing.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#{IMPL-1, IMPL-2, IMPL-3}` — 3 refs, matching `## Card results` row for row.
- **Worker terminal receipts:** `blocked — no canonical worker-terminal-receipt-v1 was produced for any worker of this guide.` `tools/worker_terminal_record.py` was not invoked on these waves. Recorded as a defect rather than as evidence.
- **Ownership result:** three cards delivered in three separate commits, each touching a disjoint surface — `4796eeb` the staged-gate scoping mechanism, `c366717` the expected-effect proxy rule, `c60e610` the wave-relation derivation. `git diff --name-only` per commit shows no path shared between any two. Whether each was authored by its own launched worker in its own worktree is **partly `unavailable`**: the workflow journals of that period exist but this report's author could not attribute them to these three cards with confidence, and a guessed attribution is worse than a named gap — see `## Deviations from plan` item 1.
- **Installation:** `not applicable` — no skill directory was added, renamed or removed by any of the three cards.
- **Result commit:** `967cdedd5067c5550945951c7c55cec1700ae00f`, proved with `git cat-file -e 967cdedd5067c5550945951c7c55cec1700ae00f^{commit}` (exit 0). All three card commits are its ancestors; it is the head at which the whole-tree reading below was taken with HEAD provably unmoved for the whole run.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code. The three cards were delivered during this session's earlier waves; the **evidence in this report was re-measured by the orchestrator in the primary checkout**, on a clean tree, at the result commit. Workspace mode for this report's own measurements: primary checkout, with every mutation restored and sha256-compared before the next one ran.
- **Reasoning tier applied:** the guide's execution plan asks `high` for `IMPL-1` and `standard` for `IMPL-2` and `IMPL-3`. The model and effort those rungs resolved to at delivery time are **`unavailable`** to this report, for the reason `## Deviations from plan` item 1 gives. The re-measurement recorded here was performed by the orchestrating session, whose own coordinates are read from its launch arguments rather than assumed — `ps -eo command` yields `--effort xhigh --model claude-opus-5`. Model: `claude-opus-5`. Effort: `xhigh`. Degradations: none recorded. Off-table cards: none.
- **Agent bases:** `unavailable` for the delivering workers, same reason. The guide's declared base `788b8ca6fa05dfdb9489f61616f3494c32842907` resolves under `git cat-file -e` and is an ancestor of all three card commits and of the result commit, each checked with `git merge-base --is-ancestor`.
- **Routing receipt:** task class `implementation`, three cards, route `card tier` per the plan. Authority and capability at delivery time are `unavailable` with the rest of the launch record. Expected base `788b8ca`; the three delivery commits `4796eeb`, `c366717`, `c60e610` all resolve. Execution owner: the delivering workers; **verdict owner is the independent `/impl-verify` that follows this report**, and nothing here is offered as a verdict. Sources/assertions/seeded defects/open set: 3 exact source refs; 0 defects seeded outside each card's own falsifiability walk; the open set at the result commit is **160**, re-measured with `python3 references/finding_guard.py check --root . --base HEAD`, exit 0. Fallback/escalation: none recorded.
- **Cost vector:** tokens — `unavailable` for the delivering workers; the workflow totals of that period could not be attributed to these three cards without guessing. Money — `unavailable`. Wall clock, from Git committer dates: the guide landed at `6a07b46` and the last of the three cards at `c60e610`, both on 2026-09-04 between roughly 06:15 and 08:00 — **about 1 h 45 min** for three cards. This report's own re-measurement cost three mutation runs plus one whole-tree run of 384.2 s. Coordination for this report: 0 workflow launches, 0 agent launches. Prompt/context bytes shipped to workers by this report's author: **0 B** — the number, not a pointer: this report launched none.
- **Baseline tests:** **admitted from the guide's own recorded baseline, without a re-run**, both admission conditions checked. Recorded baseline: `Ran 2498 tests in 244.7s across 51 modules (2 failed)`, command `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measurement commit `721da591839cc869096911865b45c9a56ec0c7fd`. Condition 1 — the exact command equals this invocation's whole-tree command: it does. Condition 2 — the measurement commit is reachable from the guide's base: `git merge-base --is-ancestor 721da59 788b8ca` exits 0, and the guide's own note that `git diff --name-only 721da59..788b8ca` returns only the source report was re-checked and holds. Both conditions hold; no mismatch class is owed. Its two red modules are the same two operator-reserved ones still red today.
- **Final tests:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node v22.22.3, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, which **is** the declared result commit. HEAD was read before and after the run and is byte-identical on both sides, so the reading provably covers exactly this tree. +230 executed tests and +4 modules against the admitted baseline's 2,498. A red reading is admissible and this one is red: the two failing modules are `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed artifacts, both operator-reserved, **neither touched by these cards**. No baseline was widened or created for either.
- **Branch coverage (changed files):** all five published Python floors exit 0 on the combined dataset at the result commit. Exact percentages are `unavailable`: the gate run recorded exit status rather than percentage, and re-deriving them would need a second full combined run, which the once-per-artifact rule forbids on an unchanged tree.
- **Mutation score (changed files):** `N/A` as a tool score — this repository runs no mutation-testing tool. The falsifiability evidence is the three applied-and-restored walks in `## Card walk`, **all three run by this report's author at the result commit**, not inherited from a delivering worker's claim.
- **Managed-probe capacity evidence:** `not applicable` — no managed workspace was allocated, by the cards or by this report's re-measurement.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated.
- **Source-integrity evidence:** every figure is a command and its output at the result commit. `git worktree list | wc -l` → **14**, one primary, so beyond it → **13**. `git tag -l 'impl-save/*' | wc -l` → **2**. `git branch --list 'worktree-wf_*' | wc -l` → **70**. `git status --porcelain` → **empty** after every mutation was restored. Limits: the 13 include one foreign worktree and this session's retained `wf_*` trees; the 2 tags predate this guide; the 70 branches are retained rather than deleted. **Before/after pairs are `unavailable`** — no pre-guide reading of the three counts was taken. No Git configuration, ref or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, all counters zero and `"violations": []`.
- **Total cards:** 3 attempted | ✅ 3 implemented | ❌ 0 | ⏸️ 0 | 0 with an unmet DoD bullet.
- **Cards merged (shared root cause):** none — three cards, three commits, three separate surfaces.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-1` | implemented | `4796eeb`. The card's own census reader, re-run by this report's author at the result commit, returns **263 tests: 197 `staged-artifact`, 52 `whole-tree`, 14 `corpus-sweep`, 0 undeclared** against an emission of `{'staged_only': 192, 'whole_tree_only': 66, 'both': 0, 'undeclared': 0}` — the same total, now carrying a third declarable class rather than a two-way split, and still nothing undeclared. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`; the mechanism's live effect was observed repeatedly today, the staged report gate running **211 tests in 29–48 s** where the whole-tree gate runs 263. |
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-2` | implemented | `c366717`. The card's reader moves from `{'negative_control': 0, 'proxy_declared': 0, 'must_not_match': 0}` to **`{'negative_control': 3, 'proxy_declared': 2, 'must_not_match': 1}`**, re-run verbatim at the result commit. Strongest test `tests.test_falsifiable_card_contract`. This is the rule that has since caught four proxy false positives in newly authored findings during this same session, each one visible only because the rule forces a negative control to be executed at emission. |
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-3` | implemented | `c60e610`. The card's reader moves `tests_actually_touch` from **0 to 2** with `declares_files_line` steady at 2, re-run verbatim at the result commit. Strongest test `tests.test_runtime_execution_contract`. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `mutation` — the shared scope vocabulary renamed out from under its declarations | `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-1` | `tests.test_gate_scope`, `tests.test_lifecycle_gate_dispatch` | `CORPUS_SWEEP_SCOPE = "corpus-sweep"` → `"corpus-sweep-RENAMED"` in `tests/gate_scope.py` | `match` — baseline exit 0 with an empty failing set, mutated exit 1 with **5 tests failing by name**: `test_a_fabricated_eighth_gate_with_no_mechanism_reddens_the_check`, `test_every_real_reader_passes_the_derived_property`, `test_removing_the_mechanism_from_a_real_reader_reddens_the_check_by_name`, `test_the_selector_vocabulary_matches_the_reader_that_reads_it`, `test_the_seventh_reader_is_an_unmodified_negative_control`. Restored; sha256 equal. |
| `mutation` — the negative-control requirement deleted from the lifecycle contract | `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-2` | `tests.test_falsifiable_card_contract` | `negative control` → `NEGATIVE-CONTROL-REMOVED` in `references/review-lifecycle.md`, 3 occurrences | `match` — baseline exit 0 with an empty failing set, mutated exit 1 with **5 tests failing by name**: `test_a_matched_negative_control_is_a_defect_at_emission`, `test_an_exact_structural_reading_is_exempt_by_name`, `test_the_rule_leaves_the_row_at_four_cells`, `test_the_rule_names_the_proxy_shapes_and_the_negative_control`, `test_the_rule_reaches_no_row_committed_before_it_landed`. Restored; sha256 equal. |
| `mutation` — the bound-measurement sentence reworded in Step 4 | `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-3` | `tests.test_runtime_execution_contract` | `the paths its tests actually touch` → `the paths its tests happen to reference` in `impl-guide/SKILL.md` | `match` — baseline exit 0 with an empty failing set, mutated exit 1 with **`test_the_bound_measurement_sentence_is_load_bearing`** failing by name. Restored; sha256 equal. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No card of this guide allocated a managed workspace, so the table is deliberately empty rather than
absent. Every falsifiability walk in `## Card walk` above is an in-worktree apply/run/restore with a
sha256 restore proof, and all three were executed by this report's author at the result commit
rather than inherited as a delivering worker's claim.

## Deviations from plan

1. **The delivering workers' own launch records could not be attributed to these three cards, so
   several fields are `unavailable` rather than guessed.** The workflow journals from that period
   survive, but mapping them to this guide is unreliable: a text search over them returns false
   matches, because a later analysis workflow's prompts quote these guide paths verbatim, and that
   workflow's journal therefore matches every needle. Rather than record a plausible attribution,
   `Reasoning tier applied`, `Agent bases`, the authority and capability half of
   `Routing receipt`, and the token half of `Cost vector` are named `unavailable` with this
   reason. **What is not unavailable is the evidence**: all three cards' readers and all three
   mutation walks were re-run first-hand at the result commit, which is what `## Card walk`
   records.

2. **This report's falsifiability evidence is the author's own, not the delivering workers'.** That
   is a departure from the usual shape, where a worker's measured walk is transcribed. It is stated
   plainly because it changes what a verifier should re-check: the numbers here were produced by the
   same session that wrote the report, so they are exactly the kind of claim
   `references/runtime-execution.md`'s delegated-execution rule says must be independently
   re-measured. The mutations are cheap and each is fully specified above, precisely so that
   re-running them is the verifier's first move.

3. **`IMPL-1`'s emission keys and its delivered keys are not the same words, and the comparison is
   stated rather than smoothed over.** Emission recorded `staged_only` / `whole_tree_only` /
   `both` / `undeclared`; the delivered mechanism reports three declarable classes plus
   undeclared. The invariant the card actually asserts — a complete census with **zero undeclared**
   and a total that matches the module's test count — holds on both sides, 192+66 = 258 then and
   197+52+14 = 263 now, the difference being tests added since. A verifier should read the invariant,
   not a key-by-key diff.

## Findings this round produced that no card ordered

1. **`IMPL-2`'s rule paid for itself four times over inside the same session that shipped it.**
   Every finding authored after `c366717` had to carry an executed negative control, and four of
   them failed that control at emission — a docstring that matched a delegation pattern, a
   wave-scope test, a subprocess-timeout test, and an over-broad tier pattern. Each would have
   shipped as a passing observable under the old rule. This is the first card of the session whose
   value is measurable in defects it prevented rather than in a reader that moved.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615-impl-report-20260904-1825.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  job is `## Deviations from plan` item 2: re-run all three mutations independently, because this
  report's author both produced and transcribed them.
- The three source findings `#OP-01`, `#OP-02` and `#OP-03` are this guide's whole scope; nothing
  of it is deferred.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md`
- Scope: `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#{IMPL-1, IMPL-2, IMPL-3}`
- State: `implemented`
- Evidence: `967cdedd5067c5550945951c7c55cec1700ae00f`; strongest test `python3 tools/concurrent_test_run.py` → `Ran 2728 tests in 384.2s across 55 modules (2 failed)`, measured at that exact commit with HEAD provably unmoved across the run, with all five coverage floors and `python3 references/finding_guard.py check --root . --base HEAD` exit 0 beside it
- Next: `/impl-verify docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615-impl-report-20260904-1825.md`
