# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_round_followup_proposal_20260730`
- **Run:** `run_round_followup_proposal_20260730`
- **Date:** 2026-07-30
- **Source:** the operator's own request, stated in session. No report precedes this document.

The operator needs a low-friction, opt-in route for findings that `start-impl` and
`impl-verify` discover and admit while they close their original work. Today those
findings correctly become open graph cases, but there is no bounded way to collect
the new cases from one implementation-to-verification round and immediately route
them into lawful follow-up work. The full active-backlog route, review merge, and
open-threads sweep have different purposes and must become explicit to an operator.

## Opt-in round follow-up for newly admitted findings

Outcome: provide an opt-in round follow-up flow that turns newly admitted findings
from one `start-impl` to `impl-verify` round into a visible, bounded next-work set.

Constraint: the set must name exact registered implementation and verification
artifacts, their findings-ingress receipts, the guide and attempts they belong to,
and the graph/code frontier; it must refuse ambiguity instead of selecting by name,
date, or `latest`.

## Source-bound follow-up planning without premature closure

Outcome: route a validated round follow-up set through a single planner entry point
into source-bound guides and explicit handoffs without creating a mixed-provenance
guide.

Constraint: the planner may partition internally, but must not open a case, start
an attempt, retry blindly, or close a case. A newly discovered defect remains open
until a later fresh `impl-verify` proves `verified_resolved`; a capability remains
open until that later verifier proves `verified_delivered`.

## Complete active-backlog coverage after code review

Outcome: make the active-backlog path explicitly cover every active case after an
opted-in full or delta code review, including cases first observed by implementation
or verification.

Constraint: this remains a coverage-complete plan set with separate source-bound
guides and handoffs, not a mixed-source mega-guide; ordinary code review remains
source-only unless the operator opts in.

## Explicit operational role for open threads

Outcome: define `open-threads` as reconciliation, admission, and measurement of
unresolved lineage work with explicit transitions to scoped review or active-backlog
planning.

Constraint: it may mechanically admit rows already present in registered artifacts,
but it must not become a planner, merger, attempt writer, or case closer.

## Explicit separation from presentation-only review merge

Outcome: keep `merge-reviews` presentation-only and make the choice between round
follow-up, active backlog, open threads, and review merge explicit and testable.

Constraint: a presentation merge must not turn implementation or verification
reports into a synthetic common source, nor hide the source/ref boundary required
by an implementation guide.
