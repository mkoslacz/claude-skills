# Implementation Verification Report — the four IVs of the backlog round, and the README floors

## Verification moment
- **Date:** 2026-08-19 04:50:00
- **Branch:** `main`
- **Commit:** `95741b885c8b85d3c7b374e636f7645b613dc939` — *docs: record delivery round 2 — the four IVs and the README floors*
- **Impl guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
- **Implementation report:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `none` — first pass on the 0314 guide
- **Attempted cards:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05}` — the implementation report's `## Card results` names all five, no duplicate, none outside the guide
- **Source reports:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`, `docs/audits/code-review-report-v11.md`
- **Reviewer:** Claude (impl-verify skill), fresh independent session with no implementation reasoning
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** Claude runtime. **Model half, resolved: Opus 5** (`claude-opus-5`), the promoted rung of the `standard` pair in `references/runtime-execution.md`. **Effort half, not resolved:** this session was launched by a workflow orchestration script and the launch call's `effort` argument is not observable from inside it, so no point on the scale can be named; it is recorded unresolved rather than guessed, and the two halves are resolved independently per `CLAUDE.md`. The rung is at least Opus 5 / `standard`-promoted and never `economy`. Final implementing rungs the 0402 report records: workstreams A and B `high` → Opus 5 at `xhigh`, workstreams C and D `standard` → Sonnet 5 at `xhigh`. On the model half this verifier is at or above every one of them; on the effort half the comparison against A and B cannot be completed, and that gap is stated rather than papered over.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 900000000`, `--min-free-bytes 2000000000`. Conservative estimate 18,264,064 allocated / 15,920,104 logical bytes; method: *"git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per command (none), so every filtered path — a Git LFS pointer file included — materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096"*. Observed free bytes 10,360,528,896 → 10,342,367,232; managed allocated 0 → 17,854,464; managed logical 0 → 15,956,396. Live owners before `[]`, after one — concurrency 1 against a limit of 2. `"admitted": true`, `"refusal_reason": null`; no refusal on any of the six invocations.
- **Managed-probe owner closeout:** six serial owners, each `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}` — `verifier:impl-verify-20260819-0430`, `verifier:impl-verify-20260819-0430b`, `verifier:impl-verify-20260819-0430-iv-d1`, `verifier:impl-verify-20260819-0430-iv-d2`, `verifier:impl-verify-20260819-0430-iv-d3`, `verifier:impl-verify-20260819-0430-iv-d4`.
- **Source-integrity evidence:** captured before and after the probe batch and compared with `diff`. Identical on `git status --porcelain`, `git rev-parse HEAD` (`95741b8…`), `sha1(git config --local --list | sort)` `9b3780b…`, `sha1(git config --global --list | sort)` `3d5bc13…`, `sha1(git show-ref)` `f210665…`, `.git/worktrees` (0 entries), `.git/hooks` (14 entries), `.git/objects/info/alternates` (absent). **Two fields moved, and neither is this verifier's:** tracked bytes 15,915,576 / 893 files → 15,966,689 / 894, and `sha1(.git/index)` `c2325ac…` → `a4c11ff…`. Both are explained by one staged artifact that appeared mid-run and is **not mine** — see `### A foreign staged artifact` below. The verifier's own six spec files lived under an untracked `.probe-specs/` in the source root only for the run and were removed before the report was written; untracked bytes are 0 both times.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → rc 0, `"managed_path_count": 0`, `"managed_registered_count": 0`, `"allocated_bytes": 0`, `"logical_bytes": 0`, `"violations": []`, `"duplicate_owners": []`, `"private_object_stores": []`, `"registry_path_divergence": []`, `"rows": []`.

### A foreign staged artifact

`git status --porcelain` was empty when this verification started and read
`A  docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0426.md`
by the time the probe batch finished. That file is the concurrent re-measurement of the **2235**
guide the 0402 report's `## Follow-up` predicts; it is another session's work, it was left staged and
untouched, and this verifier neither wrote nor committed it. It is reported rather than tidied away
because it is in the index while the gate block below runs, so `git ls-files` sees it and every
content-level gate reads it. It is a `-verify-report-` and therefore **not** a subject of either
guard this round shipped, both of which key on `-impl-report-YYYYMMDD-HHMM.md`; the post-rule subject
sets derived below are unchanged by its presence.

### Invocation-contract validation

All five checks pass, each measured rather than read:

- the implementation report is committed at `95741b885c8b85d3c7b374e636f7645b613dc939`; its
  `Source guide:` and `## Handoff` name the exact guide argument, and every `## Card results` ref
  belongs to it;
- guide, Goal doc, parent cycle and implementation report agree on the five-value Goal tuple —
  `Goal doc` / `First guide` / `Parent cycle` / floor `medium` / profile `default`, identical values
  in all four artifacts. The guide labels the fourth field `**Severity filter:**` where the other
  three write `**Severity floor:**`; the value is byte-identical, and no successor migration applies;
- the attempted-card set is explicit, has no duplicate and no card outside the guide, and equals all
  five initial target cards on this first pass;
- `Previous verification-chain head: none` is correct for a first pass;
- `git merge-base --is-ancestor ea3989d 95741b8` returns 0, so the implementation-report commit is a
  strict descendant of the guide commit `ea3989d19d2ec3fc91bb1eb74f8e042987574caf`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 5 |
