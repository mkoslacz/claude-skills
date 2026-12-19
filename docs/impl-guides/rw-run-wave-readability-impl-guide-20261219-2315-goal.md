# Goal — run-wave readability: per-wave stage rows and per-agent report files

**Toolkit version:** 16.12.97
**Generated:** 2026-12-19 23:15:00 CET
**Goal doc:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md`
**First guide:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261219-2315.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md`

## Goal

During a wave, an operator or a read-only reader learns from the committed stage table alone which guide, which wave of how many, which run directory and dispatch, and whether that wave is launched or collected. Each writer's final report also lands in `<run_dir>/reports/<agent-slug>.md` once that writer finishes, and none of it can change a run's outcome.

## Business acceptance criteria

These criteria are goal-level and immutable for the whole loop; per-card DoD is verified by `impl-verify`. Exercise the real entry points (`wave_driver.py prepare` and `close-round`, `inner_redispatch.py --reserve`, `round_close.py stage-row` and `observe`, `tools/workflow_codex.sh`) on the toolkit's own fixtures and synthetic repositories. Measure each source reading at the closing verification head and check the resulting behaviour independently.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | When `prepare` reserves wave *k* of a cycle guide whose ledger has its paired `-stages-` table, the one reservation commit carries the guide's row with ``**in flight** — wave k of n launched · dispatch `<dispatch>` · run `<run directory>` ``. Without a table, with a foreign or uncommitted table, after `impl` reads `done` (operator answer B), on a retried `prepare`, and for `--reserve` and hunt reservations, the reservation commits the ledger alone. `prepare`'s outcome is then unchanged and its JSON names any skipped row. | The OP-01 reading prints `stage_table_in_reservation_commit` `True` and the launched cell naming `wave 1 of 2`, dispatch `rw-run-1` and the run directory. Read each skip case's reservation commit with `git show --name-only` and compare `prepare`'s exit status and launch artifacts with the same run without a table. |
| BC-2 | When `close-round` for wave *k* exits 0, its last act appends the same guide's ``… wave k of n collected …`` row in one commit that touches only the stage table. A repeated close commits nothing, and any failure leaves the table at its committed bytes with the close's status unchanged and the skip named. The `prepare` a non-final close hands over is accepted at the base it names. | The OP-02 reading prints the collected cell naming `wave 1 of 2`, dispatch `rw-run-1` and the run directory. On the two-wave delivery-flow chain, count one stage-table-only commit per `ok` close and run `prepare` at the handed base. Force a commit refusal and compare table bytes, index and status. Repeat a close and count commits. |
| BC-3 | Read alone, the stage table shows the whole wave history of a two-wave attempt: launched, collected, launched, collected. The final close still exits `ok` (A-01), and the rest of the chain proceeds: implementation report, `launch-verify`, `observe`, `resume` and closing outcome. The cell keeps the one-way order: `STAGE_STATUS_SHAPE` admits exactly the suffix and no new status word or column, in-flight → in-flight moves are admitted, and `done` → in flight is refused. | Drive the delivery-flow two-wave chain through `launch-verify` and closing outcome and read the table's rows for the guide. Feed `round_close.py stage-row` the malformed variants (`wave 0`, a missing `dispatch` or `run` part, an unknown state, trailing text, a suffixed `**owed**`) and a `done` → in-flight move, and read each exit status. |
| BC-4 | `prepare` creates `<run_dir>/reports/`. Every Claude writer's brief tells it to write its own final report verbatim to its absolute `<run_dir>/reports/<slug>.md` before returning, and to skip that write if refused. The brief names this file as the only exception to its owned paths. A delegated Codex executor's brief names no such path. `collect`, `close-round`, readiness and verification never read `reports/`. | The OP-03 reading prints `{'reports_dir': True, 'brief_lacks_own_report_path': False}`, and its negative control still reads `False` for the stand-in brief. On a two-agent wave, extract each brief's report path and compare it with its own slug. Check that `validate_writer_call` admits every call. Close a run whose `reports/` holds unrelated bytes or is missing, and compare status and `collect.json` with an untouched run. |
| BC-5 | Right after a delegated Codex executor's `.out` and `.done` are published, by the wrapper, by `run-wave` for a gone wrapper, or by `rebind`, `<run_dir>/reports/<record stem>.md` holds the same bytes. A failing copy leaves the wrapper's exit status, stdout and receipt unchanged. | The OP-04 reading prints `report_copy` `equal`, with `wrapper_exit` `0` and `out_published` `True`. Obstruct `reports` and compare exit status, stdout, `.out` and `.done` bytes. Drive the gone-wrapper branch and `rebind`, and compare each copy with the latest `.out`. |

Every criterion also requires the complete published local block in `CLAUDE.md` to pass. Keep every `SKILL.md` within the 48,000 B target with no headroom warning from `python3 tools/skill_payload_budget.py`, and orchestration code within the unchanged 4,420,000 B cap. The integration writer records context figures once. No test or coverage floor may weaken, and the test count may not drop below the 7,517 tests in 196 modules measured at `cabd91e7c737d937b35bcb74323043ef017e8281`. Deliver only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpvejufv0b/rw` on `claude/rw-run-wave-readability-20261219`. Add no status file, store, registry, sidecar, column, status word, CLI flag or spec field. Leave `version.txt`, `CHANGELOG.md`, `main`, consumer repositories and the operator's status line untouched: no push, tag, release or `./install.sh`. The operator's minor release class (source E-01) belongs to the separate release act. Whether a live Claude writer lands its report file (source A-02) stays an operator observation on the first live Claude wave after release, never a criterion of this loop.

## Loop playbook

1. A `delivery_round` is one `/start-impl` attempt plus its fresh independent verification. Derive the legal next phase with `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`, and admit the exact guide and cards through `begin_implementation_attempt` before any writer. Waves, observations, planning, report acceptance and outcomes consume no round.
2. Start with `/start-impl docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md`; writers launch only through `tools/wave_driver.py prepare` and the Workflow tool. Verify only a newer exact report with `/impl-verify <guide> <exact-impl-report>`. Repair cumulatively dirty cards on the same guide with `/start-impl <guide> <repair-IDs> <exact-verify-report>`, preserving every open IV in `O(n)` and the next verification. Once clean, plan any remaining target IV from its exact report. Every IV or EFF guide copies this Goal doc, First guide, Parent cycle, severity floor and Start profile, without `--runtime-profile promoted`.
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
Prowadź docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md według references/prototype-delivery-phase-machine.md i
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
