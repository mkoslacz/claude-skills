# Operator decisions — where the re-measurement of the unattended-start IMPL-2 and IMPL-3 reads live acceptance attempts 2 and 3

**Generated:** 2026-11-27 10:14:27
**Source:** G-333 and G-334 (Mateusz, "D1-A" twice, 2026-11-27); this row only names the integration owner's records
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f17a982e3bafe0599f5f48eda9e5ae13038fd696`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-339 | G-333 re-measures IMPL-2 and IMPL-3 of `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md` on its existing implementation report, which holds only attempt 1's records. Where are the integration owner's records of the later attempts? | Attempt 2 (Codex half, failed at an operator question the untrusted-content rule raised; led to `docs/audits/pragmatic-review-report-v116.md`): `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/guardian-unattended-acceptance-2/acceptance-log.md` (SHA-256 `1240378b9d48180ff6e6ba1fdcfe9e7fb8c7263669f39756a0c2f65540f3dbd9`). Attempt 3 (Codex half at `f17a982e3bafe0599f5f48eda9e5ae13038fd696`, after v116 CR-01/CR-02/CR-03 landed): `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/guardian-unattended-acceptance-3/acceptance-log.md` (SHA-256 `fe622df5290d4e11a6956cab561c3304e0a08a97a8edc1520b01752b4c3e1d87`), its captures, pane/argv/thread records and `readings-after.txt` beside it. Each attempt used a fresh `$A` (C-05) because the earlier `$A` keeps its G-303 trust entries. The Claude half is attempt 1's | the verifier reads these as the integration owner's point-in-time records and re-reads the persistent observables itself (`## Live acceptance` "What the verifier reads itself") | coordinator, under G-333 and G-334 | approved |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md`
- Scope: none
- State: `reviewed`
- Evidence: `f17a982e3bafe0599f5f48eda9e5ae13038fd696`
- Next: `none`
