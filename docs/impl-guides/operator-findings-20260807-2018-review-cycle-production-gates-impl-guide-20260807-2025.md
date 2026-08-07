# Implementation Guide — Review Cycle production gates

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 20:25:01 +0200
**Source:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
**Severity filter:** `medium` (3/3 findings selected)
**Target:** `.` — Review Cycle delivery contract and `design-prototype/tools` quality gates

## Triage and subject recurrence

| Source | Decision | Prior subject cycles | Rationale |
|---|---|---|---|
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-01` | card | 1 — the 17:22 verification recorded the Node 22/26 coverage divergence as pre-existing and outside its card | The source did not create a finding or a repair attempt. This is the first implementation card, below the recurrence gate. |
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-02` | card | 1 — the 17:22 verification recorded an unavailable npm audit without a verdict | The source did not create a card. This is the first repair of the evidence contract, below the recurrence gate. |
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-03` | card | 1 — the 17:28 outcome report emitted the historical-only `EFF-01` and `EFF-02` | The present card repairs the prospective emission rule and decision handoff. It does not silently close those legacy refs, so the operator gate remains available. |

No rejection is proposed. The legacy `EFF-01` and `EFF-02` are integrity evidence outside this
guide's source scope; a later operator decision is required before either can leave the global open
set.

### IMPL-01: Make the native coverage runtime contract explicit

**Source:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — native coverage runtime
**Reasoning tier:** standard

#### Context

`quality/run-node-coverage.js` compares a native V8 coverage transcript against a Node 22 baseline,
but currently lets any invoking Node runtime produce that transcript. Node 26 changes two native
branch counters in `templates/proto-comments.js` without changing covered product behavior, so it
is classified as a coverage regression instead of an incompatible measurement runtime.

#### What to do

1. Add a single, testable Node-major compatibility boundary to the coverage runner before it opens
   evidence or spawns the child coverage process. Node 22 is the supported native-coverage runtime;
   another major must fail with a stable, actionable `NODE_COVERAGE_RUNTIME_UNSUPPORTED` error.
2. Preserve the runner's existing dependency-injection seams so a unit test can prove the rejection
   without depending on the outer process's Node version, and prove no evidence file or child process
   is created for that rejection.
3. Keep the baseline, its floors, and the product source unchanged. Adapt the package-command test so
   it executes the real receipt path only under the supported major while the new injected tests cover
   the incompatible-major behavior everywhere.
4. Keep the Node 22 path byte-compatible with the existing evidence receipt and child transcript
   handling.

Follow the pattern in: `design-prototype/tools/quality/run-node-coverage.js` error taxonomy and the
injected `spawnSync` cases in `design-prototype/tools/test/quality/executable-quality.test.js`.

#### Scope

- Files: `design-prototype/tools/quality/run-node-coverage.js`, `design-prototype/tools/test/quality/executable-quality.test.js`
- Dependencies: none

#### Definition of Done

- [ ] The runner rejects every non-22 major before evidence allocation and before a child coverage
  process can start, with a stable error code that identifies the required major.
- [ ] Tests prove both the no-spawn/no-evidence rejection path and the Node 22 success path through
  the existing injected seams.
- [ ] The Node 22 command still produces a valid coverage receipt and passes the existing 75.14%
  `proto-comments.js` floor; no coverage floor, baseline, product branch, or test is weakened.
- [ ] The ordinary Node behavior suite remains runnable on an unsupported outer major without
  misreporting the runtime difference as a coverage regression.

#### Edge cases

- A caller-selected evidence path must remain untouched when the runtime is unsupported.
- A future Node major must be rejected deliberately until the baseline is re-measured in a dedicated
  runtime-upgrade change.
- Existing child failures and malformed coverage reports must retain their current evidence-first
  behavior once the runtime passes the preflight.

#### Test scenarios

- **Unit:** injected Node 21/26 runtime fails before `spawnSync`; injected Node 22 reaches the
  normal receipt flow.
- **Integration:** `PATH=/opt/homebrew/opt/node@22/bin:$PATH npm --prefix design-prototype/tools run test:coverage`
  exits 0 and prints a receipt.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-04

### IMPL-02: Preserve and validate npm-audit provenance fail-closed

**Source:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-02`
**Severity/Priority:** critical
**Workstream:** B — npm audit evidence normalization
**Reasoning tier:** high

#### Context

