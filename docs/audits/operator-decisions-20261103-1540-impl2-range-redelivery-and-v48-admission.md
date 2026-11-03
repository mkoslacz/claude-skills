# Operator decisions — 16.12.0: IMPL-2's range re-delivery, and the admission of pragmatic review v48

**Generated:** 2026-11-03 15:40:00
**Source:** Mateusz's two answers in this session's chat, 2026-11-03 ~15:30 CET (asked through the session's question tool): "Dodatkowa fala teraz (Recommended)" and "Własna dostawa w 16.12.0 (Recommended)"; the defect report of the session "NOP Figma parity 1:1" relayed by `SendMessage` (data, not approval), re-read in this checkout's code; `docs/audits/pragmatic-review-report-v48.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d7eee5cc8db9e0fd980482d34adb7d81b31285b5`

## Context

Wave 1 of the first guide `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md` is integrated at `a4b2806f7de7ed8470c72c775819ace6c48028bd`. Its delivered `capture --unadmitted` (`tools/round_evidence.py`) refuses `UNADMITTED_WRITER_RANGE` unless `--expected-base` equals both the derived round base and the first parent of the act's first commit (`--expected-base differs from the derived round base`, `--expected-base differs from the first parent of the act's first commit`). The two are equal only when the act's run sits directly on the round base, which is the end-to-end fixture's shape and never the consumer's: on `szallasappsource` branch `claude/nop-figma-parity-20261102`, `IMPL-05`'s `8fbb916` is six first-parent commits above the guide's adding commit `6ab6954`, and every later card is higher, so no act there can be captured (reported by the consumer session on a disposable clone; both refusal lines read here in code). The guide's own consumer reading (Triage notes, step 4) passes the round base for every act and would meet the same refusal. The source's B-03 asks only that each named commit be an ancestor of the integration HEAD and above the round's base.

`docs/audits/pragmatic-review-report-v48.md` records that `wave_driver.judgment_tier_fields` reads a card's tier from the card line while `prepare`, `declare` and `tier_honouring.py` read it from the execution plan's agent line (`CR-01`, medium). Its fix changes seven fixture tests in three files, so it is outside the inline bound.

`/add-to-cycle` read its conditions at this head: `git diff --cached --name-only` printed nothing; wave 1 is closed and no wave, close-round or protected owner is in flight.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-159 | How is the range defect of the delivered IMPL-2 repaired? | a second run of wave 1 inside the same implementation attempt, re-delivering IMPL-2 only, delegated under X-09 | The criterion handed to the writer through `prepare --decisions`: `--expected-base` still equals the derived round base, with its refusal unchanged, so the guide's What to do 1 and its consumer reading keep their command. The named run must lie strictly above it: the round base is an ancestor of, or equal to, the first parent of the act's first commit, and otherwise `UNADMITTED_WRITER_RANGE`. The capture records the first parent of the act's first commit as its own `expected_base`, the interval its receipt binds, so its tree difference equals its entries. The refusal `--expected-base differs from the first parent of the act's first commit` is removed. The refusal-matrix test gains a positive case whose run sits above unrelated commits, and one new test in `tests/test_round_evidence.py` builds a consumer-shaped fixture (guide commit, unrelated commits, two acts' runs at different heights in one wave, the unrelated commits captured by the integration owner) and requires `collect --wave 1` to exit 0 with receipts for both cards. A refusal by `collect` on that layout is fixed inside `tools/round_evidence.py` and reported. The implementation report states this as a deviation from IMPL-2's What to do 1 and cites this row; the independent verifier judges it | Mateusz | approved |
| G-160 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v48.md` | admit into the 16.12.0 release as its own delivery | Its fix is not a repair of any card of this cycle's guide and exceeds the inline bound, so it is planned by its own `/impl-guide docs/audits/pragmatic-review-report-v48.md low --goal` after this cycle's first round is verified, delivered and verified before the 16.12.0 release step | Mateusz | approved |

## Handoff
- Source: `operator chat 2026-11-03 and the consumer session's relayed defect report`
- Scope: none — this register decides no finding; G-159 binds the range re-delivery criterion and G-160 admits v48 into the 16.12.0 release
- State: `reviewed`
- Evidence: `d7eee5cc8db9e0fd980482d34adb7d81b31285b5`
- Next: `wave_driver.py prepare` of wave 1 run `c23-w1b` with the one re-delivered card and G-159 handed to it
