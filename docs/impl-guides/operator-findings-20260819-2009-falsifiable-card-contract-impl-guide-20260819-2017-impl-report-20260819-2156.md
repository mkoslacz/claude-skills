# Implementation Report — a card point that must be able to produce a red test

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md`
- **Source report:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md`
- **Goal doc:** none — standalone `direct-change` delivery, planned without `--goal`
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- **Result commit:** `9612b70`
- **Base:** `c88a555`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code; `Workflow` chosen over `Agent` for waves 1 and 2 because it carries a per-agent `effort`, with one isolated worktree per agent. Wave 3 ran as a single `Agent` in the **primary checkout** deliberately: it owns the round's only full gate block, and the Node block needs the gitignored `node_modules` that a fresh worktree does not have (519 MB, and `npm ci` in a worktree is the documented cost). Orchestrator integrated waves 1 and 2 by `git cherry-pick -x`.
- **Reasoning tier applied:** wave 1 (workstreams D, E) `standard` → Sonnet 5 at `xhigh`; wave 2 (A, B, C) `high` → Opus 5 at `xhigh`; wave 3 (F) `high` → Opus 5 at `xhigh`. Effort was per-agent on the launch call, not the orchestrating session's, for waves 1 and 2; wave 3's single agent carried an explicit model with the session's effort. Every wave is single-tier, so no mixed-bundle uplift is owed and none was taken.
- **Agent bases:** all six agents reported `f677a18b6461fbbb10a1a06e467fb6e80ecb61ab` on their first `git rev-parse HEAD` — the harness cuts isolated worktrees from `origin/main`, which is many commits behind local `main`. Each took the one authorised recovery from `references/runtime-execution.md`'s `## Mandatory HEAD precondition` — clean tree, HEAD an ancestor, `git merge --ff-only <expected base>` — reported the new HEAD, and proceeded. Wave 1 fast-forwarded to `c88a555`, wave 2 to `61cebf2`. No agent stopped and no mismatch needed any other resolution.
- **Baseline tests:** Python 1176, Node 357 (353 pass / 0 fail / 4 skipped).
- **Final tests:** Python **1203** (+27, every one a guard from `IMPL-07`); Node **357** (353 / 0 / 4, +0 — no card reaches the Node surface).
- **Branch coverage (changed files):** `references/finding_guard.py` 94% (floor 91); `tools/*` 89% (floor 83); `references/scratch_workspace.py` 84% (floor 83); `references/review-cycle-phase-contract.py` 85% (floor 85). No card changed a source module; the floors are reported because the gate block ran whole.
- **Mutation score (changed files):** N/A — this toolkit runs revert probes instead. 27 probes, below.
- **Managed-probe capacity evidence:** one owner per batch, `--max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000`, both admitted, no capacity refusal.
- **Managed-probe owner closeout:** `integrator:wave3-impl07-batch-a` and `integrator:wave3-impl07-batch-b`, both closed out clean.
- **Source-integrity evidence:** measured after the final commit, each count paired with the command that produced it. `git worktree list | wc -l` minus the primary checkout → **27** worktrees beyond it; `git tag -l 'impl-save/*' | wc -l` → **27** tags; `git branch --list 'worktree-wf_*' | wc -l` → **27** branches. `git status --porcelain` → empty; `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → `managed_registered_count: 0`, `violations: []`; the untracked `.probe-specs/` overlay directory was removed before the hash was read. Six of those 27 are this delivery's own wave-1 and wave-2 worktrees; the other 21 predate it, and all of them are the subject of an open finding — `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-02` — whose reclamation is owed by the operator-confirmed `landed` row queued after this delivery, not by these seven cards.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → zero registrations, zero violations, run after the integrated commit.
- **Total cards:** 7 | ✅ 7 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. `IMPL-03` and `IMPL-05` share workstream C because they share `impl-verify/SKILL.md`, which is file ownership rather than a merged root cause.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-01` | implemented | `353636e`; the card template's two list regions now prompt for claims. The source report's own `OP-01` observable moves from `[]` to three bullets, all three moved rather than one. The author closed the set of legal bullet shapes at exactly **two** — a claim that can be contradicted, or the declared string `"not testable, and why"` — which is what makes a third shape *observable* rather than a matter of taste, and is the property `IMPL-07` derives its guard from. `impl-guide/SKILL.md` 29,864 → 30,643 B (+779). |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-02` | implemented | `1b57f8a`; `## HOW TO IMPLEMENT A CARD` gains an unconditional step 9 walking every point of both card lists, and `## REPORT FORMAT` gains the `## Card walk` table with an applied-result column. Both disposals are named — unnameable falsifying change → `## Deviations from plan`; held by two independent mechanisms → `cited, not covered`. An empty table is required where a card has no bullets, so "nothing to walk" is distinguishable from "walk not done". `start-impl/SKILL.md` 29,972 → 31,972 B (+2,000). |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-03` | implemented | `4e8deb9`; `#### 2c. Tests` now asks whether a test can fail and samples to find out — four recorded parts (sample, mutation, reddened set, restoration), a sample size computed from the assertion count with a floor, a written `A = 0` so a zero sample is visible, and a legal outcome for an inert assertion. The passing-run check is kept; it is sufficiency that was removed. `impl-verify/SKILL.md` 29,970 → 32,392 B (+2,422 with IMPL-05). |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-04` | implemented | `665ee9a`; one identical 263-byte paragraph in the prose of `CLAUDE.md`, `AGENTS.md` and `README.md`, immediately after the mirrored gate block and outside it. No `--fail-under=` value changed and no `--include=` gained a test path — widening it would make the number worse, because test files are executed by definition. `test_every_documented_gate_block_copy_is_identical` green; the four mirrored copies are byte-identical. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-05` | implemented | `4e8deb9`; both skills that suggest a test command state the redirect-then-read rule, naming the exit code and the failure block rather than a marker to grep. Applied to this delivery's own execution: every agent read its test output from a log file. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-06` | implemented | `7748697`; `references/review-lifecycle.md`'s revert-probe section states that batched specs target disjoint assertions and that an ambiguous attribution is settled by re-running each mutation alone, never by reasoning. +375 B, cascading identically to four families and to `design` not at all. **The rule bound its own author in the same round** — see `## Architectural changes`. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-07` | implemented | `9612b70`; `tests/test_falsifiable_card_contract.py`, 958 lines, six classes, 27 assertions, one class per obligation. Every subject set derived — the skills that suggest a test command, the template's list bullets, the 2c bullets — never listed. 27 revert probes, 27 `match`, zero green controls. Two guards were inert on first measurement and the probe is the only thing that found them. |

