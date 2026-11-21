# Pragmatic Review — v102

## Review moment
- **Date:** 2026-11-21 10:55:28
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** e7c31e1261e6402c49af0176cb4bf838868813f1 — release: 16.12.25 — report-author names a signer draft with no card outcomes
- **Scope:** one consumer failure, taken under the standing G-162 route. The Flutter NOP cycle `review-cycle-delivery-20261120-2200` ran on 16.12.25 in `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102`.
  - **What happened.** Its round-2 verification `…-verify-report-20261121-0500.md` (`6bb91295`) left seven target IVs open. An unattended run committed a target-IV replan `…-0500-impl-guide-20261121-0520.md` (`d977cbc4`) that carded five and held `IV-04` and `IV-07` under `impl-guide` Step 1, item 6. The staged gate accepted it, and its round verified 100 % (`b60c87a3`). Then `observe` refused: "target IV replan target-card sources must cover every emitted target IV". A second replan of the same head, `…-0900.md` (`a587feea`), carded all seven and verified 100 % (`4dc52fe9`). `resume` refuses it: "replan source … starts more than one guide".
  - **Consumer request.** The consumer's draft specification (SHA-256 `cfe51758…69d02`) was treated as claims and each claim was re-measured.
  - **Code read:** `tools/round_close.py` (`_committed_text`, `_adding_commit`, `_require_committed_lifecycle_corpus`, `_decision_closures`, `_replan_predecessor`, `_refuse_replan_forks`, `_refuse_successor_guide`, `_guide_segments`, `_target_iv_replan`, `resume_machine`, `_existing_cycle_ledgers`). `references/review-cycle-phase-contract.py` `accept_target_iv_guide` and `_accept_target_iv_guide`. `tools/wave_driver.py` `prepare` and `_initial_target_iv_feedback`. `tools/round_evidence.py` `repair_dispatch_context`. `tools/inner_redispatch.py` `cycle_ledgers`. `tools/lifecycle_gate_dispatch.py` (`GATE_COMMANDS`, `commands_for_gate_ids`, `_run_fixed`). `references/finding_guard.py` `_ROLE_GATES`. Also `impl-guide/SKILL.md` Step 1, `references/continuous-mode.md`, `references/review-lifecycle.md` (decision words) and `references/inline-repair.md`. Reports v49, v94, v95, v98, v100 and v101, and `CHANGELOG.md`.
  - **Consumer, read only:** `git log` and `git show` on the worktree, then two sparse `git clone --shared` copies (`docs/` only): `consumer` at `3dea2e8b` and `consumer-at-897b5989`. No consumer file was written.
  - **Where readings ran:** toolkit clones at `e7c31e12`. `tk-stock` is pristine. `tk-tests-only` carries only the test hunks of `fix.patch` (`test.log` §1). `tk` carries all of `fix.patch` (§2, §2b). Fixtures are the suite's own temporary directories, removed by their cleanup. The three scripts under `scripts/` are the reproductions.
  - **Not repeated:** v98 CR-01 settled `resume`'s replan instruction. v94 CR-01 settled a direct IV replan's report Source.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.25

## Summary

The coverage rule is right. The defect is where it runs: the first reader that applies it, `resume`'s replan
admission, runs only after the guide is committed. A committed guide cannot be rewritten, and every later guide from the
same head is a fork. So a replan that misses one IV cannot be repaired. That happened in this consumer cycle: a full
round ran, and the ledger is stuck at O(2).

CR-01 runs that same admission at the staged gate, over the index blob, with the one execution ledger the guide's
`Parent cycle` names. It adds no new rule. On the consumer's own bytes the stock gate passes the 0520 guide (exit `0`).
The patched gate refuses it with `observe`'s exact message (exit `1`) and passes the 0900 guide (`0`). A second guide
from a head that already started one is refused at staging as well.

CR-02 is the instruction that caused the omission. Step 1, item 6 and the continuous-mode gate table both say an
unconfirmed proposal stays uncarded, and the oracle refuses that for a target IV. Each file gains one clause.

