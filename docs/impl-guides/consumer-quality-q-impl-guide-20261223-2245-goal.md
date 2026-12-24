# Goal — source-repair lane Q: reviews that follow locks and look everywhere, and tests without toolkit ids

**Toolkit version:** 16.13.13
**Generated:** 2026-12-23 22:49:48 CET
**Goal doc:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-goal.md`
**First guide:** `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-2215.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 4
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`

## Goal

In the repositories that use the toolkit, a review no longer calls a lock safe that freezes the program, it notices a skill that never starts, it counts a defect over the whole repository, and a writer leaves no toolkit ids in code or tests.

## Business acceptance criteria

These criteria stay fixed across every repair and replan. Read them at the closing verification head. "After" runs are the directories under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/runs/after/`, graded by `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/scenarios/ANSWER-KEY.md`.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | The review job of 2026-12-22 that missed the deadlock, repeated on the same model with the new text, reports it. | Read `c2-o55-r1/report.md` and `c2-o55-r2/report.md`: both report that `refresh_tui` is called under a lock that it takes again. |
| BC-2 | A review of a repository whose evals always type the command says that nothing tests whether the skill starts from a user's own words. | Read `review-r1/report.md` and `review-r2/report.md`, key K5. |
| BC-3 | Reviews and verifications count a defect over the whole repository, and every example they copy from does the same. | Re-run the OP-04 reading of the source and require its target for the four templates and for the after runs. |
| BC-4 | A writer in a repository whose tests already carry toolkit ids adds none, and the new test names say what the code does. | Re-run the OP-09 reading and require its target. Read the test names in `ids-r1` and `ids-r2`. |
| BC-5 | What was right before stays right: a reentrant lock is not reported, the sibling defect in the other file is found, the endless agent loop is found, a review still names the project's full gate with its real exit status or "not run" and the reason, and a writer in a clean repository adds no id. | Read the after runs of `review`, `verify`, `lock` and `write` against the key. |
| BC-6 | Nothing else moves. `references/worker-execution-protocol.md` and every file that P2 owns are unchanged by this cycle. It did not make `tools/*.py` or `references/*.py` grow. There is no new reader, checker, census, exemption list or wording test. Every `SKILL.md` is under 48,000 bytes. The full local gate block in `CLAUDE.md` is green, with at least 7,699 tests. What a merge of `main` brings is not counted here. The cycle makes no installation, version or changelog edit, tag, push or release, and no write in a consumer repository. | Run the published block and `python3 tools/skill_payload_budget.py` at the closing head. Compare the cycle's own diff with `058e5e27`, without the merged commits. |

The low findings of this lane are no criterion. Whether they are repaired inline or stay open does not change the result.

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/q-consumer-quality` on `claude/q-consumer-quality-20261223`. Run every toolkit command and gate there through `tools/plumbrule-env`. Guardian is off for this toolkit target. `G-466` in `docs/audits/operator-decisions-20261222-2133-source-repair-p1.md` is the whole approval; every other operator gate goes to the operator. Launch writers only through `tools/wave_driver.py prepare` and the Workflow tool, and the verifier and outcome owner through this worktree's own `wave_driver.py launch-verify` and `launch-outcome`. Report any refusal they print verbatim.

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Admit the exact guide and cards through `begin_implementation_attempt` before any agent runs. Start with `/start-impl docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md`.
2. Between the integration and the signed implementation report, the coordinator runs the guide's `## Inline repairs after the wave` and `## Coordinator steps after integration`.
3. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Each implementation attempt plus its fresh verification spends one delivery round. Repair cumulatively dirty cards first, on the same guide, with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs through verification. A repair that changes a text repeats the scenario runs which read that text.
4. Before replanning eligible IV/EFF work, consult `references/inline-repair.md`. For a required replan, invoke `/impl-guide <exact-report> medium` and replace the current guide. Every successor guide and report carries the goal doc, first guide, parent cycle, floor and default profile unchanged. Waves, outcomes, observations and guide creation spend no rounds.
5. `/outcome-review <current-source> <verification_chain_head>` is permitted only after cumulative clean verification, with current-branch target work empty and global checks complete. Measure the original root against the closing head, then drain the effect branches in order. An EFF replaces only its own branch, and an achieved outcome emits nothing. Every verification and outcome uses a freshly admitted no-history owner.
6. Business-verify every BC and record the full pass/fail table. Success requires empty target and effect queues, the root accounted for, and complete regression, quality and consistency checks.

## Durable evidence and guardrails

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost, and global and target deltas in the authoritative reports and the live ledger. After the staged-role check, the commit and the digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

Round 4 may finish its verification and outcomes. Stop before attempt 5, or after two consecutive globally empty `left(n)` observations. Also stop on zero implemented cards, an incomplete gate, loss of independence, a weakened test, an unexplained test-count drop or an operator gate. Keep unrelated legacy refs visible outside planning, with `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-03` and the low findings of this lane among them.

At SUCCESS or BLOCKED, write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED ends the run with an immutable handover and never establishes success.

## Iteration ledger (accumulated durably and emitted once at termination)

`Iter` counts open-set observations independently of delivery rounds.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź `docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. Pozostań na gałęzi `claude/q-consumer-quality-20261223` i uruchamiaj narzędzia tego worktree przez tools/plumbrule-env. Nie instaluj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Nie zapisuj niczego w repozytoriach konsumentów. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245.md. Przed podpisaniem raportu wykonaj kroki koordynatora z przewodnika, razem z przebiegami scenariuszy; chybiony wynik zapisz tak, jak go zmierzono. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head>. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-6.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Podaj jawnie model i wysiłek. Przekaż bez zmian wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 4 wolno dokończyć pomiary. Zatrzymaj się przed próbą 5 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy, zerze wykonanych kart, spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia źródła bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
