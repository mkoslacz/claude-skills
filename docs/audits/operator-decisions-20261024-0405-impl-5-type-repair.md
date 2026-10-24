# Operator decisions — 16.7.0 cycle: IMPL-5's type error after the wave's redispatch budget is spent

**Generated:** 2026-10-24 04:05:00
**Source:** standing instruction "nie pytaj tylko działaj"; Mateusz's rule that card-file defects go through a delegated re-delivery; the published quality block's `python3 -m mypy`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `0af0959a`

## Context

`python3 -m mypy` fails at `0af0959a` with `tools/worker_terminal_record.py:863: error: Incompatible types in assignment (expression has type "list[str]", variable has type "tuple[str, ...]")  [assignment]`. The line came with IMPL-5's commit `2c12019a` (wave 2 of `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`): inside `validate_writer_provenance` the name `cards` is first bound to a cache-key tuple and later rebound to each receipt's card list. A delegated re-delivery of IMPL-5 was prepared and refused before any write: `INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra launch in a spent pass` — the guide's internal redispatch limit is 1 and wave 2 spent it on IMPL-6 (G-82). Leaving the error would fail the release gate and cost a whole repair round at verification.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-83 | How is IMPL-5's type error repaired when its wave's redispatch budget is spent? | by the integration owner, as one recorded operator act between waves | The integration owner renames the receipt-level binding at `tools/worker_terminal_record.py` lines 863, 874 and 892 to `receipt_cards`, a behaviour-preserving change, commits it through `lifecycle_gate_dispatch.py --commit-index` before wave 3 is prepared, and checks `python3 -m mypy` exit 0 and `python3 -m unittest tests.test_worker_terminal_record` exit 0 at that commit. Wave 3's close records it as an operator act (`orchestrator:operator-act-<commit>`); the implementation report lists it under deviations and the independent verifier judges IMPL-5 with it. No card's outcome is decided here. | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-83 authorises one integration-owner repair inside a card file
- State: `reviewed`
- Evidence: `0af0959a`; the refused prepare of run `attempt1-wave2-repair2`
- Next: `lifecycle_gate_dispatch.py --commit-index` for `tools/worker_terminal_record.py`, then `wave_driver.py prepare … 3 <head>`
