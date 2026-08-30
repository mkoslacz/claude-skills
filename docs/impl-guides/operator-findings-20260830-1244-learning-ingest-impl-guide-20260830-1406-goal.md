# Goal — learning-derived defects close at the executable boundary

**Toolkit version:** 12.0.1
**Generated:** 2026-08-30 14:06:27 CEST
**Goal doc:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
**Parent cycle:** none — standalone goal
**Severity floor:** medium
**Start profile:** default
**Review Cycle pipeline:** none
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md`

## Goal

Eliminate the causal defects behind `OP-01..OP-18` so plumbrule delivery is fail-closed,
evidence-backed, operator-comprehensible, and converges without report-only repair cycles, while
brain-memory correctly supports both approved machine topologies.

## Fixed scope boundary

This goal covers `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-01` through
`#OP-18`. For `OP-09`, it incorporates only the two operator-approved `## Asked for` outcomes from
the operator-supplied untracked `docs/specs/brain-memory-local-mcp-doctor-20260830-1121.md`
(12,086 B; SHA-256 `5b4a41e9cb9c2e724415b01d95902fef27f4bd7dffc8120a884e90ef38549e3c`)
as supporting evidence; the accepted requirements are copied into the first guide.

P2–P5 remain outside this goal. They are not acceptance criteria, implementation requirements, or
permitted IV/EFF scope. The minimum explicit profile schema, renderer, and one-way authority
cutover necessarily implied by Asked 1–2 are in scope; optional readiness modes, backend/index
repair, generalized endpoint policy, an exhaustive optional matrix, and a broad backup/uninstall
migration programme are not. If an implementation needs one of those policies, it stops at a
material-decision gate instead of inferring consent.

Installed client files and live machine-local configuration are acceptance evidence only. The run
may mutate isolated fixture homes, but it must not edit a live client/config or run `setup --apply`
against a live home.

## Business acceptance criteria

These criteria are goal-level and immutable for the whole loop. They are not per-card DoD;
`impl-verify` owns card conformance, while these verify the emergent behavior.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A fresh protected verifier is never launched without a code-owned capability preflight. A selected route emits and transfers the native protected receipt and terminal-writer evidence, or stops once before launch with an exact handoff naming the missing coordinate and receipt-producing call. A canonical pre-admission block uses a non-closing card state and cannot semantically downgrade prior `verified` work. | In isolated Claude/Codex fixtures, exercise a capable route, every missing-coordinate route, and a real parsed pre-admission report after prior `verified` evidence. Assert launch count, exact producer/consumer bytes, no closure change, and that ordinary `blocked` still requires an IV. |
| BC-2 | A `guide-me` walkthrough is self-sufficient: every recommendable decision has a recommendation, reason, ELI5 restatement, and unique short reply codes. One code resolves one option; `all-recommended` exists only when every included decision is safely recommendable. Evidence-foreclosed, authority, irreversible, and material-decision gates remain non-bypassable. | Render recommended, foreclosed, mixed, authority, and irreversible fixtures; resolve single-code and bulk replies; reject duplicate/unknown/ambiguous or gate-bypassing replies. |
| BC-3 | Worker output outside exact assigned ownership cannot reach integration. Every terminal branch—normal, bounded shutdown, and no-op—has a machine-readable terminal receipt and collector status; shared mode serializes or proves authoritative per-worker attribution rather than trusting an ownership union. | Run real-Git isolated and shared fixtures covering owned, cross-owner, unowned, deleted, renamed, and untracked paths plus all terminal branches; assert refusal before integration and complete receipt equality. |
| BC-4 | An implementation report cannot commit when `Attempted card subset`, Card results, and Handoff Scope differ. A repeatable managed-probe refusal is consumed from a committed target-owned constraint or stops at one explicit unresolved gate, never from verifier recollection. | Submit one valid and every mismatched report shape to the tracked guard; run two fresh verifier fixtures against the same committed constraint, then remove/change it and assert one pre-probe gate. |
| BC-5 | Lifecycle staged gates execute from a foreign target containing no toolkit internals: dispatcher, guard, and toolkit readers resolve from the installed toolkit, while `--root` and target-specific checks continue to identify the target. | Execute the real staged role gate from a disposable foreign checkout with planted lookalike `tools/`, `references/`, and test modules; assert only installed-toolkit paths execute, target artifacts are inspected, sentinels remain untouched, and the exact gate exits 0. |
| BC-6 | Every `memory-curate` run ends in exactly one explicit state: complete with no unresolved proposal, or `BLOCKED — unresolved operator gate` naming every pending choice and its `guide-me` input. Proposal text or earlier consent never silently applies canonical-memory edits. | Exercise empty, proposal, contradiction, and deletion fixtures; inspect one and only one terminal state, exact paths/choices, no unapproved writes, and retained same-conversation deletion consent. |
| BC-7 | Lifecycle consumers do not mint false work: stale commands prescribed by committed artifacts are surfaced without execution, an `achieved` outcome is explicitly legal without an EFF row, and every compact cost value is derived from a validated runtime/event receipt or omitted. | Run committed-invocation fixtures, an all-achieved report plus detection-class controls, and receipts with present/absent/duplicated cost dimensions including the thirteen-call regression; reject manual or digest-mismatched projections. |
| BC-8 | On the OpenClaw host profile, the exact approved local-stdio entry is rendered and accepted for Codex and Claude, base doctor reports zero MCP configuration failures, and setup/doctor invoke SSH zero times. Structurally incomplete or altered local entries fail closed; the former two-failure state remains an automated regression. | Use an isolated home matching the approved local command, `main` environment, artifact corpora, and timeout; record all client/SSH calls, run setup dry-run and base doctor, then mutate every required field. |
| BC-9 | On the other-machine profile, the same skill renders and validates strict SSH-over-Tailscale for Codex and Claude and never selects local stdio. Missing, unknown, mixed, partial, or cross-profile data fails before writes with an actionable error. | Use an isolated remote home with recording client/SSH stubs; run setup dry-run and doctor, assert strict options and explicit route selection, then exercise every named invalid profile without live network access. |
| BC-10 | Two isolated homes using one checkout and `${XDG_CONFIG_HOME}/plumbrule/config.json` select local and remote profiles independently. Adding/updating brain-memory preserves `skills_root` and unrelated keys; `session-learnings` resolves the same checkout; once the shared namespace exists, changing the legacy config changes no resolved brain-memory value. | Compare both fixture homes before/after the namespace merge, assert unrelated-key preservation and identical `session-learnings` resolution, then vary the ignored legacy file and verify shared-config authority plus actionable legacy-only migration output. |

