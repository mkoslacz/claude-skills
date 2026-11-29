# Pragmatic Review — v133

## Review moment
- **Date:** 2026-11-29 02:36:02
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached `git clone --shared`)
- **Commit:** 640856f5c8ac04c7355e6e867eaf6032779f237d — fix(terminal): derive gaps without reading the terminal's guide at older commits, and leave no gap residue on refusal [pragmatic v132 CR-01, CR-02]
- **Scope:** why `wave_driver.py launch-outcome` refuses the closing outcome of a cycle resumed under a v129 kept-verdict global-gate resumption act, because that act's own `Declared gate commit` sits in the gap between round 1 and round 2, and the smallest central rule that admits that one commit. This follows up `docs/audits/pragmatic-review-report-v129.md` and its repair `130445e0` (G-378).
  - **Subject.** The consumer session "Software factory workflow" reported it on 16.12.38. It was treated as data.
    - RESUME-01 was committed at `998c8f0`, `resume` read 12 cards verified, round 2 verified IMPL-04 at `ac225fa`, and O(2) at `c3d8b67` is empty.
    - `launch-outcome` with five collections (r1-w1, r1-w2, r1-w3, the r2 wave, the r2 `launch-verify/collect-final.json`) exits 2 with "WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: CLAUDE.md, check.sh, pyproject.toml, tests/test_sites.py".
  - **Consumer content read** (the brief's exception, nothing else):
    - `docs/plumbrule/audits/operator-decisions-20261128-2040-software-factory-quality-gate.md` `## RESUME-01`: Kind `global-gate-resumption-v1`, Scope `same guide; dirty cards; verdicts kept for a gate declared after the stop`, Failed global checks `quality gates`, Declared gate `check.sh`, Declared gate commit `885d9b0d3ce20100354b75e5089061cb4cf13cdd`, blocked verification commit `74a30d590d2a39832b47959308716d41f31fd5e6`.
    - Metadata only (`git log`, `git show --stat`, `git diff --name-only`). `885d9b0` (parent `8423ca6a4e196a603a75d4eb6aad519e0a6300b0`) changes `CLAUDE.md` (+4), `check.sh` (+6, new), `pyproject.toml` (+7, new) and `tests/test_sites.py` (−1). Of the commits from `9e76179` (the wave-3 writer) to `f3f60c6` (the round-2 wave reservation), exactly two touch a path outside the lifecycle roots: `b2331f9` (`CLAUDE.md`, a round-1 integration commit) and `885d9b0`. The round-2 writer `485e81d` touches `scripts/factorylib/cmd_decide.py` and `tests/test_decide.py`; `46b0f57`, `ac225fa` and `c3d8b67` are lifecycle-only.
    - One deviation: `git status --short` was also run once in the consumer worktree (read-only; it printed nothing).
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `_outcome_collections_with_gaps` and its `append_gap` (the landed and `Inline-repair:` admissions), `_collect_between_collections`, `launch_outcome` up to the collection step.
    - `tools/global_gate_resumption.py` whole; `tools/round_close.py` `resume_machine`'s act collection (`resumption.reference` over the chain's reports) and `_require_committed_lifecycle_corpus`; `tools/round_evidence.py` `gap_collection` and the `gap` CLI; `tools/terminal_owner.py` `launch`; `references/finding_guard.py` `Artifact`, `analyze` and `inline_repair_bound`.
    - `references/inline-repair.md`, `references/untrusted-content.md`, `pragmatic-review/SKILL.md`, and G-378 in `docs/audits/operator-decisions-20261128-2333-v129-landed.md`.
  - **History read:**
    - `git log -S'lifecycle gap contains non-lifecycle paths' -- tools/wave_driver.py` gives `c765c208` (IMPL-15, the deriver). `-S'inline_repair_refusal('` gives `cf0e29ff` (v37 CR-02); `-S'landed_tokens'` gives `c45db026` (v89 CR-01).
    - The refusal's recorded reasons: v37 CR-02 ("The refusal keeps an unreviewed code commit from entering an outcome's lifecycle-only gap"), v67 ("It would let an outcome measure a `CLAUDE.md` that no verification saw"), v89's priced-and-kept row citing both, v127 (keeps the refusal of a product range between rounds) and v132 (its 16.12.38 route uses hand gaps for such ranges).
    - v49–v132 were searched for `Declared gate`, `SCOPE_KEPT`, `kept verdict`, `kept-verdict` and `global-gate resumption`. Hits are v74 and v75 (staleness and the 16.12.9 release, neither about gaps) and v129, which ended its CLI pins at `resume` ("No end-to-end round 2 on the Chain fixture"). So this is not a duplicate. `git log -S'declared_gate_commit'` returns nothing.
  - **Where readings ran.**
    - Two `git clone --shared` checkouts under `…/c30-next-20261116/v133/`, both detached at the reviewed commit. `clone-f0` stays pristine (P0). `clone` carries `fix-CR-01.patch` (P1).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and had a fresh `TMPDIR` under the session scratchpad.
    - The fixture is the v129 `tests.test_global_gate_resumption.Chain` with `quality_stop` and `kept_act`, extended through round 2's verification. Every repository is a temporary Git repository, and no test reads another repository.
    - The probes are `probes/probe_v133.py`, `probes/cli_v133.py` and `probes/mutate_v133.py`. Every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.38

