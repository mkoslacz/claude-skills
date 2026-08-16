# Implementation Guide — managed-probe host-boundary remediation

**Toolkit version:** 8.1.1
**Source:** `docs/audits/latest-changes-review-20260816-1601.md`
**Generated:** 2026-08-16 16:02 +0200
**Severity filter:** low
**Start profile:** default
**Baseline commit:** `4b446a4f5b4cfde3659894067f4c9e663336f371` — docs: plan latest changes remediation cycle

## Scope and triage

This guide closes exactly `LCR-01` through `LCR-04` from the named latest-changes review. It does
not adopt unrelated historical findings. All Git subprocess hardening remains inside the existing
managed-probe protocol; it must not introduce a sidecar, registry, or private state store.

### IMPL-01: Sanitize every managed-probe host Git boundary

**Source:** `docs/audits/latest-changes-review-20260816-1601.md#LCR-01`
**Source:** `docs/audits/latest-changes-review-20260816-1601.md#LCR-02`
**Severity/Priority:** critical
**Workstream:** A — host Git trust boundary
**Reasoning tier:** high

#### Context

Managed-probe allocation invokes Git against a repository selected by the operator. Repository
configuration and ambient Git-routing variables are data, not authority: neither may execute a
host command nor redirect the requested repository.

#### What to do

1. Give every host-side Git wrapper one sanitized environment that removes Git routing and
   configuration overrides from the caller.
2. Force host Git invocations to disable hooks, attributes, and `core.fsmonitor` consistently,
   including allocation, reset, cleanup, and input-backed calls.
3. Preserve explicit, repository-relative command semantics and return a clear refusal rather than
   silently resolving a ref in another repository.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A repository-configured fsmonitor marker cannot execute during a host managed-probe operation.
- [ ] Ambient Git-routing/configuration variables cannot redirect a repository-A invocation to B.
- [ ] The normal managed-probe admission path still passes its existing safety tests.

#### Edge cases

- A rejected cross-repository ref leaves the source and temporary state unchanged.
- Sanitization applies to every wrapper, not only the first allocation command.

#### Test scenarios

- **Unit:** install an fsmonitor marker in a disposable repository and prove it remains unread.
- **Integration:** set `GIT_DIR` for repository B while requesting A and a B-only ref; require refusal.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

### IMPL-02: Keep the managed-probe family ancestor stable across repositories

**Source:** `docs/audits/latest-changes-review-20260816-1601.md#LCR-03`
**Severity/Priority:** medium
**Workstream:** A — host Git trust boundary
**Reasoning tier:** high

#### Context

The per-repository digest root may be cleaned after release, but its common temporary family
ancestor can still be in use by another repository's admission. Removing it turns a valid concurrent
request into a capacity-measurement failure.

#### What to do

1. Limit cleanup to the released repository's digest root and preserve the shared family ancestor.
2. Revalidate any filesystem capacity path only where the protocol actually needs it; do not make
   one repository's cleanup a prerequisite for another's admission.
3. Add a deterministic two-repository interleaving regression.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: IMPL-01

#### Definition of Done

- [ ] Releasing repository A cannot remove the family ancestor retained by repository B.
- [ ] Repository B completes its capacity/admission path in the controlled interleaving.
- [ ] Cleanup still removes only its own no-longer-needed digest root.

#### Edge cases

- The family directory may already exist from a prior repository or be absent on first use.

#### Test scenarios

- **Integration:** hold B's admission at the capacity boundary, release A, then complete B without
  `estimate-unavailable`.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

### IMPL-03: Make the successor guide legal in a shared working directory

**Source:** `docs/audits/latest-changes-review-20260816-1601.md#LCR-04`
**Severity/Priority:** medium
**Workstream:** B — executable delivery artifact
**Reasoning tier:** standard

#### Context

The 13:14 successor guide was corrected to split tiers and file ownership, but a launched agent was
still assigned `AGENTS.md` and `CLAUDE.md`. The shared-directory adapter reserves those control files
to the orchestrator.

#### What to do

1. Route the affected workstream through the orchestrator's serial ownership (or another legal
   equivalent), with exact paths and an explicit wave/dependency.
2. Keep every launched agent's ownership disjoint and exclude reserved control documents.
3. Extend the real-artifact contract so future plans cannot reintroduce this conflict.

#### Scope

- Files: `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`, `docs/impl-guides/review-cycle-delivery-20260816-1314.md`, `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] No launched shared-directory agent owns `AGENTS.md` or `CLAUDE.md`.
- [ ] The artifact names exactly who owns the control-document edits and when.
- [ ] The card's ownership/test contract passes without weakening tier/profile checks.

#### Test scenarios

- **Unit:** parse the successor execution plan and reject a launched agent whose file set intersects
  the runtime-reserved control-document set.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Sanitized host-Git boundary | IMPL-01 | `references/scratch_workspace.py` | every managed-probe operation |
| Stable shared probe-family lifetime | IMPL-02 | `references/scratch_workspace.py` | concurrent managed-probe admissions |

## Execution plan

Runtime and workspace mode: resolve per `references/runtime-execution.md`. Each launched agent owns
only the listed paths; the shared-directory orchestrator retains reserved control documents.

### Guide execution wave 1 — `standard` / `default` (1 agent)

- **Agent 1 — Workstream B: executable delivery artifact** — IMPL-03 — files:
  `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`,
  `docs/impl-guides/review-cycle-delivery-20260816-1314.md`,
  `tests/test_goal_loop_contract.py` — complexity: S — reasoning: standard

### Guide execution wave 2 — `high` / `default` (1 agent; after wave 1)

- **Agent 2 — Workstream A: host Git trust boundary** — IMPL-01, IMPL-02 — files:
  `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: M — reasoning: high

### Guide execution wave 3 — `high` / `default` (sequential integration)

- **Integrator** — no writable agent-owned path; run the combined test and safety gates read-only.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 1 | IMPL-03 | S | standard | default | none |
| 2 | 1 | IMPL-01, IMPL-02 | M | high | default | Wave 1 |
| 3 | 1 sequential integrator | integration | S | high | default | Wave 2 |

## Handoff

- Source: `docs/audits/latest-changes-review-20260816-1601.md`
- Scope: `docs/audits/latest-changes-review-20260816-1601.md#{LCR-01,LCR-02,LCR-03,LCR-04}`
- State: planned
- Evidence: fresh independent latest-changes review reproduced all four defects
- Next: `/start-impl docs/impl-guides/latest-changes-review-20260816-1601-impl-guide-20260816-1602.md`
