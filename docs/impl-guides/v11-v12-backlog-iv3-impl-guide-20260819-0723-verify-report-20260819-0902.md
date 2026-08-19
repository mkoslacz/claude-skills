# Implementation Verification Report — the delivery pair, the classification repair, and the waiver identity

## Verification moment
- **Date:** 2026-08-19 09:02:00
- **Branch:** `main`
- **Commit:** `17a93ffdfc9d880c88489a50fed038fef2d97854` — *docs: record delivery round 5 — the cycle's last implementation work*
- **Impl guide:** `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md`
- **Implementation report:** `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-impl-report-20260819-0840.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `none` — initial/full pass on this guide
- **Attempted cards:** `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04}` — explicit, no duplicate, none outside the guide, and equal to all four initial target cards
- **Source reports:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md`
- **Reviewer:** Claude (impl-verify skill), fresh independent session carrying no implementation reasoning
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** Claude runtime. **Model half, resolved: Opus 5** (`claude-opus-5`), the promoted rung of the `standard` pair in `references/runtime-execution.md`. **Effort half, not resolved:** this session was launched by a workflow orchestration script and the launch call's `effort` argument is not observable from inside it, so no point on the scale can be named; per `CLAUDE.md` it is recorded unresolved rather than guessed, and the two halves are resolved independently. The final implementing rungs the 0840 report records are workstream A `high` → Opus 5 at `xhigh` and workstream B `standard` → Sonnet 5 at `xhigh`; on the model half this verifier is at the stronger of the two, and on the effort half the comparison cannot be completed and is stated rather than papered over. Never `economy`.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 900000000`, `--min-free-bytes 2000000000`. Conservative estimate 18,554,880 allocated / 16,210,727 logical bytes; method: *"git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per command (none), so every filtered path — a Git LFS pointer file included — materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096"*. Observed free bytes 10,925,629,440 → 10,906,980,352; managed allocated 0 → 18,145,280; managed logical 0 → 16,247,243. Live owners before `[]`, after one — concurrency 1 against a limit of 2. `"admitted": true`, `"refusal_reason": null`; no refusal. One earlier invocation was refused before allocation (`estimate-unavailable:` — the spec must be an object with a `probes` list) for a malformed spec of this verifier's own; it allocated nothing (`"allocation_attempted": false`) and is recorded rather than hidden.
- **Managed-probe owner closeout:** one serial owner, `verifier:impl-verify-20260819-0900`, `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** after the probe batch the source is byte-identical to `17a93ff`: `git diff --stat HEAD` empty, `git status --porcelain` carrying only this verifier's own untracked `.probe-specs/` (removed before the report was written, leaving the tree clean). `sha1(git config --local --list | sort)` `9b3780be…` and `sha1(git config --global --list | sort)` `3d5bc137…` are the same values the 0700 head recorded. `sha1(git show-ref)` `05fd95a3…`, `sha1(.git/index)` `00ad70ba…`, `.git/worktrees` 0 entries, `.git/hooks` 14 entries, `.git/objects/info/alternates` absent, tracked bytes 16,206,958 over 902 files. `git status` was empty at the probe batch's start and end. **A foreign staged artifact appeared later, during the final gate run** — see `### A foreign staged artifact` below; it is another session's and was left exactly where it was found.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → rc 0, `"managed_path_count": 0`, `"managed_registered_count": 0`, `"allocated_bytes": 0`, `"logical_bytes": 0`, `"violations": []`, `"duplicate_owners": []`, `"private_object_stores": []`, `"registry_path_divergence": []`, `"rows": []`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 3 (75%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 22 |
| DoD points met | 22 (100%) |
| Tests required | 4 |
| Tests existing | 4 (100%) |
| Tests passing | 1130 / 1130 Python; 357 Node (353 pass / 0 fail / 4 skipped) |
| Branch coverage (changed files) | four documented floors rc 0 (91 / 83 / 83 / 85) |
| Mutation score (changed files) | N/A — four independent revert probes instead, all `match` |
| New findings (holistic audit) | 1 |

## Completion score: 100%

