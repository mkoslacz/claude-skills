# Implementation guide — B-11 Swift command membership

**Toolkit version:** 16.12.86
**Source:** `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md`
**Generated:** 2026-12-13 02:09:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/b11-impl-guide-20261212-2058-goal.md`
**First guide:** `docs/impl-guides/b11-impl-guide-20261212-2058.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261212-2057.md`
**Acceptance sweep:** none

## Triage notes

The only finding at the low floor is IV-01, a reachable convention issue in Swift probe handling. IMPL-1 covers all three sites. The same goal package has spent two of five rounds and verified all eight original cards. This replan preserves the existing acceptance criteria and K=2 stall bound.

- Round 1 added Swift collection in `tools/probe_runner.py` and tests. `docs/impl-guides/b11-impl-guide-20261212-2058.md#IMPL-7` was partial in `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0020.md` because foreign summaries and lost identities could pass. Shared membership was not attempted.
- Round 2 repaired those checks and verified the same `docs/impl-guides/b11-impl-guide-20261212-2058.md#IMPL-7` in the source report. The new step check introduced a third copy of the runner pair, prompting IV-01. No card attempted this consolidation. That leaves zero unsuccessful attempts on this subject and zero consecutive paperwork rounds.

Planning HEAD is `7ac454268232544ad6cbe7fb680e5e4854df609b`. The round 2 host baseline passed the full suite with zero failures, 11/11 layout comparisons clean and all 11 published quality stages green. The retained `.plumbrule/tmp.noindex/b11/r2host/host/gate.log` has SHA-256 `26f0ac8193a1e56c19e0c5e2e70482131a41397fdcf0a64c5d14d51c8a05446f`. Only the verification report and three cycle records changed since measurement. The latter prevent gate reuse at planning HEAD. Fresh evidence is required for delivery.

B-09 keeps all work in `/Users/botmateusz/workspaces/claude/claude-skills-b11` on `claude/b11-pareto-routing-and-codex-ergonomics-20261212`. Leave `main`, `version.txt` and `CHANGELOG.md` untouched. No install, release, push or tag. Preserve every test and assertion, compare test identities and counts with the baseline and retain zero budget warnings. Orchestration measures 4,321,995 B with 2,005 B remaining under the fixed 4,324,000 B cap. Keep the 48,000 B skill target, 50,000 B hard cap and all family ceilings unchanged.

## Cards

### IMPL-1: Share the Swift command family across validation, prediction and collection

**Source:** `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IV-01`
**Severity/Priority:** low
**Workstream:** A — Swift probe dispatch
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,265 tests across 193 modules, `python3 tools/concurrent_test_run.py`, measured at `6291190e667f34bc165e94ef9acfeb92a02e689d` in 659.2 s, modules: tests.test_probe_runner 26.9s, tests.test_lightweight_contract 27.3s

#### Context

A managed probe passes its JSON command through `parse_spec_bytes` and `command_argv`. The parsed prediction controls failure identity. During execution, `_is_swift_step` selects which steps require terminal XCTest evidence. The three local copies agree today but can drift independently. The card keeps the existing probe and restoration path intact.

#### Reading at guide time

`python3 -c "import ast,pathlib;print(*(str(p)+':'+str(n.lineno) for d in (pathlib.Path('tools/probe_runner.py').parent,'references') for p in sorted(pathlib.Path(d).rglob('*.py')) for n in sorted(ast.walk(ast.parse(p.read_text())),key=lambda a:getattr(a,'lineno',0)) if isinstance(n,ast.Compare) for c in n.comparators if isinstance(c,(ast.Set,ast.List,ast.Tuple)) and all(isinstance(e,ast.Constant) for e in c.elts) and {e.value for e in c.elts}=={'swift','xcrun'}),sep=chr(10))"` — from the toolkit root

`docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IV-01` — Read how: `python3 -c "import ast,pathlib;print(*(str(p)+':'+str(n.lineno) for d in (pathlib.Path('tools/probe_runner.py').parent,'references') for p in sorted(pathlib.Path(d).rglob('*.py')) for n in sorted(ast.walk(ast.parse(p.read_text())),key=lambda a:getattr(a,'lineno',0)) if isinstance(n,ast.Compare) for c in n.comparators if isinstance(c,(ast.Set,ast.List,ast.Tuple)) and all(isinstance(e,ast.Constant) for e in c.elts) and {e.value for e in c.elts}=={'swift','xcrun'}),sep=chr(10))"`

Value at emission: 3 instances: `tools/probe_runner.py:1027`, `tools/probe_runner.py:1632`, `tools/probe_runner.py:1925`; target: 0

At planning HEAD the command exited 0 and printed the same three locations, one per line.

#### What to do

