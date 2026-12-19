# Goal — run-state readability and two refusal wordings

**Toolkit version:** 16.12.96
**Generated:** 2026-12-19 15:00:00 CET
**Goal doc:** `docs/impl-guides/rs-run-state-readability-impl-guide-20261219-1500-goal.md`
**First guide:** `docs/impl-guides/rs-run-state-readability-impl-guide-20261219-1500.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261219-1443.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md`

## Goal

An operator or a read-only reader takes a cycle's effective round bound, its stage-table close and a closed terminator value from the durable run state, and a signer or caller following the toolkit's own text reaches the lawful route instead of a refusal.

## Business acceptance criteria

These criteria are goal-level and immutable for the whole loop; per-card DoD is verified by `impl-verify`. Exercise the real entry points on synthetic repositories and fixture packages. Measure each source reading at the closing verification head and check the resulting behaviour independently.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A signer following the signer brief records each wave's gate exit status in a form `round_close.py draft` admits. The brief, the implementation-report template and both preflight readers agree. | OP-01 prints `{'forbids_parenthetical': False, 'names_template_form': True}`. Render the signer brief through `report_kit.generate` on a fixture and feed every `wave N: …` example it carries to `report_preflight.wave_gate_record_defects` under the published field label: each returns `[]`, and a bare `wave 1: 0` still returns its defect. `git diff 1e4f6b0465e789d7b55f06cf0482cc83109f6c16 -- start-impl/SKILL.md tools/report_preflight.py` is empty. |
| BC-2 | A caller refused for an entering `EFF-nn` that no replayed closing outcome emitted is told the lawful route in its own command form, and following it admits the EFF. The refusal text and every IV or OP refusal stay unchanged. | OP-02 prints a route carrying `--outcome <closing report> --outcome-accounting <accounting.json>`. On a fixture cycle, run `observe` and `resume` without `--outcome` and read each refusal's route with `refusal_route.untail`: an `observe` route and a `resume` route. Rerun with the closing report and its accounting and see exit 0 with the EFF entered. An entering `OP-` or `IV-` ref without evidence still reads no route. |
| BC-3 | After an operator budget amendment, a read-only reader takes the effective round bound from one fixed column of the newest ledger row. `ledger-init`'s `O(0)` row records the Goal's bound, and a ledger written with the twelve-column table keeps observing and replaying. | OP-03 prints `observe_exit` 0 and exactly one column holding `7`. Run `ledger-init` on a fixture package and read the `O(0)` bound. Observe with two ordered amendments and read the raised bound. Observe and `resume` a twelve-column ledger and confirm its new row keeps twelve cells. |
| BC-4 | The ledger's Terminator cell takes only the phase contract's closed vocabulary: `none`, `success` and each stop reason. Any other `--terminator` is refused with exit 1 before any write, with a `Next:` naming the admitted values, while committed rows with other spellings still replay. | OP-05 prints `{'none': 0, 'stall. BLOCKED at K=2': 1}`. Drive `observe` with every admitted value and with `continue`, `floor met` and `gate (BLOCKED)`; compare exit statuses, ledger and snapshot bytes before and after, and the refusal's route by `untail`. Replay a fixture ledger whose committed rows carry free-text terminators. Read the skill's one reconciliation sentence against the contract's constant. |
| BC-5 | Recording a terminator closes the stage table: the step that records it appends the current guide's closing row carrying that terminator, and a resumed run's next stage row carries `none` and keeps the one-way order. Four-column tables and ledgers without a stage table keep working. | OP-04 prints the four stage columns plus `Terminator`. On a `ledger-init` fixture, observe `stall` and read the stage table's last row; lift the stop with a budget amendment and run `stage-row` forward. Drive a four-column table and a ledger with no stage table through the same observation and compare bytes. |

Every criterion also requires the complete published local block in `CLAUDE.md` to pass. Keep `review-cycle/SKILL.md` at or below 47,500 B with every `SKILL.md` within the 48,000 B target, `python3 tools/skill_payload_budget.py` printing no headroom warning, and orchestration code within the unchanged 4,420,000 B cap. Record context figures once by the integration writer. No test or coverage floor may weaken, and the test count may not drop below the 7,474 tests in 196 modules measured at `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`. Deliver only in `/Users/botmateusz/workspaces/claude/claude-skills-rs` on `claude/rs-run-state-readability-20261219`, with no new state store, registry or sidecar. Leave `version.txt`, `CHANGELOG.md`, `main`, consumer repositories and the operator's status line untouched: no push, tag, release or `./install.sh`. The terminator report names whether IMPL-4's narrower `--terminator` input needs more than a patch version, for the operator's release decision.

## Loop playbook

1. A `delivery_round` is one `/start-impl` attempt plus its fresh independent verification. Derive the legal next phase with `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`, and admit the exact guide and cards through `begin_implementation_attempt` before any writer. Waves, observations, planning, report acceptance and outcomes consume no round.
2. Start with `/start-impl docs/impl-guides/rs-run-state-readability-impl-guide-20261219-1500.md`; writers launch only through `tools/wave_driver.py` and the Workflow tool. Verify only a newer exact report with `/impl-verify <guide> <exact-impl-report>`. Repair cumulatively dirty cards on the same guide with `/start-impl <guide> <repair-IDs> <exact-verify-report>`, preserving every open IV in `O(n)` and the next verification. Once clean, plan any remaining target IV from its exact report. Every IV or EFF guide copies this Goal doc, First guide, Parent cycle, severity floor and Start profile, without `--runtime-profile promoted`.
3. Closing outcome needs a clean cumulative chain, an empty target OP/IV/EFF subset for the current branch and complete global checks. Run `/outcome-review <current-source> <verification_chain_head>` in a fresh session against that head, and drain emitted effects in order, each replacing only its own branch head. Every verifier and outcome owner is a fresh no-history agent with explicit model and effort, the validated stable prefix and the original evidence.
4. Before success, record the complete BC pass/fail table with green regression, quality and holistic checks, all roots measured and empty target and effect queues.

## Durable evidence and guardrails

Persist each full phase snapshot, package identity, BC and test-count evidence, routing, admission, gate results, target deltas and costs in the authoritative report or ledger. After the staged-role check, commit and digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`, counting the full cycle union and its open subset.

Round 5 may complete its verification and outcomes; attempt 6 is BLOCKED before agents. So are two consecutive globally empty `left(n)` observations, zero implemented cards, weakened tests, a falling test count, incomplete checks, unavailable independent or protected execution, a scope change, recurrence or paperwork stops, a version bump and any unresolved operator decision. A blocked run keeps the immutable handover and cannot succeed.

At SUCCESS or BLOCKED write the accumulated terminal ledger exactly once, check its staged role, commit and digest it. Ordinary closure is the exact `"cycle_complete":true` from `round_close.py resume`; only an explicit operator request calls for the protected frozen v1 attestation and the matched line from `terminal_goal_handoff`.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

`Iter` is an `O(n)` observation, not a `delivery_round`.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/rs-run-state-readability-impl-guide-20261219-1500-goal.md według references/prototype-delivery-phase-machine.md i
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
Closing outcome dopiero po
clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Zapisz pass/fail BC-1..BC-5; nie osłabiaj testów.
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
