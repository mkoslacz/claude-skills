# Implementation Verification Report

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_graph_ops_plan_20260729` at `sha256:a99f481aec5c25d72a574288d3de61264be907b7750bbe4b86224e657e8d6790`; run `run_graph_ops_plan_20260729`.
- **Implementation report read:** `art_graph_ops_impl_20260729` at `sha256:9ef3647e90489669624c109a50e090a42b3fc5069556965ed57e5fb5bfc7112e`; run `run_graph_ops_impl_20260729`.
- **Verification run / artifact:** `run_graph_onboarding_verify_20260729` / `art_graph_onboarding_verify_20260729`.
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`.
- **Graph frontier before this verify:** `evt_active_backlog_full_impl_artifact_20260729`.
- **Authority:** only this report's `impl-verify-record` may change the listed capability cases to `verified_delivered`; it is not merge, push, or deployment proof.

## Verification verdict

**Partial.** IMPL-9 and IMPL-11 meet their definition of done. IMPL-10 has the
required report-time section and guard, but cannot render the actual case kind:
the current `project-cases` projection omits it, so the format truthfully prints
`Kind: unavailable`. The guide requires the kind itself. This is retained as a
finding; no sealed guide or implementation report was changed and no new guide
is registered.

## Verification moment

- **Date:** 2026-07-29 22:44:20 CEST
- **Branch / commit:** `codex/impl-guides-20260729` / `3326915266fc878793a816c490b9785ed16af234`.
- **Toolkit version:** 1.30.0.
- **Snapshot:** fresh canonical snapshot at the verified ref; `verify-snapshot` was complete before the checks.
- **Tree boundary:** every quality cache was redirected to `/private/tmp`; the `references` symlink check ran only in this primary worktree, never in a worktree.

## Quality gates

| Gate | Result |
|---|---|
| `tests.test_shared_reference_integrity` in the primary tree | 5 passed |
| Focused graph-onboarding guards | 9 passed |
| `python3 -m unittest discover -s tests -t .` | 759 passed |
| `python3 -m ruff check . --cache-dir /private/tmp/claude-skills-ruff-cache-go` | clean |
| `python3 -m mypy --cache-dir /private/tmp/claude-skills-mypy-cache-go` | 17 source files, clean |
| Coverage with external `COVERAGE_FILE` | 78.3%, above `fail_under=73` |
| `python3 references/lineage-v4.py lint --root .` before recording | complete at the stated frontier; historical unadmitted-row warning retained |

## Per-card verification

### IMPL-9 — Every skill onboards the repository or says why it does not — pass

The current filesystem-derived scan classifies all 18 `*/SKILL.md` files: 11
cite the routing preflight and 7 carry the stated-reason marker; none is
uncovered. `tests/test_lineage_v4_universal_preflight.py` independently derives
that inventory, checks both matchers for non-vacuity, and pins the operator
guarantee in `references/lineage-v4.md`. The source guide measured 17 skills;
the current guard covers the subsequently added eighteenth skill without any
hand-maintained list.

### IMPL-10 — Review reports carry the graph's open threads — partial

Both `extended-code-review/SKILL.md` and `redo-code-review/SKILL.md` have a
scoped `## Open on the graph` section. It is derived at report time, enumerates
the entire active set without silent truncation, reports attempt count, evidence
state and earliest observation, keeps the section for an absent or ambiguous
graph, and states that it neither admits, triages, nor closes cases.
`tests/test_review_open_graph_contract.py` pins those requirements inside the
two exact sections and excludes the surrounding pointer from its slice; both
files remain within their size bands (23,805 and 21,134 bytes).

The direct projection check for `case_9f3cd8c345601c0abb2ffaf4` returns no
`kind` field. The section therefore says `Kind: unavailable — project-cases does
not expose it`. This is honest behaviour, but it does not satisfy the guide's
required actual kind. The case remains open with failed verification evidence.

### IMPL-11 — `load_graph` stops deep-copying the whole state once per event — pass

`build_graph` now consumes a sole parent's projection and only calls
`_clone_projection` where a divergent branch or reconciliation needs an
independent state. The regression guard proves zero clones for linear replay and
fewer clones than events in `tests/test_lineage_v4_load_graph_cost.py`.

The implementation report's real-ledger measurement is retained and re-read:
1,909.38 ms → 172.98 ms median on 442 events. `lineage/linter.py` records the
current 442-event measurement as 173 ms. An independent five-sample 512-event
profile during this verify measured a 35.846 ms median and no linear replay
clone; the deliberate `--root .` profile-writer refusal was also confirmed
before the valid external-output run. Branch/reconciliation profiling retained
the required clones (2 across 9 events).

## Case outcomes

| Case | Result recorded by this verify | Outcome after recording |
|---|---|---|
| `case_a03b6a4f25ddec588ffa68e1` | resolved | `verified_delivered` |
| `case_9f3cd8c345601c0abb2ffaf4` | unresolved | open; failed evidence |
| `case_e7c67a66d7ad819c15c5ff10` | resolved | `verified_delivered` |

## Holistic audit

No source, configuration, sealed guide, or implementation report was edited by
this verification. The old `lint` warning for historical unadmitted findings
remains visible and is deliberately not suppressed. No deployment, push, merge
upstream, live URL, security surface, or endpoint is in scope.

## Findings

| Type | Severity | Location | Problem | Recommendation |
|---|---|---|---|---|
| Projection contract defect | medium | `lineage/projection.py` `project-cases` output | The review formats require the actual case kind, but `project-cases` omits `kind`; both formats must render it as unavailable and cannot distinguish capability from defect from their own read-only input. | Expose `kind` in `project-cases`, pin capability and defect fixtures, then re-verify the retained IMPL-10 case. |

## Follow-up

The finding is a fact, not a replacement plan. It is linked to existing open
case `case_77582addd05d76f701074b13` during findings admission. The next
requested verification begins from a fresh snapshot of the current code; this
guide and its implementation report remain immutable.

