# Pragmatic Review — v154

## Review moment
- **Date:** 2026-11-30 22:22:36
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit)
- **Commit:** c06fe1cff3e6f9b30935bf97ee7e26090ec0eb45 — docs: record O(6) of the consumer-chain cycle after the EFF-01 closing outcome (residual EFF-01 entered)
- **Scope:** one operator-requested class sweep (G-413) in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances").
  - **Invariant under review.** Every admission point that decides whether a lifecycle step may start, or whether its artifact may be committed, accepts exactly what the phase oracle (`references/review-cycle-phase-contract.py`, reached through `round_close.py` `resume_machine`) accepts for that step. It must call the oracle, or one predicate the oracle also calls, and never re-derive the judgment. A point that runs a strictly narrower local check and also consults the oracle is not an instance.
  - **Trigger.** Three consumer-reported defects of that shape, treated as data and reproduced before being believed: v138 (an evidence-only repair round in overlapping batches), v142 (`ledger-init`/`package-preflight` and the canonical refs) and v153 (a target-IV replan refused only at `observe`, fixed in `a040fbbe`). No consumer repository was read. Every reading ran on synthetic repositories built the way `DeliveryFlowFixture` builds one, in both artifact layouts.
  - **Toolkit text read:**
    - `tools/wave_driver.py` (`prepare`, `_initial_target_iv_feedback`, `close_round`, `_attempt_collections`, `launch_verify`, `launch_outcome`, `_validate_outcome_observation`), `tools/round_evidence.py` (`repair_dispatch_context`, `repair_feasibility`, `repair_preflight`, `writer_budget_scope`, `declare`, the `collect` and `plan-admission` branches of `main`), `tools/inner_redispatch.py` (`admit`, `eff_replan_feedback`, `requires_budget`, `cycle_ledgers`), `tools/codex_wave.py` (`prepare_wave`, `_repair_wave_guide`, `_require_reservation`).
    - `tools/round_close.py` (`resume_machine`, `prospective_replan_errors`, `_replan_predecessor`, `_validate_observation_targets`, `_outcome_accounting`, `ledger_init`, `report`, `correct_head`, `correct_supplement`, `replay`, the `main` dispatch), `tools/report_preflight.py` (`draft_errors`, `chain_head_errors`, `verifier_readiness_errors`), `tools/observation_correction.py`, `tools/outcome_measurement_recovery.py`, `tools/terminal_owner.py` (their `resume_machine` calls).
    - `references/review-cycle-phase-contract.py` (`begin_implementation_attempt`, `required_implementation_cards`, `select_repair_cards`, `accept_effect_guide`, `EffectReplanEvidence`, `enter_outcome`).
    - `start-impl/SKILL.md`, `references/continuous-mode.md`, `references/execution-cost-controls.md`, `references/package-intake.md`, `outcome-review/SKILL.md`, `CLAUDE.md` (read from disk at the commit), `references/finding-class.md`, `references/inline-repair.md`, `references/untrusted-content.md`.
    - `docs/audits/pragmatic-review-report-v102.md` (CR-01), `-v138.md`, `-v142.md`, `-v150.md` (format), `-v153.md`, and `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md` (OP-01).
    - Tests: `tests/test_delivery_flow_e2e.py` (`DeliveryFlowFixture`), `tests/test_replan_admission_e2e*.py`, `tests/test_consumer_chain_e2e*.py`, `tests/test_round_close_effect_branch.py`.
  - **Where readings ran.**
    - `…/c30-next-20261116/v154/clone`: the shared clone the brief names, detached at the reviewed commit.
      - R1a–R1d ran there while it was still unmodified, with only the reproduction module untracked (`repro/test_admission_parity_repro.py`).
      - It was then patched in its working tree. Every patched reading, the revert controls and this report's staged gate ran there.
    - `…/c30-next-20261116/v154/base`: a second shared clone detached at the reviewed commit, with only that module untracked. R1e and R1f.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d` under the system per-user temp directory. One test module per process. Git 2.54.0 (Apple Git-157), Python 3.14.10. No real `claude` or `codex` was started. The readings are in `test.log` (R1–R9).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.54

## Summary

**The oracle is right at every point that asks it. Six admission sites did not ask it.** The sweep classified 50 entry points of eight CLI tools (question a): 13 read the oracle or a predicate it shares, 9 inherit an admitted dispatch's verdict through its run records, and 21 admit no lifecycle step. Six sites re-derive the judgment, and each has a reproduced counterexample (question b):

- **I1a, a repair dispatch's card set:** `round_evidence.repair_dispatch_context`. With no attempt context it checks only that the requested cards exist. A repair of a verified card was prepared and reserved; the oracle selects only dirty cards (R1f).
- **I1b, a repair attempt's whole card set:** `wave_driver.close_round --final` closed an attempt without reading the oracle. A repair holding one of two dirty cards ran prepare, every close, the report, `launch-verify` and the verification's publication; `observe` then refused it: "implementation attempt must equal the repair selection" (R1a).
- **I2 and I3, an EFF replan's first dispatch:** `wave_driver.prepare` and `codex_wave.prepare_wave`. They admit only the EFF first pass that never reads the oracle. `eff_replan_feedback` accepts any subset of the outcome's EFF refs; `accept_effect_guide` requires "every queued EFF ref". The route `references/continuous-mode.md` documents (the closing report as `--verification`, `repair-preflight`'s JSON as the attempt context) is refused (R1b, R1c).
- **I4, the outcome launch:** `wave_driver.launch_outcome` cannot tell whether it launches a closing or a scoped outcome, and it judges with a rule of its own either way:
  - **Without `--ledger`**, as every chain-matrix cell launches, it wrote a protected outcome owner's launch on a verify-dirty chain. The oracle refuses the closing outcome that owner produces (R1e).
  - **With `--ledger`**, it refuses the lawful scoped launch that `tests.test_consumer_chain_e2e_6` drives on such a chain (R6: the run of the withdrawn second draft, in `test.log`).
- **I5, the staged EFF guide gate:** `round_close.prospective_replan_errors` returns `[]` for an EFF guide. A guide carding one of two EFF refs was committed, and its outcome may start no other guide: the corrected guide is refused as a fork (R1d).

**CR-01 (❌ crit.)** subtracts the second rule at four of the six sites by asking the oracle.
- **What it reads.** The oracle's own admission, `repair_preflight` (`resume_machine` plus `begin_implementation_attempt`), where the whole attempt is known: at the final close, or at dispatch through the attempt context. Elsewhere it reads `resume_machine` plus `required_implementation_cards`.
- **The cost.** A context-free repair now stops at its final close, after its writers but before any gate, report or verifier. The attempt-context route stops it at dispatch.
- **What stays.** Two sites are exceptions:
  - **I4** needs the outcome's mode, which the launch does not take (operator question 2).
  - **I5** needs the outcome accounting the oracle replays, an invocation input that no commit-time point holds (operator question 1).
- **What is not added:** a second state store or a cached verdict.

**Breakage is clean** on the touched modules and the e2e matrix (R5, R6). The patch changes two behaviours:
- an EFF first pass needs `--attempt-context`, which `references/continuous-mode.md` already prescribes;
- a context-free repair whose card set the oracle refuses stops at its final close.

**Lens note.** The patch adds oracle calls, which is the brief's direction. It subtracts the second admission rule that four sites kept beside the oracle.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | The admission points that re-derive the phase oracle's judgment of a delivery attempt, a closing-outcome launch or an EFF guide.<br>• **I1a** `tools/round_evidence.py:3054` `repair_dispatch_context`: with no attempt context it returns `repair_feasibility` (line 3148), whose `exact_selection` (2702) checks only that cards exist and are unique. It is the dispatch context of `wave_driver.prepare`, `codex_wave.prepare_wave`, `declare`, `collect` and `plan-admission`.<br>• **I1b** `tools/wave_driver.py:5507` `close_round`: a final close computes the attempt's cards (`_combined_round_cards`) and never reads the oracle.<br>• **I2** `tools/wave_driver.py:1447` `prepare` and **I3** `tools/codex_wave.py:427` `prepare_wave`: an EFF replan's first pass is admitted only through `writer_budget_scope`'s `eff_first_pass` (`round_evidence.py:3743`) and `admit`'s `eff_replan_feedback` (`inner_redispatch.py:1133`), which require only that every card source is an EFF of the Source outcome. v153's oracle reading in `admit` (1237) covers target-IV replans only.<br>• **I4** `tools/wave_driver.py:7748` `launch_outcome` validates the latest observation only `if inputs.ledger is not None` (8061); otherwise the step reads "skipped — standalone guide", for a cycle guide too.<br>• **I5** `tools/round_close.py:6118` `prospective_replan_errors`: `if predecessor is None or predecessor[3] is not None: return []` (6134), so the staged guide gate never reads an EFF guide.<br>Class: every admission point that decides whether a delivery attempt, a closing-outcome launch or a replan guide's commit may proceed accepts only what the phase oracle accepts for that step, by calling it; sweep: `python3 -c "import ast,pathlib as P;u=ast.unparse;f=lambda p,n:next(x for x in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(x,ast.FunctionDef) and x.name==n);[print(f'{p}:{f(p,n).lineno}') for p,n,k in (('tools/round_evidence.py','repair_dispatch_context','_oracle_ledger'),('tools/wave_driver.py','prepare','effect_first_pass_admission'),('tools/codex_wave.py','prepare_wave','effect_first_pass_admission'),('tools/wave_driver.py','close_round','oracle_attempt_errors'),('tools/wave_driver.py','launch_outcome','_oracle_ledger')) if k not in u(f(p,n))];d=f('tools/round_close.py','prospective_replan_errors');'predecessor[3] is not None' in u(d) and print(f'tools/round_close.py:{d.lineno}')"`; instances: 6 | **Paid by a consumer before the refusal (R1).** Every shape is reproduced in both layouts, except the documented EFF route and the stuck branch, which are reproduced in the legacy layout.<br>• **I1a:** a reserved repair dispatch of a card the oracle would not select.<br>• **I1b:** a full delivery round plus a protected verification; `observe` and `resume` then refuse.<br>• **I2/I3:** an EFF guide's round, reserved from a first pass the oracle refuses. No oracle-admitted dispatch route exists.<br>• **I4:** a protected outcome owner launched on a verify-dirty chain; `observe` then refuses its closing outcome ("ordinary report has no admitted outcome queue"). With `--ledger`, a lawful scoped launch is refused instead.<br>• **I5:** a committed EFF guide the oracle refuses, which blocks every later guide from its outcome ("starts more than one guide"); recovery is G-274's operator route.<br>**Fix cost:** one `resume_machine` replay per context-free dispatch, and one more at its final close. The attempt-context route already pays this replay; v102 measured it at 31.8 s on a 498-artifact consumer. **Size:** `tools/round_evidence.py` +192/−0, `tools/wave_driver.py` +30/−0, `tools/codex_wave.py` +10/−0 | **Nothing lawful.** The oracle, its transitions and every `resume` path are unchanged.<br>• Every attempt the oracle admits still runs. That includes v151's per-wave context-free replan dispatch (`tests.test_delivery_flow_e2e_5`), the matrix's single-card repairs and the attempt-context route (R6).<br>• An EFF first pass needs `--attempt-context`, which `references/continuous-mode.md` already prescribes: "Pass the same ordered outcomes and cumulative accounting to `round_evidence.py repair-preflight` … The attempt context retains these inputs and dispatch reconstructs them again."<br>• OP-01 of `…-20261006-1817-eff-replan-dispatch-budget.md` keeps its outcome: the pass is fed by its outcome report, `--verification` stays optional and every listed refusal stays.<br>• A standalone guide or Goal keeps no cycle ledger (`ledger-init` refuses one), so no oracle reads it and these points behave as before.<br>• v153's test expectation names the new prefix: prepare now reads the oracle before `admit` does | **For:**<br>• v102 CR-01's Location named I1: "`tools/wave_driver.py` `prepare` admits a first pass without it (`repair_dispatch_context` with no attempt context reaches `repair_feasibility`, not the contract)".<br>• `start-impl/SKILL.md`: "Run `repair-preflight` before workers". No executable point enforced that instruction.<br>• `references/continuous-mode.md`: "To continue a queued EFF, the new guide's single `**Source:**` names its exact emitting outcome report and its cards cover that batch's EFF refs."<br>**Against:** OP-01 (2026-10-06) added `eff_replan_feedback` to admit the EFF first pass "without a `--verification`". Its execution preview put "the phase machine" out of scope, so the predicate replaced no oracle reading.<br>Searched `git log -S` for `def repair_dispatch_context` (`5dba83c3`), `if inputs.ledger is not None` (`036d3ce4`, whose skip reads "standalone guide") and `predecessor[3] is not None:` (`173c9e36`, v102's route, target-IV only). No measured failure argues for keeping any second rule | **Subtract the second admission rule at four sites by asking the oracle.**<br>• **(1)** Without a context, `repair_dispatch_context` replays `resume_machine` from the guide's one live cycle ledger (`_oracle_ledger`). It refuses a stop, the bound, a refused replay, or a card outside `required_implementation_cards`. When the replay refuses only because the caller's explicit inputs are missing (a committed outcome report, entering-ref accounting), it abstains: only the attempt context carries those inputs.<br>• **(2)** `close_round --final` of a context-free repair or replan attempt refuses with `repair_preflight`'s reason (`oracle_attempt_errors`) before any step.<br>• **(3)** `effect_first_pass_admission`, called by `prepare` and `prepare_wave`, requires an EFF first pass's attempt context. It accepts the closing report as `--verification` and revalidates the context through `repair_dispatch_context`. The pass then launches fed by its outcome report, as before.<br>• **(4)** I4 and I5 stay as exceptions, each pending an input it lacks (operator questions 1 and 2). A second draft let `launch_outcome` find the ledger itself; it refused `tests.test_consumer_chain_e2e_6`'s lawful scoped launch and was withdrawn.<br>**Tests:** `tests/test_admission_parity_e2e.py` (I1b), `_e2e_2.py` (I2) and `_e2e_3.py` (I1a). Each holds a legacy and a layout-`new` cell that drives the point and the oracle on one input, with a positive control where the shape allows one. `tests/test_admission_parity_census.py` classifies every subcommand of eight admission tools, derived from their argparse trees.<br>Revert controls: R4. `fix-CR-01.patch` numstat: R8.<br>**Inline fit: no.** The patch changes three source files, changes two test files and adds four. The bound is one file within 3 added and 3 removed lines plus one added-only test file. P1 route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v154.md#CR-01` | admission sites that decide a delivery attempt, a closing-outcome launch or a replan guide's commit without the phase oracle | `python3 -c "import ast,pathlib as P;u=ast.unparse;f=lambda p,n:next(x for x in ast.walk(ast.parse(P.Path(p).read_text())) if isinstance(x,ast.FunctionDef) and x.name==n);[print(f'{p}:{f(p,n).lineno}') for p,n,k in (('tools/round_evidence.py','repair_dispatch_context','_oracle_ledger'),('tools/wave_driver.py','prepare','effect_first_pass_admission'),('tools/codex_wave.py','prepare_wave','effect_first_pass_admission'),('tools/wave_driver.py','close_round','oracle_attempt_errors'),('tools/wave_driver.py','launch_outcome','_oracle_ledger')) if k not in u(f(p,n))];d=f('tools/round_close.py','prospective_replan_errors');'predecessor[3] is not None' in u(d) and print(f'tools/round_close.py:{d.lineno}')"`, run from the repository root; proxy: substring tests over the unparsed source of six functions, five of which lack the name of the oracle reading the fix adds, and one that keeps the EFF skip; negative control: the patched tree (`fix-CR-01.patch` applied) → `tools/wave_driver.py:7778` and `tools/round_close.py:6118`, the two exceptions (R2) | 6 instances: `tools/round_evidence.py:3054`, `tools/wave_driver.py:1447`, `tools/codex_wave.py:427`, `tools/wave_driver.py:5507`, `tools/wave_driver.py:7748`, `tools/round_close.py:6118`; target: 2 exceptions: `tools/wave_driver.py:7748` (a launch cannot know whether its outcome is closing or scoped; operator question 2), `tools/round_close.py:6118` (an EFF guide's staged gate holds no outcome accounting for the oracle to replay; operator question 1) |

