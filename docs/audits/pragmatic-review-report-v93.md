# Pragmatic Review — v93

## Review moment
- **Date:** 2026-11-18 20:52:30
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** afa856f65610cd58c0dd50367bec269f3c89d7c2 — docs: closing outcome review of the 16.12.19 operator findings (convention fit in reviews): OP-01..OP-04 achieved
- **Scope:** one consumer report under the standing G-162 route, from the Flutter NOP parity orchestrator on 16.12.18.
  - **Case:** guide `docs/impl-guides/operator-findings-20261118-0300-nop-reservation-detail-checkout-favourites-impl-guide-20261118-0300.md` of `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102`, cycle `review-cycle-delivery-20261118-0300`, first attempt. Waves 1 and 2 were ordinary writers (IMPL-01 to IMPL-04). Wave 3 is IMPL-05, planned to "Agent 4", which register D-05 gives to the orchestrator, so it was never prepared. The orchestrator committed the evidence file as `6fb2e7a5` and `f1948a04` and admitted it at `close-round 2 rs1-w2 --final` with `--integration-path`/`--integration-repair`. The report `47ad9319` marked IMPL-05 `implemented`. `launch-verify` then stopped at `05-before-verifier` with `missing card receipts: IMPL-5`.
  - **Code read:** `tools/round_evidence.py` `collection_card_coverage`, `admission_cards`, `collection_reaches`, `generate_round`, `_capture_unadmitted`, `card_scope_paths`; `tools/report_preflight.py` `receiptless_cards` and `verifier_readiness_errors`; `tools/wave_driver.py` `launch_verify` and `_collect_between_collections`; `tools/report_kit.py` `generate`; `references/inline-repair.md`; `docs/diagnostics/20260921-round12-toolkit-repair.md`; `docs/audits/operator-decisions-20261103-1540-impl2-range-redelivery-and-v48-admission.md`.
  - **Consumer, read only:** the `rs1-w2` run directory (`launch-input.json`, `operator-acts.json`, `orchestrator-notes.md`, `close-round/handover.md`, every `launch-verify/0*` record, `readiness.json`, `collect-final.json`), `rs1-w3/orchestrator-notes.md`, `report-kit-rs1/` (`signer-run/signer-route.json`, `draft.md`), `rs1-unadmitted/` (`capture-unadmitted-agent-4.json`, `close.json`, `gate-reuse.json`), every run's `collect.json` and `launch-input.json`, and read-only `git log`/`git show` of `b5591b09` to `b2308db6` and `4e46df24`.
  - **Where readings ran:** on `git clone --shared` clones under the run's scratch directory (`toolkit` for the probe, `fix` for the patch). Nothing was written to the toolkit checkout or to the consumer.
  - **Not repeated** from v49 to v92. v92's prevention answer and its kept rows are taken as read.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.18

## Summary

The refusal is correct, and it is the rule CLAUDE.md states. The required set comes from the report's Card results,
and an integration receipt never covers a card. The rule came from a measured failure: asystent round 12, where
one card receipt out of six passed the old Git-only union. Option (a) would reopen that failure. Of the five consumer
collections where an integration repair covers a whole card Scope, four did not deliver that card, so (a) would turn
them into receipts. What the consumer paid for after the refusal was mostly owed. The original commits cannot be
reused, because launch-verify's merge needs collections in sequence. That forces a fresh commit, and a commit
touching `docs/qa/` reruns the gate. A second report is also owed, because the committed one has no `unadmitted-writer`
deviation. Only the wave-3 `prepare` and `close 3` were extra. A standalone `collect --wave 3` admits the recovered
capture without a reservation (probe B2). The one change worth making is CR-01: the round-base refusal does not say
which base it compares against. The fix is 3 added lines and 1 removed, and it fits the inline bound.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | 💡 low | `tools/round_evidence.py` `_capture_unadmitted`, the `--expected-base` comparison: `raise ValueError("--expected-base differs from the derived round base")`. Test home: `tests/test_round_evidence.py` `RoundEvidenceTests` | **One failed call per recovery, and a by-hand derivation.** The function already holds `round_base`. It derives it from `round_close._progress_chain`: the adding commit of the newest verification, or of the guide when no verification exists. The message names neither that value nor the one passed. **Consumer:** the summary says "the refusal … does not name the expected value". In this case, the round base was the guide's commit `b5591b09`, not the reservation `1245b758`. **v92:** recovery hit the same refusal with the reservation base (v92 question 1a). **Fixture:** `test.log` §4 C prints `UNADMITTED_WRITER_RANGE: --expected-base differs from the derived round base`, with no SHA | Nothing that reads the text. `grep -rn "derived round base"` over `tools`, `references`, `tests` and the skills finds only this raise. In `docs` it finds prose in v92 and in the G-159 register, and no `Read how` cell. The tag and the condition stay the same, so G-159's "with its refusal unchanged" (the `--expected-base` equality) still holds. The guide's own reading keys on `UNADMITTED_WRITER_RANGE`. Neighbouring readers pass with the fix: `test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role`, plus `ruff format --check` and `ruff check` (`test.log` §2) | The message came with the route (`a3f5eb3a`, "capture --unadmitted turns a decided, committed delivery into one ordinary capture [IMPL-1]"). G-159 kept the condition and did not mention the wording. Searched `git log -S"differs from the derived round base"`, `docs/audits` and `docs/impl-guides`. No record asks to keep the two values out | **Name the two values the comparison already holds.** `fix.patch`: `tools/round_evidence.py` +3/−1, giving `f"--expected-base {expected_base} differs from the derived round base {round_base}"`. `tests/test_round_evidence.py` +17, adding lines only, with `test_an_unadmitted_base_refusal_names_the_derived_round_base`, which compares the whole return of `evidence.main` with `assertEqual`. No new reader, flag or refusal |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v93.md#CR-01` | unittest's result line for the regression test. The test runs `round_evidence.py capture --unadmitted` with the writer commit as `--expected-base`, and compares the exit status, stdout and the whole stderr line with `assertEqual` | `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_an_unadmitted_base_refusal_names_the_derived_round_base` from the repository root. The observable is unittest's own result line, an exact structural reading | At `afa856f6`: `FAILED (errors=1)`, because the test is absent. With only `fix.patch`'s test hunk applied: `FAILED (failures=1)`, where stderr reads `… UNADMITTED_WRITER_RANGE: --expected-base differs from the derived round base` against the expected `--expected-base <writer commit> differs from the derived round base <round base>`. With all of `fix.patch`: `OK` (`test.log` §1 and §2) |

