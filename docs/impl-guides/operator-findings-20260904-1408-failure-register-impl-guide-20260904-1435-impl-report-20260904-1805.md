*plumbrule v12.0.1*

# Implementation Report — the register the classification lens reads

**Delivery round:** `none` — see `Goal doc` below; this guide declares no Goal package
**Source:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md`
- **Source report:** `docs/audits/operator-findings-20260904-1408-failure-register.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc' docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md` returns nothing and no `review-cycle-delivery` document names this lineage.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#{IMPL-1}` — 1 ref, matching `## Card results` row for row.
- **Worker terminal receipts:** `blocked — no canonical worker-terminal-receipt-v1 was produced for this worker.` `tools/worker_terminal_record.py` was not invoked on the wave this card ran in. Recorded as a defect rather than as evidence, the same gap the concurrent `merged-review-v7` report carries.
- **Ownership result:** one worker, one worktree (`.claude/worktrees/wf_439950bb-fc3-2`), four declared files and four changed — `references/continuous-mode.md`, `session-learnings/SKILL.md`, `tests/test_continuous_mode_contract.py`, `tests/test_session_learnings_invocation_contract.py`. It ran **concurrently with `merged-review-v7#IMPL-4`** in the same workflow, on a file set proved disjoint before launch: the two sets share no path, and neither of this card's two prose files is on any skill's mandatory path (`invocation_files` membership empty for all 30 skills at launch time), so neither could move a context-budget value the sibling was re-recording. Integration was one cherry-pick, no conflict.
- **Installation:** `not applicable` — no skill directory was added, renamed or removed by this card.
- **Result commit:** `804ad0cd39320b41ff3576ad0b21bfde5f651fba`, proved with `git cat-file -e 804ad0cd39320b41ff3576ad0b21bfde5f651fba^{commit}` (exit 0). The card's own delivery commit is `8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4`; the result commit is the round's gated head, of which it is an ancestor.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code, harness `Workflow` tool, one launched worker. Workspace mode: **isolated workspace** — a detached git worktree under `.claude/worktrees/wf_439950bb-fc3-2`, committing its own work, cherry-picked by the orchestrator.
- **Reasoning tier applied:** the guide's execution plan asks `standard`; the launch call carried `model: claude-sonnet-5`, `effort: xhigh`, which are the explicit arguments of the orchestrator's own `Workflow` call rather than an inherited setting. Profile `default`. Degradations: none. Off-table cards: none.
- **Agent bases:** `4413076`, the head after `merged-review-v7` wave 3, which is the precondition this guide states in its own `## This guide is not executable yet` section. It resolves under `git cat-file -e`. The worker reported a clean worktree at that base.
- **Routing receipt:** task class `implementation`, one card, route `card tier` `standard`, authority `advisory`, capability `general implementation plus this repository's Python and Markdown toolkit`. Actual call: one harness `Workflow` agent call at `claude-sonnet-5` / `xhigh`. Expected base and started HEAD both `4413076`. Workspace: isolated worktree. Execution owner: the launched worker; **verdict owner is the independent `/impl-verify` that follows this report**. Sources/assertions/seeded defects/open set: 1 exact source ref; 0 defects seeded outside the card's own falsifiability walk; the open set at the result commit is **160**, re-measured with `python3 references/finding_guard.py check --root . --base HEAD`, exit 0. Fallback/escalation: none.
- **Cost vector:** tokens — the workflow this card ran in reported **1,119,557** subagent tokens across its two agents; the per-agent split is `unavailable`, because the harness reports a workflow total rather than a per-agent one. Money — `unavailable`. Wall clock: the workflow ran 3,727,838 ms end to end for both agents; this card's own share is `unavailable` for the same reason, though its commit `8a6782a` is dated `2026-09-04T16:06:28+02:00` against a launch at about 15:20. Coordination: 1 workflow launch shared with one other card, 1 agent launch for this card, 1 cherry-pick, 0 retries for this agent. Prompt/context bytes shipped to this worker: **13,128 B**, the size of the workflow script carrying both briefs (`wc -c` on it); the per-brief split is `unavailable` because the two briefs share one file.
- **Baseline tests:** **admitted from the guide's own recorded baseline, without a re-run**, both conditions checked. Recorded baseline: `Ran 2506 tests in 333.4s across 51 modules (2 failed)`, command `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measurement commit `8528e24c9442c741b95e441cfbc0e20930bab222`. Condition 1 — the exact command equals this invocation's whole-tree command: it does, and the guide's `Full lane` cell records it. Condition 2 — the measurement commit is reachable from the starting HEAD: `git merge-base --is-ancestor 8528e24… 4413076` exits 0. Both hold; no mismatch class is owed. The guide records that this baseline is well behind its base and is not a claim about it.
- **Final tests:** `Ran 2728 tests in 350.0s across 55 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node v22.22.3, measured at `804ad0cd39320b41ff3576ad0b21bfde5f651fba`, which **is** the declared result commit. A red reading is admissible and this one is red: the two failing modules are `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed artifacts, both operator-reserved, **neither touched by this card**. No baseline was widened or created for either.
- **Branch coverage (changed files):** `not applicable as a delta` — this card changed no Python source under a floor's include path; its two `.py` files are test modules. All five published floors nonetheless exit 0 on the combined dataset at the result commit. Exact percentages are `unavailable`: the gate run recorded exit status rather than percentage, and re-deriving them would need a second full combined run, which the once-per-artifact rule forbids on an unchanged tree.
- **Mutation score (changed files):** `N/A` as a tool score — this repository runs no mutation-testing tool. The card's falsifiability evidence is the two applied-and-restored walks in `## Card walk`, each with a sha256 restore proof.
- **Managed-probe capacity evidence:** `not applicable` — this card allocated no managed workspace.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated.
- **Source-integrity evidence:** every figure is a command and its output, taken at the result commit. `git worktree list | wc -l` → **14**, one of them the primary checkout, so worktrees beyond it → **13**. `git tag -l 'impl-save/*' | wc -l` → **2**. `git branch --list 'worktree-wf_*' | wc -l` → **70**. `git status --porcelain` → **empty**. Limits stated: the 13 include one foreign worktree and this session's retained `wf_*` trees; the 2 tags predate this round; the 70 branches are retained rather than deleted, which is why this card's worker SHA still resolves. **Before/after pairs are `unavailable`** — no pre-card reading of the three counts was taken, so only the after-side is measured and no delta is claimed. No Git configuration, ref or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, with `"managed_path_count": 0`, `"managed_registered_count": 0`, `"logical_bytes": 0`, `"allocated_bytes": 0`, `"rows": []`, `"violations": []`.
- **Total cards:** 1 attempted | ✅ 1 implemented | ❌ 0 | ⏸️ 0 | 0 with an unmet DoD bullet.
- **Cards merged (shared root cause):** none — one card.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` | implemented | `8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4`. Strongest test the two declared modules together — `python3 -m unittest tests.test_continuous_mode_contract tests.test_session_learnings_invocation_contract` → **62 tests, OK** (34 and 28 individually, both OK). Beside it `finding_guard.py check` exit 0, `ruff format --check` exit 0 over 198 files, `ruff check` exit 0, `mypy` exit 0 over 18 source files. The failure register was added as a fourth row of the durable-state table `merged-review-v7#IMPL-3` had deliberately left open, with all four entry fields named, and the data-never-a-gate and empty-on-clean properties carried by that table's own generic rules 4 and 5 rather than by new per-record prose — the established convention, activated by the row's `no` in `Read back by the loop`. Two mutations applied to the live files and restored with sha256 equality. **The card's own recorded reading is not what decides this outcome; see `## Deviations from plan` item 1.** |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `mutation` — the register row removed from the durable-state table | `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` | `tests.test_continuous_mode_contract` | the `\| failure register \|` row deleted from `references/continuous-mode.md` (405-byte diff, confirmed not a no-op before running) | `match` — `FailureRegisterRecordTests` failed entirely, 7 failures plus 2 errors, all 9 of its tests, and **no other test of the 34 was affected**. Restored; sha256 matched the pre-mutation backup. |
| `mutation` — the lens loses its citation of the register | `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` | `tests.test_session_learnings_invocation_contract` | `The register is the source; bounded` replaced with a non-matching phrase in `session-learnings/SKILL.md` (confirmed not a no-op) | `match` — `RegisterAsClassificationInputTests` failed, 2 of 2, and **no other test of the 28 was affected**. Restored; sha256 matched. |
| `mutation` — the row's read-back flag flipped | `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#IMPL-1` | `tests.test_continuous_mode_contract` | `Read back by the loop` flipped from `no` to `yes` | `match` — `test_flipping_read_back_to_yes_is_caught` fails, which is what binds the data-never-a-gate property to the row rather than to prose |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