`(3 implemented × 1.0 + 1 implemented-differently × 1.0) / 4 × 100`. The one 🔀 is `IMPL-02`, whose
deviation is from the *source finding's* recommendation and not from the card: every bullet of the
card's own Definition of Done is met, and the deviation is measured correct below.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-01` | verified | `517c967`. The card's own reading now returns `{'run-probes': True, 'predicted': True, 'staged': True, 'index': True}` and `bytes: 29928` — under the 30,000 B target with **no** `TARGET_EXEMPTIONS` entry (the map still holds exactly `design-prototype` and `vault-review`). `delivery_probe_template(skill)` is driven by `DELIVERY_TEMPLATES`, whose two halves are derived rather than typed: the markers equal `{role for role in TEMPLATE_MARKERS if role.endswith("-report")}` and the skills are asserted distinct. `PROBE-V01` and `PROBE-V02` redden the **same two** tests from opposite files, which is the direct disproof of "one file checked twice". |
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-02` | verified | `517c967`. Re-derived independently: 39 files, 353 sites, **352 roots / 1 subtest** (was 331 / 22). The source finding's recommended equality is **false at HEAD** — 351 column-0 literal-title calls against 352 roots — and I located the single discrepant site myself before reading the claim. The shipped invariant is not weaker in any direction I could reach: see `### IMPL-02` below for the four mutations measured. `PROBE-V03` `match`. |
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-03` | verified | `517c967`. The over-claiming name is gone from `tests/`, `tools/` and `references/` (it survives only in immutable committed reports, correctly). `test_a_module_that_throws_on_load_is_refused_not_reddened` checks three halves, and the `converter-policy.js` control still refuses: `NAMED_MEMBER.search(…)` is `None` and `node_title_members(…)` is `[]`. |
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-04` | verified | `3ac0e46`. `assert_finding_identified_uniquely()` is a table-row identity requiring exactly one match, shared by all four call sites. Prose mentions no longer satisfy it (measured: 0 rows). All three real historical waivers in the two non-empty maps resolve to exactly one row each — I opened each report myself. `PROBE-V04` `match`. A residual quoted-region class is recorded as `IV-01`; it is 💡 low, latent, and does not touch the card's DoD. |

## Verification chain

- Report under test: `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-impl-report-20260819-0840.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md`
- Attempted set: `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04}`
- Re-measured set: all four — this is the initial/full pass, so there is no previously verified card to abstain on
- Cumulative verified set: `IMPL-01`, `IMPL-02`, `IMPL-03`, `IMPL-04`

### Contract validation before any card was measured

- The implementation report is committed (`17a93ff`), and its `Source guide:` and `## Handoff` both name the exact guide argument.
- Every `## Card results` ref belongs to that guide; the attempted set is explicit, duplicate-free, and equal to the guide's four cards.
- The five-value Goal tuple agrees byte-for-byte across the guide, the Goal doc and the implementation report: goal doc `…-2235-goal.md`, first guide `…-2235.md`, parent cycle `review-cycle-delivery-20260818-2235.md`, floor `medium`, profile `default`.
- Git ancestry, not filenames: the guide's commit is `2c2711f` (2026-08-19 07:35:42 +0200) and the implementation report's is `17a93ff` (08:45:09 +0200), with `2c2711f..HEAD` = `517c967`, `3ac0e46`, `17a93ff`. The report commit is strictly newer.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V01` | `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-01` | `impl-verify/SKILL.md` — the `## Probe results` prose | the round's added clauses → the pre-round two-sentence text | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 17a93ffdfc9d880c88489a50fed038fef2d97854 --owner verifier:impl-verify-20260819-0900 --spec .probe-specs/v01-implverify-prose.json --spec .probe-specs/v02-startimpl-prose.json --spec .probe-specs/v03-title-call.json --spec .probe-specs/v04-waiver-identity.json --max-live-owners 2 --max-managed-bytes 900000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=76/76, baseline measured) |
| `PROBE-V02` | `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-01` | `start-impl/SKILL.md` — the `## Probe results` prose | the clauses `b35377a` landed → the exact text they replaced, read from `b35377a~1` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 17a93ffdfc9d880c88489a50fed038fef2d97854 --owner verifier:impl-verify-20260819-0900 --spec .probe-specs/v01-implverify-prose.json --spec .probe-specs/v02-startimpl-prose.json --spec .probe-specs/v03-title-call.json --spec .probe-specs/v04-waiver-identity.json --max-live-owners 2 --max-managed-bytes 900000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=76/76, baseline measured) |
| `PROBE-V03` | `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-02` | `tests/test_runtime_execution_contract.py` — `NODE_TITLE_CALL` | the two-line `[^\S\n]*` form → the one-line `\s*\.\s*` form it replaced | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 17a93ffdfc9d880c88489a50fed038fef2d97854 --owner verifier:impl-verify-20260819-0900 --spec .probe-specs/v01-implverify-prose.json --spec .probe-specs/v02-startimpl-prose.json --spec .probe-specs/v03-title-call.json --spec .probe-specs/v04-waiver-identity.json --max-live-owners 2 --max-managed-bytes 900000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `test_a_receiver_binds_only_within_the_calls_own_line`, `test_the_root_subtest_split_agrees_with_each_calls_own_source_line` (ran=76/76, baseline measured) |
| `PROBE-V04` | `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-04` | `tests/test_report_content_contract.py` — the identity block of `assert_finding_identified_uniquely` | the nine-line `declared_finding_rows` + `assertEqual(len(rows), 1)` block → `test.assertIn(finding_id, text)` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 17a93ffdfc9d880c88489a50fed038fef2d97854 --owner verifier:impl-verify-20260819-0900 --spec .probe-specs/v01-implverify-prose.json --spec .probe-specs/v02-startimpl-prose.json --spec .probe-specs/v03-title-call.json --spec .probe-specs/v04-waiver-identity.json --max-live-owners 2 --max-managed-bytes 900000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `test_a_prefix_of_a_real_finding_identifies_none_and_a_real_one_identifies_one` (ran=62/62, baseline measured) |

