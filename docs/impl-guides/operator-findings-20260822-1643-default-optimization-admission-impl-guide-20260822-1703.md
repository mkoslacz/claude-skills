# Implementation guide — default optimization admission

**Toolkit version:** 10.0.0
**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md`
**Generated:** 2026-08-22 17:03:41 +0200
**Severity filter:** medium
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md`
**Parent cycle:** `docs/impl-guides/review-cycle-capability-20260822-1703.md`

## Scope and lineage

This is a new capability package. It does not resume or edit the terminal 20260821 economics
package, its ledger, or the blocked 20260822 memo package. The initial implementation creates
measurable V3 candidates and a prospective B0 declaration only. No card in this guide changes a
default. A fresh protected verifier runs each one permitted shadow, then a later exact re-plan may
contain selector-only cutover cards for admitted mechanisms. A rejected, incomplete, or materially
regressive shadow retains the current full route.

The target refs are the eight rows in the source report. The existing blocked
`docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01` is recurrence
evidence for the memo card only; it is not a root or a card source in this package.

## Delivery constraints

- Every V3 shadow is prospective: the implementation report declares the revision, exact source,
  seed, assertion, primary metric, noise rule, all four dimension tolerances, one-run limit, and
  temporary-result handoff **before** a candidate command runs.
- Every shadow uses one clean detached worktree at the committed B0-report HEAD, identical inputs,
  one control process and one candidate process, no retries, and an external `mktemp -d` result file
  that is atomically written, copied verbatim with SHA-256 into the verification report, then
  deleted. This is transport only, not a store or cache.
- Tokens and money are literal `unavailable` unless the runtime emits them. They never mask a
  regression or choose a reasoning tier. Wall tolerance is predeclared per revision; coordination
  records processes, commands, reads, retries, prompt/context bytes, and cleanup.
- Fresh verification and outcome are no-history protected work. Launch them explicitly at
  `gpt-5.6-terra` / `ultra` when the selector accepts it, record the actual launch receipt, and
  block rather than guessing an unavailable model or effort.
- Every generated worker brief carries verbatim: `a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.`
- `full-no-cache-v2`, `full-staged-v2`, `full-prefix` plus complete originals, full-singleton
  probes, full review coverage, and ordinary deterministic-gate execution remain live fallbacks.
  No card adds a lifecycle/routing store, cache service, vendor matrix, or economy verdict owner.

## Cards

