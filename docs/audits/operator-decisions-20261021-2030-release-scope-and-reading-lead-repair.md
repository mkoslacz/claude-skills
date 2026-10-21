# Operator decisions — 16.6.0 release scope and the reading-lead fix inside IMPL-2's repair

**Generated:** 2026-10-21 20:30:00
**Source:** operator instruction in session, 2026-10-21 (Claude Code session `2a383cbd-3e54-4d39-a855-11768c63f1f9`) — Mateusz wrote "Ad Decyzja to wszystko dajmy do 16.6.0" answering whether a 16.5.1 release follows cycle B's attempt 3, and earlier for this cycle "nie pytaj tylko działaj"; the orchestrator takes the verifier's named route for G-31 and records it here
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `1849d481a6a229e446b59384a2a03535159d76f0`

## Context

Cycle B's attempt 3 verification `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-1924.md` verified `IMPL-1` and `IMPL-3` of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md` and left `IMPL-2` partial: its live Definition of Done 3 (this round's own `close-round --final` writes the readings rows) could not run, because `wave_driver.READING_LEAD` does not read the lead `From the toolkit repository root:` that impl-guide copied verbatim into this guide (its `IV-01`, Integration gap, `tools/wave_driver.py`). `resume` admits a same-guide selective repair of `IMPL-2` (attempt 4 of 5); `IV-01` is not a Probe defect, so the measurement-correction supplement does not apply, and the verifier states the repair cannot succeed unless an operator decision brings `IV-01`'s reader fix into it. `tools/wave_driver.py` is `IMPL-2`'s own file.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-30 | Is a 16.5.1 release cut after cycle B's attempt 3? | no — everything ships in 16.6.0 | Cycle B's attempt-3 and later fixes (`IV-01` committed recovery from repository bytes for asystent-2, `IV-02`, `IV-03`, the reading-lead fix) and the queued next round (the DIX global-gate continuation, the SPA `launch-outcome` blocker, one-run wave close, the accepted pragmatic-review subtractions) are released together as 16.6.0 after their own verification. No 16.5.1 tag, install or consumer note. | Mateusz | approved |
| G-31 | May the same-guide repair of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md#IMPL-2` also carry `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-1924.md#IV-01`'s recommended reader fix? | yes | The repair writer of `IMPL-2`, inside its owned files `tools/wave_driver.py` and `tests/test_wave_driver.py`, makes `guide_readings` read every lead the toolkit's own report writers emit — `From the toolkit repository root:` included — keeping the three accepted leads and the refusal for a selected card without a reading, with a regression test. The attempt's own `close-round --final` must then write this guide's three readings rows itself (`IMPL-2`'s Definition of Done 3). `IV-01` itself is not closed by this decision; its closure is decided after the repair's verification. | Mateusz (standing instruction; verifier-named route) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-21`
- Scope: none — this register decides no finding; it records the release scope and one repair criterion
- State: `reviewed`
- Evidence: `1849d481a6a229e446b59384a2a03535159d76f0`
- Next: `/start-impl docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md IMPL-2 docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-1924.md`
