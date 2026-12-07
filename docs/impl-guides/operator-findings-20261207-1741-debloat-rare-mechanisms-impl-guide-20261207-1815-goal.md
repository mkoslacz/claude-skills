# Goal — debloat: the not-read recovery route, append-only observation correction and active scoped outcome are removed without a legacy parser or a new deadlock, the committed history stays readable, and the orchestration-code ceiling is reset to what remains (OP-01..OP-05)

**Toolkit version:** 16.12.76
**Generated:** 2026-12-07 18:15:00
**Goal doc:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261207-1750.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`

## Goal

Three rarely used, high-maintenance mechanisms leave the toolkit — the protected `not-read-recovery` route, append-only observation correction and active scoped outcome — with no passive legacy parser and no new deadlock: a `not read` EFF closes through the ordinary EFF replan and a fresh `/outcome-review`, observation admission still refuses a bad target subset before writing, and one ordinary closing `/outcome-review` accounts for every root and effect branch. The committed history stays byte-identical and readable, every published gate stays green, and the orchestration-code ceiling is reset to what remains. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`, `OP-01` to `OP-05`.

The decisions, all recorded in `docs/specs/debloat-rare-mechanisms-20261207-1510.md` and the source's `## Brief coverage`:
- `B-05` and `B-06`: the ceiling reset and the behavioural no-deadlock test are accepted.
- `B-07`: the three removals land together in this cycle on `claude/debloat-rare-mechanisms-20261207`; merge to `main`, `./install.sh`, the version bump, `CHANGELOG.md` and any push wait for the operator's confirmation that the consumer cycle in `shortcuts_cheatsheet` reached `SUCCESS`.
- `B-08`: no passive legacy parser; `round_close.py resume` refuses a legacy correction block or a committed scoped outcome by name.
- `B-09`: measurement repair, verification-report `## Effect readings` reuse, `global_gate_resumption`, `parked_cards` / `decision_closures` and `evidence_only` stay.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only): no card or test reads, copies or changes the consumer repository.

IMPL-4 of the first guide carries an operator question: OP-05's × 1.05 rule raises the ceiling unless the removals exceed 209,552 B. BC-5 reads the rule the operator's recorded answer selects.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset;
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **IMPL-n's reading** is the named `reading:` command of that card's Definition of Done in the first guide.
- **The planning base** is `95affcb335c2f8d7f4368f59a34c80d0fa3d25e2`; **the baseline run** is the 16.12.76 release gate's 193 module records at `4e3a94ad0afa1a720dcc563237f4ce81df91f4dd`: 6,954 tests, 0 failed.

