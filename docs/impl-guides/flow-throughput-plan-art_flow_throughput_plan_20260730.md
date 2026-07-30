# Implementation Guide — Flow throughput and truthful handoff

- **Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_flow_throughput_plan_20260730` /
  `art_flow_throughput_plan_20260730`
- **Based on:** `art_flow_throughput_proposal_20260730` at
  `sha256:22f5372b7ef48da3ceb9576e221ba3d8b88c3715cfebc55792f0b7e95b398701`,
  produced by `run_flow_throughput_proposal_20260730`, against exact ref set
  `repo_claude_skills` / `toolkit` →
  `sha256:5ea35205caaf9d06b103490e839a95e9f69365bd0451aee21b3470b25e5b9f5d`.
  That source ref is lawfully carried forward by the concurrent review ingress;
  the planning preflight frontier is `evt_230f53980e7d5ab0c6399093`.
- **Cases:** `case_e347bc10219320f377e70625`,
  `case_aeab0d883fe2f54de6ba2572`, `case_41d1ccc81defd136e0d7c59d`,
  `case_f084985a93c7bb4b920de346`, `case_efdac9e24de6edb568473fdb`,
  `case_96d4b4f230457b064407a486`, `case_b0165e680869319e81cd92d6`,
  `case_abb58eaabd794c1340eb5468`, and
  `case_fa55c760cf997a1f79fd1ee1`. Each card below names exactly one.
- **Related unresolved root cause:** `case_b3950697f0ba9e5ae9611c8f` remains
  a separate, defect-source case. This source-bound guide can prevent its
  recurrence and must link its evidence, but it cannot legally close that case;
  closure needs an attempt and verification from its own source lineage.
- **Authority:** this guide is immutable planning only. It is not an attempt,
  integration, verification, host delivery receipt, deployment, or closure.

## Semantic retrieval

- **Semantic summary:** eliminate the repeated ref-history reachability cost
  that dominates graph replay; make ledger writes batch-safe without losing
  immutable per-case provenance; lower execution/test/prompt overhead; and
  draw a truthful boundary between a stored handoff and one actually shown by a
  client.
- **Delivery state:** planned. A repository-only implementation cannot claim a
  rendered handoff or actual concurrent host dispatch.
- **Retrieval terms:** carried-forward refs; memoized graph replay; CAS writer;
  journal batch; quality gate receipt; workstream DAG; prompt budget; terminal
  continuation; handoff delivery; host renderer.

## Measured problem statement

On the real 664-event ledger with 61 head movements, raw reading, JSON parsing,
document hashing, and snapshots are not the dominant cost. `load_graph`,
`lint`, `resolve`, and `project-cases` each spend roughly 2.3--2.5 seconds in
replay. Profiling measured 4.53 million calls to `ref_sets_equal`, 9.06 million
signature constructions/sorts, and 88 executions of `heads_carried_into` in one
load. The append writer then repeats replay under a local lock.

The flow also paid avoidable orchestration cost: the quality and terminal rounds
ran many full/coverage suites, an explicitly parallel layer was executed in two
waves, and prompt material was copied into workers that could not use it.
`start-impl/SKILL.md` is 94,558 bytes against an 88,000-byte hard cap. Its
review criteria already mention bloat, prompt quality, context management, and
LLM costs; what is absent is a live, enforceable payload budget.

The planning source snapshot itself then became unverifiable only because local
`.mypy_cache` and `.ruff_cache` paths disappeared after admission. No tracked
source diff caused that transition. This is live confirmation that cache churn
is a real identity defect, not a speculative cleanup item; it does not rewrite
the already-ingested source snapshot or authorize a false code movement.

The performance target is semantic and algorithmic first, not a flaky local
millisecond assertion: the real-shape fixture must prove one canonical
signature per distinct ref set and indexed carried-forward closure rather than
inner-loop sorting. It must record before/after p50 and p95 with machine facts
outside the graph, so an implementation cannot win by benchmarking a different
shape. A local speed budget may be calibrated from that record, but CI must
gate topology, cache behavior, and equivalence rather than an unportable wall
clock.

## Non-negotiable boundaries

| Need | Required result | It must not become |
|---|---|---|
| Faster replay | Canonical immutable ref signatures and memoized reachability derived during one replay | A changed interpretation of carry-forward, revert, rollback, or parallel heads |
| Faster writes | One authoritative CAS projection plus a narrow recoverable batch writer | A generic unguarded multi-event append or skipped dedicated-writer byte checks |
| Fewer events overhead | One transaction/journal for a lawful series, one immutable event per observation/case | A mega-observation event or agent-chatter progress spam presented as provenance |
| Faster gates | Targeted/card, merged-round, and final gates with exact reuse receipts | Reusing a green test after code, command, or environment changed |
| Parallel work | Declared dependency DAG, ready-layer manifest, and host dispatch receipt | A claim that a skill Markdown instruction itself forced fan-out |
| Smaller prompts | Kernel plus phase references and compiled minimal worker brief | Moving text without reducing what a worker receives, or losing a safety stop |
| Handoff | Independent `memory_write` and delivery facts linked by a handoff digest | A vault write, stdout, hook, or model assertion called `shown` |
| Telemetry | Bounded local/host receipts outside the event graph | New lineage events solely to time lineage events |

## Delivery and execution topology

The rounds below are dependency layers, not a licence for a serial executor.
Every unblocked workstream in a layer launches together. A host with fewer
slots records the queue reason and the actual dispatch order in its receipt.

```text
Round 1:  A measurement fixture   B snapshot hygiene   C prompt-review gate
              │                        │                    │
