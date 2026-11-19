# Pragmatic Review — v98

## Review moment
- **Date:** 2026-11-19 22:35:16
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** c76cbf9c14ea0b6969d3a40cee7528b5f28c809d — docs: pragmatic review v97 — the sweep reads citations only on its own branch and deleted cited evidence (CR-02 crit.); a vanishing path stops the sweep (CR-01 med.); the repair signer brief lists every card (CR-03 low)
- **Scope:** two subjects, taken under the standing G-162 route. The Spa.cz session reported both from the MR4 third-review cycle on 16.12.22 (branch `spa-mobile-api-mr4-review3`). (1) After round 2 verified `IMPL-1`, `resume` asked for a target-IV replan for `IV-01`. The IV guide was committed at `c645e990f3`, and `round_close.py package-preflight` refused it: `continuation target findings must belong to the exact resume roots`. `prepare` then admitted `attempt3-wave1`, reserved at `4a96fee4cb`. (2) A card with nothing to change would block `close-round` with `no writer commit`.
  - **Code read:** `tools/round_close.py` (`replay`, `_package_bootstrap`, `package_surfaces`, the `package-preflight` dispatch, `resume_machine`'s `next_action` and `admission_only`). `references/review-cycle-phase-contract.py` `ContinuationResumeScope`. `tools/wave_driver.py` (`_initial_target_iv_feedback`, `prepare`, `no_writer_commit`, the `--final` block in `close`, the close-round handover note). `tools/round_evidence.py` `repair_dispatch_context`. `references/package-intake.md`, `references/goal-loop.md`, `references/continuous-mode.md`, `references/review-lifecycle.md` (decision words), `references/inline-repair.md`, `review-cycle/SKILL.md`, `impl-guide/SKILL.md` (Step 6 triage, Step 7), `start-impl/SKILL.md`. Reports v57, v71, v94, v96 and v97, and `CHANGELOG.md` (16.12.4, 16.12.8).
  - **Consumer, read only:** `git log`, and `git show` of `c645e990f3` and `4a96fee4cb`, on `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp`. The IV guide's header, Triage and Handoff were read at `c645e990f3`. The evidence run `spacz_web_corp-mr4-review3-20261119/round-3` (`facts.json`, `plan-gate.*`, `prepare.out`) was read. No toolkit command ran against the consumer.
  - **Where readings ran:** one `git clone --shared` of the toolkit at `c76cbf9c` (`clone`). The test hunk ran alone (§1) and with `fix.patch` (§2). A second clone (`gate`) holds the staged draft. Fixtures were temporary directories, removed by their own cleanup. The two scripts in `scripts/` are the reproductions. Nothing was written to the toolkit checkout, the consumer repository or any evidence directory outside this run's directory.
  - **Not repeated:** v71 CR-01 (a directory-only Scope is no file owner) and v57 CR-01 (only a `--final` zero-byte wave stops) settled the shape of the no-writer-commit stop. v94 CR-01 settled a direct IV replan's report Source.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.22

## Summary

Neither subject is a defect in the machinery. `package-preflight` is new-package intake. Its full form is the cost-only
bootstrap `replay`, and `references/continuous-mode.md` says a guide transition must "never replace them with a
cost-only bootstrap". A direct target-IV replan is admitted from the committed guide and its source head. `prepare`
does that itself on the first pass (`_initial_target_iv_feedback`, then `repair_dispatch_context`), and
`resume --guide <replan> --verification <source head>` reads the admission. Both were reproduced on a synthetic replan
fixture (§0). The refusal guards the bootstrap from adopting findings outside the Goal's roots, so it stays.

The one cost is the instruction that sent the consumer there. `resume`'s `next_action` says only "admit a new guide
sourcing this verification head", which names no route. CR-01 makes that one string name the route. The change is
+2/−1 in `tools/round_close.py`, plus three pinned assertions. Subject 2 has existing routes: a measure-only card, or a
`landed` or `rejected` row proposed at triage. Measured on the fixture, a zero-byte measure-only card closes `--final`
with exit 0, and a zero-byte file-scoped card stops with exit 3 (§3). That stop is recorded (`OP-07`, v57, v71).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | 💡 low | `tools/round_close.py` `resume_machine`, the `next_action` branch `"target-IV replan required: admit a new guide sourcing this verification head"`, taken when `replan_due`. The surviving route is `wave_driver.py prepare` (`_initial_target_iv_feedback` resolves the guide's single `**Source:**` verification and `round_evidence.repair_dispatch_context` recomputes the admission), with `resume --guide <replan> --verification <source head>` as its reading (`admission_only`, "admitted target-IV replan: first attempt of the new guide"). Test homes: `tests/test_round_close_2.py` `RoundCloseReplanResumeTests` (two assertions) and `tests/test_delivery_flow_e2e_2.py` `DeliveryFlowSlowE2ETests` (one assertion) | **The instruction names the phase but not the route, and a consumer picked the intake mechanism.** The MR4 coordinator wrote `round-3/facts.json` with `current_guide` set to the IV guide, `target_findings` set to `…-verify-report-20261119-1638.md#IV-01` and `root_sources` set to the OP source. It then ran `package-preflight`, which refused. The cost was one refused command and one question to the toolkit. Reproduced: on a committed direct replan fixture, `replay` with `--root` raises `ScopeViolation: continuation target findings must belong to the exact resume roots`. On the same tree, `resume` names the replan guide and reads `implement`, next attempt 6, "admitted target-IV replan" (`test.log` §0). This toolkit's own replans (v22, v83 guides) read the same text and took the right route, so the cost is per consumer, not per cycle | Nothing. The phase, the replan condition, `admission_only` and every refusal are unchanged. Only the text of one `next_action` branch changes. `replan_due` is unchanged, so the branch is taken exactly as before. The three assertions that pin the exact string move with it, and red without the code hunk (§1) | Searched `git log -S"admit a new guide sourcing this verification head"`: it was added in `0f42a4fe` ("Resume, preflight and terminal across committed target-IV replans", 2026-09-24) with no recorded reason for the wording. Searched `references/`, every `SKILL.md`, `CLAUDE.md`, `docs/audits` and `CHANGELOG.md` for `package-preflight`: none names it for a replan. `references/package-intake.md` scopes it to package authoring, emission, activation and metadata correction. `impl-guide/SKILL.md` Step 7 says IV re-plans run "without `--goal`", which never reaches package intake | Replace the vague verb with the existing route: `"target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only"`. That is `tools/round_close.py` +2/−1 (the string spans two source lines), with the three pinned assertions updated in place (+3/−3). `fix.patch` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v98.md#CR-01` | whether the replan branch of `resume`'s `next_action` names the existing route and rules out intake | `grep -c "package-preflight is new-package intake only" tools/round_close.py` from the repository root. proxy: the routed clause's literal text in the module that builds `next_action`, which only that branch carries; negative control: the same command over `tools/round_evidence.py` → `0` | `0` at `c76cbf9c`. With `fix.patch`: `1`. The two pinned `RoundCloseReplanResumeTests` assertions fail at `c76cbf9c` with only the test hunk (`test.log` §1) and pass with all of `fix.patch`, as does the e2e replan assertion (§2) |

## Questions answered

1. **Is `package-preflight` required on a target-IV replan?** No, and nothing in the toolkit says it is.
   - **No route names it.** `git grep package-preflight` outside `docs/` finds one instruction,
     `references/package-intake.md` line 3: "Before authoring, run … `--facts`", then "Before emission/activation,
     repeat with `--root … --ledger … --stages`". `references/goal-loop.md` reaches it only "Before package authoring,
     emission, activation or attempted metadata correction". `review-cycle/SKILL.md` step 5 reaches it at the first
     `/impl-guide … --goal`. `impl-guide/SKILL.md` Step 7 says "Inside the loop, impl-guide runs without `--goal` on IV,
     EFF, and full re-plan reports", so a replan never enters package intake. `ledger-init` refuses "a replan guide (the
     cycle's ledger continues)".
   - **The documented route is resume plus prepare.** `references/continuous-mode.md`: "the replan is admitted from the
     committed guide and its source head, never from caller facts. Naming the replan guide with its source head before
     its first attempt reconstructs that admission; `round_evidence.py repair-preflight` with the same inputs and all
     its cards then admits the attempt. … never replace them with a cost-only bootstrap." `prepare` runs that
     recomputation itself: given an execution budget whose feedback is `initial`, `_initial_target_iv_feedback` resolves
     the guide's single `**Source:**` verification, and `repair_dispatch_context` recomputes the preflight.
   - **Why the refusal happened.** `package-preflight --root --ledger --stages` is `replay(draft_root=…)`. Once the
     ledger has spent rounds, it builds a `ContinuationResumeScope` from the caller's facts, and every target finding
     must sit under `root_sources`. A carried IV lives in a verification report, never in a Goal root, so the scope
     refuses it by construction. Reproduced in §0 with the consumer's facts shape.
   - **Consumer answer.** Your route was correct: commit the IV guide, then `prepare` with the execution budget, and
     `prepare` admitted `attempt3-wave1`. To read the admission without launching, run
     `round_close.py resume --root . --guide <IV guide> --verification <…-verify-report-20261119-2205.md> --ledger <ledger>`.
     It prints `"phase": "implement"` and `"next_action": "admitted target-IV replan: first attempt of the new guide"`.
     Skip `package-preflight` for any replan. The refusal is not a gap: it keeps the cost-only bootstrap from adopting
     findings the Goal does not own. CR-01 makes `resume` say this.
2. **A card with nothing to change.** No finding: both cases have a route, and the stop is the recorded behaviour.
   - **Measured (§3, stock `wave_driver.py`).** `close --final` with one zero-byte capture per agent gave two results.
     A file-scoped card stops: exit `3`, `blocked`, `wave 1: blocked — no writer commit`. The same card with
     `- Files: none` (measure-only) closes: exit `0`, `ok`, steps `integrate`, `reclaim`, … The three existing tests
     that pin both behaviours pass (§4).
   - **Already addressed before planning.** Triage owns this. `impl-guide/SKILL.md` Step 6: "A finding whose work
     already went in as a direct commit is proposed as a `landed` row instead — but only after you run that finding's
     own observable yourself". An `IV-nn` that no card ever planned qualifies, so a round-2 commit that fixed it can be
     the row's `Delivery commit`. A finding judged not worth doing is proposed `rejected`. Both rows are written only on
     the operator's confirmation, and neither needs a round.
   - **Only a reading is owed.** Card it measure-only: its `#### Scope` names no file, and its DoD is the IV's own
     `Read how`. The writer gets a capture and no commit, the `--final` wave closes, and the card's verification closes
     the IV (v57 CR-01, v71 CR-01).
   - **Re-verifying the original guide is not the route.** CLAUDE.md's "run `impl-verify` on the original guide a
     second time" re-measures a `partial` card. It does not close an `IV-nn`, which only its own card's verification or
     a decision row closes.
   - **Discovered only after launch.** A file-scoped card turns out to need no bytes, and the wave is final. The stop is
     correct, because a file owner that changed nothing is indistinguishable from a writer that failed silently, and OP-07 measured what verifying such a tree costs.
     The handover says "re-plan the wave with the operator".
   - **Your MR4 card did need bytes.** `c645e990f3`'s guide guards two sibling lookups that round 2 left unguarded, so
     the stop did not apply to it.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `ContinuationResumeScope`'s "target findings must belong to the exact resume roots" | One refused `package-preflight` when it is pointed at a replan | It is the bootstrap's guard against a caller-supplied scope adopting findings no Goal root owns ("keeps a self-consistent foreign ledger from selecting a new package, bound, cards, or findings by itself") | `references/review-cycle-phase-contract.py` class docstring; §0 |
| The `--final` no-writer-commit stop for file-scoped cards | One re-plan when a file-owning card turns out to need no bytes | Recorded failure `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07`: a round cost about 1.5 h and $57.79 verifying a tree no writer had changed. Narrowed twice already: non-final waves close (v57 CR-01), and directory-only and measure-only cards are no owners (v71 CR-01) | `NoWriterCommitTests`, §3 and §4 |
| `package-preflight` itself | `replay` and `package_surfaces` | Required before a new package's emission and for a metadata-correction successor (`references/package-intake.md`) | `references/package-intake.md` |

## Additive recommendations found and dropped

- A `package-preflight` branch that admits a target-IV replan, by reusing `_target_iv_replan` or v94 CR-01's
  `_guide_segments` (brief option (b)). It would add a second admission path beside `resume` and `prepare`, which
  already admit the replan from committed Markdown.
- A routed refusal inside `replay` when a target finding lies outside the Goal roots. It would only help after the wrong
  command has run. CR-01 fixes the instruction that led there.
- A "no change needed" card outcome, or a writer flag that exempts a file-scoped card from the stop. The measure-only
  card and the triage decision rows already cover both timings.

## Inline fit

- **CR-01 does not fit the bound of `references/inline-repair.md`:**
  - The code hunk alone fits: `tools/round_close.py` +2/−1, and the finding's `Read how` is a backticked command.
  - The three assertions that pin the old string must change in place, in two test files: `tests/test_round_close_2.py`
    (2) and `tests/test_delivery_flow_e2e_2.py` (1). The bound admits one test file whose change only adds lines, so
    this does not fit.
  - It takes P1's `--commit-index --targeted-gate`, if the operator confirms it as a `landed` fix, or a one-card guide.
  - The targeted gate reaches `tools.round_close` through both staged test modules. The e2e method alone ran 129 s here
    (§2).
  - **Placement:** not between a toolkit wave's prepare and close, and not while a protected owner runs.

## Open operator questions

None. Admission is the standing G-162/G-64 route.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `c76cbf9c14ea0b6969d3a40cee7528b5f28c809d`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v98.md`
