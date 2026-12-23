# Cycle plan — delivery — the unused --observer-json line goes

**Toolkit version:** 16.13.9
**Generated:** 2026-12-23 10:00:00 CET
**Goal doc:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-goal.md`
**First guide:** `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-1000.md`
**Commit:** b1789cb8cb3d451e03a7bd7cf2ddf10df5de617d
**Entry artifact:** `docs/audits/pragmatic-review-report-v183.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 3
**Stall window:** 2
**Budget decision:** floor medium and bound 3 come from the delivery brief of the source-repair program; the stall window is the default.
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Target: this toolkit repository, worktree `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/observer-removal`, branch `claude/observer-removal-20261223`, based on 16.13.9 (`a50d0c70`). The outcomes come from the delivery brief and the scoped review v183.

Exact target ref: `docs/audits/pragmatic-review-report-v183.md#CR-01`. Every other open ref is legacy integrity outside this cycle.

Boundaries: only deletion; no new state, flag, alias or test; no existing refusal weakened. The delivery session releases after this cycle succeeds, outside every card.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/pragmatic-review-report-v183.md medium --goal` | no | Planned by the delivery session, the resolved judgment owner. |
| 2 | implement | `/start-impl docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md` | no | Preflight `begin_implementation_attempt`; one writer through `wave_driver.py prepare` and Workflow. |
| 3 | verify | `/impl-verify docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md <newer exact implementation report>` | yes | Through `wave_driver.py launch-verify` and its Workflow. |
| 3a | repair | `/start-impl <current guide> <dirty IDs> <exact verification report>` | no | Same-guide repair takes precedence. |
| 4b | closing measure | `/outcome-review docs/audits/pragmatic-review-report-v183.md <closing verification chain head>` | yes | Through `wave_driver.py launch-outcome`. |
| 5 | re-plan | `/impl-guide <exact target IV or EFF report> medium` | yes | Check `references/inline-repair.md` first. |
| 6 | business verification | BC-1 to BC-4 in the Goal doc | no | Record the table. |

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report and original roots | `docs/audits/pragmatic-review-report-v183.md` |
| baseline commit | `git cat-file -t b1789cb8cb3d451e03a7bd7cf2ddf10df5de617d` returned `commit` |
| current guide | `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md` |
| Goal package identity | `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-goal.md`, `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md`, `docs/impl-guides/review-cycle-delivery-20261223-1000.md` |
| start profile | default |
| pending implementation attempt | none before admission |
| resume artifact and evidence | none, new source |
| guardian | off — toolkit target |
| invocation interface | open |

## Goal package and activation

~~~text
Prowadź `docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb delivery bez ponownego audytu kodu. Pozostań na gałęzi `claude/observer-removal-20261223` i uruchamiaj narzędzia przez tools/plumbrule-env. W ramach kart nie instaluj, nie scalaj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Nie zapisuj niczego w repozytorium konsumenta. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/CR/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head> dla każdego źródła na wspólnym stanie. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-4.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Po udanym preflight podaj jawnie model i wysiłek. Przekaż bez zmian sprawdzony wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem kompletne parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 3 wolno dokończyć pomiary. Zatrzymaj się przed próbą 4 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy lub dopuszczenia, zerze wykonanych kart, spadku liczby testów poza dziewięcioma wymienionymi w karcie, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia wszystkich źródeł bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez dodatkowego poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
~~~

## Termination

| Element | Value | Authority |
|---|---|---|
| progress | `left(n)` holds the refs that departed; `entered(n)` is recorded beside it, never netted | phase contract |
| stall window K | 2 consecutive observations without a departure | default |
| round bound | 3 cycle-wide attempts; block before attempt 4 | delivery brief |
| severity floor | medium | delivery brief |
| success | empty target lineage and effect queue, the root measured, all BCs passing | Goal doc |

## Open set at emission

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/code-review-report-v13.md#CR-11` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v15.md#CR-06` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v15.md#CR-07` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-13` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-15` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-17` | unplanned | 💡 low | legacy integrity |
| `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13` | verification open | medium | legacy integrity |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04` | verification open | high | legacy integrity |
| `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04` | unplanned | medium | legacy integrity |
| `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` | verification open | high | legacy integrity |
| `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02` | verification open | medium | legacy integrity |
| `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01` | verification open | medium | legacy integrity |
| `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02` | verification open | medium | legacy integrity |
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` | verification open | high | legacy integrity |
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02` | verification open | medium | legacy integrity |
| `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-02` | verification open | medium | legacy integrity |
| `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-04` | verification open | medium | legacy integrity |
| `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-01` | unplanned | medium | legacy integrity |
| `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-02` | unplanned | medium | legacy integrity |
| `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-03` | unplanned | medium | legacy integrity |
| `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-04` | unplanned | medium | legacy integrity |
| `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-05` | unplanned | low | legacy integrity |
| `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-06` | unplanned | medium | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-03` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-05` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-01` | unplanned | ❌ crit. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-04` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-05` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-06` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-07` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-08` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-09` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-10` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-11` | unplanned | 💡 low | legacy integrity |
| `docs/audits/pragmatic-review-report-v167.md#CR-12` | unplanned | 💡 low | legacy integrity |
| `docs/audits/pragmatic-review-report-v181.md#CR-05` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/pragmatic-review-report-v183.md#CR-01` | unplanned | ⚠️ med. | yes |
| `docs/audits/tests-review-report-v3.md#CR-03` | unplanned | low | legacy integrity |
| `docs/audits/tests-review-report-v3.md#CR-04` | unplanned | low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19` | verification open | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-40` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-41` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-42` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/native-writer-resume-impl-guide-20261222-2140-verify-report-20261223-0115.md#IV-01` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745-verify-report-20260908-2020.md#IV-09` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02` | unplanned | 💡 low | legacy integrity |

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged` or `landed` row outside the inline-repair authorization | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | the delivery brief asks for one patch release after the coordinator's check; a minor or major goes to the operator |
| scope change | `entered(n)` holds a ref outside the exact target lineage | include it or leave it outside |
| decision-needed card | none planned | — |
| non-converging subject | recurrence reaches the threshold | change scope or stop |
| paperwork spinning | the path-only run reaches its threshold | attempt, drop or keep |

## Cost

One attempt: `2 + 1` = 3 sessions. Worst case through 3 rounds: 9, plus the package and one outcome session = 11.

## Iteration ledger

Rows go into the live ledger under `docs/cycle-state/`; the terminal ledger is written once at a terminator.
