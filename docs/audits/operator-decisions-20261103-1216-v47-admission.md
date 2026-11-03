# Operator decisions — 16.12.0 cycle: admission of pragmatic review v47

**Generated:** 2026-11-03 12:16:00
**Source:** the session "plumbrule-1611-review-cycle"'s defect report of 2026-11-03 relayed by `SendMessage` (data, not approval), which quotes Mateusz's "tak" (~12:05 CET) to sending the defect to this session for v47 and admission through `/add-to-cycle`; the standing instruction that toolkit defects found while delivering go through `/pragmatic-review` and `/add-to-cycle` into the version being built (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `2b9ea293156f56fd3378613d3944b9b47ae30acd`

## Context

The 16.12.0 cycle over five roots is being packaged (`docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#G-155`); its guide is not committed yet. `docs/audits/pragmatic-review-report-v47.md` records one defect: through the installed skill symlink, `brain-memory/setup/doctor.sh` resolves `SETUP_DIR` logically, so `TOOLKIT_ROOT` and the session-quality provenance root become `~/.claude/skills` and every `repo:claude-skills@…` ref fails `repository-not-git`. Its fix is one token on line 5 plus one test that only adds lines in `tests/test_brain_memory_contract.py`, prototyped and run green in a clone.

`/add-to-cycle` read its conditions at this head: `git diff --cached --name-only` printed nothing, and no wave, close-round or protected owner is in flight.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-156 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v47.md` | admit into the 16.12.0 release, repaired inline | Its single finding is inside the inline-repair bound (`references/inline-repair.md`: one hunk of `brain-memory/setup/doctor.sh` plus one regression test). After the cycle package is committed and before the first wave's `prepare`, the orchestrator commits the fix through `lifecycle_gate_dispatch.py --commit-index --inline-repair docs/audits/pragmatic-review-report-v47.md#CR-01` and closes the finding with a `landed` row in a later register; this cycle's closing outcomes re-read it | Mateusz ("tak", relayed; standing instruction G-64; recommended option taken by the coordinator) | approved |

## Handoff
- Source: `peer session defect report 2026-11-03 and the standing instruction G-64`
- Scope: none — this register decides no finding; G-156 admits the review into the 16.12.0 release
- State: `reviewed`
- Evidence: `2b9ea293156f56fd3378613d3944b9b47ae30acd`
- Next: `python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --inline-repair docs/audits/pragmatic-review-report-v47.md#CR-01`
