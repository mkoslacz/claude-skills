# Pragmatic Review — v103

## Review moment
- **Date:** 2026-11-22 19:52:10
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 51b90d90f434e6397c1178d512f1d070fd263563 — docs: reserve planned dispatch c30-v102-w1 for wave 1 of docs/impl-guides/pragmatic-review-report-v102-impl-guide-20261121-1200.md
- **Scope:** one consumer failure, taken under the standing G-162 route. The Szallas review-fixes cycle `docs/impl-guides/review-cycle-delivery-20261122-0840.md` ran on 16.12.25 in `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/review-fixes-20261121`.
  - **What happened.** The protected closing outcome `docs/audits/outcome-review-operator-findings-20260806-1620-impl-guide-20260806-1626-verify-report-20260806-2045-impl-guide-20260806-2128-verify-report-20260806-2325-20261122-1648.md` (`2781f9c4`) measured `…-verify-report-20260806-2325.md#IV-11` as `achieved`, next to the target refs `IV-12`, `IV-15`, `IV-17` (class C) and `IV-18` (achieved). An operator `landed` row had closed `IV-11` before the cycle. `round_close.py resume` and `observe --outcome` then refuse with "resume/outcome: measurements must cover exactly the source findings".
  - **Consumer report.** The consumer's summary was treated as claims, and each claim was re-measured.
  - **Code read:** `tools/round_close.py` `_replay_outcome_group`, the `scope is None` exact-cover branch. `references/finding_guard.py` `_inline_repair_trailers` and `INLINE_REPAIR_FORMAT`. `tools/wave_driver.py` `launch_outcome` and its gap trailer reader. `outcome-review/SKILL.md`: Step 1 and `## Out of scope, and said out loud`. `references/inline-repair.md`. `references/prototype-delivery-phase-machine.md`: `## Target lineage and open-set ledger` and `## Outcome queue`. Reports v36, v53 and v94 to v102, the toolkit's own outcome `docs/audits/outcome-review-pragmatic-review-report-v22-20261028-0727.md`, and `CHANGELOG.md` (16.12.4).
  - **Consumer, read only:** `git log` and `git show` on the worktree, then one sparse `git clone --shared` copy (`docs/` only), `consumer`, at `1ab05ce7`. In that clone only, the branch `v103-probe-excluded` carries two probe commits. No consumer file was written.
  - **Where readings ran:** toolkit clone `toolkit` at `51b90d90` with `fix.patch` applied. Run 1 restores `outcome-review/SKILL.md` to HEAD. Fixtures are the suite's own temporary directories, which their cleanup removes. `fix.patch` also applies cleanly on the checkout's current HEAD, `fc4d3dad`.
  - **Not repeated:** v53 `CR-01` settled the root's own inline-landed re-read (16.12.4). v36 `CR-01` settled a `landed` row whose source is not queued.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.25

## Summary