## Probe results

Twenty-seven probes. Every `Command` cell is the mandated `run-probes` invocation; every `Reddened` cell is the runner's own measured set difference, never the spec's `predicted_reddened_tests`. Batch A:

`python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 9612b70d0a3176c57c026b89885ab838347a1be1 --owner integrator:wave3-impl07-batch-a --spec .probe-specs/falsifiable-card-contract-a.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --json`

Batch B is the same invocation with `--owner integrator:wave3-impl07-batch-b --spec .probe-specs/falsifiable-card-contract-b.json`. Every inner test command is `python3 -m unittest tests.test_falsifiable_card_contract`, scoped to the module carrying the guard.

**Tree state.** All 27 ran against the pinned committed SHA. The only non-committed input was the two spec files in an untracked `.probe-specs/` overlay, deleted before the hash was read; `git status --porcelain` was empty at that point. The new module was staged before every gate, so the `git ls-files` sweeps saw it.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `#IMPL-01` | `impl-guide/SKILL.md` — the edge-case placeholder | `- [What must be true, worded so a test could fail on it]` → `- [What happens when...]` | batch A | match | `test_every_card_point_placeholder_asks_for_something_a_test_can_fail_on` (ran=27/27, baseline measured) |
| `PROBE-02` | `#IMPL-01` | `impl-guide/SKILL.md` — the second legal shape | `"not testable, and why" — the second legal shape` → `nothing in particular` | batch A | match | `test_the_template_admits_the_untestable_point_as_its_own_declared_shape` (ran=27/27, baseline inherited) |
| `PROBE-03` | `#IMPL-01` | `impl-guide/SKILL.md` — the named owner | ``in `start-impl`'s `## Deviations from plan`.`` → `in the guide's deviations list.` | batch A | match | `test_a_point_in_neither_shape_is_a_defect_of_the_plan_with_a_named_owner` (ran=27/27, baseline inherited) |
| `PROBE-04` | `#IMPL-01` | `impl-guide/SKILL.md` — the second list heading | `#### Test scenarios` → `#### Scenarios` | batch A | match | `test_both_card_lists_survive_as_headings_of_the_template` (ran=27/27, baseline inherited) |
| `PROBE-05` | `#IMPL-02` | `start-impl/SKILL.md` — step 9's lead | `9. **Walk every point of both card lists, and measure the walk.**` → `9. **Where a DoD names a revert probe, walk its points.**` | batch A | match | `test_a_falsifiability_obligation_in_the_card_procedure_is_unconditional` (ran=27/27, baseline measured) |
| `PROBE-06` | `#IMPL-02` | `start-impl/SKILL.md` — measured, not predicted | `A predicted redden is not a measured one` → `A predicted redden is as good as any` | batch A | match | `test_the_walk_step_demands_an_applied_result_rather_than_a_prediction` (ran=27/27, baseline inherited) |
| `PROBE-07` | `#IMPL-02` | `start-impl/SKILL.md` — the second disposal | ``is recorded `cited, not covered` naming both`` → `is recorded as a citation naming both` | batch A | match | `test_the_walk_step_names_both_disposals` (ran=27/27, baseline inherited) |
| `PROBE-08` | `#IMPL-02` | `start-impl/SKILL.md` — the named table | ``report's `## Card walk` table`` → ``report's `## Walk log` table`` | batch A | match | `test_every_section_the_walk_step_names_is_documented_somewhere` (ran=27/27, baseline inherited) |
| `PROBE-09` | `#IMPL-02` | `start-impl/SKILL.md` — the applied-result column | `` `Applied result` is what the change did when it ran, never a prediction `` → `` `Applied result` is the verdict you predicted `` | batch A | match | `test_the_card_walk_table_records_a_measured_result_per_point` (ran=27/27, baseline inherited) |
| `PROBE-10` | `#IMPL-02` | `start-impl/SKILL.md` — the empty-table rule | `**empty table** when a card has no bullets, never a missing` → `empty table when a card has no bullets, or a missing` | batch A | match | `test_an_empty_card_walk_table_is_distinguishable_from_a_missing_one` (ran=27/27, baseline inherited) |
| `PROBE-11` | `#IMPL-03` | `impl-verify/SKILL.md` — the 2c can-fail bullet | `- **Can they fail?** …` → `- Do the tests exist and pass.` | batch A | match | `test_at_least_one_2c_bullet_asks_whether_a_test_can_fail` (ran=27/27, baseline measured) |
| `PROBE-12` | `#IMPL-03` | `impl-verify/SKILL.md` — the fourth recorded part | `the **restoration** (the tree` → `the restoration (the tree` | batch A | match | `test_the_falsifiability_sample_records_four_parts_and_a_measured_set` (ran=27/27, baseline inherited) |
| `PROBE-13` | `#IMPL-03` | `impl-verify/SKILL.md` — the sample-size floor | ``, never fewer than 1 while `A > 0`,`` → `,` | batch A | match | `test_the_sample_size_is_computed_from_the_assertion_count` (ran=27/27, baseline inherited) |
| `PROBE-14` | `#IMPL-03` | `impl-verify/SKILL.md` — the written zero | `is a **recorded zero**` → `is a recorded zero` | batch A | match | `test_a_zero_sample_is_written_and_a_missing_row_is_a_skipped_sample` (ran=27/27, baseline inherited) |
| `PROBE-15` | `#IMPL-03` | `impl-verify/SKILL.md` — the inert-assertion outcome | `is a finding **about that test**, not a failed` → `is a finding about that test, not a failed` | batch A | match | `test_an_inert_sampled_assertion_has_a_legal_outcome` (ran=27/27, baseline inherited) |
| `PROBE-16` | `#IMPL-03` | `impl-verify/SKILL.md` — the named sample table | `` `## Falsifiability samples` row per walked card `` → `` `## Sample rows` row per walked card `` | batch A | match | `test_every_section_2c_names_is_documented_by_the_skill` (ran=27/27, baseline inherited) |
| `PROBE-17` | `#IMPL-03` | `impl-verify/SKILL.md` — the derived row set | ``One row per card whose `## Card verification` outcome is not`` → `One row per walked card, where not` | batch A | match | `test_the_sample_table_derives_its_row_set_from_another_table` (ran=27/27, baseline inherited) |
| `PROBE-18` | `#IMPL-04` | `CLAUDE.md` — the whole added paragraph | the paragraph → deleted | batch A | match | `test_every_gate_document_states_what_its_coverage_floors_cannot_see` (ran=27/27, baseline measured) |
| `PROBE-19` | `#IMPL-04` | `CLAUDE.md` — the statement's placement | the limit moved *inside* the mirrored block as a comment | batch A | match | `test_the_limit_is_stated_outside_the_mirrored_block` (ran=27/27, baseline inherited) |
| `PROBE-20` | `#IMPL-04` | `CLAUDE.md` — a documented floor | `--include='tools/*' --fail-under=83` → `--include='tests/*' --fail-under=83` | batch A | match | `test_no_documented_coverage_floor_includes_a_test_path` (ran=27/27, baseline inherited) |
| `PROBE-21` | `#IMPL-05` | `learn-project/SKILL.md` — what to read | `the **failure block** from that file;` → `the failing part from that file;` | batch B | match | `test_every_skill_suggesting_a_test_command_states_the_reading_rule`, `test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe` (ran=27/27, baseline measured) |
| `PROBE-22` | `#IMPL-05` | `impl-verify/SKILL.md` — the live-pipe ban | `never grepping a live pipe` → `never using a live pipe` | batch A | match | `test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe` (ran=27/27, baseline measured) |
| `PROBE-23` | `#IMPL-05` | `learn-project/SKILL.md` — the rule's section | `run the command and record its actual result` → `record its actual result` | batch A | match | `test_the_rule_sits_in_a_section_that_instructs_running_something` (ran=27/27, baseline measured) |
| `PROBE-24` | `#IMPL-06` | `references/review-lifecycle.md` — the spec shape | `and the predicted reddened test set` → `and the reddened test set` | batch A | match | `test_the_probe_specification_section_still_specifies_a_probe` (ran=27/27, baseline measured) |
| `PROBE-25` | `#IMPL-06` | `references/review-lifecycle.md` — the disjointness rule | `must target disjoint assertions: no two specs in the same invocation may predict the same reddened test.` → `must be chosen with care.` | batch A | match | `test_batched_specs_must_target_disjoint_assertions` (ran=27/27, baseline inherited) |
| `PROBE-26` | `#IMPL-06` | `references/review-lifecycle.md` — the resolution | `by re-running each mutation alone, never by reasoning about which one caused it.` → `by judgement.` | batch A | match | `test_an_ambiguous_attribution_is_settled_by_an_isolated_re_run` (ran=27/27, baseline inherited) |
| `PROBE-27` | `#IMPL-06` | `references/scratch_workspace.py` — the CLI's batching | `"--spec", action="append",` → `"--spec", action="extend",` | batch A | match | `test_the_managed_probe_cli_still_batches_so_the_rule_has_a_subject` (ran=27/27, baseline measured) |