The current checker sees only the raw JSON path and labels malformed input, missing input, and an
unavailable npm service alike as `AUDIT_UNAVAILABLE`. CI discards the original exit status with
`|| true`, so an auditor cannot distinguish npm transport failure from evidence corruption. A valid
audit with vulnerabilities may legitimately exit nonzero, so the captured status is provenance, not
a policy verdict.

#### What to do

1. Evolve `check-npm-audit.js` and its normalized-evidence schema to retain byte/digest metadata for
   raw stdout and stderr plus a canonical captured integer exit status. Do not embed stderr content
   into normalized JSON.
2. Normalize complete v2 audit reports into distinct `clean` and `vulnerable` observations before
   applying the reviewed-exception policy. Preserve a valid vulnerability report even when npm exits
   nonzero, then continue to enforce unapproved, expired, unmatched, and scope-mismatched advisories.
3. Split failure observations into `unavailable` for a canonical npm unavailability response and
   `invalid` for missing, unreadable, malformed, contradictory, or provenance-invalid evidence. Both
   must persist normalized evidence before exiting nonzero with distinguishable codes.
4. Treat malformed policy input as `POLICY_INVALID`, not an audit transport state. Complete the
   report invariants: severity subtotals must reconcile with the declared total, and every string-form
   `via` chain must resolve to an object-form advisory rather than merely point at any package key.
5. Extend the fixture-backed Node policy suite with one independently discriminating case for every
   observation state and every newly enforced invariant. Keep its fixtures isolated from the live
   reviewed policy.

Follow the pattern in: `design-prototype/tools/quality/evidence-utils.js`, the existing external
normalized-output handling, and `design-prototype/tools/test/quality/npm-audit-policy.test.js`.

#### Scope

- Files: `design-prototype/tools/quality/check-npm-audit.js`, `design-prototype/tools/test/quality/npm-audit-policy.test.js`, `design-prototype/tools/test/quality/fixtures/npm-audit/`
- New files: narrowly named npm-audit fixtures only when needed for a separate invalid/unavailable
  shape
- Dependencies: none

#### Definition of Done

- [ ] A captured complete v2 report is normalized as `clean` or `vulnerable`; a nonzero npm exit by
  itself never converts valid vulnerability evidence into unavailability.
- [ ] Canonical npm unavailability and invalid/missing/corrupt/contradictory capture each persist
  a schema-v2 normalized artifact before failing nonzero with distinct stable error codes.
- [ ] Raw stdout, stderr, and exit-status provenance are validated and represented by byte/digest or
  explicit unreadable metadata without leaking stderr text into normalized evidence.
- [ ] Reconciliation of all vulnerability severity counters and transitive string `via` chains is
  enforced; deliberately reverting either invariant reddens its named test.
- [ ] Policy parsing errors retain `POLICY_INVALID`, while valid advisories still reach the existing
  reviewed-exception policy.

#### Edge cases

- A raw audit file that cannot be read must still yield an auditable invalid normalized artifact when
  the caller supplied a normalized-output destination.
- The checker must not overwrite or follow unsafe normalized-output paths.
- A clean report and an approved vulnerable report have different observation states even when both
  lead to exit 0.

#### Test scenarios

- **Unit:** clean, approved vulnerable, unapproved vulnerable, npm-unavailable, malformed,
  missing, inconsistent-count, dangling/cyclic `via`, invalid stderr/status capture, and invalid
  policy fixtures.
- **Integration:** run `node --test test/quality/npm-audit-policy.test.js` from
  `design-prototype/tools` and inspect canonical evidence bytes for both success and failure.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-04

### IMPL-03: Make Class-B outcome effects converge without rewriting history

**Source:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — outcome-effect convergence
**Reasoning tier:** high

#### Context

Class B currently inherits the original observable unconditionally. For an observable that reads
only a committed lifecycle artifact, a legal repair cannot change the measurement, so the resulting
`EFF-nn` creates an endless, honest-looking loop. The existing 17:28 report demonstrates this with
historical-only `EFF-01` and `EFF-02`; those artifacts are immutable and must remain byte-for-byte
unchanged.

#### What to do

1. Extend the expected-effects admissibility contract so a newly emitted finding must identify a
   mutable correction locus that can change after emission. A historical committed artifact may be
   retained as baseline/evidence, never as the sole observable of a new repair finding.
2. Change the Class-B procedure and template to distinguish a `settled historical baseline` from
   an unresolved historical baseline. The settled form requires an exact independently verified
   prospective guard/card reference, remains visible in `Measurements`, and emits no EFF. The
   unresolved form emits an EFF whose expected effect reads a future emitter or executable guard.
