# Integration receipt — graph onboarding and graph cost

- **Guide:** `art_graph_ops_plan_20260729` at `sha256:a99f481aec5c25d72a574288d3de61264be907b7750bbe4b86224e657e8d6790`, producing `run_graph_ops_plan_20260729`
- **Run:** `run_graph_ops_integration_20260729` (`integration`)
- **Artifact:** `art_graph_ops_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:0c5c7b8714863b64dd565c25377682c2feb43b8f517ddcd81dadfbf7defef62f`
- **Result head:** `sha256:d045efae6ac1aa8247faf9cce8e1ecd56843b6ffcf6cd55e02c6ac27ae8730d4`
- **Manifest:** `.review-lineage/pending/run_graph_ops_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `2b3e8b7d9be99adb5993de9127b27efbc5e7c526`
- **Release:** 1.26.0, annotated tag `v1.26.0` on that commit

## Case scope — computed before this receipt was written

The three attached attempts cover the exact union of this guide's three cases.
All are `kind: capability`, so each started with `approach_digest`; no event
claims a root cause or closes a case.

| Attempt | Card | Case | Workstream commit |
|---|---|---|---|
| `attempt_go_h_load_graph_cost` | IMPL-11 | `case_e7c67a66d7ad819c15c5ff10` | `6521ed531b6c14596addb4a64309820756a66ccd` |
| `attempt_go_f_universal_preflight` | IMPL-9 | `case_a03b6a4f25ddec588ffa68e1` | `5f5d65d395444198560f0315c398e2b4df55fa71` |
| `attempt_go_g_review_surfaces_graph` | IMPL-10 | `case_9f3cd8c345601c0abb2ffaf4` | `c95d3a5066adf1b2ac4f0e513136df00ea5765c7` |

## Orchestrator-owned evidence

- **IMPL-11:** identical three-run instrumentation over the 442-event ledger
  measured median `load_graph` at 1,909.38 ms and 442 clone calls before the
  change, then 172.98 ms and zero clone calls after it. The new guard preserves
  per-event snapshots and fails when linear replay clones once per event;
  existing divergence/reconciliation tests remain unchanged.
- **IMPL-9:** filesystem-derived preflight scan: `skills=17 cited=10
  stated_reason=7 missing=0`. The new no-ledger integration test exercises a
  temporary root without `.review-lineage` and confirms the stated boundary.
- **IMPL-10:** both report formats now derive `## Open on the graph` via
  `project-cases`, state `Derived at report time, never carried forward`, and
  handle absent/unavailable/ambiguous graph state. The scoped mutation check
  failed when that refusal was removed and passed after restoration. Sizes:
  21,055 B and 17,906 B.
- **Result-tree checks:** `python3 -m unittest discover -s tests -t .` → 695
  passing; ruff clean; mypy clean over 14 source files; branch coverage 78.6%
  against `fail_under=73`; `lint --root .` → `complete` (the seven historical
  artifacts with unadmitted rows remain warnings, not new failures).
- **Postflight:** every `start-impl` resume request returned `complete` before
  this integration. The exact `project-cases` output does not expose `kind`, so
  the new report sections state `Kind: unavailable` instead of inventing it.

## Boundary

This receipt binds the code movement and unverified implementation evidence.
It is not verification, release deployment, or closure: all three cases remain
open until `/impl-verify` records `verified_delivered`.
