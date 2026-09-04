*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** `none` — the guide declares no Goal package; re-measured from the guide text, not copied
**Source:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md`, `none`

## Verification moment
- **Date:** 2026-09-04 19:00:18
- **Branch:** worktree-wf_6994720b-b01-2
- **Commit:** `0ff5b5db48b754a31b93b61346ead3f5a61e30be` — report: six of the merged-review-v6 verification findings [IMPL-1..IMPL-6]
- **Impl guide:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md
- **Implementation report:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`, `#IMPL-7`, `#IMPL-8`, `#IMPL-9` — 9 refs, matching the implementation report's `## Card results` row for row
- **Source reports:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier rung `high` / start profile `default` / model `claude-opus-5` / effort `xhigh`, both halves read from this sub-agent's own native launch record rather than assumed or inherited — `tools/protected_runtime_record.py` `read_launch_coordinates('claude', …)` over that record returns `{'accepted_model': 'claude-opus-5', 'accepted_effort': 'xhigh', 'no_history_run_id': 'aa264d2986e22659e', 'issued_at': '2026-09-04T16:45:02.171Z'}`. The implementing rungs the guide asked for are `high` for `IMPL-1` and `IMPL-9` and `standard`/`economy` for the six splits; what they resolved to at delivery time the implementation report itself records as `unavailable` (its `## Deviations from plan` item 1). This verifier's rung is therefore at least as strong as the implementing rung on the half that resolves, and is never `economy`.
- **Protected admission:** `resolved_model=claude-opus-5` · `resolved_effort=xhigh` · `no_history_run_id=aa264d2986e22659e` · `expected_base=0ff5b5db48b754a31b93b61346ead3f5a61e30be` · `execution_owner=verifier:gate-readers-1900` · `verdict_owner=verifier:gate-readers-1900` — issued at `2026-09-04T16:45:02.171Z`, produced by `python3 tools/protected_runtime_record.py --runtime claude --native <this agent's own JSONL> --state <state.json>` and accepted by `python3 tools/protected_runtime_record.py --validate <produced.json>`, which printed the literal `valid` (exit 0) **before** this section was written. The native record is this sub-agent's own workflow transcript, identified by its recorded working directory matching this worktree exactly rather than by a text search for the guide path — a search for the guide path alone matches a sibling verifier's transcript too, because the orchestrator's prompt lists all seven. Canonical bytes below.
- **Routing receipt:** source open set `160` at this commit (`python3 references/finding_guard.py check --root . --base HEAD` → `ok (978 findings, 948 cards, 160 open); 867 artifacts in scope, 867 Git-visible, 0 changed since the base`, exit 0); route `independent verification` / `final` per `references/runtime-execution.md` `## Task-class routing policy`; authority — freshly launched sub-agent in its own isolated worktree; capability floor met (macOS, Python 3.14.5, `markdown_it` and `coverage` resolving from the ambient `PYTHONPATH`); expected base `0ff5b5db48b754a31b93b61346ead3f5a61e30be`; started HEAD `0ff5b5db48b754a31b93b61346ead3f5a61e30be`, re-read after every mutation batch and never observed to differ; workspace — the isolated worktree this agent was given, reached by the prescribed fast-forward from an ancestor, with no managed probe worktree allocated; execution owner `verifier:gate-readers-1900`; verdict owner `verifier:gate-readers-1900`; no fallback and no escalation were taken.
- **Cost vector:** tokens — `unavailable`; this runtime reports no per-agent token total to a sub-agent. Money — `unavailable`, same reason. Wall clock — 18:36 to 19:00 local, about 24 minutes, of which the four in-worktree mutation walks and the targeted module runs are the dominant cost; no whole-tree run was taken, because no verdict here needed one. Coordination — none; this verifier ran alone and launched no sub-agent. Local counts: 5 test modules re-run directly, 4 apply/run/restore mutation walks executed, 9 readers re-run verbatim. Prompt/context bytes read by this session from the repository: guide 71,823 B, implementation report 22,907 B, for 94,730 B of artifact text (`wc -c` on the exact paths).
- **Managed-probe capacity evidence:** `not applicable` — no managed workspace was allocated. Every mutation below is an in-worktree apply/run/restore inside this agent's own isolated worktree, each bounded by an explicit `timeout`, each guarded by an assertion that the text actually changed before the run, and each restored from a copy taken before the edit with the restoration proved by `shasum -a 256` equality or by an empty porcelain status.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated.
- **Source-integrity evidence:** before — this worktree's head fast-forwarded from `ad535d725f7b1cf7d554490ba93410717676c511` to the admitted base `0ff5b5db48b754a31b93b61346ead3f5a61e30be` by the prescribed fast-forward-only merge, porcelain status empty. During — the only working-tree modifications were the four mutation targets named in `## Falsifiability samples`, each restored immediately after its bounded run. After — porcelain status empty again, head unchanged at `0ff5b5db48b754a31b93b61346ead3f5a61e30be`. No branch, ref, tag, remote or configuration was created, deleted or modified; nothing outside this worktree was touched; no push was made. Before/after tracked-byte totals are `unavailable` — no pre-run reading was taken, and the empty porcelain status is what stands in its place.
- **Final post-join global audit:** `not applicable` — `references/scratch_workspace.py audit` was not run because no managed workspace was allocated by this pass, so the audit's subject is empty by construction. The equivalent evidence is the empty porcelain status recorded above.

## Protected independent admission

