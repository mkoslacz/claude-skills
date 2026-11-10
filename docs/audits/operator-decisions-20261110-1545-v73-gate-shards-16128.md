# Operator decisions — 16.12.8 admits pragmatic review v73 as an integration repair

**Generated:** 2026-11-10 15:45:00
**Source:** Mateusz's direct answer in this session's chat on 2026-11-10, to the question "Pełny gate 16.12.8 nie przechodzi na tym hoście: CPU dławi do 31–60% i najwolniejsze moduły przekraczają limit 1800 s (kod OK). Jak domknąć wydanie?", choosing the option quoted verbatim: "Shardy teraz (Recommended)" — "Robię v73 (pragmatic review) przed wydaniem: dzielę najwolniejsze moduły (report_content_contract_2, terminal_owner) jako integration repair w tej rundzie i powtarzam close-round. Zmienia kolejność z Twojego 'po wydaniu zrób 2'."; the standing instructions G-162 and G-175
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e7aa9ccd9a559038b41822c6cd2a03ac4b96ecc1`

## Context

The final `close-round 1 c24-16128-w1 --final` of 16.12.8 failed three times at `740408ff` on its `full-gate` step only: `tests.test_report_content_contract_2` was killed at the 1,800 s module bound every time while the host throttled (`CPU_Speed_Limit` 31–60), and in the third run `tests.test_codex_wave` also hit a fake-socket accept timeout. Every executed test of the integrated cards passed. `docs/audits/pragmatic-review-report-v73.md` (CR-01 to CR-05) moves whole TestCases, or test methods no committed reading names, of five modules into new sibling shards that reach the original module by attribute. It keeps the 1,800 s bound, every test, every test body digest and every staged `markdown-*` gate selection. Its patch touches 16 paths, none of them a card file of `docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md`.

`/add-to-cycle` read its conditions at this head: nothing staged; wave `c24-16128-w1` is prepared and its writers committed, and its `close-round` is not running. A full-gate failure of a final wave is repaired by the integration owner inside the round (the 16.12.0 precedent), so v73 enters as that repair rather than as new cards.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-204 | `/add-to-cycle` verdict and route for `docs/audits/pragmatic-review-report-v73.md` (v73 Q1) | admit v73 into 16.12.8 as the integration repair of round `c24-16128-w1` | The v73 patch, committed by the integration owner through `lifecycle_gate_dispatch.py --commit-index --targeted-gate` and declared to the rerun `close-round 1 c24-16128-w1 --final` with one `--integration-path` and `--integration-repair` per touched path, plus this register and the v73 report. CR-01 to CR-05 close as `landed` rows of a later register once the integrated full gate's timing records read as v73's Expected effects say; until then they stay open. v73 Q2 and Q3 are deferred to Mateusz | Mateusz ("Shardy teraz (Recommended)", 2026-11-10; G-162, G-175) | approved |

## Handoff
- Source: `Mateusz's direct answer of 2026-11-10 and the standing instructions G-162 and G-175`
- Scope: none — this register decides no finding; G-204 admits v73 into 16.12.8 as an integration repair
- State: `reviewed`
- Evidence: `e7aa9ccd9a559038b41822c6cd2a03ac4b96ecc1`
- Next: `python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --targeted-gate` on the v73 patch, then `python3 tools/wave_driver.py close-round 1 c24-16128-w1 --final` with the integration paths
