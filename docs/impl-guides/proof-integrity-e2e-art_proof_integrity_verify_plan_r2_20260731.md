# Implementation Guide — proof-integrity end-to-end regression (r2)

- **Source:** `art_proof_integrity_verify_20260731`
- **Supersedes:** `art_proof_integrity_e2e_plan_20260731` — its header could not
  be dispatched because the digest grammar was invalid; no attempt or graph
  mutation resulted.
- **Planning run / guide artifact:** `run_proof_integrity_e2e_plan_r2_20260731` / `art_proof_integrity_e2e_plan_r2_20260731`
- **Source ref:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`

## Lineage

The independent verification resolved
`case_0b2978fe2f357ee691a32bd9` and left exactly
`case_b8a49c07b8be2a01608cf233` open. This guide completes the existing
case; it does not create a duplicate finding or change production semantics.

## Workstream A — durable real authority-chain regression

**Attempt:** `attempt_proof_integrity_e2e_r2_20260731`
**Hypothesis ID:** `hyp_93061ee2475c20e6` — `sha256:93061ee2475c20e69218721670920d2b1a87fdc87d5c65c5e57d01354a7b8ebc`
**Hypothesis:** A committed end-to-end test that exercises the real guide-bound dispatcher, writer, progress and integration chain will prevent an evidence-binding regression from returning unnoticed.
**Root cause digest:** `sha256:9cade01d5411655e1158ec4ec4a04a0322c85297620acf783ab6625de0790ba8`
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
