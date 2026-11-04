# Operator decisions — 16.12.3: admission of pragmatic review v52

**Generated:** 2026-11-04 09:20:00
**Source:** `docs/audits/operator-decisions-20261104-0850-codex-toolchain-escalation.md#G-166` (Mateusz, 2026-11-04 ~08:40 CET: per-command escalation, "the toolkit is to own that rule and tell writers how to call the toolchain through `/pragmatic-review` and `/add-to-cycle`"); the standing instructions `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `3b4af5549883cfceb4757bca4d49f9278fb2acb2`

## Context

`docs/audits/pragmatic-review-report-v52.md` is the review G-166 called "v53": v52 is the next free number, because an earlier v52 draft written before G-166 was never committed. It records that the delegated Codex writer brief sends every command through the Test scope runner, whose child stays sandboxed, so the host rule `~/.codex/rules/plumbrule-toolchain.rules` never applies (CR-01, critical; a live `codex exec` returned `IMPL-1: FAILED` with the current brief and `IMPL-1: OK` with the fix), and that a refused command that writes a card's delivered bytes must fail the card instead of reading `OK` over stale bytes (CR-02, medium). Each fix is one added line in `tools/workflow_codex.py` `executor_text` plus one test class that only adds lines in `tests/test_workflow_codex.py`, inside `references/inline-repair.md`'s bound. `/add-to-cycle` read its conditions at this head: nothing staged, and no wave, close-round or protected owner in flight.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-167 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v52.md` | admit into 16.12.3, both findings repaired inline | One inline commit per finding through `lifecycle_gate_dispatch.py --commit-index --inline-repair docs/audits/pragmatic-review-report-v52.md#CR-0n`, each closed by a `landed` row in a later register; released as 16.12.3 under G-162 after the full gate; the open questions the review lists (narrowing the rule to subcommands, a toolkit writer for the rules file, naming the escalation in `references/runtime-execution.md`) stay deferred to the operator | Mateusz (G-166, G-162, G-64) | approved |

## Handoff
- Source: `G-166 and the standing instructions G-162 and G-64`
- Scope: none — this register decides no finding; G-167 admits v52 into 16.12.3
- State: `reviewed`
- Evidence: `3b4af5549883cfceb4757bca4d49f9278fb2acb2`
- Next: `python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --inline-repair docs/audits/pragmatic-review-report-v52.md#CR-01`
