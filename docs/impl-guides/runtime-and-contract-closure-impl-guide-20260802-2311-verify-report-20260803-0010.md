# Implementation Verification Report — runtime and contract closure

## Verification moment
- **Date:** 2026-08-03 00:17:34
- **Branch:** `codex/lightweight-text-pipeline`
- **Commit:** `26dcfc4` — docs: implementation report for runtime and contract closure [IMPL-1..IMPL-8]
- **Result commit under verification:** `ffdec2b` (base `98c4f3f`)
- **Impl guide:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md`
- **Implementation report:** `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-impl-report-20260802-2355.md`
- **Source reports:** `docs/audits/latest-changes-review-20260802-2226.md`,
  `docs/audits/latest-changes-review-20260802-2229.md`,
  `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md`,
  `docs/audits/latest-changes-review-20260802-2214.md`
- **Reviewer:** Claude (impl-verify skill), independent — did not implement any card in this round
- **Toolkit version:** 5.3.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 8 |
| ✅ Implemented | 8 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 39 |
| DoD points met | 39 (100%) |
| Tests required | 7 cards |
| Tests existing | 7 (100%) |
| Tests passing | 94 / 94 Python, 69 / 69 Node |
| Branch coverage (changed files) | N/A — no Python coverage tooling; Node ratchet passed with its receipt |
| Mutation score (changed files) | N/A — no mutation tooling; 4 mutations planted independently this round, all killed |
| New findings (holistic audit) | 1 |

## Completion score: 100%

`(8 * 1.0 + 0 * 0.5) / (8 - 0) * 100 = 100%`

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-1` | verified | `ffdec2b`; `references/runtime-execution.md` carries all 7 required sections and cites `8c86eae`; deleting `## Shared working directory` in a scratch copy turns 2 assertions red; `start-impl` measured 23,817 → 20,204 B (−3,613) by `git show 98c4f3f:… \| wc -c` vs `wc -c`; repo-wide grep finds no vendor model name in `impl-guide/SKILL.md` or `start-impl/SKILL.md` |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-2` | verified | `ffdec2b`; `RepeatableArtifactTests` builds a real `git init` + commit repo per role, 4 roles × 2 stamped runs clean and 4 × fixed name still raising `immutable`; independent repo-wide grep for `*-impl-guide.md` / `*-impl-report.md` / `*-verify-report.md` finds nothing outside `docs/` and the deliberate fixture strings. See IV-01: the permanent guard is narrower than the invariant |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-3` | verified | `ffdec2b`; re-ran the matcher myself — 15 briefs, 0 omissions, 0 false claims at threshold 0.5, strongest forbidden competitor 0.377; recomputed every family ceiling from the tree and all 5 match `measured_max` and the stated `×1.10` rule exactly; outcome vocabularies confirmed read from `finding_guard.py` via `ast.parse`; 16 tests in 0.225–0.232 s |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-4` | verified | `ffdec2b`; I ran the DoD command against the real vault (read-only): `exit 0`, `manifest deklaruje session_contract: 3`, 162 notes reported historical. I also extracted the pre-change `doctor.sh` from `98c4f3f` and ran it against the same vault: `exit 1` with 7 FAILs. 12 fixture tests over 3 vaults, including the unknown-contract warn-and-skip path |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-5` | verified | `ffdec2b`; my own 7-case Git fixture (independent of the shipped tests): committed `verified` → `partial` errors and names only the changed file, the same report with an `IV-01` row passes, `not checked` passes, `failed`/`blocked` error, committed `partial` → `verified` passes, `verified` → `verified` passes |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-6` | verified | `ffdec2b`; removing `"-z"` from the `git diff` invocation in a scratch copy turns exactly `test_rejects_a_committed_mutation_at_a_non_ascii_path` red (27 pass, 1 fail) and the failure is the silent `[]`, not a wrong error; the test asserts a clean `git status` before the assertion, so only the diff side can supply the path |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-7` | verified | `ffdec2b`; both sentences present and placed on the ID-preservation rule itself — `ux-review/SKILL.md` step 4 and `legal-review/SKILL.md` step 6 — each naming the multi-source `**Source:**` mechanism, `finding_guard.py open`, and the already-closed exclusion; payload budget ok (ux 4,688 B, legal 5,125 B) |
| `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#IMPL-8` | verified | `ffdec2b`; `GUARD.CARD_HEADING` no longer matches any line of `impl-verify/SKILL.md`; restoring `### IMPL-1: {title}` in a scratch copy turns exactly 3 tests red with `IMPL-1 has no exact source finding reference`; `impl-guide/SKILL.md:135` keeps `### IMPL-{NR}: {Title}` and the test requires it to parse as a card |

