# Integration receipt — active backlog, round 3

- **Guide:** `art_active_backlog_full_plan_20260729` at `sha256:8b90c4fa3d7759c4676549a162ed90ec75cc9642b3a053e6e3653335fec2c2b8`, producing `run_active_backlog_full_plan_20260729`
- **Run:** `run_active_backlog_full_round3_integration_20260729` (`integration`)
- **Artifact:** `art_active_backlog_full_round3_integration_20260729` (`integration_receipt`)
- **Operation:** `manual_hotfix`
- **Expected head:** `sha256:a2a419b0e724f6372538e63bfd19df22fc6d4e448cc776e950b64b75d9594b8b`
- **Result head:** `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`
- **Manifest:** `.review-lineage/pending/run_active_backlog_full_round3_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit / release:** `2be64d4` / annotated tag `v1.30.0`

## Case scope — computed before this receipt was written

This round attaches only `attempt_active_backlog_full_c_contracts` for IMPL-3
and `case_655c5cff5b9e3031f34143bf`. The case is `kind: capability`, so the
attempt retains its recorded `approach_digest`, not a root-cause digest. Its
progress evidence digest is
`sha256:fb37a882f287cddba7f59553cda9236d3f1bd03dc139fc98ec2bfec76ba75b72`.

## Orchestrator-owned evidence

- The regression fixture now covers exactly 22 active cases: six new local
  routes over two source receipts, eight already-guided routes, and eight
  implemented-but-unverified verification handoffs. Both `extended-code-review`
  and `redo-code-review` produce the same canonical, non-writing projection.
- The same fixture proves source partitions stay separate, a mixed guide is
  refused by the ordinary resolver, and sealed event bytes plus
  `project-cases` output stay unchanged across projection and CLI validation.
- The review-skill contract checks scope the optional companion section itself,
  so wording elsewhere cannot accidentally satisfy it. The profile fixture now
  creates a real post-ingress companion and full verification-handoff request;
  its read classification and five-sample zero-write run are asserted.
- **Result-tree checks:** 72 focused tests passed; `python3 -m unittest discover
  -s tests -t .` passed 759 tests; Ruff and mypy passed with caches under
  `/tmp/claude-skills-*`; coverage passed at 78.3%; the main-tree symlink test
  passed. The attempt postflight `start-impl` resume request returned `complete`
  before integration.

## Boundary

This receipt binds Round 3 code movement and unverified implementation evidence
only. It is not verification, deployment, or closure: the capability case
remains open until `/impl-verify` records `verified_delivered`.
