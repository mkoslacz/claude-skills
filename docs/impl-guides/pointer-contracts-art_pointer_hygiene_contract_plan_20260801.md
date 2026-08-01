# Implementation Guide — Pointer contracts

- **Source:** `docs/impl-guides/residual-verify-art_pointer_hygiene_residual_verify_20260801.md`
- **Generated:** 2026-08-01
- **Severity filter:** low — all three actionable findings included
- **Toolkit version:** 4.1.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_pointer_hygiene_contract_plan_20260801` / `art_pointer_hygiene_contract_plan_20260801`
- **Based on:** source artifact `art_pointer_hygiene_residual_verify_20260801` at digest `sha256:522943d71a96bfa80111a7a014e1a6c2b59c9b0f295475c83502ee663020146d`, produced by `run_pointer_hygiene_residual_verify_20260801` at `repo_claude_skills` / `toolkit` → `git:75a74f23562fb9d1d18d84708800c7101c6358d4`, `git-tree:cf1440b2527741a4c706641628090abc00b06a77`, `sha256:c53cbe614f272a6eb06492c81d0f2109096635e7bc40a3cf05e4111f613f2638`; planning frontier `evt_sidecar_completion_plan_settlement_20260801`.
- **Document binding:** `evt_pointer_hygiene_contract_plan_artifact_20260801` binds `docs/impl-guides/pointer-contracts-art_pointer_hygiene_contract_plan_20260801.md` at the exact source revision produced by `evt_pointer_hygiene_contract_plan_settlement_20260801`; the immutable finalization receipt carries the result commit and event digest because this document cannot contain its own commit hash.
- **Pipeline settlement:** `evt_pointer_hygiene_contract_plan_settlement_20260801`; exact event digest and result ref set are in the atomic finalization receipt.
- **Cases:** `case_8dceb37a99a0ca0cbbf053c4`, `case_c339b5c65f7696d6f1105a7b`, `case_8717d74767f7bff7eba04967`.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof. It corrects three residual contract seams only and does not reopen or alter the 14 cases already verified by the source report.

## Semantic retrieval

- **Semantic summary:** Repair three low residuals after the pointer-hygiene round: truthfully label `serial_base_contamination` as a named diagnostic over an already-refused shape, keep repository/component identity validation outside the optional live-head gate, and derive `record_required` compiler keys directly from guide markers so prose cannot silently disappear before dispatch.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/residual-verify-art_pointer_hygiene_residual_verify_20260801.md` at `git:e68e7c34e457bd9ebd50e607139f9aefea10dd55`; raw SHA-256 `522943d71a96bfa80111a7a014e1a6c2b59c9b0f295475c83502ee663020146d`.
- **Retrieval terms:** serial base contamination diagnostic; executable contract parity; guide marker compiler; record_required reconciliation; source repository identity; verify_source_head boundary

## Workstream A — Executable start-impl contract

**Attempt:** `attempt_pointer_contract_parity_20260801`
**Hypothesis ID:** `hyp_db4c13c1b40522ab` — `sha256:db4c13c1b40522ab53e42e8193e4ba79e8aff3b6eb4e92cbebba23b77f497c00`
**Root cause digest:** `sha256:a55f9b900473644be295833df997f5112938663a975448668c75b8aef7c74db6`

**Hypothesis:** Deriving record-evidence requirements from guide markers while labeling serial contamination as a diagnostic will make start-impl prose and compiler output match the executed control surface.

**Root cause:** Start-impl still relies on hand-maintained prose and manifest declarations at two seams, so one behaviour is overstated and one requirement is unenforced.

### IMPL-1: Label serial-base contamination as a diagnostic, not a new refusal

**Source:** pointer-hygiene residual verification report, finding 1
**Case ID:** `case_8dceb37a99a0ca0cbbf053c4`
**Source artifact:** `art_pointer_hygiene_residual_verify_20260801` at `git:e68e7c34e457bd9ebd50e607139f9aefea10dd55`
**Severity/Priority:** low
**Workstream:** A — Executable start-impl contract
**Model:** sonnet

#### Context