3. Add an explicit proposed-decision handoff for already-open historical-only EFFs. It must name the
   exact prospective guard and a fact-based revisit trigger, but it must not create a decision row,
   alter historical reports, or close anything without an operator confirmation.
4. Revise the self-application/template rules so the settled-baseline exception is not misclassified
   as lost work, while every genuinely unresolved measurement remains graph-visible.
5. Pin both Class-B branches and the decision boundary with behavioral contract tests. Add a
   lifecycle guard test that proves an operator-confirmed `rejected` decision can close an unplanned
   EFF exactly once and that a live card is still protected from rejection.

Follow the pattern in: the `discharged`/`rejected` decision fixtures in
`tests/test_finding_guard.py` and the outcome expected-effect contracts in
`tests/test_skill_behaviour.py`.

#### Scope

- Files: `outcome-review/SKILL.md`, `references/review-lifecycle.md`, `tests/test_skill_behaviour.py`, `tests/test_finding_guard.py`
- Dependencies: no historical report is editable

#### Definition of Done

- [ ] A Class-B historical-only reading with an exact verified prospective guard is recorded as a
  visible settled baseline and emits no new EFF or `/impl-guide` work.
- [ ] A historical-only reading without that guard emits a repairable EFF whose expected effect can
  observe a legal post-emission change.
- [ ] New EFF expected effects cannot use only a committed lifecycle artifact as their mutable
  observation locus; historical evidence remains available without being treated as closure.
- [ ] Existing historical-only EFFs receive only a proposed operator-decision handoff; no committed
  report is edited and no decision is auto-written.
- [ ] Contract tests redden when Class B blindly inherits the historical observable, when the exact
  verified guard is absent, or when a decision attempts to override active planned work.

#### Edge cases

- A prospective guard that is merely implemented, partial, or not checked is insufficient; only an
  exact independently `verified` reference settles the historical baseline.
- A finding whose observable mixes mutable and historical evidence remains repairable when the
  mutable part is named explicitly.
- A legacy EFF that is already in the open set remains visible until the operator accepts or declines
  the proposed decision.

#### Test scenarios

- **Unit/contract:** materialize settled and unresolved Class-B reports, then verify their
  Measurements/Findings/Handoff shapes and discriminating mutations.
- **Lifecycle:** `python3 -m unittest tests.test_skill_behaviour tests.test_finding_guard` and
  `python3 references/finding_guard.py check --root . --base HEAD`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-04: Wire the repaired quality contracts into CI and the published gate block