Two sources of truth define what a closing outcome measures, and they disagree. The replay's exact-cover check admits the
source's target-lineage refs plus the root's own `Inline-repair:` trailer refs, and v53 left it exact on purpose. The
`outcome-review` skill has no closing qualification on its `landed` exception, so it tells the owner to re-read every
`landed` row of the source. That includes a row an operator committed a month before the cycle. The skill is the wrong side.
The phase reference says success covers the target lineage and never unrelated backlog. This toolkit's own v22 closing
outcome already excluded exactly such a row, as "outside this cycle's target lineage". The reader also stays right for a
second reason. If it admitted that row, a non-`achieved` re-read would open an effect branch outside the lineage. The
subtraction is to condition the sentence: a byte-neutral +3/−3 edit of `outcome-review/SKILL.md`. It fits
`references/inline-repair.md`'s bound. The consumer's committed outcome is immutable, so its cycle stays closed by
its own operator decision `D-20` (`bc0ffdd9`) on the current release and after the fix.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `outcome-review/SKILL.md`, `## Out of scope, and said out loud`, the bullet beginning "**A finding closed by an operator `rejected` decision row.**". Its sentence "A `landed` row is **not** excluded … When the row closes an inline repair (`references/inline-repair.md`), it is re-read the same way." has no closing qualification. The replay that contradicts it is `tools/round_close.py` `_replay_outcome_group`, `matches = required <= measured_refs <= admitted`. Test home: `tests/test_round_close_outcome_resume.py` | **A cycle whose root holds a `landed` row from before the cycle cannot reach `cycle_complete` once the owner follows the skill.** At `1ab05ce7`, `resume --guide …-impl-guide-20261122-1230.md --verification …-1230-verify-report-20261122-1355.md --ledger <abs ledger> --outcome <the 2781f9c4 report>` exits 1, `round close blocked: resume/outcome: measurements must cover exactly the source findings` (`test.log` §3a, 169 s). Three readings place `IV-11` outside the admitted set. (1) Its closure is the operator row in `docs/audits/operator-decisions-20261027-0931-landed-and-rejected.md` (`937ce645`, 2026-10-27), whose delivery commit `37629445` dates from 2026-08-07. (2) `guard._inline_repair_trailers`, over the same `git log` the replay runs from `2781f9c4`, returns `0 {}` (§3c). (3) `git grep '2325.md#IV-11' 1ab05ce7 -- 'docs/*20261122*'` lists only the outcome report, so no artifact of this cycle names it (§3d). The same report with only its `IV-11` Measurements row removed (probe commit `319c439b`) passes the exact-cover check and stops at the next ordinary input, the missing `--outcome-accounting` for `EFF-01` to `EFF-03` (§3b). The fixture `LandedBeforeCycleFixture` reproduces both sides. Re-reading its pre-cycle `landed` `OP-02` is refused, and excluding it reads `exit 0`, `cycle_complete True` (§2, control). The cost: one blocked cycle closed by operator decision (consumer `D-20`), plus a protected outcome session that measured a ref the replay cannot consume. The toolkit's own v22 outcome avoided the same wall only because its owner improvised the exclusion | **Nothing the replay or the `landed` contract relies on.** (1) A `landed` row of a target-lineage finding is still re-read, and the replay still requires it, since `required` is the source's whole lineage. (2) The root's own inline-repair rows are still re-read (v53 `CR-01`, 16.12.4), and `admitted` is unchanged. (3) A non-closing run has no closing replay, and its sentence keeps "A `landed` row is **not** excluded". (4) The `Read how` and `Value at decision` cells keep a consumer for every row a cycle owns, which is the structural job `5a5adbfa` gave them. No code changes: `tools/round_close.py` is byte-identical under `fix.patch`. Readers of the skill text that ran with the fix: `tests.test_outcome_review_achieved_contract` (27 OK), `tests.test_artifact_roots` (3 OK), `InlineLandedReReadTests` (2 OK), `LandedRowClosingOutcomeTests` (1 OK). The file is byte-neutral (41,157 → 41,157 B), so no context-budget figure moves | `5a5adbfa` (2026-08-12) wrote "A `landed` row is **not** excluded", together with the decision word. The closing replay's exact cover came later (`1bd87c5e`, 2026-10-02), so that sentence never weighed a closing outcome. `744cbdc8` (2026-10-30, `[IMPL-1]`) added the inline-repair clause. v53 `CR-01` kept the exactness on purpose: "a measured ref outside lineage that no trailer names is still refused" (its subtests 2 and 3, still green). `references/prototype-delivery-phase-machine.md` says "Everything else stays legacy integrity evidence", and `review-cycle/SKILL.md` says "Success covers target lineage, never unrelated backlog". The toolkit's v22 closing outcome (`33e83977`) excluded `pragmatic-review-report-v22.md#CR-18`, closed `landed` by G-115 before the package, as "outside this cycle's target lineage", citing this same refusal. No record asks a closing outcome to re-read a `landed` row from outside the cycle | **Make the re-read conditional at closing, in the skill.** The replay stays the survivor (`fix.patch`: `outcome-review/SKILL.md` +3/−3, byte-neutral). The three lines become: "cells are re-read here exactly like an `## Expected effects` row, and that makes them structural. At closing, re-read only the row of a target-lineage finding or of this root's own inline repair (`references/inline-repair.md`); exclude any other `landed` row as outside this cycle's lineage." The test file only adds lines (+76/−0): the fixture `LandedBeforeCycleFixture`, and `LandedOutsideLineageClosingTests` with two methods. The first, behavioural, pins the replay's refusal of a pre-cycle `landed` re-read. The second, declared `PROSE_CONTRACT_SUBJECT`, pins the conditioned sentence. **Rejected:** (a) Widening the reader's `admitted` to every `landed` row of the source. That needs a decision derivation per outcome (v53 rejected the same option on cost). It also lets a non-`achieved` re-read open an `EFF-nn` branch on a ref outside the lineage, which is scope growth that the phase reference forbids. Its only gain is the one consumer cycle, which `D-20` has already closed. (b) Leaving the text and relying on owners to improvise. Of two closing outcomes that met the case, one did (v22) and one did not (`2781f9c4`) |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v103.md#CR-01` | whether the `landed` exception in `outcome-review/SKILL.md` excludes, at closing, a row outside the cycle's lineage | `grep -c -F "row as outside this cycle's lineage" outcome-review/SKILL.md` from the repository root. proxy: the one clause the conditioned sentence writes, on a single physical line, naming the closing exclusion; negative control: the same command over `review-cycle/SKILL.md` → `0` | `0` at `51b90d90`. With `fix.patch`: `1`. The executable pin `python3 -m unittest tests.test_round_close_outcome_resume.LandedOutsideLineageClosingTests.test_the_skill_excludes_that_row_at_closing` read `FAILED (failures=1)` without the skill hunk (`test.log` Run 1) and `OK` with it (Run 2) |

