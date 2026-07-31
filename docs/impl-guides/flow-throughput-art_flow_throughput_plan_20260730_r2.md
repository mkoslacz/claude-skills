# Implementation Guide — Flow throughput and truthful handoff, revision 2

- **Source:** `docs/impl-guides/flow-throughput-art_flow_throughput_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_flow_throughput_plan_20260730_r2_replanned` /
  `art_flow_throughput_plan_20260730_r2`
- **Based on:** `art_flow_throughput_proposal_20260730` at
  `sha256:22f5372b7ef48da3ceb9576e221ba3d8b88c3715cfebc55792f0b7e95b398701`,
  produced by `run_flow_throughput_proposal_20260730`, whose source ref set is
  `repo_claude_skills` / `toolkit` →
  `sha256:5ea35205caaf9d06b103490e839a95e9f69365bd0451aee21b3470b25e5b9f5d`.
  The active frontier lawfully carries that source forward; this guide retains
  the source ref so its artifact remains bound to the proposal it plans.
- **Supersedes:** `art_flow_throughput_plan_20260730`. The previous guide was
  not executable because its capability workstreams omitted required hypothesis
  IDs, approach statements, and approach digests. It opened no Flow attempt.
- **Cases:** `case_efdac9e24de6edb568473fdb`,
  `case_41d1ccc81defd136e0d7c59d`,
  `case_b0165e680869319e81cd92d6`,
  `case_e347bc10219320f377e70625`,
  `case_aeab0d883fe2f54de6ba2572`,
  `case_f084985a93c7bb4b920de346`,
  `case_96d4b4f230457b064407a486`,
  `case_abb58eaabd794c1340eb5468`, and
  `case_fa55c760cf997a1f79fd1ee1`. Each card below names exactly one.
- **Related unresolved root cause:** `case_b3950697f0ba9e5ae9611c8f` remains
  a separate defect-source case. This capability guide may prevent recurrence
  and link evidence, but cannot close that defect-source case.
- **Authority:** this guide is immutable planning only. It is not an attempt,
  integration, verification, host delivery receipt, deployment, or closure.

## Semantic retrieval

- **Semantic summary:** make replay and writes linear in distinct history,
  eliminate non-source snapshot churn, use an explicit quality/DAG execution
  contract, reduce dispatched prompt payload, and separate a stored handoff
  from one a host actually rendered.
- **Delivery state:** planned. Repository code may not claim rendered UI or
  actual host concurrency.
- **Retrieval terms:** carried refs; canonical signatures; CAS batch; snapshot
  identity; quality receipt; ready-layer manifest; prompt payload; terminal
  continuation; host renderer; fan-out receipt.

## Measured problem statement

On the source's real 664-event ledger with 61 head movements, replay rather
than parsing dominated `load_graph`, `lint`, `resolve`, and `project-cases`.
Profiling counted millions of repeated ref-set comparisons and signature sorts.
The writer repeated full replay under its local lock. Repeated full suites,
serial handling of legal parallel work, and copied worker context added another
avoidable throughput cost.

The source also recorded two boundary failures: generated runtime files could
move snapshot identity, and repository terminal-continuation code could prove a
vault write but not a final client render. The separately registered snapshot
metadata repair now owns the immediate `.DS_Store` conflict. This guide's
snapshot-hygiene workstream starts only after that repair is integrated, then
extends the wider cache/reuse capability without duplicating the same change.

## Non-negotiable boundaries

| Need | Required result | It must not become |
|---|---|---|
| Faster replay | Canonical immutable signatures and memoized carried closure | Changed carry-forward, rollback, revert, or parallel-head semantics |
| Faster writes | One locked projection and a narrow recoverable verification batch | A generic multi-event append or skipped byte checks |
| Stable snapshots | Exact identity plus recorded project exclusions | `.gitignore` interpretation or retrospective manifest rewriting |
| Faster gates | Targeted, merged-round, and final receipts with full identity | Reuse after a tree, argv, environment, or log mismatch |
| Smaller prompts | Kernel plus phase references and compiled minimal briefs | A cosmetic Markdown split that retains full dispatch payload |
| Handoff truth | Independent memory-write and delivery facts | `shown` inferred from stdout, a hook, a vault write, or model text |
| Host work | Host-owned UI and dispatch receipts | A repository or agent-made synthetic host success |

