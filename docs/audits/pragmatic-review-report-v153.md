# Pragmatic Review — v153

## Review moment
- **Date:** 2026-11-30 15:45:41
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit)
- **Commit:** 110695e48529921e891259ce6a03b6763c766a4c — docs: O(4) of the consumer-chain cycle — closing outcome: OP-01, OP-03 achieved; EFF-01 (OP-02 module timing) entered
- **Scope:** one reported replan-admission failure, in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances").
  - **Subject.** A consumer cycle (toolkit 16.12.53, layout `new`) wrote a re-card guide G2 by `impl-guide`'s blocked-round re-carding route while its head guide's cards were cumulatively dirty. Plan admission, the staged guide gate, prepare, every close, the report route, launch-verify and the verification's publication accepted G2; the phase oracle refused it at its first observation. A coordinator candidate has the same shape with one partial card and an IV on it.
  - **Trigger.** The consumer report relayed in the brief, treated as a claim set: every reading was reproduced on synthetic repositories built the way `DeliveryFlowFixture` builds one, in both layouts. No consumer repository was read.
  - **Toolkit text read:**
    - `tools/inner_redispatch.py` (`admit`, `cycle_ledgers`, `ledger_parent`, `_feedback_source`, `read_guide_identity`), `tools/round_close.py` (`prospective_replan_errors`, `_resume_package_tuple`, `_replan_predecessor`, `_refuse_successor_guide`, `_refuse_replan_forks`, `resume_machine`, the evidence builder at line 6401, `_continued_initial_attempt`, `canonical_ref`, `artifact_file`), `tools/wave_driver.py` (`prepare`, `_initial_target_iv_feedback`), `tools/round_evidence.py` (`plan_admission`, `repair_dispatch_context`, `repair_preflight`), `tools/codex_wave.py` (`_require_reservation`), `tools/workflow_codex.py` (`durable`), `references/finding_guard.py` (`_canonical_artifact_path`, `inline_repair_bound`).
    - `references/review-cycle-phase-contract.py` (`TargetIVReplanEvidence`, the three typed provenance forms and `HistoricalTargetIVProvenance`, `_accept_target_iv_guide`, `_dirty_target_cards`, `rehydrate_continuation`).
    - `impl-guide/SKILL.md` (Blocked-round re-carding route), `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/continuous-mode.md`, `references/execution-cost-controls.md`, `references/divergent-ledger-dispatch.md`, `CLAUDE.md` (Lifecycle, read from disk at the commit), `references/finding-class.md`, `references/inline-repair.md`, `references/untrusted-content.md`.
    - `docs/audits/pragmatic-review-report-v102.md` (CR-01, Q1), `docs/audits/operator-decisions-20261121-1157-v102-routes.md` (G-274), `docs/audits/operator-findings-20260907-1910-round-15-package.md` (OP-03) and its guide, `docs/audits/pragmatic-review-report-v150.md` (format).
    - Tests: `tests/test_delivery_flow_e2e.py` (`DeliveryFlowFixture`), `tests/test_consumer_chain_e2e*.py`, `tests/test_delivery_flow_e2e_5.py`, `tests/test_round_close_2.py` (`prospective_replan_errors` tests), `tests/test_inner_redispatch.py`, `tests/test_runtime_execution_contract.py` (`test_every_staged_replan_guide_passes_resumes_own_admission`), `tests/test_falsifiable_card_contract.py` (`proxy_declaration_defect`).
  - **Where readings ran.**
    - `/private/tmp/claude-501/r153`: a shared clone detached at the reviewed commit, with only the reproduction module untracked (`repro/test_consumer_chain_e2e_7.base-reproduction.py`, SHA-256 `72de1b53…cf264`). Every base reading.
    - `/private/tmp/claude-501/p153`: a fresh shared clone at the reviewed commit with `fix-CR-01.patch` applied. Every patched e2e reading and the revert controls.
    - `…/c30-next-20261116/v153/clone`: the shared clone the brief names, patched in its working tree. The unit modules whose delegated runs refuse a run directory under `/private/tmp`, and this report's staged gate.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d` under the system per-user temp directory. One test module per process. Git 2.54.0 (Apple Git-157), Python 3.14.10, ruff 0.16.2. No real `claude` or `codex` was started. The readings are in `test.log` (R1–R11).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.53

