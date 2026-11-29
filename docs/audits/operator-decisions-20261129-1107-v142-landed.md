# Operator decisions — v142 admitted into the 16.12.47 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 11:07:13
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session `abdiag-readout-fixes` (ab-test-diagnosis, new docs/plumbrule layout) on 16.12.46.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `20e339537ec2e9a48b78c615d9396a59afc8bd4b`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-393 | Route for `docs/audits/pragmatic-review-report-v142.md#CR-01` | admitted into the 16.12.47 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 3692 tests in 345.4s across 64 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v142.md#CR-01` | landed | coordinator under G-162 (G-393) | landed (G-393): ledger-init and package-preflight accept package facts in canonical, physical or mixed ref form by folding to the canonical identity and opening through the existing resolver; an unplanned ref still refuses | a new-layout package written in the form finding_guard prints is again refused | `20e339537ec2e9a48b78c615d9396a59afc8bd4b` | `python3 -m unittest tests.test_round_close.NewLayoutPackageRefFormTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `20e339537ec2e9a48b78c615d9396a59afc8bd4b^`: `FAILED (errors=1)` (tests absent). At `20e339537ec2e9a48b78c615d9396a59afc8bd4b`: `OK` (the P1 commit's targeted gate, `Ran 3692 tests in 345.4s across 64 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v142.md`
- Scope: `docs/audits/pragmatic-review-report-v142.md#CR-01`
- State: `reviewed`
- Evidence: `20e339537ec2e9a48b78c615d9396a59afc8bd4b`
- Next: `none`