**Source:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-01`; `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-02`
**Severity/Priority:** critical and medium
**Workstream:** D — CI and operator-quality-gate integration
**Reasoning tier:** high

#### Context

The three published quality-gate copies must remain byte-identical, while CI is the executable
fourth copy. Today both the docs and workflow obscure audit provenance with `|| true`, and the docs
do not state that the native coverage ratchet is a Node 22 measurement contract. The code repairs in
IMPL-01 and IMPL-02 are incomplete until every user and CI entrypoint calls them correctly.

#### What to do

1. After IMPL-01 and IMPL-02 land, update the CI audit capture to retain raw stdout, stderr, and
   integer exit status without masking the command; pass every required capture path to the checker;
   upload all raw, stderr, status, and normalized evidence on both pass and failure.
2. Update the canonical quality-gate block in `CLAUDE.md`, `AGENTS.md`, and `README.md` identically.
   It must show a fail-closed audit capture/check sequence and make Node 22 an explicit precondition
   for the native coverage command, without embedding a machine-specific package-manager path.
3. Update the tools README to distinguish the general Node >=22 product requirement from the exact
   Node 22 native-coverage measurement runtime and its deliberate unsupported-runtime failure.
4. Strengthen the workflow and document-consistency tests so reverting status capture, omitting a
   checker provenance argument, reintroducing `|| true`, failing to upload a capture artifact, or
   drifting any published gate copy reddens a named test.

Follow the pattern in: `.github/workflows/tests.yml`, `tests/test_npm_audit_workflow_contract.py`,
and `tests/test_version_consistency.py`.

#### Scope

- Files: `.github/workflows/tests.yml`, `tests/test_npm_audit_workflow_contract.py`, `tests/test_version_consistency.py`, `CLAUDE.md`, `AGENTS.md`, `README.md`, `design-prototype/tools/README.md`
- Dependencies: IMPL-01, IMPL-02

#### Definition of Done

- [ ] CI captures and uploads raw audit stdout, stderr, normalized evidence, and a canonical exit
  status file; it does not use `|| true` or a silent `continue-on-error` path.
- [ ] CI invokes the new audit checker interface and fails for unavailable or invalid evidence after
  retention, while a valid vulnerable report remains subject to policy rather than transport logic.
- [ ] Every published quality-gate block is byte-identical and tells an operator to select Node 22
  for `npm run test:coverage`; the docs do not claim that Node >=22 alone makes the coverage reading
  comparable.
- [ ] The CI workflow remains pinned to Node 22 and its executable contract tests prove the
  provenance, upload, ordering, and documentation invariants.
- [ ] The workflow does not alter baseline floors, suppress a security verdict, or weaken tests.

#### Edge cases

- `npm audit` returning exit 1 for a real advisory must still leave a valid capture for the policy
  checker rather than fail before normalization.
- A service outage or invalid evidence must still upload every available artifact so the CI failure
  is auditable.
- The exact coverage precondition must be portable prose, not a hardcoded Homebrew path.

#### Test scenarios

- **Contract:** `python3 -m unittest tests.test_npm_audit_workflow_contract tests.test_version_consistency`.
- **Integration:** run the full Node tests on the current runtime, then run native coverage with a
  Node 22 binary; inspect that audit fixtures distinguish valid vulnerability, unavailability, and
  invalid evidence.

#### Dependencies

- Blocked by: IMPL-01, IMPL-02
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Explicit native-coverage runtime contract | IMPL-01 | `design-prototype/tools/quality/run-node-coverage.js` | IMPL-04 and every local coverage invocation |
| Provenance-preserving audit observation schema | IMPL-02 | `design-prototype/tools/quality/check-npm-audit.js` | IMPL-04 CI capture and audit evidence consumers |
| Settled historical baseline | IMPL-03 | `outcome-review/SKILL.md`, `references/review-lifecycle.md` | future outcome reviews and Review Cycle scope gates |

## Execution plan

Runtime and workspace mode: resolve against the live session per `references/runtime-execution.md`.
This Codex session has parallel agents but a shared working directory, so ownership is disjoint and
only the orchestrator commits. Every agent must first report `git rev-parse HEAD` equal to
`758f3b673c63742a600142a649a6aff999295509`; it must not commit, stash, checkout, branch, reset, or
write outside its assigned paths.

### Round 1 — `standard`

- **Agent 1 — Workstream A: native coverage runtime** — IMPL-01 — files:
  `design-prototype/tools/quality/run-node-coverage.js`,
  `design-prototype/tools/test/quality/executable-quality.test.js` — complexity: M — reasoning: standard

### Round 2 — `high` (parallel; after Round 1)

- **Agent 2 — Workstream B: npm audit evidence normalization** — IMPL-02 — files:
  `design-prototype/tools/quality/check-npm-audit.js`,
  `design-prototype/tools/test/quality/npm-audit-policy.test.js`,
  `design-prototype/tools/test/quality/fixtures/npm-audit/*` — complexity: L — reasoning: high
- **Agent 3 — Workstream C: outcome-effect convergence** — IMPL-03 — files:
  `outcome-review/SKILL.md`, `references/review-lifecycle.md`,
  `tests/test_skill_behaviour.py`, `tests/test_finding_guard.py` — complexity: L — reasoning: high

### Round 3 — `high` (after Rounds 1–2)

- **Agent 4 — Workstream D: CI and published gate integration** — IMPL-04 — files:
  `.github/workflows/tests.yml`, `tests/test_npm_audit_workflow_contract.py`,
  `tests/test_version_consistency.py`, `CLAUDE.md`, `AGENTS.md`, `README.md`,
  `design-prototype/tools/README.md` — complexity: M — reasoning: high

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---:|---|---|---|---|
| 1 | 1 | IMPL-01 | M | standard | none |
| 2 | 2 parallel | IMPL-02, IMPL-03 | L | high | Round 1 for delivery order; no shared files |
| 3 | 1 | IMPL-04 | M | high | IMPL-01, IMPL-02 |

## Handoff

- Source: `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
- Scope: `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#{OP-01,OP-02,OP-03}`
- State: `planned`
- Evidence: commit `758f3b673c63742a600142a649a6aff999295509`; Node 22/26 coverage denominator evidence; current workflow audit capture; open historical-only EFF measurements
- Next: `/start-impl docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