BC-4 and BC-10 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The not-read recovery route no longer exists: no module, no reference, no importer, no guard reader or phase transition, and no skill or lifecycle prose routing to it (`OP-01`, B-01). | `OP-01`'s reading prints `False False []`; at the planning base it prints `True True` and twelve importers. IMPL-1's "No route left" reading prints `0` (base `74`). |
| BC-2 | Append-only observation correction no longer exists: no module, no importer, no `correct-observation` subcommand and no `observe --demote` (`OP-02`, B-02). | `OP-02`'s reading prints `False [] False`; at the planning base `True`, three importers and `True`. IMPL-2's "No correction left" reading prints `0` (base `40`). |
| BC-3 | Active scoped outcome no longer exists: none of the named definitions and no `--scoped` literal in `tools/*.py` or `references/*.py`, no scoped admission, concurrency, closing-reuse or replay machinery, and no prose routing to it; verification-report `## Effect readings` reuse at closing stays (`OP-03`, B-03, B-09). | `OP-03`'s reading prints `[]`. IMPL-3's machinery reading prints `0 []` (base `31` pairs) and its prose reading `0` (base `94`). `grep -c -F 'reused: <verification report> at <commit>' outcome-review/SKILL.md` prints `1`. |
| BC-4 | The committed corpus stays readable, every published gate stays green, and orchestration code falls by at least the two removed modules' 95,840 B (`OP-04`, B-04). | `OP-04`'s reading prints `0` and at most `4323236` (base `0 4419076`). The gates OP-04 names — the whole-tree tests, the five coverage floors, the guard, `python3 tools/skill_payload_budget.py`, `python3 tools/context_budget_rerecord.py check`, `ruff format --check`, `ruff check` and `mypy` — exit 0 at the closing head, in the round's run of record; `shellcheck` is not installed on this host and no `.sh` file is in scope (E-14). |
| BC-5 | The orchestration-code ceiling is reset after the removals as OP-05 asks — the post-removal measurement × 1.05, rounded up to the next 1,000 B — under the rule the operator's recorded answer to the first guide's IMPL-4 decision selects (`OP-05`, B-05). | `OP-05`'s reading prints the ceiling, the measured bytes `M` and their ratio. Under answer (a) the ratio lies between 1.05 and 1.06 and the ceiling equals `-(-M*105//100000)*1000`; under (b) it equals the smaller of 4420000 and that value; under (c) it equals the answered rule's value, as the committed decision row states. `python3 tools/skill_payload_budget.py` exits 0. |
| BC-6 | No deadlock after `not read`: once a closing `/outcome-review` records `not read`, the next legal step is the ordinary EFF replan, and a fresh `/outcome-review` completes the cycle with no recovery module and no single-use claim or lock state machine (B-01, B-06). | `python3 -m unittest tests.test_round_close_effect_branch.EffectBranchResumeTests.test_a_not_read_effect_closes_through_the_ordinary_eff_replan` exits 0, `Ran 1 test`, `OK`. |
| BC-7 | No deadlock for observations: observation admission still refuses a malformed and an empty-target observation before anything is written, by tests whose bytes this cycle does not change, and `resume` meeting a legacy `## Observation metadata correction` block refuses with a reason naming it (B-02, B-08). | IMPL-2's "Pre-write validation tests unchanged" reading prints `15 True`. `python3 -m unittest tests.test_observation_targets` exits 0, its run including `test_omitted_or_incomplete_subset_refuses_before_any_write`, `test_malformed_and_duplicate_target_arguments_refuse_before_any_write` and `test_resume_refuses_a_legacy_observation_correction_block_by_name`. |
| BC-8 | No deadlock at closing: an ordinary cumulative-clean closing `/outcome-review` accounts for every root and drains every effect branch in one pass, with no scoped replay or ordering refusal reachable, and `resume` meeting a committed scoped outcome refuses with a reason naming it (B-03, B-08). | `python3 -m unittest tests.test_round_close_outcome_resume.OutcomeResumeTests.test_resume_refuses_a_committed_scoped_outcome_by_name` exits 0. `tests.test_round_close_outcome_resume`, `tests.test_round_close_effect_branch`, `tests.test_resume_closures` and `tests.test_delivery_flow_e2e` pass in the run of record. |
| BC-9 | The committed history is untouched and readable with no passive legacy parser: no committed artifact under `docs/audits` or `docs/impl-guides` is rewritten or deleted, and the guard reads this repository's two committed `Mode: scoped` reports as ordinary outcome reports (B-04, B-08). | `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `git diff --diff-filter=MD --name-only 95affcb335c2f8d7f4368f59a34c80d0fa3d25e2 HEAD -- docs/audits docs/impl-guides` prints nothing. |
| BC-10 | Integrity: the test count drops only by tests of the removed mechanisms; no test of surviving behaviour is deleted or weakened; nothing is released (B-07, `CLAUDE.md` anti-bloat rule). | In the run of record, the module set is the baseline run's 193 modules minus exactly the ten the first guide's Triage notes choice 5 names, and the test count equals 6,954 minus the tests the implementation reports list as removed (each with the removed symbol it exercised, the ten modules' 80 among them) plus the tests they list as added. `git diff --name-only 95affcb335c2f8d7f4368f59a34c80d0fa3d25e2 HEAD -- version.txt CHANGELOG.md` prints nothing, and `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-11 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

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
   Scoped outcome is opt-in only (never automatic during dirty/parked rounds; wait for cumulative
   clean closing). Only when explicitly requested after verification may a fresh scoped outcome
   measure findings whose covering cards the current report marks verified, concurrently with dirty
   repair; it binds that report as second argument, opens no effect branch, and consumes no closing root.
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
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator. This cycle requests no scoped outcome; once the first guide's IMPL-3 lands, none exists.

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
- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The 5th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 6 is `BLOCKED` before agents or an
  implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
  For this package the count drops only by tests of the removed mechanisms, as BC-10 reads it; a
  deleted test of surviving behaviour is a regression.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-goal.md według references/prototype-delivery-phase-machine.md i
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
Scoped outcome wyłącznie opt-in (nigdy automatycznie; czekaj na closing) — tylko na zlecenie,
refs z kartami verified w bieżącym raporcie (2. arg.), bez effect branch. Closing outcome dopiero po
clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-11; nie osłabiaj testów.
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
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
