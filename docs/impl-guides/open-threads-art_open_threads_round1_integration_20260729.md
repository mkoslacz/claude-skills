# Integration receipt — open threads, round 1

- **Guide:** `art_open_threads_plan_20260729` at `sha256:dd5db5f580bc713046cb07c5b8fbddedd47d07b9f39c01252150f94affcbb6ef`, producing `run_open_threads_plan_20260729`
- **Run:** `run_open_threads_round1_integration_20260729` (`integration`)
- **Artifact:** `art_open_threads_round1_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:d045efae6ac1aa8247faf9cce8e1ecd56843b6ffcf6cd55e02c6ac27ae8730d4`
- **Result head:** `sha256:e3494febc5c2d3ef6d3ca8a91d8a830ecacdcbb9ae664fa3fb99a227d892f454`
- **Manifest:** `.review-lineage/pending/run_open_threads_round1_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `7c3e01b1c1bf264e41c95e055f7b09d7a0f92c2d`
- **Release:** deferred to the guide's final round; this intermediate integration does not change `version.txt`.

## Case scope — computed before this receipt was written

The two attached attempts cover the exact union of the first five cases in this
guide. All are `kind: capability`, so their starts carry `approach_digest` and
no event claims a root cause or closes a case.

| Attempt | Cards | Cases | Workstream commit |
|---|---|---|---|
| `attempt_ot_a_sweep_skill` | IMPL-1…IMPL-4 | `case_49b1e892a5590b7057f32fd7`, `case_66f363d3b6cd91f12a2b70bf`, `case_1ca9c81135ca27b885234ac4`, `case_1287d70667cddcffeb4ddd9b` | `5f6e948abdb64c9b70bfe14ab93c58f84e3696cb`, `54cf410c6bd246b3569a555cf333f0ef347c21b7`, `7c3e01b1c1bf264e41c95e055f7b09d7a0f92c2d` |
| `attempt_ot_b_name_unreadable` | IMPL-5 | `case_5bdb1270c92bc831df74fea7` | `c2e10e9dc2f29ee30f721a54d47d9423eb667097` |

## Orchestrator-owned evidence

- **IMPL-1:** `open-threads/SKILL.md` is 26,035 bytes, has valid PL + EN
  triggers, names its five refusals and defines the re-derived dated sweep as
  not a graph artifact. The real main-checkout `open-threads/references` has
  git mode `120000` and resolves to `../references`; the shared-reference test
  passed, and `./install.sh` linked all 18 skills for both clients.
- **IMPL-2:** the literal producer reproduction printed
  `sha256:1b7245d3e5722623ca9f1fe1d18493c4b22b67e450e2159f55c218ab6b72160a`,
  matching the recorded pipeline-review fingerprint. The shared reference now
  records the literal ladder, expiry, and `_resolve_guide`'s
  `MISSING_REF:source_observation:{case_id}` guard.
- **IMPL-3 / IMPL-4:** the procedure requires measured `live`, `absent`,
  `foreign`, or `unmeasurable` triage before routing; it preserves literal rows,
  routes foreign work only through a scoped target review, and gates any
  proposed `deferred` outcome on operator confirmation.
- **IMPL-5:** main-checkout `lint` now names exactly
  `art_code_review_v4_20260727`, `art_code_review_v5_20260728`,
  `artifact_code_review_20260727_v3`, and
  `artifact_root_code_review_20260726_v2` in
  `unreadable_findings_artifacts`; the `Area` fixture and source-derived
  return-site guard pass, and the intentional omission mutation failed before
  restoration.
- **Result-tree checks:** 697 tests passing; ruff clean; mypy clean over 14
  source files; branch coverage 78.6% against `fail_under=73`; `lint --root .`
  complete. The historical unadmitted findings remain warnings, not failures.
- **Postflight:** both `start-impl` resume requests returned `complete` before
  this integration.

## Deviation from card ownership

Adding `open-threads` made the filesystem-derived routing partition correctly
detect an unclassified skill. The minimal required cross-file change adds it to
the graph-touching tuple and `### Who runs this` list (10 → 11), with the
standard stale-head and partial-root contract text. This restores the test that
the new directory itself triggered; no unrelated test or skill was changed.

## Boundary

This receipt binds only Round 1's code movement and unverified implementation
evidence. It is not verification, release deployment, or closure: its five
cases remain open until `/impl-verify` records `verified_delivered`. Round 2
will start from this recorded result head and integrate its distinct attempt
separately.