Allowed outcomes: `verified`, `partial`, `failed`, `not checked`, `blocked`. One row per guide card.

---

## Per-card verification

### IMPL-1 — runtime-neutral execution contract for Claude Code and Codex ✅

**Status:** The vendor-model vocabulary is gone from the planning contract, the runtime detail moved into a new on-demand adapter, and `start-impl` got cheaper rather than larger.

**DoD checklist:**
- [x] No vendor model name in the card template, examples, or execution plan — `grep -niE '\b(opus|sonnet|haiku|gpt-|o3|gemini)\b' impl-guide/SKILL.md start-impl/SKILL.md` returns one line only: `impl-guide/SKILL.md:225`, which is the prohibition itself ("it never names a vendor model")
- [x] Neutral tier + capability line documented and used — `**Reasoning tier:** {high OR standard}` and `**Requires:**` in the card template (`impl-guide/SKILL.md:140-141`), `reasoning: high|standard` in the execution-plan examples, `| Reasoning |` column in the round table, and the `## REASONING TIER AND CAPABILITY REQUIREMENTS` section replacing `## MODEL ASSIGNMENT`
- [x] `references/runtime-execution.md` covers all six required elements — detection (`## Step 1`, including "ask the user one question" on ambiguity), tier mapping resolved live (`## Step 2` with the explicit rule "Enumerate the accepted values at run time; do not carry a list in this file"), isolated path, shared-directory path with disjoint ownership and serialized integration, single-agent fallback, and the mandatory HEAD precondition citing `8c86eae` by name
- [x] `start-impl` delegates and does not grow — measured independently: `git show 98c4f3f:start-impl/SKILL.md | wc -c` = 23,817; `wc -c < start-impl/SKILL.md` = 20,204. Delta −3,613 B, exactly the reported figure. The 100-line inline worktree/merge/loss-reporting protocol is gone from the invocation path and lives in the 7,718 B adapter
- [x] Contract assertions pass for both declared runtimes — `declared_runtimes()` derives them from `install.sh` (`.claude/skills`, `.codex/skills` at lines 17-18), so a new runtime cannot be added without answering here
- [x] `start-impl` under 30,000 B; budget, suite, ruff, mypy pass — 20,204 B `ok`

**Tests:**
- Contract: ✅ 7/7 in `RuntimeExecutionContractTests`, all passing
- Non-vacuity reproduced by me: deleting `## Shared working directory` from a scratch copy of the reference fails `test_the_adapter_covers_every_execution_path` (subTest names the missing section) and errors `test_the_shared_directory_path_is_a_first_class_option`

**Edge cases:**
- ✅ Single-agent sequential fallback documented with the reporting requirement (`runtime-execution.md:109-113`), and mirrored in `start-impl`'s "Single-workstream fallback"
- ✅ "Never fake isolation" stated as its own bolded rule with the concrete consequence (an agent that believes it is isolated will commit/reset in a shared tree)
- ✅ No invented capability — the tier table's third column is "run at the session's own setting and record it", and unknown mappings are resolved at run time or asked

**Architecture:** ✅ The adapter is a shared `references/` file with the symlink already in place; it is on `start-impl`'s mandatory path (counted in its 52,580 B invocation) and off every other skill's.

**Notes:** `references/goal-loop.md:12` still says "a small fast model (Haiku by default)". That is outside this card's DoD scope (which names the card template, card examples, and execution-plan table of `impl-guide/SKILL.md`) and describes an external goal-loop evaluator rather than the card vocabulary, so it is not counted as a miss.

