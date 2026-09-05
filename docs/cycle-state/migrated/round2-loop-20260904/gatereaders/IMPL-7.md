# IMPL-7 — Split the review-cycle reader

**Commit:** 06b2a09dffeec0a825e2dfa16306a7b7de5eb331 (verified `git cat-file -e`)
**Module:** tests/test_review_cycle_change_brief_contract.py

## Declarations
- 34 tests: `staged-artifact` (class default via `@gate_scope(STAGED_ARTIFACT_SCOPE)` on all
  four classes, applied at class level).
- 5 tests: `whole-tree` (method-level override) — the four mutation-control tests
  (`test_contract_mutations_redden_the_exact_named_set`,
  `test_one_byte_restored_boundary_mutation_reddens_without_changing_precedence`,
  `test_one_byte_restored_consumer_mutation_reddens_without_changing_policy_citation`,
  `test_dropping_either_boundary_or_claiming_authority_reddens`) plus
  `test_the_real_guard_rejects_a_missing_expected_effect` (purely synthetic report/parser
  self-check, no repo file read).
- 1 test: `corpus-sweep` — `test_the_source_report_template_has_exactly_one_non_docs_owner`
  sweeps `tracked_markdown_records()`; narrowed via `narrow_to_staged_subject` to the staged
  subject with a worded `skipTest` on empty narrowing, and its assertion loosened for the
  narrowed case (subset check instead of exact-list equality, since a narrowed sweep may or
  may not contain the one true owner).

## Census (measured)
`module_test_cases` + `declared_gate_scopes`: total 40, undeclared 0,
`Counter({'staged-artifact': 34, 'whole-tree': 5, 'corpus-sweep': 1})`.

## Measured runs
- No selector (`python3 -m unittest tests.test_review_cycle_change_brief_contract`):
  **Ran 40 tests … OK**, zero skips.
- `LIFECYCLE_GATE_SCOPE=staged-artifact` with `LIFECYCLE_GATE_STAGED_PATHS='["review-cycle/SKILL.md"]'`:
  **Ran 35 tests … OK** (34 staged-artifact + 1 corpus-sweep), zero skips — strictly smaller
  than 40, as required.
- `LIFECYCLE_GATE_SCOPE=whole-tree`: **Ran 6 tests … OK** (5 whole-tree + 1 corpus-sweep run
  whole).

## Narrowing demonstrated (mutation, measured, then restored)
Mutated `review-cycle/SKILL.md` in place (`defaults to \`run\`` → `defaults to \`nothing\``,
one occurrence). With the mutation present:
- `LIFECYCLE_GATE_SCOPE=staged-artifact`, staged path `review-cycle/SKILL.md`: **reddened**
  (`AssertionError: ... not found in ...`), several staged-artifact tests failed.
- `LIFECYCLE_GATE_SCOPE=whole-tree`: **Ran 6 tests … OK** — stayed green, since none of the
  whole-tree/corpus-sweep tests assert the mutated substring.
File restored byte-identically (`diff` against a pre-mutation backup showed one line, then
zero after restore); `git status --porcelain review-cycle/SKILL.md` empty afterward.

## Read how (source, re-run at this commit)
Re-ran the guide's `Read how` verbatim after this card's edit; it no longer counts
`tests.test_review_cycle_change_brief_contract` among the unscoped readers (that module's
40 tests are no longer summed into the source reading's `tests_they_run_whole`).

## Gates run once
- `python3 -m unittest tests.test_review_cycle_change_brief_contract -v` — green, 40 tests,
  zero skips (see above).
- `python3 -m ruff check tests/test_review_cycle_change_brief_contract.py` — All checks passed.
- `python3 -m ruff format --check tests/test_review_cycle_change_brief_contract.py` — clean
  (after one `ruff format` pass, applied and re-verified).
- `python3 -m mypy tests/test_review_cycle_change_brief_contract.py tests/gate_scope.py` —
  Success: no issues found in 2 source files.
- `python3 references/finding_guard.py check --root . --base HEAD` — ok (0 changed since
  base, i.e. lossless).

No wall-clock figure is used as a threshold anywhere above. No baseline touched for the two
operator-reserved red modules (`tests.test_report_content_contract`,
`tests.test_gate_reader_scope_contract`); neither was read or edited by this card.
