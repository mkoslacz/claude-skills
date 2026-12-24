# Operator decisions — the consent rule for full gates in reviews is rejected

**Generated:** 2026-12-24 00:26:48 CET
**Source:** the operator, in the session `sessions-review` on 2026-12-24 at 00:15:09 CET: transcript `b4f3f2de-1a8d-4029-a936-9616d18f4bf9`, message `17d7d46c`, origin human, "2x tak". It answers the two numbered questions of the message before it (`64313bce`). The first, verbatim: "**plumbrule:** odrzucić jedno ustalenie z toru jakości? Powstało z błędu w opisie zlecenia i zabraniałoby przeglądom puszczać pełne testy. Zamknąć je możesz tylko Ty." The second is about another project. The lane Q delivery session read both messages in the transcript. That session, in tmux `plumbrule-q`, had put the same question with its two outcomes; the operator did not answer there
**Target:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-03`

`G-491`. The finding asked that a review run a project's full gate only with a consent that its report names.
Nobody had asked for that: the sentence came from the coordinating session's brief, which that session
withdrew (`G-490`, `docs/audits/operator-decisions-20261223-2255-lane-q-gate-wording.md`).

What stays: a report gives the full gate's real exit status, or says "not run" with the reason. That is
`docs/audits/operator-findings-20261223-2255-full-gate-status-q.md#OP-01`, and this decision does not touch it.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-03` | rejected | Mateusz, in the session `sessions-review` on 2026-12-24 at 00:15:09 CET (G-491) | the required consent came from an error in the delivery brief; with it, reviews would run fewer full gates and miss red ones | a review runs a project's gate and that run causes harm |

## Handoff
- Source: `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`
- Scope: `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-03`
- State: `reviewed`
- Evidence: `7ccfbb86437c4418fb23e5cef37958e484812fbf`; `docs/audits/operator-decisions-20261223-2255-lane-q-gate-wording.md`
- Next: `none`
