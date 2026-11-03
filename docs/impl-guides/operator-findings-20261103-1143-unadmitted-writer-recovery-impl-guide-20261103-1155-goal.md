# Goal — 16.12.0: an operator-decided recovery for a delivered card whose writer left no record, and four reviews of refusal and display texts

**Toolkit version:** 16.11.1
**Generated:** 2026-11-03 12:47:00
**Goal doc:** `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261103-1155.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md`, `docs/audits/pragmatic-review-report-v43.md`, `docs/audits/pragmatic-review-report-v44.md`, `docs/audits/pragmatic-review-report-v45.md`, `docs/audits/pragmatic-review-report-v46.md`

## Goal

16.12.0 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- A card whose bytes are committed and gated, but whose writer left no record, has one discouraged exit. The operator commits an act naming its cards and commits, `round_evidence.py capture --unadmitted` turns them into one ordinary capture, and the round reaches an admitted verifier launch with no writer re-run and no product byte changed.
- That route refuses by name, before writing anything, outside its act, its derived range, its cards' declared scope, one recovery per card per guide, and writers only. It is named only after the ordinary routes.
- The implementation report states each recovered card as `unadmitted-writer`, with tier, model, effort and cost `unknown`, and the staged gate refuses a report that omits it. `progress`, `resume` and the terminal print it. A recovery spends no delivery round, and the recovered card closes by the ordinary verdict.
- Seven consumer-reported refusal and display texts name their real remedy, and `sweep --repo` reads its repository's roots from any working directory.

The roots are `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md` (`OP-01`..`OP-05`), `docs/audits/pragmatic-review-report-v43.md` (`CR-01`..`CR-03`), `docs/audits/pragmatic-review-report-v44.md` (`CR-01`, `CR-02`), `docs/audits/pragmatic-review-report-v45.md` (`CR-01`, `CR-02`) and `docs/audits/pragmatic-review-report-v46.md` (`CR-01`). They are admitted together by `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#G-155`, and delegated under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Most "How to verify" cells run a named source finding's own `Read how` cell, which the first guide's `#### Reading at guide time` copies verbatim. It runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter, and is compared with the after-value the first guide's card states. BC-6 reads root 1's closing outcome report.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A card whose bytes were committed outside `prepare`, plus a committed operator act, reaches an admitted verifier launch through `capture --unadmitted`, with no writer re-run and no product byte changed (`OP-01`). | `OP-01`'s reading prints `OK`. |
| BC-2 | The route refuses by name, before writing anything, in each of these cases (`OP-02`): no committed act names exactly its cards and commits; a commit lies outside the derived base..HEAD range; a path lies outside the cards' declared scope, as the operator's answer to the first guide's IMPL-2 defines it; the card was already recovered in the same guide; or the capture is asked to stand for a protected owner's evidence. | `OP-02`'s reading prints `OK`. |
| BC-3 | The implementation report states `unadmitted-writer` for each recovered card, with tier, model, effort and cost `unknown`. The staged gate and before-verifier readiness refuse a report that omits it, and `progress`, `resume` and the terminal print it (`OP-03`). | `OP-03`'s reading prints `OK`. |
| BC-4 | A recovery spends no delivery round. A recovered card the verifier passes is `verified`, and one it fails is an ordinary `partial` or `failed` (`OP-04`). | `OP-04`'s reading prints `OK`. |
| BC-5 | `missing card receipts` names the ordinary routes before the recovery, and calls the recovery a last resort that needs an operator decision (`OP-05`). | `OP-05`'s reading prints `OK`. |
| BC-6 | The route is run once on the consumer's real history, `szallasappsource` branch `claude/nop-figma-parity-20261102` for `IMPL-05`..`IMPL-14`, in a disposable `git clone --shared` copy under this project's work root. This is a production observation recorded beside `OP-01`'s verdict, never its basis. | Root 1's closing outcome report carries the consumer reading the first guide's `## Triage notes` specifies: the tip, every command with its exit status, per wave the cards its collection receipts or the refusal verbatim, the product-diff exit status, and no writer launched. If the branch is unreadable, it carries `unavailable — claude/nop-figma-parity-20261102 unreadable` instead (A-01). It is reported to the operator and is never a pass or fail threshold for `OP-01`. |
| BC-7 | An executor act whose Delegation scope cell is not exactly `economy+standard` or `all` is refused by naming the cell it read, while a tier outside the scope keeps the tier message (v43 `CR-01`). | v43 `CR-01`'s reading prints `OK`. |
| BC-8 | A launch without `execution_budget` on a cycle guide is refused with a message naming `references/execution-cost-controls.md` `### Internal redispatch bound` (v43 `CR-02`). | v43 `CR-02`'s reading prints `OK`. |
| BC-9 | `progress` prints the toolkit's version, never the target repository's (v43 `CR-03`). | v43 `CR-03`'s reading prints `OK`. |
| BC-10 | `sweep --repo X` without `--root`, run from outside X, reads X's work-root `evidence` and `waves` roots (v44 `CR-01`). | v44 `CR-01`'s reading prints `OK`. |
| BC-11 | A prune against an upstream ref that does not exist names `--upstream` (v44 `CR-02`). | v44 `CR-02`'s reading prints `OK`. |
| BC-12 | A delegated workspace left with uncommitted paths is refused with a message naming that workspace and the ignore route (v45 `CR-01`). | v45 `CR-01`'s reading prints `OK`. |
| BC-13 | `refresh` after a `claude` call that exits 0 and leaves no fresh catalogue refuses without telling the operator to run `refresh` (v45 `CR-02`). | v45 `CR-02`'s reading prints `OK`. |
| BC-14 | `close` with a resume record whose `cycle_complete` is not `true` refuses, changes nothing, and names the hand-written `Evidence status: closed` line (v46 `CR-01`). | v46 `CR-01`'s reading prints `OK`. |
| BC-15 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,897 (`Ran 5897 tests` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`). Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-16 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with every closing outcome as `--outcome` and its `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-16; nie osłabiaj testów.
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