## Delivery and execution topology

Every ready workstream launches together. The only temporary dependency added
by this revision is the already-started snapshot-metadata repair: B waits for
its integration because both changes own snapshot policy. That is a real
write-conflict boundary, not a reason to serialize A or C.

```text
Round 1: A measurement fixture ─────┐
         C prompt-review gate ──────┼──> D graph engine (IMPL-4 → IMPL-5)
         snapshot-metadata repair ─> B snapshot hygiene ─┐
         C + B ──────────────────────────────────────────┼──> E execution kernel (IMPL-6 → IMPL-7)
                                                          └──> F repository terminal contract
                                                                    └──> G external host renderer / dispatch
```

## Workstream A — Measure the real shape before optimizing it

**Attempt:** `attempt_flow_throughput_a_measurement`

**Hypothesis ID:** `hyp_e7f2d9e5801926a3` —
`sha256:e7f2d9e5801926a33233301e19c397c1720a161c513ca30e4e6eadf18896f46b`

**Approach digest:**
`sha256:755653c17679b1d3dc1a4fb130368094842c06b379313c06f9f0dc757bee8280`

**Hypothesis:** A deterministic carry-forward-heavy fixture and stage receipt will make both the replay cost and the operational wait visible without adding lineage churn.

**Approach:** Build a deterministic sanitized real-shape fixture, instrument its named operations, and emit an opt-in observation record only outside the repository root.

**Files owned exclusively:** `lineage/profile_harness.py`,
`lineage/profile_instrumentation.py`, `references/lineage-profile.py`, and
focused profile/cost tests.

### IMPL-1: Build a real-shape graph benchmark and out-of-graph telemetry

**Case ID:** `case_efdac9e24de6edb568473fdb`

1. Build a deterministic, sanitized fixture preserving the source topology:
   664 events, 61 head moves, repeated carried refs, attempts, integrations,
   and verification reads; never copy the live ledger or substitute a linear
   run-only fixture.
2. Instrument `load_graph`, lint, resolver, append-like writer, and narrow
   verification-batch paths with one stable stage vocabulary, signature/cache
   counters, and edges considered.
3. Provide an opt-in observer that writes a bounded JSON receipt only to an
   explicit path outside the observed root, including command, ref identity,
   toolchain, stage durations, and host-supplied queue/wait facts.
4. Document a before/after procedure; duration telemetry never creates lineage
   events.

**Definition of Done**

- [ ] The fixture asserts topology, head movements, carry/revert/non-carry
      behavior, and one healthy head rather than only a file count.
- [ ] Named operations emit stable stages with no graph writes in observe-only
      mode; output inside the checkout, missing ref identity, and unknown
      operations fail closed.
- [ ] Profile tests pin semantic parity and operation counts, not local wall
      clock; the record carries enough facts for honest p50/p95 comparison.

**Tests:** extend `tests/test_lineage_profile_harness.py` and
`tests/test_lineage_v4_load_graph_cost.py` for topology, stable counters,
out-of-tree output, and no graph mutation.

**Dependencies:** blocked by none; blocks IMPL-4.

## Workstream B — Remove snapshot noise without weakening identity

**Attempt:** `attempt_flow_throughput_b_snapshot_hygiene`

**Hypothesis ID:** `hyp_ccc6ced4e1fc5fab` —
`sha256:ccc6ced4e1fc5fabec0eab3e76f550d2ce8c137d6873f9f8ae1acda561b261b5`

**Approach digest:**
`sha256:e7e5c4983f2735a2e6ec85df0fe1132ad6bb95b24e50d8be96a7371fb3af9e5c`