**Two guards were inert on first measurement, and only the probe found them.** This is the delivery's own mechanism catching the delivery's own defect, in the card that forbids it:

- `PROBE-04` reddened nothing because the assertion was `assertIn("#### Test scenarios", region)` — a substring the `IMPL-01` rule paragraph *itself* contains, since that paragraph says "Both this list and `` `#### Test scenarios` ``". Renaming the heading left the guard green. Rewritten to require a real heading line.
- `PROBE-23` reddened nothing because "the rule sits beside a run instruction" was satisfied by the rule's own wording — "reports a clean **run** that in fact failed. A **runner** that already writes a results file". The rule's own sentences are now excluded from counting as evidence for the rule's placement.

Both are recorded in the module's comments naming the probe that caught them. Neither would have been found by review.

**Independent integrator spot-check.** `references/review-lifecycle.md` says the author specifies and the integrator runs. Wave 3's agent ran its own probes in the primary tree, so two were re-executed by hand afterwards, in different files and different guard classes: reverting `PROBE-25`'s payload reddened `test_batched_specs_must_target_disjoint_assertions` alone; reverting `PROBE-11`'s reddened `test_at_least_one_2c_bullet_asks_whether_a_test_can_fail` alone. Both restores were `cmp`-identical and `git status` was empty afterwards.