## Summary

**Every kept-verdict cycle hits this refusal at its closing outcome, by construction.** v129's act must name a `Declared gate commit` that adds a gate file after the blocked report and before the act's first write. That file is never under a lifecycle root, and the commit always falls between round N's last collection and round N+1's wave base. `append_gap` admits a non-lifecycle commit in that range only through a `landed` row or an `Inline-repair:` trailer, and the act is neither. So the cycle v129 made cheaper now ends at a refused closing outcome. The terminal owner calls the same deriver and refuses the same way.

**The refusal's recorded reason does not cover this commit.** The rule keeps out a code commit that no verification saw (v37, v67). The Declared gate commit is operator-decided, bound by its full SHA in a committed act that `global_gate_resumption.read` validates, and measured afterwards by the resumed round's fresh verification. That verification must bind the act (`report_errors`: "Global-gate-blocked feedback requires its exact Global-gate resumption"), its `quality gates` row runs the declared gate, and the re-measurement rule re-reads every card whose scope that commit touched. The consumer's round-2 verifier did exactly that for IMPL-01 and IMPL-13.

**One subtraction by conditioning.** CR-01 drops the refusal for one commit shape only: the exact `Declared gate commit` of a kept act that an active committed verification binds, where that verification was first written strictly after the commit. Any other product commit in the same gap, a wipe act, an implementation report alone, and a dirty lifecycle corpus all still refuse. Size: +48/−2 across two product files, plus +135 test lines. Not inline-fit. A legal route exists today: one hand `round_evidence.py gap` over `885d9b0^..885d9b0`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `_outcome_collections_with_gaps` → `append_gap`: after the landed filter, every remaining non-lifecycle commit needs one admitted `Inline-repair:` trailer, or the range refuses with `WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: …`. `tools/global_gate_resumption.py` `_check_kept_verdicts` validates the `Declared gate commit` and then discards it (`-> None`). Reached from `launch_outcome` and `tools/terminal_owner.py` `launch`. Test home: `tests/test_global_gate_resumption.py` | **Paid by every kept-verdict cycle, at its closing outcome and at its terminal.** The act's own field guarantees the shape: a non-lifecycle commit between the blocked round and the next. At P0 on the extended v129 fixture, the shipped `launch-outcome` CLI exits 2 with "wave driver: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: check.sh, src/card-1.py", the consumer's line on the fixture's paths (`test.log` §1). Each occurrence costs one refused protected launch, the diagnosis (the consumer brought it here), and one hand `gap` built from a commit SHA read out of the act. The refusal names no route | **Nothing a reader relies on.** Only that one commit is admitted, whole, by full-SHA equality. Every other product commit in the same range still refuses, a later commit editing the gate again included (pinned). The act must pass the full `global_gate_resumption.read`: committed, unchanged since its first write, kept Scope, a NOT RUN `quality gates` row, a gate path absent at the blocked commit and at the commit's parent, and ancestry. A verification report must bind the act, so an implementation report alone does not admit it (pinned). That verification must be first written strictly after the commit (pinned), and the lifecycle corpus must equal HEAD, as for landed rows (pinned). A wipe act names no gate commit, so it admits nothing (pinned). The derived gap is the ordinary `gap_collection`, so the outcome owner and `admitted_probe` see the same integration receipt a hand gap gives. The probe's control shows this: with the fix, and with a hand gap at P0, `launch-outcome` stops at the same later step, `admitted-state` | **For the refusal in general, kept:** v37 CR-02 ("keeps an unreviewed code commit from entering an outcome's lifecycle-only gap"), v67's priced-and-kept row ("an outcome measure a `CLAUDE.md` that no verification saw"), v89's priced-and-kept row, and v127 and v132, which keep the refusal for a product range between rounds. **For this commit: none measured.** Every recorded shape is a commit that no later verification was obliged to measure: an inline repair before v37, a release `CLAUDE.md` after the last verification (v67 R8), another cycle's code (16.12.13), or an orchestrator integration between rounds (v127). A Declared gate commit is measured by the next verification under the act | **Survivor: the refusal for every commit except one shape.** Add `_declared_gate_commits` (+34) and one filter after the landed filter (+11) in `tools/wave_driver.py`. `_check_kept_verdicts` returns the commit it already validated, and `read` records it as `declared_gate_commit` (+3/−2 in `tools/global_gate_resumption.py`). `round_close` copies named keys only, so `resume` is unchanged. No message, ledger, act grammar, report grammar or state store changes. `fix-CR-01.patch` numstat: `45 0` wave driver, `3 2` reader, `135 0` `tests/test_global_gate_resumption.py` (new `KeptVerdictOutcomeGapTests`, two tests, six refusal shapes). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file". For the wave driver alone it returns "it changes tools/wave_driver.py by more than 3 added or removed lines". Route: the full route (`/impl-guide`), or P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`), like G-378 |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v133.md#CR-01` | whether the closing-outcome gap deriver admits a kept act's exact Declared gate commit once a later committed verification binds that act, while an unbound commit, a wipe act, a second product commit, a later edit of the gate, a verification first written by the gate commit and a dirty lifecycle corpus still refuse | From the repository root run `python3 -m unittest tests.test_global_gate_resumption.KeptVerdictOutcomeGapTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the derived collection list and anchored `assertRaisesRegex` on each whole refusal | `FAILED (errors=1)` at `640856f5`, where the class is absent (F0). With the test hunk alone it is `FAILED (failures=1, errors=1)` (F2). The positive raises "WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: check.sh, src/card-1.py". The `uncommitted corpus` subtest gets that line instead of the corpus refusal. With `fix-CR-01.patch` it is `OK`, 2 tests (F1) |

