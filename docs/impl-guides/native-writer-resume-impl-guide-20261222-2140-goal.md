# Goal — an interrupted native Claude writer wave resumes under its own dispatch

**Toolkit version:** 16.13.7
**Generated:** 2026-12-22 21:45:00 CET
**Goal doc:** `docs/impl-guides/native-writer-resume-impl-guide-20261222-2140-goal.md`
**First guide:** `docs/impl-guides/native-writer-resume-impl-guide-20261222-2140.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261222-2110.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261222-2111-native-writer-resume.md`

## Goal

When the Workflow of a native Claude writer wave dies, the coordinator can continue that wave under the dispatch it already spent. Finished writers keep their results, unfinished ones go on in their own worktrees, `close-round` accepts both launches, and no repair cycle is spent. A failed, finished, changed or superseded run gains nothing.

## Business acceptance criteria

These criteria stay fixed across every repair and replan. Read them at the closing verification head.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | After an interruption, one command writes a launch script for only the writers that never returned, each in its existing worktree at its declared model and effort, under evidence captured at that moment. A real restarted writer continues its own uncommitted edit instead of stopping on the CLEAN rule. | Re-run the OP-01 reading of the source and require its target. Read the retained transcript of the one real relaunch that the implementation report records: its card is `OK`, its state is complete, the planted edit is finished, HEAD is the base, and `retain` over both directories exited 0. |
| BC-2 | A run that never launched, a completed run, a card reported FAILED, a different dispatch, a changed brief, model or effort, a wrong HEAD and changes outside the owner's files all gain nothing: the command exits 2, writes no file and names one route that works. | Re-run the OP-02 reading and require its target. Run `resume` over a never-launched run and a completed one, and execute the route each refusal names. |
| BC-3 | A resumed wave closes without a repair reservation and reaches a finished cycle, in both artifact layouts. | Re-run the OP-03 reading and require its target. In both cells the ledger holds the wave's one cost row before and after. |
| BC-4 | The written rules agree with the command. A started batch stays spent and may only be resumed; the clean-tree rule is a first-start rule; no refusal an interrupted wave meets names a command that refuses; a native writer's second completed return is refused, never hidden. | Re-run the OP-04 reading and the four class sweeps of `docs/audits/pragmatic-review-report-v179.md#CR-01` to `#CR-04`, and require their targets. Give `retain` a `FAILED` return and an `OK` return of one writer: it refuses. |
| BC-5 | Every published protection stays. `references/worker-execution-protocol.md` and `RECOVERY_CONTRACT` are byte-identical to `d7cec18c0f3597c348a6ebceec2a2da0fb6d6168`, and `references/runtime-execution.md` still measures 86,352 B. No new ledger row, registry, receipt or state file exists. The full local gate block in `CLAUDE.md` is green with unchanged coverage floors and no test-count drop from the recorded 7,631. Every `SKILL.md` is at most 48,000 B and orchestration code at most 4,420,000 B. There is no merge, installation, version or changelog edit, tag, push or release, and no write in a consumer repository. | Run the published block and `python3 tools/skill_payload_budget.py` at the closing head and compare the test count. Inspect the cumulative diff against `d7cec18c`. Check that the branch is unmerged and unpushed. |

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/native-writer-resume` on `guardian/native-writer-resume-20261222`. Run every toolkit command and gate there through `tools/plumbrule-env`. Guardian is off for this toolkit target. `G-464` in `docs/audits/operator-decisions-20261222-2057-native-writer-resume.md` is the whole approval; every other operator gate goes to the operator. Launch writers only through `tools/wave_driver.py prepare` and the Workflow tool, and the verifier and outcome owner through this worktree's own `wave_driver.py launch-verify` and `launch-outcome`. Report any refusal they print verbatim.

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Committed replay comes before any launch. Admit the exact guide and cards through `begin_implementation_attempt` before any agent runs. Start with `/start-impl docs/impl-guides/native-writer-resume-impl-guide-20261222-2140.md`. All waves stay inside that one attempt.
2. After integration and before the implementation report is signed, the coordinator runs the guide's `## Coordinator step after integration` once.
3. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Each implementation attempt plus its fresh verification spends one delivery round. Repair cumulatively dirty cards first, on the same guide, with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs through verification.
4. Before replanning eligible IV/EFF work, consult `references/inline-repair.md`. For a required replan, invoke `/impl-guide <exact-report> medium` and replace the current guide. Every successor guide and report carries the goal doc, first guide, parent cycle, floor and default profile unchanged. Waves, outcomes, observations and guide creation spend no rounds.
5. `/outcome-review <current-source> <verification_chain_head>` is permitted only after cumulative clean verification, with current-branch target work empty and global checks complete. Measure every original root against the same closing head, then drain the effect branches in order. An EFF replaces only its own branch, and an achieved outcome emits nothing. Every verification and outcome uses a freshly admitted no-history owner.
6. Business-verify every BC and record the full pass/fail table. Success requires empty target and effect queues, all roots accounted for, and complete regression, quality and consistency checks.

## Durable evidence and guardrails

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost, and global and target deltas in the authoritative reports and the live ledger. After the staged-role check, the commit and the digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

Round 5 may finish its verification and outcomes. Stop before attempt 6, or after two consecutive globally empty `left(n)` observations. Also stop on zero implemented cards, an incomplete gate, loss of independence, a weakened test, a test-count drop or an operator gate. Keep unrelated legacy refs visible outside planning.

At SUCCESS or BLOCKED, write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED ends the run with an immutable handover and never establishes success.

## Iteration ledger (accumulated durably and emitted once at termination)

`Iter` counts open-set observations independently of delivery rounds.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź `docs/impl-guides/native-writer-resume-impl-guide-20261222-2140-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb direct-change bez ponownego audytu kodu. Pozostań na gałęzi `guardian/native-writer-resume-20261222` i uruchamiaj narzędzia przez tools/plumbrule-env. Nie instaluj, nie scalaj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Nie zapisuj niczego w repozytoriach konsumentów. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/native-writer-resume-impl-guide-20261222-2140.md. Po integracji, a przed podpisaniem raportu, wykonaj krok koordynatora z przewodnika: jedno prawdziwe wznowienie w repozytorium testowym. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/CR/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head> dla każdego źródła na wspólnym stanie. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-5.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Po udanym preflight podaj jawnie model i wysiłek. Przekaż bez zmian sprawdzony wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem kompletne parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 5 wolno dokończyć pomiary. Zatrzymaj się przed próbą 6 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy lub dopuszczenia, zerze wykonanych kart, spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia wszystkich źródeł bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez dodatkowego poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
