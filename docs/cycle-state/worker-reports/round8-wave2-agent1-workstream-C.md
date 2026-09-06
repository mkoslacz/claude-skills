*plumbrule v12.0.1*

# Workstream report — round 7, wave 2, Agent 1, Workstream C

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_fdbe9e16-39b`, agent `ab89f4b45b176ada5`, declared `claude-sonnet-5`/`xhigh` for tier `standard`), one worktree each; its bytes are the producing commit `84f25d4`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream C: the selector sweep — complete
Base: ad535d725f7b1cf7d554490ba93410717676c511 (fast-forwarded via `git merge --ff-only f4c7c2972ab5c2e2f7ee8b2b481ffb92ce1f3e85` per the recovery contract; new HEAD f4c7c2972ab5c2e2f7ee8b2b481ffb92ce1f3e85)
Commit: not committed — orchestrator integrates

IMPL-5: OK
  Root cause/Fix: `test_every_card_of_this_rounds_own_guide_is_readable` selected its guide by a name-prefix glob excluding only `verify-report`; replaced with the exact guide path, and added `lifecycle_glob_selector_offenders` + `LifecycleGlobSelectorSweepTests` to sweep every tracked `tests/test_*.py` for the same shape (a `.glob`/`.rglob` reaching a lifecycle directory with a wildcard pattern whose enclosing statement names exactly one of `impl-report`/`verify-report`).
  Reading re-run: `{'impl14_selector_is_the_exact_guide_path': True, 'a_reader_sweeps_test_selectors_that_glob_lifecycle_paths': True, 'control_glob_present_today': False}`
  DoD: 6/6 | Tests: 6 new | Files: `tests/test_falsifiable_card_contract.py`

Gates: `python3 -m unittest tests.test_falsifiable_card_contract` — exit 0, Ran 119 tests OK | `python3 -m unittest tests.test_falsifiable_card_contract.DoDBulletScopeTests` — exit 0, Ran 6 tests OK | `python3 -m ruff format --check .` — exit 0, 209 files already formatted | `python3 -m ruff check .` — exit 0, all checks passed | `python3 -m mypy` — exit 0, no issues in 23 source files
Changed paths: `tests/test_falsifiable_card_contract.py`
Terminal state: complete
Workspace closeout: ` M tests/test_falsifiable_card_contract.py`
Deviations:
1. The card's DoD bullet says "control unchanged" for `control_glob_present_today`. That control checks the literal presence of the exact substring `'boundary-package-impl-guide-*.md'` in this file's own text — the same substring `impl14_selector_is_the_exact_guide_path: True` requires to be *absent*. The two conditions are mutually exclusive; "unchanged" cannot mean "stays True" without contradicting the primary observable. I took the primary observable (both flags `True`) as authoritative and let the control read `False` (down from `True` at emission) as the necessary, correct consequence of removing the buggy glob — not a violation. Cross-checked against the guide's other three standard cards (IMPL-1, IMPL-4), where "control unchanged" checks something orthogonal to the fix and genuinely stays constant; IMPL-5's control is unusual in directly overlapping its own primary observable.
2. My sweep's offender rule (exactly one of `impl-report`/`verify-report` named by a string constant in the call's enclosing statement, pattern has a wildcard, receiver/pattern reaches a lifecycle directory) does not flag the corpus's other four `.glob`/`.rglob` calls reaching `docs/impl-guides` (`test_goal_loop_contract.py:1650`, `test_skill_behaviour.py:5383,5407,5425`), because none of them filter by an `impl-report`/`verify-report` name substring at all — they read every match (a corpus sweep) or select one via a pattern (`*impl-guide*.md`) that, over the fixture data those tests actually use, cannot collide with a report file. I could not touch those files (out of scope) and confirmed via `test_no_tracked_test_module_offends` that the whole tracked corpus is clean under this rule as written. A stricter rule that also flags "no filter at all" would have required fixing those three call sites, which is out of this card's scope.
Blocked: No card blocker
```
