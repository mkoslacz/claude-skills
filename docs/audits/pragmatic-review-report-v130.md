# Pragmatic Review — v130

## Review moment
- **Date:** 2026-11-28 21:46:27
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 0ab77ef0ca03fb4daf86a336833807504dbded63 — feat: a writer's new file crossing a census trigger records the tool line as a deviation, both crossings pinned [IMPL-2]
- **Scope:** why a `pre-admission-blocked-v1` verification and a later protected verification of the same attempt, both naming `none`, fork the verification-chain head, so that the consumer's only exit was deleting a committed report; which commits the remaining tools use as a base; and the smallest central repair that keeps the fork refusal for two verifications that carry verdicts.
  - **Subject.** The consumer session "Software factory workflow" reported it on 16.12.37. It was treated as data. Operator answer D1-A approved the deletion.
  - **Consumer content read** (the brief's exception, nothing else):
    - `git log` and `git show --stat` of `61c94b9`, `6c4a8c4`, `309c71a`, `74a30d5`, `8423ca6` and `885d9b0`. `309c71a` adds only `…-verify-report-20261128-1855.md` (55 lines), `74a30d5` adds only `…-2024.md` (495 lines), and `8423ca6` deletes only `…-1855.md`.
    - The header and `## Handoff` of both reports, through `git show <commit>:<path>`. `1855`: title only above `## Verification moment`; Handoff Source `` `…-1730.md`, `…-impl-report-20261128-1820.md`, `none` ``, State `blocked`, Evidence `pre-admission-blocked-v1`, Next "direct protected admission required". `2024`: `**Delivery round:** 1 of 5`, bold Source and Handoff Source both `` `…-1730.md`, `…-impl-report-20261128-1820.md`, `none` ``, State `partial`, Next `/start-impl … IMPL-04 …-2024.md`. Both name the same attempt, `1820`, and the same previous head, `none`.
    - `finding_guard.py check --root <sf-clone> --base <B>` in a `git clone --shared` scratch clone (Q1).
  - **Toolkit text read:**
    - `tools/round_close.py`: `_observation_verification_head`, `expected_previous_head`, `_progress_chain`, `_guide_links`, `_attempt_report`, `_guide_segments`, `_refuse_verification_successor`, `_refuse_replan_forks`, `correct_head`, `_previous_head`, `_named_attempts`, `_report_guide_links` and the `report/sign` guard call.
    - `tools/report_preflight.py` `chain_head_errors`; `tools/pre_admission_report.py`, whole; `tools/global_gate_resumption.py` `read`; `tools/terminal_owner.py`'s HEAD comparison; `tools/round_evidence.py`'s base/admitted readers; `tools/lifecycle_gate_dispatch.py` `GATE_COMMANDS`; `tools/wave_driver.py` `QUALITY_GATE_COMMANDS`; `references/finding_guard.py` `check` and `_changed_paths`.
    - `references/review-cycle-phase-contract.py` `recover_pre_admission_block`; `references/prototype-delivery-phase-machine.md` (the pre-admission paragraph); `references/report-draft-preflight.md` `## Previous head and execution feedback`; `references/runtime-execution.md` `### Pre-admission blocked disposition`; `impl-verify/SKILL.md` (input contract, `## PRE-ADMISSION BLOCKED FORM`, `## REPORT FORMAT`); `start-impl/SKILL.md`'s repair rule; `references/inline-repair.md`.
  - **History read:**
    - `docs/diagnostics/20260930-1026-attributed-refusals-and-chain-head-correction.md` (F-01), whole. Its Limit reads "A guide with two chain tips refuses until the fork is resolved, whichever report is checked." Its rule reads a blocked head from its Handoff "so a pre-admission-blocked head … is the head its same-guide repair names".
    - The toolkit's own committed pre-admission blocks and what followed them: `operator-findings-20260907-1910-round-15-package-…-verify-report-20260907-2145.md` and `operator-findings-20260908-1720-round-23-package-…-verify-report-20260908-2020.md` re-verify the blocked attempt and name the block as their previous head. `code-review-report-v15-…-impl-report-20260826-1003.md`, `round-21-…-impl-report-20260908-1610.md` and `stranded-work-recovery-impl-report-20260902-2010.md` are repairs that name the block as their head.
    - v49–v126 searched for `pre-admission`, `chain tip`, `forks` and `more than one verification-chain head`. Hits are v75 R6 (a second copy of a real verification forks the chain), v83 and v104/v125 (a pre-admission block as a launch outcome), v118 (`expected_previous_head`'s fork rule for a re-measurement) and v121 (`_refuse_verification_successor`'s callers). None concerns a block followed by a protected retry. v127 and v128 do not mention it; v129 only notes that `8423ca6` deleted a committed report. So this is not a duplicate.
  - **Where readings ran.**
    - Two `git clone --shared` checkouts under `…/c30-next-20261116/v130/`, both detached at the reviewed commit: `clone-f0` stays pristine (P0); `clone` carries `fix-CR-01.patch` (P1). The consumer scratch clone is `sf-clone`.
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock and had a fresh `TMPDIR` under the session scratchpad (`probes/run.sh`).
    - The fixtures are the shipped `tests.test_global_gate_resumption.Chain` and the shipped `tests/fixtures/pre-admission/canonical-block.md`, with this chain's paths. Every repository is temporary; no test reads another repository.
    - The probes are `probes/probe_v130.py`, `probes/mutate.py`, `probes/sweep.py` and `probes/bound.py`. P0 output is `probes/out-p0.txt`, P1 `probes/out-p1.txt`; every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.37

## Summary

**Four readers decide which reports are a guide's verification chain, and they disagree about a pre-admission block.**
- `resume` (`_guide_links`) walks back from the head it is given and never through a blocked report: the block has no bold Source tuple and no admission payload, so a link to it refuses.
- `observe` (`_observation_verification_head`), the chain-head preflight (`expected_previous_head`, behind `chain_head_errors`, `--before-verifier` and `protected-payload`) and `progress` (`_progress_chain.heads`) count every report with `## Card verification` that links the guide. A block counts too.
- So after a block, a protected retry of the same attempt has two choices, and each is refused by some reader. Naming `none` (the consumer) forks `observe`, the preflight and `progress`. Naming the block (the toolkit's own round-15 and round-23 precedent) passes those three, but `observe` and `resume` refuse it: "implementation guide or feedback differs from verification". Both shapes reproduce on the shipped fixtures (Q2).

**The fork refusal is right for two verdicts and wrong for a non-verdict.** A canonical block records `not checked` for every card and no global check, and the phase machine never accepts it as a verification. A later report of the same attempt from the same previous head retries it. CR-01 conditions the tip rule on that: the three tip readers drop a canonical block that such a later report retries. Two verdict-bearing reports still fork, a lone block stays the head its repair names, and `resume` is unchanged. Size: +46 product lines in one file, +187 test lines. Not inline-fit.

**The consumer's state is safe without the fix.** No remaining tool passes `309c71a` or `74a30d5` as a base: every `finding_guard.py check` call in the toolkit is `--base HEAD`. The deletion broke only `check --base` at the two commits where the file existed. After CR-01 lands, restoring the byte-identical file heals every base and keeps `observe`, the preflight, `progress` and `resume` reading the one head `2024`, as the `restored` probe shows.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py`: `_observation_verification_head` (`tips = set(own) - {previous …}`, `own` filled from every report with `## Card verification` that links the guide), `expected_previous_head` (the same `own` and its "more than one verification-chain head" refusal) and `_progress_chain.heads`, against `_guide_links`, which refuses any link without a bold three-member Source and an admission payload. Test home: `tests/test_round_close_2.py` | **Paid now by the consumer.** P0 (Q2 `consumer`): `observe` refuses "observe/lineage: docs/impl-guides/dix-guide.md has no unique committed verification-chain head". The next repair report's preflight refuses "preflight: docs/impl-guides/dix-guide.md has more than one verification-chain head: …-1050.md, …-1100.md", and `progress` reads "unavailable — the verification chain forks". The precedent shape refuses in `observe` and `resume`. No legal route continues the cycle with the block present: `correct-head` takes only implementation reports, and a verification successor naming the block is the refused precedent shape. The consumer paid a committed-report deletion (operator decision D1-A) and two bases that `check` now refuses for good | **Nothing a reader relies on.** The fork refusal stays for any two reports that are not canonical blocks, and for a block that a later report of the same attempt and the same previous head has not retried. P1 pins: two real verifications; a block carrying one `verified` row; a block retried from another head; a block written after the verification; a block of another attempt. A lone block stays the head (the start-impl repair rule; the F-01 diagnostic's nine admitted reports). `resume`, the phase contract, `finding_guard` and every report grammar are unchanged. The toolkit's own 263 committed verifications over 200 guides, 16 of them marked blocks, read the same: no block in its history is retried this way (`probes/sweep.py`) | **For the fork refusal:** F-01's rule ("More than one chain tip refuses"), measured on two real heads; v75 R6 (a copy of a real verification). **For counting a block as a chain member:** F-01, measured on nine reports "whose first verification was pre-admission-blocked, so their lineage sat only in its Handoff". Both stay. **For counting a block that a retry has replaced: none.** F-01's Limit says only that a fork refuses "until the fork is resolved", and it names no resolution | **Survivor: the fork rule, conditioned on verdicts.** Add `_retried_blocks(reports)` to `tools/round_close.py`. It returns the reports that select the marker and pass `pre_admission_blocked_report_errors` (legacy-tolerant flags), for which a later-stamped report of the guide names the same attempt (`_named_attempts`) and the same `_previous_head`. Drop those reports from `own` in the three tip readers. `fix-CR-01.patch` numstat: `46 0` `tools/round_close.py`, `187 0` `tests/test_round_close_2.py` (new `RetriedPreAdmissionBlockTests`, four tests). **Inline fit: no.** `inline_repair_bound` returns "it changes tools/round_close.py by more than 3 added or removed lines", and a pragmatic-review `CR-nn` is no inline subject unless G-64 admits it. Route: the full route (`/impl-guide`), or P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v130.md#CR-01` | whether a protected retry of a pre-admission-blocked attempt is the guide's one chain head for observe, the chain-head preflight, progress and resume, while two verdict-bearing reports, a non-canonical block, a block retried from another head, a later block and a block of another attempt still fork, and a lone block stays the head | From the repository root run `python3 -m unittest tests.test_round_close_2.RetriedPreAdmissionBlockTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the readers' returned heads and refusal texts and on the resume state fields | `FAILED (errors=1)` at `0ab77ef0`, where the class is absent (F0: `AttributeError: module 'tests.test_round_close_2' has no attribute 'RetriedPreAdmissionBlockTests'`). With the test hunk alone it is `FAILED (failures=2)` (F2): the two positive tests fail and the two retention tests pass. With `fix-CR-01.patch` it is `OK`, 4 tests (F1) |

## Questions answered

1. **(a) Which commit each tool uses as its base.**

   | Tool | Base or anchor | Reads `309c71a` / `74a30d5`? |
   |---|---|---|
   | Staged-role gate (`lifecycle_gate_dispatch.py --execute`, `--then-commit`, `--commit-index`) | `GATE_COMMANDS[LOSSLESS]` is `finding_guard.py check --root <target> --base HEAD`; every other gate reads the index or HEAD | no |
   | `round_close.py report` (publication) | `report/finding-guard`: `check --base HEAD`, then `draft_errors` → `chain_head_errors` over HEAD's tree | no |
   | `round_close.py observe` | `finding_guard.py open` (no base), `_observation_verification_head` over HEAD's tree, then the `resume_machine` replay | no |
   | `round_close.py resume`, `repair-preflight`, `terminal` | `_committed_text` at HEAD; `_guide_links` walks from the given head; decision closures read `git log --follow -M100%` of decision artifacts only; the terminal owner diffs its admission `expected_base` against HEAD | no |
   | Global-gate act (`global_gate_resumption.read`) | its `Blocked verification commit` blob and `merge-base --is-ancestor <commit> HEAD` | **yes**: it reads `74a30d5:<…-2024.md>` and requires those bytes to equal HEAD's. The deletion does not touch that file |
   | `wave_driver` launch-verify / launch-outcome, `context_packet protected-payload`, `--before-verifier` | HEAD as `expected_base`; `chain_head_errors` over HEAD's tree | no |
   | `round_evidence gate-reuse` | the run's measured commit against HEAD (`diff --name-only`) | only if a run was measured at or before `74a30d5`; then the `1855` deletion is one changed lifecycle path. `885d9b0` changed `tests/test_sites.py`, so such a run is not reusable anyway |
   | Next verifier's input check (`impl-verify`) | Git ancestry: the IMPL-04 repair report's commit must descend from the commit that added its named head `…-2024.md` | **yes**: it reads `74a30d5` as an ancestor, and the deletion leaves that fact unchanged |
   | `wave_driver` `QUALITY_GATE_COMMANDS`, every skill's lossless step | `check --base HEAD` | no |

   - **Answer to the consumer.** No remaining tool uses `309c71a` or `74a30d5` as `--base`. Every `finding_guard.py check` invocation in `tools/` and in the skills is `--base HEAD`, so after `8423ca6` none sees the deletion. Two reads touch `74a30d5`, both of the `2024` file, which is unchanged: the global-gate act's blob and ancestry check, and the next verifier's ancestry check. So neither a supersede for verification reports nor a boundary declaration is needed for the remaining cycle. `check --base 309c71a` and `check --base 74a30d5` still exit 1 in `sf-clone` with "committed lifecycle artifact is immutable; write a new file", while `61c94b9`, `6c4a8c4`, `8423ca6` and `885d9b0` print `finding guard: ok (36 findings, 13 cards, 1 open)` (`test.log`, `sf-check-*`). Only a manual or future historical-base check would meet it.
2. **(b) How the toolkit handles a pre-admission block** (`probes/probe_v130.py`; P0 `probes/out-p0.txt`, P1 `probes/out-p1.txt`).
   - **The design.** `recover_pre_admission_block` makes a block the feedback head of a same-guide repair: `/start-impl {guide} {repair-IDs} {block}`. `start-impl` and `report-draft-preflight.md` say the repair names it ("a pre-admission-blocked verification included (its Handoff `- Source:` carries its lineage)"). `round_close.py` never calls that transition, so `resume` can never replay a block as a link.
   - **Should `2024` have named `1855`?** `impl-verify/SKILL.md` can be read that way ("On every repeat, that head is the previous attempt's exact path"), and the toolkit's round-15 (`…-2145.md`, "a repeat after a non-verdict") and round-23 (`…-2020.md`) retries did name the block. That shape cannot be resumed. In the `precedent` probe, at P0 and at P1, `observe` and `resume` refuse "resume: implementation guide or feedback differs from verification", because `_attempt_report` then expects the attempt's Source to be `[guide, block]`. Naming `none` is the only shape `resume` replays, and it is what the consumer did. So `2024` was right for `resume`, and wrong only for the three tip readers.
   - **Should the chain reader skip a block?** Not always. A lone block is the documented head of its repair. The F-01 diagnostic admitted nine historical reports through exactly that reading, and three toolkit repairs (`code-review-report-v15 … 1003`, `round-21 … 1610`, `stranded-work-recovery … 2010`) name a block as their head. It should skip a block only once a later report of the same attempt, from the same previous head, has retried it.
   - **Reproduction on the shipped fixtures.** `Chain(cards=3)`; IMPL-1 committed; the canonical block `…-verify-report-20260101-1050.md` (Handoff Source `[guide, …-impl-report-20260101-1000.md, none]`, three `not checked` rows) committed; then the protected `…-1100.md` (all three checks PASS, IMPL-1 and IMPL-2 `verified`, IMPL-3 `partial`, previous head `none`) committed.

     | Shape | Observe head | Next repair's expected head | Progress head | `observe`, then `resume` |
     |---|---|---|---|---|
     | `consumer`, P0 | "observe/lineage: docs/impl-guides/dix-guide.md has no unique committed verification-chain head" | "preflight: docs/impl-guides/dix-guide.md has more than one verification-chain head: docs/impl-guides/dix-guide-verify-report-20260101-1050.md, docs/impl-guides/dix-guide-verify-report-20260101-1100.md" | "unavailable — the verification chain forks: `…-1050.md`, `…-1100.md`" | `observe` refuses as the head |
     | `consumer`, P1 | `…-1100.md` | `…-1100.md` | `…-1100.md` | `observe` ok (left `OP-01`, `OP-02`; cardinality 1); `resume`: `verify dirty`, verified IMPL-1 and IMPL-2, repair IMPL-3, 1 spent round |
     | `precedent` (`…-1100.md` names the block), P0 = P1 | `…-1100.md` | `…-1100.md` | `…-1100.md` | both refuse "resume: implementation guide or feedback differs from verification" |
     | `deleted` (the consumer's revert), P0 = P1 | `…-1100.md` | `…-1100.md` | `…-1100.md` | `observe` ok; `resume` as `consumer` P1. `check --base <block commit>` and `--base <verify commit>`: "committed lifecycle artifact is immutable; write a new file" |
     | `restored` (byte-identical re-add), P0 | fork, as `consumer` P0 | fork | fork | `observe` refuses |
     | `restored`, P1 | `…-1100.md` | `…-1100.md` | `…-1100.md` | as `consumer` P1; `check` exits 0 at every base: guide, impl, block, verify, delete, restore and HEAD |
     | `two-real` (control), P0 = P1 | fork | "more than one verification-chain head: …-1100.md, …-1110.md" | fork | `observe` refuses |
     | `two-blocks` (two blocks, then the retry), P0 | three-way fork | three-way fork | three-way fork | `observe` refuses |
     | `two-blocks`, P1 | `…-1100.md` | `…-1100.md` | `…-1100.md` | as `consumer` P1 |

3. **(c) The smallest central repair is CR-01: a block counts as superseded once retried.**
   - **The condition, as code.** `_retried_blocks` takes one guide's verification texts. A report is a block when `selects_pre_admission_blocked_form` holds and `pre_admission_blocked_report_errors(text, require_missing_coordinate=False, require_receipt_call=False)` is empty. So only the canonical non-verdict form qualifies, legacy reports without the two coordinate fields included. It is retried when some report of the guide with a later minute stamp names the same attempt and the same previous head. The three tip readers drop retried blocks from their tip set; nothing else changes.
   - **Why not "no chain member".** It would make a lone block's repair name `none`. That breaks `start-impl`'s rule and the F-01 reading, and the `lone block` pin refuses it.
   - **Every option, priced, including doing nothing.**

     | Option | Price | Keeps / breaks | Verdict |
     |---|---|---|---|
     | D0: do nothing (16.12.37) | 0 lines. Per occurrence: `observe`, the next report's preflight, `--before-verifier`, `protected-payload` and `progress` refuse, with no legal route; the measured exit was deleting a committed report on an operator decision, which leaves two bases that `check` refuses for good | keeps every rule; the consumer is already past it | rejected: the next block-then-retry pays the same |
     | **D1 = CR-01**: a canonical block retried by the same attempt from the same head is no tip | +46/−0 product in one file, +187/−0 test | keeps every fork of two verdicts and the lone-block head; resume unchanged; 0 of the toolkit's 16 historical blocks reads differently | proposed |
     | D2: a block is never a chain member | about 10 lines | breaks the repair route: the repair of a lone block would have to name `none`, against `start-impl`, `recover_pre_admission_block` and F-01 | rejected |
     | D3: a verification-report `correct-head` (a successor of `2024` naming `1855`) | a new successor grammar and its reader in `_guide_links`, plus a `resume` that walks through a block, which means replaying `recover_pre_admission_block`; after that the contract refuses a verification of the same implementation ("verification requires a new accepted implementation report") | produces the `precedent` shape, which `resume` refuses today | rejected: larger, and it moves into the phase contract |
     | D4: a typed supersede declaration (an operator act naming the block superseded) | a new act kind, its reader in three tip readers, and a guard rule | the two reports' own Source tuples already state the same fact | rejected: an addition that duplicates derivable state |
     | D5: a boundary declaration that legalizes the deletion at old bases | a new exemption in `finding_guard`'s immutability rule | weakens immutability, and no tool uses those bases | rejected |
4. **(d) The consumer's state now.**
   - **Is the deletion safe going forward?** Yes, for every tool the cycle runs (Q1). The P0 `deleted` shape reads one head for every reader and resumes. Price: `check --base 309c71a` and `check --base 74a30d5` refuse for good. The pre-admission record survives only as `git show 309c71a:<path>`, and the repository carries one immutability break, approved as D1-A.
   - **Should it be restored?** Only after CR-01 is in the toolkit pinned for the cycle. Before that, restoring re-creates the fork (`restored`, P0). After it, restoring heals every base and changes no head (`restored`, P1). It is optional: it buys provenance and clean historical checks, and it costs one lifecycle commit.
   - **Steps if the operator restores:**
     1. Land CR-01, then pin the cycle to that toolkit (the operator's pin decision).
     2. Pick a point outside the protected windows. Not between the IMPL-04 writer's terminal record and its protected verifier admission, and not between a verifier's or outcome owner's start and its report commit. Before `/start-impl … IMPL-04 …` or after the cycle's terminal both qualify.
     3. Restore the exact bytes: `git show 309c71a:docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730-verify-report-20261128-1855.md > docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730-verify-report-20261128-1855.md`. Then confirm that `git hash-object <path>` equals `git rev-parse 309c71a:<path>`.
     4. Before committing, confirm the block is canonical under the reader CR-01 uses. If it is not, it stays a tip, the fork returns, and the file must stay deleted. From the consumer root: `python3 -c "import sys; sys.path.insert(0, '<resolved-toolkit>'); from tools.pre_admission_report import pre_admission_blocked_report_errors as e; print(e(open(sys.argv[1]).read(), require_missing_coordinate=False, require_receipt_call=False))" <path>`, expecting `[]`.
     5. Stage it by exact path and commit it through `python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root . --path <path> --execute --then-commit`.
     6. Check: `finding_guard.py check --root . --base B` for `61c94b9`, `6c4a8c4`, `309c71a`, `74a30d5`, `8423ca6`, `885d9b0` and HEAD all exit 0; `round_close.py progress --guide …-1730.md` names `…-2024.md`; the IMPL-04 repair draft's preflight expects `…-2024.md`.
   - **Steps if the operator does not restore:** none. Continue with `observe` and `resume` as the v129 Q6 route describes, with or without CR-01.
5. **(e) The pins** (`tests.test_round_close_2.RetriedPreAdmissionBlockTests`, all new; no existing test changes).
   - `test_a_protected_retry_of_a_blocked_attempt_is_the_one_chain_head`: the three tip readers return `…-1100.md`. After `observe`, `resume` returns `(verified, repair_selection, spent_rounds)` = `([IMPL-1, IMPL-2], [IMPL-3], 1)`.
   - `test_a_restored_block_reads_as_if_never_deleted`: block, verify, delete, restore. The three readers read `…-1100.md`, `finding_guard.py check` exits `[0, 0, 0]` at the block commit, the verify commit and HEAD, and `resume` reads as above.
   - `test_a_lone_block_stays_the_head_its_repair_names` (retention): with only the block, all three readers return the block.
   - `test_two_verdict_bearing_heads_still_fork` (retention, five subtests): two real verifications; a block with one `verified` row; a block retried from another head; a block written after the verification; a block of another attempt. Each reads the observe refusal, the preflight's "more than one verification-chain head" and progress's "unavailable — the verification chain forks".
   - **Mutations** (`probes/mutate.py`, each applied alone and then restored). All seven redden:
     - M1–M3, one tip reader ignoring the retried set: the two positive tests fail.
     - M4, the marker alone selects a block: the "block carrying a verdict" subtest fails.
     - M5, no later-stamp conjunct: the "block after the verification" subtest fails.
     - M6, no same-attempt conjunct: the "block of another attempt" subtest fails.
     - M7, no same-previous-head conjunct: the "retried from another head" subtest fails.

## Readings

- **Consumer checks** (`test.log`, `sf-check-*`): see Q1.
- **P0/P1 probes** (`probes/out-p0.txt`, `probes/out-p1.txt`): see Q2.
- **F0/F2/F1** (`f0-absent`, `f2-tests-only`, `p1-new-tests`): see `## Expected effects`.
- **Mutations M1–M7** (`mutations`). After all seven, `git diff --numstat` reads the patch again: `187 0`, `46 0`.
- **History sweep** (`sweep`): 200 guides with verifications, 263 verifications, 16 marked blocks, 0 retried blocks. CR-01 changes no reading of this repository's own history.
- **Targeted tests, `fix-CR-01.patch`** (one process and a fresh `TMPDIR` per module): 28 modules, 1,436 tests, all `OK` on their first run (`test.log` `targeted-*`): `tests.test_round_close_2` 130 and `tests.test_round_close` 182; `tests.test_report_preflight` 57, `tests.test_context_packet` 54, `tests.test_inner_redispatch` 80, `tests.test_global_gate_resumption` 12 and `tests.test_reader_dependencies` 10; `tests.test_resume_closures` 33, `tests.test_observation_correction` 21, `tests.test_observation_targets` 13 and `tests.test_observation_zero` 5; `tests.test_round_close_effect_branch` 23, `tests.test_round_close_outcome_resume` 51 and the three `tests.test_round_close_outcome_recovery*` (5, 3, 1); the three `tests.test_terminal_owner*` (47, 4, 43) and the three `tests.test_delivery_flow_e2e*` (17, 4, 2); the three `tests.test_report_content_contract*` (173 with 1 skipped, 113, 61) and `tests.test_gate_depth` 19; plus `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10 and `tests.test_concurrent_test_run.SplitShardCollectionTests` 1. The whole-tree runner was not run (brief).
- **Lint (patched clone):** `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"), all exit 0.
- **Bound** (`probes/bound.py`): `inline_repair_bound` over the patch's numstat returns "it changes tools/round_close.py by more than 3 added or removed lines", for the whole patch and for the product file alone.
- **Patch:** `fix-CR-01.patch` passes `git apply --check` in `clone-f0` at the reviewed commit (`patch-apply-check`).
- **Gate:** the patch was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path.

## What was not done

- **No consumer command beyond the brief's reads.** CR-01 was not run against the consumer's reports. Whether `…-1855.md` passes `pre_admission_blocked_report_errors` under the legacy-tolerant flags was not measured, because only its header and Handoff were read. Q4 step 4 is that measurement.
- **The staged-role gate on a re-added block** was not run on the fixture. `restored` measures `finding_guard check` and the four chain readers, not the publication readers' acceptance of a re-added, older-stamped verification.
- **`precedent` stays unresumable.** CR-01 does not make `resume` walk through a block. A retry that names the block, as the toolkit's own round-15 and round-23 did, still refuses in `observe` and `resume` (open question 1).
- **No end-to-end terminal** on the retried chain. `tests.test_terminal_owner*` were run as targeted modules.

## Open operator questions

1. **Which previous head should a protected retry of a blocked attempt record?** `resume` replays only `none`, or the block's own previous head; CR-01 makes that shape legal everywhere. `impl-verify`'s "On every repeat, that head is the previous attempt's exact path" can be read as the block, which is the unresumable shape. A one-sentence clarification in `impl-verify/SKILL.md` would close it. That is documentation, so this review does not propose it.
2. **Restore `…-1855.md`?** Optional and only after CR-01 is pinned (Q4).
3. **Route.** CR-01 is not inline-fit. Should it ship through `/impl-guide` or through P1 as an operator-confirmed `landed` under `--commit-index --targeted-gate`?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The fork refusal in the three tip readers | one set difference each | two verdict-bearing reports of one head are a real ambiguity; F-01 and v75 R6 measured it | `two-real`, `test_two_verdict_bearing_heads_still_fork` |
| A lone block counted as the chain head | the Handoff reading in `_previous_head` / `_named_attempts` | it is the repair route's documented head; F-01 admitted nine reports through it | `test_a_lone_block_stays_the_head_its_repair_names` |
| `resume`'s refusal of a block link (`_guide_links`) | the bold-Source and admission-payload conjuncts | a chain link is a verification with an admission; a block has neither | `precedent` |
| `finding_guard`'s immutability verdict at `309c71a` and `74a30d5` | two refused historical bases | it is the guarantee working: a committed report was deleted | Q1 |
| The consumer's deletion of `…-1855.md` | the two refused bases | a committed artifact cannot be deleted again; restoring is the operator's choice (Q4) | `8423ca6` |

## Additive recommendations found and dropped

- **A `resume` that replays `recover_pre_admission_block`, so a retry naming the block replays.** It would be a new replay path, which is an addition (open question 1).
- **A clarifying sentence in `impl-verify/SKILL.md` or `references/report-draft-preflight.md`.** That is documentation (open question 1).
- **A `docs/diagnostics/` record or a CLAUDE.md sentence for the retry rule.** That is documentation; `_retried_blocks`' docstring states the rule.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `0ab77ef0ca03fb4daf86a336833807504dbded63`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v130.md`
