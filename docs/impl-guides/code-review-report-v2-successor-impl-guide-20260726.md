# V4 Authority Boundary Repair — Implementation Guide

## Metadata

- **Generated:** 2026-07-26
- **Toolkit version:** `1.11.0`
- **Delivery state:** planned only
- **Source report:** `docs/audits/code-review-report-v2.md`
- **Source snapshot:** `repo:github.com/mkoslacz/claude-skills@sha256:8a1d389e8339ea8bffcf1e3420bec6bb0195874f93774703dafd580451ab09d5`
- **Scope:** harden the V4 provenance boundary exposed by the root review; preserve the established V4 feature set and its existing positive E2E coverage.
- **Explicit non-goals:** do not use the graphless bootstrap guide as authority; do not synthesize lifecycle events; do not mark any case `verified_resolved`; do not commit, push, deploy, or claim a live result.

## V4-authoritative planning source

This guide is a successor to the fresh root review, not to the graphless bootstrap guide. Its planning authority is the immutable source receipt below.

- **Review run / artifact:** `run_root_code_review_20260726_v2` / `artifact_root_code_review_20260726_v2`
- **Report byte digest:** `sha256:b9cefa662ac7ef6e61976e379f253e874e331368c1c57264124f9dad6631b8d9`
- **Source ref set:** `repo_claude_skills/toolkit` at `sha256:8a1d389e8339ea8bffcf1e3420bec6bb0195874f93774703dafd580451ab09d5`
- **Source graph frontier:** `evt_51f0788fd8a1f3102cba1df5` / `sha256:22fb3a3ee524d5c436027aac3753fefba5bf7e471ebefaf24bd01adea09e687b`
- **Planning source set:** only `artifact_root_code_review_20260726_v2`.

| Finding | Canonical case | Required outcome |
|---|---|---|
| CR-A01 privileged-event authority | `case_fcbca89741168f5c346e6e68` | Dedicated writers are the only public admission path. |
| CR-A02 ingress CAS | `case_c68a0318943ba1f644159199` | A stale frontier is rejected at the final append. |
| CR-A03 root ingress atomicity | `case_90ded47282637a0fc9000cb4` | Rejected root ingress leaves no root state. |
| CR-A04 explicit frontier | `case_cbc040022b42b4ea238c4a39` | Every ingress caller explicitly asserts a frontier. |
| CR-A05 source identity binding | `case_fc74fd0276d61a22b0baf5e2` | Locator, repository, and immutable source ref agree. |
| CR-A06 merge source byte proof | `case_2190d1fac61ab01e3754eb7e` | Merge blocks if a raw source report's final bytes differ. |
| CR-A07 snapshot exclusion safety | `case_8649476f85e85e6bd722eb35` | Caller exclusions extend immutable safety defaults. |
| CR-A08 snapshot output atomicity | `case_e137031a220fc3c7afc7d366` | Output errors are structured and cannot leave a partial manifest. |
| CR-A09 workflow ordering | `case_800bf52e2ea77617c8e0ac57` | Every skill states one executable final-byte registration order. |

## Semantic retrieval

- **System and intended change:** Review-lineage V4 graph admission and provenance hardening.
- **Why planned:** The root review found that the current positive lifecycle works locally but its public mutation routes and ingress ordering can manufacture or misattribute authority.
- **Provenance:** `artifact_root_code_review_20260726_v2` at the immutable source ref above.
- **Retrieval terms:** `V4 ingress authority`, `generic append`, `exact CAS frontier`, `root bootstrap atomicity`, `document locator binding`, `merge source byte proof`, `snapshot exclusions`, `final-byte registration`.
- **Delivery state:** planned. This document is not evidence of implementation, verification, merge, deployment, or live state.

## Shared guardrails

1. Preserve all pre-existing dirty worktree changes. Do not reset, checkout, stage, or commit without explicit approval.
2. Keep the generic event writer incapable of claiming privileged provenance. A production caller must not reach an unchecked writer by a different CLI command or import path.
3. Preserve append-only history. A rejected ingress may create no new event; it must never delete or rewrite existing events.
4. Finalize an artifact's Markdown before computing its digest; bind raw bytes through the dedicated finalized-artifact adapter.
5. Use only exact graph heads, exact IDs, and immutable ref sets in all tests and receipts. Never use `latest`, a branch name, or an absolute workspace path as authority.
6. Only `impl-verify` may later emit `verified_resolved`. This guide authorizes planning only.

## IMPL-1 — Enforce privileged writer capabilities

**Cases:** `case_fcbca89741168f5c346e6e68`

### Scope

Make provenance-establishing transitions unavailable through public generic APIs and CLI routes. The dedicated root-review ingress, merge ingress, finalized-artifact registration, initialization/recovery, and impl-verify writer must remain the only legitimate public routes.

