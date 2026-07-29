# Implementation Report — graph onboarding and graph cost

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_graph_ops_plan_20260729`; guide cases
  `case_a03b6a4f25ddec588ffa68e1`, `case_9f3cd8c345601c0abb2ffaf4`,
  `case_e7c67a66d7ad819c15c5ff10`; all remain open pending `/impl-verify`.
- **Graph frontier:** `evt_go_integration_20260729`
  (`sha256:08d83888bdafbdbb348cb1e0509c43fc1710c716f10f45afd60d099d0dd344a8`).
- **Attempts:**
  - **Attempt:** `attempt_go_h_load_graph_cost`; case
    `case_e7c67a66d7ad819c15c5ff10`; hypothesis `hyp_afb16f40990de164`
    (`sha256:afb16f40990de164d9d53f22af716bf64ac9f6d285eb71e872cb8d502f9e8fe5`);
    approach `sha256:f14e158f6f3694301b7212daf44162c81ce7bc2246fb71494c8e3cddd27f31df`.
    **Base / expected / result refs:** base = expected
    `sha256:0c5c7b87…`; result `sha256:d045efae…`. **Work state:** implemented;
    **integration state:** cherry-picked. **Route change:** none.
  - **Attempt:** `attempt_go_f_universal_preflight`; case
    `case_a03b6a4f25ddec588ffa68e1`; hypothesis `hyp_23b7b10adc3fa57a`
    (`sha256:23b7b10adc3fa57a263c9b72760a2681f7ab84dabc6b005a1e0d5f834ba953ef`);
    approach `sha256:79238ab450c0a5a8aaf033599a3ad9d20c50c8e151d693c4fd8ccc326c295d16`.
    **Base / expected / result refs:** base = expected
    `sha256:0c5c7b87…`; result `sha256:d045efae…`. **Work state:** implemented;
    **integration state:** cherry-picked. **Route change:** none.
  - **Attempt:** `attempt_go_g_review_surfaces_graph`; case
    `case_9f3cd8c345601c0abb2ffaf4`; hypothesis `hyp_85917491de090987`
    (`sha256:85917491de090987afff15261398034e155b263bbab8800bddc3e84042a09038`);
    approach `sha256:3b21b9acd5bddbe8ab9b6b62303f2c4757261978ff583ead774535194f92cec8`.
    **Base / expected / result refs:** base = expected
    `sha256:0c5c7b87…`; result `sha256:d045efae…`. **Work state:** implemented;
    **integration state:** cherry-picked. **Route change:** none.
- **Integrations:** `evt_go_integration_20260729`; operation `cherry_pick`;
  `sha256:0c5c7b87…` → `sha256:d045efae…`; bound all three attempts and their
  exact three-case union. **Integration proof:**
  `run_graph_ops_integration_20260729` /
  `art_graph_ops_integration_20260729` at
  `sha256:6ac8e662979185a6a39a594b0ff06cc9820d71363ee9e2762988ce7dc4b24ec3`.
- **Movement records:** none.
- **Evidence/release boundary:** unverified; local branch only, not pushed and
  not deployed.

## Semantic retrieval

- **Semantic summary:** Added universal, test-derived graph-preflight coverage
  across all skills, report-time open-case visibility for both code-review
  formats, and a linear graph replay that removes per-event deep clones; 695
  tests and 78.6% branch coverage pass at the integrated result, but no
  verification or deployment has occurred.
- **Delivery state:** implemented, not verified or deployed.
- **Provenance:** guide
  `docs/impl-guides/graph-onboarding-plan-art_graph_ops_plan_20260729.md`;
  source `docs/impl-guides/graph-onboarding-cost-art_graph_ops_proposal_20260729.md`;
  changes `7312962..2b3e8b7`; verification commands and outcomes below.
- **Live/deployment boundary:** local `codex/impl-guides-20260729` only; not
  pushed or deployed.
- **Retrieval terms:** graph preflight; open graph report section; linear graph
  replay; clone regression guard; capability approach digest; unverified
  integration.

## Summary

- **Source guide:** `docs/impl-guides/graph-onboarding-plan-art_graph_ops_plan_20260729.md`
- **Source report:** `docs/impl-guides/graph-onboarding-cost-art_graph_ops_proposal_20260729.md`
- **Toolkit version:** 1.26.0
- **Baseline tests:** 687 passing
- **Final tests:** 695 passing (+8), no failures
- **Branch coverage (changed files):** 78.6% total, threshold 73%
- **Mutation score (changed files):** N/A — quality tier 2; targeted manual
  mutation checks were run for IMPL-10.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| IMPL-9 | Universal graph preflight | ✅ | Skills had no complete, test-derived partition between graph routing and a declared non-routing reason | shared mechanism | seven SKILL.md files, `references/lineage-v4.md` | 5 | Scan: 17 = 10 citations + 7 stated reasons |
| IMPL-10 | Reviews surface graph-open work | ✅ | Review formats gave no re-derived graph census or boundary to the collecting workflow | inline | `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` | 2 | Scoped exact-string mutation caught |
| IMPL-11 | Load graph without per-event cloning | ✅ | Linear replay deep-cloned the full projection for every event | shared mechanism | `lineage/model.py`, `lineage/linter.py` | 1 | 1,909.38 ms → 172.98 ms median on 442 events |

**Files changed by the round, claimed by no card:** `CLAUDE.md`, `CHANGELOG.md`
and `version.txt` (mandatory context and release writes).

## Architectural changes

- A linear child now receives its parent's projection without a deep clone;
  divergent parents and reconciliation still clone before mutation. Ref snapshots
  are materialized once per event independently of that choice.
- The preflight rule is an exhaustive filesystem-derived classification, not a
  hand-maintained skill list. A skill either follows routing or says why routing
  cannot apply.
- Review formats expose graph-open work as a live derivation, never an embedded
  carry-forward list; `/open-threads` remains the cross-artifact collector.

## Warnings

None beyond the existing `lint` warnings for historical unadmitted findings,
which this guide deliberately does not admit or close.

## CLAUDE.md Changes Made

Updated the graph-current-state paragraph with linear replay's clone boundary,
the universal preflight partition, and the report-time Open on the graph rule;
the file remains within its 40,000-byte cap at 39,621 bytes.

## Deviations from plan

- IMPL-10's assumed `kind` field does not exist in `project-cases` output.
  The formats state `Kind: unavailable` rather than inventing a value or
  expanding the frozen card into `lineage/projection.py`.
- IMPL-11's recorded measurement uses the real 442-event ledger after this
  run's three attempt-start events, not the planning session's 434-event
  snapshot. The exact before/after instrument and event count are recorded
  above.
- No ownership collision was reported.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Contract defect | medium | `references/lineage-v4.md` Case-scoped attempts | The contract defines inputs for hypothesis, root-cause and evidence digests but not `approach_digest`. Two planning runs independently used an approach-object convention, so a future capability planner can produce an incomparable value without a refusal. | Define and pin the canonical `approach_digest` input beside the other digest formulas. |
| 2 | Contract defect | medium | `lineage/projection.py` `_project_case` | `project-cases` does not expose a case `kind`, although a report that explains capability-specific attempt semantics needs to distinguish a capability from a defect without re-reading the event log. | Expose `kind` on the projection and add a fixture that covers both case kinds. |
| 3 | Contract defect | medium | `lineage/projection.py` attempt projection | Capability attempts correctly carry `approach_digest` in their event, but current `project-cases` output presents that value under `root_cause_digest`; the report API therefore contradicts the capability contract it is meant to display. | Emit an explicit `approach_digest` for capabilities, preserve `root_cause_digest` for defects, and pin both shapes. |

## Follow-up

- Run `/impl-verify` for this guide against `sha256:d045efae…`.
- Route the three process findings through the registered report's own
  `ingest-findings --artifact-file` event; do not modify this immutable report.
