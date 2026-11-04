# Implementation guide — 16.12.4: a root's closing outcome may re-read its own inline-landed rows and an outcome past the drained queue is refused by name, the toolkit writes the Codex toolchain rules file and names the deliberate native writer, the sweep frees a committed-cited clone of the swept repository and the clean control clones chained to it while the e2e fixture leaves the checkout root, a non-final wave whose writers commit nothing still closes, plan admission refuses two agents of one wave that claim one path, and brain-memory's measures read three date notations while two honest pairs become legal, three stale texts go and the vault resolution is pointed at rather than restated (pragmatic reviews v53, v54, v55, v57, v59, v60, v61 and v62)

**Toolkit version:** 16.12.3
**Source:** `docs/audits/pragmatic-review-report-v53.md`, `docs/audits/pragmatic-review-report-v54.md`, `docs/audits/pragmatic-review-report-v55.md`, `docs/audits/pragmatic-review-report-v57.md`, `docs/audits/pragmatic-review-report-v59.md`, `docs/audits/pragmatic-review-report-v60.md`, `docs/audits/pragmatic-review-report-v61.md`, `docs/audits/pragmatic-review-report-v62.md`
**Generated:** 2026-11-04 17:50 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261104-1215.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.4 delivery. It covers eight sources:
- `docs/audits/pragmatic-review-report-v53.md`: `CR-01` (❌ crit.) and `CR-02` (⚠️ med.);
- `docs/audits/pragmatic-review-report-v54.md`: `CR-01` (⚠️ med.) and `CR-02` (💡 low);
- `docs/audits/pragmatic-review-report-v55.md`: `CR-01` (❌ crit.) and `CR-02` (⚠️ med.);
- `docs/audits/pragmatic-review-report-v57.md`: `CR-01` (⚠️ med.);
- `docs/audits/pragmatic-review-report-v59.md`: `CR-01` (⚠️ med.), `CR-02` (⚠️ med.), `CR-03` (💡 low), `CR-04` (⚠️ med.) and `CR-05` (💡 low);
- `docs/audits/pragmatic-review-report-v60.md`: `CR-01` (❌ crit.);
- `docs/audits/pragmatic-review-report-v61.md`: `CR-01` (⚠️ med.);
- `docs/audits/pragmatic-review-report-v62.md`: `CR-01` (⚠️ med.), `CR-02` (💡 low) and `CR-03` (💡 low).

`docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175` shapes 16.12.4 as one guide over v53, v54 and v55, with every finding carded (v54 `CR-02` included, so no separate inline release). It replaces the single-source plan of `docs/audits/operator-decisions-20261104-1000-v53-admission.md#G-169`. `docs/audits/operator-decisions-20261104-1205-v55-joins-16124.md#G-176` admits v55 in its narrow `CR-01` form. `docs/audits/operator-decisions-20261104-1350-v57-joins-16124.md#G-179` admits v57 as a fourth root of the same guide, re-planned rather than released separately. `docs/audits/operator-decisions-20261104-1545-v59-joins-16124.md#G-182` admits v59 as a fifth root, all five findings carded, with no vault file changed by the delivery. `docs/audits/operator-decisions-20261104-1700-v60-v62-join-16124.md#G-190` admits v60, v61 and v62 as roots six to eight, every finding carded beside the five earlier roots. Those three scoped reviews were commissioned by `docs/audits/operator-decisions-20261104-1605-deferred-decisions-walkthrough-2.md#G-183`, `#G-185` and `#G-188`, and G-190 settles their open questions by each review's own proposal. All seven registers are committed at the planning base, and the coordinator releases 16.12.4 under the standing authority of `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`. An earlier planner wrote a v53-only draft stamped `1000`, which was never committed. Its two cards stand here as IMPL-1 and IMPL-2.

This planner's first pass wrote this guide over the three earlier roots, its second pass re-planned it with v57 as IMPL-7, and its third with v59 as IMPL-8 to IMPL-12. None of them was committed. This fourth pass re-plans it with v60 as IMPL-13, v61 as IMPL-14 and v62 as IMPL-15 to IMPL-17. It reuses the third pass's twelve cards, readings and wave analysis where they still hold at the new planning base. It rewords the four card texts that the new cards would otherwise contradict, updates three cards' ownership and dependency lines (`## Triage notes`), and re-runs every card's reading and every package reading there.

The package stamp `1215` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote the first pass on 2026-11-04 from 11:53 CET, the second after 13:31 CET, the third after 15:29 CET and this pass after 16:38 CET, when its brief was written.

The severity filter is `low`, the floor the coordinator set for this package. All seventeen findings clear it, and each gets one card:
- IMPL-1 plans v53 `CR-01`, IMPL-2 v53 `CR-02`;
- IMPL-3 plans v54 `CR-01`, IMPL-4 v54 `CR-02`;
- IMPL-5 plans v55 `CR-01`, IMPL-6 v55 `CR-02`;
- IMPL-7 plans v57 `CR-01`;
- IMPL-8 plans v59 `CR-01`, IMPL-9 `CR-02`, IMPL-10 `CR-03`, IMPL-11 `CR-04` and IMPL-12 `CR-05`;
- IMPL-13 plans v60 `CR-01`;
- IMPL-14 plans v61 `CR-01`;
- IMPL-15 plans v62 `CR-01`, IMPL-16 `CR-02` and IMPL-17 `CR-03`.

`python3 references/finding_guard.py open --root .` at the planning base lists 73 refs of 1,717 findings. The seventeen findings of the eight sources are seventeen of them, each `unplanned` with `no guide`. None of the other 56 is a recurrence of a carded subject. They are the same 56 refs the third pass read at `8ce6d2d2`: the open-ref sets of the two commits differ by exactly v60's, v61's and v62's five findings, and none was removed. They are also the 56 the first pass read at `9b061985`: between that commit and `8ce6d2d2` the corpus gained v57 `CR-01`, v58 `CR-01` and v59's five findings, and v56 `CR-01` and v58 `CR-01` closed `landed` (G-178, G-181). Committed rows are immutable, so the first pass's keyword pass over the 56 rows still holds. It matched 16 rows, and none of them is on a carded subject:
- the keywords were, for v53 `CR-01`, `cover exactly`, `measurements must cover`, `exact-cover`, `inline-repair`, `inline repair`, `inline landed`, `inline-landed`, `landed row`, `re-read`, `terminal_target_lineage`, `_replay_outcome_group` and `closing outcome`;
- for v53 `CR-02`, `indexerror`, `effect_pending`, `drained`, `queue is empty`, `outcome queue` and `traceback`;
- for v54 `CR-01`, `toolchain`, `execpolicy`, `prefix_rule`, `plumbrule-toolchain`, `codex/rules`, `codex_home`, `flutter`, `seatbelt` and `rules file`;
- for v54 `CR-02`, `executor-choice`, `executor_choice`, `cycle-invocation`, `orchestrator-runtime`, `native writer`, `native children`, `every dispatch supplies` and `economy+standard`;
- for v55 `CR-01`, `evidence_retention`, `evidence-retention`, `sweep`, `can_prune_inside`, `regenerable`, `citation`, `disk` and `free space`;
- for v55 `CR-02`, `delivery_flow_e2e`, `delivery-flow`, `dir=root`, `residue`, `ruff format`, `module_timeout`, `killed` and `timed-out module`.

The matches:
- `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` matched `closing outcome`. Its subject is `tools/terminal_owner.py` `_subject` refusing closing outcomes for a derived stall or bound.
- `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-01` matched `re-read`. Its subject is the learning-ingest readings.
- `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-05` matched `indexerror`. That `IndexError` is the exit of `OP-38`'s own reading cell, not the outcome queue. `#EFF-02` of the same report matched `executor_choice`. Its subject is a delegation-readiness reading.
- `docs/audits/latest-changes-review-20260816-2146.md#LCR-13` and `#LCR-15` matched `residue` and `free space`. Both concern `references/scratch_workspace.py`: the managed probe root and its free-space reserve.
- Ten `IV-nn` rows matched `sweep` or `citation`. They are `#IV-10`, `#IV-11`, `#IV-12`, `#IV-14`, `#IV-16` and `#IV-17` of `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md`, plus `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39` and `#IV-40`, and `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`. Their subjects are corpus-sweep blind spots, a stale skill count, a stale line citation and a missing worker receipt.

This pass ran the same scan for v57 `CR-01` with the keywords `no writer commit`, `no_writer_commit`, `writer commit`, `zero-byte`, `zero byte`, `measure-only`, `measure only`, `committed nothing`, `non-final`, `missing card receipts`, `delivers nothing`, `files: none`, `no_writer` and `blocked — no`. They match none of the 56 rows. As a control, the same scan finds v57's own row, and the broader words `receipt` and `wave` match 3 and 6 of the 56 rows. Among them are the vault review's correction receipts and benchmark, the missing worker receipt above, the probe root's clean gate (`#LCR-13`), the round-16 package's ownership check (`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`), two delegation-readiness effects and a timing table's refused wave arm. None is on this subject.

This pass ran the same scan for v59's five findings over the same 56 rows:
- for `CR-01`, `evergreen`, `vintage`, `inline history`, `inline-history`, `date notation`, `current-state`, `environment.md`, `polish month`, `dd.mm`, `heading carries a date`, `dated heading` and `measures`;
- for `CR-02`, `session_quality`, `session-quality`, `allowed_states`, `delivery_state`, `record_type`, `niedozwolona`, `dozwolone`, `pair table`, `legal pair` and `doctor.sh`;
- for `CR-03`, `46 kb`, `size is not measured`, `read bound`, `working-agreement`, `owner-profile`, `40,000` and `size ceiling`;
- for `CR-04`, `__index`, `## active`, `superseded-by`, `derived slice`, `memory-curate`, `index slice` and `reverse supersession`;
- for `CR-05`, `dashboards`, `cockpit`, `mail_threads`, `10 000`, `pitfall`, `archived`, `brain-legacy`, `openclaw` and `mcp`.