The consumer's cycle needs no toolkit change and no release: nothing of it is open, and its closing outcome measured
18 of 18 `achieved`. It needs one operator decision that closes the cycle record (`recovery.md`). Whether to build a
route that supersedes a committed replan is left to the operator. After CR-01 it would serve only history from before
CR-01.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ⚠️ med. | `tools/round_close.py` `resume_machine`, reached for a target-IV replan only after its commit, through `observe`, `resume` or `repair-preflight`. `tools/wave_driver.py` `prepare` admits a first pass without it (`repair_dispatch_context` with no attempt context reaches `repair_feasibility`, not the contract). No staged reader calls it: none of the eight `GUIDE_PACKAGE` gate modules calls `accept_target_iv_guide`, `_target_iv_replan` or `resume_machine` (`test.log` §0b). Test homes: `tests/test_round_close_2.py` `RoundCloseReplanResumeTests`, and `tests/test_runtime_execution_contract.py` `RuntimeExecutionContractTests` (the staged-guide sweeps of `RUNTIME_READER`) | **One full delivery round plus a cycle that cannot resume, per omitted IV.** Measured on the consumer: the 0520 attempt (`d301685a`..`b60c87a3`) ran waves, a report and a protected verification before `observe` refused it. The corrected 0900 replan then ran a second round, and both rounds claim "3 of 8". Reproduced on the suite's replan fixture: the staged gate plan lists eight gates, `finding_guard.py check` exits `0`, and `resume` refuses coverage only once the guide is committed. A second guide is then refused as a fork, even though the first never ran (§0). The fix costs 31.8 s on the consumer repository (498 artifacts), only when a target-IV replan is staged: the runtime-reader gate goes from 25.7 s to 54.1 s (§4) | Nothing is lost. The coverage predicate, the fork refusal, `TargetIVDecisionClosure` and every `resume` path are unchanged. The staged reading is `resume` itself: one context variable makes `_committed_text` return the staged blob for that one path, makes `_adding_commit` anchor it at HEAD, and keeps it out of the committed-corpus check. It is skipped for a guide outside a Goal package, the First guide, an EFF replan, a standalone parent, and a parent without exactly one ledger. On the fixture, the staged and committed readings are identical in four cases (§2): omits an IV, covers, fork, and a decision before observation | Searched `git log -S"starts more than one guide"`: `0f42a4fe` ("Resume, preflight and terminal across committed target-IV replans", 2026-09-24) refuses "a second guide from the same head" by design, with no measured failure. `git log -S"cover every emitted target IV"`: `b5d7e9e1` (2026-08-08). Searched `CHANGELOG.md`, `docs/audits` and `references/` for both strings, `_refuse_replan_forks`, `## Superseded report` and `correct-head`: no report moved coverage before the commit. `references/continuous-mode.md` names the pre-attempt `resume --guide <replan> --verification <head>` as a hand step, and it too runs after the commit | Replace the late reading with the existing reader at the commit: `round_close.prospective_replan_errors(root, guide, ledger=None)` runs `resume_machine` admission-only over the staged blob, finding the ledger through `inner_redispatch.cycle_ledgers`, the reader `ledger-init` uses to keep one ledger per Cycle plan. One `CORPUS_SWEEP_SCOPE` test in the runtime reader calls it for each staged-new guide. `tools/round_close.py` +51, `tests/test_runtime_execution_contract.py` +23, `tests/test_round_close_2.py` +28 (`fix.patch`) |
| CR-02 | 6 | 💡 low | `impl-guide/SKILL.md` Step 1, item 6: "An unconfirmed proposal gets no row and no card: it stays open and the guide reports it as open". `references/continuous-mode.md` `## Operator gates in continuous mode`, the `proposed decision row` row, whose default is "the row is not written and the finding stays open", because "Open is a state the loop already handles" | **The instruction contradicts the oracle for one case, and an unattended run followed the instruction.** The 0520 guide's triage cites "Step 1.6 proposes both `rejected`" and holds `IV-04` and `IV-07` uncarded, as register D-31 records. For a target IV of a direct-only replan's own head, "open" is not a state the loop handles. `_accept_target_iv_guide` admits the replan only when its target cards source every retained IV, so an IV left uncarded must have a committed decision before the guide. With CR-01 the cost falls from one round plus a stuck cycle to one refused commit and a rewritten guide | Nothing. Every other proposal keeps its no-card default, `TargetIVDecisionClosure` still releases an IV that a committed decision closed, and the non-converging-subject stop is untouched. Both edits are mandatory-path bytes: `impl-guide/SKILL.md` +41 B (47,889 of the 48,000 B target, under the 500 B warning floor as before; the budget exits 0). `continuous-mode.md` +181 B. Delivery context headroom stays above 45,000 B (§2b) | Searched `git log -S"stays open and the guide reports it as open"`: `c48a064e` (2026-08-03, decision emission), five days before the coverage rule landed (`b5d7e9e1`, 2026-08-08). `-S"Open is a state the loop already handles"`: `3230c60c` (2026-09-04, continuous mode), which names no target-IV replan. No report or `CHANGELOG.md` entry weighs either sentence against `accept_target_iv_guide`. `tests/test_continuous_mode_contract.py` pins this row's disposition (`defers`), not its cells | Make the default exact instead of general. Step 1, item 6 becomes "no row and no card (a target-IV replan cards it instead)". The continuous-mode cell gains "; a target-IV replan cards it instead", and its reason names the admission rule. `impl-guide/SKILL.md` +3/−2 and `references/continuous-mode.md` +1/−1, in `fix.patch` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v102.md#CR-01` | exit status of the real staged gate for the consumer's IV-omitting replan, staged on its own parent commit | From the toolkit checkout root run `T=$PWD && mkdir -p "$T/.plumbrule/tmp.noindex" && D=$(mktemp -d "$T/.plumbrule/tmp.noindex/v102-XXXXXX") && git clone -q --shared --no-checkout /Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102 "$D/c" && cd "$D/c" && git sparse-checkout set --no-cone docs/ .plumbrule/ && git checkout -q --detach 897b5989 && G=docs/impl-guides/operator-findings-20261120-2200-nop-operator-list-20261120-impl-guide-20261120-2200-verify-report-20261121-0500-impl-guide-20261121-0520.md && git show d977cbc4:$G > $G && git add $G && python3 "$T/tools/lifecycle_gate_dispatch.py" --root . --path $G --execute > /dev/null 2>&1; echo $?` | `0` at `e7c31e12` (`test.log` §4: every gate OK). With `fix.patch`: `1`, where the runtime reader prints "target IV replan target-card sources must cover every emitted target IV". Its positive control, the same command staging `a587feea`'s `…-0900.md` instead, reads `0` |
| `docs/audits/pragmatic-review-report-v102.md#CR-02` | whether Step 1, item 6 and the continuous-mode gate table name the target-IV replan exception | `grep -c -F "a target-IV replan cards it instead" impl-guide/SKILL.md references/continuous-mode.md` from the repository root. proxy: the one clause both text hunks write, which names the exception to the no-card default; negative control: the same command over `review-cycle/SKILL.md` → `0` | `impl-guide/SKILL.md:0` and `references/continuous-mode.md:0` at `e7c31e12`. With `fix.patch`: `:1` each (`test.log` §2b) |

