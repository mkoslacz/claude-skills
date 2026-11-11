# Implementation guide — 16.12.10: verification preflight asks resume's measurement-check question, an unverified card's own-reader check is not owed, the Evidence-cell reader agrees with its written rule, and closing outcomes replay in root order whatever their commit order (pragmatic reviews v75, v76 and v77)

**Toolkit version:** 16.12.9
**Source:** `docs/audits/pragmatic-review-report-v75.md`, `docs/audits/pragmatic-review-report-v76.md`, `docs/audits/pragmatic-review-report-v77.md`
**Generated:** 2026-11-11 09:30 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261111-0838.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.10 delivery. It covers three sources, in this root order:
- `docs/audits/pragmatic-review-report-v75.md`: `CR-01` (❌ crit.) and `CR-02` (⚠️ med.);
- `docs/audits/pragmatic-review-report-v76.md`: `CR-01` (❌ crit.);
- `docs/audits/pragmatic-review-report-v77.md`: `CR-01` (❌ crit.) and `CR-02` (⚠️ med.).

`docs/audits/operator-decisions-20261111-0752-guide-me-and-16-12-10-scope.md#G-214` sets the scope: one 16.12.10 guide over v75 and the two reviews that G-208 and G-212 ask for, with v75 `CR-01` and `CR-02` admitted into it, delivered, verified and released under G-162. G-208 asks for v76, a scoped review of the verifier's Evidence cell. G-212 asks for v77, a scoped review of the closing-outcome replay rule, then `resume` and `evidence_retention close` of the 16.12.8 run `c24-16128-20261109`. G-213 approves v75 `CR-02` as proposed. The register is committed at `1fdad57d`, an ancestor of the planning base.

The package stamp `0838` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote this guide on 2026-11-11 from 08:40 CET.

The severity filter is `low`, the floor the coordinator set for this package. All five findings clear it, and each gets one card:
- IMPL-1 plans v75 `CR-02`;
- IMPL-2 plans v75 `CR-01`;
- IMPL-3 plans v76 `CR-01`;
- IMPL-4 plans v77 `CR-01`;
- IMPL-5 plans v77 `CR-02`.

IMPL-1 plans `CR-02` and IMPL-2 plans `CR-01` because the one function `CR-01` asks preflight to call holds the rule `CR-02` narrows. IMPL-1 creates that function with the narrowed rule, and IMPL-2 makes preflight call it (`## Triage notes`).

`python3 references/finding_guard.py open --root .` at the planning base lists 61 refs of 1,743 findings. The five findings of the three sources are five of them, each `unplanned` with `no guide`. None of the other 56 is a recurrence of a carded subject. Each of the 56 rows was read from its own report and matched case-insensitively against each subject's keywords:
- for v75, `measurement correction`, `measurement-correction`, `repair measurement`, `measurement repair`, `measurement_corrections`, `supplement`, `draft_errors`, `draft preflight`, `own-reader`, `reader correction`, `adjudicat`, `preflight --role verification` and `verification preflight`;
- for v76, `evidence cell`, `mapping literal`, `first span`, `first-span`, `named_spans`, `card_result_reading`, `transport edit`, `result commit`, `mapping output` and `dict reading`;
- for v77, `closing outcome`, `closing report`, `root order`, `commit order`, `omitted from explicit replay`, `precedes its observation`, `prior outcome`, `_replay_outcome_group`, `rerun` and `replay`.