## Questions answered

1. **Reproduce: confirmed on a fixture. The consumer's cause reading is half right.** The fixture has two waves.
   Wave 1 is Agent 1 with IMPL-1, an ordinary writer. Wave 2, the last, is Agent 2 with IMPL-2, never prepared. In
   the consumer's terms, wave 2 is the never-prepared wave 3 and `close-round 1 --final` is `close-round 2 --final`.
   The run went `close-round 1`, then an orchestrator commit of `src/b.py`, then `close-round 1 --final
   --integration-path src/b.py --integration-repair …`, then a report with both cards `implemented`, then
   `launch-verify` (`test.log` §4).
   - **A:** `failed_step before-verifier`, `missing card receipts: IMPL-2`.
   - **`collection_card_coverage` skips integration owners: confirmed.** `if owner in integration: continue` is the
     intended rule, see question 2.
   - **`admission_cards` takes every planned card: not the cause.** Step 05 runs `verifier_readiness_errors`. It
     takes the required cards from the committed report's Card results, minus `receiptless_cards`, which exempts
     `skipped` and uncollected `failed` or `blocked`. It never asks the plan. Probe D used the same collections and a
     report with IMPL-2 `blocked`. It passed `before-verifier`, `admitted-state` and every later step, reaching
     `status ok`.
   - **What decided the case:** the report's `implemented` for a card that has no receipt. report-kit's predicted
     map (`signer-route.json` basis) had IMPL-1 to IMPL-4 only. The handover's launch command already carried
     `--cards IMPL-04`.
2. **The defect and the smallest change: (d), no change to coverage.**
   - **The rule is the reason for the refusal.** "Integration writers … cannot fill absent card receipts" arrived
     with `288cd96e`. Its diagnostic records the failure: "one-of-six receipt coverage was accepted by the old
     Git-only union", with "integration impersonation" among the regressions. The 2026-11-03 spec adds item 3: "Git
     replaces the missing admission, never a claim", and only under an operator act (item 2). v92 kept it.
   - **(a) reopens the failure.** Under (a), an integration-repair admission that names the card, or covers its
     Scope, would count as the card's receipt. The naming form is a free-text reason the orchestrator writes about
     itself. The Scope form looks typed, but it reads integration fixes as deliveries. Over 115 consumer
     collections, 38 carry `integration_repair`, and 130 of those paths lie inside some card's Scope. Five repair
     sets cover the whole Scope of a card with no receipt in that collection: `ac1-w3`/`ac2-w1` IMPL-11 (reported
     `blocked`), `ac4-w1` IMPL-2, `k1r3-w3` IMPL-11 and `rs1-w2` IMPL-5. Only the last is this case. In the other
     four, the run did not dispatch that card (`test.log` §5).
     - Price: one exemption branch in `collection_card_coverage` plus a Scope reader, about 15 lines.
     - Rejected: it weakens a measured rule on a condition that is wrong in 4 of 5 cases, and it overrides spec
       items 2 and 3.
   - **(b) is rejected.** It would change `tier.read_plan`, plan admission, `impl-guide` and `receiptless_cards`, and
     an `implemented` card with no receipt would still be what the before-verifier refuses. It is new grammar to
     exempt cards by plan text, and v92 question 3 already measured that labels are not a typed signal.
   - **(c) is dropped as additive.** `MISSING_CARD_RECEIPT_ROUTES` already names `capture --unadmitted`. What it does
     not say, as probe B1 shows, is that commits an earlier collection admitted cannot be reused. With the act naming
     the original evidence commit, the capture and a standalone `collect --wave 2` succeed, but `launch-verify` stops
     at `merge`: `collections have no sequential base between <w1 head> and <evidence parent>`.
   - **The cheapest installed route after the refusal is probe B2.** It is 6 commands, with no `prepare` and no
     reservation:
     1. a fresh commit above the last collection head;
     2. the act naming that commit;
     3. `capture --unadmitted --expected-base <guide adding commit>`;
     4. an integration capture of the act;
     5. `collect --wave <card's wave> --cards <card>` with both captures;
     6. a report with the deviation line, then `launch-verify` with that collection added (`status ok`).
   - **What the consumer paid beyond B2:** the wave-3 `prepare` (reservation `1245b758`) and `close 3` instead of
     `collect`. The rest was owed:
     - the fresh commit (B1);
     - the second gate (`gate-reuse.json`: `gate input changed: docs/qa/…-check.md`, a non-lifecycle path no
       boundary can declare unread);
     - the second report (the committed one has no `unadmitted-writer` deviation).