Four of the report's five rows were re-executed independently, as one serial batch under one
`verifier:` owner at the exact 40-character commit under test. `PROBE-A4` (the `refused` verdict
token in `impl-verify/SKILL.md`) was not re-run under the CLI; its claim is instead checked directly
in `### IMPL-03` below, where the same assertion is exercised against both shipped templates.

**Tree state when these were measured.** The committed tree at `17a93ff`, **nothing staged**
(`git status --porcelain` empty apart from this verifier's own untracked `.probe-specs/`, which the
CLI declares and overlays itself). None of the four specs reads a `docs/` artifact, so no row's set
moves with the index; the four spec files were deleted after the batch and the global audit then
reported `managed_path_count: 0, violations: []`. Every `Reddened` cell above is this
re-execution's own printed output, not the 0840 report's and not the specs' predictions — which
happened to coincide, and the coincidence is recorded rather than presented as validation.

Each probe restored its target: the runner reports `restore-failed` as its own verdict and reported
`match` four times instead, and the owner closed out `{"clean": true, "path_absent": true,
"registration_absent": true}` with the post-batch source proved byte-identical to `17a93ff`.

---

## Per-card verification

### IMPL-01 — Make both delivery templates say what a probe cell may hold ✅

**Status:** Implemented, and paid for exactly as the card required — by a trim, not by a ceiling.

**DoD checklist:**
- [x] Both clauses land in `impl-verify/SKILL.md`'s `## Probe results` section, in that skill's voice — the card's own reading returns all four `True` (was `run-probes` alone), and the wording is the verification half's ("this re-execution's own measured output", "never the set the row under test recorded") rather than a copy of `start-impl`'s.
- [x] `start_impl_probe_template()` generalized into `delivery_probe_template(skill)`, and both rules asserted over both templates — `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` and `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state` each iterate `DELIVERY_TEMPLATES` with one `subTest` per skill. `start_impl_probe_template` no longer appears anywhere under `tests/` or `tools/`.
- [x] Paid for by a trim: `impl-verify/SKILL.md` 29,985 → **29,928 B**, and `TARGET_EXEMPTIONS` still holds exactly two entries, neither of them `impl-verify`.
- [x] The header-identity assertion still passes and is not weakened — `documented_probe_columns()` still ends in `assertEqual(headers["start-impl"], headers["impl-verify"], …)`; only its inline pair literal moved into `DELIVERY_TEMPLATES`. Both templates return the identical seven-column header, measured.
- [x] A revert probe per direction — `PROBE-V01` (remove from `impl-verify`) and `PROBE-V02` (remove from `start-impl`) redden **the same two tests**. Because the two payloads touch different files and both reach the same assertions, the helper demonstrably reads two files.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 76 tests`, `OK`; `python3 tools/skill_payload_budget.py` rc 0.

**Tests:** Unit ✅ — the module went 73 → 76 across the round.

**The trim, checked rather than accepted.** Both cuts are genuine restatements whose content survives:

- `## Next step` (−254 B) was inside the *report template* and restated routing that the template's
  own `## Recommendation` gives as four explicit branches with the exact commands, and that
  `## Handoff`'s `- Next:` gives again for the chosen one. The skill-level `## NEXT STEP` — the one
  `tests/test_lightweight_contract.py:2384` pins via `text.index("## NEXT STEP")` — is a different,
  upper-case heading and is untouched. `str.index` is case-sensitive, so the cut heading was never
  the pinned one.
