# Operator decisions — 16.12.3: pragmatic review v52 repaired inline

**Generated:** 2026-11-04 09:50:00
**Source:** `docs/audits/pragmatic-review-report-v52.md` (`CR-01`, `CR-02`, admitted by `docs/audits/operator-decisions-20261104-0920-v52-admission.md#G-167`) under the inline repair rule `references/inline-repair.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `8dd40ebd273aaa9dae4046d5dd0018074ae629fb`

## Context

Each fix is one added line in `tools/workflow_codex.py` `executor_text` plus one new test class in `tests/test_workflow_codex.py` (only added lines), committed through `lifecycle_gate_dispatch.py --commit-index --inline-repair`: `CR-01` at `b76c56891f96a27c98778b909d0a75e0cdc5d6ac` (targeted gate `Ran 649 tests in 788.7s across 10 modules (0 failed)`), `CR-02` at `8dd40ebd273aaa9dae4046d5dd0018074ae629fb` (`Ran 650 tests in 439.1s across 10 modules (0 failed)`). In a disposable clone, each test passes at its commit, fails with `tools/workflow_codex.py` restored from the commit's parent (`FAILED (failures=1)`), and errors at the parent where it is absent (`FAILED (errors=1)`).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-168 | Route for v52 `CR-01` and `CR-02` | repaired inline under G-167 and closed `landed` | The two fix commits below and their `landed` rows; released as 16.12.3 after the full gate | Mateusz (G-166, standing instructions G-162 and G-64; admission `docs/audits/operator-decisions-20261104-0920-v52-admission.md#G-167`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v52.md#CR-01` | landed | Mateusz (G-166, standing instructions G-162 and G-64; admission `docs/audits/operator-decisions-20261104-0920-v52-admission.md#G-167`) | landed (G-168): `tests.test_workflow_codex.ToolchainEscalationBriefTests.test_the_codex_interface_runs_an_allowed_toolchain_command_directly` pins that the Codex writer interface tells a writer to run a program the host rule `plumbrule-toolchain.rules` allows directly as the whole shell command, never after `cd … &&` and never through the Test scope runner; restoring the brief without that line fails it | a delegated Codex writer again reports a flutter/dart check failed or pending inside the sandbox on a host carrying the rule | `b76c56891f96a27c98778b909d0a75e0cdc5d6ac` | `python3 -m unittest tests.test_workflow_codex.ToolchainEscalationBriefTests.test_the_codex_interface_runs_an_allowed_toolchain_command_directly` — from the repository root; revert probe: `tools/workflow_codex.py` restored from `b76c56891f96a27c98778b909d0a75e0cdc5d6ac^` → `FAILED (failures=1)` | `FAILED (errors=1)`, exit 1 at `b76c56891f96a27c98778b909d0a75e0cdc5d6ac^` (test absent); `OK`, exit 0 at `b76c56891f96a27c98778b909d0a75e0cdc5d6ac` (2026-11-04) |
| `docs/audits/pragmatic-review-report-v52.md#CR-02` | landed | Mateusz (G-166, standing instructions G-162 and G-64; admission `docs/audits/operator-decisions-20261104-0920-v52-admission.md#G-167`) | landed (G-168): `tests.test_workflow_codex.SandboxRefusedDeliveryTests.test_the_codex_interface_fails_a_card_whose_generating_command_was_refused` pins that a refused command writing a card's delivered bytes ends the card `IMPL-n: FAILED — sandbox refused <command>`, and that this line parses as a FAILED status; restoring the brief without that line fails it | a card again reads `OK` over a capture or golden its writer could not refresh | `8dd40ebd273aaa9dae4046d5dd0018074ae629fb` | `python3 -m unittest tests.test_workflow_codex.SandboxRefusedDeliveryTests.test_the_codex_interface_fails_a_card_whose_generating_command_was_refused` — from the repository root; revert probe: `tools/workflow_codex.py` restored from `8dd40ebd273aaa9dae4046d5dd0018074ae629fb^` → `FAILED (failures=1)` | `FAILED (errors=1)`, exit 1 at `8dd40ebd273aaa9dae4046d5dd0018074ae629fb^` (test absent); `OK`, exit 0 at `8dd40ebd273aaa9dae4046d5dd0018074ae629fb` (2026-11-04) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v52.md`
- Scope: `docs/audits/pragmatic-review-report-v52.md#CR-01`, `docs/audits/pragmatic-review-report-v52.md#CR-02`
- State: `reviewed`
- Evidence: `b76c56891f96a27c98778b909d0a75e0cdc5d6ac`; `8dd40ebd273aaa9dae4046d5dd0018074ae629fb`
- Next: the 16.12.3 release; a closing outcome re-reads both rows