| ✅ Implemented | 3 (60%) |
| ⚠️ Partial | 2 (40%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 24 |
| DoD points met | 22 (92%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | Python 1122 / 1122; Node 352 pass / 1 fail / 4 skipped of 357 under load, 353 / 0 / 4 quiet (see `### Regressions`) |
| Branch coverage (changed files) | 94% / 88% / 84% / 85% against the four documented floors, all rc 0 |
| Mutation score (changed files) | N/A — not configured |
| New findings (holistic audit) | 2 |

## Completion score: 80%

`(3 × 1.0 + 2 × 0.5) / (5 − 0) × 100`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-01` | partial | `7e2a2cb`, 237 insertions / 0 deletions; `NAMED_MEMBER`, `_TEST_ID`, `RAN_COUNT` and `EMPTY_SET_MARKERS` byte-identical to `ea3989d`; all three controls re-measured rejecting; `PROBE-V01`/`V02` reproduce. **The DoD's "derive the accepted shape from what the Node reporter actually prints" is not met:** the reporter prints 357 titles in this repository's own Node suite and four of them — `asset`, `capture`, `fig`, `generated` — are one word and are refused by `node_title_members`. The published floor justification ("shortest is 6 words") is a property of a literal-string source scan, not of the reporter's output. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-02` | verified | `60d4e35`; subject set derived independently — 72 tracked `-impl-report-` artifacts, 47 pre-rule claimants, 26 pre-rule violators, **1 post-rule subject (this round's own report) and it passes**. `PROBE-V04` (weaken the derivation), `PROBE-V08` (narrow this very report's header) and `PROBE-V09` (drift the boundary forward) all redden. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-03` | verified | `60d4e35`; five labels derived from `references/goal-loop.md` twice over; 71 pre-rule reports, 54 pre-rule violators with the measured report's exact three missing labels, **1 post-rule subject (this round's own report), 0 missing labels**. The DoD's own probe — drop a label from a post-boundary report — was not the probe the report recorded; this verifier ran it as `PROBE-V07` and it reddens, naming the label and the file. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-04` | partial | `fff8422`; the figure itself is **correct** — independently re-derived here as 225 rows / 71 files / 532 escaped-pipe occurrences at `ea3989d`, scope-insensitive. But the DoD's "record the command in the implementation report" is not met: the 0402 report records no derivation command anywhere, so its "fourth independent measurement" is the same unfalsifiable shape `IV-02` of the source report named. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-05` | verified | `18ad24d`; the README's ratchet section carries no percentage and no `N tests` figure; `PROBE-V11` reproduces the pre-fix revert exactly, `PROBE-V12`/`V13` prove the scoping in both directions — an identical stray `99.9%` / `41 tests` outside the section leaves the suite green and inside it reddens with the exact mismatch named. |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`.

## Verification chain

- Report under test: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- Attempted set: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05}`
- Re-measured set: the same five — first pass, so every attempted card is walked and no previously verified card exists to re-check
- Cumulative verified set: `#IMPL-02`, `#IMPL-03`, `#IMPL-05`

---

## Probe results

Thirteen probes, all executed by this verifier. The six managed ones ran through the sole generic
CLI at the exact 40-character commit; each spec was reconstructible from this table's own
`Target` / `Payload` / `Command` cells, which is what the seven columns exist for. The three
Node-side ones were measured by hand, because `tools/probe_runner.py` resolves predicted names only
under `tests/` and would refuse them `predicted-test-unknown` — the refusal is correct, not a bug to
route around.

`<CLI>` below abbreviates
`python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 95741b885c8b85d3c7b374e636f7645b613dc939 --owner verifier:impl-verify-20260819-0430 --max-live-owners 2 --max-managed-bytes 900000000 --min-free-bytes 2000000000 --json`,
with `--spec <the row's own spec>` appended.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V01` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — the Node branch of `rows_recording_a_count` | the whole `if command is not None and command &lt; len(row) and NODE_TEST_COMMAND.search(row[command]) and node_title_members(residue): continue` block → deleted | `<CLI> --spec .probe-specs/iv-a.json` running `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_a_node_test_row_may_name_its_reddened_titles`, `test_the_node_vocabulary_reaches_only_a_node_test_row` (`ran=70/70`) |
| `PROBE-V02` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — the `Command` key of that branch | `and NODE_TEST_COMMAND.search(row[command])` → `and True` | `<CLI> --spec .probe-specs/iv-a2.json` running `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_the_node_vocabulary_reaches_only_a_node_test_row` (`ran=70/70`) |
| `PROBE-V03` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — `NODE_TITLE_MIN_WORDS` | `NODE_TITLE_MIN_WORDS = 5` → `NODE_TITLE_MIN_WORDS = 50` | `<CLI> --spec .probe-specs/iv-a3.json` running `python3 -m unittest tests.test_runtime_execution_contract` | mismatch | `test_a_node_test_row_may_name_its_reddened_titles`, `test_node_title_members_admits_every_title_the_node_suite_declares`, `test_the_node_vocabulary_reaches_only_a_node_test_row` (`ran=70/70`) — three, against the two the 0402 report's `PROBE-A3` records |
| `PROBE-V04` | `…-impl-guide-20260819-0314.md#IMPL-02` | `tests/test_report_content_contract.py` — `probe_claim_patterns` | the three-pattern tuple → `return (probe_identifier_pattern(),)` | `<CLI> --spec .probe-specs/iv-b1.json` running `python3 -m unittest tests.test_report_content_contract.ProbeResultsTableInImplementationReportsTests` | match | `test_the_boundary_commit_is_minimal_and_cannot_drift_forward`, `test_the_derivation_is_read_from_the_contracts_that_own_it`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, `test_the_predicate_reads_a_claim_a_full_table_and_a_narrowed_one` (`ran=8/8`) |
| `PROBE-V05` | `…-impl-guide-20260819-0314.md#IMPL-03` | `tests/test_report_content_contract.py` — `GOAL_TUPLE_RULE_COMMIT` | `GOAL_TUPLE_RULE_COMMIT = "25eeead"` → `GOAL_TUPLE_RULE_COMMIT = "f23568e"` | `<CLI> --spec .probe-specs/iv-b2.json` running `python3 -m unittest tests.test_report_content_contract.GoalTupleLabelsInImplementationReportsTests` | match | `test_every_recorded_goal_tuple_waiver_still_names_a_live_defect`, `test_no_post_rule_report_omits_a_goal_tuple_label`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` (`ran=7/7`) |
| `PROBE-V06` | `…-impl-guide-20260819-0314.md#IMPL-04` | `tests/test_finding_guard.py` — docstring of `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row` | the corrected 225/71 docstring → the pre-fix 216/70 wording (byte-exact revert) | `<CLI> --spec .probe-specs/iv-c1.json` running `python3 -m unittest tests.test_finding_guard` | green-control | — |
| `PROBE-V07` | `…-impl-guide-20260819-0314.md#IMPL-03` | the implementation report under test — its `First guide` field | `- **First guide:** \`docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md\`` → deleted | `<CLI> --spec .probe-specs/iv-d1.json` running `python3 -m unittest tests.test_report_content_contract.GoalTupleLabelsInImplementationReportsTests` | mismatch | `test_every_recorded_goal_tuple_waiver_still_names_a_live_defect`, `test_no_post_rule_report_omits_a_goal_tuple_label`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` (`ran=7/7`) — this verifier predicted the first two; the third also reddens, so the guard is stronger than predicted |
| `PROBE-V08` | `…-impl-guide-20260819-0314.md#IMPL-02` | the implementation report under test — its `## Probe results` header row | the seven-column header → `&#124; Probe &#124; Card &#124; Verdict &#124; Reddened (set difference) &#124;` | `<CLI> --spec .probe-specs/iv-d2.json` running `python3 -m unittest tests.test_report_content_contract.ProbeResultsTableInImplementationReportsTests` | match | `test_every_recorded_probe_waiver_still_names_a_live_defect`, `test_no_post_rule_report_claims_a_probe_without_the_mandated_table`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` (`ran=8/8`) |
| `PROBE-V09` | `…-impl-guide-20260819-0314.md#IMPL-02` | `tests/test_report_content_contract.py` — `PROBE_TABLE_RULE_COMMIT` | `PROBE_TABLE_RULE_COMMIT = "25eeead"` → `PROBE_TABLE_RULE_COMMIT = "ea3989d"` (drift **forward**) | `<CLI> --spec .probe-specs/iv-d3.json` running `python3 -m unittest tests.test_report_content_contract.ProbeResultsTableInImplementationReportsTests` | match | `test_the_boundary_commit_is_minimal_and_cannot_drift_forward` (`ran=8/8`) |
| `PROBE-V10` | `…-impl-guide-20260819-0314.md#IMPL-02` | `tests/test_report_content_contract.py` — both pre-rule floors | `PRE_RULE_PROBE_CLAIM_REPORT_FLOOR = 47` and `PRE_RULE_PROBE_TABLE_VIOLATION_FLOOR = 26` → `0` and `0` | `<CLI> --spec .probe-specs/iv-d4.json` running `python3 -m unittest tests.test_report_content_contract.ProbeResultsTableInImplementationReportsTests` | green-control | — |
| `PROBE-V11` | `…-impl-guide-20260819-0314.md#IMPL-05` | `design-prototype/tools/README.md` | post-fix README → pre-fix README at `18ad24d^` (byte-exact whole-file revert) | `cd design-prototype/tools && node --test test/quality/readme-quality-floors.test.js` | match | `the renderer ratchet section never quotes a floor-shaped number the baseline JSON does not enforce` |
| `PROBE-V12` | `…-impl-guide-20260819-0314.md#IMPL-05` | `design-prototype/tools/README.md` — the nested-run section, **outside** the ratchet section | `in that tree sat at 0.0% CPU, and both nested hops were parked in` → the same line plus ` (an unrelated 99.9% and 41 tests figure)` | `cd design-prototype/tools && node --test test/quality/readme-quality-floors.test.js` | green-control | — |
| `PROBE-V13` | `…-impl-guide-20260819-0314.md#IMPL-05` | `design-prototype/tools/README.md` — **inside** the ratchet section | `single source of truth — \`node.minimum_tests\` for the suite-count floor,` → the same line plus ` (an unrelated 99.9% and 41 tests figure)` | `cd design-prototype/tools && node --test test/quality/readme-quality-floors.test.js` | match | `the renderer ratchet section never quotes a floor-shaped number the baseline JSON does not enforce` |

The three declared green controls, and what each demonstrates. `PROBE-V06` (`ran=225/225`): a
docstring carries no assertion, so reverting a corrected figure must redden nothing — the evidence
that the number is not load-bearing. `PROBE-V10` (`ran=8/8`): a floor is a staleness detector, not
the assertion that carries the rule, so zeroing both pre-rule floors is expected to stay green; see
`### The four defang vectors`. `PROBE-V12`: the scoping direction `IMPL-05` requires — a
floor-shaped figure elsewhere in the same file must not trip the guard.

Every restore was verified: the three Node-side probes each restored from a pre-probe snapshot and
`cmp` reported byte-identical, with `git diff --quiet -- README.md` clean afterwards; the six managed
probes ran in detached worktrees the source tree never saw, and each owner closed out
`{"clean": true, …}`.

`PROBE-V03` and `PROBE-V07` are recorded `mismatch` because the runner refuses a prediction that is
not the measured set, and in both cases **the measured set is the larger one**. `PROBE-V07` is this
verifier's own incomplete prediction and costs nothing; `PROBE-V03` is the 0402 report's row
re-executed with the set that report records, and is `IV-01` below.

---

## Per-card verification

### IMPL-01 — Give a Node revert probe a legal spelling ⚠️

**Status:** The second vocabulary works, the Python direction is untouched and every control still
rejects — but the length floor that *is* the vocabulary was calibrated against a literal-string
source scan rather than against what `node --test` actually prints, and four real printed titles fall
below it.

**DoD checklist:**
- [x] `NAMED_MEMBER`'s Python direction byte-identical — `NAMED_MEMBER`, `_TEST_ID`, `RAN_COUNT` and
  `EMPTY_SET_MARKERS` compared line-for-line against `git show ea3989d:tests/test_runtime_execution_contract.py`;
  `git diff --numstat ea3989d..HEAD` reports `237  0` for the file, so no shipped line moved at all.
- [ ] A second admitted vocabulary derived from what the reporter prints — **PARTIAL**. The *shape*
  (a quoted code span) is genuinely derived from the reporter: TAP prints `not ok N - <title>` and the
  spec reporter `✖ <title> (Xms)`, verbatim, with no token grammar. The *floor* is not. Re-measured
  from the real reporter output of `timeout 900 npm run test` on Node v22.22.3: **357 printed titles,
  of which four are one word — `asset`, `capture`, `fig`, `generated`** — the four subtests
  `design-prototype/tools/test/implementation-package/implementation-package.test.js` creates with
  `await t.test(label, …)` inside a loop over a literal array. `node_title_members` refuses all four.
  The extractor `NODE_TITLE_DECLARATION` only sees a quoted first argument, so a dynamically titled
  subtest is invisible to it; the corpus it derives is 347 titles at HEAD (346 at `ea3989d`, before
  `IMPL-05` added one), shortest `esc escapes all five HTML-significant characters` at six words —
  which reproduces the report's figure exactly, and is not the same set as "every title this
  repository's own `node --test` runs can print".
- [x] Both fixtures land, each asserted individually under `subTest` —
  `test_a_node_test_row_may_name_its_reddened_titles`, two `subTest` blocks.
- [x] The bare-count and refusal-code controls still reject, and a non-Node row does not gain the
  looser vocabulary — re-measured directly against `rows_recording_a_count`: honest Node row
  `rejected = False`; `14 reddened, 9 predicted` `True`; the `mutation-failed:` refusal-code cell
  `True`; a `python3 -m unittest` row carrying the identical Node-shaped cell `True`.
- [x] A revert probe — `PROBE-V01` and `PROBE-V02` reproduce the report's `PROBE-A1`/`PROBE-A2`
  exactly.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 70 tests`, `OK`.

**Tests:** Unit ✅ 5/5 new tests exist and pass. Integration/E2E N/A.

**Edge cases:**
- ✅ A Node row naming none of its reddened titles is still rejected.
- ✅ A table with no `Command` column keeps the strict vocabulary.
- ❌ A `node --test` subtest whose title comes from a variable — the reporter prints it and the
  vocabulary refuses it. `IMPL-37`'s original defect ("a Node-side revert probe with a real,
  non-empty reddened set has no legal spelling") therefore survives for that class.

**Architecture:** ✅ Insertions only, in the file the card names.

**Notes:** The anchor test is named
`test_node_title_members_admits_every_title_the_node_suite_declares` and its docstring calls its
subject "the live corpus of titles the Node reporter can print". Neither is true of the set it builds.
The honest repairs are either to widen the extractor to the dynamic-title class and lower the floor to
whatever survives, or to keep the floor and say in the constant's comment that a dynamically titled
subtest is knowingly outside the vocabulary and name the four. Both are one-file changes inside the
card's declared scope.

---

### IMPL-02 — Make a claimed probe produce a table a third party can re-run ✅

**Status:** Implemented, and — the interesting part — its subject set is not empty. It has exactly
one post-boundary subject, this round's own implementation report, and that report passes.

**DoD checklist:**
- [x] A contract test asserts a tracked `-impl-report-` artifact claiming probe evidence carries the
  template's columns, subjects derived from `tracked_markdown_records()` narrowed by role shape,
  invariant asserted rather than a count.
- [x] "Claims probe evidence" is derived, not a phrase list — three legs, all read at run time:
  `PROBE-<id>` from `start-impl/SKILL.md`'s own template row, `revert probe` and `reddened` from
  `references/review-lifecycle.md`'s defining clauses. The class docstring states what makes a report
  a subject and why.
- [x] Pre-rule corpus excluded by Git ancestry against `PROBE_TABLE_RULE_COMMIT = 25eeead`;
  the waiver's `columns` cell is compared with `assertEqual` against the report's live header, so it
  self-invalidates the day the report becomes compliant.
- [x] Floors, not equalities, each with a "the parser has stopped matching" message.
- [x] A revert probe weakening the derivation — `PROBE-V04` reproduces, and the same mutation is
  additionally pinned permanently in-tree as
  `test_weakening_the_claim_derivation_is_visible_on_the_regression_proof`.
- [x] `python3 -m unittest tests.test_report_content_contract` → `Ran 60 tests`, `OK`.

**Subject set, derived independently by this verifier** (not read from the report):

| Quantity | Measured |
|---|---|
| tracked artifacts matching `-impl-report-YYYYMMDD-HHMM.md` under `docs/impl-guides/` | 72 |
| of those, claiming probe evidence | 48 |
| pre-boundary claimants (added at or before `25eeead`) | 47 |
| pre-boundary claimants that violate the rule | 26 |
| **post-boundary subjects** | **1** |
| post-boundary subjects that pass | 1 (all of them) |

The single post-boundary subject is the report under test, carrying the full seven-column header.
`PROBE_TABLE_EXCEPTIONS` is `{}` and correctly so — there is nothing to waive.

**Tests:** Unit ✅ 6/6 exist and pass.

**Architecture:** ✅ One file, the one the card names.

**Notes:** The guard keys on `-impl-report-` only, so a `-verify-report-` — including this one —
carries a `## Probe results` table its own template mandates and no `test_report_content_contract`
assertion polices it. That is the card's stated scope, not a defect of it, but it is the obvious
next widening.

---

### IMPL-03 — Make the Goal tuple comparable in every implementation report ✅

**Status:** Implemented; same derived-subject machinery, one post-boundary subject, zero missing
labels.

**DoD checklist:**
- [x] All five labels asserted on tracked `-impl-report-` artifacts, same derived shape, same
  ancestry gate, same waiver bijection, floors not equalities.
- [x] Labels, not values — `missing_goal_tuple_labels` reads only the field openers, and
  `test_the_field_reader_takes_bullets_and_bold_lines_and_not_prose` pins that a label named in prose
  is not a field.
- [x] The membership is itself derived twice over from `references/goal-loop.md` — the declaring
  sentence yields `('Goal doc', 'First guide', 'Parent cycle', 'Severity floor', 'Start profile')`
  and every one is cross-checked against that file's own Goal-doc template.
- [x] A revert probe naming which label is missing and in which file — **not the probe the report
  recorded**, so this verifier ran the DoD's own: `PROBE-V07` deletes `- **First guide:**` from the
  post-boundary report and the guard reddens with
  `…-0402.md: the implementation report carries no field for First guide — …`. The message contract
  is additionally asserted in-tree through `goal_tuple_failure_message`.
- [x] `python3 -m unittest tests.test_report_content_contract` → `Ran 60 tests`, `OK`.

**Subject set, derived independently:** 71 pre-boundary implementation reports, 54 of them missing at
least one label; the report `IV-03` measured is among them with exactly
`['First guide', 'Severity floor', 'Start profile']`; **1 post-boundary subject, 0 missing labels**;
`GOAL_TUPLE_EXCEPTIONS` is `{}`.

**Tests:** Unit ✅ 7/7 exist and pass.

**Architecture:** ✅ Same file, reusing `IMPL-02`'s machinery as the guide required.

**Notes:** The report's `PROBE-B2` moved the boundary commit instead of dropping a label. Both are
worth having and the boundary probe reproduces (`PROBE-V05`), but the substitution is not listed
under `## Deviations from plan`. The card is `verified` because the DoD's substance — the guard names
the label and the file — is measured here and is pinned permanently in-tree.

---

### IMPL-04 — Correct the escaped-pipe figure a shipped test now publishes ⚠️

**Status:** The number is right and I am the fifth party to measure it. The DoD bullet that asks for
the *command* to be recorded in the implementation report is not met, so the figure is still a claim
nobody outside the round can re-run.

**My reading, stated exactly as the DoD requires of the docstring:** for every tracked Markdown file,
every physical line for which `finding_guard._cells()` returns a non-empty cell list, compare that
list against an escape-aware split (`(?<!\\)\|`, outer empties dropped, `\|` unescaped) and count the
lines where the two disagree.

| Corpus | Rows | Files | Escaped-pipe occurrences on those rows |
|---|---|---|---|
| `docs/**/*.md` at `ea3989d` (the commit the docstring names) | **225** | **71** | **532** |
| `docs/**/*.md` at HEAD `95741b8` | 225 | 71 | 532 |
| **all** tracked `*.md` at HEAD (701 files) | 225 | 71 | — |

The third row is the scope check: every affected row lives under `docs/`, so the figure does not
depend on how "committed, immutable artifacts" is scoped. Through the guard's own `_reader_visible`
representation I measure 224 / 70, one fewer — the masked reading the 0202 report also reports as
224 / 70. The docstring publishes the raw split-difference reading and names it, which is the reading
I confirm.

**DoD checklist:**
- [x] The docstring carries the measured figure and names which reading it uses — "the count of rows
  whose cell split differs between the shipped `_cells` and an escape-aware split".
- [ ] The figure is re-derived, not typed from the card, **and the command is recorded in the
  implementation report** — **MISSING**. The report's evidence cell asserts "a fourth independent
  measurement" and records no command; the whole report contains no command that would produce
  225 / 71. Grepping every backticked command in it returns test runners, gate commands and field
  names only. A reader who wants to check the number has to re-invent the reading, which is what this
  verifier did.
- [x] Point-in-time measurement stated and the commit named — "a point-in-time measurement at
  `ea3989d` that a later commit can only grow".
- [x] `python3 -m unittest tests.test_finding_guard` → `Ran 225 tests`, `OK`.

**Tests:** ✅ The subject test passes; `PROBE-V06` confirms the docstring is not load-bearing
(green control, `ran=225/225`).

**Architecture:** ✅ One docstring in the file the card names.

**Notes:** This is a two-line repair in a *new* implementation report — record the derivation command
— and it matters more than it looks: the same round shipped `IMPL-02` precisely because a claim with
no re-runnable evidence is not evidence. `216 rows in 70` was itself such a claim.

---

### IMPL-05 — Stop the README publishing floors that are inert ✅

**Status:** Deletion branch taken and recorded; the guard reddens on the return of the numbers and is
correctly scoped.

**DoD checklist:**
- [x] One branch taken and the report says which — deletion, with the reasoning recorded under
  `## Deviations from plan` (the historical figures described a Node 25.8.2 measurement conceptually
  distinct from the live floor).
- [x] A test fails if the README regains a floor-shaped number the baseline JSON does not carry, with
  the subject derived from the README text and the JSON —
  `the renderer ratchet section never quotes a floor-shaped number the baseline JSON does not enforce`
  slices the section by heading and compares every `N%` and `N tests` figure against
  `{node.minimum_tests, render.js.lines, .branches, .functions}` = `{305, 65.5, 41.27, 56.76}`. No
  literal floor is hardcoded, so a legitimate baseline bump does not break it.
- [x] A hand-measured revert probe with snapshot, byte-exact payload, scoped command, recorded
  reddened set, restore and `cmp` — `PROBE-V11` reproduces the report's `PROBE-D1` exactly, including
  the assertion message naming `62.98`.
- [x] `node --test test/quality/readme-quality-floors.test.js` green (3/3); `npm run lint` and
  `npm run format:check` rc 0 in the gate block below.

**Edge cases:**
- ✅ **Scoping, both directions.** `PROBE-V12` inserts `99.9%` and `41 tests` into the *nested-run*
  section and the suite stays `# pass 3 / # fail 0`; `PROBE-V13` inserts the byte-identical text into
  the ratchet section and it reddens naming `99.9`. The README already carries an unrelated `0.0%`
  at line 177 that the guard correctly ignores.
- ✅ The two older assertions (`remains 52 tests`, `55% / 30% / 50%`) are retained, so the earlier
  `CR-17` observable is not dropped by the new one.

**Architecture:** ✅ README plus one new test file, both named by the card.

**Notes:** The section slicer terminates on `\n#{2,3} `, so a `####` sub-heading would not end the
section. There is none today and the next heading is `### Nested full-suite run`, so it does not bite.

---

## Holistic audit

### Consistency across cards — ✅

No two workstreams share a file: `tests/test_runtime_execution_contract.py` (A),
`tests/test_report_content_contract.py` (B), `tests/test_finding_guard.py` (C),
`design-prototype/tools/README.md` + one new test (D). `git diff --name-only ea3989d..HEAD` lists
exactly those five paths plus the implementation report. `IMPL-03` reuses `IMPL-02`'s
`paths_added_before`, role regex, waiver bijection and boundary-minimality lock rather than cloning
them, which is what the guide asked for.

### Regressions — ✅

Both documented gate blocks were run whole, once, with this report staged, Node v22.22.3 first on
`PATH` for both.

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **`Ran 1122 tests` in 747 s, `OK`** |
| `coverage report --include='references/finding_guard.py' --fail-under=91` | rc 0 — 94% |
| `coverage report --include='tools/*' --fail-under=83` | rc 0 — 88% |
| `coverage report --include='references/scratch_workspace.py' --fail-under=83` | rc 0 — 84% |
| `coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | rc 0 — 85% |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (613 findings, 395 cards, 134 open); compared 608 of 608` |
| `python3 tools/skill_payload_budget.py` | rc 0 |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck --severity=error` | rc 0 / rc 0 / rc 0 / rc 0 |
| `node quality/check-npm-audit.js` with preserved stdout, stderr and exit-status evidence | rc 0 |
| `timeout 900 npm run test` | **`# tests 357 / # pass 352 / # fail 1 / # skipped 4`** — see below |
| `npm run test:coverage` | rc 0 |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

`Ran 1122` is itself the Node-22 check this round documented: an ambient Node 26 hides four tests
behind a class-level skip and still prints `OK` at a lower count.

**The one Node failure is the host, not the tree, and is measured as such.**
`the local coverage package command emits independently verifiable explicit and default receipts`
(`test/quality/executable-quality.test.js:773`) failed at `duration_ms: 300025` with
*"the nested coverage command exceeded its 300000 ms budget and was stopped"* — the named
`COVERAGE_PACKAGE_BUDGET_MS` backstop `CLAUDE.md` records, firing on a machine at load average 6–10
with several concurrent Claude Code sessions. Three independent readings separate it from a defect:
the same tree ran `# tests 357 / # pass 353 / # fail 0 / # skipped 4` earlier in this session before
the Python suite started; the file re-run alone immediately afterwards is `# tests 22 / # pass 22 /
# fail 0`; and the failure is a wall-clock budget, not an assertion about any artifact this round
touched. Unstaging this report cannot move a wall-clock bound, so the separation was made by
re-measurement rather than by re-running the block. Recorded rather than rounded up to green.

No card an earlier committed report marked `verified` is downgraded here — this is the first
verification of the 0314 guide — so no `IV-nn` downgrade row is owed for either `partial`.

### The four defang vectors — ⚠️

The operator's own list, each attacked with a probe rather than argued:

| Vector | Attack | Result |
|---|---|---|
| move the boundary commit **forward** | `PROBE-V09`: `PROBE_TABLE_RULE_COMMIT` `25eeead` → `ea3989d` | ✅ closed — `test_the_boundary_commit_is_minimal_and_cannot_drift_forward` reddens |
| move the boundary commit **backward** | `PROBE-V05`: `GOAL_TUPLE_RULE_COMMIT` `25eeead` → `f23568e` | ✅ closed — three tests redden |
| empty the exception dict | both maps are `{}` today, so the direct attack is vacuous; the live half is whether the bijection bites at all. `PROBE-V07` and `PROBE-V08` each create a real post-rule violator out of this very report | ✅ closed — both redden `test_every_recorded_*_waiver_still_names_a_live_defect` on `sorted(justified - set(EXCEPTIONS)) != []`, which is computed from the corpus and cannot pass on an emptied map |
| leave a waiver prefix unconstrained | the recorded `"row": ""` hole is genuinely gone: `columns` and `labels` are compared with `assertEqual` against the live value, never `startswith`, and both are asserted non-blank | ⚠️ **one cell is still unconstrained** — see `IV-02` |
| lower a floor | `PROBE-V10`: both pre-rule floors → `0` | 🟨 **green — nothing reddens.** This is by construction ("floors, not equalities") and is true of the pre-existing `NamedModelInReportsTests` too, so it is not a regression of this round. What still holds is the pinned-report assertion beside each floor: with **both floors at zero and the claim derivation narrowed to its identity leg**, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` still fails on `assertIn(PROBE_TABLE_MEASURED_REPORT, violating)`. Measured in-process; the floors are a second line of defence, not the first. |

### Missed aspects — ⚠️

- The guide's `### What this guide does not carry` deliberately leaves
  `…-0805-verify-report-20260819-0241.md#IV-01` open at 💡 low. Still open, correctly.
- `v12#CR-26` and `…-2233.md#IV-01` depend on the 2235 guide's `IMPL-05`/`IMPL-37` converging. A
  concurrent session is running exactly that re-measurement (see `### A foreign staged artifact`);
  nothing in this pass touches it.
- Nothing in the two source reports at or above `medium` was silently dropped from the guide.

### Implementation cleanliness — ✅

No debug or WIP commits: four feature commits plus one docs commit, each naming its card and its
cherry-pick origin. No commented-out code, no new TODOs. `git diff` carries no leftover probe
scaffolding. Documentation was updated where the change is user-visible
(`design-prototype/tools/README.md`).

### Quality metrics — ✅

Coverage measured through the four documented floors rather than re-scoped, because the changed files
are three test modules and one README — the floors are the project's own contract for them and a
per-file coverage number over test files is not a meaningful figure. All four rc 0 at 94% / 88% /
84% / 85%. No mutation tooling is configured for the Python side; the round's own thirteen revert
probes are the mutation evidence and are recorded above.

One substitution, stated because an unstated one shrinks the measured set: `COVERAGE_FILE` was
pointed at a scratch path outside the repository so a concurrently running session could not clobber
the data file, and the same value was exported for all five coverage commands. It changes where the
data lands, not what is measured, and it also keeps a generated cache out of the tree.

An observation rather than a finding: `${TMPDIR}` holds **93** `design-prototype-node-coverage-*`
directories inside a 383 MB temporary tree. The budget-expiry path says outright that it does not
clean up, so each expiry leaves one behind; 93 says the leak is not only that path. Outside this
round's scope and outside the repository, but worth someone's attention.

### Security & performance of new code — ✅

The new code is three contract-test modules and one Node test. No new input surface, no endpoint, no
network call, no unbounded loop. `paths_added_before` remains two Git calls rather than one per path.
The Node corpus reader walks 36 files once per test; the whole module runs in 4.6 s.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Unfalsifiable record | ⚠️ med. | holistic | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md` — `## Probe results`, row `PROBE-A3` | The row records a reddened set of two tests and the verdict `match`. Re-executed under the mandated `run-probes` CLI with that exact payload, the measured set is three — `test_the_node_vocabulary_reaches_only_a_node_test_row` also reddens, necessarily, because its first sub-case expects zero offenders and a raised `NODE_TITLE_MIN_WORDS` makes the Node row an offender — and the runner returns `mismatch`. Every row's `Command` cell in that table names the inner test command rather than the mandated CLI invocation the template's worked row shows, which is how a hand-derived set got in. The first table `IMPL-02` made mandatory therefore carries, at its first use, one row a third party re-running contradicts. | Make the template's worked row an assertion: state in `start-impl/SKILL.md`'s `## Probe results` section — as `impl-verify/SKILL.md` already does with "Use the sole command above, never a hand-written driver" — that the `Command` cell is the mandated `run-probes` invocation and the `Reddened (set difference)` cell is that runner's own measured output, never the spec's `predicted_reddened_tests`; pin both with a new assertion in `ProbeResultsReportTests`, which already owns the templates' probe vocabulary. |
| IV-02 | Guard gap | 💡 low | holistic | `tests/test_report_content_contract.py` — the waiver loops of `ProbeResultsTableInImplementationReportsTests`, `GoalTupleLabelsInImplementationReportsTests` and `NamedModelInReportsTests` | All three end `finding_path, _, finding_id = waiver["finding"].partition("#")` and then `assertIn(finding_id, source.read_text(...))`. A `finding` value carrying no `#` at all yields `finding_id == ""`, and `"" in text` is `True` for every file — so a waiver may name a report file and no finding, and pass. Measured: with a synthetic post-rule violator and `"finding": "docs/audits/code-review-report-v11.md"` the waiver test is green, while `"…#CR-999"` is correctly rejected. This is the recorded "leave a waiver prefix unconstrained" class in the `finding` cell instead of the payload cell; it is inherited from the pre-existing guard rather than introduced by this round, and it is latent because all three maps are empty. | Assert `finding_id` non-blank beside the existing `finding_path` existence check, in the one place the three loops share — or extract the four-line waiver-shape check into a helper all three call, so the next copy of this guard inherits the fix instead of the gap. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md#IV-01` | `tests/test_runtime_execution_contract.py::ProbeResultsReportTests` carrying an assertion that a delivery template requires the probe row's `Command` cell to be the mandated `run-probes` invocation and its `Reddened (set difference)` cell to be that runner's measured output | From the repository root run `python3 -m unittest tests.test_runtime_execution_contract.ProbeResultsReportTests` and read its trailing `Ran N tests` line; then list the class's own tests with `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as T;print(sorted(n for n in dir(T.ProbeResultsReportTests) if n.startswith('test_')))"` and check whether any of them opens a delivery template's probe section and asserts either rule. | `Ran 14 tests`, `OK`; the 14 names cover the documented columns, the four-column defect, the refusal-code cell, the bare count, `NAMED_MEMBER`'s forms, the Node vocabulary and the committed corpus — **none reads where a recorded cell came from**, and neither template states the rule. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md#IV-02` | whether a recorded waiver whose `finding` value carries no `#`-id is accepted by the probe-table waiver bijection | From the repository root run this exact one-line script. It needs no fixture, writes nothing to disk, and builds its own synthetic post-rule violator in memory by renaming the report's `## Probe results` heading: `python3 -c "import sys,unittest;sys.path.insert(0,'.');import tests.test_report_content_contract as M;rep='docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md';t=(M.ROOT/rep).read_text(encoding='utf-8');n=t.replace('## Probe results','## Probe evidence',1);M.PROBE_TABLE_EXCEPTIONS[rep]={'columns':M.rendered_probe_columns(n),'reason':'probe','finding':'docs/audits/code-review-report-v11.md'};o=M.ProbeResultsTableInImplementationReportsTests.reports;M.ProbeResultsTableInImplementationReportsTests.reports=lambda self:([(r,n if r==rep else x) for r,x in o(self)[0]],o(self)[1]);r=unittest.TestResult();M.ProbeResultsTableInImplementationReportsTests('test_every_recorded_probe_waiver_still_names_a_live_defect').run(r);print('waiver with an empty finding id accepted:',r.wasSuccessful())"` | `waiver with an empty finding id accepted: True` |

---

## Recommendation

- ⚠️ **Selective repair required** — exact repair set `IMPL-01,IMPL-04` remains on
  `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`.
  Run
  `/start-impl docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md IMPL-01,IMPL-04 docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`.

Both dirty cards are repairable inside their own declared scope: `IMPL-01` needs the Node-title
corpus and its floor reconciled with what the reporter prints (or the excluded class named in the
constant's comment), and `IMPL-04` needs the derivation command recorded — which a *new*
implementation report can carry, the committed one being immutable. `IV-01` and `IV-02` are new
lineage recorded here for planning after the repair lands; neither blocks it, and `IV-02` is below
this cycle's `medium` floor.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- ADD: `node --test` can print a title that is not a literal string in the source. Four exist today
  (`asset`, `capture`, `fig`, `generated`, from `t.test(label, …)` in
  `design-prototype/tools/test/implementation-package/implementation-package.test.js`). Any rule
  calibrated on a source scan of `test(`/`it(`/`describe(` with a quoted first argument is calibrated
  on a proper subset of what the reporter prints — measure against the reporter's own output instead.

### Pattern Clarifications
- *Quality gates* → the "four ways this class of guard has been defanged, all closed" sentence is
  half right and worth stating precisely: **lower a floor** is not caught by anything reddening, in
  the new guards or in the pre-existing `NamedModelInReportsTests`. `PROBE-V10` above puts both
  pre-rule floors at zero and the suite stays green. What survives a zeroed floor is the pinned
  measured-report assertion beside it, which is the real anti-narrowing anchor. Say so, rather than
  letting a future reader believe the floor itself is load-bearing.

### New Patterns to Document
- A revert probe whose payload edits a **module-level constant** must predict every test in the module
  that reads it, not only the tests the card is about. `PROBE-A3` of the 0402 report and `PROBE-V07`
  of this one both under-predicted for exactly this reason; the runner is right to call both
  `mismatch`, and in both cases the measured set was the larger one.

## Next step

Run the selective `/start-impl` command in `## Recommendation`, then verify against its newer
implementation report.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md`, `none`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-01`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-02`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-03`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-04`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-05`, IV-01, IV-02
- State: `partial`
- Evidence: `95741b885c8b85d3c7b374e636f7645b613dc939`; both documented gate blocks whole, with this report staged — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1122 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD`; `timeout 900 npm run test` → `# tests 357 / # pass 352 / # fail 1 / # skipped 4`, the single failure a host-load expiry of the documented `COVERAGE_PACKAGE_BUDGET_MS` backstop, separated from a tree defect by an isolated re-run at `# tests 22 / # pass 22 / # fail 0`; thirteen revert probes independently executed, ten `match`/`mismatch` with the measured set recorded, three declared green controls, every restore `cmp`-verified or closed out `{"clean": true}`
- Next: `/start-impl docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md IMPL-01,IMPL-04 docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
