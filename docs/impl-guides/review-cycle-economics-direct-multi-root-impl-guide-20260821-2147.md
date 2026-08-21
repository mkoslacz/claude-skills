# Implementation Guide — direct multi-root Review Cycle economics

**Toolkit version:** 10.0.0
**Source:** ordered original roots: `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md`, `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md`, `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md`, `docs/audits/code-review-report-v14.md`
**Entry projection:** `none`
**Generated:** 2026-08-21 21:47:36 +0200
**Baseline commit:** `bcf28de086a2ef076758762cd8730a7c000b7338` — Merge branch `wip/20260821-1011-mutation-evidence-cycle`
**Severity filter:** low
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-goal.md`
**First guide:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260821-2147.md`

## Scope and lineage

This is one direct, multi-root first guide. It has no merge projection, does not use the accepted
specification as a source, and does not reopen `session-waste#OP-03`. The package's fixed target
subset is the following 19 refs, all confirmed open at the baseline:

1. `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06}`
2. `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07}`
3. `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#{OP-01,OP-02,OP-03}`
4. `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md#{OP-01,OP-02}`
5. `docs/audits/code-review-report-v14.md#CR-06`

`python3 references/finding_guard.py open --root .` reported 111 global open refs at the baseline.
The 19 listed identities are its target subset; every other identity remains visible legacy
integrity evidence. Global open-set deltas, regression, the complete quality block, and the
holistic audit stay whole in every implementation and verification attempt.

All selected subjects are `unplanned` at this base. The direct target lineage therefore has zero
previous delivery rounds; no subject-recurrence gate fires. A new target `IV-nn`, an outside newly
entered ref, a material decision, or a version bump is an operator gate, not permission to add
scope.

## Delivery constraints

- Protected semantic work is `standard/promoted` or stronger. Economy work may collect bounded,
  deterministic evidence only; it never signs `clean`, `verified`, `achieved`, secure, or
  lifecycle-closed.
- The active adapter resolves neutral cards at execution time. A missing protected capability
  blocks; wall-clock duration never chooses the reasoning tier.
- Before any optimized route, B0 records the same-commit control: exact sources, selected
  assertions, seeded defects, the global open set, actions, critical path, context bytes, runtime
  token/spend fields or `unavailable`, primary dimension/noise rule, and written materiality
  tolerances for every reported dimension. One shadow is allowed per mechanism revision; a failed
  pilot or shadow retains the full route.
- Every generated worker prompt carries verbatim:

  ```text
  a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.
  ```

- `start-impl/SKILL.md` and `impl-verify/SKILL.md` were respectively 79 B and 66 B under the
  33,000 B target at source measurement. Move duplicated detail to references before any net
  addition, then remeasure with `python3 tools/skill_payload_budget.py`.

## Cards

### IMPL-01: Freeze B0 and establish the single protected routing and economics contract

**Source:** `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#OP-01`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-01`, `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md#OP-01`
**Severity/Priority:** critical and medium
**Workstream:** B0 — baseline receipt and canonical policy
**Wave:** B0 — first, before any optimized route
**Reasoning tier:** high

#### Context

The repository has one runtime adapter but no quality-lossless four-budget receipt/admission
contract. The B0 control must exist before an optimization can claim a saving, and the policy must
remain in `references/runtime-execution.md`, not in a second resolver or a consumer-local matrix.

#### Reading at guide time

- `python3 -m unittest tests.test_runtime_execution_contract.CycleEconomicsReceiptTests` — source
  value: missing class.
- `python3 -m unittest tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests.test_the_policy_names_each_task_class_exactly_once` — source value: missing class.
- `python3 -m unittest tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests tests.test_goal_loop_contract.IndependentMeasurementRoutingTests` — source value: both classes absent.

#### What to do

1. Before changing production text or code, execute and record the B0 control in the implementation
   report using existing Markdown/report fields only. Predeclare every dimension, its materiality
   tolerance, the primary dimension/noise rule, and one-shadow-per-revision identity.
2. Put the eight task classes, final/evidence-only authority split, promoted protected floor,
   strongest-parent preservation, fail-closed protected capability rule, and four-budget receipt
   schema in `references/runtime-execution.md`.
