# Implementation Report — downgrade guard names the regressed card

## Summary
- **Source guide:** `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md`
- **Source report:** `docs/audits/latest-changes-review-20260803-0822.md`
- **Result commit:** `4548bb1` (version bump `9d12293`)
- **Toolkit version:** 5.3.1
- **Runtime and workspace mode:** Claude Code (Agent API with workspace-isolation and model
  parameters present); shared working directory — one implementation agent owning
  `references/finding_guard.py` + `tests/test_finding_guard.py`, orchestrator-only commits
- **Reasoning tier applied:** standard (Workstream A) — agent ran at the session default; no
  degradation
- **Agent bases:** agent reported `ce00f0fe…`, matching the expected base `ce00f0f`; no mismatch
- **Baseline tests:** 94
- **Final tests:** 98 (+4 new)
- **Branch coverage (changed files):** N/A — no Python coverage tooling in this repo
- **Mutation score (changed files):** N/A tooling; revert-only-the-fix check performed — 4 new
  tests redden without the guard change, suite returns 98/98 with it
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md#IMPL-1` | implemented | `4548bb1`; `test_rejects_a_downgrade_whose_findings_cover_only_one_card`, `test_ignores_a_card_mention_outside_the_findings_section`, `test_counts_a_grouped_findings_ref_for_every_listed_card`; revert-check reddens 4 tests |

Fix level: inline (1 occurrence — the guard is the single enforcement point).

## Architectural changes
None. `Artifact` gained a `finding_refs` mention set collected only from `## Findings` sections;
`_silent_downgrades` now errors per downgraded card not named there (exact ref or bare ID).

## Warnings
None.

## CLAUDE.md Changes Made
Gotcha updated: a downgrade needs an `IV-nn` row **naming the downgraded card inside
`## Findings`** — an unrelated finding row no longer lifts the guard.

## Deviations from plan
- Error message tightened to "…requires an IV finding row naming it"; two pre-existing exact-match
  assertions updated to the new wording (permitted by the card).
- `REGRESSION_ROW` fixture's IV row now names its card explicitly, keeping the two pre-existing
  accept-path tests valid under the tightened invariant.
- One test beyond the mandated scenarios pins the grouped-ref edge case.
- Integration (orchestrator, outside the card's file list): `references/review-lifecycle.md`
  contract wording aligned to the per-card rule, CHANGELOG entry, version bump to 5.3.1.

## Failed / skipped cards
None.

## Follow-up
- `/impl-verify` on the guide with an independent agent.

## Handoff
- Source: `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md`
- Scope: `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md#IMPL-1`
- State: `implemented`
- Evidence: `4548bb1; python3 -m unittest discover -s tests -t . → 98 OK; check --base HEAD ok`
- Next: `/impl-verify docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md`
