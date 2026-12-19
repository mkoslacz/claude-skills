# Goal — B-18 subtractive simplification and deduplication

**Toolkit version:** 16.12.96
**Generated:** 2026-12-19 17:30:00 CET
**Goal doc:** `docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730-goal.md`
**First guide:** `docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261219-1730.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md`

## Goal

The four friction points from 2026-12-19 stop recurring because the code that caused them shrinks, not because exceptions are layered on it. A Claude caller reaches its guardian without a permission-mode list. Relative wave-driver paths commit from any worktree. One canonical reader serves Global-gate resumption acts, and a multi-`Source` replan guide is refused with its exact cause and a route to take.

## Business acceptance criteria

These criteria are goal-level and immutable for the whole loop; per-card DoD is verified by `impl-verify`. Exercise the real entry points against temporary fixtures and repositories, never a live guardian session, inbox or consumer repository. Measure each source reading at the closing verification head and check the resulting behaviour independently.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A Claude caller whose transcript omits `permissionMode`, or carries any string, is admitted by the guardian bridge on `sessionId` and cwd alone. A mismatched `sessionId` is still refused. A Claude → Codex launch without an observed `bypassPermissions` still refuses before any tmux call, and every Codex coordinate check is unchanged. `references/guardian-mode.md` §5 says so, with no mode list. | OP-01 prints `True True [] ''`. Drive `guardian_host.py start`, `send` and `read` through the wrapper for a Claude transcript with no `permissionMode`, with `auto`, with an unknown string and with `bypassPermissions`, under `guardian.runtime` unset, `claude` and `codex`. Read the tmux argv or its absence. Replay a mismatched `sessionId` and the existing Codex refusals. |
| BC-2 | `wave_driver.py close-round` and `close` given a relative `--records-root` and `--message-file` hand both on as absolute paths resolved against the caller's working directory. A writer-worktree commit therefore never fails with `COMMIT_MESSAGE_MISSING` for a relative path, and absolute or omitted values behave as before. | OP-02 prints `True True True`. From a temporary working directory, run `main()` for `close-round` and `close` with relative, absolute and omitted values, with the close functions patched. Compare the received paths with `(cwd / value).resolve()`. Confirm `_records_root` resolves the same way for `prepare`, `retain` and `launch-outcome`. |
| BC-3 | `round_close.py progress` renders a round named by a canonical `## RESUME-nn` pre-verify act as stopped (`0 running`, "no round is running"). It ignores a `### RESUME-nn — title` bulleted act. `global_gate_resumption.read` keeps every refusal, and the display shares its section and field extraction. `tools/round_close.py` no longer carries `_act_field`, and `_pre_verify_stopped` is at most 20 lines. | OP-03 prints `True True True`. Render the completed and in-progress fixtures with the canonical act, the bulleted act, a `Blocked verification` naming a report, and no act. Read the rounds row, ELI5, `Rounds detail:`, `spent_rounds` and `next_attempt`. Run `tests.test_global_gate_resumption` unchanged. |
| BC-4 | Resuming a non-First Goal-package guide whose header names more than one `Source` refuses with a `RoundCloseError` naming the single-`Source` rule. The refusal ends with a `Next: /impl-guide …` route, never `Next: none` and never the generic `verification must name the exact current guide` message. The staged guide gate reports the same refusal before commit, and single-`Source` replans and multi-source First guides resume as before. | OP-04 prints such a message. Read its route with `refusal_route.untail`. Resume the same fixture with a single verification `Source`, and a First guide with two Sources. Run `prospective_replan_errors` on the staged two-`Source` guide. Run `tests.test_refusal_route_census`. |

Every criterion also requires the complete published local block in `CLAUDE.md` to pass. `tools/round_close.py` and `tools/guardian_host.py` must each end below their line counts at `fff1f2d30415097c4cd67bb62ccf77aaed179153` (10,907 and 718), and `git diff --numstat` from that commit over `tools/` must add no more lines than it deletes. Orchestration code stays within the unchanged 4,420,000 B cap and every `SKILL.md` within 48,000 B. No allowlist, flag, fallback dialect, sidecar or state store is added, no test or coverage floor may weaken, and the test count may not drop below the 7,501 tests in 196 modules measured at `fff1f2d30415097c4cd67bb62ccf77aaed179153`. Deliver only on `claude/b18-simplification-and-dedup-20261219` in `/Users/botmateusz/workspaces/claude/claude-skills-b18`. Leave `version.txt`, `CHANGELOG.md`, `main` and consumer repositories untouched: no merge, push, tag, release or `./install.sh`.

## Loop playbook

1. A `delivery_round` is one `/start-impl` attempt plus its fresh independent verification. Derive the legal next phase with `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Admit the exact guide and cards through `begin_implementation_attempt` before any writer. Waves, observations, planning, report acceptance and outcomes consume no round.
2. Start with `/start-impl docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730.md`; Claude writers and verifiers launch only through `tools/wave_driver.py prepare` and the Workflow tool. Verify only a newer exact report with `/impl-verify <guide> <exact-impl-report>`. Repair cumulatively dirty cards on the same guide with `/start-impl <guide> <repair-IDs> <exact-verify-report>`, preserving every open IV in `O(n)` and the next verification. Once clean, plan any remaining target IV from its exact report. Every IV or EFF guide copies this Goal doc, First guide, Parent cycle, severity floor and Start profile, without `--runtime-profile promoted`.
3. Closing outcome needs a clean cumulative chain, an empty target OP/IV/EFF subset for the current branch and complete global checks. Run `/outcome-review <current-source> <verification_chain_head>` in a fresh session against that head. Drain emitted effects in order, each replacing only its own branch head. Every verifier and outcome owner is a fresh no-history agent with explicit model and effort, the validated stable prefix and the original evidence.
4. Before success, record the complete BC pass/fail table with green regression, quality and holistic checks, all roots measured and empty target and effect queues.

## Durable evidence and guardrails

Persist each full phase snapshot, package identity, BC and test-count evidence, routing, admission, gate results, target deltas and costs in the authoritative report or ledger. After the staged-role check, commit and digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`, counting the full cycle union and its open subset.

Round 5 may complete its verification and outcomes; attempt 6 is BLOCKED before agents. So are two consecutive globally empty `left(n)` observations, zero implemented cards, weakened tests, a falling test count and incomplete checks. Unavailable independent or protected execution, a scope change, recurrence or paperwork stops, a version bump and any unresolved operator decision block the run too. A blocked run keeps the immutable handover and cannot succeed.

At SUCCESS or BLOCKED write the accumulated terminal ledger exactly once, check its staged role, commit and digest it. Ordinary closure is the exact `"cycle_complete":true` from `round_close.py resume`. Only an explicit operator request calls for the protected frozen v1 attestation and the matched line from `terminal_goal_handoff`.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

`Iter` is an `O(n)` observation, not a `delivery_round`.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730-goal.md według references/prototype-delivery-phase-machine.md i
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
Zapisz pass/fail BC-1..BC-4; nie osłabiaj testów.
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
