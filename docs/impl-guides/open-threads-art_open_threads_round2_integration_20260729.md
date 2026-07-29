# Integration receipt — open threads, round 2

- **Guide:** `art_open_threads_plan_20260729` at `sha256:dd5db5f580bc713046cb07c5b8fbddedd47d07b9f39c01252150f94affcbb6ef`, producing `run_open_threads_plan_20260729`
- **Run:** `run_open_threads_round2_integration_20260729` (`integration`)
- **Artifact:** `art_open_threads_round2_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:e3494febc5c2d3ef6d3ca8a91d8a830ecacdcbb9ae664fa3fb99a227d892f454`
- **Result head:** `sha256:6b40d9b8e1780f1c27c241a7d47fe0bb29ace112aa33f8ed1dc963841f17dd65`
- **Manifest:** `.review-lineage/pending/run_open_threads_round2_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `44947fe1dd075155d2a18dd44688974108e6c0c3`
- **Release:** annotated tag `v1.27.0`

## Case scope — computed before this receipt was written

The attached attempt covers the remaining, exact one-case union in this guide.
It is `kind: capability`, so its start carries `approach_digest` and no event
claims a root cause or closes the case.

| Attempt | Card | Case | Workstream commit | Cherry-pick / release commit |
|---|---|---|---|---|
| `attempt_ot_c_derivable_count` | IMPL-6 | `case_efa45f7cb354ebb03dd332cb` | `63b276f7a18cf0cc64940d068a4cbf643e300371` | `7299e01b55f2a199e1da04f45bf16ddcfd9263b6` / `44947fe1dd075155d2a18dd44688974108e6c0c3` |

## Orchestrator-owned evidence

- **IMPL-6:** README now has a compact, filesystem-derived 18-row Skills at
  a glance table and an `open-threads` pipeline branch. `CLAUDE.md` documents
  the per-root reads, dated sweep and admissible ingress output. Its remaining
  Current State count is 18; the new test has an independent non-vacuity guard
  and a temporary-`SKILL.md` fixture. `CLAUDE.md` is 39,860 bytes against its
  40,000-byte cap.
- **Scope scan:** `AGENTS.md:5` and `AGENTS.md:92` still state an unguarded
  `17 skills` outside this frozen card's ownership; this is reported as a new
  finding rather than silently changed. Historical reference and test-comment
  counts were classified rather than rewritten.
- **Final release checks:** 701 tests passing; ruff clean; mypy clean over 14
  source files; branch coverage 78.6% against `fail_under=73`; `lint --root .`
  complete. The historical unadmitted findings remain warnings, not failures.
- **Postflight:** the `start-impl` resume request returned `complete` before
  this integration.

## Deviation from card preconditions

The guide assumed a pre-existing README skills table, but none existed. The
minimum compliant compact table was added, tested against `*/SKILL.md`, and
reported as a plan deviation. The immutable Round 1 receipt contains an
incorrect expanded commit hash; its bytes and graph evidence are retained and
the evidence-authoring defect is reported as a finding instead of rewritten.

## Boundary

This receipt binds only Round 2 code movement and unverified implementation
evidence. It is not verification, release deployment, or closure: its case
remains open until `/impl-verify` records `verified_delivered`.
