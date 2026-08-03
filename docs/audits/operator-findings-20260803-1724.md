# Operator findings — the lifecycle verifies conformance and never verifies effect

*claude-skills v5.7.0*

Operator observation, 2026-08-03, raised while requesting
`/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`:

> *wydaje się, że brakuje nam skilla takiego jak mamy redo code review ale na dowolny raport,
> z konwersacji, z uxu, z produktu. bo teraz mamy review → raport → impl guide → implementacja
> i weryfikacja implementacji. A jak coś ustalimy w konwersacji i z tego zrobi się raport z którego
> potem impl guide, to realnie nie sprawdzamy nigdy czy implementacja, nawet poprawna, osiągnęła
> cele biznesowe.*

Correct, and the gap is measured below — in this round's own artifacts, not hypothetically. The
lifecycle's guarantee is that nothing is lost between a finding and a card. It has no guarantee at
all about whether the delivered card achieved the thing the finding wanted.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | `references/review-lifecycle.md:13-15,52-62,111-112`; `impl-verify/SKILL.md` (PROCEDURE Steps 2–3); `redo-code-review/SKILL.md:3-10`; `references/finding_guard.py:806-829` | **Every closure in the toolkit is a conformance closure.** A finding closes on an independent `verified` outcome, and `impl-verify`'s definition of `verified` is DoD conformance plus a code-quality holistic audit — the card said do X, X exists, tests pass. `Handoff`'s `Evidence` field is defined as "exact commit and strongest test/report reference" (`review-lifecycle.md:112`), which is conformance evidence by construction. `finding_guard.py` derives exactly three open states (`unplanned`, `not attempted`, `verification open`) and none of them expresses "delivered, but the effect the finding claimed is not there". The one skill that re-asks the original question against the current artifact is `redo-code-review`, and it re-asks it **only through the code-review lens, only against a previous code-review report**. There is no counterpart for `ux-review`, `product-review`, `conversion-review`, `legal-review`, `vault-review`, or — the operator's actual case — a report born in conversation as `docs/audits/operator-findings-*.md`. For those, the chain report → guide → implementation → verification terminates permanently at conformance. Re-running the source review skill is not a substitute: it audits the current state with no knowledge of which findings a guide claimed to fix, and this repository's own rule mints a **new identity** for a persisting finding in every audit version, so a recurrence arrives looking like unrelated new work while the original ref closed on conformance. **Measured in this round, three times.** (1) `IMPL-20` (source `CR-38`) met every DoD bullet and will close `CR-38`, while the routing defect it exposed persists and is recorded only as `known_limit` with exact scores — `impl-guide` scores **0.0** against an outcome-phrased paraphrase of its own purpose and loses to `latest-changes-review` at 1.0; `ux-review` scores **0.155** against a 1.44 winner. The finding's purpose was routing evidence that reflects how a user actually writes; that purpose is measurably unmet at the moment the finding closes, and `known_limit` creates no addressable identity, so nothing will ever bring it back. (2) `IMPL-26` (source `OP-03`, `operator-findings-20260803-1424.md`) closed a finding whose entire subject was a 39,579 B mandatory invocation path, by recording a reviewed exemption. The decision is legitimate and measurement-led — and `design-prototype/SKILL.md` is still 39,579 B. The cost the finding was about is unchanged, the finding closes, and no derivation will ask again. (3) `IMPL-14` (source `CR-39`) states its own purpose in the guide's triage table: *"The card exists so the ref can be closed rather than staying open forever"* (`…-1430.md:57`) — closure as bookkeeping, written down honestly, with nothing in the graph able to notice. | A skill that verifies **effect**, not conformance — provisional name `outcome-review`, sitting beside `impl-verify` rather than replacing it, and following the same discipline the review skills already use (evidence separated from hypothesis; a missing observation is never evidence of success). It takes an explicit source report path plus the verification report that closed its findings, and for each closed finding independently re-measures the state the finding was about **against the current artifact** — the running product for `ux-review`/`conversion-review`, the emitted reports and payloads for the toolkit's own findings, the vault for `vault-review`. Its output is a report in the existing `## Findings` shape whose rows are the deltas: *closed on conformance, effect not achieved*, each with the measurement that decided it. It must never mutate a prior verification outcome — the regression travels forward as a new finding row, exactly as the `IV-nn` downgrade rule already requires. **The load-bearing half is upstream of the skill, though, and must ship with it:** an outcome check needs something falsifiable to check against, and findings today are not required to state one. A finding says what is wrong and recommends a fix; nothing obliges it to state the observable that would show the fix worked. So `references/review-lifecycle.md` needs one added obligation — every emitted finding carries an **expected effect**: the observable, and how it would be measured. Without that, `outcome-review` can only re-litigate the recommendation, which is exactly the re-derivation the toolkit is built to avoid. Scope it as one new field and one new skill; do not add a state machine, a second closure word, or a persisted outcome store. |

## Boundary

This does **not** propose weakening `verified`. A conformance closure is the right closure for the
question `impl-verify` asks, and it should keep answering exactly that question — the two rounds of
adversarial probing in `…-1430-verify-report-20260803-1721.md` are worth what they cost precisely
because that scope is narrow.

Nor is it a general re-review skill. Re-running `ux-review` or `product-review` already works and
already produces a fresh versioned report; the gap is not "we cannot look again", it is that nothing
looks again **at a specific closed finding, against what that finding claimed would change**.

One risk is worth naming rather than discovering later: an expected-effect field is the kind of
obligation that decays into ritual. If a review skill can satisfy it with "the code is correct", the
field costs bytes and buys nothing. Whatever ships must make an unmeasurable expected effect visible
as a defect of the finding — which is itself the first thing `outcome-review` would check.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `measured at 41eb391: references/finding_guard.py:806-829 derives three open states, none expressing "delivered without effect"; references/review-lifecycle.md:112 defines Evidence as commit + test reference; redo-code-review is the only re-ask skill and is code-review-only; tests/fixtures/skill-behaviour/routing-briefs.json records impl-guide at 0.0 and ux-review at 0.155 as known_limit while CR-38 closes; design-prototype/SKILL.md is 39,579 B after OP-03 closed`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1724.md`
