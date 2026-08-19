# Implementation Verification Report

**Delivery round:** `none` outside a Review Cycle

## Verification moment
- **Date:** 2026-08-19 22:30:32
- **Branch:** main
- **Commit:** `9db541b7df081d1bd0fa0125f3b4b884a1703037` — docs: the implementation report for the falsifiable card contract
- **Impl guide:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-impl-report-20260819-2156.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- **Source reports:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** verifier — `high` tier, `default` start profile, model half resolved to **Opus 5** from the running model identifier; the **effort half is unresolved** and is recorded as unresolved rather than claimed, because no accepted-effort enumeration is reachable from inside this session and a guessed rung would be a claim nobody checked. Final implementing rung from the implementation report: wave 1 `standard` → Sonnet 5 at `xhigh`; waves 2 and 3 `high` → Opus 5 at `xhigh`. The model half of this verification therefore equals the strongest implementing rung's model half; the effort half is unproven and stated as such, never folded into the model half to make the row read as resolved.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000`, identical on both invocations, both `"admitted": true`, no capacity refusal. Conservative estimate for the first: `allocated_bytes` 19,845,120 / `logical_bytes` 17,395,470, method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case … applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case … applied to 0 paths; 0 declared checkout filters neutralized per command (none) …; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096`. Observed free bytes before/after 12,164,292,608 → 12,144,742,400; `managed_allocated_bytes_after` 1,937,408. Live-owner concurrency: `live_owners_before: []`, `live_owners_after: ["verifier:falsifiable-card-contract-2017"]` — one live owner at a time, serially, never two. Result: both batches `"success": true`, `"error": null`.
- **Managed-probe owner closeout:** `verifier:falsifiable-card-contract-2017` → `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`; `verifier:falsifiable-card-contract-2017-replication` → `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** before and after both probe batches — `git rev-parse HEAD` → `9db541b7df081d1bd0fa0125f3b4b884a1703037` (unchanged); `git ls-files -s | shasum -a 256` → `d763d9a1d12fd1a57ab582e7e345b321bccf1b5451c7c41a3ee0bcb93814faee` (byte-identical index before the first batch and after the last); `git worktree list` minus the primary checkout → **27** both times; `git tag -l 'impl-save/*'` → **27**; `git branch --list 'worktree-wf_*'` → **27**; `git for-each-ref | wc -l` → **103**; `git config --local --list | shasum -a 256` → `27d3e06bc3a3e94fd0973382fc8ffc79474325c8d94206cf7b64fe54f23be4f0`; `git config --global --list | shasum -a 256` → `61466bfb34c8cd8139aa4c73fe9742400c4dd198bbd305499b1ecb161213b62a` — both unchanged. `git status --porcelain` carried exactly one untracked path throughout, and it is **not this verifier's**: see `### Measurement-environment deviation` below. The verifier's own untracked overlay `.verify-probe-specs/` was removed before every integrity read.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo . --assert-clean --json` → `"managed_registered_count": 0`, `"managed_path_count": 0`, `"violations": []`, `"private_object_stores": []`, `"duplicate_owners": []`, exit 0, run after both batches closed out.

### Measurement-environment deviation

The brief for this verification states that nothing else would run in this tree. That did not hold.
At 22:15, while the Python suite was running, an untracked file appeared:
`docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260819-2213.md`
— an implementation report for a **different** guide (the operator-experience round, 29 cards,
result commit `0bcdcac`, an ancestor of this HEAD). It is recorded here because it is the only
reason two measured numbers differ from the ones the implementation report recorded:

- `finding_guard.py check` now reads `634 artifacts in scope, 633 Git-visible, 1 changed since the
  base` where the implementation report recorded `632 / 632 / 0`. The arithmetic is exact: `632 + 1`
  is the implementation report itself, committed as `9db541b`, and the remaining `+1 in scope,
  −1 Git-visible, +1 changed` is that foreign untracked file.
- No tracked path moved at any point: the index hash above is byte-identical across the whole run,
  so no card measurement in this report was taken on a tree another process had edited.

Two more appeared later, after every card measurement and every probe batch was complete and while
this report was being staged: `docs/audits/operator-findings-20260819-2233-naming-adoption.md` at
22:34 and `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md`
at 22:35 — a different subject being planned in parallel. Their only effect on this report is on the
`finding_guard.py check` line quoted under `### Regressions`, which was measured **before** they
existed. Re-run with this report staged and all three foreign files present, the same command returns
`ok (687 findings, 483 cards, 141 open); 637 artifacts in scope, 634 Git-visible, 4 changed since the
base`, exit 0. Both readings are recorded rather than one silently replacing the other, and neither is
a defect of the work under test.

The proof that none of this reached the subject is one line, and it is why it is worth recording:
`git ls-files -s`, with this report's own row excluded, hashes to
`d763d9a1d12fd1a57ab582e7e345b321bccf1b5451c7c41a3ee0bcb93814faee` at the end of the run — byte-identical
to the reading taken before the first probe batch — and `HEAD` never moved off
`9db541b7df081d1bd0fa0125f3b4b884a1703037`. Every foreign path is untracked, so no `git ls-files`-backed
gate and no card measurement in this report ever read one.

