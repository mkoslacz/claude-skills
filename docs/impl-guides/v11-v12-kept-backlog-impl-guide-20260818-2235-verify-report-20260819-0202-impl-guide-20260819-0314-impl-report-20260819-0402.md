# Implementation Report — the four IVs of the backlog round, and the README floors

## Summary
- **Source guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
- **Source report:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`, `docs/audits/code-review-report-v11.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt on this guide`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05}`
- **Result commit:** `18ad24d`
- **Base:** `ea3989d`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code; `Workflow` chosen over `Agent` because only it carries a per-agent `effort`, so each workstream resolved its own tier rather than collapsing to the orchestrator's session value; four isolated worktrees, one per workstream, orchestrator integration in the primary tree.
- **Reasoning tier applied:** A `high` → Opus 5 at `xhigh`; B `high` → Opus 5 at `xhigh`; C `standard` → Sonnet 5 at `xhigh`; D `standard` → Sonnet 5 at `xhigh`. Effort was per-agent, carried on the launch call, not the orchestrating session's. No degradations, no mixed-bundle uplifts, no off-table cards.
- **Agent bases:** all four reported `ea3989d19d2ec3fc91bb1eb74f8e042987574caf` as their first HEAD — the expected base exactly. No fast-forward was needed or performed by any agent.
- **Baseline tests:** Python 1102, Node 356.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-01` | implemented | `87dfe1c`; the card's reading moves from `node row rejected: True` to `node row rejected: False` while `python row rejected: False` is unchanged. The commit is **insertions only** — 237 added, **zero deleted** — so no shipped line moved, and `NAMED_MEMBER.pattern` is additionally pinned as a constant. Live corpus effect over 64 committed probe tables: reports flagged `count_defective` go **33 → 22**, and the 11 that drop out are real committed Node rows that named their titles honestly and were being flagged for it. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-02` | implemented | `ea8e164`; `ProbeResultsTableInImplementationReportsTests` derives its subjects from `tracked_markdown_records()` narrowed by the `-impl-report-YYYYMMDD-HHMM.md` role shape, and its obligation from a **derived** claim predicate (`probe_claim_patterns`) rather than a phrase list. Boundary `PROBE_TABLE_RULE_COMMIT = 25eeead`; `PRE_RULE_PROBE_TABLE_VIOLATION_FLOOR = 26`; exceptions dict empty and each waiver self-invalidating. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-03` | implemented | `ea8e164`; `GoalTupleLabelsInImplementationReportsTests` reads the five labels out of `references/goal-loop.md`'s own declaring sentence twice over rather than listing them, so the guard cannot drift from the contract it enforces. It checks labels, not values — value agreement stays `impl-verify`'s. The card's reading moves from `tuple labels present: 2 of 5` to 5 of 5 on this report. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-04` | implemented | `2422afa`; the docstring now carries **225 rows / 71 artifacts** and names which reading it uses and at which commit. The figure was re-derived, not typed from the card — a fourth independent measurement agreeing with the verifier's and the orchestrator's, against the agent's 216/70. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-05` | implemented | `c417532`; **deletion branch taken**, with the reasoning recorded. The README's ratchet section no longer carries any percentage or `N tests` figure and names only `node.minimum_tests`, `node.required_files["render.js"]` and the baseline JSON by field path. The pre-fix inertness was reproduced first: lowering the enforced floors to exactly the published numbers left the scoped suite at `# tests 38 / # pass 38 / # fail 0`, an empty set difference. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A1` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py::rows_recording_a_count` — the Node branch | the whole `if … NODE_TEST_COMMAND.search(row[command]) and node_title_members(residue): continue` block → deleted | `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_a_node_test_row_may_name_its_reddened_titles`, `test_the_node_vocabulary_reaches_only_a_node_test_row` |
| `PROBE-A2` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py::rows_recording_a_count` — the `Command` key | `and NODE_TEST_COMMAND.search(row[command])` → `and True` | `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_the_node_vocabulary_reaches_only_a_node_test_row` |
| `PROBE-A3` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py::NODE_TITLE_MIN_WORDS` | `NODE_TITLE_MIN_WORDS = 5` → `NODE_TITLE_MIN_WORDS = 50` | `python3 -m unittest tests.test_runtime_execution_contract` | match | `test_a_node_test_row_may_name_its_reddened_titles`, `test_node_title_members_admits_every_title_the_node_suite_declares` |
| `PROBE-B1` | `…-impl-guide-20260819-0314.md#IMPL-02` | `tests/test_report_content_contract.py` (`probe_claim_patterns`) | the three-pattern tuple → `(probe_identifier_pattern(),)` | `python3 -m unittest tests.test_report_content_contract.ProbeResultsTableInImplementationReportsTests` | match | `test_the_boundary_commit_is_minimal_and_cannot_drift_forward`, `test_the_derivation_is_read_from_the_contracts_that_own_it`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, `test_the_predicate_reads_a_claim_a_full_table_and_a_narrowed_one` |
| `PROBE-B2` | `…-impl-guide-20260819-0314.md#IMPL-03` | `tests/test_report_content_contract.py` (`GOAL_TUPLE_RULE_COMMIT`) | `GOAL_TUPLE_RULE_COMMIT = "25eeead"` → `GOAL_TUPLE_RULE_COMMIT = "f23568e"` | `python3 -m unittest tests.test_report_content_contract.GoalTupleLabelsInImplementationReportsTests` | match | `test_every_recorded_goal_tuple_waiver_still_names_a_live_defect`, `test_no_post_rule_report_omits_a_goal_tuple_label`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` |
| `PROBE-C1` | `…-impl-guide-20260819-0314.md#IMPL-04` | `tests/test_finding_guard.py` — docstring of `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row` | the corrected 225/71 docstring → the pre-fix 216/70 wording (byte-exact revert) | `python3 -m unittest tests.test_finding_guard` | green-control | — |
| `PROBE-D1` | `…-impl-guide-20260819-0314.md#IMPL-05` | `design-prototype/tools/README.md` | post-fix README → pre-fix README (byte-exact whole-file revert) | `timeout 900 node --test test/quality/readme-quality-floors.test.js` | match | `the renderer ratchet section never quotes a floor-shaped number the baseline JSON does not enforce` |

