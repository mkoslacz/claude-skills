# Operator decisions — 16.11.0 cycle: admission of pragmatic reviews v39 and v40, and the repair budget

**Generated:** 2026-11-01 23:49:08
**Source:** Mateusz in this session's chat, 2026-11-01 (Polish, quoted verbatim below); the Litoralul website session's consumer report of 2026-11-01 relayed by `SendMessage` (data, not approval); standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `da9174a1e3bb67744911e9314985ac89e74769ba`

## Context

The 16.11.0 cycle (`docs/impl-guides/review-cycle-delivery-20261101-0950.md`) finished its first implementation attempt and fresh verification (`docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-verify-report-20261101-2325.md`: ten cards verified, IMPL-6 partial). Two toolkit defects surfaced during the attempt and were reviewed off-tree while no commit was allowed, then committed after that verification report:

- `docs/audits/pragmatic-review-report-v39.md`: `launch-outcome` binds a verification report's `Impl guide` field only when the path is a code span. The `impl-verify` template writes it bare, so a template-following verifier produces a report no protected closing outcome can launch from. The Litoralul website session hit it; 39 committed verification reports in this repository carry the bare form. This cycle's own closing outcomes need the fix.
- `docs/audits/pragmatic-review-report-v40.md`: this cycle's first `/session-wrap-up` sweep took 23 min (`list`), 52 min (dry `sweep`) and 44 min (`--apply`). A fixture profile attributes 95% of a classification to a per-run scan of every `lsof` row and to one `for-each-ref --contains` subprocess per clone ref; a wrap-up classifies three times. Mateusz, 2026-11-01: "Ty w ogole skad to 16.8 gb, nie dosc ze zapchales dysk to jeszcze to trwa dwie godzin".

`/add-to-cycle` read both of its conditions at this head: `git diff --cached --name-only` printed nothing, and no wave, close-round or protected owner is in flight (the verification report is committed and the open-set observation `O(1)` is recorded).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-147 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v39.md` | admit, repaired inline | Its single finding is inside the inline-repair bound (`references/inline-repair.md`: one hunk of `tools/wave_driver.py` plus one regression test, prototyped and run green in a clone). The orchestrator commits the fix through `lifecycle_gate_dispatch.py --commit-index --inline-repair` and closes the finding with a `landed` row in a later register; this cycle's closing outcome re-reads it | Mateusz (standing instruction that toolkit defects found while delivering go through `/pragmatic-review` and `/add-to-cycle` into the version being built; recommended option taken by the coordinator) | approved |
| G-148 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v40.md` | admit into the 16.11.0 release as its own delivery | Its fix (+73/−16 in `tools/evidence_retention.py`, six new tests, one `session-wrap-up/SKILL.md` line and its reader) exceeds the inline bound and is not a repair of any card of this cycle's guide, so it is planned by its own `/impl-guide docs/audits/pragmatic-review-report-v40.md low --goal` after this cycle's IMPL-6 repair round closes, delivered and verified before the 16.11.0 release step | Mateusz (same standing instruction and the quoted complaint; recommended option taken by the coordinator) | approved |
| G-149 | May this cycle spend more repair rounds than its round bound of 5? | Mateusz, 2026-11-01: "w razie czego dodaje jeszcze 3 rundy na naprawy jakby cos poszlo nie tak" | The operator budget amendment (`references/package-intake.md`) raising the bound from 5 to 8 is authorized and is applied only if `begin_implementation_attempt` for attempt 6 would otherwise fire `BOUND`: then the Goal doc's `**Round bound:**` line and the parent plan's `**Budget decision:**` change in one committed amendment citing this row. Until then the bound stays 5 | Mateusz | approved |

## Handoff
- Source: `operator chat 2026-11-01 and the Litoralul website session's consumer report`
- Scope: none — this register decides no finding; G-147 and G-148 admit the two reviews into the 16.11.0 release and G-149 authorizes a conditional budget amendment
- State: `reviewed`
- Evidence: `da9174a1e3bb67744911e9314985ac89e74769ba`
- Next: `python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --inline-repair docs/audits/pragmatic-review-report-v39.md#CR-01`
