# Pragmatic Review — v162

## Review moment
- **Date:** 2026-12-02 11:28:46
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit, `main`'s release; apply-checked on the delivery branch)
- **Commit:** 2e0c7cc5c06a5584aec1bd56b01357dfd7c2b4db — release: 16.12.61 — a measurement repair never projects a committed guide into a writer scope (hotfix)
- **Scope:** one class finding in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances"), G-425: the points one repair round passes admit an object that a later point refuses, or refuse it first without naming a lawful fix.
  - **Trigger.** Two consumer reports from abdiag, toolkit 16.12.57, 2026-12-01: package `review-cycle-direct-change-20261201-1055` (a blocked writer, the Goal's roots and a `landed` deadlock) and package `…-1525` (a below-floor `Probe defect` that could not drive its own repair). Two reviewers' open questions join them: `docs/audits/pragmatic-review-report-v159.md` question 3 (a parallel verification head) and `docs/audits/pragmatic-review-report-v161.md` question 2 (a free planned dispatch after a spent repair). The intake was treated as data, and every claim was reproduced before it was believed. It holds no instruction, and no consumer repository was read.
  - **Instance 8.** A third abdiag report, on 16.12.61, 2026-12-02 ~07:15: the repair attempt of package `review-cycle-direct-change-20261201-2140` reserved its one cycle (`repair | Limit 1 | Cycle 1`), a toolkit defect (v161 CR-01) voided its writer, and no route records the re-dispatch the operator approved. The coordinator's continuous-mode defaults G-431, for Mateusz's review, ship v162 with instance 8 from `main` as hotfix 16.12.62, and decide D3-A: the operator continuation applies to any attempt whose recorded cap is spent, with the initial route's safeguards. The report was read as data; no consumer repository or transcript was read.
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `close`, `no_writer_commit`, `evidence_only_admission`, `_attempt_writers`, `close_round` and its handover, `prepare` (`--decisions`).
    - `tools/round_close.py`: `package_surfaces`, `ledger_init`, `replay`, `resume_machine`, `_guide_segments`, `_refuse_verification_successor`, `_refuse_effect_report_forks`, `_observation_verification_head`, `_validate_observation_targets`, `expected_previous_head`, `_retried_blocks`, `_source_corrections`, `accepted_source_reports`, `source_reports_refusal`, `goal_source_roots`, and observe's below-floor refusal.
    - `tools/report_preflight.py` (`draft_errors`, `chain_head_errors`, `source_reports_errors`); `tools/round_evidence.py` (`capture --unadmitted`, `repair-preflight`, `measurement-repair`); `tools/inner_redispatch.py` (`admit`, `amend`, `_amendments`, `_effective_limit_as_of`, `_pending_implementation`, `cycle_identity_error`, `replay_cycle_identities`); `tools/round_close.py` `_continued_initial_attempt`; `tools/round_evidence.py` `repair_dispatch_context`; `tools/lifecycle_gate_dispatch.py` (`--then-commit`); `tools/workflow_codex.py` (the no-delivery hint).
    - `references/finding_guard.py` (`_parse_decisions`, `analyze`, `_abandoned_findings`, `open_findings`, `card_evidence`); `references/review-cycle-phase-contract.py` (`begin_implementation_attempt`, the verification transition, `_below_floor_iv_refs`, `measurement_check_violation`).
    - Contracts: `references/review-lifecycle.md`, `references/measurement-corrections.md`, `references/prototype-delivery-phase-machine.md`, `references/execution-cost-controls.md`, `references/implementation-report-authorship.md`, `references/goal-loop.md`, `references/package-intake.md`, `references/finding-class.md`, `references/worker-execution-protocol.md`, `references/inline-repair.md`, `references/untrusted-content.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, CLAUDE.md, `pragmatic-review/SKILL.md`.
    - History: `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07`, `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01`, `docs/audits/pragmatic-review-report-v117.md` (CR-01), `-v152.md`, `-v154.md`, `-v159.md`, `-v161.md` (format), v6 (CR-03), v24 (CR-02), v51 (CR-02), v107, and the commits `4a80224b`, `a3f5eb3a`, `b609ed88`, `288cd96e`, `f4fab3d2`, `e6256d8b`, `26943a53`, `ceac0e43` and `2c22bf27`.
  - **Where readings ran.**
    - `…/c30-next-20261116/v162/base`: a clean shared clone at the reviewed commit. The reproduction (R1) and the invariant census (R6) ran there, the reproduction from a module copied in untracked.
    - `…/v162/clone`: v162's clone, where v162's own patch was written.
    - `…/v162/ctl`: a fresh clone at the reviewed commit with v162's patch applied from its file. v162's regression cells, targeted modules and lint ran there (R3, R5). `…/v162/rc` holds the reviewed commit plus only v162's tests (R4).
    - Instance 8 and every re-run: `…/v162x/clone` (the brief's clone: v162's patch applied from its file, then instance 8, where the combined `fix-CR-01.patch` was written), `…/v162x/base` (clean at the reviewed commit: R2 base), `…/v162x/ctl` (the combined patch applied from its file: R2 patched, R3, R5), `…/v162x/rc` (the reviewed commit, v162's patch and instance 8's tests only: R4), `…/v162x/sc` (R2's controls), `…/v162x/apply-1081` (R7) and `…/v162x/gclone` (R8).
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d`. Git was 2.54.0 (Apple Git-157), Python 3.14.10.
    - `claude`, `codex` and `tmux` shims that log and exit 97 were first on `PATH`; their log stayed empty, so no runtime and no tmux session was started. v162's readings are in `…/v162/probes/`; instance 8's readings and every re-run are in `…/v162x/test.log`, assembled from `…/v162x/probes/`.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.61

## Summary

**Seven repair-round objects, one defect shape, reproduced in both layouts (R1, R4).** For each object one point admits what a later point refuses, or the earliest point refuses with no lawful fix named. Each pair reads the object through a different predicate.
- **Writer adoption.** A blocked card writer's final close ends "re-plan the wave with the operator". Two routes close that round at 16.12.61 (R1), and the stop names neither.
- **Roots.** `ledger-init` refuses "package: ordered source roots differ from Goal" and names neither list. The Goal-side edit it invites is admitted, and resume's roots and `outcome_pending` then follow the shortened Goal.
- **Decision rows.** A `landed` row is admitted while its sole planning card is `partial`. Once that card verifies, the guard refuses the verification: "decision on … conflicts with …". The consumer's committed row and true verification deadlock.
- **Below-floor IVs.** `measurement-repair` admits a `💡 low` `Probe defect`, and `repair-preflight` refuses the repair it prescribes: "measurement correction requires the admitted IV for its exact card".
- **Verification heads.** A parallel verification of one attempt publishes, resume admits either head, and `repair-preflight` and `prepare` admit an attempt fed by it. Observe, progress and the next implementation report's preflight refuse the fork.
- **Dispatch identity.** `admit` reserves a free `planned | 0` after a spent `repair | 1` of the same wave and owner.
- **Operator continuation.** `amend` grants only the initial attempt, while `admit` applies a committed grant keyed by any (guide, feedback) pair. A repair attempt whose one cycle a toolkit refusal voided has no route at its cap (abdiag, 16.12.61).

- **CR-01 (❌ crit.): each object's one predicate, read at its earliest point.** Eight points read the predicate their later point reads, or name the fix where they keep refusing. Instances: 8.
- **What stays refused** is in `## Priced and kept`. It includes the no-writer-commit stop, the roots refusal, a `rejected` row on verified planning and observe's below-floor target-subset refusal.

**Lens note.** CR-01 subtracts a second predicate per object. Six points stop deciding their object by their own rule; the two refusals gain only the fix they omit. The patch adds no state, no flag and no registry: a repair attempt's grant is one more row of the ledger's existing `## Operator budget amendments` table. `references/review-lifecycle.md` stays byte-neutral (45,924 B): the new clause is paid for by tightening the abandonment paragraph's wording. `references/execution-cost-controls.md` grows 161 B (17,959 → 18,120 B). It is on no mandatory path (the CLAUDE.md one-liner prints `[]`), so no recorded context figure moves.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | First found by: consumer — abdiag<br>**Seven repair-round objects are admitted at one point and refused at a later one, or refused first with no lawful fix named. Each pair decides its object by a different predicate.**<br>• **Writer adoption** (abdiag): `tools/wave_driver.py:5598` `close_round`. A blocked card writer's final close says only "re-plan the wave with the operator", while two routes close that round.<br>• **Roots** (abdiag): `tools/round_close.py:2147` `package_surfaces`. "package: ordered source roots differ from Goal" names neither list, and the Goal-side edit it invites is admitted.<br>• **Decision rows** (abdiag): `references/finding_guard.py:3436` `analyze`. A `landed` row admitted while its sole planning card is `partial` conflicts once that card verifies.<br>• **Below-floor IVs** (abdiag): `references/review-cycle-phase-contract.py:5092` `begin_implementation_attempt` reads `open_target_ivs` only, while `measurement-repair` admits a below-floor `Probe defect`.<br>• **Verification heads** (v159 question 3): `tools/round_close.py:6814` `resume_machine` and `tools/report_preflight.py:2291` `draft_errors` admit a parallel verification that observe refuses.<br>• **Dispatch identity** (v161 question 2): `tools/inner_redispatch.py:1127` `admit`. Its planned branch reads planned rows only.<br>• **Operator continuation** (abdiag, 16.12.61): `tools/inner_redispatch.py:725` `amend` grants only `feedback: initial`, while `admit` applies a committed grant keyed by any (guide, feedback) pair. A spent repair attempt has no route.<br>Class: every point that decides one repair-round object reads that object's one predicate, and the earliest such point refuses naming the lawful fix; sweep: `python3 -c "import ast,pathlib as P;f=lambda p,n:next(x for x in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(x,ast.FunctionDef) and x.name==n);c=lambda x,m:any(isinstance(y,ast.Call) and getattr(y.func,'id',getattr(y.func,'attr',''))==m for y in ast.walk(x));s=lambda x,m:any(isinstance(y,ast.Constant) and isinstance(y.value,str) and m in y.value for y in ast.walk(x));[print(f'{p}:{f(p,n).lineno}') for p,n,t,m in (('tools/wave_driver.py','close_round',s,'capture --unadmitted'),('tools/round_close.py','package_surfaces',s,'facts root_sources'),('references/finding_guard.py','analyze',c,'_closed_by_verification'),('references/review-cycle-phase-contract.py','begin_implementation_attempt',c,'_admitted_iv_cards'),('tools/round_close.py','resume_machine',c,'_observation_verification_head'),('tools/report_preflight.py','draft_errors',c,'verification_fork_errors'),('tools/inner_redispatch.py','admit',c,'_repeated_batch'),('tools/inner_redispatch.py','amend',c,'_pending_attempt')) if not t(f(p,n),m)]"`; instances: 8 | **Paid now: three consumer rounds stopped.**<br>• abdiag's `…-1055` package holds a committed `landed` row and a true verification the guard refuses, with no lawful finish (instance 3, R1).<br>• Its `…-1525` package stalled until an operator `landed` row closed OP-09 (instance 4, R1).<br>• Both reproduce in both layouts with the consumer's own messages (R1).<br>• Its `…-2140` package's repair round stops at its spent cap: the operator approved one more dispatch for `IMPL-1`, and `amend` refuses to record it (instance 8, R4).<br>• A forked head admits a repair attempt, and a free dispatch skips the redispatch bound (R1).<br>**Size:** `fix-CR-01.patch` numstat: 17 files, +1,612/−114. Code: +303/−108 in 9 files. Tests: +1,309/−6 in 8. Instance 8's share is code +135/−67 (`tools/inner_redispatch.py` +124/−58, most of it `admit`'s feedback reading moved into `_attempt_feedback`) and tests +539/−4 | **Nothing a reader relies on.** What still holds:<br>• Every refusal named in `## Priced and kept` stays where it was.<br>• Five assertions move. The blocked handover note in `tests/test_wave_driver_2.py` names the routes. The observe fork message in `tests/test_round_close_2.py` now carries its tips and is read as a prefix. Two `tests/test_inner_redispatch.py` subtests read the refusals a foreign feedback and a non-integer `additional` now earn (`feedback is not committed`, `within 0 through 9`). The no-delivery hint in `tests/test_workflow_codex.py` drops "an initial attempt".<br>• The initial route keeps its refusals word for word: its observe-route and verification refusals are unchanged, and `tests.test_round_close_2`, which reads the initial continuation, is green (134 tests, R5).<br>• `references/review-lifecycle.md` is 45,924 B before and after; `tests.test_skill_behaviour` is green (293 tests, R5).<br>• `test_a_verified_card_anywhere_refuses_the_route` stays green, because the agreement is `landed`-only. | **For each refusal, kept:**<br>• The stop: `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07`, "round 3 cost about 1.5 h and $57.79 verifying a tree no writer had changed". The unadmitted route: v92, `a3f5eb3a`.<br>• The abandonment narrowing: `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01` (`b609ed88`).<br>• The below-floor hold: G-242, G-250 and v117 CR-01 (`f4fab3d2`). The admitted-IV check: `288cd96e`.<br>• The planned-after-repair exemption: `e6256d8b` (IMPL-19), for the initial attempt's spent-ledger check only.<br>• The observe tip: `26943a53`. The roots refusal: `ceac0e43`.<br>• The initial-only grant: `2c22bf27` (2026-10-01). v6 CR-03 kept the ledger's pending-implementation reading, and v24 CR-02 named its observe route. v51 CR-02 recorded that `amend` refuses every repair attempt and added no amendment kind; its `## Priced and kept` prices a refund and the Round-bound amendment, not a repair grant.<br>**For the admit-then-refuse pairs: none.** Searched `git log -S` on each refusal string and helper, CLAUDE.md, the contracts above and v117, v152, v154, v157, v159 and v161. No record weighs both orders of a pair. | **Read each object's one predicate at each of its points; name the fix where the earliest point refuses.**<br>• (1) `close_round`'s blocked note names the two routes: a re-dispatch at the next identity with `prepare --decisions` and the `--integration-path` adoption, or an approved unadmitted-writer act (`capture --unadmitted`, its collect flags, `close-round --writer --capture`).<br>• (2) `package_surfaces` names both lists and the side resume reads.<br>• (3) `analyze` and `open_findings` read one `_closed_by_verification`. A `landed` row on planning it closes conflicts with nothing, in either order; a `rejected` row still does. `review-lifecycle.md` says so in the same bytes.<br>• (4) `begin_implementation_attempt` reads `_admitted_iv_cards`, the cards of a target IV or of one held below the floor. The IV stays held below the floor.<br>• (5) `_observation_verification_head` takes `where` and a `draft` and names the tips. `resume_machine` and the verification draft's preflight (`verification_fork_errors`) read it.<br>• (6) `admit` reads `_repeated_batch` in both branches. A planned request after a repair of the same batch refuses, naming the next identity.<br>• (7) `amend` and `admit` read one `_attempt_feedback` and one `_pending_attempt`. Any attempt whose recorded cap is spent takes a grant keyed by its exact (guide, feedback) pair. A later attempt is pending while its admitted feedback has no verification successor and no committed implementation report names it; the initial one keeps its ledger reading. Every safeguard stays: one native message quoted and digested, a finite `additional`, an effective bound of at most 9, consecutive cycles, the prior-row count and digest, a commit before dispatch, and refusal of an unspent cap or a reused authorization. The no-delivery hint drops "an initial attempt", and `execution-cost-controls.md` says so.<br>**Pins:** `tests/test_admission_parity_e2e_4.py` (landed row, below-floor probe) and `tests/test_admission_parity_e2e_5.py` (blocked writer, roots, parallel verification, planned after repair) and `tests/test_admission_parity_e2e_6.py` (the operator-continued repair round), Legacy and New each: 14 cells. `tests.test_inner_redispatch.RepairAttemptGrantTests`: 3.<br>**Controls:** every cell fails without its fix (R4), and each of eight single-point mutations prints its point in the sweep (R2).<br>**Inline fit: no** (R7). Route: G-431 ships it from `main` as hotfix 16.12.62. It applies to `main`. At `1081a0d7` every file but `tests/test_consumer_chain_e2e.py` applies, and a three-way apply conflicts only there: that branch lacks `main`'s v161 entry, the hunk's context. v162's own patch fails there the same way (R7). |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v162.md#CR-01` | repair-round decision points that do not read their object's one predicate, or refuse without naming the fix | `python3 -c "import ast,pathlib as P;f=lambda p,n:next(x for x in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(x,ast.FunctionDef) and x.name==n);c=lambda x,m:any(isinstance(y,ast.Call) and getattr(y.func,'id',getattr(y.func,'attr',''))==m for y in ast.walk(x));s=lambda x,m:any(isinstance(y,ast.Constant) and isinstance(y.value,str) and m in y.value for y in ast.walk(x));[print(f'{p}:{f(p,n).lineno}') for p,n,t,m in (('tools/wave_driver.py','close_round',s,'capture --unadmitted'),('tools/round_close.py','package_surfaces',s,'facts root_sources'),('references/finding_guard.py','analyze',c,'_closed_by_verification'),('references/review-cycle-phase-contract.py','begin_implementation_attempt',c,'_admitted_iv_cards'),('tools/round_close.py','resume_machine',c,'_observation_verification_head'),('tools/report_preflight.py','draft_errors',c,'verification_fork_errors'),('tools/inner_redispatch.py','admit',c,'_repeated_batch'),('tools/inner_redispatch.py','amend',c,'_pending_attempt')) if not t(f(p,n),m)]"`, run from the repository root; proxy: an AST census of eight named functions (a call to each object's shared predicate, or a string constant naming the fix in the two refusals), which reads whether each point names its predicate and never what it admits; negative control: the patched tree with `amend`'s `_pending_attempt` call replaced by the initial-only ledger reading (R2 C8) → `tools/inner_redispatch.py:834`, and with the `_observation_verification_head` call removed from `resume_machine` (R2 C5) → `tools/round_close.py:6844` | 8 instances: `tools/wave_driver.py:5598`, `tools/round_close.py:2147`, `references/finding_guard.py:3436`, `references/review-cycle-phase-contract.py:5092`, `tools/round_close.py:6814`, `tools/report_preflight.py:2291`, `tools/inner_redispatch.py:1127`, `tools/inner_redispatch.py:725`; target: 0 |