**Hypothesis:** Repository-specific cache exclusions and exact-manifest reuse will remove churn while retaining every authoritative code-ref snapshot.

**Approach:** Record repository-specific cache exclusions and reuse only equivalent snapshot manifests under their complete normalized identity.

**Files owned exclusively:** `.review-lineage/snapshot-exclusions.json`,
`lineage/snapshot.py` only where the reuse contract requires it, and focused
snapshot/routing tests. The already-started `.DS_Store` repair owns its own
default-policy change until merged.

### IMPL-2: Canonicalize cache hygiene and equivalent-manifest reuse

**Case ID:** `case_41d1ccc81defd136e0d7c59d`

1. After the snapshot-metadata repair integrates, record `.mypy_cache` and
   `.ruff_cache` as repository-specific generated-output exclusions with a
   reason; do not broaden defaults or disturb the new OS-metadata rule.
2. Define reuse by snapshot digest, complete normalized exclusion identity, and
   declared purpose. Reuse only unchanged equivalent trees; an in-scope write,
   exclusion mismatch, or authority boundary creates a new manifest.
3. Preserve verification meaning of historical manifests. Publish the one
   reuse/exclusion interface used by the execution workstream rather than
   copying exclusions into another procedure.

**Definition of Done**

- [ ] New repository manifests exclude named Python caches while still including
      fixtures and normal sources.
- [ ] Equivalent identity reuses a manifest; source mutation, policy change,
      and authority-bound snapshot refuse reuse.
- [ ] Existing manifests verify by their own recorded policy, and focused tests
      cover generated caches, source paths containing cache-like names, changed
      source, policy change, and historical manifests.

**Dependencies:** blocked by merged
`attempt_snapshot_metadata_defaults_20260730`; blocks IMPL-6.

## Workstream C — Turn prompt review into an actual gate

**Attempt:** `attempt_flow_throughput_c_prompt_review`

**Hypothesis ID:** `hyp_2ea4a1eed7b785fb` —
`sha256:2ea4a1eed7b785fbdb84690e3f62b574cd3fc0408cd4325ba3f587fd56d61f70`

**Approach digest:**
`sha256:b11452cf8e7e9c039165e6dbaf46f2dd7ff7cdcd699953ff39ec7460124ef5d6`

**Hypothesis:** Dynamic size and compiled-payload checks with expiring exceptions will make the existing review areas actionable instead of advisory.

**Approach:** Add a deterministic skill-payload checker, an expiring exception schema, and code-review output integration with negative fixtures.

**Files owned exclusively:** `references/skill-byte-budget.md`,
`references/review-areas.md`, `extended-code-review/SKILL.md`,
`redo-code-review/SKILL.md`, a dedicated checker, and prompt-budget tests.

### IMPL-3: Enforce prompt payload budget and report it in code review

**Case ID:** `case_b0165e680869319e81cd92d6`

1. Add a deterministic checker that discovers every `*/SKILL.md`, reports raw
   bytes plus compiled dispatch payload, and fails hard-cap breaches without
   hard-coding the current inventory.
2. Replace prose exception with a schema requiring owner, exact maximum,
   expiry, and remediation. In this round it must expose the existing
   `start-impl` overage truthfully; a temporary exception may support the
   transition but cannot be permanent.
3. Make full and delta review print the live checker output, duplicated shared
   payload inventory, and a link to active
   `case_b3950697f0ba9e5ae9611c8f` without claiming to close it.

**Definition of Done**

- [ ] New skills are measured automatically in deterministic order.
- [ ] Missing owner/expiry/remediation, expired exception, stale maximum, and
      duplicate payload fixtures fail closed.
- [ ] Review output carries raw size and compiled contribution. The present
      oversized kernel is visible until IMPL-7 removes the need for any
      exception; the checker itself is not bypassed to make the round green.

**Dependencies:** blocked by none; blocks IMPL-7.

## Workstream D — Make the graph linear in its distinct history

**Attempt:** `attempt_flow_throughput_d_graph_engine`

