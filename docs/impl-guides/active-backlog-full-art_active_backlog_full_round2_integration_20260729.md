# Integration receipt — active backlog, round 2

- **Guide:** `art_active_backlog_full_plan_20260729` at `sha256:8b90c4fa3d7759c4676549a162ed90ec75cc9642b3a053e6e3653335fec2c2b8`, producing `run_active_backlog_full_plan_20260729`
- **Run:** `run_active_backlog_full_round2_integration_20260729` (`integration`)
- **Artifact:** `art_active_backlog_full_round2_integration_20260729` (`integration_receipt`)
- **Operation:** `manual_hotfix`
- **Expected head:** `sha256:74e0c08015098e58af529f90b65a489fb6ba7be2f832daf90fde327a16a1ab96`
- **Result head:** `sha256:a2a419b0e724f6372538e63bfd19df22fc6d4e448cc776e950b64b75d9594b8b`
- **Manifest:** `.review-lineage/pending/run_active_backlog_full_round2_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `6dd10ef`
- **Release:** deferred to the guide's final round; this intermediate integration does not change `version.txt`.

## Case scope — computed before this receipt was written

This round attaches only `attempt_active_backlog_full_b_plan_set` for IMPL-2
and `case_3136de5fc22591bc1141f5d4`. The case is `kind: capability`, so its
attempt uses the recorded `approach_digest`, not a root-cause digest. Its
progress evidence digest is
`sha256:b067ee48751e85f13abb76787e5d4191b5bee0bda0727d1ac290b006b042f19b`.

## Orchestrator-owned evidence

- `/impl-guide --active-backlog <companion-path>` is now an explicit,
  mutually exclusive input route. It re-derives the detached companion at one
  graph frontier, requires `complete` validation and lint, accepts only the two
  declared code-review producers, and treats all sidecar facts as untrusted.
- The companion, its review, revalidation result, and coverage index cannot
  become a planning source or lifecycle writer. The index is an unregistered,
  resumable total-coverage record with canonical census, rows, partitions,
  handoffs, and completed receipts.
- Only `new_local_guide` rows are partitioned by their complete original source
  receipt. Each partition must pass the ordinary resolver before the first
  writer, and every later writer is re-resolved at the current graph head.
  Mixed provenance remains refused by `MISSING_REF:source_observation`.
- Existing-guide, verification, target-review, and owner-carry rows preserve
  executable handoffs. A later expected-head/CAS failure leaves an honest
  `partial` index; a partial resumption does not mistake its own earlier graph
  movement for a reason to revalidate the now-stale original companion.
- **Result-tree checks:** 53 focused tests passed; Ruff clean; mypy clean over
  17 source files. The attempt postflight `start-impl` resume request returned
  `complete` before integration.

## Boundary

This receipt binds Round 2 code movement and unverified implementation evidence
only. It is not verification, deployment, or closure: the capability case
remains open until `/impl-verify` records `verified_delivered`. IMPL-3 starts
from this recorded result head in the final round.
