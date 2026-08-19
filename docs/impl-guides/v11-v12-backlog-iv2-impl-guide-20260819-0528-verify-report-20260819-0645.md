# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-19 06:45:00
- **Branch:** main
- **Commit:** `58264b55524362e8c908a93cdfdb8d9c5f53600e` — docs: repair IMPL-01/IMPL-04 and land the probe-row and waiver rules
- **Impl guide:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md`
- **Implementation report:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-impl-report-20260819-0618.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `none`
- **Attempted cards:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01`, `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-02`
- **Source reports:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** Claude runtime. **Model half, resolved: Opus 5** (`claude-opus-5`), the promoted rung of the `standard` pair in `references/runtime-execution.md`. **Effort half, not resolved:** this session was launched by a workflow orchestration script and the launch call's `effort` argument is not observable from inside it, so no point on the scale can be named; it is recorded unresolved rather than guessed, and the two halves are resolved independently per `CLAUDE.md`. The rung is at least Opus 5 / `standard`-promoted and never `economy`. Final implementing rungs the report under test records: workstream A `high` → Opus 5 at `xhigh`, workstream B `standard` → Sonnet 5 at `xhigh`. On the model half this verifier is at or above both; on the effort half the comparison against A cannot be completed, and that gap is stated rather than papered over.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000`; conservative estimate `logical_bytes 16,077,205 / allocated_bytes 18,403,328`, method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case applied to 0 paths; 0 declared checkout filters neutralized per command (none); sparse checkout enabled=False; 0 submodule entries counted as empty directories`; observed managed bytes before `0 / 0`, after `allocated 17,997,824 / logical 16,113,434`; free bytes before `10,873,225,216`, after `10,851,848,192`; live owners before `[]`, after `["verifier:impl-verify-0528-20260819-0640"]`; `admitted: true`, `refusal_reason: null`, `success: true`.
- **Managed-probe owner closeout:** `verifier:impl-verify-0528-20260819-0640` — `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}` at `/private/var/folders/w8/…/codex-managed-probe-worktrees-v1/e2d9a06f…/verifier-7d43503bc39c0d6f4d8a018616dd7a9d`.
- **Source-integrity evidence:** a nine-part snapshot (`git status --porcelain -z`, tracked byte total, untracked-file count, `git ls-files -s` digest, `git config --local --list` digest, `git for-each-ref` digest, `.git` administration listing digest, `git worktree list`) taken before allocation and again after closeout and after the two untracked spec files were removed; `diff` of the two snapshots is empty — status clean both times, tracked total `16,074,318 B`, untracked count `0`, index `f739b2e5…`, local config `450d828f…`, refs `e504e87f…`, `.git` listing `27c3eee9…`, one worktree at `58264b5 [main]`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → rc 0, `managed_path_count: 0`, `managed_registered_count: 0`, `allocated_bytes: 0`, `logical_bytes: 0`, `rows: []`, `violations: []`, `duplicate_owners: []`, `private_object_stores: []`, `registry_path_divergence: []`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 2 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 12 |
| DoD points met | 12 (100%) |
| Tests required | 3 |
| Tests existing | 3 (100%) |
| Tests passing | 1126 / 1126 Python (`OK`, 660 s); 357 Node — 352 pass / 1 fail / 4 skipped, the one failure isolated as the documented `COVERAGE_PACKAGE_BUDGET_MS` backstop firing under concurrent load and re-run clean alone (22/22) — see *Regressions* |
| Branch coverage (changed files) | measured on the four documented floors: `references/finding_guard.py` 94% (floor 91), `tools/*` 88% (floor 83), `references/scratch_workspace.py` 84% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85) — all rc 0 |
| Mutation score (changed files) | N/A — mutation tooling is not configured; the revert probe is this repository's equivalent, and four were independently re-executed (all `match`) |
| New findings (holistic audit) | 2 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01` | verified | `b35377a`; the card's own reading re-executed by this verifier returns `True / True / True` (was `True / False / False` at `dcc014d`); `ProbeResultsReportTests` grew from 14 to 17 tests, two of them (`test_the_probe_row_names_the_run_probes_invocation_that_produced_it`, `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`) reading the delivery template's probe prose; `PROBE-V1`/`PROBE-V2`/`PROBE-V3` re-run under the mandated CLI all `match` with the recorded sets; `start-impl/SKILL.md` measures 29,995 B `ok` against the 30,000 B target with no exemption added |
| `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-02` | verified | `952bd61`; `waiver_finding_reference()` is the sole executable `partition("#")` and all four waiver loops call it (7 references at lines 395/527/531/711/757/3109/3544 — one definition, two in the new direct test, four call sites); the source finding's own expected-effect script returns `waiver with an empty finding id accepted: False` (was `True`); no exception map gained an entry; `PROBE-V4` re-run under the mandated CLI is `match` |

## Verification chain

- Report under test: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-impl-report-20260819-0618.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md`
- Attempted set: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01`, `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-02`
- Re-measured set: the attempted set — first pass on this guide, so there is no previously verified card to fold in
- Cumulative verified set: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01`, `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-02`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V1` | `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01` | `start-impl/SKILL.md` — the `## Probe results` prose, both landed sentences | the span from `Use the sole command above,` through `two, three and four.` → only its middle clause `Record the **set difference** against its baseline, never a raw total; report a mismatch rather than rounding it up. ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 58264b55524362e8c908a93cdfdb8d9c5f53600e --owner verifier:impl-verify-0528-20260819-0640 --spec verifier-probes-a.json --spec verifier-probes-b.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --timeout 900 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=73/73; baseline measured) |
| `PROBE-V2` | `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01` | `start-impl/SKILL.md` — the index sentence alone | the span from `A set read from staged or untracked artifacts moves` through `two, three and four.` → deleted | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 58264b55524362e8c908a93cdfdb8d9c5f53600e --owner verifier:impl-verify-0528-20260819-0640 --spec verifier-probes-a.json --spec verifier-probes-b.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --timeout 900 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state` (ran=73/73; baseline inherited) |
| `PROBE-V3` | `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — the last-heading anchor in `start_impl_probe_template` | `text.rsplit(PROBE_RESULTS_HEADING, 1)[1]` → `text.split(PROBE_RESULTS_HEADING, 1)[1]` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 58264b55524362e8c908a93cdfdb8d9c5f53600e --owner verifier:impl-verify-0528-20260819-0640 --spec verifier-probes-a.json --spec verifier-probes-b.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --timeout 900 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=73/73; baseline measured) |
| `PROBE-V4` | `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-02` | `tests/test_report_content_contract.py` — the non-blank guard inside `waiver_finding_reference` | the four-line `test.assertTrue(finding_id.strip(), f"{record}: {finding!r} names no #-id — a waiver must name a finding",)` statement → deleted | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 58264b55524362e8c908a93cdfdb8d9c5f53600e --owner verifier:impl-verify-0528-20260819-0640 --spec verifier-probes-a.json --spec verifier-probes-b.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --timeout 900 --json` | match | `test_a_finding_with_no_hash_id_is_rejected_and_a_well_formed_one_is_accepted` (ran=1/1; baseline measured) |

**Tree state when these were measured.** All four ran inside one managed worktree checked out at
`58264b55524362e8c908a93cdfdb8d9c5f53600e`, where nothing is added since that commit. The source
tree was clean throughout except for the two untracked spec files named in the `--spec` arguments,
both `.json` and neither a subject of any Markdown-reading guard; this report did not yet exist on
disk, and the neighbouring session's untracked `.probe-specs/` directory and staged verification
report both landed after the last probe finished. `test_a_probe_table_written_since_head_carries_the_documented_columns` is inside the reddened
window of `PROBE-V1`–`PROBE-V3`'s command, which is exactly the test whose set moves with the index
— it stayed out of every difference because the worktree's index carries nothing since HEAD, and
that is why the sets here reproduce the implementation report's rather than growing by one.

**Byte-exact reconstruction of the two spec files.** Both payloads are multi-line and are shown
above with the file's own soft-wrap newlines collapsed to spaces. A third party rebuilds them
byte-exactly by re-running the generator, which slices the payloads out of the tracked files rather
than retyping them: from the repository root at `58264b5`, write the three `start-impl`/runtime
probes into `verifier-probes-a.json` and the waiver probe into `verifier-probes-b.json` using the
substrings `Use the sole\ncommand above, … `predicted_reddened_tests`. `, `Record the **set
difference** … rounding it up. `, `A set read from staged or untracked artifacts moves\nwith the
index, so name what was staged — one payload measured two, three and four.\n`, the anchor
expression, and the four-line `test.assertTrue` statement, each of which occurs exactly once in its
target file (verified by `str.count` before the run). The commands are
`python3 -m unittest tests.test_runtime_execution_contract` for `PROBE-V1`–`PROBE-V3` and
`python3 -m unittest tests.test_report_content_contract.WaiverFindingReferenceShapeTests` for
`PROBE-V4`.

---

## Per-card verification

### IMPL-01 — Make the probe row's Command and Reddened cells re-runnable by a third party ✅

**Status:** Both clauses are in `start-impl/SKILL.md`'s report-template probe section, both are
pinned by derived assertions, the file paid for the addition with a trim rather than a ceiling, and
the last-heading anchor the pinning depends on is demonstrably not inert.

**DoD checklist:**
- [x] The section states that the `Command` cell is the mandated `run-probes` invocation and the
  `Reddened (set difference)` cell is that runner's own measured output, never the spec's
  `predicted_reddened_tests` — `start-impl/SKILL.md`, the paragraph under the worked row: *"Use the
  sole command above, never a hand-written driver: `Command` is that `run-probes` invocation, not
  the inner test command, and `Reddened` is its own measured output, never the spec's
  `predicted_reddened_tests`."* It reuses `impl-verify/SKILL.md`'s existing "Use the sole command
  above, never a hand-written driver" opener, which is the shape the DoD named.
- [x] The same section states the index rule and says why in one clause — *"A set read from staged
  or untracked artifacts moves with the index, so name what was staged — one payload measured two,
  three and four."* The clause after the dash is the measured case from the source finding (one
  payload, three parties, sets of two, three and four), not an invented generality.
- [x] Both pinned by new assertions in `ProbeResultsReportTests` over a derived subject set, never a
  literal count — `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` derives the
  route from `MANAGED_PROBE_COMMAND` (`MANAGED_PROBE_COMMAND.split("scratch_workspace.py ", 1)[1].split()[0]`)
  and the forbidden field name from `probe_runner.REQUIRED_FIELDS`, then requires both in the prose
  *and* the route in the worked row's own `Command` cell, so prose and example cannot drift apart;
  `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state` asserts the card's own
  four measured readings over the derived section. No count is asserted anywhere in either.
- [x] The two skills' probe sections stay consistent, and the `impl-verify` gap is reported rather
  than edited — the implementation report's `## Follow-up` reports it with a measurement (15 B of
  headroom). Independently re-measured: `impl-verify/SKILL.md` is 29,985 B and its probe prose
  carries none of the four tokens. **The card is satisfied; the residual disagreement is carried
  forward as `IV-01` below, because a Follow-up paragraph creates no open ref.**
