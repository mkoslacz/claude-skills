# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_snapshot_metadata_proposal_20260730`
- **Run:** `run_snapshot_metadata_proposal_20260730`
- **Date:** 2026-07-30
- **Toolkit version:** 1.30.0
- **Source:** operator request from this session after an OS-generated
  `docs/.DS_Store` changed a snapshot without a source-code change.

## Keep operating-system metadata from moving an unchanged snapshot

Outcome: make canonical repository snapshots ignore OS-generated metadata such
as `.DS_Store`, so an unchanged tracked/source tree does not produce a new
snapshot head merely because a local file manager touched a directory.

Constraint: preserve the snapshotter's explicit recorded-exclusion model,
historical manifest verification, and coverage of ordinary ignored files. The
repair must be a tested snapshot policy, not a one-off deletion of a local
artifact.
