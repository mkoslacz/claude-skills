# Operator decisions — 16.10.0: round-1 IV-01 repaired inline

**Generated:** 2026-10-30 20:50:00
**Source:** `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-verify-report-20261030-1925.md` (`IV-01`, low, missing test, `Reach: pipeline`), under the inline repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` (rule: `references/inline-repair.md`) and Mateusz's standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `eb7f8653365ac745111ed72edf36b456397ad064`

## Context

IV-01 is an open target IV of this cycle's chain that no card plans: a single missing test. The orchestrator added only that test method to `tests/test_lifecycle_gate_dispatch.py` (+13 lines, nothing removed, no production change) and committed it through `lifecycle_gate_dispatch.py --commit-index --inline-repair` between the round-1 verification and the round-2 repair wave, outside every no-commit window; the targeted gate ran `247 tests across 2 modules (0 failed)`. Its revert probe — `pending.append(importer)` dropped from `targeted_gate_modules` — turns the test red (`FAILED (failures=1)`, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/inline/iv01/revert-probe.txt`). The orchestrator marks no card `verified`: the file is in IMPL-1's declared scope, which the round-2 verification re-measures anyway (IMPL-1 is `partial`).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-141 | Route for round-1 `IV-01` | repaired inline under OP-01 and closed `landed` | The one test commit below and the `landed` row; IMPL-1's partial outcome keeps its same-guide repair round | Mateusz (standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`, inline repair) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-verify-report-20261030-1925.md#IV-01` | landed | Mateusz (standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`, inline repair) | landed (G-141): `tests.test_lifecycle_gate_dispatch.CycleStateHookTests.test_the_targeted_selection_follows_a_staged_module_through_two_test_modules` pins that a staged `tools/workflow_codex.py` alone selects `tests.test_integrator_brief_rows` through two test modules; dropping the multi-hop walk fails it | the targeted selection stops after one hop again | `eb7f8653365ac745111ed72edf36b456397ad064` | `python3 -m unittest tests.test_lifecycle_gate_dispatch.CycleStateHookTests.test_the_targeted_selection_follows_a_staged_module_through_two_test_modules` — from the repository root; revert probe: drop `pending.append(importer)` from `targeted_gate_modules` → `FAILED (failures=1)` | `FAILED (errors=1)`, exit 1 at `b6c5f85dae4f098c63ba71643860365b2ee09497`; `OK`, exit 0 at `eb7f8653365ac745111ed72edf36b456397ad064` (2026-10-30) |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-verify-report-20261030-1925.md`
- Scope: `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-verify-report-20261030-1925.md#IV-01`
- State: `reviewed`
- Evidence: `eb7f8653365ac745111ed72edf36b456397ad064`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/inline/iv01/`
- Next: the round-2 repair of IMPL-1; the closing outcome re-reads this row
