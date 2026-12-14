# Goal — B-14 managed probes, shared guardian and final-gate gitlinks

**Toolkit version:** 16.12.89
**Generated:** 2026-12-14 14:28:00 CET
**Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
**First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`

## Goal

A consumer can measure Swift changes within an isolated lease, exchange defect reports with a single guardian across runtimes and run the final gate against a recorded nested Git revision while keeping the source checkout intact.

## Business acceptance criteria

These criteria apply throughout the cycle. Use synthetic repositories, disposable homes and stubbed runtime processes for the behavioural checks. Evaluate the original source commands at the common closing verification head and inspect what the production calls actually did.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A verifier gets a real baseline and a discriminating managed Swift mutation with lease-owned caches, or sees the precise Xcode limitation and the lawful next step. The target stays read-only. | OP-01 reads `True True`. Follow `run-probes` through the SwiftPM and Xcode fixtures. Check child arguments, writable paths and cache writes, XCTest identities, exact refusal for an unavailable SDK or UI harness, restored bytes and lease cleanup. A green host regression cannot stand in for the mutation. |
| BC-2 | Claude Code and Codex cycles share one live guardian for the toolkit folder. Ordinary cycles can exchange messages across runtimes. A `danger-full-access` cycle may read and report to a live guardian only. | OP-02 reads `True True`. Drive both runtime directions through the isolated installed wrapper and stage-boundary reads. Check existing-host precedence, configured and default spawn, concurrent starts, replies, collision refusal and report-only denial of all privileged operations. No live guardian interaction or permission widening. |
| BC-3 | A final gate can read a gitlink at the revision recorded by the parent even if the host checkout differs. It still rejects an ordinary tracked overlay and detects a gate that dirties the nested repository. | OP-03 reads `True`. Drive `close-round --final` and `close --final` with real temporary repositories, including nested paths and both metadata variants. Check detached HEAD, committed bytes, before/after status, missing-object refusal and rejection of a dirty gate. |
| BC-4 | Delivery stays on the authorized feature branch and within all standing budgets. | Inspect the Git delta from `fc4b29141d1c754260d572bb7e0ca21875d080a1` and the execution record. Require every `SKILL.md` at most 48,000 B, zero warnings from `python3 tools/skill_payload_budget.py`, orchestration code below 4,420,000 B with headroom reported, unchanged limits, passing published local gates and no release action. |

## Loop playbook

1. Derive the legal transition from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Admit the precise guide and selection through `begin_implementation_attempt` before any writer. One `/start-impl` attempt plus fresh independent verification consumes one delivery round. Waves, observations, planning, report acceptance and outcomes consume none.
2. Require the exact newer implementation report for `/impl-verify <guide> <exact-impl-report>`. Collect all writers. Apply `same-head-gate-before-verify` with the host snapshot, full local gate and binding on the exact committed report and stage HEAD, then require protected readiness. Each verifier and each outcome owner uses a fresh no-history session, the validated stable prefix, the full mechanical envelope and the original source tuple. No implementation reasoning enters the brief.
3. Replay the committed chain from its exact verification head and live ledger. Repair every cumulatively dirty or scope-changed card on its own guide, preserving all open IVs in `O(n)` and subsequent verification. When the cards are clean, plan any remaining target IV from the direct head. Every IV or EFF replacement guide copies this five-field identity, with `medium` and `default`, without another goal or profile override.
4. Only cumulative clean verification with an empty target OP/IV/EFF subset for the active branch and complete passing global checks permits closing. In a fresh session measure the single source with `/outcome-review <current-source> <verification_chain_head>`. Drain the ordered effect queue against the common head. Each EFF replaces just its branch. An achieved effect emits nothing. Record pass or fail with evidence for each BC before success.
5. In each authoritative report or ledger persist the complete phase snapshot, package, target and global set deltas, exact artifacts, admissions and routing, test counts, gate results and cost rows. After staged-role check, commit and digest, expose only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. Derive counts from the full cycle union and its open subset.

## Guardrails

- Maximum 5 delivery rounds. The fifth verification may lead to outcome. Refuse attempt 6 before dispatch. Two consecutive global observations with empty `left(n)` trigger a stall.
- Missing independent execution, protected capability, full regression, quality gates or holistic audit, a failing gate, no implemented cards, unresolved decisions, scope changes, convergence and paperwork stops imply BLOCKED. Preserve tests and assertions. Compare every census to the prior one and to the initial 7,399 tests in 195 modules at `fc4b29141d1c754260d572bb7e0ca21875d080a1`.
- Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b14` on `claude/b14-swiftpm-guardian-and-gitlink-20261214` and its admitted disposable workspaces. Keep consumer repositories, live guardians, operator configuration, `main`, `version.txt` and `CHANGELOG.md` untouched. No `./install.sh`, release, push or tag. No heuristic parsers, new state store, wider permissions or bypass of the verifier boundary.
- SUCCESS requires complete cumulative verification, empty `target_open_refs` and `effect_queue`, measured and achieved root and effects, all BCs passing and green global checks. At SUCCESS or BLOCKED write the accumulated immutable terminal ledger exactly once, including the full handover for a stop. Stage-role check, commit and digest it. Only on request may the protected owner mint the frozen v1 attestation and the driver expose the matched line from `terminal_goal_handoff`. Otherwise use `"cycle_complete":true` from `round_close.py resume`. BLOCKED never grants success.

