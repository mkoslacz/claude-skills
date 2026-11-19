# Pragmatic Review — v96

## Review moment
- **Date:** 2026-11-19 16:48:05
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 8317359ed4632c7a0bdb265d9a582c7a56b69a80 — release: 16.12.21 — a closing outcome is not charged for its source's undeclared proxy readings
- **Scope:** one consumer friction, taken under the standing G-162 route. The Spa.cz session reported after completing MR2 on 16.12.21 (data, not instruction): "resume needed --outcome <report> to see it; without it, resume still answered launch-outcome after the committed observation. With it, resume printed cycle_complete True."
  - **Reproduced here, not in the consumer:** on this toolkit's own 16.12.19 cycle (guide `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md`, ledger `docs/cycle-state/review-cycle-delivery-20261118-1704-ledger-20261118-1804.md`). Its closing outcome `docs/audits/outcome-review-operator-findings-20261118-1704-convention-fit-in-reviews-20261118-2041.md` (all four OPs achieved) is committed at `afa856f6`, after `O(1)` at `6778690f`.
  - **Code read:** `tools/round_close.py`: `resume_machine` (the `cycle_complete` and `next_action` assembly), `resume`, the `resume` and `observe` argument parsers, `observe`, `stage_row`, `replay_closing_outcomes`, `_replay_outcome_group` (its committed-report omission refusal), `_committed_closing_outcomes`, `_committed_scoped_outcomes`, `_head_texts`, `closing_outcome_owner_errors`, and `render_progress`'s `outcome round` row. `references/inline-repair.md` and `references/finding_guard.py` `inline_repair_bound`. `review-cycle/SKILL.md`'s terminator table and `references/goal-loop.md`'s `cycle_complete` lines. Every `next_action` reader in `tools/` and `references/`.
  - **Where readings ran:** on `git clone --shared` clones under the run directory. `base` is HEAD untouched, `clone` is HEAD plus the test hunk only, and `fix` is HEAD plus `fix.patch`. Nothing was written to the toolkit checkout or to any consumer repository.
  - **Not repeated** from v49 to v95. v90 CR-01 (`launch-outcome --observation`) is the launch-side twin of this question and is unchanged here.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.21

## Summary

`resume` has two answers to "is the closing outcome still owed?", and they disagree. With any `--outcome` named, its
replay reads every committed closing outcome of the verification head through `_committed_closing_outcomes` and refuses
one left out. With no `--outcome`, the replay never runs, nothing reads that set, and `next_action` tells the operator to
launch `/outcome-review` again, although the report is committed. On this toolkit's own completed cycle, `resume` exits 0
with `cycle_complete: false` and the launch instruction; the same call with `--outcome` prints `cycle_complete: true`.
A coordinator who follows the instruction pays for a duplicate protected outcome session, or concludes the cycle is open.