---

### IMPL-2 — every repeatable producer writes a new artifact, never over the old one ✅

**Status:** All three delivery producers plus `open-threads` are minute-stamped and carry the exact-predecessor `Source:` rule, and the non-vacuity check is permanent rather than a one-off measurement.

**DoD checklist:**
- [x] All three skills document a minute-stamped output path and the exact-predecessor rule — `impl-guide/SKILL.md` Step 6.2-6.3, `start-impl/SKILL.md` "Implementation report", `impl-verify/SKILL.md` "REPORT FORMAT"; each also documents the same-minute collision as the accepted residual
- [x] `README.md`'s artifact table matches — all three rows carry `-YYYYMMDD-HHMM.md`, plus a paragraph stating the predecessor rule
- [x] Two consecutive runs per role pass in a real Git fixture, and the fixed-name variant still fails — `RepeatableArtifactTests.second_run_errors()` runs `git init`, `git add -A`, `git commit` in a `TemporaryDirectory` and calls the real `guard_changes`; `test_two_minute_stamped_runs_keep_both_artifacts` asserts no `immutable` error and both files exist for 4 roles, `test_a_fixed_name_still_deadlocks_every_role` asserts the guard *does* raise for the same 4
- [x] No active-skill reference to a fixed output path remains — my own repo-wide grep across `*.md`, `*.py`, `*.sh`, `*.json`, excluding `docs/`, `.git`, `node_modules`, the lineage archive and `CHANGELOG.md`, returns only `tests/test_lightweight_contract.py` lines 192/204/216/515, which are the deliberate negative-fixture strings. The three out-of-ownership corrections the report discloses (`redo-code-review/SKILL.md:64`, `references/goal-loop.md:65` and `:98`) are present in the diff
- [x] Payload budget, suite, ruff, mypy pass

**Tests:**
- Unit/integration: ✅ 4/4 (`two_minute_stamped_runs`, `fixed_name_still_deadlocks`, `producers_document_a_minute_stamp`, `no_active_instruction_names_a_fixed_output_path`), all passing
- The fixture is a genuine Git repository, not a parse-level simulation — verified by reading `second_run_errors()` and by the fact that the same helper drives both the positive and the inverse assertion

**Edge cases:**
- ✅ Explicit-path selection flows unchanged; only output naming moved
- ✅ Same-minute collision documented as the accepted residual in all three skills and in `README.md`; no counter added

**Architecture:** ✅ Changes confined to the three delivery skills, `README.md`, and the contract test, plus the three disclosed orchestrator corrections.

**Notes:** See IV-01 — `test_no_active_instruction_names_a_fixed_output_path` covers only the three delivery `SKILL.md` files and `README.md`, which are exactly the files that were already correct; the three files that actually had to be corrected are outside its sweep. The DoD item is met at `ffdec2b`; the invariant is under-guarded going forward.

---

### IMPL-3 — a small measured evaluation layer for skill output quality ✅

**Status:** Not a dressed-up phrase check. Three of the four property groups compute something from the tree, and the fourth runs a real six-file lifecycle chain through the guard.

**DoD checklist:**
- [x] Five families in all four property groups where the property applies; gaps declared — `families.json` assigns every one of the 18 installed skills to a family or to `unassigned`, `test_every_family_and_every_installed_skill_is_accounted_for` enforces that, and `test_every_skill_outside_the_evidence_set_declares_its_gap` requires a written reason for `design-prototype`, `brain-memory`, and `session-wrap-up`
- [x] Routing measured with a documented deterministic matcher; omission 0; ceiling explicit — I reimplemented the driver against the shipped matcher: 15 briefs (one deliberately ambiguous, encoded as an allowed set of two owners), 0 omissions, 0 forbidden claims against `false_positive_ceiling: 0`, strongest forbidden competitor ratio 0.377 vs the 0.5 claim threshold. The corpus is the live `description:` frontmatter and the IDF weights are computed in the test — no vocabulary is hardcoded
- [x] Evidence and context-cost assertions read the skills, never a hardcoded duplicate — `guard_outcome_vocabularies()` walks `finding_guard.py`'s AST for `_parse_outcomes(...)` calls and returns `{'## Card results': {implemented, failed, skipped, blocked}, '## Card verification': {verified, partial, failed, not checked, blocked}}`; I executed it and got exactly the guard's live sets, including the `partial` semantics IMPL-5 changed this round. `guard_registers()` materializes each documented heading into a probe file and runs the real `GUARD.parse_artifact`
- [x] Module docstring states the evidence boundary — an explicit "Boundary — read this before quoting the tier as evidence" section: it cannot judge whether a review finds the right defects, whether a card is well scoped, or whether a report is useful; a green run means the skills are wired to produce checkable artifacts
- [x] Stdlib only; well under a second — imports are `ast, importlib.util, json, re, sys, tempfile, unittest, pathlib, types, typing`; I measured 16 tests in 0.232 s / 0.225 s / 0.231 s across three runs
- [x] Suite, ruff, mypy pass

