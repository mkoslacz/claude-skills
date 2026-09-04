*plumbrule v12.0.1*

# Implementation Report — six of the merged-review-v6 verification findings

**Delivery round:** `none` — see `Goal doc` below; this guide declares no Goal package
**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md`
- **Source report:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc' docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md` returns nothing.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** initial/full
- **Verification feedback:** this guide **is** the verification feedback: its six cards each cite an `IV-nn` of `…-verify-report-20260904-0305.md`, so the source is a verification report rather than an audit.
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md`, the report that verification examined.
- **Attempted card subset:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6}` — 6 refs, matching `## Card results` row for row.
- **Worker terminal receipts:** `blocked — no canonical worker-terminal-receipt-v1 was produced for any worker of this guide.` Recorded as a defect rather than as evidence, and pointedly so: `IMPL-5` of this very guide is the card that makes a missing wave-gate record a refusal, and the round that delivered it produced no receipt of its own.
- **Ownership result:** six cards in six separate commits, each on a distinct surface — `926b849` the concurrent runner's child environment, `deeba32` the wave-gate flag assertion, `718918b` the outcome-review tagless branch, `b8575c4` the recovery-block anchor control, `02e008e` the wave-gate exit-status refusal, `bb2afb0` the project-memory record. `git diff --name-only` per commit shows no path shared between any two. Per-worker attribution at delivery time is **`unavailable`**; see `## Deviations from plan` item 1.
- **Installation:** `not applicable` — no skill directory was added, renamed or removed.
- **Result commit:** `967cdedd5067c5550945951c7c55cec1700ae00f`, proved with `git cat-file -e 967cdedd5067c5550945951c7c55cec1700ae00f^{commit}` (exit 0). All six card commits are its ancestors; it is the head at which the whole-tree reading below was taken with HEAD provably unmoved for the whole run.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code. The cards were delivered during this session's earlier waves; the **evidence in this report was re-measured by the orchestrator in the primary checkout** at the result commit, on a clean tree, with every mutation restored and sha256-compared.
- **Reasoning tier applied:** the guide's execution plan asks `economy` for `IMPL-2` and `standard` or `high` for the rest. What those rungs resolved to at delivery time is **`unavailable`**, per `## Deviations from plan` item 1. The re-measurement recorded here was performed by the orchestrating session, whose coordinates are read from its own launch arguments — `ps -eo command` yields `--effort xhigh --model claude-opus-5`. Model: `claude-opus-5`. Effort: `xhigh`. Degradations: none recorded. Off-table cards: none.
- **Agent bases:** `unavailable` for the delivering workers, same reason. The guide's declared base `c838fe002e0f0d70d65e359660fc079684f1cfef` resolves under `git cat-file -e` and is an ancestor of the result commit (`git merge-base --is-ancestor` exit 0).
- **Routing receipt:** task class `implementation`, six cards, route `card tier` per the plan. Authority and capability at delivery time are `unavailable` with the rest of the launch record. Expected base `c838fe0`, which resolves. Execution owner: the delivering workers; **verdict owner is the independent `/impl-verify` that follows this report**. Sources/assertions/seeded defects/open set: 6 exact source refs, one `IV-nn` each; 0 defects seeded outside a card's own falsifiability walk; the open set at the result commit is **160**, re-measured with `python3 references/finding_guard.py check --root . --base HEAD`, exit 0. Fallback/escalation: none recorded.
- **Cost vector:** tokens — `unavailable` for the delivering workers. Money — `unavailable`. Wall clock: the guide landed at `c80cc7b` and its six cards between roughly 12:15 and 13:00 on 2026-09-04 by Git committer date — **about 45 minutes** for six cards. This report's own re-measurement cost four mutation runs plus one whole-tree run of 384.2 s, and one probe that exceeded a ten-minute bound and had to be abandoned (`## Deviations from plan` item 4). Coordination for this report: 0 workflow launches, 0 agent launches. Prompt/context bytes shipped to workers by this report's author: **0 B** — the number, not a pointer: this report launched none.
- **Baseline tests:** **admitted with a stated staleness, not silently.** Recorded baseline: `Ran 2506 tests in 333.4s across 51 modules (2 failed)` at `8528e24c9442c741b95e441cfbc0e20930bab222`, command `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`. Condition 1 — the exact command equals this invocation's whole-tree command: it does. Condition 2 — the measurement commit is reachable from the guide's base: `git merge-base --is-ancestor 8528e24 c838fe0` exits 0. Both hold, so no mismatch class is owed. The guide **says of its own baseline** that it was not re-measured at this base and is stale by nine landed cards and one module, and that statement is carried here rather than smoothed over.
- **Final tests:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node v22.22.3, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, which **is** the declared result commit. HEAD was read before and after and is byte-identical on both sides, so the reading provably covers exactly this tree. A red reading is admissible and this one is red: `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed artifacts, both operator-reserved, **neither touched by these cards**. No baseline was widened or created for either.
- **Branch coverage (changed files):** all five published Python floors exit 0 on the combined dataset at the result commit. Exact percentages are `unavailable`: the gate run recorded exit status rather than percentage, and re-deriving them would need a second full combined run, which the once-per-artifact rule forbids on an unchanged tree.
- **Mutation score (changed files):** `N/A` as a tool score. The falsifiability evidence is the four applied-and-restored walks in `## Card walk`, **all run by this report's author at the result commit**.
- **Managed-probe capacity evidence:** `not applicable` — no managed workspace was allocated.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated.
- **Source-integrity evidence:** every figure is a command and its output at the result commit. `git worktree list | wc -l` → **14**, one primary, so beyond it → **13**. `git tag -l 'impl-save/*' | wc -l` → **2**. `git branch --list 'worktree-wf_*' | wc -l` → **70**. `git status --porcelain` → **empty after an abandoned probe's residue was restored**, which is stated rather than hidden: see `## Deviations from plan` item 4. Limits: the 13 include one foreign worktree and this session's retained `wf_*` trees; the 2 tags predate this guide; the 70 branches are retained rather than deleted. **Before/after pairs are `unavailable`** — no pre-guide reading was taken. No Git configuration, ref or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, all counters zero and `"violations": []`.
- **Total cards:** 6 attempted | ✅ 6 implemented | ❌ 0 | ⏸️ 0 | **1 whose delivered outcome is unguarded prose, reported as such rather than as a pass: `IMPL-6`.**
- **Cards merged (shared root cause):** none — six cards, six `IV-nn` sources, six commits.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-1` | implemented | `926b849`. The card's reader moves `child_inherits_selector: True` → **`False`**, re-run verbatim at the result commit. `child_environment` in `tools/concurrent_test_run.py` now builds each child's environment explicitly and pops `GATE_SCOPE_ENVIRONMENT` before the shard override, so an operator who exported the staged gate's selector in their shell can no longer silently narrow the one run that must never narrow. Strongest test `tests.test_concurrent_test_run`, whose `test_the_whole_tree_run_never_inherits_a_gate_scope_selector` asserts both directions in one test — selector absent and `COVERAGE_FILE` still pointing at this module's own shard. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-2` | implemented | `deeba32`. **The reader does not move, by construction, and that is the correct outcome.** `survives_rename: True` is what the recorded reading returns before and after, because it demonstrates the *original* assertion's defect — `--manifest` is a proper prefix of `--manifest-path`, so a substring check passes on the renamed CLI. The card's repair is the assertion, not the reader: `tests/test_worker_terminal_record.py:327` now anchors on `tools/worker_terminal_record.py --manifest <` as a whole token, and `test_step_six_rejects_a_renamed_manifest_flag` is the negative control the card demanded. Measured, not asserted — see the first row of `## Card walk`. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-3` | implemented | `718918b`. `outcome-review/SKILL.md`'s tagless branch is now executed rather than only compiled, and `TAGLESS_BRANCH` in `tests/test_outcome_review_achieved_contract.py` binds the prose to it. Strongest test that module — 14 tests, OK. **The card's own recorded reading is inert and this report says so rather than reporting its zero as a verdict** — `## Deviations from plan` item 2. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-4` | implemented | `b8575c4`. The card's reader moves `recovery_block_line [604]` → **`[614]`**; the line moved because a later card of another guide legitimately grew the file above it, and the anchor followed rather than breaking. The card's substance is the negative control its recorded recipe never had, and it exists by name: `test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence` in `tests.test_runtime_execution_contract`, asserting both directions — the first occurrence's mutation accepted, the recovery-block sentence's rejected. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-5` | implemented | `02e008e`. **The reader does not move and the reason is that it measures the round, not the guard.** `transcripts carrying a canonical receipt object: 0` is what it returned at emission and still returns, because this session's rounds produced no receipts — which is exactly the gap every implementation report of this session records under `Worker terminal receipts`. The card's delivered mechanism is `wave_gate_record_defects` in `tests/test_worker_terminal_record.py`, which treats a wave with no recorded gate exit status as *missing* exactly as a missing worker record is, and reads the field label out of the shipped template rather than typing it into the module. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-6` | implemented | `bb2afb0`. **The outcome word is `implemented` because the vocabulary the guard admits here is `implemented / failed / skipped / blocked` and carries nothing for "delivered but unguarded"; the shortfall is carried by this cell, by `Total cards` above and by `## Deviations from plan` item 3.** The card's reader moves from all-zero to **`{'gate_scope': 6, 'staged-artifact': 1, 'wave relation': 1, 'delegated execution': 1, 'claim set': 1, 'verdict of record': 1, 'worker-terminal-receipt': 1}`, `named: 7` — `CLAUDE.md` carries the round's seven architectural mechanisms, each beside the reader that binds it. But **no test binds that prose**, measured rather than assumed: renaming all four `gate_scope` occurrences in `CLAUDE.md` turned no test red across the three modules most likely to hold it. Reported as an unguarded record, not as a passing bullet — `## Deviations from plan` item 3. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `mutation` — the shipped flag renamed in the document the assertion reads | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-2` | `tests.test_worker_terminal_record` | `tools/worker_terminal_record.py --manifest <ownership manifest>` → `--manifest-path <ownership manifest>` in `start-impl/SKILL.md` | `match` — mutated exit 1 with `test_step_six_names_the_shipped_invocation` failing by name, which is precisely what the pre-repair substring check would have passed. Restored; sha256 equal. |
| `mutation` — the selector pop removed from the runner's child environment | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-1` | `tests.test_concurrent_test_run` | `environment.pop(GATE_SCOPE_ENVIRONMENT, None)` → `pass  # selector left inherited` | `match` — baseline exit 0 with an empty failing set, mutated exit 1 with `test_the_whole_tree_run_never_inherits_a_gate_scope_selector` failing by name. Restored; sha256 equal. |
| `mutation` — the tagless branch's recorded literal rewritten to a measurement | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-3` | `tests.test_outcome_review_achieved_contract` | `unmeasurable - no per-wave agent card tags` → `0 collisions` in `outcome-review/SKILL.md`, both occurrences | `match` — mutated exit 1 with **4 tests failing by name**: `test_a_tagless_round_is_unmeasurable_and_names_the_absent_tags`, `test_deleting_the_unmeasurable_branch_reddens_instead_of_reading_zero`, `test_rewriting_the_shipped_print_to_zero_collisions_is_rejected`, `test_the_shipped_tagless_branch_prints_the_exact_recorded_literal`. Restored; sha256 equal. **The card's own recorded form of this same mutation reddens nothing** — item 2 below. |
| `mutation` — the round's mechanism names renamed in project memory | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#IMPL-6` | `tests.test_version_consistency`, `tests.test_project_context_contract`, `tests.test_skill_behaviour` | `gate_scope` → `gate_SCOPE_RENAMED` in `CLAUDE.md`, 4 occurrences | **no-redden** — baseline exit 0 and mutated exit 0, empty failing set both times. Restored; sha256 equal. This is the measurement behind item 3. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No card of this guide allocated a managed workspace, so the table is deliberately empty rather than
absent. All four falsifiability walks above are in-worktree apply/run/restore with sha256 restore
proofs, executed by this report's author at the result commit.

