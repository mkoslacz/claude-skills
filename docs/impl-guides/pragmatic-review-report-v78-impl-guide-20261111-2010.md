# Implementation guide — 16.12.11: prepare asks declare's budget-scope question before it reserves, an abandons relaunch reads a refused prepare's absent run and the planned-conflict refusal names it, and close-round reads its integration boundary without importing the test package (pragmatic reviews v78 and v79)

**Toolkit version:** 16.12.10
**Source:** `docs/audits/pragmatic-review-report-v78.md`, `docs/audits/pragmatic-review-report-v79.md`
**Generated:** 2026-11-11 20:45 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261111-2010.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.11 delivery. It covers two sources, in this root order:
- `docs/audits/pragmatic-review-report-v78.md`: `CR-01` (❌ crit.), `CR-02` (❌ crit.) and `CR-03` (💡 low);
- `docs/audits/pragmatic-review-report-v79.md`: `CR-01` (❌ crit.).

`docs/audits/operator-decisions-20261111-2006-guide-me-and-16-12-11-scope.md#G-220` sets the scope: one 16.12.11 guide over v78 and v79, with v78 `CR-01`, `CR-02`, `CR-03` and v79 `CR-01` admitted into it through `/add-to-cycle`, delivered, verified and released under G-162 and G-175. G-217 approves v78 `CR-02` as proposed, with one sentence in `references/execution-cost-controls.md` naming the native-Codex limit and no Codex rollout reading. G-218 keeps `_initial_target_iv_feedback` unchanged. G-219 puts v79 into the same release. The register is committed at `c2debf87`, the planning base.

The package stamp `2010` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote this guide on 2026-11-11 from 20:15 CET.

The severity filter is `low`, the floor the coordinator set for this package. All four findings clear it, and each gets one card:
- IMPL-1 plans v78 `CR-01`;
- IMPL-2 plans v78 `CR-02`;
- IMPL-3 plans v78 `CR-03`;
- IMPL-4 plans v79 `CR-01`.

`python3 references/finding_guard.py open --root .` at the planning base lists 60 refs of 1,747 findings. The four findings of the two sources are four of them, each `unplanned` with `no guide`. None of the other 56 is a recurrence of a carded subject. Each of the 56 rows was read from its own report, with its expected-effects row, and matched case-insensitively against each subject's keywords:
- for v78 `CR-01`, `reservation`, `reserve `, `budget scope`, `budget-scope`, `writer_budget_scope`, `feedback differs`, `planned or repair`, `orphan`, `--verification`, `declare refus`, `refused prepare` and `prepare commit`;
- for v78 `CR-02`, `abandon`, `prepared run`, `stays spent`, `relaunch`, `_launch_evidence`, `_unspent_reservation`, `_discard_refused_run`, `absent run` and `run directory`;
- for v78 `CR-03`, `repeated planned work` and `explicit repair cycle`;
- for v79 `CR-01`, `git shim`, `plumbrule-suite-git`, `context_rerecord_targets`, `context_budget_rerecord`, `host-gate lock`, `host gate lock`, `host lock`, `plumbrule_host_gate_lock`, `gate-reuse`, `gate reuse`, `executable git`, `integration_boundary`, `tests/__init__`, `in-process`, `xcode` and `/usr/bin/git`.

Over the 56 rows the scan matched 5, all on v78 `CR-01`'s keywords, and none is on a carded subject:
- `reserve ` matched `docs/audits/latest-changes-review-20260816-2146.md#LCR-15`, the managed probe worktree's free-space reserve;
- `reservation` matched `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02`, an SSH-validation spelling count, and `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10`, the probe runner's evidence on its signal path;
- `orphan` matched `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14`, an orphan probe temporary file, and `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19`, an orphan template effects row.

Before it became a card, each subject's lineage was walked through the finding rows in `docs/audits/` and `docs/impl-guides/` that name its mechanism, open or closed, and through `git log -S` on its refusal or reader text under `tools/`. No subject has an attempted cycle, so the convergence gate does not fire. No prior cycle was a paperwork cycle, because each one changed `tools/` or `tests/`, so the paperwork gate does not fire either:
- v78 `CR-01`, declare's budget-scope check asked only after prepare's reservation commit. `git log -S"feedback differs from the admitted attempt"` and `git log -S"card writers require planned or repair scope"` each name one commit, `ee103dad` (2026-09-26), a direct commit with no finding row: not attempted. `docs/audits/pragmatic-review-report-v5.md#CR-04` moved the reservation commit before the wave base; it was carded as `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md#IMPL-25` and closed `verified`, a converged cycle that never named the budget-scope check. `_discard_refused_run` arrived in `67a37463` (2026-10-09), a fix pass on `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md#IMPL-10`, whose sources (`OP-12`, `OP-13`, `OP-16` of `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md`) are native writer worktrees, transcripts and their reclaim; that card recorded `partial` and then `verified`: converged, and it never named the budget-scope check. Attempted cycles: 0.
- v78 `CR-02`, the `abandons` route refusing a run that a refused prepare removed. `git log -S"is not a prepared run directory"` names `fce3884b` (2026-10-09), the commit of `…-impl-guide-20261009-1137.md#IMPL-16`, which planned `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-25` and closed `verified`: converged, and it named no absent run. `docs/audits/pragmatic-review-report-v65.md#CR-01` widened `_unspent_reservation` to re-prepare a run that still exists; it was carded as `docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015.md#IMPL-1` and closed `verified`: converged. Attempted cycles: 0.
- v78 `CR-03`, the planned-conflict refusal naming only the paid route. `git log -S"repeated planned work must be an explicit repair cycle"` names `ee103dad`, `9fda6a3a` and `fce3884b` (the same `IMPL-16`) and `e6256d8b` (`docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-19`), which added or moved the raise and never changed what it names: not attempted. Attempted cycles: 0.
- v79 `CR-01`, close-round's own process importing the `tests` package. `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-36` measured the same class through the in-process integration lane; it was carded as `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-12` (`5e7fb370`) and closed `verified`: converged, and that door is gone. The 2026-11-03 occurrence is prose in a Global checks cell of `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-verify-report-20261103-1920.md`, whose `## Findings` emits no row: not attempted. `git log -S"def context_rerecord_targets"` names `31a76ebe` (2026-09-08, round 16 `I3`), which derived the boundary from the tool's declaration and named no environment effect. Attempted cycles: 0.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are listed in `## Triage notes`. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in a production effect:
- IMPL-1's is v78 `CR-01`'s own reading, the consumer's step-3 `prepare` run by the shipped toolkit: exit 2 naming `--verification` and the 1335 verification, with HEAD left at `1dd4f266`, where the planning base commits a reservation and exits through `WAVE_DRIVER_DECLARE`.
- IMPL-2's is v78 `CR-02`'s own reading, the consumer's `abandons` relaunch of the orphaned `attempt6-wave2`: exit 0 with one cycle-0 planned row and one abandonment row in a new reservation commit, where the planning base exits 2 with `… is not a prepared run directory`.
- IMPL-3's is v78 `CR-03`'s own reading: the consumer's new planned dispatch without `abandons` is refused naming `attempt6-wave2` as the reservation it may abandon, where the planning base names only the repair cycle.
- IMPL-4's is v79 `CR-01`'s own reading, the door half of the reviewer's reproduction: door `mismatches` `[]` and the gate child's lock equal to the configured scratch lock, where the planning base reads two git mismatches and a private suite lock.

The three v78 readings run against the consumer's repository, which this planner's brief forbids touching, so the integration owner runs them (`## Open at planning`). IMPL-4's reading runs in the final close's clean clone.

Each card's new tests that revert-check the fix fail against the planning base, so reverting any card's fix turns named tests red.

Planning base and evidence:
- The planning base is `c2debf87cc05642aac1004c4f498a43a2e94f61f`, the G-217 to G-220 register commit. Every planning reading of this guide ran there, in clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/plan/`. `clone` is the staged-gate clone, left in place. `probe`, a second clone of the same base, holds in its working tree the state the cards' planning readings ran against: both prototypes plus every change this guide makes to them (`git diff --numstat` there reads 7 files, +403/−47, and the diff's SHA-256 is `9007329670b46f1c38b6089f1c024e63e4eb7d564090cdff3340ecc59a088ed3`). They are planning evidence, not deliverables, and every reading they gave is recorded in the card that owns it, with its command, so a verifier re-runs it. The toolkit read `16.12.10` from `version.txt`, and that is the version recorded above.
- The reviewers' trees match the planning base where the cards read them. v78 measured at `919ad8b1`, and v79 at `b61bfd60`. `git diff --quiet 919ad8b1 c2debf87 -- tools tests references` exits 0, and so does the same command from `b61bfd60`. Since `919ad8b1` only lifecycle Markdown, the 16.12.10 release files (`CHANGELOG.md`, `CLAUDE.md`, `version.txt`), the two reviews and the register were added.
- The two prototypes are evidence for planning, not deliverables. `git apply --check` exits 0 for each at the planning base, and v79 applies on top of v78:
  - `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111/v78/fix.patch`, SHA-256 `c379aaa595f421b91b555a8c8128b971a18e13f1d6b805739955b7d853acb97f`: `references/execution-cost-controls.md` +4/−1, `tests/test_inner_redispatch.py` +77/−0, `tests/test_round_evidence.py` +23/−0, `tests/test_wave_driver.py` +32/−1, `tools/inner_redispatch.py` +89/−7, `tools/round_evidence.py` +44/−28, `tools/wave_driver.py` +11/−0; its `test.log` has SHA-256 `06fe264390a9c3e450180974996f427c84aa3494a3c54a1b964ba5676da9cbbb`;
  - `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/v79/fix.patch`, SHA-256 `8c74a72d15b8726af997b409c8102d0708144006680c9aba0448efd5681a39dc`: `tests/test_round_evidence.py` +56/−0, `tools/round_evidence.py` +25/−10; its `test.log` has SHA-256 `a4729a9345e79b305180fe8efb15e00cfaff42896e7432c5d2dc90feeab95d81`.
  The cards keep each prototype's code form and tests and add what `## Triage notes` lists.