1. In `tools/probe_runner.py`, define one immutable two-name family beside `ALLOWED_COMMAND_NAMES`. Derive the Swift portion of the allowlist from it and use it in `parse_spec_bytes`, `_is_swift_step` and `command_argv`. Preserve the existing basename normalization, empty-step guard, argument checks, refusal text and identity rules.
2. In `tests/test_probe_runner.py`, add a focused regression under `SwiftTestInventoryTests` that detects any one consumer reverting to a private copy even when the names still agree. Exercise the actual lookups with a recording collection, isolating the prediction check from validation. Keep the existing fake-runner integration controls.

Reuse: `rg 'ALLOWED_COMMAND_NAMES|SWIFT_COMMAND_NAMES|_runner_name|_swift_test_reading' tools/probe_runner.py` finds the allowance, normalizer and XCTest reader. There is no shared Swift family yet.

#### Scope

- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,pathlib;print(*(str(p)+':'+str(n.lineno) for d in (pathlib.Path('tools/probe_runner.py').parent,'references') for p in sorted(pathlib.Path(d).rglob('*.py')) for n in sorted(ast.walk(ast.parse(p.read_text())),key=lambda a:getattr(a,'lineno',0)) if isinstance(n,ast.Compare) for c in n.comparators if isinstance(c,(ast.Set,ast.List,ast.Tuple)) and all(isinstance(e,ast.Constant) for e in c.elts) and {e.value for e in c.elts}=={'swift','xcrun'}),sep=chr(10))"` exits 0 with 0 matching locations (only a newline). The named family contains exactly `swift` and `xcrun`, and all three comparisons use it.
- [ ] judgment: Supported shapes: `swift test`, `xcrun swift test` and `xcrun xcodebuild test -scheme Demo` retain their existing argv rules. `swift run`, `xcrun sh`, `xcrun swift build` and `xcrun xcodebuild build` stay refused. Out-of-scope shapes: new command grammars, new XCTest formats and UI orchestration. Positive and negative fixtures retain the existing terminal passed/failed cases with optional duration, disk and virtual declarations, and rejection of build-only or foreign summaries.
- [ ] judgment: `python3 -m unittest tests.test_probe_runner` passes. A private copy at any one of the three sites fails the regression. Managed probes still require the predicted baseline identity, preserve the full case set, identify only the expected failure and restore original bytes on match and refusal. Non-Swift runners retain their own readers.
- [ ] judgment: The integration owner confirms the published local block, including the `tests.test_lightweight_contract` path sweep, passes with no dropped tests. `python3 tools/context_budget_rerecord.py check` passes and `python3 tools/skill_payload_budget.py` reports zero warnings under the unchanged limits.

#### Edge cases

- An empty argv never selects the Swift reader. A Python test summary alone cannot establish Swift collection.
- Two classes with the same method remain distinct. Replacing case B with C at equal count still refuses the probe.

#### Test scenarios

- **Unit:** In `tests/test_probe_runner.py`, cover both names across the three lookups. Each must consult the shared family even if another lookup succeeds first. The valid test forms pass and each unsupported subcommand above returns a refusal with no executable argv.
- **Integration:** Agent 1 runs the existing contained Swift fixture through `tools/probe_runner.py`. With A predicted, baseline AB followed by failing A and passing B matches. AB → AC, BC → AB, a smaller collection or an unrelated failure refuses. Every run restores the source.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Use `references/runtime-execution.md` for the writer and workspace. Standard covers the verification code and its discriminating regression. One implementation attempt and fresh independent verification consume round 3. Planning and the single wave add no separate round.

### Guide execution wave 1 (sequential)

- **Agent 1 — Workstream A: Swift probe dispatch** — IMPL-1 — files: `tools/probe_runner.py`, `tests/test_probe_runner.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b11` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Agent 1 owns both files and their integration scenario. Use `PATH="$HOME/.claude/skills-runtime/bin:$PATH"`, `PLUMBRULE_PYTHON="$HOME/.claude/skills-runtime/bin/python3"` and `TMPDIR=/tmp`. Keep writer checkouts under `.plumbrule/tmp.noindex/waves/`. Preserve dirty or unmerged work and remove clean merged checkouts after refreshed retained-clean capture.

The integration owner collects the writer evidence and records the exact class sweep, its exit status and the change from three sites to the target of zero in the implementation report. Apply the full local gate from `CLAUDE.md` and the lane rules in `references/gate-depth.md`. Before independent verification, snapshot the exact post-report and stages HEAD, run the published host gates through `round_evidence.py gate-run`, bind the record and log with `protected_gate_evidence.py` and attach the descriptor to admission. Repeat on HEAD movement.

## Handoff

- Source: `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md`
- Scope: `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IV-01`
- State: `planned`
- Evidence: `uncommitted` at planning base `7ac454268232544ad6cbe7fb680e5e4854df609b`. The source sweep reproduced three sites.
- Next: `/start-impl docs/impl-guides/b11-swift-impl-guide-20261213-0209.md`