## Questions answered

1. **(a) Reproduction, both layouts** (R1; `tests/test_v162_repro_e2e.py` copied untracked into `…/v162/base`, one class per process and a fresh `TMPDIR` each). Every cell builds the synthetic package of `DeliveryFlowFixture` with `TWO_CARD_PACKAGE` and runs round 1 to `verify dirty` with `IMPL-1` `partial` and `IMPL-2` `verified`, unless it says otherwise. Legacy and New print the same lines, with each layout's paths.
   - **Instance 1, blocked writer. Reproduces; the consumer's "no route" does not.**
     - `prepare` of the repair wave (`planned | 0`, `--cards IMPL-1`) exits 0. The writer returns blocked and commits nothing; the coordinator commits its patch to `scripts/report_html.py`, outside the card's Scope.
     - `close-round 1 … --final --integration-path scripts/report_html.py --integration-repair …` exits 3: "close:integrate: wave 1: blocked — no writer commit". The handover: "wave 1: blocked — no writer commit. The round ends here with no gate, report or verification; re-plan the wave with the operator."
     - **Route (ii) keeps the integration commit.** An approved act row with `Adopted paths`, then `capture --unadmitted` exits 0. `close-round --writer <commit> --capture <capture>` exits 1 at collect ("changed outside guide ownership: ['scripts/report_html.py']"). Adding the collect flags the capture prints exits 0, with `close`, `clone`, `target-gate` and `readings` ok.
     - **Route (i) re-dispatches.** `repair | 1` with `--decisions` naming the path exits 0. The writer edits it, and `close-round … --integration-path … --integration-repair …` exits 0.
   - **Instance 2, roots. Reproduces in part.** A Goal and first guide naming two roots, and facts naming one.
     - `ledger-init` exits 1: "round close blocked: package: ordered source roots differ from Goal".
     - After the coordinator's edit (Goal shortened to one root, digest re-bound), `ledger-init` exits 0.
     - Resume's accepted `Source reports` for the guide's reports is then `(('docs/audits/fixture-e2e-findings.md',),)`. A report copying the guide's two roots is refused, "resume: report Source reports differ from Goal roots". `outcome_pending`, which `resume_machine` builds from the Goal's roots, is that one root.
     - The 16.12.57 refusal at resume now fires at draft preflight (v159 CR-01, 16.12.58), naming the Goal's one root. A report author complies, so the second root's closing outcome is silently never owed.
   - **Instance 3, `landed` row. Reproduces, with the consumer's messages.**
     - Round 2 (repair of `IMPL-1`) closes `ok`. A `landed` row on `OP-01`, naming the integrated commit, passes the dispatcher's staged gate (exit 0, role `outcome-decision-merge`) while `IMPL-1` is `partial`.
     - `observe` O(2) at delivery round 2 exits 0; `resume` then refuses "resume: linked completed attempts do not cover ledger baseline + 1 through current cost".
     - The round-2 implementation report publishes and `launch-verify` is `ok`. The verification marking `IMPL-1` `verified` is refused: "report/gate: exit 1: ERROR: docs/audits/operator-decisions-20261130-1300.md: decision on docs/audits/fixture-e2e-findings.md#OP-01 conflicts with docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-1; a rejection closes only work no active guide plans". The working tree is clean, so nothing is left to correct.
   - **Instance 4, below-floor `Probe defect`. Reproduces.** Round 1 also emits `IV-01`, `Probe defect`, `💡 low`, with a valid `## Reader adjudications` row; resume holds it in `open_below_floor_ivs`.
     - The committed supplement passes `measurement-repair` (exit 0).
     - `repair-preflight --supplement` exits 1, with or without `--evidence-only`: "round evidence blocked: measurement correction requires the admitted IV for its exact card".
     - Without the supplement it exits 0, `launch_admitted: true`: the plain repair that keeps the defective reader.
     - `observe` O(2) naming the IV exits 1: "observe: a target subset cannot name an IV held below the package severity floor (medium): …#IV-01".
   - **Instance 5, parallel verification. Reproduces.**
     - A second verification of the round-1 attempt, previous head `none`, publishes (exit 0).
     - `resume` exits 0 with either head as `--verification` (`verify dirty`, the supplied head). `repair-preflight` from the parallel head exits 0, `launch_admitted: true`, and `prepare` fed by it exits 0.
     - `observe` O(2) exits 1: "observe/lineage: docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md has no unique committed verification-chain head". `progress`: "unavailable — the verification chain forks: …-0200.md, …-0300.md".
   - **Instance 6, planned after repair. Reproduces.**
     - `prepare` with `repair | 1` exits 0, then `planned | 0` for the same wave and owner exits 0 and reserves the row "verify-report-…-0200.md | 1 | 0 | planned | 1 | Agent 1".
     - A second `planned | 0` exits 2: "repeated planned work must be an explicit repair cycle, or a relaunch whose abandons names …-planned-after-repair if it never launched".
     - `resume` over the ledger exits 0: no later point refuses the free row.
   - **Instance 8, operator continuation. Reproduces** (R4, `tests/test_admission_parity_e2e_6.py`). Round 1 ends `verify dirty` and is observed (O(1), phase `verify`). `prepare` reserves `repair | 1` at that verification for `IMPL-1`, the writer's commit lands, and the round is reset to its reservation commit, as abdiag reset after v161's refusal.
     - `prepare` of `repair | 2` exits 2: "INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent; extra launch denied. …".
     - `inner_redispatch.py --amend-request` from the operator's typed Claude Code message exits 2: "INNER_REDISPATCH: operator recovery extends only a pending initial attempt". `amend` is byte-identical at the reviewed commit and under v162's patch (R4), so this is the reviewed commit's reading too.
     - No route remains. The cap contract hands a completed implementation to verification, and a voided writer leaves nothing to report. At 16.12.61 a free `planned | 0` of the same wave is still admitted (instance 6); 16.12.62 refuses it.

