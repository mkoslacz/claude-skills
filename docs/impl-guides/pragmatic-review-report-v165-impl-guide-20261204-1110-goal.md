# Goal — 16.12.69: the szallas global-gate resumption classifies its blocked verification's IVs by the floor, every target-subset refusal names its route, and the five toolkit defects met while delivering, with v164's open and at-target rows (v165 CR-01..CR-06, v164 CR-01..CR-07)

**Toolkit version:** 16.12.68
**Generated:** 2026-12-04 11:40:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261204-1110.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v165.md`, `docs/audits/pragmatic-review-report-v164.md`

## Goal

16.12.69 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- **The consumer is unblocked by the floor, not by a correction row.** A no-kept global-gate resumption classifies the blocked verification's IV rows by the package floor, as an accepted verification's are, and imports no verdict. The szallas booking money-path cycle's committed O(1) at `9d9ff299` then replays `verify dirty`, and its hand-back is a plain `resume` (`G-448`).
- **Every target-subset refusal names its lawful route.** A typed row's refusal names the exact `--target-subset` list the replay admits; a committed row's names `correct-observation … --restore <IV ref>`, which restores a held target IV a committed O(n) omitted while keeping every original row, snapshot, cost and iteration identity.
- **The four defects met while delivering are gone.** Both gap derivers read every writer base a `--with-run` collection records; the attempt context reaches only the steps that take it, and an effect-branch attempt's own committed report is admitted at its `launch-verify`; the delegated close reads the corpus row behind an environment-only prefix; report-kit's signer brief lists exactly the cards of the basis it binds.
- **v164's two open rows are delivered.** A refusal-text card lists the tests that pin the old text, the writer's `Test scope` names each owned test module in both layouts, and the close admits the integrator's declared paths and a `_2` shard of an owned module.
- **v164's five at-target rows are re-measured and close on their readings.**
- **Each fix carries a chain cell to `terminal` in both layouts**, with its refused variant as negative control (`G-435-Q1`, `G-444-D6`).

The roots, in order, are:
- `docs/audits/pragmatic-review-report-v165.md`: `CR-01` to `CR-06`;
- `docs/audits/pragmatic-review-report-v164.md`: `CR-01` to `CR-07`.

This is a combined delivery: the two roots reach one clean common verification-chain head, and each is then accounted for against that head in a fresh session, v165 first.

The decisions:
- `docs/audits/operator-decisions-20261204-1057-v165-admission-and-szallas-handback.md`: `G-447` (the package, floor `low`, round bound 20, release 16.12.69) and `G-448` (the szallas `IV-01` is below the floor; plain-resume hand-back; `--restore` still delivered).
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`: `G-444-D1` to `D9` and `P17`.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`: `G-435-Q1` (D1-A), `G-435-Q2` (D2-A), `G-435-Q3` (D3-A) and `G-429-Q1`.
- `G-162` (release authority) and `G-426` (blocker mode); `G-422-Q2`; `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md#G-428-Q13`.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: `standard` implementation goes to Codex Luna, and `high` stays with Claude.