`PROBE-C1` is a **declared green control** and its empty reddened set says so: a docstring correction
changes no assertion, so reverting it must redden nothing. It is recorded rather than omitted because
a card whose whole subject is a published number needs evidence that the number is not load-bearing.

`PROBE-D1` is Node-side and was measured by hand — snapshot, byte-exact payload, scoped command,
recorded reddened set, restore, `cmp`-verified byte-identical. `tools/probe_runner.py` was not
invoked and would have refused it `predicted-test-unknown`, which is correct: it resolves predicted
names only under `tests/`. The agent recorded its verdict as "mismatch → correctly reddened"; the
predicted and measured sets are equal, so under the toolkit's own vocabulary this is `match`, and it
is recorded as `match` here with the agent's wording named rather than silently replaced.

**This table is the first artifact `IMPL-02`'s own guard polices.** That is deliberate: the finding it
answers was that the previous round asserted forty-three probes in prose and pointed at an uncommitted
transcript.

## How the Node vocabulary was derived

`IMPL-01`'s DoD required the accepted shape to come from what the Node reporter actually prints rather
than from an invented grammar. The agent wrote a throwaway four-test file and ran the real runner on
Node v22.22.3. Both `node --test` (TAP) and `--test-reporter=spec` print the title **verbatim**, with
no token grammar to key on:

```text
not ok 1 - the ignore guard covers an explicit --out, not only the implicit default path
✖ no pipeline tool re-implements the containment check converter-policy.js owns (0.724073ms)
```

So the only checkable property is that the cell **quotes** the sentence, and the single axis
separating a real title from the two offender shapes is length. That length was measured, not chosen:
the repository's own Node suite declares **346 titles across 36 files** and the shortest is **6
words**; the shortest reddened title in any committed Node probe row is also 6; and the bare-count
offender `14 reddened, 9 predicted` is **4 words**. `NODE_TITLE_MIN_WORDS = 5` sits below every real
title and above the count, and `test_node_title_members_admits_every_title_the_node_suite_declares`
re-derives the live corpus through `git ls-files` so raising the constant past a real title fails.

## Quality gates — both blocks, whole, on the merged tree

Node 22 (`v22.22.3`) first on `PATH` for both blocks. Four cherry-picks, zero conflicts, no two
workstreams sharing a file.

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **`Ran 1122 tests`, `OK`** (base 1102) |
| four coverage floors | rc 0 / rc 0 / rc 0 / rc 0 |
| `finding_guard.py check --root . --base HEAD` | `ok (611 findings, 395 cards, 137 open); compared 605 of 605` |
| `tools/skill_payload_budget.py` | rc 0 |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck` | rc 0 / rc 0 / rc 0 / rc 0 |
| `timeout 900 npm run test` | **357 tests / 353 pass / 0 fail / 4 skipped** (base 356/352/0/4) |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

The Python count of **1122** is itself the Node-22 check this round documented: on ambient Node 26 the
suite reports `Ran 1097` against the previous baseline while still printing `OK`, because a
class-level skip hides four tests. Any count that does not move with the round is evidence the wrong
Node was selected.

## Deviations from plan

1. **`IMPL-05` took the deletion branch**, which the guide's gate 2 left to the report. The reasoning
   is recorded: the historical figures described a one-time Node 25.8.2 measurement conceptually
   distinct from the live floor (`minimum_tests: 305`, `render.js` at `65.5/41.27/56.76`), only
   `functions` coinciding by chance. Pinning would have meant presenting history as live state and
   re-editing on every baseline bump.
2. **`PROBE-C1` is a green control, not a reddening probe.** The card's DoD asked for a probe; a
   docstring carries no assertion, so the honest result is an empty set with the control declared.
3. **Prettier reformatted the new Node test on `--write`** (arrow-parens, one rewrap). No logic
   change; the targeted test, `lint` and `format:check` were re-run green afterwards.
4. **No agent ran a full suite or a documented gate block**, by instruction. The two complete blocks
   above are the orchestrator's, on the merged tree.

## Failed / skipped cards

None. All five cards implemented.

## Follow-up

A second `/impl-verify` on `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`,
re-measuring `IMPL-05` and `IMPL-37` against this tree, closes `docs/audits/code-review-report-v12.md#CR-26`
and `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01`.
It is the documented `partial` → `verified` re-measurement path, which this cycle has now used once
successfully.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05}`
- State: `implemented`
- Evidence: `18ad24d`; both documented gate blocks whole on the merged tree — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1122 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (611 findings, 395 cards, 137 open); compared 605 of 605 artifacts against the base`; `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`; seven revert probes, five `match`, one `green-control`, one hand-measured Node probe with a `cmp`-verified restore
- Next: `/impl-verify docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md`