Round 2:       D canonical replay       E execution kernel + quality ladder
              │                         │
Round 3:       D writer + batch         F truthful terminal contract
              │                         │
Round 4:                                 F external host renderer + dispatch adapter
              └─────────────── integration and independent verification ───────────────┘
```

The integration lane must run the real-shape profile, focused test suites for
every changed subsystem, one non-duplicated merged-round gate per changed
surface, and the final full cross-runtime suite. It must preserve the original
pre-existing untracked files and never put telemetry output inside the
snapshotted repository tree.

## Workstream A — Measure the real shape before optimizing it

**Attempt:** `attempt_flow_throughput_a_measurement`

**Hypothesis:** A deterministic carry-forward-heavy fixture and stage receipt
will make both the replay cost and the operational wait visible without adding
lineage churn.

**Files owned exclusively:** `lineage/profile_harness.py`,
`lineage/profile_instrumentation.py`, `references/lineage-profile.py`, and
their focused profile/cost tests.

### IMPL-1: Build a real-shape graph benchmark and out-of-graph telemetry

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-telemetry`

**Case ID:** `case_efdac9e24de6edb568473fdb`

#### What to do

1. Add a deterministic, sanitised profile shape that preserves the relevant
   real topology: 664 events, 61 head moves, repeated carried-forward ref sets,
   observations, attempts, integration transitions, and verification reads. Do
   not copy the live ledger or replace it with a linear run-only fixture.
2. Extend the profile harness with named operations for `load_graph`, `lint`,
   resolver paths, append-like writes, and the narrow verification batch path.
   Publish stages, number of canonical signatures, cache hit/miss counts, and
   edges considered; retain the existing profile formats where compatible.
3. Add an opt-in observation command or launcher for a named real root that
   writes JSON only to an explicit path outside that root. It captures command,
   snapshot/ref identity, Python/toolchain and host facts, stage durations,
   queue/wait facts supplied by a host, and a bounded summary.
4. Define before/after measurement procedure in the reference. No skill or
   graph event may be appended merely to report a duration.

#### Definition of Done

- [ ] The fixture asserts its event and head-movement topology, not just a
      total file count.
- [ ] Every named operation emits the same stable stage vocabulary and zero
      graph writes in observe-only mode.
- [ ] Tests prove that fixture results cannot silently fall back to `linear` or
      an empty ledger.
- [ ] The result record includes enough identity to compare two runs honestly;
      it refuses a missing or in-tree output destination.
