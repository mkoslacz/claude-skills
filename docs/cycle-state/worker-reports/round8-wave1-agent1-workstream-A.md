*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 1, Workstream A

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_0a03c915-e5c`, agent `a9c169a9280ca88d6`, declared `claude-sonnet-5`/`xhigh` for tier `standard`), one worktree each; its bytes are the producing commit `30cf881`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream A: the planner's rules and the declare step — complete
Base: ad535d725f7b1cf7d554490ba93410717676c511 (ancestor of expected base; ran `git merge --ff-only 3c564088af64941dc7c554d1b3e2f080731d112c` per recovery contract, new HEAD `3c564088af64941dc7c554d1b3e2f080731d112c`)
Commit: not committed — orchestrator integrates

IMPL-1: OK
  Root cause/Fix: no rule told a planner to use the trailing-slash directory-boundary form the ownership reader already admits, and `plan_ownership`'s docstring never named the admitted forms — added one sentence each to `impl-guide/SKILL.md` Step 3 and Step 4, and named both forms in `plan_ownership`'s docstring.
  Reading re-run: `{'impl_guide_names_the_directory_boundary_form': True, 'ownership_reader_docstring_names_the_admitted_forms': True, 'control_reader_admits_a_prefix_today': True}`
  DoD: 6/6 | Tests: 4 new (1 in tests/test_round_evidence.py, 3 in tests/test_skill_behaviour.py) | Files: `impl-guide/SKILL.md`, `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_skill_behaviour.py`

IMPL-2: OK
  Root cause/Fix: `launch_pair` recorded whatever model string a non-Codex call carried verbatim, so a harness alias (`opus`) never matched the canonical transcript id the Claude adapter compares — added a `CANONICAL_CLAUDE_MODEL_ID` grammar check in the non-Codex branch that raises `RoundEvidenceError` prefixed `DECLARED_MODEL_IS_AN_ALIAS`, naming both the alias and the canonical form, with no translation.
  Reading re-run: `{'declare_refuses_a_harness_alias': True, 'declare_records_the_canonical_id': True, 'control_alias_pair_today': "refused: DECLARED_MODEL_IS_AN_ALIAS: 'opus' is a harness alias, not t"}`
  DoD: 6/6 | Tests: 3 new + 1 existing test updated (in tests/test_round_evidence.py) | Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`

IMPL-4: OK
  Root cause/Fix: the Reasoning Tier section defaulted to `high` ("when uncertain, prefer the stronger tier"), over-tiering by construction — rewrote the three assignment blocks and the default so `standard` is the default, `high` requires a recorded `failed`/`partial` attempt on the same subject or a named architectural reason, and `economy`'s block is unchanged.
  Reading re-run: `{'default_tier_is_standard': True, 'high_needs_a_recorded_failure_or_an_architectural_reason': True, 'control_section_found': True}`
  DoD: 6/6 | Tests: 3 new (tests/test_skill_behaviour.py) | Files: `impl-guide/SKILL.md`, `tests/test_skill_behaviour.py`

Gates: 
- `python3 -m unittest tests.test_round_evidence tests.test_skill_behaviour` → exit 1, 307 tests, 1 failure (`ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` — the context-budget re-record drift from growing `impl-guide/SKILL.md`, a mandatory-path file; per the guide's hazard 2 this is the integration writer's step, not this card's, and the DoD explicitly excuses it)
- `python3 -m unittest tests.test_round_evidence tests.test_tier_honouring` → exit 0, 100 tests, OK
- `python3 -m unittest tests.test_skill_behaviour` → exit 1, 270 tests, same single excused failure as above
- `python3 -m ruff format --check .` → exit 0, 209 files already formatted
- `python3 -m ruff check .` → exit 0, all checks passed
- `python3 -m mypy` → exit 0, no issues in 23 source files
- `python3 tools/skill_payload_budget.py` → exit 0, `impl-guide` 40,693 B against 43,900 B target

Changed paths: `impl-guide/SKILL.md`, `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_skill_behaviour.py`
Terminal state: complete
Workspace closeout:
```
 M impl-guide/SKILL.md
 M tests/test_round_evidence.py
 M tests/test_skill_behaviour.py
 M tools/round_evidence.py
```
Deviations:
- IMPL-2's pre-existing test `test_launch_pair_requires_explicit_coordinates_and_supports_native_calls` used the synthetic fixture model name `"model-a"` for a non-Codex call — exactly the harness-alias shape the new check refuses. Updated it to a canonical id (`claude-opus-5`) so it still exercises "supports native calls" rather than the alias refusal; the missing-effort refusal subcase is unaffected (both keep raising `RoundEvidenceError`, message untested there).
- No other Claude-runtime caller of `launch_pair` in the tree passes a non-canonical model (`tests/test_launch_preconditions.py`'s use is a Codex-runtime call, unaffected).
- The canonical-id grammar (`^claude-[a-z]+-\d+(-\d+)?$`) is my own construction implementing the card's stated form (`claude-<family>-<version>`, e.g. `claude-opus-5`, `claude-sonnet-5`, `claude-fable-5-1`) since no alias/canonical table exists in the tree to reuse — no invented alias translation, only the admission grammar.
Blocked: No card blocker
```
