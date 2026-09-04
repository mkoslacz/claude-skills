*plumbrule v12.0.1*

# Implementation Report — six of seven gate readers ran whole, and none does now

**Delivery round:** `none` — see `Goal doc` below; this guide declares no Goal package
**Source:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`
- **Source report:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc' docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md` returns nothing.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9}` — 9 refs, matching `## Card results` row for row.
- **Worker terminal receipts:** `blocked — no canonical worker-terminal-receipt-v1 was produced for any worker of this guide.` `tools/worker_terminal_record.py` was not invoked on these waves. Recorded as a defect rather than as evidence.
- **Ownership result:** eight of the nine cards share one subject — the six gate readers plus the shared mechanism and the check that closes the class — so their surfaces overlap by construction and the guide plans them as one workstream in ordered waves rather than as disjoint owners. `IMPL-9` owns a separate surface, `references/tests-review-areas.md` and its contract module. Per-worker ownership at delivery time is **`unavailable`**; see `## Deviations from plan` item 1.
- **Installation:** `not applicable` — no skill directory was added, renamed or removed.
- **Result commit:** `967cdedd5067c5550945951c7c55cec1700ae00f`, proved with `git cat-file -e 967cdedd5067c5550945951c7c55cec1700ae00f^{commit}` (exit 0). It is the head at which the whole-tree reading below was taken with HEAD provably unmoved for the whole run.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code. The cards were delivered during this session's earlier waves; the **evidence in this report was re-measured by the orchestrator in the primary checkout** at the result commit, on a clean tree, with every mutation restored and sha256-compared.
- **Reasoning tier applied:** the guide's execution plan asks `high` for `IMPL-1` and `IMPL-9` and `standard` for the six reader splits. What those rungs resolved to at delivery time is **`unavailable`**, for the reason in `## Deviations from plan` item 1. The re-measurement recorded here was performed by the orchestrating session, whose coordinates are read from its own launch arguments rather than assumed — `ps -eo command` yields `--effort xhigh --model claude-opus-5`. Model: `claude-opus-5`. Effort: `xhigh`. Degradations: none recorded. Off-table cards: none.
- **Agent bases:** `unavailable` for the delivering workers, same reason. The guide's declared base `8528e24c9442c741b95e441cfbc0e20930bab222` resolves under `git cat-file -e` and is an ancestor of the result commit (`git merge-base --is-ancestor` exit 0).
- **Routing receipt:** task class `implementation`, nine cards, route `card tier` per the plan. Authority and capability at delivery time are `unavailable` with the rest of the launch record. Expected base `8528e24`, which resolves. Execution owner: the delivering workers; **verdict owner is the independent `/impl-verify` that follows this report**. Sources/assertions/seeded defects/open set: 2 exact source refs across 9 cards (`#OP-01` for eight of them, `#OP-02` for `IMPL-9`); 0 defects seeded outside a card's own falsifiability walk; the open set at the result commit is **160**, re-measured with `python3 references/finding_guard.py check --root . --base HEAD`, exit 0. Fallback/escalation: none recorded.
- **Cost vector:** tokens — `unavailable` for the delivering workers. Money — `unavailable`. Wall clock: the guide landed at `8528e24` on 2026-09-04 and the class was closed within the same session; an exact per-card span is `unavailable` with the launch record. This report's own re-measurement cost two mutation runs plus one whole-tree run of 384.2 s. Coordination for this report: 0 workflow launches, 0 agent launches. Prompt/context bytes shipped to workers by this report's author: **0 B** — the number, not a pointer: this report launched none.
- **Baseline tests:** **admitted from the guide's own recorded baseline, without a re-run**, both conditions checked. Recorded baseline: `Ran 2506 tests in 333.4s across 51 modules (2 failed)`, command `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measurement commit `8528e24c9442c741b95e441cfbc0e20930bab222`, which is also this guide's declared base. Condition 1 — the exact command equals this invocation's whole-tree command: it does. Condition 2 — the measurement commit is reachable from the base: it **is** the base. Both hold; no mismatch class is owed. Its two red modules are the same two operator-reserved ones still red today.
- **Final tests:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node v22.22.3, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, which **is** the declared result commit. HEAD was read before and after and is byte-identical on both sides, so the reading provably covers exactly this tree. +222 executed tests and +4 modules against the admitted baseline's 2,506. A red reading is admissible and this one is red: the two failing modules are `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed artifacts, both operator-reserved. **Note the second one by name:** it is the module this guide's own `IMPL-9` neighbourhood concerns, and its redness is over immutable artifacts rather than over this guide's mechanism — no baseline was widened or created for it.
- **Branch coverage (changed files):** all five published Python floors exit 0 on the combined dataset at the result commit. Exact percentages are `unavailable`: the gate run recorded exit status rather than percentage, and re-deriving them would need a second full combined run, which the once-per-artifact rule forbids on an unchanged tree.
- **Mutation score (changed files):** `N/A` as a tool score. The falsifiability evidence is the two applied-and-restored walks in `## Card walk`, **both run by this report's author at the result commit**, not inherited from a delivering worker's claim.
- **Managed-probe capacity evidence:** `not applicable` — no managed workspace was allocated.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated.
- **Source-integrity evidence:** every figure is a command and its output at the result commit. `git worktree list | wc -l` → **14**, one primary, so beyond it → **13**. `git tag -l 'impl-save/*' | wc -l` → **2**. `git branch --list 'worktree-wf_*' | wc -l` → **70**. `git status --porcelain` → **empty** after every mutation was restored. Limits: the 13 include one foreign worktree and this session's retained `wf_*` trees; the 2 tags predate this guide; the 70 branches are retained rather than deleted. **Before/after pairs are `unavailable`** — no pre-guide reading was taken. No Git configuration, ref or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, all counters zero and `"violations": []`.
- **Total cards:** 9 attempted | ✅ 9 implemented | ❌ 0 | ⏸️ 0 | 0 with an unmet DoD bullet.
- **Cards merged (shared root cause):** none merged at execution time, but eight of the nine share one source finding (`#OP-01`) and one reader, so their evidence is one measurement rather than eight — stated here so a verifier reads the single reader as covering eight cards by design and not as seven missing rows.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the shared `tests/gate_scope.py` vocabulary and decorator, and the dispatcher binding its selector by declaration rather than by naming a reader. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-2` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the finding reader split — 281 tests, one class, gating every staged role. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-3` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the runtime reader split — 205 tests, with the guide-plan sweeps narrowed rather than removed. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-4` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the falsifiability reader split — 107 tests across 22 classes. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-5` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the lightweight reader split — 78 tests across 13 classes. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-6` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the goal reader split — 34 long tests with live baseline sweeps. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-7` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the review-cycle reader split — 40 tests across 4 classes. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-8` | implemented | Shared source reading for all eight, re-run verbatim at the result commit: `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` → `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}` — the class is fully closed, and the control still excludes the report reader that was already split. This card's own share of it: the class closed: every reader in `GATE_COMMANDS` honours the selector, derived and never listed. Strongest test `tests.test_gate_scope` with `tests.test_lifecycle_gate_dispatch`, whose `_unscoped_markdown_readers` imports every `markdown-*` reader in `GATE_COMMANDS` and exercises its real `load_tests`, returning **0**. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-9` | implemented | `{'subjects': 5, 'gate_scope_subjects': 0, 'control_admission_gate_not_counted': True}` → `{'subjects': 6, 'gate_scope_subjects': 2, 'control_admission_gate_not_counted': False}`, re-run verbatim at the result commit. `references/tests-review-areas.md` gained `### 6. Gate scope`, whose reading derives the gate set from the target repository's own declaration in that repository's own names. Strongest test `tests.test_tests_review_contract`, where `gate_scope_lens_defects` and `TOOLKIT_ONLY_IDENTIFIERS` name what the subject may not borrow from this repository. **The control cell flipped to `False` and that is by design — see `## Deviations from plan` item 2.** |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `mutation` — the shared scope vocabulary renamed out from under every declaration | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-8` | `tests.test_gate_scope`, `tests.test_lifecycle_gate_dispatch` | `CORPUS_SWEEP_SCOPE = "corpus-sweep"` → `"corpus-sweep-RENAMED"` in `tests/gate_scope.py` | `match` — baseline exit 0 with an empty failing set, mutated exit 1 with **5 tests failing by name**, among them `test_a_fabricated_eighth_gate_with_no_mechanism_reddens_the_check` and `test_removing_the_mechanism_from_a_real_reader_reddens_the_check_by_name`, which are precisely the two that close the class. Restored; sha256 equal. |
| `mutation` — the new tests-review subject renamed away | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-9` | `tests.test_tests_review_contract` | `### 6. Gate scope` → `### 6. Lane cost` in `references/tests-review-areas.md` | `match` — baseline exit 0 with an empty failing set, mutated exit 1 with **5 tests failing by name**: `test_a_hand_written_module_list_as_the_reading_is_caught`, `test_allowing_a_deletion_remedy_is_caught`, `test_collapsing_the_two_readings_into_one_verdict_is_caught`, `test_dropping_the_declared_versus_inferred_reading_is_caught`, `test_dropping_the_no_declared_gates_branch_is_caught`. Restored; sha256 equal. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No card of this guide allocated a managed workspace, so the table is deliberately empty rather
than absent. Both falsifiability walks above are in-worktree apply/run/restore with sha256
restore proofs, executed by this report's author at the result commit.