**Tests:** ✅ 16/16 passing. Two of them are explicit non-vacuity controls (`test_the_mandatory_path_excludes_conditional_references`, `test_dropping_a_scope_ref_is_rejected_rather_than_ignored`).

**Ceilings independently recomputed** — every recorded value matches the tree and the stated `ceiling = ceil(measured_max × 1.10 / 1000) × 1000` rule, so none is an invented round number:

| Family | Measured max (mine) | Recorded | Ceiling | Rule check |
|---|---|---|---|---|
| review | 44,363 (extended-code-review) | 44,363 | 49,000 | ✅ |
| delivery | 52,580 (start-impl) | 52,580 | 58,000 | ✅ |
| experience | 103,082 (conversion-review) | 103,082 | 114,000 | ✅ |
| design | 45,340 (design-prototype) | 45,340 | 50,000 | ✅ |
| memory | 47,357 (vault-review) | 47,357 | 53,000 | ✅ |

**Edge cases:**
- ✅ No rebuilt graph matrix; the fixture is 6 lifecycle files and 15 briefs
- ✅ The design family's evidence gap is declared in `families.json` with the 69-Node-test reason, not skipped

**Architecture:** ✅ New test module and fixtures only; nothing outside `tests/` was touched by this card.

**Notes:** The card asked for 10–14 briefs and the fixture has 15 — above the suggested band, which strengthens rather than weakens the property. The conditional-reference classifier is accurate on every current case (`goal-loop.md` behind `--goal`, `quality-feedback-loop.md` behind "if quality scripts exist", `review-areas.md` behind the area-selection mode, `review-lifecycle.md` conditional for `session-wrap-up`), which I verified skill by skill.

---

### IMPL-4 — negotiate the session contract from the vault manifest ✅

**Status:** Both halves of the regression are closed by one change, and I reproduced the before/after against the real vault myself in read-only mode.

**DoD checklist:**
- [x] Contract number and cutover read from the manifest; no hardcoded number decides validation — `contract="$(frontmatter_value "$manifest" 'session_contract')"` and the matching `session_contract_cutover` line; `SUPPORTED_CONTRACTS="2 3"` is a capability declaration, and a value outside it warns and returns instead of asserting. The old `grep -Fqx 'session_contract: 2'` is gone and `test_doctor_does_not_hardcode_a_contract_number_for_validation` pins that
- [x] Pre-cutover notes are never failed — the loop `continue`s on `[[ "$stamp" < "$window" ]]` before any validation runs, and the window is `max(cutover, --since)`
- [x] v3 frontmatter, required sections, and the `record_type`/`delivery_state` pairing enforced post-cutover — `CONTRACT3_REQUIRED_FIELDS`, `allowed_delivery_states()`, `## Stan wykonania i provenance` for the six delivery record types, and `## Co powstało` when `artifacts:` is non-empty
- [x] Fixture vault covers historical-v2 / valid-v3 / invalid-post-cutover, one assertion per case — three fixture vaults (`contract3-vault`, `contract2-vault`, `unknown-contract-vault`), 12 tests; `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` pins the exact set of five failing notes, so an over-broad failure is caught as well as an under-broad one
- [x] Real-vault before/after — I ran both myself. Pre-change script extracted from `98c4f3f`: `EXIT=1`, 7 FAILs (2 on `2026-07-19-1815`, 3 on `2026-07-19-0943`, 1 on `2026-07-22-1543`, 1 on the v3 note `2026-08-02-2228`). Current script: `EXIT=0`, `manifest deklaruje session_contract: 3`, `okno walidacji kontraktu 3 od 2026-08-02-2228`, 162 historical notes reported as such. Nothing in the vault was written — I confirmed by inspection that the `--session-quality` path contains no write and every redirection is `>/dev/null`
- [x] Writer guidance in `brain-memory/SKILL.md` and `brain-memory/setup/README.md` describes negotiation, not a fixed version
- [x] Payload budget, suite, ruff, mypy pass — `brain-memory` 16,534 B `ok`

