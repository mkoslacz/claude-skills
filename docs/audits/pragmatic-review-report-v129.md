# Pragmatic Review — v129

## Review moment
- **Date:** 2026-11-28 21:14:01
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 8a45a415f5fa8b9fcbf48a1da715a86341359526 — docs: reserve planned dispatch c30-fl-w1 for wave 1 of docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010.md
- **Scope:** why resuming a `GLOBAL_GATE` stop whose only failed check is `quality gates` NOT RUN, because the target declared no gate, re-evidences every card the blocked report verified, and the smallest central rule that keeps those verdicts once an operator act declares the gate.
  - **Subject.** The consumer session "Software factory workflow" reported it on 16.12.37. It was treated as data. Operator answer D3-B means "wait for the toolkit fix rather than run a full round".
    - The protected verification committed at `74a30d5` reads 12 cards `verified` and IMPL-04 `partial`. Full regression PASS (225/225), holistic audit PASS, `quality gates` NOT RUN.
    - `round_close.py resume` stops with `stop_reason: global gate`, `failed_global_checks: quality gates`. A scratch-clone `resume --global-gate-resumption <act>` returns `verified: []` and `/start-impl <guide> IMPL-01,…,IMPL-13 <verify report>`.
  - **Consumer content read** (the brief's exception, nothing else):
    - From `docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730-verify-report-20261128-2024.md`, the `## Global checks` table. The `quality gates` row reads: "NOT RUN | The target declares no quality-gate block: no linter, type checker, coverage or mutation configuration and no lane command (…). No gate command exists to run". The report has no `## Card results` section. Its per-card table is `## Card verification`, which was read in its place: IMPL-01..03 and IMPL-05..13 `verified`, IMPL-04 `partial`.
    - The uncommitted draft `docs/plumbrule/audits/operator-decisions-20261128-2040-software-factory-quality-gate.md`: `RESUME-01`, kind `global-gate-resumption-v1`, Scope "same guide; all unverified cards; no imported verdicts", `Failed global checks` `quality gates`, blocked verification commit `74a30d590d2a39832b47959308716d41f31fd5e6`.
    - Metadata only (`git log`, `git show --stat --summary`). `885d9b0d…` ("Declare a lint quality gate and one whole gate block") has parent `8423ca6a…`, whose parent is `74a30d59…`. It **creates** `check.sh` and `pyproject.toml`, adds 4 lines to `CLAUDE.md`, and **deletes one line from `tests/test_sites.py`**. Its message says "Removes the one unused import the gate found". `8423ca6` deletes the earlier pre-admission-blocked report `…-verify-report-20261128-1855.md` (D1-A).
  - **Toolkit text read:**
    - `tools/global_gate_resumption.py`, whole.
    - `references/review-cycle-phase-contract.py`: `GlobalChecks`, `GlobalGateResumption`, `resume_global_gate`, `accept_verification`/`_accept_verification`, `required_implementation_cards`, `accept_implementation` and `_require_fresh_artifact_path`.
    - `tools/round_close.py`: `resume_machine`'s verification replay and act handling, `_remeasured_cards` and `_admitted_repair_selection`.
    - `tools/report_preflight.py` `verification_global_checks`.
    - `impl-verify/SKILL.md` `## Global checks` template and the re-measurement rule; `references/report-draft-preflight.md`; `references/goal-loop.md` `## Guardrails`; `references/inline-repair.md`; `CLAUDE.md` "Lifecycle".
  - **History read:**
    - `git log -S'all unverified cards; no imported verdicts'` gives `7a672852` (16.4.x, the resource/readiness acts), `58ae2997` (16.6.0 IMPL-19..30, the one general act), `40487a68` and `62981de0` (the toolkit's own 16.7.0 RESUME-01). `git log -S'_global_gate_recovery_cards'` gives `58ae2997`, `9819413a` and `10b202d8`.
    - Read: `docs/audits/pragmatic-review-report-v4.md` (CR-01..CR-03 and "The request's points, judged"); IMPL-19..IMPL-21 of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md`; `docs/audits/operator-decisions-20261024-1737-global-gate-resumption.md`; and G-27 of `docs/audits/operator-decisions-20261021-1043-release-and-consumer-gate-continuation.md`.
    - v49–v126 were searched for `global gate`, `GLOBAL_GATE`, `resume_global_gate` and `global_gate_resumption`. Hits are v63 (stall window), v74 (`_accepted_verification_report` staleness conjunct, CR-01 landed in 16.12.9), v75 (measurement-correction table), v82, v114, v118, v121 and v122, which only mention the act in passing. None touches the recovery set or NOT RUN against FAIL. v127 and v128 are not committed. `docs/diagnostics/` holds no global-gate-resumption repair record: the three gate records there (`20260925-0122`, `20260925-1315`, `20260929-1500`) concern gate reuse, gate identity and the host gate lock. So this is not a duplicate.
  - **Where readings ran.**
    - Two `git clone --shared` checkouts under `…/c30-next-20261116/v129/`, both detached at the reviewed commit. `clone-f0` stays pristine (P0). `clone` carries `fix-CR-01.patch` (P1).
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and had a fresh `TMPDIR` under the session scratchpad.
    - The fixtures are the shipped `tests.test_global_gate_resumption.Chain` and the phase-contract fixture `tests.test_review_cycle_phase_contract`. Both are temporary Git repositories or in-memory machines, and no test reads another repository.
    - The probes are `probes/probe_v129.py`, `probes/routes_v129.py` and `probes/mutate.py`. Every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.37

## Summary

**The wipe is real and NOT RUN is handled exactly like FAIL.** `_accept_verification` stops at `GLOBAL_GATE` before it reads one outcome. `resume_global_gate` then sets the recovery set to every target card that is not cumulatively verified, and `required_implementation_cards` refuses any smaller or parked selection.
- The PASS/FAIL/NOT RUN distinction lives only inside `verification_global_checks`, while it validates the row. The reader returns `passed = outcome == "PASS"`, `GlobalChecks` holds three bools, and the handover's `failed_global_checks` names NOT RUN and FAIL alike.
- Q2 reproduces the consumer's output on the shipped fixture: `verified: []` and `/start-impl … IMPL-1,IMPL-2,IMPL-3 …`, byte-identical for a NOT RUN stop and for a FAIL stop.
- **The lifecycle graph already disagrees with the machine.** On the same fixture, `finding_guard.py open` lists only `OP-03` open. The guard's optimistic union closes `OP-01` and `OP-02` from the blocked report's `verified` rows (v4 had already noted this). The phase machine re-evidences them anyway.

**The wipe's justification is a rule recorded for FAIL stops, never measured on a NOT RUN for an absent declaration.** v4 states it ("the stop's verdicts are never imported because that branch returns before any outcome is read"). IMPL-19 pins it ("imports no verdict"). The 16.7.0 act and G-27 restate it. Every stop it was measured on is a real FAIL (DIX FAIL/FAIL/PASS, 16.7.0 full regression 5749/5750) or a resource or readiness NOT RUN of the holistic audit (SPA). So the rule stays. This review only conditions it.

**One subtraction by conditioning.** CR-01 adds a second act Scope, `same guide; dirty cards; verdicts kept for a gate declared after the stop`. It is admitted only when all of the following hold:
- the stop's only failed check is `quality gates`;
- the blocked report's row reads `NOT RUN`;
- the act names one `Declared gate` path that its exact `Declared gate commit` adds (absent at the blocked report's commit and at the commit's parent, present at the commit);
- that commit lies between the blocked report and the act.

The contract then accepts the blocked report through the unchanged `_accept_verification` validation and fold, skipping only the fresh-path and stop branches. A FAIL keeps the wipe. Size: +89/−9 across three product files, plus +160 test lines. Not inline-fit.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `references/review-cycle-phase-contract.py` `DeliveryPhaseMachine.resume_global_gate` (the recovery-set comprehension `card for card in resumed.target_cards if resumed.cumulative_outcomes.get(card) is not CardOutcome.VERIFIED`) and `_accept_verification`'s `if evidence.global_checks.missing:` branch, which returns before any outcome is read; `tools/global_gate_resumption.py` `SCOPE = "same guide; all unverified cards; no imported verdicts"`; `tools/report_preflight.py` `verification_global_checks` (`passed = outcome == "PASS"`), which collapses NOT RUN into FAIL. Test home: `tests/test_global_gate_resumption.py` | **Paid now by the consumer, and by every stop whose only failure is a gate the target never declared.** At P0 (Q2) a 3-card stop with IMPL-1 and IMPL-2 `verified`, IMPL-3 `partial` and `quality gates` NOT RUN ("The target declares no quality-gate block…") resumes under the act with `"verified": []`, `"repair_selection"` all three, and `"repair_invocation": "/start-impl docs/impl-guides/dix-guide.md IMPL-1,IMPL-2,IMPL-3 docs/impl-guides/dix-guide-verify-report-20260101-1100.md"`. That is identical to the FAIL control. No narrower route exists (Q4: R1 and R3–R5 refuse). So the consumer owes one evidence-only re-implementation report for its 12 verified cards and one protected verification measuring all 13. The brief prices that at about 85 minutes of verifier time per occurrence, and the cycle meanwhile contradicts its own lifecycle graph, where `finding_guard open` already reads the 12 cards' findings closed | **Nothing a reader relies on.** The wipe stays for every FAIL, for any NOT RUN of `full regression` or `holistic audit`, for a NOT RUN whose gate file existed at the stop, and for every legacy kind. A kept act refuses (P1, `KeptVerdictResumptionTests`) when the row reads FAIL ("a FAIL keeps the wipe"), when the path was tracked at the blocked commit, when the named commit does not add it, when the SHA is short, when the path was never added, when the path was deleted and re-added, when the commit is off the act's history, when another check failed too (contract: "quality gates alone"), and when nothing is left dirty ("need dirty work", so a fresh verification always follows). The blocked report gets the full `_accept_verification` validation: chain head, scope coverage, the selective-measurement rule, carried IVs, the downgrade rule and measurement corrections. The next verification must still pass all three checks, and the declared gate is now part of `quality gates` (pinned: a second `quality gates` FAIL stops `GLOBAL_GATE` again). All 16 tests of the module and the targeted modules in `## Readings` pass | **For the wipe on a FAIL stop, kept:** `pragmatic-review-report-v4.md` CR-02 ("the stop's verdicts are never imported because that branch returns before any outcome is read") and its probe row ("Wrong under 'no post-hoc verdict import'"), measured on DIX's FAIL/FAIL/PASS stop; IMPL-19's edge case ("imports no verdict"); the toolkit's 16.7.0 RESUME-01 (full regression 5749/5750); G-27. **For the wipe on a NOT RUN for an absent declaration: none measured.** The recorded NOT RUN stops are SPA's holistic-audit refusals: resource, where the deleted draft reader once took the repair set from the blocked verdicts (v4 CR-03), and readiness, where every card was `not checked`. Neither concerns a gate the target never declared | **Survivor: the wipe for every stop except one shape.** Add `SCOPE_KEPT` and `_check_kept_verdicts` to `tools/global_gate_resumption.py` (+61/−5). Add `kept_verdicts: bool = False` with its quality-gates-alone check to `GlobalGateResumption`, plus a `kept_verdicts` branch in `resume_global_gate` that calls `_accept_verification(blocked, kept_blocked=True)`, and a `kept_blocked` flag that skips only the fresh-path check and the stop (+27/−4). Pass `"kept_verdicts"` through `tools/round_close.py` (+1). No message, ledger, guard, report grammar or state store changes, and legacy acts read unchanged. `fix-CR-01.patch` numstat: `27 4` contract, `61 5` reader, `1 0` round_close, `160 0` `tests/test_global_gate_resumption.py` (new `KeptVerdictResumptionTests`, four tests). **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and for the reader alone "it changes tools/global_gate_resumption.py by more than 3 added or removed lines". Route: the full route (`/impl-guide`), or P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v129.md#CR-01` | whether a `GLOBAL_GATE` stop whose only failed check is `quality gates` NOT RUN resumes under a kept-verdict act with the blocked report's verified cards kept and only the dirty card selected, while a FAIL row, an unbound declaration, a second failed check and a stop with nothing dirty refuse | From the repository root run `python3 -m unittest tests.test_global_gate_resumption.KeptVerdictResumptionTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on the resume JSON fields, `assertRaisesRegex` on the refusals, and the contract's typed results | `FAILED (errors=1)` at `8a45a415`, where the class is absent (F0). With the test hunk alone it is `FAILED (errors=8)` (F2): `AttributeError: module 'tools.global_gate_resumption' has no attribute 'SCOPE_KEPT'` in seven subtest and test cases, and `TypeError: GlobalGateResumption.__init__() got an unexpected keyword argument 'kept_verdicts'` in the eighth. With `fix-CR-01.patch` it is `OK`, 4 tests (F1) |

## Questions answered

1. **(a) The rule and its recorded justification.**
   - **Where verdicts are wiped.**
     - `references/review-cycle-phase-contract.py` `_accept_verification`: `if evidence.global_checks.missing: self._blocked_global_verification = evidence; handover = self.stop(StopReason.GLOBAL_GATE, …)`, then `return handover`. This sits before `outcomes = _normalise_outcomes(evidence.outcomes)`, so a blocked report folds no verdict.
     - `resume_global_gate`: its docstring says "it imports no verdict and spends the next existing delivery round under the bound". It sets `resumed._global_gate_recovery_cards = frozenset(card for card in resumed.target_cards if resumed.cumulative_outcomes.get(card) is not CardOutcome.VERIFIED)`.
     - `required_implementation_cards` returns that set and refuses any other ("global-gate resumption must re-evidence every unverified card"), including any parked card.
     - `tools/global_gate_resumption.py`: the module docstring says "The act imports no verdict…", and the act must carry `SCOPE = "same guide; all unverified cards; no imported verdicts"`.
   - **Why it exists.** v4 (2026-10-21) cut the two narrow act kinds to one. Its CR-02 records that each kind-specific precondition decided nothing: "the fresh verification must still pass every global check (`_accept_verification`'s `GLOBAL_GATE` branch), and the stop's verdicts are never imported because that branch returns before any outcome is read".
     - Its CR-03 removed a draft reader that took the repair set from the blocked report's verdicts. That reader disagreed with the oracle "as soon as a blocked report says `verified` for any card": in DIX's shape, 7 cards against 8, "because `IMPL-55`'s `verified` comes from the refused verification".
     - Its judged-points table calls that selection "Wrong under 'no post-hoc verdict import'". IMPL-19's edge case pins "imports no verdict", and G-27 (2026-10-21) says "No approved RESUME act, gate waiver, rewritten `O(0)` or imported verdict is implied for the consumer".
     - **What was measured:** DIX's FAIL/FAIL/PASS stop and the toolkit's 16.7.0 full-regression FAIL. On both, the gate that failed ran over the tree the verdicts were read on. No record measures a NOT RUN for an absent declaration.
   - **Is NOT RUN distinguished from FAIL?** Only while the row is validated.
     - `verification_global_checks` accepts `{"PASS", "FAIL", "NOT RUN"}`. It refuses a NOT RUN whose evidence reads as a pass ("contradictory result evidence"). It then returns `passed = outcome == "PASS"`.
     - `GlobalChecks` holds three bools, `missing` lists NOT RUN and FAIL alike, and so does the handover's `failed_global_checks`.
     - CLAUDE.md's sentence is "Global-check rows distinguish PASS/FAIL/NOT RUN from format/evidence errors". It separates outcomes from evidence defects. It does not separate NOT RUN from FAIL downstream, and no downstream reader does.
2. **(b) Reproduction** (`probes/probe_v129.py`; P0 output in `probes/out/p0.txt`, P1 in `probes/out/p1.txt`).
   - **The fixture.** `Chain(cards=3)` from the shipped module. Round 1's report has `full regression` PASS (`exit 0; tests 4/4`), `quality gates` NOT RUN ("The target declares no quality-gate block…"), and `holistic audit` PASS. IMPL-1 and IMPL-2 are `verified`, IMPL-3 `partial`, and there are no IVs. A later commit adds `check.sh`. The ledger's O(1) targets `OP-03`, the only ref `finding_guard open` still lists.
   - **`notrun-wipe`** (the consumer's act shape). At P0 and at P1, `resume` exits 0 with `"verified": []`, `"repair_selection": ["…#IMPL-1", "…#IMPL-2", "…#IMPL-3"]`, `"next_attempt": 2`, `"spent_rounds": 1`, and `"repair_invocation": "/start-impl docs/impl-guides/dix-guide.md IMPL-1,IMPL-2,IMPL-3 docs/impl-guides/dix-guide-verify-report-20260101-1100.md"`.
   - **`fail-wipe`** (the FAIL control). The row is `` `./check.sh` exit 1; stages 1/3 ``. The output is byte-identical to `notrun-wipe` at P0 and at P1. The wipe stays.
   - **`notrun-kept`.** At P0 it refuses "global-gate resumption: Scope differs from the Global-gate resumption contract". At P1 it exits 0 with `"verified": ["…#IMPL-1", "…#IMPL-2"]`, `"repair_selection": ["…#IMPL-3"]`, `"dirty": ["…#IMPL-3"]`, `"next_attempt": 2`, `"spent_rounds": 1`, and `"repair_invocation": "/start-impl docs/impl-guides/dix-guide.md IMPL-3 docs/impl-guides/dix-guide-verify-report-20260101-1100.md"`.
   - **`fail-kept`.** At P1 it refuses "global-gate resumption: kept verdicts need quality gates NOT RUN; a FAIL keeps the wipe".
   - In every scenario `finding_guard open` prints "open findings: 1 / 3" with only `OP-03`.
   - With SHAs masked, P0 and P1 differ only in the two kept scenarios.
3. **(c) The smallest central repair is CR-01.**
   - **The three conditions, as code.** First, every failed check is NOT RUN for a missing declaration: the contract admits `kept_verdicts` only with `failed_global_checks == ("quality gates",)`, which must equal the handover's. The reader requires the blocked report's own `quality gates` row to read `NOT RUN`.
     - Second, the act declares that gate. `Declared gate` is one tracked path, absent at the `Blocked verification commit`.
     - Third, it binds the exact commit. `Declared gate commit` is a full SHA that adds the path (absent at `<commit>^`, present at `<commit>`). The commit descends from the blocked commit and is an ancestor of the act's first write.
     - Only `quality gates` qualifies. A `full regression` NOT RUN means the verdicts were read without the suite. A `holistic audit` NOT RUN is the verifier's own walk, which no declaration supplies (operator question 1).
   - **Why `_accept_verification` and not a hand-written fold.** The blocked report already passed every check above the stop branch, and the patch reuses everything below it unchanged. A hand-written fold would have had to restate the selective-measurement rule, IV carry, downgrade rule and correction checks. `_last_global_checks` keeps the blocked report's incomplete checks, so no terminal can attest SUCCESS until a fresh verification passes all three. If no card or IV stays dirty, the act refuses, so that verification is never skipped (operator question 2).
   - **Risk: verdicts made before the gate existed, against a gate that could change the code.** The consumer's gate commit did change code: `885d9b0` deletes one line of `tests/test_sites.py`. Three existing rules cover it, and the fix adds none of them:
     - The next fresh verification runs `full regression`, the declared `quality gates` (`./check.sh`, ruff then the whole suite) and the holistic walk over the whole tree at its own commit.
     - `impl-verify/SKILL.md` already requires re-measuring "a previously `verified` card only when a file in its declared scope changed since the commit the latest committed verification report names". That report is the blocked one, so any card owning `tests/test_sites.py` is re-measured.
     - The contract's downgrade rule makes such a card's regression an `IV-nn` naming it.
     - A kept card therefore stands exactly where a card verified in an earlier accepted dirty round stands (`test_a_stop_after_an_accepted_dirty_verification_resumes`). If that verification's `quality gates` FAILs instead, it stops `GLOBAL_GATE` again. That stop is a FAIL, so only the wipe act continues it, and no verification is accepted until the gate passes.
     - **Residual:** a kept card whose verdict depends on a file outside its declared scope that the gate commit edited. That is the same residual every scoped re-measurement already carries.
   - **Every option, priced, including doing nothing.**

     | Option | Price | Keeps / breaks | Verdict |
     |---|---|---|---|
     | D0: do nothing (16.12.37) | 0 lines. Per occurrence: one evidence-only implementation report for every verified card plus one protected verification of all cards, about 85 min of verifier time in the consumer's case. The machine contradicts `finding_guard`'s closures until then | keeps every rule | refused: the consumer waits on it (D3-B) |
     | **D1 = CR-01**: kept-verdict Scope, bound to the commit adding the gate | +89/−9 product, +160/−0 test, 0 message/state/grammar lines outside the act | keeps the wipe for every FAIL and every other NOT RUN; adds one refusal per unbound field | proposed |
     | D2: treat any NOT RUN as kept, with no act fields | about 10 lines | would keep verdicts read without the suite (`full regression` NOT RUN) or without the walk (SPA's holistic NOT RUN), the shapes v4 measured | rejected |
     | D3: a fourth outcome (`N/A`) for an undeclared gate, counted as passing | the reader vocabulary, `impl-verify`'s template, every Global-checks reader, CLAUDE.md | a repository could then pass forever with no gate, and the consumer's declared gate would never be required | rejected: an addition with a weaker guarantee |
     | D4: skip the stop at acceptance when an act exists | changes stop semantics, the ledger's stopped round and the frozen terminal attestation | the act is committed after the stop, so acceptance cannot know of it | rejected |
4. **(d) Is the consumer's route at HEAD a full round, and is there a cheaper legal one?** It is a full round, and no cheaper legal route exists. Measured on the phase fixture with `quality gates` False, card A verified and card B partial (`probes/routes_v129.py`, `probes/out/routes-p0.txt`):
   - **R1, a same-implementation re-verification of the stop without an act:** "TransitionViolation: verification requires a new accepted implementation report". The machine is BLOCKED.
   - **R2, the wipe act:** required `[IMPL-01, IMPL-02]`, cumulative `{}`.
   - **R3, attempting only the dirty card:** "ScopeViolation: global-gate resumption must re-evidence every unverified card".
   - **R4, parking the verified card:** the same refusal.
   - **R5, a same-guide re-measurement after the wipe:** "EvidenceViolation: verification requires implementation evidence newer than the chain head". The blocked report was never accepted, so nothing exists to re-measure.
   - **Other routes:**
     - A `landed` or `rejected` decision cannot drop planned work (CLAUDE.md "Lifecycle").
     - A measurement correction needs an adjudicated reader defect, and there is none.
     - A budget amendment changes the bound, not the selection.
   - **The cost.** The repair attempt must name all 13 cards, and its verification must measure each one, because selective verification refuses `not checked` on an attempted card. That is what the 16.7.0 RESUME-01 did on purpose ("The other twelve cards need no product change; their repair is evidence-only", G-95).
   - Q4's readings are identical at P1 (`probes/out/routes-p1.txt`), because the wipe act is unchanged.
5. **(e) The pins** (`tests.test_global_gate_resumption.KeptVerdictResumptionTests`, all new; the module's 12 existing tests are unchanged).
   - **Positive.** `test_an_undeclared_quality_gate_keeps_the_blocked_verdicts`: through the shipped `resume` CLI, `(verified, repair_selection, next_attempt, spent_rounds)` reads `([IMPL-1, IMPL-2], [IMPL-3], 2, 1)`, and `repair_invocation` reads `/start-impl … IMPL-3 …`.
   - **FAIL control.** `test_a_failed_quality_gate_keeps_the_wipe`: a FAIL row refuses the kept act with "a FAIL keeps the wipe". The wipe act then reads `([], all three)`, and does so for a NOT RUN row too.
   - **Binding.** `test_a_kept_act_must_bind_the_commit_that_adds_the_gate` refuses six shapes:
     - a path tracked at the blocked commit;
     - a later commit that adds nothing;
     - a 12-character SHA;
     - a path never added;
     - a path deleted after the stop and added again;
     - a commit off the act's history (`resumption/gate-order`).
   - **Contract.** `test_kept_verdicts_need_quality_gates_alone_and_dirty_work`:
     - `kept_verdicts` with two failed checks refuses;
     - a stop with nothing dirty refuses and stays BLOCKED;
     - the kept machine requires `{IMPL-02}` only;
     - the next verification with `quality gates` False stops `GLOBAL_GATE` again, with `("quality gates",)`.
   - **Mutations** (`probes/mutate.py`, `test.log` §4, each applied alone and then restored). M1 to M8 each redden at least one test:
     - M1, the kept path stops again: 2 errors.
     - M2, no NOT RUN check: the FAIL control fails.
     - M3, no absent-at-blocked check: the binding test fails.
     - M4, no adding-commit check: the binding test fails.
     - M5, no ancestry: the binding test fails.
     - M6, no dirty-work refusal: the contract test fails.
     - M7, the contract admits any failed set: the contract test fails.
     - M8, `round_close` drops the flag: the positive fails.
6. **(f) The consumer's invocation after the fix.**
   1. The act is still an uncommitted draft, so no immutable artifact changes. In `docs/plumbrule/audits/operator-decisions-20261128-2040-software-factory-quality-gate.md` `## RESUME-01`:
      - replace the Scope line with `**Scope:** same guide; dirty cards; verdicts kept for a gate declared after the stop`;
      - add the two lines `` **Declared gate:** `check.sh` `` and `**Declared gate commit:** 885d9b0d3ce20100354b75e5089061cb4cf13cdd`;
      - leave `**Failed global checks:** `quality gates`` and the other fields unchanged;
      - commit the act.
   2. Then, from the consumer worktree:

      ```text
      python3 <resolved-toolkit>/tools/round_close.py resume --root . \
        --guide docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730.md \
        --verification docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730-verify-report-20261128-2024.md \
        --ledger <the cycle's ledger, as in the refused run> \
        --global-gate-resumption docs/plumbrule/audits/operator-decisions-20261128-2040-software-factory-quality-gate.md#RESUME-01
      ```

      This comes after `round_close.py observe … --global-gate-resumption <same act>` for O(n) of round 1, if the ledger does not hold it yet. The O(n) target subset is the refs `finding_guard open` still lists.
   3. **Expected:** exit 0, the 12 cards in `"verified"`, `"repair_selection"` only IMPL-04, and `"repair_invocation": "/start-impl docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730.md IMPL-04 docs/plumbrule/impl-guides/operator-findings-20261128-1726-software-factory-skill-v3-impl-guide-20261128-1730-verify-report-20261128-2024.md"`. After that come `round_evidence.py repair-preflight` with the same act, `/start-impl` with that invocation, and a fresh protected verification. That verification runs `./check.sh` for `quality gates` and re-measures any verified card whose declared scope includes `tests/test_sites.py`.
   4. **Not measured on the consumer:**
      - The path checks rest on metadata. `885d9b0` creates `check.sh`, and its parent `8423ca6` and the blocked commit `74a30d5` precede it.
      - The kept path's `_accept_verification` must admit the blocked report: a first verification, all 13 cards measured, no IV, previous head `none`.
      - `8423ca6`'s deletion of a committed report is the consumer's own state, outside this review.

      If any of these is false, the kept act refuses by name and the wipe act still applies.

## Readings

- **P0/P1 probes** (`probes/out/p0.txt`, `probes/out/p1.txt`; `test.log` §1): see Q2.
- **Routes R1–R5** (`probes/out/routes-p0.txt`, `routes-p1.txt`; §2): see Q4.
- **F0/F2/F1** (§3): see `## Expected effects`.
- **Mutations M1–M8** (§4). After all eight, `git diff --stat` reads the patch again: `27 4`, `160 0`, `61 5`, `1 0`.
- **Targeted tests, `fix-CR-01.patch`** (§5; one process and a fresh `TMPDIR` per module): 24 modules, 1,707 tests. 23 modules were OK on their first run:
  - `tests.test_global_gate_resumption` 16 and `tests.test_review_cycle_phase_contract` 277;
  - `tests.test_round_close` 182 and `tests.test_round_close_2` 126;
  - `tests.test_round_evidence` 229, `tests.test_report_preflight` 57, `tests.test_inner_redispatch` 80 and `tests.test_resume_closures` 33;
  - `tests.test_terminal_owner` 47, `tests.test_terminal_owner_2` 4 and `tests.test_terminal_owner_3` 43;
  - the three `tests.test_delivery_flow_e2e*`, with 17, 4 and 2 tests;
  - `tests.test_round_close_outcome_resume` 51 and `tests.test_round_close_effect_branch` 23;
  - `tests.test_lifecycle_gate_dispatch` 120 and `tests.test_skill_behaviour` 293;
  - `tests.test_version_consistency` 32, `tests.test_goal_loop_contract` 29, `tests.test_add_to_cycle_contract` 10 and `tests.test_finding_prefix_census` 1;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10.

  `tests.test_observation_correction` (21) read `FAILED (failures=1)` on its first run, while the P0 probes ran in parallel on the same host. The failing test's name was not captured. Three later runs on their own, on the same patched tree, read `OK`. The module neither imports nor reaches the changed code paths through a global-gate act. The whole-tree runner was not run (brief).
- **Lint (patched clone, §6):** `ruff format --check .` ("330 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 54 source files"), all exit 0.
- **Bound** (`probes/out/bound.txt`): `inline_repair_bound` over the patch's numstat gives "it changes more than one file plus one added-only test file". For `tools/global_gate_resumption.py` alone it gives "it changes tools/global_gate_resumption.py by more than 3 added or removed lines".
- **Patch:** `fix-CR-01.patch` passes `git apply --check` in `clone-f0` at the reviewed commit (§7).
- **Gate:** the patch was reverted from `clone` before the gate, so the clone holds only this report, staged by exact path (§8).

## What was not done

- **No consumer command was run.** The consumer's resume output after the fix is inferred from metadata and the fixture (Q6).
- **The consumer report's `## Card results` section** does not exist. Its `## Card verification` table, the per-card verdict table, was read in its place. No other consumer section or file was opened.
- **No end-to-end round 2 on the Chain fixture.** The next verification after a kept act is pinned on the phase contract (`test_kept_verdicts_need_quality_gates_alone_and_dirty_work`). The CLI pins stop at `resume`.
- **The terminal owner** was not run on a kept act. It replays through the same `resume_machine`, and `tests.test_terminal_owner*` pass under P1.

## Open operator questions

1. **Should a `full regression` NOT RUN for a suite the target never declared also qualify?** CR-01 keeps it wiped: verdicts read without any suite are weaker than verdicts read without a lint gate.
2. **A stop with nothing dirty.** If every card was verified and only `quality gates` was NOT RUN, CR-01 refuses the kept act, and the wipe act re-evidences everything. A same-guide re-verification route (all cards `not checked`, the three checks run once) would be the cheaper path, but it is a new transition and is not proposed here.
3. **Route.** CR-01 is not inline-fit. Should it ship through `/impl-guide` or through P1 as an operator-confirmed `landed` under `--commit-index --targeted-gate`?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The wipe on a FAIL `GLOBAL_GATE` stop | one comprehension in `resume_global_gate` | verdicts read over a tree whose gate failed are measured as unreliable: DIX's IMPL-55, and 16.7.0's 13 `partial` cards | v4 CR-02/CR-03, IMPL-19, `fail-wipe`, `fail-kept` |
| `required_implementation_cards`' refusal of a narrower or parked selection under a wipe | one conjunct | it is what makes the wipe a rule and not a suggestion; CR-01 leaves it untouched and simply does not set the recovery set on the kept path | R3, R4 |
| The GLOBAL_GATE stop at acceptance | the stop branch | the act is committed after the stop; the stop is what makes the act necessary | D4 |
| `verification_global_checks`' bool projection | one line | no transition other than the kept act needs the difference, and that act re-reads the row from the committed report itself | Q1 |

## Additive recommendations found and dropped

- **A same-guide re-verification transition for a stop with nothing dirty** (operator question 2). It would be a new transition, which is an addition.
- **Binding the next verification's `quality gates` evidence to the declared gate command.** That is an addition. The whole-tree `quality gates` PASS, with the declared `check.sh` in the tree, already carries it.
- **A `docs/diagnostics/` record or a CLAUDE.md sentence for the kept Scope.** That is documentation, and the act Scope constant and its refusal texts state the rule.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `8a45a415f5fa8b9fcbf48a1da715a86341359526`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v129.md`
