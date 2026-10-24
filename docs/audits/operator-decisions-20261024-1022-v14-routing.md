# Operator decisions — 16.7.0 cycle: routing pragmatic review v14 into this release

**Generated:** 2026-10-24 10:22:00
**Source:** Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; his request this cycle serves as root 2 (`docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`): evidence a cycle still needs is never destroyed; standing instruction "nie pytaj tylko działaj"; `docs/audits/pragmatic-review-report-v14.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head after the v14 report commit

## Context

After the first guide's last wave closed green at `2f08c8cc`, a second `close-round 2 attempt1-wave2-repair1` at a moved head failed at `collect` and deleted that run's valid `collect.json`; the coordinator regenerated it with `tools/round_evidence.py collect` from the run's original captures. Pragmatic review v14 confirmed both behaviours: a failed rerun deletes the run's valid collection (CR-01), and a rerun after later runs landed re-captures at live HEAD, so their commits read as this wave's integration bytes (CR-02). Both live in `tools/wave_driver.py`, a card file of wave 2's Agent 2, whose wave already spent its one internal redispatch (G-82); neither defect is in IMPL-5, IMPL-6 or IMPL-7's code. The protected verification has not launched, so G-64's cut-off admits both.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-86 | How do pragmatic review v14's findings enter 16.7.0? | by one integration-owner commit before the implementation report, closed `landed` at that commit | v14's combined patch (`tools/wave_driver.py`, `tests/test_wave_driver.py`) is committed by the integration owner through `lifecycle_gate_dispatch.py --commit-index` before the first guide's implementation report, which records it under deviations; `wave_driver.py launch-verify` names both paths with `--integration-path` and `--integration-repair`. `docs/audits/pragmatic-review-report-v14.md#CR-01` and `#CR-02` each close by a `landed` row whose reading is v14's own `Read how` at that commit. | Mateusz (cycle rule quoted above; standing instruction) | approved |
| G-87 | v14 CR-01 reverses one clause of the approved resolution of `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-03` ("a stale target is removed before each attempt and stays absent on refusal"). Is that reversal approved? | yes | A close publishes its collection only after a successful collect (temporary file, then `os.replace`), so the 0-byte artifact OP-03 measured stays impossible, and a refused attempt leaves the run's earlier valid collection in place. The removed clause had no measured failure of its own, and this cycle measured it destroying evidence the cycle still needed. No other part of OP-03's resolution changes. | Mateusz (root 2's request; standing instruction) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-86 routes v14's two findings into this cycle's delivery and G-87 approves the reversal one of them carries
- State: `reviewed`
- Evidence: `docs/audits/pragmatic-review-report-v14.md`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v14/`
- Next: `lifecycle_gate_dispatch.py --commit-index` for v14's combined patch, then the implementation report
