# Decision register — toolkit defect repair continuous run

**Cycle plan:** `docs/impl-guides/review-cycle-direct-change-20261009-1137.md`
**Goal doc:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261009-1137.md`
**Severity floor:** low
**Start profile:** default
**Generated:** 2026-10-09 11:37:00
**Record rules:** append-only; complete rows written when observed; an empty register is distinct from a missing file. Existing frozen evidence is not rewritten.

**Read back by the loop:** yes — run each entry's exact re-test at every round boundary; append an answer/result instead of rewriting prior entries.
**Guide-me threshold:** 1 unresolved entry; emit the concrete walkthrough when the entry is recorded and at the terminal step, continuing every piece of work that does not depend on the answer.

| # | Gate / card ref | The exact question | Conservative default held while unanswered | Re-test command | Status |
|---|---|---|---|---|---|
| D-01 | add-to-cycle queue — operator request of 2026-10-09, about 13:05 CEST, delegated pipeline stage routing | Mateusz: "a dlaczego integrator idzie na opusie, miał iść na standard, czyli na sonnecie albo haiku do luny w zależności od trybu, to jest zaplanowane? jeśli nie to dodaj do planu". The Claude Workflow → Codex pipeline resolves its integrator and fix stages (task class `synthesis/integration`) and its reviewer stage (`semantic review`) at the `standard/promoted` floor of `references/runtime-execution.md`, which is `claude-opus-5-5` `xhigh` (`tools/workflow_codex.py` `stages`); the request is that these stages follow the card's own tier and profile instead (`standard` → `claude-sonnet-5-5` `xhigh`, `economy` → `claude-haiku-5-5`). Open sub-question: does the reviewer stage follow the card tier too, or only the integrator and fix stages? | The request stays outside this cycle: every pipeline stage keeps the contract floor until the request is admitted, and no card or guide of this cycle changes. | `git diff --cached --name-only` prints nothing and the stage table's latest phase reads `success` or `blocked`; then admit it through `/operator-brief` as an ordinary source report. | queued |

No operator gate fired at package emission. The operator's answers given before emission are recorded where they bind, not here: the execution-runtime act is `docs/impl-guides/review-cycle-direct-change-20261009-1137.md#X-01`, the round budget is the plan's `**Budget decision:**`, and the activation terms are the plan's `## Scope`. None of them answers a later gate, and no finding-decision row, version bump, scope change or release act is inferred from the continuous-mode instruction.
