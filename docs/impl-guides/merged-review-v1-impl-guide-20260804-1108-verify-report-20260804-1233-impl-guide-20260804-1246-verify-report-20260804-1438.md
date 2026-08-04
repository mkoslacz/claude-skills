# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-04 14:38:23
- **Branch:** `main`
- **Commit:** `e3f5947` — *chore: bump version to 5.10.1 [post-impl]*
- **Impl guide:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`
- **Implementation report:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-impl-report-20260804-1342.md`
- **Source reports:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md` (`IV-01`, `IV-02`, `IV-03`, `IV-05`, `IV-06`; `IV-04` was left open below the filter and is not this round's work), `docs/audits/operator-findings-20260804-1033.md` (`OP-02`, carried by `IMPL-1` as an additional source)
- **Reviewer:** Claude (impl-verify skill), fresh independent session, no implementation context
- **Toolkit version:** 5.10.1
- **Reasoning tier applied:**
  - *This verification* — model **Opus 5**, the model identity this session states in its own environment. The launch call carries no effort parameter this session can read, so the effort half is **recorded as missing** — an abstention in the adapter's sense, deliberately not inferred from `~/.claude/settings.json` or from another process's command line, which `references/runtime-execution.md` names as the measured wrong answer. **Opus 5** meets the verification-tier floor: the strongest implementing tier in the round was `high`, and `economy` was never in play.
  - *Implementing tiers, quoted from `…-impl-report-20260804-1342.md`* — Round 1, Workstream A (IMPL-1): tier `high` → **Opus 5** at effort **`xhigh`**, per-agent via `Workflow`; Round 2, Workstream B (IMPL-2, IMPL-3, IMPL-4): tier `standard` → **Sonnet 5** at effort **`xhigh`**, per-agent; Round 3, Workstream C (IMPL-5): tier `standard` → **Sonnet 5** at effort **`xhigh`**, per-agent; orchestrating session model **Opus 5** at effort **`xhigh`**, a live value the operator stated.

**Working-tree note.** The launch brief described the tree as clean at `e3f5947`. It was not: `CLAUDE.md` (modified) and `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1416.md` (new) were already **staged** when this session started, from the sibling re-verification of the `…-1108` guide that the same cycle runs. Nothing here touched them, and every measurement below was taken with them present. The one place it matters is recorded under *Regressions*: the staged sibling report is already a subject of the content guard and passes.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 5 |
| ✅ Implemented | 4 (80%) |
| ⚠️ Partial | 1 (20%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (IMPL-1 — deviation measured and necessary; counted inside ✅) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 31 |
| DoD points met | 28 (90%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | 292 / 292 |
| Branch coverage (changed files) | N/A — no production Python changed; `finding_guard.py` 93% (≥82), `tools/*` 83% (≥47) |
| Mutation score (changed files) | N/A — no Python mutation harness configured; Node suite 89/89 |
| New findings (holistic audit) | 5 |

## Completion score: 90%

`(4 × 1.0 + 1 × 0.5) / 5 × 100`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-1` | verified | `f3ce83d`; suite 292/292 green on the current tree; the deviation to three resolution shapes is **necessary**, measured: under the guide's literal tier-name-or-arrow predicate the live corpus yields `justified = []` while `TIER_ROW_EXCEPTIONS` holds one entry, so `test_the_recorded_exception_still_names_a_live_defect` would fail on "a recorded exception the corpus no longer justifies". `IV2-P1`/`-P2`/`-P3`/`-P4` all match |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-2` | verified | `e011386`; `IV2-P5` (blank prefix) and `IV2-P6` (prefix matching 6 of the report's rows) each redden `test_the_recorded_exception_still_names_a_live_defect` — `IV-P8`'s green control has flipped. A waived report carrying no field fails loudly at the bijection assertion before the loop can `KeyError` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-3` | verified | `e011386`; the four pins measure **126 B** against a 474 B branch (26.6%, was 437/474 = 92%), each occurs **exactly once** in `references/runtime-execution.md`, and **all four drop to 0** when the branch is deleted. `IV2-P7` match, `IV2-P8` green control |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-4` | verified | `e011386` + `623b5e4`; the two paragraphs are **byte-identical** (+432 B each, measured against `9e31347`) and each of the four sentences is independently guarded — `IV2-P9`..`IV2-P12` each redden exactly one named test. This includes `IMPL-4-P3`/`-P4`, which the round specified but never executed; executed here, both match |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-5` | partial | `623b5e4`/`e3f5947`; all five family maxima independently re-derived with `invocation_bytes()` and **equal to `tests/fixtures/skill-behaviour/context-budget.json` to the byte**, `review` unmoved at 55,684 B; `version.txt` `5.10.1`, CHANGELOG entry present, `v5.10.1` on the bump commit; every gate green when re-run here. But three DoD items have **no recorded evidence in the report**: the gate block and the two `finding_guard.py check` runs are referred to as "Part 5 / Gate results below" in a report that contains no such section (`IV-01`), and `## Probe results` records counts rather than reddened sets for two rows and "not executed" for two more (`IV-04`) |

---

## Probe results

Every probe was re-specified from the artifact by this session — none of the round's spec files was
reused, and none of its twelve recorded rows was taken on trust. Each was validated with
`python3 tools/probe_runner.py --spec … --validate-only` first, then executed. Specs:
`iv2-probes.json` (twelve) and `iv2-probes-b.json` (three) in this session's scratchpad. Command for
every row except `IV2-P14`: `python3 -m unittest tests.test_lightweight_contract` (`ran=56`);
`IV2-P14` runs `python3 -m unittest tests.test_skill_behaviour` (`ran=43`). The tree was restored and
verified byte-for-byte after all fifteen.

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `IV2-P1-KEYWORD-REVERT` — `resolves_a_tier` back to `re.search(r"\beffort\b", …)` | `…-1246.md#IMPL-1` | match | `test_a_row_that_calls_the_effort_half_something_else_is_still_caught`, `test_a_summary_bullet_that_resolves_nothing_is_not_a_tier_row`, `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_resolution_is_read_from_the_shape_and_not_from_a_keyword`, `test_the_field_parser_reads_resolution_row_by_row`, `test_the_recorded_exception_still_names_a_live_defect` (ran=56) |
| `IV2-P2-DROP-TIER-NAME` — remove the `TIER_NAME_RESOLVED` disjunct | `…-1246.md#IMPL-1` | match | `test_resolution_is_read_from_the_shape_and_not_from_a_keyword` (ran=56) |
| `IV2-P3-DROP-BOUND` — remove the `COORDINATE_BOUND_TO_VALUE` disjunct | `…-1246.md#IMPL-1` | match | `test_resolution_is_read_from_the_shape_and_not_from_a_keyword` (ran=56) |
| `IV2-P4-DROP-IDENTIFIED` — remove the `COORDINATE_IDENTIFIED` disjunct | `…-1246.md#IMPL-1` | match | `test_a_row_naming_the_model_only_by_description_is_caught`, `test_a_row_that_calls_the_effort_half_something_else_is_still_caught`, `test_resolution_is_read_from_the_shape_and_not_from_a_keyword`, `test_the_field_parser_reads_resolution_row_by_row`, `test_the_recorded_exception_still_names_a_live_defect` (ran=56) |
| `IV2-P5-BLANK-WAIVER` — `"row": ""` | `…-1246.md#IMPL-2` | match | `test_the_recorded_exception_still_names_a_live_defect` (ran=56) |
| `IV2-P6-AMBIGUOUS-WAIVER` — `"row": "**"`, a prefix of 6 of that report's rows | `…-1246.md#IMPL-2` | match | `test_the_recorded_exception_still_names_a_live_defect` (ran=56) |
| `IV2-P7-OFFSCALE-DELETE` — delete the 474 B off-scale branch | `…-1246.md#IMPL-3` | match | `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` (ran=56) |
| `IV2-P8-OFFSCALE-REWORD` — reword the branch, keeping all four labels | `…-1246.md#IMPL-3` | green-control | — (ran=56). Shows the shrunken pins bind labels, not transcription |
| `IV2-P9-START-IMPL-RULE` — delete `start-impl`'s ordering sentence | `…-1246.md#IMPL-4` | match | `test_start_impl_stages_its_own_report_before_re_running_gates` (ran=56) |
| `IV2-P10-START-IMPL-GENERALIZATION` — delete its generalization sentence | `…-1246.md#IMPL-4` | match | `test_start_impl_stages_its_own_report_before_re_running_gates` (ran=56) |
| `IV2-P11-IMPL-VERIFY-RULE` — delete `impl-verify`'s ordering sentence | `…-1246.md#IMPL-4` | match | `test_impl_verify_stages_its_own_report_before_re_running_gates` (ran=56) |
| `IV2-P12-IMPL-VERIFY-GENERALIZATION` — delete its generalization sentence | `…-1246.md#IMPL-4` | match | `test_impl_verify_stages_its_own_report_before_re_running_gates` (ran=56) |
| `IV2-P13-UNRESOLVABLE-BOUNDARY` — `TIER_RULE_COMMIT` → an unresolvable SHA | holistic / `…-1246.md#IMPL-2` | green-control | — (ran=56). `paths_added_before()` returns `None`, all three corpus tests `skipTest`, the suite still reports OK. Carried by `IV-03` below |
| `IV2-P14-WRONG-RECORDED-MAX` — `delivery.measured_max_bytes` 74547 → 60000 | `…-1246.md#IMPL-5` | green-control | — (ran=43). A recorded family maximum 14,547 B from the truth ships green. Carried by `IV-02` below |
| `IV2-P15-TWICE-RENAMED-ROW` — a committed row that renames **both** coordinate words | `…-1246.md#IMPL-1` | green-control | — (ran=56). The `IV-02` false negative survives one rename deeper. Carried by `IV-05` below |

---

## Per-card verification

### IMPL-1 — A tier row is one that resolves a tier, not one that says "effort" 🔀 (goal achieved)

**Status:** Implemented differently from the card's literal wording — three resolution shapes instead of tier-name-or-arrow — and the deviation is **necessary**, not merely defensible.

**DoD checklist:**
- [x] Suite green on a clean tree at HEAD — `python3 -m unittest discover -s tests -t .` → `Ran 292 tests … OK`
- [x] The `…-1214.md` summary bullet is not read as a tier row, asserted by fixture — `test_a_summary_bullet_that_resolves_nothing_is_not_a_tier_row`, which reads the row **out of the committed artifact** through `measured_row()` rather than transcribing it, and additionally asserts the row still contains `\beffort\b` so the fixture cannot go vacuous
- [x] The synonym-swapped defect (`setting` for `effort`) is caught, asserted by fixture — `test_a_row_that_calls_the_effort_half_something_else_is_still_caught`
- [x] The `…-1017.md` defect is still caught and its exception entry is still needed — measured: `justified == {…-1017.md}` == `set(TIER_ROW_EXCEPTIONS)`; `IV2-P4` shows the exception test collapses the moment the shape that sees that row is removed
- [x] `names_a_model()` and `VENDOR_MODEL_NAMES` reused, not forked — `names_a_model()` reads the shared tuple; no second vocabulary exists
- [x] Two revert probes, one per direction — `IV2-P1` (false-positive direction, 6 tests) and `IV2-P4` (false-negative direction, 5 tests), each independently re-specified here
- [x] Test count ≥ 285 — 292
- [x] Suite, ruff, mypy green — `103 files already formatted`, `All checks passed!`, `Success: no issues found in 4 source files`

**The deviation, checked rather than accepted.** The card asked for "a tier from the calibration vocabulary … or the `tier … →` resolution shape". The agent argued that predicate would have made `TIER_ROW_EXCEPTIONS` vacuous. Measured in-process against the live corpus: the waived `…-1017.md` **Integration** row matches `TIER_NAME_RESOLVED` **False**, `COORDINATE_BOUND_TO_VALUE` **False**, `COORDINATE_IDENTIFIED` **True** (`the model`). Under the literal predicate the whole post-rule corpus yields `justified = []`, so `sorted(set(TIER_ROW_EXCEPTIONS) - justified)` is non-empty and `test_the_recorded_exception_still_names_a_live_defect` fails — and `test_a_row_naming_the_model_only_by_description_is_caught` fails with it. The argument is correct and the deviation is the only way the card's own fourth DoD item ("the exception must not become vacuous as a side effect") can hold.

**Both directions on the live corpus.** 12 post-rule reports, 8 pre-rule, **29 of the post set's rows resolve a tier** (floor 16). Exactly one resolving row names no model — the waived one. Rows the predicate declines are the four summary bullets (`…-1833.md`, `…-1214.md`, `…-1342.md`, `…-2009.md`, plus `…-1017.md`'s within-row-selection bullet); each of them either names no coordinate at all or names one only as a comparison. Two of the three shapes are **redundant on today's corpus**: dropping `TIER_NAME_RESOLVED` leaves the resolving-row count unchanged at 29 and dropping `COORDINATE_BOUND_TO_VALUE` leaves it at 27, with no corpus-level test moving in either case. Only the synthetic fixtures in `test_resolution_is_read_from_the_shape_and_not_from_a_keyword` guard them — which is exactly why that test exists, and `IV2-P2`/`-P3` confirm it is the one thing standing between each shape and silent deletion.

**Where it still slips.** A row that renames **both** coordinate words escapes: `**Integration** — the reasoning level this session runs at, as the operator stated it when asked: **`ultracode`**.` resolves nothing and names no model. `IV2-P15` plants that shape in a committed report and the suite stays green. Carried forward as `IV-05`.

**Architecture:** ✅ test-only; no production module touched.

---

### IMPL-2 — A waiver names one row, and it is asserted to ✅

**Status:** Implemented as specified; the uniqueness assertion survived every attempt made here to defeat it.

**DoD checklist:**
- [x] An empty `row` fails, with a named test — `IV2-P5` reddens `test_the_recorded_exception_still_names_a_live_defect`
- [x] A `row` matching two rows fails — `IV2-P6` uses `"**"`, a prefix of **6** of `…-1017.md`'s rows, and reddens the same named test
- [x] A `row` matching zero rows still fails, unchanged — `assertEqual(len(identified), 1)` fails at 0 as well as at 6, and the original `any(row.startswith(…) for row in defective)` assertion is preserved verbatim below it
- [x] Revert probe per direction; `IV-P8` flips from `green-control` to `match` — reproduced independently as `IV2-P5`
- [x] Suite, ruff, mypy green

**Attempts to defeat it.** `" "` fails the `.strip()` assertion. `"*"` and `"**"` fail uniqueness. A prefix naming a non-defective row fails the "no defective row starts with" assertion. A second defect in the same file fails the `unwaived` assertion. A waived report carrying **no** field at all — the card's own edge case — cannot reach the loop: it is absent from `post`, so `sorted(set(TIER_ROW_EXCEPTIONS) - justified)` is non-empty and the bijection assertion fails **before** `rows_by_report[record]` could raise `KeyError`. Loud, as the card asked.

**Residual worth knowing, not a finding.** For a report whose field is a paragraph or a table, `tier_rows()` returns the whole block as **one** row, so any waiver for such a report is necessarily field-wide and both the uniqueness and the `unwaived` assertions pass vacuously. Three post-rule reports have that shape today (`…-2345.md` ×2, `…-0030.md` ×2); none is defective, so no such waiver exists and there is nothing to fix.

**CLAUDE.md's claim, checked rather than trusted.** The gotcha now says the fourth defang path "is now closed". `IV2-P5` and `IV2-P6` confirm it. The **fifth** is `IV2-P13` and is open — see `IV-03`.

**Architecture:** ✅ test-only.

---

### IMPL-3 — An assertion pins the clause, not the paragraph ✅

**Status:** Implemented as specified, and the shrink stopped exactly at the point where each fragment is still unique.

**DoD checklist:**
- [x] Each pin materially shorter; total well under 437 B — **126 B** (19 + 33 + 42 + 32) against a 474 B branch, 26.6%
- [x] Each fragment asserted unique, not merely present — `assertEqual(reference.count(label), 1)` per label under `subTest`
- [x] `IV-P1` still reddens the test by name — `IV2-P7`, match
- [x] An editorial rewording preserving all four labels stays green, declared as a green control — `IV2-P8`, `green-control`
- [x] Suite, ruff, mypy green

**Uniqueness and deletion sensitivity, measured both ways.** Each of the four labels occurs exactly once in the whitespace-normalized `references/runtime-execution.md`, and **all four drop to 0** when the 474 B branch is deleted — so no pin is satisfiable by unrelated text surviving the deletion. The margin is real but thin by design: `strongest available option` alone occurs **3** times (the off-scale branch, the unmappable-tier rule at line 96, the generic-runtime rule at line 132), which is why the pin carries the `resolves to the` prefix; `off-scale` alone occurs twice. Semantic inversions are caught — negating any of "is not a resolution", "resolves to the strongest available option" or "never folded into the model half" takes that label's count to 0.

**What the shrink does not buy.** Nothing asserts the four labels are in the same sentence, paragraph or section, so a rewrite that scatters them across the file passes. That was equally true of the 437 B version and is inherent to `assertIn`-shaped pinning; it is not a regression and not carded.

**Architecture:** ✅ test-only; `references/runtime-execution.md` untouched, as the card required.

---

### IMPL-4 — A gate over the round's own artifacts is measured with them staged ✅

**Status:** Implemented in `start-impl/SKILL.md` (Round 2) and completed in `impl-verify/SKILL.md` (Round 3, item 4), both guarded.

**DoD checklist:**
- [x] `start-impl/SKILL.md` states the stage-then-re-run ordering at its report step — line 384, immediately before its lossless-check paragraph
- [x] The one-line generalization is present and is not a restatement — "Any gate whose input includes the round's own artifacts is measured with those artifacts staged, never only before they exist on disk." names the class, where the first sentence names this gate
- [x] A named test reddens when either is deleted; revert probe recorded — four probes, `IV2-P9`..`IV2-P12`, each reddening exactly one test
- [x] Byte delta measured and handed to `IMPL-5` — `start-impl/SKILL.md` 23,756 → 24,188 B = **+432 B** against `9e31347`, exactly the figure `IMPL-5` recorded
- [x] Suite, ruff, mypy, `skill_payload_budget.py` green — budget `ok` for all 20 skills, `start-impl` 24,188 B against the 30,000 B target

**Consistency of the two paragraphs.** Byte-identical, five lines each, and identically placed — immediately before each skill's "Run the lossless check before …" paragraph. `impl-verify/SKILL.md` grew by the same **+432 B**. Independence is measured, not assumed: each of the four deletions reddens its own file's test and only that test.

**The gap this verification closed.** The round specified `IMPL-4-P3` and `IMPL-4-P4` for the `impl-verify` half and recorded them as `valid (validated only — not executed)`, so the claim that the `impl-verify` guard can fail was, at commit time, unmeasured. Executed here as `IV2-P11`/`IV2-P12`: both match. The card's substance is sound; the record was short, which `IV-04` carries.

**Architecture:** ✅ instruction files plus their contract assertions, in the same card, per CLAUDE.md's sixth shape.

---

### IMPL-5 — Round integration and the authorized version bump ⚠️

**Status:** The substance is right and independently reproducible; the report that certifies it omits the evidence for three of its eight DoD items.

**DoD checklist:**
- [x] All five family maxima re-derived and recorded to the byte; `review` confirmed unmoved — re-derived here with `invocation_bytes()` over `families.json`, all five equal to the fixture: `review` 55,684 (`extended-code-review`), `delivery` 74,547 (`start-impl`), `experience` 110,564 (`conversion-review`), `design` 46,190 (`design-prototype`), `memory` 57,531 (`vault-review`). `impl-verify` measures 60,832 B, the figure the report's Warnings section names, 13,715 B under `start-impl`
- [x] The gate block was run with the implementation report staged, and the report says so explicitly — the prose claim is present twice (Summary, Deviation 5). The committed state is consistent with it: `…-1342.md` is in the guard's subject set and passes
- [ ] Full gate block green including the Node block — **no recorded evidence in the report.** Re-run here and green: 292/292, coverage 93% / 83%, ruff format + check, mypy, shellcheck, `skill_payload_budget.py`, Node `89/89 pass`. The substance holds; the record does not (`IV-01`)
- [ ] `finding_guard.py check` ok against `HEAD` and against `9e31347` — **not recorded anywhere in the report.** Re-run here: `ok (124 findings, 125 cards, 9 open)` against both bases (`IV-01`)
- [ ] `## Probe results` carries one row per probe with its set difference and `ran=N` — **two rows record a count** (`6 tests (ran=54)`, `5 tests (ran=54)`) instead of the reddened set, and **two rows were never executed** (`IV-04`)
- [x] `version.txt` is `5.10.1`, `CHANGELOG.md` has its entry, the bump commit is tagged `v5.10.1` — all three confirmed; the CHANGELOG entry describes all four substantive cards accurately
- [x] The `Reasoning tier applied` field names a model and an effort per workstream — confirmed by the round's own guard: `…-1342.md` contributes 4 resolving rows, all naming a model
- [x] If the suite is not green, the bump does not happen — the suite is green and the bump happened

**The dangling reference.** `…-1342.md` points at "Part 5 / Gate results below" three times — Summary line 6, Mutation-score line 19, `IMPL-5`'s own Card-results row line 31 — and again at "see Part 5 / Gate results below" in Deviation 5. The report's headings are Summary, Card results, Probe results, Architectural changes, Warnings, CLAUDE.md Changes Made, Deviations from plan, Failed / skipped cards, Follow-up, Handoff. **There is no Part 5 and no Gate results section.** The word `finding_guard` does not appear in the report at all; neither does `ruff`, `mypy`, `shellcheck` or `npm`. The report is committed and immutable, so this travels forward as `IV-01` rather than being repaired.

**Architecture:** ✅ fixture, `CLAUDE.md`, `version.txt`, `CHANGELOG.md` — the scope the card names.

---

## Holistic audit

### Consistency across cards — ✅

Four cards write one file (`tests/test_lightweight_contract.py`) and the serialization the guide planned held: `IMPL-1`'s predicate rewrite is what `IMPL-2`'s uniqueness assertion runs against, and `IMPL-2`'s waiver-row constant is read by `IMPL-1`'s fixtures through `DESCRIBED_MODEL_ROW`. No duplication was introduced — `names_a_model()` remains the only model vocabulary and `VENDOR_MODEL_NAMES` is not forked. `IMPL-4`'s two paragraphs are byte-identical rather than paraphrased, which is why one payload string validates in both files.

### Regressions — ✅

292/292 green on the current tree, up from 285 with 2 failures at the guide's base. Node 89/89. `finding_guard.py check` ok against `HEAD` and `9e31347`. No card an earlier committed report marked `verified` is downgraded here, so no `IV-nn` downgrade row is owed. The staged sibling artifact `…-verify-report-20260804-1416.md` is already a subject of the content guard (it enters `post` and contributes 3 resolving rows, all naming a model) and passes — which is itself the first live demonstration that `IMPL-4`'s rule works on a verify-report, not only an implementation report.

### Missed aspects — ✅

`IV-04` of the source report was deliberately left below the filter and remains `unplanned` in `finding_guard.py open`; nothing in this round touched it, correctly. `OP-01` and `OP-02` are no longer open — the sibling re-verification closed them, exactly through the `## Re-verification` path the guide specified. The open set is 9: the five source `IV-nn` this round implements (still `not verified` until this report lands), `IV-04`, `…-1041.md#IV-02`/`#IV-03`, and `…-1416.md#IV-01`.

### Implementation cleanliness — ⚠️

No debug code, no commented-out blocks, no TODOs added. Comments are unusually thorough and were checked against behaviour rather than read: the `TIER_ROW_EXCEPTIONS` comment now describes what is enforced, and the retired `EFFORT_CLAIM` rationale is gone. The one blemish is documentary and is `IV-01`: an implementation report whose central process claim points four times at a section it does not contain.

### Quality metrics — ✅

`references/finding_guard.py` 93% (floor 82), `tools/*` 83% (floor 47), of which `tools/probe_runner.py` 81% and `tools/skill_payload_budget.py` 95%. No production Python changed this round, so there is no per-file delta to compare; both project-wide gates are unmoved and above floor. Node coverage ratchet not re-run — no file under `design-prototype/` changed in this iteration (`git diff --stat 9e31347..e3f5947 -- design-prototype` is empty).

### Security & performance of new code — ✅

Test-only and prose-only changes. The three new regexes are linear and bounded; `resolves_a_tier` runs once per row over a corpus of 20 reports and the module's runtime is unchanged (11.9 s for 292 tests). `paths_added_before()` still costs two git calls, not one per path.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Missing evidence | ⚠️ med. | IMPL-5 | `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-impl-report-20260804-1342.md:6,19,31,128` | **The round's implementation report refers four times to a "Part 5 / Gate results" section that does not exist in it.** Its headings are Summary, Card results, Probe results, Architectural changes, Warnings, CLAUDE.md Changes Made, Deviations from plan, Failed / skipped cards, Follow-up, Handoff. The strings `finding_guard`, `ruff`, `mypy`, `shellcheck` and `npm` appear nowhere in the report, so `IMPL-5`'s DoD items *"Full gate block green including the Node block"* and *"`finding_guard.py check` ok against `HEAD` and against `9e31347`"* have no recorded evidence, and the claim that the gate block ran **with the report staged** rests on a prose sentence pointing at a missing section. Re-run independently here, every gate is green and both `check` bases return `ok (124 findings, 125 cards, 9 open)` — the substance is sound and only the record is absent. The report is committed and immutable, so it cannot be repaired. | The template already reserves a place for this; the gap is that nothing checks it. Give the implementation-report template a named gate-results section and assert in `tests/test_lightweight_contract.py` that a report's internal cross-references (`Part N`, `… below`) resolve to a heading the same file carries — a dangling self-reference is mechanically detectable and would have failed before the commit, which is the whole asymmetry `IV-06` bought. Do **not** edit `…-1342.md`. |
| IV-02 | Unguarded artifact | ⚠️ med. | IMPL-5 | `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py:727` | **The family maxima every integration round re-derives are never compared to a measurement.** `measured_max_bytes` is read in exactly one assertion — `assertGreater(spec["ceiling_bytes"], spec["measured_max_bytes"])` — which compares two numbers from the same fixture; `measured_max_skill` is read by no test at all. `IV2-P14` changes `delivery.measured_max_bytes` from 74,547 to 60,000, 14,547 B from the truth, and the suite stays green. This round's figures happen to be correct — all five re-derived here match to the byte — but that is the author's care, not a property of the repository. This is CLAUDE.md's sixth vacuous shape (*text that ships with no guard at all*) applied to a number the process re-derives every round, and a recorded-figure error of exactly this class has already caused one planning error here (the 1741 guide naming `design` where `review` was binding). | Assert the recorded pair against the derivation: for each family, `max(invocation_bytes(s) for s in skills)` equals `measured_max_bytes` and its argmax equals `measured_max_skill`. That makes the mandatory re-measure a gate rather than a habit — a round that grows a mandatory-path file and forgets to re-record goes red instead of shipping a stale rationale. |
| IV-03 | Vacuous-guard path | ⚠️ med. | holistic / IMPL-2 | `tests/test_lightweight_contract.py` — `TIER_RULE_COMMIT`, `paths_added_before()`, `NamedModelInReportsTests.reports()` | **A fifth way to defang the content guard, and unlike the other four it silences the whole thing at once.** `reports()` calls `skipTest` when `paths_added_before()` returns `None`, which happens whenever the boundary SHA does not resolve. `IV2-P13` changes `TIER_RULE_COMMIT` from `"cc3ca4d"` to an unresolvable SHA: all three corpus tests skip, **nothing reddens**, and the suite reports OK. Both report floors, the tier-row floor and the exception bijection stop running — every mechanism CLAUDE.md names as the alarm lives inside the tests that skipped. It is distinct from the recorded third path: moving the boundary to a *valid* later commit shrinks the post set and `POST_RULE_REPORT_FLOOR` can catch it, whereas an unresolvable boundary means no floor executes. The skip is legitimate in a shallow clone, so the two cases are indistinguishable from the suite's output. | Separate "no work tree" from "boundary unresolvable in a repository that has one": when `tracked_markdown_records()` succeeds, an unresolvable `TIER_RULE_COMMIT` is a failure, not a skip. Add the fifth path to CLAUDE.md's list with its probe. |
| IV-04 | Probe record | ⚠️ med. | IMPL-5 | `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-impl-report-20260804-1342.md:39-50` | **Four of the twelve recorded probe rows do not carry what the contract requires.** `PROBE-1-FALSE-POSITIVE` and `PROBE-2-FALSE-NEGATIVE` record `6 tests (ran=54)` and `5 tests (ran=54)` — a **count**, where CLAUDE.md says *"Record the reddened **set difference**, never the raw failure total"* for exactly the reason that a number cannot be reproduced from the artifact alone. `IMPL-4-P3`/`-P4` record `valid (validated only)` / `not executed`, so the `impl-verify` half of `IMPL-4` shipped with its falsifiability specified but unmeasured. Both are recoverable and were recovered here — the false-positive revert reddens a set of exactly 6 named tests (`IV2-P1`) and the two unexecuted probes match (`IV2-P11`, `IV2-P12`) — but recovery took an independent session, which is the cost the rule exists to avoid. | The delivery templates already say "set difference, never a raw total". Make it checkable: assert that every row of a `## Probe results` table whose verdict is `match` names at least one `test_`-prefixed identifier in its reddened column. A count then fails at authoring time. Separately, a probe an agent is instructed not to execute belongs in the integrator's own probe run, not in the table as `not executed`. |
| IV-05 | Guard design | 💡 low | IMPL-1 | `tests/test_lightweight_contract.py` — `TIER_NAME_RESOLVED`, `COORDINATE_BOUND_TO_VALUE`, `COORDINATE_IDENTIFIED` and their comment | **The predicate is still a vocabulary match; the comment above it says it is not.** All three shapes are anchored on one of six words — `high`/`standard`/`economy` or `tier`/`model`/`effort`. The comment claims *"The trigger is **resolution**, not vocabulary"* and *"a row may call the effort coordinate whatever it likes and is still read as a resolution"*; the second claim holds only while the row keeps a definite reference to *the model* or *the tier*, or a calibration tier name. Rename **both** halves and the `IV-02` defect returns: `**Integration** — the reasoning level this session runs at, as the operator stated it when asked: **`ultracode`**.` resolves nothing, names no model, and passes. `IV2-P15` plants that shape in a committed report and the suite stays green. This is strictly harder to hit than the one-word swap `IV-02` measured — the escaping row no longer claims to resolve a model at all, and the unwaivable whole-field check still requires the field to name some model somewhere — so it is a residual, not a regression. | Two options, and the cheaper one is honest wording: correct the comment to say the predicate reads a small fixed vocabulary in resolved positions, so the next reader does not over-trust it. If the shape is worth closing, the trigger that survives renaming is the **row's position in the field** — a nested bullet under `Reasoning tier applied` that is not the lead-in and not a closing summary is a row that owes both coordinates — which is a different design, not a fourth regex. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-01` | whether every `Part N` / `… below` self-reference in a tracked implementation or verification report resolves to a heading that report carries | `grep -n "Part 5\|Gate results" …-1342.md` against `grep -n "^## " …-1342.md` | 4 references, 0 matching headings; `finding_guard`, `ruff`, `mypy`, `shellcheck`, `npm` each occur 0 times in the report |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-02` | whether a wrong `measured_max_bytes` in `context-budget.json` reddens anything | re-run `IV2-P14` (`delivery.measured_max_bytes` 74547 → 60000, `python3 -m unittest tests.test_skill_behaviour`) | `green-control` — nothing reddens, ran=43 |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-03` | whether an unresolvable `TIER_RULE_COMMIT` reddens anything | re-run `IV2-P13` (`"cc3ca4d"` → `"cc3ca4d0ffffff"`, `python3 -m unittest tests.test_lightweight_contract`) | `green-control` — nothing reddens, ran=56, three corpus tests silently skip |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-04` | the number of `## Probe results` rows in `…-1342.md` whose verdict is `match` and whose reddened column names no `test_` identifier | read the table at `…-1342.md:39-50` | 2 of 10 `match` rows (`PROBE-1-FALSE-POSITIVE`, `PROBE-2-FALSE-NEGATIVE`), plus 2 rows recorded `not executed` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md#IV-05` | whether a tier row that renames both coordinate words is read as a resolution | re-run `IV2-P15`, or evaluate `resolves_a_tier("**Integration** — the reasoning level this session runs at, as the operator stated it when asked: **\`ultracode\`**.")` in-process | `False` — the row escapes; `IV2-P15` is a `green-control` at ran=56 |

## Recommendation

⚠️ **Requires fixes** — 5 findings, none critical, and the round's substance is sound. Four of five
cards verify outright and the fifth is `partial` only in its record: every figure `IMPL-5` claims was
re-derived here and matched to the byte, every gate it says it ran is green when re-run, and the
version bump, CHANGELOG entry and tag are all correct. What is missing is the evidence section the
report points at four times, and two probe rows that record a count where the contract asks for a
set. Two of the five findings (`IV-02`, `IV-03`) are the same class one level up — mechanisms this
repository relies on every round that nothing would notice going silent.

Run `/impl-guide docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md`
to generate fix cards. `IV-01` and `IV-04` are one card: both are "the delivery record does not carry
what the contract says it carries", and one assertion over `## Probe results` plus one over report
self-references closes them together.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED and remove:** nothing — the previous round's Known Issue (*the suite is red at `HEAD`*) is already absent from `CLAUDE.md` and the suite is 292/292 green.
- **ADD:** the content guard has a **fifth** silent defang path — an unresolvable `TIER_RULE_COMMIT` makes `paths_added_before()` return `None` and every corpus test `skipTest`s, so both floors and the exception bijection stop running with nothing red (`IV2-P13`).

### Pattern Clarifications
- `## Gotchas`, the content-level-guard entry: the sentence now says the fourth path "is now closed". That is measured and true (`IV2-P5`, `IV2-P6`). Add the fifth path in the same entry rather than leaving the list reading as exhaustive at four.
- `## Conventions`, the staging rule added this round: it is correct and guarded in both skills. Worth one clause on **what "measured with the artifact staged" has to leave behind** — the gate block's own results, in the report, not a cross-reference to a section nobody wrote.

### New Patterns to Document
- **A recorded measurement that a round re-derives every time is a guard candidate, not a note.** `context-budget.json`'s `measured_max_bytes` is re-derived by an integration card in every round and compared to nothing; `IV2-P14` shows a 14,547 B error ships green. The general rule: if a card's DoD says "re-derive X and record it", something must compare the record to the derivation, or the DoD is honour-system.

## Suggested Memory Updates

- A deviation from a card's literal instruction is worth **measuring** rather than accepting or rejecting on the agent's argument. Here the agent departed from a two-shape predicate to a three-shape one and wrote a paragraph defending it; re-deriving the corpus under the card's literal wording showed the deviation was not a preference but the only way the card's own fourth DoD item could hold. The measurement took one script and settled it in both directions.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md`

## Handoff
- Source: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-impl-report-20260804-1342.md`
- Scope: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-1`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-2`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-3`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-4`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md#IMPL-5`, IV-01, IV-02, IV-03, IV-04, IV-05
- State: `partial`
- Evidence: `e3f5947; python3 -m unittest discover -s tests -t . — 292 tests, OK; 15 probes re-specified and executed, 12 match / 3 declared green controls, tree restored byte-for-byte; finding_guard check ok (124 findings, 125 cards, 9 open) against HEAD and 9e31347`
- Next: `/impl-guide docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246-verify-report-20260804-1438.md`