```json
{"admission_started_at":"2026-09-04T16:45:02.171Z","admitted_writer_rows":[{"final_head":"0ff5b5db48b754a31b93b61346ead3f5a61e30be","joined_at":"2026-09-04T16:45:00.058Z","owner":"aa264d2986e22659e","terminal_state":"blocked","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["aa264d2986e22659e"],"execution_owner":"verifier:gate-readers-1900","expected_base":"0ff5b5db48b754a31b93b61346ead3f5a61e30be","issued_at":"2026-09-04T16:45:02.171Z","no_history_run_id":"aa264d2986e22659e","verdict_owner":"verifier:gate-readers-1900"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 9 |
| ✅ Implemented | 3 (33%) |
| ⚠️ Partial | 6 (67%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 65 |
| DoD points met | 53 (82%) |
| Tests required | 9 |
| Tests existing | 9 (100%) |
| Tests passing | 5 / 5 modules re-run directly |
| Falsifiability samples recorded | 9 of 9 walked cards — 4 carrying an executed mutation, 5 declaring `0` sampled with the reason |
| Branch coverage (changed files) | N/A — no coverage run was taken by this pass; the once-per-artifact bound and an unchanged tree make a second combined run inadmissible, and no verdict here rests on a percentage |
| Mutation score (changed files) | N/A — no mutation tool is configured; 4 in-worktree apply/run/restore walks stand in, 3 `match`, 1 declared negative result |
| New findings (holistic audit) | 9 |

## Completion score: 67%

Calculate: (3 * 1.0 + 6 * 0.5) / (9 - 0) * 100 = 66.7%, reported as 67%.

The six `partial` verdicts are **not** a claim that the six reader splits are missing. Every one of
them is present and works: I measured each module's declared-class census myself and proved the
narrowing end to end in real subprocesses. What is missing is the evidence two DoD bullets of each
of those six cards require to be *recorded in the implementation report*, and that report records
neither. The distinction matters, so it is stated here rather than left to be inferred from a
one-word outcome.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1` | verified | `364a309`. Every DoD bullet re-measured first-hand. `tests/gate_scope.py` exists (11,999 B) and is **not** collected: the runner's own `discover_modules(ROOT)` returns 55 modules, `tests.gate_scope` absent, `tests.test_gate_scope` present, under `DISCOVER_PATTERN` `test*.py`. No reader lost tests — per-module `def test_` counts at the guide base against this commit are 281→285, 205→211 and unchanged for the other five. All seven `markdown-*` commands carry the selector and receive the staged subject, and the executable body of `commands_for_gate_ids` names **no** `GateId` member at all; `_argv_sha256` is byte-identical before and after binding for all seven readers. Every malformed `LIFECYCLE_GATE_STAGED_PATHS` shape refuses (malformed JSON, bare string, empty array, absolute path, `..`, backslash, empty entry), unset returns `None` rather than an empty set, and a selector naming `corpus-sweep` refuses instead of running whole. The vocabulary reconciliation is alive: sample `F-01` turns it red by name on three subtests. `tests.test_gate_scope` 39 tests OK. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-2` | partial | `4225b23`. The split is real and I measured it: `tests.test_finding_guard` carries **285** tests — 14 `staged-artifact`, 6 `corpus-sweep`, 265 `whole-tree`, **0 undeclared**, 0 multi-class — and the staged-artifact gate selects **20** of them, strictly smaller than the total. The card's fourth DoD bullet holds: the source `Read how` no longer counts this module and `control_report_reader_excluded` is still `True`. Two DoD bullets are unmet, both of them requirements on the implementation report: bullet 1 asks for this census *recorded in the implementation report with the exact command*, and bullet 3 asks for narrowing *demonstrated* by a named staged-artifact defect caught under the selector and a committed-artifact defect left green. The report carries neither — `census` and `undeclared` occur **0** times in it. `IV-02`. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-3` | partial | `faadfa5`. Census measured by me: `tests.test_runtime_execution_contract` carries **211** tests — 148 `staged-artifact`, 10 `corpus-sweep`, 53 `whole-tree`, **0 undeclared** — staged selection **158**. The guide-plan sweeps narrowed rather than vanished: they are declared `corpus-sweep`, which by the mechanism's own `SCOPE_GATES` resolves to both gates, so they run in the staged gate over the staged subject and in the whole-tree gate over the corpus. Same two report-side DoD bullets unmet as `#IMPL-2`. `IV-03`. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-4` | partial | `b01ea67`. Census measured by me: `tests.test_falsifiable_card_contract` carries **107** tests — 81 `staged-artifact`, 7 `corpus-sweep`, 19 `whole-tree`, **0 undeclared** — staged selection **88**. The total matches the guide's recorded 107 exactly. Same two report-side DoD bullets unmet. `IV-04`. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-5` | partial | `0ab9e85`. Census measured by me: `tests.test_lightweight_contract` carries **78** tests — 39 `staged-artifact`, 19 `corpus-sweep`, 20 `whole-tree`, **0 undeclared** — staged selection **58**. Proved end to end in real subprocesses: unset 78, `LIFECYCLE_GATE_SCOPE=staged-artifact` 58, `whole-tree` 39, and 39 + 19 = 58 and 20 + 19 = 39 reconcile the census to the observed selection exactly. Same two report-side DoD bullets unmet. `IV-05`. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-6` | partial | `0ca2b61`. Census measured by me: `tests.test_goal_loop_contract` carries **34** tests — 13 `staged-artifact`, 6 `corpus-sweep`, 15 `whole-tree`, **0 undeclared** — staged selection **19**. The total matches the guide's recorded 34 exactly, and the live baseline sweeps are declared `corpus-sweep` so they survive in both gates. Same two report-side DoD bullets unmet. `IV-06`. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-7` | partial | `77f634f`. Census measured by me: `tests.test_review_cycle_change_brief_contract` carries **40** tests — 34 `staged-artifact`, 1 `corpus-sweep`, 5 `whole-tree`, **0 undeclared** — staged selection **35**. Proved end to end in real subprocesses: unset 40, staged 35, whole-tree 6, with the single sweep counted in both, which reconciles to the census exactly. Same two report-side DoD bullets unmet. `IV-07`. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-8` | verified | `c8ccefd`. The strongest card of the nine and the one that carries the class. The source `Read how` re-run verbatim at this commit returns `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}`. `_markdown_reader_modules` derives its set from `GATE_COMMANDS` by the `markdown-` gate-ID prefix and writes no module name; an AST test asserts no string literal names one. The negative control holds unmodified: `tests/test_report_content_contract.py`, untouched by this guide, passes the derived property with **0** defects and its own census is 263 tests, 0 undeclared. Bullet 4 — "removing the mechanism from any one real reader reddens the check and the failure names that module" — I re-created rather than accepted: sample `F-03` disabled `load_tests` in the review-cycle reader and the check failed with `tests/test_review_cycle_change_brief_contract.py: declares no load_tests; runs whole in both gates`, naming the module exactly. `MarkdownReaderClassClosureTests` 7 tests OK unmutated. |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-9` | verified | `5452316`. The source `Read how` re-run verbatim returns `{'subjects': 6, 'gate_scope_subjects': 2, 'control_admission_gate_not_counted': False}`. The control's flip from `True` to `False` is **confirmed as predicted, not treated as a failure**: the card's own Reading-at-guide-time note states in writing that the control "reads `True` only while `gate_scope_subjects` is `0`, so after this card the control cell is no longer meaningful", and names the subject count plus the new lens's tests as the substitute evidence — both of which I measured. `references/tests-review-areas.md` carries six numbered subjects, the sixth being `### 6. Gate scope — can a gate that certifies one artifact narrow to it`, and `tests-review/SKILL.md` says "the six subjects". Sample `F-02` turned **12** tests red, not the 5 the implementation report claims on byte-identical inputs — a stronger guard than was reported, recorded as `IV-08`. `tests.test_tests_review_contract` 71 tests OK unmutated. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md`
- Attempted set: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`, `#IMPL-7`, `#IMPL-8`, `#IMPL-9`
- Re-measured set: the attempted set; no previously verified card exists, this being the first verification of this guide
- Cumulative verified set: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1`, `#IMPL-8`, `#IMPL-9`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No card of this guide allocated a managed workspace and this verifier allocated none either, so the
table is deliberately empty rather than absent. The falsifiability evidence is the four in-worktree
apply/run/restore walks recorded in `## Falsifiability samples`, each executed by this verifier at
this commit.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1` | 39 | 5 — `F-01`, whole-module run of `tests.test_lifecycle_gate_dispatch` under the mutation | `tests/gate_scope.py` `CORPUS_SWEEP_SCOPE = "corpus-sweep"` → `"corpus-sweep-RENAMED"` | `test_the_selector_vocabulary_matches_the_reader_that_reads_it`, `test_every_real_reader_passes_the_derived_property`, `test_a_fabricated_eighth_gate_with_no_mechanism_reddens_the_check`, `test_removing_the_mechanism_from_a_real_reader_reddens_the_check_by_name`, `test_the_seventh_reader_is_an_unmodified_negative_control` | byte-identical — sha256 `533c0ec87be51dc536d763f05eaf250a89e5a5316d4f2c062f629dce73ae56be` before and after |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-9` | 71 | 12 — `F-02`, whole-module run of `tests.test_tests_review_contract` under the mutation | `references/tests-review-areas.md` `### 6. Gate scope` → `### 6. Lane cost` | `test_a_hand_written_module_list_as_the_reading_is_caught`, `test_allowing_a_deletion_remedy_is_caught`, `test_collapsing_the_two_readings_into_one_verdict_is_caught`, `test_dropping_the_declared_versus_inferred_reading_is_caught`, `test_dropping_the_no_declared_gates_branch_is_caught`, `test_dropping_the_whole_suite_by_design_branch_is_caught`, `test_removing_the_boundary_is_caught`, `test_removing_the_derivation_is_caught`, `test_removing_the_no_mechanism_refusal_is_caught`, `test_removing_the_unnarrowed_set_output_is_caught`, `test_the_gate_scope_subject_is_complete`, `test_the_subject_imports_no_identifier_of_this_repository` | byte-identical — sha256 `c88cec32e43173915d4c9a70944f6c2a51b89721cc38da99680fa47d29d122b7` before and after |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-8` | 7 | 2 — `F-03`, `MarkdownReaderClassClosureTests` run under the mutation | `tests/test_review_cycle_change_brief_contract.py` `load_tests = gate_scope_load_tests()` → `# load_tests removed by verifier probe` | `test_every_real_reader_passes_the_derived_property`, `test_removing_the_mechanism_from_a_real_reader_reddens_the_check_by_name` — both naming `tests/test_review_cycle_change_brief_contract.py` in the failure text | byte-identical — restored from a pre-mutation copy, porcelain status empty afterwards |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-7` | 39 | 0 — `F-04`, the same mutation as `F-03` measured against the **source reading** instead of the tests | `tests/test_review_cycle_change_brief_contract.py` `load_tests = gate_scope_load_tests()` → `# load_tests removed by verifier probe` | — | byte-identical — same restore as `F-03`, porcelain status empty afterwards |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-2` | 285 | 0 — no separate mutation of this module; its declarations are consumed through the shared constants `F-01` renames, and `F-03` is the general removal case measured on a real reader | — | — | — |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-3` | 211 | 0 — as `#IMPL-2`; this card's own evidence is the census plus the live dispatcher run, neither of which is a mutation | — | — | — |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-4` | 107 | 0 — as `#IMPL-2` | — | — | — |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-5` | 78 | 0 — as `#IMPL-2`; the end-to-end subprocess runs are this card's substitute evidence | — | — | — |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-6` | 34 | 0 — as `#IMPL-2` | — | — | — |