- The consumer evidence is the v78 reviewer's, retained beside its patch and read here as data: `repro-A-before.txt` (SHA-256 `93e69f918fe6a49e7a2f93c73ff5bbf1fa0210c09b77bb8346d4ea9bd37985a7`), `repro-A-after.txt` (`4db2d024b604b801a8352e71c990e04a78eb90bea6d7388cc265a99fc50b4ed6`), `repro-A-after-verification.txt` (`ff236c44d9689edd188255ee59082a90886f3c1e33ab5974ceb384311bea5457`), `repro-B-before.txt` (`558778e0cb5911e66c91715daedf4780739d25898d523a2bca8a5eeb977e43d9`), `repro-B-after.txt` (`d8543c7f678f02e23803b5fb86353852a57dc69f51148d6e26faa7062e9e2fa9`), `repro-D-before.txt` (`45f6ab51f01125416846884f6977a6ef951caa90ce6205de028c453305548933`) and `repro-D-after.txt` (`c5ecb10c546858e102ede6a506e2c0b263987defeda0ebac93df07d3c463f453`), produced by its `repro.sh` (`3cdeace3b9abdafa57e532b72e68f057214f77db31b89dd1f2649bef4279f7a9`). v79's reproduction script is `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/v79/scripts/repro.sh` (`975f529a75f178067ae574340990b700dab0dd71cb0d5fe848df31126e56816a`), which runs `close_like.py` (`e5fd7ecbb3d0fd6db11f22289a872a201fcdb598212587de3e2097c78e0570bb`) and `reprobe.py` (`8fb43b6f84ecdfdfc0436a3ac7f5762e278c26b81ee657838424fafc88e8aa0e`) beside it.
- The whole-tree baseline is the 16.12.10 release gate, `Ran 5987 tests in 3365.0s across 124 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `69486ad8fbe215d510cd92b339bacdae2bf3a9ef`, as the coordinator's brief records it. `~/.local/state/plumbrule/gate-timings.jsonl` holds 124 module rows at that commit, 5,987 tests in all, none exiting non-zero.
  - From `69486ad8` to the planning base no path under `tests/`, `tools/` or `references/` and no `SKILL.md` changed. The later commits are the 16.12.10 release (`CHANGELOG.md`, `CLAUDE.md`, `version.txt`) and lifecycle Markdown.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured 69486ad8fbe215d510cd92b339bacdae2bf3a9ef --head c2debf87cc05642aac1004c4f498a43a2e94f61f` exits 1 with `"reusable": false` and 8 changed gate inputs. So no run is reused at the planning base. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261111-2006-guide-me-and-16-12-11-scope.md#G-220`: one 16.12.11 guide over v78 and v79, with `/add-to-cycle` admission of v78 `CR-01`, `CR-02`, `CR-03` and v79 `CR-01`, delivered, verified and released under G-162 and G-175; the consumer stays on its scratch toolkit until 16.12.11 is installed. It rests on Mateusz's answer of 2026-11-11, "D1-A, D2-A, D3-A (Recommended)".
- `…-guide-me-and-16-12-11-scope.md#G-217`: v78 `CR-02` as proposed, accepting its bound that the absent-run reading cannot see a native Codex launch, with one sentence in `references/execution-cost-controls.md` naming that limit and no Codex rollout reading.
- `…-guide-me-and-16-12-11-scope.md#G-218`: no change to `_initial_target_iv_feedback`; the v78 refusal hints name `--verification` and `abandons`.
- `…-guide-me-and-16-12-11-scope.md#G-219`: v79 is delivered in the same release as v78.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

The sources' operator questions, and what answers each:
- v78 Q1 is G-217 and Q2 is G-218. v78 Q3 asks how the consumer releases its orphan. That is the consumer's act on its own repository, on its scratch toolkit until 16.12.11 installs (G-220), and this guide changes nothing in the consumer.
- v79 Q1 was not answered by the operator. It offers a literal three-path tuple as an alternative to the source's proposal. This guide cards the proposal, the live derivation, which owes no mandatory-path edit; the literal would owe `references/review-lifecycle.md` an edit and a two-pass context re-record.
- v79 Q2 is informational: whether another session's gate overlapped the c25 `w1b` full gate, which ran outside the host lock, was not measured. No card reads it, and `## Open at planning` keeps the release note from stating more than that gate's record shows.

Choices the sources left to the planner, taken here and not operator decisions:
- **IMPL-1's hint names only a string feedback.** The prototype appends `; a verification feedback launches with --verification <feedback>` whenever the feedback is not `initial`, so a request that names no feedback would be told `--verification None`. A request without a feedback is no verification feedback, so IMPL-1 appends the hint only for a string other than `initial`, and `WriterBudgetScopeTests` carries one added assertion for the bare request.
- **IMPL-2's reference text is one sentence.** The prototype adds two. `CR-02`'s own proposal says "One sentence goes into `references/execution-cost-controls.md`", and G-217 approves "one sentence … naming the limit". IMPL-2's sentence carries the prototype's content, the absent-run reading and the native-Codex limit, as one sentence.
- **IMPL-2 adds a symlink control.** `CR-02` keeps a present run's reading unchanged, and the prototype keeps a symlink off the new route with `not run.is_symlink()`. No test pinned that: with the condition dropped in the probe clone, a dangling link under an existing records root was admitted as an absent run. `test_a_dangling_run_link_stays_on_the_present_run_reading` pins it.
- **IMPL-3 adds one test.** The prototype adds none, because the existing tests match the refusal's prefix by regex, so a revert of the appended text would redden nothing. `test_a_repeated_planned_request_names_its_free_relaunch_route` compares the whole text.
- **IMPL-1 owns its reader and its placement together.** `CR-01` deletes `declare`'s inline block and asks the same reader from `prepare`; one card delivers both, so the reader never exists with one caller.
- **Tiers.** All four cards are `standard`. IMPL-1 changes which requests `prepare` admits before it commits, and IMPL-2 when a spent reservation may be relaunched for free; both are budget admission. IMPL-3 and IMPL-4 alone would meet `economy`: one code file and one test file each, a text or mechanism the source states exactly, and revert-checked tests. Each shares a file and an agent with a `standard` card, and one agent carries one tier, so each keeps `standard` and no agent carries a mixed bundle. Under X-10 `economy` and `standard` both run on Codex Luna at its strongest accepted effort, so that choice changes no launch. None is `high`: no card repeats one that recorded `failed` or `partial`, `writer_budget_scope` is the existing predicate moved into one function its two callers share, and no card rewrites a contract across modules. ❌ severity selects no tier. Each agent's integrator and fix stages run at its tier (`workflow_codex.stages`).
- **Two agents in one wave.** IMPL-1 and IMPL-4 both edit `tools/round_evidence.py` and `tests/test_round_evidence.py`, in different hunks: `declare` and the new `writer_budget_scope`, against `context_rerecord_targets`. They share Agent 1, in the order IMPL-1, IMPL-4. IMPL-2 and IMPL-3 both edit `admit` in `tools/inner_redispatch.py` and add to `tests/test_inner_redispatch.py`. They share Agent 2, in the order IMPL-2, IMPL-3. The two agents' files are disjoint, so both run in wave 1.
- **The four wave relations, derived for every pair.**
  - No card records a byte count, payload size or headroom figure over a path another card rewrites.
  - No card extends an artifact a sibling creates this round, and no card creates a lifecycle artifact. IMPL-1 and IMPL-4 each add their own class to `tests/test_round_evidence.py`, and IMPL-2 and IMPL-3 their own tests to `tests/test_inner_redispatch.py`; each pair shares an agent by file ownership already.
  - No card's edit moves a value recorded elsewhere. The context-budget one-liner, in its list form, prints `[]` for each of the seven Scope files. With every card's planned bytes applied in the probe clone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` prints exactly the planning base's output (`diff` exits 0). Under `tests/` at the planning base, no test asserts the bytes a card changes: `git grep` finds neither "cost evidence, not a second ledger", "is not a prepared run directory" nor either budget-scope refusal text there, and the planned-conflict text is matched only by prefix regexes and by `cycle_identity_error`'s own exact test, whose site no card changes. The three test modules that read `references/execution-cost-controls.md` assert other sections of it. No test pins the size or digest of a Scope file, and `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` keys only committed guides.
  - No card's subject exists only after another card's removal. IMPL-1 deletes `declare`'s inline block and IMPL-4 the in-process import; neither card reads what the other removes.
- **Cross-agent reach, measured.** Agent 2's `test_the_wave_driver_relaunches_a_run_under_any_records_root` drives Agent 1's `prepare`, and Agent 1's `prepare` reaches Agent 2's `admit`. With both prototypes and this guide's changes applied in the probe clone, every test the cards name reads `OK`.
- **No two cards' claims conflict.** IMPL-1's tests call `writer_budget_scope` and `prepare`, IMPL-2's and IMPL-3's call `admit`, and IMPL-4's call `integration_boundary` and `context_rerecord_targets` in a fresh process. IMPL-4's first test requires that importing `tools.round_evidence` imports no `tests.*` module; IMPL-1 adds no module-level import, and the probe reads `OK`.
- **`references/review-lifecycle.md` is not edited.** Its integration-boundary paragraph stays true where it says the third source derives from the tool's own `OUTPUTS` declaration. Its clause "an unimportable tool widens nothing — it refuses" describes the import IMPL-4 removes; `## Open at planning` leaves its wording to the release step, because the file is on four families' mandatory paths.

Source assumptions carried into the cards:
- IMPL-1, IMPL-2, IMPL-3: the consumer's capture directory `M` keeps `decisions-ws6.json`, `budget-ws6-w2.json` and `budget-ws6-w2b.json`, and its records root `…/mweb-c1/wave-driver/` holds no run whose calls carry `attempt6-wave2`. Copies of the budget requests the reviewer used are beside the prototype: `…/v78/budget-w2.json` (SHA-256 `c70d3b47ae24003b959d05c5937ad379430e03da1c6650cfe7329e3575819c1b`), `budget-w2b.json` (`ec5109da08ebb25f7b1c83afad0e35f423fee051046454f2651b2a8c369f824c`) and `budget-w2n.json` (`d9a323d6177c51cdc28ba3c17a125615413e82562bab47c012c3b0e15a99818a`). There is no copy of `decisions-ws6.json`.
- IMPL-2: no Claude Workflow transcript written since the `attempt6-wave2` reservation launched a brief whose run is gone. That is host state (`## Open at planning`).

## Open at planning

- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. If a commit changes any file a card owns before the wave is prepared, the writer starts from the then-current HEAD and re-runs its card's Reading before editing.
- The parent cycle plan `docs/impl-guides/review-cycle-delivery-20261111-2010.md` and this package's live ledger are the coordinator's, written after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. This planning run's environment carries that same session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the two agents natively at their tiers. The plan below is otherwise unchanged.
- If an integrator stage commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits that workstream's bytes through `--commit-index` and records it as a deviation.
- The v78 readings run against the consumer. Their `C` is a `git clone --shared` of `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102`, and their `M` is `/Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1`. This planner's brief forbids touching that tree, so this planner ran none of the three; the values this guide records for the planning base are the reviewer's retained outputs, whose digests are above. Each reading commits a reservation into its own `C`, so each needs its own fresh clone, and none writes the consumer's repository.
- v78 `CR-02`'s reading also reads host state: the records root its `abandons` names (`…/mweb-c1/wave-driver/`) and every Claude Workflow transcript written since the reservation's commit. A run launched since then and removed later turns that reading into a refusal. At planning, 30 Workflow transcripts written since 2026-11-11 00:00 read a wave-writer or delegated-stage brief. The 17 whose brief lies outside the consumer's tree all still have their run, under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111/records.noindex` (6) and `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/spacz_web_corp-mobile-api-20261109/mr2/round-1/prepared` and `round-2/prepared` (11); this planner did not read the 13 inside the consumer's tree. This delivery's own runs will add to them. Run no `evidence_retention.py prune --apply` or `sweep --apply` over those roots, or over this package's records root, before v78's closing outcome is committed.
- v79's reading writes only under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/v79/repro-outcome-plain` and `…/repro-outcome-door`, and sets `PLUMBRULE_HOST_GATE_LOCK` to a scratch file there, never the host lock. Two runs of it share those directories, so it runs serially: in the final close, then in v79's closing outcome. This planner ran it four times, the cell and IMPL-4's first lead each at the planning base and in the probe clone. Each run replaces the previous one's output, and the last, the first lead in the probe clone, left the `[] True` state those directories hold now.
- `references/review-lifecycle.md`'s integration-boundary paragraph says "an unimportable tool widens nothing — it refuses". After IMPL-4 the tool is parsed, not imported, and an unreadable declaration widens nothing. No card changes that file: it is on the mandatory path of four context-budget families, and v79 Q1's live derivation was chosen to need no mandatory-path edit. The release step, or a later review, decides whether to reword it.
- Three modules of the whole-tree gate ran between 762 s and 1,058 s at the baseline (`tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`), against the 1,800 s module bound. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host, and records the timeout beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.11) and `CHANGELOG.md` change at the release step, after all four cards are verified and `CLAUDE.md`'s readers run (G-162, G-220). The release note states no condition of the c25 `w1b` full gate beyond what its record shows (v79 Q2).
- This round's own `close-round --final` has no earlier collection, so it runs no `operator-acts` step, and its full-gate record is no reading of v79's effect either way. v79's reading is.
- The closing outcomes are committed one at a time, in root order: v78, then v79.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of the two sources. For v78: `_discard_refused_run`, `_unspent_reservation`'s HEAD-only reuse, `_initial_target_iv_feedback`'s condition and `_launch_evidence`'s present-run reading. For v79: `tests/__init__.py`'s git shim and `isolate_host_gate_lock`, the executable identity, `tools/concurrent_test_run.py` `_gate_scope_module`'s PATH save and restore, and the boundary's live derivation itself, which IMPL-4 keeps while it changes how the declaration is read;
- every dropped additive recommendation of the two: a durable refused-prepare marker, a Codex rollout reading, a `gate-run` refusal of a shim-led `PATH` and an explicit `env=` on every step child;
- the first-pass sentences of `inner_redispatch.EXECUTION_BUDGET_ERROR_SUFFIX` and `references/execution-cost-controls.md` (v78 brief answer 3, G-218);
- the consumer's release of its orphan (v78 Q3) and its scratch toolkit (G-220), both the consumer's own.

So no card of this guide changes these files: `tools/context_budget_rerecord.py`, `tools/concurrent_test_run.py`, `tools/codex_wave.py`, `tests/__init__.py`, `references/review-lifecycle.md`, any `SKILL.md`, `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v78.md#CR-01` | `tools/wave_driver.py` `prepare` (`wave_driver.py prepare`), which calls the new `round_evidence.writer_budget_scope` before `_unspent_reservation` and before the reservation commit `inner_redispatch.admit(...)["commit"]`; `tools/round_evidence.py` `declare`, which `prepare` runs as `round_evidence.py declare` after the commit and which calls the same reader. IMPL-1, Agent 1 | v78 `CR-01` reading and IMPL-1's two reading leads | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v78.md#CR-02` | `tools/inner_redispatch.py` `admit`'s `abandons` branch, which `wave_driver.py prepare` reaches through `admit(reserve=False)` and the reserving `admit`, and `inner_redispatch.py --reserve` reaches directly. It hands `_launch_evidence` the reservation's commit time, and `_refused_prepare_evidence` reads the records root and the Claude Workflow transcripts. IMPL-2, Agent 2 | v78 `CR-02` reading and IMPL-2's two reading leads | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v78.md#CR-03` | The same `admit`'s planned-conflict raise, reached by every planned request whose writer batch overlaps a live planned reservation. IMPL-3, Agent 2 | v78 `CR-03` reading and IMPL-3's reading lead | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v79.md#CR-01` | `tools/round_evidence.py` `context_rerecord_targets`, which `integration_boundary` calls from `generate_round`, in close-round's own process through `wave_driver.collect_operator_acts` and in `tools/codex_wave.py`'s own process. The `gate-run` child that close-round starts next inherits that process's `PATH` and `PLUMBRULE_HOST_GATE_LOCK`. IMPL-4, Agent 1 | v79 `CR-01` reading and IMPL-4's two reading leads | Orchestrator integration owner |

Every leg of the four findings is code, from the request or the process to the reader that refuses or records. Three legs are not code:
- the consumer re-running its own steps after the release, with `--verification` and with `abandons` (IMPL-1, IMPL-2, IMPL-3), which is the consumer's act;
- a native Codex launch whose run was deleted by hand (IMPL-2), the bound G-217 accepted;
- a later repair round's close-round recording its gate (IMPL-4), which is a later round's act.

Each card's Edge cases names its own.

## Cards

### IMPL-1: `prepare` asks declare's budget-scope question through one reader before it commits a reservation

