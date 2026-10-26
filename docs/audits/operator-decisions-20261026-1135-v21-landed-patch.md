# Operator decisions — 16.8.3: pragmatic review v21 delivered without a card

**Generated:** 2026-10-26 11:35:00
**Source:** `docs/audits/pragmatic-review-report-v21.md` (commit `eed57cb4`). Mateusz's standing rules for this toolkit, carried verbatim in this session's launch prompt (SHA-256 `26bfb80669c3acf75627b045f7147c01f57791f3e7269cb90a0d86703affe933`): "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany". The route follows the 16.8.1 and 16.8.2 precedent (G-107, G-109). Mateusz relayed the SPA defect report into this session on 2026-10-26.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `548b23b4b24179f0b156e5fb598cefd55cb5d723`

## Context

16.8.2 is released and no cycle is running. Both defects block a consumer and have no workaround:
- `CR-01` stops the SPA mobile cycle at `effect plan`.
- `CR-02` refuses publication of the I0b-1 verification at asystent-2, and the held I0a verification would refuse the same way.

The patches landed as two direct commits:
- `CR-01`: `424432206cc485db0ce6a5a1ff723138d9668ad3` (`tools/round_close.py`, `tests/test_round_close_outcome_resume.py`). On the patched tree, `tests.test_round_close_outcome_resume` and `tests.test_delivery_flow_e2e` passed, as did the 23 affected modules the review records.
- `CR-02`: `548b23b4b24179f0b156e5fb598cefd55cb5d723` (`tools/protected_runtime_record.py`, `tests/test_report_content_contract_2.py`). On the patched tree, `tests.test_report_content_contract_2` and `tests.test_protected_runtime_record` passed.

Ruff and mypy were clean at both commits.

Production effects were measured on each consumer's own inputs, with both repositories only read:
- SPA's O(6) `observe` exits 0 with the seven closing EFFs entered, and `resume` after it exits 0 in `effect plan`.
- asystent-2's I0b-1 `binding.json` validates with no error.

Evidence: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v21/`.

Each row below was read with v21's own `Read how` at its delivery commit on 2026-10-26, in one disposable `git clone --shared` whose status was empty afterwards. Evidence: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/landed-out/v21-cr01.txt` and `…/v21-cr02.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-111 | Where do v21's two findings go, now that 16.8.2 is released? | patch release 16.8.3 | v21 `CR-01` and `CR-02` only: two direct commits closed `landed` by the rows below and released together as 16.8.3 behind the full published gate. The SPA report's defect 2 (an effect-replan guide stating its predecessor head) and defect 3 (card scope read from its own guide) are queued for 16.9.0. | Mateusz (standing instruction; recommended option taken by the coordinator, as G-107) | approved |
| G-112 | Close pragmatic review v21's findings, delivered without a card? | yes, `landed` | The two rows below. | Mateusz (G-111) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v21.md#CR-01` | landed | Mateusz (G-111) | landed (G-111): a replayed closing outcome's EFF is admitted as an entering ref of the next observation under the scoped EFF's checks, so an observation can follow a closing outcome's effects | the reading exits 1, or an observation after a closing outcome refuses its accounted EFF again | `424432206cc485db0ce6a5a1ff723138d9668ad3` | `python3 -m unittest tests.test_round_close_outcome_resume.OutcomeResumeTests.test_a_closing_outcomes_effect_enters_the_next_observation_with_its_accounting` | exit 0, `Ran 1 test`, `OK` at `424432206cc485db0ce6a5a1ff723138d9668ad3` on 2026-10-26 |
| `docs/audits/pragmatic-review-report-v21.md#CR-02` | landed | Mateusz (G-111) | landed (G-111): the dispatch binding reader reads a canonical source tuple through a `docs/plumbrule/` artifact root, so a bound verifier admission there no longer refuses | the reading exits 1, or a `docs/plumbrule/` consumer's bound admission refuses a canonical tuple path again | `548b23b4b24179f0b156e5fb598cefd55cb5d723` | `python3 -m unittest tests.test_report_content_contract_2.BoundDispatchReportTests.test_a_canonical_source_tuple_binds_under_docs_plumbrule` | exit 0, `Ran 1 test`, `OK` at `548b23b4b24179f0b156e5fb598cefd55cb5d723` on 2026-10-26 |

## Handoff
- Source: `operator instruction in session, 2026-10-26`
- Scope: `docs/audits/pragmatic-review-report-v21.md#CR-01`, `docs/audits/pragmatic-review-report-v21.md#CR-02`
- State: `reviewed`
- Evidence: `548b23b4b24179f0b156e5fb598cefd55cb5d723`
- Next: release 16.8.3 behind the full published gate, then send SPA its O(6) route and asystent-2 its I0b-1 and I0a relaunch route
