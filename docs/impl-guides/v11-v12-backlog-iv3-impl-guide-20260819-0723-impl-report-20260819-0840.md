# Implementation Report — the delivery pair, the classification bug, and the waiver identity

## Summary
- **Source guide:** `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md`
- **Source report:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt on this guide`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04}`
- **Result commit:** `3ac0e46`
- **Base:** `2c2711f`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code; `Workflow` chosen over `Agent` for its per-agent `effort`; two isolated worktrees, orchestrator integration in the primary tree.
- **Reasoning tier applied:** A `high` → Opus 5 at `xhigh`; B `standard` → Sonnet 5 at `xhigh`. Effort per-agent on the launch call, not the orchestrating session's.
- **Agent bases:** both reported `2c2711f48943b7c40518c7744f82258c045c1f55` — the expected base exactly. No fast-forward.
- **Baseline tests:** Python 1126, Node 357.

**This is delivery round 5 of a bound of 5.** `BOUND` fires before a sixth `/start-impl`, so this
report closes the cycle's implementation work whatever its verification finds.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-01` | implemented | `8a45aed`; the card's reading moves from `{'run-probes': True, 'predicted': False, 'staged': False, 'index': False}` to **all four True**, and `impl-verify/SKILL.md` goes **29,985 → 29,928 B** — under target, no exemption added. `start_impl_probe_template()` is now `delivery_probe_template(skill)` driven by a `DELIVERY_TEMPLATES` tuple that three previously-inline copies of the pair now share. |
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-02` | implemented | `8a45aed`; the root/subtest split moves from `331 roots / 22 subtests` to **`352 roots / 1 subtest`** across the same 353 sites. The invariant added is per-site agreement against an oracle read off each call's own physical line, not a third count. |
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-03` | implemented | `8a45aed`; the over-claiming test is renamed to what it checks and the load-failure class is admitted through a **stated, checked route** — a new test asserts the bare path has no legal reddened cell, that an empty set is a legal `Reddened` cell for that row, and that `refused` is a verdict both shipped templates actually offer. |
| `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#IMPL-04` | implemented | `798576d`; `assert_finding_identified_uniquely()` matches a waiver's id as a **table-row identity** and requires exactly one match. `#CR-3` now feeds a rejected identity check where the old substring test passed vacuously. All four call sites use it; both non-empty exception maps were opened and checked by hand before the suite was trusted. |

## The deviation worth the whole round

`IMPL-02`'s source finding recommended a specific non-vacuity assertion: that the count of column-0
title calls should **equal** the count of sites the extractor calls roots. **That equality is false at
HEAD**, and following it would have shipped a wrong guard.

`design-prototype/tools/test/quality/runtime-seams.test.js:208` is a real module-level root indented
two spaces inside a `for (const [order, description] of […])` loop. After the repair there are **351**
column-0 title calls and **352** roots. The agent measured that before implementing, said so, and
implemented the stronger correct form instead — per-site agreement against an oracle read off each
call's own source line, which catches the same regression and catches it in both directions.

A verifier's recommendation is a hypothesis, not an instruction. This is the second time this cycle a
recommendation has been measured and found wrong before being followed; the first was
`IMPL-06`'s forbidden allowlist entry in the opening round.

Two consequences recorded rather than smoothed over: `NodeTitleSite.line` now names the call
keyword's own line, which is what makes the invariant checkable at all, and the finding's cited
`converter-policy.test.js:70` and `readme-quality-floors.test.js:27` accordingly read `:71` and `:28`.

## What the trim cut, and why each was a duplicate

`IMPL-01` cost +383 B of new prose against **15 B** of headroom, paid for with −254 B and −186 B:

- The report template's **`## Next step`** section. The emitted report stated its route three times:
  `## Recommendation`'s four branches carry the exact commands under an explicit "[One of:]",
  `## Handoff`'s `- Next:` carries the chosen one, and this section only restated them while pointing
  back at the first. Same shape as the Step 6 commit rule `start-impl` merged one round ago.
- The **`Be fair with "differently than plan"`** guidelines bullet — a restatement of Step 2a's 🔀
  outcome.