**Source:** `docs/audits/pragmatic-review-report-v78.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — prepare's reservation order and close-round's integration boundary, one owner of `tools/round_evidence.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5987 tests in 3365.0s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69486ad8fbe215d510cd92b339bacdae2bf3a9ef`, the 16.12.10 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `c2debf87`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_evidence` 442.6 s (223 tests), `tests.test_wave_driver` 355.2 s (176 tests), `tests.test_round_close` 457.4 s (179 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/wave_driver.py` `prepare` asks `inner_redispatch.admit(reserve=False)` before it reserves, then commits the reservation through `inner_redispatch.admit(...)["commit"]`. The budget-scope rule that `tools/round_evidence.py` `declare` enforces is asked only inside `declare`, which `prepare` runs after that commit: the request's feedback must equal `--verification` or `initial`, or be an EFF replan guide's first-pass source, and its kind must be `planned` or `repair`. So a request that `admit` accepts and `declare` refuses always leaves a committed reservation behind, and `_discard_refused_run` then removes the run that request prepared.

v78 met this on a consumer. Agent 1's step-3 `prepare`, with a verification feedback and no `--verification`, committed reservation `b3112f83` and exited 2 through `WAVE_DRIVER_DECLARE`. The reviewer reproduced it on a clone at `1dd4f266`: a new reservation commit `bccc27c1`, rc 2, no run. The same holds for `kind: hunt`. With this card the request is refused before any commit, naming `--verification` and the feedback, and HEAD stays where it was (`repro-A-after.txt`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v78.md#CR-01` — Read how: From the toolkit root, with `C` a `git clone --shared` of `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102` detached at `1dd4f266` and `M=/Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1`: `T=$PWD; mkdir -p "$C.records"; cd "$C" && python3 "$T/tools/wave_driver.py" prepare docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261111-1415.md 1 $(git rev-parse HEAD) --cards IMPL-01 --root . --records-root "$C.records" --run-id ws6-w2 --decisions "$M/decisions-ws6.json" --execution-budget "$M/budget-ws6-w2.json"; echo "rc=$? head=$(git rev-parse --short HEAD)"`

Value at emission: `rc=2`. stderr `wave driver: WAVE_DRIVER_DECLARE: round_evidence.py declare exited 1: round evidence blocked: INNER_REDISPATCH: feedback differs from the admitted attempt`. `head` moved from `1dd4f266` to a new reservation commit (`bccc27c1` in this run, subject `docs: reserve planned dispatch attempt6-wave2 for wave 1 of …-impl-guide-20261111-1415.md`). With `fix.patch`: `rc=2`, stderr `wave driver: INNER_REDISPATCH: feedback differs from the admitted attempt; a verification feedback launches with --verification docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330-verify-report-20261111-1335.md`, and `head=1dd4f266`

The cell's own line leads with prose, so `close-round --final` records it as a manual row and runs nothing. Its `C` and `M` are the consumer's clone and capture directory, which the integration owner supplies (`## Execution plan`). These two leads carry the tests that pin this card's reader and its placement, so the final close runs both:

`tests/test_round_evidence.py` — From the repository root run `python3 -m unittest tests.test_round_evidence.WriterBudgetScopeTests`. This is an exact structural reading: the exit status of the class whose test pins the shared reader's refusal, its `--verification` hint, and the hint's absence for a request that names no feedback.

`tests/test_wave_driver.py` — From the repository root run `python3 -m unittest tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_a_budget_scope_declare_refuses_leaves_no_reservation_commit`. This is an exact structural reading: the exit status of the test that pins a budget-scope refusal leaving HEAD and the records root as they were.

Re-run at the planning base `c2debf87`:
- the cell's command: not run by this planner, because its `C` and `M` sit under `/Users/botmateusz/workspaces/szallas-apps-master`, which this planner's brief forbids touching. The reviewer's retained outputs read: `repro-A-before.txt`, rc 2, the `WAVE_DRIVER_DECLARE` stderr, HEAD `1dd4f266` moved to `bccc27c1`; `repro-A-after.txt`, rc 2, the `--verification` stderr, HEAD unchanged at `1dd4f266`; `repro-A-after-verification.txt`, the same request with `--verification` exits 0 and reserves `e75280eb`. The toolkit tree they ran against equals the planning base's under `tools/`, `tests/` and `references/`;
- the two leads, with this card's tests and the planning base's `tools/`: `WriterBudgetScopeTests` reads `FAILED (errors=1)`, `AttributeError: module 'tools.round_evidence' has no attribute 'writer_budget_scope'`; the `prepare` test reads `FAILED (failures=1)`, because the refusal arrives as `WAVE_DRIVER_DECLARE: round_evidence.py declare exited 1: round evidence blocked: INNER_REDISPATCH: card writers require planned or repair scope` and HEAD is a new reservation commit.

With both prototypes and this guide's changes applied in the probe clone:
- both leads: `Ran 1 test`, `OK`;
- `tests.test_wave_driver.WriterTestScopeAdmissionTests.test_selective_repair_generates_only_the_admitted_writer`, whose budget this card corrects, reads `OK`, as it does at the planning base.

Planning checks, run under the published gate's interpreter in the probe clone, one test or class at a time, each `OK`:
- the whole-tree reader classes the 16.12.10 close tripped on: `tests.test_round_evidence.ReceiptRoleCensusTests` (`Ran 6 tests`) and `tests.test_round_close.MechanicalReportDraftTests` (`Ran 12 tests`);
- in `tests.test_wave_driver`: `NativeWriterWorktreeProvisioningTests.test_a_refused_prepare_leaves_no_worktree_or_run_directory_behind` and `test_a_never_launched_repair_run_is_re_prepared_with_fresh_model_evidence`, `CloseRunsTheOrderedStepsTests.test_a_repair_wave_close_collects_the_subset_its_prepare_declared` and `DecisionsSlotTests.test_measurement_repair_supplement_is_card_scoped_and_digest_bound`;
- `tests.test_wave_driver_routes.WaveDriverRouteTests.test_target_iv_replan_initial_feedback_resolves_only_with_unspent_verification`;
- in `tests.test_inner_redispatch.InnerRedispatchTests`: `test_declare_requires_context_and_does_not_accept_writer_as_hunt`, `test_declare_takes_an_eff_replan_guides_source_as_first_pass_feedback`, `test_native_prepare_refuses_before_creating_run_directory`, `test_standalone_native_prepare_declares_without_an_execution_record` and `test_the_wave_driver_relaunches_a_run_under_any_records_root`;
- `tests.test_codex_native_flow.NativeFlowTests.test_multicard_repair_preserves_exact_scope_and_feedback_through_collection` and `test_native_retry_prepares_declares_and_binds_the_calibrated_pair`, `tests.test_codex_wave.CodexWaveTests.test_known_reader_refusal_precedes_catalogue_worktree_and_worker`, and `tests.test_round_close.LedgerInitTests.test_a_fresh_package_reaches_its_first_admitted_writer`;
- `python3 -m ruff format --check` and `python3 -m ruff check` over the six changed Python files, and `python3 -m mypy`: `Success: no issues found in 50 source files`.

#### What to do

1. In `tools/round_evidence.py`, add `writer_budget_scope(root, guide, identity, request, verification)` beside `declare`, and move `declare`'s inline budget-scope block into it unchanged:
   - a request that is not a mapping returns;
   - a feedback other than `verification or "initial"`, unless it is an EFF replan guide's first-pass source (`inner_redispatch.eff_replan_feedback`), refuses `INNER_REDISPATCH: feedback differs from the admitted attempt`;
   - a kind outside `planned` and `repair` refuses `INNER_REDISPATCH: card writers require planned or repair scope`.
   One addition: when `verification` is `None` and the feedback is a string other than `initial`, the first refusal appends `; a verification feedback launches with --verification <feedback>`. Its docstring says that `prepare` asks it before the reservation commit and `declare` asks it again.
2. In `declare`, replace the inline block with one call, `writer_budget_scope(root, guide, identity, budget_request, verification)`, in the same place, so the base read and `reserved_at` below it are unchanged.
3. In `tools/wave_driver.py` `prepare`, call `round_evidence.writer_budget_scope(root.resolve(), guide_path, inner_redispatch.read_guide_identity(guide_path), execution_budget, verification)` immediately before `_unspent_reservation`, with the `verification` that `prepare` passes on to `declare`, after `_initial_target_iv_feedback` has resolved it. Raise its `RoundEvidenceError` as a `WaveDriverError` with the same message.
4. Tests:
   - in `tests/test_round_evidence.py`, add `WriterBudgetScopeTests` with the prototype's `test_a_verification_feedback_without_its_verification_names_the_flag`, plus one assertion in it: the request `{"kind": "planned"}` with no verification is refused with exactly `INNER_REDISPATCH: feedback differs from the admitted attempt`, without the hint;
   - in `tests/test_wave_driver.py`, add the prototype's `test_a_budget_scope_declare_refuses_leaves_no_reservation_commit` to `NativeWriterWorktreeProvisioningTests` unchanged; its name is part of v78's record;
   - in `WriterTestScopeAdmissionTests.test_selective_repair_generates_only_the_admitted_writer`, correct the budget's feedback to the verification the test names, and patch `inner_redispatch.admit`, as the prototype does: the real `declare` refuses the fixture's `initial` feedback beside `--verification`.
5. Leave `_unspent_reservation`, `_discard_refused_run`, the reservation commit, `_initial_target_iv_feedback` (G-218) and `inner_redispatch.EXECUTION_BUDGET_ERROR_SUFFIX` byte-identical. Add no module-level import to `tools/round_evidence.py` for this card.

Follow the pattern in: `declare`'s own block, which this card moves, and `round_evidence.repair_dispatch_context`, which `prepare` already calls before it reserves. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111/v78/fix.patch` (SHA-256 `c379aaa595f421b91b555a8c8128b971a18e13f1d6b805739955b7d853acb97f`) carries steps 1 to 4 in its `tools/round_evidence.py`, `tools/wave_driver.py`, `tests/test_round_evidence.py` and `tests/test_wave_driver.py` hunks. It is evidence. The steps above are what the card delivers: step 1's string condition and step 4's added assertion differ from it, and a writer that cannot read it follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_evidence`, `tests.test_wave_driver` or `tests.test_round_close` whole; run the named classes and tests.

#### Scope
- Files: `tools/round_evidence.py`, `tools/wave_driver.py`, `tests/test_round_evidence.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `round_evidence.writer_budget_scope` exists and refuses exactly as `declare`'s inline block did, with the `--verification <feedback>` hint appended only when `verification` is `None` and the feedback is a string other than `initial`. Each of the two refusal texts occurs once in `tools/round_evidence.py`, inside `writer_budget_scope`, and `declare` calls it.
- [ ] `prepare` calls `writer_budget_scope` before `_unspent_reservation` and before `inner_redispatch.admit(...)["commit"]`, so a budget-scope refusal leaves HEAD, the ledger and the records root as they were.
- [ ] `WriterBudgetScopeTests.test_a_verification_feedback_without_its_verification_names_the_flag` and `NativeWriterWorktreeProvisioningTests.test_a_budget_scope_declare_refuses_leaves_no_reservation_commit` exist and pass. With the planning base's `tools/`, the first errors on `AttributeError: module 'tools.round_evidence' has no attribute 'writer_budget_scope'`, and the second fails because the refusal arrives through `WAVE_DRIVER_DECLARE` and HEAD moved to a new reservation commit.
- [ ] `WriterTestScopeAdmissionTests.test_selective_repair_generates_only_the_admitted_writer` passes with its budget's feedback equal to the verification it names.
- [ ] Unchanged tests pass by name: the fourteen tests this card's planning checks name in `tests.test_wave_driver`, `tests.test_wave_driver_routes`, `tests.test_inner_redispatch`, `tests.test_codex_native_flow`, `tests.test_codex_wave` and `tests.test_round_close`, and the whole-tree reader classes `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests) and `tests.test_round_close.MechanicalReportDraftTests` (12 tests).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: the integration owner runs v78 `CR-01`'s own Read how from a clean clone of the round's result commit as the toolkit root, with `C` a fresh `git clone --shared` of the consumer worktree the cell names, detached at `1dd4f266`, and `M` the cell's capture directory. It prints `rc=2` and `head=1dd4f266`, and its stderr is exactly `wave driver: INNER_REDISPATCH: feedback differs from the admitted attempt; a verification feedback launches with --verification docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330-verify-report-20261111-1335.md`. At the planning base the same reading prints `rc=2`, stderr `wave driver: WAVE_DRIVER_DECLARE: round_evidence.py declare exited 1: round evidence blocked: INNER_REDISPATCH: feedback differs from the admitted attempt`, and a `head` that is a new reservation commit (`repro-A-before.txt`). The implementation report records the exit status, the stderr line and the head.

#### Edge cases
- A verification feedback without `--verification` is refused before any commit, and the refusal names `--verification` with that feedback: the first new test and v78 `CR-01`'s reading.
- A `hunt` request is refused before any commit with `INNER_REDISPATCH: card writers require planned or repair scope`, and no run directory is created: the second new test.
- A request that names no feedback is refused without the hint: the first new test's added assertion.
- The same request with `--verification` naming its feedback passes the reader: the first new test's last assertion, and `repro-A-after-verification.txt` records that `prepare` exiting 0 on the consumer.
- An EFF replan guide's first pass, fed by its closing-outcome source, still passes: `test_declare_takes_an_eff_replan_guides_source_as_first_pass_feedback` passes unchanged.
- A target-IV replan's first pass with `initial` is resolved to its verification before the reader runs: `test_target_iv_replan_initial_feedback_resolves_only_with_unspent_verification` passes unchanged.
- A `prepare` that `declare` refuses for any other reason still leaves its reservation commit, and a retry from the same base starts at that commit: `test_a_refused_prepare_leaves_no_worktree_or_run_directory_behind` passes unchanged. IMPL-2 is the release route for such a reservation.
- Not testable here, and why: whether the consumer's coordinator, told by the hint, re-runs its step with `--verification`. That is the consumer's act.

#### Test scenarios
- **Unit:** `writer_budget_scope` with request `{"feedback": "docs/impl-guides/guide-verify-report-20261111-1335.md", "kind": "planned"}` and no verification raises `INNER_REDISPATCH: feedback differs from the admitted attempt; a verification feedback launches with --verification docs/impl-guides/guide-verify-report-20261111-1335.md`; with that verification it returns `None`; `{"kind": "planned"}` raises the refusal without the hint. With the planning base's module, the call raises `AttributeError`.
- **Integration:** `prepare` with `kind: hunt` and `cycle: 1` raises `WaveDriverError` with `INNER_REDISPATCH: card writers require planned or repair scope`, HEAD is the base, and `<records>/run-hunt` does not exist; with the planning base's `tools/` the refusal comes through `WAVE_DRIVER_DECLARE` and HEAD is a new reservation commit.
- **Integration:** v78 `CR-01`'s reading at the result commit prints `rc=2` and `head=1dd4f266` with the `--verification` stderr.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: An `abandons` relaunch whose named run a refused `prepare` removed is read from the records root and the Workflow transcripts, not refused outright