## Loop playbook (what each turn does)

1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Outcome, guide execution waves, workstreams, phases, and `O(n)` observations consume no
   round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits the exact guide and cards.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   staged-role check, commit, and digest, return only the eight-field compact projection. Every
   `/impl-guide` IV, EFF, or full re-plan copies this Goal doc, First guide, Parent cycle, severity
   floor, and Start profile. The profile suffix remains empty because this package records
   `default`.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   implementation report named as `/impl-verify`'s second argument.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is
   first recorded in `O(n)` and replanned through its exact IV guide before another implementation
   attempt. Clean verification may enter outcome only with empty target OP/IV/EFF, complete global
   checks, and the supplied closing chain head.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Measure the original root, then drain effect branches in order. An emitted EFF replaces only its
   branch head; `achieved` emits nothing.
6. Run Business-verify for BC-1..BC-10 and persist the complete pass/fail table in the authoritative
   terminal ledger before success. Source string/count readings are corroboration; the behavioral
   fixtures in the BC table are the acceptance boundary.
7. Pipeline is `none`: no opening review and no closing re-audit. Success is the phase machine's
   target state, not a claim about unrelated global backlog.

## Durable turn evidence and compact transcript surface

- Persist the complete mandatory phase snapshot, package identity, BC/test-count evidence,
  routing/admission facts, global gates, target deltas, and code-owned cost receipts in the
  authoritative report or terminal ledger. Lifecycle prose never substitutes for native/runtime
  evidence.
- A nonterminal reply contains exactly `artifact_path`, `artifact_commit`, `artifact_sha256`,
  `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector`, and `next_action`.
  `cost_vector` is rendered by the code-owned projection helper; chat cannot reconstruct it.
- At SUCCESS or BLOCKED, write the accumulated terminal ledger exactly once, stage-role check,
  commit, and digest it; only the protected phase owner may mint the frozen v1 attestation.

## Guardrails

- Max delivery rounds: **4** executable implementation → fresh-verification attempts. Round 4 and
  its clean outcome remain legal; `begin_implementation_attempt` for attempt 5 is `BLOCKED` before
  agents or an implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, the documented cross-language quality block, the exact
  lifecycle gate, `tests/test_foreign_repo_gate.py`, or holistic audit is `BLOCKED`.
- No-progress: zero implemented cards, or a commit changing only lifecycle/learning artifacts or the
  Goal ledger, stops the run.
- Causal clusters: `OP-01/10/14/18`, `OP-02..05`, and `OP-06/07/11` remain indivisible. A dirty
  constituent keeps its whole card open; the same subject may not be redistributed under new IDs.
- Recurrence: a new IV/EFF with the same observable and baseline but no change in the responsible
  non-lifecycle surface is `BLOCKED`, not another report-only re-plan.
- Integrity: never delete or weaken tests; test count must not drop. Every new invariant has a named
  falsifying mutation and measured red set before restore.
- Scope: P2–P5, unrelated legacy refs, live client/config mutation, a version bump, or another
  material decision is an operator gate and `BLOCKED`, never inferred success.
- The already fired non-convergence gate is cleared only for this package by the operator's explicit
  2026-08-30 continuation instruction. A fresh recurrence is a new gate.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

`Iter` is an `O(n)` observation, not a `delivery_round`.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
