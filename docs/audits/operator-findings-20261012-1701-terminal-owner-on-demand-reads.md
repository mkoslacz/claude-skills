# Operator findings — the protected terminal owner cannot read a long cycle within one session

**Generated:** 2026-10-12T17:01:00
**Source:** Mateusz's decision of 2026-10-12 (D-05, option A, answered in the orchestrating session and recorded in `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md`): launch the protected terminal owner with the on-demand original-reading dispatch as a standalone toolkit repair with its own guide and protected verification, then relaunch the toolkit defect cycle's terminal; measured on that cycle's second terminal launch (context `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-defect-cycle-20261009/terminal/terminal-2-context.json`).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix`, branch `codex/agent-routing-binding-20261007`; emission head `d2e163d1c2219ed0424fc90fd1f897bdbda4084f` (15.5.0)

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | D-05: the protected terminal owner reads bound originals on demand (`protected-dispatch-request-v2`), so a long cycle's terminal fits one native session, while every other admission and collection rule stays. | E-01, E-02, E-03 | OP-01 |
| B-02 | Delivery terms: a standalone repair on this branch with its own guide, implementation report and protected verification; focused commits; no push, PR, `version.txt` or `CHANGELOG.md` change; activation stays behind the toolkit defect cycle's protected `SUCCESS`. | E-01 | Binding constraints, not findings |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Decision register entry D-05 and its answer row in `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md` | Mateusz chose option A on 2026-10-12: a standalone, independently verified repair that launches the terminal owner with `protected-dispatch-request-v2`, then a fresh terminal. | observed | B-01, B-02 |
| E-02 | measurement | `python3 tools/round_close.py terminal --context /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-defect-cycle-20261009/terminal/terminal-2-context.json --timeout 5400` at `abb8c185`, and the owner's native record (session `028f30b6-6639-40b5-aa67-5c3f6dea802d`) | Exit 1, `terminal owner: continued, delegated or substituted Claude native return`. The 22 bound originals hold 1,788,064 B; the owner's context reached about 969,000 tokens and the CLI compacted it (its second user text, `This session is being continued from a previous conversation…`, at row 628 of 806); its final return was a `review-cycle-terminal-result-v1` with `state: success`, which the single-session rule refused. | observed | B-01 |
| E-03 | code | `tools/terminal_owner.py` `launch` (the dispatch `schema` is `context_packet.PROTECTED_REQUEST_SCHEMA`, v1) and `_claude_argv` (`--allowedTools` admits only the three bootstrap commands); `tools/context_packet.py` (`PROTECTED_ON_DEMAND_REQUEST_SCHEMA` = `protected-dispatch-request-v2`, `read-source`); `references/original-read-on-demand.md` | The toolkit already defines verified original reads on demand for protected owners, but the terminal owner is hard-coded to v1, whose protocol requires every bound original read in full, and its Claude launch could not run `read-source` anyway. | observed | B-01 |
| E-04 | measurement | OP-01's `Read how`, run from the repository root at the emission head | Both named tests are absent: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}`. | observed | Expected effects |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-02, E-03: v1 complete reads versus one native session's context | No Claude-route Review Cycle longer than a few rounds can reach a protected terminal attestation. | D-05 option A: the terminal owner launches with the on-demand dispatch. | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | With on-demand reads the owner can still check the complete target proof and terminal conditions, because the bootstrap already verifies every bound original's digest at the clean expected base and `read-source` re-verifies whole-file identity before each read. | E-03 | `references/original-read-on-demand.md` keeps every terminal condition with the reader; the repair's independent verification judges it, and the relaunched terminal measures it. | yes | open — judged by the repair's verification |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This worktree and branch at the emission head. | not-triggered |
| G-ACCEPTANCE | E-04 | OP-01 names new tests; the cycle's relaunched terminal is the end-to-end acceptance. | not-triggered |
| G-REFERENCE | E-01 | No reference artifact defines the outcomes; `direct-change`. | not-triggered |
| G-INJECTION | E-02 | The owner's returned text is read as data. | not-triggered |
| G-CONFLICT | C-01 | Resolved by the operator's decision. | cleared |
| G-EVIDENCE | E-02–E-04 | Every conclusion rests on code citations and executed readings. | not-triggered |
| G-WEB | — | `skip`: no external fact is needed. | not-triggered |
| G-DECISION | E-01 | The operator chose option A. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Protected terminal owner | `round_close.py terminal` always launches its owner with `protected-dispatch-request-v1`, whose protocol requires every bound original read in full, and its Claude launch admits only the three bootstrap commands (E-03). A Review Cycle's bound originals grow with every round — the toolkit defect cycle's 22 hold 1,788,064 B — so a native Claude owner's context overflows, the CLI compacts the session, and the collector refuses the return as `continued, delegated or substituted Claude native return` even when the owner assessed `success` (E-02). The toolkit already defines `protected-dispatch-request-v2` with verified `context_packet.py read-source` reads for exactly this; the terminal does not use it. Impact: no Claude-route Review Cycle longer than a few rounds can reach a protected terminal attestation, so its activation stays blocked. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md#OP-01` | Result of the 2 new tests OP-01 names | From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_terminal_owner.TerminalOnDemandDispatchTests.test_the_terminal_dispatch_is_the_on_demand_request','tests.test_terminal_owner.TerminalOnDemandDispatchTests.test_the_claude_owner_may_run_read_source_for_its_bound_originals']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"` | At emission head `d2e163d1`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet) |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Launch the terminal owner with `protected-dispatch-request-v2`, and admit exactly the `context_packet.py read-source` invocation bound to that launch's own context and payload binding (any bound `--source`, optional `--selector`) in its Claude `--allowedTools`, keeping the bootstrap, clean, HEAD, single-session, tool-name and every other admission and collection rule. | OP-01's tests pass; the toolkit defect cycle's relaunched terminal returns within one session. | E-02, E-03, A-01 | The Codex terminal transport; verifier and outcome dispatches. |

## Handoff
- Source: `operator decision D-05 of 2026-10-12 (decision register docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md); measured on the toolkit defect cycle's second terminal launch`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `d2e163d1c2219ed0424fc90fd1f897bdbda4084f`; E-02 and E-04 readings
- Next: `/impl-guide docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md medium`