`serial_base_contamination` rejects the same file set the pre-existing ownership loop already rejected. Its value is earlier, named diagnosis and better routing, not an expanded fail-closed envelope. Live prose and the immutable implementation report overstate it as a new control.

#### What to do

1. Reword live `start-impl` and dispatch documentation to describe a named diagnostic and ordering improvement over an already-refused shape.
2. Preserve the check and its current error because it improves diagnosis; do not add a redundant second refusal merely to make the old prose true.
3. Add a behavioural truth-table test proving the old ownership loop and the named diagnostic cover the same contaminated set while the named check fires first with the specific reason.
4. Do not edit the registered historical implementation report. Put an explicit erratum in this round's new implementation report, naming the immutable source claim and the corrected interpretation.

#### Scope

- Files: `start-impl/SKILL.md`, `references/start-impl-dispatch.md`, execution-contract tests, this round's implementation report
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Every live prose site calls `serial_base_contamination` a named diagnostic/re-label over an already-refused shape.
- [ ] No code change widens the rejected file set solely to preserve the superseded narrative.
- [ ] A derived behavioural test compares the old ownership-loop predicate with the earlier diagnostic across clean, owned, foreign, and serially contaminated sets.
- [ ] The new implementation report carries an append-only erratum; the registered source report remains byte-identical.
- [ ] Existing tests, Ruff, mypy, configured coverage gates, and lineage lint pass.

#### Edge cases

- A foreign file already rejected for another reason, overlapping card scopes, a serial delta that is fully owned by the current attempt, and a diagnostic-order change that masks a more specific refusal.

#### Test scenarios

- **Unit:** predicate-equivalence matrix plus first-error ordering.
- **Integration:** compile and validate a two-workstream serial-base fixture; confirm the same refusal envelope and the improved reason.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: Derive `record_required` keys from the guide

**Source:** pointer-hygiene residual verification report, finding 3
**Case ID:** `case_8717d74767f7bff7eba04967`
**Source artifact:** `art_pointer_hygiene_residual_verify_20260801` at `git:e68e7c34e457bd9ebd50e607139f9aefea10dd55`
**Severity/Priority:** low
**Workstream:** A — Executable start-impl contract
**Model:** opus

#### Context

The evidence gate enforces compiled `record_required` keys, but the compiler trusts the round manifest to declare them. Nothing reads the guide's `**(record-required)**` bullets, so omission at the guide→manifest seam compiles cleanly and removes the obligation before the gate can protect it.

#### What to do

1. Parse the exact source-bound guide during round-manifest compilation and derive every record-required obligation from its card plus DoD ordinal/text.
2. Produce canonical stable evidence keys from the parsed marker set, or reconcile operator-supplied keys against that derived set before dispatch.
3. Refuse missing, duplicate, orphaned, wrong-card, and text-drift mappings; a guide with zero markers must derive an explicit empty set rather than skip reconciliation.
4. Keep `orchestrator-only` and `orchestrator-confirms` ownership separate from record evidence even when markers appear on adjacent bullets.
5. Route the parsed obligations unchanged through worker handoff, completion validation, merge validation, and final report.

#### Scope

- Files: `start-impl/tools/execution_contract.py`, round-manifest compiler/handoff tooling, `references/start-impl-dispatch.md`, compiler/evidence tests
- New files: optional shared guide-marker parser if no current Markdown parser owner exists
- Dependencies: none

#### Definition of Done

- [ ] The compiler derives exactly one obligation for every guide DoD bullet marked `**(record-required)**` and zero for unmarked bullets.
- [ ] A missing manifest declaration can no longer erase a guide marker; either declarations are generated or a mismatch is refused before dispatch.
- [ ] Duplicate, orphaned, wrong-card, wrong-ordinal, and changed-text mappings fail with stable reasons and append no attempt event.
- [ ] Guide markers survive 1:1 through compiled handoff, worker report, round merge, and registered implementation report.
- [ ] Tests cover zero, one, and multiple markers; mixed orchestrator markers; multiline bullets; reordered cards; and Markdown examples that are not DoD items.
- [ ] Mutation tests prove deletion of guide parsing or reconciliation fails the suite.
- [ ] **(record-required)** Paste the derived guide-marker → compiled-key → report-block matrix for this guide and one negative omission control.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Marker text inside code fences, duplicate card numbers, wrapped DoD bullets, a superseding guide revision, explicit negative evidence, and a partial card selection that must retain only selected-card obligations without changing their keys.

