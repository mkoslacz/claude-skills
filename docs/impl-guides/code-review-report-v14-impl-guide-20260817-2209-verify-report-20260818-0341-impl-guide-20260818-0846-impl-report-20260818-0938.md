# Implementation Report — the implementation report's Git-residue claim, made measured

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md`
- **Source report:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- **Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
- **First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01`
- **Result commit:** `0cd81afcc60de389dd9450cd17248f7b4ca9f550`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code, `Workflow` launch call (per-agent model **and** effort; the Review Cycle `run` directive supplied the multi-agent opt-in), isolated Git worktree, orchestrator integrating by cherry-pick.
- **Reasoning tier applied:** `standard` / `default` → **Sonnet 5**, effort **`xhigh`**, per-agent (not inherited). No degradation, uplift, or escalation.
- **Agent bases:** the agent first read `02e17924ddf07acdeeb2e4a6626334635b62e648`, confirmed a clean tree and ancestry, fast-forwarded to `78657e3a1608741fee369e970cce3fd1f3943d3d`, and reported doing so.
- **Baseline tests:** Python 981
- **Final tests:** Python **985** (+4)
- **Branch coverage (changed files):** N/A — the change is a test module and a `SKILL.md`; no floored source module was touched, and all four floors still pass.
- **Mutation score (changed files):** N/A; non-inertness carried by the in-test mutation-visibility self-probe (`## Probe results`).
- **Managed-probe capacity evidence:** `not applicable` — no managed probe was allocated.
- **Managed-probe owner closeout:** `not applicable`.
- **Source-integrity evidence:** measured on the integrated tree at the result commit rather than asserted: `0` worktrees beyond the primary checkout (`git worktree list | tail -n +2 | wc -l`); `0` `impl-save` tags (`git tag -l 'impl-save/*' | wc -l`); `0` `worktree-wf` branches (`git branch --list 'worktree-wf_*' | wc -l`). `git status --porcelain` empty. No shared or local Git configuration, hooks, or object maintenance modified.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `ok (595 findings, 345 cards, 216 open); compared 574 of 574 artifacts against the base`.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01` | implemented | `0cd81af`; `SourceIntegrityGitResidueInImplementationReportsTests` added in the `ChainHeadInImplementationReportsTests` shape; `start-impl/SKILL.md` demands the three counts and landed at 29,551 B by trimming, no exemption needed |

Fix level: inline (1 occ.).

## What landed

**The template now demands a reading.** `start-impl/SKILL.md`'s `Source-integrity evidence` bullet
requires the three Git-residue counts — worktrees beyond the primary checkout, `impl-save/*` tags,
`worktree-wf_*` branches — as measured numbers each paired with the command that produced it. An
author can no longer satisfy the cell with an assertion, which is exactly how the round-1 report came
to carry a false one.

**The guard derives rather than trusts.** `source_integrity_cell` reads the cell as a *block*, not a
line, because the mandated template itself wraps onto indented continuations. `_measures_category`
requires, per category, both a digit and a backtick-quoted command within an 80-character window of
that category's own keyword — so `0 worktrees` with no command nearby is still unmeasured, which is
the card's own named edge case. `source_integrity_narrates` is true the instant any one of the three
categories lacks that pairing, so a cell measuring two and narrating the third still violates.

**The byte budget was resolved by trimming, not by re-flooring.** The card permitted operator-approved
growth with four recorded justifications; none was needed. The agent found roughly 450 B of unpinned
prose elsewhere in `start-impl/SKILL.md`, verified against every test that reads that file before
touching anything, and landed at **29,551 B** against the 30,000 B target — 449 B of headroom, no
`TARGET_EXEMPTIONS` entry, `tools/skill_payload_budget.py` untouched and exiting 0. This is the
remedy CLAUDE.md ranks first.

**Boundary commit `0864f06`**, with the two-sided proof the card demanded: it is the exact commit that
added the known violator `…-impl-report-20260818-0249.md`, and its parent `3060a44` does not carry
that report at all. The pre-rule floor is the uncomfortable measurement — **11 of 11** tracked
implementation reports carrying the bullet violate the rule today. Every one narrates.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-S1` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01` | `tests/test_report_content_contract.py`, in-test `globals()` swap of the predicate | `source_integrity_narrates` → a never-matching form, restored in `finally` | `python3 -m unittest tests.test_report_content_contract.SourceIntegrityGitResidueInImplementationReportsTests` | match | `test_removing_the_predicate_is_visible_on_the_pre_rule_regression_proof` |

The probe is the in-test mutation-visibility self-probe, run through a fresh `unittest.TestResult()`
with restoration in `finally` — the automated equivalent the card names for a pure-Python subject,
and the same shape `ChainHeadInImplementationReportsTests` already carries.

## Architectural changes

No new mechanism. This is the second instance of the existing report-content contract shape
(`tracked_markdown_records()` subject set, ancestry-gated pre-rule exclusion, floors over the growable
half, literal pins over the frozen half, mutation self-probe), deliberately copied rather than
reinvented.

## Warnings

- **Two guards of this shape now exist and the class is not closed.** This is the fifth cycle on
  "a rule lives in repository prose and no code derives it from the artifact it describes", and the
  second consecutive round to close one *cell* of the implementation-report template. The guide
  records the class-level fix as an open question rather than inventing one mid-cycle: if a sixth
  instance appears, the next round should plan the class, not the cell.
- **11 of 11 existing reports violate the new rule.** They are immutable and correctly frozen into
  the pre-rule corpus; the guard's prospective half is vacuous on the committed tree, exactly as its
  sibling's was, and its first real subject is this round's own two reports the moment they are staged.

## Deviations from plan

- The card's "revert probe is specified with its measured reddened set" bullet is satisfied by the
  in-test mutation self-probe rather than by a file-level revert, and the agent said so explicitly
  rather than letting the difference pass unstated. The guide's own execution plan assigns the
  file-level probe to the integration step.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-impl-report-20260818-0938.md`.

## Handoff
- Source: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md#IMPL-01`
- State: `implemented`
- Evidence: `0cd81afcc60de389dd9450cd17248f7b4ca9f550`; Python `Ran 985 tests`, `OK`; four coverage floors rc 0; `skill_payload_budget.py` rc 0 with `start-impl/SKILL.md` at 29,551 B; guard ok (595 findings, 345 cards, 216 open); Node block green — `timeout 900 npm run test` rc 0 in 99 s, 310 tests / 306 pass / 0 fail
- Next: `/impl-verify docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-impl-report-20260818-0938.md`