2. **(b) The grouping: one class, seven objects, eight points.**
   - The class rule asks for one invariant and one bounded sweep printing each instance. Both hold: every point that decides one repair-round object reads that object's one predicate, and the earliest such point refuses naming the lawful fix. So one finding carries it.
   - The finding names the first origin its report states (`references/finding-class.md`): consumer abdiag. Instances 5 and 6 were first found by review — v159 and review — v161, instance 8 by consumer — abdiag.
   - **Instances and count:**

     | Object | Earliest point | Later point | Point in class |
     |---|---|---|---|
     | writer adoption | `close_round` (stop, no route named) | collect admits both routes | `tools/wave_driver.py:5598` |
     | roots | `package_surfaces` (refusal, no list named) | resume reads the Goal's roots | `tools/round_close.py:2147` |
     | decision rows | the staged gate admits the `landed` row | `analyze` refuses the later verification | `references/finding_guard.py:3436` |
     | below-floor IVs | `measurement-repair` admits | `begin_implementation_attempt` refuses | `references/review-cycle-phase-contract.py:5092` |
     | verification heads | publication admits the fork | observe refuses it | `tools/report_preflight.py:2291` |
     | verification heads | resume admits the fork | observe refuses it | `tools/round_close.py:6814` |
     | dispatch identity | `admit`'s planned branch | its repair branch and the contract | `tools/inner_redispatch.py:1127` |
     | operator continuation | `amend` (grants only `initial`, no route named) | `admit` applies a grant keyed by any (guide, feedback) pair | `tools/inner_redispatch.py:725` |

     **Count: 8**, as the sweep prints at the reviewed commit (R2). Patched: 0.
   - The shared-mechanism rule (`references/worker-execution-protocol.md` Step 3) is met per object: each object gets one predicate read at its points. That is seven predicates, not one helper, and a card must say so.