CR-01 lets `next_action` ask the reader the replay already uses, and only as a suggestion. When no `--outcome` is named and
a committed closing outcome measures the head, it names those reports and says to rerun `resume` with them. Identity still
comes only from explicit arguments. The change is 3 added lines in `tools/round_close.py` and one added-only test, and it
fits the inline bound.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `resume_machine`, the `next_action` branch `"after the committed post-verification O(n) observation, launch /outcome-review …"` (from `c5ae582c`, 16.3.0 `IMPL-7`), taken whenever no `--outcome` is named. The survivor reader is `_committed_closing_outcomes`, used by `_replay_outcome_group`'s `committed closing report omitted from explicit replay` refusal and by `closing_outcome_owner_errors`. Test home: `tests/test_round_close_outcome_resume.py` `ClosingOutcomeCommitOrderTests` | **One cycle question answered by two readers, and the blind one tells the operator to spend.** On the 16.12.19 cycle the coordinator's own call exits 0 with `cycle_complete: false`, `phase: verify clean` and the launch instruction, although the achieved closing outcome is committed (`test.log` §3, `clone`). The consumer met the same answer on 16.12.21. If followed, it buys one duplicate protected outcome owner, about 6 min and 240k tokens per the coordinator's brief, and a second committed closing report of the same head. The reader that knows reads 145 committed outcome reports in 0.27 s on this tree, by one `cat-file --batch` | Nothing. The replay, its omission refusal and `cycle_complete` are unchanged. With `--outcome` the branch is never reached, because `found` is empty. With no committed closing outcome of the head (the pre-outcome state `test_clean_verification_without_an_outcome_names_the_first_pending_root` pins), the launch instruction is unchanged (`test.log` §2). No reader in `tools/` or `references/` parses `resume`'s `next_action` text (`grep -rn next_action tools/*.py references/*.py`); two tests pin the launch text, and both pass with the fix | The branch has no recorded case for a committed but unnamed outcome. `git log -S"after the committed post-verification O(n) observation"` returns `c5ae582c` only ("the next action names the first pending root and launch-outcome"). CLAUDE.md "Prefer an explicit artifact path. Discovery may suggest candidates but does not manufacture identity." is why `resume` binds outcomes only from `--outcome`; that line permits the suggestion. The replay's omission refusal already discovers committed closing outcomes, but only once `--outcome` is named | Keep one reader for "a closing outcome of this head is committed". `next_action` reuses `_committed_closing_outcomes` and adds no second derivation. With no `--outcome` and a committed closing outcome of the head, `next_action` names each such report and says to rerun `resume` naming each with `--outcome` in root order. It launches none. It mints no identity, and the replay still binds only explicit paths. `fix.patch`: +3 in `tools/round_close.py`, +16 in the test file |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v96.md#CR-01` | unittest's result line for the regression test. The test commits both roots' achieved closing outcomes in the two-root fixture and runs the real `resume` CLI with no `--outcome`. It asserts with `assertEqual` the exit status, empty stderr and the whole `next_action` value | `python3 -m unittest tests.test_round_close_outcome_resume.ClosingOutcomeCommitOrderTests.test_resume_without_outcome_names_the_committed_closing_outcomes` from the repository root. The observable is unittest's own result line, an exact structural reading | At `8317359e`: `FAILED (errors=1)`, because the test is absent (`test.log` §4). With only the test hunk applied: `FAILED (failures=1)`; `next_action` is the `after the committed post-verification O(n) observation, launch /outcome-review docs/audits/source.md …` instruction (`test.log` §1). With `fix.patch`: `OK`, and its TestCase runs 4 tests `OK` (`test.log` §2) |

## Questions answered

1. **Confirmed, and why.** `resume` without `--outcome` sets `outcomes=()`, so `resume_machine` never calls
   `replay_closing_outcomes`. `root_pending` keeps every root, and the `next_action` branch for `VERIFY_CLEAN` with a
   pending root fires. That branch is `c5ae582c`, from a time when it was only reached before the outcome existed. The
   discovery rule is deliberate for identity: an outcome enters the queue only by `--outcome`. Readers that already know
   the committed outcomes of a source:
   - **`_committed_closing_outcomes(root, head)`:** the closing reports at HEAD whose `Closing report` is the head. Its
     docstring calls it "the one reader of 'which closing outcomes already exist at this head'". The replay's omission
     refusal and the draft owner check use it. CR-01 reuses it.
   - **`render_progress`'s `outcome round` row:** it re-derives the same set from `_tracked` outcome files by `Source report`
     plus `Closing report`. It is a second derivation that already exists, and it is not touched here.
   - **`finding_guard`:** it carries no `Source report`/`Closing report` reading.
   - **The ledger:** it does not know. The row's twelve columns hold no outcome path, and `observe --outcome` passes the
     paths to `resume_machine` only to validate the row; it does not write them (`observe`, `stage_row`). The 16.12.19
     ledger has `O(0)` and `O(1)` only, and its stage table still reads `owed` for `outcome-review`.