**Source:** `docs/audits/pragmatic-review-report-v78.md#CR-02`
**Severity/Priority:** ❌ crit.
**Workstream:** B — the planned-reservation relaunch, one owner of `tools/inner_redispatch.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5987 tests in 3365.0s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69486ad8fbe215d510cd92b339bacdae2bf3a9ef`, the 16.12.10 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `c2debf87`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_inner_redispatch` 156.3 s (72 tests), `tests.test_wave_driver` 355.2 s (176 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/inner_redispatch.py` `admit` releases a live `planned` reservation at no cost when the request's `abandons` names it and its run holds no launch evidence (`_launch_evidence`, `fce3884b`). Its first refusal, `{run} is not a prepared run directory`, fires whenever that run does not exist. A `prepare` refused after its reservation commit always removes its fresh run (`tools/wave_driver.py` `_discard_refused_run`), so the one free release route is closed in exactly the case where the toolkit knows best that nothing launched. `_unspent_reservation`'s retry at the reservation commit is the only other release, and any later commit ends it.

v78 met this on a consumer. At `072a8edb` the consumer's `abandons` relaunch of `attempt6-wave2` exits 2 with `attempt6-wave2 stays spent: …/ws6-w2 is not a prepared run directory`. Without `abandons`, any new dispatch for Agent 1 is refused as repeated planned work, so the remaining routes spend the attempt's one internal repair cycle or need an operator budget amendment. G-217 approves v78 `CR-02` as proposed and accepts its bound: a native Codex launch writes no Workflow transcript, so the absent-run reading cannot see one.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v78.md#CR-02` — Read how: From the toolkit root, with `C` and `M` as for CR-01 but `C` detached at `072a8edb`: `T=$PWD; mkdir -p "$C.records"; cd "$C" && python3 "$T/tools/wave_driver.py" prepare docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261111-1415.md 1 $(git rev-parse HEAD) --cards IMPL-01 --root . --records-root "$C.records" --run-id ws6-w2b --decisions "$M/decisions-ws6.json" --execution-budget "$M/budget-ws6-w2b.json" --verification docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330-verify-report-20261111-1335.md; echo "rc=$? head=$(git rev-parse --short HEAD)"`

Value at emission: `rc=2`. stderr `wave driver: INNER_REDISPATCH: attempt6-wave2 stays spent: /Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1/wave-driver/ws6-w2 is not a prepared run directory`. `head=072a8edb`. With `fix.patch`: `rc=0`. `head` is a new commit (`22400c40` in this run) that adds the planned cost row for cycle 0, `Agent 1`, `attempt6-wave2b`, plus the `## Planned dispatch abandonments` row naming `attempt6-wave2`, relaunch `attempt6-wave2b` and run `…/ws6-w2`. The run's `launch-input.json` names base `22400c40`, cards `IMPL-01` and the 1335 verification. Nothing launched

The cell's own line leads with prose, so `close-round --final` records it as a manual row and runs nothing. Its `C` and `M` are the consumer's clone and capture directory, which the integration owner supplies. These two leads carry the tests that pin the absent-run route, its kept refusals and its symlink control, so the final close runs both:

`tests/test_inner_redispatch.py` — From the repository root run `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_a_refused_prepares_absent_run_relaunches_without_spending_a_repair_cycle tests.test_inner_redispatch.InnerRedispatchTests.test_an_absent_run_stays_spent_while_any_launch_could_be_its_own`. This is an exact structural reading: the exit status of the two tests that pin the absent-run relaunch at `used 0` and its four kept refusals.

`tests/test_inner_redispatch.py` — From the repository root run `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_a_dangling_run_link_stays_on_the_present_run_reading`. This is an exact structural reading: the exit status of the control that keeps a dangling symlink on the present-run reading.

Re-run at the planning base `c2debf87`:
- the cell's command: not run by this planner, for the reason IMPL-1 gives. The reviewer's retained outputs read: `repro-B-before.txt`, rc 2, `attempt6-wave2 stays spent: …/ws6-w2 is not a prepared run directory`, HEAD `072a8edb`; `repro-B-after.txt`, rc 0, the new reservation commit `22400c40`, and the run's `launch-input.json`;
- the first lead, with this card's tests and the planning base's `tools/`: `test_a_refused_prepares_absent_run_relaunches_without_spending_a_repair_cycle` reads `FAILED (errors=1)` on `INNER_REDISPATCH: batch-1 stays spent: …/records.noindex/run-refused is not a prepared run directory`, and `test_an_absent_run_stays_spent_while_any_launch_could_be_its_own` reads `FAILED (failures=4)`, each case's expected reason unmatched by `… is not a prepared run directory`;
- the second lead reads `OK` at the planning base too: a dangling link is refused there as every absent run is.

With both prototypes and this guide's changes applied in the probe clone:
- the first lead's two tests each read `Ran 1 test`, `OK`, and the second lead reads `OK`;
- with `and not run.is_symlink()` removed from the probe's absent-run condition in `_launch_evidence`, the second lead reads `FAILED (failures=1)`, `AssertionError: InnerRedispatchError not raised`.

Planning checks, run under the published gate's interpreter in the probe clone, one test or class at a time, each `OK`:
- in `tests.test_inner_redispatch.InnerRedispatchTests`: `test_an_unlaunched_planned_reservation_relaunches_without_spending_a_repair_cycle`, `test_a_launched_planned_reservation_cannot_be_relaunched_for_free`, `test_a_relaunch_names_its_live_unlaunched_reservation_exactly`, `test_hand_typed_abandonment_rows_lower_no_budget`, `test_reservations_after_a_relaunch_keep_its_abandonment`, `test_relabeling_repeated_work_as_planned_and_integration_refuses` and `test_the_wave_driver_relaunches_a_run_under_any_records_root`, and the class `tests.test_inner_redispatch.HuntDispatchContractTests`;
- `tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_a_never_launched_repair_run_is_re_prepared_with_fresh_model_evidence`, whose `_unspent_reservation` keeps calling the present-run reading;
- the readers of `references/execution-cost-controls.md`'s other sections: `tests.test_round_close.LedgerInitInstructionTests` and `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_on_demand_reference_carries_authorship_and_workflow_details`;
- the readers of every test module: `tests.test_round_evidence.ReceiptRoleCensusTests`, `tests.test_lightweight_contract.ProseAssertionSubjectTests` (`Ran 10 tests`), `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests` and `tests.test_gate_scope.DiscoveryTests`;
- the context-budget one-liner, in its list form, prints `[]` for `references/execution-cost-controls.md`, `tools/inner_redispatch.py` and `tests/test_inner_redispatch.py`. `wc -c references/execution-cost-controls.md` reads `17431` at the planning base and `17772` with step 5's sentence; `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` prints exactly the planning base's output;
- under `tests/`, no assertion reads the paragraph step 5 extends: `git grep` finds neither "cost evidence, not a second ledger" nor "A started or aborted launch stays spent" there.

#### What to do