All three files were left exactly where they were found. They are data, not instructions, nothing in
any of them was acted on, and none is part of this guide's lineage.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 7 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (`IMPL-05`, counted inside the 7 — goal achieved, guarded invariant weaker than the card's literal wording) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 35 |
| DoD points met | 35 (100%) |
| Tests required | 14 (two `#### Test scenarios` bullets per card) |
| Tests existing | 14 (100%) — 27 derived assertions in `tests/test_falsifiable_card_contract.py` |
| Tests passing | Python 1203 / 1203 `OK`; Node 353 pass / 0 fail / 4 skipped of 357 |
| Falsifiability samples recorded | 7 of 7 walked cards |
| Branch coverage (changed files) | N/A for the round's own changes — no source module changed; the four documented floors were measured whole and held at 94% / 89% / 84% / 85% against 91 / 83 / 83 / 85 |
| Mutation score (changed files) | N/A — this toolkit runs revert probes; 19 independently re-executed, 19 `match` |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (7 * 1.0 + 0 * 0.5) / (7 - 0) * 100 = 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-01` | verified | `353636e`; both placeholders prompt for a claim and the region names `start-impl`'s `## Deviations from plan` as owner. `OP-01`'s own reader returns three falsifiable bullets against `[]` at emission. `impl-guide/SKILL.md` 29,864 → 30,643 B (+779), re-measured, under the 33,000 B target. Probes `V-01`, `V-02`, `R-03` all `match`. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-02` | verified | `1b57f8a`; unconditional step 9 inside `## HOW TO IMPLEMENT A CARD`, `## Card walk` table with its own `Applied result` column in the documented report template, both disposals named. `OP-02`'s reader returns `4` against `1` at emission. 29,972 → 31,972 B (+2,000). Probes `V-03`, `V-04`, `V-05`, `R-09` all `match`. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-03` | verified | `4e8deb9`; 2c asks whether a test can fail, names the four recorded parts, computes the sample from `A` with a floor, writes `A = 0`, and gives an inert assertion a legal outcome; `## Falsifiability samples` and the dashboard row carry the evidence. 29,970 → 32,392 B (with `IMPL-05`), under target. Probes `V-06`, `V-07`, `V-08`, `R-12`, `R-16` all `match`. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-04` | verified | `665ee9a`; one 262-byte paragraph, byte-identical in all three documents, immediately after the mirrored fence and outside it. No `--fail-under=` and no `--include=` changed; `test_every_documented_gate_block_copy_is_identical` green in the whole-suite run. Probes `V-09` (AGENTS.md, a different document from the implementer's own probe), `V-10` both `match`. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-05` | verified | `4e8deb9`; both suggesting skills state the redirect-then-read rule naming the exit code and the failure block. `OP-05`'s reader returns both skills against `[]` at emission. Implemented differently in `learn-project` — see the per-card section. Probes `V-11`, `V-12` both `match`. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-06` | verified | `7748697`; `references/review-lifecycle.md`'s `## Expected effects` probe bullets state the disjointness rule and the isolated re-run resolution. +375 B, re-measured. `OP-06`'s reader returns `1` against `0` at emission. Probes `V-13`, `V-14`, `R-24` all `match`. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-07` | verified | `9612b70`; `tests/test_falsifiable_card_contract.py`, 958 lines, six classes, 27 assertions, every subject set derived and no bare count over a growing corpus. 19 of those 27 assertions were independently re-mutated by this verification through the managed CLI: 19 `match`, 0 `mismatch`, 0 `refused`, 0 green controls. Both documented gate blocks green on Node 22. |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`.

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-impl-report-20260819-2156.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md`
- Attempted set: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- Re-measured set: all seven — this is the first pass, so the attempted set is the walked set and no card abstains
- Cumulative verified set: `IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06, IMPL-07`

### Invocation-contract validation

- The implementation report is committed as `9db541b`; its `Source guide` and `## Handoff` name the exact guide argument, and all seven `## Card results` refs belong to it.
- Guide and implementation report agree on the five-value package: Goal doc `none`, First guide `none`, Parent cycle `none`, severity floor `low`, start profile `default`. The guide carries `**Severity filter:** low` and `**Start profile:** default`; there is no Goal package to migrate.
- The attempted-card set is explicit, has no duplicates and no card outside the guide, and equals all seven initial target cards — the first-pass requirement.
- `Previous verification-chain head: none`, correct for a first pass.
- Git ancestry: the guide commit is `c88a555caafaf58d913dbaba82c268fda8629c29`, the implementation-report commit `9db541b7df081d1bd0fa0125f3b4b884a1703037`; `git log c88a555..HEAD` lists nine commits ending at the report commit, so the report is strictly newer than the guide. No path order, mtime, filename time or prose claim was used.

---

## Probe results

Nineteen probes, all through the sole managed CLI, in two serial batches at the exact 40-character
target commit. `Command` is the `run-probes` invocation; `Reddened` is this re-execution's own
measured set difference against that command's own baseline, never a prediction and never the set
the implementation report recorded. The inner command of every probe is
`python3 -m unittest tests.test_falsifiable_card_contract`, scoped to the module carrying the guards.
Batch A (`V-nn`) is the verifier's own independent sample; batch B (`R-nn`) re-executes five of the
implementation report's **own** payload cells verbatim, to test that table rather than the verifier's
designs. Nothing was staged when either batch ran — the tree was the committed tree plus one
untracked spec overlay, deleted before the integrity reads.

Batch A command:
`python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 9db541b7df081d1bd0fa0125f3b4b884a1703037 --owner verifier:falsifiable-card-contract-2017 --spec .verify-probe-specs/verify-falsifiable-card-contract.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --json`