## Deviations from plan

1. **The delivering workers' launch records could not be attributed to these cards, so several
   fields are `unavailable` rather than guessed.** The workflow journals of that period survive,
   but a text search over them returns false matches: a later analysis workflow quoted this guide's
   path verbatim in its own prompts, so that workflow's journal matches every needle for this guide.
   A plausible attribution would be worse than a named gap, so `Reasoning tier applied`,
   `Agent bases`, the authority half of `Routing receipt` and the token half of `Cost vector`
   are named `unavailable` with this reason. **The evidence itself is not unavailable**: both
   readings and both mutation walks were re-run first-hand at the result commit.

2. **`IMPL-9`'s negative control flipped from `True` to `False`, and its own card said in advance
   that it would.** The card's Reading-at-guide-time note reads: *"the control's own shape: it reads
   `True` only while `gate_scope_subjects` is `0`, so after this card the control cell is no
   longer meaningful and the subject count plus the new lens's own tests are what carry the"*
   evidence. So `control_admission_gate_not_counted: False` is the expected post-delivery value of
   a control that is only meaningful before its card lands, not a failed control. **This is worth
   naming as the one good case of the session:** several observables measured in this round turned
   out to be blind to the thing they name, and this is the only one whose author predicted its own
   expiry in writing rather than leaving a successor a puzzle. The substitute evidence the note
   points at — the subject count and the lens's own tests — is exactly what `## Card walk` records.