3. **(c) The smallest fix, the tests and what stays refused** (R2–R5).
   - **The fix** is the subtraction in the Findings row. No refusal is weakened, except that a `landed` row and its planning's later verification now agree, and a spent repair attempt takes the grant an initial one could.
   - **The cells** drive each consumer's route in both layouts (R3):
     - Landed row: the round-2 verification marking `IMPL-1` `verified` publishes, O(2) commits, and resume reads `verify clean`, dirty `[]`, both cards verified.
     - Below-floor probe: `repair-preflight --supplement` exits 0 and the projected files are `['src/a.py', 'probes/op_01.py']`. The repair round closes, the verification records `IV-01` `checked`, and resume reads `verify clean` with `IV-01` still in `open_below_floor_ivs`.
     - Blocked writer: the stop exits 3 with the note naming both routes, and route (i) closes `ok`.
     - Roots: `ledger-init` refuses naming `facts root_sources ['…/fixture-e2e-findings.md'], Goal Source reports [both]`; with both roots in the facts it exits 0.
     - Parallel verification: publication refuses, and over a fork committed outside the route, resume refuses with observe's predicate, naming both tips.
     - Planned after repair: `planned | 0` exits 2, "…-repair-1 already dispatched wave 1 as repair | 1; the next is repair | 2", and the ledger is unchanged.
     - Operator continuation: `prepare` of `repair | 2` refuses at the spent cap. The grant from the operator's Claude Code message exits 0 (`effective_limit` 2, not reserved), and the dispatcher's `--execute --then-commit` commits the ledger alone. `prepare` of `repair | 2` with `--decisions` exits 0. A second grant from the same message refuses "operator authorization was already used", and `planned | 0` refuses naming `repair | 3`. The round closes `ok`, the verification marks `IMPL-1` `verified`, a grant after it refuses "supplied verification has a committed successor", and resume reads `verify clean`, dirty `[]`.
     - `RepairAttemptGrantTests` (3) pins the grant's row and the bound at 2, the initial attempt's untouched limit and each kept refusal: an unspent cap, another guide's verification, `report` provenance on a later attempt, a verification after the grant, and an implementation report of the attempt.
   - **Inline fit: no** (R7).
   - **What stays refused, and why,** is `## Priced and kept`.

