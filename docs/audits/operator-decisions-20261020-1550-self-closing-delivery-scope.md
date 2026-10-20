# Operator decisions — self-closing delivery scope after the pragmatic review

**Generated:** 2026-10-20 15:50:14
**Source:** operator answers in session, 2026-10-20 ~15:20 — Mateusz asked "czy nie przekombinowaliśmy już tego skoro sami w repo toolkitu próbujemy piąty raz?", then "Zrob ten review czy nie przekombinowane i kontynuuj"; to the three questions on `docs/audits/pragmatic-review-report-v3.md` he answered "Tak, wszystkie CR (Recommended)", "rejected: zastąpione (Recommended)" and "Usuń (Recommended)"; to the guide's two OP-11 questions he answered "B: jeden stand-in na plik (Recommended)" and "Podnieś sufit osobnym commitem (Recommended)"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `24ed50d68df1d99d79e4c99bce08e07ea84b7159`

## Context

The pragmatic review `docs/audits/pragmatic-review-report-v3.md` priced the delegated wave-close pipeline after repair round 3 of the delegation, readiness and cost cycle needed five `close-round` attempts for one card. It proposes six subtractions (CR-01..CR-06) and finds that two findings of the next cycle's source `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md` add recovery routes to code a subtraction deletes: OP-04 (the wave gate should admit chained integration writers the way `collect` does) is superseded by CR-04 (delete the wave gate's own overlap rule, leaving `collect` its single owner), and OP-21 (honouring should read a launcher that chained `wait` into its launch call) is superseded by CR-05 (delete `_launcher_started` and the brief parsing; honouring reads the launcher `retain` kept). The review measured that OP-21's requested fix alone would still have refused run `rr3-w2`, whose launcher appended `; echo LAUNCH_DONE_RC=$?` and rewrote the path as `$R/…`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| P-01 | Do the pragmatic review's subtractions join the next cycle? | all CR | `docs/audits/pragmatic-review-report-v3.md` CR-01..CR-06 become the second source of the self-closing delivery cycle's guide, carded as subtractions beside the 1434 source's findings | Mateusz | approved |
| P-02 | What happens to OP-04 and OP-21? | rejected, superseded | the two finding decisions below; no card plans either | Mateusz | approved |
| P-03 | Is the `re-test` step deleted (CR-03) although an earlier guide card asked to keep it live? | delete | CR-03 is carded as a deletion; the integration lane is the one re-test | Mateusz | approved |
| P-04 | How broad is the reachability rule of the self-closing delivery guide's OP-11 card (its `Decision needed` D1)? | B: one stand-in per reading file | every bespoke reading with an after-clause needs a recorded positive control, and one stand-in may serve every row of the same reading file | Mateusz | approved |
| P-05 | The OP-11 rule grows `references/review-lifecycle.md` by about 600 B against 63 B of 1.10-floor room in the experience family (its `Decision needed` D2) | re-floor in its own commit | before the card's wave, the experience and delivery family ceilings are re-floored in their own commit through `tools/context_budget_rerecord.py`, as `3d8e8bf` did; the card then grows the file | Mateusz | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-04` | rejected | operator | Superseded by `docs/audits/pragmatic-review-report-v3.md#CR-04`: instead of teaching the wave gate's own overlap rule `collect`'s sequential-delivery proof, the copy is deleted and `collect` stays the single owner of path ownership, so the refusal OP-04 measured cannot arise. | the wave gate again refuses a path ownership `collect` admitted |
| `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-21` | rejected | operator | Superseded by `docs/audits/pragmatic-review-report-v3.md#CR-05`: `_launcher_started` and the brief parsing are deleted and honouring reads the launcher record `retain` already identified, so no launcher Bash text is parsed; OP-21's requested reader would still have refused run `rr3-w2`. | honouring again refuses a launcher the orchestrator started |

## Handoff
- Source: `operator answers in session, 2026-10-20`
- Scope: `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-04`, `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-21`
- State: `reviewed`
- Evidence: `24ed50d68df1d99d79e4c99bce08e07ea84b7159`; `docs/audits/pragmatic-review-report-v3.md`
- Next: `/impl-guide docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md low --goal` with `docs/audits/pragmatic-review-report-v3.md` as the second source
