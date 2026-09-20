# Release wrap-up — 15.1.0

This is a read-only delivery/context snapshot, not a lifecycle report. Its open refs are a
presentation of `finding_guard.py open --root .` at `a6c2a292804dedb872586c54f6aba802f35ac8d8`,
not a closure or new source of state. Re-derive before acting.

## Delivered and checked

The cycle repairs are committed at `ceac0e43659b546d87d58de04a4319dab12cf12a`; contract regression
alignment at `c5e7553831b6e0243e44b3ce194814f5e386eda5`; the exact controlled proof is
[20260920-1728-asystent-cycle-repair.md](../diagnostics/20260920-1728-asystent-cycle-repair.md).
All 3,669 tests and the published local release block passed on the final code. Release metadata
was subsequently checked with the version consistency suite and lossless guard. Installation
links all 30 skills for both Claude Code and Codex.

The release includes earlier locally merged scoped-outcome and Ponytail work already in the tested
ancestry. `CHANGELOG.md` records the complete 15.1.0 delta. Remote main can advance by fast-forward;
no existing history needs rewriting. The requested release publishes the toolkit only; it does not
start asystent-2 or certify product outcome. The two foreign untracked learning files stay excluded.

## Asystent-2 next action

The context at `/Users/botmateusz/workspaces/asystent-2/docs/context/i1-alpha-continuation.md`
is still a draft awaiting a finite budget. Three additional attempts means total 14; five means
16. No choice was approved in this toolkit task. The caller must select one before activation.

Finalize the existing package rather than creating new source requirements:

1. Update the plan's proposed-bound label to `Round bound`, add the same bound to Goal, and make
   the budget state consistent across plan, Goal and ledger.
2. Add the conditional `Measurement corrections` table for inherited corrections in the six
   cards, including IMPL-78→105 and IMPL-11→102, using exact independent adjudication refs.
   Other inherited corrections follow the same rule; closed OP-58 is not new implementation scope.
3. Align active plan/context prose with the repaired dirty-card-first contract. Preserve the
   historical diagnosis and historical reports.
4. Check final ownership with `plan_admission`; preserve all requirements, eight BCs, predecessor
   refs and cost 11. Derive ephemeral facts from the package and current open set.
5. Run full `round_close.py package-preflight` and the required lossless check, commit only the
   finalized continuation package, then run stock `round_close.py replay` with its ledger/stages.
   Admission must retain 11 attempts, admit attempt 12 and import no old verification head.
6. Only actual replay admission permits execution of
   `/review-cycle docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531.md` in run mode.
   A refusal is a concrete repair/decision boundary, never permission to continue anyway.

The asystent-2 repository remained read-only throughout this task.

## Existing open toolkit review work

45 open refs; no item was closed by this release. `/open-threads` provides a fresh prioritized
snapshot when this separate backlog is taken up.

- `docs/audits/code-review-report-v13.md#CR-11`
- `docs/audits/code-review-report-v15.md#CR-06`
- `docs/audits/code-review-report-v15.md#CR-07`
- `docs/audits/latest-changes-review-20260816-2146.md#LCR-13`
- `docs/audits/latest-changes-review-20260816-2146.md#LCR-15`
- `docs/audits/latest-changes-review-20260816-2146.md#LCR-17`
- `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13`
- `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`
- `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04`
- `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-01`
- `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02`
- `docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01`
- `docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01`
- `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03`
- `docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01`
- `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01`
- `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02`
- `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23`
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19`
- `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23`
- `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24`
- `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28`
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39`
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-40`
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-41`
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-42`
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43`
- `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`
- `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10`
- `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12`
- `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13`
- `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-01`
- `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02`
- `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745-verify-report-20260908-2020.md#IV-09`
- `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02`