## Questions answered

1. **Reproduction and which side is wrong.**
   - **Fixture (`test.log` Runs 1 and 2, control).** `LandedBeforeCycleFixture` lands `source.md#OP-02` by a committed operator row before the package, so it is outside the lineage. A closing outcome that re-reads it is refused with the consumer's exact stderr line. The same history without that row reads `exit 0` and `cycle_complete True`.
   - **Consumer (§3).** The stock refusal reproduces at `1ab05ce7`. Removing only the `IV-11` row clears the exact-cover check (§3b).
   - **Which side.** The skill text is wrong and the reader is right, as the Summary and CR-01 argue. `IV-11` is not an inline-landed ref of the root. No `Inline-repair:` trailer is reachable (§3c), and its delivery commit is an ordinary `[IMPL-48]` commit from 2026-08-07. It is an operator `landed` row committed before the cycle, in an operator-decisions report, and it closes a finding of the root that this cycle's guides never cite.
   - **Reader reused.** The fix keeps using `guard._inline_repair_trailers`, the reader 16.12.4 already uses, unchanged. The skill now names the same two admitted classes, the target lineage and the root's own inline repair.
2. **Smallest change, price, inline fit, consumer route.**
   - **Change.** CR-01 is +3/−3 in one byte-neutral file, plus one test file that only adds lines. There are no code changes.
   - **Inline fit.** See `## Inline fit`.
   - **Consumer route.** Nothing changes for the consumer on either release; see `recovery.md`. The committed outcome `2781f9c4` is immutable and keeps measuring `IV-11`, and the replay is unchanged, so `resume` refuses it before and after the fix. Operator decision `D-20` (`bc0ffdd9`) already closes the cycle record at O(3). Their next cycle's closing outcome excludes such a row once 16.12.26 installs.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The closing exact-cover check (`required <= measured_refs <= admitted`) | One set comparison and one `git log` per closing outcome | It is the survivor. It keeps a closing outcome from dropping a lineage ref, and from opening effect work on a ref outside the cycle. v53 deliberately left it exact | `docs/audits/pragmatic-review-report-v53.md#CR-01`; `InlineLandedReReadTests` and the new behavioural test |
| The general `landed` re-read ("A `landed` row is **not** excluded") | Outcome sessions spend time on `landed` rows | It is what makes a `landed` row's tail cells structural (`5a5adbfa`, CLAUDE.md Lifecycle). CR-01 conditions it only at closing, for rows outside the cycle | `5a5adbfa` |
| The consumer's committed outcome `2781f9c4` and its `IV-11` row | One cycle closed by a decision instead of a derivation | Committed lifecycle artifacts are immutable: refused outright | `finding_guard.py check`; `references/review-lifecycle.md` |

## Additive recommendations found and dropped

- An explicit Step 1 exclusion for a *non-`landed`* finding of the root that another guide's verification closed outside the chain. The consumer's owner named this one "closed outside the supplied closing chain" for `IV-01`, `IV-04`, `IV-05`, `IV-06`, `IV-08` and `IV-09`. Step 1, item 4 ("fold the exact verification chain") already carries it, and no refusal is on record. It would be an addition.
- A `launch-outcome` payload field listing the lineage refs to measure. That is a new handoff surface, and the conditioned sentence is enough for the owner.
- A `resume` hint that names the offending measured ref in the exact-cover refusal. That is an addition, and the message is pinned byte-for-byte by v53's subtests.

## Inline fit

- **CR-01 fits `references/inline-repair.md`'s bound.** It is one commit. The one changed non-test file, `outcome-review/SKILL.md`, which the Findings row names, has 3 added and 3 removed lines. The one test file, `tests/test_round_close_outcome_resume.py`, only adds lines (+76/−0). There is nothing else: no lifecycle artifact and no dependency manifest. The published `Read how` is an executable command.
- **Subject.** It enters the running version (16.12.26) under G-64 through `add-to-cycle`, so no extra release is needed.
- **Mandatory-path bytes.** The edit is byte-neutral (41,157 B before and after), so no context figure moves and no two-pass re-record is owed.
- **Placement.** The 16.12.26 wave is integrating in the checkout (`173c9e36`, `d54e459f`, `fc4d3dad` past the reviewed commit). Commit CR-01 after that guide's verification commits. It must not land between the wave's prepare and close, or while a protected verifier or outcome owner runs.
- **Closing pass.** Then one closing-outcome pass re-reads it, under the **Independence** clause.

## Open operator questions

none

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `51b90d90f434e6397c1178d512f1d070fd263563`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v103.md`