**Tests:** ✅ 12/12 passing; they run the real `doctor.sh` as a subprocess against a throwaway `--target-home`, so nothing reads the operator's config.

**Edge cases:**
- ✅ The fixture uses the pre-existing `--target-home` / `BRAIN_MEMORY_TARGET_HOME` redirect (present at `98c4f3f`, verified), so no new flag and no write to the user's config
- ✅ Real vault untouched
- ✅ A contract the linter does not implement warns and skips — `unknown-contract-vault` declares 99 and exits 0 with a warning and zero FAILs. I additionally probed a pathological `session_contract: *` in a throwaway fixture: the `case` pattern quotes the expansion, so it warns and skips rather than glob-matching

**Architecture:** ✅ Bash validator, skill guidance, setup README, fixtures, and one new test module — exactly the declared scope, plus the disclosed one-line `PROMPT-OTHER-MACHINE.md` correction.

**Notes:** The report's warning is accurate and I reproduced it: a bare `--session-quality` run (window = cutover) now fails on `AI/Sessions/2026-07-29-1812-claude-litro-sticky-search-pinned-card.md` for a missing `capture:` field. That is live vault data outside this repository's scope, the card forbids touching it, and the DoD command is unaffected.

---

### IMPL-5 — `partial` is a downgrade too ✅

**Status:** The downgrade set is `{failed, partial, blocked}` with `not checked` deliberately excluded, and I proved both directions on my own fixture rather than reading the shipped test names.

**DoD checklist:**
- [x] Committed `verified` + changed `partial` with no findings → error naming only the changed file — my case A: `docs/impl-guides/verify-report-20260802-2301.md: downgrades verified docs/impl-guides/guide.md#IMPL-01; reopening a verified card requires an IV finding row`. The committed predecessor is not named
- [x] The same report carrying an `IV-nn` row → no error — my case B: `[]`
- [x] Committed `partial` → new `verified` still produces no error — my case F: `[]`
- [x] `not checked` produces no error, with a test pinning it — my case C: `[]`; `test_treats_not_checked_as_an_abstention_not_a_downgrade` exists
- [x] Contract text names all three downgrade outcomes — `references/review-lifecycle.md:57-60` names `failed`, `partial`, `blocked` and adds the `not checked` exclusion
- [x] 47 existing tests, ruff, mypy pass — the suite is now 94 and green

**Tests:** ✅ 5 dedicated tests in `test_finding_guard.py` (`treats_partial_as_a_downgrade`, `accepts_a_partial_downgrade_carrying_an_iv_finding`, `treats_not_checked_as_an_abstention`, `accepts_a_new_verification_repairing_a_committed_partial`, plus the pre-existing `blocked` case), all passing.

**Independent fixture:** 7/7 cases behaved as specified (A–G above, including `failed`/`blocked` still erroring and `verified` → `verified` staying silent).

**Architecture:** ✅ One condition in `_silent_downgrades()`, one docstring, one contract sentence. `open_findings()` untouched, so closure stays an optimistic union.

---

### IMPL-6 — regression test for the diff-side `-z` parse ✅

**Status:** The guard now has a test that only the `git diff` side can satisfy, and it is provably load-bearing.

