# Goal — B-19 inline repair, low-only IV planning, signer evidence and orchestration headroom

**Toolkit version:** 16.13.1
**Generated:** 2026-12-20 13:03:00 CET
**Goal doc:** `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303-goal.md`
**First guide:** `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261220-1303.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md`

## Goal

Reduce avoidable replanning and signer retries while preserving the independent checks and restoring room under the existing orchestration budget.

## Business acceptance criteria

These criteria remain fixed across every repair and replan. Use the source readings and real CLI or integration checks at the closing verification head.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | The coordinator evaluates inline repair before an IV/EFF replan and can admit one test editing up to three lines by removal with unlimited additions, alone or with one named production change within three additions and three removals. Independence and anti-tamper checks remain effective. | Re-run OP-01 for `True True`. Inspect the decision order, test-only and mixed cases, fourth-line refusal, forbidden paths, executable reading, one attempt, independent recheck and closing outcome. |
| BC-2 | After that check, only an all-low IV replan can use the lighter planning route. Normal planning and redesign retain their original stronger routes. | Re-run OP-02 for the three exact ordered routes. Resolve each through the live contract on both runtimes. Check explicit selector behavior, the active judgment floor, mixed severity and EFF exclusion. |
| BC-3 | A signer given all collections and only the last run sees the real directories and gate evidence for every wave without guessing a status. | Re-run OP-03 for `True True`. Inspect `signer-brief.md` for deduplicated wave order, both exact exits and log lengths. Compare a nonzero result and a missing durable step, which must read `unavailable`. |
| BC-4 | The completed toolkit has at least 35,000 bytes of orchestration headroom while retaining behavior, coverage, test and skill-size protections. | Re-run OP-04 on the combined tree for at most 4,385,000 bytes and `True`. Inspect the subtractive diff, unchanged 4,420,000-byte cap, all skills at most 48,000 bytes and the full local gate with five unchanged floors and no test-count drop. |

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b19` on `codex/b19-inline-repair-low-iv-planner-report-kit-headroom-20261220`. Guardian is off for this toolkit target (P1). No merge, installation (`./install.sh`), version or changelog edit, release, tag or push. No legacy adoption. Prepend `$HOME/.claude/skills-runtime/bin:/opt/homebrew/bin:/Library/Developer/CommandLineTools/usr/bin` to `PATH` and unset `VIRTUAL_ENV` and `PYTHONPATH` before every toolkit command and gate.

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Committed replay precedes launch. Admit the exact guide and cards through `begin_implementation_attempt` before any agents. Start with `/start-impl docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303.md`. All waves stay in that one attempt.
2. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Each implementation attempt plus its fresh verification spends one delivery round. Repair cumulatively dirty cards first on the same guide with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs through verification.
3. Before replanning eligible IV/EFF work, consult `references/inline-repair.md`. Invoke `/impl-guide <exact-report> medium` for required replans and replace the current guide. Carry the immutable goal, first guide, parent, floor and default profile unchanged in every successor and report. Waves, outcomes, observations and guide creation spend no rounds.
4. Only cumulative clean verification, empty current-branch target work and complete global checks permit `/outcome-review <current-source> <verification_chain_head>`. Measure every original root against the same closing head and drain effect branches in order. An EFF replaces only its own branch. An achieved outcome emits nothing. Every verification and outcome uses a freshly admitted no-history owner.
5. Business-verify every BC and record the full pass/fail table. Require empty target and effect queues, accounted roots and complete regression, quality and consistency checks.

## Durable evidence and guardrails

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost and global and target deltas in authoritative reports and the live ledger. After staged-role checks, commit and digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

Round 5 can finish verification and outcomes. Stop before attempt 6, after two consecutive globally empty `left(n)` observations, at zero implemented cards or any incomplete gate, loss of independence, weakened test, test-count drop or operator gate. Keep unrelated legacy refs visible outside planning.

At SUCCESS or BLOCKED write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED terminates with an immutable handover and cannot establish success.

## Iteration ledger (accumulated durably and emitted once at termination)

`Iter` counts open-set observations independently of delivery rounds.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb delivery bez ponownego audytu kodu. Pozostań na gałęzi `codex/b19-inline-repair-low-iv-planner-report-kit-headroom-20261220`. Nie instaluj, nie scalaj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów. Zacznij od /start-impl docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303.md. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head> dla każdego źródła na wspólnym stanie. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-4.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii. Po udanym preflight podaj jawnie model i wysiłek. Przekaż bez zmian sprawdzony wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem kompletne parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców. Dla v2 właściciel wybiera read-source, dla v1 czyta wszystkie oryginały.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 5 wolno dokończyć pomiary. Zatrzymaj się przed próbą 6 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy lub dopuszczenia, zerze wykonanych kart, spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora dotyczącej decyzji, wersji, zakresu, karty wymagającej decyzji, powtarzanych nieudanych prób lub samych dokumentów. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia wszystkich źródeł bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez dodatkowego poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
