# Operator decisions — closing out the 0837-round delivery cycle

*claude-skills v5.10.1*

The delivery cycle at `docs/impl-guides/review-cycle-delivery-20260804-1057.md` ran two iterations,
closed the two refs it existed for (`OP-01`, `OP-02`) and left ten open. The operator reviewed all
ten against a stated triage and decided: take the two that are worth doing directly, and close the
rest explicitly rather than leaving them as work nobody will ever pick up.

**Why the rest are not worth a cycle, stated once so the rows below can be short.** Seven of them are
findings about this toolkit's own bookkeeping — how a report of ours formatted a section, whether a
probe row recorded a count or a set, whether a comment above a predicate describes the predicate
accurately. Their whole reachable consequence is inside artifacts the toolkit writes about itself.
The cycle that produced them cost roughly 17 sub-agent sessions and 3.5 hours against an originating
defect whose consequence was that a report wrote *"the model this session runs on"* instead of naming
the model. Three of the ten are the third consecutive finding on a subject that has not converged
across three cycles — the pattern `dab9a20` added a gate for, applied here by hand because the gate
did not exist when they were emitted.

**This report closes nothing silently.** Every ref below is named, and every reason says which of the
four dispositions it is: bookkeeping-only, non-converging subject, substance already landed outside
the lifecycle, or structurally unable to converge.

## What was NOT closed here

Nothing. All ten open refs are decided below. Two of them —
`…-1416.md#IV-01` and `…-1438.md#IV-02` — had their substance implemented directly rather than
through a guide, and they take `rejected` for a procedural reason stated in their rows: a finding no
guide plans has no card that could ever return `verified`, so a decision row is the only closure the
lifecycle offers it. That is a statement about the closure mechanism, not a claim that the work was
skipped.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-01` | rejected | Mateusz Koślacz | Bookkeeping-only: an implementation report of ours cites a "Part 5 / Gate results" section it does not contain. The gates it refers to were all run and are independently reproducible from the commit; what is missing is a heading in a document about our own process. The report is committed and immutable, so the only available fix is a second document correcting the first. | a reader outside this toolkit needs that report's gate evidence and cannot reconstruct it from the commit |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-03` | rejected | Mateusz Koślacz | `reports()` calling `skipTest` when there is no Git work tree is the repository's existing, deliberate convention — `tracked_markdown_records()` and its siblings do the same and say why in their docstrings. The finding argues against the convention rather than against a defect, and the exposure it names is unreachable here: CI and local runs are both real checkouts. It is also the fifth "way to defang this guard" raised across three cycles on the same subject. | this repository is ever tested from an export without `.git`, or the convention itself is revisited |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-04` | rejected | Mateusz Koślacz | Bookkeeping-only: four of twelve probe rows in a committed implementation report record counts where the contract asks for reddened sets. Every one of those probes was re-specified and re-executed independently by the verification that raised this, which reproduced the sets — so the evidence exists, in a different document. The report is immutable. | a probe result is ever relied on that has no independent re-execution behind it |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-05` | rejected | Mateusz Koślacz | Non-converging subject: this is the third consecutive cycle whose output is a finding about whether the tier-row predicate is "really" shape-based and whether the comment above it says so accurately. The predicate itself now catches both directions it was built for, proven by four revert probes. What remains is a disagreement about how to describe it. | the predicate misses a real defect in a committed report, rather than being described imprecisely |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-04` | rejected | Mateusz Koślacz | The termination guard pins each element's heading and a two-way keyword bijection but not the body under it. Real, and deliberately scoped: the card that added it asked for shape and explicitly forbade pinning the values, which legitimately change. Tightening it further trades a guard against editorial freedom in a file whose whole purpose is to be edited as the process learns. | a termination element's body is ever emptied without anyone noticing |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1416.md#IV-01` | rejected | Mateusz Koślacz | Substance already landed, outside the lifecycle: the 108,122 B contract-test module was split into four files at `dab9a20` on operator instruction, without a guide. No guide plans this finding, so no card exists that could return `verified`, and a decision row is the only closure the lifecycle offers it. Closed as done, not as declined. | a test module again grows past the point where an agent cannot hold it in context |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-02` | rejected | Mateusz Koślacz | Substance taken directly, outside the lifecycle: the operator judged this the one finding of the ten worth doing and directed it be implemented without a guide, so that the recorded family maxima are compared against a live `invocation_bytes()` measurement instead of only against their ceiling. No guide plans it, so a decision row is its only available closure. Closed as done, not as declined. | an integration round records a family maximum that the assertion cannot check |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02` | rejected | Mateusz Koślacz | Bookkeeping-only: the probe machinery's documentation half — two `## Probe results` template sections and one executor step — is unguarded. The machinery itself is guarded and has been exercised by more than thirty probe runs across two cycles. Guarding the prose that describes it protects a document, not a behaviour. | a delivery template loses its probe section and a round ships with no probe evidence |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03` | rejected | Mateusz Koślacz | Bookkeeping-only, and the cheaper mitigation is already in force: the declared probe-spec field list is a strict subset of what `tools/probe_runner.py` requires, so an author following the prose writes a spec the runner refuses. The runner refuses it *loudly and before measuring anything*, which is the failure mode the contract exists to prevent. Every card in both cycles that specified a probe was told to read the runner directly, and every one validated. Its fix also lands in `references/review-lifecycle.md`, whose family has 316 B of headroom, so it would force a ceiling decision as well. | the runner's required fields change, or an author writes a spec without reading the runner |
The one `discharged` row carries a mandatory sixth cell and so sits in its own table under this same
heading:

| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-06` | discharged | Mateusz Koślacz | The finding's planned work landed in full: both delivery skills now state the stage-then-re-run ordering, the two paragraphs are byte-identical, and each of the four sentences is independently guarded by its own reverting probe. The remaining card cannot legally reach `verified` because three of its DoD items name evidence inside a committed, immutable implementation report — a section that report does not contain, and probe rows recording counts rather than sets. No re-verification can add text to an immutable file, so the card is unconvergent rather than merely unverified. | the stage-then-re-run ordering is ever removed from either delivery skill | `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-4` carried the substance and is `verified`; `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-5` cannot converge |

## Handoff
- Source: `operator decision, this conversation`
- Scope: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-01`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-02`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-03`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-04`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-05`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-04`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-06`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1416.md#IV-01`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03`
- State: `reviewed`
- Evidence: `decided at b3c276b on a clean tree, suite 297/297; ten open refs enumerated by finding_guard.py open and each one decided; nine rejected, one discharged with its two convergence cards named`
- Next: none — the cycle is terminated
