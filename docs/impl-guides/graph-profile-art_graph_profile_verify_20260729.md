# Implementation Verification Report

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`.
- **Guide:** `art_graph_profile_plan_20260729` at `sha256:197e4d9741774cb4267c40627f52eafb5c447d4e0e0487033df106c8966c8f91`; run `run_graph_profile_planning_20260729`.
- **Implementation report read:** `art_graph_profile_impl_20260729` at `sha256:a91ace5858b9777e8f3a1760024eceb200b60ff4abb2d86641c9b5268ba5d8fa`; run `run_graph_profile_impl_20260729`.
- **Verification run / artifact:** `run_graph_profile_verify_20260729` / `art_graph_profile_verify_20260729`.
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`.
- **Graph frontier before this verify:** `evt_prototype_loop_verify_recorded_20260729`.
- **Authority:** this report's `impl-verify-record` is the only authority to mark defect `case_bc794ebd44bd8ece0c109cd4` `verified_resolved`.

## Verification verdict

**Passed — original defect no longer observed.** The source finding described
10.8 s `load_graph`, 9.9–15.4 s `lint`, and a 36.9 s resolver at 412 events.
At this fresh 556-event root, an independent direct `load_graph` took 335.355
ms and `lint` completed in 0.5 s. The disposable 512-event matrix confirms the
same result structurally and across five samples per operation. The historical
whole-ledger replay remains an intentional and measured mechanism, but it no
longer exhibits the reported user-blocking latency; this is a defect resolution,
not a claim that the graph has gained an unobserved cache or index.

## Verification moment

- **Date:** 2026-07-29 23:16:56 CEST.
- **Branch / commit:** `codex/impl-guides-20260729` / `3326915266fc878793a816c490b9785ed16af234`.
- **Toolkit version:** 1.30.0.
- **Snapshot and caches:** fresh canonical snapshot; Python tool caches and coverage data redirected to `/private/tmp`.
- **Symlink boundary:** the shared-reference check ran only in the primary tree.
- **External evidence:** `/private/tmp/graph-profile-verify-20260729.json` (`sha256:56eb89d119209eabcfdbd483fc006c02d3d892fccda8a403cbfa67833cf53e48`), cProfile extraction `/private/tmp/graph-profile-verify-cprofile-20260729.json` (`sha256:4dfd6a6b93bdc5ddee1748544ea33f013e79859e0e30065888cf31547607fab0`); internal profile digest `sha256:1b86526e4be650e55b626854165051f57f3d1da68ec4aba5cb8c6a10886703ff`.

## Quality gates

| Gate | Result |
|---|---|
| Primary-tree shared-reference integrity | 5 passed |
| Profile, graph-cost and universal-preflight tests | 21 passed |
| `python3 -m unittest discover -s tests -t .` | 759 passed |
| Ruff with external cache | clean |
| `python3 -m mypy --cache-dir /private/tmp/claude-skills-mypy-cache-graph-profile` | 17 source files, clean |
| Coverage with external `COVERAGE_FILE` | 78.3%, above `fail_under=73` |
| Complete external profile | valid `lineage-profile/v1`; 28 operations × 5 samples plus one warmup and a separate cProfile run per operation |
| Profile report validator | passed against the emitted JSON |
| Current-root direct replay | 556 events / 137 cases in 335.355 ms |
| Current-root lint | complete in 0.5 s; historical unadmitted-findings warnings retained |

## Per-card verification

### IMPL-1 — Derived census — pass

The current registry is derived from the live dispatcher and real skill call
sites. It contains 15 routine commands and 7 explicitly reasoned recovery
commands (22 total), including the later `active-planning-set` read command.
This is correctly newer than the sealed implementation report's historical
14/7/21 census. The contract test fails closed for an unclassified dispatcher
command or an unknown skill command site.

### IMPL-2 — Deterministic isolated shapes — pass

The fresh report materialized seven immutable shapes: fresh root (0 events),
linear (512), document-heavy (10), wide (43), branch/reconcile (9), multirepo
(7), and retry/regression (18). The report validates unchanged templates,
reader zero-event deltas, writer declared deltas, document bytes and post-run
lint. No writer scenario touched the working ledger.

### IMPL-3 — Read-path attribution — pass

The report contains wall and CPU samples, min/median/p95/max, named stages and
separate function profiles. At 512 events, median `load-graph` was 36.320 ms
and `graph-heads` 37.433 ms. The linear sample has no `graph.clone` stage;
branch/reconciliation has exactly two, preserving the intended structural
boundary instead of relying on a timing budget.

### IMPL-4 — Writers and ingresses — pass

All public ordinary writers and six ingress variants ran on disposable copies.
The normal append median was 71.744 ms; the declared CAS-conflict scenario was
the only expected `stale` result (107.863 ms). Every other sample completed,
with the report proving each copy's event delta and unchanged source templates.

### IMPL-5 — Reproducible evidence and honest closure — pass

The launcher was invoked from `/private/tmp` with `python3 -B`, explicit
external outputs, five samples and 512 events. Its report validates schema,
operation coverage, shape inventory, isolation, host metadata and the
uncontrolled filesystem-cache boundary. It does not add a protocol command,
write the real graph, or assert a wall-clock budget. Against the original
finding's reported times, both the independent current-root checks and the
reproducible matrix show the latency symptom absent.

## Case outcome

| Case | Result recorded by this verify | Outcome after recording |
|---|---|---|
| `case_bc794ebd44bd8ece0c109cd4` | resolved | `verified_resolved` |

## Holistic audit

No source, sealed guide or sealed implementation report was modified. The
profiled roots, raw JSON and cProfile output stayed outside the checkout.
Filesystem cache remains uncontrolled, so this verification makes no universal
service-level claim; it resolves the concrete historic latency observation with
fresh same-host evidence at a larger graph size.

## Findings

No new findings.