`F-04` is the sample that matters most and its empty set is the finding, not a miss: it is a
**declared negative result**. With the mechanism disabled the module demonstrably runs all 40 tests
under the staged-artifact selector instead of 35, yet the guide's and the implementation report's
shared `OP-01` reading still returns `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0,
'control_report_reader_excluded': True}` — unchanged and clean. `IV-01`. `F-03` is the same mutation
measured against `#IMPL-8`'s derived check, which does catch it and names the module; the pair
together is what shows where the real evidence lives.

`F-01` is recorded against `#IMPL-1` because the constant it renames is `#IMPL-1`'s. Its measured set
lands entirely in `tests.test_lifecycle_gate_dispatch`; `tests.test_gate_scope` alone stays green
under it (39 tests OK), because every reader declares through the imported constant rather than a
string literal, so renaming the constant's value is transparent to the declarations and visible only
to the reconciliation that compares the three vocabularies. The implementation report names both
modules on this walk and is right to; the finer attribution is recorded here because a reader
checking only `tests.test_gate_scope` would wrongly conclude the mutation is inert.

---

## Per-card verification

### IMPL-1 — One shared gate-scope mechanism, and a dispatcher that binds the selector by declaration ✅

**Status:** Verified in full; every one of the seven DoD bullets was re-measured first-hand rather than read off the report.