## Architectural changes

- **A card point now has a closed set of two legal shapes** — a claim that can be contradicted, or the declared string `"not testable, and why"`. This is the change that makes everything downstream derivable: a bullet in neither is a visible third thing, so a reader classifies against a closed set rather than judging writing quality.
- **The obligation has an owner rather than a sentiment.** An unfalsifiable point is reported in `start-impl`'s `## Deviations from plan` — *someone else's* report, written by a party with no incentive to suppress it. A guide whose card lists carry third-shape bullets and whose delivery report carries no matching deviation row is a skip visible from two artifacts alone.
- **Verification moved from existence to falsifiability** without losing the passing-run check: 2c samples, mutates, confirms the redden, restores, and records all four parts. A missing row is a skipped sample, stated as such.
- **`IMPL-06` bound its own author within the round.** `PROBE-21`'s predicted set has two members, because no single byte change separates the file-level "states the rule" predicate from the phrase-level one. Under the disjointness rule that landed hours earlier in the same delivery, it was run as its own invocation rather than batched, and recorded with two members rather than reasoned down to one.

## Warnings

- The unconditionality guard on `IMPL-02`'s step 9 reads the step's **bolded lead**. It catches the measured shape (`**Where a DoD names …**`) and requires a universal quantifier, but a planner could smuggle a condition into the step body without a conditional opener. A real guard, not a total one.
- `PROBE-21`'s two-member set is a genuine coupling between two assertions, not a design choice. It is recorded as two members; if a later change lets one be reddened alone, the probe should be re-specified rather than left overlapping.

