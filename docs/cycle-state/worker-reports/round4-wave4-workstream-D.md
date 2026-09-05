*plumbrule v12.0.1*

# Workstream report — round 4, wave 4, Workstream D

Returned verbatim by the delegated Codex runtime (standalone codex-cli 0.153.4, **gpt-5.6-sol at ultra** — the contract's own resolution for `high` on a seven-model account, `D-09`), run as a daemon-hosted thread through `tools/codex_thread.py` (thread `01a071ba-12a4-73b2-b2c4-25b4e004ef59`, `turn/completed` after 2121.5 s, 22,617,952 tokens of which 22,081,664 cached input and 73,522 output). Every figure is a claim the orchestrator re-measured: both readings re-run on the writer's bytes return the card's predicted values, the three reader functions return `[]`, and the context-budget `check` exit 1 it reports is the designed hand-off to the integration commit, which re-records the equalities with `tools/context_budget_rerecord.py apply`.

```text
Workstream D: the contract — complete
Base: 28649dce2299910c3d5c157cbbb20517e97ae0e5
Commit: not committed — orchestrator integrates

IMPL-6: OK
  Root cause/Fix: mandatory-path rules lacked synchronized prose/readers; added the two-commit, admission, launch, closeout, gate-subject, and report-field contracts with load-bearing tests | where a draft disagreed with delivered code: capture-backed admission covers every receipt-backed row; the daemon client supports two sandboxes and uses `thread/read`; the account exposes seven models
  DoD: 8/9 — whole-tree verdict remains integration-owned | Tests: 7 new | Files: references/runtime-execution.md, references/worker-execution-protocol.md, references/review-lifecycle.md, start-impl/SKILL.md, impl-verify/SKILL.md, impl-guide/SKILL.md, tests/test_runtime_execution_contract.py, tests/test_lightweight_contract.py
  Readings re-run: IMPL-2 {'files_saying_stage_by_exact_path': 2, 'files_forbidding_a_commit_while_foreign_work_is_staged': 3, 'control_all_three_files_were_read': True} | IMPL-3 {'codex_installs_on_this_host': 2, 'grants_pinning_an_absolute_binary': 2, 'section_names_which_binary_to_launch': True, 'control_the_section_pins_a_sandbox': True}
  context_budget_rerecord check: exit 1 — expected
    review.measured_max_bytes: recorded 155180, live 161265
    delivery.measured_max_bytes: recorded 186016, live 194508
    experience.measured_max_bytes: recorded 136015, live 136339
    memory.measured_max_bytes: recorded 91656, live 91980
    review: receipt does not equal live maximum
    delivery: receipt does not equal live maximum
    experience: receipt does not equal live maximum
    memory: receipt does not equal live maximum
    mandated_delivery_round.mandatory_path_bytes: recorded 659868, live 688063. Re-measure with mandated_delivery_round() and record the new figure
    mandated_delivery_round.distinct_bytes: recorded 322904, live 332844. Re-measure with mandated_delivery_round() and record the new figure

Summary: 1 implemented, 0 failed | Tests: +7 new
Gates: unittest final exit 0 — 311 tests (initial exit 1, two reader collisions repaired); skill_payload_budget exit 0 — start-impl 43,194 B; ruff format final exit 0 — 207 files (initial exit 1, formatting repaired); ruff check exit 0; mypy exit 0 — 22 files; context-budget check exit 1 as expected / whole-tree run, re-record apply, wave gate, commit, and independent verification left to integration
Changed paths: impl-guide/SKILL.md, impl-verify/SKILL.md, references/review-lifecycle.md, references/runtime-execution.md, references/worker-execution-protocol.md, start-impl/SKILL.md, tests/test_lightweight_contract.py, tests/test_runtime_execution_contract.py
Terminal state: complete
Workspace closeout: dirty by design — exactly 8 owned modified paths, no unowned changes; HEAD remains the expected base
Deviations: Draft B’s “is not a resolution” wording was changed to avoid shadowing an existing uniqueness-pinned reader; its moved absolute offset measurement was re-recorded. Local memory reads succeeded, but `openclaw_memory` required approval under a never-approval policy. The required session-note write failed exactly with `patch rejected: writing outside of the project; rejected by user approval settings`.
Blocked: none for IMPL-6
```
