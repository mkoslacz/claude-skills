*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 1, Workstream A

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_6d500e89-b41`, agent `ae2adc194552e4504`, declared `claude-sonnet-5`/`xhigh` for tier `standard`), one worktree each; its bytes are the producing commit `a899ae5`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream A: the sweep and the control-key rule — complete
Base: ad535d725f7b1cf7d554490ba93410717676c511 (ancestor of expected base; ran `git merge --ff-only 4759a90c7dc72718d315b46c7554d9c1d52d31ac`, new HEAD `4759a90c7dc72718d315b46c7554d9c1d52d31ac`)
Commit: not committed — orchestrator integrates

IMPL-1: OK
  Root cause/Fix: `lifecycle_glob_selector_offenders`'s third arm filtered by report-suffix naming, so a single-selection wildcard glob naming *neither* suffix (both live `test_skill_behaviour.py` sites) passed through undetected. Replaced the suffix-scan with `_is_single_selection_consumption`, which climbs the AST outward from the glob call through transparent wrappers (`sorted`/`list`/`tuple`/`set`, a comprehension's `for` clause) to the first real consumption context — `next(...)`, a single-index subscript, or a one-element tuple/list unpacking are offenders whatever they filter by; a `for` loop or unrecognized shape stays a corpus sweep. Fixed both `test_skill_behaviour.py` call sites (lines 5383, 5407) to an exact path via a new `GUIDE_FILENAME` class constant instead of a wildcard glob.
  Reading re-run: `{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}`
  DoD: 5/5 | Tests: 5 new (`test_a_selector_naming_neither_suffix_at_all_is_now_an_offender`, `test_an_index_selection_is_an_offender_the_same_way_next_is`, `test_a_slice_is_not_a_single_selection`, `test_a_one_element_unpacking_is_an_offender`, `test_a_plain_assignment_with_no_further_narrowing_is_not_flagged`) + 1 rewritten (`test_excluding_both_suffixes_is_admitted` → `test_excluding_both_suffixes_no_longer_exempts_a_single_selection`, since suffix-filtering no longer exempts anything) + 1 assertion updated in `test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture` (message text changed) | Files: `tests/test_falsifiable_card_contract.py`, `tests/test_skill_behaviour.py`

IMPL-2: OK
  Root cause/Fix: No reader existed for a guide-time reading's `control`-named key echoing (verbatim, or negated one comparison-polarity step: `in`/`not in`, `is`/`is not`, `==`/`!=`) another key's own expression in the same reading — the shape both round-8 defects took (`control_alias_pair_today` called the same `pair(a)` an observable key also called; `control_glob_present_today` was the exact negation of an observable key's own first clause). Added `control_key_scope_defects` (AST-based subexpression/negation-echo check over the reading's printed dict) plus the documenting sentence in `impl-guide/SKILL.md`'s `#### Reading at guide time` template. Deviation noted below on the detection shape chosen.
  Reading re-run: `{'impl_guide_requires_a_control_key_the_repair_cannot_move': True, 'a_reader_flags_a_control_key_the_repair_moves': True}`
  DoD: 6/6 | Tests: 4 new (`test_the_round_8_fixture_cells_are_flagged`, `test_this_guides_own_cells_are_clean`, `test_a_control_key_reading_an_unrelated_reference_file_is_not_flagged`, `test_impl_guide_documents_the_control_key_scope_rule`) | Files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`

Gates: 
  `python3 -m unittest tests.test_falsifiable_card_contract` — exit 0, `Ran 128 tests ... OK`
  `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour` — exit 1, `Ran 398 tests`, 1 failure — the named, DoD-excepted `mandated_delivery_round` context-budget re-measurement (`mandatory_path_bytes: recorded 701459, live 701995`; `distinct_bytes: recorded 339793, live 340329`), owed to the integration writer's re-record step, not this card's
  `python3 -m ruff format --check .` — exit 0, `209 files already formatted`
  `python3 -m ruff check .` — exit 0, `All checks passed!`
  `python3 -m mypy` — exit 0, `Success: no issues found in 23 source files` (scope is `tools`/`references`/`tools/codex` per `pyproject.toml`; none of my three owned files fall inside it)
  `python3 tools/skill_payload_budget.py` — exit 0, `impl-guide 41229 B ok` (2,671 B under the 43,900 B target)

Changed paths: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_skill_behaviour.py`
Terminal state: complete
Workspace closeout: ` M impl-guide/SKILL.md` / ` M tests/test_falsifiable_card_contract.py` / ` M tests/test_skill_behaviour.py` (nothing else changed, nothing staged)

Deviations:
- IMPL-2's own text describes the rule as "a control-named key whose expression names a path or symbol the card's `- Files:` line declares it changes." I implemented that literally first and measured it against the real committed round-8 guide: it flagged **5** of the 5 cards' control keys (`IMPL-1`, `IMPL-2`, `IMPL-3`, `IMPL-4`, `IMPL-5`), not the "two cells" the card requires as the fixture outcome — because every one of those cards' control keys legitimately reads a file also named in its own `- Files:` line, just a genuinely different fact about it (e.g. `IMPL-1`'s control checks `tools/round_evidence.py`'s actual code for a pattern the card's docstring-only change never touches). A Files-line/path-touch heuristic cannot separate that from the two real defects. I re-derived the rule from what actually distinguishes the two broken cells: each one's control key is, structurally, another key's own expression (or a subexpression of it) in the same reading — verbatim for `IMPL-2` (`pair(a)` reused inside `str(pair(a)).startswith('refused')`), and its plain negation for `IMPL-5` (`'…*.md' in t` vs. the observable's own `'…*.md' not in t`). That AST-based echo/negation check reproduces exactly `IMPL-2:control_alias_pair_today` and `IMPL-5:control_glob_present_today` on the real round-8 guide and zero on this guide's own two cells (neither has a `control`-prefixed key at all), matching both required Test scenarios. Recorded here rather than silently diverging from the card's prose.
- No card blocker; both cards implemented as specified apart from the above documented reading of "outside the card's own scope."

Blocked: No card blocker
```
