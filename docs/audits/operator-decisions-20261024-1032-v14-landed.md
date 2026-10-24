# Operator decisions — 16.7.0: pragmatic review v14 delivered without a card

**Generated:** 2026-10-24 10:32:00
**Source:** G-86 and G-87 (`docs/audits/operator-decisions-20261024-1022-v14-routing.md`); Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d840eeb1c74f1620ec94c2edd593ab4476733571`

## Context

v14's combined patch landed as an integration-owner commit at `d840eeb1c74f1620ec94c2edd593ab4476733571` (`tools/wave_driver.py`, `tests/test_wave_driver.py`); at that commit `python3 -m unittest tests.test_wave_driver` read `Ran 259 tests … OK`, ruff and mypy were clean. Each row below was read by its finding's own `Read how` at `d840eeb1c74f1620ec94c2edd593ab4476733571` in a disposable `git clone --shared` (status empty afterwards); evidence `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/landed-out/v14-cr01.txt` and `v14-cr02.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-88 | Close pragmatic review v14's two findings, delivered without a card? | yes, `landed` | The rows below. | Mateusz (G-86) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v14.md#CR-01` | landed | Mateusz (G-86) | landed (G-86): a close publishes its collection only after a successful collect and keeps the run's earlier valid collection on refusal (G-87) | the reading prints `refused-rerun: … collect.json=absent` again | `d840eeb1c74f1620ec94c2edd593ab4476733571` | `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v14/rerun_replay.py . refused-rerun cure-rerun unmoved` | `refused-rerun: close=failed failed=collect … capture=8cf648f20cef collect.json=identical`; controls `cure-rerun: close=ok … collect.json=replaced`, `unmoved: close=ok … collect.json=replaced` at `d840eeb1c74f1620ec94c2edd593ab4476733571` |
| `docs/audits/pragmatic-review-report-v14.md#CR-02` | landed | Mateusz (G-86) | landed (G-86): a close-round rerun whose head contains a later run of the guide stops by name before integrate | the reading prints `moved-past-later-runs: close=failed failed=collect` again | `d840eeb1c74f1620ec94c2edd593ab4476733571` | `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v14/rerun_replay.py . moved-past-later-runs after-bad-rerun cure-rerun unmoved` | `moved-past-later-runs: close=failed failed=integrate detail="WAVE_DRIVER_RERUN: HEAD contains attempt1-wave1-repair1, attempt1-wave3, attempt1-wave3-repair1, prepared after this run integrated; …"`, `after-bad-rerun` the same; controls `cure-rerun` and `unmoved` `close=ok` at `d840eeb1c74f1620ec94c2edd593ab4476733571` |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: `docs/audits/pragmatic-review-report-v14.md#CR-01`, `docs/audits/pragmatic-review-report-v14.md#CR-02`
- State: `reviewed`
- Evidence: `d840eeb1c74f1620ec94c2edd593ab4476733571`
- Next: the first guide's implementation report
