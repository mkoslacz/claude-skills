# Goal — B-21 Claude protected launches dispatch the canonical pair their envelope binds

**Toolkit version:** 16.13.3
**Generated:** 2026-12-21 22:40:00 CET
**Goal doc:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-goal.md`
**First guide:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261221-2224.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md`

## Goal

Make every Claude protected launch dispatch to Workflow `agent()` exactly the canonical model and effort its envelope binds. The consumer's outcome owner is then admitted, and a verifier can no longer run an older release than its launch resolved. The `--model` family-alias input, the new-admission pair check and every published protection stay unchanged.

## Business acceptance criteria

These criteria stay fixed across every repair and replan. Read them at the closing verification head, using the source readings and real fixture launches.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A Claude `launch-outcome --model <family alias>` whose catalogue lists a newer release than the client's alias picks dispatches `agent()` with exactly its envelope's canonical pair. That native pair passes the unchanged new-admission pair check, and the release one older is still refused. | Re-run the OP-01 reading for `{'exit': 0, 'envelope': ['claude-opus-5-6', 'high'], 'agent()': ['claude-opus-5-6', 'high']}`. Against that launch's own `launch-context.json`, call `protected_runtime_record._require_judgment_floor`: it must admit native `claude-opus-5-6`/`high` and raise `ProtectedAdmissionError` for `claude-opus-5-5`/`high`. |
| BC-2 | A Claude `launch-verify --model <family alias>` dispatches exactly the canonical pair its launch resolved (`resolved_model`/`resolved_effort`), and the shared dispatch validator refuses any other Claude model in that slot. | Re-run the OP-02 reading for `{'exit': 0, 'resolved': ['claude-opus-5-6', 'xhigh'], 'agent()': ['claude-opus-5-6', 'xhigh']}`. Check that `validate_verify_call` with resolved `claude-opus-5-6` refuses `opus`, `claude-opus-5-5` and `claude-sonnet-5-5` and admits `claude-opus-5-6`. |
| BC-3 | No Claude Workflow `agent()` argument dict in `tools/*.py` carries the operator's CLI model token, and the class sweep finds a newly planted one. | Run the `docs/audits/pragmatic-review-report-v175.md#CR-01` sweep: it prints no line. Plant `{"phase": "Verify", "model": inputs.model}` in a `tools/*.py` file in a managed probe worktree: the sweep prints exactly that file. |
| BC-4 | The repair is subtractive and keeps every published protection. A canonical ID given as `--model` is still refused by both launches. `tools/protected_runtime_record.py`, `tools/claude_models.py` and `tools/launch_preconditions.py` are byte-identical to the base. The change adds no resolver, alias table, registry, sidecar, state or envelope field. The full local gate block in `CLAUDE.md` is green with unchanged coverage floors and no test-count drop from the recorded 7,626. Every `SKILL.md` is at most 48,000 B and orchestration code at most 4,420,000 B. There is no merge, installation, version or changelog edit, tag, push or release. | Run the published block and `python3 tools/skill_payload_budget.py` at the closing head and compare the test count. Run `launch_verify(model="claude-opus-5-5")` and a canonical `--model` to `launch_outcome`, and confirm that both refuse. Inspect the cumulative diff against `e10360fbd743e071d0f170f0202be84156071bbe` for the three byte-identical files, added state or fields, and changes to `version.txt` or `CHANGELOG.md`. Check that the branch is unmerged and unpushed. |

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope` on `claude/b21-claude-alias-envelope-20261221`. Run every toolkit command and gate there through `tools/plumbrule-env`. Guardian is off for this toolkit target, and blocker mode (G-426) applies. Do not merge to `main`, run `./install.sh`, edit `version.txt` or `CHANGELOG.md`, tag, push or release. Launch writers only through `tools/wave_driver.py prepare` and the Workflow tool. Launch the verifier and outcome owner through this worktree's own `wave_driver.py launch-verify` and `launch-outcome`. Report any refusal they print verbatim (source B-06). Never write to a consumer repository.

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Committed replay comes before any launch. Admit the exact guide and cards through `begin_implementation_attempt` before any agent runs. Start with `/start-impl docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`. All waves stay inside that one attempt.
2. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Each implementation attempt plus its fresh verification spends one delivery round. Repair cumulatively dirty cards first, on the same guide, with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs through verification.
3. Before replanning eligible IV/EFF work, consult `references/inline-repair.md`. For a required replan, invoke `/impl-guide <exact-report> medium` and replace the current guide. Every successor guide and report carries the goal doc, first guide, parent cycle, floor and default profile unchanged. Waves, outcomes, observations and guide creation spend no rounds.
4. `/outcome-review <current-source> <verification_chain_head>` is permitted only after cumulative clean verification, with current-branch target work empty and global checks complete. Measure every original root against the same closing head, then drain the effect branches in order. An EFF replaces only its own branch, and an achieved outcome emits nothing. Every verification and outcome uses a freshly admitted no-history owner.
5. Business-verify every BC and record the full pass/fail table. Success requires empty target and effect queues, all roots accounted for, and complete regression, quality and consistency checks.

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
Prowadź `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb direct-change bez ponownego audytu kodu, w trybie blokera (G-426). Pozostań na gałęzi `claude/b21-claude-alias-envelope-20261221` i uruchamiaj narzędzia przez tools/plumbrule-env. Nie instaluj, nie scalaj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head> dla każdego źródła na wspólnym stanie. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-4.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Po udanym preflight podaj jawnie model i wysiłek. Przekaż bez zmian sprawdzony wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem kompletne parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców. Dla v2 właściciel wybiera read-source, dla v1 czyta wszystkie oryginały.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 5 wolno dokończyć pomiary. Zatrzymaj się przed próbą 6 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy lub dopuszczenia, zerze wykonanych kart, spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora dotyczącej decyzji, wersji, zakresu, karty wymagającej decyzji, powtarzanych nieudanych prób lub samych dokumentów. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia wszystkich źródeł bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez dodatkowego poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
