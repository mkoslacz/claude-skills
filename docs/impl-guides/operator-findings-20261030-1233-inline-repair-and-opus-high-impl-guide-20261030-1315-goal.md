# Goal — 16.10.0: inline trivial repairs, Opus 5.5 at `high` outside planning, and two Litoralul consumer defects

**Toolkit version:** 16.9.0
**Generated:** 2026-10-30 13:15:00
**Goal doc:** `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261030-1410.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md`, `docs/audits/pragmatic-review-report-v33.md`

## Goal

16.10.0 ships an orchestrator that repairs a one-line fix or a single missing test in place, under a bound the finding guard checks and a targeted gate before the commit, Opus 5.5 at `high` on every route except the two planning owners, which keep `max`, and the two Litoralul consumer defects fixed, and this cycle itself ends at `cycle_complete: true` (`docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md` B-01, B-02, B-04 and B-05; `docs/audits/pragmatic-review-report-v33.md`; `docs/audits/operator-decisions-20261030-1405-root1-choices-and-v33-admission.md#G-129` to `#G-138`).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" for BC-1 to BC-5 runs the named source finding's own `Read how` cell (copied verbatim into the first guide's `#### Reading at guide time`) at the closing verification-chain head, from the toolkit repository root, and compares it with its after-value; root 1's readings run under the published gate's interpreter.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | An orchestrator's in-place repair of a one-line fix or one missing test closes its finding through an ordinary `landed` row, while a trailered commit outside the bound, touching a file the finding does not name, or repeating an inline attempt cannot close one, and an operator's ordinary `landed` row closes as before (`OP-01`). | `OP-01`'s reading prints `line-fix=closed; missing-test=closed; over-bound=refused; foreign-file=refused; second-attempt=refused; operator=closed`, and its `--controls` run prints `control-no-decision=open; control-unresolvable=refused`. |
| BC-2 | Every Claude route outside planning resolves or admits Opus 5.5 only at `high` — the protected verifier and outcome owner, the signer's floor, the `high`-tier writer, the promoted rung, semantic review, synthesis, the gate owner and a new terminal owner — while a retained `xhigh` or `max` owner stays readable at the floor it launched under (`OP-02`). | `OP-02`'s reading prints exactly its after-value: `other cardless: semantic-review=opus:high synthesis=opus:high gates-owner=opus:high; writer: high-default=opus:high standard-promoted=opus:high standard-default=sonnet:high; verifier/outcome admit (opus): judged-standard=[high] judged-high=[high]; signer: floor=opus:high card-map=sonnet:high; terminal new launch: promoted=opus:high default=opus:high; terminal retained opus (promoted): high=allowed xhigh=allowed max=allowed; terminal retained opus (default): high=allowed xhigh=refused max=allowed`. As a production observation, not this criterion's verdict, this cycle's own `launch-verify`, `launch-outcome` and `report-kit` records carry no Opus effort other than `high`. |
| BC-3 | The two planning owners, `/operator-brief` and `/impl-guide`, resolve Opus 5.5 at `max` on both planning variants, and no other route gains `max` (`OP-03`). | `OP-03`'s reading prints `planning: default=opus:max high=opus:max`, and BC-2's reading shows no `max` outside planning. |
| BC-4 | A source report whose `Read how` reaches its observable through an undeclared `php -r` regular expression is refused by the staged gate's proxy reader, while a declared or structural `php` reading passes (`CR-01`). | v33 `CR-01`'s reading prints a one-element list naming `x.md#OP-01` whose reason names `php -r` calling `preg_*`, a regular-expression match. |
| BC-5 | A closing-outcome accounting whose provenance cites the cycle ledger is still accepted by `resume` after the observation that admitted it is committed, and a digest no committed ledger version holds is still refused (`CR-02`). | v33 `CR-02`'s reading, `python3 -m unittest tests.test_round_close_effect_branch.EffectBranchResumeTests.test_accounting_citing_the_ledger_survives_the_observation_it_admits`, exits 0 with `OK`. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,811 (`Ran 5811 tests` at `dce77556d1d220d3d1902c6d211333820c86f9ae`); every command of `CLAUDE.md`'s published quality block exits 0 at that head; `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with every closing outcome as `--outcome` and its `--outcome-accounting`, at the closing head prints `"cycle_complete": true`. |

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
Prowadź docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-7; nie osłabiaj testów.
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