## Questions answered

1. **(a) Where the gap is admitted.**
   - **The rules.** `append_gap` diffs the range. If any path falls outside `INTEGRATION_BOUNDARY` (`docs/audits/`, `docs/impl-guides/`, `docs/plumbrule/`, `docs/cycle-state/`), it lists the first-parent commits whose own diff has such a path. It then admits the range only if every listed commit is one of two kinds:
     - a commit whose SHA a committed `landed` row's `Delivery commit` names, with the corpus identical to HEAD (`c45db026`, v89);
     - or a commit with exactly one `Inline-repair:` trailer that `inline_repair_refusal` accepts (`cf0e29ff`, v37).
   - **The two other gap fillers.** `launch-verify`'s `_collect_between_collections` captures any range between collections without this check, and its leading gap only when a card has no receipt. A hand `round_evidence.py gap` captures any range the coordinator names. The terminal reuses the outcome deriver (v127).
   - **Should the act's Declared gate commit be admitted?** Yes, bounded. The rule's recorded purpose is a commit no verification saw, and this commit is the one the next fresh verification is obliged to see. A broader rule ("any commit before a later verification") was rejected, because it would reopen v127's kept refusal of an orchestrator integration between rounds.
   - **The bound, as code.**
     - **The exact commit.** `act["declared_gate_commit"] in commits`, by full-SHA equality, after `read` has re-run every v129 check.
     - **Only what that commit changes.** It drops out of the per-commit list as a whole. Every other non-lifecycle commit in the range still needs its own admission, and the gate path is in that commit by construction (`not tracked(commit^)`, `tracked(commit)`).
     - **Only once a later fresh verification covered it.** The binding report has verdicts (an implementation report binding the act does not count), it is active, it reads back the kept act through `resumption.reference`, and its first write (`round_close._adding_commit`) strictly descends from the commit.