3. Keep `review-cycle` a consumer of the canonical policy. Runtime tokens/spend remain literal
   `unavailable` when not exposed; no price, token count, or duration may be guessed or collapsed
   into a score.
4. Add focused tests that reject duration-to-tier routing, guessed prices, omitted retries,
   after-the-result dimension selection, absent materiality tolerance, or a repeated unchanged
   shadow.

#### Scope

- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- Dependencies: none.

#### Definition of Done

- [ ] The B0 receipt is complete before the first optimized path and has no production-edit claim.
- [ ] Exactly one canonical neutral policy and one runtime resolver remain.
- [ ] Protected semantic authority starts at `standard/promoted` or a stronger inherited rung.
- [ ] A test fails for each forbidden D2 shortcut and for economy as a protected verdict owner.

#### Edge cases

- Runtime monetary/token telemetry absent: record `unavailable`; retain locally observable counts.
- A stronger existing parent or judged rung: preserve it rather than downshifting to the floor.

#### Test scenarios

- **Unit:** an unrecorded retry or post-hoc noise rule makes the admission contract refuse.
- **Integration:** a receipt with all four dimensions stays a vector and cannot select a tier from elapsed time.

#### Dependencies

- Blocked by: none.
- Blocks: IMPL-02, IMPL-05, IMPL-08.

### IMPL-02: Replace the role-blind lifecycle gate with a closed staged-role plan

**Source:** `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#OP-05`
**Severity/Priority:** medium
**Workstream:** B1 — staged role-aware gate
**Wave:** B1 — after B0
**Reasoning tier:** high

#### Context

The generic tracked-Markdown-reader union runs even for a narrowly staged lifecycle artifact. Its
replacement must retain the lossless guard while selecting only trusted, code-owned gate IDs. A
Markdown `Read how` command remains data and can never become argv.

#### Reading at guide time

`python3 -m unittest tests.test_finding_guard.StagedArtifactRoleGatePlanTests tests.test_lifecycle_gate_dispatch.LifecycleGateDispatchTests` — source value: both the class and dispatcher module are absent.

#### What to do

1. Add a stateless staged-index role derivation to `references/finding_guard.py`; emit path/role
   evidence and a closed gate-ID set, not a persisted registry, cache, or command list.
2. Add `tools/lifecycle_gate_dispatch.py` as the sole closed ID-to-argv dispatcher. Reject missing,
   duplicate, unknown, foreign, ambiguous, unstaged, and parser-failed inputs before subprocesses.
3. Update lifecycle artifact emitters and the shared lifecycle rule so source, guide/Goal/plan,
   implementation, verification, outcome, executable, and mixed roles take the defined
   de-duplicated plan. Keep full/superset fallback for known-safe unknown structures and refuse
   when no safe route exists.
4. Move the pinned lexical-union contract only with the replacement and prove a marker-writing
   Markdown command cannot alter argv or create its marker.

#### Scope

- Files: `references/finding_guard.py`, `references/review-lifecycle.md`, `tools/lifecycle_gate_dispatch.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_finding_guard.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_runtime_execution_contract.py`, `tests/test_report_content_contract.py`
- Dependencies: IMPL-01.

#### Definition of Done

- [ ] Each staged role maps to closed, code-owned argv; mixed roles take the de-duplicated union.
- [ ] Unknown or foreign paths fail closed with every path/reason named.
- [ ] Removing the role-specific rule in favor of the lexical union reddens the focused contract.
- [ ] Lossless validation remains mandatory on every lifecycle route.

#### Edge cases

- A source report, an implementation report, and executable code staged together require the union.
- An unsupported role must not silently fall back to a guessed cheap route.

#### Test scenarios

- **Unit:** every enum value resolves to exactly one immutable argv tuple.
- **Integration:** a marker-writing Markdown command leaves the marker absent and dispatcher argv unchanged.

#### Dependencies

- Blocked by: IMPL-01.
- Blocks: IMPL-03, IMPL-04, IMPL-05, IMPL-08.

### IMPL-03: Memoize identical Markdown content for only one guard process

**Source:** `docs/audits/code-review-report-v14.md#CR-06`
**Severity/Priority:** low
**Workstream:** B2 — guard reader performance
**Wave:** B2 — after the role-aware gate
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context

