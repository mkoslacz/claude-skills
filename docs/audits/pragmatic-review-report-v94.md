# Pragmatic Review — v94

## Review moment
- **Date:** 2026-11-19 08:25:43
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** b3f95645ff1086796abbec8b3744ece1b96c254c — docs: G-261, G-262 — G-260 ratified; v93 CR-01 closed without a closing outcome
- **Scope:** ten delivery gaps from one consumer report, taken under the standing G-162 route. The report came from the Spa.cz mobile API session (`spa-mrs-comment-fixes`, cycles MR1 to MR4, toolkit 16.12.18 to 16.12.19).
  - **Subject 1 (blocking):** the MR2 second-review cycle (`review-cycle-direct-change-20261118-1715`, repository `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp`, branch `spa-mobile-api-mr2-review2` at `b1dab7cd66`) stopped before its closing outcome. Its round-3 verification `…-iv-impl-guide-20261119-0234-verify-report-20261119-0306.md` declares `**Source reports:**` as its IV guide's Source, the round-2 verification `…-impl-guide-20261118-1725-verify-report-20261119-0225.md`. It does not declare the Goal root. `round_close.py resume` refuses it, so O(3) cannot be observed.
  - **Subjects 2 to 10:** the other gaps, triaged in question 2.
  - **Code read:** `tools/round_close.py` `_guide_links`, `_guide_segments`, `_replan_predecessor`, `_target_iv_replan`, `_attempt_report`, `superseded_report`, `correct_head` and the `preflight` CLI. `tools/report_preflight.py` `source_errors` and `draft`. `tools/wave_driver.py` `launch_verify`, `launch_outcome`, `_ensure_verify_target`, `_validate_outcome_observation`, the `close_round` stage step and the non-final handover. `tools/probe_runner.py` `_checkout_script_refusal` and `ALLOWED_COMMAND_NAMES`. `tools/round_evidence.py` collect ownership. `tools/review_evidence.py` `build`. `tools/report_kit.py` required readings. `tools/claude_models.py` `refresh`. `tools/evidence_retention.py` `state_files` and `_mark_closed`. `impl-verify/SKILL.md` template. Also `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md` and v93.
  - **Consumer, read only:** read-only `git log`/`git show` of the branch. The `spacz_web_corp-mr2-review2-20261118`, `-mr4-review2-20261119`, `-mr4-review-20261114`, `-mr2-review-20261113`, `-mr1-review-20261113` and `-mobile-api-20261109` evidence runs, which hold the round-3 launch, the verifier scratch, every `close-round-*.json`, every refused `launch-verify` and the handovers. The verifier's native record (`agent-aaa219f3a76aa5586.jsonl`) was grepped only for its preflight command line and its template excerpt.
  - **Where readings ran:** on `git clone --shared` clones under the run directory: `toolkit` at HEAD for the installed probes, `fix` for the patch, and `consumer`, a sparse (`docs/`) clone of the consumer branch at `b1dab7cd66`. Probe commits went into that clone only and were reset afterwards. Nothing was written to the toolkit checkout, the consumer repository or its evidence.
  - **Not repeated** from v49 to v93: the collect ownership overlap (v91, 16.12.17), the refresh wait message (v65, 16.12.6), retain transcript binding, and evidence-retention close.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.19

## Summary

Subject 1 is a real toolkit refusal, and there is no way around it on 16.12.19. The verifier chose the field's value
itself. It ran its own `round_close.py preflight --role verification --source-report <IV guide's Source>`, and preflight
checks the tuple only against the one its caller supplies. `resume` then accepts only the Goal roots, or a guide's own
Source when the guide is an EFF replan. That exception was added on 2026-10-07 for the same failure on an EFF guide
(`…-20261007-1035-eff-report-source-reports.md`). It excluded IV replans only by scope; no failure was recorded against
them. The phase contract already counts an IV replan's own Source as its source reports
(`_target_iv_replan`: `source_reports=frozenset({segment.source_head})`).

CR-01 removes that exclusion. It is one condition, +3/−3 lines, and it fits the inline bound. On the consumer clone, O(3),
`resume` (`verify clean`) and the launch-outcome ledger check all pass with it. Every route that avoids a toolkit change
refuses (`recovery.md`).