### IMPL-01: Seal the V3 observation envelope before any candidate measurement

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-01`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-02`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-03`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — prospective evidence foundation
**Wave:** B0 — serial foundation
**Reasoning tier:** high

#### Context

The prior memo shadow lost its final JSON after the process had run, and the old role observation
was only a planner reading. Every candidate needs one reproducible, code-owned observation envelope
without turning an artifact into a durable state store.

#### Reading at guide time

`python3 -m unittest -v tests.test_finding_guard.DefaultOptimizationAdmissionTests.test_memoized_reader_default_requires_admitted_shadow` — exit 1 — named contract is absent.

#### What to do

1. Add a stdout-only `tools/optimization_shadow.py` with eight closed scenario identifiers:
   memo, executed role gate, transport, grouped probes, extended route, redo route, latest route,
   and deterministic Node reuse. Reject free-form commands, unknown scenarios, dirty bases,
   mismatched index trees, missing output, or a repeated observation.
2. Make its one atomic JSON envelope contain the exact control/candidate argv hashes, result
   digests, exits, counters, monotonic times, seed/head/index digests, route revision, and cleanup
   facts. It may write exactly one mode-0600 temporary result outside the repository so the fresh
   verifier can embed it in the immutable report; it must create no repository file, registry, or
   persistent cache.
3. Extend the canonical receipt contract with the V3 evidence handoff shape, while retaining the
   existing rule that an implementation report declares B0 before a verifier runs either arm.
4. Add contracts that mutate one envelope binding at a time and prove missing, malformed, duplicate,
   or post-result-selected fields retain the full route.

#### Scope

- Files: `tools/optimization_shadow.py`, `references/runtime-execution.md`, `references/review-lifecycle.md`, `tests/test_optimization_shadow.py`, `tests/test_runtime_execution_contract.py`
- New files: `tools/optimization_shadow.py`, `tests/test_optimization_shadow.py`
- Dependencies: none

#### Definition of Done

- [ ] A scenario cannot execute a Markdown-derived or free-form command.
- [ ] One complete result carries both arms and every identity/digest/counter needed by a fresh verifier.
- [ ] Missing result capture blocks admission and never causes an automatic retry.
- [ ] The implementation report can declare all four dimensions and one-shadow rule prospectively.

#### Edge cases

- A child exits after writing malformed JSON and the verifier records a blocked observation rather than fabricating zero actions.
- A candidate result from a different index tree is rejected even when its defect text matches.

#### Test scenarios

- **Unit:** removing one route digest produces the exact named envelope defect.
- **Integration:** a fresh process receives only the closed scenario, captures both arms, and leaves no repository residue.

#### Dependencies

- Blocked by: none.
- Blocks: IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06, IMPL-07, IMPL-08, IMPL-09.

### IMPL-02: Prepare the memoized-reader V3 candidate without changing its default

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Markdown reader candidate
**Wave:** B1 — serial with role-gate work
**Reasoning tier:** high

#### Context

`candidate-memoized-v2` is safe in tests but its allowed observations are exhausted or incomplete.
The new V3 revision must make actual CLI behavior independently observable while the unflagged
route remains `full-no-cache-v2`.

#### Reading at guide time

`python3 -m unittest -v tests.test_finding_guard.DefaultOptimizationAdmissionTests.test_memoized_reader_default_requires_admitted_shadow` — exit 1 — named contract is absent.

#### What to do

1. Add an explicit `candidate-memoized-v3` reader route that preserves raw-byte content keys,
   process lifetime, patched-parser bypass, and fresh mutable return values.
2. Bind the closed V3 scenario to real `finding_guard check` invocation with an omitted control flag
   and explicit candidate flag; use one guide-shaped staged scope-mismatch seed and record normalized
   stdout/stderr plus `core.process` calls.
3. Add the source-mandated admission contract: it must pass only when a committed protected
   verification record proves exact parity, strictly lower parser calls with noise zero, no retry,
   and every predeclared tolerance. Do not change the CLI default in this guide.

#### Scope

- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- Dependencies: IMPL-01

#### Definition of Done

- [ ] The omitted reader-route flag still selects `full-no-cache-v2`.
- [ ] The V3 candidate reads equal raw bytes once per fresh process and distinguishes LF from CRLF.
- [ ] The admission contract reddens if parity, count, seed, result SHA, or one-shadow binding changes.
- [ ] No default, documentation, or emitted prompt claims a cutover before a later admitted re-plan.

#### Edge cases

- A patched CommonMark parser bypasses the candidate cache rather than receiving a canonical cached result.
- A second request for the same unchanged V3 observation is refused.

#### Test scenarios

- **Unit:** a one-byte input change produces a second parser call.
- **Integration:** real CLI control and candidate return the same seeded lifecycle defect with different counted reads only.

#### Dependencies

- Blocked by: IMPL-01.
- Blocks: fresh verification and a possible memo cutover guide.

### IMPL-03: Prepare an executed role-aware V3 gate candidate

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — staged lifecycle gate candidate
**Wave:** B1 — serial after IMPL-02 in the shared guard owner
**Reasoning tier:** high

#### Context

The old role result compared five planned IDs with eight planned IDs and stopped at the lossless
reader. It did not establish that fewer relevant reader subprocesses execute. The V3 shadow must
exercise the real fixed dispatcher on a valid staged package and separately prove the mandatory
lossless reader still catches a later seeded defect.

#### Reading at guide time

`python3 -m unittest -v tests.test_lifecycle_gate_dispatch.DefaultOptimizationAdmissionTests.test_role_aware_default_requires_admitted_execution_shadow` — exit 1 — named contract is absent.

#### What to do

1. Add explicit `candidate-role-aware-v3` planning/execution evidence that records closed GateId
   order, fixed argv hashes, launched subprocess count, and exit/output parity without parsing
   Markdown into commands.
2. Create a deterministic valid staged artifact fixture that lets both full and candidate routes run
   their selected readers, plus a second, relevant later-reader defect fixture that proves lossless
   remains mandatory and no required reader is silently omitted.
3. Add the admission contract requiring strict executed relevant-gate reduction, identical normalized
   result for the valid case, named later-reader defect parity, zero retry, and predeclared wall and
   coordination tolerances. Keep `full-staged-v2` as the omitted CLI default.

#### Scope

- Files: `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py`, `tests/test_finding_guard.py`, `tests/test_lifecycle_gate_dispatch.py`
- Dependencies: IMPL-01, IMPL-02

#### Definition of Done

- [ ] V3 measures subprocesses executed by the fixed dispatcher, not only `gate-plan` output.
- [ ] Full and candidate use the same staged blob, valid package, and later-reader defect fixtures.
- [ ] An unknown, dirty, foreign, ambiguous, or unstaged artifact still refuses before subprocess launch.
- [ ] The default dispatcher route remains `full-staged-v2` until a later cutover card.

#### Edge cases

- A candidate with fewer planned IDs but an omitted relevant reader fails admission.
- A malformed report caught by lossless cannot be used to claim that candidate execution was cheaper.

#### Test scenarios

- **Unit:** changing one closed argv tuple reddens the executed-transcript contract.
- **Integration:** full and V3 candidate run fixed readers on the same valid package and preserve the later-reader defect.

#### Dependencies

- Blocked by: IMPL-01, IMPL-02.
- Blocks: fresh verification and a possible role-gate cutover guide.

### IMPL-04: Prepare verified compact worker-context transport

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — packet transport candidate
**Wave:** B2 — foundation before transport consumers
**Reasoning tier:** high

#### Context

Packets and one canonical protocol already fail safely, but `full-prefix` plus complete originals
is deliberately the launch default. The candidate must reduce only repeated transport, never the
protected reader’s access to original intent, security, closure, or outcome rows.

#### Reading at guide time

`python3 -m unittest -v tests.test_context_packet.DefaultOptimizationAdmissionTests.test_verified_packet_transport_default_requires_admitted_shadow` — exit 1 — named contract is absent.

#### What to do

1. Define an explicit V3 compact transport request/verification path using the existing packet
   builder, exact request order, protocol digest, and `full_read_paths`; refuse to the complete
   originals on any unsupported, changed, cross-file, or ambiguous input.
2. Add a closed shadow scenario that compares the same launch tuple under `full-prefix` plus originals
   and verified prefix/packet transport, measures transported bytes including verification overhead,
   and checks the recovery sentence verbatim.
3. Wire every current worker-prompt consumer to express the candidate as explicit only; preserve the
   bootstrap full prefix and full original reads as the default until a later cutover guide changes it.
4. Add admission contracts and one-byte mutation cases for packet digest, recovery placement,
   original-read fallback, and a protected original-row reopen.

#### Scope

- Files: `tools/context_packet.py`, `references/worker-execution-protocol.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `learn-project/SKILL.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `vault-review/SKILL.md`, `references/goal-loop.md`, `tests/test_context_packet.py`, `tests/test_skill_behaviour.py`, `tests/test_goal_loop_contract.py`
- Dependencies: IMPL-01

#### Definition of Done

- [ ] The candidate has exact request, base, digest, protocol, and original-read bindings.
- [ ] A packet mismatch sends every trusted original to the worker before launch.
- [ ] Transport bytes are measured without claiming token or model savings.
- [ ] No prompt consumer treats a packet as semantic authority or changes default route yet.

#### Edge cases

- A cited outcome row omitted from an otherwise valid packet forces full originals.
- A full-prefix digest mismatch cannot be hidden by a matching protocol path.

#### Test scenarios

- **Unit:** changing one requested source byte produces the exact full-read fallback.
- **Integration:** every generated fresh brief preserves the full prefix and recovery sentence before volatile data.

#### Dependencies

- Blocked by: IMPL-01.
- Blocks: IMPL-06, IMPL-07, IMPL-08 and a possible transport cutover guide.

### IMPL-05: Make validated mutation grouping the safe normal policy

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — grouped mutation candidate
**Wave:** B2 — serial mutation owner
**Reasoning tier:** high

#### Context

The runner can safely execute a supplied `evidence_plan`, but no generator yet chooses it as an
explicit V3 candidate for an attributable plan. The possible later default is conditional: valid
grouping; otherwise an explicit full-singleton run. It is never “group everything”.

#### Reading at guide time

`python3 -m unittest -v tests.test_probe_runner.DefaultOptimizationAdmissionTests.test_valid_grouping_is_default_only_for_attributable_plan` — exit 1 — named contract is absent.

#### What to do

1. Add an explicit `candidate-grouped-v3` plan-selection step that emits grouping only when raw
   `A`, selected identities, `ceil(sqrt(A))`, one-to-one membership, red-set discrimination,
   command/target, pilots, and restore conditions are already valid; otherwise it emits an
   explicit full-singleton plan. The omitted/default route remains full-singleton in this guide.
2. Bind a V3 shadow to the same selected assertions, mutation seed, observed red sets, and restore:
   compare grouped command actions with full-singleton actions and include planner/pilot overhead.
3. Preserve no in-run fallback: a grouped mismatch, neutral, uncollected, compile-failed, or invalid
   plan stops and recommends a later singleton run instead of silently changing evidence mode.
4. Add admission contracts for action reduction/noise zero, exact selected identity parity, restore,
   retry count, and explicit candidate selection without claiming a global grouping mode or a
   cutover.

#### Scope

- Files: `tools/probe_runner.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/worker-execution-protocol.md`, `tests/test_probe_runner.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_managed_probe_entrypoint_contract.py`
- Dependencies: IMPL-01

#### Definition of Done

- [ ] An explicit `candidate-grouped-v3` request selects grouping only for a valid attributable
  plan; the omitted/default route and every unsafe plan select or recommend singleton explicitly.
- [ ] Grouped and singleton shadows preserve raw `A`, selected IDs, red sets, restoration, and serial checkout ownership.
- [ ] Grouped action reduction is strict after all recorded pilot/planner actions.
- [ ] A failed grouped run never silently executes singleton work in the same batch.

#### Edge cases

- Two members sharing a method-name suffix but not a full test identity are rejected as ambiguous.
- A pilot that succeeds without a collected baseline is not counted as evidence.

#### Test scenarios

- **Unit:** deleting one attributable member makes the plan select full-singleton.
- **Integration:** the same command/target fixture records grouped actions lower than singleton and restores the checkout.

#### Dependencies

- Blocked by: IMPL-01.
- Blocks: fresh verification and a possible grouping-policy cutover guide.

### IMPL-06: Add a fail-closed routed extended-review candidate

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — review route planner and extended consumer
**Wave:** B3 — review foundation
**Reasoning tier:** high

#### Context

Existing C1–C5 assignments are policy text and full review remains the default. A route candidate
must validate a protected-authored, current-run plan mechanically; it cannot decide semantic
classification or let a scout declare clean.

#### Reading at guide time

`python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_extended_routed_coverage_default_requires_admitted_shadow` — exit 1 — named contract is absent.

#### What to do

1. Add stdout-only `tools/review_route_plan.py`: accept protected-authored current source paths,
   SHA-256 bytes, C1–C5/FULL assignments, consumer, and evidence; recompute every digest and expand
   `FULL` to all clusters. Missing, duplicate, unsafe, unknown, ambiguous, or sensitive rows refuse
   routed mode and emit the complete full plan.
2. Make extended review consume an explicit candidate plan while the existing full route remains
   default. Preserve full-prefix transport, protected synthesis, and every source’s original bytes.
3. Create `D2-REVIEW-EXTENDED-v1`: one covered file, one unknown/ambiguous file, and one
   security/data/build-sensitive file share the same commit and seeded defects. Measure protected
   delivery/checklist bytes including planner overhead; require strict reduction/noise zero plus
   protected defect parity and full fallback for unsafe rows.
4. Add exact default-admission, route-plan, cluster, and reversible probe contracts.

#### Scope

- Files: `tools/review_route_plan.py`, `references/review-areas.md`, `extended-code-review/SKILL.md`, `tests/test_review_route_plan.py`, `tests/test_skill_behaviour.py`
- New files: `tools/review_route_plan.py`, `tests/test_review_route_plan.py`
- Dependencies: IMPL-01, IMPL-04

#### Definition of Done

- [ ] Every routed row is digest-pinned and assigned exactly once; `FULL` expands losslessly.
- [ ] Unknown, ambiguous, and sensitive inputs choose complete coverage before a worker launches.
- [ ] Protected synthesis, not the planner or an economy scout, owns every semantic result.
- [ ] No default changes before a separate admitted re-plan.

#### Edge cases

- A source whose bytes change after route construction refuses routed mode even when its path is unchanged.
- A security file with a valid ordinary cluster still expands to full coverage.

#### Test scenarios

- **Unit:** an ambiguous assignment produces a full route with the named reason.
- **Integration:** the three seeded file classes preserve protected findings while only safe rows reduce delivery bytes.

#### Dependencies

- Blocked by: IMPL-01, IMPL-04.
- Blocks: IMPL-07, IMPL-08 and possible review cutover guides.

### IMPL-07: Add a fresh-first routed redo-review candidate

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — redo consumer
**Wave:** B4 — after review route planner
**Reasoning tier:** high

#### Context

Redo must not use a previous audit to choose what the fresh semantic review sees. It may consume the
validated route planner only for the current-tree evidence phase; prior content remains unavailable
until the fresh finding set freezes.

#### Reading at guide time

`python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_redo_routed_coverage_default_requires_admitted_shadow` — exit 1 — named contract is absent.

#### What to do

1. Consume the shared planner for current-tree routing only; omit prior-audit paths and content from
   route construction and all semantic worker input before the fresh-findings freeze.
2. Add `D2-REVIEW-REDO-v1` with the covered/ambiguous/sensitive sources, a prior-audit fixture, and
   a seeded miss. Require the complete ten-status taxonomy, full fallback, and stronger fresh review
   when a candidate misses a seeded defect.
3. Keep the full fresh route default until a later admitted cutover guide changes only the selector.

#### Scope

- Files: `redo-code-review/SKILL.md`, `tests/test_skill_behaviour.py`
- Dependencies: IMPL-06

#### Definition of Done

- [ ] The candidate cannot access prior content before fresh findings freeze.
- [ ] Covered, ambiguous, and sensitive source routes preserve fresh findings and full fallback.
- [ ] A seeded miss invalidates clean and escalates to a fresh stronger reviewer.
- [ ] The ten comparison statuses remain available only to protected synthesis.

#### Edge cases

- A prior ID matching a candidate finding cannot erase a fresh finding.
- A route that lacks measured payback stays full even when all assignments parse.

#### Test scenarios

- **Unit:** moving prior content before the freeze produces the exact admission defect.
- **Integration:** the redo shadow preserves the seeded finding and its escalation under a routed current-tree plan.

#### Dependencies

- Blocked by: IMPL-06.
- Blocks: a possible redo cutover guide.

### IMPL-08: Add a conditional routed latest-changes candidate

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — latest-changes consumer
**Wave:** B4 — after review route planner
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context

Latest-changes can save duplicated review delivery only for a validated multi-file changed-source
plan. A small, non-positive-payback, unknown, ambiguous, or sensitive change stays on the existing
complete relevant-area route.

#### Reading at guide time

`python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_latest_routed_coverage_default_requires_admitted_shadow` — exit 1 — named contract is absent.

#### What to do

1. Consume the shared planner with exact changed-source inputs and make the candidate conditional on
   a validated multi-file plan with positive same-run payback after planner/prefix overhead.
2. Add `D2-REVIEW-LATEST-v1` with covered and unsafe changed sources; measure route-specific
   delivery bytes/actions while protected synthesis preserves all semantic results.
3. Keep the complete relevant-area route as default/fallback until a separate admission/cutover
   guide makes a selector-only change.

#### Scope

- Files: `latest-changes-review/SKILL.md`, `tests/test_skill_behaviour.py`
- Dependencies: IMPL-06

#### Definition of Done

- [ ] Only a validated positive-payback multi-file plan can select the candidate.
- [ ] Every changed source remains fully available to protected semantic judgment.
- [ ] Unknown, ambiguous, sensitive, and small scopes retain complete coverage.
- [ ] The admission test fails if a candidate is called default without a V3 receipt.

#### Edge cases

- A three-file plan whose planner overhead erases the saving remains on the full route.
- A sensitive changed file expands to every cluster even when other files are safely routed.

#### Test scenarios

- **Unit:** deleting the payback check forces the default-admission contract red.
- **Integration:** a mixed changed-source set preserves protected findings and records the unsafe full fallback.

#### Dependencies

- Blocked by: IMPL-06.
- Blocks: a possible latest-changes cutover guide.

### IMPL-09: Make whole-block reuse an actual protected candidate

**Source:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — deterministic Node evidence reuse
**Wave:** B5 — serial delivery integration
**Reasoning tier:** high

#### Context

Current reuse tests validate synthetic records, but no production producer/consumer reduces repeated
deterministic work. The first bounded candidate must be the fixed Node pair `npm run format:check`
and `npm run lint`, never an arbitrary command runner. Python, report readers, live/audit commands,
semantic judgment, and non-inert probes remain independent work.

#### Reading at guide time

`python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_whole_block_reuse_default_requires_admitted_shadow` — exit 1 — named contract is absent.

#### What to do

1. Add stdout-only `tools/node_gate_evidence.py` for exactly the fixed Node argv in
   `design-prototype/tools`, after writers are terminal. Emit a complete ephemeral envelope and
   refuse repository-local logs, arbitrary commands, missing terminality, or a second producer.
2. Make protected consumers recompute every existing reuse binding and independently run all work
   outside the admitted pair. A one-consumer batch, changed fact, missing fact, or invalid log runs
   the ordinary commands.
3. Add `D2-REUSE-NODE-v1` against the same clean behavior-changing batch. Primary is strict fixed
   command-action reduction for at least two eligible consumers; require exact output/exit/runtime,
   tool, tree, owner, and log binding parity plus predeclared wall/coordination tolerances.
4. Keep reuse explicit until a later guide receives an admitted protected result; use concise
   pointers rather than growing mandatory skill payloads.

#### Scope

- Files: `tools/node_gate_evidence.py`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_node_gate_evidence.py`, `tests/test_skill_behaviour.py`
- New files: `tools/node_gate_evidence.py`, `tests/test_node_gate_evidence.py`
- Dependencies: IMPL-01, IMPL-04, IMPL-05, IMPL-06, IMPL-07, IMPL-08