- [ ] A documented before/after run records replay, lint, resolve, snapshot,
      gate, writer, and host queue/wait facts where the host provides them.

#### Test scenarios

- Fixture creation and replay preserve 664 events / 61 moves and yield one
  healthy head.
- A moved, reverted, and non-carry-forward edge produces the same observable
  state as the contract fixture rather than a false carried result.
- Observation output inside the repository, a missing ref identity, and an
  unrecognised operation fail closed with no graph mutation.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2 and IMPL-3

## Workstream B — Remove snapshot noise without weakening identity

**Attempt:** `attempt_flow_throughput_b_snapshot_hygiene`

**Hypothesis:** Repository-specific cache exclusions and exact-manifest reuse
will remove churn while retaining every authoritative code-ref snapshot.

**Files owned exclusively:** `.review-lineage/snapshot-exclusions.json`,
`lineage/snapshot.py` only if a contract gap is demonstrated, and focused
snapshot/routing tests.

### IMPL-2: Canonicalize cache hygiene and equivalent-manifest reuse

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-snapshot-hygiene`

**Case ID:** `case_41d1ccc81defd136e0d7c59d`

#### What to do

1. Add `.mypy_cache` and `.ruff_cache` to this repository's recorded snapshot
   exclusions; do not broaden global defaults merely because this checkout has
   local caches. Direct local quality caches outside the checkout where the
   tool supports it.
2. Define a canonical snapshot-reuse record keyed by snapshot digest plus the
   complete normalised exclusion identity. Reuse it only for an unchanged tree
   and same purpose; create a new manifest after an in-scope write or when an
   authority boundary requires fresh identity.
3. Preserve verification of historical manifests and their original exclusion
   semantics. A new policy may not retroactively reinterpret an old manifest.
4. Publish the exact reuse/exclusion interface for Workstream E to consume
   through its phase reference, not through a copied local list of exclusions.

#### Definition of Done

- [ ] New manifests for this repository contain neither `.mypy_cache` nor
      `.ruff_cache`, while fixture/project files remain included as before.
- [ ] Equivalent tree plus equivalent exclusions reuses a recorded manifest;
      any in-scope mutation, exclusion mismatch, or authority-bound snapshot
      forces a new one.
- [ ] Existing manifests still verify under their recorded exclusions.
- [ ] Tests cover a generated cache, a cache name in a real source path, a
      changed source, and a deliberate exclusion-policy change.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-6

## Workstream C — Turn prompt review into an actual gate

**Attempt:** `attempt_flow_throughput_c_prompt_review`

**Hypothesis:** Dynamic size and compiled-payload checks with expiring
exceptions will make the existing review areas actionable instead of advisory.

**Files owned exclusively:** `references/skill-byte-budget.md`,
`references/review-areas.md`, `extended-code-review/SKILL.md`,
`redo-code-review/SKILL.md`, and prompt-budget tests/checker files.

### IMPL-3: Enforce prompt payload budget and report it in code review

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-prompt-review-gate`

**Case ID:** `case_b0165e680869319e81cd92d6`

#### Context

Areas 16, 18, 19, and 22 already ask a reviewer to look for bloat, redundant
instructions, context misuse, and LLM cost. `case_b3950697f0ba9e5ae9611c8f`
already observes the oversized `start-impl` root cause. The missing layer is a
dynamic budget gate; this card is related to, but cannot close, that source
case.

#### What to do

1. Add a dynamic checker/test that discovers every `*/SKILL.md`, reports raw
   bytes and the dispatch-relevant payload profile, and fails a hard-cap breach.
   It must not hard-code the current skill count or live measurements in prose.
2. Replace the perpetual `start-impl` exception with an exception schema:
   owner, exact maximum, expiry, remediation reference, and a test that refuses
   an expired, unowned, unbounded, or stale exception. Do not raise the cap to
   make the breach disappear.
3. Require `extended-code-review` and `redo-code-review` to include the live
   checker result and prompt-flow inventory for an agentic repository. A
   re-review may cite an exact active case without duplicating it, but may not
   hide an overage behind that citation.