4. **(d) Instance 4: the reporter's option (A), in its narrow form.**
   - The contracts decide it:
     - `references/measurement-corrections.md`: "When the current admitted independent verification emits a `Probe defect` IV for a dirty card, repair that reader on the same card and in the next ordinary delivery round. Do not wait for an IV replan or for a correction card that does not yet exist." No severity is named.
     - `references/prototype-delivery-phase-machine.md`: "the oracle, never the caller, derives the target IVs as all rows at or above the stored `SeverityFloor`, plus every IV naming a card the same verification downgrades. A below-floor IV remains visible as global legacy: it owes no replan or carry".
   - **(A), narrow, is taken.** The oracle derives the IV's authority for the dirty card it names, parallel to the downgrade rule, because only that IV carries the adjudication the card's repair needs. It admits the correction from the IV it holds below the floor and does not promote the IV: the floor still says what owes a carry or a replan.
     - Full promotion is not taken. v117 measured where a promoted low IV ends: "`/impl-guide … medium` cards nothing below the floor, so a replan could not card a promoted low IV", and `accept_target_iv_guide` refuses an uncarded IV.
   - **(B) is not taken.** The verifier rating a `Probe defect` at its source's severity moves the derivation into the caller's rating, which the contract forbids. No reader can check the rule, and the verification's own severity of the defect would be overwritten.
   - **(C) is not taken.** An operator act admitting the IV through observe is the promotion by a new row that v117 CR-01 refused. v117 declined `--promote-below-floor` because "it would only let an operator build the state no actor can discharge". The measurement-corrections route is an ordinary next round, not an operator gate.
   - **The result** (R3): the repair is admitted and closes. `IV-01` stays global legacy below the floor, so it does not block "floor met". The consumer's operator `landed` row on OP-09 would have been unnecessary.