#### Definition of Done

- [ ] Only the fixed format/lint pair can be produced and only after all writers terminate.
- [ ] Two eligible consumers can reuse one complete deterministic envelope; every invalidation reruns.
- [ ] No semantic/security/outcome verdict, report-staged reader, Python gate, live Node command, or non-inert probe is reused.
- [ ] The current full route remains default until a later admitted cutover card.

#### Edge cases

- A matching digest with a missing runtime version still forces a rerun.
- A second consumer with a different checkout cannot inherit the first consumer’s Node evidence.

#### Test scenarios

- **Unit:** changing one completed stdout byte forces ordinary fixed argv execution.
- **Integration:** two eligible consumers reduce fixed command actions while every excluded command still reruns.

#### Dependencies

- Blocked by: IMPL-01, IMPL-04, IMPL-05, IMPL-06, IMPL-07, IMPL-08.
- Blocks: fresh verification and possible reuse cutover guide.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Closed V3 shadow envelope | IMPL-01 | `tools/optimization_shadow.py` | IMPL-02–IMPL-09, fresh verifier |
| Executed role-gate transcript | IMPL-03 | dispatcher + guard contracts | protected role admission |
| Verified compact transport candidate | IMPL-04 | packet/protocol consumers | launch surfaces |
| Fail-closed review route plan | IMPL-06 | `tools/review_route_plan.py` | extended, redo, latest |
| Fixed Node evidence producer | IMPL-09 | `tools/node_gate_evidence.py` | protected delivery consumers |

