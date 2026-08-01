# Terminal continuation contract

This is the one source of truth for a completed top-level skill invocation's
advisory next-session handoff.  It is not a graph writer, a report body, a
case-closing mechanism, or permission to invoke the recommended work.

## Common invocation marker

Every discovered skill contains this literal marker exactly once, after its own
report, graph, and quality gates have finished. It is a pointer: no skill
restates the procedure, and the two commands below appear in no `SKILL.md`.

<!-- terminal-continuation:v2 -->
**Terminal continuation:** After this top-level invocation has completed its own gates, run `## Invocation procedure` in [`references/terminal-continuation.md`](references/terminal-continuation.md) once. Advisory; it changes no graph state.

The marker is repository instruction. The rendered handoff and persisted
continuation are intentional Polish operator-facing output under
[`polish-output-profile.md`](polish-output-profile.md).

## Invocation procedure

Pass only the invocation's finalized facts to `prepare_terminal_continuation` in
`brain-memory/tools/terminal_continuation.py`, serialize the complete returned prepared payload (not its `record` field) to a private absolute JSON file, and invoke `brain-memory/tools/record-terminal-continuation.py` once with `--request /absolute/path/to/prepared-terminal-continuation.json`. Expose the exact `handoff`, `continuation_id`, and `handoff_digest` with independent `memory_write` and `handoff_delivery` results. Printing a handoff or successfully writing it locally is not delivery evidence: repository code may report only `unobserved` or `host_required`, never `shown`; only a host-owned renderer may attest `shown`.

## Local terminal adapter

When a completed invocation needs a local terminal operation, every adopted
skill reaches the one shared procedure through this reference:
[`start-impl-local-terminal-adapter.md`](start-impl-local-terminal-adapter.md).
It owns the exact commands for rendering a complete prepared continuation and
for passing a compiled ready layer to the existing local process runner. Do not
copy either command into an individual `SKILL.md`, and do not combine the two
receipt schemas: a local stdout-write fact and a process-lifecycle fact remain
separate from presentation, transmission, graph, verification, release, and
deployment facts.

## Boundary

`brain-memory/tools/terminal_continuation.py` is deterministic standard-library
code. It reads only the repository root's immediate `*/SKILL.md` inventory to
validate a literal invocation skill against a closed set; it does not read
reports, select a source by a dynamic name, start a process, contact a network
service, write a vault, or change a graph event. If that inventory is empty,
unreadable, or invalid, validation refuses the invocation rather than accepting
an arbitrary skill name. The separate local writer validates the complete
returned prepared payload before it persists the canonical record.

One continuation is identified by the canonical terminal facts, including the
stable invocation key, occurred-at timestamp, terminal boundary, and exact
references. A retry with the same facts has the same `continuation_id`; a changed
boundary has a new ID and is append-only.

## Accepted facts

`prepare_terminal_continuation(raw)` accepts one bounded JSON object with the
following keys. `refresh_proof` is required only for stale/recovery states and
forbidden otherwise.

```text
contract: 2
invocation: skill, mode, invocation_key, interaction, occurred_at, goal_condition?
terminal: outcome, state, blocker?
context: project, repository, vault_context?
evidence: source[], output[], graph?, guide?, findings?
boundary: work, integration, evidence, release, attempt_ids[], selected_cases[],
          outstanding_cases[], new_cases[]
routing: source_count, source_actionable, guide_ready, attempt_exists,
         verification_findings, full_findings_opt_in,
         active_backlog_complete_companion, active_backlog_opt_in,
         code_moved_since_review, open_threads_census_needed, partial_root,
         review_signal, comparable_review
refresh_proof?: graph_heads[], expected_ref_set[], actual_ref_set[],
                snapshot_verified, source_status, carried_source
```