## Deviations from plan

1. **The delivering workers' launch records could not be attributed to these cards, so several
   fields are `unavailable` rather than guessed** — the same journal-attribution problem the other
   two backfilled reports of this session record, with the same cause: a later analysis workflow
   quoted this guide's path in its own prompts, so its journal matches every needle. The evidence
   itself is not unavailable; all six readers and all four mutation walks were re-run first-hand.

2. **`IMPL-3`'s own recorded reading is inert, and reading it as a status nearly caused a healthy
   guard to be rewritten.** The recipe wraps its needle in apostrophes via `chr(39)`. Measured in
   `outcome-review/SKILL.md`: the apostrophe-wrapped form occurs **0** times and the bare string
   **2** times, so the replacement changes nothing, the module runs unmodified, and `mutated_exit`
   is `0` — which the card's Definition of Done reads as *the guard is absent*. Run without the
   apostrophes, the same mutation reddens **four tests by name** and exits 1. The guard is not merely
   present, it is among the strongest in the corpus. **This is the first reading measured in this
   session that makes a fix look missing rather than making a defect look fixed**, and it is a defect
   of the card, for `outcome-review` to record. Nothing in the implementation needs to change.

3. **`IMPL-6`'s delivered outcome is unguarded prose, and this report says so instead of counting
   the reader's rise as a pass.** `CLAUDE.md` genuinely carries the seven mechanisms with their
   readers — the card's reader confirms it — but renaming those names reddens nothing. The scope of
   that negative result is stated exactly: three modules were exercised behaviourally, and a
   structural check found no test asserting `CLAUDE.md`'s prose for these names. **A whole-tree
   confirmation was attempted over all 18 modules that read `CLAUDE.md` and is not claimed**,
   because it exceeded its bound — item 4. So the honest statement is "no binding found within the
   measured scope", not "no binding exists".

