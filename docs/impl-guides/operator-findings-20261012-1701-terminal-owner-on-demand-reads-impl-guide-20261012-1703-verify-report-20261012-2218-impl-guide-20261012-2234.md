# Implementation guide — the terminal driver contract states the on-demand read grant, and read-source refuses a repeated binding option

**Toolkit version:** 15.5.0
**Source:** `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md`
**Generated:** 2026-10-12T22:34:00
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan the standalone repair's verification `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md` recommends. At that head the earlier guide's only card, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703.md#IMPL-1`, is verified and closes `docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md#OP-01`; no card is dirty, so no same-guide repair precedes this guide. The verification emitted two target IVs: `IV-01` (medium, the terminal driver references still state the bootstrap-only grant) and `IV-02` (low, `read-source` keeps the last of a repeated binding option). Both clear the `low` filter and both become one card; none is proposed as `rejected`, `discharged` or `landed`, and no operator decision is proposed. They share one agent because the references must describe the grant exactly as the tool enforces it, IV-02's refusal included.

Recurrence (Step 1.7): the subject — the Claude terminal owner's on-demand original reads — was carded once, as `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703.md#IMPL-1` (report `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-impl-report-20261012-2112.md`), and `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md` recorded `verified`: a converged cycle, which clears the count. Attempted cycles since the convergence: 0. Paperwork cycles: 0.

Tier `standard`: no attempt on either finding failed; the change is a contract restatement plus one argument check inside an existing reader.

`references/prototype-delivery-phase-machine.md` sits on the delivery family's mandatory invocation path, so a byte change there moves recorded context figures that only a separate two-pass re-record can ratify. IMPL-1 therefore rewrites its sentences byte-neutrally (55,952 B before and after). `references/full-measurements.md` is on no mandatory path. No narrowing is recorded.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01` | The terminal owner reads `references/` (its `--add-dir`) beside its own `bootstrap_guidance`; `references/prototype-delivery-phase-machine.md` `### Public terminal-owner driver` and `references/full-measurements.md` `**Claude CLI terminal owner**` state its grant and collection rule; IMPL-1, Agent 1 | IV-01 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02` | `tools/context_packet.py read-source`, which the terminal grant admits as `<bound read> --selector *`; IMPL-1, Agent 1 | IV-02 reading | Orchestrator integrator |

## Cards

### IMPL-1: The terminal driver contract states the on-demand read grant, and read-source refuses a repeated binding option

**Source:** `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02`
**Severity/Priority:** medium
**Workstream:** A — Terminal on-demand read contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5062 tests in 1712.5s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `13caa70f3f55c735dd47f13720c6c84d05330e01` (log SHA-256 `d7ba1d07d66c39f6f5afb7462031cef773edc7a9e1a9d0d8e0a664f628d2c30e`). Modules: `tests.test_context_packet` 30.6 s.

#### Context

Since `13caa70f` a Claude terminal owner launches with `protected-dispatch-request-v2`; its argv preapproves the three bootstrap commands plus the launch-bound `context_packet.py read-source` invocation recorded as `read_source_command` (each bound `--source`, and `--selector *`), and collection (`_validate_bootstrap`, `_bound_read_source`) admits exactly those reads, the selector checked against the ID-or-quoted-heading grammar `_SELECTOR`. The Codex transport and retained v1 Claude contexts keep the bootstrap-only grant. `references/prototype-delivery-phase-machine.md` (the Claude paragraph of `### Public terminal-owner driver`) still says "Only those bootstrap commands are preapproved" and that "collection rejects any Bash command outside the exact bootstrap set", and `references/full-measurements.md` still lists the owner's tools as `Read`, `Glob`, `Grep` and its read-only bootstrap commands. The owner can read both through its `--add-dir` on `references/`, so its contract contradicts its own `bootstrap_guidance`. Separately, `read-source` parses `--context`, `--payload-binding`, `--source` and `--selector` with argparse `store`, so a repeated option silently replaces the first: `<bound read> --selector OP-01 --context <other> --payload-binding <other>` opens the other context. Collection refuses such a return and the sandbox bounds what it can read, but the CLI itself does not hold a granted call to its own binding.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01` — `python3 -c 'import pathlib as p; n=lambda f: " ".join(p.Path(f).read_text().split()); d=n("references/prototype-delivery-phase-machine.md"); m=n("references/full-measurements.md"); print({"driver_only_bootstrap_preapproved": "Only those bootstrap commands are preapproved" in d, "driver_rejects_every_non_bootstrap_bash": "rejects any Bash command outside the exact bootstrap set." in d, "measurements_tools_bootstrap_only": "and its read-only bootstrap commands, so it reads" in m})'` (run from the repository root) — proxy: substring presence of the three stale sentences in whitespace-normalised text; negative control: both paths replaced by `references/original-read-on-demand.md` → {'driver_only_bootstrap_preapproved': False, 'driver_rejects_every_non_bootstrap_bash': False, 'measurements_tools_bootstrap_only': False}