It matched seven rows, and none of them is on a carded subject:
- `measures` matched five rows in other senses: `#LCR-15` (the probe root's capacity snapshot), `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13` (target-relative gate recipes), `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04` (`collect`'s ownership boundary), `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` (recovery eligibility) and `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03` (VAULT-08's benchmark over the live corpus).
- `doctor.sh` matched `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02`, a reading of `doctor.sh`'s remote SSH validation, not of its pair table.
- `reverse supersession` matched `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01`. Its subject is VAULT-04's index: its lag behind the corpus and the reverse supersession status it lacked. IMPL-11's subject is two slices that nothing reads. The two meet in the index, and `## Open at planning` names how.

This pass ran the same scan for v60's, v61's and v62's findings over the same 56 rows, matching case-insensitively, with `ctl` and `depth` as whole words:
- for v60 `CR-01`, `source chain`, `_keep_borrowed`, `borrowed`, `borrow`, `control clone`, `scratch clone`, `alternates`, `for-each-ref`, `chain end`, `ctl`, `freed_by` and `depth`;
- for v61 `CR-01`, `overlap`, `plan_admission`, `plan-admission`, `disjoint`, `claimed by more than one`, `overlapping_paths`, `owned paths`, `files cell`, `one wave`, `same file` and `wave_card_subset`;
- for v62's three findings, `config.json`, `vault_root`, `snapshot_date`, `xdg_config_home`, `legacy config`, `readme`, `resolve the local vault`, `current-state`, `current state`, `namespaced` and `plumbrule/config`.

As a control, the scan finds each of the five new rows under its own keywords. Over the 56 rows it matched eight, and none of them is on a carded subject:
- `overlap` matched `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02`, an overlapping exclusion in a recovery, and `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04`, the wave gate admitting the sequential re-delivery that `collect`'s ownership-overlap rule proves. IMPL-14 moves no part of that rule: `collect` keeps reading produced bytes.
- `disjoint` matched `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`, an end-of-round recomputation of the global changed set, not a plan-time check.
- `readme` matched `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04` and `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03`, both about the artifact root's `README.md` marker, and `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23`, the coverage floors `README.md` mirrors.
- `current state` matched `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28`, about `CLAUDE.md`'s `## Current state` navigation, and `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` again. That effect's Current State snapshot lag is the observable IMPL-16's comparison reads. IMPL-16 conditions the comparison and closes nothing of EFF-01, and `## Open at planning` names how the two meet.
- No row matched a v60 keyword: the substring matches of `ctl` were inside other words, and as whole words neither `ctl` nor `depth` names a clone chain.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are listed in `## Triage notes`. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in a production effect:
- IMPL-1's is this repository's own 16.12.2 package `docs/impl-guides/review-cycle-delivery-20261104-0130.md`. Its `resume`, naming both root closing outcomes, refuses at the planning base though both outcomes read `achieved`, so that cycle cannot reach `cycle_complete`. Its v51 outcome re-reads v51 `CR-01`'s inline `landed` row, as `docs/audits/operator-decisions-20261104-0530-v51-cr01-inline-landed.md#G-165` and `references/inline-repair.md` **Independence** direct.
- IMPL-2's is the 16.12.0 package `docs/impl-guides/review-cycle-delivery-20261103-1155.md`. Its `resume` with the five root closing outcomes followed by v47's closing re-read of an inline `landed` row (G-158) ends in an `IndexError` traceback at the planning base, while the five root outcomes alone complete.
- IMPL-3's is this host's own Codex rules file. Given the six programs `~/.codex/rules/plumbrule-toolchain.rules` declares, the new command renders exactly that file's rule lines into a throwaway `CODEX_HOME`. The installed file is read and never overwritten.
- IMPL-4's is the on-demand reference the orchestrator reads when it chooses `wave_driver.py prepare`'s flags.
- IMPL-5's is the real `sweep` CLI, dry, over a project evidence root, at fixture level. The live dry sweep over this host's roots is recorded as the production reading. No writer runs it, and whether it runs during delivery is the verifier's call. The closing outcome reads it after the 16.12.4 release (`#### Reading at guide time` and BC-6 of the Goal doc).
- IMPL-6's is the residue a killed fixture run leaves, read with the module's own status comparison.
- IMPL-7's is the review's own fixture readings, as the coordinator's brief sets. On the toolkit's e2e fixture, a non-final wave whose file-owning writer commits nothing closes with that card's receipt, and `launch-verify` admits the card `implemented`. A `--final` wave of that shape still stops. The consumer's blocked `r3-w1` lives in a consumer repository this guide does not read, and rerunning its close after 16.12.4 ships is the consumer's act.
- IMPL-8's is the two evergreen measures run exactly as `brain-memory/SKILL.md` prints them, the commands `memory-curate` Phase 4 re-reads. They run over a fixture core file whose headings carry the vault's three date notations, the shapes the reviewer measured in this host's `AI/Current-State.md` and `AI/Environment.md`.
- IMPL-9's is the real `doctor.sh --session-quality` over a throwaway vault holding the two pairs that four honest notes of this host's vault carry. The reviewer's census of the live vault, 8 pair refusals before and 4 after, is carried as data.
- IMPL-10's and IMPL-12's are the RECALL text every `brain-memory` invocation reads. IMPL-12's deletion takes 1,244 B off that invocation.
- IMPL-11's is the Phase 1 instruction that `memory-curate`'s next refresh follows. The two slices leave the vault's `AI/Sessions/__index.md` at that refresh, which is the curator's act and not this delivery's.
- IMPL-13's is the real `sweep` CLI, dry, over a project evidence root, at fixture level: a clean control clone chained to a committed-cited clone of the `--repo` goes with that clone, listed before it. The live dry sweep, which now names both reasons, is BC-6's reading after the release (IMPL-13's Reading). v60's replay of v55's saved listing is carried as data: 15 clones (1.27 GB) under v55's rule alone and 43 (3.56 GB) with the chain rule, citations read at `ada44baa`.
- IMPL-14's is the guide-time `plan-admission` CLI and `declare`, the reader every `wave_driver.py prepare` runs before it launches. A wave whose two agents claim one path, the NOP consumer's `app_cs.arb` shape, is refused before any writer starts, while a single-claimant `--cards` run stays admitted. This guide's own wave passes the new check at planning (`## Subject history and triage`, plan admission), and IMPL-14's guide reading re-reads it at the round's result commit.
- IMPL-15's is the vault-resolution sentence `/memory-curate` follows before it touches the vault, and IMPL-17's is the README's. A profiled `setup.sh` never writes the legacy config either names: v62's dry runs into an empty home are carried as data. Both readings are their tests and greps over the toolkit's own files.
- IMPL-16's is the RECALL step 2 text every `brain-memory` invocation reads. v62 measured, read-only, that this host's `AI/Current-State.md` carries no `snapshot_date` and that `doctor.sh --retrieve` reports `current_state.state` `unknown`. Those readings are carried as data.
- No planning or delivery reading opens the vault (`## Triage notes`).

Each of IMPL-1 to IMPL-9's and IMPL-13 to IMPL-17's new or updated tests fails against the planning base, so reverting any of those fixes turns named tests red. IMPL-13's fail against IMPL-5's tool alone too. IMPL-10 to IMPL-12 delete prose and add no test, as their sources propose. Each one's grep reading is revert-checkable on its own: restoring the deleted text moves it from `0` back to `2`, `2` or `4`. IMPL-11 also changes the one tuple that pins the surviving slice. IMPL-15 to IMPL-17 each add a test and a grep reading, and each test fails with only its own file restored.

Planning base and evidence:
- The planning base is `3e3b4327c451e819babef987e299b9841c7d8f79`, the G-190 commit. The third pass read the tree at G-182's commit `8ce6d2d23adadcba840250b9f74a307fa2d8c192` and ran its staged gate at `4645fdcf2c93e42e29213c72e6a8114547a2ab0f`. The second pass read G-179's commit `ae4e5d2e0604775388c87208527c6a511a968dcd`, and the first G-176's commit `c82f09f1162c9e53350d5ec68be229736a639cd3`. Between the first two the branch gained the 16.12.3 release (`9b061985`: `CHANGELOG.md`, `CLAUDE.md`, `version.txt`), v56 with its inline repair and `landed` row (`ee388edf`, `8cb0ef8d`, `af35c9fe`, `d0d210b3`), and v57 with its admission (`a36bc150`, `ae4e5d2e`). Before the third pass it gained v58 with its inline repair and `landed` row (`6110c995`, `c4c886a6`, `12134a07`, `4a3fb2d5`), and v59 with its admission (`4e21eb58`, `8ce6d2d2`).
  - Since the third pass the branch gained five lifecycle documents and nothing else (`git diff --stat 8ce6d2d2 3e3b4327`): the walkthrough register G-183 to G-189 (`4645fdcf`), v60 (`2d786194`), v61 (`782e1795`), v62 (`dcbb7d89`) and the G-190 register (`3e3b4327`). `git diff --quiet 8ce6d2d2 3e3b4327 --` exits 0 over the twenty-two files the seventeen cards change. It also exits 0 over `tools`, `references`, `tests`, `*/SKILL.md`, `CLAUDE.md`, `README.md`, `AGENTS.md`, `install.sh`, `brain-memory` and `.claude`. So this pass re-ran every card's reading at the planning base rather than carrying it, and the third pass's revert checks remain valid over byte-identical files.
  - `git diff --quiet c82f09f1 ae4e5d2e --` over the nine files IMPL-1 to IMPL-6 change exits 0, and `git diff --quiet ae4e5d2e 8ce6d2d2 --` exits 0 over each of the twelve files IMPL-1 to IMPL-7 change other than `tools/wave_driver.py`.
  - The diff from `ae4e5d2e` to `8ce6d2d2` over `references`, `*/SKILL.md`, `install.sh`, `.claude`, `tests` and `tools`, with `tools/wave_driver.py` excluded, exits 0 too. `tools/wave_driver.py` changed only in `12134a07`, v58 `CR-01`'s repair of `render_brief`'s `## Test scope` sentence (+1/−1). Before that, it and `tests/test_wave_driver.py` changed only in `af35c9fe`, v56 `CR-01`'s repair of `launch_verify` (+35/−1). IMPL-7 owns both files.
  - The toolkit read `16.12.3` from `version.txt` when this pass started, and that is the version recorded above.
- The reviewers' trees match the planning base where the cards read them.
  - v53's reviewer measured at `0e940538ffeca8ffed3c4e020f1b176b85f862ec`. `git diff --quiet 0e940538 c82f09f1 -- tools/round_close.py tests/test_round_close_outcome_resume.py references/finding_guard.py references/review-cycle-phase-contract.py` exits 0.
  - v54's and v55's reviewers measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14`. `git diff --quiet f91fa006 c82f09f1 -- tools references tests '*/SKILL.md' CLAUDE.md install.sh` exits 0.
  - v57's reviewer measured at `8cb0ef8d52ba8564afc56fa3fd14d082d9b31341`. `git diff --quiet 8cb0ef8d 3e3b4327 -- start-impl/SKILL.md CLAUDE.md` exits 0. `tools/wave_driver.py` and `tests/test_wave_driver.py` differ only by `af35c9fe` and `12134a07`. The first changes `launch_verify` and adds one `LaunchVerifyTests` method, and the second changes one line of `render_brief`. No hunk of v57's prototype touches those lines: `close`'s stop and `NoWriterCommitTests` are as the reviewer read them.
  - v59's reviewer measured at `c4c886a695f3fe9688bc5cff25483e8de728025c`. `git diff --quiet c4c886a6 3e3b4327 --` exits 0 over the five files IMPL-8 to IMPL-12 change.
  - v60's reviewer measured in a clone of `4645fdcf` with v55's prototype applied, v61's at `4645fdcf`, and v62's in a clone of `4645fdcf` with v59's prototype committed on top. `git diff --quiet 4645fdcf 3e3b4327 --` exits 0 over each review's own files: `tools/evidence_retention.py` and `tests/test_evidence_retention.py`; `tools/round_evidence.py`, `tests/test_round_evidence.py` and `tests/test_measurement_corrections.py`; `README.md`, `brain-memory/SKILL.md`, `memory-curate/SKILL.md` and `tests/test_memory_curate_terminal_gate.py`.
- The eight prototypes are evidence for planning, not deliverables. The cards reuse their approach. Applied in root order, together they touch twenty-two files. Six of them apply at the planning base on their own (`git apply --check` exits 0). Two are stacked:
  - v60's applies only on top of v55's, whose `sweep` reason hunk it rewrites. Its `fix-combined-with-v55.patch` is both against `4645fdcf`, and its `git apply --check` exits 0 at the planning base.
  - v62's `README.md`, `memory-curate/SKILL.md` and test hunks apply at the planning base on their own. Its `brain-memory/SKILL.md` hunk applies only once v59 `CR-03`'s step-1 line and v59 `CR-05`'s step-4 line are in place: it is refused after `fix-CR-03.patch` alone and after `fix-CR-05.patch` alone, and applies after the two together.

  The prototypes and their logs:
  - v53: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v53/fix.patch`, SHA-256 `bb03da2df1991201aa835bbf3a0ba2f01d92dae6c7cc21e9c256296f5607eb49`. `git apply --numstat` reads `tests/test_round_close_outcome_resume.py` +78/−0 and `tools/round_close.py` +29/−1. Its `test.log` has SHA-256 `3d90efe00e77b76459db5a02d043f1fcdcecf619dd52ffe1072e862e0511628d`.
  - v54: `…/v54/fix.patch`, SHA-256 `5cbedb390e6011e6520c77ab3daf7d49bb3fd7fc49d473478986e38b92c76ce5`. It reads `references/implementation-report-authorship.md` +5/−0, `tests/test_runtime_execution_contract.py` +8/−0, `tests/test_workflow_codex.py` +72/−0 and `tools/workflow_codex.py` +32/−0. Its `test.log` has SHA-256 `baff1c0cc8ccd0e4d6d3042de0cbf8685c41c5af02f21d1bc41e71b378885bce`.
  - v55: `…/v55/fix.patch`, SHA-256 `2af5f2d9e5ae757a9b2c7ad139b6473330cdab2b60563c11db9d3c234fbcbc6d`. It reads `tests/test_delivery_flow_e2e.py` +19/−1, `tests/test_evidence_retention.py` +54/−5 and `tools/evidence_retention.py` +33/−7. Its `test.log` has SHA-256 `2684c28631b94935453a808110e3930e5e40b33fbe9c861e399430326c6cbdb2`.
  - v57: `…/v57/fix.patch`, SHA-256 `6803e754ecbffc6890f0de43035aec2039f9a3399317269b4be8797ba6ab5063`. It reads `CLAUDE.md` +2/−2, `start-impl/SKILL.md` +2/−2, `tests/test_wave_driver.py` +17/−1 and `tools/wave_driver.py` +2/−1. Its `test.log` has SHA-256 `eb2e13dd1350745a1e18ba0aa16302aafc3081344067ed6997811566ec193220`, and its `route-answer.md` has SHA-256 `b5ce1d0febf62c198c60947a60d97f1d65aae22037febc4bfab020d7228477e6`.
  - v59: `…/v59/fix.patch`, SHA-256 `9482c310124a8884de472968f32e5b52a05613490d360197e57557074254a856`. It reads `brain-memory/SKILL.md` +12/−13, `brain-memory/setup/session_quality.py` +2/−1, `memory-curate/SKILL.md` +6/−8, `tests/test_brain_memory_contract.py` +90/−0 and `tests/test_memory_curate_terminal_gate.py` +1/−1. It is the union of one prototype per finding, `fix-CR-01.patch` to `fix-CR-05.patch`, each against `c4c886a6`, whose SHA-256 values the cards carry. Its `test.log` has SHA-256 `f30ddc814e8cb29ada13452060bc0081ee32962071c0af8b9ae126f8a7c50ab4`.
  - v60: `…/v60/fix.patch`, SHA-256 `ec06fb964a7b1a8292b5c9177b44c7a3fc3600869c1bed4551cff4c71c523341`, on top of v55's. It reads `tests/test_evidence_retention.py` +73/−0 and `tools/evidence_retention.py` +56/−6. `…/v60/fix-combined-with-v55.patch` has SHA-256 `816f8de378e405aa44e9f000d80c0eef37e7ab106e428dbc9d1b83923edbcaff` and reads `tests/test_delivery_flow_e2e.py` +19/−1, `tests/test_evidence_retention.py` +127/−5 and `tools/evidence_retention.py` +83/−7. Its `test.log` has SHA-256 `7606d8b241ac0e6b42000ae2d5c0ce6932ebc4b8740c5709b9ea22b2753a10af`.
  - v61: `…/v61/fix.patch`, SHA-256 `dc27082f1ac5fc34a0ef01aca5e937a71b2d6d4f970dff3d694e09f6e30bee48`. It reads `tests/test_measurement_corrections.py` +3/−1, `tests/test_round_evidence.py` +81/−0 and `tools/round_evidence.py` +52/−8. Its `test.log` has SHA-256 `3a6fbb7bed15b65ae91f5600a8e4d91b5e45223e13c38585a04b7b0ff4d026bf`.
  - v62: `…/v62/fix.patch`, SHA-256 `897ebb021eaccd4b2f03d6d1697f85679e51b54a3581a4c29f17c7914f29b4cc`, on top of v59's. It reads `README.md` +1/−2, `brain-memory/SKILL.md` +1/−1, `memory-curate/SKILL.md` +2/−2 and `tests/test_memory_curate_terminal_gate.py` +40/−0. Its `test.log` has SHA-256 `3799c679914797b5b315bcc4373e78a054ebe68ec677a5163bf0021b1bac868b`.
  - The reviewers' logs are carried as data. They record the modules each reviewer ran whole with its fix applied:
    - `tests.test_round_close_outcome_resume` (`Ran 43 tests`, `OK`), `tests.test_round_close_effect_branch` (`Ran 23 tests`, `OK`) and `tests.test_resume_closures` (`Ran 27 tests`, `OK`);
    - `tests.test_workflow_codex` (`Ran 65 tests`, `OK`) and `tests.test_evidence_retention` (`Ran 75 tests`, `OK`);
    - `tests.test_wave_driver` (`Ran 272 tests`, `OK`, at `8cb0ef8d`), six named `tests.test_delivery_flow_e2e` paths (`Ran 6 tests`, `OK`) and `tests.test_skill_behaviour` (`Ran 294 tests`, `OK`);
    - `tests.test_brain_memory_contract` (`Ran 71 tests`, `OK`), `tests.test_memory_curate_terminal_gate` (`Ran 19 tests`, `OK`), `tests.test_brain_memory_setup_contract` (`Ran 31 tests`, `OK`), `tests.test_dependency_contract` (`Ran 22 tests`, `OK`) and `tests.test_artifact_roots` (`Ran 3 tests`, `OK`), at v59's clone;
    - `tests.test_evidence_retention` (`Ran 77 tests`, `OK`, v60 Run 5);
    - `tests.test_round_evidence` with `tests.test_measurement_corrections` (`Ran 238 tests`, one failure before the narrowing, v61 Run 3). Then thirteen named modules whose fixtures build multi-agent waves, `tests.test_measurement_corrections` after the narrowing among them (`Ran 310 tests`, `OK`, Run 4), eleven named `tests.test_wave_driver` `prepare` classes with `tests.test_codex_wave` (`Ran 144 tests`, `OK`, Run 5), three named `tests.test_delivery_flow_e2e` paths (`Ran 3 tests`, `OK`, Run 6) and four committed-guide plan readers (`Ran 4 tests`, `OK`, Run 7);
    - `tests.test_memory_curate_terminal_gate` (`Ran 22 tests`, `OK`), `tests.test_brain_memory_contract` (71), `tests.test_dependency_contract` (22), `tests.test_version_consistency` (32), `tests.test_lightweight_contract.ProseAssertionSubjectTests` (10) and `tests.test_skill_behaviour` (294), all `OK`, at v62's clone.
  - With all eight prototypes applied (`probe-mod`), this pass ran nineteen modules whole, each exit 0:
    - `tests.test_round_close_outcome_resume` (`Ran 43 tests`), `tests.test_round_evidence` (223), `tests.test_measurement_corrections` (15) and `tests.test_evidence_retention` (77);
    - `tests.test_brain_memory_contract` (71), `tests.test_memory_curate_terminal_gate` (22), `tests.test_brain_memory_setup_contract` (31) and `tests.test_dependency_contract` (22);
    - `tests.test_runtime_execution_contract` (341, `OK (skipped=1)`), `tests.test_context_budget_rerecord` (27), `tests.test_lightweight_contract` (132), `tests.test_skill_behaviour` (294), `tests.test_falsifiable_card_contract` (216, `OK (skipped=2)`) and `tests.test_gate_reader_scope_contract` (25, `OK (skipped=1)`);
    - `tests.test_continuous_mode_contract` (62), `tests.test_artifact_roots` (3), `tests.test_tests_review_contract` (83), `tests.test_project_context_contract` (23) and `tests.test_version_consistency` (32).

    It also ran five `tests.test_wave_driver` classes by name, each exit 0: `NoWriterCommitTests` (3), `CloseRoundTests` (43), `LaunchVerifyTests` (26), `DelegatedAndSiblingCloseTests` (16) and `SelfClosingWaveTests` (1). It ran no other module whole.
- The whole-tree baseline is the 16.12.3 release gate: `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `f91fa006`. Its log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log` has SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d` and an empty `Failing records:` block, and its quality log ends `QUALITY GATES OK`. The gate clone's `.git/HEAD` file reads that commit, and no `full-gate-run-v1` record is retained beside the log.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured f91fa006e0e6b1db82dacab22d7d56965279fb14 --head 3e3b4327c451e819babef987e299b9841c7d8f79` exits 1 with `"reusable":false`. It names twenty-four changed gate inputs: `CHANGELOG.md`, `CLAUDE.md`, `version.txt`, `tools/wave_driver.py`, `tests/test_wave_driver.py` and nineteen lifecycle paths (the v54 to v62 reviews and the ten registers from G-175 to G-190). So the baseline sizes the run and is not reused.
  - `af35c9fe` added one test method after the baseline, and `12134a07` added none, so the planning base holds 5,934 tests by construction. That figure was not measured.
- Every planning reading of this pass ran under the published gate's interpreter: `PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset, Python 3.14.5, ruff 0.16.2, with `/usr/local/opt/node@22/bin` and `/usr/local/bin` first on `PATH` and `ASYSTENT_REPRO_ROOT` set to the frozen Asystent clone the execution plan names. The clones live under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v16124-plan/`, all `git clone --shared` checkouts of the planning base:
  - `clone` ran the staged gate, the open set, the corpus-sweep census, the card census, `gate-reuse` and plan admission;
  - `probe` ran the package readings as they stand;
  - `probe-fix` held the eight prototypes and ran the package readings, every card's named reading, the installed-file reading, the context-budget readings and the static checks with them;
  - `probe-mod` held the same eight prototypes, its diff identical to `probe-fix`'s, and ran the nineteen whole modules and five classes above;
  - `probe-unit` ran every reading as it stands, the revert checks of IMPL-13 to IMPL-17, each with only the named half of a prototype applied and then restored, the stacking checks, and IMPL-7's route probe with all eight prototypes.
- The first pass ran its revert checks in clones at `c82f09f1`, and the third pass re-ran IMPL-7's at `8ce6d2d2`. The files they mutate and read are byte-identical at the planning base, so those results are carried, not re-run, and each card says which.
- No release gate held the host lock during this pass (load 2.2 to 6.5), and the coordinator may commit release files, so nothing was written inside the repository and no whole suite ran. Every planning test ran by name, as one class or as one whole module, never the suite. The whole modules are the nineteen listed above, the slowest `tests.test_round_evidence` (308 s). The staged gate's Markdown readers also ran over this guide and its Goal doc. The package readings ran one at a time. The clones are disposable and hold nothing this guide does not record, and this planner removes them after this guide's gate.
- No planning reading opened the vault under `brain_memory.vault_root`. v59's and v62's readings of this host's vault are the reviewers', carried from their `test.log` files.

Attempted cycles, derived per subject from the lineage. An attempted cycle wrote a card for the subject, executed it, recorded an outcome, and the subject still did not close.

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| v53 `CR-01`, the exact-cover check refusing a root's closing re-read of its own inline-landed row | `1bd87c5e` (2026-10-02, "fix: retain failed measurement evidence and replay terminal effects") added the refusal; `git log -S'measurements must cover exactly the source findings' -- tools/round_close.py` prints only that commit. `744cbdc8` and `8f0ad9c6` (2026-10-30, `[IMPL-1]`) wrote `references/inline-repair.md`, its **Independence** sentence included. `80d0c486` (2026-10-31) repaired v36 `CR-01`, the neighbouring omitted-report refusal, inline | `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md#IMPL-1` recorded `partial` and then `verified` (`finding_guard.py cards`). The partial was a targeted-gate reach gap, another subject, and the card closed what it named without naming the exact-cover check: not attempted. `docs/audits/pragmatic-review-report-v36.md#CR-01` took the inline route, closed `landed` by `docs/audits/operator-decisions-20261031-0954-v36-inline-repair.md#G-142`, with no card: not attempted | 0 |
| v53 `CR-02`, the `IndexError` on an outcome report past the drained queue | `37f4c586` (2026-10-19, `[IMPL-22]`) added the unguarded `machine.outcomes.effect_pending[0].source_report`; `git log -S` for that line prints only that commit. v36 `CR-01` recorded this same `IndexError` and repaired only the omission refusal before it | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-22` is `verified`. It closed what it named and never named an empty queue: not attempted. v36 `CR-01` took the inline route with no card: not attempted | 0 |
| v54 `CR-01`, no toolkit writer of the Codex toolchain rules file | `b76c5689` (2026-11-04, v52 `CR-01`) named the file in the writer brief; `git log -S'plumbrule-toolchain' -- tools references` prints only that commit. G-166 installed the file by hand, and v52 priced a writer command without proposing it | v52 `CR-01` took the inline route, closed `landed` with no card, and its subject was the brief's sentence, not a writer of the file: not attempted | 0 |
| v54 `CR-02`, the mandatory sentences that read as binding a native writer to the act | `5c1b809c` (2026-09-27) wrote "never restricts native children"; `e3aa3e09` and `e586a63f` (2026-10-08) wrote "Each dispatch cites the act" and "Every dispatch supplies". G-174 decided which side wins | No card named the contradiction; the decision is G-174's: not attempted | 0 |
| v55 `CR-01`, a committed-cited clean clone of the swept repository kept in a live run | `8bc7727b` (2026-10-23, `[IMPL-8]`) added `can_prune_inside`; `git log -S'can_prune_inside' -- tools/evidence_retention.py` prints only that commit. `69d6c879` (2026-11-02, `[IMPL-5]`) added `_keep_borrowed`. v44 `CR-01` and v46 `CR-01` repaired the sweep's roots and the `close` refusal in 16.12.0 | `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md#IMPL-8` recorded `partial` (2026-10-24 16:39, its DoD 4 and 5 for `list`) and then `verified` (21:50). `docs/impl-guides/pragmatic-review-report-v40-impl-guide-20261102-0915.md#IMPL-5` is `verified`. Each closed what it named, and none named a committed-cited clone of the swept repository: not attempted | 0 |
| v55 `CR-02`, the e2e fixture placed in the checkout root | `da699640` (2026-10-24, `[IMPL-11]`) created the module; `git log -S'dir=ROOT' -- tests/test_delivery_flow_e2e.py` prints only that commit | `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md#IMPL-11` recorded `partial` and then `verified` for its twelve flow paths. It closed what it named and never named the fixture's placement: not attempted | 0 |
| v57 `CR-01`, the `no writer commit` stop firing on a non-final wave | `4a80224b` (2026-10-13, `[IMPL-1, IMPL-4, IMPL-7]`) added `no_writer_commit` and the stop; `git log -S'def no_writer_commit' -- tools/wave_driver.py` prints only that commit. `04a50d97` and `8ddd2a6c` (2026-10-22 and 2026-10-23, `[IMPL-14]`) let a delegated executor's `OK — measure-only` lift the delegated no-delivery stop | `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-7` (OP-07) recorded `implemented` and then `verified` (`finding_guard.py cards`). It closed what it named, a wave without a writer commit ending blocked before integration, and never named what a non-final wave pays: not attempted. `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md#IMPL-14` (OP-09) recorded `failed` and then `verified` for the delegated route, another subject: not attempted | 0 |
| v59 `CR-01`, the evergreen measures reading only ISO dates | `1b36a830` (2026-08-19, `[IMPL-20, IMPL-21, IMPL-22]`) wrote both measures; `git log -S'20[0-9]{2}-[0-9]{2}-[0-9]{2}' -- brain-memory/SKILL.md` prints only that commit | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-22` is `verified` (`finding_guard.py cards`). It closed OP-22 over ISO headings and never named another notation: not attempted | 0 |
| v59 `CR-02`, the pair table refusing `implementation / verified` and `configuration / deployed` | `ffdec2bc` (2026-08-02, `[IMPL-1..IMPL-8]`) wrote the table as `doctor.sh` case lists, and `0305e1a2` (2026-09-10) ported it to `ALLOWED_STATES`; `git log -S'ALLOWED_STATES' -- brain-memory/setup/session_quality.py` prints only `0305e1a2` | No card named either missing pair, and neither commit records why the pairs are absent: not attempted | 0 |
| v59 `CR-03`, the stale always-read constant and the sentence hiding the read bound | `7e1d5431` (2026-08-19, `[IMPL-23]`) recorded `~46 KB (measured 2026-08-19)`, and `1b36a830` wrote "Size is not measured"; `git log -S` for each string prints only that commit | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-23` is `verified`. It closed OP-23 with a dated constant, which later went stale: a converged cycle whose subject grew this fresh finding, so it counts 0 | 0 |
| v59 `CR-04`, two index slices nothing reads | `bfad0545` (2026-09-03, `[IMPL-50]`) added the three slices for `docs/audits/vault-review-report-v1.md#VAULT-04`; `git log -S'## Superseded-by' -- memory-curate/SKILL.md` prints only that commit. `0305e1a2` (2026-09-10) built the read path's own derivation | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50` recorded `partial` and stays `verification open`, and `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` is `verified`. Both worked toward VAULT-04's read-time views, and neither named removing a slice: not attempted. VAULT-04's open effect is `#EFF-01` above | 0 |
| v59 `CR-05`, RECALL describing the vault archived on 2026-09-16 | `fc996608` (2026-07-18, "add portable shared brain memory") wrote the count and the pitfalls; `git log -S'documents intent, not reality' -- brain-memory/SKILL.md` and `git log -S'Pitfalls that will waste your time' -- brain-memory/SKILL.md` each print only that commit | No card named them since: not attempted | 0 |
| v60 `CR-01`, control clones that keep a finished committed-cited clone of the swept repository | `69d6c879` (2026-11-02, `[IMPL-5]`) added `_keep_borrowed`; `git log -S'_keep_borrowed' -- tools/evidence_retention.py` prints only that commit, and `git log -S'source chain' -- tools` prints nothing. `8bc7727b` (2026-10-23, `[IMPL-8]`) added `can_prune_inside`. v55 named this form as its question 2, which G-176 deferred and G-183 answered | `docs/impl-guides/pragmatic-review-report-v40-impl-guide-20261102-0915.md#IMPL-5` is `verified`, and closed what it named, the borrowed-source keep. `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md#IMPL-8` recorded `partial` and then `verified` for `list`. Neither named a control clone chained to a committed-cited one, and v55's own card is IMPL-5 here, not yet executed: not attempted | 0 |
| v61 `CR-01`, no plan-time refusal of two same-wave agents claiming one path | `19304152` (2026-08-21, `[IMPL-01..IMPL-11]`) wrote "disjoint owned paths" into `impl-guide/SKILL.md` Step 4, item 1, which v61 calls Step 1; the phrase first appears in a guide of `11a145eb` (2026-08-07), v61's citation. `d714d2bf` (2026-08-19) added `launch_preconditions.overlapping_paths` for hand-supplied owner lists. `b9975c14` (2026-09-07, round 15 Workstream B) added `plan_admission`; `git log -S'def plan_admission' -- tools/round_evidence.py` prints only that commit. `2c22bf27` (2026-10-01, no card) added `collect`'s distinct-agent rule; `git log -S'is claimed by more than one worker' -- tools/round_evidence.py` prints only that commit. v56 named the plan-time check and dropped it as an addition (G-177), and G-185 reverses that drop | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` is `verified`, and closed what it named, a guide-time dry run of the scope check. No card named overlapping agents, and `2c22bf27` was a direct fix: not attempted | 0 |
| v62 `CR-01`, `memory-curate` restating the legacy config path | `1b36a830` (2026-08-19, `[IMPL-20, IMPL-21, IMPL-22]`) wrote the sentence while `brain-memory` still read that path, and `38ca6bde` (2026-08-30, learning ingest wave one) moved `brain-memory` to the `plumbrule` namespace and left the copy; `git log -S'brain-memory/config.json' -- memory-curate/SKILL.md` prints only `1b36a830` | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-21` and `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md#IMPL-05` are `verified`. Each closed what it named, and neither named `memory-curate`'s copy: not attempted | 0 |
| v62 `CR-02`, RECALL's `snapshot_date` comparison bound unconditionally | `fc996608` (2026-07-18) wrote "check `snapshot_date` first", `bfad0545` (2026-09-03, `[IMPL-50]`) turned it into the comparison for VAULT-04, and `0305e1a2` (2026-09-10) added its reader `_current_state_status`; `git log -S'Compare `snapshot_date` against `updated:`' -- brain-memory/SKILL.md` prints only `bfad0545`. The curator removed the field from the vault on 2026-11-04 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50` recorded `partial` and stays `verification open`, and `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` is `verified`. Both built the comparison and its reader, and neither named a file without the field: not attempted | 0 |
| v62 `CR-03`, the README restating the legacy config path | `fc996608` (2026-07-18) wrote it when that file was the only config, and `38ca6bde` did not touch `README.md`; `git log -S'brain-memory/config.json' -- README.md` prints only `fc996608` | No card named it: not attempted | 0 |

No subject reaches three attempted cycles, nor two attempted cycles that each ended with a fresh finding, so the non-converging gate does not fire. Every earlier cycle changed tool or test files, so no subject has a paperwork cycle.

Tiers. IMPL-1 to IMPL-5 and IMPL-7 to IMPL-17 are `standard`, and IMPL-6 is `economy`.
- IMPL-1 changes what the cycle's closing-outcome replay admits, which is lifecycle-closure code. The exact-cover equality becomes a bounded range read from Git trailers. The writer must place that read on the report's adding commit and inside the non-scoped branch only. That is design judgment across `tools/round_close.py`, `references/finding_guard.py`'s trailer contract and the phase contract's `finish_outcome`, so the card is not `economy`. It is not `high` either: it adds no shared mechanism, reuses the guard's parser, and repeats no card that recorded `failed` or `partial`.
- IMPL-2 is a four-line guard and one test method, `economy`-shaped on its own. It changes the same function and the same new test class as IMPL-1, so it runs in IMPL-1's agent, and an agent resolves to one tier. IMPL-2 therefore takes `standard`.
- IMPL-3 adds a command that writes a file outside the repository, under `CODEX_HOME`. It touches four files (the tool, its test module, the on-demand reference and the contract test), more than `economy` admits.
- IMPL-4 is one sentence and one needle, `economy`-shaped on its own. It writes the same two files as IMPL-3, so it runs in IMPL-3's agent and takes `standard`.
- IMPL-5 changes which checkouts the sweep deletes. Its six conditions must hold together, and a wrong one deletes evidence nothing else holds. So the card is not `economy`, although the source fixes the mechanism. It is not `high`: it adds no shared mechanism and repeats no card that recorded `failed` or `partial`.
- IMPL-6 is one file, the fixture's placement and one test, with an exact Definition of Done and a revert-checkable test, so it is `economy`.
- IMPL-7 changes when `close` stops a wave, and every native wave passes through it. Its code change is one condition. It also changes an existing test's call, and rewrites one sentence of `start-impl/SKILL.md`, a mandatory-path file that must stay byte-neutral, and one sentence of `CLAUDE.md`. Four files is more than `economy` admits. It is not `high` either: it adds no shared mechanism and repeats no card that recorded `failed` or `partial`, because the card that delivered the stop, OP-07's `IMPL-7`, is `verified`.
- IMPL-8 rewrites the two measures that `memory-curate` Phase 4 re-reads and that enforce the 2026-08-19 decision, in a mandatory-path file. The pattern moves into a shell variable, and both commands switch from single to double quotes so that `"$D"` expands. They must still count correctly when run exactly as printed under `bash -c`. That is judgment over shell quoting, so the card is not `economy`. It is not `high` either: it adds no shared mechanism and repeats no card that recorded `failed` or `partial`.
- IMPL-9 is two words and two test methods with an exact Definition of Done, `economy`-shaped on its own. It adds its tests to `tests/test_brain_memory_contract.py`, the module IMPL-8 also extends, so it runs in IMPL-8's agent and takes `standard`.
- IMPL-10 and IMPL-12 delete prose and add no test, so they do not meet `economy`'s revert-checkable-tests condition. Both also rewrite `brain-memory/SKILL.md`, IMPL-8's file. They take `standard` in IMPL-8's agent.
- IMPL-11 is one section and one tuple, `economy`-shaped on its own. Its test module reads `brain-memory/SKILL.md`'s RECALL, which IMPL-10 and IMPL-12 rewrite, so it runs in their agent and takes `standard`.
- IMPL-13 changes which checkouts the sweep deletes, like IMPL-5. Its fixpoint over the classified rows must free a chain borrower-first and only behind a `--repo` that holds each link's head, and it must leave `_keep_borrowed`'s all-or-nothing rule as the last word. A wrong condition deletes a clone whose bytes nothing else holds, so the card is not `economy`. It is not `high` either: no other card depends on the new function, and it repeats no card that recorded `failed` or `partial`. It also extends IMPL-5's code in IMPL-5's agent.
- IMPL-14 adds a pairwise check to `plan_admission`, which three callers reach, and changes what `declare` and the CLI print for it. Choosing which of two claims to report and keeping a single-claimant `--cards` run admitted are design judgment, and the card is about plan admission, so it is not `economy`. It is not `high`: it adds a refusal to an existing reader, which a redesigned guard alone does not make architectural, and no card depends on it or repeats a `failed` or `partial` one.
- IMPL-15, IMPL-16 and IMPL-17 are each one sentence and one test method, `economy`-shaped on their own. Each changes a file of Agent 6 or joins the test class IMPL-15 creates in Agent 6's module, so they run in Agent 6 and take `standard`.
- No card repeats one that recorded `failed` or `partial`, and no triage line names an architectural reason, so no card is `high`. No mixed bundle is kept: the economy-shaped cards that share an agent take `standard`, and the wave carries `standard` and `economy` agents side by side.
- Under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`, `economy` and `standard` both run on Codex Luna (the newest Luna release the live catalogue offers) at its strongest accepted effort, through the Claude Workflow delegated pipeline. The shared tier costs nothing. `judgment_tier_fields` (`tools/wave_driver.py`) floors an `economy` card's judged tier to `standard` for the verifier. No card runs natively.

Wave derivation. The seventeen cards are checked against the four relations Step 4 names.
- File ownership gives seven components and seven agents:
  - Agent 1 owns `tools/round_close.py` and `tests/test_round_close_outcome_resume.py` (IMPL-1, IMPL-2);
  - Agent 2 owns `tools/workflow_codex.py`, `tests/test_workflow_codex.py`, `references/implementation-report-authorship.md` and `tests/test_runtime_execution_contract.py` (IMPL-3, IMPL-4);
  - Agent 3 owns `tools/evidence_retention.py` and `tests/test_evidence_retention.py` (IMPL-5, IMPL-13);
  - Agent 4 owns `tests/test_delivery_flow_e2e.py` (IMPL-6);
  - Agent 5 owns `tools/wave_driver.py`, `tests/test_wave_driver.py`, `start-impl/SKILL.md` and `CLAUDE.md` (IMPL-7);
  - Agent 6 owns `brain-memory/SKILL.md`, `brain-memory/setup/session_quality.py`, `memory-curate/SKILL.md`, `README.md`, `tests/test_brain_memory_contract.py` and `tests/test_memory_curate_terminal_gate.py` (IMPL-8 to IMPL-12, IMPL-15 to IMPL-17);
  - Agent 7 owns `tools/round_evidence.py`, `tests/test_round_evidence.py` and `tests/test_measurement_corrections.py` (IMPL-14).
- The coordinator's first brief suggested a separate component for `tools/workflow_codex.py` and for the reference sentence. Both v54 cards add a sentence to `references/implementation-report-authorship.md` and a clause to the one tuple of `test_on_demand_reference_carries_authorship_and_workflow_details` in `tests/test_runtime_execution_contract.py`, so they are one component and one agent.
- v59's five cards are one component, as the coordinator's third brief prefers, and file ownership forces it:
  - IMPL-8, IMPL-10 and IMPL-12 all rewrite `brain-memory/SKILL.md`;
  - IMPL-8 and IMPL-9 both add tests to `tests/test_brain_memory_contract.py`;
  - IMPL-11's `tests/test_memory_curate_terminal_gate.py` reads `brain-memory/SKILL.md` as well as `memory-curate/SKILL.md`. Its `recall_defects` reads the RECALL lookup that IMPL-10 and IMPL-12 rewrite.
- v60's card joins Agent 3, after IMPL-5, as v60 and the coordinator's fourth brief direct, and both file ownership and dependency force it. IMPL-13 changes `classify` and the `sweep` reason hunk that IMPL-5 writes. Its tests sit beside IMPL-5's in `tests/test_evidence_retention.py`, and its chain ends are the clones IMPL-5's `done` branch frees.
- v62's three cards join Agent 6, after the v59 cards, as v62's composition section and the fourth brief direct:
  - IMPL-15 rewrites `memory-curate/SKILL.md`, IMPL-11's file, and opens the class `VaultResolutionPointerTests` in `tests/test_memory_curate_terminal_gate.py`, IMPL-11's test module;
  - IMPL-16 rewrites RECALL step 2 of `brain-memory/SKILL.md`, between IMPL-10's step 1 and IMPL-12's step 4, and its prototype hunk applies only once both are in place (planning probes above);
  - IMPL-17's `README.md` belongs to no other card, but its test joins IMPL-15's class, so it runs in the same agent.
- v61's card is a component of its own. Its three files are named by no other card's Scope, and none of the other cards' nineteen files is among them, as v61's Location states and this pass's file lists confirm.
- The seven sets are disjoint, and no card's tests read what another agent's card changes:
  - IMPL-6's module gains an import of `evidence_retention` for `provision_kind`, which IMPL-5 leaves byte-identical. `_repository_citations`, whose return value IMPL-5 changes, has one caller: `git grep -n _repository_citations -- tools tests references` prints two lines, its definition and `classify`.
  - `tests/test_delivery_flow_e2e.py` names no `Inline-repair` trailer and passes no `--outcome` (`grep -c 'Inline-repair'` prints `0`), so IMPL-1's admitted set equals the lineage on every path it drives. No module expects the `IndexError` IMPL-2 removes: `grep -n 'IndexError'` over `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_effect_branch.py`, `tests/test_resume_closures.py` and `tests/test_round_close_outcome_resume.py` prints nothing.
  - `references/implementation-report-authorship.md` is named by one test module, `tests/test_runtime_execution_contract.py`, in Agent 2's set. `tools/evidence_retention.py` is named by path in no test module. The modules that name `tools/round_close.py` or `tools/workflow_codex.py` by path run them as scripts or quote them in fixture text, and no card changes their command-line contract.
  - Twelve test modules name `wave_driver.py`. Five of them belong to other agents: `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_runtime_execution_contract.py`, `tests/test_workflow_codex.py` and `tests/test_round_evidence.py` (Agent 7). Each quotes the tool's commands in fixture or brief text or runs it as a script, and none drives a non-final wave whose file-owning writers all produced nothing. `tests/test_runtime_execution_contract.py` also names `tools/round_evidence.py` three times, in recipe strings and a docstring about `admitted-state`, not plan admission, and it passes whole with the eight prototypes. `git grep -n -e 'no writer commit' -e NO_WRITER_COMMIT -e no_writer_commit -- tests` names only `tests/test_wave_driver.py`, plus a comment in `tests/test_round_close.py` that uses the words in another sense. The e2e module's `step` helper expects exit 0, or 1 for `partial`, and never `NO_WRITER_COMMIT_EXIT`, so no e2e path reaches the stop, and IMPL-6's module needs no edit for IMPL-7.
  - IMPL-7's two prose edits are pinned nowhere. `git grep` over `tests` for `committed nothing`, `file-owning`, `A wave whose`, `A wave with`, `launch inputs` and `no gate, report or verification` names only `tests/test_wave_driver.py`'s handover literal, which IMPL-7 leaves unchanged. With the eight prototypes applied, the `CLAUDE.md` and `start-impl/SKILL.md` readers pass whole, each exit 0 with `OK`: `tests.test_skill_behaviour` (`Ran 294 tests`), `tests.test_version_consistency` (32), `tests.test_project_context_contract` (23), `tests.test_tests_review_contract` (83), `tests.test_lightweight_contract` (132, `ReportStagingBulletTests` included) and `tests.test_runtime_execution_contract` (341, `OK (skipped=1)`), whose two `CLAUDE.md` readers are `TaskClassRoutingPolicyTests.test_top_level_entrypoints_are_neutral_pointers_not_routing_tables` and `RuntimeExecutionContractTests.test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file`.
  - IMPL-7 changes the `close` that closes this very round. The round's one wave is `--final` and all its writers are delegated, so the stop reads the same under either version of `close`.
  - Agent 6's two test modules read no file another agent changes. `grep -n` over them for `CLAUDE.md`, `start-impl` and `wave_driver` prints nothing. Besides v59's own files they read `session-wrap-up/SKILL.md`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/profile.py` and the fixture vaults under `tests/fixtures/brain-memory/`, which no card changes. Both modules use throwaway homes and fixture vaults, never this host's vault.
  - No other agent's own test module names a v59 or v62 file. `grep -c` over the eight for `brain-memory`, `memory-curate`, `session_quality` and `config.json` prints `0` for each. The `README` mentions in `tests/test_round_evidence.py` and `tests/test_runtime_execution_contract.py` name fixture files in temporary repositories, never the toolkit's own. One of the eight sweeps every `SKILL.md`: `tests/test_runtime_execution_contract.py` (Agent 2), which passes whole with all eight prototypes applied (`Ran 341 tests`, `OK (skipped=1)`). `tests/test_delivery_flow_e2e.py` (Agent 4) reads one skill file, `start-impl/SKILL.md`, and only its implementation-report template (`round_close.report_template`, lines 474 to 641 at the planning base). IMPL-7's sentence sits at line 234, outside that template.
  - `README.md` is read by four modules outside Agent 6: `tests/test_dependency_contract.py` reads its `## Installation` block, `tests/test_version_consistency.py` its code-span test identifiers and its `## Skills` and `## Development` sections, `tests/test_tests_review_contract.py` its `## Skills` section, and `tests/test_lightweight_contract.py` the references and include patterns it cites. IMPL-17 changes one sentence of `## Shared brain memory`, which none of them reads, and all four pass whole with all eight prototypes applied. No card owns them, and none needs an edit.
  - IMPL-13 changes `classify`, `sweep` and a new `_free_source_chains` in `tools/evidence_retention.py`. IMPL-6's module imports `evidence_retention` only for `provision_kind`, which IMPL-13 leaves byte-identical, and no other agent's module names the tool's checkout rules. Neither Agent 3's nor Agent 7's module names the other's tool.
  - IMPL-14 changes what `plan_admission` refuses, and three callers reach it: `declare`, which `wave_driver.py prepare` runs as a subprocess and `codex_wave.py` calls; the `plan-admission` CLI; and `round_close.package_surfaces`, which `replay` and `ledger-init` run over every wave of a guide. `git grep` over `tests/*.py` names 23 modules with one of those entry points, and 11 of them also carry a second agent's line. The new refusal fires only for two launched agents of one wave whose files cells admit one path. The fixture plans of the other agents' modules keep every same-wave pair disjoint:
    - `tests/test_wave_driver.py`'s launchable guide puts Agent 1 on `src/a.py` and Agent 2 on `src/b.py` in wave 1, and its rewrites move cards between agents without sharing a path;
    - `tests/test_delivery_flow_e2e.py`'s fixture puts its two agents on `src/a.py` and `src/b.py`;
    - `tests/test_round_close.py`'s one fixture that gives two agents `src/a.py` puts them in different waves;
    - the outcome-resume fixtures plan one agent per wave.
  - That reading was then run. With all eight prototypes applied, `tests.test_round_close_outcome_resume` passes whole (43 tests), and so do five `tests.test_wave_driver` classes by name (`NoWriterCommitTests`, `CloseRoundTests`, `LaunchVerifyTests`, `DelegatedAndSiblingCloseTests` and `SelfClosingWaveTests`, 89 tests) and v57's route probe on the e2e fixture (IMPL-7's Reading). v61's reviewer ran eleven `prepare` classes of `tests.test_wave_driver`, `tests.test_codex_wave` and three e2e paths with its fix, and those runs are carried.
  - The one fixture the new refusal reaches is `DirtyRepairMeasurementTests` in `tests/test_measurement_corrections.py`, which gives Agent 1 and Agent 2 `src/`. With v61's tool and that file at the planning base, `test_adjudicated_reader_file_reaches_its_card_owner_without_editing_guide` exits 1, `FAILED (failures=1)`, `AssertionError: Lists differ` on a `guide-plan-ownership-overlap-v1` refusal. With v61's one-line narrowing it passes (`Ran 1 test`, `OK`). That module is in IMPL-14's Scope, which is where relation 3 puts it.
  - IMPL-14 adds no Git call. The Git-process counter `_count_git_processes` in `tests/test_round_evidence.py` counts collection-path calls only.
- Dependency, declared on both sides of each pair:
  - IMPL-2 follows IMPL-1 inside Agent 1, because IMPL-2's test method joins the class `InlineLandedReReadTests` that IMPL-1 creates.
  - IMPL-13 follows IMPL-5 inside Agent 3, because it rewrites IMPL-5's `sweep` reason hunk and its chain ends are the clones IMPL-5's `done` branch frees.
  - IMPL-16 follows IMPL-10 and IMPL-12 inside Agent 6, because its hunk's context lines are their steps 1 and 4, and it follows IMPL-15, whose class `VaultResolutionPointerTests` its test method joins. IMPL-17 follows IMPL-15 for the same class.
  - No other card depends on another. In particular, IMPL-9's tests join the existing `ReceiptProfileContractTests`, not IMPL-8's new class, and IMPL-15's hunks apply at the planning base on their own. So Agent 6's cards run in card order, IMPL-8 to IMPL-12 and then IMPL-15 to IMPL-17, which satisfies every declared blocker.
- Relation 1 (a card records a measurement over another card's bytes): none.
  - IMPL-7's Definition of Done states the byte count of `start-impl/SKILL.md`, but that is its own file, which no sibling rewrites.
  - No v59 or v62 card states a byte count, payload size or headroom figure. Six of them rewrite `brain-memory/SKILL.md` or `memory-curate/SKILL.md`, so such a figure would order them into separate waves. IMPL-10's, IMPL-11's, IMPL-12's and IMPL-15 to IMPL-17's readings count literal strings instead. No sibling's new text contains those strings: with all eight prototypes applied each grep reads `0`, and so does each declared negative control.
  - No other Definition of Done states a byte count, payload size or headroom figure over a repository path.
- Relation 2 (a card extends an artifact a sibling creates this round): no card creates a lifecycle artifact. The test classes IMPL-2, IMPL-16 and IMPL-17 extend are created this round by IMPL-1 and IMPL-15, each in the same agent.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running the readers that write and pin the values, at the planning base and with the eight prototypes applied:
  - `CLAUDE.md`'s context-budget one-liner, in its list form, prints `[]` for each of the nine files IMPL-1 to IMPL-6 change, for `tools/wave_driver.py`, `tests/test_wave_driver.py` and `CLAUDE.md`, for `brain-memory/setup/session_quality.py`, `tests/test_brain_memory_contract.py` and `tests/test_memory_curate_terminal_gate.py`, and for `README.md`, `tools/round_evidence.py`, `tests/test_round_evidence.py` and `tests/test_measurement_corrections.py`. So `README.md` lies on no family's path, as v62 `CR-03` states. Three changed files lie on an invocation path:
    - `start-impl/SKILL.md` prints `[(24724, 'delivery')]` both at the planning base and with the prototypes, because the prototype keeps the file at 47,549 B (`wc -c`);
    - `brain-memory/SKILL.md` prints `[(75568, 'memory')]` at the planning base and `[(76484, 'memory')]` with the eight prototypes (`[(76523, 'memory')]` with v59's alone, so IMPL-16 gives back 39 B);
    - `memory-curate/SKILL.md` prints `[(106400, 'memory')]` and then `[(106646, 'memory')]` (`[(106612, 'memory')]` with v59's alone).

    So `brain-memory`'s and `memory-curate`'s invocations shrink by 916 B and 246 B. `wc -c` reads 28,178 → 27,262 B and 12,087 → 11,841 B, and `README.md` 12,430 → 12,400 B. The `memory` family's recorded maximum is `vault-review`'s, which no card changes. As a control, `references/runtime-execution.md`, which no card changes, prints `[(20702, 'review'), (24393, 'delivery')]` both times.
  - With the eight prototypes applied, `python3 tools/context_budget_rerecord.py check --root .` exits 0 with `context budget: check OK; 0 files changed`, as at the planning base. `python3 tools/skill_payload_budget.py` exits 0 both times, `start-impl 47549 B ok` included. Its output differs from the planning base's only in the `brain-memory` row (28178 → 27262 B), the `memory-curate` row (12087 → 11841 B) and the total (580766 → 579604 B). Its standing headroom warning for `impl-guide` (47,675 B, 325 B under the target) reads the same both times, and no card changes that file. No file records any of those figures: `git grep -F` over `tests`, `tools`, `references`, `CLAUDE.md`, `AGENTS.md`, `README.md`, `*/SKILL.md` and `docs/pipeline-notes.md` prints nothing for `28178`, `27262`, `12087`, `11841`, `580766`, `579604`, `75568`, `76484`, `106400` or `106646`. Its only hits for `12430` and `12400`, `README.md`'s two sizes, are substrings of a digest in `tests/test_artifact_roots.py` and of a `124000` ceiling in `tests/fixtures/skill-behaviour/context-budget.json`. No context re-record is owed. `CLAUDE.md` is one of that tool's outputs, and with no figure moved the re-record writes nothing there.
  - Fixtures. `git grep -l -F <file name> -- tests/fixtures` over the nine files IMPL-1 to IMPL-6 change names only `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, for `round_close.py` and `test_runtime_execution_contract`, and an Asystent round-14 ledger fixture, for `round_close.py`. Both quote the names inside older guides' recorded commands and defect texts. Neither records a byte count, digest or test count of these files. For IMPL-7's files, no fixture names `tools/wave_driver.py`. `tests/fixtures/skill-behaviour/context-budget.json` names `start-impl/SKILL.md` among the measured skills and records its bytes, which do not move. The other fixtures that name it or `CLAUDE.md` quote them inside older reports, guides, defect texts, family notes and routing briefs, and none records a byte count, digest or test count of either.
  - Fixtures for v59's files. The same scan names `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, for `brain-memory/SKILL.md`, `memory-curate/SKILL.md`, `test_brain_memory_contract` and `test_memory_curate_terminal_gate`, inside older guides' defect texts. It also names one fixture note, `tests/fixtures/brain-memory/contract3-vault/AI/Sessions/2026-07-25-1000-claude-poprawna-v3.md`, whose `verify:` ref quotes `tests.test_brain_memory_contract`. Nothing records a byte count, digest or test count of these files, and no fixture names `session_quality.py`.
  - Fixture pairs. The fixture vault's bad-pair note `tests/fixtures/brain-memory/contract3-vault/AI/Sessions/2026-07-25-1300-codex-zla-para.md` is `implementation-guide / verified`, which IMPL-9 leaves refused, so `BrainMemoryContractTests.test_disallowed_record_type_delivery_state_pair_fails` keeps its subject. The same vault's `__manifest.md` copies the vault's "Dozwolone pary" sentence as fixture prose. `git grep -n 'Dozwolone pary' -- 'tests/*.py'` prints nothing, so no test reads it.
  - Fixtures for v60's, v61's and v62's files. `git grep -l -F` over `tests/fixtures` names `tools/round_evidence.py` in six Asystent round-14 fixtures and in `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, and `test_round_evidence` in that baseline, each quoting a recorded command or defect text. Nothing names `tools/evidence_retention.py`, `test_evidence_retention` or `test_measurement_corrections`, and the six fixtures that name some `README.md` name a fixture repository's own. None records a byte count, digest or test count of these files. v61's reviewer ran the four committed-guide plan readers over that baseline with its fix (`Ran 4 tests`, `OK`, Run 7), so no committed guide newly fails it.
  - Pinned text. `git grep -n "measurements must cover exactly the source findings"` over `tools`, `tests`, `references`, `*/SKILL.md`, `CLAUDE.md`, `CHANGELOG.md` and `docs/pipeline-notes.md` prints only `tools/round_close.py:3973`, so no test pins that refusal today, and IMPL-1 keeps it byte-identical. `git grep -n -e "no queued root or effect source" -e "omit it from --outcome" -e toolchain-rules -e toolchain_rules` over `tools`, `tests`, `references`, `*/SKILL.md`, `install.sh` and `CLAUDE.md` prints nothing. No test pins a `sweep` removal reason such as `uncited regenerable checkout`.
  - Pinned text for v59. `git grep -n -F` over `tests`, `tools`, `references`, `*/SKILL.md`, `CLAUDE.md`, `AGENTS.md`, `README.md`, `docs/pipeline-notes.md`, `brain-memory` and `install.sh`:
    - `46 KB`, `Size is not measured`, `10 000`, `Dashboards contain`, `Cockpit-Guide`, `Mail_threads`, `Pitfalls that will waste`, `MCP when you do not`, `Two measures per core file` and `grep -hoE` each name only `brain-memory/SKILL.md`;
    - `## Active`, `## Superseded-by` and `three derived slices` name only `memory-curate/SKILL.md`, plus `DERIVED_SLICE_HEADINGS` in `tests/test_memory_curate_terminal_gate.py` for the two headings;
    - `ALLOWED_STATES` names only `brain-memory/setup/session_quality.py`;
    - `niedozwolona para` names `session_quality.py`, the bad-pair fixture note and `tests/test_brain_memory_contract.py`'s assertion over that note, whose pair stays refused;
    - `grep -cE` also names two lines of `tests/test_report_content_contract.py`, inside fixture text about other commands, and `measured 2026-08-19` also names `references/memory-schema.md`, which no card changes, and the synthetic exemption reasons of `tests/test_skill_payload_budget.py`.

    So the only test that pins a v59 string is the slice tuple IMPL-11 changes. Its revert checks are in IMPL-11's Reading.
  - Pinned text for v60, v61 and v62, by `git grep -l -F` over `tests`, `tools`, `references`, `*/SKILL.md` and `CLAUDE.md`:
    - `clone whose source chain ends`, `regenerable clone a committed artifact names`, `_free_source_chains` and `freed_by` name nothing, and `uncited regenerable checkout` names only `tools/evidence_retention.py`;
    - `guide-plan-ownership-overlap` and `PLAN_OVERLAP_SCHEMA` name nothing. `both claim` names `learn-project/SKILL.md` and two contract modules, in another sense. `declare`'s scope message `guide plan does not admit every path its final cards require` names only `tools/round_evidence.py`, and IMPL-14 keeps it for scope refusals. The CLI's scope sentence, which the tool writes as two literals, is pinned once: `test_the_dry_run_cli_exits_on_the_guide_rather_than_on_the_round` (`tests/test_round_evidence.py:4827`) asserts `does not admit every path its cards require` for a one-agent scope refusal, which IMPL-14 keeps;
    - over the same paths plus `AGENTS.md`, `README.md` and `brain-memory/`, `brain-memory/config.json` names `AGENTS.md`, `CLAUDE.md`, the setup README, `doctor.sh`, the two hook templates, `uninstall.sh`, `memory-curate/SKILL.md`, `README.md` and one doctor fixture in `tests/test_brain_memory_contract.py`. All of them except the two lines IMPL-15 and IMPL-17 change describe the legacy fallback, which v62 keeps. `Resolve the vault exactly as` names only `memory-curate/SKILL.md`, and `before treating Current State as current` only `brain-memory/SKILL.md`. `recall_defects` and `test_snapshot_date_is_compared_against_updated_with_a_consequence` read `Compare `snapshot_date` against `updated:``, which IMPL-16 keeps.
  - Git calls. The one test that patches `round_close.git`, `test_a_failed_staging_unstages_and_removes_what_it_created` in `tests/test_round_close.py`, wraps `ledger-init` and never reaches the replay. `git grep -n 'resume/outcome-' -- tests` prints nothing. The Git-process counter `_count_git_processes` in `tests/test_round_evidence.py` counts collection-path calls only. So IMPL-1's one added `git log` per non-scoped closing moves no recorded count, and IMPL-14 adds no Git call.
  - Git calls of the sweep. IMPL-13 adds one `for-each-ref --contains` call per chain link, and eight tests in `tests/test_evidence_retention.py` count `--contains` queries. Seven of them read `_checkout_info`, which IMPL-13 leaves byte-identical. The eighth, `test_a_clone_tag_the_source_holds_costs_no_containment_query`, counts them through `classify` and expects none. Its fixture frees no clone, so the chain read never runs, and with all eight prototypes it passes by name (`Ran 13 tests` beside `InstalledToolkitRecipeSweepTests`, `OK`). IMPL-13's Definition of Done names it.
  - The census `step_ownership_defects` (`tests/test_continuous_mode_contract.py`) requires a step for every shipped tool. IMPL-3 adds no tool module, and `review-cycle/SKILL.md`'s launch row already names `tools/workflow_codex.py`. IMPL-7, IMPL-13, IMPL-14 and v59's and v62's cards add none either. With the eight prototypes applied, `python3 -m unittest tests.test_continuous_mode_contract` exits 0, `Ran 62 tests`, `OK`.
  - The prose sweep `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes with the eight prototypes applied, inside the whole module (`Ran 132 tests`, `OK`). In the first pass it also passed with IMPL-1's fourth case added. v59's, v60's and v61's new tests and IMPL-15's and IMPL-17's compare exit statuses, counts, sets and whole lines with `assertEqual`. IMPL-16's one `assertIn` over the skill's text is declared `@assertion_subject(PROSE_CONTRACT_SUBJECT)`, as v62's prototype declares it, so the sweep counts none of them.
  - Every `SKILL.md` sweep reads v59's and v62's skill files, and four of those modules read `README.md`. With the eight prototypes applied, each module that holds one passes whole: `tests.test_skill_behaviour` (`Ran 294 tests`), `tests.test_version_consistency` (32), `tests.test_project_context_contract` (23), `tests.test_tests_review_contract` (83), `tests.test_artifact_roots` (3), `tests.test_falsifiable_card_contract` (216, `OK (skipped=2)`), `tests.test_context_budget_rerecord` (27), `tests.test_lightweight_contract` (132), `tests.test_dependency_contract` (22) and `tests.test_runtime_execution_contract` (341, `OK (skipped=1)`). The one sweep in `tests.test_lifecycle_gate_dispatch`, `InstalledToolkitRecipeSweepTests`, passes by name (`Ran 12 tests` of the 13 above). `tests.test_gate_reader_scope_contract` passes whole too (25, `OK (skipped=1)`).
  - The new cards' own readers pass whole with the eight prototypes applied: `tests.test_brain_memory_contract` (`Ran 71 tests`), `tests.test_memory_curate_terminal_gate` (22), `tests.test_brain_memory_setup_contract` (31), `tests.test_dependency_contract` (22), `tests.test_evidence_retention` (77), `tests.test_round_evidence` (223) and `tests.test_measurement_corrections` (15).
  - With the eight prototypes applied, `python3 -m ruff format --check` (`16 files already formatted`) and `python3 -m ruff check` (`All checks passed!`) pass over the sixteen changed Python files. `python3 -m mypy tools/round_close.py tools/workflow_codex.py tools/evidence_retention.py tools/wave_driver.py tools/round_evidence.py` reads `Success: no issues found in 5 source files`. `brain-memory/setup/session_quality.py` lies outside `pyproject.toml`'s mypy `files` (`tools`, `references`, `tools/codex`), so ruff is its only static gate.
- Relation 4 (a card whose subject exists only after a sibling's removal): none. IMPL-10, IMPL-11 and IMPL-12 remove text, IMPL-15 and IMPL-17 remove a restated path and IMPL-13 replaces IMPL-5's reason lookup. No sibling's subject is something that exists only after one of those removals: IMPL-13's subject, the chained clones, exists before IMPL-5 lands, and IMPL-13 follows IMPL-5 by dependency in one agent.
- No pair of Definition-of-Done claims is mutually unsatisfiable. Four existing cards' texts were reworded in this pass so that a sibling's change cannot falsify them (`## Triage notes`):
  - IMPL-2's guard fires only once the queue is drained, which IMPL-1's cases never reach.
  - IMPL-1's admitted set equals the lineage for every source with no trailered ref of its own. That covers every root of the 16.12.0 package and every root of this one. `git log --fixed-strings --grep='Inline-repair: '` lists eleven trailered commits at the planning base, and none names a ref of the eight sources.
  - IMPL-3 and IMPL-4 add different sentences and different clauses.
  - IMPL-5 frees only clones, and IMPL-6 makes a killed gate clone clean, which leaves it regenerable rather than kept.
  - IMPL-5 and IMPL-13 share a rule. The third pass's IMPL-5 said that every other checkout keeps its planning-base classification, which IMPL-13's chained clones would falsify. IMPL-5's claim now excepts exactly the clones IMPL-13 frees, and IMPL-13 keeps IMPL-5's reason string. IMPL-5's five-checkout fixture holds no chained clone, so its tests pass beside IMPL-13's: with all eight prototypes `tests.test_evidence_retention` passes whole (`Ran 77 tests`).
  - IMPL-7's claim, that a non-final zero-byte wave closes, concerns `close`, which no other card's claim reads. IMPL-6 moves the e2e fixture, which drives no such wave. IMPL-14 changes `declare`, which `prepare` runs, and the route probe's two waves have one agent each, so it reads the same with all eight prototypes. IMPL-7's claims on `tests.test_skill_behaviour`, `tests.test_version_consistency` and `tests.test_project_context_contract` hold beside v59's and v62's skill edits, because those modules pass with all eight prototypes. IMPL-7's step 5 now forbids its own commit to touch `tools/round_evidence.py`, which IMPL-14 changes.
  - IMPL-8's measures and IMPL-10's bullet share the evergreen section. IMPL-10's new bullet carries no `bash` block and no `### ` heading, so IMPL-8's test still finds exactly three blocks there. With the eight prototypes `EvergreenMeasureTests` passes.
  - IMPL-9 admits two pairs, and three refused pairs plus the fixture's `implementation-guide / verified` stay refused, so its new refusal test and `test_disallowed_record_type_delivery_state_pair_fails` both hold.
  - IMPL-11's module reads `brain-memory/SKILL.md`'s RECALL. `recall_defects` needs `*before* retrieval`, `bounded query slice` and `lexical search` in the lookup, plus two supersession sentences and `Compare `snapshot_date` against `updated:``. IMPL-10, IMPL-12 and IMPL-16 rewrite none of them, and IMPL-16 keeps the comparison's opening words. With the eight prototypes the module passes.
  - IMPL-11 and IMPL-15 both rewrite `memory-curate/SKILL.md`. The third pass's IMPL-11 said that no other line of the file changes, which IMPL-15's `## Scope` sentence would falsify. IMPL-11's claim now excepts that one sentence, and its tuple claim speaks of existing test bodies, beside which IMPL-15 adds a class. IMPL-15's test reads every `*/config.json` the file names, and IMPL-11's new text names none.
  - IMPL-16 and IMPL-10 and IMPL-12 rewrite three adjacent steps of RECALL. IMPL-10's and IMPL-12's greps count strings IMPL-16's text does not contain, and IMPL-16's test reads the lookup they rewrite, which still holds its sentence. With the eight prototypes all three readings hold.
  - IMPL-14's claims concern `plan_admission`, `declare` and the CLI, which no other card's claim reads. This guide's own wave passes IMPL-14's check: the prototype's `plan-admission --wave 1` over the final guide exits 0 with no refusal (`## Subject history and triage`, plan admission).
  - IMPL-17 changes `README.md`, and four other modules read that file. None of them reads `## Shared brain memory`, and all four pass whole with all eight prototypes.

One wave therefore holds all seventeen cards in seven agents.

Plan admission. `python3 tools/round_evidence.py plan-admission --guide docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md --wave 1` was run over the final guide, staged in `clone` at the planning base, after the last card edit. It exits 0 with `refusals: []` and the seven agents. With v61's prototype applied (`probe-fix`) the same command over the same bytes exits 0 with no refusal too, so this guide's wave passes the check IMPL-14 delivers. IMPL-14's Reading records that command's negative control: a copy whose Agent 7 also claims `tools/` is admitted by the planning base's tool and refused four times by v61's. The plan declares one admission, so no `## Plan dry run` is owed.

Wall clock, for sizing only; no card is measured against it. The baseline gate spent:
- 189.1 s in `tests.test_round_close_outcome_resume` (41 tests);
- 249.5 s in `tests.test_workflow_codex` (64 tests);
- 140.5 s in `tests.test_runtime_execution_contract` (341 tests);
- 63.2 s in `tests.test_evidence_retention` (73 tests);
- 1,179.7 s in `tests.test_delivery_flow_e2e` (18 tests), against the runner's 1,800 s module bound;
- 1,109.1 s in `tests.test_wave_driver` (271 tests);
- 89.0 s in `tests.test_brain_memory_contract` (67 tests) and 0.8 s in `tests.test_memory_curate_terminal_gate` (19 tests);
- 398.8 s in `tests.test_round_evidence` (221 tests) and 19.8 s in `tests.test_measurement_corrections` (15 tests);
- 4.8 s in `tests.test_dependency_contract`, 1.7 s in `tests.test_version_consistency`, 2.1 s in `tests.test_tests_review_contract` and 57.3 s in `tests.test_lightweight_contract`, the four modules outside Agent 6 that read `README.md`.

This pass's package readings took 78 s to 206 s each, the third pass's 71 s to 173 s, the second pass's 70 s to 132 s and the first pass's 78 s to 287 s.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`. The cards' own readings and tests are their measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: one guide over v53, v54 and v55, every finding carded, released as 16.12.4 under G-162. It replaces G-169's single-source plan.
- `docs/audits/operator-decisions-20261104-1205-v55-joins-16124.md#G-176`: v55 joins in its narrow `CR-01` form, which relaxes G-69's closed-run and citation clauses only for the shape the finding names. "The one existing assertion it changes may change." The review's question 2 (control clones freed through their source chain) and question 4 (an exception to the wave-machinery freeze for `close-round --final`'s `final-clone`) were deferred there, and G-183 and G-184 answer them (below).
- `docs/audits/operator-decisions-20261104-1350-v57-joins-16124.md#G-179`: v57 joins the one 16.12.4 guide of G-175 as a fourth root, with `CR-01` carded, delivered, verified and released as 16.12.4 under G-162. The uncommitted three-root guide is re-planned, not committed in its three-root form. The review's second question, whether the consumer reports its card `skipped` now or waits for 16.12.4, is the consumer operator's own decision and is relayed to that session.
- `docs/audits/operator-decisions-20261104-1545-v59-joins-16124.md#G-182`: v59 joins the one 16.12.4 guide as a fifth root, `CR-01` to `CR-05` carded, delivered, verified and released as 16.12.4 under G-162, and no vault file is changed by the delivery. The review's first question is answered by its own boundary: the toolkit changes the validator, and the vault manifest's pair sentence is vault text the curator owns, relayed to that session. Its third question (pointer-only index rows) and fourth (`memory-curate`'s legacy config path and RECALL's `snapshot_date` comparison) were deferred there, and G-187 and G-188 answer them (below).
- `docs/audits/operator-decisions-20261104-1605-deferred-decisions-walkthrough-2.md` answers the deferred 16.12.x questions:
  - `#G-183`: the sweep also frees an owner's control clones whose source chain ends at a committed-cited clone of the swept repository (v55 question 2), through a scoped `/pragmatic-review` admitted into 16.12.4. That review is v60, carded as IMPL-13;
  - `#G-184`: `close-round --final` does not delete its `final-clone` (v55 question 4). The wave-machinery freeze holds, and the sweep removes the clone when its run closes;
  - `#G-185`: guide plan admission refuses a wave whose agents claim overlapping files (v56's dropped refusal, G-177), through a scoped `/pragmatic-review` admitted into 16.12.4. That review is v61, carded as IMPL-14;
  - `#G-186`: no new rule for a card-file fix found at a consumer's integration (v58 question 2);
  - `#G-187`: session-index rows do not become pointer-only (v59 question 3). The "What it settles" column stays, and v59 `CR-04`, IMPL-11 here, is the index cut;
  - `#G-188`: `memory-curate`'s legacy config path and RECALL's `snapshot_date` comparison (v59 question 4) are reviewed now, through a scoped `/pragmatic-review` whose findings join 16.12.4. That review is v62, carded as IMPL-15 to IMPL-17;
  - `#G-189`: a host setting for cross-session messages, which no card reads.
- `docs/audits/operator-decisions-20261104-1700-v60-v62-join-16124.md#G-190`: v60, v61 and v62 join the one 16.12.4 guide as roots six to eight, every finding carded beside the five earlier roots, delivered, verified and released as 16.12.4 under G-162. Its context settles the reviews' open questions by their own proposals:
  - v61's directory-prefix overlap stays (0 of 259 committed waves refused);
  - `launch_preconditions.overlapping_paths` stays separate;
  - `declare` refuses a full-wave launch of a committed overlapping guide, while a single-claimant `--cards` run stays admitted;
  - v62 `CR-02` conditions the comparison rather than deleting it (v62's Q1).

  G-190 also records that v60 and v61 lie outside the inline bound and that v62 shares files and hunks with v59's card, which answers v62's Q2 (the route) with a card. Its `/add-to-cycle` read found nothing staged and no wave, close-round or protected owner in flight.
- `docs/audits/operator-decisions-20261104-1240-v56-inline-admission.md#G-177` and `docs/audits/operator-decisions-20261104-1255-v56-inline-landed.md#G-178`: v56 `CR-01` was repaired inline (`af35c9fe`) and closed `landed`, outside this guide. IMPL-7's writer keeps that repair. G-177's deferred question, a guide-time refusal of overlapping agent `files:` within one wave, is answered by G-185, and IMPL-14 cards it.
- `docs/audits/operator-decisions-20261104-1455-v58-inline-admission.md#G-180` and `docs/audits/operator-decisions-20261104-1510-v58-inline-landed.md#G-181`: v58 `CR-01` was repaired inline (`12134a07`, the writer brief's `## Test scope` sentence in `render_brief`) and closed `landed`, outside this guide. IMPL-7's writer keeps that repair too. v58's second question is answered by G-186 (below).
- `docs/audits/operator-decisions-20261104-1000-v53-admission.md#G-169`: v53 admitted into 16.12.4, the planner taking the review's recommended defaults on its open questions.
- `docs/audits/operator-decisions-20261104-1015-deferred-decisions-walkthrough.md`:
  - `#G-170`: the Codex toolchain rule stays whole-program;
  - `#G-171`: inline-landed re-reads are optional measured refs in a closing outcome;
  - `#G-172`: no mandatory-path edit for the per-command escalation;
  - `#G-173`: a toolkit command writes or refreshes the rules file from declared program paths;
  - `#G-174`: the code wins, and the documentation says so.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: the coordinator releases patch versions without asking again, and every other decision is deferred to the operator.
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`: economy and standard implementation under this session's invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261104-0530-v51-cr01-inline-landed.md#G-165` and `docs/audits/operator-decisions-20261103-1325-impl2-answer-and-v47-inline-repair.md#G-158` are the two inline `landed` rows whose closing re-reads are the production cases of IMPL-1 and IMPL-2.

Choices the sources left to the planner, taken here and not operator decisions:
- **v53 `CR-02`'s message is the four-line form.** It is the prototype's `resume/outcome: no queued root or effect source is left for {path}; omit it from --outcome`, not v53's terser two-line alternative `resume/outcome: nothing queued for {path}; omit it`. The inline bound that made the shorter form attractive does not bind a card, and G-169 takes the review's recommended default.
- **Re-reads stay optional** (G-171). A trailered ref widens what a root's closing outcome may measure, and none becomes required. v53 rejects requiring them, because that would refuse committed closings that never re-read their row.
- **No sentence is added to `references/inline-repair.md`.** v53's `## Priced and kept` keeps the **Independence** sentence as it stands, and its dropped additive recommendation drops the placement sentence. `CR-02`'s refusal carries that half where the orchestrator reads it.
- **IMPL-1's test adds one case to the prototype's three.** The source's mechanism reads trailers reachable from the report's adding commit, and its three cases still pass when the read starts at `HEAD`. The fourth case, a trailer committed after the report, admits nothing. It pins the recommendation's own qualifier and is not a narrower target. At planning it passed under the prototype and failed with the read's tip moved to `head` (IMPL-1's Reading).
- **v54 `CR-01` keeps the source's header line.** The command writes a one-line comment header, so the file it renders equals the installed file's rule lines but not its four hand-written comment lines. v54's `## Priced and kept` row accepts that the first refresh replaces that header. IMPL-3's production reading therefore compares rule lines, not whole files. A comment is not policy, and the reviewer's `codex execpolicy check` gave the same decision for all six probe commands against both files (v54 `test.log`, Probe R).
- **v54's two sentences go in the on-demand file only.** `references/runtime-execution.md` and its `EXECUTOR_LIFETIME_FRAGMENTS` needles stay byte-identical. G-172 rules out a mandatory-path edit, and G-175's register answers v54's open question 1 with no.
- **v55 `CR-02` takes the prototype's form with its own test.** That form is +19/−1, not the +2/−1 form without a separate revert-checkable test, because that test is v55's `Read how`.
- **v57 `CR-01` takes the prototype's form.** It is one condition in `close`, with the `--final` arm, `no_writer_commit`, `NO_WRITER_COMMIT_EXIT`, the step detail and `close-round`'s blocked handover note left as they are. v57 dropped four additions: a native `OK — measure-only` declaration, a `--final` stop that reads earlier collections, a reworded handover note and a `launch-verify` re-measure route. The card adds none of them.
- **v57's prose keeps the prototype's wording.** The `start-impl/SKILL.md` sentence stays byte-neutral, and the `CLAUDE.md` sentence grows by 10 B.
- **IMPL-7's production reading is the review's own fixture readings**, as the coordinator's brief sets: the regression test, the `--final` arm's test, and the route probe on the e2e fixture, all re-run at the planning base. The reviewer never committed the route probe's module. Its source sits in v57's `test.log` with its SHA-256, so the reading rebuilds it in a scratch clone.
- **Five agents in one wave.** File ownership makes five components, and nothing else orders them. If one delegated workstream is refused, the others stay admitted.
- **The live dry sweep and the route probe are recorded and not reading leads.** `close-round --final` runs every reading lead of a card's `#### Reading at guide time` through `/bin/sh -c`. The coordinator's brief leaves a live-roots run to the verifier, and the route probe writes a module into the checkout it runs in. So IMPL-5's live reading and IMPL-7's route probe are written as plain bullets that no lead pattern matches.
- **v59's cards take their per-finding prototypes' forms.** Each card follows its own `fix-CR-0n.patch`, and together they equal `fix.patch`. v59 `CR-01` adds no English month names, because no core heading uses one, and no third measure. Its priced residue stays: a vintage date written in a second notation in a heading counts twice, and such a heading already fails measure 2. v59 `CR-02` admits exactly `implementation / verified` and `configuration / deployed`, and the alternatives its row rejects stay rejected.
- **IMPL-10 to IMPL-12 add no test.** Their sources propose none. A test pinning that prose is absent would be a new prose assertion, because `_PROSE_PRESENCE_METHODS` in `tests/test_lightweight_contract.py` holds `assertNotIn` and `assertNotRegex` as well as `assertIn`. Each card's grep reading is revert-checkable on its own. IMPL-11 changes the one tuple that pins the surviving slice, so its test change is not add-only.
- **No planning or delivery reading opens the vault.** G-182 changes no vault file. The operator's standing rule is that a session launched with a Plumbrule writer or stage brief does not read the vault, and every writer, verifier and outcome owner here is such a session. The vault is also synced and edited by its curator, so a live count is not a stable observable. v59's production readings are therefore its fixtures, which carry the vault's own shapes: the reviewer's headings and the two pairs that four honest notes hold. The reviewer's read-only vault readings are carried from v59's `test.log` as data. The live re-reads are the curator's: `memory-curate` Phase 4 over the core files, the next Phase 1 refresh, and `doctor.sh --session-quality` over the corpus.
- **The toolkit's fixture-vault manifest stays as it is.** `tests/fixtures/brain-memory/contract3-vault/AI/Sessions/__manifest.md` copies an older form of the vault's pair sentence as fixture prose. No test reads that sentence, and v59's prototype leaves the file, so IMPL-9 does too. The vault's own sentence is the curator's (G-182).
- **v60 `CR-01` takes the prototype's form.** One fixpoint, `_free_source_chains`, runs over the classified rows before `_keep_borrowed`. Each freed row carries a `freed_by` tag that `sweep` reports as its reason, in place of v55's `row.get("cited")` lookup, so v55's own reason string is unchanged. Its three rejected alternatives stay rejected (any clean chain end; re-deriving every local tip; a second `_checkout_info` pass), and its three dropped additions are not added.
- **v60's correction of v55's figure is carried into IMPL-5.** v55's report counted 16 clones (1.35 GB) for its rule. v60 re-measured 15 (1.27 GB) on the same listing, because v55's replay compared unnormalized origins: `c23-1612-20261103/outcome-target-12` is borrowed by two clones whose origin is spelled `…/outcome/../../../outcome-target-12`. The tool resolves the path, so v55's patch is right and only its figure was one high. IMPL-5's Context and `## Open at planning` now quote both.
- **v61 `CR-01` takes the prototype's form with G-190's answers.** The pairwise check runs over the agents the launch runs, through `wave_card_subset`, with `outside_ownership` as its predicate in both directions and the narrower path reported. A `dir/` claim beside a file under it overlaps, which is stricter than `collect` and measured to refuse no committed wave. No prose changes: `impl-guide/SKILL.md` Step 4, item 1, states the rule, the refusal names its own fix, and v61 drops the two mandatory-path clauses it priced. `launch_preconditions.overlapping_paths` and `collect`'s refusal stay as they are.
- **v62 takes the prototype's form, and its two questions are G-190's.** `CR-02` conditions the comparison rather than deleting it (Q1), and all three findings are carded in Agent 6 rather than repaired inline (Q2). `CR-03`'s README sentence is the pointer form of v62's final patch, not the earlier corrected-path form its `test.log` records before the `FINAL fix.patch` heading. `doctor.sh`'s and the hook templates' legacy fallback, `_current_state_status` and the `AGENTS.md` and `CLAUDE.md` paragraphs stay, as v62 prices them.
- **Four existing card texts are reworded, so that no card's claim is falsified by a sibling's change.** IMPL-5's Definition of Done excepts the clones IMPL-13 frees. IMPL-11's excepts IMPL-15's `## Scope` sentence, and its tuple claim speaks of existing test bodies. IMPL-7's step 5 and IMPL-8's step 4 now scope their "leave byte-identical" lists to the card's own commits, because IMPL-14 changes `tools/round_evidence.py` and IMPL-15 and IMPL-16 change `memory-curate/SKILL.md` and RECALL. IMPL-10's and IMPL-12's ownership sentences name IMPL-16, and IMPL-5's, IMPL-10's and IMPL-12's `Blocks:` lines name their new dependants. Beyond that, the twelve cards' re-run blocks now cite this planning base, the eight prototypes and this pass's clones and timings. The workstream names of Agents 3 and 6 now include the new cards, and the Test baseline lines count twenty-four changed gate inputs. None of their values or production effects moves.
- **IMPL-14's production reading includes this guide.** At the round's result commit, `plan-admission` over this guide's own wave runs the delivered check over a seven-agent plan that a later replay or `declare --cards` run reads. It prints the same `exit 0` before and after the change, so it is a control that the new refusal admits a disjoint plan rather than an observable the card moves. The card's own reading is v61's, whose two tests move.
- **BC-6 now names both reasons and a dirty borrower.** With v55's rule alone, a control clone of the verification target, clean or dirty, keeps that target through `_keep_borrowed`, which is v60's finding. With IMPL-13 a clean one goes with it, and a dirty, held or worktree borrower still keeps the whole chain by design. So BC-6's live reading prints both lists and the run's kept reasons. A chain kept by a non-free borrower is recorded `not read`, never `achieved`, as a vanished target already was.

Source assumptions carried into the cards:
- IMPL-1: an `Inline-repair:` trailer is evidence of an inline repair of the ref it names, because only the dispatcher's `--commit-index --inline-repair` route writes it and the guard strips a `landed` row whose trailered commit leaves the bound. The card adds no `landed`-row lookup.
- IMPL-2, IMPL-4: an orchestrator that reads the refusal, or the sentence, takes the route it names. Both are display text, and that step is not testable here.
- IMPL-3: Codex loads `${CODEX_HOME:-~/.codex}/rules/*.rules` at launch and applies a `prefix_rule` with `decision="allow"` outside the seatbelt. G-166 and the reviewer measured that with `codex execpolicy check`. The card tests the file the command writes, not Codex.
- IMPL-5: a clean, regenerable clone of the swept repository that a committed artifact names carries no evidence of its own, because its bytes re-derive from the source and head that the citation and the removal record both keep.
- IMPL-6: ruff and `git status` honour the common `info/exclude` line `provision_kind` writes. v55's scratch run with ruff 0.16.2 is carried as data (its `test.log`, probe note).
- IMPL-7: a writer that returns complete over zero bytes on a non-final wave still meets the independent verifier, as a zero-byte writer beside a committing sibling does today. The card reads no writer's return.
- IMPL-8: the vault's core headings write dates in the three notations the pattern names. The reviewer found no core heading with an English month name, and read the same counts under `LANG=pl_PL.UTF-8` and `LC_ALL=C`. The card tests the commands, not the vault.
- IMPL-9: `_delivery_binding` keeps requiring a `verify` ref for `verified` and a `live` ref for `deployed`, so an admitted pair without that evidence still reads `unresolved`. The card leaves the binding byte-identical.
- IMPL-10, IMPL-12: an agent that reads RECALL follows its text. That is display text and not testable here.
- IMPL-11: nothing reads the two slices. `_index_status` reads only the index frontmatter, and `doctor.sh --retrieve` derives the active and superseded sets from the session files. That is the reviewer's measurement, carried.
- IMPL-13: a clean link that its own check found regenerable against its source, and whose head the chain end's `--repo` holds, re-derives from that `--repo` once the whole chain is gone. The toolkit's `git clone --shared` scratch clones carry only the head and the source's verified tip. A hand-made local branch on a commit only remote-tracking refs hold is v60's priced residue. A committed artifact names a chain end only after its owner finished, which v60 inherits from v55 and checked for every chain end it found.
- IMPL-14: an execution-plan agent's files cell is its claim on the paths it owns, and the plan, not the produced bytes, is what a guide can still change. `collect` keeps refusing a writer that strays outside a disjoint plan, over actual changed paths.
- IMPL-15, IMPL-17: an agent that reads the pointer follows it to `brain-memory/SKILL.md` `## Resolve the local vault first`, whose namespaced key a profiled setup writes. That is display text, and the cards test that neither file names a config the resolution section does not.
- IMPL-16: an agent that reads RECALL step 2 applies the comparison only when the frontmatter carries `snapshot_date`. That is display text, and the card tests the sentence.

## Open at planning

- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. If a commit changes any of the twenty-two files before the wave is prepared, the writer starts from the then-current HEAD and re-runs its card's Reading before editing.
- Since the first pass, the coordinator committed v56 (`ee388edf`) and `docs/audits/operator-decisions-20261104-1240-v56-inline-admission.md#G-177` (`8cb0ef8d`). It then committed v56 `CR-01`'s inline repair of `tools/wave_driver.py` and `tests/test_wave_driver.py` (`af35c9fe`) and its `landed` row G-178 (`d0d210b3`), then v57 (`a36bc150`) and G-179 (`ae4e5d2e`). Since the second pass it committed v58 (`6110c995`) and G-180 (`c4c886a6`), v58 `CR-01`'s inline repair of `tools/wave_driver.py` (`12134a07`) and its `landed` row G-181 (`4a3fb2d5`), then v59 (`4e21eb58`) and G-182 (`8ce6d2d2`). Since the third pass it committed only lifecycle documents: G-183 to G-189 (`4645fdcf`), v60 (`2d786194`), v61 (`782e1795`), v62 (`dcbb7d89`) and G-190 (`3e3b4327`). IMPL-7 owns both `tools/wave_driver.py` and `tests/test_wave_driver.py`. Its writer starts from the planning base, which carries `af35c9fe` and `12134a07`, and keeps `launch_verify`'s card normalisation, `LaunchVerifyTests.test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` and `render_brief`'s `## Test scope` sentence byte-identical.
- G-178's and G-181's `landed` rows are each re-read by a closing outcome of its own, over v56 and over v58, as v47's row was for the 16.12.0 package. Neither is a root of this package, so no `resume` of it names those outcomes. Once IMPL-2 lands, naming either on `--outcome` is refused by name.
- The parent cycle plan `docs/impl-guides/review-cycle-delivery-20261104-1215.md` and this package's live ledger are the coordinator's, written after this guide. Neither exists at the planning base. The coordinator set aside its three-root drafts of both, uncommitted, when G-179 admitted v57, this guide's four-root form when G-182 admitted v59, and its five-root form when G-190 admitted v60 to v62. None of them was committed.
- `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` stays open, outside this guide. Its subject is VAULT-04's index: its lag behind the corpus and the reverse supersession status it lacked when it was emitted. IMPL-11 stops Phase 1 from building `## Superseded-by`, on v59's reading that the bounded retrieval derives that direction from the session files. After the curator's next refresh, the index therefore carries no reverse supersession status by design. That is the shape of EFF-01's second proposed resolution, an operator decision that the index's reverse status lives only in retrieval. That decision, and EFF-01's lag readings, are the operator's (G-162), and this guide makes neither.
- EFF-01 also reads the Current State snapshot lag, from `snapshot_date` against `updated:`. v62 read that this host's `AI/Current-State.md` no longer carries `snapshot_date`, which the curator removed on 2026-11-04, and that `doctor.sh --retrieve` reports `snapshot_lag_days` as `null`. IMPL-16 conditions RECALL's comparison on the field's presence and leaves `_current_state_status` as it is. EFF-01's lag observable has no value on this vault until the field returns, and that is vault state, which no planning or delivery reading opens.
- The vault's own `AI/Sessions/__manifest.md` lists the legal pairs in prose ("Dozwolone pary"). After IMPL-9 the validator admits two pairs that sentence does not name, until the curator changes it. That is vault text, relayed to the curator's session (G-182). So is the vault manifest's `Sessions/__index.md` row, which names the three slices IMPL-11 reduces to one (v59 `CR-04`).
- The two slices leave `AI/Sessions/__index.md` only at the curator's next Phase 1 refresh, which is outside this delivery. IMPL-11 changes the instruction, not the index.
- IMPL-14 changes `declare`, which every `wave_driver.py prepare` runs. This round's wave is prepared with the planning base's toolkit, so the new refusal first reads this guide at the round's result commit, through IMPL-14's guide reading, and in any later replay or `--cards` launch. This guide's one wave passes it at planning (`## Subject history and triage`, plan admission).
- Once 16.12.4 ships, a consumer whose committed guide gives two agents of one wave one path can no longer launch that wave whole: `declare` refuses it before any writer starts. A `--cards` run that launches one claimant stays admitted, which is the per-card route the NOP consumer already runs since v56 (G-190). Telling that consumer is the coordinator's relay, as for v57.
- The consumer's round-3 `r3-w1` stays blocked until that consumer runs a toolkit carrying IMPL-7. Whether its card is reported `skipped` meanwhile is the consumer operator's decision (G-179).
- The 16.12.2 package stays short of `cycle_complete` until this round lands, because IMPL-1's production reading is its resume. The 16.12.0 package already completes with its five root outcomes (IMPL-2's Reading), and IMPL-2 makes the sixth argument a named refusal.
- IMPL-5's and IMPL-13's live dry sweep runs Git inside every checkout under this host's live roots. This planner did not run it, and no writer runs it. Its planning value is the coordinator's recorded dry sweep of 11:10 CET, applied through IMPL-13's two-reason parse: `exit 0 committed [] chained []`, with the run kept for `active-state`, `cited`, `open-handle` and `unregenerable-checkout`.
  - Today that sweep has nothing to free in `c23-1612-20261103`. `find` lists ten checkouts in the run besides this planner's clones, and `git grep` over `main` (`9b061985`, which `git rev-parse main` still reads at the planning base) names only one of them, the frozen Asystent clone, whose source is a consumer repository.
  - v55's report counted 16 clones (1.35 GB) for its rule on the coordinator's pre-removal listing, and v60 re-measured 15 (1.27 GB) on the same listing (`## Triage notes`). With the chain rule, v60's replay counts 43 clones (3.56 GB) at citations of `ada44baa` and 46 (3.80 GB) at citations of `4645fdcf`. v55's `removed-by-hand.txt` lists 42 and 45 of them among the checkouts the coordinator removed by hand on 2026-11-04.
  - After the 16.12.4 release, `main` carries this round's verification report, which names its own clean target clone. That clone, and every clean clone chained to it, is what BC-6 expects the dry sweep to free. A dirty, held or worktree borrower of that chain keeps all of it by design, which BC-6 records as `not read`.
- The installed `~/.codex/rules/plumbrule-toolchain.rules` is never written during delivery. Refreshing it with the new command after the release is an operator act under G-173.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.4) and `CHANGELOG.md` change at the release step, after the seventeen cards are verified and `CLAUDE.md`'s readers run (G-162). IMPL-7's one `CLAUDE.md` sentence lands with the round, before that step.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base, `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` among them;
- every `## Priced and kept` row of the eight sources: for v60, `_keep_borrowed` over dirty owner scratch clones, head-only `--repo` reachability, cross-run removal order and the inherited finished-owner assumption; for v61, `collect`'s refusal, `launch_preconditions.overlapping_paths`, the directory-prefix half and `wave_card_subset` inside `plan_admission`; for v62, `_current_state_status`, the legacy fallbacks and the `AGENTS.md` and `CLAUDE.md` paragraphs;
- every dropped additive recommendation of the eight, v59's R3 to R7 halves and v61's two mandatory-path clauses included;
- v53's rejected alternatives, the alternatives v59 `CR-02` rejects and v60's three rejected alternatives;
- v54's open question 1;
- v55's question 4, answered by G-184, which changes nothing; its question 2 is IMPL-13;
- v57's second question, which is the consumer operator's (G-179);
- v59's third question, answered by G-187, which changes nothing; its fourth is IMPL-15 to IMPL-17;
- G-186, which adds no rule; G-185 is IMPL-14;
- the vault's `AI/Sessions/__manifest.md`, `AI/Sessions/__index.md` and `AI/Current-State.md`, which are the curator's (G-182);
- v56 and v58, each repaired inline and closed `landed` (G-178, G-181).

So no card of this guide changes these files: `references/inline-repair.md`, `references/finding_guard.py`, `references/review-cycle-phase-contract.py`, `references/runtime-execution.md`, `references/memory-schema.md`, `install.sh`, `impl-guide/SKILL.md`, `review-cycle/SKILL.md`, `AGENTS.md`, `tools/delegated_routing.py`, `tools/protected_workspace.py`, `tools/concurrent_test_run.py`, `tools/inner_redispatch.py`, `tools/report_preflight.py`, `tools/launch_preconditions.py`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/setup.sh`, `brain-memory/setup/README.md`, `brain-memory/setup/uninstall.sh`, the two `SessionStart` hook templates under `brain-memory/setup/templates/` and the fixture vaults under `tests/fixtures/brain-memory/`. No card changes the writer brief text `workflow_codex.executor_text` or the delegated `OK — measure-only` route either. The other changes to `tools/wave_driver.py` that 16.12.4 carries are v56 `CR-01`'s and v58 `CR-01`'s inline repairs (`af35c9fe`, G-177 and G-178; `12134a07`, G-180 and G-181). Both are already at the planning base, and IMPL-7 keeps them.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v53.md#CR-01` | `round_close._replay_outcome_group`, called through `_ClosingOutcomeReplay.replay` by `resume_machine` for every closing-outcome replay: `round_close.py resume` (`resume`) and `observe --outcome` (`_validate_observation_targets`), `round_evidence.py repair-preflight` (`repair_preflight`), `wave_driver.py launch-outcome` (`_validate_outcome_observation`), `terminal_owner._subject`, `observation_correction.correct` and `outcome_measurement_recovery._replay_eligibility`. The trailer it reads is written by `lifecycle_gate_dispatch.py --commit-index --inline-repair`. A refusal reaches the operator as `round close blocked: …` with exit 1. IMPL-1, Agent 1 | v53 `CR-01` reading, on IMPL-1's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v53.md#CR-02` | The same function's per-report loop, before it reads the next queued source, reached through the same callers. `main` prints the refusal as `round close blocked: …` and exits 1. IMPL-2, Agent 1 | v53 `CR-02` reading and the 16.12.0 six-outcome reading, on IMPL-2's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v54.md#CR-01` | The operator, on the host, runs `python3 <resolved-toolkit>/tools/workflow_codex.py toolchain-rules --program <program> …`, which `references/implementation-report-authorship.md` names. It writes `${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules`, which Codex loads at launch and which `workflow_codex.executor_text` names in every delegated Codex writer brief. IMPL-3, Agent 2 | v54 `CR-01` reading and the installed-file rule-line reading, on IMPL-3's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v54.md#CR-02` | The orchestrator reads `references/implementation-report-authorship.md` `### Prepare and retain` when it chooses `wave_driver.py prepare`'s flags. `wave_driver.prepare` and `delegated_routing.executor_choice_proof` already take the native route the sentence names, and both stay unchanged. IMPL-4, Agent 2 | v54 `CR-02` reading, on IMPL-4's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v55.md#CR-01` | `evidence_retention.classify`, called by `list`, `prune` and `sweep`. `sweep` is what `/session-wrap-up` runs dry and then applied, and what the operator runs. A freed clone appears in the dry `sweep`'s `evidence-runs` step with its reason, and `--apply` removes it, keeping its `head` and `source` in the removal record. IMPL-5, Agent 3 | v55 `CR-01` reading on IMPL-5's Definition of Done, and the live dry sweep of BC-6 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v55.md#CR-02` | `DeliveryFlowE2ETests.setUpClass` in the published gate, which `tools/concurrent_test_run.py` runs as one module under its 1,800 s bound. The fixture lands under `<checkout>/.plumbrule/tmp.noindex/scratch/`, which the common `info/exclude` excludes, so a killed run leaves the gate clone's `git status`, `ruff format --check .` and `_checkout_info` clean. IMPL-6, Agent 4 | v55 `CR-02` reading, on IMPL-6's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v57.md#CR-01` | `wave_driver.close`, which `close-round` runs as its `close` step for every native wave, and which `wave_driver.py close` runs directly. It computes `blocked` from `no_writer_commit` over the wave's captures before any close step. With IMPL-7 it blocks only under `--final`. A non-final wave of that shape runs `CLOSE_STEPS`, and `collect` writes the zero-byte writer's receipt into the run's `collect.json`. `launch-verify` and `before-verifier` then read it as the card's receipt. The orchestrator reads the rule in `start-impl/SKILL.md`, and `CLAUDE.md` restates it. IMPL-7, Agent 5 | v57 `CR-01` reading and the route probe, on IMPL-7's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v59.md#CR-01` | The two measure commands that `brain-memory/SKILL.md` `### The evergreen files: one vintage, no inline history` prints. `memory-curate` Phase 4 re-reads exactly these against each core file and reports the number per file, and `brain-memory`'s UPDATE core mode consolidates a file over a ceiling. An agent runs the commands as printed, so no tool owns a second copy. IMPL-8, Agent 6 | v59 `CR-01` reading, on IMPL-8's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v59.md#CR-02` | `session_quality.py`'s pair check, which reads `ALLOWED_STATES` for every note `doctor.sh --session-quality` lints. That runs at write time with `--note <basename>`, from `brain-memory` SAVE and `/session-wrap-up`, and over the whole corpus when the curator runs it. A refused pair prints `FAIL sesja <note>: niedozwolona para record_type: <type> / delivery_state: <state>` and exits 1. `_delivery_binding` then derives the effective state from the note's provenance refs. IMPL-9, Agent 6 | v59 `CR-02` reading, on IMPL-9's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v59.md#CR-03` | `brain-memory/SKILL.md` RECALL step 1 and the evergreen section's size bullet, which every agent invoking `brain-memory` reads. The read bound that the bullet now names lives in `references/memory-schema.md` `### The shared vault — one bounded read`, which this card leaves byte-identical. IMPL-10, Agent 6 | v59 `CR-03` reading, on IMPL-10's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v59.md#CR-04` | `memory-curate/SKILL.md` `## Phase 1 — the index`, which `/memory-curate` follows when it rebuilds `AI/Sessions/__index.md`. The bounded retrieval, `doctor.sh --retrieve` through `session_quality.retrieve`, reads only the index frontmatter (`_index_status`, `body_read: False`). It derives the active and superseded sets from the session files itself, so no tool reads the slices. IMPL-11, Agent 6 | v59 `CR-04` reading and `tests.test_memory_curate_terminal_gate`, on IMPL-11's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v59.md#CR-05` | `brain-memory/SKILL.md` RECALL step 4 and `### Pitfalls that will waste your time`, which every agent invoking `brain-memory` reads. The availability check that step 4 then names stays in `### Using the MCP`, unchanged. IMPL-12, Agent 6 | v59 `CR-05` reading, on IMPL-12's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v60.md#CR-01` | `evidence_retention.classify`, called by `list`, `prune` and `sweep`, after IMPL-5's `done` branch has recorded each freed clone as a chain end. `_free_source_chains` then frees every clean clone whose recorded source resolves to a chain end, before `_keep_borrowed` runs. The dry `sweep`'s `evidence-runs` step lists a freed link before its source, with the reason its `freed_by` tag carries, and `--apply` removes it, keeping its `head` and `source` in the removal record. `/session-wrap-up` and the operator run `sweep`. IMPL-13, Agent 3 | v60 `CR-01` reading on IMPL-13's Definition of Done, and the two-reason live dry sweep of BC-6 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v61.md#CR-01` | `round_evidence.plan_admission`, called by three entry points. The first is the `plan-admission` CLI, which `impl-guide` Step 6.5 runs before a guide is committed. The second is `declare`, which `wave_driver.py prepare` runs as a subprocess before any writer launches and `codex_wave.py` calls. The third is `round_close.package_surfaces`, which `replay` and `ledger-init` run over every wave. An overlapping pair prints `round evidence blocked: wave N: A and B both claim [...]. …` with exit 1 from the CLI, raises `OwnershipRefusal` with that reading from `declare` before `launch_pair`, and stops `package_surfaces` with `final execution-plan ownership refuses wave N`. IMPL-14, Agent 7 | v61 `CR-01` reading and this guide's own plan-admission reading, on IMPL-14's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v62.md#CR-01` | `memory-curate/SKILL.md` `## Scope`, the sentence `/memory-curate` follows before it reads or writes the vault. It now points at `brain-memory/SKILL.md` `## Resolve the local vault first`, whose namespaced key a profiled `setup.sh` writes and a vault move updates, by v62's two dry runs. IMPL-15, Agent 6 | v62 `CR-01` reading and `VaultResolutionPointerTests`, on IMPL-15's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v62.md#CR-02` | `brain-memory/SKILL.md` RECALL step 2, which every agent invoking `brain-memory` reads before it treats Current State as current. `session_quality._current_state_status`, the comparison's reader in `doctor.sh --retrieve`, stays unchanged. IMPL-16, Agent 6 | v62 `CR-02` reading and `test_the_snapshot_comparison_binds_only_while_the_field_exists`, on IMPL-16's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v62.md#CR-03` | `README.md` `## Shared brain memory`, the repository's front page for a reader installing the memory, which now points at `brain-memory/SKILL.md` for the resolution. IMPL-17, Agent 6 | v62 `CR-03` reading and `test_the_readme_names_no_config_brain_memory_does_not_read`, on IMPL-17's Definition of Done | Orchestrator integration owner |

Every leg of v53's two findings is code. The dispatcher writes the trailer, `git log` and `guard._inline_repair_trailers` read it, `_replay_outcome_group` compares, and `main` prints. v57's legs are code from the captures to `collect.json` and `launch-verify`, and v59 `CR-02`'s from the note's frontmatter through `ALLOWED_STATES` to `doctor.sh`'s exit status. v60's legs are code from the classified rows through `_free_source_chains` and `_keep_borrowed` to the sweep's removed list. v61's are code from the guide's plan text through `plan_admission` to the CLI's stderr, `declare`'s refusal and `package_surfaces`. Ten legs are not code:
- an orchestrator acting on IMPL-2's refusal, IMPL-4's sentence or IMPL-14's named fix, which is display;
- an orchestrator acting on IMPL-7's `start-impl/SKILL.md` sentence, which is display;
- Codex applying the rules file IMPL-3 writes, which G-166 measured;
- the live roots IMPL-5's and IMPL-13's sweep reads, which the closing outcome reads after the release;
- an agent running IMPL-8's printed commands over the vault's core files, which the curator's Phase 4 does;
- an agent following IMPL-10's, IMPL-11's and IMPL-12's text, which is display;
- an agent following IMPL-15's pointer before it curates, which is display;
- an agent applying IMPL-16's conditioned comparison, which is display;
- a reader following IMPL-17's README pointer, which is display;
- the vault's own manifest sentence, index and Current State frontmatter, which the curator changes (G-182).

Each card's Edge cases names its own.

## Cards

### IMPL-1: A root's closing outcome may also measure the root's own inline-landed refs, and the exact-cover refusal keeps everything else

**Source:** `docs/audits/pragmatic-review-report-v53.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — The closing-outcome replay admits an inline re-read and refuses an outcome past the queue
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_round_close_outcome_resume` 189.1 s; the seconds figure is retained only to size the run.

#### Context

`round_close.py resume` replays a cycle's committed closing outcomes through `_replay_outcome_group` in `tools/round_close.py`. For each report it takes the next queued source and reads the report's `## Measurements` rows. For a non-scoped closing it then checks `set(measured) != required`, where `required` holds every `machine.terminal_target_lineage` ref of that source. A mismatch refuses with `resume/outcome: measurements must cover exactly the source findings`.

`references/inline-repair.md` **Independence** says "the closing outcome re-reads every inline `landed` row". A root's finding that was repaired inline and closed `landed` before the package began is not in the lineage, so the root's own closing outcome is refused for re-reading it. That report is the only one that can hold the re-read, because a second closing report over a queued root would be consumed as the root's own outcome.

The 16.12.2 package `docs/impl-guides/review-cycle-delivery-20261104-0130.md` is that case. Its v51 closing outcome `docs/audits/outcome-review-pragmatic-review-report-v51-20261104-0910.md` measures two refs:
- `CR-02`, which is in the lineage;
- `CR-01`, re-read from G-165's `landed` row (delivery commit `9e889f6a`, trailer `Inline-repair: docs/audits/pragmatic-review-report-v51.md#CR-01`).

Both read `achieved`, and `resume` still exits 1 (Reading). Leaving that report out is refused too (`committed closing report omitted from explicit replay`), because v51 is a queued root.

The `Inline-repair:` trailer is the evidence the re-read needs. Only the dispatcher's `--commit-index --inline-repair` route writes it, and the guard strips a `landed` row whose trailered commit leaves the inline bound. `references/finding_guard.py` owns the trailer's name, format and parser (`INLINE_REPAIR_TRAILER`, `INLINE_REPAIR_FORMAT` and `_inline_repair_trailers`). `tools/wave_driver.py`'s outcome-gap admission already reads trailers through them. In `references/review-cycle-phase-contract.py`, `finish_outcome` compares `measured_refs` only for a scoped closing, so a wider admitted set for a non-scoped closing moves no phase-machine state.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v53.md#CR-01` — Read how: `python3 -c "import json,subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);print('exit',r.returncode,'cycle_complete',json.loads(r.stdout)['cycle_complete'] if r.returncode==0 else None)" python3 tools/round_close.py resume --root . --guide docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md --verification docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130-verify-report-20261104-0830.md --ledger "$PWD/docs/cycle-state/review-cycle-delivery-20261104-0130-ledger-20261104-0529.md" --outcome docs/audits/outcome-review-pragmatic-review-report-v50-20261104-0858.md --outcome docs/audits/outcome-review-pragmatic-review-report-v51-20261104-0910.md`. Run it from the repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). This is an exact structural reading: the exit status and one parsed JSON key. Revert probe: `python3 -m unittest tests.test_round_close_outcome_resume.InlineLandedReReadTests.test_a_roots_outcome_may_re_read_only_its_own_inline_landed_rows` fails `AssertionError` with the check restored to `set(measured) != required`

Value at emission: At `0e940538`: `exit 1 cycle_complete None` (`readings.log`, `item1-head`). The same command on `0e940538` with `fix.patch` read `exit 0 cycle_complete True` (`item1-fixed`). The revert probe read `FAILED (failures=1)` (`test.log`, Run 2)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe`): `exit 1 cycle_complete None` (92 s; the third pass read the same at `8ce6d2d2`, 71 s, the second at `ae4e5d2e`, 73 s, and the first at `c82f09f1`, 78 s);
- with the eight prototypes applied (`probe-fix`): `exit 0 cycle_complete True` (78 s; third pass, 83 s; second pass, 70 s; first pass, 155 s);
- as it stands, the cell's revert-probe test (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: module 'tests.test_round_close_outcome_resume' has no attribute 'InlineLandedReReadTests'`;
- with the eight prototypes applied (`probe-mod`), `tests.test_round_close_outcome_resume` exits 0 whole, `Ran 43 tests`, `OK`, `InlineLandedReReadTests` and the six neighbours below included.

The cell's revert check ran in the first pass at `c82f09f1`. With the prototypes applied and only the check restored to `set(measured) != required` (`probe-unit`), it exited 1, `FAILED (failures=1)`, with `AssertionError: Tuples differ: (1, 'round close blocked: resume/outcome: [50 chars]s\n') != (0, '')`. Both files it mutates and reads are byte-identical at the planning base, so the result is carried.

Planning probes, run under the same interpreter:
- First pass, `probe-unit` at `c82f09f1`. With `tools/round_close.py` at the planning base and the prototype's test half (plus the fourth case below), `InlineLandedReReadTests` exits 1 with `FAILED (failures=1, errors=1)`. The admitted case fails `AssertionError: Tuples differ: (1, 'round close blocked: resume/outcome: [50 chars]s\n') != (0, '')`, and the drained-queue test errors with `IndexError: list index out of range`.
- First pass, `probe-unit` at `c82f09f1`. The fourth case this card adds was written into the prototype's test as a trailer `Inline-repair: docs/audits/source.md#OP-02` committed after the first root's outcome report and before the second root's. Under the whole prototype the test exits 0 (`Ran 1 test`, `OK`). With the trailer read's tip moved from `added` to `head`, exactly the late subtest fails: exit 1, `FAILED (failures=1)`, `AssertionError: Tuples differ: (0, '') != (1, 'round close blocked: resume/outcome: [50 chars]s\n')`.
- Six neighbours ran by name under the third pass's five prototypes at `8ce6d2d2` (`Ran 6 tests`, `OK`), and pass at this planning base inside the whole module above:
  - `LandedRowClosingOutcomeTests.test_only_a_queued_source_must_be_named_in_the_replay`;
  - `OutcomeResumeTests.test_already_committed_achieved_root_cannot_be_omitted`;
  - `OutcomeResumeTests.test_protected_admission_closing_head_and_effect_mapping_refuse`;
  - `OutcomeResumeTests.test_two_root_resume_names_the_next_root_after_the_first_outcome`;
  - `CycleScopedReconcileTests.test_achieved_closing_outcomes_end_the_cycle_without_a_terminal`;
  - `ScopedOutcomeReplayTests.test_closing_reuses_an_achieved_scoped_finding_and_fresh_rows_still_refuse`.
- With the eight prototypes applied, `python3 -m ruff format --check` (`16 files already formatted`) and `python3 -m ruff check` (`All checks passed!`) pass over the sixteen changed Python files, and `python3 -m mypy tools/round_close.py tools/workflow_codex.py tools/evidence_retention.py tools/wave_driver.py tools/round_evidence.py` reads `Success: no issues found in 5 source files`.
- `git log --fixed-strings --grep='Inline-repair: '` at the planning base lists eleven trailered commits. Only `9e889f6a` names a ref of a root that the 16.12.0, 16.12.2 or 16.12.4 package queues: v51 `CR-01`, a 16.12.2 root. `fd252c80` names v47 `CR-01`, `af35c9fe` v56 `CR-01` and `12134a07` v58 `CR-01`, and none of them is a root. The 16.12.0 package's five roots and this package's eight carry no trailer, so their closing outcomes keep an admitted set equal to their lineage (IMPL-2's Reading).

#### What to do

1. In `_replay_outcome_group` (`tools/round_close.py`), for a non-scoped closing (`machine.current_closing_scope` is `None`), replace the exact-cover equality with a bounded range:
   - every lineage ref of the source stays required;
   - the measured set may add only refs of that same source that an `Inline-repair:` trailer names on a commit reachable from the report's adding commit, `added`, which the loop already derives;
   - any measured set outside `required ⊆ measured ⊆ admitted` is refused with `resume/outcome: measurements must cover exactly the source findings`, byte-identical.
2. Read the trailers with one Git call through this module's `git(root, step, …)` helper, under a step label of its own: `log -z --fixed-strings --grep=<trailer name>: <format> --end-of-options <added>`.
   - Take the trailer name from `guard.INLINE_REPAIR_TRAILER` and the format from `guard.INLINE_REPAIR_FORMAT`, and parse the output with `guard._inline_repair_trailers`. `guard` is the module the function already holds from `report_preflight._guard()`.
   - Compare a trailered ref with the source by its path before `#`, as `required` does. The parser already folds the `docs/plumbrule/` root.
3. Leave the scoped branch exactly as it is.
   - There `required` is `scope.fresh_refs` and the check stays equality, because `finish_outcome` compares a scoped closing's measured refs with its fresh refs itself.
   - Pass `measured_refs=frozenset(measured)` to `finish_outcome` unchanged.
   - A trailered ref measured non-`achieved` takes the existing `outstanding` and EFF mapping.
   - Add no queue state, no second parser and no `landed`-row lookup.
4. Write the class `InlineLandedReReadTests` in `tests/test_round_close_outcome_resume.py`, after `LandedRowClosingOutcomeTests`. Give it a `setUp` that builds one `OutcomeResumeFixture` in a temporary directory, for IMPL-2's method. Its first method is `test_a_roots_outcome_may_re_read_only_its_own_inline_landed_rows`, the test v53's revert check names. Each case does the following:
   - it builds a fresh `OutcomeResumeFixture(…, with_closing=False)` in its own temporary directory;
   - it commits the first root's achieved closing outcome, with one extra achieved `## Measurements` row after its own `#OP-01` row;
   - it commits the second root's closing outcome and runs `fixture.cli(second=True, accounting=False)`.

   The four cases are:
   - an empty commit whose message carries `Inline-repair: <first source>#OP-02`, committed before the first root's outcome, and the extra row `<first source>#OP-02`: exit 0, empty stderr, and `cycle_complete` true;
   - no trailer, and the same extra row: `(1, "round close blocked: resume/outcome: measurements must cover exactly the source findings\n")`;
   - the trailer and the extra row both naming the second source's `#OP-02`: the same refusal;
   - the trailer `Inline-repair: <first source>#OP-02` committed after the first root's outcome report and before the second root's, and the same extra row: the same refusal, because no commit reachable from that report's adding commit carries the trailer.

   Run each case in `subTest`, assert each `(status, err)` pair whole with `assertEqual`, and assert `cycle_complete` with `assertIs(…, True)`.
5. Leave `references/inline-repair.md`, `references/finding_guard.py` and `references/review-cycle-phase-contract.py` byte-identical, and do not change `tools/wave_driver.py`, which IMPL-7 owns. Re-reads stay optional (G-171), the refusal text is unchanged, and `references/inline-repair.md` gets no sentence.

Follow the pattern in: `tools/wave_driver.py`'s trailer read in the closing-outcome gap admission, which runs `guard.INLINE_REPAIR_FORMAT` through `guard._inline_repair_trailers`, and `OutcomeResumeFixture`'s `closing_outcome_text`, `write`, `commit` and `cli`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v53/fix.patch` (SHA-256 `bb03da2df1991201aa835bbf3a0ba2f01d92dae6c7cc21e9c256296f5607eb49`) carries steps 1 to 3 in its second `tools/round_close.py` hunk, and the first three cases of step 4 in its first test method. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] For a non-scoped closing, `_replay_outcome_group` admits a closing outcome whose measured refs hold every lineage ref of its source, plus only refs of that source that an `Inline-repair:` trailer names on a commit reachable from the report's adding commit. It refuses every other measured set with `resume/outcome: measurements must cover exactly the source findings`, byte-identical. The trailers are read through `guard.INLINE_REPAIR_FORMAT` and `guard._inline_repair_trailers`, and a scoped closing still requires exactly its fresh refs.
- [ ] `test_a_roots_outcome_may_re_read_only_its_own_inline_landed_rows` exists in the new `InlineLandedReReadTests` and passes its four cases, each `(status, err)` pair asserted whole with `assertEqual`. With the check restored to `set(measured) != required`, the first case fails with `AssertionError`. With the trailer read started at `HEAD` instead of the report's adding commit, the fourth case fails with `AssertionError`.
- [ ] The six neighbours this card's Reading names pass unchanged, and `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v53 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `exit 0 cycle_complete True` (`exit 1 cycle_complete None` at the planning base). Its subject is this repository's own 16.12.2 package, so the reading is the production case: that cycle reaches `cycle_complete` with v51's closing re-read of its inline-landed `CR-01` named.

#### Edge cases
- A closing outcome that measures exactly its lineage refs, re-reading no inline row, is admitted as before, so committed closings that never re-read their row keep replaying. The 16.12.0 package's five root outcomes still read `exit 0 cycle_complete True` (IMPL-2's Reading).
- A trailered ref measured `not read`, `A`, `B` or `C` is outstanding like a lineage ref. Without an `EFF-nn` row mapping it, the report is refused (`EFF mapping differs from non-achieved measurements`, or `omitted EFF or missing entering-ref accounting`). So a re-read that did not hold opens an effect only through the existing route.
- A trailer naming another source's ref admits nothing for this source, and a trailer reachable only from a commit after the report admits nothing (the third and fourth cases).
- A scoped closing is unchanged: `ScopedOutcomeReplayTests.test_closing_reuses_an_achieved_scoped_finding_and_fresh_rows_still_refuse` passes unchanged.
- A failing trailer read refuses with its own step label through `run_step` (`<label>: exit <n>: …`). It never widens the admitted set.
- The refusal text is byte-identical, so every caller of `resume_machine` the Requirement trace names prints the same line for a refused set.

#### Test scenarios
- **Integration:** a fixture with two roots, whose first root's closing outcome measures its `#OP-01` plus `<first source>#OP-02`:
  - with a trailer `Inline-repair: <first source>#OP-02` committed before that report, `resume` exits 0 with `cycle_complete` true;
  - with no trailer, with the trailer and the extra row both naming the second source's `#OP-02`, or with the trailer committed after the report, `resume` returns `(1, "round close blocked: resume/outcome: measurements must cover exactly the source findings\n")`;
  - with the planning base's check, the first case fails `AssertionError: Tuples differ: (1, 'round close blocked: resume/outcome: [50 chars]s\n') != (0, '')`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: An outcome report passed past the drained queue is refused by name

**Source:** `docs/audits/pragmatic-review-report-v53.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — The closing-outcome replay admits an inline re-read and refuses an outcome past the queue
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_round_close_outcome_resume` 189.1 s; the seconds figure is retained only to size the run.

#### Context

In the same per-report loop of `_replay_outcome_group`, the next source is `machine.outcomes.root_pending[0]` while a root is queued, and otherwise `machine.outcomes.effect_pending[0].source_report`. A report named on `--outcome` after every root and effect branch has been consumed reaches the second branch with both lists empty, and the replay raises `IndexError: list index out of range` there. `main` catches `RoundCloseError`, `OSError`, `ValueError`, `KeyError` and `TypeError`, not `IndexError`. So the orchestrator gets a traceback after the whole replay has run.

The 16.12.0 package `docs/impl-guides/review-cycle-delivery-20261103-1155.md` does exactly this when its five root closing outcomes are followed by `docs/audits/outcome-review-pragmatic-review-report-v47-20261104-0047.md`, the closing re-read of v47 `CR-01`'s inline `landed` row (G-158). v47 is no root of that package (Reading). So following "the closing outcome re-reads every inline `landed` row" and then passing that re-read is the one path that crashes. With the report left out, the package completes.

No admitted path runs past an empty queue. `OutcomeQueue.begin_next` in `references/review-cycle-phase-contract.py` would refuse `outcome queue is empty` one step later, and the property `OutcomeQueue.empty` already names the condition.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v53.md#CR-02` — Read how: `python3 -m unittest tests.test_round_close_outcome_resume.InlineLandedReReadTests.test_an_outcome_past_the_drained_queue_is_refused_by_name`, run from the repository root. This is an exact structural reading. Revert probe: with the `machine.outcomes.empty` guard removed, it reads `ERROR` with `IndexError: list index out of range`

Value at emission: At `0e940538` the test is absent. With only the test added it reads `FAILED (errors=1)` with `IndexError` (`test.log`, Run 1b), and with `fix.patch` it reads `OK` (Run 4)

The production reading this card adds is the 16.12.0 package's `resume` with its five root closing outcomes and then v47's closing re-read. Its `stderr` key, the whole last line of the resume's stderr, is the one the card moves. `exit` reads 1 on both sides, because a traceback and a named refusal both exit 1.

`docs/impl-guides/review-cycle-delivery-20261103-1155.md` — From the repository root run `python3 -c "import subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);e=r.stderr.strip().splitlines();print('exit',r.returncode,'stderr',e[-1] if e else None)" python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md --verification docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-verify-report-20261103-2112.md --ledger "$PWD/docs/cycle-state/review-cycle-delivery-20261103-1155-ledger-20261103-1310.md" --outcome docs/audits/outcome-review-operator-findings-20261103-1143-unadmitted-writer-recovery-20261103-2331.md --outcome docs/audits/outcome-review-pragmatic-review-report-v43-20261103-2351.md --outcome docs/audits/outcome-review-pragmatic-review-report-v44-20261104-0004.md --outcome docs/audits/outcome-review-pragmatic-review-report-v45-20261104-0021.md --outcome docs/audits/outcome-review-pragmatic-review-report-v46-20261104-0038.md --outcome docs/audits/outcome-review-pragmatic-review-report-v47-20261104-0047.md` under the published gate's interpreter (`VIRTUAL_ENV` unset). This is an exact structural reading: the exit status and the whole last line of the resume's stderr.

Value at emission: At the planning base (`probe`, at `3e3b4327`): `exit 1 stderr IndexError: list index out of range` (156 s; the third pass read the same at `8ce6d2d2`, 120 s, the second at `ae4e5d2e`, and the first at `c82f09f1`). With the eight prototypes applied (`probe-fix`): `exit 1 stderr round close blocked: resume/outcome: no queued root or effect source is left for docs/audits/outcome-review-pragmatic-review-report-v47-20261104-0047.md; omit it from --outcome` (168 s; third pass, with five, 157 s).

Re-run at the planning base `3e3b4327`:
- v53 `CR-02`'s reading as it stands (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: module 'tests.test_round_close_outcome_resume' has no attribute 'InlineLandedReReadTests'`;
- with the eight prototypes applied (`probe-mod`): `tests.test_round_close_outcome_resume` exits 0 whole, `Ran 43 tests`, `OK`, `InlineLandedReReadTests` included.

Two checks ran in the first pass at `c82f09f1`, over files byte-identical at the planning base, and are carried:
- with the prototype's test half and `tools/round_close.py` unchanged, the test errors with `IndexError: list index out of range`, in the `FAILED (failures=1, errors=1)` run IMPL-1's Reading records;
- the cell's revert check, with the prototype applied and only the `machine.outcomes.empty` guard removed, exits 1, `FAILED (errors=1)`, with `IndexError: list index out of range`.

Planning probes, run under the same interpreter:
- The five-outcome form of the same package reads `exit 0 cycle_complete True` at the planning base (`probe`, 119 s) and with the eight prototypes applied (`probe-fix`, 206 s), as it did in all three earlier passes. The guard does not fire while a source is queued. Its command, from the repository root: `python3 -c "import json,subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);print('exit',r.returncode,'cycle_complete',json.loads(r.stdout)['cycle_complete'] if r.returncode==0 else None)" python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md --verification docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-verify-report-20261103-2112.md --ledger "$PWD/docs/cycle-state/review-cycle-delivery-20261103-1155-ledger-20261103-1310.md" --outcome docs/audits/outcome-review-operator-findings-20261103-1143-unadmitted-writer-recovery-20261103-2331.md --outcome docs/audits/outcome-review-pragmatic-review-report-v43-20261103-2351.md --outcome docs/audits/outcome-review-pragmatic-review-report-v44-20261104-0004.md --outcome docs/audits/outcome-review-pragmatic-review-report-v45-20261104-0021.md --outcome docs/audits/outcome-review-pragmatic-review-report-v46-20261104-0038.md`.
- No `resume` run wrote to its clone: the digest of `git status --porcelain` was the same before and after each clone's three package readings.
- v47 is no root of the 16.12.0 package. The package's Goal doc `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-goal.md` names five `**Source reports:**`: `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md` and v43 to v46. `grep -c v47` over that file prints `0`.
- `git grep -n -e "no queued root or effect source" -e "omit it from --outcome"` over `tools`, `tests`, `references`, `*/SKILL.md` and `CLAUDE.md` prints nothing at the planning base.
- The other two `effect_pending[0]` reads in `tools/` are guarded, and no card changes them:
  - `tools/round_close.py` reads it after the replay, only in `Phase.EFFECT_PLAN`, which holds a pending effect;
  - `tools/outcome_measurement_recovery.py` reads it only after `_require` has checked `machine.outcomes.effect_pending`.

#### What to do

1. In `_replay_outcome_group` (`tools/round_close.py`), in the per-report loop after the order check and before the next source is read, refuse a report reached with the outcome queue drained (`machine.outcomes.empty`). Raise `RoundCloseError` with `resume/outcome: no queued root or effect source is left for {path}; omit it from --outcome`, where `{path}` is the report as named on `--outcome`. This is the prototype's four-line form, taken over v53's terser two-line alternative.
2. Add `test_an_outcome_past_the_drained_queue_is_refused_by_name` to `InlineLandedReReadTests`, which IMPL-1 creates. It is the test v53's reading names.
   - On the class fixture, commit both roots' achieved closing outcomes.
   - Then commit a third closing report, `docs/audits/outcome-review-landed-20260101-1400.md`, whose `**Source report:**` names `docs/audits/landed.md`, a source that is no root.
   - Run `fixture.cli(outcomes=[<first root's outcome>, <second root's outcome>, <third report>], accounting=False)`.
   - Assert with `assertEqual` that `(status, err)` is `(1, "round close blocked: resume/outcome: no queued root or effect source is left for docs/audits/outcome-review-landed-20260101-1400.md; omit it from --outcome\n")`.
3. Leave `references/review-cycle-phase-contract.py` byte-identical. The guard reads the existing `OutcomeQueue.empty`, and `begin_next`'s own refusal stays as it is.

Follow the pattern in: `fixture.cli(outcomes=…)`, which `LandedRowClosingOutcomeTests` and the scoped-replay tests already drive, and `closing_outcome_text(second=True)` for a third report whose source is replaced. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v53/fix.patch` (SHA-256 `bb03da2df1991201aa835bbf3a0ba2f01d92dae6c7cc21e9c256296f5607eb49`) carries step 1 in its first `tools/round_close.py` hunk and step 2 in its second test method. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `_replay_outcome_group` refuses an outcome report reached with the queue drained (`machine.outcomes.empty`) with `resume/outcome: no queued root or effect source is left for <path>; omit it from --outcome`, before it reads the next source, and consumes nothing for it. While a root or an effect branch is queued, the loop behaves as at the planning base.
- [ ] `test_an_outcome_past_the_drained_queue_is_refused_by_name` exists in `InlineLandedReReadTests` and passes, asserting the whole `(status, err)` pair with `assertEqual`. Against the planning base's `tools/round_close.py` it errors with `IndexError: list index out of range`.
- [ ] `OutcomeResumeTests.test_two_root_resume_names_the_next_root_after_the_first_outcome`, `OutcomeResumeTests.test_already_committed_achieved_root_cannot_be_omitted` and `LandedRowClosingOutcomeTests.test_only_a_queued_source_must_be_named_in_the_replay` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, run from the toolkit repository root at the round's result commit under the published gate's interpreter:
  - The 16.12.0 package's six-outcome reading, the second reading of this card's `#### Reading at guide time`, prints `exit 1 stderr round close blocked: resume/outcome: no queued root or effect source is left for docs/audits/outcome-review-pragmatic-review-report-v47-20261104-0047.md; omit it from --outcome`. At the planning base it prints `exit 1 stderr IndexError: list index out of range`.
  - The five-outcome reading this card's Reading records prints `exit 0 cycle_complete True`, as at the planning base.
  - v53 `CR-02`'s reading prints `OK`.

#### Edge cases
- While a root or an effect branch is queued the guard never fires: the 16.12.0 package's five root outcomes still read `exit 0 cycle_complete True`, and `test_two_root_resume_names_the_next_root_after_the_first_outcome` passes unchanged.
- The refusal names the report exactly as it was passed on `--outcome`, so the orchestrator can drop that one argument.
- A report that also precedes its observation or the prior outcome is refused by the order check first, with `resume/outcome: report precedes its observation or prior outcome`, because the guard runs after that check.
- A committed closing report over a source that is not queued still need not be named: `LandedRowClosingOutcomeTests.test_only_a_queued_source_must_be_named_in_the_replay` passes unchanged.
- Not testable, and why: whether an orchestrator that reads the refusal leaves the report out. That is a model following display text. The card tests the text, the exit status and the package reading.

#### Test scenarios
- **Integration:** a fixture whose two roots' achieved closing outcomes are followed on `--outcome` by a third closing report over the non-root source `docs/audits/landed.md` makes `resume` return `(1, "round close blocked: resume/outcome: no queued root or effect source is left for docs/audits/outcome-review-landed-20260101-1400.md; omit it from --outcome\n")`. Without the guard, the test errors `IndexError: list index out of range`.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: A toolkit command writes the Codex toolchain rules file from declared programs

**Source:** `docs/audits/pragmatic-review-report-v54.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — The toolkit writes the Codex toolchain rules file and names the deliberate native writer
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_workflow_codex` 249.5 s, `tests.test_runtime_execution_contract` 140.5 s; the seconds figures are retained only to size the run.

#### Context

Delegated Codex writers run `flutter` and `dart` outside the seatbelt only through a `prefix_rule` with `decision="allow"` in `${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules` (G-166). `workflow_codex.executor_text` names that file in every delegated writer brief. No tool writes it: `git grep -n -e toolchain-rules -e toolchain_rules` over `tools`, `tests`, `references`, `*/SKILL.md`, `install.sh` and `CLAUDE.md` prints nothing (Reading).

The installed file was typed by hand. It holds 849 B, four comment lines and six rule lines, for bare `flutter` and `dart`, their `/usr/local/bin/` paths, and the consumer's pinned SDK `~/.local/share/szallas-toolchains/flutter-3.44.6/bin/{flutter,dart}`. So a second host, or a new pinned SDK version, means typing Starlark from memory, with no check that a path exists or is executable. G-173 decides that a toolkit command writes or refreshes the file from declared program paths, and G-170 keeps each rule whole-program.

A new tool module would need a step in `review-cycle/SKILL.md`'s step-ownership table, which is on a mandatory path. `tools/workflow_codex.py` is already named there, so the command is a subcommand of it.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v54.md#CR-01` — Read how: `python3 -m unittest tests.test_workflow_codex.ToolchainRulesCommandTests.test_toolchain_rules_writes_only_the_declared_programs_under_codex_home`, run from the repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). This is an exact structural reading. Revert probe: with `tools/workflow_codex.py` restored to `f91fa006`, it fails `AssertionError: Tuples differ: (0, 'written: …') != (2, '')`

Value at emission: At `f91fa006` the test is absent. With only the test added it reads `FAILED (failures=1)`, `(2, '')` (`test.log`, Run 1). With `fix.patch` it reads `OK` (Run 2, Run 4). The revert probe reads `FAILED` (Revert probe CR-01)

The production reading this card adds renders this host's installed rules file from its own declared programs. It reads the six programs from the installed file's rule lines and runs the command with them into a throwaway `CODEX_HOME`. It then compares the rendered rule lines with the installed file's. The installed file is only read. `rules_equal` is an exact structural comparison of the two files' non-comment lines, in order.

`~/.codex/rules/plumbrule-toolchain.rules` — From the repository root run `python3 -c "import json,os,pathlib,subprocess,sys,tempfile;i=pathlib.Path(sys.argv[1]).read_text();p=[json.loads(l[l.index('[')+1:l.index(']')]) for l in i.splitlines() if l.startswith('prefix_rule(')];t=tempfile.TemporaryDirectory();r=subprocess.run([sys.executable,'tools/workflow_codex.py','toolchain-rules',*[a for x in p for a in ('--program',x)]],env={**os.environ,'CODEX_HOME':t.name},capture_output=True,text=True);g=pathlib.Path(t.name,'rules','plumbrule-toolchain.rules');k=lambda s:[l for l in s.splitlines() if not l.startswith('#')];print('exit',r.returncode,'programs',len(p),'rules_equal',g.is_file() and k(g.read_text())==k(i));t.cleanup()" /Users/botmateusz/.codex/rules/plumbrule-toolchain.rules` under the published gate's interpreter, with `/usr/local/bin` on `PATH`.

Value at emission: At the planning base (`probe-unit`, whose `tools/workflow_codex.py` is the planning base's): `exit 2 programs 6 rules_equal False`. With the eight prototypes applied (`probe-fix`): `exit 0 programs 6 rules_equal True`. The installed file's SHA-256 read `2ecd5ecea46e93c16e9921b130c72c0a78288849262c49c129f9ef2239f8806c` before and after both runs. All three earlier passes read the same values, at `8ce6d2d2`, `ae4e5d2e` and `c82f09f1`.

Re-run at the planning base `3e3b4327`:
- v54 `CR-01`'s reading as it stands (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: module 'tests.test_workflow_codex' has no attribute 'ToolchainRulesCommandTests'`;
- with the eight prototypes applied, run beside IMPL-4's contract test (`probe-fix`): exit 0, `Ran 2 tests`, `OK`.

The tests-only check ran in the first pass at `c82f09f1`, over files byte-identical at the planning base, and is carried. With the prototype's tests and `tools/workflow_codex.py` unchanged, it exited 1, `FAILED (failures=1)`, with `AssertionError: Tuples differ: (0, 'written: /var/folders/w8/wcgmrhfn2pbc[65 chars]s\n') != (2, '')`.

Planning probes, run under the same interpreter:
- `python3 -m unittest tests.test_continuous_mode_contract`, the step-ownership census, exits 0 with `Ran 62 tests` and `OK` under the eight prototypes.
- The installed file is 849 B (`wc -c`): four comment lines and six `prefix_rule(` lines (`grep -c`). It was read and never written.
- The four absolute programs the installed rules name exist and are executable. `/usr/local/bin/flutter` and `/usr/local/bin/dart` are symlinks into `/usr/local/Caskroom/flutter/3.44.7/`, and both pinned SDK binaries are regular executable files. `command -v flutter` prints `/usr/local/bin/flutter`.
- `git grep -n -e toolchain-rules -e toolchain_rules` over `tools`, `tests`, `references`, `*/SKILL.md`, `install.sh` and `CLAUDE.md` prints nothing at the planning base. `git grep -n plumbrule-toolchain -- tools references` prints only the `executor_text` line of `tools/workflow_codex.py`.
- `tools/launch_preconditions.py` derives the same home as `Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()`. The prototype keeps the unresolved form, because its test compares the printed path with the injected `CODEX_HOME`, and macOS resolves `/var/folders` to `/private/var/folders`.

#### What to do

1. Add `toolchain_rules(programs)` to `tools/workflow_codex.py`, and in `main()` dispatch `toolchain-rules` before the existing `--spec`-required parser, so `run`, `wait`, `collect`, `launch`, `rebind`, `resume` and `threads` parse exactly as before. The subcommand takes one or more `--program <name|path>` arguments.
2. Render a one-line comment header plus one `prefix_rule(pattern=[<json string>], decision="allow")` line per declared program, in declared order, with duplicates dropped. Each pattern is the whole program as given, never a subcommand (G-170).
   - An absolute program must be an executable file.
   - A bare name must resolve through `shutil.which`.
   - A path containing `/` that is not absolute is refused.
   - Every refusal raises `ValueError` with `CODEX_TOOLCHAIN_PROGRAM: <program> is not an executable file`, which the module's entry point already prints to stderr with exit 2. A refusal writes nothing.
3. Write `${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules`, creating `rules/` if absent.
   - Derive the home as `tools/launch_preconditions.py` does, `CODEX_HOME` else `Path.home() / ".codex"`, and print the target path as derived, without `resolve()`.
   - Unchanged bytes are not rewritten: print `unchanged: <path>` and keep the mtime.
   - Changed bytes replace the whole file: print `written: <path>`. Exit 0 in both cases.
4. In `references/implementation-report-authorship.md`, after "Other orchestrators keep their native/CLI paths." in the Claude Workflow pipeline section, add the source's sentence: "On the host, `python3 <resolved-toolkit>/tools/workflow_codex.py toolchain-rules --program <name|path> …` writes `${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules` with one whole-program allow rule per declared program (G-173)." Add that sentence, whitespace-normalised, as one clause of `test_on_demand_reference_carries_authorship_and_workflow_details` in `tests/test_runtime_execution_contract.py`, after `"`WAVE_DRIVER_MIXED_WAVE`"`.
5. Write `ToolchainRulesCommandTests.test_toolchain_rules_writes_only_the_declared_programs_under_codex_home` in `tests/test_workflow_codex.py`, the test v54's reading names. It runs the script as a real subprocess:
   - with `HOME` and `CODEX_HOME` injected into a temporary directory, and the repository root filtered out of `PYTHONPATH`;
   - over one executable `flutter` placed first on `PATH` and one non-executable `dart`.

   It asserts with `assertEqual`:
   - `--program flutter --program <absolute flutter> --program flutter` exits 0 with `written: <target>` and writes exactly the header and two rules;
   - a rerun exits 0 with `unchanged: <target>` and keeps the mtime;
   - the non-executable file, the relative `b/flutter` and the unresolvable `no-such-toolchain` each exit 2 with the refusal line on stderr and leave the file's bytes and mtime unchanged;
   - `HOME` stays empty, and the target is the one file under `CODEX_HOME`.
6. Leave `install.sh`, `references/runtime-execution.md`, `review-cycle/SKILL.md`, `executor_text` and every existing subcommand byte-identical. `install.sh` must not call the command: it replaces the whole file from its arguments, and `install.sh` knows no consumer pin.

Follow the pattern in: the module's own `main()` and its `(OSError, ValueError)` entry-point handler, and `tools/launch_preconditions.py`'s `CODEX_HOME` derivation. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v54/fix.patch` (SHA-256 `5cbedb390e6011e6520c77ab3daf7d49bb3fd7fc49d473478986e38b92c76ce5`) carries steps 1 to 5 in its `tools/workflow_codex.py` and `tests/test_workflow_codex.py` hunks, the first `references/implementation-report-authorship.md` hunk and the first clause of its `tests/test_runtime_execution_contract.py` hunk. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `python3 tools/workflow_codex.py toolchain-rules --program <name|path> …` writes `${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules` as step 2 describes. For two distinct executable programs plus a repeat of the first, the file holds the header and exactly two rule lines, in declared order, the repeat dropped. A non-executable file, a relative path and an unresolvable bare name are each refused with exit 2 and `CODEX_TOOLCHAIN_PROGRAM: <program> is not an executable file`, writing nothing.
- [ ] `ToolchainRulesCommandTests.test_toolchain_rules_writes_only_the_declared_programs_under_codex_home` exists and passes, asserting exit codes, whole stdout and stderr lines and the file's bytes with `assertEqual`. With `tools/workflow_codex.py` at the planning base it fails with `AssertionError: Tuples differ`.
- [ ] `references/implementation-report-authorship.md` carries the step 4 sentence, and `test_on_demand_reference_carries_authorship_and_workflow_details` carries it as a clause and passes. `references/runtime-execution.md`, `install.sh` and `executor_text` are byte-identical to the planning base's.
- [ ] `tests.test_continuous_mode_contract` passes, its step-ownership census unchanged, and `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, run from the toolkit repository root at the round's result commit under the published gate's interpreter:
  - v54 `CR-01`'s reading prints `OK`;
  - the installed-file reading of this card's `#### Reading at guide time` prints `exit 0` and `rules_equal True` (`programs 6` against the installed file the planning base read, SHA-256 `2ecd5ecea46e93c16e9921b130c72c0a78288849262c49c129f9ef2239f8806c`). At the planning base it prints `exit 2 programs 6 rules_equal False`;
  - the installed file's bytes are unchanged afterwards.

#### Edge cases
- `main()` dispatches `toolchain-rules` before the `--spec` parser, so every existing subcommand parses as before, and `tests.test_workflow_codex`'s other tests pass unchanged.
- A bare name is written as given (`flutter`), and an absolute path as given, never resolved through its symlink. `/usr/local/bin/flutter`, a symlink into the Caskroom, stays `/usr/local/bin/flutter`, which is the form Codex matches.
- A rerun with the same programs reports `unchanged` and leaves the mtime, so a refresh that changes nothing is visible as such.
- A refusal leaves an existing file's bytes and mtime unchanged, because validation finishes before the write.
- The comment header differs from the hand-written one, so the first refresh rewrites the installed file's four comment lines. The rule lines it writes for the same programs are byte-identical, as the installed-file reading shows.
- Not testable, and why: whether Codex then runs the program outside the seatbelt. That is Codex's execpolicy, which G-166 and v54's Probe R measured with `codex execpolicy check`. The card tests the file the command writes.

#### Test scenarios
- **Integration:** the real script, run as a subprocess with `HOME` and `CODEX_HOME` in a temporary directory, renders exactly the header and two rule lines for `flutter`, `<absolute flutter>` and `flutter`, then reports `unchanged` on a rerun. It refuses a non-executable file, `b/flutter` and `no-such-toolchain` with exit 2 and the whole refusal line, and writes nothing under `HOME`. With the planning base's tool the first run returns `(2, '')`, and the test fails `AssertionError: Tuples differ`.
- **Integration:** the installed-file reading renders the six programs of this host's rules file into a throwaway `CODEX_HOME`, and its rule lines equal the installed file's. Before the change the command does not exist, and it prints `exit 2 programs 6 rules_equal False`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: The on-demand reference says that omitting the three executor flags prepares a deliberate native writer

**Source:** `docs/audits/pragmatic-review-report-v54.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** B — The toolkit writes the Codex toolchain rules file and names the deliberate native writer
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_runtime_execution_contract` 140.5 s; the seconds figure is retained only to size the run.

#### Context

`references/runtime-execution.md` carries two statements that disagree.
- `## Delegated routing authority` says "Every dispatch supplies that active `cycle_invocation`, host `orchestrator_runtime` and `executor_choice`".
- `## Orchestrating runtime and execution runtime` says the act "binds every `/start-impl` dispatch inside that invocation" and "Each dispatch cites the act and active invocation ID". Three bullets apart, the same section says "This scope never restricts native children of the current runtime".

The source reads the code's side, and its `test.log` Probe N measured it; that log is carried here as data. `wave_driver.prepare` delegates only when one of the three flags is given, refuses a partial set `EXECUTOR_CHOICE_REQUIRED`, and otherwise prepares every agent as a native writer. `delegated_routing.executor_choice_proof` returns `None` for a same-runtime call that names no act, and refuses only a cross-runtime one. G-174 decides that the code wins and the documentation says so. G-172 and G-175's register keep the mandatory sentences as written. So the resolution belongs in the on-demand `references/implementation-report-authorship.md`, where the orchestrator chooses the flags.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v54.md#CR-02` — Read how: `python3 -c "import sys;t=' '.join(open(sys.argv[1]).read().split());print(t.count('a deliberate native writer, even for a card in an'))" references/implementation-report-authorship.md`, run from the repository root. proxy: a substring count of the clause `a deliberate native writer, even for a card in an` over the file with whitespace collapsed; negative control: `references/implementation-report-authorship.md` at `f91fa006` → `0`

Value at emission: At `f91fa006`: `0` (the negative control, `test.log`). With `fix.patch`: `1`. The needle test `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_on_demand_reference_carries_authorship_and_workflow_details` reads `FAILED (failures=1)` without the sentence (Revert probe CR-02) and `OK` with it (Run 4)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): `0`, which is also the cell's negative control, the file at `f91fa006`, whose bytes the planning base keeps;
- with the eight prototypes applied (`probe-fix`): `1`;
- with the eight prototypes applied, run beside IMPL-3's test: exit 0, `Ran 2 tests`, `OK`.

The cell's revert check ran in the first pass at `c82f09f1`, over files byte-identical at the planning base, and is carried. With the prototype applied and only the three G-174 lines removed, `test_on_demand_reference_carries_authorship_and_workflow_details` exited 1, `FAILED (failures=1)`, on the clause `Omitting all three of ...`.

Planning probes:
- `git grep -rln implementation-report-authorship -- tests/fixtures` prints nothing, and the context-budget one-liner prints `[]` for the file. The edit moves no recorded figure.
- `tests/test_runtime_execution_contract.py`'s `EXECUTOR_LIFETIME_FRAGMENTS` needles pin the mandatory sentences of `references/runtime-execution.md`, which this card leaves byte-identical.

#### What to do

1. In `references/implementation-report-authorship.md` `### Prepare and retain`, after "prepare the native and delegated cards in separate `--cards` runs.", add the source's sentence: "Omitting all three of `--executor-choice`, `--cycle-invocation` and `--orchestrator-runtime` prepares a deliberate native writer, even for a card in an `economy+standard` act's scope (G-174): the act binds the delegated dispatches, which cite it, and its scope never restricts native children of the current runtime."
2. Add that sentence, whitespace-normalised, as one clause of `test_on_demand_reference_carries_authorship_and_workflow_details` in `tests/test_runtime_execution_contract.py`, beside IMPL-3's clause.
3. Leave `references/runtime-execution.md` and the `EXECUTOR_LIFETIME_FRAGMENTS` needles byte-identical (G-172; v54's open question 1, answered no in G-175's register). Do not change `tools/wave_driver.py` or `tools/delegated_routing.py`, because the code already takes the native route.

The source names `references/runtime-execution.md` in its Location as the subject of the contradiction. It stays outside this card's Scope by the G-172 reading above, and the fix lives in the proposed home the source names. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v54/fix.patch` (SHA-256 `5cbedb390e6011e6520c77ab3daf7d49bb3fd7fc49d473478986e38b92c76ce5`) carries steps 1 and 2 in its second `references/implementation-report-authorship.md` hunk and the second clause of its `tests/test_runtime_execution_contract.py` hunk. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `references/implementation-report-authorship.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `references/implementation-report-authorship.md` `### Prepare and retain` carries the step 1 sentence after the separate-`--cards` sentence, and `test_on_demand_reference_carries_authorship_and_workflow_details` carries it as a clause and passes. Removing the sentence makes that test fail on the clause.
- [ ] `references/runtime-execution.md` and its `EXECUTOR_LIFETIME_FRAGMENTS` needles are byte-identical to the planning base's, and this card's commits change neither `tools/wave_driver.py` nor `tools/delegated_routing.py`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v54 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `1` (`0` at the planning base and for its negative control). The file is the one the orchestrator reads when it chooses `wave_driver.py prepare`'s executor flags.

#### Edge cases
- The sentence is one clause of the existing tuple, so a later rewording of it fails the test by name rather than silently.
- The mandatory sentences keep their bytes, so no context figure moves and no re-record is owed: the one-liner prints `[]` for the edited file.
- Not testable, and why: whether an orchestrator that reads the sentence prepares a native writer on purpose. That is a model following documentation. The card tests the text the orchestrator reads, and the code it describes is unchanged.

#### Test scenarios
- **Integration:** the whitespace-normalised `references/implementation-report-authorship.md` contains the sentence, and `test_on_demand_reference_carries_authorship_and_workflow_details` passes. With the three lines removed it fails `FAILED (failures=1)` on that clause.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: The sweep frees a clean clone of the swept repository that a committed artifact names, even in a run still kept

**Source:** `docs/audits/pragmatic-review-report-v55.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** C — The sweep frees a committed-cited clone of the swept repository and the clean control clones chained to it
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_evidence_retention` 63.2 s; the seconds figure is retained only to size the run.

#### Context

`evidence_retention.classify` prunes a checkout inside a run only when the run is closed (`can_prune_inside` needs `state is True`), and keeps any checkout a citation names (`elif not checkout_cited:`). A run shared by several packages, like `c23-1612-20261103`, is closed only when its last package completes. Every verify and outcome target clone is cited by the report that measured in it, because the report's Review moment names its clean checkout and head. So a clean clone of the swept repository whose report is already committed is never freed, although its bytes re-derive from the source and head that the citation and the removal record both keep.

The source records the cost. The coordinator's dry sweep of 2026-11-04 removed 0 of 57 runs' contents. v55's replay of the rules over the coordinator's listing counted 16 such clones (1.35 GB). v60 re-measured 15 (1.27 GB) on the same listing, because v55's replay compared unnormalized origins and the tool resolves them, so the patch is right and only the figure was one high. The coordinator removed 161 checkouts by hand on the operator's instruction (G-176's register). G-176 admits the narrow form. Under this card's rule a checkout is freed only when it meets every one of these conditions, and IMPL-13 then frees the clean clones chained to such a checkout:
- it is a clone, never a worktree;
- it is `regenerable`;
- its source's Git identity equals a `--repo`'s;
- a committed artifact of a `--repo` names its path;
- the process table is readable and does not hold it.

Every other keep rule stays.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v55.md#CR-01` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_sweep_names_why_it_frees_a_committed_clone_of_a_live_run`, run from the repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). This is an exact structural reading. Revert probe: with `tools/evidence_retention.py` at `f91fa006` the removed list is `[]`

Value at emission: At `f91fa006` the test is absent. With only the tests added it reads `FAILED (failures=1)` with `Lists differ: [] != [('live/outcome-target-1', 'regenerable clone a committed artifact names')]` (`test.log`, Run 1), and with `fix.patch` it reads `OK` (Run 2)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_sweep_names_why_it_frees_a_committed_clone_of_a_live_run'`;
- with the eight prototypes applied (`probe-fix`), IMPL-13's on top of this card's: the two new tests, the changed test and two neighbours run by name exit 0 with `Ran 5 tests` and `OK`. The neighbours are `test_a_clone_another_kept_clone_borrows_from_is_never_free` and `test_sweep_keeps_foreign_and_cited_runs_and_removes_only_safe_items`. `tests.test_evidence_retention` passes whole there too (`probe-mod`, `Ran 77 tests`, `OK`).

Two checks ran in the first pass at `c82f09f1`, over files byte-identical at the planning base, and are carried:
- with the prototype's tests and `tools/evidence_retention.py` unchanged (`probe-unit`), exit 1, `FAILED (failures=2)`, with `Lists differ: [] != [('live/outcome-target-1', 'regenerable clone a committed artifact names')]` and `Lists differ: [] != ['live/verify-target-1']`;
- the planning base's test file against the fixed tool: `test_cited_whole_run_returns_only_clean_uncited_checkouts` exits 1, `FAILED (failures=1)`, `AssertionError: Items in the first set but not the second:`. It is the one assertion G-176 lets change.

The live production reading, recorded for the verifier and the closing outcome owner. No writer runs it, and it is no reading lead, so `close-round --final` does not run it either. It runs `sweep` dry over this host's live roots with `--repo` the primary checkout. It prints the paths it frees in `c23-1612-20261103` under the new reason, as parsed from the `evidence-runs` step of the sweep's JSON:
- Command, from the toolkit repository root: `python3 -c "import json,subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);d=json.loads(r.stdout) if r.returncode==0 else None;print('exit',r.returncode,'freed',sorted(x['path'] for x in d['steps'][0]['removed'] if x['path'].startswith('c23-1612-20261103/') and x['reason']=='regenerable clone a committed artifact names') if d else None)" python3 tools/evidence_retention.py sweep --repo /Users/botmateusz/workspaces/claude/claude-skills`.
- Planning value: not executed by this planner, because it runs Git inside every checkout under the live roots. The coordinator's recorded dry sweep of 2026-11-04 11:10 CET is `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v55/sweep-dry.json`, SHA-256 `5754fed05fe723858dad9f88bdc5d547244625394c2b1e875b69f38a92f67252`, `applied: false`. The reading's own parse over it prints `exit 0 freed []`. Its `evidence-runs` step removed 0 paths and kept `c23-1612-20261103` for `active-state`, `cited`, `open-handle` and `unregenerable-checkout`.
- Candidates at the first pass: `find` listed 12 checkouts in `c23-1612-20261103`, and at this pass ten besides this planner's clones. `git grep` over `main` (`9b061985`, still `main` at the planning base) names only the frozen Asystent clone among them, and its source is a consumer repository. So the fixed sweep would also have freed nothing there. This planner's own clones under `v16124-plan/` are removed after its gate. After the 16.12.4 release, `main` carries this round's verification report, which names its own clean target clone (BC-6).
- IMPL-13's Reading carries the same live sweep with a parse that prints both reasons and the run's kept reasons. BC-6 reads that form, because IMPL-13 runs in this card's agent and lands in the same round.

#### What to do

1. Make `_repository_citations` (`tools/evidence_retention.py`) return its HEAD-tree citations apart from the working-tree ones, from the same two `git grep` calls, as a `(committed, all)` pair. `classify` is its one caller.
2. In `classify`, mark a checkout `done` when every one of these holds:
   - its `_checkout_info` reads `regenerable` true;
   - its kind is `clone`;
   - the process table was read (`held is not None`) and does not hold the checkout;
   - a committed citation names its path (`_has_citation` over the committed set);
   - `_repository_identity` of its source equals a `--repo`'s.

   Route a `done` checkout into the run's `prunable` list whenever the run is kept for any reason. Keep `free_checkouts` under the existing `can_prune_inside` condition, list no checkout twice, and leave an unregenerable checkout's `unregenerable-checkout` reason as it is.
3. In `sweep`, report such a removal as `regenerable clone a committed artifact names` rather than `uncited regenerable checkout`. Leave the other reasons and the removal record's `head` and `source` as they are.
4. Keep every other keep rule:
   - `_keep_borrowed` still strips a borrowed source;
   - `sweep`'s `unattributed`, `foreign-run` and `foreign-worktree` reasons still clear a run's `prunable` list;
   - a worktree, an uncited or working-tree-only-cited clone, a foreign-source clone, a dirty or unreachable clone and a held clone stay kept under this card's rule. IMPL-13, next in this agent, frees a clean uncited clone only when its source chain ends at a checkout this card frees;
   - G-70's no-time rule stays: the change reads no time.
5. Tests in `tests/test_evidence_retention.py`:
   - `test_a_committed_citation_frees_a_repo_clone_even_in_a_live_run`. In one `active-state` run, five checkouts: a committed-cited clean clone of the source, an uncited clone, a clone of another repository, a held clone and a cited worktree. `classify` keeps the run with `["active-state", "cited", "open-handle"]` and frees exactly the first clone.
   - `test_sweep_names_why_it_frees_a_committed_clone_of_a_live_run`, the test v55's reading names. The real `sweep` CLI, dry, over a project evidence root, removes `[("live/outcome-target-1", "regenerable clone a committed artifact names")]`, and the clone still exists.
   - In `test_cited_whole_run_returns_only_clean_uncited_checkouts`, move the clone's citation into an untracked draft, so the test pins the working-tree citation keep (G-176). Leave its other assertions byte-identical.

Follow the pattern in: `classify`'s existing `free_checkouts` path and `_keep_borrowed`, and the module's `repository`, `clone`, `worktree`, `make_run`, `classified`, `entry` and `main` test helpers. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v55/fix.patch` (SHA-256 `2af5f2d9e5ae757a9b2c7ad139b6473330cdab2b60563c11db9d3c234fbcbc6d`) carries steps 1 to 5 in its `tools/evidence_retention.py` and `tests/test_evidence_retention.py` hunks. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`. Never run `evidence_retention.py sweep`, `prune` or `close` against this host's live roots.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `classify` frees a checkout inside a kept run under this card's rule exactly when it is a regenerable clone, the process table is readable and does not hold it, a committed artifact of a `--repo` names its path, and its source's identity equals a `--repo`'s. Every other checkout keeps the classification it has at the planning base, except a clean clone whose source chain ends at such a checkout, which IMPL-13 frees under its own reason.
- [ ] `test_a_committed_citation_frees_a_repo_clone_even_in_a_live_run` exists and passes. Of five checkouts in an `active-state` run it frees exactly the committed-cited clean clone of the source and keeps the uncited, foreign, held and worktree checkouts, by `assertEqual` on the reasons and the freed paths.
- [ ] `test_sweep_names_why_it_frees_a_committed_clone_of_a_live_run` exists and passes. The real `sweep` CLI, dry, removes `[("live/outcome-target-1", "regenerable clone a committed artifact names")]` and leaves the clone on disk. With `tools/evidence_retention.py` at the planning base both new tests fail `AssertionError: Lists differ`.
- [ ] `test_cited_whole_run_returns_only_clean_uncited_checkouts` passes with the clone's citation moved into an untracked draft, its other assertions byte-identical. `test_a_clone_another_kept_clone_borrows_from_is_never_free` and `test_sweep_keeps_foreign_and_cited_runs_and_removes_only_safe_items` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v55 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. Its fixture is the production case: the real `sweep` CLI, dry, over a project evidence root whose `active-state` run holds a clean clone of the `--repo` that a committed file of that repository names. The live dry sweep this card's Reading records is BC-6's, read after the 16.12.4 release. No writer runs it, and whether it runs earlier is the verifier's call.

#### Edge cases
- A clone named only by a working-tree file, such as an in-flight verifier's uncommitted report, stays kept, because only committed citations free it. The changed test pins that.
- A clone whose source is another repository stays kept, so the frozen Asystent repro clone the active cycle uses through `ASYSTENT_REPRO_ROOT` is never freed by a toolkit `--repo` sweep.
- A worktree stays kept even when committed-cited, because a live wave's writer worktree holds no handle between turns.
- An unreadable process table (`lsof` failing) frees nothing new, because `done` needs `held is not None`. The run itself is kept `open-handle` as before.
- A borrowed source stays kept: `_keep_borrowed` runs after `classify` and strips a source another kept checkout borrows from, so no surviving clone loses its alternates.
- In a legacy root, an `unattributed` or `foreign-run` run's `prunable` list is still cleared by `sweep`, so no finished clone leaves such a run.
- A dirty clone stays `unregenerable-checkout` and kept: its bytes are not in Git.
- Not testable here, and why: which clones the live dry sweep frees on this host at a given moment, which depends on the live checkouts and on what `main` cites. BC-6 reads it after the release. The card's tests read the rule over fixtures.

#### Test scenarios
- **Unit:** `classify` over one `active-state` run with five checkouts returns status `keep`, reasons `["active-state", "cited", "open-handle"]`, and a freed list equal to the committed-cited clone of the source alone. At the planning base the freed list is `[]`, and the test fails `AssertionError: Lists differ: [] != ['live/verify-target-1']`.
- **Integration:** `evidence_retention.py sweep --repo <source> --root <evidence>`, dry, over one `active-state` run whose clone a committed `report.md` names, lists that clone under `evidence-runs` with reason `regenerable clone a committed artifact names` and removes nothing from disk. At the planning base the list is `[]`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-13

### IMPL-6: The delivery-flow fixture lives under the excluded work root, so a killed run leaves the checkout clean

**Source:** `docs/audits/pragmatic-review-report-v55.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — The e2e fixture leaves the checkout root
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_delivery_flow_e2e` 1,179.7 s; the seconds figure is retained only to size the run.

#### Context

`DeliveryFlowE2ETests.setUpClass` in `tests/test_delivery_flow_e2e.py` creates its fixture tree with `tempfile.TemporaryDirectory(prefix=".plumbrule-delivery-flow-", dir=ROOT)`, in the checkout root. The module runs close to the runner's 1,800 s bound: 1,179.7 s at the 16.12.3 gate (this card's Test baseline), and the source records 1,515.4 s and 1,566.7 s on earlier gates and a kill at 1,800.03 s at `38ae17fb`. `_collect_child` kills a timed-out module with SIGKILL, so `tearDownClass` never runs. The fixture tree then stays in the checkout root: Python files and ten nested clones, untracked and not ignored. The same gate clone's `ruff format --check .` fails, and `_checkout_info` reads the clone as dirty and therefore keeps it for ever. That is the second failure of the 16.12.3 release gate's first run.

`evidence_retention.provision_kind(ROOT, "scratch")` returns `<work root>/scratch`, under `.plumbrule/tmp.noindex/`, which it first excludes through the common Git directory's `info/exclude`. `tools/protected_workspace.py` already places its scratch there the same way.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v55.md#CR-02` — Read how: `python3 -m unittest tests.test_delivery_flow_e2e.FixtureResidueTests.test_a_killed_runs_fixture_residue_leaves_the_checkout_clean`, run from the repository root. This is an exact structural reading, and it does not start `DeliveryFlowE2ETests.setUpClass`. Revert probe: with `fixture_parent()` returning `ROOT` it reads `FAILED`

Value at emission: At `f91fa006` the test is absent. With the placement reverted to `ROOT` it reads `FAILED (failures=1)`, with `'?? .plumbrule-delivery-flow-h_vebfea/unformatted.py'` as the new line (`test.log`, Run 5), and with `fix.patch` it reads `OK` (Run 6)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: module 'tests.test_delivery_flow_e2e' has no attribute 'FixtureResidueTests'`;
- with the eight prototypes applied (`probe-fix`): exit 0, `Ran 1 test`, `OK`. In that fresh clone the call wrote the work-root line `/.plumbrule/tmp.noindex/` to the clone's own `.git/info/exclude` (1 matching line after; the untouched `clone` reads 0) and created `.plumbrule/tmp.noindex/scratch/`. Afterwards `git status --porcelain --untracked-files=all` showed no line other than the twenty-two prototype edits.

The cell's revert check ran in the first pass at `c82f09f1`, over a file byte-identical at the planning base, and is carried. With `fixture_parent()` returning `ROOT`, it exited 1, `FAILED (failures=1)`, with `'?? .plumbrule-delivery-flow-23j8iejs/unformatted.py'` as the new status line.

Planning probes:
- The two other readers of a clone's `.git/info/exclude`, in `tests/test_codex_wave.py` and `tests/test_wave_driver.py`, count `/.venv` lines in fixture clones, not in the toolkit checkout. No test reads the toolkit checkout's own exclude file or work root.
- v55's `test.log` Run 7 records the fixture class run from its new location at `f91fa006` with the fix: `setUpClass` and two flow tests `OK` in 368 s, with residue 0 under `ROOT` and 0 under the work root's `scratch`. It is carried as data, and this planner did not run the class.

#### What to do

1. In `tests/test_delivery_flow_e2e.py`, import `evidence_retention` with the module's other `tools` imports, and add a module function `fixture_parent()` returning `evidence_retention.provision_kind(ROOT, "scratch")`, with a one-line docstring saying why.
2. In `DeliveryFlowE2ETests.setUpClass`, change only `dir=ROOT` to `dir=fixture_parent()`. Keep the prefix, the `source_status` read before it, `tearDownClass` and its status comparison byte-identical.
3. Add `FixtureResidueTests.test_a_killed_runs_fixture_residue_leaves_the_checkout_clean`, the test v55's reading names, before `DeliveryFlowE2ETests`.
   - Read the checkout's `git status --porcelain --untracked-files=all`.
   - Create a residue directory with the module's prefix under `fixture_parent()`, holding an unformatted `unformatted.py`, and remove it in cleanup.
   - Read the status again, and assert with `assertEqual` that `_new_status_lines(before, after)` is `set()`.
   - It does not start `DeliveryFlowE2ETests.setUpClass`.

Follow the pattern in: `tools/protected_workspace.py`'s `evidence_retention.provision_kind(self.root, "scratch")`, and the module's own `git` and `_new_status_lines`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v55/fix.patch` (SHA-256 `2af5f2d9e5ae757a9b2c7ad139b6473330cdab2b60563c11db9d3c234fbcbc6d`) carries steps 1 to 3 in its `tests/test_delivery_flow_e2e.py` hunks. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_delivery_flow_e2e` whole: it takes about twenty minutes on this host.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tests/test_delivery_flow_e2e.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `DeliveryFlowE2ETests.setUpClass` creates its fixture under `fixture_parent()`, which returns `evidence_retention.provision_kind(ROOT, "scratch")`. The prefix, `source_status`, `tearDownClass` and its status comparison are byte-identical to the planning base's.
- [ ] `FixtureResidueTests.test_a_killed_runs_fixture_residue_leaves_the_checkout_clean` exists and passes, comparing the set of new status lines with `set()` by `assertEqual`. With `fixture_parent()` returning `ROOT` it fails with `AssertionError`, naming the residue's `unformatted.py` as a new `??` line.
- [ ] `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, `tests.test_delivery_flow_e2e` included.
- [ ] Production effect: v55 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`. Its fixture is the production case: residue left where a killed run's fixture lies, read with the module's own status comparison.

#### Edge cases
- In a fresh clone, such as a release-gate or `close-round` final clone, the first call writes the work-root line to that clone's own `.git/info/exclude`. The fixture is then invisible to the clone's `git status` and `ruff format --check .`, and `_checkout_info` reads the clone clean.
- From a linked worktree, `provision_kind` follows the common Git directory, so the fixture lands under the primary checkout's `.plumbrule/tmp.noindex/scratch/`, and the worktree's own status stays clean. No sweep root covers `scratch/`, and v55 drops a cleanup for it, so the card adds none.
- `tearDownClass`'s status check still passes after a completed run, because the excluded tree is invisible to `git status`.
- Not testable, and why: the SIGKILL itself. The test leaves the residue a killed run would leave and reads the status, because killing the module mid-run would take the whole module's run time.

#### Test scenarios
- **Integration:** a residue directory with the module's prefix and an unformatted `.py` file under `fixture_parent()` adds no line to the checkout's `git status --porcelain --untracked-files=all`. With the placement at `ROOT` the test fails, naming `?? .plumbrule-delivery-flow-<suffix>/unformatted.py`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: A non-final wave whose file-owning writers commit nothing still closes, and only a final wave stops

**Source:** `docs/audits/pragmatic-review-report-v57.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — A non-final wave without a writer commit still closes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_wave_driver` 1,109.1 s (271 tests at the baseline); the seconds figure is retained only to size the run.

#### Context

`close` in `tools/wave_driver.py` sets `blocked` when `no_writer_commit(combined_declared, inputs.captures, guide_text)` holds and no delegated writer committed. `no_writer_commit` counts an agent as an owner when one of its cards' `#### Scope` names a file, and holds when every owner's capture produced nothing. A blocked close runs none of `CLOSE_STEPS`. It reports `integrate` as `blocked` with `wave N: blocked — no writer commit`, exits `NO_WRITER_COMMIT_EXIT` (3) and writes no `collect.json`. `close-round` then hands over "The round ends here … re-plan the wave with the operator".

The stop came from OP-07 of `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md`. Its evidence E-02, which v57 quotes, recorded about 1.5 h and $57.79 spent on the final gate, report and verification of a tree no writer had changed. Only `close-round --final` and `launch-verify` pay those costs. On a non-final wave the stop saves an integrate, a collect, a wave gate and a tier-honouring check. In exchange, a file-owning card whose writer legitimately delivers nothing loses its only receipt.

v57 measured that on the e2e fixture, and this card's Reading re-runs it. The blocked wave does not end the round: a later wave is prepared and closed `--final`. The zero-byte card can then be reported only `skipped`, because `before-verifier` refuses it `implemented` with `missing card receipts`. That is the consumer's round-3 `r3-w1`, a repair card whose only open bullet is a probe.

Two shapes already take the ordinary close: a `- Files: none` card's wave (`test_a_measure_only_card_does_not_block_its_wave`), and a zero-byte card beside a committing sibling, because one commit lifts the rule for the whole wave. A writer that claims `OK` over no bytes still meets the independent verifier.

The orchestrator reads the stop in `start-impl/SKILL.md` ("A wave with no writer commit ends …"), and `CLAUDE.md`'s delivery-overhead-cuts bullet restates it.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v57.md#CR-01` — Read how: `python3 -m unittest tests.test_wave_driver.NoWriterCommitTests.test_a_non_final_wave_without_a_writer_commit_still_collects`, run from the repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). This is an exact structural reading. Revert probe: with `tools/wave_driver.py` at `8cb0ef8d` it reads `FAILED`

Value at emission: At `8cb0ef8d` the test is absent. With only the tests added it reads `FAILED (failures=1)` with `AssertionError: 3 == 3` (`test.log`, Run 1). With `fix.patch` it reads `OK` (Run 2)

Re-run at the planning base `3e3b4327`, whose `close` is the one at `8cb0ef8d`:
- as it stands (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'NoWriterCommitTests' has no attribute 'test_a_non_final_wave_without_a_writer_commit_still_collects'`;
- the cell's revert probe ran in the third pass at `8ce6d2d2`, over files byte-identical at this planning base, and is carried: with only the prototype's `tests/test_wave_driver.py` hunks added and `tools/wave_driver.py` unchanged (`probe-unit`), exit 1, `FAILED (failures=1)`, with `AssertionError: 3 == 3`;
- with the eight prototypes applied (`probe-mod`), three classes run by name exit 0: `NoWriterCommitTests` (`Ran 3 tests`, the reading's method among them), `CloseRoundTests` (43, `test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` among them) and `LaunchVerifyTests` (26, `test_launch_verify_default_cards_drop_a_zero_padded_skipped_row`, v56 `CR-01`'s test from `af35c9fe`, among them).

Planning probes, run under the same interpreter:
- In the third pass's `probe-unit` at `8ce6d2d2`, with only the prototype's `tools/wave_driver.py` hunk applied and the existing test's blocked close left without `--final`, `NoWriterCommitTests.test_a_wave_without_a_writer_commit_ends_blocked_before_integration` exited 1, `FAILED (failures=1)`, `AssertionError: 3 != 0`. So that one call must gain `--final`, and the card's test change is not add-only. The second pass read the same at `ae4e5d2e`, and the files are byte-identical at this planning base.
- The `start-impl/SKILL.md` and `CLAUDE.md` hunks were measured in `probe-fix`, under relation 3 of `## Subject history and triage`.
- In `probe-fix`, with the eight prototypes, the prototype's `tools/wave_driver.py` hunk keeps v58 `CR-01`'s line: `grep -c 'module importing a changed file' tools/wave_driver.py` prints `0`, and `render_brief`'s sentence still ends "the final close's full gate runs every other test", whose last word opens the next literal.
- `git grep -n -e 'no writer commit' -e NO_WRITER_COMMIT -e no_writer_commit -- tests tools references '*/SKILL.md' CLAUDE.md` names `tools/wave_driver.py`, `tests/test_wave_driver.py` and the two prose sentences this card rewrites. It also names two comments, in `tools/round_close.py` and `tests/test_round_close.py`, that use the words in another sense. `AGENTS.md` and `README.md` carry neither sentence.

The route probe is the review's own fixture reading of the production effect, and this card's production reading. It is recorded for the verifier and the closing outcome owner. No writer runs it, and it is no reading lead, so `close-round --final` does not run it either, because it writes a module into the checkout it runs in. Run it in a scratch `git clone --shared` of the commit under test, never in the primary checkout, under the published gate's interpreter:
- Rebuild the reviewer's module from v57's `test.log`, whose `## Route probe` section carries it with its SHA-256, from the clone's root: `python3 -c "import hashlib,pathlib,sys;t=pathlib.Path(sys.argv[1]).read_text();s=t.index(chr(96)*3+'python')+10;b=t[s:t.index(chr(96)*3,s)];assert hashlib.sha256(b.encode()).hexdigest()=='8ec2e00c01d3e5867da352f4d09a78144ada845aa49121c128db58d3a8301487';pathlib.Path('tests/probe_v57_e2e.py').write_text(b)" /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v57/test.log`.
- Then run `V57_OUTCOME=implemented python3 -m unittest tests.probe_v57_e2e.ProbeV57.test_probe`. It drives the real `wave_driver.py` and `round_evidence.py` over a two-wave fixture guide. `IMPL-1` sits in wave 1 with `Files: src/a.py`, and its writer returns a record and commits nothing. `IMPL-2` sits in wave 2. The observable is the `READING W1 CLOSE-ROUND`, `READING W1 collect.json exists`, `READING W1 RECEIPTS` and `READING LAUNCH-VERIFY` lines it prints.
- Planning value at the planning base (`probe-e2e`, 76 s at `8ce6d2d2`; the second pass read the same at `ae4e5d2e` in 24 s): `READING W1 CLOSE-ROUND exit 3 status blocked` with the step `('close', 'blocked', 'close:integrate: wave 1: blocked — no writer commit')`, `READING W1 collect.json exists False`, `READING W2 PREPARE ok`, `READING W2 CLOSE-ROUND FINAL exit 0 status ok`, and `READING LAUNCH-VERIFY refused` naming `missing card receipts: IMPL-1`.
- Planning value with v57's prototype applied (`probe-e2e`, 26 s at `8ce6d2d2`; second pass, 32 s): `READING W1 CLOSE-ROUND exit 0 status ok` with the step `('close', 'ok', '7 close step(s)')`, `READING W1 collect.json exists True`, `READING W1 RECEIPTS [(['IMPL-1'], []), ([], [])]`, `READING W2 PREPARE ok`, `READING W2 CLOSE-ROUND FINAL exit 0 status ok` and `READING LAUNCH-VERIFY IMPL-1=implemented ok`. Both sides print `READING HEAD moved by w1 close False`.
- This pass re-ran it with all eight prototypes applied (`probe-unit`, 24 s at `3e3b4327`), because IMPL-14 changes the `declare` that its `prepare` runs. It printed the same lines, `READING W1 CLOSE-ROUND exit 0 status ok`, `READING W1 collect.json exists True`, `READING W1 RECEIPTS [(['IMPL-1'], []), ([], [])]`, `READING W2 PREPARE ok`, `READING W2 CLOSE-ROUND FINAL exit 0 status ok`, `READING LAUNCH-VERIFY IMPL-1=implemented ok` and `READING HEAD moved by w1 close False`, and the module was then deleted. Each of its waves has one agent, so the new refusal has nothing to compare. The as-it-stands value is the third pass's, over byte-identical tools.
- The same module's `ProbeV57Rerun.test_rerun_after_upgrade` ran in the second pass, with the prototype applied over `ae4e5d2e` (12 s), and is carried. It read `READING RERUN first close (HEAD code) exit 3 blocked`, then `READING RERUN second close (fixed code) exit 0 ok`, and `READING RERUN collect.json exists True`. A blocked non-final close therefore reruns to `ok` once upgraded, which is the consumer's route. It compares the working tree with `HEAD`, so it measures nothing once the change is committed, and the card does not owe it.

#### What to do

1. In `close` (`tools/wave_driver.py`), make the `no writer commit` stop belong to a `--final` wave only. `blocked` holds when `inputs.final` is true, `no_writer_commit(…)` holds and no delegated writer committed.
   - A non-final wave of that shape then runs `CLOSE_STEPS` like any other, so `collect` writes the zero-byte writer's receipt and the wave gate and tier honouring run.
   - Keep `no_writer_commit`, `NO_WRITER_COMMIT_EXIT`, the `integrate` step's `blocked` detail, `close-round`'s blocked handover note and the delegated no-delivery route unchanged.
   - Keep `af35c9fe`'s card normalisation in `launch_verify` (v56 `CR-01`, G-178) and `12134a07`'s `## Test scope` sentence in `render_brief` (v58 `CR-01`, G-181) byte-identical.
2. In `tests/test_wave_driver.py`:
   - in `NoWriterCommitTests.test_a_wave_without_a_writer_commit_ends_blocked_before_integration`, pass `--final` to the one close that expects `blocked`, the one over the `close-empty` captures. Leave its assertions and its other closes byte-identical;
   - add `NoWriterCommitTests.test_a_non_final_wave_without_a_writer_commit_still_collects`, the test v57's reading names. Over two zero-byte captures of the two file-owning agents, it first asserts that `subject.no_writer_commit(…)` holds for the wave. It then closes without `--final`, asserts with `assertNotEqual` that the exit is not `NO_WRITER_COMMIT_EXIT`, and asserts with `assertEqual` that the first step is `("integrate", "ok")`.
3. In `start-impl/SKILL.md`, rewrite the sentence "A wave with / no writer commit ends `wave N: blocked — no writer commit`; no gate, report or verification follows." so that only a final wave ends that way, as the prototype's "A final wave / with no commits ends …" does. The file must stay 47,549 B. It lies on the `delivery` family's mandatory path, and a changed byte count would move recorded context figures that this card may not re-record.
4. In `CLAUDE.md`'s delivery-overhead-cuts bullet, make "A wave whose file-owning writers committed nothing ends `wave N: blocked — no writer commit` (exit 3)" name a `` `--final` `` wave. Change no other `CLAUDE.md` byte.
5. Do not change `tools/workflow_codex.py`, `tools/delegated_routing.py`, `tools/inner_redispatch.py`, `tools/report_preflight.py` or `tools/round_evidence.py` in this card. IMPL-3 owns the first, IMPL-14 the last, and the other three stay byte-identical in this round. Add no native `OK — measure-only` declaration, no read of earlier collections to the `--final` stop and no change to `launch-verify`.

Follow the pattern in: `test_a_measure_only_card_does_not_block_its_wave`, the ordinary close a `- Files: none` card's wave already takes, and the class's `captures`, `close`, `launch_input` and `guide_at_base` helpers. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v57/fix.patch` (SHA-256 `6803e754ecbffc6890f0de43035aec2039f9a3399317269b4be8797ba6ab5063`) carries step 1 in its `tools/wave_driver.py` hunk, step 2 in its `tests/test_wave_driver.py` hunks, and steps 3 and 4 in its `start-impl/SKILL.md` and `CLAUDE.md` hunks. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_wave_driver` whole: it took 1,109.1 s at the baseline. Never run the route probe either: it writes a module into your checkout.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`, and change `CLAUDE.md` only as step 4 says.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `start-impl/SKILL.md`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `close` stops a wave with `wave N: blocked — no writer commit` only under `--final`, when every file-owning writer produced nothing and no delegated writer committed. Such a stop exits `NO_WRITER_COMMIT_EXIT`, runs no close step and writes no `collect.json`. A non-final wave of that shape runs its ordinary close steps, the first of them `("integrate", "ok")`. Everything else `close` does is as at the planning base.
- [ ] `NoWriterCommitTests.test_a_non_final_wave_without_a_writer_commit_still_collects` exists and passes. With `tools/wave_driver.py` at the planning base it fails `AssertionError: 3 == 3`.
- [ ] `NoWriterCommitTests.test_a_wave_without_a_writer_commit_ends_blocked_before_integration` passes with `--final` on its blocked close and its assertions byte-identical. `CloseRoundTests.test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked`, `NoWriterCommitTests.test_a_measure_only_card_does_not_block_its_wave` and `LaunchVerifyTests.test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` pass unchanged. G-181's reading, `grep -c "module importing a changed file" tools/wave_driver.py` from the repository root, still prints `0`.
- [ ] `start-impl/SKILL.md` says that only a final wave with no commits ends `wave N: blocked — no writer commit`, and it is 47,549 B, as at the planning base (`wc -c start-impl/SKILL.md`). `CLAUDE.md`'s bullet names a `` `--final` `` wave, and no other byte of it changes. `tests.test_skill_behaviour`, `tests.test_version_consistency`, `tests.test_project_context_contract` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, run at the round's result commit under the published gate's interpreter:
  - v57 `CR-01`'s reading prints `OK`;
  - the route probe of this card's `#### Reading at guide time`, in a scratch clone of that commit, prints `READING W1 CLOSE-ROUND exit 0 status ok`, `READING W1 collect.json exists True`, `READING W1 RECEIPTS [(['IMPL-1'], []), ([], [])]` and `READING LAUNCH-VERIFY IMPL-1=implemented ok`. At the planning base it prints `exit 3 status blocked`, `False`, no receipts line, and `READING LAUNCH-VERIFY refused` naming `missing card receipts: IMPL-1`;
  - the `--final` stop still blocks: `CloseRoundTests.test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` passes.

#### Edge cases
- A final wave whose file-owning writers all produced nothing still ends `blocked` before the full gate, report and verifier, which is OP-07's measured case: `CloseRoundTests.test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` passes unchanged.
- A non-final zero-byte close moves no `HEAD`: the route probe prints `READING HEAD moved by w1 close False` with and without the change.
- A zero-byte writer's receipt names its card and no paths (`(['IMPL-1'], [])`). `before-verifier` therefore admits the card `implemented`, and the independent verifier re-measures it like any other card.
- A delegated wave is unchanged. A delegated writer's commit still lifts the stop, and a delegated no-delivery workstream still takes the delegated route, which `OK — measure-only` lifts.
- A final zero-byte wave after earlier waves that did deliver still stops. That is v57's priced residue, and the card adds no read of earlier collections.
- Not testable, and why: whether an orchestrator that reads the rewritten sentence reruns a wave's close instead of re-planning it. That is a model following documentation. The card tests the close and the text.

#### Test scenarios
- **Integration:** the real `close` CLI over the stub toolkit and two zero-byte captures of file-owning agents. Without `--final` it returns an exit other than 3, and its first step is `("integrate", "ok")`. With `--final` it returns 3 with `[("integrate", "blocked", "wave 1: blocked — no writer commit")]` and calls no tool. At the planning base the first case returns 3, and the test fails `AssertionError: 3 == 3`.
- **Integration:** the route probe on the e2e fixture. Wave 1's `close-round` exits 0 and writes a `collect.json` holding `IMPL-1`'s receipt, and `launch-verify` admits `IMPL-1` `implemented`. At the planning base wave 1 exits 3 with no collection, and `launch-verify` refuses `missing card receipts: IMPL-1`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: The two evergreen measures read the vault's three date notations

**Source:** `docs/audits/pragmatic-review-report-v59.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_brain_memory_contract` 89.0 s (67 tests at the baseline), `tests.test_memory_curate_terminal_gate` 0.8 s, `tests.test_skill_behaviour` 34.9 s; the seconds figures are retained only to size the run.

#### Context

`brain-memory/SKILL.md` `### The evergreen files: one vintage, no inline history` prints two measures per core file, each a ceiling. Vintages are the distinct dates in frontmatter date keys and in headings, ceiling 1. Inline history is the headings that carry a date, ceiling 0. `memory-curate` Phase 4 re-reads exactly these two against each core file, reports the number per file, and may "never invent a third measure in passing". Both commands match only the ISO form `20[0-9]{2}-[0-9]{2}-[0-9]{2}`.

The vault also writes `DD.MM.YYYY` and a day with a Polish month name. On the reviewer's read-only reading of this host's core files, the ISO-only commands report `AI/Current-State.md` as having no dated section, though eight of its headings carry a Polish month name (Reading). So the measure that enforces the 2026-08-19 decision passes the file that decision was about. No test reads the commands, so nothing caught the blind spot.

The source's fix is one date pattern `D` before measure 1, which both commands read. They stay two measures, so `memory-curate`'s rule holds.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v59.md#CR-01` — Read how: From the repository root: `python3 -m unittest tests.test_brain_memory_contract.EvergreenMeasureTests`. The observable is the exit status of the two tests the card adds, which extract the skill's own bash blocks and run them as a `bash` subprocess. Revert probe: with the unpatched skill they error (`IndexError`, the pattern block is absent), and the unpatched commands read 1 and 2 on that fixture

Value at emission: the tests are absent at `c4c886a695f3fe9688bc5cff25483e8de728025c`; with `fix.patch` `Ran 2 tests … OK`, and the unpatched commands read inline history `1` and vintages `2` on the fixture (`test.log`)

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. This lead carries the cell's command, so the final close runs it:

`brain-memory/SKILL.md` — From the repository root run `python3 -m unittest tests.test_brain_memory_contract.EvergreenMeasureTests`. This is an exact structural reading: the exit status of the two tests.

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: module 'tests.test_brain_memory_contract' has no attribute 'EvergreenMeasureTests'`;
- the cell's revert probe ran in the third pass at `8ce6d2d2`, over files byte-identical at this planning base, and is carried: with only the prototype's test class added and `brain-memory/SKILL.md` unchanged (`probe-unit`), exit 1, `Ran 2 tests`, `FAILED (errors=2)`, with `IndexError: list index out of range`. The planning base's two commands, run the same way over the test's own fixture under `LC_ALL=C`, read vintages `2` and inline history `1`;
- with the eight prototypes applied (`probe-mod`): `tests.test_brain_memory_contract` exits 0 whole, `Ran 71 tests`, `OK`, `EvergreenMeasureTests` included. IMPL-16's step-2 edit leaves the evergreen section's three `bash` blocks as they are.

Planning probes, run under the same interpreter:
- The reviewer's read-only reading of this host's core files, carried from v59's `test.log` (CR-01 block) as data, identical under `LANG=pl_PL.UTF-8` and `LC_ALL=C`. Vintages and headings, old commands then new: `Current-State.md` `1`→`7` and `0`→`8`; `Environment.md` `9`→`10` and `9`→`10`; `Working-Agreement.md`, `Owner-Profile.md`, `Vault-Map.md` and `__manifest.md` `1`→`1` and `0`→`0`. This planner did not read the vault.
- No test pins the commands: `Two measures per core file` and `grep -hoE` name only `brain-memory/SKILL.md` (`## Subject history and triage`, pinned text for v59). `memory-curate/SKILL.md` Phase 4 cites the section and restates no command, so it needs no edit.
- With the eight prototypes applied, `tests.test_brain_memory_contract` passes whole (`Ran 71 tests`, `OK`), and so do `tests.test_memory_curate_terminal_gate` (22, v62's three tests included) and `tests.test_skill_behaviour` (294).

#### What to do

1. In `brain-memory/SKILL.md` `### The evergreen files: one vintage, no inline history`, extend the sentence "Two measures per core file, each a ceiling, each read with one command." to say that both read one date pattern, and add one `bash` block after it that assigns the pattern to `D`. The pattern matches any of three notations:
   - ISO, `20[0-9]{2}-[0-9]{2}-[0-9]{2}`;
   - `DD.MM.YYYY`, `[0-9]{1,2}\.[0-9]{1,2}\.20[0-9]{2}`;
   - a 1–2 digit day, a space, one of `stycznia`, `lutego`, `marca`, `kwietnia`, `maja`, `czerwca`, `lipca`, `sierpnia`, `września`, `października`, `listopada` or `grudnia`, a space and `20[0-9]{2}`.
2. Make both measure commands read `"$D"` in place of the ISO literal, in double quotes so that it expands:
   - the vintage command's heading alternative becomes `^#{1,6}.*($D).*`, and its second `grep -oE` reads `"$D"`;
   - the inline-history command becomes `grep -cE "^#{1,6}.*($D)" "$f"`.

   Keep both ceilings, both `Measured 2026-08-19` lines, the decision paragraph and the sentence "Both measures clear the three files nobody complained about …" byte-identical. Add no English month names, no third measure and no measure anywhere else.
3. Add the class `EvergreenMeasureTests` at the end of `tests/test_brain_memory_contract.py`, the class v59's reading names.
   - It extracts the section's `bash` blocks in order: the pattern, vintages, inline history.
   - It runs each measure exactly as printed, as `bash -c` over the pattern block, `f="$1"` and the measure, with the file as `$1` and `LC_ALL=C`.
   - Its temporary core file holds `updated: 2026-11-04`, one heading per notation (ISO, `DD.MM.YYYY`, a Polish month name), one dateless heading and one dated paragraph line.
   - It asserts with `assertEqual` that each command exits 0, that inline history reads `3` and that vintages read `4`.
4. Do not change `memory-curate/SKILL.md`, `references/memory-schema.md` or any other section of `brain-memory/SKILL.md` in this card. IMPL-10, IMPL-12 and IMPL-16 own the other edits to `brain-memory/SKILL.md`, IMPL-11 and IMPL-15 those to `memory-curate/SKILL.md`, and `references/memory-schema.md` stays byte-identical in this round.

Follow the pattern in: the section's own two `bash` blocks, and the module's `ROOT`, `subprocess` and `tempfile` use. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v59/fix-CR-01.patch` (SHA-256 `b8621c334d190efbcdec8fdc86a024829156d1c7d87f89354706e6e3a429da99`) carries steps 1 to 3, and `…/v59/fix.patch` (SHA-256 `9482c310124a8884de472968f32e5b52a05613490d360197e57557074254a856`) carries them beside IMPL-9 to IMPL-12's. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`: this card's test uses a temporary file only.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `brain-memory/SKILL.md`, `tests/test_brain_memory_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `brain-memory/SKILL.md`'s evergreen section defines one date pattern `D` in its own `bash` block before measure 1, covering ISO, `DD.MM.YYYY` and a 1–2 digit day with one of the twelve Polish genitive month names and a year. Both measure commands read `"$D"`. Both ceilings, both `Measured 2026-08-19` lines and the decision paragraph are byte-identical to the planning base's.
- [ ] `EvergreenMeasureTests` exists at the end of `tests/test_brain_memory_contract.py` and passes, running both commands exactly as the skill prints them: inline history `3` and vintages `4` on its fixture, each asserted with `assertEqual`. With `brain-memory/SKILL.md` at the planning base its two tests error with `IndexError: list index out of range`.
- [ ] `tests.test_brain_memory_contract`, `tests.test_memory_curate_terminal_gate`, `tests.test_skill_behaviour` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v59 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK` (`Ran 2 tests`). At the planning base it errors with `AttributeError`, the class being absent. Its fixture is the production case: one heading in each notation the vault writes, run exactly as printed through the commands `memory-curate` Phase 4 re-reads.

#### Edge cases
- A heading dated in any of the three notations counts once as inline history, and a dated paragraph line counts for neither measure: on the fixture, inline history reads `3` and not `4`.
- `updated: 2026-11-04` counts as a vintage beside the three heading dates, so vintages read `4`, one per distinct date.
- A vintage date that a heading writes in a second notation counts twice. That is the source's priced residue: such a heading already fails measure 2, whose ceiling is 0, so no file that passes both measures changes verdict.
- Both commands run under `bash -c` exactly as printed, so a quoting change that stops `$D` from expanding fails the test by its count rather than passing silently.
- The test pins the C locale. The reviewer read the same values under `LANG=pl_PL.UTF-8` and `LC_ALL=C` on this host's core files (Reading).
- Not testable here, and why: whether the vault later writes a fourth notation, such as an English month name. That is vault content, which no planning or delivery reading opens.

#### Test scenarios
- **Integration:** both measure commands, extracted from the skill and run under `bash -c` over a core file with an ISO, a `DD.MM.YYYY` and a Polish-month heading, a dateless heading, a dated paragraph line and `updated: 2026-11-04`, read inline history `3` and vintages `4`. Against the planning base's skill the extraction finds two blocks and both tests error `IndexError`, and the planning base's commands read `1` and `2` on the same file.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: The session-quality lint admits one session that implemented and verified, and a live configuration

**Source:** `docs/audits/pragmatic-review-report-v59.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_brain_memory_contract` 89.0 s, `tests.test_brain_memory_setup_contract` 37.6 s, `tests.test_dependency_contract` 4.8 s; the seconds figures are retained only to size the run.

#### Context

`doctor.sh --session-quality` lints session notes through `brain-memory/setup/session_quality.py`. It runs at write time with `--note <basename>`, from `brain-memory` SAVE and `/session-wrap-up`, and over the whole corpus when the curator runs it. Its pair check refuses every `record_type` / `delivery_state` pair that `ALLOWED_STATES` does not list, printing `FAIL sesja <note>: niedozwolona para record_type: <type> / delivery_state: <state>`, and the lint exits 1.

No pair says "implemented and verified in this session": `implementation` admits `implemented`, `partial`, `blocked` and `superseded`, and `configuration` has no `deployed`. The reviewer's census of this host's vault found eight pair refusals, four of them on honest notes that carry the evidence their state needs (Reading). `verification / verified` would misname a session that did the implementing.

Admitting the two pairs admits no unproved claim. `_delivery_binding` still requires a verified `verify` ref for `verified` and a `live` ref for `deployed`, and without one the note's effective state reads `unresolved`. The table entered with contract v3 in `ffdec2bc` and was ported to Python in `0305e1a2`, and neither records why the two pairs were absent.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v59.md#CR-02` — Read how: From the repository root: `python3 -m unittest tests.test_brain_memory_contract.ReceiptProfileContractTests.test_one_session_that_implemented_and_verified_is_a_legal_pair`. The observable is the exit status of the test the card adds, which writes a throwaway vault and runs the real `doctor.sh`. Revert probe: against the unpatched `ALLOWED_STATES` it fails both subtests on `niedozwolona para`

Value at emission: the test is absent at `c4c886a695f3fe9688bc5cff25483e8de728025c`; with the test and the unpatched table `FAILED (failures=2)`; with `fix.patch` `OK` (`test.log`)

The cell's own line leads with prose, so this lead carries its command for `close-round --final`:

`brain-memory/setup/session_quality.py` — From the repository root run `python3 -m unittest tests.test_brain_memory_contract.ReceiptProfileContractTests.test_one_session_that_implemented_and_verified_is_a_legal_pair`. This is an exact structural reading: the exit status of the test.

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'ReceiptProfileContractTests' has no attribute 'test_one_session_that_implemented_and_verified_is_a_legal_pair'`;
- the cell's revert probe ran in the third pass at `8ce6d2d2`, over files byte-identical at this planning base, and is carried: with only the prototype's test half added and `ALLOWED_STATES` unchanged (`probe-unit`), exit 1, `Ran 1 test`, `FAILED (failures=2)`. The two subtests name `FAIL sesja 2026-07-26-0900-claude-wdrozone-i-zweryfikowane.md: niedozwolona para record_type: implementation / delivery_state: verified` and the same line for `configuration / delivery_state: deployed`. In that state the second new test, `test_a_pair_the_table_still_refuses_fails_by_name`, passes (`Ran 1 test`, `OK`), because it pins refusals the planning base already makes;
- with the eight prototypes applied (`probe-mod`): `tests.test_brain_memory_contract` exits 0 whole, `Ran 71 tests`, `OK`, both new tests included.

Planning probes:
- The reviewer's census of this host's vault, `bash brain-memory/setup/doctor.sh --session-quality` without `--since`, read-only and carried from v59's `test.log` as data. At `c4c886a6` it exits 1 after 96 s with 8 `niedozwolona para` lines. With the fix 4 remain: `verification / deployed`, `decision / planned`, `decision / blocked` and `investigation / verified`. The four honest notes are three `implementation / verified` notes, `2026-09-06-2000-claude-szallas-delivery-takeover.md`, `2026-10-28-0925-claude-szallas-booking-record-cycle.md` and `2026-10-30-0825-claude-elementary-dat2719-review-cycle.md`, and one `configuration / deployed` note, `2026-10-20-1252-codex-product-obsession-cloud.md`. This planner did not read the vault.
- The fixture vault's bad-pair note is `implementation-guide / verified`, which stays refused, so `BrainMemoryContractTests.test_disallowed_record_type_delivery_state_pair_fails` keeps its subject.
- `tests/test_dependency_contract.py` reads `session_quality.py` only for its `yaml` import (`test_pyyaml_is_imported_by_the_production_session_reader`), which this card leaves as it is.
- With the eight prototypes applied, `tests.test_brain_memory_contract` (71), `tests.test_brain_memory_setup_contract` (31) and `tests.test_dependency_contract` (22) pass whole.

#### What to do

1. In `ALLOWED_STATES` (`brain-memory/setup/session_quality.py`), add `"verified"` to the `"implementation"` set after `"implemented"`, and `"deployed"` to the `"configuration"` set after `"verified"`. Change no other entry, and leave `_delivery_binding` and the pair check byte-identical.
2. In `ReceiptProfileContractTests` (`tests/test_brain_memory_contract.py`), add a helper `delivery_note(record_type, delivery_state)` that builds the class's `note(profile=None, …)` with a `## Stan wykonania i provenance` section and the given pair. Then add two tests, each pair in its own `subTest`:
   - `test_one_session_that_implemented_and_verified_is_a_legal_pair`, the test v59's reading names: for `implementation / verified` and `configuration / deployed`, `self.lint` over one note reports no failure line about it, by `assertEqual` on `failures_about(…)` and `[]`;
   - `test_a_pair_the_table_still_refuses_fails_by_name`: for `implementation-report / verified`, `verification / deployed` and `decision / planned`, the failure lines about the note equal exactly the one line `FAIL sesja {name}: niedozwolona para record_type: {record_type} / delivery_state: {state}`, by `assertEqual`.
3. Admit no other pair. `verification / deployed`, `implementation-report / verified`, a separate state field, two notes per session, a validator hint and dropping the table for delivery types all stay rejected, as the source records.
4. The source's Location also names the vault's `AI/Sessions/__manifest.md`. That is no tracked path of this repository: its "Dozwolone pary" sentence is vault text, which the curator changes (G-182), so leave it to them. Leave the fixture vaults under `tests/fixtures/brain-memory/` byte-identical as well.

Follow the pattern in: `ReceiptProfileContractTests`'s `note`, `lint` and `failures_about` helpers, and `test_a_note_declaring_no_profile_is_not_measured_against_one`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v59/fix-CR-02.patch` (SHA-256 `7e025ef753e866ddac6230c7b089abfdfcad7cab7e025037c5ea574956f33030`) carries steps 1 and 2. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`, and never run `doctor.sh` against it: this card's tests write throwaway vaults.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `brain-memory/setup/session_quality.py`, `tests/test_brain_memory_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `ALLOWED_STATES["implementation"]` holds `implemented`, `verified`, `partial`, `blocked` and `superseded`, and `ALLOWED_STATES["configuration"]` adds `deployed` to its five states. Every other entry, the pair check and `_delivery_binding` are byte-identical to the planning base's.
- [ ] `test_one_session_that_implemented_and_verified_is_a_legal_pair` exists in `ReceiptProfileContractTests` and passes, asserting with `assertEqual` that neither pair's note draws a failure line. Against the planning base's `ALLOWED_STATES` it fails both subtests with `niedozwolona para`.
- [ ] `test_a_pair_the_table_still_refuses_fails_by_name` exists and passes, asserting for each of `implementation-report / verified`, `verification / deployed` and `decision / planned` the one whole failure line, by `assertEqual`.
- [ ] `BrainMemoryContractTests.test_disallowed_record_type_delivery_state_pair_fails`, `tests.test_brain_memory_setup_contract`, `tests.test_dependency_contract` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v59 `CR-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. At the planning base it errors with `AttributeError`, the test being absent. Its fixture is the production case: the real `doctor.sh --session-quality` over a throwaway vault holding one note for each pair that four honest notes of this host's vault carry.

#### Edge cases
- A note admitted as `implementation / verified` with no verified `verify` ref still reads `unresolved` through `_delivery_binding`. The card admits the pair, never the claim.
- `implementation-report / verified` stays refused, because a report is the implementer's artifact and only verification may say resolved.
- `verification / deployed` stays refused, because `release / deployed` already carries that state with the same `live:` evidence.
- The refusal test pins two of the census's four remaining shapes, `verification / deployed` and `decision / planned`, plus `implementation-report / verified`, on a throwaway vault. Not testable here, and why: the vault's own four notes. They are vault content, which no planning or delivery reading opens.

#### Test scenarios
- **Integration:** the real `doctor.sh` over a throwaway vault reports no failure line about one `implementation / verified` note, nor about one `configuration / deployed` note. Against the planning base's table each draws `FAIL sesja …: niedozwolona para …`, and the test fails `FAILED (failures=2)`.
- **Integration:** the same lint over one `implementation-report / verified`, one `verification / deployed` and one `decision / planned` note reports exactly one whole refusal line each.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: RECALL loses the stale size constant, and the size bullet names the read bound that exists

**Source:** `docs/audits/pragmatic-review-report-v59.md#CR-03`
**Severity/Priority:** 💡 low
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_memory_curate_terminal_gate` 0.8 s, `tests.test_brain_memory_contract` 89.0 s, `tests.test_skill_behaviour` 34.9 s; the seconds figures are retained only to size the run.

#### Context

RECALL step 1 says "Reading both is ~46 KB (measured 2026-08-19), and most sessions do not need both." The figure is a dated constant. OP-23 asked for it to be remeasured or stated as a derived reading, and it has gone stale again (Reading).

The evergreen section's bullet "**Size is not measured.**" is accurate about the two measures, but it led the curator to conclude that no size ceiling exists. One does. `references/memory-schema.md` `### The shared vault — one bounded read` caps the agreement read at 40,000 B with 8,192 B minimum headroom, and reports a breach by name.

The fix deletes the constant and points the bullet at that bound. It adds no third measure.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v59.md#CR-03` — Read how: `grep -c -e '~46 KB' -e 'Size is not measured' brain-memory/SKILL.md`, run from the repository root; proxy: the two literal strings, one each in RECALL step 1 and the evergreen bullet; negative control: `references/memory-schema.md` → `0`

Value at emission: `2` at `c4c886a6`; `0` with `fix.patch` (`test.log`)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): `2`; the negative control over `references/memory-schema.md`: `0`;
- with the eight prototypes applied (`probe-fix`): `0`; the negative control: `0`.

`grep -c` exits 1 when it counts no line, so `close-round --final` records the fixed reading as `0 (exit 1)`.

Planning probes:
- The reviewer's sizes, carried from v59's finding row and `test.log` (R7 reading) as data: `Working-Agreement.md` 88,201 B and `Owner-Profile.md` 18,124 B, 106,325 B together against the constant's ~46 KB, so the agreement alone is over the 40,000 B bound by 48,201 B. This planner did not read the vault.
- `grep -rn "46 KB" tests/` prints nothing, and `Size is not measured` names only `brain-memory/SKILL.md`. `StartupRoutingContractTests.test_the_schema_states_one_bound_and_the_minimum_headroom_rule` in `tests/test_brain_memory_contract.py` counts `40,000` in `references/memory-schema.md` alone, and the new bullet names no figure.
- With the eight prototypes applied, `tests.test_brain_memory_contract` (71), `tests.test_memory_curate_terminal_gate` (22) and `tests.test_skill_behaviour` (294) pass whole.

#### What to do

1. In `brain-memory/SKILL.md` RECALL step 1, replace "Reading both is ~46 KB (measured 2026-08-19), and most sessions do not need both." with "Most sessions do not need both." Leave the rest of the step byte-identical.
2. In `### The evergreen files: one vintage, no inline history`, replace the bullet "**Size is not measured.** A core file may be long and entirely current; both failures above are supersession and vintage, not length." with "**Size is not one of these measures.** A core file may be long and entirely current; both failures above are supersession and vintage, not length. The one size ceiling is the agreement's read bound in `references/memory-schema.md`, reported there by name."
3. Leave `references/memory-schema.md` byte-identical, its dated figures included (v59's `## Priced and kept`), and add no measure. IMPL-8, IMPL-12 and IMPL-16 own the other edits to `brain-memory/SKILL.md`. IMPL-16 rewrites step 2, the line after step 1, and its prototype hunk expects this card's step-1 text as context.

Follow the pattern in: the source's own replacement text above. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v59/fix-CR-03.patch` (SHA-256 `88ee4817208776815ecb6061fab81b74ad413620a6a50204199028365f82643c`) carries steps 1 and 2. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `brain-memory/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] RECALL step 1 ends "Most sessions do not need both." and carries no size figure. The evergreen section's size bullet reads as step 2 states, naming `references/memory-schema.md`'s read bound and no figure. `references/memory-schema.md` is byte-identical to the planning base's.
- [ ] `tests.test_memory_curate_terminal_gate`, `tests.test_brain_memory_contract`, `tests.test_skill_behaviour` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v59 `CR-03`'s reading, run from the toolkit repository root at the round's result commit, prints `0` (`2` at the planning base), and its negative control over `references/memory-schema.md` prints `0`. The file is the RECALL every `brain-memory` invocation reads.

#### Edge cases
- The bound the bullet names is the one `StartupRoutingContractTests.test_the_schema_states_one_bound_and_the_minimum_headroom_rule` pins at 40,000 B in `references/memory-schema.md`. The bullet names no figure, so that count stays 1 and the figure keeps one home.
- RECALL's lookup still carries `*before* retrieval`, `bounded query slice` and `lexical search`, which `recall_defects` in `tests/test_memory_curate_terminal_gate.py` requires. Step 1's edit touches none of them.
- Restoring the deleted constant or sentence is caught by this card's reading, which reads `1` or `2` again, and not by a test. A test pinning the absence of prose would be a new prose assertion, which the source does not propose (`## Triage notes`).
- Not testable, and why: whether an agent that reads RECALL stops treating ~46 KB as the cost of the read. That is a model following text.

#### Test scenarios
- **Integration:** `tests.test_memory_curate_terminal_gate`'s `recall_defects` passes over the rewritten RECALL. The card adds no test, so its falsifying check is its reading: restoring either string makes the grep read `1` or `2` instead of `0`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-16

### IMPL-11: Phase 1 rebuilds `## Recent` alone, because the read path derives the other two views itself

**Source:** `docs/audits/pragmatic-review-report-v59.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_memory_curate_terminal_gate` 0.8 s (19 tests at the baseline), `tests.test_skill_behaviour` 34.9 s; the seconds figures are retained only to size the run.

#### Context

`memory-curate/SKILL.md` `## Phase 1 — the index` rebuilds three derived slices of `AI/Sessions/__index.md`: `## Recent`, `## Active` (the rows with no inbound supersession) and `## Superseded-by` (the reverse of the `Supersedes` column). `bfad0545` (IMPL-50) added them for VAULT-04, and seven days later `0305e1a2` built the read path's own derivation. The bounded retrieval, `doctor.sh --retrieve`, reads only the index frontmatter (`_index_status`, `body_read: False`). It derives the active and superseded sets from the session files and splits `active_answers` from `excluded_superseded`.

So nothing reads the two slices, and the reviewer measured them at a third of this host's index (Reading). A manual reverse lookup still works without the slice: grepping the older note's file name hits the newer row's `Supersedes` cell, which stays. The cluster rows keep their "What it settles" column too: G-187 declines pointer-only rows and names this card the index cut.

The only pin is `DERIVED_SLICE_HEADINGS` in `tests/test_memory_curate_terminal_gate.py`, which becomes `("## Recent",)`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v59.md#CR-04` — Read how: `grep -c -e '## Active' -e '## Superseded-by' memory-curate/SKILL.md`, run from the repository root; proxy: the two literal slice headings, which appear only in Phase 1's slice list; negative control: `brain-memory/SKILL.md` → `0`

Value at emission: `2` at `c4c886a6`; `0` with `fix.patch` (`test.log`)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): `2`; the negative control over `brain-memory/SKILL.md`: `0`;
- with the eight prototypes applied (`probe-fix`): `0`; the negative control: `0`; `tests.test_memory_curate_terminal_gate` exits 0 whole (`probe-mod`), `Ran 22 tests`, `OK`, of which three are IMPL-15 to IMPL-17's.

`grep -c` exits 1 when it counts no line, so `close-round --final` records the fixed reading as `0 (exit 1)`.

Planning probes, run in the third pass's `probe-unit` at `8ce6d2d2`, with one half of the prototype applied and then restored, over files byte-identical at this planning base:
- The test tuple alone, over the planning base's skill: `tests.test_memory_curate_terminal_gate` exits 0, `Ran 19 tests`, `OK`, because `("## Recent",)` is a subset of what the skill names. So the tuple change alone is not revert-checkable.
- The skill change alone, under the planning base's tuple: exit 1, `Ran 19 tests`, `FAILED (failures=2)`. The failures are `DeterministicRefreshSeparabilityTests.test_derived_slices_stay_derived_and_add_no_second_store`, whose `AssertionError` reports the `## Active` slice missing from Phase 1, and `DeterministicRefreshSeparabilityTests.test_refresh_half_is_separately_runnable_from_consolidation`. So the skill edit and the tuple change land together.
- The reviewer's index composition, carried from v59's `test.log` as data: `AI/Sessions/__index.md` is 701,540 B with `notes: 1163`. `## Recent` is 9,321 B over 50 rows, `## Active` 163,857 B over 882 rows and `## Superseded-by` 72,895 B over 285 rows, so the two slices are 236,752 B, 33.7% of the file. A `gridfinity` retrieval returned 5 `active_answers` and 3 `excluded_superseded`. This planner did not read the vault.

#### What to do

1. In `memory-curate/SKILL.md` `## Phase 1 — the index`, rebuild one derived slice instead of three. Keep the `## Recent` bullet, take out the `## Active` and `## Superseded-by` bullets, and add one line saying why: "No active or superseded-by slice: the bounded retrieval derives both from the session files." Keep "derived from the rows above it — never a second store, and never a claim no row carries", in the singular.
2. In `### The deterministic refresh is separately runnable`, say "the index and its derived slice" in the two places that now say three slices or slices. Change nothing else in the file in this card: IMPL-15, later in this agent, owns the `## Scope` sentence.
3. In `tests/test_memory_curate_terminal_gate.py`, change `DERIVED_SLICE_HEADINGS` to `("## Recent",)`. Change no test body. IMPL-15 later adds a class to this module.
4. Leave `brain-memory/SKILL.md`'s RECALL and `doctor.sh --retrieve` as they are, because the retrieval already derives both views. The vault's index and its manifest row are the curator's (G-182).

Follow the pattern in: the `## Recent` bullet the section keeps. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v59/fix-CR-04.patch` (SHA-256 `5267acc7879d89543671549a6df4c67ffccda6487f86a8d6d4b95d4cc82073bd`) carries steps 1 to 3. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`, and never run `/memory-curate` against it.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `memory-curate/SKILL.md`, `tests/test_memory_curate_terminal_gate.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Phase 1 names one derived slice, `## Recent`, derived from the rows above it and never a second store, plus the one line saying why there is no active or superseded-by slice. The deterministic refresh section speaks of the index and its derived slice. No other line of `memory-curate/SKILL.md` changes, except the `## Scope` sentence IMPL-15 rewrites.
- [ ] `DERIVED_SLICE_HEADINGS` is `("## Recent",)`, no existing test body changes, and `tests.test_memory_curate_terminal_gate` passes. With the skill change alone and the planning base's tuple, `test_derived_slices_stay_derived_and_add_no_second_store` and `test_refresh_half_is_separately_runnable_from_consolidation` fail.
- [ ] `tests.test_skill_behaviour` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v59 `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints `0` (`2` at the planning base), its negative control over `brain-memory/SKILL.md` prints `0`, and `python3 -m unittest tests.test_memory_curate_terminal_gate` prints `OK`. The file is the Phase 1 instruction that `/memory-curate`'s next refresh follows. That refresh, which drops the two slices from the vault's index, is the curator's act and outside this delivery.

#### Edge cases
- The refresh still writes exactly one path, `AI/Sessions/__index.md`, and still goes straight to Phase 6: `test_refresh_half_is_separately_runnable_from_consolidation` passes.
- `## Recent` stays derived from the rows and never a second store: `test_derived_slices_stay_derived_and_add_no_second_store` passes, and its forked-text check still names `second-authority-store-unguarded`.
- A reverse lookup needs no slice: the newer row's `Supersedes` cell stays in the cluster rows, so grepping an older note's file name still finds the note that replaced it.
- Restoring a removed slice bullet is caught by this card's reading and not by a test, for the reason `## Triage notes` gives.
- Not testable here, and why: the index's size after the curator's next refresh. That is vault state, which no planning or delivery reading opens.

#### Test scenarios
- **Integration:** `tests.test_memory_curate_terminal_gate` over the rewritten Phase 1 passes with `DERIVED_SLICE_HEADINGS = ("## Recent",)`. With the planning base's three-heading tuple it fails twice, naming the missing `## Active` slice.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: RECALL stops describing the vault that was archived on 2026-09-16

**Source:** `docs/audits/pragmatic-review-report-v59.md#CR-05`
**Severity/Priority:** 💡 low
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_memory_curate_terminal_gate` 0.8 s, `tests.test_brain_memory_contract` 89.0 s, `tests.test_skill_behaviour` 34.9 s; the seconds figures are retained only to size the run.

#### Context

RECALL step 4 says "The vault itself — 10 000+ notes. Local grep/glob when you know what you are looking for; MCP when you do not." Five of the six bullets under `### Pitfalls that will waste your time` describe the pre-migration vault: its dashboards, person profiles, thread file naming, daily reports and cockpit guide. `fc996608` (2026-07-18) wrote them as facts of that vault, and no later record re-checked them.

The reviewer measured the configured vault read-only: those directories are absent from it and exist only in the archived `brain-legacy-2026-09-16` (Reading). Step 4's "MCP when you do not" points at an index that the vault's own environment file records as archived on 2026-09-15.

The sixth bullet, sync lag, is still true, without its sentence about the bot's index. `### Using the MCP` stays, conditional on its own availability check, and so do the hard rules about `Drafts/`, `Quicknotes/` and `Dashboards/`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v59.md#CR-05` — Read how: `grep -c -e 'Dashboards contain no data' -e '10 000+ notes' -e 'Cockpit-Guide' -e 'Mail_threads' brain-memory/SKILL.md`, run from the repository root; proxy: four literal strings from the step-4 count and the archived-vault pitfalls; negative control: `memory-curate/SKILL.md` → `0`

Value at emission: `4` at `c4c886a6`; `0` with `fix.patch` (`test.log`)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): `4`; the negative control over `memory-curate/SKILL.md`: `0`;
- with the eight prototypes applied (`probe-fix`): `0`; the negative control: `0`, IMPL-15's new `## Scope` sentence included.

`grep -c` exits 1 when it counts no line, so `close-round --final` records the fixed reading as `0 (exit 1)`. The cell's `+` is literal in `grep`'s basic regular expressions, so `-e '10 000+ notes'` matches the literal count. The source's `test.log` records that its first, `-E` alternation form missed that line, and that this form reads `4`.

Planning probes:
- The reviewer's vault census, carried from v59's `test.log` (R5 reading) as data. Under `vault_root`, `Dashboards`, `Memory`, `Projects`, `Mail_threads`, `Chat_threads`, `Daily` and `People_profiles` are absent, `Briefs/` holds one file, and the vault holds 1,737 `.md` files. The directories are present in `brain-legacy-2026-09-16`, and the config reads `mcp_configured: false`. This planner did not read the vault.
- No test pins any of the strings: `Dashboards contain`, `Cockpit-Guide`, `10 000` and `Pitfalls that will waste` name only `brain-memory/SKILL.md` (`## Subject history and triage`, pinned text for v59).
- The reviewer's byte count, carried from `test.log`: `brain-memory/SKILL.md` reads 28,178 B at `c4c886a6` and 26,934 B with `fix-CR-05.patch` alone, 1,244 B less on every invocation of the skill.
- With the eight prototypes applied, `tests.test_brain_memory_contract` (71), `tests.test_memory_curate_terminal_gate` (22) and `tests.test_skill_behaviour` (294) pass whole.

#### What to do

1. In `brain-memory/SKILL.md` RECALL step 4, replace "— 10 000+ notes. Local grep/glob when you know what you are looking for; MCP when you do not." with "— local grep/glob; MCP only after the availability check below." That check is the one `### Using the MCP` carries.
2. Under `### Pitfalls that will waste your time`, keep only the sync-lag bullet, without its sentence "The bot's index can be a cycle ahead of the local copy — when they disagree, fresher wins." Take out the other five bullets: the dashboards, person-profile, file-naming, daily-report and cockpit-guide bullets.
3. Leave `### Using the MCP`, `## Hard rules` and every other section byte-identical in this card. IMPL-8, IMPL-10 and IMPL-16 own the other edits to `brain-memory/SKILL.md`. IMPL-16 rewrites step 2, and its prototype hunk expects this card's step-4 text as context.

Follow the pattern in: the section's surviving sync-lag bullet. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v59/fix-CR-05.patch` (SHA-256 `ae78b9758ae64119653a8654e88349fc16a22d9cd783ecd781f31c8a6c2f6c7c`) carries steps 1 and 2. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `brain-memory/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] RECALL step 4 reads "4. **The vault itself** — local grep/glob; MCP only after the availability check below." `### Pitfalls that will waste your time` holds one bullet, the sync-lag one, without its sentence about the bot's index. `### Using the MCP` and `## Hard rules` are byte-identical to the planning base's.
- [ ] `tests.test_memory_curate_terminal_gate`, `tests.test_brain_memory_contract`, `tests.test_skill_behaviour` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v59 `CR-05`'s reading, run from the toolkit repository root at the round's result commit, prints `0` (`4` at the planning base), and its negative control over `memory-curate/SKILL.md` prints `0`. The file is the RECALL every `brain-memory` invocation reads.

#### Edge cases
- The hard rule never to write to `Drafts/`, `Quicknotes/` or `Dashboards/` stays, because `## Hard rules` is byte-identical.
- The MCP route stays open where it is configured: `### Using the MCP` keeps its own availability check, which step 4 now names.
- RECALL's lookup still carries what `recall_defects` requires, so `tests.test_memory_curate_terminal_gate` passes.
- Restoring a removed bullet or the count is caught by this card's reading and not by a test, for the reason `## Triage notes` gives.
- Not testable here, and why: which directories the vault holds at a given moment. That is vault state, which no planning or delivery reading opens.

#### Test scenarios
- **Integration:** `tests.test_memory_curate_terminal_gate`'s `recall_defects` passes over the rewritten RECALL. The card adds no test, so its falsifying check is its reading: restoring the count or any of the three named pitfall bullets makes the grep read above `0`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-16

### IMPL-13: The sweep also frees the clean control clones whose source chain ends at a finished committed-cited clone

**Source:** `docs/audits/pragmatic-review-report-v60.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** C — The sweep frees a committed-cited clone of the swept repository and the clean control clones chained to it
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_evidence_retention` 63.2 s (73 tests at the baseline); the seconds figure is retained only to size the run.

#### Context

IMPL-5 frees a clean, committed-cited clone of the swept repository in a kept run. But the owner that measured in such a clone, an outcome or verify owner, runs its readings in scratch clones of it (`rc`, `ctl`, `sg`, `gc`), made with `git clone --shared`, which borrow its objects. IMPL-5 keeps those scratch clones: their source is a clone and not a `--repo`, no committed artifact names them, and the run is not closed. `_keep_borrowed` then strips the target again, because a kept checkout borrows from it.

v60 replayed the rules over v55's saved pre-removal listing, with citations read at `ada44baa`. 39 clean, committed-cited clones of this repository meet IMPL-5's rule, and 24 of them are stripped again by a control clone that IMPL-5 keeps, so IMPL-5 alone frees 15 (1.27 GB). With the chain rule 43 clones go (3.56 GB): 25 control clones at depth 1 or 2, and 3 targets they no longer pin (Reading). G-183 admits this wider form, which v55 left as its question 2.

The rule frees a chain link only when the link meets every one of these conditions:
- it is a clone whose recorded source resolves to a clone IMPL-5 frees, or to a link already freed;
- its own check found it regenerable against that source;
- no process holds it;
- the chain end's `--repo` holds its head, so the link re-derives once the whole chain is gone.

`_keep_borrowed` keeps making the chain all or nothing. A dirty, held, unreachable or worktree link keeps itself and every source above it, which is v55's measured `fatal: bad object HEAD` hazard.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v60.md#CR-01` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_control_clone_goes_with_the_committed_clone_it_chains_to tests.test_evidence_retention.EvidenceRetentionTests.test_sweep_names_why_it_frees_a_chained_control_clone`, run from the repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). This is an exact structural reading. Revert probe: with `tools/evidence_retention.py` at v55's `fix.patch` the removed list is `[]`

Value at emission: At `4645fdcf` both tests are absent. With the tests added over v55's tool alone the reading is `FAILED (failures=2)`, the second test showing `Lists differ: [] != [('live/records/outcome-1/rc', 'clone whose source chain ends at a clone a committed artifact names'), ('live/outcome-target-1', 'regenerable clone a committed artifact names')]` (`test.log`, Run 1). With `fix.patch` it reads `Ran 2 tests` `OK` (Run 2). With the head check deleted the first test fails (Run 3). With a freed borrower appended after its source, both fail (Run 4)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): exit 1, `Ran 2 tests`, `FAILED (errors=2)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_a_control_clone_goes_with_the_committed_clone_it_chains_to'` and the same error for the second test;
- the cell's revert probe, with v55's prototype and only v60's test hunk applied (`probe-unit`): exit 1, `Ran 2 tests`, `FAILED (failures=2)`. The first test fails `AssertionError: Items in the second set but not the first:`, and the second `AssertionError: Lists differ: [] != [('live/records/outcome-1/rc', 'clone whos[130 chars]es')]`;
- with the eight prototypes applied (`probe-fix`): exit 0, `Ran 2 tests`, `OK`. `tests.test_evidence_retention` passes whole there too (`probe-mod`, `Ran 77 tests`, `OK`).

v60's two mutation runs are carried as data, over the prototype this card follows. With the `--repo` head check removed from the chain rule, the first test fails with `Items in the first set but not the second` (Run 3). With a freed borrower appended after its source instead of before it, both tests fail with `Lists differ` (Run 4).

Planning probes, run under the same interpreter:
- Eight tests of `tests/test_evidence_retention.py` count `--contains` Git queries. Seven read `_checkout_info`, which this card leaves byte-identical. `test_a_clone_tag_the_source_holds_costs_no_containment_query` counts them through `classify` and expects none. Its fixture frees no clone, so the chain read never runs. With the eight prototypes it passes by name (`Ran 13 tests` with `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests`, `OK`).
- `git grep -l -F` over `tests`, `tools`, `references`, `*/SKILL.md` and `CLAUDE.md` names nothing for `clone whose source chain ends`, `regenerable clone a committed artifact names`, `_free_source_chains` or `freed_by`, so no test pins the new reason or the rewritten lookup.
- v60's replay, carried as data (`test.log`, Production reading). It ran Git only in the reviewer's clone and assumed no checkout held. At citations of `ada44baa` it frees 15 clones (1.27 GB) under IMPL-5's rule and 43 (3.56 GB) with this card's. At citations of `4645fdcf` it frees 15 and 46 (3.80 GB). The 30 non-free owner scratch clones it found, 29 of them dirty and mostly `sg` and `gc`, hold back 22 chain sources (1.68 GB) by design.

The live production reading, recorded for the verifier and the closing outcome owner (BC-6). No writer runs it, and it is no reading lead, so `close-round --final` does not run it either. It runs `sweep` dry over this host's live roots with `--repo` the primary checkout. It prints the paths it frees in `c23-1612-20261103` under each of the two reasons, as parsed from the `evidence-runs` step of the sweep's JSON, and that run's kept reasons:
- Command, from the toolkit repository root: `python3 -c "import json,subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);d=json.loads(r.stdout) if r.returncode==0 else None;s=d['steps'][0] if d else None;run='c23-1612-20261103';w=lambda reason:sorted(x['path'] for x in s['removed'] if x['path'].startswith(run+'/') and x['reason']==reason) if s else None;print('exit',r.returncode,'committed',w('regenerable clone a committed artifact names'),'chained',w('clone whose source chain ends at a clone a committed artifact names'),'kept',[k['reasons'] for k in s['kept'] if k['run']==run] if s else None)" python3 tools/evidence_retention.py sweep --repo /Users/botmateusz/workspaces/claude/claude-skills`.
- Planning value: not executed by this planner, because it runs Git inside every checkout under the live roots. The coordinator's recorded dry sweep of 2026-11-04 11:10 CET is `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v55/sweep-dry.json`, SHA-256 `5754fed05fe723858dad9f88bdc5d547244625394c2b1e875b69f38a92f67252`, `applied: false`, written by the planning base's tool. The reading's own parse over it prints `exit 0 committed [] chained [] kept [['active-state', 'cited', 'open-handle', 'unregenerable-checkout']]`.
- After the 16.12.4 release, `main` carries this round's verification report, which names its clean target clone. BC-6 expects that clone in `committed` and every clean clone chained to it in `chained`. A non-free borrower keeps the chain, and the run's kept reasons then include `borrowed-checkout`.

#### What to do

1. In `classify` (`tools/evidence_retention.py`), record each checkout that IMPL-5's `done` branch frees as a chain end: map its resolved path to its recorded `--repo` source, and tag its row `freed_by` with `regenerable clone a committed artifact names`.
2. Add a function `_free_source_chains(entries, ends, held)` and call it once, after the run loop and before `_keep_borrowed`. It is one fixpoint over every classified row of every run:
   - a row joins when it is a `clone`, its `regenerable` is `True`, its recorded source resolves to a chain end or a joined link, no process holds it (`held`, an empty set when the table was not read), and `git for-each-ref --count=1 --contains <head>` in the chain end's `--repo` prints a ref;
   - a joined row maps to the same chain end, so a depth-2 link joins on the next pass;
   - in a kept run, a joined row is tagged `freed_by` with `clone whose source chain ends at a clone a committed artifact names` and inserted at the front of the run's `prunable` list with the keys `path`, `kind`, `bytes`, `head` and `source`. So a freed borrower is listed before its source, and no path is listed twice.
3. In `sweep`, take a removal's reason from its row's `freed_by` tag, in place of IMPL-5's lookup. `closed, uncited run`, `checkout in closed, uncited run` and `uncited regenerable checkout` stay as they are, and so does the removal record's `head` and `source`.
4. Keep `_keep_borrowed` as the last word, after the fixpoint. It still strips a source that any kept checkout borrows from, so a dirty, held, unreachable or worktree link keeps every source above it. `sweep`'s `foreign-run` and `unattributed` handling still empties a run's `prunable` list and reruns `_keep_borrowed`. Read no time (G-70).
5. Tests in `tests/test_evidence_retention.py`, after IMPL-5's:
   - `test_a_control_clone_goes_with_the_committed_clone_it_chains_to`. In one `active-state` run, four committed-cited targets of the source each get scratch clones: a depth-2 chain (`rc`, then `ctl` of `rc`); a clean `rc` beside a dirty `gc`; a held `rc`; and an `rc` checked out at a commit the source no longer holds. `classify` keeps the run with `["active-state", "borrowed-checkout", "cited", "open-handle", "unregenerable-checkout"]`. Its freed set is exactly the depth-2 chain, its target and the clean `rc` beside the dirty `gc`, with the chain in borrower-first order, `ctl` then `rc` then the target. Each is asserted with `assertEqual`.
   - `test_sweep_names_why_it_frees_a_chained_control_clone`, the test v60's reading names. The real `sweep` CLI, dry, over a project evidence root, removes `[("live/records/outcome-1/rc", "clone whose source chain ends at a clone a committed artifact names"), ("live/outcome-target-1", "regenerable clone a committed artifact names")]` in that order, and the control clone still exists.

Follow the pattern in: IMPL-5's `done` branch and `finished` list, `_keep_borrowed`'s own fixpoint over the classified rows, and the module's `repository`, `clone`, `make_run`, `classified`, `entry` and `main` test helpers. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v60/fix.patch` (SHA-256 `ec06fb964a7b1a8292b5c9177b44c7a3fc3600869c1bed4551cff4c71c523341`) carries steps 1 to 5 on top of v55's prototype. `…/v60/fix-combined-with-v55.patch` (SHA-256 `816f8de378e405aa44e9f000d80c0eef37e7ab106e428dbc9d1b83923edbcaff`) carries both against `4645fdcf`. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`. Never run `evidence_retention.py sweep`, `prune` or `close` against this host's live roots.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Beside the clones IMPL-5 frees, `classify` frees exactly the clean clones whose recorded source chain ends at one of them, whose head the chain end's `--repo` holds and that no process holds, in a kept run, each listed before its source and none twice. A dirty, held, lost-head or worktree link keeps itself and, through `_keep_borrowed`, every source above it.
- [ ] `test_a_control_clone_goes_with_the_committed_clone_it_chains_to` and `test_sweep_names_why_it_frees_a_chained_control_clone` exist and pass, asserting the reasons, the freed set, the borrower-first order and the removed `(path, reason)` list with `assertEqual`. With `tools/evidence_retention.py` at IMPL-5's state both fail: `Items in the second set but not the first` and `Lists differ: [] != [...]`.
- [ ] `sweep` still reports IMPL-5's clones as `regenerable clone a committed artifact names`. IMPL-5's two tests and `test_cited_whole_run_returns_only_clean_uncited_checkouts`, `test_a_clone_another_kept_clone_borrows_from_is_never_free`, `test_sweep_keeps_foreign_and_cited_runs_and_removes_only_safe_items` and `test_a_clone_tag_the_source_holds_costs_no_containment_query` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v60 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK` (`Ran 2 tests`). Its fixture is the production case: the real `sweep` CLI, dry, over a project evidence root whose `active-state` run holds a committed-cited clean clone of the `--repo` and a clean control clone of it. The live two-reason dry sweep this card's Reading records is BC-6's, read after the 16.12.4 release. No writer runs it, and whether it runs earlier is the verifier's call.

#### Edge cases
- A clean sibling of a dirty `gc` is freed while the dirty `gc` keeps its target: the fixture's second target stays and its clean `rc` goes.
- A held link and a link whose head the `--repo` lost both stay, and keep their targets: the fixture's third and fourth targets are not freed.
- Within a run, a freed borrower is listed before its source, so an `--apply` that stops part-way never leaves a surviving clone of that run whose source is gone. The reverse order fails both tests (v60 Run 4).
- A chain whose end is an uncited or working-tree-cited target, an in-flight owner's, frees nothing, because only IMPL-5's committed-cited clones are chain ends.
- An unreadable process table frees nothing new: IMPL-5's rule needs `held is not None`, so there is no chain end.
- A chain split across two runs is removed in plan order. That is v60's priced residue: every chain on the listing lies inside one run.
- A hand-made local branch on a commit that only the target's remote-tracking refs hold could be freed with its chain, because the head check reads only the head. That is v60's priced residue. The toolkit's scratch clones carry only the head and the source's verified tip, and the link's own check verified every local tip against its source.
- Not testable here, and why: which clones the live sweep frees on this host at a given moment. That depends on the live checkouts and on what `main` cites. BC-6 reads it after the release, and the card's tests read the rule over fixtures.

#### Test scenarios
- **Unit:** `classify` over one `active-state` run with a depth-2 chain, a clean `rc` beside a dirty `gc`, a held `rc` and a lost-head `rc` returns the five kept reasons, the freed set of the chain, its target and the clean `rc`, and the order `ctl`, `rc`, target. With IMPL-5's tool alone the freed set misses the chain, and the test fails `Items in the second set but not the first`.
- **Integration:** `evidence_retention.py sweep --repo <source> --root <evidence>`, dry, over one `active-state` run with a committed-cited clone and one clean control clone of it, lists the control clone under the chain reason before the target under IMPL-5's reason, and removes nothing from disk. With IMPL-5's tool alone the list is `[]`.

#### Dependencies
- Blocked by: IMPL-5
- Blocks: nothing

### IMPL-14: Plan admission refuses two agents of one wave whose files claim one path, before any writer launches

**Source:** `docs/audits/pragmatic-review-report-v61.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Plan admission refuses two agents of one wave that claim one path
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_round_evidence` 398.8 s (221 tests at the baseline), `tests.test_measurement_corrections` 19.8 s; the seconds figures are retained only to size the run.

#### Context

`impl-guide/SKILL.md` Step 4, item 1, states that "Independent workstreams eligible for one wave have disjoint owned paths". Nothing reads that rule while the guide can still be edited. `plan_admission` in `tools/round_evidence.py` compares each agent's files cell only with its own cards' `#### Scope`. The one executable form of the rule is `collect`'s `ownership overlap` refusal, and `collect` runs after every writer of the wave has finished.

That is the NOP consumer's measured cost, recorded by v56 and carried by v61. Its waves 4 to 7 put two or three agents on `app/lib/l10n/*.arb`, and `plan-admission` admitted the plan. The joint `close-round` then refused `ownership overlap: 'app/lib/l10n/app_cs.arb' is claimed by more than one worker`. The consumer lost one card's round-2 verification and ran round 3 as per-card runs. A fixture of the same shape returns `refusals: []` at the planning base (Reading).

G-185 reverses v56's drop of the plan-time check, and G-190 takes v61's smallest form. `plan_admission` refuses each pair of agents the launch actually runs whose files cells admit one path, using `outside_ownership`, the predicate the ownership reader already uses. Because `declare`, the CLI and `round_close.package_surfaces` all call `plan_admission`, they all refuse through that one reader. A `--cards` subset that launches one claimant stays admitted, so v56's per-card route keeps working on a committed guide.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v61.md#CR-01` — Read how: `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_the_dry_run_refuses_two_agents_of_one_wave_claiming_one_path tests.test_round_evidence.RoundEvidenceTests.test_the_cli_and_declare_refuse_an_overlapping_wave_before_launch`, run from the repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). This is an exact structural reading. Revert probe: with `tools/round_evidence.py` at `4645fdcf` it reads `FAILED`

Value at emission: At `4645fdcf` both tests are absent. With only the tests added, the run reads `FAILED (failures=2)`: `Lists differ: [] != [(['Agent 1', 'Agent 2'], ['l10n/app_cs.arb'])]` and `AssertionError: 0 != 1` (`test.log`, Run 1). With `fix.patch` it reads `OK` (Run 2)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): exit 1, `Ran 2 tests`, `FAILED (errors=2)`, with `AttributeError: type object 'RoundEvidenceTests' has no attribute 'test_the_dry_run_refuses_two_agents_of_one_wave_claiming_one_path'` and the same error for the second test;
- the cell's revert probe, with only v61's `tests/test_round_evidence.py` hunk applied (`probe-unit`): exit 1, `Ran 2 tests`, `FAILED (failures=2)`, with `AssertionError: Lists differ: [] != [(['Agent 1', 'Agent 2'], ['l10n/app_cs.arb'])]` and `AssertionError: 0 != 1`;
- with the eight prototypes applied (`probe-fix`): exit 0, `Ran 2 tests`, `OK`. `tests.test_round_evidence` (`Ran 223 tests`) and `tests.test_measurement_corrections` (15) pass whole there too (`probe-mod`).

The narrowing, run in `probe-unit` with only v61's `tools/round_evidence.py` hunk applied: `DirtyRepairMeasurementTests.test_adjudicated_reader_file_reaches_its_card_owner_without_editing_guide` exits 1, `FAILED (failures=1)`, with `AssertionError: Lists differ` on a `guide-plan-ownership-overlap-v1` refusal reading `wave 1: Agent 1 and Agent 2 both claim ['src/']. …`. With v61's `tests/test_measurement_corrections.py` hunk added it exits 0, `Ran 1 test`, `OK`. So the narrowing lands with the tool change.

The production reading this card adds is this guide's own plan admission, which a later replay or `--cards` launch of this guide reads. It prints the same before and after the change. So it is a control that the delivered check admits a disjoint seven-agent plan, not an observable the card moves:

`docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md` — From the repository root run `python3 -c "import json,subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);print('exit',r.returncode,'refusals',[x['schema'] for x in json.loads(r.stdout)['refusals']] if r.stdout.strip() else None)" python3 tools/round_evidence.py plan-admission --guide docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md --wave 1` under the published gate's interpreter. This is an exact structural reading: the exit status and the schema of every refusal. Negative control: the same command over a copy of this guide whose Agent 7 files cell also names `tools/`, which prints `exit 1` and four `guide-plan-ownership-overlap-v1` refusals under the delivered tool.

Value at emission: With this guide copied into `clone`, at the planning base, `exit 0 refusals []`. With v61's prototype applied (`probe-fix`), `exit 0 refusals []`. The negative control, run with the copy passed by absolute path, reads `exit 0 refusals []` under the planning base's tool and `exit 1` with four `guide-plan-ownership-overlap-v1` refusals under v61's. Those four pair Agent 7 with Agents 1, 2, 3 and 5 on `tools/round_close.py`, `tools/workflow_codex.py`, `tools/evidence_retention.py` and `tools/wave_driver.py`.

Planning probes, run under the same interpreter:
- v61's corpus reading, carried as data (`test.log`): `plan_admission` over every wave of every committed guide gives identical results at `4645fdcf` and with the fix. 109 guides have a readable plan; 195 of their waves are admitted, 21 are refused with the same 29 scope refusals, and 43 raise as before. None draws an overlap refusal.
- `round_close.package_surfaces` calls `plan_admission(guide_text, wave)` for every wave of a guide during `replay` and `ledger-init`, and turns any refusal into `package: final execution-plan ownership refuses wave N`. That call and message stay as they are, and `tools/round_close.py` is IMPL-1's file.
- With v61's prototype applied (`probe-fix`), the `plan-admission` command, wrapped as in this card's guide reading, prints `exit 0 refusals []` over the one wave of each earlier package guide of this run. Those are the 16.12.0 guide `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md`, the 16.12.2 guide `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md`, and the v48 and v49 guides. So the packages IMPL-1's and IMPL-2's readings resume keep plans the new check admits.
- The relation-3 census of `## Subject history and triage`: the fixture plans of the other agents' modules keep every same-wave pair of agents disjoint. With the eight prototypes, `tests.test_round_close_outcome_resume`, five `tests.test_wave_driver` classes and v57's route probe pass, and the one fixture the new refusal reaches is `DirtyRepairMeasurementTests`, which this card narrows.

#### What to do

1. Give `plan_admission(guide, wave)` in `tools/round_evidence.py` an optional `cards` argument. Select the agents the launch runs with `wave_card_subset(planned, cards, wave)`, the selection `declare` already makes.
2. For each pair of launched agents, collect every path that one side's files cell admits from the other's, with `outside_ownership` in both directions, and report the narrower of the two claims. Each overlapping pair becomes one refusal:
   - its schema is `guide-plan-ownership-overlap-v1`, a module constant beside `PLAN_ADMISSION_SCHEMA`;
   - it carries `guard`, `property` and `reading`, so `--failure-register` appends it as it appends a scope refusal, and `wave`, `agents` and `shared_paths`;
   - its reading is `wave {N}: {A} and {B} both claim {shared paths}. One wave's agents need disjoint owned paths: put those cards in one agent or in ordered waves while the guide is editable; a committed guide runs each agent as its own --cards run`.
   Keep the existing scope check for every planned agent of the wave, byte-identical in what it refuses.
3. In `declare`, pass its `cards` to `plan_admission`. An overlap refusal raises `OwnershipRefusal` with the refusal's reading as its whole message, before `launch_pair`, writing no output. A scope refusal keeps its `guide plan does not admit every path its final cards require: ` prefix.
4. In the `plan-admission` CLI, pass `--cards` to `plan_admission`. On refusal, print `round evidence blocked: ` followed by the distinct readings joined by `; `. An overlap refusal contributes its own reading, and any scope refusal contributes `the guide's own plan does not admit every path its cards require`, once. Exit 1 as before.
5. In `tests/test_round_evidence.py`, add the two methods v61's reading names to `RoundEvidenceTests`, built with the class's `carded_guide` helper:
   - `test_the_dry_run_refuses_two_agents_of_one_wave_claiming_one_path`. A three-agent wave whose Agent 2 owns `l10n/` beside Agent 1's `l10n/app_cs.arb` refuses `[(["Agent 1", "Agent 2"], ["l10n/app_cs.arb"])]` with the exact reading. Two agents on `a.py` share `["a.py"]`. The `["IMPL-1"]` subset admits, and so does a disjoint four-agent wave holding `l10n/app_cs.arb`, `l10n/app_en.arb`, `app/` and `application.py`;
   - `test_the_cli_and_declare_refuse_an_overlapping_wave_before_launch`. The CLI exits 1 with stderr equal to `round evidence blocked: {reading}\n` and 0 with `--cards IMPL-2`. `declare` raises `OwnershipRefusal` whose message equals that reading, before `launch_pair` is called, and writes no output, while it declares `["Agent 1"]` for `["IMPL-1"]`.
6. In `tests/test_measurement_corrections.py`, narrow `DirtyRepairMeasurementTests`' one whole-wave `plan_admission` assertion to the `["IMPL-78"]` subset, which that fixture's own `declare` launches. Change nothing else in the file.
7. Leave `collect`'s `ownership overlap` refusal, `launch_preconditions.overlapping_paths`, `references/runtime-execution.md` and `impl-guide/SKILL.md` byte-identical. Add no prose, and change no file of another agent.

Follow the pattern in: `plan_admission`'s own scope refusal and its `refusals` list, `declare`'s existing `wave_card_subset` call, and `outside_ownership` as `collect` uses it. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v61/fix.patch` (SHA-256 `dc27082f1ac5fc34a0ef01aca5e937a71b2d6d4f970dff3d694e09f6e30bee48`) carries steps 1 to 6. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_evidence` whole: it took 398.8 s at the baseline.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_measurement_corrections.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `plan_admission` refuses each pair of launched agents of one wave whose files cells admit one path, with one `guide-plan-ownership-overlap-v1` refusal per pair naming both agents and the narrower shared paths. A `--cards` subset that launches one claimant, and a wave whose agents' cells admit no common path, are admitted. Its scope refusals are as at the planning base.
- [ ] `test_the_dry_run_refuses_two_agents_of_one_wave_claiming_one_path` and `test_the_cli_and_declare_refuse_an_overlapping_wave_before_launch` exist and pass, asserting refusal lists, readings, exit statuses, stderr and declared agents with `assertEqual`. With `tools/round_evidence.py` at the planning base they fail `Lists differ: [] != [(['Agent 1', 'Agent 2'], ['l10n/app_cs.arb'])]` and `AssertionError: 0 != 1`.
- [ ] `declare` raises `OwnershipRefusal` with the overlap reading before `launch_pair` and writes no declaration. The CLI exits 1 with `round evidence blocked: {reading}` on stderr. `test_the_dry_run_cli_exits_on_the_guide_rather_than_on_the_round` passes unchanged, its scope sentence intact.
- [ ] `DirtyRepairMeasurementTests.test_adjudicated_reader_file_reaches_its_card_owner_without_editing_guide` passes with its `plan_admission` assertion narrowed to `["IMPL-78"]`, and no other line of `tests/test_measurement_corrections.py` changes. With the narrowing undone it fails on a `guide-plan-ownership-overlap-v1` refusal.
- [ ] This guide's own plan admission, the second reading of this card's `#### Reading at guide time`, prints `exit 0 refusals []` at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v61 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK` (`Ran 2 tests`). Its fixture is the production case: the NOP consumer's shape, two agents of one wave on one `.arb` file, refused at `plan-admission` and at `declare` before any writer launches, with the single-claimant `--cards` route still admitted.

#### Edge cases
- A `dir/` claim beside a file under it overlaps, and the refusal names the file. That is stricter than `collect`, which reads changed bytes. It is the half v61 prices: it refuses 0 of the 259 plan-readable committed waves.
- Neither `app/` against `application.py` nor two sibling `.arb` files overlap: the disjoint four-agent fixture is admitted.
- An unknown `--cards` id now refuses at `plan-admission` as it already did at `declare`, because both run `wave_card_subset`.
- `replay` and `ledger-init` over a guide with an overlapping wave stop with `package: final execution-plan ownership refuses wave N`, through the unchanged `package_surfaces` call. A committed guide stays launchable per card.
- `collect`'s refusal still reads produced bytes. A writer that strays outside a disjoint plan is caught there, and repeated dispatches still pass through `_writer_precedes`.
- Not testable, and why: whether an orchestrator re-packs a guide after reading the refusal. That is a model following display text. The card tests the refusal, its reading and its exit status.

#### Test scenarios
- **Unit:** `plan_admission` over a three-agent wave where Agent 2's `l10n/` admits Agent 1's `l10n/app_cs.arb` returns one refusal, `(["Agent 1", "Agent 2"], ["l10n/app_cs.arb"])`, with the exact reading. An exact shared `a.py` reads `["a.py"]`, and the one-claimant subset and a disjoint four-agent wave read `[]`. With the planning base's tool the first list is `[]`, and the test fails `Lists differ`.
- **Integration:** the real `plan-admission` CLI over a two-agent wave on `a.py` exits 1 with the reading on stderr, and with `--cards IMPL-2` exits 0. `declare` over the same guide raises before `launch_pair` and writes nothing. With the planning base's tool the CLI exits 0, and the test fails `0 != 1`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: `memory-curate` resolves the vault by pointing at `brain-memory`'s own section instead of restating the legacy config path

**Source:** `docs/audits/pragmatic-review-report-v62.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_memory_curate_terminal_gate` 0.8 s (19 tests at the baseline), `tests.test_skill_behaviour` 34.9 s; the seconds figures are retained only to size the run.

#### Context

`memory-curate/SKILL.md` `## Scope` says "Resolve the vault exactly as `brain-memory` does — `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json` → `vault_root` —". `brain-memory/SKILL.md` `## Resolve the local vault first` names a different file: `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json` → `brain_memory.vault_root`. `1b36a830` wrote the copy while `brain-memory` still read the old path, and `38ca6bde` moved `brain-memory` to the `plumbrule` namespace and left the copy behind.

v62 measured what that costs, carried as data from its `test.log`. A profiled `setup.sh` never writes the restated file: `write_config` returns when a profile is active, and a dry run into an empty home with `--profile local_stdio` plans only `.config/plumbrule/config.json`. There the rule "No config … say so and stop" stops curation while `brain-memory` resolves. A vault move on a home holding both files updates only `brain_memory.vault_root`, and there the copy points at the old vault, where Phase 1 would write the index. On this host both files name the same vault, so the defect is latent.

The fix keeps "exactly as `brain-memory` does" and points at the section that owns the resolution. `doctor.sh` keeps its legacy fallback on its own routes.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v62.md#CR-01` — Read how: `grep -c 'brain-memory/config.json' memory-curate/SKILL.md`, run from the repository root; proxy: the literal legacy file name, which appears only in the resolution sentence; negative control: `brain-memory/SKILL.md` → `0`

Value at emission: `1` at `4645fdcf`; `0` with `fix.patch` (`test.log`)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): `1`; the negative control over `brain-memory/SKILL.md`: `0`;
- with the eight prototypes applied (`probe-fix`): `0`; the negative control: `0`.

`grep -c` exits 1 when it counts no line, so `close-round --final` records the fixed reading as `0 (exit 1)`.

Planning probes, run in `probe-unit` with v59's and v62's prototypes applied and one file restored at a time:
- `VaultResolutionPointerTests` as it stands: exit 1, `FAILED (errors=1)`, with `AttributeError: module 'tests.test_memory_curate_terminal_gate' has no attribute 'VaultResolutionPointerTests'`. With both prototypes its three tests exit 0, `Ran 3 tests`, `OK`.
- With `memory-curate/SKILL.md` restored to v59's state, `test_memory_curate_names_no_config_brain_memory_does_not_read` exits 1, `FAILED (failures=1)`, with `AssertionError: Items in the first set but not the second:` naming `'brain-memory/config.json'`.
- v62's `memory-curate/SKILL.md` and test hunks apply at the planning base on their own, and after v59 `CR-04`'s, so this card needs no v59 card first.
- `brain-memory/config.json` is named outside this card by `AGENTS.md`, `CLAUDE.md`, the setup README, `doctor.sh`, the two hook templates, `uninstall.sh`, `README.md` (IMPL-17) and one doctor fixture in `tests/test_brain_memory_contract.py`. All of them describe the legacy fallback, which v62 keeps.

#### What to do

1. In `memory-curate/SKILL.md` `## Scope`, rewrite the resolution sentence so that it points at its owner. Its new text is "Resolve the vault exactly as `brain-memory/SKILL.md` `## Resolve the local vault first` does — never from a username, an old session, or another host. No config, no `vault_root`, or no such directory: say so and stop. Do not guess a path." It names no config path. Keep the line breaks as v62's prototype has them, and change no other line of the file.
2. In `tests/test_memory_curate_terminal_gate.py`, add `import re`, a module-level pattern `CONFIG_PATH` for `[\w.-]+/config\.json` with a helper `config_paths(text)`, and the class `VaultResolutionPointerTests` after `BrainMemoryReadPathTests`:
   - its class attribute `RESOLVE` is `brain-memory/SKILL.md`'s `## Resolve the local vault first` section, sliced from `BRAIN_MEMORY` up to the next `## ` heading;
   - its first method, `test_memory_curate_names_no_config_brain_memory_does_not_read`, asserts with `assertEqual` that `config_paths(SKILL) - config_paths(self.RESOLVE)` is `set()`.
3. Leave `brain-memory/SKILL.md`'s resolution section, `brain-memory/setup/doctor.sh`, the hook templates, `brain-memory/setup/README.md`, `AGENTS.md` and `CLAUDE.md` byte-identical. The legacy fallback stays, as v62 prices it.

Follow the pattern in: the module's own `SKILL`, `BRAIN_MEMORY` and section-slicing helpers, and `BrainMemoryReadPathTests`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v62/fix.patch` (SHA-256 `897ebb021eaccd4b2f03d6d1697f85679e51b54a3581a4c29f17c7914f29b4cc`) carries step 1 in its `memory-curate/SKILL.md` hunk and step 2 in its test hunk's `import re`, `CONFIG_PATH`, `config_paths`, `RESOLVE` and first method. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`, and never run `setup.sh`, `doctor.sh` or `/memory-curate` against it.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `memory-curate/SKILL.md`, `tests/test_memory_curate_terminal_gate.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `memory-curate/SKILL.md`'s resolution sentence points at `brain-memory/SKILL.md` `## Resolve the local vault first` and names no config path. The rest of `## Scope` and every other section are as IMPL-11 leaves them.
- [ ] `VaultResolutionPointerTests.test_memory_curate_names_no_config_brain_memory_does_not_read` exists and passes, comparing the set difference with `set()` by `assertEqual`. With `memory-curate/SKILL.md` restored to its state before this card it fails, naming `'brain-memory/config.json'`.
- [ ] `tests.test_memory_curate_terminal_gate`, `tests.test_skill_behaviour` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v62 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `0` (`1` at the planning base), and its negative control over `brain-memory/SKILL.md` prints `0`. The file is the sentence `/memory-curate` follows before it touches the vault.

#### Edge cases
- A later rewording that restores any `*/config.json` path `brain-memory`'s resolution section does not name fails the test by name, because it reads every config path in the file, not one literal.
- The test passes when `memory-curate` names the namespaced `plumbrule/config.json`, because that path is in the resolution section. So the test pins the pointer's agreement, not the pointer's wording.
- `doctor.sh`'s and the hook templates' legacy fallback are untouched, so a home that still holds only the legacy file keeps working on those routes.
- Not testable here, and why: whether `/memory-curate` on a profiled host now resolves the vault. That is an agent following the pointer over a host's config, which no planning or delivery reading opens. The card tests the text.

#### Test scenarios
- **Integration:** the config paths named in `memory-curate/SKILL.md` are a subset of those in `brain-memory/SKILL.md`'s resolution section. With the planning base's sentence the difference is `{'brain-memory/config.json'}`, and the test fails `Items in the first set but not the second`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-16, IMPL-17

### IMPL-16: RECALL's `snapshot_date` comparison binds only while the frontmatter carries the field

**Source:** `docs/audits/pragmatic-review-report-v62.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_memory_curate_terminal_gate` 0.8 s, `tests.test_brain_memory_contract` 89.0 s, `tests.test_skill_behaviour` 34.9 s; the seconds figures are retained only to size the run.

#### Context

`brain-memory/SKILL.md` RECALL step 2 says "Compare `snapshot_date` against `updated:` before treating Current State as current", followed by what to do when the two differ. Nothing writes that field any more. v62 read, read-only, that this host's `AI/Current-State.md` carries no `snapshot_date` after the curator removed it on 2026-11-04, and that `doctor.sh --retrieve` reports `current_state` as `{"state":"unknown","snapshot_date":null,…}`. Those readings are carried as data. Read literally, the step can never be met, so Current State could never be treated as current.

The comparison has a recorded measured failure behind it: `docs/audits/vault-review-report-v1.md#VAULT-04` measured a Current State with `snapshot_date: 2026-08-02` despite `updated: 2026-08-29`. So G-190 takes v62's proposal and conditions the comparison rather than deleting it (Q1). While a file carries the field, the comparison and its consequence are unchanged.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v62.md#CR-02` — Read how: `grep -c 'against .updated:. before treating' brain-memory/SKILL.md`, run from the repository root; proxy: a regex for the comparison followed directly by its precondition, which the conditioned text breaks with "when the frontmatter still carries it"; negative control: `memory-curate/SKILL.md` → `0`

Value at emission: `1` at `4645fdcf`; `0` with `fix.patch` (`test.log`)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): `1`; the negative control over `memory-curate/SKILL.md`: `0`;
- with the eight prototypes applied (`probe-fix`): `0`; the negative control: `0`.

`grep -c` exits 1 when it counts no line, so `close-round --final` records the fixed reading as `0 (exit 1)`.

Planning probes, run in `probe-unit` with v59's and v62's prototypes applied:
- With `brain-memory/SKILL.md` restored to v59's state, `test_the_snapshot_comparison_binds_only_while_the_field_exists` exits 1, `FAILED (failures=1)`, with `AssertionError: 'Compare `snapshot_date` against `updated:` when the frontmatter still carries it, before treating Current State as current' not found in …`.
- v62's `brain-memory/SKILL.md` hunk is refused at the planning base, after v59 `CR-03`'s patch alone and after `CR-05`'s alone, and applies after both. Its context lines are IMPL-10's step 1 and IMPL-12's step 4, so this card follows them.
- `recall_defects` and `test_snapshot_date_is_compared_against_updated_with_a_consequence` read `Compare `snapshot_date` against `updated:``, which this card keeps, and with the eight prototypes `tests.test_memory_curate_terminal_gate` passes whole (`Ran 22 tests`).
- The context-budget one-liner prints `[(76484, 'memory')]` for `brain-memory/SKILL.md` with the eight prototypes, against `[(76523, 'memory')]` with v59's alone, so this card adds 39 B to an invocation the round still shrinks (`## Subject history and triage`, relation 3).

#### What to do

1. In `brain-memory/SKILL.md` RECALL step 2, change "Compare `snapshot_date` against `updated:` before treating Current State as current" to "Compare `snapshot_date` against `updated:` when the frontmatter still carries it, before treating Current State as current". Leave the rest of the sentence, from ": when the two differ" on, byte-identical.
2. Add `test_the_snapshot_comparison_binds_only_while_the_field_exists` to `VaultResolutionPointerTests`, which IMPL-15 creates. It slices `BRAIN_MEMORY` from `**Order of lookup` to `### Startup routing table` and asserts with `assertIn` that the lookup holds the conditioned sentence from step 1. Declare it `@assertion_subject(PROSE_CONTRACT_SUBJECT)`, importing both names from `tests.gate_scope`, because the sentence itself is the subject.
3. Delete nothing: `session_quality._current_state_status`, the retrieve payload's `current_state` key, `recall_defects` and `test_snapshot_date_is_compared_against_updated_with_a_consequence` stay byte-identical (G-190, v62 Q1). IMPL-8, IMPL-10 and IMPL-12 own the other edits to `brain-memory/SKILL.md`.

Follow the pattern in: `recall_defects`'s own lookup slice. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v62/fix.patch` (SHA-256 `897ebb021eaccd4b2f03d6d1697f85679e51b54a3581a4c29f17c7914f29b4cc`) carries step 1 in its `brain-memory/SKILL.md` hunk and step 2 in its test hunk's `gate_scope` import and third method. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`, and never run `doctor.sh` against it.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `brain-memory/SKILL.md`, `tests/test_memory_curate_terminal_gate.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] RECALL step 2 reads "Compare `snapshot_date` against `updated:` when the frontmatter still carries it, before treating Current State as current", and the rest of its sentence is byte-identical to the planning base's.
- [ ] `test_the_snapshot_comparison_binds_only_while_the_field_exists` exists in `VaultResolutionPointerTests`, is declared `@assertion_subject(PROSE_CONTRACT_SUBJECT)` and passes. With step 2 at the planning base it fails with `AssertionError: … not found in …`.
- [ ] `recall_defects`, `test_snapshot_date_is_compared_against_updated_with_a_consequence`, `tests.test_brain_memory_contract`, `tests.test_skill_behaviour` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass, and `_current_state_status` is byte-identical to the planning base's.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v62 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `0` (`1` at the planning base), and its negative control over `memory-curate/SKILL.md` prints `0`. The file is the RECALL every `brain-memory` invocation reads.

#### Edge cases
- While a Current State file carries `snapshot_date`, the comparison and its consequence apply unchanged, so VAULT-04's measured mixed-vintage case is still caught.
- `recall_defects` still finds `Compare `snapshot_date` against `updated:`` in the lookup, so the read-path contract keeps its snapshot check, and dropping the comparison still reddens `test_snapshot_date_is_compared_against_updated_with_a_consequence`.
- The prose sweep counts the new `assertIn` as a declared prose contract, not a new presence assertion.
- Not testable here, and why: whether an agent reading the conditioned step then treats a file without the field as current. That is a model following text over vault state, which no planning or delivery reading opens.

#### Test scenarios
- **Integration:** RECALL's lookup slice holds the conditioned sentence. With the planning base's step 2 the sentence is absent, and the test fails `not found in`.

#### Dependencies
- Blocked by: IMPL-10, IMPL-12, IMPL-15
- Blocks: nothing

### IMPL-17: The README points at `brain-memory` for the vault resolution instead of restating the legacy config path

**Source:** `docs/audits/pragmatic-review-report-v62.md#CR-03`
**Severity/Priority:** 💡 low
**Workstream:** F — brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5933 tests in 3076.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f91fa006e0e6b1db82dacab22d7d56965279fb14` (the 16.12.3 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16123-full.log`, SHA-256 `81da3e9ec3a5ec9359fa3a9befa3c6c2419723bb93cd355fea4c44a25285509d`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; twenty-four gate inputs changed, `tools/wave_driver.py` and `tests/test_wave_driver.py` among them), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_memory_curate_terminal_gate` 0.8 s, `tests.test_dependency_contract` 4.8 s, `tests.test_version_consistency` 1.7 s, `tests.test_tests_review_contract` 2.1 s, `tests.test_lightweight_contract` 57.3 s; the seconds figures are retained only to size the run.

#### Context

`README.md` `## Shared brain memory` says "The vault path is machine-local and resolved from `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json`." That is the same stale copy as IMPL-15's, on the repository's front page. `fc996608` wrote it when that file was the only config, and `38ca6bde` did not touch `README.md`. `AGENTS.md` `## Shared brain memory` and `CLAUDE.md` `## Shared memory` already name the namespaced file and its legacy fallback, and `brain-memory/SKILL.md` owns the resolution.

`README.md` lies on no context-budget family's path: the one-liner, in its list form, prints `[]` for it (Reading).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v62.md#CR-03` — Read how: `grep -c 'brain-memory/config.json' README.md`, run from the repository root; proxy: the literal legacy file name, which appears only in `## Shared brain memory`; negative control: `brain-memory/SKILL.md` → `0`

Value at emission: `1` at `4645fdcf`; `0` with `fix.patch` (`test.log`)

Re-run at the planning base `3e3b4327`:
- as it stands (`probe-unit`): `1`; the negative control over `brain-memory/SKILL.md`: `0`;
- with the eight prototypes applied (`probe-fix`): `0`; the negative control: `0`.

`grep -c` exits 1 when it counts no line, so `close-round --final` records the fixed reading as `0 (exit 1)`.

Planning probes:
- In `probe-unit`, with v59's and v62's prototypes applied and `README.md` restored, `test_the_readme_names_no_config_brain_memory_does_not_read` exits 1, `FAILED (failures=1)`, with `AssertionError: Items in the first set but not the second:` naming `'brain-memory/config.json'`.
- `README.md` is read by `tests/test_dependency_contract.py` (`## Installation`), `tests/test_version_consistency.py` (code-span test identifiers, `## Skills`, `## Development`), `tests/test_tests_review_contract.py` (`## Skills`) and `tests/test_lightweight_contract.py` (cited references and include patterns). None reads `## Shared brain memory`. With the eight prototypes all four pass whole: 22, 32, 83 and 132 tests.
- `wc -c README.md` reads 12,430 B at the planning base and 12,400 B with the eight prototypes, and no file records either figure.

#### What to do

1. In `README.md` `## Shared brain memory`, replace "The vault path is machine-local and resolved from `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json`." with "The vault path is machine-local and resolved as `brain-memory/SKILL.md` says." Keep the paragraph's first sentence and the setup block after it byte-identical, and change no other line of the file.
2. Add `test_the_readme_names_no_config_brain_memory_does_not_read` to `VaultResolutionPointerTests`, which IMPL-15 creates. It slices `README.md`'s `## Shared brain memory` section up to the next `## ` heading and asserts with `assertEqual` that `config_paths(section) - config_paths(self.RESOLVE)` is `set()`.
3. Leave `AGENTS.md` and `CLAUDE.md` byte-identical: both already name the namespaced file and its fallback.

Follow the pattern in: IMPL-15's method beside it. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v62/fix.patch` (SHA-256 `897ebb021eaccd4b2f03d6d1697f85679e51b54a3581a4c29f17c7914f29b4cc`) carries step 1 in its `README.md` hunk, the pointer form of its final patch, and step 2 in its test hunk's second method. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never read or write the vault under `brain_memory.vault_root`.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `README.md`, `tests/test_memory_curate_terminal_gate.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `README.md` `## Shared brain memory` says the vault path is resolved as `brain-memory/SKILL.md` says, and names no config path. No other line of `README.md` changes.
- [ ] `test_the_readme_names_no_config_brain_memory_does_not_read` exists in `VaultResolutionPointerTests` and passes, comparing the set difference with `set()` by `assertEqual`. With `README.md` at the planning base it fails, naming `'brain-memory/config.json'`.
- [ ] `tests.test_dependency_contract`, `tests.test_version_consistency`, `tests.test_tests_review_contract`, `tests.test_lightweight_contract` and `tests.test_memory_curate_terminal_gate` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v62 `CR-03`'s reading, run from the toolkit repository root at the round's result commit, prints `0` (`1` at the planning base), and its negative control over `brain-memory/SKILL.md` prints `0`. The file is the front page a reader installing the shared memory reads.

#### Edge cases
- The README's `## Installation` block, which `tests/test_dependency_contract.py` reads, and its `## Skills` and `## Development` sections are byte-identical, so their readers keep their subjects.
- A later rewording that restores a config path the resolution section does not name fails the test by name.
- Not testable here, and why: whether a reader installing the memory then reads `brain-memory/SKILL.md`. That is a person following a pointer. The card tests the text.

#### Test scenarios
- **Integration:** the config paths named in `README.md`'s `## Shared brain memory` are a subset of those in `brain-memory`'s resolution section. With the planning base's sentence the difference is `{'brain-memory/config.json'}`, and the test fails `Items in the first set but not the second`.

#### Dependencies
- Blocked by: IMPL-15
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and every agent in it is delegated. Agents 1 to 7 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`. Within Agent 1 the cards run IMPL-1, then IMPL-2. Within Agent 2 they run IMPL-3, then IMPL-4. Within Agent 3 they run IMPL-5, then IMPL-13. Within Agent 6 they run IMPL-8 to IMPL-12 and then IMPL-15 to IMPL-17, in card order, which satisfies IMPL-16's three blockers and IMPL-17's one. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 1 is one agent because IMPL-1 and IMPL-2 both change `_replay_outcome_group` in `tools/round_close.py` and both add a method to the new class `InlineLandedReReadTests` in `tests/test_round_close_outcome_resume.py`
- Relation forced by: file ownership — Agent 2 is one agent because IMPL-3 and IMPL-4 both add a sentence to `references/implementation-report-authorship.md` and a clause to the one tuple of `test_on_demand_reference_carries_authorship_and_workflow_details` in `tests/test_runtime_execution_contract.py`
- Relation forced by: file ownership — Agent 3 is one agent because IMPL-5 and IMPL-13 both change `classify` and the `sweep` reason hunk in `tools/evidence_retention.py` and both add tests to `tests/test_evidence_retention.py`
- Relation forced by: file ownership — Agent 6 is one agent because IMPL-8, IMPL-10, IMPL-12 and IMPL-16 all rewrite `brain-memory/SKILL.md`, IMPL-11 and IMPL-15 both rewrite `memory-curate/SKILL.md`, IMPL-8 and IMPL-9 both add tests to `tests/test_brain_memory_contract.py`, IMPL-11, IMPL-15, IMPL-16 and IMPL-17 all change `tests/test_memory_curate_terminal_gate.py`, and that module reads the RECALL lookup that IMPL-10, IMPL-12 and IMPL-16 rewrite
- Relation forced by: dependency — IMPL-2 follows IMPL-1 inside Agent 1, because IMPL-2's test method joins the class `InlineLandedReReadTests` that IMPL-1 creates
- Relation forced by: dependency — IMPL-13 follows IMPL-5 inside Agent 3, because it rewrites IMPL-5's `sweep` reason hunk and its chain ends are the clones IMPL-5 frees
- Relation forced by: dependency — IMPL-16 follows IMPL-10, IMPL-12 and IMPL-15, and IMPL-17 follows IMPL-15, inside Agent 6, because IMPL-16's hunk takes IMPL-10's and IMPL-12's lines as context and both join the class `VaultResolutionPointerTests` that IMPL-15 creates
- **Agent 1 — Workstream A: The closing-outcome replay admits an inline re-read and refuses an outcome past the queue** — IMPL-1, IMPL-2 — files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: The toolkit writes the Codex toolchain rules file and names the deliberate native writer** — IMPL-3, IMPL-4 — files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: The sweep frees a committed-cited clone of the swept repository and the clean control clones chained to it** — IMPL-5, IMPL-13 — files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: The e2e fixture leaves the checkout root** — IMPL-6 — files: `tests/test_delivery_flow_e2e.py` — complexity: S — reasoning: economy
- **Agent 5 — Workstream E: A non-final wave without a writer commit still closes** — IMPL-7 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `start-impl/SKILL.md`, `CLAUDE.md` — complexity: S — reasoning: standard
- **Agent 6 — Workstream F: brain-memory's measures read the vault's dates, two honest pairs become legal, three stale texts go and the vault resolution is pointed at** — IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-15, IMPL-16, IMPL-17 — files: `brain-memory/SKILL.md`, `brain-memory/setup/session_quality.py`, `memory-curate/SKILL.md`, `README.md`, `tests/test_brain_memory_contract.py`, `tests/test_memory_curate_terminal_gate.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: Plan admission refuses two agents of one wave that claim one path** — IMPL-14 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_measurement_corrections.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 7 | 17 | M | standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- IMPL-1: the new method by name. Then the six neighbours its Reading names, by name, and `tests.test_lightweight_contract.ProseAssertionSubjectTests`. Then v53 `CR-01`'s reading. Never `tests.test_round_close_outcome_resume` whole.
- IMPL-2: the new method by name, then `tests.test_round_close_outcome_resume.InlineLandedReReadTests` as a class, and the three neighbours its Definition of Done names, by name. Then v53 `CR-02`'s reading and the two 16.12.0 package readings.
- IMPL-3: the new test and `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_on_demand_reference_carries_authorship_and_workflow_details`, by name. Then `tests.test_continuous_mode_contract` whole (about two seconds) and `tests.test_lightweight_contract.ProseAssertionSubjectTests`. Then v54 `CR-01`'s reading and the installed-file reading, which only reads `~/.codex`. Never `tests.test_workflow_codex` or `tests.test_runtime_execution_contract` whole.
- IMPL-4: the contract test by name, then v54 `CR-02`'s reading and its negative control.
- IMPL-5: the two new tests, the changed test and the two neighbours its Definition of Done names, by name. Then v55 `CR-01`'s reading. Never the live `sweep`, `prune` or `close`.
- IMPL-13: the two new tests by name, which are v60 `CR-01`'s reading, then IMPL-5's five tests and `test_a_clone_tag_the_source_holds_costs_no_containment_query` by name. Then `tests.test_evidence_retention` whole (about a minute), once, after both of Agent 3's cards. Never the live `sweep`, `prune` or `close`.
- IMPL-6: the new test by name and `tests.test_lightweight_contract.ProseAssertionSubjectTests`. Then v55 `CR-02`'s reading. Never `tests.test_delivery_flow_e2e` whole.
- IMPL-7: the new test by name, then `tests.test_wave_driver.NoWriterCommitTests` as a class, and by name `tests.test_wave_driver.CloseRoundTests.test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` and `tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_default_cards_drop_a_zero_padded_skipped_row`. Then `wc -c start-impl/SKILL.md` and the context-budget one-liner for that file. Then `tests.test_skill_behaviour`, `tests.test_version_consistency` and `tests.test_project_context_contract` whole (about twenty seconds together), `tests.test_lightweight_contract.ProseAssertionSubjectTests`, and v57 `CR-01`'s reading. Never `tests.test_wave_driver` whole, and never the route probe, which writes a module into its checkout. Then G-181's reading, `grep -c "module importing a changed file" tools/wave_driver.py`, which must still print `0`.
- IMPL-8: `tests.test_brain_memory_contract.EvergreenMeasureTests` as a class, which is v59 `CR-01`'s reading.
- IMPL-9: the two new tests by name, the first of them v59 `CR-02`'s reading, then `tests.test_brain_memory_contract.BrainMemoryContractTests.test_disallowed_record_type_delivery_state_pair_fails` by name. Then `tests.test_brain_memory_setup_contract` and `tests.test_dependency_contract` whole (about forty seconds together).
- IMPL-10: v59 `CR-03`'s reading and its negative control.
- IMPL-11: v59 `CR-04`'s reading and its negative control, then `tests.test_memory_curate_terminal_gate` whole (under a second).
- IMPL-12: v59 `CR-05`'s reading and its negative control.
- IMPL-14: the two new tests by name, which are v61 `CR-01`'s reading, then `tests.test_measurement_corrections.DirtyRepairMeasurementTests.test_adjudicated_reader_file_reaches_its_card_owner_without_editing_guide` and `tests.test_round_evidence.RoundEvidenceTests.test_the_dry_run_cli_exits_on_the_guide_rather_than_on_the_round` by name. Then `tests.test_measurement_corrections` whole (about twenty seconds), and this guide's plan-admission reading and its negative control. Never `tests.test_round_evidence` whole.
- IMPL-15: v62 `CR-01`'s reading and its negative control, then `tests.test_memory_curate_terminal_gate.VaultResolutionPointerTests` as a class.
- IMPL-16: v62 `CR-02`'s reading and its negative control, then `tests.test_memory_curate_terminal_gate.VaultResolutionPointerTests` as a class.
- IMPL-17: v62 `CR-03`'s reading and its negative control, then `tests.test_memory_curate_terminal_gate.VaultResolutionPointerTests` as a class, and `tests.test_dependency_contract`, `tests.test_version_consistency` and `tests.test_tests_review_contract` whole (a few seconds together).
- Agent 6, once after IMPL-17: `tests.test_brain_memory_contract` whole (about ninety seconds), `tests.test_memory_curate_terminal_gate` and `tests.test_skill_behaviour` whole, and `tests.test_lightweight_contract.ProseAssertionSubjectTests`. None of them reads the vault: they use throwaway homes and fixture vaults. Never run `setup.sh`, `doctor.sh`, `/memory-curate` or any measure against this host's vault.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. A package reading runs for several minutes on a loaded host. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103`, which the 16.12.0 to 16.12.3 packages share. If it is absent, provision it with `python3 tools/evidence_retention.py root evidence c23-1612-20261103 --repo /Users/botmateusz/workspaces/claude/claude-skills`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09 --cycle-invocation claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5 --orchestrator-runtime claude-code`.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The shared root is closed once, with `evidence_retention.py close`, after the last package that shares it reaches `cycle_complete`, never while another is still open.
- Wave 1. The delegated run `c23-16124-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17` and closed by `close-round 1 c23-16124-w1 --final`, under the integration owner that `close-round` records. That close runs the `close` IMPL-7 changes, but over a `--final` wave of delegated writers, where the stop reads the same before and after the change. Its `prepare` runs the planning base's `declare`, which IMPL-14 changes, and the wave's seven agents own disjoint paths under either version.
- Context re-record. None is owed, because relation 3 derived no moved value. With the eight prototypes applied, `start-impl/SKILL.md` stays 47,549 B, `brain-memory/SKILL.md` and `memory-curate/SKILL.md` shrink below the `memory` family's recorded maximum, `README.md` lies on no family's path, and `check` reads `0 files changed`. After the writers are integrated, the integration owner runs `python3 tools/context_budget_rerecord.py check --root .` once. If it prints anything other than `0 files changed`, that is a deviation, recorded and applied as its own commit with `apply --advance-provenance`.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock. It runs with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-w1b/launch-verify/verifier/asystent-frozen-9118d6c0` (the frozen Asystent clone at `9118d6c`) and with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs each card's reading leads in its clean clone:
  - v53 `CR-01`'s reading for IMPL-1;
  - for IMPL-2, v53 `CR-02`'s reading and the 16.12.0 six-outcome reading;
  - for IMPL-3, v54 `CR-01`'s reading and the installed-file reading;
  - v54 `CR-02`'s reading for IMPL-4;
  - v55 `CR-01`'s reading for IMPL-5, and v60 `CR-01`'s for IMPL-13;
  - v55 `CR-02`'s reading for IMPL-6;
  - v57 `CR-01`'s reading for IMPL-7;
  - for IMPL-8 and IMPL-9, the added `From the repository root run` lead that carries v59 `CR-01`'s and `CR-02`'s command, beside the source cell itself, which leads with prose and is recorded as a manual row;
  - v59 `CR-03`'s, `CR-04`'s and `CR-05`'s readings for IMPL-10, IMPL-11 and IMPL-12, and v62 `CR-01`'s, `CR-02`'s and `CR-03`'s for IMPL-15, IMPL-16 and IMPL-17, each recorded `0 (exit 1)` when it counts no line;
  - for IMPL-14, v61 `CR-01`'s reading and this guide's own plan-admission reading.

  The two package readings take a few minutes each. IMPL-5's and IMPL-13's live dry sweep and IMPL-7's route probe are no reading leads, so they do not run there. No final reading opens the vault.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`. Whether it runs the live dry sweep against this host's roots, or IMPL-7's route probe in a scratch clone, is its own call. Its scratch clones of its target decide whether BC-6 can free that target: a clean one goes with it, a dirty one keeps it.
- Release step. Under G-162, G-175, G-179, G-182 and G-190 the coordinator releases 16.12.4 after the seventeen cards are verified. v56 `CR-01`'s and v58 `CR-01`'s inline repairs and their `landed` rows are already committed (G-177 and G-178, G-180 and G-181). It releases before the closing outcomes, as the 16.12.2 release preceded its closing outcomes. `main` then carries this round's verification report, which BC-6's live reading needs. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change then, after `CLAUDE.md`'s readers run.
- Closing outcomes, in root order, at the closing verification-chain head:
  - The owner of `docs/audits/pragmatic-review-report-v53.md` re-runs `CR-01`'s and `CR-02`'s readings. Beside `CR-02`'s verdict, it records the 16.12.0 package's six-outcome reading.
  - The owner of `docs/audits/pragmatic-review-report-v54.md` re-runs `CR-01`'s and `CR-02`'s readings. Beside `CR-01`'s verdict, it records the installed-file reading.
  - The owner of `docs/audits/pragmatic-review-report-v55.md` re-runs `CR-01`'s and `CR-02`'s readings. Beside `CR-01`'s verdict, it records IMPL-13's two-reason live dry sweep, run after the release with `--repo` the primary checkout (BC-6).
  - The owner of `docs/audits/pragmatic-review-report-v57.md` re-runs `CR-01`'s reading. Beside its verdict, it records IMPL-7's route probe, run in a scratch clone of the closing head (BC-8).
  - The owner of `docs/audits/pragmatic-review-report-v59.md` re-runs `CR-01` to `CR-05`'s readings, with the negative controls `CR-03` to `CR-05` declare. None of them opens the vault, and the owner reads none of it: the live re-reads are the curator's (`## Triage notes`).
  - The owner of `docs/audits/pragmatic-review-report-v60.md` re-runs `CR-01`'s reading. Beside its verdict, it records the same two-reason live dry sweep (BC-6), or cites the v55 owner's reading of it at the same head.
  - The owner of `docs/audits/pragmatic-review-report-v61.md` re-runs `CR-01`'s reading. Beside its verdict, it records this guide's plan-admission reading and its negative control (BC-13).
  - The owner of `docs/audits/pragmatic-review-report-v62.md` re-runs `CR-01` to `CR-03`'s readings with their negative controls. None of them opens the vault.
- G-178's and G-181's `landed` rows are each re-read by a closing outcome of its own, over `docs/audits/pragmatic-review-report-v56.md` and `docs/audits/pragmatic-review-report-v58.md`. Neither is a root, so no `resume` of this package names them.
- After this package's closing outcomes, the coordinator resumes the 16.12.2 package with both root closing outcomes, v53 `CR-01`'s reading, to `cycle_complete`. That is this package's production effect landing in the cycle it unblocks.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v53.md`, `docs/audits/pragmatic-review-report-v54.md`, `docs/audits/pragmatic-review-report-v55.md`, `docs/audits/pragmatic-review-report-v57.md`, `docs/audits/pragmatic-review-report-v59.md`, `docs/audits/pragmatic-review-report-v60.md`, `docs/audits/pragmatic-review-report-v61.md`, `docs/audits/pragmatic-review-report-v62.md`
- Scope: `docs/audits/pragmatic-review-report-v53.md#CR-01`, `docs/audits/pragmatic-review-report-v53.md#CR-02`, `docs/audits/pragmatic-review-report-v54.md#CR-01`, `docs/audits/pragmatic-review-report-v54.md#CR-02`, `docs/audits/pragmatic-review-report-v55.md#CR-01`, `docs/audits/pragmatic-review-report-v55.md#CR-02`, `docs/audits/pragmatic-review-report-v57.md#CR-01`, `docs/audits/pragmatic-review-report-v59.md#CR-01`, `docs/audits/pragmatic-review-report-v59.md#CR-02`, `docs/audits/pragmatic-review-report-v59.md#CR-03`, `docs/audits/pragmatic-review-report-v59.md#CR-04`, `docs/audits/pragmatic-review-report-v59.md#CR-05`, `docs/audits/pragmatic-review-report-v60.md#CR-01`, `docs/audits/pragmatic-review-report-v61.md#CR-01`, `docs/audits/pragmatic-review-report-v62.md#CR-01`, `docs/audits/pragmatic-review-report-v62.md#CR-02`, `docs/audits/pragmatic-review-report-v62.md#CR-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `3e3b4327c451e819babef987e299b9841c7d8f79`, where every planning reading of this pass ran (the earlier passes read `8ce6d2d23adadcba840250b9f74a307fa2d8c192`, `ae4e5d2e0604775388c87208527c6a511a968dcd` and `c82f09f1162c9e53350d5ec68be229736a639cd3`, whose trees equal the planning base's for the files their carried readings mutate). Its staged gate and plan admission ran there too
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md`