- The `Be fair with "differently than plan"` guidelines bullet (−186 B) restates Step 2a's
  `🔀 **Implemented differently** — solution differs from the card, but the goal is achieved
  (evaluate whether this is acceptable)`, which is still there, is still what the Dashboard's
  `🔀 Differently than plan` row counts, and is the rule this very report applied to `IMPL-02`.

Neither literal appears anywhere under `tests/` or `tools/` — checked case-insensitively, not only
for the exact casing.

**Architecture:** ✅ Exactly the two files the card names.

---

### IMPL-02 — Read a module-level `test(` as a root, whatever precedes it 🔀

**Status:** Implemented, with a deviation from the *source finding's* recommendation that I measured
independently and found correct. Every bullet of the card's own DoD is met.

**DoD checklist:**
- [x] The receiver prefix cannot span a line break, and the fix is the general rule rather than the exposing shape: `[^\S\n]*` on both sides of the `.`, which is `\s*` minus the line break — any prefix shape that must cross a line stops binding, not only a comment ending in a word and a full stop.
- [x] Re-measured and recorded: **39 files, 353 sites, 352 roots, 1 subtest**. I re-derived this from `git ls-files` over `NODE_DISCOVERY_PATHSPECS` without reading the report's number first, and got the same figures; under the old pattern the same corpus gives 331 / 22.
- [x] A column-0 `test(` is a root whatever precedes it — the two-line fixture in `test_a_receiver_binds_only_within_the_calls_own_line` returns `receiver=''`, and its `line` is 2, the call's own line rather than the comment's.
- [x] The exposing shape added as a fixture asserted to be a **root** — verbatim in form, a comment sentence ending in a word and a full stop immediately above a module-level `test(`.
- [x] An invariant about the **classification**, not a third count — `receiver_disagreements()` compares each site's recorded receiver with an oracle read off that call's own physical line, and `test_the_root_subtest_split_agrees_with_each_calls_own_source_line` asserts the disagreement list is empty over the live corpus.
- [x] A revert probe naming the tests it reddens — `PROBE-V03`, `match`.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 76 tests`, `OK`.

**The deviation, verified in both halves.** This is the round's substance and I measured it before
reading the implementer's reasoning.

*Half one — would the recommended assertion have failed?* Yes. `…-0700.md#IV-01` recommended
asserting that "the count of column-0 title calls equals the count of sites the extractor calls
roots". At `17a93ff` that is **351 = 352**, false. I enumerated the discrepant site by set
difference rather than by trusting the claim, and it is
`design-prototype/tools/test/quality/runtime-seams.test.js:208` — a genuine module-level root
indented two spaces inside `for (const [order, description] of […])`. It is a top-level test that
prints alone; classifying it a root is right, and the recommendation would have shipped a guard that
fails against correct code. The finding's own arithmetic was skewed by the same site: it reported
"20 real roots the check never sees" as `351 − 331`, where the true number of misclassified roots is
**21**, which is what the 0840 report records and what I measure.

*Half two — is the shipped invariant weaker anywhere?* Not in any direction I could reach. Four
mutations, each measured over the live 39-file corpus:

| Mutation | Recommended equality | Shipped invariant + existing floors |
|---|---|---|
| the pre-round `\s*` receiver prefix (the actual defect) | would fail (351 ≠ 331) | **fails** — 21 disagreements, and `PROBE-V03` reddens two tests |
| a compensating pair of opposite misclassifications | would **pass** — counts cancel | **fails** — the check is per site, in both directions |
| "never record a receiver", the degenerate over-application | would **pass** — 353 = 353 | **fails** — `NODE_SUBTEST_SITE_FLOOR` and the disagreement list both bite |
| a narrowing of `NODE_TITLE_CALL` that drops real sites | would fail (independent enumeration) | **fails** — column-0-only leaves `dyn=0, recv=0`, breaking two floors; dropping backtick titles leaves 4 sites against a 300 floor |