5. **(e) Instance 8: a grant keyed by (guide, feedback), and abdiag's commands.**
   - **D3-A decides the scope.** The operator continuation applies to any attempt whose recorded cap is spent: the initial attempt, a repair attempt fed by its guide's verification head, or a replan's first pass. `admit` already read a grant by its (guide, feedback) pair (`_effective_limit_as_of`); only `amend` refused to write one.
   - **A later attempt's pendency is read from its committed reports.** The initial route still reads the ledger's latest row as this guide's `implement` observation (v6 CR-03, v24 CR-02). A repair attempt's ledger holds its round's verification observation instead, abdiag's O(1), so that reading would cost an observe commit and say nothing the reports do not. `_pending_attempt` reads what ends an attempt: a verification successor of its feedback, which `_attempt_feedback` already refuses as `admit` does, and an implementation report naming it (`Source:` the guide and that head). `amend` and `admit` read it, so a grant `amend` writes is one `admit` honours, and the grant ends where the attempt does.
   - **abdiag's commands, on 16.12.62,** from the consumer worktree at `d830104` (the wave base of `wave1-20261201-231743`, a clean tree), in the Claude Code session where Mateusz answered. Steps 3, 4 and 7 are the commands the cells run (R3); steps 1, 2 and 5 only read. `<…>` is a value only the consumer holds.

     ```bash
     T=<resolved-toolkit-16.12.62>
     G=docs/plumbrule/impl-guides/quick-fixes-impl-guide-20261201-2140.md
     VR=docs/plumbrule/impl-guides/quick-fixes-impl-guide-20261201-2140-verify-report-20261202-0014.md  # the ledger row's Feedback cell, verbatim
     L=<ledger>        # the record of wave1-20261201-231743's execution budget
     SUP=<supplement>  # the committed ...-measurement-repair-20261202-0035.md
     OWNER=<wave-1 owner of IMPL-1>  # e.g. "Agent 1", as the ledger row's Agents cell
     cat > "$TMPDIR/budget-r2.json" <<EOF
     {"record":"$L","feedback":"$VR","kind":"repair","cycle":2,"dispatch":"wave1-repair2-20261202"}
     EOF
     # 1. The cap is spent (dry run, reserves nothing): exit 2, "extra cycle 2 exceeds 1/1 spent".
     python3 "$T/tools/inner_redispatch.py" --root . --guide "$G" --wave 1 --agent "$OWNER" --request "$TMPDIR/budget-r2.json"
     # 2. Mateusz's answer in this session's transcript: take the uuid printed with {'kind': 'human'} and False.
     NATIVE=$(ls ~/.claude/projects/*/"$CLAUDE_CODE_SESSION_ID".jsonl)
     python3 -c 'import json,sys; [print(r.get("uuid"), r.get("origin"), "toolUseResult" in r) for r in map(json.loads, open(sys.argv[1], encoding="utf-8")) if r.get("type") == "user" and "od zapisanego patcha" in json.dumps(r, ensure_ascii=False)]' "$NATIVE"
     # 3. The grant: one more cycle for this exact (guide, feedback) pair; it stages the ledger.
     cat > "$TMPDIR/abdiag-grant.json" <<EOF
     {"record":"$L","feedback":"$VR","additional":1,"report":"none","native":"$NATIVE","message":"<uuid>"}
     EOF
     python3 "$T/tools/inner_redispatch.py" --root . --guide "$G" --amend-request "$TMPDIR/abdiag-grant.json"
     # 4. Commit the staged grant alone, through the dispatcher.
     printf 'docs: operator grant of one repair cycle for IMPL-1\n' > "$TMPDIR/grant-msg.txt"
     python3 "$T/tools/lifecycle_gate_dispatch.py" --root . --path "$L" --execute --then-commit --message-file "$TMPDIR/grant-msg.txt" --capture-base "$(git rev-parse HEAD)" --capture-output "$TMPDIR/grant-capture.json" --capture-owner orchestrator:budget-amendment
     # 5. A fresh attempt context at the grant's commit, over the saved context's cards.
     python3 "$T/tools/round_evidence.py" repair-preflight --root . --guide "$G" --verification "$VR" --ledger "$L" --supplement "$SUP" --cards IMPL-1,IMPL-7 > "$TMPDIR/rp.json"
     # 6. The saved-patch line, the writer's only decisions input.
     cat > "$TMPDIR/decisions.json" <<'EOF'
     {"IMPL-1": ["Operator (Mateusz, 2026-12-02): Tak, od zapisanego patcha (Recommended). Start from the saved code-only patch of writer c2df8c1 (tag abdiag-c2df8c1-writer-evidence), then finish IMPL-1; leave the guide unchanged."]}
     EOF
     # 7. Repair cycle 2 at a new dispatch identity and run id; add any --records-root or catalogue flag the earlier prepare took.
     python3 "$T/tools/wave_driver.py" prepare "$G" 1 "$(git rev-parse HEAD)" --root . --run-id wave1-repair2-20261202 --toolkit "$T" --execution-budget "$TMPDIR/budget-r2.json" --cards IMPL-1 --verification "$VR" --measurement-repairs "$SUP" --attempt-context "$TMPDIR/rp.json" --decisions "$TMPDIR/decisions.json"
     ```

   - **Where it can still stop.** Step 3 refuses a `tool_result` row, an option chosen in a question tool, with "amendment must quote one operator-typed message from this session". Mateusz then types the approval as a message in this session, and step 3 names that message's `uuid`. A transcript of an earlier session refuses as "belongs to another session". Step 7 refuses a feedback spelled unlike the ledger row ("extra passes must retain consecutive cycle identities"). Never take `planned | 0` for the wave: 16.12.62 refuses it, naming `repair | 2`.