**DoD checklist:**
- [x] `tests/gate_scope.py` exists, importable, **not** collected — `discover_modules(ROOT)` returns 55 modules with `tests.gate_scope` absent and `tests.test_gate_scope` present
- [x] Every reader runs its full count with no selector — no module lost tests; two grew (`+4`, `+6`) from later cards
- [x] Six previously unscoped commands carry the selector, and the binding names no gate by identity — the executable body of `commands_for_gate_ids` contains zero `GateId` member names; the rule is `any(name == GATE_SCOPE_ENVIRONMENT for name, _ in env)`
- [x] Every malformed `LIFECYCLE_GATE_STAGED_PATHS` shape raises rather than narrowing — seven refusal shapes each measured, unset returns `None` and not an empty set
- [x] The vocabulary equals the dispatcher's literals and the reference reader's names in one test, and mutating it turns that test red — sample `F-01`
- [x] `tests/test_report_content_contract.py` not edited by this guide and no baseline created or widened — see the note below
- [x] Ruff, mypy and the lossless guard green — `200 files already formatted`, `All checks passed!`, `Success: no issues found in 18 source files`, `finding guard: ok (978 findings, 948 cards, 160 open)`

**Tests:** `tests.test_gate_scope` 39 tests OK; `tests.test_lifecycle_gate_dispatch` 54 tests OK.

**Edge cases:** a selector naming `corpus-sweep` is refused rather than obeyed — measured, the module exits non-zero with an error rather than running whole. Two staged paths bind both, and membership is by exact record: `narrow_to_staged_subject` filters on `path in staged`, so a `.bak` sibling is not narrowed in by the artifact it shadows.

**Architecture:** ✅ Changes in the correct layer — vocabulary and seams in one non-discovered helper, the binding rule in the dispatcher, no second copy of the names.

**Notes:** `tests/test_report_content_contract.py` **was** modified between the guide base and the result commit — 7 insertions. I traced it: the change is commit `698cf61`, "classify the wave-gate cell this round's own template edit shipped unclassified [integrator]", which adds one `CELL_CLASSIFICATION` entry for `Wave gate exit status`. That belongs to a **different guide** of the same session, not to any card here. `tests/test_gate_reader_scope_contract.py` is untouched across the range, and no fixture under `tests/fixtures/` names either module. The DoD bullet holds for this guide's cards. Card IDs collide across the round's guides — `4413076 … [IMPL-6, IMPL-7]` and `94310f2 … [IMPL-2]` are other guides' cards — so attribution here is by file and commit message, never by card number alone.

### IMPL-2 — Split the finding reader ⚠️

**Status:** The split is present and correct; two DoD bullets that require evidence *in the implementation report* are unmet, and that is the whole of the downgrade.

**DoD checklist:**
- [ ] Census recorded in the implementation report with the exact command — **unmet**; `census` and `undeclared` each occur 0 times in that report
- [x] With no selector bound the module runs its full count and is green — 285 tests, grown from the recorded 281 by later cards
- [ ] Narrowing demonstrated by a named staged-artifact defect and a committed-artifact control — **unmet** in the report
- [x] The source `Read how` no longer counts this module, `control_report_reader_excluded` still `True`
- [x] No wall-clock figure used as a threshold
- [x] No baseline created or widened for the two operator-reserved modules
- [x] Ruff, mypy and the lossless guard green

**Tests:** census re-derived through the shared module's own `module_test_cases`, `declared_gate_scopes` and `gate_scopes_running` — 285 total, 14 / 6 / 265, 0 undeclared, 20 selected. **The live dispatcher then confirmed it independently of my derivation:** this report's own staged-role gate run executed `Ran 20 tests` for this reader on the staged subject, against the 285 it runs whole.

**Notes:** the census I measured is supplied above precisely so this gap is cheap to close: it is the figure the bullet asks for, now on record in a lifecycle artifact.

### IMPL-3 — Split the runtime reader ⚠️

**Status:** Split present, guide-plan sweeps narrowed rather than removed; the same two report-side DoD bullets unmet.

**DoD checklist:**
- [ ] Census recorded in the implementation report — **unmet**
- [x] Full count with no selector — 211 tests, grown from the recorded 205
- [ ] Narrowing demonstrated with a named defect and a committed control — **unmet** in the report
- [x] The guide-plan sweeps narrow rather than vanish — declared `corpus-sweep`, which resolves to both gates
- [x] `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` unchanged by this card — the only commit touching it in the range is `d01b39b`, a **different** guide's `IMPL-2`; `faadfa5` does not
- [x] Source `Read how` no longer counts this module
- [x] No baseline created or widened; ruff, mypy, lossless guard green

**Tests:** census 211 total, 148 / 10 / 53, 0 undeclared, 158 selected. **The live dispatcher confirmed it independently:** this report's own staged-role gate run executed `Ran 158 tests` for this reader on the staged subject, against the 211 it runs whole.

### IMPL-4 — Split the falsifiability reader ⚠️

**Status:** Split present and complete; the same two report-side DoD bullets unmet.