Over the 56 rows the scan matched 6, and none is on a carded subject:
- `replay`, `closing outcome` or `closing report` matched three rows in other senses: `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02` (regression coverage of a partially selected historical source), `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` (the terminal owner refusing closing outcomes for a stall or a bound) and `docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01` (a template's declared-commit observable). None reads the commit order of sibling closing reports or an omitted duplicate.
- `adjudicat` matched `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04` and `#EFF-05`, which re-emit two source rows' readings. Neither reads the check a verification owes a measurement correction.
- `evidence cell` matched `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02`, a cell that misstates the evidence it cites. It reads neither the dating span nor the mapping count.

Before it became a card, each subject's lineage was walked through the finding rows in `docs/audits/` and `docs/impl-guides/` that name its mechanism, open or closed, and through `git log -S` on its refusal or reader text. No subject has an attempted cycle, so the convergence gate does not fire. No prior cycle was a paperwork cycle, because each one changed `tools/` or `tests/`, so the paperwork gate does not fire either:
- v75 `CR-01`, verification preflight never asking resume's measurement-check question. `git log -S"check exactly the admitted measurement corrections"` names one code commit, `288cd96e` (2026-09-21), a direct commit with no finding row whose diagnostic asks for scope-aware preflight before the verifier: not attempted. `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-10` made implementation readiness and `resume_machine` share `attempt_measurement_corrections`, and listed "comparing a verification's repair-measurement set at its own draft" among the alternatives it did not take. It was carded as `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-24` and closed `verified` by `…-impl-guide-20261019-0455-verify-report-20261020-0310.md`: a converged cycle on the implementation role, which changed `tools/report_preflight.py` and `tools/round_close.py`. `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md#OP-13` met this refusal on SPA's clone (`expected [], got [IV-07]`); G-23 (`docs/audits/operator-decisions-20261021-0651-repair-scope-and-legacy-grammar.md`) adjudicated that stop as SPA's own omitted supplement and kept the check, and OP-13 closed `verified` by `…-impl-guide-20261020-1519-verify-report-20261021-1454.md`. That cycle converged on its own finding and carded no verification-side preflight. Attempted cycles: 0.
- v75 `CR-02`, the exact-set check refusing a verification that verifies nothing the correction supports. `288cd96e` added it with the pinned test `DirtyMeasurementRepairTests.test_dirty_reader_is_executable_before_verified_and_later_requires_independent_check`, and no finding row names it. G-23 kept it unchanged as a decision, not a card. Attempted cycles: 0.
- v76 `CR-01`, the Evidence-cell reader's first-span dating and exact mapping count. `git log -S"named_spans[0]"` names `c65699f6` (2026-09-08, round 17 `IMPL-8`), the repair of `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06`, a cell that names no commit. Round 17's card recorded `partial` (`…-impl-guide-20260908-0241-verify-report-20260908-0355.md`), and round 18 re-carded it and closed it `verified` (`docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438-verify-report-20260908-0552.md`). That subject converged, which clears its count, and it asked for a span equal to the Result commit, never for the first span. `git log -S"len(mappings) != len(expected_key_sets)"` names `fef49364` (2026-09-09), a direct commit with no finding row: not attempted. `docs/audits/pragmatic-review-report-v70.md#CR-01` repaired the staged readers' sweep target and closed `landed` inline (`docs/audits/operator-decisions-20261105-2009-v70-landed.md`); its Q2 asked about this cell and G-208 routed it to v76. Attempted cycles: 0.
- v77 `CR-01`, the commit-order chain between sibling closing reports. `git log -S"report precedes its observation or prior outcome"` names two code commits, `1bd87c5e` and `70b80d7e` (both 2026-10-02), direct commits with no finding row: not attempted. `docs/audits/pragmatic-review-report-v22.md#CR-02` changed how the same order check dates an uncommitted observation, and closed `verified` by `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md`: converged, never about sibling reports. `docs/audits/pragmatic-review-report-v53.md#CR-01` and `#CR-02` changed the exact cover of a root's refs and the past-the-queue refusal, and closed `verified` by `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215-verify-report-20261105-0005.md`: converged, never about sibling order. Attempted cycles: 0.
- v77 `CR-02`, the omitted-report refusal for an unnamed duplicate. `1bd87c5e` added it and `70b80d7e` reworked it, both direct commits with no finding row: not attempted. `docs/audits/pragmatic-review-report-v36.md#CR-01` narrowed it to queued sources and closed `landed` inline (`docs/audits/operator-decisions-20261031-0954-v36-inline-repair.md`): a direct commit, no card, not attempted. Attempted cycles: 0.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are listed in `## Triage notes`. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in a production effect:
- IMPL-1's is twofold. v75 `CR-02`'s own reading runs the shipped phase contract over its fixture and prints `VERIFY_DIRTY`. The consumer's live repro then runs the shipped `observe` and `resume` over the coordinator's clone of the consumer, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v75/consumer`, whose round-3 verification `ede8bfb9` is immutable without the check table: `observe` exits 0 where it exited 1, and `resume` reads round 4 of 8 with `IMPL-05` and `IMPL-14` to repair. The integration owner runs both, because this planner may not run anything in that clone (`## Open at planning`).
- IMPL-2's is v75 `CR-01`'s own reading: verification draft preflight over the round-12 fixture returns one measurement-check error for a draft that verifies the corrected card without the table, `0` at the planning base and `1` with this card, and its declared negative control reads `0` in both trees.
- IMPL-3's is v76 `CR-01`'s own reading, the real reader over the 16.12.8 protected verifier's unedited draft, which its digest binds: `cbe4a966 2` at the planning base, `cbe4a966 0` with this card.
- IMPL-4's is v77 `CR-01`'s own reading, `resume` over a clone at `83187366`, where both closing outcomes exist out of root order and no rerun does: exit 1 at the planning base, exit 0 with `"cycle_complete": true` with this card.
- IMPL-5's is v77 `CR-02`'s own reading, `resume` of the 16.12.8 cycle over this repository's own tree with the two `-2003` closing outcomes named: exit 1 at the planning base, exit 0 with `"cycle_complete": true` with this card. That run is G-212's close of the 16.12.8 cycle.

Each card's new tests that revert-check the fix fail against the planning base, so reverting any card's fix turns named tests red.

Planning base and evidence:
- The planning base is `64511bb3691f169979518fe2ec5eb6c55adac4dc`, the v77 commit. Every planning reading of this guide ran there, in clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111/plan/`. `clone` is the staged-gate clone, left in place. `probe`, a second clone of the same base, holds in its working tree the state the cards' planning readings ran against: the three prototypes plus every change this guide makes to them (`git diff --numstat` there reads 9 files, +413/−32). `hist-83187366` is the clone at `83187366` that v77 `CR-01`'s reading names `H`. They are planning evidence, not deliverables, and every reading they gave is recorded in the card that owns it, with its command, so a verifier re-runs it. The toolkit read `16.12.9` from `version.txt`, and that is the version recorded above.
- The reviewers' trees match the planning base where the cards read them. v75 measured at `534adbb5`, and v76 and v77 at `1fdad57d`. `git diff --quiet 534adbb5 64511bb3 -- tools tests references` exits 0, and so does the same command from `1fdad57d`. Since `534adbb5` only the three reviews and the G-207 to G-215 register were added.
- The three prototypes are evidence for planning, not deliverables. `git apply --check` exits 0 for each at the planning base and for all three together:
  - `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v75/fix.patch`, SHA-256 `9f90152aac718d9c26a5188ec809ab5e8569bb38895597f269da4be18c0d835c`: `references/measurement-corrections.md` +3/−3, `references/prototype-delivery-phase-machine.md` +1/−1, `references/review-cycle-phase-contract.py` +48/−20, `tests/test_measurement_corrections.py` +80/−0, `tests/test_review_cycle_phase_contract.py` +51/−1, `tools/report_preflight.py` +8/−0, `tools/round_close.py` +31/−0;
  - `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v76/fix.patch`, SHA-256 `e1c40ca2f764a1d249b71d0bcb2c67fdf6a5deabcc225912c078e8e056683e3b`: `tests/test_report_content_contract.py` +3/−2;
  - `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v77/fix.patch`, SHA-256 `bad119ff8773620057e1cd29b379604134e2a90c558c3718a9884c7fb55a2ed5`: `tests/test_round_close_outcome_resume.py` +47/−0, `tools/round_close.py` +15/−5.
  The cards keep each prototype's code form and tests and add what `## Triage notes` lists.
- The consumer evidence is the v75 reviewer's, retained beside its patch and read here as data: `observe-before.err` (SHA-256 `c66f95a691c602392c191e97e21f27db8b9b83946dc15379123289b2905cbaca`), `observe-after.out` (`b206dc94a505d312ee707f2e4ff3a60b3c5ff1f42269d8b0b88da5860dc4ce3d`), `resume-before.err` (the same bytes as `observe-before.err`), `resume-after.out` (`ff0c8e99e1cb0787302db3493a012b3bbb88ad1ef186a9aa7faa2b1f52c3ea69`) and `target-subset.txt` (`517d5cf969232ff4c1047f53f71e30e3df404b50e17b91c47af1074c3c0558d2`, 17 refs). The consumer clone's `.git/logs/HEAD` reads `ede8bfb9d94585989aab81fc9f3892bb2ec119fa` for the round-3 verification and `2274e1530016faf1cf0c11c4f6f20879b87f488c` for the reviewer's O(3) commit, which exists in that clone only.
- The whole-tree baseline is the 16.12.9 release gate, `Ran 5975 tests in 2655.2s across 124 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `289ee6d853e51cae9cb0d9afcc175b8c5f088216`, as the coordinator's brief records it. `~/.local/state/plumbrule/gate-timings.jsonl` holds 124 module rows at that commit, 5,975 tests in all, none exiting non-zero.
  - From `289ee6d8` to the planning base no path under `tests/`, `tools/` or `references/` and no `SKILL.md` changed. The later commits are the 16.12.9 release (`CHANGELOG.md`, `CLAUDE.md`, `version.txt`) and lifecycle Markdown.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured 289ee6d853e51cae9cb0d9afcc175b8c5f088216 --head 64511bb3691f169979518fe2ec5eb6c55adac4dc` exits 1 with `"reusable": false` and 7 changed gate inputs. So no run is reused at the planning base. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261111-0752-guide-me-and-16-12-10-scope.md#G-214`: one 16.12.10 guide over v75 and the two reviews of G-208 and G-212, with `/add-to-cycle` admission of v75 `CR-01` and `CR-02`, delivered, verified and released under G-162. It rests on Mateusz's answer of 2026-11-11, "v75 + D2 + D6 together (Recommended)".
- `…-guide-me-and-16-12-10-scope.md#G-213`: v75 `CR-02` as proposed. The check of a dirty card's own-reader correction is owed only by the verification that marks the card `verified`, and dependency and historical corrections stay owed at once.
- `…-guide-me-and-16-12-10-scope.md#G-208`: v76's review of the verifier's Evidence cell, delivered in 16.12.10. Transport edits stay disclosed until then.
- `…-guide-me-and-16-12-10-scope.md#G-212`: v77's review of the replay rule, delivered in 16.12.10, then `resume` and `evidence_retention close` of run `c24-16128-20261109`.
- `…-guide-me-and-16-12-10-scope.md#G-215`: the consumer runs a scratch toolkit until 16.12.10 installs. It is context only: this guide changes nothing in the consumer.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

The sources' operator questions, and what answers each:
- v75 Q1 is G-213, Q2 is G-214 and Q3 is G-215.
- v76 Q1 and v77 Q2 ask whether a finding goes inline or on this guide. G-214's one guide is the answer, so each takes a card here.
- v76 Q2 asks whether `render_report`'s first-span check is aligned. It is not: that is v76's own proposal and its `## Priced and kept` row, and the coordinator's brief records the same reading.
- v77 Q1 asks whether an unnamed second closing report of a named root may be omitted when it emits nothing. G-212 names `resume` as the route that closes the 16.12.8 cycle, and v77 Q1 records that without `CR-02` that route cannot reach `cycle_complete`. The coordinator's brief records `CR-02` as accepted under G-212, and this guide cards it.
- v77 Q3 asks which v72 report the close names. The proposal is the `-2003` report, and IMPL-5's reading names it.

Choices the sources left to the planner, taken here and not operator decisions:
- **Card order inside v75.** IMPL-1 (`CR-02`) creates `measurement_check_violation` with the narrowed rule, and IMPL-2 (`CR-01`) makes preflight call it. `CR-01` "shares whichever rule the contract holds", and its prototype's partial-draft assertion already encodes the narrowed rule, so the other order would rewrite that test twice.
- **IMPL-1's refusals name the section each kind is read from.** The prototype's dependency refusal says "under ## Repair measurement verification", but `tools/reader_dependencies.py` `checked_dependencies` reads `## Reader dependency verification`. Since `CR-01`'s point is that the refusal tells the verifier which table it owes, IMPL-1 names `## Reader dependency verification` in the dependency refusal and keeps `affected reader dependencies`, which `tests/test_reader_dependencies.py` matches.
- **IMPL-1's `references/measurement-corrections.md` sentence names all three owed kinds.** The prototype's names a verified card's and a dependency's ref, but `measurement_check_violation` keeps a historical correction owed too, which G-213 names ("dependency and historical corrections stay owed immediately"). The replacement is exactly as long as the sentence it replaces (145 B), so the file keeps 20,025 B. The `references/prototype-delivery-phase-machine.md` sentence keeps the prototype's text, "A verified card's unmet check blocks.", because that paragraph's subject is a dirty card's own-reader correction (37 B for 37 B; the file keeps 56,096 B).
- **IMPL-2 adds a reader-parity test.** The defect is two readers of one requirement. `test_preflight_and_resume_read_the_measurement_check_alike` pins one reader by the calls each side makes, the shape `tests/test_report_preflight.py` `ImplementationReadinessReaderParityTests` already uses for the implementation role.
- **IMPL-3 adds two tests.** v76 dropped a regression test because its lens does not add and because of the inline bound. As a card, the bound no longer applies, and v76's reading reads a file outside this repository. Each new test pins one newly admitted shape and carries the still-refused control v76's R6 measured.
- **IMPL-4 adds one test.** `test_outcomes_committed_together_replay_in_root_order` pins v77 R7 run 5's shape, two closing outcomes first written in one commit, and asserts that the reversed argument order still refuses (R5 p3).
- **IMPL-1 owns the consumer-level reading.** With `CR-01` alone the consumer's `observe` still refuses, because `ede8bfb9` leaves `IMPL-05` `partial` without the table (R1). `CR-02` is what accepts that report unchanged (R7, R8).
- **`CLAUDE.md` is not edited.** Its sentence "the executable attempt records the correction and the next independent verifier must check it" stays true for a card that is verified. v75 `CR-02` leaves rewording it to the delivery "after its readers are run", so the release step decides it (`## Open at planning`).
- **Tiers.** IMPL-1, IMPL-2, IMPL-4 and IMPL-5 are `standard`. IMPL-1 changes which verifications the phase contract accepts, IMPL-2 makes publication preflight refuse by that rule, and IMPL-4 and IMPL-5 change which closing-outcome history `resume` admits, which decides `cycle_complete`. Verification- and outcome-related work never goes below `standard`. IMPL-4 alone is one deleted line and two tests, and it keeps `standard` for that reason, so Agent 1 carries no mixed bundle. IMPL-3 is `economy`: one file, two line changes the source states exactly, two revert-checked tests, and no design decision left to the writer. It changes how a staged reader dates report text, not a verdict rule. None is `high`: no card repeats one that recorded `failed` or `partial`, `measurement_check_violation` is the existing rule moved into one function that two readers call, and no card rewrites a contract across modules. ❌ severity selects no tier. Under X-10 both agents run on Codex Luna, and each agent's integrator and fix stages run at that agent's tier (`workflow_codex.stages`).
- **Two agents in one wave.** IMPL-2, IMPL-4 and IMPL-5 all edit `tools/round_close.py`, and IMPL-2 calls the function IMPL-1 creates. So the four cards share Agent 1, in the order IMPL-1, IMPL-2, IMPL-4, IMPL-5. IMPL-3's one file is disjoint from them and is Agent 2. Both agents run in wave 1.
- **The four wave relations, derived for every pair.**
  - No card records a byte count, payload size or headroom figure over a path another card rewrites. IMPL-1's byte counts are over its own two references.
  - IMPL-5 adds a test to the class IMPL-4 creates, and IMPL-2 calls the function IMPL-1 creates. Both pairs share Agent 1. No card creates a lifecycle artifact.
  - No card's edit moves a value recorded elsewhere. The context-budget one-liner, in its list form, prints `[(24393, 'delivery')]` for `references/measurement-corrections.md`, `[(76032, 'delivery')]` for `references/prototype-delivery-phase-machine.md` and `[]` for each of the seven Python files. With every card's planned bytes applied in the probe clone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` prints exactly the planning base's output (`diff` exits 0). Under `tests/`, `git grep` finds neither replaced reference sentence nor either new one. `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` keys only committed guides.
  - No card's subject exists only after another card's removal. IMPL-5's test commits all three closing reports in one commit, so it passes only on a tree that already carries IMPL-4's deletion. That is a declared dependency, and the two cards run in that order in one agent.
- **No two cards' claims conflict.** IMPL-1's tests call the phase contract, IMPL-2's call verification preflight, IMPL-3's call the report reader, and IMPL-4's and IMPL-5's call `resume` over the outcome fixture. IMPL-2's partial-draft assertion agrees with IMPL-1's rule.

Source assumptions carried into the cards:
- IMPL-1: the consumer's round-4 attempt names the same supplement, and its verifier records `IV-03` under `## Repair measurement verification` (v75 Q3, R9). That is the consumer's act on its own repository and is outside this cycle.
- IMPL-3: a protected verifier names commits in an order of its own choosing. That is the verifier model's behaviour, and the reader now admits either order.
- IMPL-5: after the release, the coordinator closes the 16.12.8 cycle by `resume` with the v71 and the v72 `-2003` closing outcomes, then `evidence_retention close` (G-212). IMPL-5's reading is that `resume`.

## Open at planning

- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. If a commit changes any file a card owns before the wave is prepared, the writer starts from the then-current HEAD and re-runs its card's Reading before editing.
- The parent cycle plan `docs/impl-guides/review-cycle-delivery-20261111-0838.md` and this package's live ledger are the coordinator's, written after this guide. Neither exists at the planning base.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. The harness task directory of this planning run carries that same session id. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the two agents natively at their tiers. The plan below is otherwise unchanged.
- If an integrator stage commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits that workstream's bytes through `--commit-index` and records it as a deviation.
- The consumer readings of IMPL-1 run in the coordinator's consumer clone and in a fresh shared clone of it. That clone's objects are an alternate of `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource/.git/objects`, which this planner's brief forbids touching, so this planner ran neither reading. The values IMPL-1 records for the planning base are the reviewer's retained outputs, whose digests are above.
- The c24 evidence root holds inputs this package reads until its closing outcomes are committed: v76's reading reads `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/records.noindex/c24-16128-w1/launch-verify/verifier/draft.md` (SHA-256 `cbe4a966913db762b1d3decce0bb990bf0227309821e7e5671c32d0e7f068e1a`), IMPL-1's consumer readings read `…/c24-16128-20261109/v75/consumer` and `…/v75/target-subset.txt`, and the whole-tree gate's `ASYSTENT_REPRO_ROOT` is `…/c24-16128-20261109/asystent-frozen-9118d6c0`. G-212's `evidence_retention close` appends the closed marker and deletes nothing (`tools/evidence_retention.py` `close`), but a later `prune --apply` or `sweep --apply` may remove a closed run. Run neither over c24 before the v75 and v76 closing outcomes are committed.
- Three modules of the whole-tree gate ran between 624 s and 729 s at the baseline (`tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`), against the 1,800 s module bound. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host, and records the timeout beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.10) and `CHANGELOG.md` change at the release step, after all five cards are verified and `CLAUDE.md`'s readers run (G-162, G-214). The same step decides whether to reword `CLAUDE.md`'s "the next independent verifier must check it" to the narrowed rule.
- The closing outcomes are committed one at a time, in root order: v75, then v76, then v77.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of the three sources. For v75: the `## Repair measurement verification` table and its reader, the dependency and historical corrections staying owed, the `GLOBAL_GATE` skip, `measurement_supplement_correction`'s backtick-only line regex and the consumer's immutable `ede8bfb9`. For v76: the OP-06 stamp itself, the indexed key-set comparison, `render_report`'s first-span check, host-owned publication and the two committed edited verification reports. For v77: `launch-outcome` admitting parallel closing outcomes, the positional root-order match, the observation bound, the omitted-report refusal for an unnamed root or an `EFF`-emitting report, the "no queued root" refusal and the two committed v72 reports;
- every dropped additive recommendation of the three;
- the consumer's round-4 attempt and its scratch toolkit (G-215), both in the consumer's own repository;
- the 16.12.8 close itself, the coordinator's act after the release (G-212).