**Hypothesis ID:** `hyp_61540a040893d054` —
`sha256:61540a040893d0543742e01e380495838890ead7204a014d652597844315b121`

**Approach digest:**
`sha256:1af8ddd2aaeda513476e3abb3c999b7f6f4df4ef5672132581a9e5ca21038754`

**Hypothesis:** Interned ref signatures plus a reverse carried-head index remove the repeated sorting/reachability scans while preserving every V4 history rule; one locked projection can then serve every writer validation.

**Approach:** Intern ref-set signatures and memoized carried closures in one locked projection, then journal only the fixed multi-case verification sequence.

**Files owned exclusively:** `lineage/schema.py`, `lineage/model.py`,
`lineage/projection_handlers.py`, `lineage/resolver.py`, `lineage/locator.py`
only when needed, CLI/package exports, and graph replay/recovery tests.

### IMPL-4: Canonicalize ref sets and memoize carried-forward closure

**Case ID:** `case_e347bc10219320f377e70625`

1. Intern every validated ref set into one immutable replay signature and build
   a reverse carried-to/from index while applying head movements.
2. Memoize `heads_carried_into` closure per target with narrowly scoped cache
   invalidation; retain contract-visible ordering.
3. Replace inner-loop sort/compare paths in projection, resolver, and
   verification with the one signature mechanism, then use A's fixture to pin
   parity and operation-count reduction across carry, revert, rollback,
   override, multi-component refs, and reconciliation.

**Definition of Done**

- [ ] At most one canonical signature exists per distinct validated ref set per
      replay; carried walks do not sort internally.
- [ ] Repeated target queries reuse closure without leaking mutable cache across
      two independent graph loads.
- [ ] Public current/carry/revert/rollback/override and multi-head answers stay
      byte-compatible; the real-shape receipt proves fewer repeated operations.

**Dependencies:** blocked by IMPL-1; blocks IMPL-5.

### IMPL-5: Use one locked projection and a narrow journaled verification batch

**Case ID:** `case_aeab0d883fe2f54de6ba2572`

1. Make ordinary append and dedicated writers validate CAS, timestamps,
   candidates, and locator binding against one authoritative projection under
   the existing lock order. Keep artifact, receipt, and verification bytes
   re-read at their authority boundary.
2. Add a dedicated, narrow journaled transaction only for
   `verification run → artifact → observation × N → verification_recorded`;
   each observation remains an immutable individual event.
3. Reuse recovery/lock discipline. A pending journal makes readers safely
   refuse; interruption before or between event writes recovers idempotently or
   leaves no false complete batch.

**Definition of Done**

- [ ] An ordinary append has exactly one authoritative replay under its CAS
      lock, while stale CAS, clocks, reconciliation, and remote divergence keep
      their previous behavior.
- [ ] The batch emits distinct observations and one closure event through one
      recoverable journal/CAS/replay transaction; no arbitrary event-list API
      appears.
- [ ] Tests interrupt after journal creation and after every event write, then
      prove safe recovery/reader behavior, CLI naming, and profile classification.

**Dependencies:** blocked by IMPL-4; blocks final D integration and verification.

## Workstream E — Compile the smallest lawful execution instruction

**Attempt:** `attempt_flow_throughput_e_execution_kernel`

**Hypothesis ID:** `hyp_bb0924b1d957a6dd` —
`sha256:bb0924b1d957a6ddbf139e4caa3844d00c8517847576d0d592483cff6a2f457c`

**Approach digest:**
`sha256:1c7e179d75fe8f2be0ef3886a76639e4c5e181751ebbb4cfd6a5ea92f0130983`

**Hypothesis:** An explicit quality/DAG contract plus phase references and a minimal structured worker briefing will remove duplicate suites and context without weakening base, ownership, or ledger safety.

**Approach:** Define one quality-gate receipt and round-manifest contract, then split the execution kernel into phase references and compile minimal worker briefs.

