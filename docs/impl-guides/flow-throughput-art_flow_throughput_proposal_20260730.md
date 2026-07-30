# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_flow_throughput_proposal_20260730`
- **Run:** `run_flow_throughput_proposal_20260730`
- **Date:** 2026-07-30
- **Toolkit version:** 1.30.0
- **Source:** the operator's measurements and request from this session. No
  review report is the source of this proposal.

## Observed session evidence

The quality and terminal-continuation implementation rounds took about five
hours and forty-six minutes. The problem was not one slow command. The current
real ledger has 664 events, 61 recorded head moves, 134 artifacts, 213 cases,
and one head. On that graph, `load_graph`, `lint`, `resolve`, and
`project-cases` each spend about 2.3--2.5 seconds replaying the graph. The raw
directory scan, JSON parse, document hashes, and snapshot creation are small by
comparison.

Profiling identified the dominant replay work: `heads_carried_into` repeatedly
walks equivalent historical ref sets; `ref_sets_equal` rebuilds and sorts their
signatures for every comparison. One representative run made about 4.53 million
`ref_sets_equal` calls, 9.06 million signature builds/sorts, and more than 47
million Python calls. The generic writer then makes multiple full replays while
holding its local CAS lock: head CAS, candidate validation, and in the artifact
writer an earlier locator check.

The operational flow amplified that cost. It ran full or coverage suites too
often, including a full suite after each merged round and an ambiguous per-card
worker instruction. It serialised a declared parallel layer as `A` then
`[E,F]`, despite the guide allowing `[A,E,F]`. It created many equivalent
snapshot manifests and included generated Python caches in final manifests.

The current terminal-continuation contract says to display a handoff, but the
repository only proves a vault write and terminal output. It cannot observe a
client rendering a final response. Likewise, a skill can prescribe fan-out but
cannot prove that a host actually dispatched all ready workstreams in parallel.

Finally, `start-impl/SKILL.md` is 94,558 bytes, 6,558 bytes beyond the stated
88,000-byte hard cap. The existing review areas already cover bloat, prompt
quality, context management, and LLM cost, and an earlier active case
(`case_b3950697f0ba9e5ae9611c8f`) identified this particular oversize skill.
The failure is enforcement: the exception is prose, not a measured, expiring
gate, and worker prompts repeat large blocks that most workers do not need.

The work below is therefore a single systems change: reduce replay and write
cost, use a measured execution ladder, preserve per-case provenance, make the
host boundary honest, and turn prompt-size review into a regression gate.

## PROP-GRAPH-REPLAY — Canonical, memoized carried-forward reachability

Outcome: make graph replay, resolve, lint, and verification calculate each
distinct ref-set signature and carried-forward head closure once per replay,
rather than repeatedly sorting and comparing the same histories.

Constraint: preserve exact V4 semantics for multi-repository ref sets,
carry-forward operations, rollback/revert refusal, historical event replay, and
parallel-head detection. The optimization must not cache mutable caller data or
make an old replay answer depend on a later event.

The regression benchmark must use a deterministic, sanitised fixture with the
real shape: 664 events and 61 head moves with repeated carried-forward states.
It must report operation counts and latency separately; it must not substitute
the existing near-linear, run-only synthetic fixture.

## PROP-WRITER-BATCH — One authoritative CAS replay and recoverable batch append

Outcome: make every single-event writer perform one authoritative graph read
under its CAS lock, then validate and append against that in-memory projection;
make a series of admissible observations append through one crash-recoverable
CAS transaction and journal.

Constraint: a batch still writes one immutable event for each case or
observation. It must not create a mega-event, erase provenance, weaken parent
or timestamp checks, or conceal a stale frontier. A crash before commit is
recoverable or leaves no partial logical batch; a crash after commit is
idempotently recognized. Dedicated artifact/integration/verification writers
must retain their external-byte checks immediately before authority is granted.

## PROP-SNAPSHOT-HYGIENE — Stable snapshot identity with less churn

Outcome: reduce redundant snapshot manifests and generated-file churn without
weakening the exact-tree identity used by ingress, integration, quality gates,
or verification.