**DoD checklist:**
- [x] The test fails when `"-z"` is removed from the `git diff` invocation and passes with it — reproduced in a scratch copy: 28 tests → 27 pass, 1 fail, and the failing one is exactly `test_rejects_a_committed_mutation_at_a_non_ascii_path`. The failure mode is the silent one the report describes: `errors == []` rather than a wrong message
- [x] Worktree clean at assertion time — `self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")` runs before `guard_changes`, so `git status` provably contributes nothing
- [x] Suite, ruff, mypy pass

**Tests:** ✅ 1/1, passing. The path is `docs/audits/przegląd raportu.md` — space and non-ASCII in one name — and the assertion is on the exact error string, so an octal-escaped `\304\205` form would fail it.

**Architecture:** ✅ `tests/test_finding_guard.py` only, as scoped.

**Notes:** The disclosed macOS NFC/NFD sensitivity is real but conditional on `core.precomposeunicode` being forced off; recording it rather than guarding it is a proportionate call.

---

### IMPL-7 — producers that preserve IDs must mark persistence ✅

**Status:** Both producers now emit the mark the consumer-side rule needs, placed on the sentence that creates the defect.

**DoD checklist:**
- [x] Both skills carry the instruction naming the multi-source `**Source:**` mechanism and the `finding_guard.py open` enumeration — `ux-review/SKILL.md` step 4 (attached directly to "keep matching `UX-nn` IDs") and `legal-review/SKILL.md` step 6 (attached to "A rerun preserves matching `LEG-nn` IDs")
- [x] The already-closed exclusion is stated — both say "never one already closed by verification"
- [x] Payload budget and contract tests pass — `ux-review` 4,688 B, `legal-review` 5,125 B, both `ok`; `+455 B` total matches the diff

**Tests:** N/A by the card (no test scenario required); the payload budget and `test_finding_producers_use_stable_rows_and_lossless_check` cover both files.