4. Add a regression link from the new systemic case to
   `case_b3950697f0ba9e5ae9611c8f`, and state in the review output that its
   eventual closure remains source-bound.

#### Definition of Done

- [ ] Every discovered skill is measured dynamically and output is deterministic.
- [ ] The current over-cap `start-impl` state fails until IMPL-6 reduces it;
      no permanent exception can turn that failure green.
- [ ] A full/delta review reports raw size, compiled dispatch contribution,
      duplicate shared payloads, and an active-case link where applicable.
- [ ] A new skill is automatically included; a changed exception without
      owner/expiry/remediation is refused.
- [ ] The check has a CI-callable entry point and focused negative fixtures.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-7 and IMPL-8

## Workstream D — Make the graph linear in its distinct history

**Attempt:** `attempt_flow_throughput_d_graph_engine`

**Hypothesis:** Interned ref signatures plus a reverse carried-head index remove
the repeated sorting/reachability scans while preserving every V4 history rule;
one locked projection can then serve every writer validation.

**Files owned exclusively:** `lineage/schema.py`, `lineage/model.py`,
`lineage/projection_handlers.py`, `lineage/resolver.py`, `lineage/locator.py`
only where required, relevant CLI/package exports, and graph hardening/replay/
recovery tests.

### IMPL-4: Canonicalize ref sets and memoize carried-forward closure

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-graph-replay`

**Case ID:** `case_e347bc10219320f377e70625`

#### What to do

1. Represent every validated ref set by one canonical immutable signature for a
   replay. Build a reverse index from carried `to` signature to `from`
   signatures as head movements are applied.
2. Compute `heads_carried_into` by memoized reverse closure per target, with
   invalidation/new cache state only when the replay receives a new head move.
   Preserve returned state ordering where it is contract-visible.
3. Replace inner-loop `ref_sets_equal` sorting with signature comparison in the
   projection, resolver, and verification paths. Do not retain a second
   hand-written reachability algorithm.
4. Use Workstream A's heavy fixture to pin operation counts and semantic parity
   for carry-forward, revert, rollback, override, multi-component refs, and
   reconciliation.

#### Definition of Done

- [ ] One replay constructs at most one canonical signature for each distinct
      validated ref set and does not sort inside the carried-head walk.
- [ ] Repeated queries for the same target reuse closure; an added head move
      invalidates only the needed replay cache.
- [ ] Current/carry-forward/revert/rollback/override and multi-head answers are
      byte-for-byte compatible at the public resolver boundary.
- [ ] The heavy fixture records a drastic reduction from the measured millions
      of comparisons and includes before/after profile receipts.
- [ ] Tests reject mutable-cache leakage across two independent graph loads.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-5

### IMPL-5: Use one locked projection and a narrow journaled verification batch

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-writer-batch`

**Case ID:** `case_aeab0d883fe2f54de6ba2572`

#### What to do

1. Refactor `_append_event` and dedicated writers so one authoritative event
   read/projection occurs inside the existing lock ordering. Validate the CAS,
   timestamp, candidate, and locator against that projection rather than doing
   a pre-lock `load_graph` plus a second candidate replay.
2. Keep external checks at their authority boundary: artifact bytes, locator
   binding, integration receipt bytes, and verification emitter/inputs remain
   re-read immediately before the append. Move locator binding into a callback
   that sees the same locked projection; do not make a public mutable `Graph`
   object a shortcut around reconciliation validation.
3. Add a **narrow** journaled writer for the verification sequence
   `verification run → verification artifact → observation × N →
   verification_recorded`. It seals and journals the complete sequence under
   one CAS transaction but writes one immutable event per observation/case.
4. Reuse the existing initialization-recovery durability pattern and lock order.
   Readers must fail safely while a batch journal is pending; recovery must be
   idempotent after interruption before or between any event-file writes.
5. Keep the existing single-case entry point compatible. Route only the known
   multi-case verification sequence through the new dedicated writer; do not
   expose an arbitrary generic event-list append.

#### Definition of Done

- [ ] An ordinary append proves exactly one authoritative replay under the
      local CAS lock; artifact registration does not perform a separate prior
      full `load_graph` merely to bind its locator.
