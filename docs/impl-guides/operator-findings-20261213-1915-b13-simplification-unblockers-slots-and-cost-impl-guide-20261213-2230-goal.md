# Goal — B-13 subtractive simplification, cycle unblockers, CPU slot pool and cost discipline

**Toolkit version:** 16.12.88
**Generated:** 2026-12-13 22:30:00
**Goal doc:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261213-2205.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md`

## Goal

Plumbrule cycles blocked by two consumer defects can continue, moderate gates share the host fairly, and three heuristic or history-bound mechanisms are replaced by smaller deterministic ones, with cheaper default routing and one written convergence rule.

## Business acceptance criteria

At the common closing verification head, apply the exact source readings and inspect the corresponding behavioural evidence. A structural marker alone cannot establish these outcomes. `OP-nn` names a finding of the source report above.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A cycle that holds an already admitted below-floor IV can record it resolved once its bound cards are freshly verified, and an operator-approved budget increase admits the next round through repair preflight. | OP-01 reads `True True`. Replay a medium-floor chain that resolves a low IV, and a chain with five rounds spent under an approved raise, through `observe`, `resume` and `repair-preflight`. An unknown IV, an unverified bound card and a holistic IV still refuse. |
| BC-2 | A round stopped at the global gate before verification can be continued by one committed operator act that imports no verdict and spends the next round. | OP-02 reads `True True True True`. Run the anonymized combined replay to `cycle_complete` in both layouts. A forged, uncommitted, mutated, mismatched or post-verification ledger refuses. Three resumption kinds remain. |
| BC-3 | Moderate and light gates run side by side on a multi-core host, a waiting full gate is never overtaken, a crashed holder frees its slots, and two full gate blocks still never overlap. | OP-03 reads `True True True`. Use synchronized process tests for concurrent holds, arrival order and crash release. Check the closed classifier list and the explicit class on both callers. |
| BC-4 | An operator recovers from a sandboxed worker's read denial without losing a card's logic retry, and the coordinator recognises the denial from one literal line it confirms itself. | OP-04 reads `True True True True True True True`. Trace retained worker evidence through close and redispatch with one sentinel card and one failing card. A fenced example, an unconfirmed path, a write error and a traceback take the normal route. This also carries the meaning of `docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md#OP-08`. |
| BC-5 | A retained terminal owner is admitted with no Git history replay, and a later model-table change needs no new commit hash in the tools. | OP-05 reads `True`. Assess a retained record from before the change and a freshly launched one with subprocess start refused. Altering the fresh record's pairs refuses it. |
| BC-6 | A gate run started without naming an interpreter yields a record that binds and reuses, each runtime's orchestrator starts on its recorded default route with judgment delegated at the floor, routine cards start at the standard tier, and orchestrator output stays compact. | OP-06 reads `True True True True True True True`. Bind and consume a record made without the flag, and bind one with an empty identity section. Read both default orchestrator routes in the adapter and the handover skill against `docs/audits/operator-decisions-20261213-2226-b13-claude-orchestrator-default.md`. Every vendor-neutrality reader stays green. |
| BC-7 | Briefs, guides and verifications share one rule: signals the toolkit controls are structured or a literal sentinel, and repair rounds cap invented synthetic observations at low while keeping full rigour for regressions, security and data loss. | OP-07 reads `True True True True True True True`. Read the rule and its three pointers. Remove a token or one of the cap's exceptions from a copy and confirm the contract test fails. |
| BC-8 | The package lands subtractively and inside every standing limit. | Orchestration code is below 4,364,861 B. Every skill is at most 48,000 B with zero payload warnings. No cap or family ceiling moved. Each test missing against the 7,333-test baseline of 193 modules is a listed removal whose subject was deleted code. `version.txt`, `CHANGELOG.md`, `main` and tags are untouched. |

## Loop playbook

1. Use `references/prototype-delivery-phase-machine.md` and its oracle `references/review-cycle-phase-contract.py`. Admit the exact guide and cards through `begin_implementation_attempt` before launching writers. Each `/start-impl` attempt plus a fresh independent verification consumes one delivery round. Waves, observations, planning and outcomes consume none.
2. Before every `/impl-verify <guide> <exact-impl-report>`, require a newer committed implementation report. After all report and stage commits, run `tools/protected_gate_evidence.py snapshot`, the full published local block on the host via `tools/round_evidence.py gate-run`, and `tools/protected_gate_evidence.py bind` on exactly that HEAD. Keep the complete log and record, attach the descriptor before protected admission and require ready. Repeat from snapshot if HEAD changes. The independent verifier owns judgment and publication.
3. Resume from the committed verification head with its linked implementation and prior chain. Select the exact dirty and scope-changed cards for same-guide repair. Retain every open target IV through observation and repair. Only after cumulative card closure admit any required direct IV replan. Replans preserve the stable Goal doc, First guide, Parent cycle, severity floor and Start profile.
4. With clean cumulative verification, no open target OP/IV/EFF on the current branch and all global checks complete and green, run a fresh `/outcome-review` for the source report at the common closing head. Process the effect queue in order. An EFF replaces only its own branch. Achieved emits nothing. Record pass or fail for each BC in the terminal ledger.
5. Persist complete phase snapshots, exact artifacts, routing, admissions, checks, test census, costs and global and target set changes in the reports or ledger. After staged-role check, commit and digest, expose only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. Include the full cycle union and open subset in the counts.

## Guardrails

- Maximum 5 rounds. Round 5 can reach verification and closing outcome. Block attempt 6 before dispatch. Two consecutive empty global `left(n)` observations stall at K=2. The budget and resumption capabilities under development grant this cycle no extension.
- Missing freshness or protected capability, incomplete regression, failed gates, incomplete holistic audit, no implemented cards, unresolved operator or scope decisions and recurrence limits stop the cycle as BLOCKED. The worker read-denial subject is `ratified at attempted=5`; a further failed attempt on it fires the convergence gate again.
- Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b13` on `claude/b13-simplification-unblockers-slots-and-cost-20261213`. No changes to main, installation, `version.txt` or `CHANGELOG.md`. No push, tags or release. No cap or ceiling increase.
- Tests are never weakened. A test is removed only when its whole subject is code the source orders deleted, and each removal is listed with that symbol in the implementation report. The census is compared with the 7,333-test baseline of 193 modules measured at `39902b7bc900ede98266bd3a6af6df37f66ef06e` and may differ downward only by those listed removals.
- SUCCESS requires complete cumulative verification, empty `target_open_refs` and `effect_queue`, a measured and achieved root outcome and every global check and BC passing. At SUCCESS or BLOCKED write the complete accumulated terminal ledger exactly once, staged-role check, commit and digest it. On request only, use the protected owner's frozen attestation and the exact matched line of `terminal_goal_handoff`. Otherwise the success signal is `"cycle_complete":true` from `round_close.py resume`.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230-goal.md według references/prototype-delivery-phase-machine.md i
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
Zapisz pass/fail BC-1..BC-8; nie osłabiaj testów.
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
Pracuj tylko w /Users/botmateusz/workspaces/claude/claude-skills-b13 na claude/b13-simplification-unblockers-slots-and-cost-20261213: bez main, ./install.sh, version.txt, CHANGELOG.md, push i tagów.
```
