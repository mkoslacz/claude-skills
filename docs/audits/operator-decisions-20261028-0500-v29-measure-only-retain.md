# Operator decisions — 16.9.0: the measure-only retain defect (v29)

**Generated:** 2026-10-28 05:00:00
**Source:** `docs/audits/pragmatic-review-report-v29.md` (commit `c8ea8e650a33c30923df0936655ebb70f8857c84`).
- Standing rules, carried verbatim in this session's launch prompt (SHA-256 `26bfb80669c3acf75627b045f7147c01f57791f3e7269cb90a0d86703affe933`): "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany".
- Mateusz, 2026-10-22, for toolkit defects found mid-delivery: they go through pragmatic-review into the version being built.

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c8ea8e650a33c30923df0936655ebb70f8857c84`

## Context

Round 3 of the 16.9.0 Review Cycle (`attempt3-wave1` of `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245-impl-guide-20261028-0345.md`) cannot close: its retain step refuses the integrator transcript of an all-measure-only workstream. `CR-01` was therefore delivered by a direct commit, as v22 `CR-18` was (G-115), so the round can close. `CR-02` does not block a close (`--cards` admits the committed cards) and is queued beside v23–v28.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-119 | Close v29 `CR-01`, delivered by a direct commit mid-round? | yes, `landed` | The row below. | Mateusz (standing instruction; recommended option taken by the coordinator, as G-115) | approved |
| Q-03 | When does v29 `CR-02` enter 16.9.0? | queued with Q-02, admitted at the next round boundary of the 16.9.0 cycle | The Q-02 re-test and route, with v29 as one more ordered root of the second guide. Until then its scope stays outside the running guide. | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v29.md#CR-01` | landed | Mateusz (G-119) | landed (G-119): retain reads an empty delivery whose relayed final block marks every spec card measure-only as a continuing pipeline, as the generated Workflow does, so an all-measure-only workstream's wave closes | the reading exits 1, or a close of an all-measure-only workstream is refused at retain again | `b019e3922f0f5d38a96a39cdb749d9c469a67e1e` | `python3 -m unittest tests.test_delegated_routing.LauncherMeasureOnlyTests` | exit 0, `Ran 1 test`, `OK` at `b019e3922f0f5d38a96a39cdb749d9c469a67e1e` on 2026-10-28 |

## Handoff
- Source: `operator instruction in session, 2026-10-28`
- Scope: `docs/audits/pragmatic-review-report-v29.md#CR-01`
- State: `reviewed`
- Evidence: `b019e3922f0f5d38a96a39cdb749d9c469a67e1e`
- Next: rerun `close-round 1 attempt3-wave1 --final` of the target-IV replan guide