**DoD checklist:**
- [ ] Census recorded in the implementation report — **unmet**
- [x] Full count with no selector — 107, exactly the figure the guide recorded
- [ ] Narrowing demonstrated with a named defect and a committed control — **unmet** in the report
- [x] Source `Read how` no longer counts this module
- [x] No baseline created or widened; ruff, mypy, lossless guard green

**Tests:** census 107 total, 81 / 7 / 19, 0 undeclared, 88 selected. **The live dispatcher confirmed it independently:** this report's own staged-role gate run executed `Ran 88 tests` for this reader on the staged subject, against the 107 it runs whole.

### IMPL-5 — Split the lightweight reader ⚠️

**Status:** Split present, and one of two I proved end to end in real subprocesses as well as in process; the same two report-side DoD bullets unmet.

**DoD checklist:**
- [ ] Census recorded in the implementation report — **unmet**
- [x] Full count with no selector — 78, exactly the recorded figure
- [ ] Narrowing demonstrated with a named defect and a committed control — **unmet** in the report
- [x] Source `Read how` no longer counts this module
- [x] No baseline created or widened; ruff, mypy, lossless guard green

**Tests:** census 78 total, 39 / 19 / 20, 0 undeclared, 58 selected. Real subprocess runs: unset 78, staged-artifact 58, whole-tree 39. The two gate figures sum to 117, which exceeds 78 by exactly the 19 `corpus-sweep` tests counted in both — the arithmetic the mechanism's own contract predicts.

### IMPL-6 — Split the goal reader ⚠️

**Status:** Split present, live baseline sweeps preserved in both gates; the same two report-side DoD bullets unmet.

**DoD checklist:**
- [ ] Census recorded in the implementation report — **unmet**
- [x] Full count with no selector — 34, exactly the recorded figure
- [ ] Narrowing demonstrated with a named defect and a committed control — **unmet** in the report
- [x] The live baseline sweeps survive — declared `corpus-sweep`, resolving to both gates
- [x] The link-destination and open-set classes still see a staged artifact — measured per class below, not asserted
- [x] Source `Read how` no longer counts this module
- [x] No baseline created or widened; ruff, mypy, lossless guard green

**Tests:** census 34 total, 13 / 6 / 15, 0 undeclared, 19 selected. Per class, for the bullet above: `LcrOpenSetBaselineContractTests` is 1 test declared `corpus-sweep`, staged-visible 1 of 1; the link-destination checking lives in `GoalConditionLengthContractTests`, 18 tests declared 10 `staged-artifact` + 5 `corpus-sweep` + 3 `whole-tree`, staged-visible 15 of 18. Only `MarkdownLinkDestinationCacheTests` (4 tests) is `whole-tree` and staged-invisible, and that is correct rather than a loss: it unit-tests the cache itself, whose subject is the reader and not any artifact.

### IMPL-7 — Split the review-cycle reader ⚠️

**Status:** Split present and proved end to end; the same two report-side DoD bullets unmet.

**DoD checklist:**
- [ ] Census recorded in the implementation report — **unmet**
- [x] Full count with no selector — 40, exactly the recorded figure
- [ ] Narrowing demonstrated with a named defect and a committed control — **unmet** in the report
- [x] Source `Read how` no longer counts this module
- [x] No baseline created or widened; ruff, mypy, lossless guard green

**Tests:** census 40 total, 34 / 1 / 5, 0 undeclared, 35 selected. Real subprocess runs: unset 40, staged-artifact 35, whole-tree 6, the single sweep counted in both.

### IMPL-8 — Close the class, derived not listed ✅

**Status:** Verified in full, and independently strengthened: the DoD bullet I could most easily have taken on the report's word is the one I re-created from scratch.

**DoD checklist:**
- [x] The source `Read how` returns the required value — re-run verbatim, `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}`
- [x] The check names no module — `_markdown_reader_modules` derives from `GATE_COMMANDS` by gate-ID prefix; an AST test asserts no string literal names a reader
- [x] A fabricated eighth gate with no mechanism turns the check red — the test exists and errored under `F-01`
- [x] Removing the mechanism from a real reader turns the check red and names that module — **re-created by me** as `F-03`; the failure text is `tests/test_review_cycle_change_brief_contract.py: declares no load_tests; runs whole in both gates`
- [x] The seventh reader passes unmodified — `tests/test_report_content_contract.py`, untouched by this guide, returns 0 defects and its census is 263 tests with 0 undeclared
- [x] No baseline created or widened for the two operator-reserved modules
- [x] Ruff, mypy and the lossless guard green

**Tests:** `MarkdownReaderClassClosureTests` 7 tests OK. The negative control was confirmed live as well: this report's own staged-role gate run executed `Ran 211 tests` for `tests.test_report_content_contract` on the staged subject, exactly the 211 my census predicts for the reader this guide never touched.

**Architecture:** ✅ The check reads the dispatcher's live table and exercises each module's real `load_tests` under the selector, comparing the selection against what the tests declare. It is a behavioural reader, not a parse — which is exactly why it catches what the source reading cannot.

**Notes:** this card is what makes the round's `OP-01` claim true. The shared reading every other card cites is blind (`IV-01`); this check is not. If one thing from this guide must survive a future refactor, it is `_reader_scope_defects`.

### IMPL-9 — A gate-scope subject for tests-review, derived never listed ✅

**Status:** Verified; the predicted control flip is confirmed as a prediction fulfilled, and the card's guard measured stronger than its own report claimed.