No test reads or writes another repository, and no card reads, copies or changes a consumer repository. BC-1's replay reads a copy of the consumer's committed state under `.plumbrule/tmp.noindex/`, read only (`G-435-Q2`).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH`, `VIRTUAL_ENV`, `TMUX` and `TMUX_PANE` unset;
- compared with the values the first guide states.

Terms the cells use:
- **A row's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **The planning base** is `ee56e78ec2601b5c141555e3481313f58021a66c`.
- **Leads L3, L10, L11 and L12** are the first guide's, run verbatim.

BC-7 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A no-kept global-gate resumption holds the blocked verification's below-floor IVs below the floor and its at-floor IVs as target work, importing no verdict, so the szallas cycle's committed O(1) replays `verify dirty` and its hand-back is a plain `resume` (v165 `CR-01`, `G-448`). | v165 `CR-01`'s reading prints nothing; at the planning base it prints `references/review-cycle-phase-contract.py:6531`. `tests.test_global_gate_resumption` passes. The pre-release replay, read only (`toolkit-repair` step 8): in a fresh `git clone --shared` of `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/tr2/consumer-copy` under `.plumbrule/tmp.noindex/`, with a sparse `docs/` checkout detached at `9d9ff299b07d69f2b20a2007b5d6ea13509b7e35`, `python3 <toolkit at the closing head>/tools/round_close.py resume --root <clone> --guide docs/impl-guides/operator-findings-20261201-2009-booking-money-path-impl-guide-20261201-2009.md --verification docs/impl-guides/operator-findings-20261201-2009-booking-money-path-impl-guide-20261201-2009-verify-report-20261201-2305.md --ledger <clone>/docs/cycle-state/review-cycle-delivery-20261201-1953-ledger-20261201-1953.md --global-gate-resumption 'docs/audits/operator-decisions-20261203-1601-booking-money-path-resume.md#RESUME-01'` exits 0 with `phase` `verify dirty`, `stop_reason` null and `next_attempt` 2; at the planning base it reads `blocked`, `scope gate` and null. |
| BC-2 | Every refusal of an observation's target subset names its lawful route: the exact `--target-subset` list for a typed row, and `correct-observation … --restore <IV ref>` for a committed one, whose correction keeps every original row, snapshot, cost and iteration identity (v165 `CR-02`, `P17`). | v165 `CR-02`'s reading prints nothing; at the planning base it prints six lines. `tests.test_observation_targets`, `tests.test_observation_correction`, `tests.test_round_close_2` and `tests.test_refusal_route_census` pass. |
| BC-3 | Both gap derivers read every writer base of a collection; the attempt context reaches only steps that take it, and an effect-branch attempt's own committed report is admitted at its `launch-verify`; the delegated close admits the corpus row behind an environment-only prefix and still refuses a narrowing one; report-kit's brief lists the bound basis's cards (v165 `CR-03` to `CR-06`). | v165 `CR-03`'s, `CR-04`'s and `CR-06`'s readings print nothing; at the planning base they print two, two and one lines. v165 `CR-05`'s reading prints `True` for the three environment-only forms and `False` for the two narrowing forms; at the planning base it prints `False` for all five. `tests.test_wave_driver_2`, `tests.test_round_close_effect_branch`, `tests.test_workflow_codex` and `tests.test_report_kit` pass. `wc -c < start-impl/SKILL.md` prints `47614`. |
| BC-4 | A refusal-text card lists the tests that pin the old text and a guide-plan reader refuses one that does not; the writer's `Test scope` names each owned test module in both layouts; the close integrates declared integration paths with no gap commit and owns a `_2` shard of an owned module (v164 `CR-05`, `CR-06`). | v164 `CR-05`'s and `CR-06`'s readings print nothing; at the planning base they print two and fifteen lines. `wc -c < impl-guide/SKILL.md` prints `47997`, and `python3 tools/skill_payload_budget.py` exits 0. `tests.test_runtime_execution_contract`, `tests.test_wave_driver`, `tests.test_round_close`, `tests.test_round_evidence` and `tests.test_delivery_flow_e2e` pass. |
| BC-5 | v164's five at-target rows stay at target (v164 `CR-01` to `CR-04`, `CR-07`). | v164 `CR-01`'s reading prints exactly two lines, which lead L12 prints as `tools/wave_driver.py:"python3 tools/skill_payload_budget.py",` and `tools/wave_driver.py:"command": "python3 tools/codex_thread.py --task-class verification",`. v164 `CR-02`'s, `CR-03`'s, `CR-04`'s and `CR-07`'s readings print nothing. At v164's emission commit `3bc4f584c0a46eeb39446e148fc550ffb1375cb6` the five print 22, 1, 1, 2 and 2 lines. |
| BC-6 | Each fix carries a chain cell to `terminal` in both layouts, with its refused variant as negative control, and no exemption is added (`G-435-Q1`, `G-444-D6`). | Leads L3, L10 and L11 print `['legacy', 'new']` for each of v165 `CR-01` to `CR-06` and v164 `CR-05` and `CR-06`, and `10` for `NO_CHAIN_SHAPE`; at the planning base they print `[]` for each. In the run of record, every module those cells name passes (`tests.test_global_gate_floor_chain_e2e`, `tests.test_with_run_chain_e2e`, `tests.test_effect_attempt_context_chain_e2e` and their `_2` modules, as the first guide plans them), and so do `tests.test_consumer_chain_e2e.ChainCensusTests` and `UnshapedConsumerReportTests`. |
| BC-7 | The batch lands without regressions and moves nothing off a mandatory path. No test is deleted or weakened, and the release gate stays green (integrity, `G-428-Q13`). | Every command of `CLAUDE.md`'s published quality block exits 0 at that head. In the run of record, the whole-tree count is not below the guide baseline's 6,778 (`Ran 6778 tests` at `f3ab71b6be0a2a21931199c5c181592b5753ff24`, on this host). `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `git diff --quiet ee56e78ec2601b5c141555e3481313f58021a66c HEAD -- references/runtime-execution.md impl-verify/SKILL.md review-cycle/SKILL.md references/finding_guard.py` exits 0. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. `git diff --diff-filter=M --name-only ee56e78ec2601b5c141555e3481313f58021a66c HEAD -- docs/audits docs/impl-guides` prints nothing. |
| BC-8 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Scoped and closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   that artifact is staged-role checked, committed, and digested, return only the eight-field compact
   projection. Replay a verification resume with its exact
   linked implementation report and prior chain rather than resetting it to `implement`.
   Every `/impl-guide` IV, EFF, or full re-plan copies this Goal doc, First guide, Parent cycle,
   severity floor, and Start profile onto the new guide. It includes `--runtime-profile promoted`
   only when this goal-doc records `promoted`; never infer it from a failure or the current model.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs.
   Record every IV in `O(n)` and carry it through repair verification. Only after no target card is
   cumulatively dirty, admit the required IV guide before another implementation attempt.
   After verification, a fresh scoped outcome may measure findings whose every covering card the
   current report explicitly marks verified, concurrently with dirty repair. It binds that report
   as its second argument, reconciles the measured and achieved refs, opens no effect branch
   and consumes no closing root.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head. Join
   pending scoped runs before closing; the closing outcome's fresh reading owns every non-achieved
   scoped finding.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing. Re-measure scoped achieved
   refs iff declared card scope changed since their named commit, using
   the existing card rule. Otherwise carry exact scoped evidence; every original root is still accounted for.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator. The two roots are accounted for in order, v165 then v164, against the one closing head; BC-1's consumer replay is read on a copy before the release, and the hand-back follows the release.

