# Goal — B-20 consumer-layout inline repair and one guide-time reading reader

**Toolkit version:** 16.13.2
**Generated:** 2026-12-21 09:45:00 CET
**Goal doc:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-goal.md`
**First guide:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261221-0945.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md`

## Goal

Let a consumer repository use inline repair whatever its Python test layout, and make guide commit and `close-round --final` judge every guide-time reading through one reader, with no bypass and no consumer-specific code.

## Business acceptance criteria

These criteria stay fixed across every repair and replan. Read them with the source readings and real CLI or integration checks at the closing verification head.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | In a repository whose Python tests live outside `tests/`, the inline-repair targeted gate selects and runs a staged test file and every test importing a staged product file. It fails closed on a broken assertion and still refuses a `.py` file no test reaches with `TARGETED_GATE_SELECTS_NOTHING`. This toolkit's own `tests/` selection and runner route are unchanged. | Re-run OP-01 for `True True False True True True`. Check that a `TestCase` module without a `__main__` block fails non-zero when red, that a module with no runnable test shape fails closed, and that skipped directories are never discovered. Check that `tests.*` modules still run only through `concurrent_test_run.py --module`, and that `test_reach` on this repository's own tree equals the base implementation's result. |
| BC-2 | A guide reading written as a bold `Read how` label with a parenthetical qualifier and a fenced block is read the same way at guide commit and at the final close. A newly staged guide whose reading block yields no reading is refused at commit in any repository, and committed history stays valid. | Re-run OP-02 for `[('IMPL-1', 'echo ok')] [] True True`. Confirm one owner of the block and lead patterns, run `final_readings` over a fenced-block guide, and run `python3 references/finding_guard.py check --root . --base HEAD` on this repository (exit 0 despite its historical unreadable cards). Inspect the sentence in the `impl-guide/SKILL.md` reading template. |
| BC-3 | The delivery keeps every published protection. The full local gate block in `CLAUDE.md` is green with five unchanged coverage floors and no test-count drop from the recorded 7,582. Every `SKILL.md` is at most 48,000 B and orchestration code at most 4,420,000 B. There is no bypass flag, no consumer repository name in code or tests, no duplicated reading pattern, and no merge, installation, version or changelog edit, tag, push or release. | Run the published block and `python3 tools/skill_payload_budget.py` at the closing head and compare the test count. Inspect the cumulative diff against `9162f53fa01aedfede534fee05e985d145229811` for added flags, consumer names, a second reading pattern and changes to `version.txt` or `CHANGELOG.md`. Check that the branch is unmerged and unpushed. |

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b20` on `claude/b20-consumer-inline-repair-and-guide-readings-20261221`. Guardian is off for this toolkit target. Do not merge to `main`, run `./install.sh`, edit `version.txt` or `CHANGELOG.md`, tag, push or release. Prepend `$HOME/.claude/skills-runtime/bin:/opt/homebrew/bin:/Library/Developer/CommandLineTools/usr/bin` to `PATH` and unset `VIRTUAL_ENV` and `PYTHONPATH` before every toolkit command and gate. Launch writers only through `tools/wave_driver.py prepare` and the Workflow tool, and the verifier and outcome owner through `wave_driver.py launch-verify` and `launch-outcome`. Never read or write a consumer repository: consumer-layout cases use temporary repositories.

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Committed replay comes before any launch. Admit the exact guide and cards through `begin_implementation_attempt` before any agent runs. Start with `/start-impl docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`. All waves stay inside that one attempt.
2. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Each implementation attempt plus its fresh verification spends one delivery round. Repair cumulatively dirty cards first, on the same guide, with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs through verification.
3. Before replanning eligible IV/EFF work, consult `references/inline-repair.md`. For a required replan, invoke `/impl-guide <exact-report> medium` and replace the current guide. Every successor guide and report carries the goal doc, first guide, parent cycle, floor and default profile unchanged. Waves, outcomes, observations and guide creation spend no rounds.
4. `/outcome-review <current-source> <verification_chain_head>` is permitted only after cumulative clean verification, with current-branch target work empty and global checks complete. Measure every original root against the same closing head, then drain the effect branches in order. An EFF replaces only its own branch, and an achieved outcome emits nothing. Every verification and outcome uses a freshly admitted no-history owner.
5. Business-verify every BC and record the full pass/fail table. Success requires empty target and effect queues, all roots accounted for, and complete regression, quality and consistency checks.

## Durable evidence and guardrails

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost, and global and target deltas in the authoritative reports and the live ledger. After the staged-role check, the commit and the digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

Round 5 may finish its verification and outcomes. Stop before attempt 6, after two consecutive globally empty `left(n)` observations, or on any of these: zero implemented cards, an incomplete gate, loss of independence, a weakened test, a test-count drop, or an operator gate. Keep unrelated legacy refs visible outside planning.

At SUCCESS or BLOCKED, write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED ends the run with an immutable handover and never establishes success.

## Iteration ledger (accumulated durably and emitted once at termination)

`Iter` counts open-set observations independently of delivery rounds.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb delivery bez ponownego audytu kodu. Pozostań na gałęzi `claude/b20-consumer-inline-repair-and-guide-readings-20261221`. Nie instaluj, nie scalaj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head> dla każdego źródła na wspólnym stanie. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-3.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome. Po udanym preflight podaj jawnie model i wysiłek. Przekaż bez zmian sprawdzony wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem kompletne parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców. Dla v2 właściciel wybiera read-source, dla v1 czyta wszystkie oryginały.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 5 wolno dokończyć pomiary. Zatrzymaj się przed próbą 6 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy lub dopuszczenia, zerze wykonanych kart, spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora dotyczącej decyzji, wersji, zakresu, karty wymagającej decyzji, powtarzanych nieudanych prób lub samych dokumentów. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia wszystkich źródeł bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez dodatkowego poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
