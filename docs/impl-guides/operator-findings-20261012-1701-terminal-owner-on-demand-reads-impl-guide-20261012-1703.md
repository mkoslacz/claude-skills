# Implementation guide — the protected terminal owner reads its bound originals on demand

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md`
**Generated:** 2026-10-12T17:03:00
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

A standalone repair outside any Review Cycle, chosen by the operator as D-05 option A in the toolkit defect cycle's decision register. The one finding clears the `medium` filter and becomes one card; nothing is proposed as `rejected`, `discharged` or `landed`. The subject — the terminal owner's dispatch read mode — was never carded before (attempted cycles: 0; paperwork cycles: 0). Tier `standard`: no earlier attempt failed, and the change wires an existing dispatch form into one launcher rather than adding a shared mechanism.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md#OP-01` | `tools/round_close.py terminal` → `terminal_owner.launch` (dispatch schema, payload) and `_claude_argv` (`--allowedTools`); `context_packet.py read-source` as the owner's verified reader; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |

## Cards

### IMPL-1: The protected terminal owner launches with the on-demand original-reading dispatch

**Source:** `docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Terminal owner on-demand reads
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5053 tests in 1846.7s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6c33b593abed6174affb66d3f0ab3d26b8b17070` (log SHA-256 `8c61c23219768e726ad37a15d4c3cd41ee957da597d00b5d9a494a171008f1b0`). Modules: `tests.test_terminal_owner` 614.7 s, `tests.test_terminal_owner_2` 210.5 s, `tests.test_context_packet` 30.5 s.

#### Context

`terminal_owner.launch` builds the owner's protected dispatch with `context_packet.PROTECTED_REQUEST_SCHEMA` (`protected-dispatch-request-v1`), whose protocol requires every bound original read in full, and `_claude_argv` admits only the three bootstrap commands in `--allowedTools`. The toolkit defect cycle's 22 bound originals hold 1,788,064 B; its second terminal owner reached about 969,000 context tokens, the CLI compacted the session, and the collector refused the return as `continued, delegated or substituted Claude native return` although the owner assessed `success`. `context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA` (`protected-dispatch-request-v2`) with `context_packet.py read-source` already gives protected owners verified reads of one bound original or one selected section (`references/original-read-on-demand.md`).

#### Reading at guide time

`docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md#OP-01` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_terminal_owner.TerminalOnDemandDispatchTests.test_the_terminal_dispatch_is_the_on_demand_request','tests.test_terminal_owner.TerminalOnDemandDispatchTests.test_the_claude_owner_may_run_read_source_for_its_bound_originals']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `d2e163d1`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (no such test exists yet)

#### What to do

1. In `terminal_owner.launch`, build the terminal owner's protected dispatch as `protected-dispatch-request-v2`, so its payload carries the original-reading entry instead of the complete-reads requirement; keep the complete ordered `source_paths`, the full protocol and the payload binding.
2. In `_claude_argv`, admit exactly the `context_packet.py read-source` invocation bound to that launch's own context and payload binding — any bound `--source`, an optional `--selector` — beside the three bootstrap commands, and let the native-return checks accept those Bash calls; every other admission and collection rule (bootstrap hashes, clean, HEAD, one session, tool names) stays.
3. Add the two tests OP-01 names to `tests/test_terminal_owner.py` (class `TerminalOnDemandDispatchTests`), plus a refusal test for a `read-source` call naming another context or binding.

Follow the verifier/outcome on-demand path in `tools/context_packet.py` and the existing bootstrap allow-list in `_claude_argv`.

#### Scope
- Files: `tools/terminal_owner.py`, `tests/test_terminal_owner.py`, `tests/test_terminal_owner_2.py`, `tools/context_packet.py`, `tests/test_context_packet.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] A terminal launch context written by `launch` carries `protected-dispatch-request-v2`, and its Claude argv admits `read-source` only for that context's own launch context and payload binding.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `read-source` call naming another launch context or payload binding is not admitted.
- The Codex terminal transport keeps its own dispatch unchanged.

#### Test scenarios
- **Unit:** the launch context's dispatch schema is v2 and the argv admits the bound `read-source` invocation; restoring v1 makes the first test fail.
- **Integration:** a native return whose Bash calls are the bootstrap commands plus bound `read-source` reads passes collection, and one with an unbound `read-source` call is refused.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1
- **Agent 1 — Workstream A: Terminal owner on-demand reads** — IMPL-1 — files: `tools/terminal_owner.py`, `tests/test_terminal_owner.py`, `tests/test_terminal_owner_2.py`, `tools/context_packet.py`, `tests/test_context_packet.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md`
- Scope: `docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md#OP-01`
- State: `planned`
- Evidence: `2e6fcf0e13c127eef03db3f2562a5400f8699346`; the reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703.md`
