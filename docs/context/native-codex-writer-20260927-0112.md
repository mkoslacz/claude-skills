# Native Codex writer execution repair

## Delivery boundary

- Requested baseline: `63f7569ac79bfacc32bd68bc901343698e94a881`; the original checkout matched it.
- Implementation: `5c1b809cbd6c7a548cd6992c1f170c737fd96701`.
- Final code, instructions and context-provenance snapshot tested by the full gate: `49db71f94e5fd1ffccd12ab8761c05fb53689ad3`.
- Delivery branch: `codex/native-writer-consistency`, isolated worktree `/Users/botmateusz/workspaces/claude/claude-skills-native-writer`.
- The original checkout and its untracked `docs/learnings/session-learnings-20260926-0855-asystent-remainder-cost.md` were preserved. No installation, symlink change, merge or push was performed. No file, guide, budget, tier or historical report in the Asystent source checkout was changed.

## Reproduction and cause

On the baseline, passing `runtime: codex` and native `arguments` through `round_evidence.read_calls` produced the reported `RoundEvidenceError: Codex calls require the launcher's own recorded argv`. No model was started.

The default Codex registry entry supplied CLI argument parsing and CLI version/catalogue preflight to every writer. The documentation also admitted native children, but the generator was fixed to Claude Workflow and the Codex wave launcher used the app-server transport. These surfaces therefore disagreed before dispatch. Cross-runtime delegation scope was also being applied to native children, conflating executor selection with cost policy.

The repaired flow exposed additional failures within the requested chain. A shared native checkout needed individual producing-commit intervals for disjoint writers, rather than treating the integrated HEAD as every writer's commit. The tier gate rejected an intentional economy/standard-default pair collapse even though the advisory resolver maps both to the same pair. A targeted red reproduction then showed that taking a new native capture after integration could attribute the integrator's bytes to the writer; this new native-path regression justified a retained-capture correction. Previously confirmed redispatch and retained-evidence fixes were otherwise left intact.

## Repair

The existing `wave_driver prepare` now accepts the current host's native capability snapshot. It generates the same brief and writer test scope, resolves the same advisory tier/profile against native accepted values, checks shared-workspace HEAD and ownership, calls the ordinary declaration/budget machinery, and emits exact native arguments for the host tool. Native preparation never calls CLI version or `model/list`. CLI/app-server remains on its own catalogue and launcher path. Missing required models refuse; older model families are never aliases.

`round_evidence bind-native` joins the pre-launch declaration to the parent's recorded `collaboration.spawn_agent` selectors and matching tool return, the child's parent/task identity, native `git.commit_hash` at start, accepted model/effort and terminal turn. The runtime reader revalidates this binding during capture and tier comparison. No child-written statement establishes its model or tier. Desktop-encrypted message bodies are not decrypted or claimed to be byte-verified: readable messages are compared exactly; encrypted bodies retain independent selector and generated task-identity binding.

Native writers use the current shared checkout with disjoint ownership and do not commit or launch descendants. After all writers terminate, the orchestrator commits each captured output verbatim in its own commit, then integration/report/budget changes. Native capture is accepted only while HEAD still equals its declared launch base, before any producing or integration commit. Original captures are retained through integration; collection derives exact parent/commit intervals without reading later integration bytes as writer output. The existing whole-difference and complete-union provenance validator remains unchanged. Combined writer commits refuse. The tier gate permits identical cross-tier pairs only with the runtime adapter's validated calibration, rather than accepting equal declarations alone.

The cost ledger and its limits are unchanged. Capability/evidence/HEAD failures before declaration create no reservation. A dispatched attempt retains its reservation on later refusal. Runtime selection and model/cost policy are now explicitly separate in `review-cycle`, `start-impl` and the shared runtime reference. Detailed native mechanics are loaded from `references/codex-native-writer.md` on demand. Existing context measurements were rederived with the repository tool without increasing ceilings or skill-size targets.

## Evidence and test limits

The native transport in `tests/test_codex_native_flow.py` is a test double. Its nine tests use real temporary Git repositories and the public preparation, binding, capture, collection and admission entry points. They cover economy/standard-default on the native resolver's selected pair, high, the existing standard promotion rule, divergent native/CLI catalogues, missing capabilities, actual-call mismatch, accepted-pair mismatch, missing terminal evidence, bad lineage/start HEAD, resumed children, descendants, combined commits, and reservation preservation. The successful flow reaches the existing protected-record admission with a fresh fake verifier record. It does not claim a real semantic verification or product acceptance pass.

