# Operator findings — the closing-outcome replay refuses fresh owner labels

**Generated:** 2026-10-12T11:31:00
**Source:** Mateusz's decision of 2026-10-12 (D-04, option A, answered in the orchestrating session and recorded in `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md`): repair the closing-outcome replay's owner rule as a standalone toolkit repair with its own guide and protected verification, before the toolkit defect cycle's protected terminal; measured on that cycle's committed closing outcome of root 1, `docs/audits/outcome-review-operator-findings-20261009-1122-toolkit-defect-repair-20261012-1027.md` (commit `c7e8f055`).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix`, branch `codex/agent-routing-binding-20261007`; emission head `591856b0a92c0713c163b2940c3fd6ba1422c2b7` (15.5.0)

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | D-04: resume and the protected terminal owner replay a closing outcome whose owner identities are fresh distinct labels — the convention Claude Workflow outcome launches use — while a reused identity stays refused. | E-01, E-02, E-03 | OP-01 |
| B-02 | D-04: draft preflight refuses, while the report is still editable, a closing outcome whose owner identities that replay refuses. | E-02, E-03 | OP-02 |
| B-03 | Delivery terms: a standalone repair on this branch with its own guide, implementation report and protected verification; focused commits; no push, PR, `version.txt` or `CHANGELOG.md` change; activation stays behind the toolkit defect cycle's protected `SUCCESS`. | E-01 | Binding constraints, not findings |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Decision register entry D-04 and its answer row in `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md` | Mateusz chose option A on 2026-10-12: repair the replay rule (freshness of each owner identity instead of their equality) and add a preflight check, as a standalone, independently verified repair; then the cycle's terminal replays its closing outcomes as committed. | observed | B-01–B-03 |
| E-02 | measurement | `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401-impl-guide-20261012-0423.md --verification docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0950.md --ledger docs/cycle-state/review-cycle-direct-change-20261009-1137-ledger-20261009-1138.md --outcome docs/audits/outcome-review-operator-findings-20261009-1122-toolkit-defect-repair-20261012-1027.md` at `c7e8f055` | Exit 1, `round close blocked: resume/outcome: outcome needs a fresh independent owner`. The committed report's receipt names `no_history_run_id` `a4fb855f041ab143a`, `execution_owner` `outcome:defect-closing-s1-claude` and `verdict_owner` `verdict:defect-closing-s1-claude`; preflight (`round_close.py preflight --role outcome`) and the staged-role gate had admitted the report. | observed | B-01, B-02 |
| E-03 | code | `tools/round_close.py` `_replay_outcome_group` (the owner check after `validate_record_bytes`); `tools/terminal_owner.py` (the terminal owner's state sets all three identities to its own run id); `tests/test_round_close_outcome_resume.py` (`admission()` builds one id for all three); the committed Claude-route outcome reports since 2026-08 (for example `docs/audits/outcome-review-code-review-report-v15-20260827-0740.md`: `execution:a73ff86165693ecbc`, `verdict:a73ff86165693ecbc`) | The replay takes `no_history_run_id` as the owner and refuses unless `execution_owner` and `verdict_owner` both equal it; only Codex-route and terminal-owner records satisfy that, while Claude Workflow outcome launches name distinct labels, so each such closing outcome is unreplayable once committed — and a committed closing report at the head may not be omitted from the replay. Preflight checks no owner freshness. | observed | B-01, B-02 |
| E-04 | measurement | OP-01's `Read how`, run from the repository root at the emission head | `{'fresh_labels': 1, 'verifier_owner': 1}`: a fresh pair of distinct labels is refused exactly like a reused verifier identity. | observed | Expected effects |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-03: the replay's equality rule versus the Claude Workflow outcome launches' distinct labels | The toolkit defect cycle's committed closing outcome of root 1 can never be replayed, so its terminal cannot attest `SUCCESS`. | D-04 option A: the replay requires each identity to be fresh rather than the three to be equal; the native record keeps binding `no_history_run_id` to the run. | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | Requiring each of `no_history_run_id`, `execution_owner` and `verdict_owner` to be unused by the closing verification and by every earlier replayed outcome preserves the independence the equality rule protects, because the validated native record already binds `no_history_run_id` to the launched run. | E-03 | OP-01's reading keeps a reused verifier identity refused (its negative control); the repair's independent verification judges it. | yes | open — judged by the repair's verification |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This worktree and branch at the emission head. | not-triggered |
| G-ACCEPTANCE | E-04 | OP-01 carries an executable reading over the real replay fixture with a negative control; OP-02 names new tests. | not-triggered |
| G-REFERENCE | E-01 | No reference artifact defines the outcomes; `direct-change`. | not-triggered |
| G-INJECTION | E-02, E-03 | Only this repository's own reports and code are read. | not-triggered |
| G-CONFLICT | C-01 | Resolved by the operator's decision. | cleared |
| G-EVIDENCE | E-02–E-04 | Every conclusion rests on code citations and executed readings. | not-triggered |
| G-WEB | — | `skip`: no external fact is needed. | not-triggered |
| G-DECISION | E-01 | The operator chose option A. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Closing-outcome replay | `round_close.py resume --outcome` and the protected terminal owner refuse a closing outcome whose owner identities are fresh distinct labels (E-02, E-03). `_replay_outcome_group` takes `no_history_run_id` as the owner and requires `execution_owner` and `verdict_owner` to equal it, a convention only Codex-route and terminal-owner records follow; Claude Workflow outcome launches have named distinct labels since 2026-08, preflight and the staged-role gate admit such a report, and a committed closing report at the current verification-chain head may not be omitted from the replay. Impact: the toolkit defect cycle's committed closing outcome of root 1 (`docs/audits/outcome-review-operator-findings-20261009-1122-toolkit-defect-repair-20261012-1027.md`, all 38 effects measured achieved) can never be replayed, so the cycle's protected terminal cannot attest `SUCCESS`; every Claude-route closing outcome is exposed the same way. |
| OP-02 | medium | Draft preflight | `round_close.py preflight --role outcome` admits a closing outcome draft whose owner identities the replay refuses (E-02): no reader checks owner freshness while the report is editable, so the defect surfaces only at resume or the terminal, after the report is immutable. Impact: an unreplayable closing report reaches history with no editable repair, as OP-01's measured report did. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-01` | Exit statuses of `round_close.py resume --outcome` over the real replay fixture of `tests/test_round_close_outcome_resume.py`, with the committed outcome's execution and verdict owners rewritten to fresh distinct labels, and (negative control) to the closing verifier's own identity | From the repository root: `python3 -c "import hashlib,tempfile;from pathlib import Path;from tests.test_round_close_outcome_resume import OutcomeResumeFixture as F;q=chr(34);key=lambda k,v:q+k+q+':'+q+v+q;run=lambda ex,ve:(f:=F(Path(tempfile.mkdtemp())),r:=f.root/f.outcome,r.write_text(r.read_text().replace(key('execution_owner','outcome-first'),key('execution_owner',ex)).replace(key('verdict_owner','outcome-first'),key('verdict_owner',ve))),f.commit(),f.accounting['rows'][0]['provenance'][0].__setitem__('sha256',hashlib.sha256(r.read_bytes()).hexdigest()),f.cli()[0])[-1];print({'fresh_labels':run('outcome:first','verdict:first'),'verifier_owner':run('verification','verification')})"` | At emission head `591856b0`: `{'fresh_labels': 1, 'verifier_owner': 1}` (both refused); the target is `{'fresh_labels': 0, 'verifier_owner': 1}`, a reused identity staying refused |
| `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-02` | Result of the 2 new tests OP-02 names | From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close_outcome_resume.ClosingOutcomeOwnerPreflightTests.test_a_closing_draft_reusing_its_verifications_owner_is_refused','tests.test_round_close_outcome_resume.ClosingOutcomeOwnerPreflightTests.test_a_closing_draft_with_fresh_owner_labels_is_admitted']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"` | At emission head `591856b0`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet) |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | In `_replay_outcome_group`, require each of `no_history_run_id`, `execution_owner` and `verdict_owner` to be non-empty and unused by the closing verification's identities and by every earlier replayed outcome, and record all three as used, instead of requiring the three to be equal; keep every other replay check. | OP-01's reading prints `{'fresh_labels': 0, 'verifier_owner': 1}`; the existing outcome-resume tests stay green. | E-02, E-03, A-01 | The verification-chain replay and the terminal owner's own identity convention. |
| OP-02 | Share that freshness reader with `round_close.py preflight --role outcome` when a root is given: a closing outcome draft whose owner identities reuse its named closing verification's, or a committed closing outcome's at that head, is refused by name while editable. | OP-02's two tests pass. | E-02, E-03 | Scoped outcome drafts. |

## Handoff
- Source: `operator decision D-04 of 2026-10-12 (decision register docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md); measured on the toolkit defect cycle's closing outcome c7e8f055`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `591856b0a92c0713c163b2940c3fd6ba1422c2b7`; E-02 and E-04 readings
- Next: `/impl-guide docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md medium`
