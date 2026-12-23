# Goal — the unused --observer-json line goes

**Toolkit version:** 16.13.9
**Generated:** 2026-12-23 10:00:00 CET
**Goal doc:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-goal.md`
**First guide:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-1000.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 3
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v183.md`

## Goal

The toolkit no longer carries the unused `--observer-json` mechanism, and nobody who runs the guard or the dispatcher can tell the difference.

## Business acceptance criteria

These criteria stay fixed across every repair and replan. Read them at the closing verification head.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | The mechanism is gone from the shipped tree, and both commands treat its flag as any unknown option. | `git grep -ciE -e 'optimization.observer' -e 'observer.json' -e 'read_?observer' -e '_observed_reader' -e 'gate_?transcript' -e 'gate_observer' -- tools references tests` prints nothing. `python3 references/finding_guard.py check --root . --observer-json` and `python3 tools/lifecycle_gate_dispatch.py --root . --execute --observer-json` each exit 2 with `unrecognized arguments`. |
| BC-2 | On copies of twelve consumer histories, `check`, `open`, `closed`, `cards`, `gate-plan` and the dispatcher give the same exit status, stdout and stderr before and after, for clean, staged, rewritten, deleted and malformed input. | `COMPARE_FULL=1 python3 /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/observer/compare/compare.py <toolkit at a50d0c70> <delivered toolkit> <scratch directory> <out.json>` ends with `unequal 0`. It may run one repository at a time. |
| BC-3 | The deletion adds nothing: bytes and AST statements fall in both Python source files, and the orchestration code falls by at least 16,000 B. | Compare both files and `python3 tools/skill_payload_budget.py` at `b1789cb8cb3d451e03a7bd7cf2ddf10df5de617d` and at the closing head, less any merged release. |
| BC-4 | Every published protection stays. The full local gate block in `CLAUDE.md` is green with unchanged coverage floors, and the only tests that leave are the nine the card names. No card merges, installs, changes a version or writes in a consumer repository. | Run the published block at the closing head and inspect the cumulative diff against `b1789cb8cb3d451e03a7bd7cf2ddf10df5de617d`. |

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Admit the exact guide and cards through `begin_implementation_attempt` before any agent runs. Start with `/start-impl docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`.
2. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Repair dirty cards first, on the same guide, with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs.
3. Before replanning IV/EFF work, consult `references/inline-repair.md`. A required replan uses `/impl-guide <exact-report> medium` and keeps the goal doc, first guide, parent cycle, floor and profile.
4. `/outcome-review <current-source> <verification_chain_head>` follows only a cumulative clean verification with complete global checks.
5. Business-verify every BC and record the table.

## Iteration ledger (accumulated durably and emitted once at termination)

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb delivery bez ponownego audytu kodu. Pozostań na gałęzi `claude/observer-removal-20261223` i uruchamiaj narzędzia przez tools/plumbrule-env. W ramach kart nie instaluj, nie scalaj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Nie zapisuj niczego w repozytorium konsumenta. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/CR/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head> dla każdego źródła na wspólnym stanie. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-4.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Po udanym preflight podaj jawnie model i wysiłek. Przekaż bez zmian sprawdzony wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem kompletne parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 3 wolno dokończyć pomiary. Zatrzymaj się przed próbą 4 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy lub dopuszczenia, zerze wykonanych kart, spadku liczby testów poza dziewięcioma wymienionymi w karcie, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia wszystkich źródeł bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez dodatkowego poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
