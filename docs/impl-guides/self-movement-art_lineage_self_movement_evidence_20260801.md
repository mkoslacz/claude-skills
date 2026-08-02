# Implementation Evidence Supplement — Lineage self-movement

- **Guide:** `art_lineage_self_movement_plan_20260801`
- **Guide digest:** `sha256:b191b5e4d209869e2c9388ae1d86c17491cbd6c89591074a2ea9fe368aab97ea`
- **Case:** `case_46af27ef65ad6c5af15469be`
- **Toolkit version:** 4.1.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Supplement run / artifact:** `run_lineage_self_movement_evidence_20260801` / `art_lineage_self_movement_evidence_20260801`
- **Based on:** `art_lineage_self_movement_plan_20260801` and `art_lineage_self_movement_impl_20260801`
- **Semantic evidence ref:** `git:3cb53ad2ef0cb74b6ab2ed6973aaf2dff6aa1e7a`
- **Purpose:** This immutable supplement supplies the two `(record-required)` reproductions omitted from the first implementation report. It contains no code change, attempt transition, integration claim, observation, or verification closure.

## Two-session reproduction

The following output was obtained by replaying the existing real-repository
end-to-end scenario
`LineageLeanEndToEndTests.test_full_lean_cycle_on_a_real_git_repository` and
serializing its assertion-level facts after the pipeline-owned verification
document settlement:

```json
{
  "scenario": "review -> committed guide settlement -> implementation integration -> committed verification settlement -> next graph flow",
  "test": "LineageLeanEndToEndTests.test_full_lean_cycle_on_a_real_git_repository",
  "test_status": "passed",
  "post_settlement_lint": "complete",
  "next_flow": {"status": "complete", "reasons": []},
  "matching_ref_sets": true,
  "manual_hotfix_events": [],
  "refresh_question": false,
  "external_control": {
    "status": "stale",
    "reasons": ["STALE_CODE_HEAD:source_ref_set"]
  }
}
```

The next graph-touching flow therefore starts from the exact settled ref set
without a refresh question or an attemptless `manual_hotfix`. A separately
committed, unrelated source file produces the fail-closed stale boundary rather
than an observed-head auto-carry.

## Independent technical checks

- Focused sidecar/settlement/recovery/e2e/routing suite: 356 tests passed in
  38.278 seconds.
- Full Python suite on this source revision: 923 tests passed in 67.590
  seconds.
- Ruff format/check, mypy (17 source files), ShellCheck, graph lint, and the
  69-test Node suite with Prettier and ESLint: passed.
- A separate branch-coverage execution measured 78.0% total and met the
  configured 73% threshold, but its test command exited nonzero because an
  unrelated test searches for the literal substring `ui` in a serialized
  temporary worktree path. A generated path containing that sequence produces
  a false failure at `tests/test_start_impl_local_ready_runner.py:417`; this
  supplement neither hides nor repairs that independent flake.

## Formal verification boundary

The technical reproduction is evidence for IMPL-1, not a closure. The registered
guide still has an immutable `document_ref` naming
`git:44833baddeced425d4853ba3cd9d455807dc6020`, where the guide path does not
exist. Its matching bytes first appear at `git:114ff18ae989ad4a01023b6cbb656b4ae244f0eb`,
but that fact cannot repair the immutable locator. The independent verification
therefore leaves both guide attempts `implemented` / `unverified` and the case
`open`; it creates no `verification_recorded` event and does not claim merge,
deployment, or live proof.
