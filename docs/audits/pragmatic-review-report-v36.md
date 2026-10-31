# Pragmatic Review — v36

## Review moment
- **Date:** 2026-10-31 08:39:25
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 9bd875af85f77d742afede8146e0480a6759a8e1 — docs: closing outcome review of round-1 IV-01 (achieved, landed row G-141)
- **Scope:** one defect measured while closing this 16.10.0 cycle. `references/inline-repair.md` (delivered by this cycle's IMPL-1) owes a closing-outcome pass over every inline `landed` row. Those passes for v34, v35 and the round-1 `IV-01` are committed. Afterwards `round_close.py resume` can no longer complete the cycle. Judged under G-48 (`docs/audits/operator-decisions-20261022-1712-pipeline-defect-review-and-wave-2-close.md#G-48`), which prefers removal or narrowing over new machinery.
- **Evidence:** the readings, the proposed diff and a patched copy are under `R36` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v36/`. `R36/fixed` is `9bd875af` carrying `R36/cr01-landed-row-outcome.diff`. This checkout was only read.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.9.0

## Summary

The closing-outcome replay consumes exactly the outcome queue: the original roots, then the effect branches. Before it does, it refuses to run when a committed closing report against the same verification head is left unnamed and that report's source belongs to the cycle's target lineage. The round-1 `IV-01` was a target IV closed by an inline `landed` row, so the closing re-read of that row has a lineage source but no queue entry. Leaving the report unnamed is refused, and naming it crashes the replay with an `IndexError` once the queue is empty. Checking omission against the queued sources instead (2 added lines, 1 removed) keeps every refusal the queue can act on and lets the cycle complete.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `_replay_outcome_group`: the omitted-report refusal tests `Source report` against `{ref.rpartition("#")[0] for ref in machine.terminal_target_lineage}`. The loop below it then takes `machine.outcomes.root_pending[0]` or else `machine.outcomes.effect_pending[0]`. Test home: `tests/test_round_close_outcome_resume.py`. | **The cycle cannot reach `cycle_complete` after the rule this cycle delivered is followed.** `resume` naming the two root outcomes exits 1: `committed closing report omitted from explicit replay: docs/audits/outcome-review-…-verify-report-20261030-1925-20261031-0757.md`. Naming all five committed closing reports raises `IndexError: list index out of range` at `machine.outcomes.effect_pending[0]` (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/resume-3.err`). Every future cycle that repairs a target IV inline hits the same wall at its last step. | **Nothing the queue can consume.** A queued root or effect source with an unnamed committed report is still refused. The existing tests `test_already_committed_achieved_root_cannot_be_omitted` and `test_missing_seventh_original_outcome_cannot_become_success` both name a queued root. A closing report whose source is not queued is evidence the replay never consumes. Before `IMPL-1`, no such report existed against a verification head. | Introduced by `70b80d7e` ("Reconstruct committed EFF branches through ordinary delivery transitions", 2026-10-02), with no recorded reason to prefer the lineage over the queue. At that time every lineage source was a root or an effect source. | **Test omission against the queued sources** (`R36/cr01-landed-row-outcome.diff`: `tools/round_close.py` +2/−1; `tests/test_round_close_outcome_resume.py` +44, added lines only). Replace the lineage set with `set(machine.outcomes.root_pending) \| {item.source_report for item in machine.outcomes.effect_pending}`. The new test commits two closing reports. One has a lineage source that is not queued, and replay passes the omission check, reaching the next phase check. The other has a queued root, and replay is still refused as omitted. At `9bd875af` the first subtest fails. **Rejected:** (a) teaching the queue to hold landed-row sources. That is new phase-machine state, and their reports carry no queue transition. (b) Moving the landed-row passes onto the decision register as their closing report. That cannot apply to reports already committed and immutable, and it would leave the same crash for the next cycle. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v36.md#CR-01` | Exit status and `cycle_complete` of `round_close.py resume` for this cycle, naming its two root closing outcomes | `python3 -c "import json,subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);print('exit',r.returncode,'cycle_complete',json.loads(r.stdout)['cycle_complete'] if r.returncode==0 else None)" python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md --verification docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-verify-report-20261030-2345.md --ledger docs/cycle-state/review-cycle-direct-change-20261030-1410-ledger-20261030-1334.md --outcome docs/audits/outcome-review-operator-findings-20261030-1233-inline-repair-and-opus-high-20261031-0022.md --outcome docs/audits/outcome-review-pragmatic-review-report-v33-20261031-0037.md` — run from the repository root under the published gate's interpreter. It prints the resume exit status and the JSON key `cycle_complete` (`None` on a refusal). positive control: the same command run from `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v36/fixed` → `exit 0 cycle_complete True` | At `9bd875af`: `exit 1 cycle_complete None` (`R36/out/reading-head.txt`). Positive control executed on `R36/fixed`: `exit 0 cycle_complete True` (`R36/out/reading-fixed.txt`). |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The omitted-closing-report refusal itself | One scan of committed outcome reports per replay group | It still stops a queued root or effect from being silently skipped. That is the case its tests pin. | `tests/test_round_close_outcome_resume.py`, `tests/test_terminal_effect_branch.py` |

## Additive recommendations found and dropped

- A new "landed re-read" outcome mode with its own replay. That is new state for evidence nothing consumes.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `9bd875af85f77d742afede8146e0480a6759a8e1`
- Next: the inline repair route, `references/inline-repair.md`, for the running 16.10.0 cycle, after admission under G-64 (`/add-to-cycle docs/audits/pragmatic-review-report-v36.md`). Stage the two files of `R36/cr01-landed-row-outcome.diff` and run `python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root . --commit-index --inline-repair docs/audits/pragmatic-review-report-v36.md#CR-01 --message-file <file>`. Close with an eight-cell `landed` row whose `Value at decision` records this row's `Read how` at `<commit>^` and at `<commit>`.
