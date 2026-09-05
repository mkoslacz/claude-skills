# IMPL-2 — a proxy reading declares itself and carries a negative control

**Card:** `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-2`
**Source:** `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-02`
**Worktree:** `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_9b2c420f-715-1`
**Base:** `c60e6104eb8be4c64883c50b0fbcad57ddbb4099` (fast-forwarded from `ad535d7`; `git cat-file -e` resolves it)
**Result commit:** ``ab5a2c0b4bbc6e6f22da1e68ab1fe11926fbb38c``

## What landed

1. `references/review-lifecycle.md` `## Expected effects` gains a fifth admissibility
   bullet, beside the four inadmissible shapes and the executes-and-discriminates rule:
   a `Read how` that reaches its observable through a **substring**, regex,
   first-occurrence or ordinal proxy **declares** in its own cell that it is one and
   carries a **negative control** — a named input the reading must not match, executed
   at emission with its result. Both ride inside the `Read how` cell after the command,
   as `proxy: {what it matches}; negative control: {named input} → {result}`, so the row
   keeps its four cells and no committed report is invalidated. An exact structural
   reading is exempt from both. A control the reading *does* match is a defect of the
   row at emission. The rule reaches no row committed before it landed.

2. `tests/test_falsifiable_card_contract.py` gains the reader and
   `ProxyReadingDeclaresItselfTests` (12 tests). The reader is structural by
   construction — `shlex.split` for argv, an AST walk for a `python3 -c` payload,
   labelled-field parsing for the declaration — so it is not the class of defect it
   forbids, and one test is its own negative control (two commands carrying the word
   `grep` where a text search would find it, neither of which is a proxy).

`impl-guide/SKILL.md` was **not** edited: the rule lives in the shared reference every
emitting skill already reads on its mandatory path, and the card declared that file only
conservatively ("may need one sentence"). The 759 B of payload headroom is untouched.

## DoD, measured

| DoD bullet | Result |
|---|---|
| Source `Read how` returns non-zero | before `{'negative_control': 0, 'proxy_declared': 0, 'must_not_match': 0}`; after `{'negative_control': 3, 'proxy_declared': 2, 'must_not_match': 1}` |
| Removing the rule reddens a named test | measured, below (M1) |
| Synthetic row: exactly one defect, then none | `test_an_undeclared_substring_row_is_the_only_defect_named` / `test_the_declared_row_with_an_executed_control_yields_no_defect` |
| No committed report reddened | scoping recorded below; known-red set unchanged |
| Growth under the tightest live headroom | `references/review-lifecycle.md` 35,421 → 36,714 B (+1,293 B); tightest headroom `(19278, 'experience')` → `(17985, 'experience')` |
| Tests, ruff, mypy, lossless guard | all green, below |

The `Read how` above is the source report's own cell, re-run verbatim from the
repository root before and after.

## Mutations — measured, never predicted

Each mutation was applied, the module run, the file restored and its SHA-256 compared
to the pre-mutation digest. Every restore was byte-identical; no run produced a skip.

| # | Mutation | Reddened set (measured) |
|---|---|---|
| M1 | delete the new rule bullet from `references/review-lifecycle.md` | 5 FAIL: `test_a_matched_negative_control_is_a_defect_at_emission`, `test_an_exact_structural_reading_is_exempt_by_name`, `test_the_rule_leaves_the_row_at_four_cells`, `test_the_rule_names_the_proxy_shapes_and_the_negative_control`, `test_the_rule_reaches_no_row_committed_before_it_landed` |
| M2 | `proxy_reading_reasons` returns `[]` for every command | 2 ERROR: `test_an_undeclared_substring_row_is_the_only_defect_named`, `test_a_named_control_with_no_executed_result_is_still_a_defect` |
| M3 | `proxy_declaration_defect` returns `None` unconditionally | the same 2 |
| M4 | classify a proxy by `"grep" in command` instead of the parsed argv | 1 FAIL (2 subTests): `test_the_reader_reads_the_parsed_command_and_not_the_cell_text` |

M1 was re-measured on the final wording after the bullet was rewrapped; the reddened set
is unchanged.

