# Implementation Guide — Snapshot metadata stability

- **Source:** `docs/impl-guides/snapshot-metadata-art_snapshot_metadata_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_snapshot_metadata_plan_20260730` /
  `art_snapshot_metadata_plan_20260730`
- **Based on:** `art_snapshot_metadata_proposal_20260730` at
  `sha256:083e2ef53070b5f63f8f42681030075d99e380687daf09de1c77bc4e28f73a04`,
  produced by `run_snapshot_metadata_proposal_20260730`, against exact ref set
  `repo_claude_skills` / `toolkit` →
  `sha256:2d2c988d03886013cd466a6cdae234819cea26f1d49968908e0b80fa557a04e7`.
- **Case:** `case_6ba97a5237a4461f5dedccc5`.
- **Authority:** this guide is immutable planning only. It is not an attempt,
  integration, verification, deployment, or closure.

## Semantic retrieval

- **Semantic summary:** keep the canonical snapshot identity stable when macOS
  creates `.DS_Store` in a directory, without changing the snapshotter into a
  `.gitignore` interpreter or retroactively changing old manifest semantics.
- **Delivery state:** planned.
- **Retrieval terms:** snapshot identity; `.DS_Store`; default exclusions;
  recorded exclusions; historical manifest verification; ignored files.

## Measured problem statement

The source incident added only ignored macOS metadata below `docs/`, yet that
file was still in scope because the snapshotter deliberately does not interpret
`.gitignore`. A snapshot therefore changed without a reviewable source change.
The lasting repair belongs in the immutable default policy for machine-local
metadata, with regression tests at nested paths; deleting one local file would
leave the next Finder write able to reproduce the same false movement.

## Non-negotiable boundaries

| Need | Required result | It must not become |
|---|---|---|
| Stable snapshots | `.DS_Store` ignored at every depth by canonical policy | A general `.gitignore` parser or a blanket `docs/` exclusion |
| Historical truth | Existing manifests keep their recorded exclusion semantics | Retroactive rewriting or reinterpretation of old manifests |
| Source coverage | Ordinary ignored files remain snapshotted unless explicitly excluded | Treating every ignored local file as generated metadata |

## Delivery and execution topology

```text
Round 1:  S snapshot metadata policy and regression tests
              └── integration and independent verification
```

## Workstream S — Stabilize operating-system metadata handling

**Attempt:** `attempt_snapshot_metadata_defaults_20260730`

**Hypothesis ID:** `hyp_257b5ca5e20ae1db` —
`sha256:257b5ca5e20ae1db3d331de9fae859e95a24694a6943789763a69844a5a0fcec`

**Approach digest:**
`sha256:cce8ac8f267a3d3a567d1ba5859127e64b0e6b3218829df5af8f216a65b005f6`

**Hypothesis:** Treating OS-generated metadata as a canonical default exclusion will keep equivalent source trees at one snapshot identity without weakening explicit project exclusions.

**Approach:** Add `.DS_Store` to the immutable default exclusion policy and cover nested metadata plus ordinary ignored-file behavior with snapshot regression tests.

**Files owned exclusively:** `lineage/snapshot.py`,
`tests/test_lineage_v4_validation.py`, and any directly necessary snapshot
reference sentence.

### IMPL-1: Exclude OS metadata through the canonical snapshot policy

**Source:** `docs/impl-guides/snapshot-metadata-art_snapshot_metadata_proposal_20260730.md#keep-operating-system-metadata-from-moving-an-unchanged-snapshot`

**Case ID:** `case_6ba97a5237a4461f5dedccc5`

#### What to do

1. Classify `.DS_Store` as host-local operating-system metadata in the
   snapshotter's immutable default exclusions, so the one-name exclusion is
   effective at the root and at every nested directory.
2. Preserve the separation between defaults, this repository's recorded
   exclusions, and per-invocation additions. Do not consult `.gitignore` and do
   not turn all ignored files into exclusions.
3. Add regression coverage that builds equivalent temporary trees before and
   after root and nested `.DS_Store` writes, then proves the canonical snapshot
   and its effective exclusion identity are unchanged.
4. Add compatibility coverage proving an ordinary ignored file remains in a
   snapshot unless it is explicitly excluded, and a historical manifest still
   verifies using the exclusions recorded in that manifest.

#### Definition of Done

- [ ] A root or nested `.DS_Store` changes neither a fresh snapshot digest nor
      its canonical exclusion list.
- [ ] The policy is one default rather than a caller-specific `--exclude`, so
      every snapshot entry point receives it without relying on local cleanup.
- [ ] An ignored non-metadata source file remains in scope, demonstrating that
      the snapshotter still does not interpret `.gitignore`.
- [ ] Recorded project exclusions retain their existing validation and a
      manifest created under an earlier exclusion set retains its own
      verification meaning.
- [ ] Focused tests cover root and nested metadata, a changed real source,
      invalid exclusions, and the ordinary ignored-file boundary.

#### Test scenarios

- A temporary project gains `docs/.DS_Store` after its first snapshot; the
  second snapshot matches exactly.
- A source-byte change after the metadata write produces a different snapshot.
- An ignored file with a non-metadata name is included, while an explicit
  recorded exclusion still removes only the path it names.
- A manifest with an explicit historical exclusion list verifies independently
  of the new default.

#### Dependencies

- Blocked by: none
- Blocks: integration and verification for this case

## Integration, evidence, and verification contract

Run the focused snapshot validation tests first, then the affected lineage
suite and full repository gates at integration. Record the exact before/after
manifests and test commands as implementation evidence. `impl-verify` must
independently prove the case outcome; this guide cannot close it.

## New pattern

Host-local metadata that has no reviewable source meaning belongs in the
immutable default exclusion policy only when its one-name behavior is tested at
arbitrary depth. Repository-specific generated output remains a recorded
exclusion with a reason; `.gitignore` remains non-authoritative for snapshots.

## Handoff

Primary next action: execute `attempt_snapshot_metadata_defaults_20260730`
through `/start-impl` against this guide's exact case and attempt declarations.
