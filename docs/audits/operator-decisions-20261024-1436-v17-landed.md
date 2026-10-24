# Operator decisions — 16.7.0: pragmatic review v17 delivered without a card

**Generated:** 2026-10-24 14:36:00
**Source:** G-93 (`docs/audits/operator-decisions-20261024-1430-v17-routing.md`); Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `02ab4b577ce514098539c4f44e92839c287eddc7`

## Context

v17's patch landed as an integration-owner commit at `02ab4b577ce514098539c4f44e92839c287eddc7` (`tools/round_evidence.py`, `tests/test_round_evidence.py`); at that commit `tests.test_round_evidence` passed, ruff and mypy were clean. The row was read by v17's own `Read how` at `02ab4b577ce514098539c4f44e92839c287eddc7` in a disposable `git clone --shared` (status empty afterwards); evidence `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/landed-out/v17-cr01.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-94 | Close pragmatic review v17's finding, delivered without a card? | yes, `landed` | The row below. | Mateusz (G-93) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v17.md#CR-01` | landed | Mateusz (G-93) | landed (G-93): a later writer of a card follows an earlier one when one commit on the ancestry path between their bases holds exactly the earlier writer's final entries | the reading prints `precedes(earlier, later) = False` or a coverage refusal for IMPL-6 again | `02ab4b577ce514098539c4f44e92839c287eddc7` | `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v17/prod_pair.py . /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/records.noindex` | `precedes(earlier, later) = True`; `precedes(later, earlier) = False`; `collection_card_coverage IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-12,IMPL-13 = ok` at `02ab4b577ce514098539c4f44e92839c287eddc7` |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: `docs/audits/pragmatic-review-report-v17.md#CR-01`
- State: `reviewed`
- Evidence: `02ab4b577ce514098539c4f44e92839c287eddc7`
- Next: `wave_driver.py launch-verify` for the first guide