## Questions answered

1. **(a) The admission points.** R3 reads them from `tests/test_admission_parity_census.py`, which derives them from the eight tools' argparse trees. There are 50 entry points.

   | Class | Count | Entry points |
   |---|---|---|
   | oracle: calls `resume_machine`, a phase-contract transition, or a predicate the oracle reads | 13 | `round_close`: `observe`, `resume`, `correct-observation`, `terminal`, `ledger-init` (`observe`, `replay`), `package-preflight` (`begin_implementation_attempt`, `replay`), `replay`, `correct-head` (`expected_previous_head`, which resume reads), `correct-supplement` (`measurement_supplement_correction`). `round_evidence`: `repair-preflight`, `measurement-repair` (`repair_measurement_corrections`). `outcome_measurement_recovery`: the bare invocation and `prepare` |
   | parity: re-derived at the reviewed commit, now pinned by parity cells | 5 | `wave_driver prepare` (I1a, I2), `codex_wave` launch (I1a, I3), `wave_driver close-round` (I1b), `round_evidence declare` and `plan-admission` (both read I1a's dispatch context) |
   | exception | 2 | `wave_driver launch-outcome` (I4); `lifecycle_gate_dispatch` for an EFF guide (I5) |
   | inherits an admitted dispatch's verdict | 9 | `wave_driver` `close`, `launch-verify`; `codex_wave close`; `round_close` `integrate`, `report`, `report-author`, `preflight` (publication and `--before-verifier`); `round_evidence` `collect`, `admitted-state`. Each consumes a prepared dispatch's run records (`launch-input.json`, `collect.json`) or a report of the attempt it admitted |
   | admits no lifecycle step | 21 | the renderers (`draft`, `cost-receipt`, `admission-envelope`, `report-kit`, `report-route`), `progress`, `stage-row`, both `retain`s, the evidence captures (`bind-native`, `start-native`, `capture`, `gap`, `gate-reuse`, `gate-run`), `historical-adjudication`, `inner_redispatch --reserve` (cost only; `prepare` or `codex_wave` admits the launch), `protected_runtime_record --preflight` (a runtime floor, not lifecycle state), and three bare invocations that need a subcommand |

   - **Target-IV replans** already met the oracle at the staged gate (v102, folded across layouts by v153) and at dispatch (v153). After this patch they also meet `required_implementation_cards` at dispatch and `begin_implementation_attempt` at the final close.
   - **`plan-admission`** reads ownership and no `**Source:**` (v153). With `--verification` it reads the same dispatch context as `prepare`.

2. **(b) Counterexamples**, each at the reviewed commit and in both layouts (R1; the literal lines are in `test.log`).
   - **I1b, selective repair.** Both first-round cards are `partial`, and the repair holds `IMPL-1`.

     ```text
     repair-preflight --cards IMPL-1 (oracle):  exit 1  round evidence blocked: implementation attempt must equal the repair selection; expected ['…#IMPL-1', '…#IMPL-2'], got ['…#IMPL-1']
     prepare, close-round --final, report, launch-verify, verification publication:  exit 0
     observe O(2) (oracle):  exit 1  round close blocked: implementation attempt must equal the repair selection; expected ['…#IMPL-1', '…#IMPL-2'], got ['…#IMPL-1']
     ```

     - The contract: `begin_implementation_attempt` says "implementation attempt must equal the repair selection", and `select_repair_cards` selects "only dirty cards plus prior cards whose declared scope changed".
     - The dispatch alone cannot judge this attempt. It may be the first wave of an attempt that dispatches `IMPL-2` next, as v151's consumer did per wave. The final close is the first point that knows the whole attempt, unless an attempt context declares it.
   - **I1a, a verified card's repair.** `IMPL-1` is partial and `IMPL-2` verified, and the dispatch holds `IMPL-2` (R1f):

     ```text
     repair-preflight --cards IMPL-2 (oracle):  exit 1  round evidence blocked: implementation attempt must equal the repair selection; expected ['…#IMPL-1'], got ['…#IMPL-2']
     prepare --cards IMPL-2 --verification <head>:  exit 0, run directory written
     ```

   - **I2, EFF partial coverage.** A closing outcome emits `EFF-01` and `EFF-02`, and the guide cards `EFF-01` only.

     ```text
     staged guide gate:  exit 0
     resume --guide <EFF guide> --outcome … --outcome-accounting … (oracle):  exit 1  round close blocked: resume: effect replan <guide>: effect replan target-card sources must cover every queued EFF ref
     repair-preflight (oracle admission):  exit 1  (same reason)
     prepare, first pass fed by the outcome:  exit 0, run directory written
     ```

     The contract: `accept_effect_guide` says "effect replan target-card sources must cover every queued EFF ref", and `references/continuous-mode.md` says "its cards cover that batch's EFF refs".
   - **I2/I3 in reverse.** For a full-coverage guide the oracle admits (`repair-preflight` exit 0), yet the documented dispatch is refused (R1c, legacy layout):

     ```text
     prepare --verification <closing> --attempt-context <ctx>, feedback = outcome:  exit 2  INNER_REDISPATCH: feedback differs from the admitted attempt
     prepare --verification <closing> --attempt-context <ctx>, feedback = closing:  exit 2  INNER_REDISPATCH: feedback is not this guide's exact verification head
     ```

   - **I5, the staged EFF guide.** The partial guide commits through the gate (exit 0); the corrected guide's gated commit then exits 1. Committed outside the gate, both guides are refused (R1d, legacy layout):

     ```text
     resume --guide <partial>:    round close blocked: resume: replan source <closing verification> starts more than one guide: <corrected>
     resume --guide <corrected>:  round close blocked: resume: replan source <closing verification> starts more than one guide: <partial>
     ```

   - **I4, outcome launch.** `IMPL-1` is partial and `IMPL-2` verified (R1e).

     ```text
     launch-outcome (no --ledger):  exit 0, status ok, 10-dispatch-calls written
     launch-outcome --ledger:       exit 2  WAVE_DRIVER_OUTCOME: latest O(1) has a non-empty exact target subset
     observe --outcome <published outcome> (oracle):  exit 1  round close blocked: resume/outcome: ordinary report has no admitted outcome queue
     ```

     - The contract: `enter_outcome` says "outcome requires a cumulative clean verification chain".
     - The reverse direction comes from `tests.test_consumer_chain_e2e_6`, the scoped-outcome cell. With the withdrawn second draft's implicit ledger, its launch on the same kind of verify-dirty chain was refused, although the oracle then admits the scoped outcome the cell publishes:

       ```text
       legacy_scoped_outcome/launch-outcome: expected exit 0, got 2; wave driver: WAVE_DRIVER_OUTCOME: latest O(1) has a non-empty exact target subset
       ```

     - The point cannot judge either way without the outcome's mode (`closing` or `scoped`), and the launch takes none. Operator question 2.
   - **Honest attempts with no counterexample:**
     - **The `inherits` points.** They consume an admitted dispatch's run records. After the fix nothing reaches them that the oracle refused at dispatch or at the final close.
     - **A standalone Goal.** It keeps no cycle ledger (`ledger-init`: "is a standalone Goal; it keeps no cycle ledger"), so `observe` and `resume` never judge it and no point can disagree with them.

3. **(c) The class finding, fix and tests are CR-01.** The fix stays finite:
   - four call sites read the oracle's existing admission;
   - one helper finds the guide's one live cycle ledger with the scan `admit` already uses;
   - no provenance form, ledger field, verdict file or second store is added.
   - **Parity tests:** one per instance, each in both layouts. Each drives the point and the oracle on one input and asserts one verdict:
     - **I1b:** the final close's reason is byte-identical to `repair-preflight`'s after its prefix, and no close step runs.
     - **I1a:** the verified card is refused by both and the dirty card admitted by both.
     - **I2/I3:** the oracle and `prepare` both refuse the partial guide, with or without `--verification`. For the full guide the oracle admits, `prepare` refuses without the oracle's admission and dispatches with it.
   - **The census** (`tests/test_admission_parity_census.py`) derives every subcommand of eight admission tools from their argparse trees and requires each to be classified in one code-owned map. A `parity` entry must name existing parity test cases, and a new subcommand fails the census until it is classified. A new CLI module outside the eight is not seen.

4. **(d) What a consumer cycle can hit now.** The consumer repositories were not read; these shapes come from the toolkit's own records of them.
   - **I1b, a szallas-shaped cycle:** two or more dirty cards, repaired without an attempt context by an attempt that leaves one out ("the cheap card first"). Two records show the safe routes: v138's szallas round 2 carried `round2-attempt-context.json`, so it read the oracle, and v153's G1 repair selected both dirty cards. **I1a** is a repair that names a verified card, for example after a card was re-verified in a later chain.
   - **I2/I3, any chain whose closing outcome emits EFF refs:** a travelio-shaped chain, or this toolkit's own consumer-chain cycle (O(6) entered a residual `EFF-01`). Every EFF first pass today runs without the oracle, because the documented route is refused. A guide carding fewer than every queued EFF ref spends a round.
   - **I4, every chain:** all eleven chain-matrix call sites launch without `--ledger`, so any chain can hit it. It fires when a closing outcome is launched after a verification with a dirty card, or an unobserved one. Passing `--ledger` instead blocks the scoped outcome.
   - **I5, any EFF chain:** a mis-carded EFF guide committed through the gate leaves the branch with no lawful next guide.

## Readings

- **R1, base reproductions** (`repro/test_admission_parity_repro.py` at the reviewed commit, one cell per process):
  - R1a, selective repair: legacy and new (70 s, 71 s).
  - R1b, EFF partial coverage: legacy and new (77 s, 63 s).
  - R1c, the documented EFF route: legacy (104 s).
  - R1d, the stuck EFF branch: legacy (117 s).
  - R1e, the outcome launch: legacy and new (66 s, 55 s).
  - R1f, the verified-card repair: legacy and new (43 s, 40 s).
- **R2, the sweep:** base 6 lines; on the patched tree, the two exception lines.
- **R3, patched parity modules** (`…/v154/clone`): `tests.test_admission_parity_e2e` 2 tests in 94 s, `_e2e_2` 2 tests in 121 s, `_e2e_3` 2 tests in 86 s, and `tests.test_admission_parity_census` 3 tests, all OK.
- **R4, revert controls:** each control disables one hunk of the final patch and runs that hunk's parity module, which fails while the patched tree passes.
  - C1 disables the dispatch reading: `_e2e_3` fails 2 of 2 with "Lists differ: [('IMPL-2', False, False), …] != [('IMPL-2', False, True), …]".
  - C2 disables `prepare`'s EFF call: `_e2e_2` fails 2 of 2 with "Tuples differ: (2, True) != (0, False)".
  - C3 disables the final-close reading: `_e2e` fails 2 of 2, because `close-round` exits 0 and the refusal line is missing.
- **R5, targeted modules** on the patched tree, one process each: 23 modules, all OK. Among them `tests.test_round_evidence` (234 tests), `test_wave_driver` (181), `test_wave_driver_2` (114), `test_round_close` (187), `test_round_close_2` (130), `test_codex_wave` (75), `test_workflow_codex` (73), `test_inner_redispatch` (81), `test_lifecycle_gate_dispatch` (125), `test_lightweight_contract` (130, rerun with the four new modules intent-to-add for the prose-assertion sweep) and `test_runtime_execution_contract` (317, 2 skipped).
- **R6, the e2e matrix** on the patched tree, one module per process: 21 modules, all OK: 16 matrix modules, two replan modules and three parity modules. `tests.test_consumer_chain_e2e` (26 tests) and `_2`…`_10`, `tests.test_delivery_flow_e2e` (18) and `_2`…`_6`, `tests.test_replan_admission_e2e` and `_2`, and the parity modules. `tests.test_consumer_chain_e2e_9` failed once at its outcome publication ("dispatcher refused: commit requires a complete successful gate plan") while another session's suite loaded the host; alone it passed (1 test, 134 s). Its legacy twin, `_5`, passed in the same run.
- **R7, lint** on the patched clone: `ruff format --check .` exit 0 ("353 files already formatted"), `ruff check .` exit 0 ("All checks passed!"), `python3 -m mypy` exit 0 ("Success: no issues found in 55 source files"); ruff 0.16.2, mypy 2.3.0.
- **R8, patch:** the numstat is in `test.log`, and `git apply --check` on a fresh shared clone detached at the reviewed commit exits 0. `inline_repair_bound` on the numstat reads "it changes more than one file plus one added-only test file".
- **R9, this report's staged gate:** the dispatcher's `--execute` on this report, staged in `…/v154/clone`; the exit is in `test.log`.

## What was not done

- **The whole suite was not run;** the brief forbids the whole-tree runner. These were run instead: the touched modules, the modules that drive the changed functions, the full e2e matrix and the dispatcher module.
- **I4 is not fixed.** The launch takes no outcome mode, and judging it without one refuses lawful scoped launches (operator question 2).
- **I5 is not fixed.** The staged gate runs from the dispatcher, which has no input channel for the outcome accounting the oracle replays (operator question 1).
- **The Codex CLI route has no final-close reading.** `codex_wave close` closes a wave without `close_round`, so a context-free Codex repair attempt gets only I1a's per-dispatch bound. Operator question 3.
- **Not measured:** the fix's cost on a large repository, and a Codex-route parity cell. `prepare_wave` makes the same call as `prepare`, and the census names it.
- **A context-free dispatch whose replay needs the caller's explicit inputs is not judged.** This covers a repair after a committed scoped or closing outcome and an EFF guide's later pass. The reading abstains on the oracle's own "omitted from explicit replay" and "missing entering-ref accounting" refusals. Without the abstention, a third draft refused `tests.test_consumer_chain_e2e_6`'s lawful repair after a scoped outcome: "the phase oracle refuses this dispatch: resume/outcome: committed scoped report omitted from explicit replay". The oracle route for those dispatches is the attempt context. A global-gate resumption's dispatch was not driven.
- **Three drafts of the fix were withdrawn on the matrix's evidence** (`test.log`):
  - The first read the whole attempt at dispatch. It refused v151's per-wave context-free replan dispatch (`tests.test_delivery_flow_e2e_5`), so the whole-attempt reading moved to the final close.
  - The second let `launch-outcome` find the ledger itself. It refused a lawful scoped launch, which became I4's exception.
  - The third had no abstention. It refused a repair after a scoped outcome (the item above).
- **The consumer repositories were not read.** Question (d) names shapes, not measured consumer states.

## Open operator questions

1. **I5, the staged EFF guide gate.** The oracle needs the cycle's outcome accounting, an invocation input that the dispatcher's staged gate never receives. Two options:
   - **(A)** keep the exception. The dispatch now refuses the guide before any round, and a mis-carded committed guide is recovered by G-274's decision-register route.
   - **(B)** let the dispatcher's gated commit of an EFF guide take `--outcome`/`--outcome-accounting` and pass them to `prospective_replan_errors`. That adds an invocation input, not a store.
2. **I4, the outcome launch.** Give `launch-outcome` the outcome's mode, then read `enter_outcome` for a closing launch and the scoped admission for a scoped one? Or leave the launch unjudged and let the outcome's publication and `observe` judge it, after the owner's run is spent?
3. **The Codex route's final close.** Give `codex_wave close` the same `oracle_attempt_errors` reading, or require the attempt context for a Codex repair?
4. **Route.** `fix-CR-01.patch` is outside the inline bound. Land it through the P1 route?
5. **Release notes.** The EFF first pass now needs `repair-preflight`'s JSON, and a context-free repair that leaves out a dirty card stops at its final close. Consumers with a pending EFF guide, this toolkit's own consumer-chain cycle among them, need a release note.
6. **Release shaping.** The patch adds this report to `NO_CHAIN_SHAPE` in `tests/test_consumer_chain_e2e.py`, as v153 needed, because its cells stop at a refusal.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `repair_feasibility` | an existence-only card reading | `repair_preflight` calls it, and it owns the reader-feasibility refusals | R5 |
| `eff_replan_feedback` | a second EFF predicate | it is the budget identity of the reservation row (OP-01), and it no longer decides admission alone | OP-01 |
| `launch-outcome`'s O(n) rule with a ledger | narrower than either outcome admission | it is the exception I4, pending operator question 2 | R1e, R6 |
| v153's `resume_machine` reading in `admit` | a second replay on a replan's first pass | `inner_redispatch.py --reserve` reaches `admit` without `prepare` | v153 CR-01 |
| `inner_redispatch.py --reserve` for repairs | it reserves without the oracle | it reserves cost only; `prepare` or `codex_wave` admits the launch | census |

## Additive recommendations found and dropped

- **A typed EFF admission mode in `resume_machine` without accounting.** It would give the staged gate a second oracle reading. Question 1 keeps the oracle's inputs instead.
- **Deriving the census module list from imports of the oracle.** It is broader, and no failure has been measured for it.
- **A Codex-route parity cell.** It makes the same call and would add an e2e module.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `c06fe1cff3e6f9b30935bf97ee7e26090ec0eb45`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v154.md`