**Files owned exclusively:** `start-impl/SKILL.md`, phase-specific
`references/start-impl-*.md`, `start-impl/tools/`,
`references/quality-feedback-loop.md`, quality-gate receipt tooling/reference,
`impl-verify/SKILL.md`, required `CLAUDE.md` command registry sections, and
focused execution/briefing/gate tests.

### IMPL-6: Establish the quality-gate ladder and executable workstream DAG

**Case ID:** `case_f084985a93c7bb4b920de346`

1. Define one ladder: targeted card tests; one affected-surface gate after a
   merged workstream/round; cross-runtime/global gates only at finalization or
   a declared cross-cutting boundary. Coverage replaces an otherwise identical
   normal test run.
2. Define one out-of-repository receipt identity: canonical snapshot/ref set,
   normalized argv/digest, toolchain/environment fingerprint, exit state, log
   digest, duration, changed surface, and cross-cutting reason. Reuse requires
   equality of every field.
3. Add a round-manifest compiler containing guide digest, ownership, DAG, ready
   layer, expected launch count, and exact base. The repository validates
   planned work; only a host adapter may report actual dispatch/queue/wait.

**Definition of Done**

- [ ] `start-impl`, quality reference, and `impl-verify` expose one receipt
      schema and one ladder, with mismatch refusal for tree/argv/env/log.
- [ ] The manifest detects a planned ready layer that was serialised and records
      it only as plan-vs-actual deviation, never invented host telemetry.
- [ ] No quality or manifest receipt writes a lineage event or starts an attempt.

**Dependencies:** blocked by IMPL-2; blocks IMPL-7 and IMPL-8.

### IMPL-7: Split `start-impl` and compile minimal worker briefs

**Case ID:** `case_96d4b4f230457b064407a486`

1. Reduce `start-impl/SKILL.md` to a ≤35,000-byte invocation kernel with
   trigger, routing, phase map, essential stop conditions, and reference loading
   rule. Move detailed procedure to named, navigable phase references.
2. Compile each worker only attempt header, cards, ownership, exact base,
   quality plan, ledger prohibition, relevant evidence, and output contract.
   It never receives whole source reports, guides, or unrelated phases.
3. Preserve golden branches for parallel rounds, dirty base, deferred cross-file
   change, failed/reworked workstream, integration, verification, and graphless
   execution. Have C's checker measure kernel and compiled brief.

**Definition of Done**

- [ ] Kernel fits its band without a permanent budget exception and every phase
      reference is discoverable.
- [ ] Golden briefs prove relevant/minimal material and retain refusal ability
      for stale base, forbidden ledger write, unsafe cross-file edit, and absent
      test evidence.
- [ ] A multi-card round follows the new ladder rather than accidental
      full-suite-per-card behavior.

**Dependencies:** blocked by IMPL-3 and IMPL-6; blocks IMPL-8 and IMPL-9.

## Workstream F — Tell the truth about repository terminal delivery

**Attempt:** `attempt_flow_throughput_f_terminal_repository`

**Hypothesis ID:** `hyp_01fded39c457de42` —
`sha256:01fded39c457de4234e1e4e14698370e9c67690d4b222ea2a76840ffa4407d33`

**Approach digest:**
`sha256:7f4039fde7613a03178e936712743a43780d673397d9aa5190f7c5f019d660c2`

**Hypothesis:** A structured repository contract can keep memory-write and handoff-delivery facts separate without letting repository code forge UI evidence.

**Approach:** Version the terminal-continuation payload, enforce one adoption marker across repository skills, and reject untrusted delivery-state upgrades.

**Files owned exclusively:** `references/terminal-continuation.md`,
`references/memory-schema.md`, `brain-memory/tools/terminal_continuation.py`,
`brain-memory/tools/record-terminal-continuation.py`, `brain-memory/SKILL.md`,
`AGENTS.md`, `CLAUDE.md`, discovered terminal markers, and focused continuation
tests.

### IMPL-8: Separate repository memory write from handoff delivery truth

**Case ID:** `case_abb58eaabd794c1340eb5468`

