# Implementation Guide — proof-integrity end-to-end regression

- **Source:** `art_proof_integrity_verify_20260731`
- **Planning run / guide artifact:** `run_proof_integrity_e2e_plan_20260731` / `art_proof_integrity_e2e_plan_20260731`
- **Source ref:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`

## Lineage

The independent verification resolved
`case_0b2978fe2f357ee691a32bd9` and left exactly
`case_b8a49c07b8be2a01608cf233` open. This guide completes the existing
case; it does not create a duplicate finding or change production semantics.

## Workstream A — durable real authority-chain regression

**Attempt:** `attempt_proof_integrity_e2e_20260731`
**Hypothesis ID:** `hyp_97613f65c8818f8c`
**Hypothesis digest:** `sha256:97613f65c8818f8c5abbcfe0ff29e519c1ed09a652ab953efe0453cf4ee4a2b2`
**Hypothesis:** A committed end-to-end test that exercises the real guide-bound dispatcher, writer, progress and integration chain will prevent an evidence-binding regression from returning unnoticed.
**Root cause digest:** `sha256:94b2e17c0379ca85fe2c194b1f37fb18aa7755ac47a809fc8afc9c25cbfbb1c2`
**Root cause:** The implementation was tested in isolated temporary code, but no committed repository fixture exercises the whole authoritative chain and its refusal boundaries.

### IMPL-1: Commit the real guide-to-integration evidence-chain test

**Case ID:** `case_b8a49c07b8be2a01608cf233`
**Source artifact:** `art_proof_integrity_verify_20260731`

#### What to do

1. Add one deterministic E2E test to
   `tests/test_start_impl_execution_contract.py`, using `LedgerHarness`, a
   temporary real guide file and real receipt file. Do not patch the
   dispatcher or writer.
2. Exercise real guide bytes → `attempt_dispatch.main` → non-mocked
   `append_guide_bound_attempt` → `attempt_progressed` v1 literal evidence →
   real integration receipt/run/artifact → `append_integration_event`.
3. In the same durable fixture prove a legacy markerless attempt still replays
   without literal evidence, and prove both a missing v1 marker and a
   correctly-shaped mismatched evidence digest refuse before any event,
   attempt, progress or graph-head mutation.
4. Keep all production code, graph records, protected tags, existing legacy
   compatibility, and normal dispatcher behaviour unchanged.

#### Scope

- Files: `tests/test_start_impl_execution_contract.py` only.
- Dependencies: standard library, existing `LedgerHarness`, real local
  dispatcher/model/writer APIs.
- Must not change: `lineage/`, `start-impl/tools/`, graph files, guide parsing
  semantics, production evidence formulas, or protected tags.

#### Definition of Done

- [ ] The committed test derives its attempt from a real guide byte buffer and
      invokes the actual dispatcher and guide-bound writer with no writer mock.
- [ ] It reaches v1 progress and the integration consumer using literal
      evidence whose digest matches the shared canonical formula.
- [ ] Missing marker and mismatched digest both leave graph heads, event count,
      attempt state and progress state unchanged.
- [ ] A historical markerless attempt replays as `legacy` and retains no
      literal progress evidence.
- [ ] Focused execution-contract tests, full Python suite, Ruff, mypy and V4
      lint pass.

#### Test scenarios

- valid full authority chain;
- missing v1 contract marker;
- well-shaped wrong digest with altered literal evidence;
- markerless historical replay;
- exact protected integration evidence digest consumption.

## Execution plan

One isolated workstream; no parallel source ownership. Integrate its protected
commit, take a new snapshot, then independently run `impl-verify` for this
single existing case.
