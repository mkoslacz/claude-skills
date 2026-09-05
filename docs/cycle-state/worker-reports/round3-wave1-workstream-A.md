*plumbrule v12.0.1*

# Workstream report — round 3, wave 1, Workstream A

Returned verbatim by the **delegated Codex runtime** (`gpt-6-astra`, effort `xhigh`, `codex exec --cd . --sandbox workspace-write`). Every figure here is a **claim** the orchestrator re-measured before it entered any lifecycle artifact.

Workstream A: round evidence — complete within worker scope  
Base: `3913a6c3002cd8bf407b84dea63979313c20c2b8`  
Commit: not committed — orchestrator integrates

IMPL-1: OK  
Root cause/Fix: Added `round_evidence.py` to generate declarations, capture writer output, resolve producing commits, and generate manifest/terminal receipts including the integration writer. Round 2 passes provenance with both writers and refuses the omitted integration writer.  
DoD: 7/9 locally demonstrated; whole-tree/CI remain integration-owned | Tests: 13 new  
Files: `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tests/test_round_evidence.py`, `references/runtime-execution.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`  
Reading re-run:
```python
{'skills_naming_worker_terminal_record': 2, 'skills_naming_an_integration_or_orchestrator_writer': 2, 'skills_naming_tier_resolution_v1': 2, 'control_the_two_skills_were_read': True}
```

IMPL-2: OK  
Root cause/Fix: Pinned model grants and invocation effort; added mandatory version/model/effort preflight before declaration. Minimum tested CLI: `0.153.3`.  
Tier resolution: single-model account fixes `gpt-6-astra`; economy/default-standard/promoted-standard use low/medium/high, while high uses the strongest currently accepted effort.  
DoD: 6/8 locally demonstrated; whole-tree/CI remain integration-owned | Tests: 6 new  
Files: `references/runtime-execution.md`, `references/baseline-allowlist.md`, `.claude/settings.json`, `tools/launch_preconditions.py`, `tools/round_evidence.py`, `tools/tier_honouring.py`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_tier_honouring.py`  
Reading re-run:
```python
{'delegated_grants': 2, 'grants_pinning_a_model_flag': 2, 'section_names_a_model_or_effort_flag': True, 'section_pins_the_sandbox': True, 'section_states_a_minimum_cli_version': True, 'control_the_section_was_found': True}
```

IMPL-3: OK  
Root cause/Fix: Documented process-inspection denial, orchestrator ownership of the whole-tree verdict, and reporting unavailable gates without converting them into card outcomes. Each rule has an independent removal test.  
DoD: 4/6 locally demonstrated; whole-tree/CI remain integration-owned | Tests: 3 new  
Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`  
Reading re-run:
```python
{'contract_names_what_the_write_sandbox_forbids': True, 'contract_names_ps_or_process_inspection': True, 'contract_says_a_delegated_run_cannot_read_its_own_whole_tree': True, 'control_the_write_sandbox_is_named_at_all': True}
```

Summary: 3 implemented, 0 failed | Tests: +22 new

Gates:

- `python3 -m unittest tests.test_round_evidence` — exit 0, 13 tests.
- IMPL-1 run: `python3 -m unittest tests.test_round_evidence tests.test_worker_terminal_record tests.test_tier_honouring` — exit 0, 107 tests.
- `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract tests.test_tier_honouring` — exit 0, 364 tests.
- `python3 -m unittest tests.test_skill_behaviour tests.test_version_consistency` — exit 0, 294 tests.
- `python3 -m unittest tests.test_launch_preconditions tests.test_protected_runtime_record` — exit 0, 54 tests.
- `python3 tools/skill_payload_budget.py` — exit 0, 31 skills; existing exemption preserved.
- `python3 -m ruff format --check .` — exit 0, 202 files.
- `python3 -m ruff check .` — exit 0.
- `python3 -m mypy` — exit 0, 19 source files.
- Preceding source’s OP-01 reading — exit 0; both sandbox values retained, dictionary returned.
- Left to integration: whole-tree run, wave gate, tier-honouring check, finding guard, installation, commit, independent verification and managed probes.

Changed paths:
```text
.claude/settings.json
CLAUDE.md
impl-verify/SKILL.md
references/baseline-allowlist.md
references/runtime-execution.md
start-impl/SKILL.md
tests/fixtures/skill-behaviour/context-budget.json
tests/test_lightweight_contract.py
tests/test_round_evidence.py
tests/test_runtime_execution_contract.py
tests/test_skill_behaviour.py
tests/test_tier_honouring.py
tools/launch_preconditions.py
tools/round_evidence.py
tools/tier_honouring.py
tools/worker_terminal_record.py
```

Terminal state: complete  
Workspace closeout: 16 owned paths remain uncommitted as instructed; HEAD unchanged.  
Deviations: Executable preflight lives in existing `tools/launch_preconditions.py`. Re-derived dependent offsets, brief-item count and delivery-chain totals alongside the family maxima. Intermediate test/type failures were repaired.  
Blocked: none within assigned work. Vault session-note writing is unavailable because the vault is outside writable roots; MCP memory requires approval forbidden by policy `never`.
