# Terminal continuation contract

This is the one source of truth for a completed top-level skill invocation's
advisory next-session handoff.  It is not a graph writer, a report body, a
case-closing mechanism, or permission to invoke the recommended work.

## Common invocation marker

Every discovered skill contains this literal marker exactly once, after its own
report, graph, and quality gates have finished:

<!-- terminal-continuation:v1 -->
**Terminal continuation:** After this top-level invocation has completed its own gates, supply its finalized facts to `references/terminal-continuation.md`; display the returned handoff and invoke the local writer once. This is advisory and changes no graph state.

The marker is repository instruction. The rendered handoff and persisted
continuation are intentional Polish operator-facing output under
[`polish-output-profile.md`](polish-output-profile.md).

## Boundary

`brain-memory/tools/terminal_continuation.py` is pure standard-library code.
It reads no files, starts no process, contacts no network service, writes no
vault or graph event, and never selects a source by a dynamic name. The separate
local writer may persist its already-rendered record only after the router has
accepted the facts.

One continuation is identified by the canonical terminal facts, including the
stable invocation key, occurred-at timestamp, terminal boundary, and exact
references. A retry with the same facts has the same `continuation_id`; a changed
boundary has a new ID and is append-only.

## Accepted facts

`prepare_terminal_continuation(raw)` accepts one bounded JSON object with exactly
these top-level keys:

```text
contract: 1
invocation: skill, mode, invocation_key, interaction, occurred_at, goal_condition?
terminal: outcome, state, blocker?
context: project, repository, vault_context?
evidence: source[], output[], graph?
boundary: work, integration, evidence, release, selected_cases[], outstanding_cases[], new_cases[]
routing: source_count, source_actionable, guide_ready, attempt_exists,
         verification_findings, full_findings_opt_in,
         active_backlog_complete_companion, partial_root, review_signal,
         comparable_review
```

Each source/output reference has exact `artifact_id`, `digest`, `run_id`, and
portable `document_ref`. A graph fact has explicit frontier, lint result, ref
set, and quality evidence. `graphless` results omit graph facts rather than
inventing them. Inputs reject unknown fields, dynamic selectors, absolute or
path-only identities, `artifact://`, report/event bodies, lifecycle controls,
oversized values, and inferred delivery state. Literal shell-shaped blocker text
is bounded data only; it is never evaluated.

## Route matrix

The router returns exactly one primary action and one proactive recommendation,
each with why/evidence and a precondition.

1. A blocker, invalid/unavailable input, stale request, moved code, parallel
   heads, changed source, or missing prerequisite wins over downstream work.
2. An implemented, integrated, unverified attempt routes to exact
   `/impl-verify`.
3. A complete, explicitly opted-in verification-findings set routes to
   `/impl-guide --follow-findings`.
4. One actionable source routes to ordinary source-bound `/impl-guide`.
5. A ready guide without an attempt routes to `/start-impl` after fresh
   resolver/lint.
6. Several sources route to a separated coverage index and handoffs, never a
   synthetic mega-guide or merge.
7. Graphless or partial-root work routes to the indicated scoped/full review.
8. Verified scoped work names a condition for the next review cycle; it does not
   ritualistically run a redo review.

Goal mode uses its already-rendered `/goal` condition as primary action unless a
higher-priority blocker wins. Its proactive recommendation is deferred until the
goal reaches a terminal success or stop.

For graph-touching stale states, the displayed question is exactly:

```text
Czy odświeżyć ten stan i kontynuować?
```

`request_stale` re-resolves the exact immutable input after consent and appends
nothing. A single verified code move can use the documented movement route only
after consent. Carried-forward inputs are rebuilt. Parallel heads require
reconciliation. A changed source or missing prerequisite remains refused and
gets a fresh-source handoff.

## Handoff invariants

The handoff names exact evidence where supplied and explicit absence where it
is not. It carries work/integration/evidence/release and case boundaries,
prohibits `latest`, `HEAD`, path-only identity, `artifact://`, manual closure,
sealed-artifact edits, automatic execution, and ordinary multi-source merging.
Findings remain only in a registered artifact's `## Findings` table; a
continuation only points to them.