1. In `tools/inner_redispatch.py` `_launch_evidence`, take an optional `since`, the reservation's commit time. When `since` is given and the run neither exists nor is a symlink, return `_refused_prepare_evidence(run, dispatch, since)`. A run that exists, and a symlink whether it dangles or not, keep today's reading byte-for-byte, starting with `{run} is not a prepared run directory`.
2. Add `_refused_prepare_evidence(run, dispatch, since)`. It returns a refusal reason, or `None` when the absent run is admitted:
   - `run.parent` not a directory: `{run} is not a prepared run directory, and {run.parent} holds no runs`;
   - any `<run.parent>/*/calls.json` whose calls carry the dispatch, or that cannot be read: `{that run} prepared {dispatch}; abandon that run`;
   - a Claude Workflow transcript written since `since` whose computed task reads a wave-writer brief (`wave_driver.brief_instruction`) or a delegated stage brief (`tools/workflow_codex.py`'s stage prompt) whose run is gone or whose calls carry the dispatch: `Workflow transcript {transcript} launched a run that is gone or carries {dispatch}`.
   Its docstring names what it cannot see: a native Codex launch, which writes no Workflow transcript.
3. Give `_workflow_launch` an optional matcher, used in place of the prompt comparison when it is given, instead of writing a second transcript walker. Its behaviour without a matcher is unchanged.
4. In `admit`'s `abandons` branch, read the reservation's commit time as the oldest `git log --format=%ct -S<event> -- <record>` of the conflicting row's cost event, `0` when there is none, and pass it to `_launch_evidence`.
5. In `references/execution-cost-controls.md` `#### Planned reservation relaunch`, after "The table is cost evidence, not a second ledger.", add exactly this one sentence, wrapped to the paragraph's width (G-217):

   ```text
   A `prepare` refused after its reservation commit removes its run, so `run` may name that absent directory when no run under its parent carries the dispatch and no Workflow transcript written since the reservation launched a brief whose run is gone or carries it; a native Codex launch writes no such transcript, so the guard cannot see one.
   ```

6. In `tests/test_inner_redispatch.py` `InnerRedispatchTests`, add the prototype's `test_a_refused_prepares_absent_run_relaunches_without_spending_a_repair_cycle` and `test_an_absent_run_stays_spent_while_any_launch_could_be_its_own` unchanged; their names are part of v78's record. Add `test_a_dangling_run_link_stays_on_the_present_run_reading`: an `abandons` whose `run` is a dangling symlink under an existing records root is refused with `stays spent: … is not a prepared run directory`, and the ledger keeps its bytes.
7. Leave `_unspent_reservation`'s call of `_launch_evidence` without `since`, `reserved_at`, `cycle_identity_error`, `EXECUTION_BUDGET_ERROR_SUFFIX` and every other paragraph of the reference byte-identical. Add no Codex rollout reading (G-217).

Follow the pattern in: `_unspent_reservation`'s scan of `*/calls.json` under the records root, which already treats an unreadable calls file as carrying the dispatch, and `_workflow_launch`'s own walk. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111/v78/fix.patch` carries steps 1 to 4 in its `tools/inner_redispatch.py` hunks and the two named tests in its `tests/test_inner_redispatch.py` hunk. It is evidence. The steps above are what the card delivers: step 5's one sentence replaces the prototype's two, and step 6's third test is new. A writer that cannot read the prototype follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_inner_redispatch` or `tests.test_wave_driver` whole; run the named tests and classes.

#### Scope
- Files: `tools/inner_redispatch.py`, `references/execution-cost-controls.md`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `_launch_evidence` reads an absent run that is no symlink through `_refused_prepare_evidence` when `admit` hands it the reservation's commit time, and reads every present run, and every symlink, exactly as before.
- [ ] `_refused_prepare_evidence` refuses with the three reasons step 2 names and admits otherwise; `_workflow_launch` takes the matcher, and its prompt comparison without one is unchanged.
- [ ] The three tests of step 6 exist and pass. With the planning base's `tools/`, the first errors on `… stays spent: …/run-refused is not a prepared run directory` and the second fails its four cases on that same text; the third passes there too, and fails with `InnerRedispatchError not raised` when `_launch_evidence`'s symlink condition is dropped.
- [ ] Unchanged tests pass by name: the nine tests and the two classes this card's planning checks name in `tests.test_inner_redispatch`, `tests.test_wave_driver`, `tests.test_round_close` and `tests.test_runtime_execution_contract`, and the four readers of every test module it names.
- [ ] `references/execution-cost-controls.md` carries step 5's sentence once, after "The table is cost evidence, not a second ledger.", and no other sentence of the file changes. The context-budget one-liner, in its list form, prints `[]` for the file; `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` prints exactly the planning base's output.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: the integration owner runs v78 `CR-02`'s own Read how from a clean clone of the round's result commit as the toolkit root, with `C` a fresh `git clone --shared` of the consumer worktree the cell names, detached at `072a8edb`, and `M` the cell's capture directory. It prints `rc=0`, and its `head` is a new commit whose ledger diff adds one cost row (cycle `0`, `planned`, wave `1`, `Agent 1`, dispatch `attempt6-wave2b`) and one `## Planned dispatch abandonments` row naming `attempt6-wave2`, relaunch `attempt6-wave2b` and run `/Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1/wave-driver/ws6-w2`. The run's `launch-input.json` names that base, cards `IMPL-01` and the 1335 verification, and nothing launches. At the planning base the same reading prints `rc=2` with stderr `wave driver: INNER_REDISPATCH: attempt6-wave2 stays spent: /Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1/wave-driver/ws6-w2 is not a prepared run directory` and `head=072a8edb` (`repro-B-before.txt`). The implementation report records the exit status, the head's two ledger rows and those `launch-input.json` fields.

#### Edge cases
- An absent run under an existing, empty records root relaunches at `used 0` and records its abandonment: the first new test and v78 `CR-02`'s reading.
- A Workflow task that reads no wave-writer or stage brief is ignored: the first new test's planted transcript.
- An absent run whose records root does not exist stays spent, naming `holds no runs`: the second new test's first case.
- A run under the root whose calls carry the dispatch keeps it spent and names that run: its second case.
- A transcript written since the reservation that launched a brief whose run is gone keeps it spent: its third case.
- A transcript that launched a brief from a run elsewhere whose calls carry the dispatch keeps it spent: its fourth case.
- A dangling symlink named as `run` is read as a present run and refused `is not a prepared run directory`: the third new test.
- A present run keeps its six launch-evidence refusals and its exact-batch rules: `test_a_launched_planned_reservation_cannot_be_relaunched_for_free` and `test_a_relaunch_names_its_live_unlaunched_reservation_exactly` pass unchanged.
- A retry at the reservation commit still uses `_unspent_reservation`'s present-run reading: `test_a_never_launched_repair_run_is_re_prepared_with_fresh_model_evidence` passes unchanged.
- Not testable here, and why: a native Codex launch whose run was deleted by hand reads as not launched. That is the bound G-217 accepted and step 5's sentence names; no Workflow transcript exists to read.

#### Test scenarios
- **Unit:** after one committed planned reservation `batch-1`, an `abandons` naming it with run `<records>/run-refused` absent, `<records>` empty and one unrelated Workflow transcript returns `used 0` with `abandoned` the claim, and the ledger is committed; with the planning base's `tools/` it raises `… stays spent: …/run-refused is not a prepared run directory`.
- **Unit:** each of the four kept refusals raises `stays spent:` with its own reason and the ledger keeps its bytes; with the planning base's `tools/` each raises the `is not a prepared run directory` text instead.
- **Unit:** a dangling symlink as `run` raises `stays spent: … is not a prepared run directory`; with the symlink condition dropped it is admitted.
- **Integration:** v78 `CR-02`'s reading at the result commit prints `rc=0` and a new head carrying the cycle-0 planned row and the abandonment row.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: The planned-conflict refusal names the free `abandons` relaunch beside the paid repair cycle

**Source:** `docs/audits/pragmatic-review-report-v78.md#CR-03`
**Severity/Priority:** 💡 low
**Workstream:** B — the planned-reservation relaunch, one owner of `tools/inner_redispatch.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5987 tests in 3365.0s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69486ad8fbe215d510cd92b339bacdae2bf3a9ef`, the 16.12.10 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `c2debf87`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_inner_redispatch` 156.3 s (72 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`admit`'s planned-conflict refusal, `INNER_REDISPATCH: repeated planned work must be an explicit repair cycle`, names the paid route and not the free one, `abandons`, which exists for this very conflict. The consumer reached `abandons` only by reading `references/execution-cost-controls.md` (v78 step 4). `cycle_identity_error` raises the same words for a planned row at cycle 1 or later; that site is not this conflict, and it stays as it is.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v78.md#CR-03` — Read how: From the toolkit root, with `C` and `M` as for CR-02: `T=$PWD; mkdir -p "$C.records"; sed 's/"attempt6-wave2"/"attempt6-wave2n"/' "$M/budget-ws6-w2.json" > "$C.w2n.json"; cd "$C" && python3 "$T/tools/wave_driver.py" prepare docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261111-1415.md 1 $(git rev-parse HEAD) --cards IMPL-01 --root . --records-root "$C.records" --run-id ws6-w2n --decisions "$M/decisions-ws6.json" --execution-budget "$C.w2n.json" --verification docs/impl-guides/operator-findings-20261109-2330-nop-listing-widgets-impl-guide-20261109-2330-verify-report-20261111-1335.md; echo "rc=$?"`

Value at emission: `rc=2`. stderr exactly `wave driver: INNER_REDISPATCH: repeated planned work must be an explicit repair cycle`. With `fix.patch`: `wave driver: INNER_REDISPATCH: repeated planned work must be an explicit repair cycle, or a relaunch whose abandons names attempt6-wave2 if it never launched`

The cell's own line leads with prose, so `close-round --final` records it as a manual row and runs nothing; the integration owner supplies its `C` and `M`. This lead carries the test that pins the whole refusal text, so the final close runs it:

`tests/test_inner_redispatch.py` — From the repository root run `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_a_repeated_planned_request_names_its_free_relaunch_route`. This is an exact structural reading: the exit status of the test that compares the whole refusal text with `assertEqual`.

Re-run at the planning base `c2debf87`:
- the cell's command: not run by this planner, for the reason IMPL-1 gives. The reviewer's retained outputs read: `repro-D-before.txt`, rc 2, the bare refusal; `repro-D-after.txt`, rc 2, the refusal naming `attempt6-wave2`;
- the lead, with this card's test and the planning base's `tools/`: `FAILED (failures=1)`, the refusal read as the bare `INNER_REDISPATCH: repeated planned work must be an explicit repair cycle`.

With both prototypes and this guide's changes applied in the probe clone:
- the lead: `Ran 1 test`, `OK`;
- each `OK`: `test_cycle_identity_error_and_replay_measure_each_row`, which compares `cycle_identity_error`'s message exactly; `test_a_relaunch_names_its_live_unlaunched_reservation_exactly`, whose "no claim" cases match the prefix by regex; and `test_extension_cannot_restart_planned_work` and `test_an_eff_replan_guides_first_pass_is_fed_by_its_closing_outcome_source`, which match `explicit repair cycle` and `repeated planned work`.

#### What to do

1. In `admit`'s `kind == "planned"` branch, append `, or a relaunch whose abandons names {conflicts[0][7]} if it never launched` to the one raise for `conflicts and claim is None`. Add no route, and change no other refusal.
2. Leave `cycle_identity_error`'s identical message byte-identical.
3. In `InnerRedispatchTests`, add `test_a_repeated_planned_request_names_its_free_relaunch_route`: after one committed planned reservation, a second planned request for the same writer batch without `abandons` raises an error whose text equals `INNER_REDISPATCH: repeated planned work must be an explicit repair cycle, or a relaunch whose abandons names <the first dispatch> if it never launched`, compared with `assertEqual`, and the ledger keeps its bytes.

Follow the pattern in: `test_a_relaunch_names_its_live_unlaunched_reservation_exactly`, whose fixture reserves one planned dispatch and then asks again. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c25-161210-20261111/v78/fix.patch` carries step 1 as its one added line in `admit`. It adds no test, because the existing tests match the prefix by regex, so nothing would redden on a revert. Step 3 is that test. A writer that cannot read the prototype follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_inner_redispatch` whole; run the named tests.

#### Scope
- Files: `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The planned-conflict raise in `admit` ends `, or a relaunch whose abandons names <the first conflicting dispatch> if it never launched`, and `cycle_identity_error` returns its old text unchanged.
- [ ] `test_a_repeated_planned_request_names_its_free_relaunch_route` exists and passes; with the planning base's `tools/` it fails on the bare refusal text.
- [ ] Unchanged tests pass by name: `test_cycle_identity_error_and_replay_measure_each_row`, `test_a_relaunch_names_its_live_unlaunched_reservation_exactly`, `test_extension_cannot_restart_planned_work` and `test_an_eff_replan_guides_first_pass_is_fed_by_its_closing_outcome_source` in `tests.test_inner_redispatch.InnerRedispatchTests`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: the integration owner runs v78 `CR-03`'s own Read how from a clean clone of the round's result commit as the toolkit root, with `C` a fresh `git clone --shared` of the consumer worktree the cell names, detached at `072a8edb`, and `M` the cell's capture directory. It prints `rc=2`, and its stderr is exactly `wave driver: INNER_REDISPATCH: repeated planned work must be an explicit repair cycle, or a relaunch whose abandons names attempt6-wave2 if it never launched`. At the planning base the stderr is exactly `wave driver: INNER_REDISPATCH: repeated planned work must be an explicit repair cycle` (`repro-D-before.txt`). The implementation report records the exit status and the stderr line.

#### Edge cases
- The planned-conflict refusal names the one conflicting dispatch: the new test and v78 `CR-03`'s reading.
- `cycle_identity_error`'s refusal for a planned row at cycle 1 or later keeps its old text: `test_cycle_identity_error_and_replay_measure_each_row` passes unchanged.
- A relaunch whose `abandons` names any dispatch other than the one live conflicting reservation is still refused, naming `one live planned reservation`: `test_a_relaunch_names_its_live_unlaunched_reservation_exactly` passes unchanged.
- Not testable here, and why: whether the consumer, told by the refusal, takes the free route. That is the consumer's act.

#### Test scenarios
- **Unit:** after one committed planned reservation `batch-1`, a second planned request for `Agent 1` without `abandons` raises exactly `INNER_REDISPATCH: repeated planned work must be an explicit repair cycle, or a relaunch whose abandons names batch-1 if it never launched`, and the ledger keeps its bytes; with the planning base's `tools/` the text is the bare refusal.
- **Integration:** v78 `CR-03`'s reading at the result commit prints `rc=2` and the refusal naming `attempt6-wave2`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: `context_rerecord_targets` reads the re-record tool's `OUTPUTS` from its source instead of importing it, so close-round keeps its own environment and host lock

**Source:** `docs/audits/pragmatic-review-report-v79.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — prepare's reservation order and close-round's integration boundary, one owner of `tools/round_evidence.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5987 tests in 3365.0s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69486ad8fbe215d510cd92b339bacdae2bf3a9ef`, the 16.12.10 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `c2debf87`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_evidence` 442.6 s (223 tests), `tests.test_round_close` 457.4 s (179 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/round_evidence.py` `context_rerecord_targets` imports `tools/context_budget_rerecord.py` in-process to read three path strings for the integration boundary, and probes four names of which only `OUTPUTS` exists. That module imports `tests.test_skill_behaviour` and `tests.test_version_consistency` at module level, which runs `tests/__init__.py`: it prepends a temporary `plumbrule-suite-git-*` directory to the calling process's `PATH` and swaps `PLUMBRULE_HOST_GATE_LOCK` for a private suite lock. close-round reaches the import in its own process through `wave_driver.collect_operator_acts` → `round_evidence.generate_round(..., integration_only=True)` → `integration_boundary`, and `tools/codex_wave.py` calls `generate_round` in its own process too. Every later `gate-run` that process starts inherits both: its record names the shim's git, which is gone once the process exits, and the gate runs outside the host lock.

v79 met this on this repository's own 16.12.10 delivery. `gate-reuse` v3 refused the `c25-161210-w1b --final` record with `executable git: path /Applications/Xcode.app/Contents/Developer/usr/bin/git recorded, /usr/bin/git now`, and the protected verifier reran the whole-tree gate in 4332.0 s. It is the third recorded occurrence of the class that `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-36` closed through another door. v79 Q1 asked whether to replace the derivation with a literal tuple; the operator did not answer it, and this card keeps the source's proposal, the live derivation, which changes no mandatory-path byte.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v79.md#CR-01` — Read how: From the toolkit root under measurement: `zsh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/v79/scripts/repro.sh "$PWD" outcome`. Then read, exactly, the `mismatches` array of the JSON printed after `== outcome door: fresh re-probe`, and compare the `gate-child lock=` line of `…/v79/repro-outcome-door/gate.log` for equality with `…/v79/repro-outcome-door/scratch-host-gate.lock`. The script writes only under `…/v79/repro-outcome-*` and sets `PLUMBRULE_HOST_GATE_LOCK` to that scratch file, never the host lock

Value at emission: at `b61bfd60`, door `mismatches` is exactly `["executable git: path /Applications/Xcode.app/Contents/Developer/usr/bin/git recorded, /usr/bin/git now", "executable git: sha256 757d680693a1889040fce7f5b62230b4edd1e8a082bb198a2a13386decae8011 recorded, 7f30f076d0e9c38f772a76449fca9da8cf97f6a3d43b94c90a00e4f9ce7ad39e now"]`, and the gate child's lock is `/var/folders/w8/…/T/plumbrule-suite-gate-lock-*/host-gate.lock`, which is not equal to the scratch lock. The `plain` half has `mismatches: []`. With `fix.patch` (`…/v79/repro-after.txt`), door `mismatches` is `[]`, the recorded git is `/usr/bin/git`, and the gate child's lock equals the scratch lock

The cell's own line leads with prose and reads two outputs by hand, so `close-round --final` records it as a manual row and runs nothing. These two leads carry the cell's reading as one command, and the class that pins the boundary's environment, so the final close runs both:

`tools/round_evidence.py` — From the repository root run `python3 -c "import json,os,subprocess;v='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/v79';o=subprocess.run(['zsh',v+'/scripts/repro.sh',os.getcwd(),'outcome'],capture_output=True,text=True).stdout;d=o.split('== outcome door: fresh re-probe',1)[1];m=json.JSONDecoder().raw_decode(d[d.index('{'):])[0]['mismatches'];g=[l.split('=',1)[1] for l in open(v+'/repro-outcome-door/gate.log').read().splitlines() if l.startswith('gate-child lock=')];print(json.dumps(m),g==[v+'/repro-outcome-door/scratch-host-gate.lock'])"`. It runs the cell's script with the toolkit under measurement, exactly as the cell does, and prints the door half's `mismatches` array as JSON, followed by `True` when the gate child's `gate-child lock=` line names the door's scratch lock and `False` otherwise. This is an exact structural reading of the JSON the script prints after its `== outcome door: fresh re-probe` marker and of the gate log's one `gate-child lock=` line. It writes only where the cell's script writes, under `…/c26-161211-20261111/v79/repro-outcome-*`, and never the host lock.

`tests/test_round_evidence.py` — From the repository root run `python3 -m unittest tests.test_round_evidence.IntegrationBoundaryEnvironmentTests`. This is an exact structural reading: the exit status of the class whose two tests pin the boundary's untouched environment and the equality of its targets with the tool's own `OUTPUTS`.

Re-run at the planning base `c2debf87`:
- the cell's command, in the probe clone before either prototype was applied: door `mismatches` exactly `["executable git: path /Applications/Xcode.app/Contents/Developer/usr/bin/git recorded, /usr/bin/git now", "executable git: sha256 757d680693a1889040fce7f5b62230b4edd1e8a082bb198a2a13386decae8011 recorded, 7f30f076d0e9c38f772a76449fca9da8cf97f6a3d43b94c90a00e4f9ce7ad39e now"]`, the gate child's lock `/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/plumbrule-suite-gate-lock-75jclegt/host-gate.lock`, not equal to the scratch lock, and the plain half's `mismatches` `[]`;
- the first lead, run under `/bin/sh -c` in the staged-gate clone: `["executable git: path /Applications/Xcode.app/Contents/Developer/usr/bin/git recorded, /usr/bin/git now", "executable git: sha256 757d680693a1889040fce7f5b62230b4edd1e8a082bb198a2a13386decae8011 recorded, 7f30f076d0e9c38f772a76449fca9da8cf97f6a3d43b94c90a00e4f9ce7ad39e now"] False`;
- the second lead, with this card's tests and the planning base's `tools/`: `FAILED (failures=1)`. `test_the_boundary_leaves_the_callers_environment_alone` reads `{'changed': ['PATH', 'PLUMBRULE_HOST_GATE_LOCK'], 'tests': ['tests', 'tests.contract_support', 'tests.gate_scope', 'tests.support', 'tests.test_skill_behaviour', 'tests.test_version_consistency']}` against `{'tests': [], 'changed': []}`, and `test_the_targets_are_the_tools_own_declaration` passes.

With both prototypes and this guide's changes applied in the probe clone:
- the cell's command: door `mismatches` `[]`, the recorded git `/usr/bin/git`, and the gate child's lock equal to the scratch lock;
- the first lead, under `/bin/sh -c`: `[] True`;
- the second lead: `Ran 2 tests`, `OK`.

Planning checks, run under the published gate's interpreter in the probe clone, one test or class at a time, each `OK`:
- the three existing boundary readers in `tests.test_round_evidence.RoundEvidenceTests`: `test_an_integration_capture_inside_the_admitted_union_still_passes`, `test_plumbrule_readme_stays_outside_integration_boundary` and `test_the_reference_names_every_source_the_boundary_unions`;
- the executable identity, unchanged: `tests.test_round_evidence.FullGateIdentityReuseTests.test_executable_byte_drift_is_refused`, `test_a_verifier_on_another_path_reruns_by_design` and `test_the_recorded_run_is_reused_without_running_anything`;
- the whole-tree reader classes the 16.12.10 close tripped on: `tests.test_round_evidence.ReceiptRoleCensusTests` (`Ran 6 tests`) and `tests.test_round_close.MechanicalReportDraftTests` (`Ran 12 tests`);
- the context-budget one-liner, in its list form, prints `[]` for `tools/round_evidence.py` and `tests/test_round_evidence.py`, and `[(16262, 'experience'), (17362, 'memory'), (20702, 'review'), (24393, 'delivery')]` for `references/review-lifecycle.md`, which no card changes.

#### What to do

1. In `context_rerecord_targets`, delete `from tools import context_budget_rerecord` and the four-name loop. Read `tools/context_budget_rerecord.py`, resolved beside this module, with `ast`, and return its module-level `OUTPUTS` tuple:
   - an element that is a string literal is itself;
   - an element that is a module-level name bound to a string literal is that string;
   - any other element, a missing or non-tuple `OUTPUTS`, and an unreadable or unparsable source yield `()`, which refuses rather than widening.
   Add `import ast` at module level.
2. Rewrite the docstring to say that the declaration is parsed, never imported, and why.
3. In `tests/test_round_evidence.py`, add `IntegrationBoundaryEnvironmentTests` with the prototype's two tests unchanged; their names are part of v79's record:
   - `test_the_boundary_leaves_the_callers_environment_alone` runs a fresh process, with no `plumbrule-suite-git-*` entry on `PATH` and no host-gate token, that imports `tools.round_evidence`, calls `integration_boundary({})` and prints the `tests.*` modules imported and the environment variables changed; both lists must be empty;
   - `test_the_targets_are_the_tools_own_declaration` compares the parsed tuple with the imported `context_budget_rerecord.OUTPUTS`.
4. Leave `integration_boundary`, `INTEGRATION_BOUNDARY`, the executable identity (`full_gate_identity`, `_executable_identity`, `_resolve_gate_name`, `_recorded_path`), `tests/__init__.py`, `tools/context_budget_rerecord.py` and `references/review-lifecycle.md` byte-identical.

Follow the pattern in: `test_the_reference_names_every_source_the_boundary_unions`, which already reads `integration_boundary` with `ast` rather than by running it. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/v79/fix.patch` (SHA-256 `8c74a72d15b8726af997b409c8102d0708144006680c9aba0448efd5681a39dc`) carries steps 1 to 3. It is evidence. The steps above are what the card delivers, and a writer that cannot read it follows them.

Do not run the cell's script in your sandbox: it writes outside your worktree, and the final close runs it. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_evidence` or `tests.test_round_close` whole; run the named classes and tests.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `context_rerecord_targets` imports nothing and reads `OUTPUTS` with `ast`, resolving module-level names bound to string literals. Over the planning base's `tools/context_budget_rerecord.py` it returns `('tests/fixtures/skill-behaviour/context-budget.json', 'tests/test_skill_behaviour.py', 'CLAUDE.md')`, and any other declaration shape returns `()`.
- [ ] `IntegrationBoundaryEnvironmentTests` holds `test_the_boundary_leaves_the_callers_environment_alone` and `test_the_targets_are_the_tools_own_declaration` and reads `Ran 2 tests` and `OK`. With the planning base's `tools/round_evidence.py`, the first fails listing six `tests.*` modules and the changed `PATH` and `PLUMBRULE_HOST_GATE_LOCK`.
- [ ] Unchanged tests pass by name: the six tests this card's planning checks name in `tests.test_round_evidence.RoundEvidenceTests` and `FullGateIdentityReuseTests`, and the whole-tree reader classes `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests) and `tests.test_round_close.MechanicalReportDraftTests` (12 tests).
- [ ] `references/review-lifecycle.md`, `tests/__init__.py` and `tools/context_budget_rerecord.py` are byte-identical, and the context-budget one-liner, in its list form, prints `[]` for both Scope files.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: this card's first reading lead, run from the toolkit repository root at the round's result commit, prints `[] True`. At the planning base it prints the two git mismatches above followed by `False`. Its subject is the shipped `integration_boundary` in a close-round-shaped parent process, followed by the real `gate-run` and the `gate-reuse` v3 re-probe in a fresh process.

#### Edge cases
- A process that computes the integration boundary imports no `tests.*` module and changes no environment variable: the first new test.
- The parsed targets equal the imported `OUTPUTS`, so a declaration that stops parsing to its value reddens a test instead of narrowing the boundary silently: the second new test.
- A `gate-run` started after the boundary was computed records the git a later re-probe finds and runs under the configured host lock: the first reading lead.
- A git that really differs still refuses reuse: `test_executable_byte_drift_is_refused` and `test_a_verifier_on_another_path_reruns_by_design` pass unchanged.
- The suite's own git shim and private host-gate lock stay as they are inside the suite: `tests/__init__.py` is byte-identical.
- Not testable here, and why: a real close-round that runs `operator-acts` now records `/usr/bin/git`. That needs a repair round's close; the first reading lead reproduces that process shape, and this round's own close has no earlier collection, so it runs no `operator-acts` step.

#### Test scenarios
- **Unit:** a fresh `python3 -c` process with no shim on `PATH` and no host-gate variables imports `tools.round_evidence`, calls `integration_boundary({})`, and prints `{"tests": [], "changed": []}`; with the planning base's module it prints six `tests.*` modules and `PATH` and `PLUMBRULE_HOST_GATE_LOCK`.
- **Unit:** `context_rerecord_targets()` equals `context_budget_rerecord.OUTPUTS`.
- **Integration:** the first reading lead prints `[] True` at the result commit, and the two git mismatches followed by `False` at the planning base.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One budget-scope reader that `prepare` asks before it reserves and `declare` asks after | IMPL-1 | `tools/round_evidence.py` `writer_budget_scope` | IMPL-1 |
| A tool's declaration read from its source with `ast`, never by importing the tool | IMPL-4 | `tools/round_evidence.py` `context_rerecord_targets` | IMPL-4 |

No other card uses either. IMPL-1 and IMPL-4 run in one agent, in that order.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and both agents in it are delegated. Agents 1 and 2 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Both are `standard`, and each agent's integrator and fix stages run at that tier. Agent 1 runs IMPL-1, then IMPL-4. Agent 2 runs IMPL-2, then IMPL-3. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — IMPL-1 and IMPL-4 both edit `tools/round_evidence.py` and `tests/test_round_evidence.py`, so they share Agent 1, and IMPL-2 and IMPL-3 both edit `admit` in `tools/inner_redispatch.py` and add to `tests/test_inner_redispatch.py`, so they share Agent 2; the two agents' files are disjoint, so both run in wave 1
- **Agent 1 — Workstream A: prepare's reservation order and close-round's integration boundary, one owner of `tools/round_evidence.py`** — IMPL-1, IMPL-4 — files: `tools/round_evidence.py`, `tools/wave_driver.py`, `tests/test_round_evidence.py`, `tests/test_wave_driver.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: the planned-reservation relaunch, one owner of `tools/inner_redispatch.py`** — IMPL-2, IMPL-3 — files: `tools/inner_redispatch.py`, `references/execution-cost-controls.md`, `tests/test_inner_redispatch.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading leads plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- IMPL-1: `tests.test_round_evidence.WriterBudgetScopeTests` as a class; in `tests.test_wave_driver`, `NativeWriterWorktreeProvisioningTests.test_a_budget_scope_declare_refuses_leaves_no_reservation_commit`, `test_a_refused_prepare_leaves_no_worktree_or_run_directory_behind` and `test_a_never_launched_repair_run_is_re_prepared_with_fresh_model_evidence`, and `WriterTestScopeAdmissionTests.test_selective_repair_generates_only_the_admitted_writer`, by name; `tests.test_wave_driver_routes.WaveDriverRouteTests.test_target_iv_replan_initial_feedback_resolves_only_with_unspent_verification` by name; then the whole-tree reader classes `tests.test_round_evidence.ReceiptRoleCensusTests` and `tests.test_round_close.MechanicalReportDraftTests`. Then ruff over the four Scope files and `python3 -m mypy`.
- IMPL-2: in `tests.test_inner_redispatch.InnerRedispatchTests`, the three new tests and `test_an_unlaunched_planned_reservation_relaunches_without_spending_a_repair_cycle`, `test_a_launched_planned_reservation_cannot_be_relaunched_for_free`, `test_a_relaunch_names_its_live_unlaunched_reservation_exactly` and `test_the_wave_driver_relaunches_a_run_under_any_records_root`, by name; `tests.test_inner_redispatch.HuntDispatchContractTests` as a class. Then ruff over `tools/inner_redispatch.py` and `tests/test_inner_redispatch.py`, and `python3 tools/context_budget_rerecord.py check --root .`.
- IMPL-3: in `tests.test_inner_redispatch.InnerRedispatchTests`, the new test, `test_cycle_identity_error_and_replay_measure_each_row`, `test_extension_cannot_restart_planned_work` and `test_an_eff_replan_guides_first_pass_is_fed_by_its_closing_outcome_source`, by name. Then ruff over both Scope files.
- IMPL-4: `tests.test_round_evidence.IntegrationBoundaryEnvironmentTests` as a class; the three boundary readers and the three `FullGateIdentityReuseTests` tests IMPL-4 names, by name; then `tests.test_round_evidence.ReceiptRoleCensusTests` and `tests.test_round_close.MechanicalReportDraftTests` as classes. Then ruff over both Scope files and `python3 -m mypy`. Never run the cell's `repro.sh` in a writer sandbox.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111`, whose `records.noindex` exists at planning.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code` (`## Open at planning` names the refusal under another session).
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and both closing outcomes are committed.
- Wave 1. The delegated run `c26-161211-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4` and closed by `close-round 1 c26-161211-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`.
- Consumer readings. After the writers are integrated, the integration owner runs v78 `CR-01`'s, `CR-02`'s and `CR-03`'s own Read how with a clean clone of the round's final integration commit as the toolkit root. Each runs in its own fresh `git clone --shared` of the consumer worktree the cells name, detached at the cell's commit, with its own `"$C.records"`, and never in the consumer's repository itself. The implementation report records each reading's exit status, stderr and head, and for `CR-02` the new head's two ledger rows and the run's `launch-input.json` fields.
- Context re-record. None is owed, because relation 3 derived no moved value: every Scope file prints `[]` in the context-budget one-liner, and with every card's planned bytes applied, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. After the writers are integrated, the integration owner runs that command once. If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by CLAUDE.md's two-pass route, each pass its own commit: `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD writes the interim outputs, which are committed, and a second `apply --advance-provenance` advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/asystent-frozen-9118d6c0` (the frozen Asystent clone at `9118d6c`) and with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs each card's reading leads in its clean clone: `WriterBudgetScopeTests` and the budget-scope `prepare` test for IMPL-1; the two absent-run tests and the symlink control for IMPL-2; the exact-text test for IMPL-3; and the reproduction lead and `IntegrationBoundaryEnvironmentTests` for IMPL-4. Each source cell's own line leads with prose and is recorded as a manual row beside its leads.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. Under G-162, G-175 and G-220 the coordinator releases 16.12.11 after all four cards are verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- Closing outcomes, one at a time in root order, at the closing verification-chain head:
  - The owner of `docs/audits/pragmatic-review-report-v78.md` re-runs `CR-01`'s, `CR-02`'s and `CR-03`'s readings, each against its own fresh consumer clone (BC-1, BC-2, BC-3).
  - The owner of `docs/audits/pragmatic-review-report-v79.md` re-runs `CR-01`'s reading, and records beside the verdict the line IMPL-4's first reading lead prints at the closing head (BC-4).

## Handoff
- Source: `docs/audits/pragmatic-review-report-v78.md`, `docs/audits/pragmatic-review-report-v79.md`
- Scope: `docs/audits/pragmatic-review-report-v78.md#CR-01`, `docs/audits/pragmatic-review-report-v78.md#CR-02`, `docs/audits/pragmatic-review-report-v78.md#CR-03`, `docs/audits/pragmatic-review-report-v79.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `c2debf87cc05642aac1004c4f498a43a2e94f61f`, where every planning reading ran. Its staged gate and plan admission ran there too
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010.md`