#### Test scenarios

- **Unit:** Markdown marker extraction and reconciliation matrix.
- **Integration:** compile a guide with an omitted manifest key, refuse it, then generate/reconcile the complete set and preserve captured evidence into the final report.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Workstream B — Stable source identity boundary

**Attempt:** `attempt_source_identity_boundary_20260801`
**Hypothesis ID:** `hyp_363d94ecb1fd1cd8` — `sha256:363d94ecb1fd1cd83856e6f0c2e53935d33cc71c1fdbc907d97fc0f4a6ac7a23`
**Root cause digest:** `sha256:07be5ea0434f8d5d9614ebb1d1d12c1299b48c17ab7400a2da96b8c72ef5ee7e`

**Hypothesis:** Separating repository/component identity checks from optional live-head verification will restore the documented library escape hatch without weakening source provenance.

**Root cause:** Repository identity validation was nested under the live-head verification gate even though stable identity and checkout currency are independent invariants.

### IMPL-3: Keep repository identity outside `verify_source_head`

**Source:** pointer-hygiene residual verification report, finding 2
**Case ID:** `case_c339b5c65f7696d6f1105a7b`
**Source artifact:** `art_pointer_hygiene_residual_verify_20260801` at `git:e68e7c34e457bd9ebd50e607139f9aefea10dd55`
**Severity/Priority:** low
**Workstream:** B — Stable source identity boundary
**Model:** sonnet

#### Context

Moving `SOURCE_REF_SET_REPOSITORY_MISMATCH` inside `if verify_source_head` made the documented library escape hatch skip both checkout-currency verification and stable repository identity. The flag's docstring promises only the former.

#### What to do

1. Hoist repository and component identity comparison outside the optional live-head verification gate.
2. Keep only Git checkout currency/tree/digest checks conditional on `verify_source_head`; identity remains mandatory on every ingress route.
3. Add a four-way test matrix covering matching/mismatching identity with head verification enabled/disabled through the library and public CLI owners.
4. Pin the flag's narrowed responsibility in the docstring and contract tests.

#### Scope

- Files: `lineage/ingress.py`, ingress/library tests, relevant docstring/contract test
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `verify_source_head=False` still rejects repository and component mismatches with the canonical identity reasons.
- [ ] The flag skips only live Git head/tree/content comparison and retains current explicit-empty semantics.
- [ ] Tests cover both flag values and both identity outcomes, including a component mismatch in the correct repository.
- [ ] A mutation test re-nesting identity under the gate fails.
- [ ] Existing tests, Ruff, mypy, configured coverage gates, and lineage lint pass.

#### Edge cases

- Multi-component ref sets, same repository key with a different repo ID, correctly identified source whose commit is unavailable locally, and non-Git fixture callers that deliberately disable head verification.

#### Test scenarios

- **Unit:** flag/identity/head truth table.
- **Integration:** admit a fixture without live-head verification while proving identity mismatches still append nothing.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Guide-derived record-evidence obligations | IMPL-2 | round-manifest compiler | dispatch, worker completion, merge gate, and final report |

**Note:** IMPL-1 corrects an existing diagnostic's description and IMPL-3 restores an existing identity boundary; neither introduces a new control pattern.

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Executable start-impl contract** — IMPL-1, IMPL-2 — files: start-impl skill/dispatch prose, execution-contract compiler and evidence tests — complexity: L — model: opus
- **Agent 2 — Workstream B: Stable source identity boundary** — IMPL-3 — files: `lineage/ingress.py` and ingress tests — complexity: S — model: sonnet

### Round 2 (sequential integration)

- Reconcile documentation and compiler truth, run focused tests plus the complete offline quality suite, record attempts/integration without closure, and finalize one implementation report that carries the diagnostic erratum and the required marker-mapping record.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 2 parallel | 3 | L | opus, sonnet | none |
| 2 | 1 sequential | integration + report | M | opus | Round 1 |