2. **(b) Synthetic reproduction** (`probes/probe_v133.py` and `probes/cli_v133.py`; `test.log` §1).
   - **The fixture.** `Chain(cards=3)`. The r1 wave writes `src/card-{1,2,3}.py` and is collection C1. `quality_stop(NOT_RUN)` commits IMPL1 and VERIFY1 and then the commit adding `check.sh`. That commit is amended to also delete `import os` from `src/card-1.py`, like `885d9b0`'s test edit. Then `kept_act(…, "check.sh", gate)` follows. The r2 wave edits `src/card-3.py` and is collection C2. IMPL2 (IMPL-3 only) and VERIFY2 both bind the act, all three checks PASS, all cards verified.
   - **P0, function level.** `kept-act`: "refused WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: check.sh, src/card-1.py".
   - **P0, CLI.** The guide gets `**Wave:** 1` lines and VERIFY2 gets a `## Verification moment`, so the shipped CLI reaches the collection step. `wave_driver.main(["launch-outcome", …, "--collection", C1, "--collection", C2])` gives "consumer-set: exit 2", stderr "wave driver: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: check.sh, src/card-1.py".
   - **P1 (the passing control).** `kept-act`: "derived ['r1-w1-collect.json', 'collection-outcome-gap-1.json', 'r2-w1-collect.json', 'collection-outcome-gap-3.json']".
     - The CLI exits 1 with `status=failed failed_step=admitted-state`: "round evidence blocked: missing card receipts: IMPL-1, IMPL-2, IMPL-3 …". This is the fixture's integration-only collections, which hold no writer receipts.
     - The 16.12.38 hand-gap route stops at exactly that step at P0 too. So the fix moves the launch past the gap step and nowhere else.
   - **Refusals, identical at P0 and P1:**
     - `no-covering-verification`, `wipe-act` and `gate-edited-again`: "… non-lifecycle paths: check.sh, src/card-1.py";
     - `second-product-commit`: "… check.sh, src/card-1.py, src/card-2.py".
3. **(c) The smallest central repair, and the route that exists today.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing; the hand-gap route | 0 lines. One refused protected launch per kept-verdict cycle, then one `round_evidence.py gap` over `<gate commit>^..<gate commit>` and a relaunch. The same applies again at a terminal | keeps every refusal; the refusal names no route | legal today, see below; refused as the standing answer, because v129's own route produces this shape every time |
   | D1: document the hand gap in the refusal or in `references/` | about 3–10 lines of prose | the refused launch and the hand step stay | rejected: an addition that keeps the hand work |
   | **D2 = CR-01**: admit the exact Declared gate commit of a kept act bound by a later verification | `+48 −2` product, `+135 −0` test, 0 state or grammar | every other product commit, a wipe act and an unbound act still refuse | proposed |
   | D3: admit any non-lifecycle commit that some later verification of the chain postdates | about 15 lines | readmits v127's orchestrator integration between rounds and v67's shape before a later round, which the recorded reasons keep out | rejected |
   | D4: have the act declare a gap collection or an integration path | an act grammar field, a reader, and an artifact the act must name before it exists | moves hand work into the act | rejected: an addition |
   | D5: put the gate commit inside round 2's wave (the act lands after round 2's prepare) | an ordering rule against `_check_kept_verdicts`, which requires the gate commit to precede the act's first write | contradicts v129's binding | rejected |

   - **The route today (16.12.38), and whether it is legal.** Yes. It is the published `round_evidence.py gap` ("capture one integration-only gap collection"), the route v37 measured (three hand gaps), v127's passing control ("full set (+G)") and v132's "On 16.12.38, now" route for a product range between rounds. It attributes `885d9b0` to an orchestrator integration owner, which is what that commit is (operator decision D2-A, committed by the coordinator), and round 2's verification measured it. The equivalent long form is `capture --integration-owner` plus `collect --integration-only` with one `--integration-path`/`--integration-repair` pair per path; `gap` is exactly that over one range. On the fixture at P0 it derives 'collection-outcome-gap-1.json', 'collection-hand-gap-1.json', 'collection-outcome-gap-2.json'. In the consumer worktree at `c3d8b67`, with `<tk>` the resolved toolkit and `<out>` a fresh directory outside the repository:

     ```text
     python3 <tk>/tools/round_evidence.py gap --root . \
       --guide docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730.md \
       --wave 0 \
       --base 8423ca6a4e196a603a75d4eb6aad519e0a6300b0 \
       --head 885d9b0d3ce20100354b75e5089061cb4cf13cdd \
       --owner orchestrator:outcome-hand-gap-885d9b0 \
       --output <out>/collection-hand-gap-885d9b0.json
     ```

     Then rerun the refused `launch-outcome` command unchanged, adding `--collection <out>/collection-hand-gap-885d9b0.json`. `--base` must be the full parent SHA (`gap_collection` refuses `885d9b0^` with "commit must be a full lowercase SHA", `test.log` §1 addendum, P0 `hand-gap-short-base`). If it refuses, use a fresh `--output` (v132 CR-02 removes the residue).