3. **Eight cards share one reading, by the guide's own construction.** `IMPL-1` through `IMPL-8`
   all cite `#OP-01` and all move the same three-key reader. That is not seven missing measurements:
   the reader counts unscoped readers across the whole `GATE_COMMANDS` set, so it can only reach
   `0` when every one of the six splits plus the shared mechanism plus the closing check are all
   in place. A verifier should read the single reading as the conjunction of eight cards rather than
   looking for eight independent numbers.

## Findings this round produced that no card ordered

1. **The class this guide closed is what made the round's own gate block affordable.** With the
   splits in place, the staged report gate ran **211 tests in 29–48 s** on each of this session's
   artifacts, against 263 tests whole-tree. Six reports and guides were gated during this session at
   that cost; before the split each would have paid the whole contract suite. The measurement is
   incidental to the cards and is recorded because it is the operator complaint the source finding
   opened with.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  job is `## Deviations from plan` item 1: both mutation walks were produced and transcribed by the
  same session, so they are exactly the claim shape that must be independently re-measured.
- Both source findings `#OP-01` and `#OP-02` are this guide's whole scope; nothing is deferred.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`
- Scope: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9}`
- State: `implemented`
- Evidence: `967cdedd5067c5550945951c7c55cec1700ae00f`; strongest test `python3 tools/concurrent_test_run.py` → `Ran 2728 tests in 384.2s across 55 modules (2 failed)`, measured at that exact commit with HEAD provably unmoved across the run, with all five coverage floors and `python3 references/finding_guard.py check --root . --base HEAD` exit 0 beside it
- Next: `/impl-verify docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md`