The fourth row is the one direction where the recommendation carried something the shipped invariant
does not — an enumeration independent of the pattern under test — so I attacked it specifically
rather than assuming it away. Every narrowing I could construct trips an existing floor before it
reaches the classification check, so the gap is not reachable. Two further points make the oracle
genuinely independent rather than a second spelling of the pattern: `same_line_receiver` searches
`text[line_start:keyword_offset]`, a slice that cannot contain a newline by construction, so its own
`[^\S\n]*` is irrelevant to the result — a "fix" that reverted the whitespace class in *both*
patterns would still be caught; and the degeneration guard is two-sided, since a one-line
`await t.test('…')` still returns `receiver='t'`, `line=1`, which I ran directly.

**Edge cases:**
- ✅ The exposing shape → root. Measured.
- ✅ A real one-line member call → subtest, receiver intact. Measured; this is the direction a lazy repair would have broken, and it is why `352 / 1` rather than `353 / 0` is the right answer.
- ✅ The one recorded subtest is real: `implementation-package.test.js:251`, `await t.test(`, a dynamic title.

**Architecture:** ✅ One file, the one the card names.

**Notes on the recorded consequence.** `NodeTitleSite.line` now names the call keyword's own line, so
the finding's cited `converter-policy.test.js:70` and `readme-quality-floors.test.js:27` read `:71`
and `:28`. I confirmed both: line 71 and line 28 of those files are the `test(` calls themselves, and
the previous numbers pointed at the comment above. The change is a correction, not drift, and the
0840 report records it as a deviation rather than smoothing it over.

---

### IMPL-03 — Stop the anchor over-claiming for a module that throws on load ✅

**Status:** Implemented through the admitting route rather than the wording-only route, and the
admission is checked rather than asserted in prose.

**DoD checklist:**
- [x] The claim matches what is checked. The test is renamed to `test_every_reddened_test_set_the_node_runner_prints_has_an_admitted_member`, its docstring names "of tests" as the whole of the scope, and `NODE_TITLE_MIN_WORDS`' comment carries the same narrowing. The old name survives only inside immutable committed reports — nothing under `tests/`, `tools/` or `references/` still uses it.
- [x] The load-failure class is admitted through a stated route: `test_a_module_that_throws_on_load_is_refused_not_reddened` asserts three things — the bare path has no legal reddened cell, every `EMPTY_SET_MARKERS` spelling is a legal `Reddened` cell for that row, and `` `refused` `` is a verdict **both** shipped delivery templates actually offer. The third half is what stops the docstring from being a promise nothing keeps.
- [x] The `converter-policy.js` bare-path control still refuses — I ran it: `NAMED_MEMBER.search()` returns `None` and `node_title_members()` returns `[]`. The vocabulary gained no paths.
- [x] A revert probe — `PROBE-A4` in the 0840 report, `match`. I did not re-run it under the CLI; instead I exercised its assertion directly, confirming `` `refused` `` is present in both templates' collapsed probe prose, which is the property that probe reddens.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 76 tests`, `OK`.

**Tests:** Unit ✅ — one new test, three checked halves.

**Architecture:** ✅ One file, the one the card names. The card's "same anchor as IMPL-02" reasoning
holds: both land in one module and one agent wrote both.

---

### IMPL-04 — Make a waiver's finding id identify exactly one finding ✅

**Status:** Implemented. The substring hole is closed for every shape I could reach through prose,
and the residual class is quoted regions, recorded as `IV-01`.

**DoD checklist:**
- [x] The id identifies **exactly one** declared finding row, matched as an identity (`^\|\s*<id>\s*\|`) inside the report's own `## Findings` section, and the check fails when the count is not one — including when it is zero. The measured `#CR-3` case is rejected.
- [x] It stays in a single shared companion — `assert_finding_identified_uniquely()` — which **all four** call sites use (`TIER_ROW_EXCEPTIONS`, `TIER_FIELD_EXCEPTIONS`, `PROBE_TABLE_EXCEPTIONS`, `GOAL_TUPLE_EXCEPTIONS`). A fifth copy inherits the fix.
- [x] The `#CR-3`-shaped case joined `WaiverFindingReferenceShapeTests` beside the existing subTests, each under its own `subTest`, with a positive control (`#CR-02`, exactly one row) alongside the negative.
- [x] All four exception maps' current entries still pass. I verified this by opening each report myself rather than by trusting the suite: `operator-findings-20260804-1033.md#OP-02` → 1 row, `operator-findings-20260808-2003-….md#OP-01` → 1 row, `operator-findings-20260808-2310-….md#OP-01` → 1 row; the other two maps are empty.
- [x] A revert probe naming the test it reddens, under the mandated `run-probes` invocation — `PROBE-V04`, `match`.
- [x] `python3 -m unittest tests.test_report_content_contract` → `Ran 62 tests`, `OK`.

