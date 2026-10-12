# Implementation guide — the closing-outcome replay requires fresh owner identities, and draft preflight checks them

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md`
**Generated:** 2026-10-12T11:33:00
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

A standalone repair outside any Review Cycle, chosen by the operator as D-04 option A in the toolkit defect cycle's decision register. Both findings clear the `medium` filter and become one card; none is proposed as `rejected`, `discharged` or `landed`. The subject — the owner rule of the closing-outcome replay — was never carded before (attempted cycles: 0), and no cycle has written paperwork about it (paperwork cycles: 0). One card, because OP-02's preflight check must call the very freshness reader OP-01's replay uses, so splitting them would put two agents on one helper. Tier `standard`: no earlier attempt failed and the change is a rule inside two existing readers, not a new shared mechanism.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-01` | `tools/round_close.py resume --outcome` (`_replay_outcome_group`) and the protected terminal owner's reconstruction; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-02` | `tools/round_close.py preflight --role outcome` (`report_preflight.draft_errors` with a root); IMPL-1, Agent 1 | OP-02 reading | Orchestrator integrator |

## Cards

### IMPL-1: The closing-outcome replay requires each owner identity to be fresh, and draft preflight refuses a reused one

**Source:** `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-01`, `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — Closing-outcome owner freshness
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5039 tests in 1715.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6acc48834214a2d08f2fb81a0421b49d91942327` (log SHA-256 `4a14c16746779a810506b0907b24ef582b5540c994410c895d8a1e538c4321ba`). Modules: `tests.test_round_close_outcome_resume` 41.7 s, `tests.test_report_preflight` 68.6 s.

#### Context

`_replay_outcome_group` in `tools/round_close.py` replays each closing outcome after validating its protected admission record. It takes the receipt's `no_history_run_id` as the owner and refuses with `outcome needs a fresh independent owner` unless `execution_owner` and `verdict_owner` both equal it and it is unused. The terminal owner and Codex-route outcomes name one value for all three, but Claude Workflow outcome launches name distinct labels, so a Claude-route closing outcome — the toolkit defect cycle's root-1 report `docs/audits/outcome-review-operator-findings-20261009-1122-toolkit-defect-repair-20261012-1027.md` — can never be replayed once committed; the same function also refuses to omit a committed closing report at the current head, so that cycle's terminal is blocked. `round_close.py preflight --role outcome` checks no owner freshness, so the defect surfaces only after the report is immutable. The cycle's root-2 report `docs/audits/outcome-review-operator-findings-20261008-2231-routing-binding-repair-20261012-1103.md` names one value for all three and replays.

#### Reading at guide time

`docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-01` — From the repository root: `python3 -c "import hashlib,tempfile;from pathlib import Path;from tests.test_round_close_outcome_resume import OutcomeResumeFixture as F;q=chr(34);key=lambda k,v:q+k+q+':'+q+v+q;run=lambda ex,ve:(f:=F(Path(tempfile.mkdtemp())),r:=f.root/f.outcome,r.write_text(r.read_text().replace(key('execution_owner','outcome-first'),key('execution_owner',ex)).replace(key('verdict_owner','outcome-first'),key('verdict_owner',ve))),f.commit(),f.accounting['rows'][0]['provenance'][0].__setitem__('sha256',hashlib.sha256(r.read_bytes()).hexdigest()),f.cli()[0])[-1];print({'fresh_labels':run('outcome:first','verdict:first'),'verifier_owner':run('verification','verification')})"`

Value at emission: At emission head `591856b0`: `{'fresh_labels': 1, 'verifier_owner': 1}` (both refused); the target is `{'fresh_labels': 0, 'verifier_owner': 1}`, a reused identity staying refused

`docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_close_outcome_resume.ClosingOutcomeOwnerPreflightTests.test_a_closing_draft_reusing_its_verifications_owner_is_refused','tests.test_round_close_outcome_resume.ClosingOutcomeOwnerPreflightTests.test_a_closing_draft_with_fresh_owner_labels_is_admitted']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `591856b0`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. In `_replay_outcome_group`, replace the equality requirement with freshness: each of `no_history_run_id`, `execution_owner` and `verdict_owner` must be non-empty and unused — by the closing verification's own identities (its `no_history_run_id`, `execution_owner` and `verdict_owner`) and by every earlier replayed outcome's — and all three are recorded as used once accepted. Keep every other replay check and its refusal text.
2. Put that rule in one reader both callers use, and call it from `round_close.py preflight --role outcome` when a root is given: a closing outcome draft whose identities reuse its named closing verification's, or a committed closing outcome's at that same head, is refused by name while the report is editable.
3. Add the two tests OP-02 names to `tests/test_round_close_outcome_resume.py` (class `ClosingOutcomeOwnerPreflightTests`), and replay tests for fresh distinct labels and for a reused identity in each of the three positions.

Follow the existing owner bookkeeping (`history.used_owners`) and the outcome-resume fixture (`OutcomeResumeFixture.admission`).

#### Scope
- Files: `tools/round_close.py`, `tools/report_preflight.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `{'fresh_labels': 0, 'verifier_owner': 1}` at the round's result commit.
- [ ] OP-02's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A closing outcome reusing the closing verification's `no_history_run_id`, its `execution_owner` or its `verdict_owner` in any of its three identities is refused by the replay with `outcome needs a fresh independent owner`, and so is a second closing outcome reusing an earlier one's identity.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An outcome whose `execution_owner` or `verdict_owner` is empty is refused, never treated as fresh.
- A closing outcome naming one value for all three identities — the terminal owner's and the Codex route's convention — replays exactly as before.

#### Test scenarios
- **Unit:** fresh distinct labels replay (exit 0); the verifier's identity in each of the three positions, and an earlier outcome's identity, are refused; restoring the equality rule makes the fresh-labels case refuse again.
- **Integration:** preflight with a root refuses a closing draft reusing its named verification's owner and admits one with fresh labels.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1
- **Agent 1 — Workstream A: Closing-outcome owner freshness** — IMPL-1 — files: `tools/round_close.py`, `tools/report_preflight.py`, `tests/test_round_close_outcome_resume.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md`
- Scope: `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-01`, `docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md#OP-02`
- State: `planned`
- Evidence: `a6d51ce929a83338fa9b2f4bd6b44c0a3c6ab150`; both readings re-run at that commit reproduce their values at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261012-1130-closing-outcome-owner-replay-impl-guide-20261012-1133.md`