- [ ] Stale CAS, parent-clock, multi-parent reconciliation, dedicated-writer,
      and remote-divergence behaviour remain unchanged.
- [ ] A multi-case verification emits distinct immutable observation events and
      one closure event, yet takes one journal/CAS/replay transaction.
- [ ] Recovery tests interrupt after journal creation and after every individual
      event write; every resulting state is recoverable or safely unreadable,
      never a falsely complete partial batch.
- [ ] CLI flags, public exports, profile classification, and the lineage
      reference name the dedicated batch boundary.

#### Dependencies

- Blocked by: IMPL-4
- Blocks: final integration and verification

## Workstream E — Compile the smallest lawful execution instruction

**Attempt:** `attempt_flow_throughput_e_execution_kernel`

**Hypothesis:** An explicit quality/DAG contract plus phase references and a
minimal structured worker briefing will remove duplicate suites and context
without weakening base, ownership, or ledger safety.

**Files owned exclusively:** `start-impl/SKILL.md`, phase-specific
`references/start-impl-*.md`, `start-impl/tools/`,
`references/quality-feedback-loop.md`, quality-gate receipt tool/reference,
`impl-verify/SKILL.md`, the necessary `CLAUDE.md` command registry sections,
and focused execution/briefing/gate tests.

### IMPL-6: Establish the quality-gate ladder and executable workstream DAG

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-execution-ladder`

**Case ID:** `case_f084985a93c7bb4b920de346`

#### What to do

1. Replace conflicting instructions with one ladder: targeted tests for a card;
   one affected-package/integration gate after a merged workstream/round;
   cross-runtime/global gates only at finalisation or a declared cross-cutting
   boundary. Coverage is a test run and replaces an otherwise identical normal
   run rather than doubling it.
2. Define a structured quality-gate receipt outside the repository: canonical
   snapshot/ref set, normalised argv and command digest, environment/toolchain
   fingerprint, exit state, log digest, duration, changed surface, and
   cross-cutting reason. Reuse requires equality of every identity field and is
   forbidden for a dirty worktree whose exact snapshot was not captured.
3. Make `impl-verify` validate receipt-tree compatibility before accepting a
   claimed gate. The receipt is evidence for a DoD, never a graph event or
   verification closure by itself.
4. Add a round manifest compiler with guide digest, workstream/card ownership,
   dependency DAG, expected ready layer, expected launch count, and exact base.
   A repository invocation creates/validates this manifest; a host adapter
   supplies actual dispatch/queue/wait receipt.
5. Require the executor to launch all manifest-ready workstreams before waiting
   on any one. If capacity, user action, conflict, or an external dependency
   delays one, the result records the reason instead of silently serialising it.

#### Definition of Done

- [ ] The same card cannot be read as requiring a full suite per card, per
      worker, and per round; each tier has one owner and trigger.
- [ ] Identical tree/command/environment can reuse a receipt; any mismatch
      demonstrably refuses reuse.
- [ ] The quality reference, `start-impl`, and `impl-verify` expose one common
      receipt schema with no competing commands or cache rule.
- [ ] The manifest represents a guide's declared parallel layer and reports a
      planned `[A,E,F]` layer executed as `A → [E,F]` as a plan-vs-actual
      deviation with timestamps/reason.
- [ ] No manifest or receipt writes a lineage event, starts an attempt, or
      pretends a host actually dispatched work it did not observe.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-7 and IMPL-8

### IMPL-7: Split `start-impl` and compile minimal worker briefs

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-prompt-kernel`

**Case ID:** `case_96d4b4f230457b064407a486`

#### What to do

1. Reduce `start-impl/SKILL.md` to a ≤35,000-byte invocation kernel: trigger,
   routing, phase map, essential stop conditions, and the rule for loading a
   phase reference. Move detailed preflight, dispatch, merge/integration, and
   finalisation procedures into named shared references with a navigable map.