## Execution plan

Runtime and workspace mode are resolved at execution time by `references/runtime-execution.md`.
All work is protected semantic or architecture work at `standard/promoted` or stronger. One
implementation owner is serialized across collision files; no economy worker owns a card or verdict.
The initial `/start-impl` creates candidates and a prospective B0 implementation report only. A
fresh no-history verifier then runs each one permitted V3 shadow. Any admitted mechanism is
replanned into a separate selector-only cutover guide; failed or incomplete mechanisms retain their
full default.

### Guide execution wave B0 — foundation

- **Agent 1 — Workstream A: prospective evidence foundation** — IMPL-01 — files: runtime/lifecycle evidence and closed shadow tool — complexity: L — reasoning: high

### Guide execution wave B1 — guard candidates (serial)

- **Agent 2 — Workstream B: memo and executed role gate** — IMPL-02, IMPL-03 — files: `references/finding_guard.py`, dispatcher, their tests — complexity: L — reasoning: high. The cards share the guard and test owners, so splitting them would create a false parallel boundary.

### Guide execution wave B2 — candidate foundations (serial shared protocol owner)

- **Agent 3 — Workstreams C and D: packet transport, then grouped mutation candidate** —
  IMPL-04, IMPL-05 — files: packet/protocol, prompt consumers, probe runner, mutation skills, and
  their contracts — complexity: L — reasoning: high. These cards share the canonical worker
  protocol and launch-surface contracts, so splitting them would create a false parallel boundary.

