# Operator decisions — the repair round's verification report correction

**Generated:** 2026-10-20 14:25:00
**Source:** operator answer in session, 2026-10-20 — Mateusz chose "G-13: dopiszę commit (Recommended)" when this session reported that the staged-role gate refused the repair round's protected verification report, for the cycle `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `edf6a7cac122c64900a5e4618b468384d5a8a168`

## Context

The protected verifier of repair round 2 (Workflow run `wf_628b71cf-136`, admission `expected_base=92b872b847414894b00dda05fe51372838d80d10`) returned `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md` with SHA-256 `cc59330d3ad55f8fa8e6e678f769b49775184466c48c14a901ac9549819e2221`. Staged in this checkout, `lifecycle_gate_dispatch.py --execute` refused it on two readers, `tests.test_report_content_contract.CardResultReadingBindingTests.test_every_post_rule_report_stamps_its_own_copied_readings` and `tests.test_report_content_contract_2.CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`: the `## Card verification` Evidence cell of `IMPL-29` quotes a mapping literal and names no commit. Every reading in that report was taken at `92b872b8`, which its `## Verification moment` records as the commit. A Workflow agent cannot be resumed, so the verifier itself could not correct the cell.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-13 | How is the repair round's refused verification report committed? | the orchestrator adds the commit | The orchestrator inserts the attribution `at \`92b872b8\`` before "IV-01's reading prints" in the `IMPL-29` row of `## Card verification`, the only changed line; no outcome, finding, reading value or other byte changes. The corrected report (SHA-256 of the committed blob re-derivable from `edf6a7ca`) is committed through the staged-role dispatcher, which passed every gate (capture `repair-round-2/verify/capture-verify-report.json`). A seventh one-time exception (G-12 recorded the sixth): an orchestrator edit of a protected verifier's report, limited to dating a reading the report already dates; the next independent verifier sees this row. | Mateusz | approved |

## Handoff
- Source: `operator answer in session, 2026-10-20`
- Scope: none — this register decides no finding; it records a one-line attribution correction to a verification report
- State: `reviewed`
- Evidence: `edf6a7ca`; the returned report `repair-round-2/verify/launch/verifier/verify-report-20261020-1347.md` (SHA-256 `cc59330d…`) and the refused dispatch `repair-round-2/verify/commit-dispatch.out`
- Next: `/start-impl docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md IMPL-20 docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md`