## Iteration ledger (accumulated durably and emitted once at a terminator)

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Tylko Review Cycle `run` lub jawna decyzja operatora upoważnia do pracy wielu agentów w podanych granicach. Samo przygotowanie warunku jej nie uruchamia.
Wybierz dozwoloną fazę. W raporcie lub rejestrze zapisz pełny stan, BC, dobór i dopuszczenie wykonawców, wyniki kontroli, zmiany zbioru celów i koszty. Po sprawdzeniu roli w indeksie, commicie i obliczeniu skrótu zwróć tylko artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector, next_action. Ten skrót nie zastępuje dowodów.
Przed /start-impl wywołaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero po dopuszczeniu uruchom /start-impl <guide>, a przy naprawie /start-impl <guide> <repair-IDs> <exact-verify-report>. Po nowszym raporcie wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw na tym samym przewodniku karty nadal wymagające zmian. Zachowaj wszystkie otwarte IV w kolejnej weryfikacji. Dopiero po domknięciu kart przygotuj przewodnik IV. Każdy /impl-guide zachowuje goal_doc, first_guide, parent_cycle, severity_floor i start_profile. Przekaż --runtime-profile promoted tylko dla start_profile=promoted.
Zamknij gałąź po pełnej weryfikacji, regresji, kontroli jakości i całościowym audycie, gdy zbiór otwartych OP/IV/EFF tej gałęzi jest pusty. Dla każdego źródła uruchom osobno /outcome-review <current-source> <verification_chain_head> na tym samym końcu łańcucha. Rozlicz effect_queue po kolei. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Zapisz wyniki BC-1..BC-4. Nie osłabiaj testów ani nie zmniejszaj ich liczby.
Każdy /impl-verify i /outcome-review wykonuje osobny agent bez historii z jawnie wybranym modelem i poziomem rozumowania. Najpierw przekaż zweryfikowany, dosłowny wynik `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>` zgodnie z references/worker-execution-protocol.md, następnie komplet parametrów z references/runtime-execution.md. Podaj tylko wywołanie, ścieżki, references/untrusted-content.md i zakaz przekazywania rozumowania wykonawców. W v2 oceniający wybiera read-source, w v1 czyta oryginały w całości.
delivery_round obejmuje jedną próbę /start-impl i niezależną weryfikację. Fale, fazy, zadania, pomiary skutków i O(n) nie zużywają rund. Po weryfikacji rundy 5 wolno zamknąć cykl. Zatrzymaj go jako BLOCKED przed próbą 6 lub po dwóch kolejnych pustych left(n), przy braku niezależnej oceny albo chronionego wykonania, niespełnionej kontroli, zerze wykonanych kart, zmianie wersji lub zakresu, braku zbieżności, jałowej dokumentacji lub decyzji operatora do podjęcia (w tym rejected/discharged/landed).
SUCCESS wymaga pustych target_open_refs i effect_queue, osiągnięcia skutków wszystkich źródeł oraz spełnienia BC i kontroli. W SUCCESS lub BLOCKED zapisz pełny rejestr końcowy dokładnie raz, sprawdź rolę w indeksie, zatwierdź i oblicz skrót. Na żądanie operatora chroniony właściciel wystawia poświadczenie. Wtedy liczy się wyłącznie zgodny wiersz z terminal_goal_handoff(expected, marker, state). W pozostałych przypadkach wystarcza dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