### Changes

- Define one explicit privileged-event policy in `lineage.model`, covering project/repository registration, review ingress, merge ingress, artifact registration, and verification closure.
- Route internal trusted adapters through a private, deliberately named append primitive; do not leave an importable public “unchecked” alternative for production code.
- Remove, restrict, or reframe the public `init` CLI so a graphless caller cannot create a plan-capable root without snapshot-verified review ingress. Preserve documented recovery only where it can finish an already journaled, valid bootstrap.
- Keep ordinary lifecycle records available only where their evidence model permits it; update CLI help so operators cannot mistake generic append for an admission API.

### Definition of Done

- `append_event()` and `lineage-v4.py append` reject every privileged event type with deterministic reason codes.
- `lineage-v4.py init` cannot create a usable root graph from arbitrary caller refs.
- `ingest_review`, `ingest_merged_review`, `register_finalized_artifact`, and `append_verification_event` still use their dedicated paths and preserve existing happy-path behavior.
- A hand-authored guide or review event with a fake digest cannot pass the public CLI/API boundary.

### Tests

- Add table-driven API and CLI negative tests for all reserved event types, including `project_registered`, `repository_registered`, `review_ingested`, `review_merged`, `artifact_registered`, and `verification_recorded`.
- Assert a rejected event leaves graph heads and event-file count unchanged.
- Retain positive tests for the five dedicated writers.

## IMPL-2 — Make root ingress atomic and retain the exact CAS frontier

**Cases:** `case_c68a0318943ba1f644159199`, `case_90ded47282637a0fc9000cb4`, `case_cbc040022b42b4ea238c4a39`

**Depends on:** IMPL-1

### Scope

Make the first valid review the sole legal bootstrap path, fully validate it before mutation, and append it against the exact frontier supplied to/validated by preflight.

### Changes

- Require `expected_graph_heads` explicitly for root and merge ingress; remove implicit `GENESIS` defaults from public signatures, CLI request handling, and examples.
- Build and validate normalized findings/case operations before root initialization writes. For a first review, validate against an ephemeral representation of the prospective initialized graph or perform a single recoverable init-plus-ingress transaction under the same lock.
- Preserve the caller's normalized expected frontier from preflight through the final append. Do not replace it with `load_graph(...).heads` immediately before the write.
- Apply the same exact-frontier discipline to merge ingress.

### Definition of Done

- Missing, empty, malformed, duplicate, or semantically invalid root findings return a deterministic blocked/invalid result and leave `graph_heads == ["GENESIS"]` with no root event files.
- A deliberately injected intervening event causes review and merge ingress to return `stale`; neither appends to the newer head.
- A valid first ingress still produces the expected project, repository, review, artifact, observation, and case relations through its dedicated path.

### Tests

- Add malformed non-empty list, duplicate producer key, invalid related-case, and omitted-frontier regressions.
- Add controlled race tests around preflight/final append for review and merge.
- Keep or extend the existing E2E path so the atomic implementation remains compatible with producer ingress.

## IMPL-3 — Bind source identity and harden snapshots

**Cases:** `case_fc74fd0276d61a22b0baf5e2`, `case_8649476f85e85e6bd722eb35`, `case_e137031a220fc3c7afc7d366`

**Depends on:** IMPL-1

### Scope

Use one canonical portable repository/locator representation and make snapshot creation safe when producers exclude generated outputs.

### Changes

- Introduce shared validation/parsing for repository keys and `repo:<key>@<immutable-revision>:<path>` locators. Reject absolute/local keys and require review/merge artifact locators to match the registered repository and admitted immutable ref set.
- Change snapshot exclusions so caller-supplied paths extend immutable defaults rather than replace them. Keep `.git` and `.review-lineage` protected; add generated Python bytecode (`__pycache__`) to the safe defaults after checking that no genuine source is hidden.
- Make CLI manifest output temp-write + atomic replace, and normalize write failures into deterministic JSON status/exit behavior.
- Correct all four producer skills so their snapshot examples use the safe semantics and say exactly when a source directory must not be excluded.

### Definition of Done

- Cross-repository, mismatched-revision, malformed, and absolute-path locators are rejected before graph mutation.
- `--exclude docs/audits` retains all mandatory defaults and permits a review report/pending receipt to be created without invalidating its source snapshot.
- A failed manifest output creates no partial output and returns a machine-readable failure.

### Tests

- Add parser/ingress negative tests for locator-repository/revision mismatch and absolute repo keys.
- Add a real CLI snapshot E2E that uses `--exclude docs/audits`, emits pending output, includes a temporary `__pycache__`, and verifies the resulting snapshot.
- Add directory/unwritable-target output tests without relying on host-specific tracebacks.