4. **(d) The pins** (`tests.test_global_gate_resumption.KeptVerdictOutcomeGapTests`, all new and synthetic; the module's 16 existing tests are unchanged).
   - **Positive.** `test_the_declared_gate_commit_enters_the_closing_outcome_gap`: `_outcome_collections_with_gaps` over (C1, C2) returns `[C1, collection-outcome-gap-1.json, C2, collection-outcome-gap-3.json]`.
   - **Refusals.** `test_only_that_commit_under_its_kept_act_and_a_later_verification`, six subtests, each an anchored whole-line match:
     - `no covering verification` (only IMPL2 binds the act);
     - `wipe act`;
     - `second commit` (adds `, src/card-2.py`);
     - `gate edited again`;
     - `verification written by the gate commit`;
     - `uncommitted corpus`: "WAVE_DRIVER_OUTCOME: launch-outcome: a declared gate commit is read only from a lifecycle corpus identical to HEAD; uncommitted: docs/audits/draft.md".
   - **Mutations** (`probes/mutate_v133.py`, `test.log` §3 and again on the final patch in §R, each applied alone and then restored). M1 to M5 each redden at least one test:
     - M1, drop the strictly-later check: `verification written by the gate commit` fails.
     - M2, any report binding the act counts: `no covering verification` and the same-commit shape fail.
     - M3, no corpus check: `uncommitted corpus` fails.
     - M4, the reader returns no commit: the positive errors.
     - M5, the filter is not applied: the positive errors.
     - After all five, `git diff | shasum -a 256` equals the patch's SHA-256.
5. **(e) The consumer's exact invocation after the fix.**
   1. Install the toolkit that carries CR-01. Leave the act and every report as they are: nothing is rewritten.
   2. From the consumer worktree at `c3d8b67e3efbf615cf756036a2dd9c1e978fe196`, rerun the refused `wave_driver.py launch-outcome` command with the same flags and the same five `--collection` values. The deriver then admits `885d9b0` from RESUME-01, because `…-verify-report-20261129-0205.md` (`ac225fa`) binds the act and was first written after it.
   3. **Check `b2331f9` first.** The refusal's path list is the whole range diff, and `CLAUDE.md` is in both `b2331f9` and `885d9b0`, so the refused line cannot show whether `b2331f9` is also uncovered. It is outside r1-w3 if that collection reaches `9e76179` or earlier. Round 1 retained `docs/cycle-state/evidence/round-1/gap-claude-md.json` (committed in `6c4a8c4`), which by its name covers it. If no passed collection reaches past `b2331f9`, add `--collection docs/cycle-state/evidence/round-1/gap-claude-md.json`, or round 1's `launch-verify` `collect-final.json`. Without either, the post-fix run still refuses, with the same four paths.
   4. **Expected:** the collection step passes, and launch-outcome continues through its fixed steps as it does for a landed or inline gap. This was not run on the consumer.
   5. The same input set works today with the hand gap from (c) added. That gap stays admissible after the fix (P1 `hand-gap`).

## Readings

- **Reproductions** (`probes/out/f0.txt`, `f1.txt`, `cli-f0.txt`, `cli-f1.txt`; `test.log` §1): see Q2.
- **F0/F2/F1** (§2): see `## Expected effects`.
- **Mutations M1–M5** (§3): see Q4.
- **Targeted tests, `fix-CR-01.patch`** (§4; one process and a fresh `TMPDIR` per module): 16 modules or classes, 1,059 tests, all `OK` on their first run:
  - `tests.test_global_gate_resumption` 18, `tests.test_launch_outcome_routes` 18 and `tests.test_wave_driver_2` 109;
  - `tests.test_terminal_owner` 47, `tests.test_terminal_owner_2` 11 and `tests.test_terminal_owner_3` 43;
  - `tests.test_round_close` 182, `tests.test_round_close_2` 130, `tests.test_round_close_outcome_resume` 51, `tests.test_round_evidence` 231 and `tests.test_report_preflight` 66;
  - the three `tests.test_delivery_flow_e2e*`, with 17, 4 and 2 tests;
  - `tests.test_lifecycle_gate_dispatch` 120 and `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10.

  The whole-tree runner was not run (brief).
- **Lint (patched clone).** The first `python3 -m mypy` run (§5) found three type errors in the draft patch: `Any | None` passed to `_is_ancestor` and to `set.add`, and `Returning Any` from `_check_kept_verdicts`. They were repaired with an `isinstance(commit, str)` guard and `str(commit[0])`. The patch was regenerated, and §R reran lint, the apply check, F1, M1–M5, both probes, `tests.test_global_gate_resumption` 18, `tests.test_launch_outcome_routes` 18, `tests.test_round_close_outcome_resume` 51, `tests.test_wave_driver_2` 109 and `tests.test_terminal_owner_2` 11, all as before. The final readings are `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"), all exit 0. The other §4 modules ran on the draft, which differs only in those two type narrowings.
- **Bound** (`probes/out/bound.txt`): `inline_repair_bound` over the patch's numstat gives "it changes more than one file plus one added-only test file". For `tools/wave_driver.py` alone it gives "it changes tools/wave_driver.py by more than 3 added or removed lines".
- **Patch:** the final `fix-CR-01.patch` passes `git apply --check` in `clone-f0` at the reviewed commit (§R). After M1–M5, `git diff | shasum -a 256` equals the patch's SHA-256.
- **Gate:** the patch was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path (§G).

## What was not done

- **No consumer command was run** beyond the metadata reads above. The post-fix consumer result is inferred from the fixture, the act's fields and the commit graph.
- **The consumer's collection JSONs were not opened** (outside the brief's exception). So whether `b2331f9` is covered by the five passed collections is not known (Q5 step 3).
- **The round-2 verification's act line was not read.** That `ac225fa`'s report binds RESUME-01 is inferred from `report_errors`, which requires it of any verification whose feedback is a global-gate-blocked report, and from `resume` having accepted round 2.
- **No full protected launch on the fixture.** The CLI control stops at `admitted-state` because the fixture's collections are integration-only. The landed and inline admissions are pinned at the same function level.
- **The terminal owner** was not run on this fixture. It calls the same `_outcome_collections_with_gaps` (v127), and `tests.test_terminal_owner_2` passes under P1.