Constraint: exclude Python runtime caches through the canonical exclusion
policy, retain the historical verification meaning of already-written
manifests, and reuse a manifest only when its canonical tree and exclusion
identity are exactly equal. A saved manifest is never substituted for an
authoritative snapshot needed to establish a new code ref.

## PROP-EXECUTION-LADDER — Measured gates and lawful parallel workstreams

Outcome: replace ambiguous repeated full suites with an explicit test ladder:
targeted tests per card, an affected-package or integration gate per merged
round, and cross-runtime/full gates only at finalisation or a declared
cross-cutting boundary. Make the execution plan a dependency DAG with a
machine-readable ready-layer manifest, so a host can dispatch all legally ready
workstreams and record any delay.

Constraint: a quality gate may be reused only when canonical dirty-tree
identity, exact command, toolchain/environment fingerprint, and result/log
digest match. Coverage is itself a test run and must not be duplicated by an
otherwise identical suite. The graph remains the authority for attempts and
head transitions; test receipts and dispatch timings stay outside it. A
repository-only implementation may detect or report a missing fan-out, but it
must not claim that Markdown alone forced host concurrency.

## PROP-TELEMETRY — Out-of-graph performance and queue evidence

Outcome: collect durable, bounded measurements for graph resolve/lint/snapshot,
writer lock/replay/append, quality gates, and workstream dispatch/queue/wait
time without creating graph events just to measure the graph.

Constraint: telemetry is a local or host-owned receipt with command, tree
identity, environment, timing, and summary counters. It is neither case
evidence nor closure authority. A host-only timestamp must retain that
ownership rather than being invented by the repository.

## PROP-PROMPT-KERNEL — Small execution kernel and bounded worker briefs

Outcome: split `start-impl` into a small execution kernel plus phase-specific
references, and compile each worker only the bounded facts it needs: assigned
cards, ownership, exact base, relevant quality plan, ledger prohibition, and
applicable prior evidence.

Constraint: preserve every safety stop condition and semantic branch. Moving
text to another Markdown file does not count as a fix if every worker still
receives it. The worker must not receive a full source report, full guide,
unrelated `CLAUDE.md` material, or generic procedure when a minimal structured
briefing suffices.

## PROP-PROMPT-REVIEW-GATE — Enforced review of prompt size and duplication

Outcome: make full and delta code review measure prompt payload size, shared
context duplication, dynamic agent input, and budget exceptions; make the
repository fail closed on an expired or unjustified skill-size exception.

Constraint: preserve the existing active root cause
`case_b3950697f0ba9e5ae9611c8f` rather than hiding it behind prose or a raised
cap. The new systemic case must relate to it explicitly. Each discovered
`*/SKILL.md` is checked dynamically; exceptions require a named owner, maximum,
expiry, and remediation path, and cannot become a permanent waiver.

## PROP-HANDOFF-TRUTH — Separate memory write from delivery state

Outcome: make terminal continuation return a canonical handoff digest and two
independent facts: `memory_write` and `handoff_delivery`. Repository code may
truthfully state `unobserved` or `host_required`, but never infer `shown` from a
writer, stdout, hook, or model instruction.

Constraint: retain local-only Brain Memory, append-only continuation records,
no automatic follow-up, and no graph authority for handoffs. Every discovered
skill marker and all router/writer/adoption tests must use the same contract.
No untrusted terminal payload may choose a delivery state.

## PROP-HOST-HANDOFF-AND-DISPATCH — Mandatory host renderer and fan-out receipt

Outcome: provide the external client/harness capability that renders the exact
structured handoff as a mandatory terminal UI element and, only after that
render, emits a host-owned receipt with `handoff_delivery: shown`. The same
adapter must dispatch every ready workstream in a manifest as a fan-out and
record actual starts, waits, cancellations, and reasons for a delay.

Constraint: this is intentionally outside this repository's trust boundary.
The receipt must bind `continuation_id`, handoff digest, conversation/message
identity, renderer/dispatcher version, and timestamp. On render failure,
cancellation, or partial fan-out, it records no `shown` success and no invented
parallelism. Repository verification may consume the receipt as external
evidence, but may not mint it.