## IMPL-4 — Verify raw merge inputs at point of use

**Cases:** `case_2190d1fac61ab01e3754eb7e`

**Depends on:** IMPL-1

### Scope

Make a merge prove the final bytes of every raw source artifact it actually consumes, rather than trusting only the historic digest stored in the graph.

### Changes

- Extend merge ingress/CLI with an explicit portable source-artifact proof map or a dedicated verified retrieval proof. File paths remain invocation-only and are never persisted in graph events.
- Verify every source artifact against its registered digest immediately before merge preflight/append, then retain only source IDs/digests/ref set in the event.
- Fail closed if any source is absent, has a byte mismatch, or does not cover the requested merge source set.
- Align `merge-reviews/SKILL.md` with the real command/API contract.

### Definition of Done

- A raw report changed after its review ingress blocks merge before a merge run/artifact/event is appended.
- An unchanged multi-source code/product/conversion/UX merge remains legal and keeps presentation-only semantics.
- Output merge-byte tampering remains detected by `verify-artifact` after registration.

### Tests

- Add an E2E source-tampering case: ingress four producer reports, mutate one raw report, assert merge is blocked and graph head is unchanged.
- Keep the existing merged-output tampering test and the exact observation-coverage tests.

## IMPL-5 — Make workflow documentation executable and complete the adversarial E2E matrix

**Cases:** `case_800bf52e2ea77617c8e0ac57` plus regression coverage for all cases above

**Depends on:** IMPL-2, IMPL-3, IMPL-4

### Scope

Synchronize every V4 producer/planner/implementation/verifier instruction with the actual hardened command order, then establish a single end-to-end regression matrix that exercises both valid and rejected transitions.

### Changes

- Standardize the lifecycle order in `impl-guide`, `start-impl`, `impl-verify`, `merge-reviews`, and all four producer skills: read-only preflight → finalize output bytes → record required run → use the dedicated byte-binding/ingress writer at the exact next frontier → observations/closure where applicable → lint/resolver postflight.
- Make each document distinguish real operational events from test fixtures and forbid hand-authored privileged event append.
- Extend `tests/test_lineage_v4_e2e.py` (or narrowly named companion E2E files) to cover the complete matrix below without relying on a graphless plan.

### Required E2E matrix

| Scenario | Required assertion |
|---|---|
| Code, product, conversion, UX root ingress | Four final reports enter through their producer ingress with exact snapshot/bytes. |
| Explicit merge | Full raw source set and source bytes are verified; presentation projections add no cases. |
| Successor guide | Guide binds all raw authoritative source IDs/cases and exact planning frontier. |
| Subset attempt | A selected subset is allowed and unselected guide cases remain outstanding. |
| Mixed partial verify | Only `impl-verify` writer can emit closure; partial outcome retains omitted cases. |
| Retry | A new hypothesis/attempt is recorded without rewriting an earlier attempt. |
| Regression | New observation reopens a previously verified case under exact evidence. |
| Hash tampering | Raw source, merged output, and guide/report byte mismatch all block their applicable path. |
| Reconciliation | Only a single-head reconciliation transition restores a divergent graph for continuation. |
| Authority negatives | Generic append, bare init, omitted frontier, malformed root ingress, and stale CAS all append nothing. |

### Definition of Done

- Every cited skill gives one runnable order compatible with model validation.
- The adversarial E2E matrix passes with no synthetic privileged events.
- `lint`, artifact verification, and resolver postflight report `complete` after the valid flow; rejected paths leave their graph frontier unchanged.

## Execution order

1. **Foundation — IMPL-1:** establish the capability boundary before changing adapters or examples.
2. **Parallel hardening — IMPL-2, IMPL-3, IMPL-4:** they share the new private-writer policy but address independent root ingress, identity/snapshot, and merge input boundaries.
3. **Integration — IMPL-5:** reconcile documentation and run the full adversarial E2E matrix against all prior changes.
4. **Separate verification:** run `impl-verify` only after implementation evidence and integration proof exist at the exact resulting ref set. It alone may determine whether any case is `verified_resolved`.

## Required validation commands

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -t . -p 'test_lineage_v4*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 -B references/lineage-v4.py lint --root .
PYTHONDONTWRITEBYTECODE=1 python3 -B references/lineage-v4.py verify-artifact --root . --artifact-id <artifact-id> --artifact-file <final-file>
git diff --check
```

## Delivery boundary

This guide is a local planning artifact only. It contains no commit, merge, push, deployment, or live verification proof. A later implementation report must explicitly state its immutable result ref (or `worktree/uncommitted`), test evidence, graph frontier, and deployment/live boundary.
