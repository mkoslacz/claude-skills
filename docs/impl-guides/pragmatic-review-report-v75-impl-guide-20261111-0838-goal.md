# Goal — 16.12.10: verification preflight asks resume's measurement-check question, an unverified card's own-reader check is not owed, the Evidence-cell reader agrees with its written rule, and closing outcomes replay in root order whatever their commit order (pragmatic reviews v75, v76 and v77)

**Toolkit version:** 16.12.9
**Generated:** 2026-11-11 09:30:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261111-0838.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v75.md`, `docs/audits/pragmatic-review-report-v76.md`, `docs/audits/pragmatic-review-report-v77.md`

## Goal

16.12.10 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- One rule, `measurement_check_violation` in the phase contract, decides for both `resume` and verification draft preflight which checks a verification owes its attempt's measurement corrections. A dirty card's own-reader check is owed only by the verification that marks that card `verified`; dependency and historical checks are owed at once; a check naming no admitted correction refuses. So preflight refuses, naming the table it owes, a draft that `resume` would refuse, and a verification that leaves the corrected card unverified is accepted without the check.
- The staged report reader dates a card Evidence cell's mapping by any span equal to the report's own commit, and admits mappings beyond the guide's readings. A protected verifier's unedited cell then publishes without a transport edit, while a cell naming no commit or only foreign ones, a partial dict and a dropped or reordered reading are still refused.
- `resume` replays the closing outcomes of one verification head in root order, whatever order they were committed in, and an unnamed second closing report of a named root stays out of the replay when it emits no finding. The 16.12.8 cycle reaches `cycle_complete: true` through `resume` (G-212).
- No consumer repository is written by this delivery. The consumer's immutable round-3 verification replays under the shipped toolkit in the coordinator's clone of it.

The roots, in order, are:
- `docs/audits/pragmatic-review-report-v75.md` (`CR-01`, `CR-02`);
- `docs/audits/pragmatic-review-report-v76.md` (`CR-01`);
- `docs/audits/pragmatic-review-report-v77.md` (`CR-01`, `CR-02`).

`docs/audits/operator-decisions-20261111-0752-guide-me-and-16-12-10-scope.md#G-214` sets one 16.12.10 guide over v75 and the two reviews of G-208 and G-212, with v75 `CR-01` and `CR-02` admitted into it, delivered, verified and released under G-162. G-213 approves v75 `CR-02` as proposed. G-208 and G-212 ask for v76 and v77, each delivered in 16.12.10, and G-212 then closes the 16.12.8 cycle by `resume` and `evidence_retention close`. They rest on Mateusz's answers of 2026-11-11. The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). BC-1 to BC-6 are compared with the values the first guide's IMPL-1 to IMPL-5 state. BC-7 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Verification draft preflight refuses what `resume` refuses (v75 `CR-01`, production effect). A draft that marks the corrected card `verified` without its `## Repair measurement verification` row gets one measurement-check error, and the same draft with the checked row gets none. | v75 `CR-01`'s reading, which the first guide's IMPL-2 `#### Reading at guide time` copies verbatim, prints `1`, and its declared negative control prints `0`. `python3 -m unittest tests.test_measurement_corrections.VerificationDraftMeasurementCheckTests` prints `OK` (`Ran 3 tests`). |
| BC-2 | A verification that leaves the corrected card unverified is accepted without its check, one that verifies the card without it is refused, and dependency and historical checks stay owed at once (v75 `CR-02`, production effect at fixture level). | v75 `CR-02`'s reading, which the first guide's IMPL-1 copies verbatim, prints `VERIFY_DIRTY`. `python3 -m unittest tests.test_review_cycle_phase_contract.DirtyMeasurementRepairTests tests.test_reader_dependencies.VerifiedOwnerTransitionTests tests.test_historical_reader_corrections.HistoricalReaderTransitionTests` prints `OK` (`Ran 8 tests`). |
| BC-3 | The consumer's immutable round-3 verification replays under the shipped toolkit (v75, production effect at the consumer's cycle). | The closing outcome owner of `docs/audits/pragmatic-review-report-v75.md` runs the first guide's IMPL-1 consumer `resume` at the closing head and records, beside `CR-02`'s verdict, exit 0 with `"phase": "verify dirty"`, `"next_attempt": 4`, `"spent_rounds": 3` and `"round_bound": 8`. The round's implementation report records the integration owner's `observe` over a fresh clone at `ede8bfb9`, exit 0. |
| BC-4 | The 16.12.8 protected verifier's unedited draft passes the Evidence-cell reader, and the reader still refuses every recorded failure it exists for (v76 `CR-01`, production effect). | v76 `CR-01`'s reading, which the first guide's IMPL-3 copies verbatim, prints `cbe4a966 0`. `python3 -m unittest tests.test_report_content_contract.CardResultReadingTests tests.test_report_content_contract.CardResultCellTerminationTests` prints `OK` (`Ran 17 tests`). |
| BC-5 | Closing outcomes of one head committed out of root order, or in one commit, replay in root order, and the argument list still gives root order (v77 `CR-01`, production effect). | The closing outcome owner of `docs/audits/pragmatic-review-report-v77.md` runs the first guide's IMPL-4 first reading lead and records, beside `CR-01`'s verdict, the printed line `0 True`. `python3 -m unittest tests.test_round_close_outcome_resume.ClosingOutcomeCommitOrderTests` prints `OK` (`Ran 3 tests`). |
| BC-6 | The 16.12.8 cycle completes through `resume` with its two `-2003` closing outcomes named and the v72 rerun unnamed (v77 `CR-02`, production effect, G-212). | The same owner re-runs `CR-02`'s reading, which exits 0 with `"cycle_complete": true`, and records, beside the verdict, the line the first guide's IMPL-5 first reading lead prints: `0 True`. |
| BC-7 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,975 (`Ran 5975 tests` at `289ee6d853e51cae9cb0d9afcc175b8c5f088216`, the 16.12.9 release gate; no path under `tests/`, `tools/` or `references/` changed from it to the planning base `64511bb3691f169979518fe2ec5eb6c55adac4dc`). Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-8 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the three closing outcomes as `--outcome` in root order and their `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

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
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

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
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838-goal.md według references/prototype-delivery-phase-machine.md i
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
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