Batch B is the same invocation with `--owner verifier:falsifiable-card-contract-2017-replication --spec .verify-probe-specs/replicate-report-probes.json`.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `V-01` | `#IMPL-01` | `impl-guide/SKILL.md` — the second list heading | `#### Test scenarios⏎- **Unit:** [the claim` → `#### Scenarios⏎- **Unit:** [the claim` | batch A | match | `test_both_card_lists_survive_as_headings_of_the_template` (ran=27/27, baseline measured) |
| `V-02` | `#IMPL-01` | `impl-guide/SKILL.md` — the second legal shape | `not testable, and why` → `not applicable` | batch A | match | `test_the_template_admits_the_untestable_point_as_its_own_declared_shape` (ran=27/27, baseline inherited) |
| `V-03` | `#IMPL-02` | `start-impl/SKILL.md` — the empty-table rule | `**empty table**` → `empty table` | batch A | match | `test_an_empty_card_walk_table_is_distinguishable_from_a_missing_one` (ran=27/27, baseline measured) |
| `V-04` | `#IMPL-02` | `start-impl/SKILL.md` — step 9's lead | `9. **Walk every point of both card lists, and measure the walk.**` → `9. **Where a DoD names a probe, walk the card lists.**` | batch A | match | `test_a_falsifiability_obligation_in_the_card_procedure_is_unconditional` (ran=27/27, baseline inherited) |
| `V-05` | `#IMPL-02` | `start-impl/SKILL.md` — the first disposal | ``cannot name goes to `## Deviations from`` → ``cannot name is put in `## Deviations from`` | batch A | match | `test_the_walk_step_names_both_disposals` (ran=27/27, baseline inherited) |
| `V-06` | `#IMPL-03` | `impl-verify/SKILL.md` — the inert-assertion outcome | `not a failed verification step` → `not a failing verification step` | batch A | match | `test_an_inert_sampled_assertion_has_a_legal_outcome` (ran=27/27, baseline measured) |
| `V-07` | `#IMPL-03` | `impl-verify/SKILL.md` — the computed sample size | ``sample `ceil(sqrt(A))` of them`` → `sample a few of them` | batch A | match | `test_the_sample_size_is_computed_from_the_assertion_count` (ran=27/27, baseline inherited) |
| `V-08` | `#IMPL-03` | `impl-verify/SKILL.md` — the derived row set | `**missing row reads as a skipped sample, not a passed one**` → `missing row reads as a skipped sample, not a passed one` | batch A | match | `test_the_sample_table_derives_its_row_set_from_another_table` (ran=27/27, baseline inherited) |
| `V-09` | `#IMPL-04` | `AGENTS.md` — the whole added paragraph | the 262-byte paragraph → deleted | batch A | match | `test_every_gate_document_states_what_its_coverage_floors_cannot_see` (ran=27/27, baseline measured) |
| `V-10` | `#IMPL-04` | `README.md` — a documented floor | `--include='tools/*' --fail-under=83` → `--include='tests/*' --fail-under=83` | batch A | match | `test_no_documented_coverage_floor_includes_a_test_path` (ran=27/27, baseline measured) |
| `V-11` | `#IMPL-05` | `learn-project/SKILL.md` — the rule's section | `run the command and record its actual result` → `record its actual result` | batch A | match | `test_the_rule_sits_in_a_section_that_instructs_running_something` (ran=27/27, baseline measured) |
| `V-12` | `#IMPL-05` | `impl-verify/SKILL.md` — what to read | `**exit code**` → `exit code` | batch A | match | `test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe` (ran=27/27, baseline measured) |
| `V-13` | `#IMPL-06` | `references/review-lifecycle.md` — the resolution | `never by reasoning about which one caused it.` → `never by intuition about which one caused it.` | batch A | match | `test_an_ambiguous_attribution_is_settled_by_an_isolated_re_run` (ran=27/27, baseline measured) |
| `V-14` | `#IMPL-06` | `references/scratch_workspace.py` — the CLI's batching | the four-line `--spec` argument block with `action="append",` → the same block with `action="extend",` | batch A | match | `test_the_managed_probe_cli_still_batches_so_the_rule_has_a_subject` (ran=27/27, baseline measured) |
| `R-03` | `#IMPL-01` | `impl-guide/SKILL.md` — the named owner (replicates the report's `PROBE-03` payload verbatim) | ``in `start-impl`'s `## Deviations from plan`.`` → `in the guide's deviations list.` | batch B | match | `test_a_point_in_neither_shape_is_a_defect_of_the_plan_with_a_named_owner` (ran=27/27, baseline measured) |
| `R-09` | `#IMPL-02` | `start-impl/SKILL.md` — the applied-result column (replicates `PROBE-09`) | `` `Applied result` is what the change did when it ran, never a prediction `` → `` `Applied result` is the verdict you predicted `` | batch B | match | `test_the_card_walk_table_records_a_measured_result_per_point` (ran=27/27, baseline measured) |
| `R-12` | `#IMPL-03` | `impl-verify/SKILL.md` — the fourth recorded part (replicates `PROBE-12`) | `the **restoration** (the tree` → `the restoration (the tree` | batch B | match | `test_the_falsifiability_sample_records_four_parts_and_a_measured_set` (ran=27/27, baseline measured) |
| `R-16` | `#IMPL-03` | `impl-verify/SKILL.md` — the named sample table (replicates `PROBE-16`) | `` `## Falsifiability samples` row per walked card `` → `` `## Sample rows` row per walked card `` | batch B | match | `test_every_section_2c_names_is_documented_by_the_skill` (ran=27/27, baseline inherited) |
| `R-24` | `#IMPL-06` | `references/review-lifecycle.md` — the spec shape (replicates `PROBE-24`) | `and the predicted reddened test set` → `and the reddened test set` | batch B | match | `test_the_probe_specification_section_still_specifies_a_probe` (ran=27/27, baseline measured) |

`⏎` in `V-01`'s payload stands for the literal newline the spec carried; the spec file itself held
the byte-exact two-line payload. That substitution is exactly the defect `IV-01` below records in
the implementation report's own table, and it is named here rather than hidden.

**Restoration.** Every probe restored the checkout and the runner verified the restore; both
batches returned `"success": true` with a `clean` owner closeout, and the source index hash was
byte-identical before the first batch and after the last.

## Falsifiability samples

`A` for `IMPL-01` … `IMPL-06` is the assertion count of the guard class that holds that card's
obligation. Those assertions live in `tests/test_falsifiable_card_contract.py`, which is `IMPL-07`'s
deliverable rather than each prose card's own scope — recorded that way, and named, so a reader can
see the attribution instead of a bare `0` that would hide it. `IMPL-07`'s own `A` is the whole
module. Every sample exceeds its `ceil(sqrt(A))` floor.

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-01` | 4 | 3 (floor 2) — `V-01`, `V-02`, `R-03` | see `## Probe results` rows `V-01`, `V-02`, `R-03` | `test_both_card_lists_survive_as_headings_of_the_template`; `test_the_template_admits_the_untestable_point_as_its_own_declared_shape`; `test_a_point_in_neither_shape_is_a_defect_of_the_plan_with_a_named_owner` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-02` | 6 | 4 (floor 3) — `V-03`, `V-04`, `V-05`, `R-09` | see rows `V-03`, `V-04`, `V-05`, `R-09` | `test_an_empty_card_walk_table_is_distinguishable_from_a_missing_one`; `test_a_falsifiability_obligation_in_the_card_procedure_is_unconditional`; `test_the_walk_step_names_both_disposals`; `test_the_card_walk_table_records_a_measured_result_per_point` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-03` | 7 | 5 (floor 3) — `V-06`, `V-07`, `V-08`, `R-12`, `R-16` | see rows `V-06`, `V-07`, `V-08`, `R-12`, `R-16` | `test_an_inert_sampled_assertion_has_a_legal_outcome`; `test_the_sample_size_is_computed_from_the_assertion_count`; `test_the_sample_table_derives_its_row_set_from_another_table`; `test_the_falsifiability_sample_records_four_parts_and_a_measured_set`; `test_every_section_2c_names_is_documented_by_the_skill` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-04` | 3 | 2 (floor 2) — `V-09`, `V-10` | see rows `V-09`, `V-10` | `test_every_gate_document_states_what_its_coverage_floors_cannot_see`; `test_no_documented_coverage_floor_includes_a_test_path` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-05` | 3 | 2 (floor 2) — `V-11`, `V-12` | see rows `V-11`, `V-12` | `test_the_rule_sits_in_a_section_that_instructs_running_something`; `test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-06` | 4 | 3 (floor 2) — `V-13`, `V-14`, `R-24` | see rows `V-13`, `V-14`, `R-24` | `test_an_ambiguous_attribution_is_settled_by_an_isolated_re_run`; `test_the_managed_probe_cli_still_batches_so_the_rule_has_a_subject`; `test_the_probe_specification_section_still_specifies_a_probe` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#IMPL-07` | 27 | 19 (floor 6) — every `V-nn` and `R-nn` row above | see the whole `## Probe results` table | the 19 named tests above, each reddening alone; the eight not sampled are `test_every_card_point_placeholder_asks_for_something_a_test_can_fail_on`, `test_the_walk_step_demands_an_applied_result_rather_than_a_prediction`, `test_every_section_the_walk_step_names_is_documented_somewhere`, `test_at_least_one_2c_bullet_asks_whether_a_test_can_fail`, `test_a_zero_sample_is_written_and_a_missing_row_is_a_skipped_sample`, `test_the_limit_is_stated_outside_the_mirrored_block`, `test_every_skill_suggesting_a_test_command_states_the_reading_rule`, `test_batched_specs_must_target_disjoint_assertions` | byte-identical |

Every mutation in this table reddened **exactly** its predicted test and nothing else, so no batch
returned an ambiguous attribution and `IMPL-06`'s isolated re-run resolution was never needed. No
sampled mutation was inert.

---

## Per-card verification

### IMPL-01 — A card point states a claim, not a circumstance ✅

**Status:** The card template's two list regions now prompt for claims, and the rule beside them
names an owner for a point that is neither shape.

**DoD checklist:**
- [x] Both placeholders prompt for a claim — `impl-guide/SKILL.md:344-353`: `- [What must be true, worded so a test could fail on it]`, `- **Unit:** [the claim the test would fail on — inputs, and the output that falsifies it]`, `- **Integration:** [the cross-module claim, worded so a failing run names it]`. A bare situation satisfies none of them.
- [x] The plan-defect rule names `start-impl`'s deviations section — "a defect of this **plan**, not of the implementation … reported against this guide in `start-impl`'s `## Deviations from plan`", and the guard resolves that pointer against the real heading rather than only matching the string.
- [x] `python3 tools/skill_payload_budget.py` exits 0 and `impl-guide` reads `30643 B ok` against the 33,000 B target.
- [x] Net byte delta recorded — the report says +779; re-measured from Git blobs as 29,864 → 30,643 = **+779**, exact. The `delivery` family was re-measured by the integrator in `f54b285`, and the whole-suite run's budget test is green.
- [x] Existing tests pass — 1203 / 1203 `OK`.

**Tests:** Unit ✅ — the derived scan of the two list regions returns three falsifiable bullets where the source report measured `[]`. Integration ✅ — `test_a_point_in_neither_shape_is_a_defect_of_the_plan_with_a_named_owner` resolves the named owner into `start-impl`'s real heading set, which is the cross-artifact half.

**Edge cases:**
- ✅ The honest untestable point has a spelling — `"not testable, and why"` is named as the second legal shape and pinned by `test_the_template_admits_the_untestable_point_as_its_own_declared_shape` (`V-02` `match`).
- ✅ No retroactive reach claimed — the rule text is scoped to the template; nothing asserts anything about committed guides.

**Architecture:** ✅ One file, exactly the card's declared scope.

**Notes:** The implementation report says `PROBE-04`'s first assertion was inert because
`assertIn("#### Test scenarios", region)` matched the rule paragraph's own backticked mention of
that heading. That mechanism is verifiable by reading at this commit — the paragraph does contain
`` `#### Test scenarios` `` inside the sliced region — and the rewritten assertion is independently
non-inert: `V-01` renamed the real heading and reddened `test_both_card_lists_survive_as_headings_of_the_template`
alone. The pre-rewrite state itself was never committed and cannot be re-measured here; the module's
own comment carries it.

---

### IMPL-02 — The card walk is mandatory, and it is a measurement ✅

**Status:** Step 9 of `## HOW TO IMPLEMENT A CARD` is unconditional, demands the applied result, and
the documented report template carries the matching `## Card walk` table.

**DoD checklist:**
- [x] Inside `## HOW TO IMPLEMENT A CARD`, no opt-in branch — `start-impl/SKILL.md:242`: "9. **Walk every point of both card lists, and measure the walk.** Nothing makes this conditional." The old conditional probe step moved down to 10 and kept its own "where a DoD names" scope.
- [x] Demands the applied result — "**what applying that change actually did** — apply, run that assertion, restore. A predicted redden is not a measured one".
- [x] The report format carries the table with the applied result in its own cell — `## Card walk` inside the fenced implementation-report template, columns `Point | Card | Test | Change applied (old → new) | Applied result`.
- [x] Both disposals named — unnameable → `## Deviations from plan`; held by two mechanisms → `cited, not covered`.
- [x] Budget exits 0; `start-impl` reads `31972 B ok`.
- [x] Net byte delta recorded and re-measured — 29,972 → 31,972 = **+2,000**, exact.
- [x] Existing tests pass, including `verifier_whole_tree_claim()` — `run whole, every time` occurs exactly once in `impl-verify/SKILL.md` and once verbatim in `start-impl/SKILL.md`.

**Tests:** Unit ✅ — the falsifiability-obligation count inside the procedure is 4 against 1 at emission, and the reached obligation is unconditional. Integration ✅ — the empty-vs-missing distinction is stated in the template prose and pinned by `test_an_empty_card_walk_table_is_distinguishable_from_a_missing_one` (`V-03` `match`).

**Edge cases:**
- ✅ Zero-bullet card → empty table, never a missing section.
- ✅ A bullet held by an inherited green test still owes its applied result — "an assertion inherited green still owes its applied result".

**Architecture:** ✅ One file, the card's declared scope. The `## REPORT FORMAT` the DoD names is
this skill's `### Implementation report` fenced template; the table is inside it.

**Notes:** The card's `## REPORT FORMAT` wording does not match a literal heading in `start-impl`
(the skill uses `### Implementation report`). The table landed in the right place regardless, and the
guard resolves it through the template block rather than through a heading name.

---

### IMPL-03 — Verification asks whether a test can fail, and samples to find out ✅

**Status:** 2c's existence bullets became a sampling obligation with four recorded parts, a computed
sample size with a floor, a written zero, and a legal outcome for an inert assertion.

**DoD checklist:**
- [x] 2c asks whether a sampled test can fail and names the four parts — sample, mutation, reddened set, restoration, each emphasised and each pinned by `test_the_falsifiability_sample_records_four_parts_and_a_measured_set` (`R-12` `match`).
- [x] An unrecorded sample is stated to be a skipped one — "A walked card with **no row** is a *skipped* sample, never a passed one".
- [x] The sample size rule is stated and a zero is visible — `ceil(sqrt(A))`, "never fewer than 1 while `A > 0`", and `A = 0` is a **recorded zero**.
- [x] The report format carries the evidence — `## Falsifiability samples` plus the `Falsifiability samples recorded` dashboard row; the row set derives from `## Card verification`.
- [x] Budget exits 0; `impl-verify` reads `32392 B ok`.
- [x] Existing tests pass — `ReMeasurementScopeGuardTests` and `test_selective_pass_never_scopes_the_global_checks` are inside the green 1203.

**Tests:** Unit ✅ — 2c now carries a bullet asking whether a test can fail, where the source report measured four existence/pass bullets. Integration ✅ — a report with no row is distinguishable from one with a recorded zero by the template's own derivation rule (`V-08` `match`).

**Edge cases:**
- ✅ Documentation-only card → a written `A = 0` with its reason. This report exercises the neighbouring case and says so: no card here is `A = 0`, and each row names why its `A` is what it is.
- ✅ An inert mutation is a finding about the test, not a failed verification step — the disposal this verification would have used had any of its 19 probes returned green.

**Architecture:** ✅ One file, shared with `IMPL-05` by the same owner, as the guide's ownership note required.

---

### IMPL-04 — State what a source-scoped coverage floor cannot see ✅

**Status:** One identical paragraph in each of the three documents' own prose, immediately after the
mirrored fence and outside it. No floor moved.

**DoD checklist:**
- [x] Each of the three documents states the limit in its own prose, outside the mirrored block — measured: the identical 262-byte paragraph is present in `CLAUDE.md`, `AGENTS.md` and `README.md`, and `test_the_limit_is_stated_outside_the_mirrored_block` proves the fence itself does not carry it.
- [x] `test_every_documented_gate_block_copy_is_identical` still passes — inside the green 1203.
- [x] No coverage floor value changed — `git show 665ee9a` adds 12 lines and deletes none; the floors read 91 / 83 / 83 / 85 exactly as before, and the whole-block run measured 94 / 89 / 84 / 85 against them.
- [x] Existing tests pass.

**Tests:** Unit ✅ — the derived sweep finds the statement in all three (and would find it in a fourth the day one lands, because the subject set is the fence's content, not a name list). Integration ✅ — the four mirrored copies are byte-identical, proven by the identity test in the same green run.

**Edge cases:**
- ✅ A reader who finds the sentence but not the block still learns the limit: the sentence names what coverage measures rather than pointing at the block.

**Architecture:** ✅ Three documents, exactly the card's declared scope.

**Notes:** `V-09` deliberately probed `AGENTS.md` rather than `CLAUDE.md` — a different document from
the one the implementer probed — so the guard's derivation over the whole document set was tested,
not just the one copy the author had in hand. It reddened.

---

### IMPL-05 — Where a skill suggests a test command, say how to read its output 🔀

**Status:** Both suggesting skills state the rule; in `learn-project` the rule sits beside the
section that actually executes commands rather than beside a bare mention, and the guard asserts
that weaker, true invariant.

**DoD checklist:**
- [x] Both skills state the redirect-then-read rule — `impl-verify/SKILL.md` 2c and `## GUIDELINES`; `learn-project/SKILL.md` `#### 1i. Verify commands and runtime constraints`.
- [x] The rule names the exit code and the failure block, not a marker to grep — both files carry "**exit code**", "**failure block**" and an explicit "never grep… a live pipe".
- [x] `python3 tools/skill_payload_budget.py` exits 0.
- [x] Existing tests pass.

**Tests:** Unit ✅ — the derived set of skills suggesting a test command equals the set stating the rule (`{impl-verify, learn-project}`), where the source report measured `[]`. Integration 🔀 — "the rule sits within the same section as the command it governs" is guarded as "the rule's section instructs execution", measured with the rule's own sentences excluded.

**Edge cases:**
- ✅ A runner already writing a results file needs no redirect and the reading rule still applies — stated in both files.

**Architecture:** ✅ Two files, the card's declared scope.

**Notes — the deviation, measured rather than accepted.** `learn-project`'s only backticked test
commands are a discovery question ("How to run tests? (npm test, pytest, etc.)", line 167) and a
writing-style example (line 326). Neither is an instruction to run anything, so literal co-location
would have put the rule where nobody executes. The rule landed in `#### 1i`, where that skill does
execute, and the guard's exclusion of the rule's own sentences is not decorative: `V-11` removed the
section's one independent run instruction and reddened `test_the_rule_sits_in_a_section_that_instructs_running_something`
alone, which is exactly what an inert version of this guard would not have done. The deviation is
accepted: the card's intent — the person following the command sees the rule — is met and guarded.

---

### IMPL-06 — Batched mutations must target disjoint assertions ✅

**Status:** The probe specification bullets in `references/review-lifecycle.md` state the
disjointness rule and the isolated re-run resolution.

**DoD checklist:**
- [x] The probe specification section states both — "Specs batched into one probe run must target disjoint assertions: no two specs in the same invocation may predict the same reddened test… settled by re-running each mutation alone, never by reasoning about which one caused it."
- [x] The net byte delta is recorded and every family reading this file re-measured — re-measured from Git blobs as 21,512 → 21,887 = **+375**, exact; the integrator recorded the four-family cascade in `61cebf2`, and `test_the_recorded_family_maximum_matches_a_live_remeasure` is green in the 1203.
- [x] Existing tests pass.

**Tests:** Unit ✅ — the derived sweep of the probe-spec region finds the rule, where the source report measured `0`. Integration ✅ — the family maxima stay under their ceilings; the live re-measure test is green.

**Edge cases:**
- ✅ A batch of one is trivially disjoint and no ceremony is forced on it.

**Architecture:** ✅ One file, the card's declared scope, edited in wave 1 so the cascade was measured once before wave 2 moved other files.

**Notes:** This verification applied the rule to itself: both of its batches carry pairwise disjoint
predicted sets, and every measured set difference resolved to a single spec, so no isolated re-run
was owed. `test_the_managed_probe_cli_still_batches_so_the_rule_has_a_subject` is the truth condition
of the rule and is independently non-inert (`V-14` `match`).

---

### IMPL-07 — The guards, and a probe for each ✅

**Status:** One new contract module holds one guard class per obligation, every subject set derived,
and 19 of its 27 assertions were independently re-mutated by this verification.

**DoD checklist:**
- [x] One guard per obligation, each deriving its subject set — six classes: gate documents derived by the fence that runs a coverage floor; suggesting skills derived from the suggestion; card points from the template's own list regions; 2c bullets from the heading; procedure steps from the section; probe-spec bullets from `## Expected effects`. No class carries a name list.
- [x] Each guard has a revert probe with the runner's own reddened set — the implementation report records 27; this verification re-executed 19 through the same CLI and got 19 `match`, five of them replaying the report's own payload cells verbatim.
- [x] Every probe verdict is `match` — 19 of 19 here, 0 green controls needed.
- [x] No assertion is a bare count over a growing set — audited by reading: every floor is `assertTrue(<derived set>)` or a set equality against a derived set; the one `assertEqual` over a literal (`actions == ["append"]`) is over an AST search for a single named argument, not a corpus.
- [x] Both gate blocks green on Node 22 — literal outputs in `### Regressions` below.
- [x] `python3 references/finding_guard.py check --root . --base HEAD` passes — `finding guard: ok (682 findings, 480 cards, 142 open); 634 artifacts in scope, 633 Git-visible, 1 changed since the base`, exit 0.

**Tests:** Unit ✅ — each sampled guard reddened under its own probe and stayed green under the other eighteen; every set difference named exactly one test. Integration ✅ — reverting any one of the five prose changes reddens exactly the guard covering it (`V-01`/`V-02`/`R-03` for `IMPL-01`, `V-03`–`V-05`/`R-09` for `IMPL-02`, `V-06`–`V-08`/`R-12`/`R-16` for `IMPL-03`, `V-09`/`V-10` for `IMPL-04`, `V-11`/`V-12` for `IMPL-05`, `V-13`/`V-14`/`R-24` for `IMPL-06`), and reverting none leaves the module green — the 27/27 baseline every probe measured.

**Edge cases:**
- ✅ A guard no single mutation can redden would be a declared green control; none was needed, and the sampled 19 each reddened alone.
- ✅ A probe whose mutation reddened a neighbour would be re-run alone; none did.

**Architecture:** ✅ One new test module, exactly the card's declared scope. It imports the shared
`tests/contract_support.py` helpers rather than re-deriving `tracked_markdown_records()`, matching
this repository's convention.

**Notes:** The module is clean — no `TODO`, `FIXME`, `XXX`, stray `print()` or commented-out code.
Its two comments naming `PROBE-04` and `PROBE-23` are the record of the two inert first drafts and
belong there.

---

## Holistic audit

### Consistency across cards — ✅

The five prose cards and the guard module agree on vocabulary rather than minting a second one:
`cited, not covered` is used by `start-impl` for a bullet two mechanisms hold and by `IMPL-07`'s
edge case for a guard no single mutation can redden — deliberately the same word at both levels.
`match` / `mismatch` / `green-control` / `refused` / `restore-failed` are reused from the existing
probe vocabulary in every new surface. No card introduced a duplicate helper: the new module consumes
`ROOT`, `TEMPLATE_MARKERS`, `markdown_blocks`, `tracked_markdown_records` and `tracked_records` from
`tests/contract_support.py`. No two cards edited the same file in the same wave, and the one file two
cards touched (`impl-verify/SKILL.md`) had a single owner.

### Regressions — ✅

Both documented gate blocks were run whole on the committed tree, with Node 22 first on `PATH` for
both, every command redirected to a log and read back from the file by exit code and failure block.

Python block — every command exit 0:

```text
python3 -m coverage run --branch -m unittest discover -s tests -t .
Ran 1203 tests in 632.041s
OK
python3 -m coverage report --include=references/finding_guard.py --fail-under=91   → TOTAL 94%
python3 -m coverage report --include='tools/*' --fail-under=83                     → TOTAL 89%
python3 -m coverage report --include=references/scratch_workspace.py --fail-under=83 → TOTAL 84%
python3 -m coverage report --include=references/review-cycle-phase-contract.py --fail-under=85 → TOTAL 85%
python3 references/finding_guard.py check --root . --base HEAD
finding guard: ok (682 findings, 480 cards, 142 open); 634 artifacts in scope, 633 Git-visible, 1 changed since the base
python3 tools/skill_payload_budget.py    → total: 424404 B | largest: design-prototype (43942 B) | target: 33000 B | hard cap: 50000 B
python3 -m ruff format --check .         → 149 files already formatted
python3 -m ruff check .                  → All checks passed!
python3 -m mypy                          → Success: no issues found in 7 source files
git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error   → (no output)
```

Staged re-run of the content-level gates, with this report added to the index (`git add`) so the
`git ls-files` sweeps see it — the modules `grep -l tracked_markdown_records tests/*.py` names, minus
`tests/contract_support.py`, which `unittest discover` cannot collect:

```text
python3 -m unittest tests.test_falsifiable_card_contract tests.test_lightweight_contract \
  tests.test_goal_loop_contract tests.test_report_content_contract tests.test_finding_guard \
  tests.test_runtime_execution_contract tests.test_review_cycle_change_brief_contract
Ran 506 tests in 281.100s
OK
```

Node block, `node v22.22.3` / `npm 10.9.8`, in `design-prototype/tools` — every command exit 0:

```text
npm ci
npm audit --json  → exit 0
node quality/check-npm-audit.js …  → npm audit policy accepted 0 advisory paths with 0 approved exceptions.
timeout 900 npm run test
# tests 357
# suites 0
# pass 353
# fail 0
# cancelled 0
# skipped 4
# todo 0
# duration_ms 110631.638071
npm run test:coverage → {"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":357,…}
npm run format:check  → All matched files use Prettier code style!
npm run lint          → (no output)
```

Python is +27 tests over the implementation report's stated 1176 baseline, exactly the 27 new
assertions; Node is unchanged at 357 / 353 / 0 / 4, as the report states. No card an earlier
committed report marked `verified` was downgraded here — this is the guide's first verification, so
no `IV-nn` downgrade row is owed.

### Missed aspects — ⚠️

All six source findings became cards and all six of the source report's own `## Expected effects`
observables moved off their emission values, re-read here with the report's own readers:
`OP-01` `[]` → three falsifiable bullets; `OP-02` `1` → `4`; `OP-03` four existence bullets → a bullet
asking whether a test can fail; `OP-04` `False` → `True`; `OP-05` `[]` → both suggesting skills;
`OP-06` `0` → `1`. Nothing in the source report was skipped.

What is missed is one level up, and it is `IV-02`: the source report's `## Boundary` demands that
every obligation this round adds owe a **visible failure mode a third party can see was skipped**.
For the two new report tables that failure mode is currently unreadable from any produced artifact —
`grep -l '^## Card walk' docs/impl-guides/*-impl-report-*.md` returns **0**, and the only test naming
either section reads the skills' own templates rather than a report. The implementation report names
this as owed; naming it in a report creates no lineage, which is why it is carded below.

### Implementation cleanliness — ✅

No debug or WIP commit: the nine commits from `c88a555` are six card commits, two integrator
re-measurements and the report commit, each with a conventional subject and a card or reason. No
commented-out code and no `TODO`/`FIXME`/`XXX` anywhere in the new module or the five edited
documents. Documentation was updated as part of the work rather than after it — `CLAUDE.md`,
`AGENTS.md` and `README.md` are themselves `IMPL-04`'s deliverable. No migrations exist in this
repository. The untracked `.probe-specs/` overlay the implementation used was removed before its
integrity reads, and this verification's `.verify-probe-specs/` was removed before every one of its
own.

### Quality metrics — ✅

One whole-suite run, not two: `python3 -m coverage run --branch -m unittest discover -s tests -t .`
is the coverage form of the plain suite with identical code, dependencies, configuration and
environment, so `Tests passing` is read from it and no substitution was made. Scoped coverage over
"changed files" is `N/A` by construction — the round changed five Markdown documents and added one
test module, and no source module moved, so there is nothing for a source-scoped floor to measure.
That is precisely the limit `IMPL-04` now states in all three documents, and this verification is an
instance of it: **the round's coverage evidence is the 19 measured probes, not the four floors.** The
floors were still run whole and held: 94 / 89 / 84 / 85 against 91 / 83 / 83 / 85, matching the
implementation report's figures exactly.

### Security & performance of new code — ✅

No endpoint, input surface, query or loop was added. The one behavioural surface the round touches is
the probe CLI's `--spec` batching, and `IMPL-06` documents a selection rule rather than changing it —
`test_the_managed_probe_cli_still_batches_so_the_rule_has_a_subject` pins that `--spec` is still
`action="append"`, and `V-14` proves that pin non-inert. The new test module performs read-only file
reads and one `ast.parse`; it starts no process, opens no socket and writes nothing.

### Two claims in the implementation report, measured

Neither was taken on trust, in either direction.

1. **Warning 1 — the unconditionality guard reads the step's bolded lead, so a condition could be
   smuggled into the body. Accurate.** `test_a_falsifiability_obligation_in_the_card_procedure_is_unconditional`
   inspects `lead(step).split(".")[0]` only. A step whose lead is universal and whose body is
   conditional passes it. The report calls this "a real guard, not a total one" and that is the right
   description: the guard is non-inert (`V-04` reddened it alone), and a partial guard honestly
   declared is not a defect. No finding.
2. **Warning 2 — `PROBE-21`'s two-member reddened set is "a genuine coupling between two assertions,
   not a design choice". Measured false, harmlessly.** The overlap is a property of the payload the
   implementer chose, not of the assertions: `V-12` changed `**exit code**` → `exit code` in
   `impl-verify/SKILL.md` — a single change — and reddened
   `test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe` **alone**, leaving
   `test_every_skill_suggesting_a_test_command_states_the_reading_rule` green. So a separating
   payload already exists at this commit, and the re-specification the warning makes conditional on
   "a later change" is available now. No finding is emitted: the guards are correct, the recorded
   probe was correctly executed, and the only artifact that would need editing is an immutable
   committed report. The correction lives here instead.

Six deviations are recorded in the implementation report (the brief for this verification said seven;
the artifact carries six). Each was measured: deviation 1 is confirmed and analysed under `IMPL-05`;
deviation 2 is confirmed and is the substance of `IV-02`; deviation 3's two cascades re-measure
exactly (+375 B and +2,422 B, both matching the Git blobs) and no ceiling moved; deviation 4's
derived family-maximum change is green in `test_the_recorded_family_maximum_matches_a_live_remeasure`;
deviation 5 is confirmed by reading the guide's own card lists, every bullet of which states a claim;
deviation 6 is confirmed by the report's own integrator spot-check, and this verification is the
stronger compensating evidence for it — 19 probes run by a party that did not write any of the code.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Evidence gap | ⚠️ med. | holistic | `docs/impl-guides/…-impl-report-20260819-2156.md` `## Probe results`; `references/review-lifecycle.md` `## Expected effects` | 5 of the 27 recorded probe payload cells are not byte-exact and cannot be re-executed as written: `PROBE-04`'s `#### Test scenarios` occurs **twice** in its target and would be refused `payload-ambiguous:`; `PROBE-06`, `PROBE-25` and `PROBE-27` collapse a soft wrap or a multi-line indented block into one line and are `payload-absent:`; `PROBE-11` uses an explicit `…` ellipsis. The spec files that carried the real payloads lived in an untracked `.probe-specs/` and were deleted, so no third party can re-run those five rows from the artifacts. The rule they are evidence for says "byte-exact payload old → new". | State in `references/review-lifecycle.md`'s probe-specification bullets what the report's `Payload (old → new)` cell must carry when the real payload contains a newline or is ambiguous in isolation — an escaped-newline rendering plus enough context to be unique, or a committed spec file the row names — and derive a guard that resolves each post-rule report's payload cell in its named target at that report's result commit, using the `NamedModelInReportsTests` boundary-commit shape so the immutable pre-rule corpus is excluded. |
| IV-02 | Missing test | 💡 low | holistic | `tests/test_falsifiable_card_contract.py`; `docs/impl-guides/*-impl-report-*.md` | The two report obligations this round added are guarded only against the skills' own template text, never against a produced report. `grep -l '^## Card walk' docs/impl-guides/*-impl-report-*.md` returns **0** — the round's own implementation report predates its rule and carries no card-walk table — and no test reads a produced report for either section. The source report's `## Boundary` requires each added obligation to owe "a missing row, an unexecuted measurement, a bullet with no named mutation" that a third party can see was skipped; for these two, that failure mode is currently unreadable from any artifact. | Once the first implementation report in the new shape is committed, add a report-content sweep in the `NamedModelInReportsTests` shape: derive the subject set from `tracked_markdown_records()` narrowed by report-role name, gate the pre-rule corpus by ancestry against the commit that landed the rule, and assert that each post-rule implementation report carries a `## Card walk` section and each post-rule verification report a `## Falsifiability samples` section, with floors rather than equalities. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md#IV-01` | the number of `PROBE-nn` payload-old cells in this repository's committed implementation reports that do **not** resolve verbatim and uniquely in the target file the same row names | Manual observation — probe-payload resolution sweep, run by an independent reader from the repository root at the commit under test. Open `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-impl-report-20260819-2156.md`, take every table row of `## Probe results` whose first cell is a `PROBE-nn` reference, and for each: read the `Target` cell for the repository-relative file it names, read the `Payload (old → new)` cell and split it on its first `→`, strip the left side's surrounding single or double backticks, then count that exact string's occurrences in that file with `grep -F -o -- '<left side>' <file> &#124; wc -l`. Record the row as unresolvable when the count is not exactly 1; record it as declared prose when the cell states a prose payload instead of an old → new pair. Report the three totals: unresolvable, declared prose, resolving uniquely. | 5 of 27 rows unresolvable (`PROBE-04` ambiguous ×2; `PROBE-06`, `PROBE-25`, `PROBE-27` absent; `PROBE-11` elided with `…`), 2 declared prose, 20 resolving uniquely |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md#IV-02` | whether any test in `tests/` reads a **produced** implementation or verification report for the `## Card walk` / `## Falsifiability samples` sections, and how many committed implementation reports carry `## Card walk` | `grep -l '^## Card walk' docs/impl-guides/*-impl-report-*.md \| wc -l` and `grep -rln 'Card walk\|Falsifiability samples' tests/*.py` — the second returns only modules that read a report path, not modules that read `*/SKILL.md`; open each hit and confirm which corpus it iterates. | `0` implementation reports carry `## Card walk`; the only matching test module is `tests/test_falsifiable_card_contract.py`, which reads the two skills' own templates and no report |

## Recommendation

- ⚠️ **New target IV planning required** — every target card is `verified` and all global checks are
  green, but this report emitted `IV-01` and `IV-02`. Outside a package, run
  `/impl-guide docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md low`.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- No Known Issue in `CLAUDE.md` was addressed or created by these seven cards; nothing to add or resolve.

### New Patterns to Document
- **A recorded probe payload must be re-executable from the report alone.** The `Payload (old → new)`
  cell is evidence, not a summary: a soft wrap collapsed into one line, an `…` elision, or a string
  that occurs twice in its target each make the row unrunnable, and the spec file that held the real
  payload is usually untracked and deleted. Worth a `## Gotchas` entry once `IV-01` lands, with the
  measurement (5 of 27) beside it.
- **Coverage is `N/A` for a Markdown-and-tests round, and that is the point.** When a round changes
  no source module, the four floors measure nothing about it; its coverage evidence is the measured
  probe set. This is the concrete instance of the limit `IMPL-04` just added to all three documents.

## Suggested Memory Updates

- The brief for a verification can be wrong about the host, and the artifact is the arbiter: this run
  was told nothing else would touch the tree, and a foreign untracked report appeared mid-run. The
  cheap defence is a `git ls-files -s | shasum` before and after — it separates "another process
  edited my subject" from "another process added a file I do not care about" in one line.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-impl-report-20260819-2156.md`, Previous verification-chain head `none`
- Scope: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`, IV-01, IV-02
- State: `verified`
- Evidence: `9db541b7df081d1bd0fa0125f3b4b884a1703037`; 19 independent revert probes through `references/scratch_workspace.py run-probes` under two `verifier:` owners, 19 `match`, 0 `mismatch`, 0 `refused`, each set difference naming exactly one test, both owners closing out `clean` and the final `audit --repo . --assert-clean --json` returning `managed_registered_count: 0, violations: []`; both documented gate blocks run whole on Node 22 — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1203 tests`, `OK`, floors 94/89/84/85 against 91/83/83/85, `python3 references/finding_guard.py check --root . --base HEAD` → `ok (682 findings, 480 cards, 142 open)`, `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`, and `npm ci`, the npm-audit policy check, `npm run test:coverage`, `npm run format:check`, `npm run lint`, `ruff format --check`, `ruff check`, `mypy`, `shellcheck` and `tools/skill_payload_budget.py` all exit 0
- Next: `/impl-guide docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md low`