`_read_markdown` re-parses byte-identical content hundreds of times during a mandatory lifecycle
gate. The optimization is safe only if it is content-keyed, process-local, and demonstrably
byte-equivalent to the uncached corpus result.

#### Reading at guide time

`python3 -c "import re;src=open('references/finding_guard.py').read();print(bool(re.search(r'(lru_cache\\|cache)\\s*\\)?\\s*\\n\\s*def _read_markdown', src)))"` — source value: `False`; baseline is 1,926 parses over 1,541 distinct contents.

#### What to do

1. Add process-lifetime-only memoization keyed on exact content bytes; do not persist state or key
   by path/object identity.
2. Extend the existing corpus-equivalence test with call-count and changed-byte coverage.
3. Retain every parser result and diagnostic exactly; the cache expires with the process.

#### Scope

- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- Dependencies: IMPL-02.

#### Definition of Done

- [ ] Cached and uncached analysis outputs are byte-equivalent across the corpus.
- [ ] Repeated identical content is read at most once per process; one changed byte is a new key.
- [ ] A fresh process has no cached result.

#### Edge cases

- Different paths with equal bytes share a read.
- The same path with changed bytes never shares a read.

#### Test scenarios

- **Unit:** instrumented reader count is bounded by distinct contents.
- **Integration:** full `finding_guard.py check` produces the same result with caching enabled.

#### Dependencies

- Blocked by: IMPL-02.
- Blocks: IMPL-08.

### IMPL-04: Group mutation evidence without reducing any selected assertion

**Source:** `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-01`, `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-02`, `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B3 — mutation evidence grouping and pilots
**Wave:** B3 — after the role-aware emitter migration
**Reasoning tier:** high

#### Context

The current route charges one mutation run per Card-walk point or selected verifier assertion even
when one product mutation and measured red set genuinely discriminate multiple members. The repair
must retain raw `A`, `ceil(sqrt(A))`, selected identities, serial mutable ownership, restoration,
and independent verifier sampling.

#### Reading at guide time

- `python3 -m unittest tests.test_falsifiable_card_contract.CardWalkEvidenceGroupTests` — source value: missing class.
- `python3 -m unittest tests.test_falsifiable_card_contract.FalsifiabilitySampleGroupingTests` — source value: missing class.
- `python3 -m unittest tests.test_falsifiable_card_contract.ProbePlanCostAndPilotTests` — source value: missing class.

#### What to do

1. Make every Card-walk point map to exactly one evidence group; group members only when one
   executed product mutation and attributable measured red set discriminate each member.
2. Preserve raw `A`, selected verifier identities, and `ceil(sqrt(A))`; record group membership,
   predicted/observed red sets, command group, baseline source, actual actions, and restoration.
3. Require a written command-aware plan with measured/inherited baseline accounting and one or two
   compile-safe pilots. Stop before the remaining series after mismatch, neutral, uncollected, or
   compile-failed evidence.
4. Keep one mutable checkout serial. Put equal command/target probes in a safe spec only when
   attribution permits, and prove the documented reset at an unsafe boundary.

#### Scope

- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tools/probe_runner.py`, `references/scratch_workspace.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_probe_runner.py`, `tests/test_managed_probe_entrypoint_contract.py`
- Dependencies: IMPL-02.

#### Definition of Done

- [ ] Every point/assertion is covered exactly once; ambiguous groups split to singleton evidence.
- [ ] The selected sample identities and formula remain visible and unchanged.
- [ ] Pilot failure prevents all remaining expensive actions.
- [ ] Restoration and single-owner serial mutation are proven by tests and measured evidence.

#### Edge cases

- A group with a red set that covers only two of three members is rejected.
- Equal commands on different targets do not inherit a baseline unless the declared predicate holds.

#### Test scenarios

- **Unit:** one unmapped point and one ambiguous group each redden the contract.
- **Integration:** one safe command/target spec reports shared baseline and reset behavior correctly.

#### Dependencies

- Blocked by: IMPL-02.
- Blocks: IMPL-05, IMPL-08.

### IMPL-05: Add lossless packets and the one stable worker protocol