**DoD checklist:**
- [x] The source `Read how` returns `subjects: 6` and `gate_scope_subjects` greater than 0, recorded in the implementation report together with the note that the control is `False` by construction — the report records the reading and its `## Deviations from plan` item 2 carries the note
- [x] The lens's required parts are load-bearing — `test_removing_the_derivation_is_caught`, `test_removing_the_unnarrowed_set_output_is_caught` and `test_removing_the_no_mechanism_refusal_is_caught` all turned red under `F-02`
- [x] The subject names no module of this repository and no `LIFECYCLE_GATE_*` or `GATE_COMMANDS` identifier — a grep of `references/tests-review-areas.md` for those names returns nothing at all
- [x] `tests-review/SKILL.md`'s subject count reads six, and the payload gate is green — `tests-review 13237 B ok` from `tools/skill_payload_budget.py`, up from the 13,124 B recorded at the guide's base and comfortably under target
- [x] The frontmatter `description:` is unchanged, so `routing-briefs.json` needs no re-derivation — that fixture is untouched by `5452316`
- [~] `tests/fixtures/skill-behaviour/context-budget.json` is unchanged **and the implementation report records why** — the first half holds and I verified it (the fixture's only commits in the range are `f81958a`, `94310f2` and `02e008e`, all other guides' cards; `5452316` does not touch it). The second half does not: the report records no such note. Counted as met because the bullet's substantive obligation — that no re-derivation is owed — is a fact I measured directly rather than a check that went unperformed; the missing sentence is documentation of a verified truth. An operator who reads that stricter is entitled to call this card `partial`, which is why the split is stated rather than hidden.
- [x] Existing tests pass; ruff, mypy and the lossless guard green

**Tests:** `tests.test_tests_review_contract` 71 tests OK; 12 of them turn red when the subject heading is renamed.

**Notes:** the negative control cell moving `True` → `False` is the one observable in this round that expired *as its author said in advance it would*. The card's Reading-at-guide-time note names the expiry, names why (`control_admission_gate_not_counted` is defined as `scope == 0 and …`, so it cannot survive the card that makes `scope` non-zero), and names the substitute evidence. I re-read that note before measuring and confirmed the prediction rather than recording a regression. That is the correct shape for an observable that cannot outlive its own fix, and it is worth copying.

---

## Holistic audit

Three things about this delivery are worth stating beyond the per-card verdicts.

**The class really is closed, and I checked it the hard way.** The eight-card conjunction the
implementation report asks a verifier to read as one measurement is a fair request, but the
measurement it points at cannot carry the weight. So I built the census independently — importing
each of the seven reader modules and counting declarations through the shared module's own
`declared_gate_scopes` — and got 1,018 tests across seven readers with **0 undeclared and 0
multi-class**, of which the staged-artifact gate selects **589**. Then I confirmed two of the seven
end to end in real subprocesses and the arithmetic reconciled exactly in both. That is the evidence
the class closed; the shared reading is not.

**And then this report's own gate confirmed it a third way, without being asked to.** Staging this
verification report and running the staged-role dispatcher over it drove the real gate across four
readers, and each ran exactly the number my census had predicted from the declarations alone: `Ran
20 tests` for the finding reader (285 whole), `Ran 88 tests` for the falsifiability reader (107
whole), `Ran 211 tests` for the report reader (263 whole) and `Ran 158 tests` for the runtime reader
(211 whole). Three independent derivations — the declarations, a hand-driven subprocess, and the
live dispatcher on a real staged artifact — agreeing to the test, on four readers, with **477 of
866** tests selected across them. That is what the round claimed, and it is now measured rather than
asserted.

**The round's own gate cost is the operator's original complaint, and it did move.** The
implementation report records 211 tests in 29–48 s per staged artifact against 263 whole-tree for
the report reader. I did not re-measure the seconds and no verdict here depends on them — the guide
is explicit that wall clock on this host is contention, and my own runs of one unchanged module
varied enough to agree. What I did re-measure is the deterministic half: the staged gate now selects
589 of 1,018 tests across the seven readers instead of running 1,018 whole. That is the claim worth
carrying.