Targeted validation: 410 tests across the native flow, tier honouring, launch preconditions, round evidence, wave driver, Codex wave and native record modules passed before the final metadata/doc refinements; the final nine-test native flow plus ten step-ownership checks passed (19 tests, 10.998 s). The retained-capture reproduction failed before the native HEAD guard and passed with it; the full success case retains writer output across a later integration correction and reaches independent admission. The existing CLI/app-server launch and wave-close tests ran with their established fake daemon, not provider calls.

Historical local logs were read to confirm the actual parent function-call/return and child rollout shapes, including encrypted messages, task identity, `turn_context`, Git start HEAD and `task_complete`. They were not used to fabricate a pre-launch declaration. No actual model, Asystent product test or new review-cycle was run. The required whole-toolkit gate includes the existing Asystent-named history replays: they read pinned history in disposable clones, use fake native transport, and check that the source checkout's HEAD/status remain unchanged. They are toolkit regression tests, not product tests or authorization to continue the live cycle. No external CI result is claimed.

## Final full-gate result

PASS on final implementation commit `49db71f94e5fd1ffccd12ab8761c05fb53689ad3`:
4,074 tests across 75 modules, zero failed modules, suite wall time 775.5 s
(778.036 s including runner completion). All twelve published commands exited 0.
Python 3.14.5 used the installed pinned ruff 0.16.2 and coverage 7.15.4. The inherited
runtime `PYTHONPATH` was retained after clearing it made `markdown_it` unavailable,
as prescribed by the repository's interpreter preflight.

| Coverage scope | Result | Required floor |
|---|---:|---:|
| `references/finding_guard.py` | 94% | 91% |
| `tools/*` | 87% | 83% |
| `references/scratch_workspace.py` | 88% | 83% |
| `references/review-cycle-phase-contract.py` | 88% | 85% |
| `references/learning_report_guard.py` | 98% | 95% |

The lossless check passed (1,221 findings, 1,281 cards, 45 open). Payload, format,
ruff, mypy (32 source files) and shellcheck passed. Existing lifecycle findings were
not marked resolved by this implementation report. This report is the only repository
addition after the successful full gate; its addition receives a lossless check,
without repeating the unchanged source gate.

Executed commands:

```bash
python3 tools/concurrent_test_run.py
python3 -m coverage report --include=references/finding_guard.py --fail-under=91
python3 -m coverage report '--include=tools/*' --fail-under=83
python3 -m coverage report --include=references/scratch_workspace.py --fail-under=83
python3 -m coverage report --include=references/review-cycle-phase-contract.py --fail-under=85
python3 -m coverage report --include=references/learning_report_guard.py --fail-under=95
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
```

Local output: `/tmp/native-writer-final-gate-00.log` through `-11.log` and
`/tmp/native-writer-final-gate-results.json`.

- Suite log SHA-256: `0a330f4e67729c69aca29e33a78475d008baa18994ff35cc757b61e52dee9b67`.
- Result manifest SHA-256: `15ac8dd1697a61e0b69f32335c6d12c24c07da9a58b71264b89c6da44d49afc1`.


The first full-gate attempt on `a3ec394b5d3af3d45f86e5266c9e993512f70a85` ran 4,074 tests in 75 modules. Two tests in the step-ownership module failed because the new helper had no named step; all other gate commands passed. The step row was fixed without changing its byte size. The second full run is justified by that failure and the subsequently reproduced native capture defect. No unchanged green full gate was repeated.

Pre-final targeted evidence is retained locally at `/tmp/native-writer-targeted-final.log`, `/tmp/native-writer-capture-regression.log` and `/tmp/native-writer-final-targeted.log`. The interim 320-test run loaded the step table before its edit and retained those same two failures; the current table's ten checks then passed. These logs are local diagnostics, not model execution records.

## Continuation assessment

With this revision selected as the toolkit, a normal continuation prompt plus the existing cost constraint is sufficient for the supported native Codex surface: the skills determine transport, resolve the remaining tiers, and prepare true native evidence without asking the operator for argv or transport-specific permissions. This statement is supported by the full fake-transport chain and the observed native record format; live model execution was explicitly excluded.

The installed toolkit remains at the original checkout, so it still requires explicit later activation or integration of this branch. A runtime lacking the required model selectors, model/effort pair, parent/child record access or start-HEAD/terminal evidence must refuse with that specific missing capability. Product regressions and the existing Asystent cycle budget remain outside this repair.