**One dead assertion was caught and fixed before reporting.** The first version of
`test_the_shipped_expected_effects_table_carries_no_defect` ran the reader over
`references/review-lifecycle.md` as it sits. `read_how_cells` masks fenced lines and the
worked effects table lives inside a ```` ```markdown ```` fence, so the reader saw **0
rows** and the assertion passed while measuring nothing — the exact shape this card
exists to end. It is now `test_the_documented_worked_row_carries_no_defect`, reads the
worked row out of the template block, and asserts the row count is 1 before asserting no
defect. `test_an_undeclared_substring_row_is_the_only_defect_named` gained the same
row-count guard, so "exactly one defect" keeps meaning "the structural row was spared".

## Why the reader does not sweep the committed corpus

The card allows "a post-rule boundary **or** scoping". Scoping was chosen and is
recorded in the class docstring: the rule is prospective and reaches no row committed
before it landed, so every tracked report is out of subject by construction. The
module's own census idiom (`ExecutableReadHowTests.CORPUS_DEFECTS`, an exact
ceiling-and-floor dict) would record a pre-rule number that this very round's
implementation and verification reports then move, reddening the gate for artifacts the
rule was never applied to. The reader's live subject is the worked row inside
`references/review-lifecycle.md` itself, beside synthetic rows in both dispositions.

A corpus-wide sweep was also rejected because it would have forced edits outside the
card's declared scope: `pragmatic-review/SKILL.md` and `tests-review/SKILL.md` carry
three `grep`-shaped worked `Read how` cells in their documented templates, and neither
file is this card's.

## Deviation from declared Scope — a worked replay of IMPL-3

The card declares `references/review-lifecycle.md`,
`tests/test_falsifiable_card_contract.py`, `impl-guide/SKILL.md`. Three files outside
that list had to change, all of them bound to the first by a recorded measurement — the
fourth wave relation `IMPL-3` added one commit earlier:

- `tests/fixtures/skill-behaviour/context-budget.json` — `review`, `delivery`,
  `experience` and `memory` all take their maximum from a skill that reads
  `references/review-lifecycle.md`, so all four `measured_max_bytes` moved, and with
  them the live `flow_speed_remeasurement` receipt (`current_measured_max_bytes`,
  `delta_bytes`, the `references/review-lifecycle.md` component, and the canonical
  rationale each renders) plus `mandated_delivery_round`.
- `tests/test_skill_behaviour.py` — `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY` is *one
  receipt* with the fixture (`test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family`),
  so the same four figures are recorded there too. The constant was sliced by index
  before substituting, per `CLAUDE.md`'s warning that `"review": {` is not unique in
  that file.
- `CLAUDE.md` — quotes `review`'s and `delivery`'s maxima, and
  `tests.test_version_consistency.test_the_context_ledger_agrees_with_the_budget_fixture`
  reads them against the fixture.

Every figure was re-derived live (`invocation_bytes`, `mandated_delivery_round`), never
by adding a delta, so the re-record is idempotent.

Measured values now recorded:

| Family | measured_max_skill | before | after |
|---|---|---|---|
| review | redo-code-review | 144,350 | 145,643 |
| delivery | start-impl | 169,069 | 170,362 |
| experience | conversion-review | 134,722 | 136,015 |
| memory | vault-review | 90,363 | 91,656 |
| design | design-prototype | 51,416 | 51,416 (unchanged — reads none of it) |

`mandated_delivery_round`: `608478 / 304004` → `613650 / 305297`.

Baseline check: `tests.test_skill_behaviour` was run once with
`references/review-lifecycle.md` reverted to `HEAD` and everything else in place — exit
0, `OK` — so all eleven failures were caused by this card's byte growth and none
pre-existed.

## Checks run (each once, on the final tree)

| Check | Result |
|---|---|
| `python3 -m unittest tests.test_falsifiable_card_contract` | `Ran 107 tests` OK |
| `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour tests.test_version_consistency` | `Ran 401 tests` OK |
| `python3 -m unittest tests.test_project_context_contract` | `Ran 23 tests` OK |
| `python3 -m unittest` × 7 (finding_guard, lightweight_contract, goal_loop_contract, lifecycle_gate_dispatch, naming_ceiling_contract, project_context_contract, runtime_execution_contract) | `Ran 670 tests in 633.378s` OK |
| `python3 -m ruff format --check .` | `192 files already formatted` |
| `python3 -m ruff check .` | `All checks passed!` |
| `python3 -m mypy` | `Success: no issues found in 17 source files` |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (967 findings, 924 cards, 149 open); 848 artifacts in scope, 848 Git-visible, 0 changed since the base` |
| `python3 tools/skill_payload_budget.py` | exit 0; `impl-guide 36241 B ok` against the 37,000 B target, unedited by this card |

Known-red at the base and **not widened**: `tests.test_report_content_contract` and
`tests.test_gate_reader_scope_contract`. Measured on this tree:

`Ran 278 tests in 245.807s` / `FAILED (failures=13)` — 13 subTest failures across
exactly two tests' worth of headers plus their siblings, every one naming an immutable
artifact of an earlier round:

- `ConfirmationEvidenceInReportsTests.test_every_post_rule_confirmation_claim_carries_checkable_evidence` ×2 (`…-1818-impl-report-20260904-0424.md`, `…-2234-impl-report-20260904-0152.md`)
- `CostVectorReadingTests.test_the_reading_finds_no_defective_carrier_on_the_current_tree`
- `CostVectorStatesItsNumberTests.test_every_post_boundary_report_states_its_prompt_context_number` (`…-2234-impl-report-20260904-0152.md`)
- `CostVectorStatesItsNumberTests.test_the_recorded_exception_still_names_a_live_defect`
- `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` (`…-2234-verify-report-20260904-0305.md`)
- `DirectProtectedAdmissionInVerificationReportsTests.test_the_recorded_admission_exception_still_names_a_live_defect`
- `InstallationEvidenceFieldTests.test_the_committed_corpus_is_scoped_at_the_rule_commit`
- `NamedModelInReportsTests.test_the_recorded_exception_still_names_a_live_defect`
- `ProbeRowPerDodNamedProbeTests.test_the_committed_corpus_is_scoped_at_the_rule_commit`
- `ProducedReportSectionContractTests.test_each_role_has_a_nonvacuous_clean_post_rule_corpus` (role='verification')
- `ProducedReportSectionContractTests.test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets` (role='verification')
- `LiveSweepTests.test_the_subject_is_bounded_by_this_modules_own_adding_commit` (15 defects in `merged-review-v6-impl-guide-20260903-2234.md`)

An earlier run of the same two modules, already carrying this card's rule bullet, reported
the same `failures=13`.

Both failures are over immutable `docs/impl-guides/` artifacts; neither names a file this
card touched, and no baseline was widened or created.

## Not done, and why

The whole `python3 tools/concurrent_test_run.py` gate and the four coverage floors were
not run — the worker instruction reserves them for the integrator, and every module that
reads either changed file was run individually instead.
