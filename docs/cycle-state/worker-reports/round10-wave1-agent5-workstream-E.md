*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 5, Workstream E

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_c7bae37c-f22`, agent `a30df58added3fc30`, declared `claude-sonnet-5`/`xhigh` for tier `standard`), one worktree each; its bytes are the producing commit `daa50e4`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Final workspace is clean apart from the two owned files. Here is the workstream report:

```
Workstream E: the effects rubric and its readers — complete
Base: 86218b877a5dce3b6ca98b7fb84985487129b7f3 (ancestor of expected base; ran `git merge --ff-only 850d8bc866b777468df3af0d2b086d93711d4351` per the recovery contract — new HEAD 850d8bc866b777468df3af0d2b086d93711d4351)
Commit: not committed — orchestrator integrates

IMPL-7: OK
  Root cause/Fix: `references/review-lifecycle.md`'s negative-control rule said nothing about a control that moves fewer printed keys than the reading prints; added a sentence requiring the substituted input to reach every printed key or name the ones it does not (`unreached: {key1, key2}`), plus `negative_control_key_coverage_defect(s)` in the test module, which flags a row whose control-substitution value equals its `Value at emission` on some key it never names.
  Reading re-run: {'lifecycle_requires_a_declared_negative_control_to_reach_every_key': True, 'module_level_negative_control_readers': ['negative_control_key_coverage_defect', 'negative_control_key_coverage_defects']}
  DoD: 4/5 | Tests: 7 new | Files: references/review-lifecycle.md, tests/test_falsifiable_card_contract.py

IMPL-8: OK
  Root cause/Fix: `control_key_scope_defects` had exactly 3 hard-coded call sites; added `CONTROL_KEY_RULE_COMMIT = "a3cf542"` (the round-9 guide that plans the rule into existence), `_paths_added_before` (a `git log --diff-filter=A`/`rev-list` partition of `docs/impl-guides/*-impl-guide-*.md` into pre/post-rule), and `control_key_scope_corpus_defects` (the shared sweep mechanism), then three tests: the round-8 guide classifies pre-rule, every live post-rule guide sweeps clean, and a synthetic post-rule guide repeating round 8's echo shape reddens the sweep mechanism itself.
  Reading re-run: {'module_run_green': True, 'reader_subjects_during_the_run': 7, 'tracked_implementation_guides': 408}
  DoD: 5/5 | Tests: 3 new | Files: tests/test_falsifiable_card_contract.py

IMPL-10: OK
  Root cause/Fix: the paragraph `IV-01` named ("refuses all three ... before measuring anything") no longer existed at all — a prior round's compaction dropped it without a replacement. Added a new bullet naming the 6 refusal codes `tools/probe_runner.py`'s `command_argv`/`validate_probe_content` actually reach today, plus `probe_runner_pre_measurement_refusal_codes()` (via `inspect.getsource`, same derivation the IV-01 reading used) and `pre_measurement_refusal_bullet`/`pre_measurement_refusal_defects`, which pin the paragraph's stated count and names to the runner's live source so they cannot drift apart silently again.
  Reading re-run: reachable before measurement: 6 ['command-refused', 'payload-absent', 'payload-ambiguous', 'payload-inert', 'predicted-test-unknown', 'undeclared-green-prediction']; paragraph accounts for: 6
  DoD: 5/5 | Tests: 5 new | Files: references/review-lifecycle.md, tests/test_falsifiable_card_contract.py

Gates: python3 -m unittest tests.test_falsifiable_card_contract → exit 0, Ran 143 tests OK | python3 -m unittest tests.test_falsifiable_card_contract tests.test_probe_runner → exit 0, Ran 280 tests OK | python3 -m ruff format --check . → exit 0, 209 files already formatted | python3 -m ruff check . → exit 0, All checks passed! | python3 -m mypy → exit 0, Success: no issues found in 23 source files (mypy's `files` config in pyproject.toml scopes only tools/references/tools/codex — tests/ is out of its scope by the project's own config, confirmed unaffected either way) | python3 references/finding_guard.py check --root . --base HEAD → ok, 0 changed since the base (neither file is a lifecycle artifact under docs/)
Changed paths: references/review-lifecycle.md, tests/test_falsifiable_card_contract.py
Terminal state: complete
Workspace closeout: M references/review-lifecycle.md / M tests/test_falsifiable_card_contract.py (git status --porcelain, verbatim)
Deviations: IMPL-7's DoD line "`sweep_admits_a_single_selection_lifecycle_glob` stays `False`" names a key/value that appears nowhere in the round-8 IV-01 fixture (it is `True` in both the control result and the value at emission there) and nowhere in this card's own `#### Reading at guide time` cell — it reads as a mismatched carryover from an unrelated card. Per the worker protocol's stuck-agent rule ("code conflict → trust code and note the deviation"), I satisfied the two verifiable parts of that same bullet instead: the card's own reading returns its stated target, and the new reader flags the round-8 fixture (`test_the_round_8_iv01_row_is_flagged`, confirmed).
Blocked: No card blocker
```
```
