# Operator decisions — 16.12.0: IMPL-2's scope answer, and pragmatic review v47 repaired inline

**Generated:** 2026-11-03 13:25:00
**Source:** Mateusz's answer in this session's chat, 2026-11-03 ~13:20 CET, to the first guide's IMPL-2 `**Decision needed:**` (asked through the session's question tool; he chose "B — adopcja ścieżek (Recommended)"); `docs/audits/pragmatic-review-report-v47.md` (`CR-01`, admitted by `docs/audits/operator-decisions-20261103-1216-v47-admission.md#G-156`) under the inline repair rule `references/inline-repair.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `fd252c80476e80d94b395be3cd7a3011ddda184d`

## Context

The cycle package is committed at `9abb961b` (`docs/impl-guides/review-cycle-delivery-20261103-1155.md`, first guide `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md`). Its IMPL-2 asks whether `capture --unadmitted` refuses every path outside the named cards' `#### Scope` as B-03 is written (A), or whether the act may name extra paths, each with a reason, which the capture admits and `collect` adopts through its existing `--integration-path`/`--integration-repair` adoption (B). The planning reading over the consumer branch `claude/nop-figma-parity-20261102` found that the per-card commits of 9 of the 10 cards `IMPL-05`..`IMPL-14` add unit tests under `app/test/` that their card Scope does not declare.

The v47 fix is one token of `brain-memory/setup/doctor.sh` line 5 (`pwd` becomes `pwd -P`, +1/−1) plus one regression test in `tests/test_brain_memory_contract.py` (+51 lines, nothing removed). The orchestrator committed it through `lifecycle_gate_dispatch.py --commit-index --inline-repair` after the package and before the first wave's `prepare`; the targeted gate ran `199 tests in 68.0s across 2 modules (0 failed)`. In a disposable clone at the fix commit with line 5 restored, the new test fails (`FAILED (failures=1)` on `FAIL sesja 2026-09-10-1200-codex-installed.md: provenance repository-not-git: change:repo:claude-skills@fd252c80476e80d94b395be3cd7a3011ddda184d:brain-memory/setup/doctor.sh`).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-157 | IMPL-2: does `capture --unadmitted` refuse every path outside the named cards' `#### Scope` (A), or may the act name extra paths, each with a reason, adopted like `collect`'s integration adoption (B)? | B | An optional act cell `Adopted paths` lists `path=reason` entries separated by `; `, each reason nonempty. The capture admits exactly those paths beyond the Scope union, records them as `adopted_paths` in its `unadmitted_writer` block and prints the matching `collect --integration-path <path> --integration-repair <path>=<reason>` flags. A path neither in the Scope union nor adopted still refuses `UNADMITTED_WRITER_SCOPE`; a protected owner's evidence path is never adoptable and refuses `UNADMITTED_WRITER_ROLE`. The verifier re-measures adopted bytes like every other byte of the card. Handed to Agent 1 through `wave_driver.py prepare --decisions` | Mateusz | approved |
| G-158 | Route for v47 `CR-01` | repaired inline under G-156 and closed `landed` | The one fix commit below and the `landed` row; this cycle's closing outcome re-reads it | Mateusz (relayed "tak"; standing instruction G-64; admission `docs/audits/operator-decisions-20261103-1216-v47-admission.md#G-156`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v47.md#CR-01` | landed | Mateusz (relayed "tak"; standing instruction G-64; admission `docs/audits/operator-decisions-20261103-1216-v47-admission.md#G-156`) | landed (G-158): `tests.test_brain_memory_contract.SessionQualityBehaviourTests.test_doctor_through_an_installed_skill_symlink_reads_the_toolkit_repository` pins that `doctor.sh --session-quality` run through a symlinked `skills/brain-memory` reads a `repo:claude-skills` provenance ref against the checkout; restoring line 5's logical `pwd` fails it | `doctor.sh` reports `repository-not-git` again through an installed symlink | `fd252c80476e80d94b395be3cd7a3011ddda184d` | `python3 -m unittest tests.test_brain_memory_contract.SessionQualityBehaviourTests.test_doctor_through_an_installed_skill_symlink_reads_the_toolkit_repository` — from the repository root; revert probe: line 5's `pwd` restored at `fd252c80476e80d94b395be3cd7a3011ddda184d` → `FAILED (failures=1)` | `FAILED (errors=1)`, exit 1 at `9abb961b` (test absent); `OK`, exit 0 at `fd252c80476e80d94b395be3cd7a3011ddda184d` (2026-11-03) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v47.md`
- Scope: `docs/audits/pragmatic-review-report-v47.md#CR-01`
- State: `reviewed`
- Evidence: `fd252c80476e80d94b395be3cd7a3011ddda184d`; `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v47/`
- Next: `wave_driver.py prepare` of wave 1 (`c23-w1`) with G-157 handed to IMPL-2; the closing outcome re-reads this row
