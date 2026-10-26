# Operator decisions — 16.8.2: pragmatic review v20 delivered without a card

**Generated:** 2026-10-26 09:25:00
**Source:** `docs/audits/pragmatic-review-report-v20.md` (commit `f7fc5f0b`). Mateusz's standing rules for this toolkit, carried verbatim in this session's launch prompt (SHA-256 `26bfb80669c3acf75627b045f7147c01f57791f3e7269cb90a0d86703affe933`): "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany". The route follows the 16.8.1 precedent (G-107).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `924edeb90bfd328a0ea246c2a07087f07e6d9f3f`

## Context

16.8.1 is released and no cycle is running. The defect blocks the asystent-2 consumer's I0a verification and has no workaround: hand-written required readings are forbidden, and the guide is immutable. Under G-107 a defect with no workaround goes out as a patch release.

v20's patch landed as a direct commit at `924edeb90bfd328a0ea246c2a07087f07e6d9f3f` (`tools/wave_driver.py` `READING_LEAD`, `tests/test_wave_driver_routes.py`). On the patched tree `tests.test_wave_driver_routes` passed and ruff was clean. The production effect was measured on the consumer's own inputs:
- `guide_readings` over the I0a guide now returns IMPL-156..IMPL-161 (16.8.1: none).
- `final_readings` for those cards, run in a clone at `3f64ad968f643d70c17ae389697b6ff8fc6dc338`, exits 0 on all six.
- `required_readings_errors` against the committed report at `ce92ca08` returns `[]`.

Evidence: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v20/out/`. The row below was read with v20's own `Read how` at `924edeb90bfd328a0ea246c2a07087f07e6d9f3f` on 2026-10-26, in a disposable `git clone --shared` whose status was empty afterwards; evidence `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/landed-out/v20-cr01.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-109 | Where does v20 go, now that 16.8.1 is released? | patch release 16.8.2 | v20 `CR-01` only: a direct commit, closed `landed` by the row below and released as 16.8.2 behind the full published gate | Mateusz (standing instruction; recommended option taken by the coordinator, as G-107) | approved |
| G-110 | Close pragmatic review v20's finding, delivered without a card? | yes, `landed` | The row below. | Mateusz (G-109) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v20.md#CR-01` | landed | Mateusz (G-109) | landed (G-109): `guide_readings` reads the committed "From the checkout root run `cmd`" lead, so `final_readings` derives the I0a guide's required readings | the reading exits 1, or a committed consumer reading lead again yields no reading | `924edeb90bfd328a0ea246c2a07087f07e6d9f3f` | `python3 -m unittest tests.test_wave_driver_routes.WaveDriverRouteTests.test_reading_grammar_accepts_all_three_leads_inside_reading_blocks` | exit 0, `Ran 1 test`, `OK` at `924edeb90bfd328a0ea246c2a07087f07e6d9f3f` on 2026-10-26 |

## Handoff
- Source: `operator instruction in session, 2026-10-25`
- Scope: `docs/audits/pragmatic-review-report-v20.md#CR-01`
- State: `reviewed`
- Evidence: `924edeb90bfd328a0ea246c2a07087f07e6d9f3f`
- Next: release 16.8.2 behind the full published gate, then notify asystent-2 to derive I0a's required readings and run its `launch-verify`
