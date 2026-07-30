# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_terminal_continuation_proposal_20260730`
- **Run:** `run_terminal_continuation_proposal_20260730`
- **Date:** 2026-07-30
- **Source:** the operator's own request, stated in session. No report precedes this document.

Every user-facing, completed top-level invocation of every skill must leave a
small, reliable continuation record in the configured shared Brain Memory and
must make the next session immediately actionable. This is a successor to the
sealed round-follow-up guide, not an edit to it.

## Mandatory Brain Memory continuation receipt for every skill

Outcome: make every completed top-level invocation of every current and future
skill write one compact, routed continuation receipt to the configured local
Brain Memory vault.

Constraint: the receipt must be a compact provenance pointer, not a copied
report, graph event, transcript, or mutable registry. It must include the
actual delivery boundary and memory routing. The writer must not recursively
create a second receipt when the invoked skill is `brain-memory` or
`session-wrap-up`. It must use a dedicated continuation contract rather than
pretending that every skill invocation is a separate V3 session note.

## Honest failure when shared memory is unavailable

Outcome: make a missing, invalid, unsupported, or unwritable configured vault
visible as an explicit terminal continuation failure rather than a silent skip
or a claimed write.

Constraint: the completed report or implementation artifact remains intact,
but the skill's terminal result must state the precise memory-write condition
and preserve the next-session handoff. No fallback may write to `Bot/Inbox`,
`Drafts/`, `Quicknotes/`, `Dashboards/`, another machine's path, or an inferred
vault.

## Paste-ready next-session handoff for every skill

Outcome: make every completed top-level invocation emit one paste-ready prompt
for a fresh session that names the exact artifact, graph/frontier evidence when
applicable, delivery boundary, unresolved work, and constraints needed to
continue safely.

Constraint: the prompt is an advisory handoff, never a graph authority or an
automatic execution request. It must retain immutable IDs, digests, ref sets,
and required freshness boundaries rather than select `latest`, a filename, or
a semantic-search hit.

## Primary and proactive recommended next action

Outcome: make every completed top-level invocation recommend one lawful primary
next action and one evidence-backed proactive next action, even when that
second recommendation is outside the immediate pipeline transition.

Constraint: the primary action follows the actual outcome and graph state; the
proactive action may recommend a current code review, redo code review,
follow-findings, active-backlog routing, open-threads, or another justified
check, but it must state its trigger and evidence. Neither recommendation may
start work, open or close a case, or claim that the recommendation was run.

## One shared, enforced contract across all skills

Outcome: establish one shared terminal-continuation contract and enforce its
use across every skill so that memory, handoff, and next-step behavior cannot
drift between reports, plans, implementations, verifications, and non-lineage
skills.

Constraint: discover the skill set from the filesystem instead of hard-coding a
count. Preserve Brain Memory session contract V3 and existing append-only
history; a new continuation marker may add requirements only to new terminal
receipts. The contract must keep conscious distillation, local-only vault
writing, no report duplication, no automatic follow-up execution, and no
manual case closure intact.
