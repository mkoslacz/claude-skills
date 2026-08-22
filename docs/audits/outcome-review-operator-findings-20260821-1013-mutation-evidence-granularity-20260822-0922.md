# Outcome Review — operator findings 20260821-1013 mutation evidence granularity

## Review moment

- **Date:** 2026-08-22 09:22:31 +0200
- **Branch:** `main`
- **Commit:** `16b21c3231ed2a45f154d2e754bc092b13c964b1` — docs: measure routing policy outcomes
- **Source report:** `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md`
- **Closing report:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-verify-report-20260822-0835.md`
- **Guide:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md` (resolved from the closing report's Handoff)
- **Findings:** 3 in source — 3 measured, 0 excluded
- **Reviewer:** Codex (outcome-review skill; fresh protected reviewer)
- **Toolkit version:** 10.0.0
- **Protected admission:** task class `outcome measurement`; route `standard/promoted` or stronger; authority `final`; capability fresh independent protected reviewer with source-tree, Git, and test execution access; reasoning tier `high`; required reasoning tier `high` (strongest closing rung); start profile `promoted`; resolved model `gpt-5.6-terra`; resolved effort `high`; workspace mode serial clean integrated checkout; expected base, started HEAD, recovered HEAD, and HEAD `16b21c3231ed2a45f154d2e754bc092b13c964b1`; canonical cwd `/Users/botmateusz/workspaces/claude/claude-skills`; worktree Git dir `.git`; HEAD tree and index tree `c8ea1291329b7d42c736d64f14aa13e6eadea2d0`; staged paths, tracked worktree diff, and untracked paths empty; no-history run ID `outcome:codex-20260822-0922-mutation`; no-history semantic inputs were the ordered operator task invocation, exact source and closing paths, guide path resolved only from the closing Handoff, the three source `Read how` commands, `references/untrusted-content.md`, and the ban on implementation reasoning; mechanical launch envelope supplied the exact base, clean-ancestor recovery rule, final route, declared model/effort, serial workspace, terminal-writer barrier, full/no-cache plus full-staged defaults, and no escalation; writer-terminal evidence was the parent owner confirmation that all sibling writers were terminal and it would remain read-only, corroborated by the clean tree; execution owner and verdict owner `outcome:codex-20260822-0922-mutation`; fallback full/no-cache and full-staged defaults; escalation none. Admission passed before reading the closing report or guide.
- **Routing receipt:** `finding_guard.py open --root .` at the admission base did not list `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#{OP-01,OP-02,OP-03}`; all three were therefore closed and eligible. The verified closing report maps all three refs to `IMPL-04`, whose outcome is `verified`. The closing report's D2 observations remain incomplete/failed candidate shadows and are not a cutover: `full-no-cache-v2` and `full-staged-v2` remain the defaults.
- **Cost vector:** independent runtime tokens `unavailable`; runtime spend `unavailable`; wall clock 0.7 s for the three source readings (plus lifecycle checks below); coordination one fresh reviewer, no worker launches, no retries. Duration did not select the tier.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-01` | achieved | A Card walk contract accepts two points mapped to one measured evidence group and rejects an unmapped point. | exit 1 — `AttributeError`: `CardWalkEvidenceGroupTests` does not exist | exit 0 — 4 tests ran; `OK` | `python3 -m unittest tests.test_falsifiable_card_contract.CardWalkEvidenceGroupTests` |
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-02` | achieved | A verifier-sample contract retains raw `A` and selected assertion identities while permitting only groups with one discriminating mutation and attributable measured red set. | exit 1 — `AttributeError`: `FalsifiabilitySampleGroupingTests` does not exist | exit 0 — 4 tests ran; `OK` | `python3 -m unittest tests.test_falsifiable_card_contract.FalsifiabilitySampleGroupingTests` |
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-03` | achieved | A multi-probe plan contract requires costed command groups and compile-safe pilot evidence before it permits the full series. | exit 1 — `AttributeError`: `ProbePlanCostAndPilotTests` does not exist | exit 0 — 3 tests ran; `OK` | `python3 -m unittest tests.test_falsifiable_card_contract.ProbePlanCostAndPilotTests` |

All three source expected effects are admissible and were re-read from their source `Read how` cells. Each now produces the requested executable contract reading. No implementation, guide, or verification value was substituted for a source reading.

## Excluded from measurement

None. `OP-01` through `OP-03` were closed, eligible, and measured.

## Next step

None — every eligible finding achieved its expected effect and this report emits no `EFF-nn` finding.

## Handoff

- Source: `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md`, `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-verify-report-20260822-0835.md`
- Scope: none
- State: reviewed
- Evidence: `16b21c3231ed2a45f154d2e754bc092b13c964b1`; `python3 -m unittest tests.test_falsifiable_card_contract.CardWalkEvidenceGroupTests`, `python3 -m unittest tests.test_falsifiable_card_contract.FalsifiabilitySampleGroupingTests`, and `python3 -m unittest tests.test_falsifiable_card_contract.ProbePlanCostAndPilotTests` all exited 0
- Next: none