**Attack results.** I tried to pass a waiver with an id that is not a declared finding:

| Attack | Result |
|---|---|
| the id only in **prose** inside `## Findings`, including a sentence that spells the row out with pipe characters | **rejected** — 0 rows |
| the id only in a table under a **different** `## ` section (`## Expected effects`) | **rejected** — 0 rows |
| the id **struck through** in its row cell | **rejected** — 0 rows |
| the id appearing **twice** in the real table | **rejected** — 2 rows, not one |
| a heading that only looks similar (`## Finding decisions`) | **rejected** — 0 rows |
| the id only inside a **fenced code block** within `## Findings` | **accepted** — 1 row → `IV-01` |
| the id only inside an **HTML comment** within `## Findings` | **accepted** — 1 row → `IV-01` |

The two accepted shapes are the finding below. They are latent: across all 617 tracked reports there
are **zero** `## Findings`-prefixed headings inside a fenced block, and the three `## Findings`
sections carrying an HTML-comment opener carry it as table-cell text, not as a commented-out row. And for three of
the four call sites this is still a strict improvement — they previously used a bare
`assertIn(finding_id, text)`, which every one of the seven attacks above would have passed.

**Architecture:** ✅ One file, the one the card names. Leaving `waiver_finding_reference` pure-parse
and putting the identity check in a companion (deviation 3 of the 0840 report) is sound: the
well-formed subTest deliberately uses a fabricated `CR-999`, which a merged helper would have had to
reject.

---

## Holistic audit

### Consistency across cards — ✅

The two workstreams share no file, and the integration reflects that: `git diff --name-only
2c2711f..HEAD` is `impl-verify/SKILL.md`, `tests/test_report_content_contract.py`,
`tests/test_runtime_execution_contract.py` and the implementation report. `DELIVERY_TEMPLATES`
introduced by `IMPL-01` is consumed by `IMPL-03`'s new test in the same module, which is a
deliberate reuse rather than duplication — and it is the reason `IMPL-03`'s third half can assert a
property of the *pair*.

The one cross-card risk in this round was the guide's own sequencing claim, that `IMPL-01`, `-02`
and `-03` all write one file and must be one sequential agent. They do, and they are.

### Regressions — ✅

Both documented gate blocks were run whole, once, with this report staged, Node 22 first on `PATH`
for both. Results in `## Quality metrics` below. No card an earlier committed report marked
`verified` is downgraded here, so no `IV-nn` is owed on the downgrade rule; `IV-01` below is a new
defect in code this round added, not a regression of an earlier closure.

### Missed aspects — ✅

`…-0700.md#IV-01` and `#IV-02` and `…-0645.md#IV-01` and `#IV-02` are the four source findings, and
all four are addressed by the four cards. Nothing at or above the `medium` floor from either source
report is left unaddressed. The `IV-01` recommendation's literal form was not followed and that is
correct, as measured above; the finding's *intent* — that the anchor's root half must be exhaustive
and provably so — is served better by what shipped.

### Implementation cleanliness — ✅

No debug or WIP artifact, no commented-out code, no new TODO. Three commits in the range, each with
a scope-accurate message, and the working tree is clean at `17a93ff`. Documentation that needed to
move did move: `NODE_TITLE_MIN_WORDS`' comment, `NodeTitleSite`'s docstring and the anchor's
docstring all carry the new semantics rather than leaving the old claim standing.

**One evidence weakness, below finding threshold and recorded here instead.** All four `## Card
results` rows cite commits — `8a45aed`, `798576d` — that are **not ancestors of HEAD**; they are the
isolated worktrees' own commits, replayed onto `main` as `517c967` and `3ac0e46`. `8a45aed` and
`517c967` have byte-identical trees, so the content is provably the same, and the report's own
`Result commit: 3ac0e46` is reachable and correct. But a third party cloning this repository cannot
resolve either cited SHA, and the same SHA appears in four `--ref` cells of the probe table, which
makes those rows non-re-runnable elsewhere as written. This is why I re-derived every probe against
`17a93ff` rather than replaying the recorded invocations. It is not a card defect and not worth an
`IV` against a round whose claims all reproduce — but a card-evidence commit should be one that
survives on `main`.

### Quality metrics — ✅

One whole-suite run per language, with this report staged, no substitution: the coverage form **is**
the plain form for this repository, so `python3 -m coverage run --branch -m unittest discover -s
tests -t .` is what `Tests passing` is read from.

