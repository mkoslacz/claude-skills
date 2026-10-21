# Operator decisions — the reading-lead fix landed inside IMPL-2's repair

**Generated:** 2026-10-21 23:14:42
**Source:** operator instruction in session, 2026-10-21 (Claude Code session `2a383cbd-3e54-4d39-a855-11768c63f1f9`) — Mateusz's standing instruction for this cycle "nie pytaj tylko działaj", and register `docs/audits/operator-decisions-20261021-2030-release-scope-and-reading-lead-repair.md` (G-31: "`IV-01` itself is not closed by this decision; its closure is decided after the repair's verification")
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `5ea8a7bde853a45048041638ef201b606a8efba1`

## Context

`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-1924.md#IV-01` found that `wave_driver.READING_LEAD` did not read the lead `From the toolkit repository root:`, so `close-round --final` refused this guide's readings. Under G-31 the attempt-4 repair of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md#IMPL-2` carried the recommended reader fix inside its own files; it landed in `21706400`. The protected verification `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md` verified `IMPL-2` on every Definition of Done bullet — the final close's own `readings` step wrote the card's row — and re-measured the fix (64 of 64 cards with a reading block across the five guides stamped since 2026-10-19 now yield their reading, 62 before), but carried `IV-01` as a holistic target because no card planned it. No card plans it now, and the work is done, so it closes as `landed`.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-1924.md#IV-01` | landed | operator | The recommended fix went in as part of `IMPL-2`'s attempt-4 repair (G-31): `READING_LEAD` accepts `Read how:` or any colon-ended `From the … root …:` lead, the three earlier leads and the refusal for a selected card without a reading are unchanged, and a regression test pins it. The protected verification `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-2253.md` measured it independently and emitted no new finding. | a toolkit report writer emits a reading lead outside the `Read how:` / `From the … root …:` family, or `close-round --final` again refuses a selected card whose guide carries a reading | `21706400214766ea9f9ee4d98ba185c4d9767fa6` | From the repository root: `python3 -B -c "import sys,pathlib;sys.path.insert(0,'.');from tools import wave_driver as w;g=pathlib.Path('docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md').read_text();print(sorted({c for c,_ in w.guide_readings(g)}))"` — at `21706400^` (`4f5e841f`) it prints `['IMPL-3']` | `['IMPL-1', 'IMPL-2', 'IMPL-3']` at `21706400` and at `5ea8a7bde853a45048041638ef201b606a8efba1` |

## Handoff
- Source: `operator instruction in session, 2026-10-21`
- Scope: `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-1924.md#IV-01`
- State: `reviewed`
- Evidence: `5ea8a7bde853a45048041638ef201b606a8efba1`
- Next: none — cycle B's observation O(4), then its closing outcome
