# Goal — toolkit defects take one owned route that fixes whole classes: one attempt-identity owner, the `toolkit-repair` skill, chain refusals that name their lawful next step, the `Prior fix:` relation, the consumer replay and terminal cell, and the route's first intake (OP-01..OP-07)

**Toolkit version:** 16.12.67
**Generated:** 2026-12-03 14:47:00
**Goal doc:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261203-1447.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`

## Goal

A toolkit defect, whether a consumer session reports it or a delivery meets it, takes one owned route that fixes its whole class, and a consumer that meets a refusal has a lawful next step instead of a guess. This cycle itself ends at `cycle_complete: true`.

What the route gives:
- **One attempt identity.** A delivery attempt's identity has one owner, and every other site calls it or is classified.
- **One skill.** The `toolkit-repair` skill owns the route, from intake to hand-back, under `G-162`, `G-426` and `G-435`.
- **Refusals with a route.** Every chain refusal of the seven lifecycle files names its lawful next step, and a refusal of committed bytes is mirrored before the commit or names its correction.
- **The prior fix.** A consumer-sourced finding records its relation to the prior fixes of its class.
- **The steering text.** The two counted identities a consumer supplies have their rule stated where the consumer reads it.
- **Replay and cell.** A consumer-defect fix is replayed on a copy of the consumer's state, and carries a chain cell to `terminal` in both layouts.
- **The first intake.** This session's delivery defects and the 2026-10-09 open items are filed through the route.

The root is `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`, `OP-01` to `OP-07`.

The decisions:
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`: `G-444-D1` to `D9`, and the coordinator default `P17`.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`:
  - `G-435-Q1`: a cell to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption;
  - `G-435-Q2`: consumer repositories are read only;
  - `G-435-Q3`: the attempt-identity owner first;
  - `G-435-Q4`: the dedicated skill.
- `G-162` and `G-175`: the release authority. `G-426`: blocker mode.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`, `G-428-Q13` and `G-428-Q15`.
- `G-422-Q2` and `G-429-Q1`: a new tool is claimed byte-neutrally.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: `standard` implementation goes to Codex Luna, and `high` stays with Claude.

No test reads or writes another repository, and no card reads, copies or changes a consumer repository: every repository a test builds is synthetic, under a temporary directory it deletes.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset;
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **The planning base** is `0edd972e5c7f35846134ccc9488b48c1b11164a1`.

BC-8 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A delivery attempt's identity, and the delivery round, budget cycle and dispatch derived from it, come from one owner. Every other site that derives or compares it calls the owner or is classified with its reason. abdiag's attempt shape reaches `terminal` in both layouts (`OP-01`, `G-435-Q1`, `G-435-Q3`). | `OP-01`'s reading prints nothing; at the planning base it prints 57 sites. `tests.test_attempt_identity`, `tests.test_attempt_identity_census` and `tests.test_attempt_identity_chain_e2e` pass. `tests.test_attempt_context_identity_e2e`, `tests.test_repair_round_label_e2e`, `tests.test_repair_round_label_e2e_2` and `tests.test_admission_parity_e2e_4` to `_6` pass. `CHAIN_MATRIX` holds two `attempt-context` cells, one per layout, ending at `terminal`. |
| BC-2 | The toolkit-defect route has one owner, the `toolkit-repair` skill. It is a `delivery` member with a routing brief and a contract test, and `references/continuous-mode.md`, `references/guardian-mode.md` §8 and `start-impl/SKILL.md` point to it. `references/continuous-mode.md` no longer tells a run to skip a blocked step (`OP-02`, `G-444-D1` to `D3`, `D7`). | `OP-02`'s reading prints nothing; at the planning base it prints seven paths. `python3 tools/skill_payload_budget.py` exits 0. `tests.test_toolkit_repair_contract`, `tests.test_version_consistency` and `tests.test_skill_behaviour` pass. After the release, `readlink` of the installed `toolkit-repair` resolves into this checkout. |
| BC-3 | Every refusal a chain step raises in the seven lifecycle files ends with `Next:`, or is classified with its reason. A refusal of committed lifecycle bytes is mirrored or correctable, and a new unswept raise fails the census at once. abdiag's refused cycle followed through its named route reaches `terminal` in both layouts (`OP-03`, `G-444-D4`, `P17`). | `OP-03`'s reading prints nothing; at the planning base it prints seven files. `tests.test_refusal_route_census` passes, and the seven per-file tables declare `COMPLETE = True`. `tests.test_refusal_route_chain_e2e` passes. `CHAIN_MATRIX` holds two `refusal-route` cells, one per layout, ending at `terminal`. |
| BC-4 | A consumer-sourced `CR-`, `LCR-` or `IV-` finding records its relation to the prior fixes of its class, or the census that found none, and the staged-source gate refuses one that does not (`OP-04`). | `OP-04`'s reading prints nothing; at the planning base it prints three paths. In a scratch clone, a staged source report holding a consumer-origin `CR-01` row without a `Prior fix:` clause is refused by `python3 tools/lifecycle_gate_dispatch.py --root <clone> --path <report> --execute`, and the same row with the clause passes. |
| BC-5 | `start-impl/SKILL.md` states that one attempt's waves reuse one `repair-preflight` result, and `references/execution-cost-controls.md` states how a repair cycle numbers the attempts of one pair (`OP-05`). | `OP-05`'s reading prints nothing; at the planning base it prints two paths. `python3 tools/skill_payload_budget.py` exits 0. |
| BC-6 | A consumer-defect fix carries a chain cell to `terminal` in both layouts, the census accepts no new exemption and no single-layout or short cell, and the skill states the replay on a copy of the consumer's state (`OP-06`, `G-435-Q1`, `G-435-Q2`, `G-444-D5`, `D6`). | `OP-06`'s reading prints nothing; at the planning base it prints two paths. `sorted(NO_CHAIN_SHAPE)` equals the planning base's ten keys. `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` passes. |
| BC-7 | The route's first intake ran. One committed, scoped pragmatic review in class form gives each of the six measured defect sites, the step-table claim and the nine 2026-10-09 open items exactly one disposition, and `/add-to-cycle`'s verdict on it is recorded (`OP-07`, `G-444-D9`). | The review is a `docs/audits/pragmatic-review-report-v{N}.md` committed in this cycle, and its summary counts the dispositions of all sixteen subjects. `OP-07`'s reading prints only paths the review carries as open `CR` rows, or prices and keeps. The cycle's records hold the `/add-to-cycle` verdict with its two readings. The closing outcome measures OP-07's own target separately. |
| BC-8 | The batch lands without regressions and without moving anything off a mandatory path. No test is deleted or weakened, and the release gate stays green (integrity, `G-428-Q13`). | Every command of `CLAUDE.md`'s published quality block exits 0 at that head. In the run of record, the whole-tree count is not below the guide baseline's 6,627 (`Ran 6627 tests` at `f204e94b89ddf1c012e4823b9a328f62be6e670a`, on this host). `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `git diff --quiet 0edd972e5c7f35846134ccc9488b48c1b11164a1 HEAD -- impl-guide/SKILL.md impl-verify/SKILL.md references/runtime-execution.md references/review-lifecycle.md references/finding_guard.py` exits 0. `wc -c < review-cycle/SKILL.md` prints `47791`. `git diff --diff-filter=M --name-only 0edd972e5c7f35846134ccc9488b48c1b11164a1 HEAD -- docs/audits docs/impl-guides` prints nothing. |
| BC-9 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
7. This cycle's pipeline is `direct-change`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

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
Prowadź docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-9; nie osłabiaj testów.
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