Value at emission: {'driver_only_bootstrap_preapproved': True, 'driver_rejects_every_non_bootstrap_bash': True, 'measurements_tools_bootstrap_only': True}

Re-run at this guide's base `b3118a41`: `{'driver_only_bootstrap_preapproved': True, 'driver_rejects_every_non_bootstrap_bash': True, 'measurements_tools_bootstrap_only': True}`.

`docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02` — `python3 -c 'import subprocess, sys; own="/nonexistent/own/context.json"; other="/nonexistent/other/context.json"; r=subprocess.run([sys.executable, "tools/context_packet.py", "read-source", "--context", own, "--payload-binding", "/nonexistent/own/binding.json", "--source", "docs/audits/a.md", "--selector", "OP-01", "--context", other, "--payload-binding", "/nonexistent/other/binding.json"], capture_output=True, text=True); seen=r.stdout + r.stderr; print({"exit": r.returncode, "reads_other_context": "No such file or directory: " + repr(other) in seen, "reads_own_context": "No such file or directory: " + repr(own) in seen})'` (run from the repository root) — proxy: substring match of the reader's own file-not-found refusal naming each context path; negative control: the same invocation without the trailing `--context` and `--payload-binding` → {'exit': 2, 'reads_other_context': False, 'reads_own_context': True}; unreached: {exit}

Value at emission: {'exit': 2, 'reads_other_context': True, 'reads_own_context': False}

Re-run at this guide's base `b3118a41`: `{'exit': 2, 'reads_other_context': True, 'reads_own_context': False}`.

#### What to do

1. In `references/prototype-delivery-phase-machine.md`, the Claude paragraph of `### Public terminal-owner driver`, state the Claude owner's actual grant and collection rule: the three exact bootstrap commands plus the launch-bound `read-source` invocation (a bound `--source`, an optional `--selector` that collection checks against the ID-or-quoted-heading grammar) are preapproved, and collection rejects any other Bash command; the Codex route and retained v1 Claude contexts keep the bootstrap-only grant. Keep the file at exactly 55,952 B and every other sentence unchanged.
2. In `references/full-measurements.md`, `**Claude CLI terminal owner**`, add the launch-bound `read-source` reads of its bound originals to the owner's tools; it still runs no measurement.
3. In `tools/context_packet.py`, make `read-source` refuse a repeated `--context`, `--payload-binding`, `--source` or `--selector` before it opens any file, with exit status 2 like its other refusals.
4. Add tests to `tests/test_context_packet.py`: a trailing `--context` and `--payload-binding` after `--selector` is refused and neither context is opened; a repeated `--source` and a repeated `--selector` are refused; a call naming each option once reads exactly as before.

Before changing a sentence of either reference, search `tests/` for it: phrases there may be pinned byte for byte.

#### Scope
- Files: `references/prototype-delivery-phase-machine.md`, `references/full-measurements.md`, `tools/context_packet.py`, `tests/test_context_packet.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-01's reading of `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md` prints `{'driver_only_bootstrap_preapproved': False, 'driver_rejects_every_non_bootstrap_bash': False, 'measurements_tools_bootstrap_only': False}` at the round's result commit, and both references state the grant and collection rule of step 1, in agreement with `_claude_argv` and `_validate_bootstrap` for the Claude and Codex families.
- [ ] `references/prototype-delivery-phase-machine.md` is 55,952 B at the base and at the round's result commit.
- [ ] IV-02's reading of `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md` prints `{'exit': 2, 'reads_other_context': False, 'reads_own_context': False}` at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `read-source` call naming each option once, with or without `--selector`, behaves exactly as at the base.
- The Codex terminal transport and a retained v1 Claude context still carry no `read_source_command`.

#### Test scenarios
- **Unit:** each repeated binding option is refused before any file opens; restoring argparse `store` makes the trailing-override test read the other context again.
- **Integration:** a terminal launch fixture's recorded `read_source_command` with one `--source` still reads its bound original.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1
- **Agent 1 — Workstream A: Terminal on-demand read contract** — IMPL-1 — files: `references/prototype-delivery-phase-machine.md`, `references/full-measurements.md`, `tools/context_packet.py`, `tests/test_context_packet.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md`
- Scope: `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02`
- State: `planned`
- Evidence: `b3118a41f6efc679b1b37ef6355f4a884b7fcd27`; both readings re-run at that commit reproduce their values at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218-impl-guide-20261012-2234.md`
