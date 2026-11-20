# Operator decisions — v99 CR-01 admitted into 16.12.23 and closed landed

**Generated:** 2026-11-20 08:12:35
**Source:** Mateusz's answer in this session's chat on 2026-11-20 to a /guide-me walkthrough, quoted verbatim: "D1-A" (v99 CR-01 through the P1 targeted-gate route, into 16.12.23), under the standing G-162 and G-175
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `8c0d6001b90244c163e0880c40f0246056080fe2`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-270 | Route for `docs/audits/pragmatic-review-report-v99.md#CR-01`, outside the inline bound (+4/−4 and two removed test pins) | an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`), in 16.12.23 with v97 and v98 (D1-A) | the commit below and its `landed` row | Mateusz ("D1-A", 2026-11-20) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v99.md#CR-01` | landed | Mateusz (G-270, "D1-A") | landed (G-270): `launch_verify` writes the committed physical guide and report paths into `source_tuple`, the `/impl-verify` instruction and the source-path exclusion, so a `docs/plumbrule/` repository's verifier opens paths that exist at `expected_base`; `tests.test_wave_driver_2.LaunchVerifyTests.test_launch_verify_names_committed_paths_under_docs_plumbrule` drives the real launch-verify | launch-verify again names a path that does not exist at expected_base | `8c0d6001b90244c163e0880c40f0246056080fe2` | `python3 -m unittest tests.test_wave_driver_2.LaunchVerifyTests.test_launch_verify_names_committed_paths_under_docs_plumbrule` from the repository root; the observable is unittest's own result line, an exact structural reading | At `8c0d6001b90244c163e0880c40f0246056080fe2^`: `FAILED (errors=1)` (the test is absent). At `8c0d6001b90244c163e0880c40f0246056080fe2`: `OK` (the commit's targeted gate, `Ran 4559 tests in 2720.5s across 75 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v99.md`
- Scope: `docs/audits/pragmatic-review-report-v99.md#CR-01`
- State: `reviewed`
- Evidence: `8c0d6001b90244c163e0880c40f0246056080fe2`
- Next: `none`
