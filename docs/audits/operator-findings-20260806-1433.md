# Operator findings — re-verification re-measures a whole guide to close one card

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 14:33
**Source:** operator request (working session, 2026-08-06)
**Artifacts under review:** `impl-verify/SKILL.md`, `review-cycle/SKILL.md` at `2e21148`

One finding, raised by the operator after watching a verification round cost ten agents to close a
guide in which six of seven cards were already `verified`. It is a **toolkit** finding, not a
`design-prototype` one, so planning it alongside `docs/audits/operator-findings-20260806-1300.md` and
`docs/audits/operator-findings-20260806-1400.md` widens that round past its original subject.

The finding is not "add a scoping feature". The scoping is **already legal** under the existing
closure rules; what is missing is the sentence saying so, and one sentence saying what must *not* be
scoped away with it.

## Findings

| ID | Severity | Subject | Finding |
|----|----------|---------|---------|
| OP-01 | ⚠️ med. | `impl-verify/SKILL.md`, `review-cycle/SKILL.md` | **The re-measurement branch and the procedure it hands off to disagree about scope, inside one file, and the expensive reading wins.** `impl-verify/SKILL.md:63` — shipped this round — says re-measurement re-measures "**the card's** own DoD against the current tree", singular, meaning the `partial` card. `impl-verify/SKILL.md:77`, the procedure that branch tells the reader to run, says "For **EVERY** IMPL-{N} card from the guide, perform verification." A reader who takes the branch and then follows Step 2 re-verifies everything. Measured cost of doing exactly that on this repository at `254b13f`: ten agents, 1,377,957 subagent tokens and ~27 minutes to reach a result in which **six of seven cards were already `verified` in a committed report** and the round's only open work was one card's two report-only bullets. The waste repeats every re-measurement iteration, and the goal loop exists to iterate. **The machinery already permits the cheap reading** and nothing says so: `not checked` is an allowed `## Card verification` outcome (`impl-verify/SKILL.md:220`), closure is an optimistic union so an earlier committed `verified` still closes its card, and `not checked` is explicitly an abstention outside the downgrade rule — so a scoped re-verification that abstains on the cards it did not re-measure is already correct today, not a new mechanism. **What must not be scoped away is the regression sweep, and this is the half a naive fix gets wrong.** The `IV-nn` downgrade rule exists precisely because a card an unchanged committed report marked `verified` can be regressed by later work — including by the repair made for the `partial` card. A re-verification that never looks at the other cards cannot emit the row that rule requires, so "only check what needs repeating" is safe for the **per-card DoD walk** and unsafe for the **holistic audit**. The selection rule that keeps both true is derivable rather than judged: re-measure a card when it is not `verified`, **or** when any file in its declared `#### Scope` changed since the commit the report that verified it names. Everything else abstains as `not checked`; the full suite, the full gate block and the regression section run whole, every time. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-1433.md#OP-01` | whether `impl-verify` states a scope for a re-measurement pass, and whether the regression sweep is exempted from that scope | read `impl-verify/SKILL.md` from the re-measurement branch through `### Step 2` and `### Step 3`, and `review-cycle/SKILL.md`'s `delivery` pipeline branch, for a rule naming which cards are re-measured and which abstain | the branch says "the card's own DoD" (singular) at `impl-verify/SKILL.md:63` while `:77` says "For EVERY IMPL-{N} card"; **no** sentence in either file scopes a re-measurement pass, names `not checked` as the abstention for a card deliberately not re-measured, or exempts the holistic regression audit from any such scoping |

## Notes for whoever plans this

- **The cheap half and the dangerous half must land together.** A card that adds the scoping sentence
  without the regression-sweep exemption makes the toolkit faster and blinder in the same commit, and
  the blindness is exactly the failure mode the `IV-nn` downgrade rule was written for. If only one
  half can be written, write neither.
- **`IV-06` of
  `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416.md`
  is adjacent and should be planned with this one.** It records that the branch's fourth edge case —
  `not checked` is an abstention, not a `partial`, and sits outside the branch entirely — is stated
  in neither file. That sentence is the vocabulary this finding needs in order to say what a
  non-re-measured card records. Two cards writing about `not checked` in the same file, separately,
  is how a file acquires two half-answers.
- **The guard already enforces the shape a scoped pass must keep**: `finding_guard.py` requires every
  verification to cover its guide, so a scoped report still emits one `## Card verification` row per
  card. The scoping changes the *outcome* in the abstained rows, never the row count — a card that
  drops rows fails the check, and that is the correct failure.
- The selection rule's second clause needs the verifying report's own commit, which every report's
  `## Verification moment` already records — so it is derivable from artifacts that exist, with no
  new state. Do not introduce a manifest, cache or sidecar to hold it.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `2e21148` — measured against `impl-verify/SKILL.md` and `review-cycle/SKILL.md` at that commit; the cost figure is this session's own verification round over `254b13f` (10 agents, 1,377,957 subagent tokens, 6 of 7 cards already `verified`)
- Next: `/impl-guide docs/audits/operator-findings-20260806-1433.md`