## Readings

- **Base** (`…/v162/base`):
  - R1: the reproduction of instances 1 to 6, both layouts.
  - R6: the two rejected invariants (Goal roots against the first guide's Source; card sources against the Goal roots).
- **Sweep** (`…/v162x/base`, `…/v162x/ctl`, `…/v162x/sc`):
  - R2: the eight-point class sweep at base (8 lines) and patched (none), and eight single-point mutations of the patched tree, each printing only its own point.
- **Patched** (`…/v162/ctl` for v162's patch; `…/v162x/ctl` for the combined patch, applied from its file):
  - R3: the regression cells. v162's 12 at `…/v162/ctl`. At `…/v162x/ctl`: `tests.test_admission_parity_e2e_6` (2, OK) and `tests.test_admission_parity_e2e_5`'s 8 cells, one class per process (OK).
  - R5: the targeted modules and lint at `…/v162x/ctl`: `tests.test_inner_redispatch` (84), `tests.test_round_close` (188), `tests.test_round_close_2` (134), `tests.test_wave_driver` (181), `tests.test_skill_behaviour` (293), the no-delivery hint test, the cost-controls clause test, `tests.test_artifact_layout` (20), `tests.test_admission_parity_census` (3), the consumer-chain census classes (12 and 9) and `tests.test_layout_census` (7), all OK. `test_admission_parity_e2e_6` is outside `lifecycle_test_population`, so `tests/artifact_layout.py` owes it no placement. `ruff format --check`, `ruff check` and `mypy` are clean. v162's own R5 modules ran at `…/v162/ctl`.
- **Controls:**
  - R4: v162's cells at the reviewed commit (`…/v162/rc`). Instance 8's 3 unit tests and 2 cells at the reviewed commit plus v162's patch (`…/v162x/rc`), all failing at `amend` with "operator recovery extends only a pending initial attempt". `amend`, `_amendments`, `_effective_limit_as_of`, `_pending_implementation`, `cycle_identity_error` and `replay_cycle_identities` are byte-identical there and at the reviewed commit.
- **Apply:**
  - R7: the combined patch's apply checks at `2e0c7cc5` and `1081a0d7`, its numstat and the inline bound.
- **This report:**
  - R8: its staged gate, alone, in a clean clone at the reviewed commit (`…/v162x/gclone`).

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. `tests.test_terminal_bootstrap_sandbox` was not run: it starts the real `claude` CLI.
- **A `rejected` row admitted under abandonment whose card a later verification verifies still deadlocks.** `analyze` reads no order, and for `rejected` the order decides whether refusing the row or refusing the verification is right. That is open question 2.
- **Full promotion of a below-floor `Probe defect` (option (A) literal) was not driven to its replan.** Its dead end is v117's reading, not re-measured here.
- **The consumer's recovery was not derived.** Its repository was not read, and the brief asks no recovery.
- **The three chain-tip readers were not merged.** Observe, the implementation preflight and progress each compute the tip, and they agree on every fork case `test_two_verdict_bearing_heads_still_fork` pins.
- **At `1081a0d7` only the apply check ran** (R7). v162's claim that its patch applies there does not hold: `tests/test_consumer_chain_e2e.py` misses its context.
- **`tests.test_admission_parity_e2e_4` was not rerun on the combined patch** (blocker mode). Instance 8 changes no line it reaches except `admit`'s feedback reading, which the 84 unit tests and the 10 dispatching cells re-read (R3, R5).
- **The consumer's transcript was not read.** Whether Mateusz's answer is a typed message or an option chosen in a question tool is unknown here; the second is refused, and step 2 of (e) reads which it is.
- **A continuation of a failed repair report was not built.** A later attempt's grant ends at its implementation report, which is verified instead (`## Priced and kept`).

## Open operator questions

1. **Route.** The patch exceeds the inline bound (R7). G-431, a continuous-mode default for Mateusz's review, ships v162 with instance 8 from `main` as hotfix 16.12.62. Confirm it, or send the patch through the full route.
2. **A `rejected` row on planning that later verifies.** Under abandonment the row is admitted; a later verification of its card is refused, and both are immutable. Should a later verification of rejected work be refused at publication, as now (the row stays the authority), or admitted beside the row, as a `landed` row now is?
3. **abdiag's committed state.** Its round-2 verification marking `IMPL-6` `verified` can be committed after this fix (instance 3, R3). Should the consumer publish it, or leave the cycle closed by its `landed` rows?
4. **An option chosen in a question tool.** Should `amend` admit the `tool_result` the harness writes for the session's own question tool, quoting the chosen option? Today every tool result is refused, so an approval given by choosing an option must be typed again.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| the no-writer-commit stop (`no_writer_commit`, `close`) | one blocked final close | a round verifying a tree no writer changed cost 1.5 h and $57.79 (`…-0618-delivery-overhead-cuts.md#OP-07`); an integration commit standing in for a card writer needs the operator's unadmitted act (v92) | R1, R3 |
| `ledger-init`'s roots refusal | one refusal per mismatched package | resume reads the roots and `outcome_pending` from the Goal, so a mismatch cannot reach a ledger | R1, R3 |
| a decision on live planning (neither abandoned nor closed by verification) | one refused row | "A rejection closes only work no active guide plans" (`references/review-lifecycle.md`) | `tests.test_finding_guard_2` (R5) |
| a `rejected` row on planning a verification closed | one refused row | it records the opposite of what the verification proves; the order question is open question 2 | `test_a_verified_card_anywhere_refuses_the_route` (R5) |
| observe's refusal of a below-floor IV in a new target subset | one refused row | v117 CR-01: a promoted low IV reaches no replan; the repair is admitted without promotion | R1, R3 |
| the fork refusals of observe, progress and the implementation preflight | three tip computations | they agree on every pinned fork shape; merging them is a refactor with no measured failure | `tests.test_round_close_2` (R5) |
| a planned relaunch through `abandons` | one free relaunch of a never-launched planned reservation | `#### Planned reservation relaunch` | `tests.test_inner_redispatch` (R5) |
| `replay_cycle_identities` | unchanged | refusing a planned-after-repair row on replay would refuse committed ledgers | R1 |
| the initial attempt's pending reading (the ledger's latest row is its `implement` observation) | one observe commit before an initial grant | v6 CR-03 kept it and v24 CR-02 named its route; `_continued_initial_attempt` reads it at the grant's first commit | `test_amend_refusal_names_the_observe_route_and_accepts_implement` (R5) |
| a later attempt's grant ending at its implementation report | one verification before the next dispatch | only the initial continuation may supersede a report (`references/report-draft-preflight.md`); a later attempt's report is verified, and that verification feeds the next attempt under a fresh limit | `test_an_implementation_report_ends_a_repair_attempts_grant` (R5) |
| `amend` refusing a tool result as the quoted message | one re-typed approval | "Harness/meta rows, sidechains, tool results … are refused" (`references/execution-cost-controls.md`); open question 4 | `test_claude_code_amendment_quotes_only_an_operator_typed_message` (R5) |

## Additive recommendations found and dropped

- **An integration-owner adoption that lifts the no-writer-commit stop.** It would bypass the unadmitted-writer act's operator gate.
- **`ledger-init` comparing the Goal with its first guide's `**Source:**`.** 7 of 64 committed Goals differ from it, 4 with both fields present (R6).
- **`ledger-init` refusing a card source outside the Goal roots.** 3 of 59 committed packages card recurrences from other reports (R6).
- **Refusing the `landed` row at decision time while a card plans the finding** (the consumer's suggestion). It needs the cycle ledger inside `finding_guard`, a second state reader, and the re-measurement route could still verify the card later.
- **A planned-after-repair check in `replay_cycle_identities`.** It would refuse committed ledgers.
- **An `implement` observation before a repair grant.** It is the initial route's reading. A repair attempt's ledger already holds its round's verification observation, and the committed reports decide what that row would.
- **A refund of the voided cycle.** "Aborted reservations stay spent" (v51); the operator's grant is the explicit extension instead.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `2e0c7cc5c06a5584aec1bd56b01357dfd7c2b4db`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v162.md`