Each `source`, `output`, `guide`, or `findings` reference has exact
`artifact_id`, `digest`, `run_id`, `repository_id`, `repository_key`, a portable
`document_ref`, and a nonempty full V4 `ref_set`. A row is exactly `repo_id`,
`component`, `head`, `tree`, and `content_digest`. The document locator's
repository key, repository ID, and immutable head must match the reference row;
a `vault:` locator is permitted only for `context.vault_context`, never as an
artifact substitute. A graph fact has explicit frontier, lint result, full ref
set, and bounded quality evidence. `graphless` results omit graph facts rather
than inventing them.

Inputs reject unknown fields, dynamic selectors, host/absolute/path-only or
branch identities, `artifact://`, report/event bodies and transcripts, lifecycle
controls, oversized values, and inferred delivery state. Literal blocker and
quality text is short, single-line JSON-rendered data; shell-shaped literal text
is never evaluated. A `/goal` condition is a separate bounded literal directive,
so its legitimate prohibitions may contain `latest`, `HEAD`, paths, `$()` and
line breaks without becoming reference selectors.

The v2 returned payload exposes a stable `continuation_id`, `terminal_key`,
`filename_key`, exact `handoff`, immutable `handoff_digest`, independent
`memory_write` and `handoff_delivery` fields, and a canonical record. Before
writing, `memory_write` is `pending` and `handoff_delivery` is `unobserved`.
The local writer may report only its own final `memory_write` result
(`available`, `unavailable`, `blocked`, or `write_failed`) and
`handoff_delivery: host_required`. A handoff in stdout, a successful local
write, or a hook invocation is not UI delivery evidence; repository code never
returns `shown`. Only a host-owned renderer, outside this repository contract,
may attest `handoff_delivery: shown` after observing its own UI.

New pointers use `continuation_contract: 2`. The writer accepts immutable v1
manifests and records for read-only validation and never rewrites them; v2
retries remain append-only and idempotent against the same finalized facts.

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
8. `next_cycle` is lawful only when work and evidence are independently
   `verified`, integration is closed, and selected, outstanding, and new case
   lists are all empty. Any other boundary preserves the named open scope.

`redo_review` additionally needs both a comparable review and proved code
movement. `--active-backlog` needs an explicit opt-in and a complete companion.
`open-threads` is recommended only when a re-derived census is actually needed;
otherwise the proactive recommendation explicitly states that no extra action is
due yet.

Goal mode uses its already-rendered `/goal` condition as primary action unless a
higher-priority blocker wins. Its proactive recommendation is deferred until the
goal reaches a terminal success or stop.

Every graph-touching stale/recovery state carries `refresh_proof`: all current
graph heads, expected and actual full ref sets, a verified snapshot assertion,
the source status, and—only for `carried_forward`—the exact source reference
proved to be carried. The graph frontier and proof heads must agree.

For an interactive one-head recovery, the displayed question is exactly:

```text
Czy odświeżyć ten stan i kontynuować?
```

`request_stale` proves the caller's expected refs differ while the verified
snapshot equals graph current refs, then re-resolves the same immutable input
after consent and appends nothing. A single verified `code_moved` proof has the
graph's current refs as expected and a different verified snapshot as actual;
only then can it use the documented movement route after consent.
`carried_forward` proves the carried source/ref/case tuple and rebuilds the same
request. `parallel` has at least two heads and returns
`NEEDS_REFRESH_CONFIRMATION` with `required_action: reconcile`, never the
ordinary refresh question or a chosen winner. Changed sources and missing
prerequisites are refused with their proof and blocker; they do not refresh.
For every non-interactive recovery, return `NEEDS_REFRESH_CONFIRMATION` and the
paste-ready handoff without waiting, writing, or assuming consent.

## Handoff invariants

The handoff names exact evidence and full ref sets where supplied and explicit
absence where it is not. It carries work/integration/evidence/release, attempt,
and case boundaries,
prohibits `latest`, `HEAD`, path-only identity, `artifact://`, manual closure,
sealed-artifact edits, automatic execution, and ordinary multi-source merging.
Findings remain only in a registered artifact's `## Findings` table; a
continuation only points to them.
