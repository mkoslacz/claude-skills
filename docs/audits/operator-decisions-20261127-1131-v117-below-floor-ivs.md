# Operator decisions — v117 landed; a consumer's promoted below-floor IVs stay legacy; resume's refusal of a report-reusing re-measurement goes to review

**Generated:** 2026-11-27 11:31:14
**Source:** Mateusz's answers in this session's chat on 2026-11-27 to a /guide-me walkthrough, quoted verbatim: "D1-A", "D2-A", "D3-A", "D4-A"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `dbd17ac5d63ad274f2c2f00e4dc3ed6a86736df9`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-340 | Route for `docs/audits/pragmatic-review-report-v117.md#CR-01` (`observe` refuses a new target subset naming a below-floor IV; narrows the coordinator's G-250 to committed history) | "D1-A": an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (P1) before 16.12.29 | the commit below and its `landed` row | Mateusz ("D1-A", 2026-11-27) | approved |
| G-341 | Route for `docs/audits/pragmatic-review-report-v117.md#CR-02` (`observe --demote`) | "D2-A": an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (P1) in 16.12.29 | the commit below and its `landed` row | Mateusz ("D2-A", 2026-11-27) | approved |
| G-342 | In the consumer cycle `review-cycle-delivery-20261126-0845` (cr-v4-cycle), are the demoted low IV-01..IV-03 of its round-1 verification closed by a decision row or left open? | "D3-A": left open as below-floor legacy; the cycle closes clean after `observe --demote` under 16.12.29 | the toolkit's advice to that cycle; no consumer artifact is written from here | Mateusz ("D3-A", 2026-11-27) | approved |
| G-343 | `round_close.py resume` refuses the G-333 re-measurement `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1033.md` ("implementation guide or feedback differs from verification": the reused implementation report's Source names chain head `none`), the route CLAUDE.md names for the `…-1108` and `…-0805` re-measurements. What next? | "D4-A": a pragmatic review (v118) of that refusal and its fix into 16.12.29; IMPL-3's two missing acceptance records (session-qualified `capture-pane` targets; attempt 1's Claude guardian kill after its pane-pid check) are closed by an operator row citing this session's transcript; then resume and O(2) | that sequence | Mateusz ("D4-A", 2026-11-27) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v117.md#CR-01` | landed | Mateusz (G-340, "D1-A") | landed (G-340): a new observation row naming a below-floor IV is refused; replay of committed rows still promotes | an observation again promotes a below-floor IV that no verifier is handed | `f4fab3d265321d6917471c33d98e380459702b96` | From the repository root run `python3 -m unittest tests.test_round_close_2.BelowFloorTargetSubsetTests.test_observe_refuses_a_target_subset_naming_a_below_floor_iv` — an exact structural reading: unittest's own result line over an `assertEqual` on the exit status, the stderr line and the ledger bytes | At `e89564129695000d50ed38340a0000c27bd812a0`: `FAILED (errors=1)` (the test is absent). At `f4fab3d265321d6917471c33d98e380459702b96`: `OK` (the commit's targeted gate, `Ran 221 tests in 7.521s`) |
| `docs/audits/pragmatic-review-report-v117.md#CR-02` | landed | Mateusz (G-341, "D2-A") | landed (G-341): `observe --demote` writes the next row and one correction block validated together | a promoted below-floor IV again cannot leave the target lineage | `dbd17ac5d63ad274f2c2f00e4dc3ed6a86736df9` | From the repository root run `python3 -m unittest tests.test_observation_correction.BelowFloorDemotionTests.test_observe_demotes_a_promoted_below_floor_iv_no_verifier_carried` — an exact structural reading: unittest's own result line over an `assertEqual` on the correction record, the phase, the IV sets and spent rounds | At `f4fab3d265321d6917471c33d98e380459702b96`: `FAILED (errors=1)` (the test is absent). At `dbd17ac5d63ad274f2c2f00e4dc3ed6a86736df9`: `OK` (the commit's targeted gate, `Ran 3728 tests in 367.9s across 69 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v117.md`
- Scope: `docs/audits/pragmatic-review-report-v117.md#CR-01`, `docs/audits/pragmatic-review-report-v117.md#CR-02`
- State: `reviewed`
- Evidence: `dbd17ac5d63ad274f2c2f00e4dc3ed6a86736df9`
- Next: `none`