3. **The `--expected-base` message: confirmed. It is CR-01, one raise, +3/−1.** The function compares against
   `round_base`, which it has already derived, and names neither value.
4. **Prevention: no check. v92's answer stands.** The new evidence adds a second candidate signal: an
   integration-repair set covering a card's whole Scope with no receipt. It would fire 5 times in 115 collections and
   be wrong 4 times (question 2). Neither signal is typed. The ordering that avoids every cost here is already
   installed and tested:
   - prepare the card's own wave;
   - commit its bytes, then the act;
   - run `capture --unadmitted`;
   - run `close-round N --final --writer … --capture … --skip honouring=…`, which is v92 CR-01.

   That gives one gate and one report. `test_an_agent_the_caller_captured_runs_no_writer_step_in_close_round` passes
   on `afa856f6` (`test.log` §3).

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `collection_card_coverage` never counting an integration owner as a card's writer | An orchestrator-owned card needs an operator act and a recovered capture, about 6 commands (probe B2) | Recorded measured failure: one-of-six coverage passed the Git-only union. Spec item 3 is an operator decision. Option (a) would be wrong in 4 of the 5 matching consumer collections | `288cd96e`; `docs/diagnostics/20260921-round12-toolkit-repair.md`; `test.log` §5 |
| `launch-verify`'s sequential merge (`_collect_between_collections`) refusing a collection whose base lies inside an earlier one | When an earlier collection admitted the bytes under integration ownership, the act must name a fresh commit, and a non-lifecycle path then reruns the gate. Frequency: 1 of the consumer's 37 `launch-verify` directories | Accepting overlap would re-attribute paths between receipts. `merge_collections`' ownership-overlap and `_writer_precedes` proofs are built on sequence, and wave machinery is frozen outside a consumer failure that needs it (Q-05). Here the installed route (B2) still closes | `test.log` §4 B1 and B2; `rs1-unadmitted/gate-reuse.json` |
| `receiptless_cards` exempting only `skipped` and uncollected `failed`/`blocked` | An `implemented` claim needs a receipt | It is the exact boundary probe D measures, and why `ac1`/`ac2` IMPL-11 verified as `blocked` | `tools/report_preflight.py`; `test.log` §4 D |
| The unadmitted-writer deviation line being required in the report | A report committed before the act is superseded | Spec item 6: "The report never says the launch was admitted", one `unadmitted-writer` deviation per recovered card. The same-attempt successor route exists (16.12.1, v49) | `docs/specs/unadmitted-writer-recovery-20261103-1140.md` item 6; `UNADMITTED_WRITER_DEVIATION_LINE` |

## Additive recommendations found and dropped

- Extending `MISSING_CARD_RECEIPT_ROUTES` to say that a recovered capture is admitted by a standalone `collect --wave
  <card's wave>` without `prepare`, and that its commits must lie above the last collection head. It is a message
  addition that would save one reservation commit and one `close` call. The route is recorded here, in question 2.
- A `close-round --final` or `collect` warning when an integration-repair set covers an uncollected card's whole
  Scope. Measured as wrong in 4 of 5 cases (question 4).
- An `impl-guide` plan shape for a card with no agent (option b).

## Inline fit

CR-01 fits the bound of `references/inline-repair.md`:

- It is one commit changing one file its row names (`tools/round_evidence.py`, +3/−1), within 3 added and 3 removed
  lines, plus one test file that only adds lines (`tests/test_round_evidence.py`, +17).
- Its `Read how` is a backticked command.
- The file is neither a lifecycle artifact nor a dependency manifest.
- The targeted gate reaches the staged module through `tests.test_round_evidence`, which imports `tools.round_evidence`.
- It becomes a subject once admitted under G-64.
- **Placement:** not during a toolkit wave's prepare-to-close window or a protected owner's run.

## Open operator questions

None. Admission is the standing G-162/G-64 route. The consumer has already recovered, so nothing is owed on its side.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `afa856f65610cd58c0dd50367bec269f3c89d7c2`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v93.md`