## Summary

**The phase oracle is right; the admission points before it are wrong.** A target-IV replan written while the head guide's cards are cumulatively dirty is refused by `_accept_target_iv_guide` by design, and a re-card guide whose cards name the dirty cards' own sources also falls outside every typed provenance form. Neither refusal reached the consumer before a full delivery round was spent. One class covers it, with two code instances.

- **CR-01 (❌ crit.): an admission point a target-IV replan passes before its first observation accepts what the oracle's replan admission refuses.** **Instances: 2**, both in `tools/inner_redispatch.py`:
  - `cycle_ledgers` compares a ledger's written `**Cycle plan:**` with a caller's spelling by string equality. The staged guide gate's reading of `resume`'s admission (v102 CR-01) passes the folded `Parent cycle`. In layout `new` it finds no ledger and admits silently (R1: exit `0`).
  - `admit`, the dispatch admission every budgeted wave of a cycle guide passes, recognises a replan's first pass but never reads the oracle. Prepare, the final close, the report, launch-verify and the verification's publication then ran G2's whole round (R1).
- **The consumer's state has no observe or resume route, before or after the fix (R2).** `observe` and `resume` refuse G2; `resume` and `repair-preflight` refuse G1, because G2 already starts from its head; a G1 repair prepare is refused by the spent redispatch pass. The lawful step is G-274's recorded recovery: one operator decision closing the cycle record at O(2), then a fresh package for the three refs still open (question 4).
- **The fix subtracts the weaker second rule at both sites:** an identity comparison in the lookup, and `resume`'s own admission reading in `admit`. With it, both shapes are refused in both layouts at the staged gate and at prepare, before a round (R4, R6). Revert controls move each hunk's own cells (R5). One fixture of the toolkit's own suite drove an oracle-refused replan through prepare and is corrected (R7).

**The cost is paid now** by a consumer cycle stuck at O(2) after a spent round. **Breakage is clean:** the 12-cell chain matrix, the touched unit modules and lint are green on the patched tree, apart from readings that fail identically at the reviewed commit (R7, R8).