So no card of this guide changes these files: `impl-verify/SKILL.md`, `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `references/inline-repair.md`, `references/historical-reader-adjudication.md`, `references/report-draft-preflight.md`, `tools/reader_dependencies.py`, `tools/wave_driver.py`, `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v75.md#CR-02` | `references/review-cycle-phase-contract.py` `DeliveryPhaseMachine._accept_verification`, which `round_close.resume_machine`'s replay calls through `accept_verification` for every committed verification, under `round_close.py observe` and `resume`. It calls the new `measurement_check_violation` with the attempt's admitted corrections, the verification's outcomes and its two check tables. IMPL-1, Agent 1 | v75 `CR-02` reading, and the consumer `observe` and `resume` on IMPL-1's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v75.md#CR-01` | `tools/report_preflight.py` `draft_errors` for the verification role with a root, which `round_close.py preflight --role verification` runs on the protected verifier's draft before publication, and which `report_preflight.render_draft` runs. It calls the new `round_close.verification_measurement_errors`, which reads the attempt as `resume_machine` does and asks IMPL-1's `measurement_check_violation`. IMPL-2, Agent 1 | v75 `CR-01` reading and its declared negative control on IMPL-2's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v76.md#CR-01` | `tests/test_report_content_contract.py` `card_result_reading_errors`, which the staged role gate's `markdown-report-reader` runs over a staged implementation or verification report (`CardResultReadingBindingTests`) and which `tests/test_report_content_contract_2.py`'s report-cell reader list sweeps. IMPL-3, Agent 2 | v76 `CR-01` reading on IMPL-3's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v77.md#CR-01` | `tools/round_close.py` `_replay_outcome_group`, which `replay_closing_outcomes` runs under `resume --outcome` and `observe --outcome`. IMPL-4, Agent 1 | v77 `CR-01` reading and IMPL-4's reading lead | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v77.md#CR-02` | The same `_replay_outcome_group`, its omitted-report refusal over `_committed_closing_outcomes`. IMPL-5, Agent 1 | v77 `CR-02` reading and IMPL-5's reading lead | Orchestrator integration owner |

Every leg of the five findings is code, from the committed report bytes to the reader that refuses or accepts them and the phase the replay reaches. Two legs are not code:
- the consumer continuing its own cycle after the release (IMPL-1), which is the consumer's act;
- a protected verifier choosing the order of the commits it names (IMPL-3), which is the model's behaviour.

Each card's Edge cases names its own.

## Cards

### IMPL-1: `measurement_check_violation` owes a dirty card's own-reader check only to the verification that verifies that card, and keeps dependency and historical checks owed at once

**Source:** `docs/audits/pragmatic-review-report-v75.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — resume's verification and closing-outcome rules, one owner of `tools/round_close.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5975 tests in 2655.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `289ee6d853e51cae9cb0d9afcc175b8c5f088216`, the 16.12.9 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `64511bb3`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_review_cycle_phase_contract` 16.4 s (265 tests), `tests.test_reader_dependencies` 66.1 s (10 tests), `tests.test_historical_reader_corrections` 15.8 s (9 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`references/review-cycle-phase-contract.py` `DeliveryPhaseMachine._accept_verification` refuses a verification unless `measurement_corrections_checked` equals every correction the attempt admitted, and `measurement_dependencies_checked` equals every dependency correction. A correction of a dirty card's own reader "grants permission to implement a reader repair, never a verified outcome" (`RepairMeasurementCorrection`'s docstring), and `references/measurement-corrections.md` says "Neither permission nor a corrected probe imports a verified card". So a verification that leaves the corrected card unverified imports nothing from the correction, yet one missing table row refuses the whole verification.

v75 met this on a consumer. Its round-3 verification `ede8bfb9` leaves the corrected `IMPL-05` `partial`, verifies three other cards and re-measures nine, and has no `## Repair measurement verification` table. `observe` and `resume` refuse it for good, with `independent verification must check exactly the admitted measurement corrections; expected ['…-1758.md#IV-03'], got []` (v75 R1, R2). A second verification of the same attempt forks the chain (R6). G-213 approves the narrowed rule: the own-reader check is owed by the verification that verifies the card, and dependency and historical corrections stay owed at once. With it, the consumer's report is accepted unchanged (R7, R8).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v75.md#CR-02` — Read how: From the repository root: `python3 -c "from tests import test_review_cycle_phase_contract as p;t=p.DirtyMeasurementRepairTests('test_wrong_card_source_head_or_self_weakening_is_refused_before_spending');m=t.subject();m.begin_implementation_attempt(guide=p.GUIDE,attempted_cards=frozenset({p.CARD_B}),measurement_corrections=(t.correction(),));m.accept_implementation(p.implementation(p.IMPL_2,2,frozenset({p.CARD_B}),feedback=p.VERIFY_1));m.accept_verification(p.verification(report=p.VERIFY_2,implementation_report=p.IMPL_2,implementation_order=2,previous=p.VERIFY_1,outcomes={p.CARD_A:'not checked',p.CARD_B:'partial'},target_ivs={f'{p.VERIFY_1}#IV-02':frozenset({p.CARD_B})}));print(m.phase.name)"`. This is an exact reading of the exit status, stdout and the last stderr line

Value at emission: At `534adbb5`: exit 1, last stderr line `review_cycle_phase_contract.EvidenceViolation: independent verification must check exactly the admitted measurement corrections; expected ['docs/impl-guides/guide-verify-report-20260808-1201.md#IV-02'], got []`. With `fix.patch`: exit 0, stdout `VERIFY_DIRTY`

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. These two leads carry the cell's command and the class that pins the rule, so the final close runs both:

`references/review-cycle-phase-contract.py` — From the repository root run `python3 -c "from tests import test_review_cycle_phase_contract as p;t=p.DirtyMeasurementRepairTests('test_wrong_card_source_head_or_self_weakening_is_refused_before_spending');m=t.subject();m.begin_implementation_attempt(guide=p.GUIDE,attempted_cards=frozenset({p.CARD_B}),measurement_corrections=(t.correction(),));m.accept_implementation(p.implementation(p.IMPL_2,2,frozenset({p.CARD_B}),feedback=p.VERIFY_1));m.accept_verification(p.verification(report=p.VERIFY_2,implementation_report=p.IMPL_2,implementation_order=2,previous=p.VERIFY_1,outcomes={p.CARD_A:'not checked',p.CARD_B:'partial'},target_ivs={f'{p.VERIFY_1}#IV-02':frozenset({p.CARD_B})}));print(m.phase.name)"`. It is the cell's command byte for byte: an exact reading of the phase the shipped `accept_verification` leaves after a verification that keeps the corrected card `partial` and checks nothing. It prints `VERIFY_DIRTY` when the verification is accepted, and nothing, with exit 1, when the rule refuses it.

`tests/test_review_cycle_phase_contract.py` — From the repository root run `python3 -m unittest tests.test_review_cycle_phase_contract.DirtyMeasurementRepairTests`. This is an exact structural reading: the exit status of the class whose new test pins the refusal for a verified card and the acceptance for a partial one.

Re-run at the planning base `64511bb3`:
- the cell's command: exit 1, no stdout, last stderr line `review_cycle_phase_contract.EvidenceViolation: independent verification must check exactly the admitted measurement corrections; expected ['docs/impl-guides/guide-verify-report-20260808-1201.md#IV-02'], got []`;
- `DirtyMeasurementRepairTests` with the prototype's test changes and the planning base's contract: the new test errors on its partial verification with the same refusal.

With the three prototypes and this card's message and sentence changes applied in the probe clone:
- the cell's command: exit 0, stdout `VERIFY_DIRTY`;
- `DirtyMeasurementRepairTests`: `Ran 4 tests`, `OK`; `tests.test_reader_dependencies.VerifiedOwnerTransitionTests`: `Ran 2 tests`, `OK`; `tests.test_historical_reader_corrections.HistoricalReaderTransitionTests`: `Ran 2 tests`, `OK`.

Planning checks, run under the published gate's interpreter in the probe clone:
- The prototype's dependency refusal names `## Repair measurement verification`, while `tools/reader_dependencies.py` `checked_dependencies` reads `## Reader dependency verification`. With each refusal naming its own section, the three classes above read `OK`, `VerifiedOwnerTransitionTests` among them, whose refusal regex is `affected reader dependencies`.
- `wc -c` reads `20025` for `references/measurement-corrections.md` and `56096` for `references/prototype-delivery-phase-machine.md` at the planning base and with this card's sentences. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` in both trees.
- Under `tests/`, `git grep` for "omission or extra refs", "Missing checks refuse", "Pass exactly these" and both new sentences prints nothing. The one test that pins the refusal's text, `DirtyMeasurementRepairTests.test_dirty_reader_is_executable_before_verified_and_later_requires_independent_check`, matches only the prefix `independent verification must check`.
- `python3 -m mypy` reads `Success: no issues found in 50 source files`, and `python3 -m ruff check` passes over the probe's changed files.

#### What to do

1. In `references/review-cycle-phase-contract.py`, add a module-level `measurement_check_violation(corrections, outcomes, checked, dependencies_checked)` beside `_normalise_measurement_corrections`. It holds the one rule for the checks a verification owes its attempt's admitted corrections, and returns `None` or a refusal message:
   - a correction is owed when it is a dependency correction, a historical correction, or an own-reader correction whose card this verification marks `verified`;
   - over every admitted correction, the `## Repair measurement verification` set must lie between the owed and the admitted refs (owed ⊆ checked ⊆ admitted);
   - over the dependency corrections, the `## Reader dependency verification` set must do the same, and there every row is owed.
2. Each refusal begins `independent verification must check`, names the section its set is read from, and prints the owed, admitted and checked refs, sorted. The dependency refusal keeps the words `affected reader dependencies`. Give the function a docstring stating the rule and that resume and verification draft preflight share it.
3. In `DeliveryPhaseMachine._accept_verification`, replace the two exact-set comparisons with one call to `measurement_check_violation` after `outcomes = _normalise_outcomes(evidence.outcomes)`, and raise `EvidenceViolation` on its message. Leave the `GLOBAL_GATE` branch above it byte-identical, so a stop never reaches the rule.
4. In `references/measurement-corrections.md`, replace these three lines:

   ```text
   `checked` means independently measured, not necessarily repaired or verified. Pass exactly these
   IV refs as `VerificationEvidence.measurement_corrections_checked`; omission or extra refs refuses
   the verification transition. Card outcomes still reflect **all** original acceptance conditions,
   ```

   with exactly these three:

   ```text
   `checked` means independently measured, not necessarily repaired or verified. Pass IV refs as
   `VerificationEvidence.measurement_corrections_checked`; missing verified-card, dependency or
   historical ones, and extras, refuse. Card outcomes still reflect **all** original acceptance conditions,
   ```

   In `references/prototype-delivery-phase-machine.md`, replace "Missing checks refuse the transition." with "A verified card's unmet check blocks." Both files keep their byte counts.
5. In `tests/test_review_cycle_phase_contract.py` `DirtyMeasurementRepairTests`, change the one refusal in `test_dirty_reader_is_executable_before_verified_and_later_requires_independent_check` so that it refuses a check naming the unadmitted `f"{VERIFY_1}#IV-99"` instead of the missing one, and add `test_the_check_is_owed_by_the_verification_that_verifies_the_card` from the prototype: a partial verification without the check reaches `VERIFY_DIRTY` with the card still required, and a verified one without it is refused naming `Repair measurement verification`, then accepted with the check.
6. Leave `RepairMeasurementCorrection`, `_normalise_measurement_corrections`, every other paragraph of both references, and `CLAUDE.md` byte-identical.