2. Add a deterministic briefing compiler. A worker receives only its attempt
   header, assigned cards, owned files, exact base, quality plan, ledger
   prohibition, relevant prior attempts/feedback, and report contract. It does
   not receive the full source report, full guide, whole `CLAUDE.md`, or an
   unrelated phase merely because a prior prompt copied them.
3. Preserve the safety branches as golden scenarios: parallel round, dirty
   base/refusal, deferred cross-file change, failed/reworked workstream,
   integration, final verification, and graphless path.
4. Make the budget checker measure both the kernel and compiled worker brief;
   a Markdown split without an observed dispatch reduction fails the card.

#### Definition of Done

- [ ] `start-impl/SKILL.md` is within the procedure-only 35,000-byte band and
      no longer relies on the named hard-cap exception.
- [ ] Every phase reference is discoverable from the kernel and tests prove no
      required heading/rule was dropped or duplicated into a second algorithm.
- [ ] A compiled worker brief contains only assigned/relevant material and has
      a bounded byte profile asserted by golden fixtures.
- [ ] The output remains sufficient to refuse a stale base, forbidden ledger
      write, unsafe cross-file edit, or missing test evidence.
- [ ] Tests demonstrate that a multi-card workstream follows the new ladder,
      not an accidental full-suite-per-card interpretation.

#### Dependencies

- Blocked by: IMPL-3 and IMPL-6
- Blocks: IMPL-8 and IMPL-9

## Workstream F — Tell the truth about terminal delivery

**Attempt:** `attempt_flow_throughput_f_terminal_delivery`

**Hypothesis:** A structured repository contract plus a host-owned post-render
receipt can make delivery mandatory in the client without letting repository
code forge UI evidence.

**Files owned exclusively for the repository part:**
`references/terminal-continuation.md`, `references/memory-schema.md`,
`brain-memory/tools/terminal_continuation.py`,
`brain-memory/tools/record-terminal-continuation.py`, `brain-memory/SKILL.md`,
`AGENTS.md`, `CLAUDE.md`, all dynamically discovered terminal markers in
`*/SKILL.md`, and focused continuation/adoption tests. The host adapter itself
is external and owns no repository files.

### IMPL-8: Separate repository memory write from handoff delivery truth

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-handoff-truth`

**Case ID:** `case_abb58eaabd794c1340eb5468`

#### What to do

1. Version the terminal-continuation payload so it returns a canonical
   `continuation_id`, immutable `handoff_digest`, `memory_write`, and
   `handoff_delivery` as independent values. Repository-owned paths can return
   `unobserved` or `host_required`; no repository writer may return `shown`.
2. Update router, writer, vault record, common marker, shared schema, and every
   dynamically discovered skill adoption site from one literal source. Preserve
   local-only vault writing and append-only continuation idempotency.
3. Treat a successful writer as only `memory_write: available`. A writer error
   must still yield an honest handoff plus precise `memory_write` failure; it
   may not choose a delivery success to compensate.
4. Reject untrusted payloads that set, upgrade, or imply delivery state. A Stop
   hook may block/continue a backend turn as best effort, but cannot prove UI
   rendering and must not become a `shown` producer.

#### Definition of Done

- [ ] Router output, writer stdout, and vault record agree on the handoff bytes
      and digest while keeping memory and delivery states separate.
- [ ] Every current/future discovered skill has exactly one identical terminal
      marker; no skill carries a divergent renderer rule.
- [ ] A successful vault write returns `unobserved`/`host_required`, never
      `shown`; malicious input cannot manufacture another result.
- [ ] Existing continuation V3/session routing and no-automatic-follow-up
      boundaries remain intact.
- [ ] End-to-end tests explicitly prove the current repository adapter does not
      claim display merely because it printed a handoff.

#### Dependencies

- Blocked by: IMPL-3, IMPL-6, and IMPL-7
- Blocks: IMPL-9

### IMPL-9: Deliver mandatory host rendering and fan-out receipts

**Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md#prop-host-handoff-and-dispatch`

**Case ID:** `case_fa55c760cf997a1f79fd1ee1`

#### External ownership and scope

