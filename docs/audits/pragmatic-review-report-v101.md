# Pragmatic Review — v101

## Review moment
- **Date:** 2026-11-20 21:10:26
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** eecf0c22b3593c24402e0555114b13e8455414e3 — release: 16.12.24 — launch-outcome names a docs/plumbrule repository's physical paths
- **Scope:** three subjects under the standing G-162 route. The Spa.cz session reported them from the MR4 third-review cycle on 16.12.22 and 16.12.23 (branch `spa-mobile-api-mr4-review3`, now at `981ac2fd63`). None of them blocked. (1) The protected verifier launch2 (Workflow `wf_bcad13fa-554`, nonce `mr4r3-r3-verify-1795126773`) died on a 429 session limit and returned no verdict, and the consumer found no documented route. (2) `round_close.py report-author`, given the facts JSON as `--draft`, refused `REPORT_SIGNER_BELOW_FLOOR`. (3) `launch-verify` needed `claude_models.py refresh` first.
  - **Earlier reports read:** v94 to v100 in full or by grep. v94 subject 8c (the refresh wait, 16.12.6 and v65) and v76 (the verifier's report-as-text route) were checked against subjects 3 and 2. Every earlier pragmatic report, `CHANGELOG.md` and `references/*.md` were searched for `interrupted`, `429`, `session limit`, `resumeFromRunId`, `no_history_run_id`, `report-author`, `REPORT_SIGNER_BELOW_FLOOR`, `CLAUDE_CATALOGUE_EXPIRING` and `CLAUDE_MODEL_REFRESH_WAIT`.
  - **Code read:** `tools/round_close.py` (`report_author`, the `report-author` parser, `main`'s error print). `tools/implementation_authorship.py` (`record_author`'s signer floor, `card_outcomes`). `tools/report_kit.py` (the signer brief). `tools/claude_models.py` (`capture`, `require_launch_margin`, `refresh`). `tools/wave_driver.py` (`launch_verify`, its step loop, the `--run-nonce` parser, `main`'s error print). `tools/protected_runtime_record.py` (`ClaudeNativeRecordAdapter._launch`, the admitted-state comparison). `references/full-measurements.md` `## Fresh measurements from a protected verifier`. `references/continuous-mode.md` (the resume paragraph). `references/execution-cost-controls.md` (interrupted work). `references/runtime-execution.md` (the native record table). `references/implementation-report-authorship.md`. `references/inline-repair.md`. Commit `24ba5f33`, which added the fallback CR-01 removes.
  - **Consumer, read only:** `git log`, `git show --stat` and `git show` on `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp` (`64c99cc1cc`, `2052d6a3cb` and its ledger and stages files). The evidence run `spacz_web_corp-mr4-review3-20261119`, read only: `round-3/verify/` (`nonce.txt`, the three `launch-verify*.json`, `launch2/verifier/` listing, `admission.json` and `state.json` keys, `drive.sh`, and `launch3/verifier/` listing), `round-2/verify/launch-verify-attempt1.err`, `round-1/close-round-repair1-run2.err` (the `CLAUDE_*` lines only), `round-3/report/` listing, and `STATE.md`.
  - **Where readings ran:** two `git clone --shared` clones of the toolkit at `eecf0c22` (`tk` and `gate`). The regression test was read at HEAD (§0), with the test hunk alone (§1) and with all of `fix.patch` (§2). Five neighbouring `report-author` tests (§3) and the prose-assertion sweep (§5) ran one at a time with `fix.patch`. The catalogue refusals came from two tiny fixtures, deleted afterwards (§4). All of this is in `test.log`. `claude_models.py refresh` was never run. Nothing was written to the toolkit checkout, the consumer repository or any evidence directory.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.24

## Summary

One of the three subjects is a defect. `report_author` reads the signer's `--draft` for its card outcomes. When it cannot read them, it falls back to the strict floor, and the 16.9.0 fallback comment promises that "preflight names it below". Preflight runs only after `record_author`, though. A standard-tier one-author signer is refused `REPORT_SIGNER_BELOW_FLOOR` first, so a facts JSON passed as `--draft` is reported as a signer below its floor (`test.log` §1). The subtraction is to delete the fallback and refuse at that point, naming the draft and the reader's own error: `tools/round_close.py` +3/−3, which fits the inline bound. The other two subjects need no change. The interrupted-verifier route already exists in `references/full-measurements.md`, a conditional reference, at 0 B of mandatory context. The consumer used it as launch3, which verified at `64c99cc1cc` without spending a round. `launch-verify`'s catalogue refusals already name `python3 tools/claude_models.py refresh`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | 💡 low | `tools/round_close.py` `report_author`: the `except implementation_authorship.AuthorshipError: floor_report = None` fallback after `card_outcomes(floor_report)`, and the comment line above it ("an unreadable outcome map keeps the strict floor, and preflight names it below"). Test home: `tests/test_implementation_authorship.py` `SingleAuthorReportTests` | **A refusal that names the wrong cause.** The Spa.cz fork passed the facts JSON as `--draft` and got `REPORT_SIGNER_BELOW_FLOOR: final signer is below its runtime floor`. Nothing in that message points at the input. Reproduced with the one-author fixture of `test_report_author_and_report_publish_a_one_author_report`: `report-route --report <rendered draft>` resolves `standard/default`, then `report-author --draft facts.json` exits 1 with `round close blocked: REPORT_SIGNER_BELOW_FLOOR: …` (`test.log` §1). Cause: `card_outcomes` raises on the JSON text and the fallback sets `floor_report = None`. `record_author` then judges the standard signer against the strict `standard/promoted` floor and raises before `report_preflight.draft_errors` runs. So the promised preflight message is never reached by the very signer class that the 16.9.0 single-author route created | **Nothing.** For a readable draft nothing changes: `card_outcomes` returns and the floor follows the draft. A strict-floor signer with an unreadable draft was already refused, by preflight. Now it is refused one step earlier, with a `report/preflight:` message that names the `--draft` path and `card_outcomes`' own error. Still green with `fix.patch`: the mechanical-gates test, whose "Missing scope" draft must still be refused with `preflight` and before any finding-guard call; the signed-digest, floor-hand-off, one-author publication and report-kit-unwrap tests (§3); and the prose-assertion sweep (§5). The drafter path and `record_author(report=None)` without `--draft` are untouched | Commit `24ba5f33` (IMPL-5 integration repair, 2026-10-13): "an unreadable outcome map keeps the strict floor for preflight to name". The intent, refusing and naming the defect, is kept. Only the unreachable "for preflight to name" path is deleted. No measured failure is recorded for the fallback itself. `git log -S "an unreadable outcome map keeps the strict floor"` returns only that commit | **Delete the fallback and refuse in its place.** `except implementation_authorship.AuthorshipError as error: raise RoundCloseError(f"report/preflight: {draft}: {error}") from error`, and the comment line now reads "an unreadable outcome map is refused here, naming the --draft it read": `tools/round_close.py` +3/−3. One new test pins the whole stderr line with one `assertEqual`: `tests/test_implementation_authorship.py` +81/−0 (`fix.patch`). Rejected: a JSON-sniffing type check, which is +5 lines and covers one wrong input of many, while `card_outcomes`' error already says what the draft lacks. Also rejected: reordering `record_author` after preflight, which moves the native-launch check that the signature binds |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v101.md#CR-01` | unittest's result line for the regression test. It resolves a one-author `standard/default` signer route from a rendered draft, runs `report-author --role signer` with the facts JSON as `--draft`, and compares the exit code and the whole stderr line with one `assertEqual` | `python3 -m unittest tests.test_implementation_authorship.SingleAuthorReportTests.test_report_author_names_a_facts_file_passed_as_the_signer_draft` from the repository root. The observable is unittest's own result line, an exact structural reading | At `eecf0c22`: `FAILED (errors=1)`, because the test is absent (`test.log` §0). With only the test hunk: `FAILED (failures=1)`, where stderr reads `round close blocked: REPORT_SIGNER_BELOW_FLOOR: final signer is below its runtime floor` instead of `round close blocked: report/preflight: <facts.json>: REPORT_SIGNER_DECISIONS: report needs valid, nonempty card outcomes` (§1). With all of `fix.patch`: `OK` (§2) |

## Questions answered

1. **Interrupted verifier: the coordinator's advice is confirmed. The existing route is `references/full-measurements.md`.**
   - **The written rule.** `## Fresh measurements from a protected verifier`, since `e1a8ae77` (16.4.0 IMPL-26), says: "A
     protected verification that publishes no report has a zero verdict: retry it fresh against the same implementation
     report with a new launch context, keeping its cost only in retained evidence." The consumer quoted
     `continuous-mode.md`'s "existing typed oracle transitions". That sentence is about `resume` replay. An interrupted
     verification commits nothing, so the oracle simply still owes a verification, and `round_close.py` says so
     ("finish an interrupted verification first").
   - **Why not a Workflow resume.** A resumed run is a new Workflow run in its own directory (measured in v66,
     `wf_780b25f9-673`), and it carries the old transcript. `ClaudeNativeRecordAdapter._launch` takes
     `no_history_run_id` from the native record's `runId` or `agentId`. Admission then compares it, and the issue time,
     with launch2's `state.json`: "native run ID differs from admitted run ID" and "native issue time differs from
     admission start". The run would also no longer be a no-history run. So `resumeFromRunId` is refused by construction.
     The consumer was right not to try it.
   - **What a fresh launch needs.** `--run-nonce` is required and is bound into `execution_owner` (`verifier:<nonce>`),
     `verdict_owner` and the prompt, so a new launch context means a new nonce. `--out` holds the step files and,
     by default, `target`, so a new `--out` also gives a fresh, clean target at `expected_base`.
   - **Round accounting.** A verification spends no round. Rounds and dispatch rows count implementation attempts, and
     the consumer's ledger at `2052d6a3cb` has one `attempt3-wave1` row and no verifier row.
   - **Measured on this very run.** The consumer did exactly this as launch3 (nonce `mr4r3-r3-verify-1795162607`,
     `round-3/verify/launch3`, `target3`). Its admission started at `2026-11-20T08:17:12Z`, and it committed the round-3
     verification at `64c99cc1cc` (`IMPL-1 verified, IV-01 closed`), with `O(3)` empty at `2052d6a3cb`. That report's
     cost vector names "1 verifier launch, 0 retries", which matches the rule that launch2's cost stays only in retained
     evidence. Launch2's directory stays untouched as evidence.
   - **Where to write it: nowhere new.** `full-measurements.md` is reached by no mandatory family (the
     context-budget one-liner prints none), so the rule already costs 0 B per invocation. Adding the sentence to the
     mandatory path would cost every delivery invocation for an event seen once: `impl-verify/SKILL.md` has 24,168 B of
     delivery headroom, `references/runtime-execution.md` has 20,702 B of review headroom, and
     `references/continuous-mode.md` is also on the delivery family. One consumer question that the coordinator
     answered from the written rule is no measured failure.
2. **report-author on the wrong input: CR-01.** The refusal named an unrelated cause, as the brief suspected. The
   smallest change is a deletion, not a type check: refuse where the draft's outcomes are read, with the reader's own
   error and the `--draft` path. Seen while reading, with no failure on record: `references/implementation-report-authorship.md`
   says to "pass that draft as `--report` to `report-kit` and `report-author`", but `report-author`'s flag is `--draft`.
   argparse refuses `--report` there by name, so it gets no finding.
3. **launch-verify and the model catalogue: no change.** `launch_verify` calls `claude_models.capture` before its
   first step, and `main` prints the refusal as `wave driver: …`. A stale cache yields `CLAUDE_MODEL_EVIDENCE_REQUIRED`,
   whose text says to run `python3 tools/claude_models.py refresh` or `record-probes` (§4). That is the exact line in the
   consumer's `round-2/verify/launch-verify-attempt1.err`. `CLAUDE_CATALOGUE_EXPIRING` also names the refresh, but `launch_verify`
   never raises it: there is no margin check in the function (`grep -c` reads 0, §4), and a cache with 299 s left is
   admitted. No consumer failure is recorded for that window, and the wait itself is v94 8c (16.12.6, v65 CR-02). The
   refusal names the step, so by the brief's own rule there is no finding.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `references/full-measurements.md` zero-verdict retry sentence | 1 sentence in a conditional reference, 0 B mandatory | It is the interrupted-verifier route; the consumer's launch3 followed it and verified | `e1a8ae77`; consumer `64c99cc1cc` |
| `continuous-mode.md`'s "interrupted verification use their existing typed oracle transitions" | One clause on the delivery family's mandatory path | Correct for `resume` replay, which is what that paragraph covers. Rewording it means re-recording the context figures for a reader question, not a failure | `round_close.py` "finish an interrupted verification first" |
| `record_author`'s strict floor when no draft is given | One floor comparison | A signer without `--draft` is still refused. Draft-less signing is a separate path that CR-01 does not reach | `implementation-report-authorship.md` "keeps the runtime floor" |
| `claude_models` refusal texts naming `refresh` | Two messages | They name the step the consumer needed | §4; consumer `launch-verify-attempt1.err` |

## Additive recommendations found and dropped

- A JSON-sniffing type check on `report-author --draft`. CR-01's deletion names the draft with fewer lines.
- An interrupted-verifier paragraph in `impl-verify/SKILL.md`, `review-cycle/SKILL.md` or `continuous-mode.md`. The rule already exists at 0 B of mandatory context.
- A launch-margin check in `launch_verify`. There is no measured failure.

## Inline fit

- **CR-01 fits the bound of `references/inline-repair.md`.** It is one changed file, `tools/round_close.py`, at +3/−3,
  named in its own `## Findings` row. The one test file, `tests/test_implementation_authorship.py`, only adds lines
  (+81/−0). Its `Read how` is a backticked command. `tests.test_implementation_authorship` imports `round_close`, so
  the targeted gate reaches the staged Python file.
- **Admission and placement.** Admission is under G-64 into the running version. It must not land between a
  protected owner's start and its report commit, inside a wave's prepare-to-close window, or during `close-round`.

## Open operator questions

None. Admission is the standing G-162/G-64 route.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `eecf0c22b3593c24402e0555114b13e8455414e3`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v101.md`
