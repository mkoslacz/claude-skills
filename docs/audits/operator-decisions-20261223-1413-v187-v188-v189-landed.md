# Operator decisions — v187 CR-01, v188 CR-01 and v189 CR-01 repaired by one direct commit and closed landed

**Generated:** 2026-12-23 14:13:31
**Source:** the operator's message of 2026-12-23 09:36 in the tmux session `sessions-review` (`37d4f7e0`), read there by this session: "skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy, zaczynajac od czekania, bo na tym najwiecej tracimy teraz w czasie", and the commissions of the coordinating session (tmux `plumbrule-review`) of the same day. The operator's message orders repairs of the waiting in general. **It names none of the three defects below, and the operator was not asked about the rows.** The coordinating session says it told the operator about the narrowing under v187; no answer had reached this session when this was written.
**Target:** branch `claude/severity-scale-20261223`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-476 | Route and closure for `docs/audits/pragmatic-review-report-v187.md#CR-01` and `docs/audits/pragmatic-review-report-v188.md#CR-01` | both repaired by the P1 route of `references/inline-repair.md` (`--commit-index --targeted-gate`) in the commit below and closed `landed` | that commit and the two rows | this delivery session, on the coordinating session's commission and under the operator's general order; not the operator's own answer | approved |
| G-477 | Route and closure for `docs/audits/pragmatic-review-report-v189.md#CR-01` | repaired in the same commit, so one full gate covers all three, and closed `landed`. A pool no wider than one slot takes no slot, and 31 more statements are accepted: both answers are the coordinating session's | that commit and its row | this delivery session, on the coordinating session's commission and under the operator's general order; not the operator's own answer | approved |

**What v187 narrows.** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02`, whose mechanism the operator accepted on 2026-12-19, says: "As the last step of a `close-round` that exits 0 for wave *k*, the toolkit appends the guide's row with" the collected cell in `impl`; its acceptance says: "A two-wave fixture commits both end rows and the final close still exits `ok` (A-01)." The second end row of such a round is no longer written. Rows of every wave but the last stay. If the operator objects, that part alone is reverted.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v187.md#CR-01` | landed | the coordinating session's commission, under the operator's general order to repair the waiting; the operator's message does not name this defect (G-476) | landed (G-476): a final close commits nothing after its gates, so `gate-reuse` admits its run once the implementation report is committed, and still refuses after a source change | a verifier repeats the whole suite although only the implementation report was committed since the close, or someone needs the last wave's collected row | `f04d8564b843f2bfa89be4b35002842037862d00` | `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_the_verifier_reuses_the_final_close_gate_after_the_report_commit` from the toolkit root; the observable is unittest's own result line, an exact structural reading | At `f04d8564b843f2bfa89be4b35002842037862d00^`: `FAILED (errors=1)` (the test is absent). At `f04d8564b843f2bfa89be4b35002842037862d00`: `OK`. The commit's targeted gate read `Ran 7658 tests in 887.2s across 197 modules (0 failed)` |
| `docs/audits/pragmatic-review-report-v188.md#CR-01` | landed | the coordinating session's commission, under the same general order (G-476) | landed (G-476): the two texts tell whoever runs both whole-tree gates by hand to start them in one script under one hold | a verifier's quality gate again waits behind another session after its own suite | `f04d8564b843f2bfa89be4b35002842037862d00` | `git grep -cF -e 'in one script that' -e 'calls in one script' -- impl-verify/SKILL.md references/full-measurements.md` from the toolkit root — proxy: a line holding one of the two instructions' phrases; negative control: a planted line `Run each gate in its own script.` in `references/full-measurements.md` -> not printed | At `f04d8564b843f2bfa89be4b35002842037862d00^`: nothing, exit 1. At `f04d8564b843f2bfa89be4b35002842037862d00`: `impl-verify/SKILL.md:1` and `references/full-measurements.md:1`. The commit's targeted gate read `Ran 7658 tests in 887.2s across 197 modules (0 failed)` |
| `docs/audits/pragmatic-review-report-v189.md#CR-01` | landed | the coordinating session's commission, under the same general order (G-477) | landed (G-477): the module pool holds the host's slots by how many modules run at once, whoever starts it, and a pool no wider than one slot takes none | a wide pool of the runner runs beside a whole gate, a check of up to one slot waits for the host, or several short runs at once load the host | `f04d8564b843f2bfa89be4b35002842037862d00` | `python3 -m unittest tests.test_host_gate_lock.ModulePoolTests.test_a_wide_pool_waits_for_a_whole_gate_and_a_short_one_does_not` from the toolkit root; the observable is unittest's own result line, an exact structural reading | At `f04d8564b843f2bfa89be4b35002842037862d00^`: `FAILED (errors=1)` (the test is absent). At `f04d8564b843f2bfa89be4b35002842037862d00`: `OK`. The commit's targeted gate read `Ran 7658 tests in 887.2s across 197 modules (0 failed)` |

## Checks before the commit

- The first gate of v187 and v188 alone was red: `Ran 7651 tests in 789.8s across 197 modules (4 failed)`. Three chain modules read the integration commit at `HEAD~1`, below the row that is gone, and one text rule found a toolkit path without its `<resolved-toolkit>/` prefix. Both causes were repaired; nothing had been committed.
- Before the second gate, 23 modules that read these files or the commit order ran on the same bytes: `Ran 1787 tests in 274.4s across 23 modules (0 failed)`.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v187.md`, `docs/audits/pragmatic-review-report-v188.md`, `docs/audits/pragmatic-review-report-v189.md`
- Scope: `docs/audits/pragmatic-review-report-v187.md#CR-01`, `docs/audits/pragmatic-review-report-v188.md#CR-01`, `docs/audits/pragmatic-review-report-v189.md#CR-01`
- State: `reviewed`
- Evidence: `f04d8564b843f2bfa89be4b35002842037862d00`
- Next: `none`