**Lens note.** The patch adds a reading, a fold and tests; that is the brief's direction. The subtraction is the second replan rule two admission sites applied beside the oracle's: a Source-relation check standing in for admission, and a spelling-sensitive lookup that turned the oracle's reading off.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/inner_redispatch.py`, the two sites through which every admission point of a target-IV replan's first round reads the phase oracle.<br>• `cycle_ledgers` (line 1050) keeps a ledger when `ledger == parent`: its written `**Cycle plan:**` against the caller's spelling. `round_close.prospective_replan_errors`, the staged guide gate's reading of `resume`'s admission, passes the `Parent cycle` that `_resume_package_tuple` folded through `canonical_ref`. In layout `new` the lookup returns no ledger and the reading returns `[]`, so the dispatcher commit admits.<br>• `admit` (line 1090) is the dispatch admission every budgeted wave of a cycle guide passes: `wave_driver.py prepare`'s preflight and reservation, `inner_redispatch.py --reserve`, and `codex_wave`'s refusal naming. It recognises a replan's first pass by `_feedback_source` and checks only that the feedback is the guide's Source head; its message says "require the admitted verification replan". It never reads the oracle. `prepare` reaches `resume_machine` only through an optional `--attempt-context`.<br>Class: every admission point a target-IV replan guide passes before its first observation accepts only what the phase oracle's replan admission accepts; sweep: `python3 -c "import ast,pathlib;p='tools/inner_redispatch.py';t=ast.parse(pathlib.Path(p).read_text());f={n.name:n for n in t.body if isinstance(n,ast.FunctionDef)};u=ast.unparse;[print(f'{p}:{c.lineno}') for c in ast.walk(f['cycle_ledgers']) if isinstance(c,ast.Compare) and 'parent' in u(c) and 'canonical_ref' not in u(c)];a=f['admit'];'_feedback_source' in u(a) and 'resume_machine' not in u(a) and print(f'{p}:{a.lineno}')"`; instances: 2 | **Paid by every target-IV replan the oracle refuses that reaches prepare: one full delivery round, then a cycle that cannot resume.** Reproduced on the consumer's chain (R1). G2 passed plan admission, the staged gate in layout `new`, prepare, the final close, the report, launch-verify and the verification's publication. `observe` then refused O(3): "target IV replan card sources must belong to its direct or typed transitive provenance reports". The legacy staged gate refused (exit `1`), but nothing after it reads the oracle, so a guide committed by any other route spends the same round. The partial-card candidate is refused the same way in both layouts: "repair the dirty cards on the current guide before this target IV replan" (R1). **Fix cost:** one `resume_machine` replay per first dispatch of a target-IV replan, twice in `wave_driver.py prepare` (preflight and reservation). v102 measured that reading at 31.8 s on a 498-artifact consumer. **Size:** `tools/inner_redispatch.py` +20/−2 | **Nothing lawful.** The oracle, its typed provenance forms and every `resume` path are unchanged. All 12 cells of the chain matrix pass on the patched tree, both target-IV replan cells among them (R7). One fixture changes. v151's record-only final-wave cells drove a replan the oracle itself refuses: their guide has no `**Severity floor:**` ("resume: incomplete Goal package tuple") and their head was never observed. The patch completes the tuple and observes the head (R7). Plan admission reads agent lines against `#### Scope` and no `**Source:**`, so it is outside the class by reading. Close-round, the report route, launch-verify and the verification's publication consume the reserved dispatch's run records (`launch-input.json`, `collect.json`). A replan the dispatch admission refuses never reaches them (R4: each cell asserts that no run directory exists after the refusal) | **For:** v102 CR-01, "Replace the late reading with the existing reader at the commit", whose Location already named "`tools/wave_driver.py` `prepare` admits a first pass without it". `references/continuous-mode.md`: "Naming the replan guide with its source head before its first attempt reconstructs that admission", an instruction no executable point enforced. `CLAUDE.md`: "Alias folding belongs to identity comparisons and open-set digests". **Against:** none found. G-274 declined a supersession route because "after CR-01 the state is reachable only from guides committed before it"; R1 in layout `new` disproves that premise. Searched `git log -S"if ledger == parent"` (`f62424e9`, a header-only ledger identity with no spelling rule), `-S"require the admitted verification replan"` (`ee103dad`), `-S"_initial_target_iv_feedback"` (`c635ecef`) and `-S"prospective_replan_errors"` (v102's route only) | **Subtract the second, weaker replan rule at both sites.** (1) `cycle_ledgers` compares `canonical_ref` identities, so one comparison serves the written and the folded spelling. (2) On the first dispatch of a target-IV replan in a Goal package, `admit` calls `round_close.resume_machine(root, guide, verification=feedback, ledger)`, `resume`'s own admission reading, and refuses with its message before any reservation. No provenance form, ancestry list or second store is added. Tests: `tests/test_consumer_chain_e2e_7.py` (re-card shape) and `tests/test_consumer_chain_e2e_8.py` (partial-card shape), each in the legacy layout and layout `new`. Each asserts plan admission `0`, staged gate `1`, `resume` `1` and prepare `2` with the oracle's message. `test_cycle_ledger_scan_compares_the_plan_identity_in_both_layouts` pins the fold. Revert controls: R5. `fix-CR-01.patch` numstat: `20 2 tools/inner_redispatch.py`, `22 0 tests/test_inner_redispatch.py`, `377 0 tests/test_consumer_chain_e2e_7.py`, `50 0 tests/test_consumer_chain_e2e_8.py`, `2 1 tests/test_delivery_flow_e2e_5.py`. **Inline fit: no.** R9 reads "it changes more than one file plus one added-only test file", and for the source alone "it changes tools/inner_redispatch.py by more than 3 added or removed lines". P1 route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v153.md#CR-01` | admission sites that read a target-IV replan without the phase oracle's replan admission | `python3 -c "import ast,pathlib;p='tools/inner_redispatch.py';t=ast.parse(pathlib.Path(p).read_text());f={n.name:n for n in t.body if isinstance(n,ast.FunctionDef)};u=ast.unparse;[print(f'{p}:{c.lineno}') for c in ast.walk(f['cycle_ledgers']) if isinstance(c,ast.Compare) and 'parent' in u(c) and 'canonical_ref' not in u(c)];a=f['admit'];'_feedback_source' in u(a) and 'resume_machine' not in u(a) and print(f'{p}:{a.lineno}')"`, run from the repository root; proxy: substring tests over the unparsed source of two functions, a comparison in `cycle_ledgers` that names `parent` without `canonical_ref`, and an `admit` that calls `_feedback_source` without `resume_machine`; negative control: the patched tree (`fix-CR-01.patch` applied) → no output (R3) | 2 instances: `tools/inner_redispatch.py:1050`, `tools/inner_redispatch.py:1090`; target: 0 |