## Questions answered

1. **Reproduction (`test.log` §0, `scripts/repro_q1.py`).** The fixture is `build_replan_history`: `v5` emits `IV-02` and carries `v4#IV-01`.
   - **(i)** A staged replan carding only `IV-02` gets the plan `guide-goal-plan`, eight gates, exit `0`, and `finding_guard.py check` exit `0`. Once it is committed, `resume --guide <it> --verification v5` refuses: "target IV replan target-card sources must cover every emitted target IV". `observe` replays the same `accept_target_iv_guide` call.
   - **(ii)** A second guide carding both IVs is refused as "starts more than one guide", and so is the first: the fork is symmetric, and the first guide never ran. As a control, deleting the first guide (fixture only) admits the second.
2. **(a) The staged gate refuses (i) at commit time.** This is CR-01.
   - **Why not a guard-side re-derivation.** The coverage set is the machine's `open_target_ivs`, the ledger's target subset for the head. A deferred scope change puts an entered IV outside it, and the replan must then *not* card that IV. So the gate needs the ledger, and `inner_redispatch.cycle_ledgers` already derives the one ledger of the guide's Cycle plan.
   - **Why not `prepare`.** `prepare` already holds the ledger (`execution_budget.record`), but it runs after the commit, so the guide would already be a fork.
   - **Proof.** On the consumer's bytes (§3a, §4), the stock gate passes `d977cbc4`'s guide and the patched gate refuses it. Through the dispatcher's own `RUNTIME_READER` binding on the e2e cycle fixture (§2), the patched gate refuses an uncovered replan, passes a covering one and refuses a second one.
3. **(b) The contradiction is real, but only for a target IV of the replan's own head.**
   - A below-floor IV is held aside by the machine (`_below_floor_ivs`), so Step 1, item 5 is consistent.
   - A confirmed decision row already closes an IV (`TargetIVDecisionClosure`).
   - An unconfirmed proposal is the one case: the guide must card it.
   - The cheapest text that agrees with the machine is CR-02. Carding is the only conservative default the oracle admits without an operator act, it spends no extra round, and it closes nothing by accident. The cost is +41 B in `impl-guide/SKILL.md` and +181 B in `continuous-mode.md`.