**Source:** `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B4 — packet and protocol foundation
**Wave:** B4 — after mutation semantics freeze
**Reasoning tier:** high

#### Context

Every launch repeats full source and protocol text. A smaller packet is safe only when it is exact,
digest-pinned, exactly-once, consumer-revalidated, and fails to the full read on any unsupported
structure. It must not become a cache or a substitute for source truth.

#### Reading at guide time

`python3 -m unittest tests.test_context_packet.LosslessContextPacketTests tests.test_skill_behaviour.StableWorkerProtocolTests` — source value: packet module and both planned contract classes are absent.

#### What to do

1. Add a stdout-only `tools/context_packet.py` that emits exact source sections, whole/extracted
   digests, commit/path/anchor metadata, cited evidence, package tuple, and exactly-once coverage.
2. Refuse unresolved, changed, cross-file, ambiguous, legacy, or unsupported input and make the
   consumer select the complete original read after recomputing digests.
3. Move stable worker instructions to one on-demand protocol reference. Place the stable prefix
   before volatile card data without making prompt caching a correctness dependency.
4. Trim/move copied text before adding to `start-impl/SKILL.md` or `impl-verify/SKILL.md`; remeasure
   their payloads rather than claiming headroom.

#### Scope

- Files: `tools/context_packet.py`, `references/worker-execution-protocol.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `tests/test_context_packet.py`, `tests/test_skill_behaviour.py`
- Dependencies: IMPL-01, IMPL-04.

#### Definition of Done

- [ ] Packet coverage proves every requested identity appears exactly once with exact bytes/digests.
- [ ] Any mismatch/refusal selects the full source read before a worker launches.
- [ ] Every generated worker prompt has the canonical protocol path/digest and the verbatim recovery contract.
- [ ] Payload budget remains green without a new exemption.

#### Edge cases

- A packet that omits one cited effect row must refuse even with syntactically valid digests.
- A fresh verifier still opens original rows that decide security, intent, closure, or outcome.

#### Test scenarios

- **Unit:** changed digest, cross-file anchor, and duplicate identity all refuse.
- **Integration:** generated prompts preserve recovery text after protocol extraction.

#### Dependencies

- Blocked by: IMPL-01, IMPL-04.
- Blocks: IMPL-06, IMPL-07, IMPL-08.

### IMPL-06: Separate review evidence gathering from promoted semantic judgment

**Source:** `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B4 — review-lens consumer policy
**Wave:** B4 — after packet/protocol foundation
**Reasoning tier:** high

#### Context

Full and redo review waste protected context on inventory and can anchor semantic judgment on a
prior audit. The redesign must keep actual semantic audit and synthesis at the protected floor,
with any economy pass limited to evidence.

#### Reading at guide time

`python3 -m unittest tests.test_skill_behaviour.ReviewClusterCoverageTests tests.test_skill_behaviour.RedoFreshFirstTests` — source value: neither class exists.

#### What to do

1. Update the five accepted review consumers and shared review-area routing so source files map to
   at least one cluster and ambiguous security/data/build files select the full checklist.
2. Make economy inventory/prior-ID matching evidence-only; promoted synthesis reopens hotspots and
   owns clean/security/deduplication meaning.
3. Freeze fresh current-tree findings before a redo semantic worker reads the prior audit. Retain
   the complete committed comparison taxonomy for protected synthesis.
4. Add tests for unassigned/ambiguous files, premature prior-audit exposure, and a seeded miss that
   invalidates a clean verdict and escalates.

#### Scope

- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `learn-project/SKILL.md`, `vault-review/SKILL.md`, `references/review-areas.md`, `tests/test_skill_behaviour.py`
- Dependencies: IMPL-05.

#### Definition of Done

- [ ] Every review source file has at least one semantic cluster or fails to the full checklist.
- [ ] Economy workers cannot issue the final review verdict.
- [ ] A prior audit is unavailable until current findings freeze.

#### Edge cases

- A small scope whose scout costs more than it saves keeps one promoted worker.
- A sensitive file with two incompatible clusters fails full rather than picking one cheaply.

#### Test scenarios

- **Unit:** delete one cluster assignment and expect a named failure.
- **Integration:** expose the prior audit before freeze and expect the fresh-first contract to fail.

#### Dependencies

- Blocked by: IMPL-05.
- Blocks: IMPL-08.

### IMPL-07: Protect future-cycle handover intent and consumer-only routing

**Source:** `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md#OP-02`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-06`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-07`
**Severity/Priority:** medium
**Workstream:** B5 — handover precedence and consumer falsifiability
**Wave:** B5 — after policy/packet foundations
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context