### Security & performance of new code — ✅

Test-only Python and one Markdown template. `declared_finding_rows` builds its row pattern with
`re.escape(finding_id)`, so a waiver id cannot inject a pattern; the section scan is a single linear
pass with no unbounded backtracking. `same_line_receiver`
anchors at `$` on a slice bounded to one physical line. No new I/O, no new subprocess, no network.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Identity-parser divergence | 💡 low | IMPL-04 | `tests/test_report_content_contract.py` — `declared_finding_rows` | The new row-identity parser reads raw source lines and treats **quoted regions as declaring identity**. Measured: a row line for `OP-01` whose only occurrence is inside a fenced block within `## Findings` returns 1 row, and so does one inside an HTML comment — so a waiver could cite a finding the report does not declare, and a withdrawn row commented out by its author would still satisfy a waiver. `references/finding_guard.py` answers the same question through `_reader_visible`, which masks HTML comments and strikethrough after CommonMark identifies `QUOTED_BLOCKS`, so the repository now has two readers that disagree about what a report declares — the exact class `CLAUDE.md` names when it says every identity parser consumes the one reader-visible representation. Latent: 0 of 617 tracked reports carry a fenced `## Findings` heading, and the 3 whose `## Findings` section carries an HTML-comment opener carry it as cell text. Strikethrough is already rejected, and prose already is — only quoting is open. | Feed `declared_finding_rows` the reader-visible text instead of the raw text: `references/finding_guard.py` already exposes `_reader_visible(content)` returning `(source, visible, quoted)`, and `tests/` already imports that module. Take the visible lines and skip any line whose index falls in a quoted span, in the one helper — do not add a second comment/fence stripper at the call site, which is what the convention forbids. Keep the two-sided `exactly one` assertion unchanged. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md#IV-01` | whether `declared_finding_rows` counts a finding row that exists only inside a fenced code block or an HTML comment | From the repository root run this exact one-line script; it builds its fixtures in memory, writes nothing, needs no fixture root, and carries no literal pipe so it survives this cell verbatim: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_content_contract import declared_finding_rows as D;P=chr(124);F=chr(96)*3;R=P+' OP-01 '+P+' x '+P;N=chr(10);fenced='## Findings'+N+N+F+'markdown'+N+R+N+F+N+N+'## Handoff'+N;O=chr(60)+'!--';Z='--'+chr(62);hidden='## Findings'+N+N+O+N+R+N+Z+N+N+'## Handoff'+N;print('fenced rows:',len(D(fenced,'OP-01')),'/ commented rows:',len(D(hidden,'OP-01')))"` — both numbers must become `0` for the finding to be closed. | `fenced rows: 1 / commented rows: 1` |

---

## Quality gates — both blocks, whole, with this report staged

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **`Ran 1130 tests in 970.362s`, `OK`** — the count the 0840 report records, on Node 22 (`v22.22.3`) first on `PATH`. On ambient Node 26 this suite reports a lower count while still printing `OK`, so the count is itself the evidence that the right Node was selected |
| four coverage floors (91 / 83 / 83 / 85) | rc 0 / rc 0 / rc 0 / rc 0 — measured 94% / 88% / 84% / 85% |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (618 findings, 401 cards, 102 open); compared 617 of 617 artifacts against the base`. Measured alone before the gate run it read **`131 open); compared 616 of 616`** — 617 → 618 findings and 134 → 131 open is exactly this report: four cards closed, one `IV-01` emitted. The further 131 → 102 and 616 → 617 is **not this report**: a foreign artifact was staged by another session while the suite ran — see below |
| `python3 tools/skill_payload_budget.py` | rc 0 — no ceiling raised, no exemption added, `impl-verify` under target on its own |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck` | rc 0 / rc 0 / rc 0 / rc 0 — `135 files already formatted`, `All checks passed!`, `Success: no issues found in 7 source files` |
| `npm ci` / `npm audit` policy | rc 0 / rc 0 — `found 0 vulnerabilities`, `npm audit policy accepted 0 advisory paths with 0 approved exceptions` |
| `timeout 900 npm run test` | rc 0 — **`# tests 357` / `# pass 353` / `# fail 0` / `# skipped 4`**, `duration_ms 118392` |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