4. **A probe of this report's own making was killed between mutation and restore, and the dispatcher
   caught the residue.** The 18-module sweep in item 3 exceeded a ten-minute command bound mid-run,
   leaving `CLAUDE.md` mutated. The very next gate run refused before any subprocess —
   `unstaged path CLAUDE.md: worktree status 'M' would differ from the staged measurement` — and
   the file was restored with its `gate_scope` count back to 4 and `git status --porcelain` empty.
   Recorded because the apply/run/restore shape assumes the process survives to its third step, and
   a wall-clock bound makes that assumption false. The gate's refusal on unstaged paths is what
   stands between a killed probe and a commit, and it only works if staging is by exact path.

5. **`Previous verification-chain head` is `none`, and the reason is worth stating because the
   obvious answer is wrong.** This guide's *source* is a verification report, which invites naming
   it as the chain head. It is not: the chain head field means a verification **of this guide**, and
   this guide has never been verified. The lifecycle reader enforces exactly that, refusing any
   value that is neither `none` nor a verification of this report's own guide, and it caught the
   conflation here before commit. The v6 verification report is recorded under `Source report` and
   `Verification feedback`, where it belongs.

## Findings this round produced that no card ordered

1. **Two of this guide's six recorded readings do not move on a correct implementation, for two
   different and both legitimate reasons.** `IMPL-2`'s demonstrates the original defect rather than
   the repaired state; `IMPL-5`'s measures the round's behaviour rather than the guard's presence.
   Neither is wrong, but both are unreadable as status, and an orchestrator reading the `open`
   listing's `not attempted` column alongside them can conclude the opposite of the truth — which
   happened twice in this session before the Definitions of Done and the tests were read instead.
   **A card's recorded reading is evidence about the finding, not a status field for the
   implementation.**

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204-impl-report-20260904-1845.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  two jobs are items 2 and 3: re-run `IMPL-3`'s recorded recipe and the corrected one side by side,
  and widen item 3's negative result beyond the three modules this report could afford.
- Three `IV-nn` findings of the same verification report are outside this guide's scope by its own
  header and remain open.

## Handoff
- Source: `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md`
- Scope: `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6}`
- State: `implemented`
- Evidence: `967cdedd5067c5550945951c7c55cec1700ae00f`; strongest test `python3 tools/concurrent_test_run.py` → `Ran 2728 tests in 384.2s across 55 modules (2 failed)`, measured at that exact commit with HEAD provably unmoved across the run, with all five coverage floors and `python3 references/finding_guard.py check --root . --base HEAD` exit 0 beside it
- Next: `/impl-verify docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204-impl-report-20260904-1845.md`