## Open operator questions

1. **Route.** CR-01 is not inline-fit. Should it ship through `/impl-guide` or through P1 as an operator-confirmed `landed` under `--commit-index --targeted-gate`, as G-378 did for v129?
2. **The consumer, now.** Should the consumer wait for CR-01, or take the hand-gap route in Q3 today? Both are legal, and the hand gap stays admissible after the fix.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `append_gap`'s refusal of every other non-lifecycle commit | one branch | recorded reasons: a commit no verification saw (v37 CR-02, v67), and an orchestrator integration between rounds (v127); CR-01 narrows it by one act-bound shape | `pragmatic-review-report-v37.md`, `-v67.md`, `-v127.md`, `-v132.md` |
| The whole-range path list in the refusal | one join | the existing landed pins assert it whole (`test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names`, `mixed`); changing it is a message redesign, not a subtraction | `tests/test_wave_driver_2.py` |
| `round_evidence.py gap` as a hand route | one CLI | it is the only route for a product range that no rule admits, and v132 prescribes it | v37, v127 R1, v132 Q4 |
| The wipe act naming no gate commit | the Scope constant | a FAIL stop's repair belongs in the next round's waves, not in a between-round commit | v129 CR-01 |

## Additive recommendations found and dropped

- **Naming only the unadmitted commits' paths in the refusal** (Q5 step 3 shows why it would help). That is a message change, and existing pins assert the whole-range list.
- **A `docs/diagnostics/` record or a CLAUDE.md sentence for the kept-verdict outcome gap.** That is documentation. The helper's docstring and the pins state the rule.
- **A terminal-specific pin.** The terminal calls the same function, and adding its own test would be an addition.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `640856f5c8ac04c7355e6e867eaf6032779f237d`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v133.md`