This card allocated no managed workspace, so the table is deliberately empty rather than absent. Its
falsifiability evidence is the in-worktree apply/run/restore walks in `## Card walk`, each with a
sha256 restore proof taken by the worker that ran it.

## Deviations from plan

1. **The card's recorded reading was already satisfied before this card did any work, and the worker
   measured that rather than passing on it.** The guide records the reading returning `0` at base
   `707cd52` — true, because at that commit neither dependency file existed. But this card's
   *actual* executing base is after `merged-review-v7` wave 3, which the guide itself requires, and
   at that base `session-learnings/SKILL.md` already carried a generic phrase added by
   `merged-review-v7#IMPL-7` — "a run's own durable failure register" — which satisfies the regex on
   its own. So the reading was **1 before this card touched anything**, and is 2 after. The DoD
   bullet's "at least 1" threshold was met at the base independently of whether
   `references/continuous-mode.md` carries a register at all, and the worker confirmed it directly:
   mutating away the whole `references/continuous-mode.md` row drops the count only from 2 to 1,
   still clearing the bar. **The reading cannot distinguish this card's contribution existing from
   it being deleted.** DoD bullets 2 to 4 and the byte-restored mutations are the real evidence,
   exactly as the card's own `Reading at guide time` note anticipated in writing. For
   `outcome-review`.

