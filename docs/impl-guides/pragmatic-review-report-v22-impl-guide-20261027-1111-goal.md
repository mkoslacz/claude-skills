# Goal — 16.9.0: outcome, close and launch routes, verifier probes and host hygiene (pragmatic review v22)

**Toolkit version:** 16.8.3
**Generated:** 2026-10-27 11:11:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261027-1057.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v22.md`

## Goal

16.9.0 ships with these properties:
- A closing outcome launches and is observed on the default flow with no hand step.
- A scoped outcome adds no work the closing outcome repeats.
- Recovery validation stops re-reading identical Git objects.
- Independent verification and the terminal launch from toolkit commands alone, with every gap filled and every input bound.
- A delegated wave closes in one `close-round`, its final gate running in the consumer's declared environment.
- A repair writer is told which supplement corrects its card.
- The verifier's probes resolve the tests a consumer actually keeps.
- Review guidance routes drifted prose to removal.
- The test suite stops leaking temporary directories.
- Every finding-prefix list agrees with the guard's.
- A bold `Read how:` lead is read.
- A broken Codex candidate is named.

Each property is reached by a subtraction or a narrow fix that `docs/audits/pragmatic-review-report-v22.md` priced (`CR-01`..`CR-17`, `CR-19`, `CR-20`; `docs/audits/operator-decisions-20261027-1055-v22-cycle-decisions.md#G-113`, `#G-114`).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" for BC-1 to BC-9 runs the named source findings' own `Read how` cells, as the first guide's `#### Reading at guide time` copies and expands them, at the closing verification-chain head. It compares each with its after-value. The integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A closing outcome launches and is observed on the default flow. `launch-outcome` takes its captures from `--collection` or `--capture` and refuses before any step without them, and resume's `next_action` names `--collection`. `observe --outcome` succeeds at the outcome's own commit, with no separating commit made by hand (`CR-01`, `CR-02`). | `CR-01`'s reading prints `False`; `CR-02`'s reading prints `at-head listed exit=0 err=`; the closing head's whole-tree run executes `tests.test_delivery_flow_e2e`, whose closing launches pass `--collection`. |
| BC-2 | Scoped outcomes add no duplicate work. A scoped report's non-achieved reading opens no effect branch, and the closing outcome freshly measures it. Scoped reuse reads each covering card's declared scope from the guide that owns the card, in both the missed and the needless direction (`CR-03`, `CR-04`). | `CR-03`'s reading exits 0 with its assertion `machine.outcomes.effect_pending == ()`; `CR-04`'s reading prints `own-files-changed missed=[] needless=[]` and its second arm `replan-file-changed missed=[] needless=[]`. |
| BC-3 | One recovery validation reads each immutable Git object once: asystent-2's `open` makes far fewer Git calls and prints a byte-identical table (`CR-05`). | `CR-05`'s reading over asystent-2 at `d04f4a2367269491d55b3134c758e83fef7782a9` prints `calls=` at most `1746` (from `3232`) with `stdout_sha256_16=00f06dd240bf2bdb`. |
| BC-4 | Independent verification launches from toolkit commands alone. `launch-verify` fills the leading gap itself and binds `--attempt-context` under a `docs/plumbrule/` root. The terminal fills its trailing lifecycle-only gap. `report-kit` lists exactly the attempt's cards (`CR-06`, `CR-07`, `CR-09`). | On asystent-2 clones at the pinned commits: `CR-06`'s reading reads `before-verifier` `exit` `0`; `CR-07`'s reading reads `collect` `exit` `0`; `CR-09`'s reading prints `card ids: 14` with IMPL-166 listed 0 times. |
| BC-5 | A delegated wave closes in one `close-round`. Each `--with-run` sibling is retained in the same retain step. An integrator row pair of `test` plus `no-test-owed` is admitted. The final gate runs in a declared overlay of the consumer's ignored environment (`CR-08`, `CR-10`, `CR-13`). | `CR-08`'s reading exits 0; `CR-10`'s reading exits 0; `CR-13`'s reading on asystent-2 at `db10e97593d328cd56ade2a3a58bd02980f30beb` reads `last_line` `RESULT: PASS — 7 of 7 stages passed`. |
| BC-6 | A repair writer's brief names the measurement-repair supplement that corrects its card, and the supplement route names the heading its parser reads (`CR-11`, `CR-12`). | `CR-11`'s reading counts `1` line naming the supplement basename, with its negative control `1`; `CR-12`'s reading prints `1`, with its negative control `2`. |
| BC-7 | The verifier's managed probes resolve tests a consumer keeps outside `tests/` and Node `.ts` tests, while a typo prediction is still refused (`CR-14`). | `CR-14`'s reading over asystent-2 at `fc914ba9a14bcae98061c60002e9bb6dc73f1fe8` prints `predicted-test-unknown` counts `0/0/0/0` and `1` for `control-typo.json`. |
| BC-8 | Readers and review guidance agree with what the toolkit and its consumers write. Review area 9 routes drifted orienting prose to removal. Every finding-prefix list agrees with `finding_guard`'s, with `PROD` admitted. A bold `Read how:` lead and the template's absent-row sentence are read, and only a genuinely cut command is called cut (`CR-15`, `CR-17`, `CR-19`). | `CR-15`'s reading prints `area 9 routes volatile prose to removal: True`; `CR-17`'s reading reads the `valid PROD` row `exit 0` and its census prints `disagreeing copies: 0`; `CR-19`'s reading prints row IMPL-1 `guide_readings: manual`, with only IMPL-5 flagged as cut. |
| BC-9 | The test suite leaves no temporary directories behind, and a broken Codex candidate is named with its exit and first stderr line (`CR-16`, `CR-20`). | `CR-16`'s reading prints `protected-verifier dirs: 0`; `CR-20`'s reading prints a `refusal:` line containing `(exit 134: dyld[1]: Library not loaded` and a candidate path ending `/npm/codex:`. |
| BC-10 | The batch lands without regressions: no test is deleted without a named surviving test or weakened, the context figures are re-recorded, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide base's 5,769, which is `Ran 5766 tests` at `09075ddc2985c09bc1571920af2cb05dd9a94ab0` plus the three test methods `0b2a44c0` and `2f132ea3` add. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, `tests.test_skill_behaviour` among them, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |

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
   as its second argument and adds ordinary EFF work without consuming any closing root.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head. Queued
   scoped EFF stays open for ordinary effect work after the original roots are accounted for. Join
   pending scoped runs before entering closing so every emitted EFF is retained.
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
Prowadź docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-goal.md według references/prototype-delivery-phase-machine.md i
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
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w bieżącym raporcie (drugi
argument), równolegle z repair; EFF zwykły. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-10; nie osłabiaj testów.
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
