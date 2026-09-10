# Specification — review-cycle enforcement and review evidence

**Toolkit version:** 14.0.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Input:** Operator, 2026-09-10: “Napraw luki, Rob dalej zgodnie z rekomendacją Dodaj brakujace dowody do karpathy i komentarzy”. The preceding readiness assessment is `docs/audits/open-threads-20260910-0841.md`; its original source refs remain authoritative.
**Status:** accepted execution scope — the operator requested the recommended repairs and the missing review evidence; no additional product proposal requires approval.

## Asked for

1. Repair the remaining execution and evidence gaps identified by the readiness assessment, continuing the existing cycle through independent verification and outcome measurement. Prioritise dispatch payload validation, automatic gate/commit/progress handling and readers applied to current artifacts; then Node/TAP, foreign-target operation and memory provenance/retrieval.
2. Add actual evidence of applying all four Karpathy rules and reviewing comment growth to the implemented changes. Bind the evidence to the reviewed source/diff, retain concrete semantic judgments and meaningful failing controls, and avoid a global comment quota or tests that merely count rule names.

## Proposed (not asked for)

None. Routine implementation choices are made within the accepted scope.

## Open questions

D-62 remains deferred: this instruction authorises repairs, not rejection of the new historical Class-C EFF. It does not prevent independent repair work. No push is authorised.

## Out of scope

- Rewriting immutable historical lifecycle artifacts, changing vault manifests or silently repairing old session receipts.
- New registries, lifecycle state stores, a routing matrix copied out of `references/runtime-execution.md`, global comment quotas, or claimed perfect reliability from a green suite.
- Paying for Actions, making the repository public, or changing the permanent local release gate policy.

## Delivery boundaries

The Goal, First guide and Parent cycle remain the existing 20260904-2130 package. Existing IV/VAULT/LCR identities are reused. New independently observable gaps receive ordinary operator findings. Main contains an unrelated untracked learning note; implementation and artifact gates run in a clean isolated checkout, with that note preserved byte-for-byte.