**Four of the seven reports this round were backfilled, and this one shows it.** The implementation
report says so itself and names independent re-measurement as the verifier's first job, which is the
honest thing to do. But the consequence is visible in the six `partial` verdicts: the delivering
workers measured their own censuses — the numbers are too specific in the card titles for them not
to have — and the backfilled report did not carry them forward. The gap is between the workers and
the report, not between the guide and the tree.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Inadmissible observable | ⚠️ med. | holistic | `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | The `OP-01` reading the implementation report cites as the evidence for eight of its nine cards is **blind to the regression it exists to detect**. Its predicate is the substring `gate_scope` in a module's source, so a module that imports the helper and declares nothing — or, as I measured, one whose `load_tests = gate_scope_load_tests()` line is deleted while the import stays — is still counted as scoped. Measured by me as sample `F-04`: with the mechanism disabled the review-cycle reader runs all **40** tests under the staged-artifact selector instead of 35, and the reading still returns `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}`. The guide anticipated this in `#IMPL-1`'s own Reading-at-guide-time note — "this card is exactly where that proxy is weakest" — and directed the reader to the census bullets instead; the implementation report then cited the weak reading anyway, identically, in all eight rows. | Do not repair the committed reading — it is immutable. Where this observable is next carried (an `outcome-review` of `#OP-01` is the obvious place), replace it with the behavioural reader that already exists and already works: `_unscoped_markdown_readers()` in `tests/test_lifecycle_gate_dispatch.py`, which imports each derived module and exercises its real `load_tests` under the selector. It returns `{}` today and named the disabled module by path under `F-03`. One call, no new mechanism. |
| IV-02 | Missing evidence | ⚠️ med. | IMPL-2 | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | `#IMPL-2`'s DoD bullet 1 requires the module's census — total, per-class counts, `undeclared == 0`, and the staged-artifact selection — **recorded in the implementation report with the exact command**, and bullet 3 requires narrowing demonstrated by a named staged-artifact defect the module catches under the selector plus a committed-artifact defect that leaves the selection green. The report carries neither: the strings `census` and `undeclared` occur **0** times in it, and its row for this card restates the card title beside the shared blind reading. The split itself is correct — I measured 285 tests, 14 / 6 / 265, 0 undeclared, 20 selected. | The census is now on record in this verification report and in `### IMPL-2`, which closes bullet 1's substance in a lifecycle artifact. Bullet 3 still needs its two-sided demonstration; that is one staged-artifact defect and one committed-artifact control, cheap to run, and it is what would have caught `IV-01` at delivery time. Repair stays on this guide as `#IMPL-2`. |
| IV-03 | Missing evidence | ⚠️ med. | IMPL-3 | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | Same two unmet DoD bullets as `IV-02`, for the runtime reader. Measured census, absent from the report: 211 tests, 148 `staged-artifact` / 10 `corpus-sweep` / 53 `whole-tree`, 0 undeclared, 158 selected. This card additionally owed evidence that the guide-plan sweeps **narrowed rather than vanished**; they are declared `corpus-sweep` and therefore resolve to both gates, which is correct, but the report does not say so or show it. | Record the census and the two-sided narrowing demonstration, and state the `corpus-sweep` disposition of the guide-plan sweeps explicitly, since "narrowed, not removed" was the specific regression this card was written to avoid. Repair stays on this guide as `#IMPL-3`. |
| IV-04 | Missing evidence | ⚠️ med. | IMPL-4 | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | Same two unmet DoD bullets as `IV-02`, for the falsifiability reader. Measured census, absent from the report: 107 tests, 81 `staged-artifact` / 7 `corpus-sweep` / 19 `whole-tree`, 0 undeclared, 88 selected. | Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-4`. |
| IV-05 | Missing evidence | ⚠️ med. | IMPL-5 | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | Same two unmet DoD bullets as `IV-02`, for the lightweight reader. Measured census, absent from the report: 78 tests, 39 `staged-artifact` / 19 `corpus-sweep` / 20 `whole-tree`, 0 undeclared, 58 selected, confirmed end to end in real subprocesses (unset 78, staged 58, whole-tree 39). | Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-5`. |
| IV-06 | Missing evidence | ⚠️ med. | IMPL-6 | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | Same two unmet DoD bullets as `IV-02`, for the goal reader. Measured census, absent from the report: 34 tests, 13 `staged-artifact` / 6 `corpus-sweep` / 15 `whole-tree`, 0 undeclared, 19 selected. | Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-6`. |
| IV-07 | Missing evidence | ⚠️ med. | IMPL-7 | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | Same two unmet DoD bullets as `IV-02`, for the review-cycle reader. Measured census, absent from the report: 40 tests, 34 `staged-artifact` / 1 `corpus-sweep` / 5 `whole-tree`, 0 undeclared, 35 selected, confirmed end to end in real subprocesses (unset 40, staged 35, whole-tree 6). | Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-7`. |
| IV-08 | Understated evidence | ⚠️ med. | IMPL-9 | `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` `## Card walk` | The report's second mutation walk records "**5 tests failing by name**" and lists five. Re-run by me at this commit the same mutation turns **12** tests red, and the five named are a subset of the twelve. This is not a tree difference: `references/tests-review-areas.md` and `tests/test_tests_review_contract.py` are both byte-identical between the result commit `967cded` and this commit (sha256 `c88cec32…` and `4acfe256…` at both), and the module's total is 71 at both. A walk that under-reports its own measured set is the mirror image of the failure this round kept finding — it makes a strong guard look weak, and a later reader trimming "unnecessary" tests would be trusting a number that was never measured. | Record the corrected set. The twelve are listed in `## Falsifiability samples` here. More generally: the measured set is a set difference, and transcribing a truncated list of it into a report drops the property that makes the walk evidence at all. |
| IV-09 | Process gap | ⚠️ med. | holistic | `tools/worker_terminal_record.py`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md` | The implementation report's own `Worker terminal receipts` field reads `blocked — no canonical worker-terminal-receipt-v1 was produced for any worker of this guide`, and `tools/worker_terminal_record.py` was not invoked on these waves. The report records it as a defect rather than hiding it, which is right, and it is carried here so it does not die with the round: no wave of this guide has a recorded gate exit status, so the per-worker ownership equality the mechanism exists to compute was never computed for the four waves that delivered these nine cards. This is the second consecutive round in which the same obligation shipped and was then walked past. | Make the wave gate's invocation a step the orchestrator cannot skip silently — its exit status recorded per wave, a missing status refused the way a missing worker record is — and run it retroactively over this round's preserved per-agent transcripts. This is not a defect of any card here and no card of this guide is downgraded for it. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-01` | whether the `OP-01` reading still reports a reader as scoped after that reader's mechanism is disabled | From the repository root run `python3 -c "import pathlib;t=pathlib.Path('tests/test_review_cycle_change_brief_contract.py').read_text();m=t.replace('load_tests = gate_scope_load_tests()','# disabled');print('reading_still_clean:', 'gate_scope' in m);print('negative_control:', 'gate_scope' in m.replace('gate_scope','REMOVED'))"` — the mutation is held in memory and writes no file. proxy: the `OP-01` reading's own `'gate_scope' not in source` substring predicate, quoted verbatim rather than re-implemented; negative control: the same mutated text with every `gate_scope` occurrence replaced by `REMOVED` -> `negative_control: False`, executed at emission | `reading_still_clean: True` and `negative_control: False` — the reading is clean for a module whose mechanism is gone, and the control shows the predicate is capable of returning `False`, so the `True` is the proxy's blindness rather than a dead reading |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-02` | how much census evidence the implementation report carries for any module card | From the repository root run `python3 -c "import pathlib;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md').read_text();print({k:t.count(k) for k in ('census','undeclared','staged-artifact')})"` — an exact occurrence count over the whole report, no regex and no ordinal selection | `{'census': 0, 'undeclared': 0, 'staged-artifact': 0}` |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-03` | the runtime reader's declared-class census, which the implementation report does not record | From the repository root run `python3 -c "import importlib,sys,collections;sys.path.insert(0,'.');from tests.gate_scope import module_test_cases,declared_gate_scopes,gate_scopes_running,STAGED_ARTIFACT_SCOPE as S;n='tests.test_runtime_execution_contract';importlib.import_module(n);c=module_test_cases(n);d=collections.Counter(x for t in c for x in set(declared_gate_scopes(t)));print({'total':len(c),**dict(d),'undeclared':sum(1 for t in c if not declared_gate_scopes(t)),'selected':sum(1 for t in c if S in gate_scopes_running(t))})"` — a structural reading through the mechanism's own accessors, counting objects rather than matching text | `{'total': 211, 'staged-artifact': 148, 'corpus-sweep': 10, 'whole-tree': 53, 'undeclared': 0, 'selected': 158}` |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-04` | the falsifiability reader's declared-class census | The `#IV-03` command with `n='tests.test_falsifiable_card_contract'` | `{'total': 107, 'staged-artifact': 81, 'corpus-sweep': 7, 'whole-tree': 19, 'undeclared': 0, 'selected': 88}` |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-05` | the lightweight reader's declared-class census | The `#IV-03` command with `n='tests.test_lightweight_contract'` | `{'total': 78, 'staged-artifact': 39, 'corpus-sweep': 19, 'whole-tree': 20, 'undeclared': 0, 'selected': 58}` |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-06` | the goal reader's declared-class census | The `#IV-03` command with `n='tests.test_goal_loop_contract'` | `{'total': 34, 'staged-artifact': 13, 'corpus-sweep': 6, 'whole-tree': 15, 'undeclared': 0, 'selected': 19}` |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-07` | the review-cycle reader's declared-class census | The `#IV-03` command with `n='tests.test_review_cycle_change_brief_contract'` | `{'total': 40, 'staged-artifact': 34, 'corpus-sweep': 1, 'whole-tree': 5, 'undeclared': 0, 'selected': 35}` |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-08` | how many tests the recorded `IMPL-9` mutation actually turns red | From the repository root, with `references/tests-review-areas.md` first copied to `/tmp/iv08.bak`, run `python3 -c "import pathlib;p=pathlib.Path('references/tests-review-areas.md');t=p.read_text();assert t.count('### 6. Gate scope')==1;n=t.replace('### 6. Gate scope','### 6. Lane cost');assert n!=t;p.write_text(n)"` then `python3 -m unittest tests.test_tests_review_contract > /tmp/iv08.log 2>&1; echo mutated_exit=$?; grep -c '^FAIL: ' /tmp/iv08.log`, then restore from the copy and confirm with `shasum -a 256 references/tests-review-areas.md` | `mutated_exit=1` and **12** `FAIL:` lines, against the 5 the implementation report records; restore sha256 `c88cec32e43173915d4c9a70944f6c2a51b89721cc38da99680fa47d29d122b7` |
| `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-09` | whether the implementation report records any canonical worker terminal receipt for this guide's waves | From the repository root run `python3 -c "import pathlib;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md').read_text();print({'blocked_field':t.count('Worker terminal receipts:** \`blocked'),'receipt_objects':t.count('worker-terminal-receipt-v1 was produced')})"` — exact occurrence counts, no regex | `{'blocked_field': 1, 'receipt_objects': 1}` — the field is present and its value is `blocked`, so the count of waves carrying a receipt for this guide is zero |