## Questions answered

1. **(a) Reproductions at `110695e4`** (`test.log` R1, R2; each cell alone, one process, fresh `TMPDIR`).
   - **The consumer's chain**, in both layouts. Cycle 1 leaves holistic `IV-01` open. Cycle 2's G1 cards `S1#OP-01` with the cycle-1 IV on IMPL-40 and `S1#OP-06` on IMPL-45. Verification 0059 leaves both partial with IV-01 and IV-02. Verification 0145 leaves both partial with IV-03 and carries 0059's two IVs against `holistic`. A repair round is prepared and refused at its close. G2 is written by the re-carding route: Source only 0145, IMPL-64..66 record-only, IMPL-67/68 for the carried IVs. Its verification 1205 verifies IMPL-64..66, leaves IMPL-67/68 partial and emits IV-01. 153.0 s legacy, 146.7 s new.
   - **The coordinator candidate**: IMPL-1 partial with IV-01 on it and IMPL-2 verified, then a direct-only replan of IV-01. 77.7 s legacy, 78.6 s new.
   - **Every admission point, by its exit status** (R1):

     | Admission point | re-card legacy | re-card new | candidate legacy | candidate new |
     |---|---|---|---|---|
     | `round_evidence.py plan-admission` | 0 | 0 | 0 | 0 |
     | staged guide gate (dispatcher `--execute --then-commit`) | 1 | **0** | 1 | **0** |
     | `round_close.py resume --guide <replan> --verification <head>` | 1 | 1 | 1 | 1 |
     | `wave_driver.py prepare`, first pass | **0** | **0** | **0** | **0** |
     | `wave_driver.py close-round --final` | 0 | 0 | 0 | 0 |
     | `round_close.py report` (implementation) | 0 | 0 | 0 | 0 |
     | `wave_driver.py launch-verify` | 0 | 0 | 0 | 0 |
     | verification publication (`round_close.py report`, gated commit) | 0 | 0 | 0 | 0 |
     | `round_close.py observe` (first observation) | 1 | 1 | 1 | 1 |
     | `round_close.py resume` at the replan's own verification | 1 | 1 | 1 | 1 |

   - **The literal refusals** (R1):

     ```text
     re-card, observe O(3):   round close blocked: target IV replan card sources must belong to its direct or typed transitive provenance reports
     re-card, resume at 1205: round close blocked: resume: ledger Current guide differs from requested guide
     candidate, observe O(2): round close blocked: resume: target-IV replan docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200-impl-guide-20261024-0400.md from docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200.md: repair the dirty cards on the current guide before this target IV replan; still dirty: docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-1
     legacy staged gate:      ERROR: test_every_staged_replan_guide_passes_resumes_own_admission (tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_every_staged_replan_guide_passes_resumes_own_admission)
     ```

   - **Why layout `new` admits at the staged gate** (R1, in-process reading). The folded parent is `docs/impl-guides/review-cycle-fixture-c2-20261126-1530.md`. `cycle_ledgers` returns `[]` for it and the one ledger for the written `docs/plumbrule/…` spelling, so `prospective_replan_errors` returns `[]`.
   - **The coordinator candidate, measured against its claim.** In layout `new` the dispatcher commit and prepare both admit it. In the legacy layout the dispatcher commit refuses it (v102's staged reading), and prepare still admits a candidate committed by another route.
   - **G1's own state at 0145** (R1): `verify dirty`, with dirty `IMPL-40` and `IMPL-45`, open target IVs 0059#IV-01, 0059#IV-02 and 0145#IV-03, and next action "same-guide selective repair".

2. **(b) The oracle side is right; the re-card guide is a shape the oracle legitimately refuses.** Every contract orders dirty-card repair before a replan, and none admits a guide whose cards re-card the head guide's dirty cards:
   - `review-cycle/SKILL.md` (`delivery`): "Cumulatively dirty cards take precedence over target-IV replan: same-guide repair carries every IV through verification. Once clean, admit the required IV guide before another attempt." Step 3 of `full`: "Only after no target card is cumulatively dirty, admit the required IV guide from the current head." And: "For a convergent dirty card, skip only re-planning: repair on the same guide".
   - `start-impl/SKILL.md`: "While measured dirty cards remain, repair the exact same-guide selection first; the IV stays open. Only after those cards are clean may the oracle admit the exact IV guide."
   - `references/prototype-delivery-phase-machine.md`: "Cumulatively dirty cards take precedence: admit their exact same-guide repair and carry every open target IV through the new verification". Its phase table, for `verify dirty`: "only after no target card is cumulatively dirty, admit its IV guide from the current head". A verifier blocked before protected admission also has its own route: "`recover_pre_admission_block` moves the current `verify` attempt to `verify dirty` … The route serves a **repair round**".
   - `references/review-cycle-phase-contract.py`, `_accept_target_iv_guide`: "The replan moves the machine's single cursor to the new guide and nothing returns it, so admitting one here would abandon these card identities and their outcome history silently. Ordering is the fix: repair them on the current guide first, then replan." `TargetIVReplanEvidence`: "``source_reports`` is the guide's direct root only. The direct-origin form, one-hop carried form, and separate fixed five-ref re-carried form hold typed transitive provenance, never additional direct roots." The direct-origin form: "It is deliberately not an ancestry collection."
   - `CLAUDE.md` (Lifecycle): "A direct target-IV replan may retain its originating OP only through the finite typed provenance form in `references/review-cycle-phase-contract.py`: one dirty verification head, one IV, one active original guide card, and that card's sole OP source. The direct head remains the only guide root; there is no generic ancestry list, artifact discovery, or second lifecycle state store."
   - **The re-carding route's own precondition excludes the consumer's state.** `impl-guide/SKILL.md`: "### Blocked-round re-carding route (only when the prior round's verification was blocked)" and "When a round delivered its work but the independent verification that follows it could not reach protected admission, the next guide re-cards that blocked round's own findings". The consumer's blocked round delivered nothing ("wave 6: blocked — no writer commit"), and its last verification, 0145, was admitted and left the cards `partial`. The route's recorded justification is round 15's `OP-03`, "A round that delivered its work and could not be admitted has no sanctioned route to closure", and that guide says "Nothing here is a repair of a `partial` card". The route names no guide-level Source. Review-cycle step 5 (`/impl-guide {newest exact *-verify-report-*.md}`) made G2 a target-IV replan of 0145.
   - **Both oracle rules refuse G2 independently.** Its cards name `S1#OP-01`, `S1#OP-06` and `1700#IV-01`, which belong to no permitted report. That is the refusal the consumer saw, raised while the evidence is built (`round_close.py` line 6401), before the dirty-card check. A re-card guide's direct-only half, its IV cards alone, is refused by the dirty-card rule. `tests/test_consumer_chain_e2e_7.py` pins that on its own shape: "still dirty: …#IMPL-1, …#IMPL-2" (R4).
   - **No typed re-card provenance is missing.** Admitting G2 would need a map from new cards to the head guide's dirty cards, each with several sources. That is the general ancestry the contract rules out, and it would be a second route to the job same-guide repair already does. So the route and the admission points must refuse the shape at planning; CR-01 makes the admission points do it.
   - **Not changed: the route's text.** Its body precondition is exact and its heading reads "Blocked-round". `impl-guide/SKILL.md` leaves 47 B under its 48,000 B target, and the delivery family's recorded context figures bind its bytes (`tools/skill_payload_budget.py`). See operator question 3.

3. **(c) The class, its sweep and its instances** (R1, R3).
   - **The invariant:** every admission point a replan guide passes must accept exactly what the phase oracle accepts for that guide at its first observation.
   - **The sweep over the admission points that read a replan guide's card sources:**
     - **Plan admission** (`plan_admission`) reads agent lines and `#### Scope` paths, never a `**Source:**`. Outside the class by reading.
     - **Staged guide gate and dispatcher commit:** the same check, `test_every_staged_replan_guide_passes_resumes_own_admission` → `prospective_replan_errors` → `resume_machine`. It decides correctly once it reads the ledger, and finds none in layout `new`. **Instance 1:** `tools/inner_redispatch.py:1050`.
     - **Prepare's first pass:** `_initial_target_iv_feedback` resolves the head, and `repair_dispatch_context` reaches `repair_preflight`, and so the oracle, only with `--attempt-context`. Without it, `repair_feasibility` runs. Every route then meets `inner_redispatch.admit` (preflight and reservation), and `codex_wave` launches only from that reservation. **Instance 2:** `tools/inner_redispatch.py:1090`.
     - **Close-round, the report route, launch-verify and the verification's staged gate** read the reserved run's records. They inherit the dispatch admission's verdict, so they are no separate instances.
     - **`observe` and `resume`** are the oracle.
   - **Count: 2 at base, 0 patched** (R3). Each hunk's revert brings back its own site: `:1050` for the fold, `:1093` for the `admit` reading.
   - **One sibling outside `tools/`:** v151's `tests/test_delivery_flow_e2e_5.py` fixture is a replan every admission point accepted and the oracle refuses. It is corrected in the patch (R7).
   - **The smallest fix keeps the finite design:** one identity comparison and one call to the oracle's existing reader. No provenance form, ancestry list, ledger field or state store is added. The fold also reaches the two continuation cutoffs (`round_close.py` lines 8017 and 8151). They pass the folded parent too, so by reading they find no ledger in layout `new` and refuse ("needs one live ledger; found 0"). That was not measured; see What was not done.

4. **(d) The consumer's lawful route, from its committed state** (R2, measured on the synthetic chain in both layouts).
   - **No `observe` or `resume` call records O(3), before or after the fix.** The fix moves future refusals to planning; it does not change the oracle's verdict on the committed G2, which is immutable.

     ```text
     observe --guide G2 … --target-subset 0059#IV-01 --target-subset 0059#IV-02 --target-subset 1205#IV-01
       round close blocked: target IV replan card sources must belong to its direct or typed transitive provenance reports
     resume --guide G2 --verification 1205
       round close blocked: resume: ledger Current guide differs from requested guide
     resume --guide G1 --verification 0145   (and repair-preflight with --cards IMPL-40,IMPL-45)
       round close blocked: resume: …-verify-report-20261127-0145.md already starts the replan guide …-recard-impl-guide-20261127-1100.md; resume from that guide
     prepare G1 --cards IMPL-40,IMPL-45 --verification 0145 (budget kind repair, cycle 1)
       wave driver: INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra launch in a spent pass
     ```

   - **What the committed state already keeps** (R2). `finding_guard.py open` lists exactly 0059#IV-01, 0059#IV-02 and 1205#IV-01, so 1205's verified IMPL-64..66 already closed `S1#OP-01`, `S1#OP-06`, `1700#IV-01` and `0145#IV-03` in the Markdown graph. The ledger keeps O(1), O(2) and every dispatch reservation. G2's reservation is in it: the G1 refusal above fires only because the ledger names G2 (`_refuse_successor_guide`).
   - **The lawful next step is G-274's recorded recovery** (v102 `recovery.md`):
     - one operator-confirmed row in the cycle's own decision register, closing the cycle record at O(2);
     - the row records the spent rounds (G1's two, the blocked round's dispatch, and G2's round, which the ledger cannot observe), and names 1205 as G2's verification;
     - it is committed by the route the register's earlier rows used;
     - then a fresh package carries the three open refs, each as an additional `**Source:**` on its card, under its own `ledger-init`.
   - **The exact consumer commands:**

     ```bash
     python3 <toolkit>/references/finding_guard.py open --root .   # expect 0059#IV-01, 0059#IV-02, 1205#IV-01
     R=docs/cycle-state/<plan stem>-decisions-<stamp>.md            # after appending the operator-confirmed D-nn row
     git add "$R"
     python3 <toolkit>/tools/lifecycle_gate_dispatch.py --root . --path "$R" --execute --then-commit \
       --message-file <message file> --capture-base "$(git rev-parse HEAD)" \
       --capture-output <new path under .plumbrule/tmp.noindex/>
     ```

   - **Only G-274's option B lets this ledger record O(3):** a typed "spent without a verdict by a superseded guide" transition. That is operator question 2.

## Readings

- **Base** (`/private/tmp/claude-501/r153`, the reproduction module): R1, the four reproductions with their step logs; R2, the (d) probes after 1205.
- **Patched** (`/private/tmp/claude-501/p153`, `fix-CR-01.patch` applied):
  - R3: the sweep at base, patched, and with each hunk reverted;
  - R4: the regression modules, `tests.test_consumer_chain_e2e_7` 96.0 s and `tests.test_consumer_chain_e2e_8` 90.1 s, each `Ran 2 tests`, OK, plus `tests.test_inner_redispatch`, 81 tests;
  - R5: revert controls C1 (fold) and C2 (`admit` reading);
  - R6: the consumer's full chain on the patched tree, both layouts. Staged gate `1`; G2's prepare `2` with "wave driver: INNER_REDISPATCH: the phase oracle refuses this target-IV replan: target IV replan card sources must belong to its direct or typed transitive provenance reports".
- **Targeted modules on the patched tree** (R7), one process each:

  | Module | Tests | Result | Seconds |
  |---|---|---|---|
  | `tests.test_inner_redispatch` | 81 | OK | 15 |
  | `tests.test_round_close` | 187 | OK | 52 |
  | `tests.test_round_close_2` | 130 | OK | 75 |
  | `tests.test_wave_driver` | 181 | OK | 52 |
  | `tests.test_wave_driver_2` | 114 | OK | 84 |
  | `tests.test_wave_driver_routes` | 19 | OK | 9 |
  | `tests.test_codex_wave` | 75 | OK | 32 |
  | `tests.test_codex_native_flow` | 27 | OK | 17 |
  | `tests.test_workflow_codex` | 73 | OK | 52 |
  | `tests.test_launch_preconditions` | 133 | OK | 9 |
  | `tests.test_source_field_census` | 24 | OK | 7 |
  | `tests.test_git_spawn_census` | 42 | OK | 1 |
  | `tests.test_lifecycle_gate_dispatch` | 125 | OK | 27 |
  | `tests.test_runtime_execution_contract` | 317 | OK (`skipped=2`) | 4 |
  | `tests.test_lightweight_contract` | 130 | OK | 7 |

  - The prose-assertion sweep was rerun with the new modules tracked: OK.
  - The chain matrix, each module in its own process from the short clone: `tests.test_consumer_chain_e2e_2` 1 test, 48 s; `tests.test_delivery_flow_e2e_2` 1 test, 50 s; `tests.test_delivery_flow_e2e_3` 2 tests, 78 s; `tests.test_consumer_chain_e2e_3` 2 tests, 161 s; `tests.test_consumer_chain_e2e_4` 2 tests, 125 s; `tests.test_consumer_chain_e2e_5` 2 tests, 222 s; `tests.test_consumer_chain_e2e_6` 2 tests, 208 s; `tests.test_delivery_flow_e2e_4` 3 tests, 40 s; `tests.test_delivery_flow_e2e_5` 2 tests, 78 s with the corrected fixture. All OK.
  - `tests.test_consumer_chain_e2e` ran 25 tests with one failure and `tests.test_delivery_flow_e2e` 18 with two. Each failure fails identically at the reviewed commit (B2, B3); see What was not done.
- **Lint** on the patched clone (R8), all exit `0`: `ruff format --check .` ("344 files already formatted"), `ruff check .` ("All checks passed!"), `python3 -m mypy` ("Success: no issues found in 55 source files").
- R9: `inline_repair_bound` on the patch's numstat. R10: `git apply --check` on a clean clone at the reviewed commit, exit `0`. R11: this report's staged gate.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The touched modules, every module importing `inner_redispatch`, the full chain matrix and the dispatcher module were run.
- **Three readings fail identically at the reviewed commit** and belong to their own owners:
  - `tests.test_delivery_flow_e2e`'s delegated cells `test_launcher_relaunch` and `test_refused_workstream` refuse "DELEGATED_RUN_NOT_DURABLE: choose a persistent wave run directory" from any checkout under `/private/tmp`, where the brief places e2e runs (B3).
  - `UnshapedConsumerReportTests.test_newest_release_section_is_shaped` names v151 and v152 (B2).
  - From a `/private/tmp` checkout, `tests.test_workflow_codex` and `tests.test_wave_driver_2` refuse for the same durability reason (B1). From the evidence clone both are green (R7).
- **The two continuation cutoffs** (`round_close.py` lines 8017 and 8151) pass the folded parent to `cycle_ledgers`; the fold changes them too. No layout-`new` continuation reading was taken.
- **Not measured:** the `admit` reading's cost on a large repository, and a `codex_wave` cell that reserves a replan's first pass. The reservation it launches from is covered by the same `admit` call.
- **The consumer repository was not read.** The (d) commands come from the synthetic chain; the consumer substitutes its own paths and register.

## Open operator questions

1. **Route.** `fix-CR-01.patch` does not fit the inline bound (R9). Land it through the P1 route?
2. **G-274, revisited.** G-274 chose "no supersession route" (option A) because the stuck state needed a guide committed before v102 CR-01. This consumer reached it after CR-01, in layout `new`. With CR-01 here, the premise holds again for new guides. Close this cycle by its decision register (A, as before), or build option B, the only route that lets its ledger record O(3)?
3. **The re-carding route's heading.** "Blocked-round" read as "a round blocked at close" to the consumer, while the body requires a round that delivered and a verification that could not be admitted. Any edit moves recorded context figures and has 47 B of target headroom. Leave it, or reword it byte-neutrally?
4. **Release shaping.** This report is consumer-labelled. A release that links it needs a `NO_CHAIN_SHAPE` reason in `tests/test_consumer_chain_e2e.py`, because the matrix holds twelve terminal-reaching cells and these cells stop at a refusal. v151 and v152 already need the same at the reviewed commit.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `_accept_target_iv_guide`'s dirty-card precedence | it refuses every replan written while a card is dirty | its recorded reason, "would abandon these card identities and their outcome history silently"; four documents state the same order | question 2 |
| the four typed provenance forms, with no re-card form | a re-card guide has no admission | CLAUDE.md: "there is no generic ancestry list, artifact discovery, or second lifecycle state store" | question 2 |
| `plan_admission` | reads no `**Source:**` | an ownership reader with its own job | R1: exit `0` in every cell |
| `_refuse_successor_guide`'s ledger-text gate | it closes G1's route once G2's dispatch is in the ledger | fork refusal by design (`0f42a4fe`, kept by v102) | R2 |
| the spent-pass redispatch refusal | a G1 repair needs the next cycle | the internal redispatch bound | R2 |
| the blocked-round re-carding route | 10 lines of `impl-guide/SKILL.md` | its body precondition excludes this case; its recorded justification is round 15's `OP-03` | question 2 |

## Additive recommendations found and dropped

- **A typed re-card provenance in the oracle.** It would be a second route for same-guide repair and an ancestry map the contract rules out.
- **Naming the dirty cards before the provenance refusal.** The evidence build raises before the dirty-card check, so a re-card guide is refused on its sources. A diagnostic improvement; the verdict does not change.
- **Catching `ContractViolation` in `prospective_replan_errors`.** The staged gate then FAILs with the message instead of ERRORing with a traceback. It refuses either way.
- **A chain-matrix cell for the refusal shapes.** The matrix pins twelve terminal-reaching cells; see operator question 4.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `110695e48529921e891259ce6a03b6763c766a4c`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v153.md`
