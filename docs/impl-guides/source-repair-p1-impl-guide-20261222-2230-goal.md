# Goal — source-repair P1: the guardian no longer blocks anyone, repositories size their own gates, repairs start from the cause

**Toolkit version:** 16.13.7
**Generated:** 2026-12-22 22:46:15 CET
**Goal doc:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-goal.md`
**First guide:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261222-2140.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`

## Goal

A dead, restarted or busy guardian no longer loses a request, blocks a start or holds up a finished fix. A repository says once what its gate is and what it costs, and every gate route obeys it. The toolkit repairs causes instead of spellings, and it refuses an undeclared proxy before a source report is committed.

## Business acceptance criteria

These criteria stay fixed across every repair and replan. Read them at the closing verification head.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A request sent to the guardian gets its answer although that guardian is replaced, moves to another directory, shows another process name, or needs more than a day. The reporter may read an interim answer first and still gets the final one. After a host restart, `start` replaces a dead leftover shell and nothing else. A live 16.13.7 guardian keeps working through the new bridge. | Re-run the OP-03, OP-04, OP-05 and OP-06 readings of the source and require their targets. |
| BC-2 | The guardian only takes in, commissions and answers. The session that delivered a fix releases it. Two sessions that are ready together release one after the other, and a dead releaser delays nobody. | Re-run the OP-01 and OP-02 readings and require their targets. Read the release rehearsal in the implementation report. Read `references/guardian-mode.md`, `toolkit-repair/SKILL.md` and `references/inline-repair.md` and find no sentence that says otherwise. |
| BC-3 | A repository that declares a `light` gate uses one slot in `gate-run`, in the staged gate and in `close-round`, which no longer asks for the command. A gate past its declared limit ends with its children, frees its slots and is never read as a pass. An undeclared repository still holds the whole pool. | Re-run the OP-09 and OP-10 readings and require their targets. Read the `close-round` gate step in its test. |
| BC-4 | A repository whose tests are plain scripts or pytest files can use the inline route through its declared command. An undeclared `unittest` repository sees no change. | Re-run the OP-11 reading and require its target. |
| BC-5 | A new report that calls a related finding `singular`, or hides an undeclared proxy behind an assignment, is refused before it is committed. No committed report anywhere changes its verdict. | Re-run the OP-08 and OP-12 readings and require their targets. Read the consumer replay in the implementation report: every verdict is equal or explained. |
| BC-6 | `toolkit-repair` starts from the cause: two lanes, four questions, a fresh diagnosing agent and a test that states the invariant. The old census is gone, and the three rule files together did not grow. | Re-run the OP-07 reading and require `[8, 0, n]` with n at most 45,830. |
| BC-7 | Every published protection stays. `references/worker-execution-protocol.md` and `RECOVERY_CONTRACT` equal the merged `v16.13.8`. There is no new exemption list, no new census and no test whose only subject is new wording. The full local gate block in `CLAUDE.md` is green with unchanged coverage floors. The test count is at least the recorded 7,631 plus what 16.13.8 adds, and the report names each test that went with a deleted behaviour. Every `SKILL.md` is at most 48,000 B and orchestration code at most 4,420,000 B. The cycle makes no installation, version or changelog edit, tag, push or release, and no write in a consumer repository. | Run the published block and `python3 tools/skill_payload_budget.py` at the closing head. Compare the cumulative diff with the merged `v16.13.8`. Check that the branch is unpushed. |

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules` on `claude/p1-unblock-and-repair-rules-20261222`. Run every toolkit command and gate there through `tools/plumbrule-env`. Guardian is off for this toolkit target. `G-466` and `G-467` in `docs/audits/operator-decisions-20261222-2133-source-repair-p1.md` are the whole approval; every other operator gate goes to the operator. The one merge this cycle makes is the guide's `## Merge of 16.13.8`. Launch writers only through `tools/wave_driver.py prepare` and the Workflow tool, and the verifier and outcome owner through this worktree's own `wave_driver.py launch-verify` and `launch-outcome`. Report any refusal they print verbatim.

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Committed replay comes before any launch. Admit the exact guide and cards through `begin_implementation_attempt` before any agent runs. Start with `/start-impl docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`. All waves stay inside that one attempt.
2. Wave 3 is prepared only after the guide's `## Merge of 16.13.8` is done. After integration and before the implementation report is signed, the coordinator runs the guide's `## Coordinator steps after integration`.
3. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Each implementation attempt plus its fresh verification spends one delivery round. Repair cumulatively dirty cards first, on the same guide, with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs through verification.
4. Before replanning eligible IV/EFF work, consult `references/inline-repair.md`. A low finding inside its bound takes that route, not another round. For a required replan, invoke `/impl-guide <exact-report> medium` and replace the current guide. Every successor guide and report carries the goal doc, first guide, parent cycle, floor and default profile unchanged. Waves, outcomes, observations and guide creation spend no rounds.
5. `/outcome-review <current-source> <verification_chain_head>` is permitted only after cumulative clean verification, with current-branch target work empty and global checks complete. Measure the original root against the closing head, then drain the effect branches in order. An EFF replaces only its own branch, and an achieved outcome emits nothing. Every verification and outcome uses a freshly admitted no-history owner.
6. Business-verify every BC and record the full pass/fail table. Success requires empty target and effect queues, the root accounted for, and complete regression, quality and consistency checks.

## Durable evidence and guardrails

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost, and global and target deltas in the authoritative reports and the live ledger. After the staged-role check, the commit and the digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

Round 5 may finish its verification and outcomes. Stop before attempt 6, or after two consecutive globally empty `left(n)` observations. Also stop on zero implemented cards, an incomplete gate, loss of independence, a weakened test, an unexplained test-count drop or an operator gate. Keep unrelated legacy refs, and refs that only the merge of 16.13.8 brings, visible outside planning.

At SUCCESS or BLOCKED, write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED ends the run with an immutable handover and never establishes success.

## Iteration ledger (accumulated durably and emitted once at termination)

`Iter` counts open-set observations independently of delivery rounds.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb direct-change bez ponownego audytu kodu. Pozostań na gałęzi `claude/p1-unblock-and-repair-rules-20261222` i uruchamiaj narzędzia przez tools/plumbrule-env. Nie instaluj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Jedyne dozwolone scalenie to krok `Merge of 16.13.8` z przewodnika. Nie zapisuj niczego w repozytoriach konsumentów. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne i wpisy z tego scalenia pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md. Falę 3 przygotuj dopiero po scaleniu v16.13.8. Po integracji, a przed podpisaniem raportu, wykonaj kroki koordynatora z przewodnika. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head>. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-7.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Podaj jawnie model i wysiłek. Przekaż bez zmian wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 5 wolno dokończyć pomiary. Zatrzymaj się przed próbą 6 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy, zerze wykonanych kart, spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia źródła bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