An operator asking for a handover prompt for a future Review Cycle must receive handover, not an
admission that silently creates lifecycle artifacts. At the same time consumer surfaces must cite
the one policy home and each routing invariant needs a non-inert reversible probe.

#### Reading at guide time

- `python3 -m unittest tests.test_skill_behaviour.HandoverIntentPrecedenceTests tests.test_review_cycle_change_brief_contract.HandoverExclusionContractTests` — source value: both planned classes absent.
- `python3 -m unittest tests.test_skill_behaviour.RuntimeActionConsumerTests tests.test_review_cycle_change_brief_contract.ReviewCycleRoutingConsumptionTests tests.test_falsifiable_card_contract.RoutingPolicyProbeContractTests` — source value: all planned classes absent.

#### What to do

1. Give `handover` precedence for exact English and Polish future-cycle requests while preserving
   wrap-up-first and the documented urgent exception.
2. Make it impossible for that route to create a spec, operator source, guide, Goal, parent cycle,
   decisions report, admission, or gate run before the receiving session begins.
3. Update consumers to cite the shared runtime policy rather than duplicate matrix/fallback/model
   logic. Add one disjoint, restored mutation per routing invariant.
4. Keep every card/vendor-neutral artifact free of a new model matrix or router state.

#### Scope

- Files: `handover/SKILL.md`, `operator-brief/SKILL.md`, `review-cycle/SKILL.md`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_skill_behaviour.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_falsifiable_card_contract.py`
- Dependencies: IMPL-01, IMPL-05.

#### Definition of Done

- [ ] EN/PL future-cycle handover prompts select handover and retain wrap-up semantics.
- [ ] Removing the no-side-effect boundary reddens even if handover ranking remains green.
- [ ] Review Cycle consumes—not duplicates—the canonical routing policy.
- [ ] Every routing regression has a single reversible, restored probe.

#### Edge cases

- An urgent machine-ending handover retains the existing exception.
- A phrase naming both a handover and a future cycle cannot pass through operator-brief first.

#### Test scenarios

- **Unit:** exact English and Polish collision fixtures select handover.
- **Integration:** force a pre-receiving-session lifecycle side effect and expect the exclusion contract to fail.

#### Dependencies

- Blocked by: IMPL-01, IMPL-05.
- Blocks: IMPL-08.

### IMPL-08: Make delivery evidence, Goal projection, and protected verdict ownership coherent

**Source:** `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#OP-04`, `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#OP-06`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-02`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-03`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-04`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-05`
**Severity/Priority:** critical and medium
**Workstream:** B6 — protected delivery integration, output, and measurement
**Wave:** B6 — serial integration after all prerequisites
**Reasoning tier:** high

#### Context

The system must distinguish an economy runner's raw complete block from a protected verifier's
meaning, preserve fresh independent measurement, keep compact chat as a projection of a durable
artifact, and ensure a cheap Goal evaluator only matches a protected terminal attestation.

#### Reading at guide time

- `python3 -m unittest tests.test_report_content_contract.CycleCostAndProjectionTests tests.test_goal_loop_contract.MechanicalTerminalAttestationTests` — source value: both classes absent.
- `python3 -m unittest tests.test_skill_behaviour.WholeBlockReuseBehaviourTests.test_an_economy_produced_block_is_revalidated_before_any_reuse` — source value: named method absent.
- `python3 -m unittest tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests tests.test_goal_loop_contract.IndependentMeasurementRoutingTests tests.test_report_content_contract.RoutingEvidenceContractTests` — source value: planned classes absent.

#### What to do

1. Let one economy runner execute only deterministic whole-block evidence after writers terminate;
   require the promoted/stronger verifier to recompute every reuse predicate and rerun on any
   missing or changed fact. Never reuse semantic/security/lifecycle/outcome verdicts or non-inert
   probes.
2. Make `impl-verify`, `outcome-review`, and re-review no-history, independently identified,
   clean-commit, writer-terminal, at-least-judged-rung operations. Missing protected capability
   blocks or abstains.
3. Keep full immutable reports/ledgers complete; make chat and Goal non-terminal output compact
   projections. Only the protected phase owner may mint the versioned terminal attestation; the
   evaluator mechanically matches it.