Follow the pattern in: `_normalise_measurement_corrections` for the module-level helper, and the prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v75/fix.patch` (SHA-256 `9f90152aac718d9c26a5188ec809ab5e8569bb38895597f269da4be18c0d835c`), whose `references/review-cycle-phase-contract.py` and `tests/test_review_cycle_phase_contract.py` hunks carry this card's code and tests. It is evidence. The steps above are what the card delivers: steps 2 and 4 differ from the prototype, and a writer that cannot read it follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_review_cycle_phase_contract` whole; run `DirtyMeasurementRepairTests` as a class and the two neighbouring classes by name.

Before rewording any sentence, run `grep -rn` for it under `tests/`. Check both references with `wc -c` before committing: a changed byte count moves the `delivery` family's recorded context figures, which this card may not re-record.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `references/measurement-corrections.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `measurement_check_violation` exists at module level in `references/review-cycle-phase-contract.py` and returns `None` exactly when owed ⊆ checked ⊆ admitted holds for the `## Repair measurement verification` set over every admitted correction and for the `## Reader dependency verification` set over the dependency corrections. Owed means every dependency correction, every historical correction, and each own-reader correction whose card the verification marks `verified`.
- [ ] `_accept_verification` raises `EvidenceViolation` on that message and holds no other measurement-check comparison. Its `GLOBAL_GATE` branch is byte-identical, so a stop never reaches the rule.
- [ ] Each refusal begins `independent verification must check`, names the section its set is read from, and prints the owed, admitted and checked refs. The dependency refusal contains `affected reader dependencies` and `## Reader dependency verification`.
- [ ] `test_the_check_is_owed_by_the_verification_that_verifies_the_card` exists in `DirtyMeasurementRepairTests` and passes. With `references/review-cycle-phase-contract.py` at the planning base, it errors on its partial verification with `independent verification must check exactly the admitted measurement corrections; expected ['docs/impl-guides/guide-verify-report-20260808-1201.md#IV-02'], got []`.
- [ ] `test_dirty_reader_is_executable_before_verified_and_later_requires_independent_check` refuses the check naming the unadmitted `…#IV-99` and then accepts the checked `…#IV-02`. That one changed assertion is the rule change G-213 approved, and the refusal it pinned moves to the new test's verified case. `DirtyMeasurementRepairTests` as a class reads `Ran 4 tests` and `OK`.
- [ ] Unchanged tests pass by name: `tests.test_reader_dependencies.VerifiedOwnerTransitionTests` (2 tests) and `tests.test_historical_reader_corrections.HistoricalReaderTransitionTests` (2 tests).
- [ ] `references/measurement-corrections.md` carries step 4's three lines in place of the old three, and `references/prototype-delivery-phase-machine.md` carries "A verified card's unmet check blocks." in place of "Missing checks refuse the transition.". `wc -c` reads `20025` and `56096`, as at the planning base. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` prints exactly the planning base's output.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, at fixture level: v75 `CR-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, exits 0 and prints `VERIFY_DIRTY`. At the planning base it exits 1 with the refusal above. Its subject is the shipped `accept_verification` over a verification that leaves the corrected card `partial` and checks nothing.
- [ ] Production effect, at the consumer's cycle: the integration owner runs, from a clean clone of the round's result commit, `python3 tools/round_close.py resume --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v75/consumer --guide docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330.md --verification docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330-verify-report-20261111-0400.md --ledger /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v75/consumer/docs/cycle-state/review-cycle-delivery-20261109-2330-ledger-20261110-1014.md`. It exits 0 and its JSON reads `"phase": "verify dirty"`, `"next_attempt": 4`, `"spent_rounds": 3`, `"round_bound": 8` and `"stop_reason": null`, with a `repair_invocation` naming `IMPL-05,IMPL-14` and `…-verify-report-20261111-0400.md`. At the planning base it exits 1 with `round close blocked: independent verification must check exactly the admitted measurement corrections; expected ['docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330-verify-report-20261110-1758.md#IV-03'], got []` (the reviewer's retained `resume-before.err` and `resume-after.out`). The implementation report records the exit status and those fields.
- [ ] Production effect, at the consumer's observation: the integration owner makes a fresh `git clone --shared` of that consumer clone under the c25 evidence root, detached at `ede8bfb9d94585989aab81fc9f3892bb2ec119fa`, and runs `round_close.py observe --root <that clone> --ledger docs/cycle-state/review-cycle-delivery-20261109-2330-ledger-20261110-1014.md --iter 3 --delivery-round 3 --phase verify --guide docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330.md --round-cost 1 --progress-render --gate none --terminator none --previous docs/cycle-state/evidence/round-2/review-cycle-delivery-20261109-2330-ledger-20261110-1014-open-refs-2.json`, with each of the 17 refs of `…/v75/target-subset.txt` passed as its own `--target-subset`. It exits 0 and writes ledger row 3 with digest `cf5cea3fb2d0ffd08707774d2d19a06ac3e7aa19f9796342b1ade7f69c6fce7d` and cardinality 118, as the reviewer's `observe-after.out` records. At the planning base it exits 1 with the refusal above (`observe-before.err`). The clone is a throwaway, and no consumer repository is written.

#### Edge cases
- A verification that marks the corrected card `verified` without its check is refused, naming `## Repair measurement verification` and the owed IV: the new test's verified half.
- A verification that leaves the corrected card `partial` without its check is accepted, the card stays required and its IV stays carried: the new test's partial half and v75 `CR-02`'s reading.
- A check naming an IV the attempt never admitted is refused, whatever the outcomes: the changed assertion's `…#IV-99`.
- A dependency correction's check stays owed even when no card is `verified`: `VerifiedOwnerTransitionTests` passes unchanged.
- A historical correction's check stays owed even when its card is not `verified`: `HistoricalReaderTransitionTests` passes unchanged.
- A `GLOBAL_GATE` stop never reaches the rule: the branch before the call is byte-identical, and `tests.test_round_close.RoundCloseResumeTests.test_measurement_verification_receipt_refuses_missing_or_ambiguous_evidence` passes unchanged.
- Not testable here, and why: whether the consumer's round-4 verifier records `IV-03` when it verifies `IMPL-05`. That is the consumer's act, and IMPL-2's preflight refusal is what tells that verifier.

#### Test scenarios
- **Unit:** over `DirtyMeasurementRepairTests`' fixture, one admitted own-reader correction for `IMPL-2` and a verification marking `IMPL-2` `partial` with no check returns `VERIFY_DIRTY`; the same verification marking it `verified` raises `EvidenceViolation` naming `Repair measurement verification`. With the planning base's contract, the partial case raises `independent verification must check exactly the admitted measurement corrections`.
- **Unit:** a check naming `…#IV-99`, which the attempt did not admit, raises `EvidenceViolation` matching `independent verification must check`.
- **Integration:** `resume` over the consumer clone at `2274e153` exits 0 with `"phase": "verify dirty"` and `"next_attempt": 4`; with the planning base's toolkit it exits 1 naming `#IV-03`.
- **Integration:** `observe` over a fresh clone at `ede8bfb9` with the 17 target refs exits 0 and writes row 3; with the planning base's toolkit it exits 1.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: Verification draft preflight asks resume's measurement-check question through `measurement_check_violation`, so a draft resume would refuse is refused before publication

**Source:** `docs/audits/pragmatic-review-report-v75.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — resume's verification and closing-outcome rules, one owner of `tools/round_close.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5975 tests in 2655.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `289ee6d853e51cae9cb0d9afcc175b8c5f088216`, the 16.12.9 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `64511bb3`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_measurement_corrections` 15.4 s (15 tests), `tests.test_report_preflight` 99.5 s (53 tests), `tests.test_round_close` 340.5 s (179 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/report_preflight.py` `draft_errors` runs `implementation_readiness_errors` for the implementation role, which calls `round_close.attempt_measurement_corrections` ("the consumer readers resume will apply"). For the verification role it runs neither that reader nor `round_close._measurement_corrections_checked`, and nothing compares the two sets. `resume_machine` does both and refuses on a mismatch. So a verification that omits the table publishes with `mechanically_valid: true` and becomes an immutable report that `observe` and `resume` refuse for good.

v75 met this on a consumer. The protected verifier's `round_close.py preflight --role verification` passed `ede8bfb9` with `errors: []` (R3), and the round's `observe` then refused it (R1). The verifier had no other way to learn of the table: `impl-verify/SKILL.md` names neither `Repair measurement verification` nor `Measurement repair supplement`, and the bound 44,687 B payload names neither (R5). The missing backticks on the round-3 supplement field are not a cause: every reader that decides the attempt's corrections reads the bare and the backticked form alike (R4).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v75.md#CR-01` — Read how: From the repository root: `python3 -c "from unittest.mock import patch;from tests import test_measurement_corrections as t;from tools import round_close as r,report_preflight as p;f=t.DirtyRepairMeasurementTests('test_adjudication_admits_dirty_reader_without_a_verified_correction_card');f.setUp();i=f'**Source:** \x60{f.ORIGINAL}\x60, \x60{f.ADJUDICATION}\x60\n\n- **Measurement repair supplement:** {f.SUPPLEMENT}\n';d=f'**Source:** \x60{f.ORIGINAL}\x60, \x60docs/impl-guides/alpha-impl-guide-impl-report-20260921-0700.md\x60, \x60{f.ADJUDICATION}\x60\n\n## Verification moment\n- **Previous verification-chain head:** \x60{f.ADJUDICATION}\x60\n\n## Card verification\n\x7c Card \x7c Outcome \x7c Evidence \x7c\n\x7c---\x7c---\x7c---\x7c\n\x7c \x60{f.ORIGINAL}#IMPL-78\x60 \x7c verified \x7c observed \x7c\n';patch.object(r,'_attempt_report',return_value=('x',i)).start();patch.object(r,'_verification_global_checks',return_value=r._phase_contract().GlobalChecks(True,True,True)).start();e=p.draft_errors(d,artifact_path='docs/impl-guides/alpha-impl-guide-verify-report-20260921-0800.md',role='verification',root=f.root);print(sum(x.startswith('independent verification must check') for x in e));f.doCleanups()"` proxy: a prefix match on the rule's refusal text among draft_errors' messages; negative control: the same draft with a checked `## Repair measurement verification` row for `#IV-04` appended after the Card verification row -> `0` (executed at `534adbb5` and on `fix.patch`)

Value at emission: At `534adbb5`: exit 0, stdout `0`. With `fix.patch`: exit 0, stdout `1`

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. These three leads carry the cell's command, its declared negative control and the class that pins the wiring, so the final close runs all three:

`tools/report_preflight.py` — From the repository root run `python3 -c "from unittest.mock import patch;from tests import test_measurement_corrections as t;from tools import round_close as r,report_preflight as p;f=t.DirtyRepairMeasurementTests('test_adjudication_admits_dirty_reader_without_a_verified_correction_card');f.setUp();i=f'**Source:** \x60{f.ORIGINAL}\x60, \x60{f.ADJUDICATION}\x60\n\n- **Measurement repair supplement:** {f.SUPPLEMENT}\n';d=f'**Source:** \x60{f.ORIGINAL}\x60, \x60docs/impl-guides/alpha-impl-guide-impl-report-20260921-0700.md\x60, \x60{f.ADJUDICATION}\x60\n\n## Verification moment\n- **Previous verification-chain head:** \x60{f.ADJUDICATION}\x60\n\n## Card verification\n\x7c Card \x7c Outcome \x7c Evidence \x7c\n\x7c---\x7c---\x7c---\x7c\n\x7c \x60{f.ORIGINAL}#IMPL-78\x60 \x7c verified \x7c observed \x7c\n';patch.object(r,'_attempt_report',return_value=('x',i)).start();patch.object(r,'_verification_global_checks',return_value=r._phase_contract().GlobalChecks(True,True,True)).start();e=p.draft_errors(d,artifact_path='docs/impl-guides/alpha-impl-guide-verify-report-20260921-0800.md',role='verification',root=f.root);print(sum(x.startswith('independent verification must check') for x in e));f.doCleanups()"`. It is the cell's command byte for byte: the shipped `draft_errors` for the verification role over the round-12 fixture's draft that verifies the corrected `IMPL-78` without a check table. It prints the number of errors that begin `independent verification must check`.

`tools/round_close.py` — From the repository root run `python3 -c "from unittest.mock import patch;from tests import test_measurement_corrections as t;from tools import round_close as r,report_preflight as p;f=t.DirtyRepairMeasurementTests('test_adjudication_admits_dirty_reader_without_a_verified_correction_card');f.setUp();i=f'**Source:** \x60{f.ORIGINAL}\x60, \x60{f.ADJUDICATION}\x60\n\n- **Measurement repair supplement:** {f.SUPPLEMENT}\n';d=f'**Source:** \x60{f.ORIGINAL}\x60, \x60docs/impl-guides/alpha-impl-guide-impl-report-20260921-0700.md\x60, \x60{f.ADJUDICATION}\x60\n\n## Verification moment\n- **Previous verification-chain head:** \x60{f.ADJUDICATION}\x60\n\n## Card verification\n\x7c Card \x7c Outcome \x7c Evidence \x7c\n\x7c---\x7c---\x7c---\x7c\n\x7c \x60{f.ORIGINAL}#IMPL-78\x60 \x7c verified \x7c observed \x7c\n'+'\n## Repair measurement verification\n\n\x7c Adjudication \x7c Outcome \x7c Evidence \x7c\n\x7c---\x7c---\x7c---\x7c\n\x7c \x60'+f.ADJUDICATION+'#IV-04\x60 \x7c checked \x7c reader diff \x7c\n';patch.object(r,'_attempt_report',return_value=('x',i)).start();patch.object(r,'_verification_global_checks',return_value=r._phase_contract().GlobalChecks(True,True,True)).start();e=p.draft_errors(d,artifact_path='docs/impl-guides/alpha-impl-guide-verify-report-20260921-0800.md',role='verification',root=f.root);print(sum(x.startswith('independent verification must check') for x in e));f.doCleanups()"`. It is the cell's declared negative control: the same draft with a checked `## Repair measurement verification` row for `#IV-04` after the Card verification row. It prints `0` in every tree.

`tests/test_measurement_corrections.py` — From the repository root run `python3 -m unittest tests.test_measurement_corrections.VerificationDraftMeasurementCheckTests`. This is an exact structural reading: the exit status of the class that pins the shared rule, the preflight wiring and the reader parity.

Re-run at the planning base `64511bb3`:
- the cell's command: exit 0, stdout `0`;
- the negative control: exit 0, stdout `0`.

With the three prototypes and the changes of IMPL-1 and this card applied in the probe clone:
- the cell's command: exit 0, stdout `1`;
- the negative control: exit 0, stdout `0`;
- `VerificationDraftMeasurementCheckTests`: `Ran 3 tests`, `OK`. With `tools/round_close.py` and `tools/report_preflight.py` put back at the planning base and the tests kept, the class reads `FAILED (errors=3)`, each error an `AttributeError` naming `verification_measurement_errors`.

Planning checks, run under the published gate's interpreter in the probe clone:
- Unchanged classes read `OK`: `tests.test_measurement_corrections.DirtyRepairMeasurementTests` (`Ran 5 tests`), `MeasurementCorrectionTests` (`Ran 9 tests`), `AttemptMeasurementCorrectionReaderTests` (`Ran 1 test`), `tests.test_report_preflight.ImplementationReadinessReaderParityTests` (`Ran 2 tests`) and `tests.test_round_close.RoundCloseResumeTests.test_measurement_verification_receipt_refuses_missing_or_ambiguous_evidence`.
- `tests.test_lightweight_contract.ProseAssertionSubjectTests` reads `Ran 10 tests`, `OK` over the added tests, the reader-parity test included.
- `round_close` is imported inside the function, as `report_preflight` already does for `round_close.attempt_measurement_corrections`, so no import cycle forms. `python3 -m mypy` reads `Success: no issues found in 50 source files`.

#### What to do

1. In `tools/round_close.py`, add `verification_measurement_errors(root, text, *, artifact_path)` next to `attempt_measurement_corrections`. It reads one verification draft's attempt the way `resume_machine` reads it and asks IMPL-1's rule:
   - take the draft's Source tuple, which is the guide, the implementation report and the previous chain head; anything but three entries returns `[]`, because the source readers own that refusal;
   - a draft whose global checks are incomplete (`_verification_global_checks(...).missing`) returns `[]`, because a `GLOBAL_GATE` stop never reaches the rule, in `resume` or here;
   - read the attempt with `_attempt_report(root, implementation, guide_id=canonical_ref(guide), previous=previous head)` and its corrections with `attempt_measurement_corrections(root, guide, previous head or "none", implementation text)`; a `RoundCloseError`, `OSError` or `ValueError` here returns `[]`, because `chain_head_errors` and the implementation readers own an unreadable attempt;
   - then return `[]` or the one message of `measurement_check_violation(corrections, artifact.verifications, _measurement_corrections_checked(text), checked_dependencies(text, corrections))`, with `artifact` read by `report_preflight._guard()._artifact_from_text(artifact_path, text)`; a malformed check table returns its reader's own message as one error.
2. In `tools/report_preflight.py` `draft_errors`, in the `role == "verification"` block, extend the errors with that function whenever `root` is given. Import `round_close` inside the block. Every other role is unchanged.
3. In `tests/test_measurement_corrections.py`, add the class `VerificationDraftMeasurementCheckTests` with the prototype's two tests unchanged: their names are part of v75's record. Then add `test_preflight_and_resume_read_the_measurement_check_alike`, which reads by `ast` the calls each side makes, as `ImplementationReadinessReaderParityTests.test_preflight_names_the_resume_report_readers` does:
   - `DeliveryPhaseMachine._accept_verification` and `verification_measurement_errors` both call `measurement_check_violation`;
   - `verification_measurement_errors` and `resume_machine` with `_guide_links` both call `_attempt_report`, `attempt_measurement_corrections`, `_measurement_corrections_checked` and `checked_dependencies`;
   - `draft_errors` calls `verification_measurement_errors`.
4. Add no prose to `impl-verify/SKILL.md`, any reference or the protected payload, and no new grammar, field or artifact. The refusal names `## Repair measurement verification`, so the verifier learns of the table from the preflight it already runs before publication.

Follow the pattern in: `implementation_readiness_errors`, which already calls `round_close.attempt_measurement_corrections`, and `ImplementationReadinessReaderParityTests`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v75/fix.patch` carries this card's code in its `tools/round_close.py` and `tools/report_preflight.py` hunks and its first two tests in its `tests/test_measurement_corrections.py` hunk. It is evidence. The steps above are what the card delivers, and a writer that cannot read it follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_close`, `tests.test_report_preflight` or `tests.test_measurement_corrections` whole; run the named classes and the named test.

#### Scope
- Files: `tools/round_close.py`, `tools/report_preflight.py`, `tests/test_measurement_corrections.py`
- New files: none
- Dependencies: none

`references/review-cycle-phase-contract.py`, which `CR-01`'s Location names for the two refusals, is IMPL-1's: IMPL-1 moves both refusals into `measurement_check_violation`, which this card calls.

#### Definition of Done
- [ ] `round_close.verification_measurement_errors` exists and returns `[]` for a Source tuple that is not three entries, for incomplete global checks, and for an attempt it cannot read; otherwise it returns `[]` or exactly the one message `measurement_check_violation` returns for the attempt's admitted corrections, the draft's outcomes and its two check tables.
- [ ] `report_preflight.draft_errors` adds that function's errors for the verification role whenever `root` is given, and for no other role.
- [ ] `VerificationDraftMeasurementCheckTests` holds `test_a_verified_corrected_card_needs_the_table_a_partial_one_does_not`, `test_verification_draft_preflight_runs_the_shared_rule` and `test_preflight_and_resume_read_the_measurement_check_alike`, and reads `Ran 3 tests` and `OK`. With `tools/round_close.py` and `tools/report_preflight.py` at the planning base, the class reads `FAILED (errors=3)`, each an `AttributeError` naming `verification_measurement_errors`.
- [ ] Unchanged tests pass by name: `DirtyRepairMeasurementTests`, `AttemptMeasurementCorrectionReaderTests` and `MeasurementCorrectionTests` in `tests.test_measurement_corrections`; `ImplementationReadinessReaderParityTests`, `PreAdmissionPublicationTests` and `AttemptedCardSubsetDraftTests` in `tests.test_report_preflight`; and `tests.test_round_close.RoundCloseResumeTests.test_measurement_verification_receipt_refuses_missing_or_ambiguous_evidence`.
- [ ] This card's commit changes only its three Scope files.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, `tests.test_asystent_round14_flow` among them, whose verification-role `draft_errors` over a complete check table stays `[]`.
- [ ] Production effect: v75 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `1`, and its declared negative control prints `0`. At the planning base both print `0`. Its subject is the shipped `draft_errors`, which `round_close.py preflight --role verification` runs on every protected verifier's draft before publication.

#### Edge cases
- A draft that verifies the corrected card without the table gets one error naming `## Repair measurement verification` and the owed IV: the first prototype test and v75 `CR-01`'s reading.
- A draft that leaves the corrected card `partial` without the table gets none, as IMPL-1's rule accepts it: the first prototype test's partial assertions.
- A draft whose table names an IV the attempt never admitted gets one error: the first prototype test's foreign row.
- A draft with incomplete global checks gets none from this rule: the first prototype test's `complete=False` assertion.
- A supplement field written without backticks is read like a backticked one: the prototype fixture's implementation text names the supplement bare, as the consumer's round-3 report did.
- A draft whose attempt cannot be read gets no error from this rule, and the chain-head and implementation readers still refuse it: `PreAdmissionPublicationTests` passes unchanged.
- Not testable here, and why: whether a protected verifier, told by this refusal, writes the table before publication. That is the verifier model's behaviour; the refusal is what reaches it.

#### Test scenarios
- **Unit:** over the round-12 fixture, a draft marking `IMPL-78` `verified` with no `## Repair measurement verification` table returns exactly one error naming that section and `#IV-04`; the same draft with a checked `#IV-04` row returns `[]`. With the planning base's `tools/round_close.py`, the call raises `AttributeError`.
- **Unit:** `draft_errors` for the verification role with a root calls `verification_measurement_errors` once and returns its errors.
- **Unit:** the reader-parity test finds `measurement_check_violation` in both `_accept_verification` and `verification_measurement_errors`, and the four attempt readers in both `verification_measurement_errors` and `resume_machine` with `_guide_links`.
- **Integration:** v75 `CR-01`'s reading prints `1` and its negative control `0` at the result commit; both print `0` at the planning base.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: The Evidence-cell reader dates a mapping cell by any span equal to the report's own commit, and admits mappings beyond the guide's readings

**Source:** `docs/audits/pragmatic-review-report-v76.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** B — the staged report reader agrees with the written Evidence-cell rule
**Wave:** 1
**Reasoning tier:** economy
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 5975 tests in 2655.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `289ee6d853e51cae9cb0d9afcc175b8c5f088216`, the 16.12.9 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `64511bb3`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_report_content_contract` 624.1 s (210 tests), `tests.test_report_content_contract_2` 728.7 s (130 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tests/test_report_content_contract.py` `card_result_reading_errors` reads a card Evidence cell that quotes a mapping literal. It is stricter than the rule it enforces in two ways, and neither has a recorded failure behind it:
- it dates the cell by the first commit span the cell names (`named = named_spans[0] if named_spans else None`), while `references/review-lifecycle.md` and `start-impl/SKILL.md` only ask that the cell name the report's own commit "beside" its literal;
- it requires as many mapping literals as the guide has dict readings (`if len(mappings) != len(expected_key_sets):`), while its recorded failure, the round-23 partial dict, is a reading with keys dropped.

v76 met both on the 16.12.8 protected verifier's draft. Its `IMPL-2` cell named the production commit `740408ff…` first and the report's own `abc94fe8…` 22 characters later, and quoted three mappings for one guide reading. The staged gate refused the unedited draft, and the orchestrator published it only after two disclosed transport edits (R1). 16.12.7 paid one such edit. With this card the unedited draft reads 0 errors where it read 2 (R2), and every recorded failure the reader exists for is still refused (R6).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v76.md#CR-01` — Read how: From the repository root: `python3 -c 'import sys,hashlib;sys.path.insert(0,".");import tests.test_report_content_contract as M;b=open(sys.argv[1],"rb").read();print(hashlib.sha256(b).hexdigest()[:8],len(M.card_result_reading_errors(b.decode())))' /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/records.noindex/c24-16128-w1/launch-verify/verifier/draft.md` (an exact structural reading: the real reader's error count over the exact refused bytes, which the digest binds)

Value at emission: At `1fdad57d`: exit 0, stdout `cbe4a966 2`. With `fix.patch`: exit 0, stdout `cbe4a966 0`

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. These two leads carry the cell's command and the class that pins both shapes, so the final close runs both:

`tests/test_report_content_contract.py` — From the repository root run `python3 -c 'import sys,hashlib;sys.path.insert(0,".");import tests.test_report_content_contract as M;b=open(sys.argv[1],"rb").read();print(hashlib.sha256(b).hexdigest()[:8],len(M.card_result_reading_errors(b.decode())))' /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/records.noindex/c24-16128-w1/launch-verify/verifier/draft.md`. It is the cell's command byte for byte: the shipped reader's error count over the exact refused bytes, after their SHA-256 prefix, which binds them. It reads a file outside this repository, which `## Open at planning` keeps in place.

`tests/test_report_content_contract.py` — From the repository root run `python3 -m unittest tests.test_report_content_contract.CardResultReadingTests`. This is an exact structural reading: the exit status of the class whose two new tests pin the two admitted shapes and their still-refused controls.

Re-run at the planning base `64511bb3`:
- the cell's command: exit 0, stdout `cbe4a966 2`; `shasum -a 256` of the file reads `cbe4a966913db762b1d3decce0bb990bf0227309821e7e5671c32d0e7f068e1a`, and `git hash-object` reads `4bb5f4d225c7ae311c1dda2ac8307cc0c4fa0b40`, the blob the refused staging held;
- `CardResultReadingTests`: `Ran 11 tests`, `OK`.

With the three prototypes and this card's two tests applied in the probe clone:
- the cell's command: exit 0, stdout `cbe4a966 0`;
- `CardResultReadingTests`: `Ran 13 tests`, `OK`; `CardResultCellTerminationTests`: `Ran 4 tests`, `OK`.
- With the prototype's two lines reverted and the tests kept, the two new tests read `FAILED (failures=2)`. The first fails on `["docs/impl-guides/g.md#IMPL-1: the Evidence cell names `1645771`, which is neither this report's own result/verification commit `020a5f360f6d185d781617f5abd6639f700f828b` nor equal to it"] != []`, and the second on `['docs/impl-guides/g.md#IMPL-1: the Evidence cell carries 3 mapping output(s) for 1 complete dict reading(s) in the guide'] != []`.

Planning checks, run under the published gate's interpreter in the probe clone:
- `tests.test_lightweight_contract.ProseAssertionSubjectTests` reads `Ran 10 tests`, `OK` over the two added tests.
- `python3 -m ruff format --check` and `python3 -m ruff check` pass over `tests/test_report_content_contract.py`.
- `git grep -n "named_spans\|len(mappings)" -- tests` prints only this file's own lines, and `tools/round_close.py` `render_report` keeps its own first-span check, which renders implementation reports only.

#### What to do

1. In `card_result_reading_errors`, date a mapping cell by the first named span that equals the report's own declared commit, by the existing prefix equality, and fall back to the first named span when none does. The prototype's two lines do this: `own = [s for s in named_spans if declared and all(map(str.__eq__, s, declared))]`, then `named = (own or named_spans or [None])[0]`. Keep the no-commit refusal, the declared-commit refusal and the ancestor fail-open as they are.
2. Make the count check refuse only fewer mapping literals than the guide's dict readings (`<`). Keep the indexed key-set comparison, mapping by mapping in order, so an extra mapping placed before the guide's readings is still a key mismatch.
3. In `CardResultReadingTests`, add two tests, each declared `@gate_scope(STAGED_ARTIFACT_SCOPE)` like the class's other tests:
   - `test_a_cell_naming_its_own_commit_after_a_foreign_one_is_unflagged`: with `result_commit` set to `ROUND17_BASE_COMMIT`, a Card verification cell naming `ROUND16_REPORT_ADD_COMMIT` first and an abbreviation of `ROUND17_BASE_COMMIT` after it, with one mapping literal, reads `[]`; the same cell without the own-commit span reads one error naming `ROUND16_REPORT_ADD_COMMIT`.
   - `test_extra_mappings_after_the_guides_readings_are_unflagged`: with a temporary guide whose card has one dict reading, `{'alpha': True}`, a cell quoting that full mapping first and two more after it reads `[]`; the same cell with an extra mapping placed first reads one error that begins `mapping output 1 disagrees`.
4. Change nothing else: `render_report`'s first-span check stays (v76 Q2), and `card_result_cell_termination_errors`, `_mapping_literals`, `guide_reading_dict_key_sets` and every error text stay byte-identical. No skill, reference or payload text changes.

Follow the pattern in: `test_a_mapping_cell_stamped_with_a_different_commit_is_refused`, which uses the two real commits so the ancestor check resolves, and `test_a_partial_output_dict_cannot_stand_for_the_guides_full_key_set`, which writes a temporary guide. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v76/fix.patch` (SHA-256 `e1c40ca2f764a1d249b71d0bcb2c67fdf6a5deabcc225912c078e8e056683e3b`) carries steps 1 and 2. It is evidence. The steps above are what the card delivers, and a writer that cannot read it follows them.

This file is a staged gate reader: a defect here blocks every staged report of the round, this round's own included (`references/review-lifecycle.md` "A card can redden the reader that gates its own round"). A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_report_content_contract` whole: it took 624.1 s at the baseline. Run `CardResultReadingTests` and `CardResultCellTerminationTests` as classes.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `card_result_reading_errors` dates a mapping cell by the first span equal to the declared commit and falls back to the first span otherwise; it refuses a count only when the cell carries fewer mappings than the guide's dict readings. Its refusal texts and its ancestor fail-open are byte-identical.
- [ ] `test_a_cell_naming_its_own_commit_after_a_foreign_one_is_unflagged` and `test_extra_mappings_after_the_guides_readings_are_unflagged` exist in `CardResultReadingTests`, are declared `staged-artifact`, and pass. With the planning base's two lines, they fail on `the Evidence cell names `1645771`, which is neither this report's own result/verification commit `020a5f360f6d185d781617f5abd6639f700f828b` nor equal to it` and on `the Evidence cell carries 3 mapping output(s) for 1 complete dict reading(s) in the guide`. Each test's control still refuses with this card: the foreign-only cell names `1645771`, and the reordered cell's error begins `mapping output 1 disagrees`.
- [ ] Unchanged tests pass by name: the 11 existing tests of `CardResultReadingTests` and the 4 of `CardResultCellTerminationTests`; `CardResultReadingTests` as a class reads `Ran 13 tests` and `OK`.
- [ ] This card's commit changes only `tests/test_report_content_contract.py`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`, `CardResultReadingBindingTests.test_every_post_rule_report_stamps_its_own_copied_readings` and `CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit` among them. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, `tests.test_round_close.RoundCloseReportTests` among them, whose `render_report` first-span check is unchanged.
- [ ] Production effect: v76 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `cbe4a966 0`. At the planning base it prints `cbe4a966 2`. Its subject is the shipped reader over the 16.12.8 protected verifier's unedited draft, whose SHA-256 prefix the line prints.

#### Edge cases
- A cell that names a foreign commit before the report's own commit is not refused: the first new test and v76 `CR-01`'s reading.
- A cell that names only foreign commits is still refused, naming the first of them: the first new test's control and `test_a_mapping_cell_stamped_with_a_different_commit_is_refused`.
- A cell that quotes a mapping and names no commit is still refused: `test_an_unstamped_mapping_cell_is_refused_naming_the_card`.
- A cell whose mappings follow the guide's readings with extra mappings after them is not refused: the second new test.
- An extra mapping placed before the guide's readings is still a key mismatch: the second new test's control.
- A partial dict is still refused: `test_the_round_23_dict_comprehension_requires_all_five_output_keys`.
- Not testable here, and why: whether a later protected verifier's unedited cell passes the staged gate. That needs a later verification's draft; the reading runs the real reader over the one recorded refused draft.

#### Test scenarios
- **Unit:** a Card verification cell naming `1645771` then an abbreviation of `020a5f36…`, with result commit `020a5f36…` and one mapping, returns `[]`; with the planning base's lines it returns one error naming `1645771`.
- **Unit:** with a guide card whose one dict reading prints `{'alpha': True}`, a cell quoting that mapping and two more after it returns `[]`; with the planning base's lines it returns the count error `carries 3 mapping output(s) for 1 complete dict reading(s)`.
- **Integration:** v76 `CR-01`'s reading over the recorded draft prints `cbe4a966 0` at the result commit and `cbe4a966 2` at the planning base.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: Closing reports of one verification head replay in root order, whatever order they were committed in

**Source:** `docs/audits/pragmatic-review-report-v77.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — resume's verification and closing-outcome rules, one owner of `tools/round_close.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5975 tests in 2655.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `289ee6d853e51cae9cb0d9afcc175b8c5f088216`, the 16.12.9 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `64511bb3`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_close_outcome_resume` 185.5 s (43 tests), `tests.test_round_close_effect_branch` 334.6 s (23 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/round_close.py` `_replay_outcome_group` enforces root order twice. It matches each named closing report to `root_pending[0]` by its `Source report`, and the loop-local `previous_commit = added` also requires each report to be committed after the one replayed before it. When the commit order differs from the root order, no argument order satisfies both: `--outcome v71 --outcome v72` gets `report precedes its observation or prior outcome`, and the reverse gets `closing source, head, mode or findings differ` (v77 R2). Commit order between sibling closing reports of one head carries no information: they measure disjoint findings at one commit, a root's `EFF`s drain only after every root, and owner freshness is a set union.

v77 met this on the 16.12.8 cycle. Its coordinator committed the v72 closing outcome (`28d436ff`) before the v71 one (`83187366`), and `resume` has had no legal replay since. The workaround rerun cost one more protected `/outcome-review` launch (R9).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v77.md#CR-01` — Read how: From the repository root, with `H` a `git clone --shared` of this repository detached at `83187366`: `python3 tools/round_close.py resume --root "$H" --guide docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md --verification docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045-verify-report-20261110-1830.md --ledger "$H/docs/cycle-state/review-cycle-delivery-20261109-2045-ledger-20261109-2149.md" --outcome docs/audits/outcome-review-pragmatic-review-report-v71-20261110-2003.md --outcome docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2003.md` (exact structural reading: exit status, the last stderr line, and the JSON key `cycle_complete`)

Value at emission: At `1fdad57d`: exit 1, `round close blocked: resume/outcome: report precedes its observation or prior outcome`. With `fix.patch`: exit 0, `"cycle_complete": true`, `replayed_outcomes` = the v71 then the v72 `-2003` report

The cell's own line leads with prose and needs a clone the cell names `H`, so `close-round --final` would record it as a manual row and run nothing. These two leads carry the cell's reading with its clone made and removed inside the command, and the test that pins this card's case, so the final close runs both:

`tools/round_close.py` — From the repository root run `python3 -c "import json,os,shutil,subprocess,sys;h=os.path.abspath('.v77-hist-83187366');subprocess.run(['git','clone','--quiet','--shared','--no-checkout','.',h]);subprocess.run(['git','-C',h,'checkout','--quiet','--detach','83187366']);g='docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md';r=subprocess.run([sys.executable,'tools/round_close.py','resume','--root',h,'--guide',g,'--verification',g[:-3]+'-verify-report-20261110-1830.md','--ledger',h+'/docs/cycle-state/review-cycle-delivery-20261109-2045-ledger-20261109-2149.md','--outcome','docs/audits/outcome-review-pragmatic-review-report-v71-20261110-2003.md','--outcome','docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2003.md'],capture_output=True,text=True);shutil.rmtree(h,ignore_errors=True);print(r.returncode,json.loads(r.stdout)['cycle_complete'] if r.returncode==0 else (r.stderr.strip().splitlines() or ['(no stderr)'])[-1])"`. It makes the cell's `H`, a `git clone --shared` of this repository detached at `83187366`, as `.v77-hist-83187366` under the working directory, runs the cell's `resume` against it with the toolkit under measurement, removes the clone, and prints the exit status followed by `cycle_complete` when `resume` exits 0 or by the last stderr line otherwise. This is an exact structural reading of the cell's exit status, last stderr line and `cycle_complete` key.

`tests/test_round_close_outcome_resume.py` — From the repository root run `python3 -m unittest tests.test_round_close_outcome_resume.ClosingOutcomeCommitOrderTests.test_outcomes_committed_out_of_root_order_replay_in_root_order`. This is an exact structural reading: the exit status of the test.

Re-run at the planning base `64511bb3`:
- the cell's command, with `H` the planning clone `hist-83187366`: exit 1, last stderr line `round close blocked: resume/outcome: report precedes its observation or prior outcome`;
- the first lead, under `/bin/sh -c` in the staged-gate clone: `1 round close blocked: resume/outcome: report precedes its observation or prior outcome`, with no clone left behind.

With the three prototypes applied in the probe clone:
- the cell's command: exit 0, `"cycle_complete": true`, `replayed_outcomes` the v71 then the v72 `-2003` report;
- the first lead: `0 True`, with no clone left behind;
- `ClosingOutcomeCommitOrderTests`, with this card's added test: `Ran 3 tests`, `OK`. With the loop-local `previous_commit = added` put back, its three tests fail, each on `(1, 'round close blocked: resume/outcome: report precedes its observation or prior outcome\n') != (0, '')`.

Planning checks, run under the published gate's interpreter in the probe clone:
- `tests.test_round_close_effect_branch.EffectBranchResumeTests.test_effect_outcome_cannot_precede_actual_verification_or_observation` reads `OK`, so a report committed before its verification or observation still refuses with the same message.
- `tests.test_round_close_outcome_resume.OutcomeResumeTests.test_already_committed_achieved_root_cannot_be_omitted` and `tests.test_terminal_effect_branch.TerminalEffectBranchTests.test_missing_seventh_original_outcome_cannot_become_success` read `OK`.
- The context-budget one-liner, in its list form, prints `[]` for `tools/round_close.py` and `tests/test_round_close_outcome_resume.py`.

#### What to do

1. In `_replay_outcome_group`, delete the loop-local `previous_commit = added`. Each named closing report is then checked against `observation_commit` and against the `history.previous_commit` the group started with, the scoped outcome or recovery replayed before it.
2. Keep `history.previous_commit = added`, which the next group reads, and keep the `added == earlier` and `merge-base` checks, the positional root-order match through `begin_next_outcome` and the `Source report` comparison, and the "no queued root or effect source is left" refusal byte-identical. `--outcome v72 --outcome v71` still refuses, as `references/prototype-delivery-phase-machine.md` says the outcomes come in root order.
3. In `tests/test_round_close_outcome_resume.py`, add the class `ClosingOutcomeCommitOrderTests` on `OutcomeResumeFixture(…, with_closing=False)`, with the prototype's `test_outcomes_committed_out_of_root_order_replay_in_root_order` unchanged: its name is part of v77's record. Then add `test_outcomes_committed_together_replay_in_root_order`: both closing outcomes first written in one commit replay with exit 0 and `cycle_complete` true, and the reversed argument list (`outcomes=[fixture.second_outcome, fixture.outcome]`) exits 1 with `round close blocked: resume/outcome: closing source, head, mode or findings differ`.
4. Change no documentation. The phase-machine reference already states the root order the argument list keeps.

Follow the pattern in: `OutcomeResumeTests`, whose fixture writes, commits and runs `cli`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v77/fix.patch` (SHA-256 `bad119ff8773620057e1cd29b379604134e2a90c558c3718a9884c7fb55a2ed5`) carries step 1 as its one-line deletion and the first test in its `tests/test_round_close_outcome_resume.py` hunk. Its other hunks are IMPL-5's. It is evidence. The steps above are what the card delivers, and a writer that cannot read it follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_close_outcome_resume` whole; run `ClosingOutcomeCommitOrderTests` as a class and the named neighbouring tests by name.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `_replay_outcome_group` holds no loop-local `previous_commit = added`. Every named closing report is checked against `observation_commit` and the `history.previous_commit` the group started with, `history.previous_commit = added` stays, and every refusal text is byte-identical.
- [ ] `ClosingOutcomeCommitOrderTests` exists with `test_outcomes_committed_out_of_root_order_replay_in_root_order` and `test_outcomes_committed_together_replay_in_root_order`, both passing. With the loop-local line put back, both fail on `(1, 'round close blocked: resume/outcome: report precedes its observation or prior outcome\n') != (0, '')`.
- [ ] The reversed argument list over the together-committed reports still exits 1 with `round close blocked: resume/outcome: closing source, head, mode or findings differ`, inside the second new test.
- [ ] Unchanged tests pass by name: `tests.test_round_close_effect_branch.EffectBranchResumeTests.test_effect_outcome_cannot_precede_actual_verification_or_observation`, and in `tests.test_round_close_outcome_resume` the classes `OutcomeResumeTests` (13 tests), `CycleScopedReconcileTests` (7), `ClosingOutcomeOwnerReplayTests` (4), `LandedRowClosingOutcomeTests` (1), `InlineLandedReReadTests` (2) and `ScopedOutcomeReplayTests` (6).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: this card's first reading lead, run from the toolkit repository root at the round's result commit, prints `0 True`. At the planning base it prints `1 round close blocked: resume/outcome: report precedes its observation or prior outcome`. v77 `CR-01`'s own command, with `H` a clone at `83187366`, exits 0 with `"cycle_complete": true` and `replayed_outcomes` the v71 then the v72 `-2003` report. Its subject is the shipped `resume` over the committed tree at the moment both 16.12.8 closing outcomes existed out of root order and no rerun did.

#### Edge cases
- Two closing reports of one head committed in the reverse of root order replay in root order: the first new test and the reading lead.
- Two closing reports first written in one commit replay: the second new test, which the planning base refuses on `added == earlier`.
- The argument list must still give root order: the second new test's reversed list is refused.
- A closing report committed before its observation, or before the scoped outcome replayed before its group, still refuses: `test_effect_outcome_cannot_precede_actual_verification_or_observation` passes unchanged.
- A root still consumes exactly one report: the "no queued root" refusal is byte-identical, and IMPL-5's test names three reports for two roots.
- Not testable here, and why: whether a coordinator still launches closing outcomes in parallel. That is the coordinator's choice, which this card makes safe and no test runs.

#### Test scenarios
- **Unit:** over the outcome fixture, the second root's closing outcome committed before the first root's replays with `--outcome first --outcome second` and exits 0 with `cycle_complete` true; with the planning base's `tools/round_close.py` it exits 1 with `report precedes its observation or prior outcome`.
- **Unit:** both closing outcomes written in one commit replay with exit 0; `--outcome second --outcome first` exits 1 with `closing source, head, mode or findings differ`.
- **Integration:** the reading lead over a clone at `83187366` prints `0 True` at the result commit and `1 round close blocked: resume/outcome: report precedes its observation or prior outcome` at the planning base.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-5

### IMPL-5: An unnamed second closing report of a named root may stay out of the replay when it emits no finding

**Source:** `docs/audits/pragmatic-review-report-v77.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — resume's verification and closing-outcome rules, one owner of `tools/round_close.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5975 tests in 2655.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `289ee6d853e51cae9cb0d9afcc175b8c5f088216`, the 16.12.9 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `64511bb3`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_close_outcome_resume` 185.5 s (43 tests), `tests.test_terminal_effect_branch` 476.2 s (9 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`_replay_outcome_group` refuses `committed closing report omitted from explicit replay` for every committed closing report of a pending root that the argument list does not name. Omission loses something in two cases only: the root has no other named report, so it would stay queued, or the omitted report emits an `EFF`, a non-achieved reading that would vanish. In every other case the refusal is a dead end, because a root consumes exactly one report: two committed achieved reports of one root can never all be named, and never be partly omitted.

v77 met this on the 16.12.8 cycle. Its coordinator's workaround, a v72 rerun committed in root order (`f4b70c63`), left three committed closing reports for two roots, and every argument list is refused (v77 R1). All three are immutable, `achieved`, and emit nothing (R4). G-212 closes that cycle by `resume`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v77.md#CR-02` — Read how: From the repository root: `python3 tools/round_close.py resume --root . --guide docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md --verification docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045-verify-report-20261110-1830.md --ledger "$PWD/docs/cycle-state/review-cycle-delivery-20261109-2045-ledger-20261109-2149.md" --outcome docs/audits/outcome-review-pragmatic-review-report-v71-20261110-2003.md --outcome docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2003.md` (exact structural reading: exit status, the last stderr line, and the JSON key `cycle_complete`)

Value at emission: At `1fdad57d`: exit 1, `round close blocked: resume/outcome: committed closing report omitted from explicit replay: docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2020.md`. With `fix.patch`: exit 0, `"cycle_complete": true`

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. These two leads carry the cell's reading and the test that pins this card's case, so the final close runs both:

`tools/round_close.py` — From the repository root run `python3 -c "import json,os,subprocess,sys;g='docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md';r=subprocess.run([sys.executable,'tools/round_close.py','resume','--root','.','--guide',g,'--verification',g[:-3]+'-verify-report-20261110-1830.md','--ledger',os.path.abspath('docs/cycle-state/review-cycle-delivery-20261109-2045-ledger-20261109-2149.md'),'--outcome','docs/audits/outcome-review-pragmatic-review-report-v71-20261110-2003.md','--outcome','docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2003.md'],capture_output=True,text=True);print(r.returncode,json.loads(r.stdout)['cycle_complete'] if r.returncode==0 else (r.stderr.strip().splitlines() or ['(no stderr)'])[-1])"`. It runs the cell's `resume` over this repository's own tree with its ledger path made absolute, and prints the exit status followed by `cycle_complete` when `resume` exits 0 or by the last stderr line otherwise. This is an exact structural reading of the cell's exit status, last stderr line and `cycle_complete` key.

`tests/test_round_close_outcome_resume.py` — From the repository root run `python3 -m unittest tests.test_round_close_outcome_resume.ClosingOutcomeCommitOrderTests.test_an_omitted_rerun_of_a_named_root_must_emit_no_effect`. This is an exact structural reading: the exit status of the test.

Re-run at the planning base `64511bb3`:
- the cell's command: exit 1, last stderr line `round close blocked: resume/outcome: committed closing report omitted from explicit replay: docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2020.md`;
- the first lead, under `/bin/sh -c` in the staged-gate clone: `1 round close blocked: resume/outcome: committed closing report omitted from explicit replay: docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2020.md`.

With the three prototypes applied in the probe clone:
- the cell's command: exit 0, `"cycle_complete": true`, `next_action` `cycle complete: clean verification chain and achieved closing outcomes; no terminal is owed (an attestation runs only on operator request)`;
- the first lead: `0 True`;
- the prototype's test reads `OK`. With IMPL-4's line deletion alone, it fails on `committed closing report omitted from explicit replay` (v77 R7 run 3), and with IMPL-4's line put back as well, it fails on `report precedes its observation or prior outcome`, because its three reports are committed together.

Planning checks, run under the published gate's interpreter in the probe clone:
- `OutcomeResumeTests.test_already_committed_achieved_root_cannot_be_omitted` and `TerminalEffectBranchTests.test_missing_seventh_original_outcome_cannot_become_success` read `OK`: an unnamed root is still refused by the same message.
- v77 R5 recorded the other argument lists over this tree with the prototype: `v71-2003, v72-2020` exits 0 with `cycle_complete` true, `v72-2003, v71-2003` exits 1 with `closing source, head, mode or findings differ`, and all three reports exit 1 with `no queued root or effect source is left for …v72-20261110-2020.md; omit it from --outcome`.

#### What to do

1. In `_replay_outcome_group`, move `guard = report_preflight._guard()` above the omission loop, and read each committed closing report's canonical `Source report` once.
2. Condition the omission refusal: it fires only when the unnamed report's `Source report` is a pending root or effect source, as now, and either no named report among this head's committed closing reports has that same source, or the unnamed report emits a finding (`guard._artifact_from_text(path, text)[0].findings` is not empty).
3. Leave the refusal's text, the scoped-report and recovery omission refusals, the positional match and the "no queued root" refusal byte-identical.
4. In `ClosingOutcomeCommitOrderTests`, add the prototype's `test_an_omitted_rerun_of_a_named_root_must_emit_no_effect` unchanged: an unnamed achieved rerun of a named root replays to `cycle_complete` true, and an unnamed rerun of a named root that emits `EFF-01` is still refused by name.

Follow the pattern in: the existing omission loop and `test_already_committed_achieved_root_cannot_be_omitted`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v77/fix.patch` carries step 1 to 3 in its first `tools/round_close.py` hunk and the test in its `tests/test_round_close_outcome_resume.py` hunk. It is evidence. The steps above are what the card delivers, and a writer that cannot read it follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_close_outcome_resume` or `tests.test_terminal_effect_branch` whole; run the named class and the named tests.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The omission refusal fires only for an unnamed report whose pending source has no named report at this head, or that emits a finding. Its text and the scoped-report, recovery and "no queued root" refusals are byte-identical.
- [ ] `test_an_omitted_rerun_of_a_named_root_must_emit_no_effect` exists in `ClosingOutcomeCommitOrderTests` and passes. With IMPL-4's deletion alone it fails on `committed closing report omitted from explicit replay`. `ClosingOutcomeCommitOrderTests` as a class reads `Ran 3 tests` and `OK`.
- [ ] Unchanged tests pass by name: `tests.test_round_close_outcome_resume.OutcomeResumeTests.test_already_committed_achieved_root_cannot_be_omitted`, `tests.test_terminal_effect_branch.TerminalEffectBranchTests.test_missing_seventh_original_outcome_cannot_become_success` and `tests.test_round_close_outcome_resume.ScopedOutcomeReplayTests`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, the `tests.test_round_close_outcome_recovery*` modules among them, whose recovery omission refusals are unchanged.
- [ ] Production effect: this card's first reading lead, run from the toolkit repository root at the round's result commit, prints `0 True`. At the planning base it prints `1 round close blocked: resume/outcome: committed closing report omitted from explicit replay: docs/audits/outcome-review-pragmatic-review-report-v72-20261110-2020.md`. v77 `CR-02`'s own command exits 0 with `"cycle_complete": true`. Its subject is the shipped `resume` of the 16.12.8 cycle over this repository's own tree, the run G-212 closes that cycle by.

#### Edge cases
- An unnamed achieved rerun of a named root stays out of the replay: the prototype test's first half and v77 `CR-02`'s reading.
- An unnamed rerun of a named root that emits an `EFF` is still refused by name: the prototype test's second half.
- An unnamed report of a root that no named report measures is still refused: `test_already_committed_achieved_root_cannot_be_omitted` passes unchanged.
- A missing original outcome still cannot become success: `test_missing_seventh_original_outcome_cannot_become_success` passes unchanged.
- Naming both reports of one root is still refused, because a root consumes one report: v77 R5 p4 over this tree reads `no queued root or effect source is left for …v72-20261110-2020.md; omit it from --outcome`.
- Not testable here, and why: the coordinator's `evidence_retention close` of run `c24-16128-20261109` after the release. It is the coordinator's act on its evidence root, which the reading's `cycle_complete` admits.

#### Test scenarios
- **Unit:** over the outcome fixture with three closing reports in one commit, two roots named and the second root's achieved rerun unnamed, `resume` exits 0 with `cycle_complete` true; with IMPL-4 alone it exits 1 with `committed closing report omitted from explicit replay`.
- **Unit:** an unnamed rerun of the first root that emits `EFF-01` exits 1 with `committed closing report omitted from explicit replay: docs/audits/outcome-review-source-20260101-1210.md`.
- **Integration:** the reading lead over this repository's tree prints `0 True` at the result commit and the omission refusal for `…v72-20261110-2020.md` at the planning base.

#### Dependencies
- Blocked by: IMPL-4
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One measurement-check rule that resume and verification draft preflight both call | IMPL-1 | `references/review-cycle-phase-contract.py` `measurement_check_violation` | IMPL-1, IMPL-2 |

IMPL-1 creates the rule before IMPL-2 calls it, in the same agent; the execution plan below runs them in that order.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and both agents in it are delegated. Agents 1 and 2 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Agent 1 is `standard` and Agent 2 is `economy`. The launch call carries a per-agent model and effort, so the two tiers share the wave, and each agent's integrator and fix stages run at its own tier. Agent 1 runs its four cards in the order IMPL-1, IMPL-2, IMPL-4, IMPL-5. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership and dependency — IMPL-2, IMPL-4 and IMPL-5 all edit `tools/round_close.py`, IMPL-2 calls the function IMPL-1 creates and IMPL-5's test needs IMPL-4's deletion, so the four share Agent 1 in that order; IMPL-3's one file is disjoint, so Agent 2 runs beside Agent 1 in wave 1
- **Agent 1 — Workstream A: resume's verification and closing-outcome rules, one owner of `tools/round_close.py`** — IMPL-1, IMPL-2, IMPL-4, IMPL-5 — files: `references/review-cycle-phase-contract.py`, `references/measurement-corrections.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`, `tools/round_close.py`, `tools/report_preflight.py`, `tests/test_measurement_corrections.py`, `tests/test_round_close_outcome_resume.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: the staged report reader agrees with the written Evidence-cell rule** — IMPL-3 — files: `tests/test_report_content_contract.py` — complexity: S — reasoning: economy

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 5 | M | standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- IMPL-1: `tests.test_review_cycle_phase_contract.DirtyMeasurementRepairTests`, `tests.test_reader_dependencies.VerifiedOwnerTransitionTests` and `tests.test_historical_reader_corrections.HistoricalReaderTransitionTests` as classes, and v75 `CR-02`'s reading. Then `wc -c references/measurement-corrections.md references/prototype-delivery-phase-machine.md`, `python3 tools/context_budget_rerecord.py check --root .`, and ruff over `references/review-cycle-phase-contract.py` and `tests/test_review_cycle_phase_contract.py`. Never `tests.test_review_cycle_phase_contract` whole.
- IMPL-2: `tests.test_measurement_corrections.VerificationDraftMeasurementCheckTests`, `DirtyRepairMeasurementTests`, `AttemptMeasurementCorrectionReaderTests` and `MeasurementCorrectionTests` as classes; `tests.test_report_preflight.ImplementationReadinessReaderParityTests`, `PreAdmissionPublicationTests` and `AttemptedCardSubsetDraftTests` as classes; `tests.test_round_close.RoundCloseResumeTests.test_measurement_verification_receipt_refuses_missing_or_ambiguous_evidence` by name; v75 `CR-01`'s reading and its negative control. Then ruff over `tools/round_close.py`, `tools/report_preflight.py` and `tests/test_measurement_corrections.py`, and `python3 -m mypy`.
- IMPL-3: `tests.test_report_content_contract.CardResultReadingTests` and `CardResultCellTerminationTests` as classes, v76 `CR-01`'s reading, then ruff over `tests/test_report_content_contract.py`. Never `tests.test_report_content_contract` whole.
- IMPL-4: `tests.test_round_close_outcome_resume.ClosingOutcomeCommitOrderTests` as a class, `tests.test_round_close_effect_branch.EffectBranchResumeTests.test_effect_outcome_cannot_precede_actual_verification_or_observation` by name, `OutcomeResumeTests` as a class, and this card's reading lead. Then ruff over `tools/round_close.py` and `tests/test_round_close_outcome_resume.py`.
- IMPL-5: `ClosingOutcomeCommitOrderTests` as a class, `OutcomeResumeTests.test_already_committed_achieved_root_cannot_be_omitted` and `tests.test_terminal_effect_branch.TerminalEffectBranchTests.test_missing_seventh_original_outcome_cannot_become_success` by name, `ScopedOutcomeReplayTests` as a class, and this card's reading lead. Then ruff over both files.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111`, whose `records.noindex` exists at planning.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code` (`## Open at planning` names the refusal under another session).
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete`.
- Wave 1. The delegated run `c25-161210-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5` and closed by `close-round 1 c25-161210-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`.
- Consumer readings. After the writers are integrated, the integration owner runs IMPL-1's two consumer readings from a clean clone of the round's final integration commit, the `observe` in a throwaway clone under this package's evidence root, and records both in the implementation report.
- Context re-record. None is owed, because relation 3 derived no moved value: with every card's planned bytes applied, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. After the writers are integrated, the integration owner runs that command once. If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by CLAUDE.md's two-pass route, each pass its own commit: `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD that carries the reference edits writes the interim outputs, which are committed. A second `apply --advance-provenance` then advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/asystent-frozen-9118d6c0` (the frozen Asystent clone at `9118d6c`) and with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs each card's reading leads in its clean clone: the cell's command and `DirtyMeasurementRepairTests` for IMPL-1; the cell's command, its negative control and `VerificationDraftMeasurementCheckTests` for IMPL-2; the cell's command and `CardResultReadingTests` for IMPL-3; and the reading lead and the named test for IMPL-4 and IMPL-5. Each source cell's own line leads with prose and is recorded as a manual row beside its leads.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`. Its draft preflight now carries IMPL-2's check, and its Evidence cells meet IMPL-3's reader, so no transport edit is expected.
- Release step. Under G-162 and G-214 the coordinator releases 16.12.10 after all five cards are verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- The 16.12.8 close. After the release, the coordinator runs IMPL-5's `resume` for that cycle and `evidence_retention close` of run `c24-16128-20261109` (G-212), and prunes nothing in c24 before this package's closing outcomes are committed (`## Open at planning`).
- Closing outcomes, one at a time in root order, at the closing verification-chain head:
  - The owner of `docs/audits/pragmatic-review-report-v75.md` re-runs `CR-01`'s and `CR-02`'s readings. Beside `CR-02`'s verdict, it records the exit status and the four named fields of IMPL-1's consumer `resume` at the closing head (BC-3).
  - The owner of `docs/audits/pragmatic-review-report-v76.md` re-runs `CR-01`'s reading, which reads the recorded draft in c24.
  - The owner of `docs/audits/pragmatic-review-report-v77.md` re-runs `CR-01`'s and `CR-02`'s readings. Beside the verdicts, it records the lines IMPL-4's and IMPL-5's reading leads print at the closing head (BC-5, BC-6).

## Handoff
- Source: `docs/audits/pragmatic-review-report-v75.md`, `docs/audits/pragmatic-review-report-v76.md`, `docs/audits/pragmatic-review-report-v77.md`
- Scope: `docs/audits/pragmatic-review-report-v75.md#CR-01`, `docs/audits/pragmatic-review-report-v75.md#CR-02`, `docs/audits/pragmatic-review-report-v76.md#CR-01`, `docs/audits/pragmatic-review-report-v77.md#CR-01`, `docs/audits/pragmatic-review-report-v77.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `64511bb3691f169979518fe2ec5eb6c55adac4dc`, where every planning reading ran. Its staged gate and plan admission ran there too
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838.md`