4. **(c) No supersession route exists.**
   - `## Superseded report` (v49, OP-12) and `correct-head` are same-attempt successors of an implementation report.
   - `correct-observation` repairs an observation row. A budget amendment changes only `**Round bound:**`.
   - A decision row closes a finding and never a guide. The "abandoned planning" supersession in `review-lifecycle.md` is the guard's finding derivation, which `_refuse_replan_forks` does not read.
   - **What a route would need.** A decision-backed route in `_refuse_replan_forks` is not enough. The 0520 guide is attempted and reserved in the ledger (`attempt3-wave1`). Its round must still count as spent, while its coverage-violating admission must not be replayed. Both re-plans also claim round 3, so the oracle would need a new transition, "spent without a verdict by a superseded guide", plus a way through the double-booked round. That is several cards against `references/review-cycle-phase-contract.py` and `resume`.
   - **Recommendation.** After CR-01, the state is reachable only from guides committed before CR-01. Do not build the route. This is the open operator question below.
5. **Consumer recovery.** See `recovery.md`.
   - **Measured.** The ledger has 3 rows. `resume` refuses both re-plans and the original head. `finding_guard.py open` lists 0 refs of the cycle. The outcome review `3dea2e8b` reads 18 of 18 `achieved`.
   - **Recovery.** The cheapest supported recovery is one operator-confirmed register row (D-33) closing the cycle record at O(2), committed through the gated route its earlier rows used. In a clone, the dry plan for that row reads `safe-superset`, exit `0`.
   - **Release.** None is needed: CR-01 and CR-02 do not touch committed guides.
6. **P1 and P2.**
   - **P1 (the fork refusal names a remedy): drop.** After CR-01, a fork is refused at staging with the same message, where the remedy is to rewrite the staged guide. The resume-time refusal is then reachable only from history before CR-01, for which no route exists to name. This report answers the one instance.
   - **P2 (document `launch-outcome`'s no-ledger form): drop.** It is an addition. The no-ledger form is a tested route (the e2e `full_flow` test passes `include_ledger=False`), and the refusal already names the missing input: "--collection is required: pass each close-round collect.json of --guide's own waves".

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `_refuse_replan_forks`'s "a second guide from the same head" | One cycle without a resume route, when a second guide gets committed | It keeps a replay from choosing which of two committed attempts counts. The consumer's two "3 of 8" reports show what it prevents. After CR-01 it fires at staging, before any cost | `0f42a4fe`; `test.log` §0, §3b |
| The direct-only coverage rule (`target IV replan target-card sources must cover every emitted target IV`) | One refusal per uncovered replan | The consumer asks to keep it. Leaving an at-floor target IV uncarded without a decision would let a replan drop planned work silently | `b5d7e9e1`; consumer specification, "Out of scope" |
| Immutability of the 0520 guide and its reports | The consumer cannot delete its wrong guide | Committed lifecycle artifacts are immutable; refused outright | `finding_guard.py check`, as the consumer measured |

## Additive recommendations found and dropped

- A supersession decision shape, either "This guide supersedes …" or a decision row read by `_refuse_replan_forks`. It is new grammar plus a new oracle transition (Question 4), so it goes to the operator below.
- A prose test pinning the Step 1, item 6 sentence against the coverage check (consumer acceptance for (b)). CR-01's staged reading is the executable pin.
- P1's remedy text and P2's help text (Question 6).
- A `prepare`-time admission for the first pass of a direct replan. CR-01 runs before the commit, which makes it redundant.

## Inline fit

- **CR-01 does not fit the bound of `references/inline-repair.md`.** It changes three files: one source file with +51 lines and two test files. The bound admits one file within 3 added and 3 removed lines, plus one test file. It needs a one-card guide: `standard` tier, `tools/round_close.py` plus the two test files. The targeted gate reaches `tools.round_close` and the runtime reader.
- **CR-02 does not fit either.** It changes two files, and both are mandatory-path bytes. Under `--execute --then-commit` the context figures need the two-pass re-record in separate commits (CLAUDE.md Gotchas). It can share CR-01's guide as a second card, or take its own card, with no dependency between them.
- **Placement:** not between a toolkit wave's prepare and close, and not while a protected owner runs.

## Open operator questions

- **Q1 — Build a route that supersedes a committed, attempted target-IV replan?** The toolkit cannot decide this, because the choice is a new oracle transition against how much history it serves.
  - **A — no (recommended).** After CR-01 the state is reachable only from guides committed before CR-01. The one instance closes by an operator decision row (`recovery.md`). Cost: nothing.
  - **B — yes, as a guide.** Add a typed oracle transition that spends a superseded guide's attempted round without a verdict, read from a committed operator decision naming that guide. `_refuse_replan_forks` and the ledger's guide-run chain would honour it, and a double-booked round number would need handling. Cost: an estimated 3 to 5 cards across `references/review-cycle-phase-contract.py`, `tools/round_close.py` and their tests. It is the only option that lets the consumer's ledger record O(3).
  - **C — defer** until a second pre-CR-01 consumer reports the same fork.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `e7c31e1261e6402c49af0176cb4bf838868813f1`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v102.md`