### Guide execution wave B3 — routed review foundation

- **Agent 5 — Workstream E: route planner and extended review** — IMPL-06 — files: planner, review areas, extended consumer — complexity: L — reasoning: high

### Guide execution wave B4 — routed consumers (serial shared contract owner)

- **Agent 6 — Workstream F: redo review** — IMPL-07 — files: redo consumer and shared behavior contracts — complexity: M — reasoning: high
- **Agent 7 — Workstream G: latest-changes review** — IMPL-08 — files: latest consumer and shared behavior contracts — complexity: M — reasoning: standard — starting profile: promoted

### Guide execution wave B5 — integration

- **Agent 8 — Workstream H: deterministic Node evidence reuse** — IMPL-09 — files: Node evidence, lifecycle/skill pointers, integration contracts — complexity: L — reasoning: high
- **Agent 9 — integration owner** — all cards — files: declared collision surfaces only — complexity: L — reasoning: high. Write the implementation report with the prospective B0 declarations, run the full quality block, and do not run a candidate shadow before that report is committed.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---:|---|---|---|---|---|
| B0 | 1 | IMPL-01 | L | high | default | none |
| B1 | 1 serial | IMPL-02, IMPL-03 | L | high | default | B0 |
| B2 | 1 serial | IMPL-04, IMPL-05 | L | high | default | B0 |
| B3 | 1 | IMPL-06 | L | high | default | B0, B2 transport |
| B4 | 2 serial | IMPL-07, IMPL-08 | M | high / standard | default / promoted | B3 |
| B5 | 2 serial | IMPL-09 + integration | L | high | default | B0–B4 |

## Handoff

- Source: `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md`
- Scope: `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08}`
- State: planned
- Evidence: `453b8b0c6fc50af6c90e6d6ad4cf1b9b3226da41`; all eight admission-contract selectors are absent at emission and the 106 current safety/candidate-only contracts pass
- Next: commit the package, call `begin_implementation_attempt` with IMPL-01 through IMPL-09, then `/start-impl docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md`
