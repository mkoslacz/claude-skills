# Integration receipt — active backlog, round 1

- **Guide:** `art_active_backlog_full_plan_20260729` at `sha256:8b90c4fa3d7759c4676549a162ed90ec75cc9642b3a053e6e3653335fec2c2b8`, producing `run_active_backlog_full_plan_20260729`
- **Run:** `run_active_backlog_full_round1_integration_20260729` (`integration`)
- **Artifact:** `art_active_backlog_full_round1_integration_20260729` (`integration_receipt`)
- **Operation:** `manual_hotfix`
- **Expected head:** `sha256:e580f5418e4c5ab58cc47cfb72aa6805321790f300698d7aa38cd6ede6561280`
- **Result head:** `sha256:74e0c08015098e58af529f90b65a489fb6ba7be2f832daf90fde327a16a1ab96`
- **Manifest:** `.review-lineage/pending/run_active_backlog_full_round1_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `0a441ee4d8c9aeb5e70835001216eb9aa765ad48`
- **Release:** deferred to the guide's final round; this intermediate integration does not change `version.txt`.

## Case scope — computed before this receipt was written

This round attaches only `attempt_active_backlog_full_a_review_projection` for
IMPL-1 and `case_2d8d176d1d8b3f2253b846f2`. The case is `kind: capability`, so
its attempt uses the recorded `approach_digest`, not a root-cause digest. Its
progress evidence digest is
`sha256:c052b72549d33c3f5c152d4ef2371156f1b23c21799d8355ce1b2f8bed1e0a16`.

## Orchestrator-owned evidence

- `active-planning-set` is a pure read-only CLI/API projection. It requires one
  total active-case census, verifies the review's ingress receipt, re-resolves
  source/guide/attempt receipts, rejects duplicate guides and blind retries,
  and makes a moved frontier `stale` rather than carrying it forward.
- Both `extended-code-review` and `redo-code-review` have an explicit
  `--active-backlog` route. It writes the validator result under pending first,
  copies only `complete` bytes to the detached audit sidecar, and preserves the
  immutable review Markdown. Delta review now explicitly performs the shared
  finalized-review ingress before this optional route.
- Local `current` and `stale` routing carries a verifiable measurement ref set;
  a foreign target is unavailable until a target review measures it. The graph
  does not pretend that the producer literal is an artifact type.
- The new dispatcher is classified as a routine read in the profile harness;
  the suite covers both producer literals, all five dispositions, malformed
  routes, stale/parallel frontiers, full receipt revalidation and CLI exits.
- **Result-tree checks:** 746 tests passed; Ruff clean; mypy clean over 17
  source files. The attempt postflight `start-impl` resume request returned
  `complete` before integration.

## Boundary

This receipt binds Round 1 code movement and unverified implementation evidence
only. It is not verification, deployment, or closure: the capability case
remains open until `/impl-verify` records `verified_delivered`. IMPL-2 and
IMPL-3 start from this recorded result head in separate rounds.
