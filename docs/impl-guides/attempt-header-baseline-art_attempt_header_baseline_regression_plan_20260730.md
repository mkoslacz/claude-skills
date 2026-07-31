# Implementation Guide — Attempt header baseline regression repair

- **Source:** `docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_attempt_header_baseline_regression_plan_20260730` / `art_attempt_header_baseline_regression_plan_20260730`
- **Based on:** source artifact `art_attempt_header_baseline_regression_proposal_20260730` at `sha256:07315ad050f21b6517408811c25f541e9fce0fab20287687ea41ab86763c6088`, produced by `run_attempt_header_baseline_regression_proposal_20260730`, at exact ref set `repo_claude_skills` / `toolkit` → `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965`; graph frontier at planning preflight was `evt_2d69147a546f0ad0c35cdcbc`.
- **Cases:** `case_d546047a2e3fd42115d39347` and `case_70d98def184fc4748b431f57` — capability cases; each card below names exactly one and the workstream attempt covers both.
- **Authority:** this immutable plan is not an attempt, implementation, integration, verification, merge, deployment, or proof of external delivery.

## Semantic retrieval

- **Semantic summary:** Restore a deterministic local baseline after the guide-bound attempt writer by keeping fixture-only causal history linear and aligning required contract prose with the dedicated writer.
- **Delivery state:** planned — not implementation, verification, integration, or delivery evidence.
- **Source provenance:** operator proposal at content-addressed worktree ref set `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965`.
- **Retrieval terms:** local baseline regression; fixture causal cursor; multi-head reconciliation; lineage inventory; guide-bound attempt; dispatch contract.

## Workstream A — Restore local deterministic contracts

**Attempt:** attempt_attempt_header_baseline_regression_20260730
**Hypothesis ID:** hyp_7737f605db2aa565 — sha256:7737f605db2aa56539a38092894645c9647c3a491281485e44aa48e0f9f6083f
**Approach digest:** sha256:63e139f91be70cac6b28dc585dec8bf612eaacca20afa7b0fd33ca43f3190071

**Hypothesis:** Restoring the fixture's single causal head and its coupled documentation contract will return the local baseline to deterministic behavior without weakening the guide-bound attempt writer.
**Approach:** Update the fixture cursor after each checked append and align the declared module and attempt-opening phrases with the current authority boundary.

### IMPL-1: Keep profile fixture events on one causal chain

**Source:** `docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_proposal_20260730.md#PROP-FIXTURE`
**Case ID:** `case_d546047a2e3fd42115d39347`
**Source artifact:** `art_attempt_header_baseline_regression_proposal_20260730` at `sha256:07315ad050f21b6517408811c25f541e9fce0fab20287687ea41ab86763c6088`
**Severity/Priority:** capability — no severity
**Workstream:** A — Restore local deterministic contracts
**Model:** opus

#### Context

The profile fixture deliberately uses an unchecked writer only for a synthetic,
disposable `attempt_started`. Its private cursor was not advanced after a normal
checked append, so the second synthetic attempt forks from an obsolete event and
the next checked append rightfully refuses an unreconciled multi-parent graph.

#### What to do

1. Advance the fixture cursor after every successful checked append, so a later
   fixture-only event parent is the actual head that the previous append sealed.
2. Keep profile construction disposable and deterministic; production
   `attempt_started` must remain excluded from the generic lifecycle writer.
3. Use the existing broad profile templates and focused profile tests as the
   regression proof; do not weaken their topology or read-only assertions.

#### Definition of Done

- [ ] Wide, real-shape, branch/reconciliation, and active-planning profile
      fixtures build without `MULTI_PARENT_REQUIRES_RECONCILIATION`.
- [ ] The profile runner remains read-only against its cloned root.
- [ ] Generic production lifecycle append still refuses `attempt_started`.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: Synchronize the written contract with the dedicated writer

**Source:** `docs/impl-guides/attempt-header-baseline-art_attempt_header_baseline_regression_proposal_20260730.md#PROP-CONTRACT`
**Case ID:** `case_70d98def184fc4748b431f57`
**Source artifact:** `art_attempt_header_baseline_regression_proposal_20260730` at `sha256:07315ad050f21b6517408811c25f541e9fce0fab20287687ea41ab86763c6088`
**Severity/Priority:** capability — no severity
**Workstream:** A — Restore local deterministic contracts
**Model:** opus

#### Context

`attempt_header.py` is a real lineage module and the new dispatcher owns the
attempt-open operation, but the inventory and two scoped contract sentences
still describe the previous state. Their tests correctly detect that drift.

#### What to do

1. Add the parser module to the canonical `CLAUDE.md` layering inventory and
   update its derived total.
2. State both guarantees literally: one `attempt_started` per attempt and one
   attempt per workstream in the ready layer, with the dispatcher as the
   dedicated route.
3. Preserve all refusal and no-synthetic-host boundaries; this is a contract
   correction, not a relaxation.

#### Definition of Done

- [ ] The live module inventory and derived file total exactly match
      `lineage/*.py`.
- [ ] Scoped routing and dispatch contract tests find their guaranteed phrases
      in the instruction that actually opens the attempt.
- [ ] The full baseline no longer has the four documentation-contract failures.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

## Execution plan

### Round 1

- **Agent 1 — Workstream A: Restore local deterministic contracts** — IMPL-1, IMPL-2 — files: `lineage/profile_harness.py`, `CLAUDE.md`, `references/start-impl-routing.md`, `references/start-impl-dispatch.md` — complexity: S — model: opus

### Round 2 — Integration

- Run the affected local profile and contract suite before resuming the
  byte-bound historical-header guide.