Of subjects 2 to 10, one more is a measured defect. CR-02: close-round's stage step exits 128 when a writer has
`git rm`'d a path. This happened in 2 of the consumer's cycles. The fix is +11/−1, which is outside the inline bound.
Every other subject is consumer use of a route that already exists, a priced design choice, or a coordinator-owned file.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_close.py` `_guide_segments`, the `effect_source=(() if predecessor is None or predecessor[3] is None else (canonical_ref(predecessor[3]),))` argument to `_guide_links`, and that function's docstring. Test home: `tests/test_round_close_2.py` `RoundCloseReplanResumeTests` | **A stopped cycle with no installed way out.** The MR2 cycle has every card verified and `finding_guard.py open` empty. It cannot record O(3), launch its closing outcome, or reach `cycle_complete`. Consumer clone at `b1dab7cd66` on 16.12.19: `observe` exit 1 with `round close blocked: resume: report Source reports differ from Goal roots`; `launch-outcome` `WAVE_DRIVER_OUTCOME: latest O(2) has a non-empty exact target subset` (`test.log` §4). A successor verification naming the Goal roots is refused either chained (`implementation guide or feedback differs from verification`) or unchained (`no unique committed verification-chain head`) (§8). Nothing supersedes a verification report. The same misreading already cost one toolkit round on 2026-10-07 (Asystent EFF-01) | Nothing the code relies on. An EFF replan's acceptance is unchanged, because `predecessor[3] or predecessor[0]` is still its outcome. A First guide still has no own-Source form (`predecessor is None`). A foreign tuple still refuses. Kept green with the fix: `test_effect_guide_reports_accept_their_own_source_or_the_goal_roots`, `…_refuse_every_other_source_reports`, `test_first_guide_reports_cannot_declare_an_effect_source`, `test_public_resume_follows_the_replan_and_keeps_cost_and_bound`, `test_admission_only_resume_publicly_admits_the_replan_s_first_attempt`, plus ruff and mypy (§3, §9). Other readers of a report's `Source reports` (`reader_adjudications`, the measurement-adjudication fallback in `round_evidence`) resolve a source ref against it. For an IV replan, the IV lives in the named verification, so the own-Source form resolves there | `911ea0b2`, from `operator-findings-20261007-1035-eff-report-source-reports.md#OP-01`. It added `effect_source` for EFF guides with "that form on a non-EFF guide stays refused". The same report's E-03 notes that `_target_iv_replan` "already treats a replan guide's source head as its source reports". No IV-replan failure is recorded behind the exclusion. Searched `git log -S effect_source`, `docs/audits`, `CHANGELOG.md` and v49 to v93 | **Drop the `or predecessor[3] is None` exclusion.** Every replan guide's reports may then name the guide's own Source. `fix.patch`: `tools/round_close.py` +3/−3. Two lines are the argument, `if predecessor is None else (canonical_ref(predecessor[3] or predecessor[0]),)`; one is the docstring. `tests/test_round_close_2.py` +34 adds lines only, with `test_a_target_iv_replan_report_may_name_its_guide_s_own_source`. It checks three declared tuples with one `assertEqual`: own Source exit 0, Goal roots exit 0, and the First guide's head exit 1 with the refusal. No new reader, flag or refusal |
| CR-02 | 2 | ⚠️ med. | `tools/wave_driver.py` `close_round`, the per-agent stage step `log.command(name, ["git", "add", "-A", "--", *paths], cwd=worktree)`. Test home: `tests/test_wave_driver_2.py` `CloseRoundTests` | **One failed close-round and a hand repair, each time a writer runs `git rm`.** `git add -A -- <path>` exits 128 with `fatal: pathspec '<path>' did not match any files` on a deletion that is already staged. Tried `:(glob)`, `:(literal)` and `--ignore-errors`: all exit 128 (git 2.50.1). Measured twice: `spacz_web_corp-mr2-review2-20261118/round-1/…/close-round-1-run-2.json` (`HotelTaxGet.php`) and `spacz_web_corp-mr4-review2-20261119/round-1/…/close-round-1-run-1.json` (`Admission.php`). Both failed at `stage-agent-1`, and the next run passed after the coordinator's repair | Nothing. A path is skipped only when it is neither in the index nor on disk, which is exactly the already-staged deletion. The commit step still passes it as a `--path`, and the staged set already holds it. An unstaged deletion is still in the index, so it is still staged. If every path is already staged, the step records `ok` and never runs a bare `git add -A --`. Kept green: `test_close_round_runs_its_steps_in_order_and_stops_at_the_first_failure`, `test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked`, plus ruff and mypy (§7, §9) | The line arrived with close-round (`4a80224b`, 2026-10-13). No record says a writer must not stage. Searched `git log -S'"add", "-A", "--"'`, `docs/audits`, `CHANGELOG.md` and v49 to v93 for `did not match any files` and `staged deletion` | **Remove the exit-128 failure.** Stop handing `git add` the deletions the writer already staged. `fix.patch`: `tools/wave_driver.py` +11/−1, which is one `ls-files -z` read, a filter, and an `ok` record when nothing is left to stage. `tests/test_wave_driver_2.py` +22 adds lines only, with `test_a_deletion_the_writer_already_staged_does_not_fail_the_stage_step`. That test runs `git rm` in worktree A, closes the round, and compares exit, status, failed step and the writer commit's `D  src/a.py` with one `assertEqual` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v94.md#CR-01` | unittest's result line for the regression test. The test commits three variants of a direct target-IV replan's verification (`build_replan_history`) and runs public `resume` on each | `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_target_iv_replan_report_may_name_its_guide_s_own_source` from the repository root. The observable is unittest's own result line, an exact structural reading | At `b3f95645`: `FAILED (errors=1)`, because the test is absent. With only `fix.patch`'s test hunk: `FAILED (failures=1)`, where the own-Source variant reads `(1, 'round close blocked: resume: report Source reports differ from Goal roots\n')` against the expected `(0, '')`. With all of `fix.patch`: `OK` (`test.log` §1, §2, §10) |
| `docs/audits/pragmatic-review-report-v94.md#CR-02` | unittest's result line for the regression test. The test runs `git rm` on a produced path in writer worktree A, then runs `close-round 1 run-1` | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_a_deletion_the_writer_already_staged_does_not_fail_the_stage_step` from the repository root. The observable is unittest's own result line, an exact structural reading | At `b3f95645`: `FAILED (errors=1)`, because the test is absent. With only the test hunk: `FAILED (failures=1)`, reading `(1, 'failed', 'stage-agent-1', 'M  execution.md')` against `(0, 'ok', None, 'D  src/a.py')`. With all of `fix.patch`: `OK` (`test.log` §5, §6, §10) |