This card is owned by the Codex/Claude client or a separately approved host
adapter, not by this repository. It is intentionally a blocking external
capability: the repository implements the input contract in IMPL-8 and may
validate a returned receipt, but it cannot issue one. Do not mark this card
implemented from a hook, terminal stdout, vault file, or model final text.

#### What the host must do

1. Receive the structured terminal payload after IMPL-8, render the exact
   handoff as a mandatory final UI element independent of whether the model
   repeats it, and only then issue an append-only host receipt:
   `handoff_delivery: shown`, `continuation_id`, `handoff_digest`, conversation
   and message identifiers, renderer ID/version, and `shown_at`.
2. Consume a validated round manifest, fan out every ready workstream before
   awaiting completion, and issue a separate host dispatch receipt with planned
   layer, actual start/finish timestamps, capacity/queue/cancellation facts,
   and reason for any deviation.
3. On renderer failure, cancellation, or partial dispatch, issue no successful
   `shown` or fan-out claim. It may record `not_shown`/deferred state with a
   precise reason.
4. Provide host-side integration tests: writer success + render success gives
   exactly one bound receipt; writer success + render failure/cancel gives none;
   a three-workstream ready layer results in three actual dispatch attempts
   before the first await unless the receipt names capacity or an explicit stop.

#### Definition of Done

- [ ] The host receipt can be cryptographically/logically bound to the exact
      rendered handoff and UI message, not merely the conversation.
- [ ] The repository can distinguish `unobserved`, `host_required`, `shown`,
      and failed/non-shown states without producing a false success itself.
- [ ] Dispatch telemetry makes the planned and actual ready layers comparable.
- [ ] The external implementation and tests are delivered at a named host
      location/version; until then this case is explicitly blocked, not silently
      treated as completed by the repository suite.

#### Dependencies

- Blocked by: IMPL-7 and IMPL-8, plus external client/harness authority
- Blocks: final verification of mandatory shown/fan-out capability

## Integration, evidence, and verification contract

1. **Before each workstream:** capture one baseline with Workstream A's
   protocol, resolve the exact guide/case scope, and compile the round manifest.
   Do not replay the full suite solely because another card has started.
2. **Per card:** run targeted tests and record the smallest lawful gate receipt.
   A card that changes shared graph semantics must also run its parity fixtures.
3. **Per merged round:** run one affected-surface integration/coverage gate as
   the ladder selects. If another card has an identical verified receipt, reuse
   it only after all identity fields match.
4. **After all repository cards:** run the full suite once, cross-runtime gates
   where applicable, real-shape before/after profile, lint/resolve, snapshot
   verification, and all dynamic adoption/budget checks. Collect outputs in
   external receipts, not as graph timing events.
5. **Host card:** verify the external renderer and dispatch adapter from its own
   evidence. If it is unavailable, repository cases may be independently
   verified only up to `host_required`; `case_fa55c760cf997a1f79fd1ee1` remains
   open and the verification report names that boundary.
6. **Prompt root-cause closure:** after the changes are integrated, create or
   use the lawful source-bound guide/attempt for
   `case_b3950697f0ba9e5ae9611c8f`; do not use this proposal's related
   observation to close a defect opened by another artifact.

## Expected measurable result

The completed repository change must show, on the fixed real-shape fixture:

- canonical ref signatures and carried closures no longer scale with repeated
  sorting of identical historical sets;
- one authoritative replay per locked write and one CAS/recovery transaction
  for a multi-case verification sequence, while each case retains its event;
- fewer manifests and no local Python-cache churn in snapshot identity;
- no duplicate full/coverage gates for the same tree, command, and environment;
- a kernel-sized `start-impl`, much smaller compiled worker briefs, and a
  fail-closed prompt budget visible to code review;
- an honest repository delivery state plus a separately verifiable external
  renderer/dispatch receipt, never a fake `shown` claim.

## Handoff

Primary next action: execute this guide with `/start-impl` using its exact
source, cases, graph frontier, and the round manifest contract.

Proactive next action: route the external host-owned renderer/dispatch adapter
to its owner before repository implementation reaches IMPL-8, so the mandatory
delivery capability does not become a late unverified blocker.