**Edge cases:**
- ✅ `product-review`, `vault-review`, `extended-code-review` untouched, and their candidate status is recorded in the implementation report. I confirmed independently that none of the three carries preserve-across-rerun language today
- ✅ `impl-guide`, `redo-code-review`, `conversion-review` not touched by this card (the `redo-code-review` edit in the diff is IMPL-2's fixed-name sweep, on a different line)

**Architecture:** ✅ Two one-sentence additions inside the declared file ownership.

---

### IMPL-8 — the verification template must pass the check it mandates ✅

**Status:** The documented template now parses clean, the guide keeps the only colon that legitimately creates identity, and a test holds both ends.

**DoD checklist:**
- [x] `impl-verify`'s per-card heading no longer matches `^###\s+IMPL-\d+:` — `test_card_identity_is_created_only_by_the_planning_skill` asserts zero `CARD_HEADING` matches across the whole shipped file, for both `start-impl` and `impl-verify`
- [x] A test proves the documented templates parse clean and reverting the heading turns it red — reproduced: restoring `### IMPL-1: {title} — ✅/⚠️/❌/🔀/🗑️` in a scratch copy turns 3 tests red, including `docs/impl-guides/verify-report.md: IMPL-1 has no exact source finding reference` from the real `GUARD.analyze()`. The template is extracted from the shipped `SKILL.md` by role marker and materialized into a temporary `docs/impl-guides/` tree, not asserted as a substring
- [x] Payload budget, suite, ruff, mypy pass

**Tests:** ✅ 3/3 in `DocumentedTemplateTests`, passing. `collect_templates()` also fails loudly if a template is added, moved, or renamed such that it matches zero or two role markers.

**Edge cases:**
- ✅ `impl-guide/SKILL.md:135` keeps `### IMPL-{NR}: {Title}`, and the test requires it to parse as a card in two ways: `TEMPLATE_MARKERS["card"] = "### IMPL-{NR}:"` will not find the block without the colon, and `test_card_identity_is_created_only_by_the_planning_skill` asserts `GUARD.CARD_HEADING.match()` on the rendered heading

**Notes:** The second defect the test surfaced on its first run (the Handoff Scope line wrapping card refs and bare `IV-nn` IDs inside one backtick pair, which `GROUPED_REF` never matches) is real and fixed in the same diff — `impl-verify/SKILL.md` now closes the backticks before the IV IDs. That is the template drift this test exists to catch, and it is the kind of defect inspection had already missed twice.

---

## Holistic audit

### Consistency across cards — ✅

The five workstreams do not conflict. IMPL-2 and IMPL-1 edited different sections of the same three files in the prescribed sequential order and both survived integration. IMPL-3's evidence assertion depends on IMPL-8's template fix and on IMPL-5's vocabulary change, and both dependencies resolve at `ffdec2b`: the AST read returns `partial` in the verification set and the delivery family documents the whole vocabulary. No duplication was introduced — the runtime detail exists once, in `references/runtime-execution.md`, and `start-impl` names it rather than restating it.

One cross-card observation worth recording: `tests/test_lightweight_contract.py` now hosts three distinct concerns (lifecycle wiring, repeatable artifacts, runtime contract) in one 609-line module. They are cleanly separated into three `TestCase` classes with their own docstrings, so this is organization, not debt.

### Regressions — ✅

- `python3 -m unittest discover -s tests -t .` → 94 tests, OK
- `python3 references/finding_guard.py check --root . --base HEAD` → `ok (15 findings, 15 cards)`
- `python3 tools/skill_payload_budget.py` → ok; total 239,309 B; `design-prototype` remains the single documented over-target waiver
- `python3 -m ruff format --check .` → 362 files already formatted
- `python3 -m ruff check` → All checks passed
- `python3 -m mypy` → Success, no issues in 3 source files
- `cd design-prototype/tools && npm run test` → 69/69; `npm run test:coverage` → receipt `status: passed`; `npm run format:check` → clean; `npm run lint` → clean

No card downgrades an earlier committed `verified`, so the optimistic-union rule is not engaged by this report. Payload total moved 239,219 → 239,309 B (+90 B), which I recomputed from `98c4f3f` — the reported figure is exact.

### Missed aspects — ✅

All nine open findings from the four source reports became cards, and I checked each source table row by row: `…2226.md#{LCR-01,LCR-02,LCR-03}` → IMPL-1/2/3, `…2229.md#LCR-01` → IMPL-4, `…2214.md#LCR-06` and `…2306.md#IV-03` → IMPL-7 (both refs present on the card), `…2306.md#{IV-01,IV-02,IV-04}` → IMPL-5/6/8. Nothing from a source report was dropped, and no low-severity row was quietly filtered out — the guide's severity filter was `none`.

The intent behind LCR-01 (a guide generated as instructed must be executable as instructed in Codex) is served, not just its letter: the shared-directory path is described as first-class with its own discipline, rather than as a degraded fallback.

### Implementation cleanliness — ✅

No debug or WIP code, no commented-out blocks, no bare TODOs in the changed files (the `TODO` hits are `impl-verify`'s own checklist prose about reviewing TODOs). Documentation was updated in the same round: `README.md`, `CLAUDE.md` (file map, four new gotchas, version), `AGENTS.md` (version plus a runtime-neutrality paragraph), and `CHANGELOG.md`. `version.txt` moved 5.2.0 → 5.3.0 consistently across all three places. The three out-of-ownership corrections and the one `PROMPT-OTHER-MACHINE.md` line are disclosed in Deviations rather than buried. No test was relaxed, weakened, or deleted — I compared the test-name lists at `98c4f3f` and `HEAD`.

### Quality metrics — ⚠️ (tooling, not workmanship)

Python coverage and mutation tooling are still not configured, so both dashboard cells are N/A, as they were last round. The Node ratchet passed with its receipt (69 tests). In place of a mutation score I planted four mutations of my own and all four were killed: `-z` removal on the diff side (1 test red), the `impl-verify` colon heading (3 tests red), deletion of the shared-directory section from the adapter (2 assertions red), and the `partial` downgrade behaviour re-derived from scratch on an independent fixture (correct in all 7 directions). The new evaluation tier's per-family context ceilings are a genuine addition to this dimension: they turn a per-file byte cap into a per-invocation cost gate, and `conversion-review` at 103,082 B is the concrete case that shows why the two are not the same measurement.

### Security & performance of new code — ✅

`doctor.sh` remains read-only on the `--session-quality` path: every redirection is `>/dev/null`, there is no `mkdir`/`cp`/`mv`/`rm`/`tee`/`touch`, and I ran it against the real vault twice with no change. `set -euo pipefail` is in force. The `case " $SUPPORTED_CONTRACTS " in *" $contract "*` and `case " $allowed " in *" $delivery_state "*` constructs quote the expansion inside the pattern, so a manifest value of `*` is matched literally and warns instead of glob-matching everything — I probed this with a throwaway fixture rather than assuming it. `frontmatter_value()` reads only the frontmatter block and passes the key through `awk -v`, so a note body cannot inject a field. The new tests spawn `git` and `bash` only inside `TemporaryDirectory()` with `capture_output=True` and no shell, and every fixture path is constructed from `Path`, never interpolated into a shell string. The new tier adds 0.23 s to a 4.4 s suite — no unbounded loop, no network, no new dependency.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Missing test | 💡 low | IMPL-2 | `tests/test_lightweight_contract.py:514-523`; `redo-code-review/SKILL.md:64`; `references/goal-loop.md:65`, `:98` | `test_no_active_instruction_names_a_fixed_output_path` sweeps only `impl-guide`, `start-impl`, `impl-verify` and `README.md` — the four files that already used minute stamps. The three files that actually had to be corrected for the DoD (`redo-code-review/SKILL.md:64` and `references/goal-loop.md:65`/`:98`, all of which globbed `*-verify-report.md`) are outside the sweep, so reverting any of them keeps the suite green. The failure mode is a silent lookup miss — a skill globs for a name that a minute-stamped artifact no longer matches and simply finds nothing — which is the same silent-miss class as `…2306.md#IV-02`. State at `ffdec2b` is correct; only the guard against regression is narrower than the invariant. | Widen the sweep to every active `*/SKILL.md` and `references/*.md` (excluding `docs/` and the test's own fixture constants, e.g. by scanning for the three fixed names and allowlisting `tests/`), so the invariant the DoD states is the invariant the test enforces. |

## Recommendation

- ✅ **Implementation complete** — all 8 cards verified against their Definition of Done with independently reproduced evidence, all gates green, one low-severity follow-up. The iteration can be closed; IV-01 is a candidate for the next round, not a blocker.

## Suggested CLAUDE.md Updates

### Known Issues Updates
None to add. The four gotchas this round introduced (the `### IMPL-nn:` colon rule, the three downgrade outcomes, per-file budget versus per-invocation ceiling, and the prohibition on hardcoding the vault contract version) are accurate as written and I verified each against the code.

### New Patterns to Document
- **Runtime adapter:** `references/runtime-execution.md` is already in the Structure map. Consider one line under Conventions stating that a card declares `**Reasoning tier:**` and optional `**Requires:**`, and never a model name — the rule currently lives only in `impl-guide/SKILL.md` and `AGENTS.md`.
- **Per-invocation ceilings:** `tests/fixtures/skill-behaviour/context-budget.json` is now a second budget gate alongside `tools/skill_payload_budget.py`. The Quality gates block lists the unittest command that runs it, but the two-gate relationship is only explained in a gotcha.

## Suggested Memory Updates

None. The 10%-headroom rationale argued from 40 commits of measured growth is a correct application of the existing `question-arbitrary-defaults` preference, not new information about the user.

## Next step

To generate a fix plan from this finding, run:
`/impl-guide docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md`

## Handoff
- Source: `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md`, `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-impl-report-20260802-2355.md`
- Scope: `docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8}`, IV-01
- State: `verified`
- Evidence: `ffdec2b verified at 26dcfc4; 94 Python and 69 Node tests pass, finding_guard check --base HEAD ok, payload budget ok, ruff format/check and mypy clean; four independently planted mutations all killed; brain-memory/setup/doctor.sh --session-quality --since 2026-08-02-2228 exit 0 against the real vault versus exit 1 with 7 FAILs on the pre-change script`
- Next: `/impl-guide docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md`