## Questions answered

1. **Subject 1: reproduced and traced. Recovery is CR-01, and there is none on 16.12.19.**
   - **Where the value comes from: the verifier's own choice, which preflight accepted.**
     - `launch-verify` puts no `Source reports` in the payload. Its source tuple is `[guide, implementation report,
       *guide_source_paths(guide)]`, so for an IV guide the third member is the predecessor verification `…-0225`.
       For a First guide, that same position holds the Goal root.
     - The payload's `/impl-verify` carried the template line "the Goal's exact root paths for an in-loop report; an
       EFF replan guide's own Source instead". The verifier read it (its native record quotes it). It still wrote the
       guide's Source into its own `draft-template.md` and ran `round_close.py preflight --role verification
       --source-report …-0225.md`. Preflight returned `mechanically_valid: true`, because `source_errors` compares only
       against `--source-report` when one is given.
     - Same shape as 2026-10-07 E-04.
   - **What `resume` and the Goal contract require.**
     - `_guide_links` accepts the Goal's `Source reports`, or the guide's own Source only when `_replan_predecessor`
       found a closing outcome (`predecessor[3]`).
     - `references/goal-loop.md` and CLAUDE.md bind the Goal package identity: Goal doc, First guide, Parent cycle,
       floor and profile. That identity is satisfied here. `Source reports` is a separate field.
   - **Reproduction.**
     - The fixture is `build_replan_history` (the direct target-IV replan used by `RoundCloseReplanResumeTests`), with
       the round-6 verification declaring the replan source `v5`. On `b3f95645`: exit 1 with the same refusal; the
       Goal-roots variant exits 0; a `v4` variant exits 1 (§1).
     - On the consumer's own bytes (sparse clone at `b1dab7cd66`): `observe` O(3) and `resume` exit 1 with the same
       line (§4, §8).
   - **(a) The consumer's cheapest recovery.**
     - Measured: every route without a toolkit change refuses. See `recovery.md`, which covers a chained or unchained
       successor verification, a decision row (nothing to decide), and supersession (implementation reports only).
     - With CR-01: `observe` O(3) (exit 0, `· 0`), commit the ledger row and snapshot, `resume` (`verify clean`,
       `spent_rounds: 3`, `next_action` launch-outcome), then `launch-outcome`, whose ledger check passes (§4).
     - The consumer commits one observation and no new verification. No round is spent.
     - The exact sequence is in `recovery.md`.
   - **(b) The smallest toolkit change.** CR-01, +3/−3 in one file plus one test that adds lines only. It is priced in
     the row.
   - **Prevention alternatives, priced and dropped.**
     - Deriving the expected tuple inside preflight (out of scope on 2026-10-07 as well) would add a resume-shaped
       reader to preflight and to the staged gate.
     - `launch-verify` could hand `--source-report` flags in its publication text. That is a payload change, and a
       verifier can still pass its own.
     - Neither would recover the committed report. After CR-01, both forms are correct, so neither needs a guard.
2. **Subjects 2 to 10.**

   | # | Subject | Verdict | Reading | Smallest change, size, inline fit |
   |---|---|---|---|---|
   | 2 | Managed mutation probes refused for a docker-only PHP runner | Consumer route for the refusal; out of scope beyond it | `_checkout_script_refusal` requires `lib/vendor/bin/phpunit` inside the managed checkout. `lib/vendor` is ignored in the primary checkout (the file exists, read with `ls -ld`). A declared dependency overlay (`dependency_overlays`, 16.3.1 SPA) puts it there. The host facts say PHP runs only in the docker stack. A probe may start only `python`, `node`, `npm`, `npx`, `pytest` or a checkout-relative PHPUnit (`ALLOWED_COMMAND_NAMES`, IV-06), so a docker wrapper is refused by design. Judged from code only | none |
   | 3 | `launch-verify` copies about 1 GB with no free-disk check | Priced and kept (no failure caused by the copy) | `_ensure_verify_target` already runs `git clone --shared --no-checkout`, so objects are shared. The 1,039.4 MB is the tracked tree (`git ls-tree -r -l`), and the verifier runs its gates there. The MR4 stop came from another session's Flutter tests, at the operator's own 1.5 GB launch rule (`spacz_web_corp-mr4-review2-20261119/STATE.md`). The 1.0 GB target was already created. `prepare`'s `WAVE_DRIVER_WORKTREE_DISK_SPACE` covers writer worktrees only | A free-disk precondition in `_ensure_verify_target` would be an addition, about 6 lines. Dropped (see below) |
   | 4 | `collect` refuses two dispatches of one owner in one wave | No finding: no reading retained | No `ownership overlap` or `claimed by more than one` line in any `spacz_web_corp-*` evidence run, nor in the consumer's work root. The code admits a same-agent re-dispatch when one writer precedes the other (`_writer_precedes`, the 16.4.0 sequential re-delivery). It refuses only a re-dispatch started from the original base. That is the recorded rule, and v91 already touched this block | none without a retained refusal |
   | 5 | The outcome envelope's `canonical_cwd` names a missing `…/outcome/target` | Real inconsistency, no finding | `launch-outcome` requires `--target` and writes it verbatim as `canonical_cwd`, but never creates it. `launch-verify`'s optional `--target` is created by `_ensure_verify_target`. Of the 6 spacz outcome launches, 3 passed the primary checkout and 2 a verify target; all completed, and in every case the named target directory under the launch is absent. The MR2 launch never reached the payload | Calling `_ensure_verify_target(root, inputs.target, inputs.head)` in `launch_outcome` is +1 line. It is not an inline fit as a judgment call: it would refuse the 3 callers that pass the primary checkout. `recovery.md` step 4 creates the checkout by hand |
   | 6 | `close-round` stage fails on writer-staged deletions | Real defect: CR-02 | Measured twice (row) | +11/−1, outside the bound; the full route, or P1 if the operator confirms a `landed` fix |
   | 7 | `launch-verify --capture` filters by wave; collections must be in chain order | Consumer route | Two refused launches in `spacz_web_corp-mr2-review2-20261118/round-1/verify/`. The first passed both waves' captures with `--wave 2`: `card subset names cards outside wave 2`. The second gave collections out of order: `collections have no sequential base between 651bb717… and 415fbd36…`. The guide has a wave 3 (Integration), so the wave-2 handover correctly said `prepare … 3`. The last wave was never closed with `close-round --final`, whose handover names each earlier `collect.json` as `--collection` in order (16.11.1, v42 CR-01). The sequential merge is kept in v93 | none |
   | 8a | `review_evidence build` requires `comment_decisions` | Existing contract | `start-impl/SKILL.md` names the "keep-or-extract decision per changed file's longest comment block". The refusal names the field: `decisions fields differ (missing=['comment_decisions'], extra=[])` (probed at HEAD) | none |
   | 8b | `report-author` needs the literal required-readings commands | Consumer route, same cause as 7 | `report-kit` copies `close-round/required-readings.json` into the signer brief (v88, 16.12.15). Only `close-round --final` writes that file, and these runs closed their last wave without `--final` | none |
   | 8c | `CLAUDE_CATALOGUE_EXPIRING`; `refresh` took about 8 min | Already handled (16.12.6) and priced | `refresh` waits out the remaining validity, up to `LAUNCH_MARGIN_SECONDS` = 600 s, before its one headless call (v7 CR-04, `b68d4e33`). Since v65 CR-02 it names the wait first (`CLAUDE_MODEL_REFRESH_WAIT`) | none |
   | 9 | Retain binds a transcript only to the prompt or prompt+"\n" | Consumer route | `wave1-20261118-163417/launch.workflow.launched.js` appends operator safety rules to the generated prompt (`launch.workflow.js`), so retain found 0 transcripts (`close-round-1-run-1.json`). Per-card text reaches a writer through `prepare --decisions <json>`, bound by digest; CLAUDE.md says "Never hand-edit a generated brief". The binding is the transcript's identity check | none |
   | 10 | `evidence_retention.py close` leaves a coordinator `STATE.md` saying open | Confirmed: no toolkit finding | The toolkit never writes `Evidence status: open` (grep over `tools`, `references` and the skills). `close` appends `Evidence status: closed` (`_append_marker`), and `closed_state` reads any file holding that line as closed. The `open` line on line 1 of `spacz_web_corp-mr4-review2-20261119/STATE.md` is the coordinator's own | none |
3. **Grouping.** Subjects 7 and 8b have one cause: the last wave was not closed with `close-round --final`. With a
   docker-only gate, that is `--final --gate-command <argv> --no-context-budget` (16.3.0). Subject 9 belongs with them:
   a hand edit where a route exists. Only CR-01 and CR-02 carry a measured failure that a toolkit change removes.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `_guide_links` refusing any other `Source reports` tuple | A wrong tuple stops resume after commit | 2026-10-07 OP-02 pins the refusals: an unrelated report, own Source plus a root, and a First guide declaring an EFF source. CR-01 keeps all three | `tests/test_round_close_effect_branch.py`; `test.log` §3 |
| The verify target's full tracked checkout | 1,039.4 MB per verification on this consumer | The verifier runs its gates in a clean dedicated checkout (runtime-execution Step 3). The clone already shares objects | `_ensure_verify_target`; MR4 `STATE.md` |
| `ALLOWED_COMMAND_NAMES` excluding a docker wrapper | No independent mutation evidence on a docker-only PHP repository | Recorded IV-06: any other program a spec names would run with the integrator's privileges | `tools/probe_runner.py` module docstring |
| `refresh` waiting out the launch margin | Up to 600 s per refresh | Recorded v7 CR-04, and the wait has been named since v65 CR-02 | `b68d4e33`; `docs/audits/pragmatic-review-report-v65.md` |
| Retain's exact prompt binding | A hand-extended launch prompt is not retained | It is the transcript identity check. Writer-facing text has a bound route (`--decisions`) | CLAUDE.md conventions |
| The sequential collection merge in `launch-verify` | Collections must be passed in chain order | Kept in v93 (merge proofs are built on sequence) | `docs/audits/pragmatic-review-report-v93.md` |

## Additive recommendations found and dropped

- A free-disk precondition before `launch-verify`'s target clone, mirroring `WAVE_DRIVER_WORKTREE_DISK_SPACE`. No
  measured failure was caused by the copy (subject 3).
- `launch-outcome` creating or validating its `--target` through `_ensure_verify_target` (subject 5). It changes
  behaviour for callers that pass the primary checkout.
- An `impl-verify/SKILL.md` template sentence naming a target-IV replan's own Source. After CR-01 the existing sentence
  is still correct, because the Goal roots are accepted. The file is on the mandatory path, and its bytes move recorded
  context figures.
- Preflight deriving the `Source reports` tuple by itself, or `launch-verify` handing `--source-report` flags.

## Inline fit

- **CR-01 fits the bound of `references/inline-repair.md`:**
  - It is one commit changing one file its row names (`tools/round_close.py`, +3/−3), within 3 added and 3 removed
    lines, plus one test file that only adds lines (`tests/test_round_close_2.py`, +34).
  - Its `Read how` is a backticked command.
  - The file is neither a lifecycle artifact nor a dependency manifest.
  - The targeted gate reaches `tools.round_close` through `tests.test_round_close_2`, which imports it.
  - It becomes a subject once admitted under G-64.
  - **Placement:** not inside a toolkit wave's prepare-to-close window, or while a protected owner is running.
- **CR-02 does not fit:**
  - `tools/wave_driver.py` +11/−1 exceeds 3 added lines.
  - It takes the full route, a one-card guide. Alternatively, it takes P1's `--commit-index --targeted-gate` without
    the bound, if the operator confirms it as a `landed` fix.

## Open operator questions

None. Admission is the standing G-162/G-64 route. Once CR-01 is released, the consumer's sequence is in `recovery.md`.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `b3f95645ff1086796abbec8b3744ece1b96c254c`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v94.md`