Both were checked against every literal in `tests/*.py` before cutting; neither is pinned. The
skill-level `## NEXT STEP` **is** pinned and was left alone. No `TARGET_EXEMPTIONS` entry was added;
this is the third trim this cycle and the third time no ceiling moved.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A1` | `…-0723.md#IMPL-01` | `impl-verify/SKILL.md` — the `## Probe results` prose | the added clauses → the pre-round text | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 8a45aedd9ff4c131930d2b16408fe4bea52c9ed9 --owner worker:workstream-a-<card> --spec .probe-specs/<spec>.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=76/76, baseline measured) |
| `PROBE-A2` | `…-0723.md#IMPL-01` | `start-impl/SKILL.md` — the `## Probe results` prose | the clauses landed by `b35377a` → the text they replaced | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 8a45aedd9ff4c131930d2b16408fe4bea52c9ed9 --owner worker:workstream-a-<card> --spec .probe-specs/<spec>.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=76/76, baseline measured) |
| `PROBE-A3` | `…-0723.md#IMPL-02` | `tests/test_runtime_execution_contract.py` — `NODE_TITLE_CALL` | `[A-Za-z0-9_$]*[^\S\n]*\.[^\S\n]*` → `[A-Za-z0-9_$]*\s*\.\s*` | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 8a45aedd9ff4c131930d2b16408fe4bea52c9ed9 --owner worker:workstream-a-<card> --spec .probe-specs/<spec>.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_receiver_binds_only_within_the_calls_own_line`, `test_the_root_subtest_split_agrees_with_each_calls_own_source_line` (ran=76/76, baseline measured) |
| `PROBE-A4` | `…-0723.md#IMPL-03` | `impl-verify/SKILL.md` — the documented verdict vocabulary | `\`refused\`, \`restore-failed\`. Use the sole` → `\`restore-failed\`. Use the sole` | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 8a45aedd9ff4c131930d2b16408fe4bea52c9ed9 --owner worker:workstream-a-<card> --spec .probe-specs/<spec>.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_module_that_throws_on_load_is_refused_not_reddened` (ran=76/76, baseline measured) |
| `PROBE-B1` | `…-0723.md#IMPL-04` | `tests/test_report_content_contract.py` — the identity check inside `assert_finding_identified_uniquely` | the nine-line identity block → the pre-fix vacuous `assertIn(finding_id, text)` shape | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 2c2711f48943b7c40518c7744f82258c045c1f55 --owner worker:workstream-b-impl04-20260819 --spec .probe-specs/impl04-workstream-b.json --overlay tests/test_report_content_contract.py --max-live-owners 2 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 900 --json` | match | `test_a_prefix_of_a_real_finding_identifies_none_and_a_real_one_identifies_one` (ran=62/62, baseline measured) |

**Tree state when these were measured.** Workstream A: the committed tree at `8a45aed`, **nothing
staged**; the only non-committed files were four untracked spec files under `.probe-specs/`, which the
CLI itself declares and overlays, and none of the four commands reads untracked `docs/` artifacts.
`.probe-specs/` was deleted afterwards and `audit --assert-clean` reported `managed_path_count: 0,
violations: []`. Workstream B: base `2c2711f` with the uncommitted fix passed as an explicit
`--overlay`, which is why its `--ref` is the base rather than its own commit.

Every `Reddened` cell is the runner's own printed output. All five predictions happened to equal it,
which is why every verdict is `match`; that coincidence is recorded rather than presented as
validation.

## Quality gates — both blocks, whole, on the merged tree

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **`Ran 1130 tests`, `OK`** (base 1126) |
| four coverage floors | rc 0 / rc 0 / rc 0 / rc 0 |
| `finding_guard.py check --root . --base HEAD` | `ok (617 findings, 401 cards, 134 open); compared 614 of 614` |
| `tools/skill_payload_budget.py` | rc 0 — no ceiling raised, no exemption added |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck` | rc 0 / rc 0 / rc 0 / rc 0 |
| `timeout 900 npm run test` | **357 tests / 353 pass / 0 fail / 4 skipped** |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

**One Node failure was measured and separated rather than reported as green.** The first integration
run returned `not ok 97 - held stale initialization cannot acquire resources or return a live layer`
in `test/comments/panel-controls.test.js`, a browser-backed test carrying a 300 s bound, while three
sessions were on the machine. Neither workstream touched any Node file this round —
`git diff --name-only 2c2711f..HEAD` returns `impl-verify/SKILL.md` and two Python test modules. The
file alone re-ran **6/6 green**, and the whole suite re-ran **357 / 353 / 0 / 4** with no concurrent
load. Recorded because a green figure with a failure behind it is worth less than a failure explained.

## Deviations from plan

1. **The source finding's recommended assertion was false at HEAD** and was replaced by a stronger
   correct one. Detailed above.
2. **`NodeTitleSite.line` semantics changed** beyond the literal DoD, because the invariant is not
   checkable without it.
3. **`waiver_finding_reference` was left pure-parse** and the identity check went into a companion all
   four sites call, because embedding it would have broken the existing "well-formed" subTest, which
   uses a fabricated `CR-999` id.
4. **No agent ran a full suite or a documented gate block**, by instruction. Workstream A additionally
   ran the four Python modules that open `impl-verify/SKILL.md` — 272 tests, all green — because the
   trim had to be measured against them.

## Failed / skipped cards

None. All four implemented.

## Handoff
- Source: `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md`
- Scope: `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04}`
- State: `implemented`
- Evidence: `3ac0e46`; both documented gate blocks whole on the merged tree — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1130 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (617 findings, 401 cards, 134 open); compared 614 of 614 artifacts against the base`; `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4` on an unloaded machine after one load-induced browser-test failure was isolated and re-measured; five revert probes, all `match`, each under the mandated CLI with its tree state recorded
- Next: `/impl-verify docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-impl-report-20260819-0840.md`