**The staged run went red once, and the red was in this report rather than in the tree.** The first
`finding_guard.py check` with this report staged returned
`ERROR: …-verify-report-20260819-0902.md: Handoff Scope finding IDs differ: expected [], got ['IV-01']`
while the suite itself printed `Ran 1130 tests`, `OK` — so the separation needed no second run to
establish. The cause is worth recording because it is a live instance of this repository's own
reader-visible rule: an earlier paragraph of this report spelled an HTML-comment **opener**
literally, with no closer on that line, and `HTML_COMMENT` pairs an opener with the next closer
anywhere in the file under `re.DOTALL`, so the
mask ran forward across 77 lines and swallowed the `## Findings (sorted by severity)` heading. The
guard then correctly saw an artifact that emitted nothing and a Handoff claiming `IV-01`. Prose about
comment syntax has to be written in a way that does not *become* comment syntax; the fix was to name
the markers instead of typing them, here and in `IV-01`'s reading. The gate block above is the
measurement after that fix, re-run whole with the corrected report staged.

### A foreign staged artifact

`git status --porcelain` carried only this report when the final gate block started and read

```text
A  docs/audits/operator-decisions-20260819-0940-delivery-chain-backlog.md
A  docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md
```

by the time it finished. The first path is a concurrent session's operator triage of the 2026-08-04 …
2026-08-06 delivery chains, carrying `## Finding decisions` rows; it is **neither written nor staged
by this verifier**, and it is left exactly where it was found rather than committed or unstaged. It
is reported because it is in the index while a content-level gate reads `git ls-files`, and because
it is the whole of the difference between the two guard readings above: this verification closes four
cards and opens one finding (134 → 131), and that triage closes the remaining 29 (131 → 102). None of
those 29 is a card of this guide, so no row of `## Card verification` moves. The Python suite ran
`Ran 1130 tests`, `OK` across the window in which it appeared, and the guard is `ok` both before and
after it — but the honest reading of `102 open` is "two sessions' work", not this one's.

The paragraph you are reading is the one edit made after that whole-suite run — it exists to record
the artifact rather than to hide it. Every module that reads report content was re-run against this
final text with it staged: `python3 -m unittest tests.test_report_content_contract
tests.test_lightweight_contract tests.test_finding_guard` → `Ran 334 tests`, `OK`, and
`python3 references/finding_guard.py check --root . --base HEAD` → `ok` again. Saying which text the
1130-test run measured, and what was checked on top of it, is the point.

## Recommendation

⚠️ **New target IV planning required** — this report emitted `IV-01`. All four guide cards are
`verified`; the finding is 💡 low and falls **below** this package's `medium` floor, so it is
recorded as open work rather than replanned here. That is the same disposition
`…-0700.md#IV-02` and `…-0805-verify-report-20260819-0241.md#IV-01` already carry.

This is delivery round 5 of a bound of 5. `BOUND` fires before a sixth `/start-impl`, so `IV-01`
enters the cycle's terminal ledger as open work at `low`. Outside a package it would be
`/impl-guide docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md low`.

## Suggested CLAUDE.md Updates

### New Patterns to Document

- **A guide's DoD outranks the source finding's recommendation, and both get measured.** This round
  produced the second clean instance in one cycle: `…-0700.md#IV-01` recommended a count equality
  that is false at HEAD, the guide had already softened it to "assert something about the
  classification", and the implementer measured the recommendation before following it. The lesson
  worth keeping is the *shape of the check* — when replacing a recommended assertion, measure the
  replacement against the recommendation in **both** directions, including the one the recommendation
  was stronger in (here, enumeration independent of the pattern under test), rather than only showing
  the replacement catches the original defect.

## Handoff
- Source: `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md`, `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-impl-report-20260819-0840.md`, `none`
- Scope: `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-01`, `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-02`, `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-03`, `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-04`, IV-01
- State: `verified`
- Evidence: `17a93ff`; both documented gate blocks run whole with this report staged — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1130 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (618 findings, 401 cards, 102 open); compared 617 of 617 artifacts against the base` — of which this report is 134 → 131 open, the rest a foreign staged artifact named in the gate section; `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`. Four revert probes re-executed independently under the mandated `run-probes` CLI at the exact 40-character commit under test, all `match`, with capacity, closeout, source-integrity and post-join audit evidence recorded above. The strongest single independent test of this round's substance is `python3 -m unittest tests.test_runtime_execution_contract.ProbeResultsReportTests.test_the_root_subtest_split_agrees_with_each_calls_own_source_line`, which `PROBE-V03` reddens and which no count-based floor in the module can replace
- Next: `/impl-guide docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md low`