## CLAUDE.md Changes Made

`665ee9a` added one sentence to `CLAUDE.md`'s `## Quality gates` prose, outside the mirrored command block: this block answers whether a line executed, never whether anything would notice if it stopped working, so a dead assertion inside a test body moves no floor and a green run does not prove the assertion is alive. No floor value and no `--include=` changed.

## Deviations from plan

1. **`IMPL-05`'s "beside the suggestion" is guarded as a weaker, true invariant rather than as literal section co-location, because co-location is not what landed.** `impl-verify` does state the rule beside its suggestion. `learn-project`'s only backticked test-command suggestion is a *writing-style example* in `## GUIDELINES`, while the rule correctly landed in `#### 1i`, where that skill actually executes commands. The guard asserts that the rule's section instructs execution, **measured with the rule's own sentences excluded** — and `PROBE-23` is what proved the exclusion necessary rather than decorative.
2. **`IMPL-02`'s "one row per bullet" and `IMPL-03`'s "one row per walked card" are guarded as documented rules and table columns, not as properties of a real report.** No report in the new shape exists yet to sweep. A report-content sweep in the `NamedModelInReportsTests` shape becomes possible once the first one is committed, and is named here as owed rather than left implicit.
3. **The integrator absorbed two byte cascades the cards could not.** Wave 1's `+375 B` on `references/review-lifecycle.md` and wave 2's `+2,422 B` on `impl-verify/SKILL.md` moved recorded family maxima; the agents measured, reported and correctly did not touch `tests/fixtures/skill-behaviour/context-budget.json`, which they do not own. Recorded in `61cebf2` and `f54b285`. No ceiling moved in either — both were re-measurements, not re-floors, and `on_failure`'s trim-first ranking never came into play.
4. **The delivery maximum changed hands, and the assertion pinning its name was a literal.** `impl-guide` → `impl-verify` at wave 2. That assertion had failed on a stale name twice in three rounds, each time reporting that a string did not match rather than that the maximum had moved; it is now derived from the family's own member list (`f54b285`). Strictly beyond this guide's cards, and done because leaving a literal in place after watching it fail twice is how the next round pays for it a third time.
5. **The guide's own cards were written in the shape `IMPL-01` introduces** — every `#### Edge cases` and `#### Test scenarios` bullet states a claim. Deliberate, and recorded because it is the plan constraining itself rather than a coincidence.
6. **Wave 3 ran in the primary checkout, not an isolated worktree**, for the node_modules reason in `Runtime and workspace mode`. Its own probes were therefore author-run; the integrator's independent spot-check above is the compensating evidence.

## Failed / skipped cards

None. All seven cards were implemented, probed, gated and committed. Nothing was blocked.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md`
- Scope: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- State: `implemented`
- Evidence: `9612b70`, integrating `c88a555..9612b70` as eight commits (six card commits and two integrator re-measurements); both documented gate blocks measured whole on the integrated tree with Node 22 (`v22.22.3`) first on `PATH` — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1203 tests`, `OK`, four coverage floors held at 94/89/84/85, `python3 references/finding_guard.py check --root . --base HEAD` → `ok (682 findings, 480 cards, 142 open); 632 artifacts in scope, 632 Git-visible, 0 changed since the base`, `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`, and `npm ci`, the npm-audit policy check, `npm run test:coverage`, `npm run format:check`, `npm run lint`, `ruff format --check`, `ruff check`, `mypy`, `shellcheck` and `tools/skill_payload_budget.py` all exit 0; 27 revert probes, 27 `match`, 0 green controls, two of which found inert guards that review had passed
- Next: `/impl-verify docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-impl-report-20260819-2156.md`

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-impl-report-20260819-2156.md`
  using this exact implementation-report path; never discover or substitute it.
- Two items above are owed work rather than assumptions a verifier should accept: the report-content sweep that becomes possible after the first report in the new shape, and the bolded-lead limit on the unconditionality guard.