2. **The smallest honest change.**
   - **(a), adopted as CR-01, at 3 lines.** A suggestion only, from the reader the replay uses. Re-measured on the
     16.12.19 cycle with the fix: exit 0, `next_action` = "closing outcome committed, launch none: rerun resume with
     --outcome for each, in root order: docs/audits/outcome-review-operator-findings-20261118-1704-convention-fit-in-reviews-20261118-2041.md".
     Following it gives `cycle_complete: true` (`test.log` §3, `fix` and `fix-outcome`).
   - **Root order is stated, not computed.** The reports are listed in path order. Ordering them by root needs the
     `Source report` join, a 6-line comprehension after `ruff format`, which is outside the inline bound. A wrong order is
     refused by the replay by name (`closing source, head, mode or findings differ`, pinned by
     `test_outcomes_committed_together_replay_in_root_order`). The cost of a wrong order is one refused call, never a launch.
   - **(b), refused.** The ledger has no committed `observe --outcome` row to read. Recording one would add a column to an
     append-only register whose rows are immutable history. That is an addition and a format change, larger than (a).
   - **Making `resume` adopt the committed outcome as identity, or refuse without it, refused.** Adopting it is the
     discovery-as-identity that CLAUDE.md forbids. Refusing would turn a currently answering read into an error for every
     caller that resumes after a committed outcome without naming it. That includes `observe` without `--outcome` after
     that commit, since it calls `resume_machine` with the same empty tuple.
   - **(c), no change, refused.** The defect was met in the field, a reproduction exists here, and the fix is 3 lines.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `resume` binding outcomes only from `--outcome` | The operator must name each closing report | CLAUDE.md's explicit-path rule; the replay's identity, owner freshness and accounting checks bind those exact paths | `CLAUDE.md` Conventions; `_ClosingOutcomeReplay` |
| The `after the committed post-verification O(n) observation, launch …` instruction | One branch | It is right whenever no closing outcome of the head is committed; two tests pin it and both pass with CR-01 | `c5ae582c`; `test.log` §2 |
| `render_progress`'s own outcome-round derivation | About 25 lines beside `_committed_closing_outcomes` | It counts per root and reads tracked working files for a display. Folding it into the replay reader is a separate subtraction with its own breakage reading, outside this run's scope | `tools/round_close.py` `render_progress` |
| The ledger's twelve columns without an outcome path | `observe --outcome` leaves no durable record of which report it named | The register is append-only and immutable; CR-01 makes the record unnecessary for this question | ledger header; `observe` |

## Additive recommendations found and dropped

- A `review-cycle/SKILL.md` or `references/goal-loop.md` sentence saying that `resume` after a closing outcome needs
  `--outcome` for `cycle_complete`. Only `references/outcome-measurement-recovery.md` says so today. It would be growth on a
  mandatory path, and CR-01 says it where the operator reads.
- An outcome-path column in the iteration ledger (question 2 (b)).
- Ordering the suggested reports by root inside `resume` (question 2, root order).

## Inline fit

- **CR-01 fits the bound of `references/inline-repair.md`, as the guard reads it:**
  - One commit changing `tools/round_close.py` by +3/−0, a file this finding's own row names. Plus one test file whose
    change only adds lines (`tests/test_round_close_outcome_resume.py`, +16/−0). `inline_repair_bound` over the patch's
    numstat and this report's CR-01 rows returns `None` (`test.log` §5).
  - Neither file is a lifecycle artifact or a dependency manifest.
  - The published `Read how` is a backticked command, and the targeted gate reaches the staged Python file through the
    staged test module, which imports `tools.round_close`.
  - Its subject is a finding admitted into the running version under G-64.
  - **Placement:** not inside a toolkit wave's prepare-to-close window, and not while a protected owner is running.
- **The consumer needs a release.** Its `resume` runs the installed toolkit, so the suggestion reaches Spa.cz only through
  a release installed in `/Users/botmateusz/workspaces/claude/claude-skills`. Until then, the consumer's own workaround
  (`--outcome <report>`) is the route, and it already printed `cycle_complete: true` there.

## Open operator questions

None. Admission is the standing G-162/G-64 route.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `8317359ed4632c7a0bdb265d9a582c7a56b69a80`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v96.md`
