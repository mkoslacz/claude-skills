# Implementation Report — the probe row and the waiver shape

## Summary
- **Source guide:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md`
- **Source report:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt on this guide`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#{IMPL-01,IMPL-02}`
- **Result commit:** `952bd61`
- **Base:** `71898ab`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code; `Workflow` chosen over `Agent` for its per-agent `effort`; two isolated worktrees, orchestrator integration in the primary tree.
- **Reasoning tier applied:** A `high` → Opus 5 at `xhigh`; B `standard` → Sonnet 5 at `xhigh`. Effort per-agent on the launch call, not the orchestrating session's. No degradations, no off-table cards.
- **Agent bases:** both agents reported `71898ab6ef6a4275305c12ebd8be0c92abb1d268` — the expected base exactly. No fast-forward.
- **Baseline tests:** Python 1122, Node 357.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01` | implemented | `22acc62`; the card's own reading moves from `names run-probes: True / forbids a predicted set: False / mentions the index or tree state: False` to **True / True / True**. Both clauses are pinned in `ProbeResultsReportTests` with the route derived from `MANAGED_PROBE_COMMAND` and cross-checked against the worked row, and the forbidden field name derived from `tools/probe_runner.py`'s `REQUIRED_FIELDS` — so renaming either fails the test instead of leaving the skill stale. |
| `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-02` | implemented | `e23c7bd`; `waiver_finding_reference()` is the single shared helper, and `grep -n 'partition("#")'` returns exactly one line — inside the helper. The card's reading moves from `waiver loops that partition on #: 4 \| a shared waiver-shape helper exists: False` to one call site per loop behind one helper. No exception map gained an entry. |

## What each card actually closed

**IMPL-01.** `start-impl/SKILL.md`'s probe section now carries two sentences it did not have, both in
the shape `impl-verify/SKILL.md` already uses: that the `Command` cell is the `run-probes`
invocation rather than the inner test command and the `Reddened` cell is the runner's own output
rather than the spec's prediction, and that a set read from staged or untracked artifacts moves with
the index so the row must name what was staged — *"one payload measured two, three and four"*, which
is the measurement that produced the finding rather than an invented rule.

The parse is anchored on the **last** `## Probe results` heading and proves its own anchor by
requiring the chosen section to carry a worked table row. A forward split reads Step 4's prose, which
has none. That trap was measured while the guide was written and `PROBE-A6` proves the anchor is not
inert.

**Byte budget: trimmed, no ceiling raised.** The addition is +274 B against **141 B** of headroom, so
Step 6's commit rule — which was stated twice, once inline and again three paragraphs later — was
merged into one statement to pay for it. The fixture's own `on_failure` ranks trimming above
re-flooring, and this is what that looks like in practice.

**IMPL-02.** Four call sites across three test classes ended their waiver loop with
`waiver["finding"].partition("#")` and then `assertIn(finding_id, text)`. With no `#` the id is the
empty string and `"" in text` is true for every file, so a waiver naming a report and no finding
passed all three guards. One shared `waiver_finding_reference()` now does the partition and asserts
the id non-blank; all four sites call it. The card's point was that the **next** copy of the guard
inherits the fix rather than the gap, and three corrected copies would have been the same defect one
round later.

The agent recorded one honest correction to the card's own text: the guide says "three guards … all
end their waiver loop", but there are **four** call sites — `NamedModelInReportsTests` owns two waiver
loops, one per exception map, inside one test method. The guide's own reading had already measured 4,
so the prose was the loose half.

## Probe results

