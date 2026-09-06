*plumbrule v12.0.1*

# Workstream report — round 7, wave 3, Agent 1, Workstream G

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_1ecdccea-167`, agent `a113fe16b79f8ab15`, declared `claude-opus-5`/`xhigh` for tier `high`), one worktree each; its bytes are the producing commit `b1a5687`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream G: socket fixtures and the DoD rule — complete
Base: ad535d725f7b1cf7d554490ba93410717676c511 observed; clean tree, HEAD an ancestor of the expected base, so `git merge --ff-only 7bb98b8fef9850274b7c71f9298f2d755b786a7f` per the recovery contract → HEAD now `7bb98b8fef9850274b7c71f9298f2d755b786a7f`. Protocol digest recomputed from the resolved toolkit before and after recovery: `c3f0a88fd40ee35dc413f742d1d6c8e6d9bee976848da285d67d7832991214fd`, matches.
Commit: not committed — orchestrator integrates

IMPL-4: OK
  Root cause/Fix: the client derived its socket from `CODEX_HOME` with no override, so every fixture had to find a *resolved* path under 104 B and none exists on this host — `tools/codex_thread.py` now takes `--socket`/`CODEX_APP_SERVER_SOCKET` read before the derivation and passed to `connect` as given, and both fixtures `chdir` into a default-temp-root directory and bind the one-byte relative name `s`.
  Reading re-run: `{'impl_guide_names_the_socket_fixture_rule': True, 'scratch_workspace_documents_sun_path_under_the_contained_root': True, 'control_impl_guide_read': True}`
  DoD: 6/8 | Tests: 10 new | Files: `tools/codex_thread.py`, `tests/test_codex_thread.py`, `tests/test_codex_wave.py`, `impl-guide/SKILL.md`, `references/scratch_workspace.py`, `tests/test_skill_behaviour.py`, `tests/test_scratch_workspace_contract.py`
IMPL-14: OK
  Root cause/Fix: nothing forbade a DoD bullet pinning a count over a population later rounds move — one sentence in `impl-guide/SKILL.md` Step 3 plus `DoDBulletScopeTests`, whose reader classifies a bullet by the card's *own* reading (a `len`/`sum` over a comprehension, glob or shelled-out enumeration is a population; a count over one named artifact's text is not).
  Reading re-run: `{'impl_guide_forbids_a_dod_bullet_pinning_a_repository_global_count': True, 'reader_class_exists': True, 'control_files_read': True}`
  DoD: 6/7 | Tests: 6 new | Files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`

Gates:
- `python3 -m unittest tests.test_codex_thread tests.test_codex_wave tests.test_skill_behaviour tests.test_scratch_workspace_contract` — exit 1 — `Ran 383 tests in 159.779s` / `FAILED (failures=1)`. The single failure is `ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`: `mandatory_path_bytes: recorded 698847, live 699522` and `distinct_bytes: recorded 338036, live 338711`, both exactly +675 B — `impl-guide/SKILL.md` grew 39,150 → 39,825 B. This is the integrator's context-budget re-record; see Deviations.
- `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour` — exit 1 — `Ran 377 tests in 18.559s` / `FAILED (failures=1)` — the same one failure, nothing else.
- `python3 -m unittest tests.test_falsifiable_card_contract.DoDBulletScopeTests` — exit 0 — `Ran 6 tests in 0.012s` / `OK`.
- `python3 -m ruff format --check .` — exit 0 — `209 files already formatted`.
- `python3 -m ruff check .` — exit 0 — `All checks passed!`.
- `python3 -m mypy` — exit 0 — `Success: no issues found in 23 source files`.
- `python3 tools/skill_payload_budget.py` — exit 0 — `impl-guide 39825 B ok`; largest `design-prototype (43942 B)`, target 43,900 B.