4. Extend routing receipts with expected base, started HEAD, route/authority, capability,
   workspace, fallback/escalation, execution owner, and verdict owner. Carry the exact recovery
   sentence in every generated prompt.
5. Integrate serially, run the complete documented quality block on one clean commit, and execute
   every listed reversible probe with target, mutation, expected/observed red sets, restoration,
   owner, route, and action cost.

#### Scope

- Files: `review-cycle/SKILL.md`, `references/goal-loop.md`, `references/prototype-delivery-phase-machine.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `references/review-lifecycle.md`, `tests/test_goal_loop_contract.py`, `tests/test_report_content_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`
- Dependencies: IMPL-01 through IMPL-07.

#### Definition of Done

- [ ] A changed reuse predicate forces a rerun; an economy-produced block never becomes a verdict by itself.
- [ ] Independent measurements block without freshness, writer terminality, or the protected rung.
- [ ] Durable report content and compact projections are independently tested.
- [ ] A fabricated terminal marker, red gate, missing digest, or open target cannot end Goal success.
- [ ] One clean integration commit passes the full repository quality block and all reversible probes.

#### Edge cases

- Runtime price/token data absent: report `unavailable`, not a fabricated savings claim.
- A failed pilot or shadow keeps the full route; a repeat needs changed mechanism or operator evidence.

#### Test scenarios

- **Unit:** alter one reuse-key byte and require the verifier to rerun.
- **Integration:** let a cheap evaluator attempt a terminal attestation and require the protected-authority contract to reject it.

#### Dependencies

- Blocked by: IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06, IMPL-07.
- Blocks: independent verification and ordered outcomes only.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Four-budget B0/D2 receipt | IMPL-01 | `references/runtime-execution.md` | IMPL-05, IMPL-08 |
| Closed staged role gate plan | IMPL-02 | `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py` | IMPL-03, IMPL-08 |
| Content-keyed process memoization | IMPL-03 | `references/finding_guard.py` | lifecycle gates |
| Evidence-group mutation plan | IMPL-04 | delivery skills and probe runner | IMPL-08 verification |
| Stateless packet and stable protocol | IMPL-05 | `tools/context_packet.py`, protocol reference | every launch surface |
| Protected terminal attestation | IMPL-08 | phase/Goal/report surfaces | mechanical Goal matcher |

## Execution plan

Runtime and workspace mode are resolved only at execution time by `references/runtime-execution.md`.
All cards are protected semantic work at `standard/promoted` or stronger; no economy agent owns a
card or verdict. Shared paths require the listed serial waves, so no two writers own a collision
file simultaneously. One `/start-impl` across all waves is one delivery round; its fresh independent
verification completes that round.

| Guide execution wave | Agents | Cards | Reasoning | Start profile | Dependencies |
|---|---:|---|---|---|---|
| B0 | 1 sequential | IMPL-01 | high | default | none |
| B1 | 1 sequential | IMPL-02 | high | default | B0 |
| B2 | 1 sequential | IMPL-03 | standard | promoted | B1 |
| B3 | 1 sequential | IMPL-04 | high | default | B1 |
| B4a | 1 sequential | IMPL-05 | high | default | B0, B3 |
| B4b | 1 sequential | IMPL-06 | high | default | B4a |
| B5 | 1 sequential | IMPL-07 | standard | promoted | B0, B4a |
| B6 | 1 sequential | IMPL-08 | high | default | B0–B5 |

The resulting integration must run the complete documented `CLAUDE.md` quality-gate block with a
Python environment that has `markdown-it-py` and Node 22 selected for the Node half. Green local
gates remain local evidence only; they do not claim CI success.

## Handoff

- Source: `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md`, `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md`, `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md`, `docs/audits/code-review-report-v14.md`
- Scope: `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06}`; `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07}`; `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#{OP-01,OP-02,OP-03}`; `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md#{OP-01,OP-02}`; `docs/audits/code-review-report-v14.md#CR-06`
- State: planned
- Evidence: `bcf28de086a2ef076758762cd8730a7c000b7338`; `finding_guard.py open` reports all 19 target refs open at this base
- Next: await explicit implementation authorization, then run `/start-impl docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`