Every `Command` cell is the mandated `run-probes` invocation and every `Reddened` cell is that
runner's own measured output — the rule `IMPL-01` of this guide landed, applied to its own evidence.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A4` | `…-0528.md#IMPL-01` | `start-impl/SKILL.md` — the Command/Reddened sentences | the two new sentences → deleted | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 22acc622dd9c36de3044da544179f02605b0077e --owner worker:workstream-a-card2 --spec .probe-specs/wsa-card2.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=73/73, baseline measured) |
| `PROBE-A5` | `…-0528.md#IMPL-01` | `start-impl/SKILL.md` — the index sentence | `A set read from staged or untracked artifacts moves with the index, so name what was staged — one payload measured two, three and four.` → deleted | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 22acc622dd9c36de3044da544179f02605b0077e --owner worker:workstream-a-card2 --spec .probe-specs/wsa-card2.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state` (ran=73/73, baseline inherited) |
| `PROBE-A6` | `…-0528.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — the last-heading anchor in `start_impl_probe_template` | `text.rsplit(PROBE_RESULTS_HEADING, 1)` → `text.split(PROBE_RESULTS_HEADING, 1)` | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 22acc622dd9c36de3044da544179f02605b0077e --owner worker:workstream-a-card2 --spec .probe-specs/wsa-card2.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state`, `test_the_probe_row_names_the_run_probes_invocation_that_produced_it` (ran=73/73, baseline measured) |
| `PROBE-B1` | `…-0528.md#IMPL-02` | `tests/test_report_content_contract.py` — `waiver_finding_reference` | the `assertTrue(finding_id.strip(), …)` guard → deleted | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref e23c7bdf26f0ded014b3836c2764acc15bbdae35 --owner worker:impl02-b-20260819 --spec impl02-probe-spec.json --max-live-owners 2 --max-managed-bytes 900000000 --min-free-bytes 2000000000 --timeout 900 --json` | match | `test_a_finding_with_no_hash_id_is_rejected_and_a_well_formed_one_is_accepted` (ran=1/1, baseline measured) |

**Tree state when these were measured:** each agent's own isolated worktree with nothing staged.
Workstream B's spec file was written outside the tracked tree and removed immediately, so no reddened
set could move with the index. Recorded because the rule this round landed requires it, and because
the finding that produced the rule came from three parties measuring three different sets for one
payload.

## Quality gates — both blocks, whole, on the merged tree

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **`Ran 1126 tests`, `OK`** (base 1122) |
| four coverage floors | rc 0 / rc 0 / rc 0 / rc 0 |
| `finding_guard.py check --root . --base HEAD` | `ok (613 findings, 397 cards, 134 open); compared 609 of 609` |
| `tools/skill_payload_budget.py` | rc 0 — no ceiling raised; `start-impl/SKILL.md` paid for its addition with a trim |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck` | rc 0 / rc 0 / rc 0 / rc 0 |
| `timeout 900 npm run test` | **357 tests / 353 pass / 0 fail / 4 skipped** |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

## Deviations from plan

1. **The guide said three waiver loops; there are four.** `NamedModelInReportsTests` owns two. The
   guide's own reading had measured 4, so the prose, not the measurement, was wrong. All four sites
   call the helper.
2. **`start-impl/SKILL.md` was trimmed to fit.** A duplicated commit rule was merged into one
   statement to pay for +274 B against 141 B of headroom. No ceiling was raised and no exemption
   recorded.
3. **No agent ran a full suite or a documented gate block**, by instruction. Both complete blocks
   above are the orchestrator's, on the merged tree.

## Failed / skipped cards

None.

## Follow-up

`impl-verify/SKILL.md` carries neither of the two new clauses, so the two delivery skills now
disagree about what a `Command` cell holds. It measures **29,985 B against a 30,000 B target — 15 B
of headroom** — so carrying the same text needs a trim first. Reported by the agent rather than
edited, because the file was outside its list.

## Handoff
- Source: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md`
- Scope: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#{IMPL-01,IMPL-02}`
- State: `implemented`
- Evidence: `952bd61`; both documented gate blocks whole on the merged tree — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1126 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (613 findings, 397 cards, 134 open); compared 609 of 609 artifacts against the base`; `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`; four revert probes, all `match`, each under the mandated CLI with its tree state recorded
- Next: `/impl-verify docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-impl-report-20260819-0618.md`