## Durable turn evidence and compact transcript surface

- Persist the complete mandatory phase snapshot from
  `references/prototype-delivery-phase-machine.md`, all package identity, BC and test-count evidence,
  routing/admission facts, gate results, target deltas, and cost rows in the authoritative report or
  terminal ledger. Deleting any durable row is a defect even if the chat projection still contains
  its summary.
- A nonterminal reply contains exactly the eight fields owned by
  `references/review-lifecycle.md`: `artifact_path`, `artifact_commit`, `artifact_sha256`,
  `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector`, and `next_action`.
  It cannot mint or replace lifecycle evidence.
- `target_refs_and_counts` reports cycle-wide total/open/closed counts from the immutable union of
  every admitted OP/IV/EFF/CR ref and the current open subset. It never shrinks to the active
  IV/EFF/re-review branch or drops the original roots.
- At SUCCESS or BLOCKED, write the accumulated full terminal ledger exactly once, stage-role check,
  commit, and digest it; the protected phase owner mints the frozen v1 terminal attestation only when
  the operator requests one, and a cycle that ends at `cycle_complete` owes none.
  The direct phase driver passes the sealed expected object and marker to `terminal_goal_handoff`;
  only its reserved matched line reaches the transcript. The cheap evaluator exact-matches that
  line and never judges prose, BC rows, snapshots, costs, projections, or raw markers.

## Guardrails
- Max delivery rounds: 20 executable implementation → fresh-verification attempts. The 20th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 21 is `BLOCKED` before agents or an
  implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-goal.md według references/prototype-delivery-phase-machine.md i
references/review-cycle-phase-contract.py. Review Cycle `run` lub jawna aktywacja przez operatora
zezwala na bounded multi-agent; samo wygenerowanie condition nie zezwala.
Wyznacz fazę; zapisz pełny snapshot, BC, routing/admission, gates, target delta i cost
w report/ledger. Po staged-role check, commit i digest wypisz compact projection:
artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action; bez authority.
Przed /start-impl: begin_implementation_attempt exact guide/cards; tylko admitted attempt uruchamia
agentów. Initial: /start-impl <guide>; repair: /start-impl <guide> <repair-IDs>
<exact-verify-report>. Verify wymaga nowszego reportu: /impl-verify <guide> <exact-impl-report>.
Najpierw napraw cumulatively dirty cards na tym samym guide; pełna regresja, gates i holistic audit.
Każdy otwarty IV zachowaj w repair verify. IV guide dopiero po domknięciu dirty cards.
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w tym raporcie (drugi
argument), równolegle z repair; bez effect branch. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-8; nie osłabiaj testów.
Fresh /impl-verify, każdy /outcome-review i /redo-code-review: osobny no-history agent z jawnym model+effort i validated
exact stdout `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root
<resolved-toolkit>` bez zmian, zgodnie z references/worker-execution-protocol.md → Stable launch prefix.
Potem complete mechanical
launch envelope z references/runtime-execution.md; semantic input tylko
exact invocation/paths, references/untrusted-content.md i zakaz implementation reasoning;
v2: owner wybiera read-source; v1 czyta pełne oryginały.
brak fresh execution kończy BLOCKED; brak protected capability kończy BLOCKED.
Gdy pipeline=full, pozostaw oracle w outcome: fresh /redo-code-review. Target CR:
/impl-guide <exact-redo-report> <severity_floor><PROFILE>; PROFILE="" dla start_profile=default;
PROFILE=" --runtime-profile promoted" dla start_profile=promoted; nie wpisuj nazwy modelu ani
dostawcy. accept_full_reaudit z nowym guide/report ledger zachowuje counters i wraca do implement.
Bez target CR zapisz checkpoint, dopiero wtedy state=success. SUKCES wymaga pustych
target_open_refs/effect_queue, zmierzonych roots, outcome bez EFF i zielonych gates/BC.
delivery_round = /start-impl→fresh verify próba; outcome/waves/workstreams/phases/O(n) nie liczą się.
begin_implementation_attempt dla próby 21 po 20-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
