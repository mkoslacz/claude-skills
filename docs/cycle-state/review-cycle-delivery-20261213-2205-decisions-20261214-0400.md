# Decision register — B-13 delivery cycle

**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20261213-2205.md`
**Goal doc:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261213-2205.md`
**Severity floor:** low
**Start profile:** default
**Generated:** 2026-12-14 04:00:00
**Record rules:** append-only; complete rows written when observed; existing frozen evidence is not rewritten.

| # | Gate / card ref | The exact question | Decision held | Re-test command | Status |
|---|---|---|---|---|---|
| D-01 | `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md#IMPL-2`, round 2 in-round repair redispatch | May the IMPL-2 repair writer edit `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`, `tools/attempt_identity.py` and `tests/test_attempt_identity.py`, which the card's declared Scope omits? | Yes, for missing item (b) only: a round resumed after a pre-verify `GLOBAL_GATE` stop must reserve its writer dispatch under the default `Internal redispatch limit` instead of being counted as the stopped attempt's extra cycle. Source: the round-1 verification `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-verify-report-20261214-0311.md` places the dispatch gap in `tools/inner_redispatch.py` and `tools/attempt_identity.py` and names them as the repair's scope correction; the round-2 writer (commit `fc8b748e`) returned IMPL-2 `FAILED` for that path alone. This is a coordinator scope correction of an existing card, decided under the operator's instruction to continue autonomously; it admits no new finding and changes no source requirement. `tools/inner_redispatch.py` was last changed by the verified IMPL-4; its next verification re-measures IMPL-4 if that scope changes. | `git diff --name-only fc8b748e HEAD -- tools/inner_redispatch.py tools/attempt_identity.py tests/test_inner_redispatch.py tests/test_attempt_identity.py` | decided — coordinator |