1. Version the payload around `continuation_id`, immutable `handoff_digest`,
   `memory_write`, and `handoff_delivery` as independent facts. Repository code
   can return `unobserved`/`host_required`, never `shown`.
2. Update router, writer, vault record, schema, common marker, and all dynamic
   skill adoption sites from one contract. Preserve local-only vault writing and
   append-only idempotency.
3. Treat writer success only as `memory_write: available`; reject untrusted
   payloads that set or imply a delivery success. Hooks remain best effort and
   are not a UI evidence producer.

**Definition of Done**

- [ ] Router output, writer stdout, and vault record agree on handoff bytes and
      digest while memory and delivery remain separate.
- [ ] Every discovered skill has one identical marker; malicious input and a
      successful vault write cannot manufacture `shown`.
- [ ] V3 session routing/no-follow-up boundaries remain intact, with explicit
      end-to-end proof that printing is not display.

**Dependencies:** blocked by IMPL-7; blocks IMPL-9.

## Workstream G — Host-owned rendering and fan-out

**Attempt:** `attempt_flow_throughput_g_host_delivery`

**Hypothesis ID:** `hyp_57b1588a21672fd1` —
`sha256:57b1588a21672fd101c2e92315276866e4ffdba243392eb04917343568c45c5f`

**Approach digest:**
`sha256:e2312eb36b697aaf3f0e50f9072eb3510b19563c3910f6d44584de53a6dbe7dc`

**Hypothesis:** A host-owned renderer and dispatch adapter can bind UI delivery and actual fan-out facts to the repository payload without letting the repository forge them.

**Approach:** Implement a host adapter that renders the bound handoff, fans out manifest-ready workstreams, and emits append-only delivery and dispatch receipts.

**External owner:** Codex/Claude client host or separately approved host adapter.
No repository file is owned by this attempt.

### IMPL-9: Deliver mandatory host rendering and fan-out receipts

**Case ID:** `case_fa55c760cf997a1f79fd1ee1`

1. After IMPL-8, the host renders the exact structured handoff as a mandatory
   final UI element, then issues append-only host evidence bound to
   continuation ID, handoff digest, conversation/message identity, renderer
   version, and shown timestamp.
2. The host consumes the validated round manifest, starts every ready
   workstream before first await, and emits separate dispatch evidence with
   planned/actual layer, starts, finishes, capacity/queue/cancellation facts,
   and reason for a deviation.
3. Render failure, cancellation, or partial dispatch may issue `not_shown` or
   deferred evidence but no successful `shown`/fan-out claim.

**Definition of Done**

- [ ] A host source location and version exist; a UI-bound receipt proves the
      exact rendered handoff/message rather than a conversation alone.
- [ ] Success, render failure/cancel, and a three-workstream ready layer have
      host integration tests; the latter starts three attempts before first
      await unless evidence names capacity/stop.
- [ ] Repository verification consumes evidence but never mints it. Until the
      named host implementation is available this case stays open as
      `host_required`, not falsely implemented.

**Dependencies:** blocked by IMPL-8 and external client/harness authority;
blocks final mandatory shown/fan-out verification.

## Integration, evidence, and verification contract

1. Before each started attempt, resolve exact case scope and base and compile
   the relevant manifest; only ready independent workstreams launch together.
2. Every card has targeted tests; a changed shared graph semantic also runs its
   parity fixture. Per merged round, run one affected-surface gate chosen by
   the ladder, reusing a receipt only under exact identity equality.
3. After repository cards, run full cross-runtime gates once, real-shape
   before/after profile, lint/resolve, snapshot verification, dynamic prompt
   budget/adoption checks, and integration receipts. Timing remains outside the
   graph.
4. `impl-verify` independently determines outcomes. It can verify repository
   cases only up to `host_required` while IMPL-9 lacks host source/evidence;
   it never treats a repository stdout, hook, or model response as host proof.

## Handoff

Start A and C immediately. Start B immediately after the separately tracked
snapshot-metadata repair is integrated; then execute D, E, F, and the external
G attempt in dependency order. No Flow case is dropped by this reissue.