2. **The data-never-a-gate and empty-on-clean properties are carried by the table's generic rules,
   not by per-record prose.** The card's step 3 and step 4 ask for both to be stated. The worker
   satisfied them through the durable-state table's own rules 4 and 5, which apply to every record
   and are activated for this one by its `no` in `Read back by the loop`. That is the convention
   `merged-review-v7#IMPL-3` established one wave earlier, and a verifier should read it there
   rather than looking for two new sentences.

## Findings this round produced that no card ordered

1. **A generic sentence written in anticipation of a future artifact can satisfy that artifact's own
   acceptance reading before the artifact exists.** `merged-review-v7#IMPL-7` added "a run's own
   durable failure register" to describe a register that did not yet exist, which is good prose and
   a real defect in the acceptance path: it silently pre-satisfied the successor card's threshold.
   This is the fourth reading in this round measured to be blind to the thing it names, and the
   first where the blindness came from a **sibling card's honest prose** rather than from a glob or
   a proxy.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  job is `## Deviations from plan` item 1: re-run the card's reading with the
  `references/continuous-mode.md` row removed and confirm it still clears the DoD threshold, rather
  than taking this report's word for it.
- `docs/audits/operator-findings-20260904-1408-failure-register.md#OP-01` is this guide's only
  source finding and its whole scope; nothing of it is deferred.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md`
- Scope: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md#{IMPL-1}`
- State: `implemented`
- Evidence: `804ad0cd39320b41ff3576ad0b21bfde5f651fba`; strongest test `python3 tools/concurrent_test_run.py` → `Ran 2728 tests in 350.0s across 55 modules (2 failed)`, measured at that exact commit, with all five coverage floors and `python3 references/finding_guard.py check --root . --base HEAD` exit 0 beside it
- Next: `/impl-verify docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805.md`