Other measurements (run to bound the blast radius, not required gates):
- `tests.test_binding_behaviour_claim_contract tests.test_launch_preconditions tests.test_managed_probe_entrypoint_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch tests.test_lightweight_contract tests.test_suite_entrypoint_contract tests.test_probe_runner tests.test_runtime_execution_contract` — exit 0 — `Ran 679 tests in 206.143s` / `OK`.
- `tests.test_gate_reader_scope_contract` — exit 1, 31 defects, **all 31 naming `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`**, a committed guide untouched here. `tests.test_report_content_contract` — exit 1, 11 failures, every one naming a committed `docs/` report. Both are the standing reds `CLAUDE.md` records; neither names a file this workstream changed, and no `docs/` path moved.
- No family maximum moved: `delivery` is still `start-impl` at 197,063 B (`impl-guide` 179,204 B), and all five families still match their recorded `measured_max_skill`/`measured_max_bytes`.
- Managed probe (DoD 4), owner `worker:impl4-socket-fixture`, ref `7bb98b8…`, `--overlay-from-diff HEAD`, limits 2 / 4,000,000,000 / 2,000,000,000: admitted `true`, estimate 36,376,576 B vs 35,667,968 B actual, free 8,472,539,136 → 8,436,555,776 B, live owners `[]` → `[worker:impl4-socket-fixture]`, **`baseline: []`** with `baseline_ran: "1"` and no `temp-root-contained:` refusal, `verdict: match`, `observed_discrimination: true`, `restore_verified: true`; owner closeout `clean: true, path_absent: true, lease_absent: true`; `scratch_workspace.py audit --assert-clean` afterwards: 0 managed paths, 0 bytes, `violations: []`.
- IV readings at the final tree: `…-2320.md#IV-02` — the wave test ends `Ran 1 test in 0.885s` / `OK` under a 203-byte `TMPDIR` (recorded value was `AF_UNIX path too long` / `FAILED (errors=1)`); `…-0342.md#IV-01` first reading — `... ok` / `OK`. Both socket modules together under that root: `Ran 35 tests in 15.755s` / `OK`, no skips.
- DoD 3 greps: `grep -n "Path.home()" …` and `grep -n "/tmp" …` over both modules each print nothing (exit 1).
- In-situ check of the new reader against the real committed guides (evidence only — the reader ships prospective and sweeps no committed guide): it flags exactly `codex_grants at 2` in `…-2155.md#IMPL-1` and `blocked_on_writer_owners at 9` in `…-2300.md#IMPL-1`, plus a third instance of the same class nobody had named — `files_naming_the_whole_tree_run_as_deciding at 2` in `…-2155.md#IMPL-2` — and flags **nothing** in this round's own guide, including `IMPL-10`, whose reading counts a glob but whose DoD pins no integer for it.

Changed paths: `impl-guide/SKILL.md`, `references/scratch_workspace.py`, `tests/test_codex_thread.py`, `tests/test_codex_wave.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_skill_behaviour.py`, `tools/codex_thread.py`
Terminal state: complete
Workspace closeout:
```
 M impl-guide/SKILL.md
 M references/scratch_workspace.py
 M tests/test_codex_thread.py
 M tests/test_codex_wave.py
 M tests/test_falsifiable_card_contract.py
 M tests/test_scratch_workspace_contract.py
 M tests/test_skill_behaviour.py
 M tools/codex_thread.py
```
Deviations:
1. **Both unittest gates exit 1 on one failure this workstream cannot fix inside its boundary.** `mandated_delivery_round` is a byte-exact equality over the delivery chain's mandatory-path total, and `impl-guide/SKILL.md` is in that chain, so the card's own +675 B moves it. The remedy is `python3 tools/context_budget_rerecord.py apply` — whose outputs are `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`, two of them outside this agent's owned files — and the guide's Integration step and this brief both assign the re-record to the integration writer. `context_budget_rerecord.py check` reports exactly those two figures and nothing else. Not run here.
2. **IMPL-4 DoD bullet 2's second `…-0342.md#IV-01` reading was not executed.** It sets `HOME` to the long root; this worker's harness refuses any command that sets `HOME` ("injecting git configuration whose effect on where git writes can't be verified"), twice, with and without a pipe. I did not route around the refusal. Equivalent evidence recorded instead: an AST sweep of both modules finds **zero** calls to `home`/`expanduser`/`expandvars` and no `~`-prefixed or `HOME` literal other than `CODEX_HOME`, which the fixture sets to its own temporary root — so no value of `HOME` can reach either module's outcome. The recorded `skipped` that reading expected is gone because the code path producing it is gone. A verifier on an unrestricted harness should execute the cell as written.
3. **The card asks the profile docstring to record a "46-byte suffix"; measured here it is 43 B** (`/app-server-control/app-server-control.sock`). The resolved total the card also names, 111 B, reproduces exactly, as does the contained-root figure (probe worktree 194 B, `.scratch-child-tmp` 213 B, derived socket ≈268 B — the card said "~190 B"). The docstring records what I measured, not the card's figure, and the reader in `tests/test_scratch_workspace_contract.py` pins the measured values.
4. **`WaveServer.__init__` lost its `directory` parameter.** It existed only to build the absolute socket path; with a relative bind it had no remaining use, and leaving an unused argument is worse than updating the two call sites. `IMPL-8` extends this module one wave later against this text.
5. **Two argv-equality assertions in `tests/test_codex_thread.py` now expect a trailing `--socket s`.** The fixture supplies the override through the environment, and the card requires the override "recorded in the launch context like every other coordinate" — so `socket_argv` writes it back exactly as `probe_argv` does for the resolved pair. With no override present the recorded argv and the `CODEX_HOME` derivation are byte-identical to before, pinned by the new `SocketOverrideTests`.
6. **An ephemeral probe spec was created and removed.** `.verify-probe-specs/impl4-wave-socket.json` was needed because `--spec` must be target-repository-relative; it was deleted after the probe, and the closeout above shows the tree carrying only owned files.
Blocked: No card blocker
```