## Recommendation

Take the three `verified` cards as closed. `#IMPL-8` is the load-bearing one: it is the only check in
this round that actually detects an unscoped reader, and `IV-01` explains why the reading everything
else cites cannot.

Close the six `partial` cards on this same guide rather than replanning them. Each needs its census
recorded — already supplied here, so the work is transcription plus the two-sided narrowing
demonstration bullet 3 asks for. None needs a code change; the splits are correct.

`IV-01` should reach `outcome-review` rather than a repair card. It is a defect of a **finding's**
observable, not of an implementation, and the committed reading cannot be edited. The behavioural
replacement already exists and already returns the right answer.

## Suggested CLAUDE.md Updates

- The `gate_scope` mechanism's own entry in `## Conventions` is accurate and I confirmed each clause
  against the code: the three declared classes, `corpus-sweep` running in both gates over two
  subjects, undeclared running in both never neither, the dispatcher's frozen `env` overlay, and
  `_unscoped_markdown_readers` closing the class over `GATE_COMMANDS`. No change needed.
- Worth adding, because this round measured it and it generalises: **a reading whose predicate is a
  substring of a module's source cannot distinguish "declares the mechanism" from "imports it".**
  The corpus already carries the behavioural alternative — import the module and exercise its real
  `load_tests` — and `#IMPL-8` is the worked example.

## Suggested Memory Updates

- When a guide's own card text says a reading is weak and names what to judge the card on instead,
  that sentence is load-bearing and the implementation report must not cite the weak reading anyway.
  Here `#IMPL-1` said "the census bullets below, not this reading, are what this card is judged on",
  and the report then put the reading in all eight rows.
- A verifier re-running a recorded mutation should count the measured set itself rather than
  checking that the named tests appear in it. Both of this round's walks contained their named
  tests; one of them turned red seven tests wider than it recorded, and only a count found that.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`, `#IMPL-7`, `#IMPL-8`, `#IMPL-9`, IV-01, IV-02, IV-03, IV-04, IV-05, IV-06, IV-07, IV-08, IV-09
- State: `partial`
- Evidence: `0ff5b5db48b754a31b93b61346ead3f5a61e30be`; the independent declared-class census across all seven gate readers — 1,018 tests, **0 undeclared**, 589 selected by the staged-artifact gate — derived through `tests/gate_scope.py`'s own `module_test_cases` / `declared_gate_scopes` / `gate_scopes_running` rather than through the source reading, and confirmed end to end in real subprocesses for two of the seven; beside it four apply/run/restore walks with sha256 restore proofs, `python3 references/finding_guard.py check --root . --base HEAD` exit 0 at `ok (978 findings, 948 cards, 160 open)`, `python3 -m ruff check .` `All checks passed!`, and `python3 -m mypy` `Success: no issues found in 18 source files`
- Next: `/impl-guide docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md medium`