- [x] A revert probe whose own `Command` cell is the mandated invocation and whose `Reddened` cell is
  the runner's measured output — the report records `PROBE-A4`, `PROBE-A5` and `PROBE-A6` that way.
  Independently re-executed here as `PROBE-V1`, `PROBE-V2` and `PROBE-V3`; all three `match`, and all
  three reproduce the exact sets the implementation report recorded.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` green (`Ran 73 tests`, `OK`) and
  `python3 tools/skill_payload_budget.py` rc 0 with the addition measured — `start-impl 29995 B ok`,
  and `TARGET_EXEMPTIONS` still names only `design-prototype` and `vault-review`.

**Tests:** Unit: ✅ 2/2 new assertions exist and pass; `ProbeResultsReportTests` went 14 → 17 tests
(the third addition belongs to the sibling guide's repair). Integration/E2E: N/A — not required.

**Edge cases:**
- ✅ **The anchor is not inert.** Re-measured directly: `start-impl/SKILL.md` carries `## Probe
  results` twice; the forward split yields Step 4's managed-probe prose, which has **no** table row
  at all and answers `run-probes False / predicted False / staged False / index True` — a different,
  wrong section on three of the four readings. `start_impl_probe_template` proves its own anchor two
  ways: `assertGreater(text.count(PROBE_RESULTS_HEADING), 1)` and `assertTrue(table[1], "the last
  section carries no worked probe row")`. `PROBE-V3` closes it experimentally — swapping `rsplit`
  for `split` reddens both new tests.
- ✅ **The trim removed a genuine duplicate, not a rule that existed only once.** Before the edit,
  Step 6 stated the commit rule twice: paragraph 1 said "MUST commit all your changes … and tag the
  commit so the orchestrator can recover it", and three paragraphs later "When you did commit, follow
  the isolated-workspace commit rule in `references/runtime-execution.md` verbatim — clean `git
  status`, note the hash, tag it, and report the hash." All four operative elements — clean `git
  status`, note the hash, tag it, report it — survive in the merged sentence, together with the
  verbatim citation of the reference; the antecedent for "that reference" is Step 6's own opening
  line, which names `references/runtime-execution.md`. What was dropped is one restatement of "tag"
  and the rationale clause "so the orchestrator can recover it". Nothing that existed only once was
  removed. `start-impl/SKILL.md` went 29,859 B → 29,995 B (+136 B net = +274 B added − 138 B
  trimmed), still under the 30,000 B target, and no exemption or ceiling changed.
- ✅ **The `## Probe results` table of the implementation report obeys the rule its own card
  landed.** Measured cell by cell — see *Implementation cleanliness* below.

**Architecture:** ✅ Changes are confined to the card's declared files, `start-impl/SKILL.md` and
`tests/test_runtime_execution_contract.py`. `impl-verify/SKILL.md` was correctly left untouched.

**Notes:** the `impl-verify` half is `IV-01`, not a downgrade of this card — the guide explicitly
placed that file outside the card's list and asked for a report, which it got.

---

### IMPL-02 — Make a waiver name a finding, in the one place three guards share ✅

**Status:** One shared `waiver_finding_reference()` helper carries the partition and the non-blank
assertion; all four waiver loops call it; the direct test covers both halves under their own
subTests; no exception map gained an entry.

**DoD checklist:**
- [x] `finding_id` is asserted non-blank beside the existing `finding_path` existence check —
  `test.assertTrue(finding_id.strip(), …)` inside the helper, with each call site keeping its own
  `source.is_file()` check immediately after.
- [x] The check lives in one place all the loops call — `waiver_finding_reference()`. Independently
  measured: exactly **one executable** `partition("#")` remains in the file, inside the helper;
  `grep -n 'partition("#")'` returns two lines because the helper's docstring quotes the expression
  it replaced. All four waiver loops (`NamedModelInReportsTests` × 2, at its `TIER_ROW_EXCEPTIONS`
  and `TIER_FIELD_EXCEPTIONS` loops, `ProbeResultsTableInImplementationReportsTests`,
  `GoalTupleLabelsInImplementationReportsTests`) call the helper — zero bypasses.
- [x] A test asserts the helper rejects a `finding` with no `#` and accepts a well-formed one, each
  under its own `subTest` — `WaiverFindingReferenceShapeTests.test_a_finding_with_no_hash_id_is_rejected_and_a_well_formed_one_is_accepted`,
  `subTest(finding="no #-id at all")` and `subTest(finding="well-formed report#id reference")`, the
  second also asserting the returned `(path, id)` pair.
- [x] The waiver maps gained no entry and stay self-invalidating — `git diff 71898ab..HEAD -- tests/test_report_content_contract.py`
  touches no `*_EXCEPTIONS` assignment (the single matching diff line is a docstring reference).
  Live contents: `TIER_ROW_EXCEPTIONS` 1 pre-existing entry, `TIER_FIELD_EXCEPTIONS` 2 pre-existing,
  `PROBE_TABLE_EXCEPTIONS` 0, `GOAL_TUPLE_EXCEPTIONS` 0. The new constraint is therefore live against
  three real recorded waivers and not only against a synthetic — the module is green, so all three
  already name a `#`-id.
- [x] A revert probe dropping the non-blank assertion reddens the new test, its `Command` cell being
  the mandated invocation — recorded as `PROBE-B1`, independently re-executed here as `PROBE-V4`,
  `match`, `ran=1/1`.
- [x] `python3 -m unittest tests.test_report_content_contract` green — `Ran 61 tests`, `OK`.

**Tests:** Unit: ✅ 1/1 new test exists, both subTests pass. Integration/E2E: N/A.

**Edge cases — the helper attacked directly** (each value passed through
`waiver_finding_reference()` and then through the `source.is_file()` + `assertIn` checks every call
site applies):
- ✅ `''` (blank string) — **rejected** by the helper: *"names no #-id — a waiver must name a
  finding"*.
- ✅ `'docs/audits/code-review-report-v11.md#'` (a `#` with nothing after it) — **rejected**.
- ✅ `'docs/audits/code-review-report-v11.md#   '` (whitespace-only id) — **rejected**; `.strip()`
  is doing real work here.
- ✅ `'#'` (bare hash) — **rejected**.
- ✅ `'docs/audits/code-review-report-v11.md'` (the original defect: a report and no finding) —
  **rejected**.
- ✅ `'docs/audits/does-not-exist.md#CR-1'` (nonexistent file, well-formed id) — the helper accepts,
  which is correct division of labour; the call site's `assertTrue(source.is_file(), …)` then
  rejects it. **Rejected end to end.**
- ✅ `'#CR-999'` (id, no path) — helper accepts, `ROOT / ""` is not a file, call site rejects.
  **Rejected end to end.**
- ❌ `'docs/audits/code-review-report-v11.md#CR-3'` — **accepted end to end**, although that report
  declares 80 findings and `CR-3` is not one of them (it zero-pads to `CR-03` and separately has
  `CR-30`…`CR-39`). `assertIn("CR-3", text)` is a plain substring test, so a truncated or mistyped
  id that happens to prefix a real one passes. This is the *second* half of the fix the repository
  already applied to the `row` field — "asserted non-blank **and a prefix of exactly one row,
  checked over all rows**" — and only the first half landed here. Carried forward as `IV-02`. It
  does **not** downgrade this card: the DoD asked for the non-blank assertion and got it, and all
  four maps' live entries are well-formed.

**Architecture:** ✅ Confined to `tests/test_report_content_contract.py`, the card's only declared
file. The helper is a module-level function taking the `TestCase` explicitly, which is what lets one
implementation serve four loops across three classes without a mixin or inheritance change.

**Notes:** the implementation report records one honest correction to the guide (three waiver loops
named, four actually present, because `NamedModelInReportsTests` owns two). Independently confirmed:
four call sites. The guide's own reading had measured `4`, so the guide's prose was the loose half,
exactly as the report says. A second, unreported guide inaccuracy sits beside it — the DoD says
"the three existing waiver maps stay empty" and there are four maps, two of which were never empty.
The operative requirement ("this card adds a constraint, it does not add an exception") is met.

---

## Holistic audit

### Consistency across cards — ✅

The two cards touch disjoint files. The only shared surface is
`tests/test_runtime_execution_contract.py`, which `IMPL-01` shares with the sibling guide's repair
(`e17eb71`) run by the same sequential agent; both landed and the module is green at 73 tests, with
`ProbeResultsReportTests` at 17 (14 before the round, +2 from this guide's `IMPL-01`, +1 from the
sibling repair, and one pre-existing test renamed). The two commits are separable exactly as the
execution plan required: `e17eb71` is the sibling repair, `b35377a` this guide's `IMPL-01`,
`952bd61` this guide's `IMPL-02`. No duplication was introduced — `IMPL-02` is in fact a
de-duplication, four inline copies collapsed to one helper.

### Regressions — ✅

Both documented gate blocks run whole on the delivered tree with this report staged, Node 22
(`v22.22.3`) first on `PATH` for both.

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1126 tests in
  660.004s`, `OK`, rc 0. 1126 is the count this HEAD produces only under Node 22; a lower count with
  an `OK` would mean a class-level skip had hidden four tests, so the number is itself the proof the
  right Node was selected.
- Four coverage floors → rc 0 / rc 0 / rc 0 / rc 0.
- `python3 references/finding_guard.py check --root . --base HEAD` → `ok (615 findings, 397 cards,
  134 open); compared 612 of 612 artifacts against the base`. The finding total rises by exactly the
  two `IV-nn` rows below; the open count is unchanged at 134 because this report also closes
  `…-0450.md#IV-01` and `#IV-02`, which `finding_guard.py open` confirms — those two refs have left
  the open set and this report's two have entered it as `unplanned … no guide`.
- `tools/skill_payload_budget.py` rc 0; `ruff format --check` (`135 files already formatted`),
  `ruff check` (`All checks passed!`), `mypy` (`Success: no issues found in 7 source files`),
  `shellcheck --severity=error` → rc 0 each.
- `timeout 900 npm run test` → `# tests 357 / # pass 352 / # fail 1 / # skipped 4`, and
  `npm run format:check` / `npm run lint` rc 0 / rc 0.

**The one Node failure is the documented backstop, not a tree defect, and it was separated rather
than assumed.** `not ok 220 - the local coverage package command emits independently verifiable
explicit and default receipts` (`test/quality/executable-quality.test.js:773`) failed at
`duration_ms: 351834` with the error *"the nested coverage command exceeded its 300000 ms budget and
was stopped"* — the named `COVERAGE_PACKAGE_BUDGET_MS` bound this repository added on purpose, doing
exactly what it exists to do while a second verification session ran the same suite on this machine.
Re-run alone: `node --test test/quality/executable-quality.test.js` → `# tests 22 / # pass 22 /
# fail 0`, rc 0, with that same subtest `ok 21` at `duration_ms: 105138` — a third of the budget.
Same tree, same commit, no load: green. The failure is a property of the host, not of the delivery.
Its own guard `ok 221 - the nested coverage bound fails by name and takes the whole process group
with it` passed in both runs.

**Concurrency disclosure.** Another session shares this working tree and was active throughout. It
left an untracked `.probe-specs/` directory (four `iv-v0N.json` spec files, created 06:45:51) and
**staged a verification report of its own**,
`docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md`.
Neither is mine; both were left exactly as found and nothing was committed. Because that report was
staged partway through the Python block, the content-level gates that read `git ls-files` were
re-run afterwards with **both** reports staged —
`python3 -m unittest tests.test_report_content_contract tests.test_runtime_execution_contract tests.test_lightweight_contract`
→ `Ran 181 tests`, `OK` — so this report is measured in the staged state the rule requires, and so is
the neighbour's.

**What was measured against which bytes.** The gate block ran once, with this report staged. Its
own results — the four coverage percentages, the Node count, the isolated backstop — could only be
written into the report after that run, so the report's final bytes differ from the staged bytes the
whole suite saw, in prose and figures only. Every gate that actually opens a report was therefore
re-run against the final bytes:
`python3 -m unittest tests.test_report_content_contract tests.test_runtime_execution_contract tests.test_lightweight_contract tests.test_skill_behaviour`
→ `Ran 328 tests`, `OK`, and `finding_guard.py check --root . --base HEAD` →
`ok (617 findings, 397 cards, 134 open); compared 613 of 613` with both sessions' reports staged.
No other module in the suite reads this file.

No card an earlier committed verification report marked `verified` is downgraded here, so no `IV-nn`
is owed on that account.

### Missed aspects — ⚠️

Both source findings' own expected effects were re-read and both moved:

- `…-0450.md#IV-01` — `ProbeResultsReportTests` is now `Ran 17 tests`, `OK` (was 14), and two of the
  17 names do open a delivery template's probe section and assert both rules. The finding's
  recommendation named `start-impl/SKILL.md` specifically, and that is what was delivered.
- `…-0450.md#IV-02` — the finding's own one-line script now prints
  `waiver with an empty finding id accepted: False` (was `True`).

What the round left open is the other half of each: the same probe-row rule is absent from the
*verification* half of the delivery pair (`IV-01` below), and the waiver id is constrained non-blank
but not to resolve to a finding (`IV-02` below). Neither is a defect of a delivered card; both are
new work the graph would otherwise not carry.

### Implementation cleanliness — ✅

**The recursive test — does the implementation report's own `## Probe results` table obey the rule
its `IMPL-01` landed?** Read cell by cell against the rule's three requirements:

1. *`Command` is the `run-probes` invocation, not the inner test command.* ✅ All four rows carry a
   full `python3 references/scratch_workspace.py run-probes --repo … --ref <40 hex> --owner … --spec
   … --max-live-owners … --max-managed-bytes … --min-free-bytes … --json`. Not one names
   `python3 -m unittest` in that cell — which is precisely the defect `IV-01` measured in the
   previous round's table.
2. *`Reddened` is the runner's own measured output, a set difference, never the prediction and never
   a raw total.* ✅ All four name tests; the `(ran=N/N, baseline measured|inherited)` parenthetical
   is the runner's own `baseline_source` vocabulary from `tools/probe_runner.py`, not a hand-written
   gloss. Independently confirmed: re-running all four returns byte-identical sets, and `PROBE-V2`
   reproduced even the `baseline inherited` state, because the runner's own reuse rule fires for the
   same command against the same target.
3. *Name what was staged.* ✅ A bolded `**Tree state when these were measured:**` paragraph directly
   under the table: "each agent's own isolated worktree with nothing staged", plus an explicit note
   that workstream B's spec file lived outside the tracked tree.

**Verdict: it complies.** The round did not ship a rule its own artifact breaks. Two accuracy notes
that do not change that verdict:

- The report writes "`grep -n 'partition(\"#\")'` returns exactly one line — inside the helper."
  Re-measured, that grep returns **two** lines, 402 and 413. Both are inside the helper and only one
  is executable — line 402 is the docstring quoting the expression the helper replaced — so the
  substantive claim (one partition site, inside the helper) holds and the count in the evidence
  sentence does not. Recorded rather than carded: the DoD it evidences is met.
- The `Command` cells redact the repository path to `--repo <worktree>` and name `--spec` files that
  were untracked and removed after the run, so the rows are reconstructible rather than
  copy-pasteable. Two of the four `Payload` cells are descriptive ("the two new sentences →
  deleted") rather than byte-exact. The landed rule constrains `Command` and `Reddened`, not
  `Payload`, so this is inside the rule; it was nonetheless enough for this verifier to rebuild all
  four probes and reproduce all four sets, which is the property `IV-01` existed to restore.

No debug or WIP commits, no commented-out code, no new TODOs — the only `print(` added anywhere in
the round's diff is inside a documented reading command in a report. Documentation was updated in
the right place (`start-impl/SKILL.md` is itself the documentation for this rule). No migrations.
The four probe spec files the round used are absent from the tree, and `git status` is clean apart
from this report.

### Quality metrics — ✅

One whole-suite run, not two: `python3 -m coverage run --branch -m unittest discover -s tests -t .`
is the documented block's own form and no substitution was made, so `Tests passing` above is read
from it. All four coverage floors pass on that single run — `references/finding_guard.py` 94% ≥ 91
(903 stmts, 49 miss, 410 branch, 26 partial), `tools/*` 88% ≥ 83 (`probe_runner.py` 86%,
`launch_preconditions.py` 95%, `skill_payload_budget.py` 97%), `references/scratch_workspace.py`
84% ≥ 83, `references/review-cycle-phase-contract.py` 85% ≥ 85 — the last sitting exactly on its
floor, which is worth knowing before the next round adds code there. The round's two changed Python files are
both under `tests/` and carry no floor of their own by design; their new code is executed by the
suite (the helper by four loops plus its direct test, the two new assertions by
`ProbeResultsReportTests`) and each has an independently re-executed revert probe, which is this
repository's substitute for mutation scoring. The implementation report's own figures — 1126 Python,
357 Node, four rc-0 floors — reproduce exactly.

### Security & performance of new code — ✅

Test and documentation changes only; no inputs, endpoints, queries, or loops are introduced. The
managed-probe route was used exactly as the boundary requires: one `verifier:` owner, one exact
40-character SHA, declared spec paths, JSON admission and closeout retained, source integrity proved
identical before and after, and a clean global audit afterwards. No fallback to source execution and
no second checkout route.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Contract gap | ⚠️ med. | holistic | `impl-verify/SKILL.md` — the `## Probe results` section of its verification-report template | The rule `IMPL-01` landed lives only in `start-impl/SKILL.md`. `impl-verify`'s probe prose reads "Use the sole command above, never a hand-written driver. Record the **set difference** against that command's baseline and its exact invocation, not only `ran=`." — measured, it carries none of `run-probes`, `predicted`, `staged` or `index`. So the exact defect `…-0450.md#IV-01` named (a `Command` cell naming the inner test command, a `Reddened` cell carrying `predicted_reddened_tests`, and a set that silently moves with the index) is still fully reachable through the *verification* half of the delivery pair — the template that generates this very report's probe table. The two templates are already required to agree on their column vocabulary by `documented_probe_columns()`, which asserts the two headers identical; the round left them disagreeing on the prose that says what those columns may hold, and `start_impl_probe_template()` reads `start-impl/SKILL.md` alone. The implementation report reports this in `## Follow-up`, but a Follow-up paragraph creates no open ref, so nothing carries it forward. Not free: `impl-verify/SKILL.md` measures 29,985 B against the 30,000 B target — 15 B of headroom — so it needs a trim first, exactly as `start-impl` did. | Carry both clauses into `impl-verify/SKILL.md`'s `## Probe results` section, paying for them with a trim rather than an exemption (the fixture's `on_failure` ranks trimming first). Generalize `start_impl_probe_template()` into a helper parameterized by skill and assert both new rules over **both** delivery templates, in the same shape `documented_probe_columns()` already uses for the headers — so the pair cannot drift again on the prose the way it just did on it. |
| IV-02 | Guard gap | 💡 low | IMPL-02 | `tests/test_report_content_contract.py` — `waiver_finding_reference()` and the `assertIn(finding_id, source.read_text(...))` check at its four call sites | `IMPL-02` closed the blank-id half of the recorded "unconstrained waiver field" class and left the other half open. `finding_id` is asserted non-blank, but the downstream check is a plain substring test, so an id that is not a finding of the named report still passes whenever it prefixes one that is. Measured: `"docs/audits/code-review-report-v11.md#CR-3"` is accepted end to end — the helper returns `('docs/audits/code-review-report-v11.md', 'CR-3')`, the path exists, and `"CR-3" in text` is `True` because that report carries `CR-30`…`CR-39`, while `CR-3` is not one of its 80 declared findings (it zero-pads to `CR-03`). A truncated or mistyped id is the natural way to reach this, not a deliberately bogus one. The precedent is the repository's own: when this class was closed for the `row` field the fix was two-sided — non-blank **and** "a prefix of exactly one row, checked over all rows" — and `IMPL-02`'s own card text cites that precedent while delivering only the first side. Latent: all four maps' current entries are well-formed. | Extend `waiver_finding_reference()` (or a companion the same four sites call) so the id must identify **exactly one** finding of the named report — match it as an identity rather than as a substring, e.g. against the finding-row IDs the report actually declares, and fail when the count is not one. Keep it in the single helper so the fifth copy of the guard inherits it, and add the `#CR-3`-shaped case to `WaiverFindingReferenceShapeTests` beside the two subTests already there. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md#IV-01` | the four rule tokens present in the prose of `impl-verify/SKILL.md`'s last `## Probe results` section, table rows excluded | From the repository root run exactly: `python3 -c "import pathlib;t=pathlib.Path('impl-verify/SKILL.md').read_text(encoding='utf-8');s=t.rsplit(chr(10)+'## Probe results',1)[1].split(chr(10)+'## ',1)[0];p=' '.join(chr(10).join(l for l in s.splitlines() if not l.startswith('&#124;')).split()).lower();print({w:(w in p) for w in ('run-probes','predicted','staged','index')})"` | `{'run-probes': False, 'predicted': False, 'staged': False, 'index': False}` |
| `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md#IV-02` | whether a waiver naming an id that merely prefixes a real finding of the named report is accepted by the shared waiver-shape check and its downstream substring test | From the repository root run exactly: `python3 -c "import sys,re,unittest;sys.path.insert(0,'.');import tests.test_report_content_contract as M;t=unittest.FunctionTestCase(lambda: None);p,i=M.waiver_finding_reference(t,'record','docs/audits/code-review-report-v11.md#CR-3');s=(M.ROOT/p).read_text(encoding='utf-8');print('helper accepts:',repr(i),'&#124; downstream assertIn passes:',i in s,'&#124; named id is a real finding of that report:',bool(re.search(r'CR-3(?![0-9])',s)))"` — it needs no fixture and writes nothing; a fix makes the helper raise `AssertionError` instead of returning, which is the observable moving. | `helper accepts: 'CR-3' &#124; downstream assertIn passes: True &#124; named id is a real finding of that report: False` |

## Recommendation

- ⚠️ **New target IV planning required** — every target card is `verified` and the cumulative
  closure covers the whole guide, but this report emitted `IV-01` and `IV-02`. In-package, run
  `/impl-guide docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md medium`
  preserving the package's `default` start profile. `IV-02` is 💡 low and sits below that floor; it
  is the same shape as `IV-02` of the previous round, which this cycle carded below the floor
  deliberately because it was the third instance of a recorded class — this is the fourth, so the
  same reasoning applies if the planner wants it in.

## Suggested CLAUDE.md Updates

### Known Issues Updates
None — neither emitted finding is a Known Issue, and no Known Issue was resolved by this round.

### Pattern Clarifications
- **Gotchas → the probe-row rule.** The gotcha list records what a probe row must not do but not yet
  what its `Command` and `Reddened` cells must *hold*. Worth one line: the `Command` cell is the
  mandated `run-probes` invocation, never the inner test command, and the `Reddened` cell is that
  runner's own output, never the spec's `predicted_reddened_tests` — measured as
  `…-0450.md#IV-01`, where one payload produced sets of two, three and four for three parties.

### New Patterns to Document
- **A rule landed in one half of a paired template is not landed.** `start-impl` and `impl-verify`
  ship two halves of one probe-row contract and are already required to agree on their columns by
  `documented_probe_columns()`. A card that edits one and reports the other in a Follow-up leaves no
  open ref behind — the pairing needs to be asserted over the prose as well, or the gap needs an
  `IV-nn`. This round needed the `IV-nn`.
- **Anchor a section parse on the *last* heading of its name and prove the anchor.**
  `start_impl_probe_template()` is the shape: `assertGreater(text.count(HEADING), 1)` plus a property
  only the intended section has (here, a worked table row), so a forward split fails loudly instead
  of silently answering a different question about a different text.

## Suggested Memory Updates
None — nothing personal or preference-shaped surfaced in this pass.

## Next step

`/impl-guide docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md medium`
in-package, preserving `Start profile: default`, then independently verify the resulting IV guide.

## Handoff
- Source: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md`, `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-impl-report-20260819-0618.md`, previous verification-chain head `none`
- Scope: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01`, `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-02`, IV-01, IV-02
- State: `verified`
- Evidence: `58264b55524362e8c908a93cdfdb8d9c5f53600e`; both documented gate blocks whole with this report staged and Node 22 first on `PATH` — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1126 tests in 660.004s`, `OK`; four coverage floors rc 0; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (615 findings, 397 cards, 134 open); compared 612 of 612 artifacts against the base`; `timeout 900 npm run test` → `# tests 357 / # pass 352 / # fail 1 / # skipped 4`, the single failure isolated as the documented `COVERAGE_PACKAGE_BUDGET_MS` backstop under concurrent load and re-run clean alone (`node --test test/quality/executable-quality.test.js` → 22/22, rc 0); four revert probes independently re-executed under the mandated managed CLI at the exact target SHA, all `match`, each reproducing the implementation report's recorded set
- Next: `/impl-guide docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md medium`
