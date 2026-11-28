# Operator decisions — v119 CR-03: draft preflight and the staged gate share one payload codec

**Generated:** 2026-11-28 08:03:13
**Source:** Mateusz's answer "D2-A" in this session's chat on 2026-11-28 to a /guide-me walkthrough on `docs/audits/pragmatic-review-report-v119.md#CR-03` (Open operator question 1 of that report), choosing the shared codec in `tools/report_preflight.py` over a verifier-run staged dispatcher (D2-B) and over keeping G-222 (D2-C)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `ab1786cbfb1faaeb1b7fa9e18e7b0a656c010015`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-363 | Does draft preflight refuse a Probe results payload the staged gate's decoder refuses, through one shared codec (re-opening G-222's "the staged gate's refusal is enough")? | "D2-A": yes; the codec moves verbatim from `tests/test_report_content_contract_2.py` into `tools/report_preflight.py`, the gate imports it, and `draft_errors` reports each refused Payload cell with the gate's message; target equality and the replay at the report commit stay gate-only; committed reports are not re-read. G-222 is superseded for this class | `ab1786cbfb1faaeb1b7fa9e18e7b0a656c010015` (`fix-CR-03.patch` of v119, landed through the P1 clause of `references/inline-repair.md`, targeted gate `Ran 3396 tests in 204.5s across 62 modules (0 failed)`) and the `landed` row below | Mateusz ("D2-A", 2026-11-28) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v119.md#CR-03` | landed | operator | landed (G-363): draft preflight and the staged gate decode a Probe results payload through one function, so a payload the gate refuses is refused before publication with the gate's own message | a draft whose Payload cell the staged gate refuses again passes draft preflight | `ab1786cbfb1faaeb1b7fa9e18e7b0a656c010015` | `python3 -m unittest tests.test_report_preflight.ProbePayloadPreflightTests.test_a_payload_the_gate_refuses_is_refused_before_publication` from the repository root; the observable is unittest's own result line, an exact structural reading | At `ab1786cbfb1faaeb1b7fa9e18e7b0a656c010015^`: `FAILED (errors=1)` (the test is absent). At `ab1786cbfb1faaeb1b7fa9e18e7b0a656c010015`: `OK` (the P1 commit's targeted gate, `Ran 3396 tests in 204.5s across 62 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v119.md`
- Scope: `docs/audits/pragmatic-review-report-v119.md#CR-03`
- State: `reviewed`
- Evidence: `ab1786cbfb1faaeb1b7fa9e18e7b0a656c010015`
- Next: `none`
