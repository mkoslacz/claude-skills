# Operator decisions — 16.10.0 wave 1: the effort of IMPL-1's native writer

**Generated:** 2026-10-30 14:40:00
**Source:** the planner's recommendation in `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md` (`## Execution plan`, `## Open at planning`), answered with its recommended option under Mateusz's standing instruction "nie pytaj tylko działaj" (carried verbatim in this session's launch prompt, SHA-256 `a5275064d37ba97f5888bc6c27a8f27fe67477f54bd669d3ffb186af1c99525f`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `4cfd20be972d7b4fa636dd53d8b69234b853d850`

## Context

IMPL-1 is the guide's one `high` card and runs natively on Claude. Its writer launches from the guide base, where `references/runtime-execution.md` still resolves `high`/`default` to Opus 5.5 at `max`; IMPL-2's table change, which moves that rung to `high`, reaches the tree only at this wave's close. Launching IMPL-1 at `high` now would need a second wave after IMPL-2 (roughly one wave's duration) or a launch the base toolkit's tier check reads as below its plan. The operator's mandate keeps `max` only for the two planning owners from the delivered toolkit onward.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-139 | At which effort does IMPL-1's native writer run in wave 1? | the base toolkit's `high`/`default` pair, Opus 5.5 `max`, in the one wave the guide plans | One wave, sibling runs `c20-w1` (delegated, IMPL-2..IMPL-5) and `c20-w1n` (native, IMPL-1) cut from one head; the writer pair is the one the guide base resolves, so the launch matches its plan; every launch after IMPL-2 is integrated — the protected verifier, the outcome owners, a repair writer and the report signer — follows the delivered table (`high`, G-134). No second wave is added. | Mateusz (standing instruction "nie pytaj tylko działaj"; recommended option taken by the coordinator) | approved |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md`
- Scope: none — this register decides no finding; it binds one launch of wave 1
- State: `reviewed`
- Evidence: `4cfd20be972d7b4fa636dd53d8b69234b853d850`
- Next: `wave_driver.py prepare docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md 1 4cfd20be972d7b4fa636dd53d8b69234b853d850 --run-id c20-w1n --cards IMPL-1`
