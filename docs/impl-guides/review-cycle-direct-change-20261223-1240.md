# Cycle plan — direct-change — source-repair P2, wave W1: the closing path

**Toolkit version:** 16.13.11
**Generated:** 2026-12-23 14:10:00 CET
**Goal doc:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261223-1240.md`
**Commit:** 8d5489a1e8801adef3f1f8e690ff8483edad7193 — Release 16.13.11: the unused --observer-json goes, one host hold per final close, one severity scale (v183 CR-01, v186 CR-01, v185 CR-01)
**Entry artifact:** `docs/audits/operator-findings-20261223-1212-closing-path.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 4
**Stall window:** 2
**Budget decision:** The coordinating session set floor `medium`, round bound 4, the default stall window and guardian off for this wave, under the operator's order that the source quotes as E-01 (messages `37d4f7e0` and `4f6f0202` of 2026-12-23). `docs/audits/operator-decisions-20261223-1336-source-repair-p2-scope.md#G-480` records what package P2 may remove; it covers the scope of the package and sets no budget.
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Target: this toolkit repository, worktree `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p2-w1-closing-path`, branch `claude/p2-w1-closing-path-20261223`, which starts at 16.13.11 (`8d5489a1e8801adef3f1f8e690ff8483edad7193`). The requested outcomes are the seven findings of the source. `docs/audits/pragmatic-review-report-v182.md#CR-01` and `#CR-03` close with them; they are cited by a card and are not a root of this cycle. No reference evidence: `direct-change`.

Admitted target refs: `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-01`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-02`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-04`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-05`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-06`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08`, `docs/audits/pragmatic-review-report-v182.md#CR-01`, `docs/audits/pragmatic-review-report-v182.md#CR-03`. Every other open ref is legacy integrity outside this cycle, refs that only a merge of `main` brings included.

Boundaries: the closing path and the draft checks only. Attempts, replans, resumption acts and launches keep the old phase machine until wave W2. No operator question is open (`docs/audits/operator-decisions-20261223-1336-source-repair-p2-scope.md#G-480`). A missing writer base commit stays refused for good. The full re-audit call and the terminal attestation may be removed, and a committed approval may take effect without being named, but by later waves of P2, not by this one. The repair of a card that waits for the operator is W2's. Where and when a final close writes ledger rows belongs to reviews v187 and v188. No exemption list, date gate, version comparison or tolerance branch; no consumer content; no weaker protection of committed review data. Inside the cycle there is no `version.txt` or `CHANGELOG.md` edit, no `./install.sh`, `core.hooksPath` change, tag, push or release, and no write in a consumer repository. Self-target: `launch-verify`, `launch-outcome`, `round_close.py report` and the staged dispatcher run from this worktree's own `tools/`.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20261223-1212-closing-path.md medium --goal` | yes | Fresh no-history planner. The guide, the Goal doc and this plan are committed with the initial registers after the package preflight. The decision record and the source are committed before them (`01bb82a3`, `9bf436ce`). |
| 2 | implement | `/start-impl docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md` | no | Print the `begin_implementation_attempt` admission for the exact guide and cards first. Native Claude writers through `tools/wave_driver.py prepare` and the Workflow tool: wave 1 with two agents, waves 2 and 3 with one each. The closes of waves 1 and 2 run as the guide's `## Closing a wave` says. |
| 2a | merge of the next release | the guide's `## Merges of main` | no | After the close of wave 2 and before wave 3 is prepared, if the release that holds reviews v187, v188 and v189 is out by then. Rehearse it in a scratch clone first. After it the final close gets one pair per merged path and no `--collection`. |
| 2b | comparison | the guide's `## Orchestrator steps outside the repository` | no | After the final close and before the implementation report is signed. Copies stay outside the repository; the report records counts and verdicts. |
| 3 | verify | `/impl-verify docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md <newer exact implementation report>` | yes | Fresh independent no-history verifier through this worktree's `wave_driver.py launch-verify` and its Workflow, after the same-head host gate is bound. |
| 3a | repair | `/start-impl <current guide> <dirty IDs> <exact verification report>` | no | Same-guide repair takes precedence. Admit the exact selection before agents and repeat step 3 with a new report. Preserve all IVs. |
| 4 | closing measure | `/outcome-review docs/audits/operator-findings-20261223-1212-closing-path.md <closing verification chain head>` | yes | Only after cumulative clean, complete global gates and an empty current-branch target, through this worktree's `wave_driver.py launch-outcome`. |
| 5 | re-plan | `/impl-guide <exact target IV or EFF report> medium` | yes | Check `references/inline-repair.md` eligibility first. Retain all five identity fields and counters, replace the current guide and return to step 2. |
| 6 | business verification | Check BC-1 through BC-7 in the Goal doc. | no | Record the complete table, no outstanding effect queue or target work, and the terminal result. |
| 7 | delivery status | the guide's `## Release steps, outside every card` | no | After success. The release is not part of this cycle and spends no round. |

No opening or closing code audit applies to direct-change. An emitted EFF replaces only its branch. An achieved outcome emits no new work. Pass the resolved model and effort explicitly to every launched owner. Begin every independent brief with validated unchanged `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>` stdout and the mechanical launch envelope. Supply only the exact invocation and paths, `references/untrusted-content.md` and the prohibition on passing implementation reasoning. Serialize verification in a shared checkout. Unavailable independence blocks.

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report and original roots | `docs/audits/operator-findings-20261223-1212-closing-path.md` |
| baseline commit | `git cat-file -t 8d5489a1e8801adef3f1f8e690ff8483edad7193` returned `commit` |
| current guide | `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md` |
| Goal package identity | `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240-goal.md`, `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md`, `docs/impl-guides/review-cycle-direct-change-20261223-1240.md` |
| start profile | default throughout, no promoted suffix |
| pending implementation attempt | none before admission, cleared by report acceptance |
| resume artifact and evidence | none, new source |
| cost | one implementation attempt and fresh verification per round; all three waves are one attempt |
| external precondition | none for waves 1 and 2; the next release is merged before wave 3 if it is out |
| role transport | Claude Code orchestrator (delivery session of the source-repair program); fresh Claude no-history judgment owners for source authoring, planning, verification and outcome; Claude writers through `wave_driver.py prepare` and the Workflow tool |
| guardian | off — toolkit target |
| invocation interface | open |

## Delivery phase snapshot

```text
entry_projection: none
root_sources: [docs/audits/operator-findings-20261223-1212-closing-path.md]
work_source: docs/audits/operator-findings-20261223-1212-closing-path.md
effect_source: none
outcome_pending: [docs/audits/operator-findings-20261223-1212-closing-path.md]
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md
current_guide: docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [docs/audits/operator-findings-20261223-1212-closing-path.md#OP-01, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-02, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-04, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-05, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-06, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08, docs/audits/pragmatic-review-report-v182.md#CR-01, docs/audits/pragmatic-review-report-v182.md#CR-03]
O(0): finding_guard.py open --root . at 9bf436ce, cardinality 89; the live ledger's first row records its digest at ledger-init
left(0): []
entered(0): []
target_subset: [docs/audits/operator-findings-20261223-1212-closing-path.md#OP-01, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-02, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-04, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-05, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-06, docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08, docs/audits/pragmatic-review-report-v182.md#CR-01, docs/audits/pragmatic-review-report-v182.md#CR-03]
entering_ref_accounting: []
severity_floor: medium
delivery_round: 0/4
```

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost and global and target deltas in authoritative reports and the live ledger. After staged-role checks, commit and digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

## Goal package and activation

Use this exact condition as the direct phase-driver directive in run mode after committed package replay; Goal is not activated.

~~~text
Prowadź `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb direct-change bez ponownego audytu kodu. Pozostań na gałęzi `claude/p2-w1-closing-path-20261223` i uruchamiaj narzędzia przez tools/plumbrule-env. Nie instaluj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Main scalaj tylko na granicy fal, według przewodnika. Nie zapisuj niczego w repozytoriach konsumentów ani ich treści w tym repozytorium. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md. Autorzy uruchamiają tylko testy celowane. Po integracji, a przed podpisaniem raportu, wykonaj kroki orkiestratora z przewodnika. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji, zamknięciu docelowych OP/CR/IV/EFF i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head>. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-7.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Podaj jawnie model i wysiłek. Przekaż bez zmian wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem parametry z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Po rundzie 4 wolno dokończyć pomiary. Zatrzymaj się przed próbą 5 lub po dwóch kolejnych pustych left(n), a także przy braku niezależnego wykonawcy, zerze wykonanych kart, niewyjaśnionym spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia źródła bez nowego EFF, pozytywnych BC oraz kontroli zapisanych w raporcie weryfikacji. Pełnej bramki nie powtarzaj po weryfikacji, chyba że od zweryfikowanego commita zmienił się plik spoza artefaktów tego cyklu (BC-7). Zapisz pełny rejestr końcowy raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
~~~

## Termination

| Element | Value | Authority |
|---|---|---|
| progress | `left(n)` contains all globally departed refs. Record `entered(n)` separately without netting. | phase contract |
| stall window K | 2 consecutive observations without a departure | default |
| round bound | 4 cycle-wide attempts. Round 4 can complete verification and outcomes. Block before attempt 5. | coordinating session |
| severity floor | medium | coordinating session |
| subject recurrence | zero attempted cycles for every subject; the guide's prior-cycle lines name them. Recheck each new subject. | impl-guide Step 1 |
| success | Empty target lineage and effect queue, the root measured, final outcomes without EFF, complete checks and all BCs passing. | Goal doc |

Stop on any operator gate, zero cards implemented, a weakened test, an unexplained test-count drop or a failed required check. At SUCCESS or BLOCKED write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED terminates with an immutable handover and cannot establish success.

## Open set at emission

Read at `9bf436ce`, which holds the base, the decision record and the source: 89 open refs of 2,197, the 82 of the base and the seven of the source.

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
| `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-01` | unplanned | critical | yes |
| `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-02` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03` | unplanned | critical | yes |
| `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-04` | unplanned | critical | yes |
| `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-05` | unplanned | critical | yes |
| `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-06` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08` | unplanned | medium | yes |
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
| `docs/audits/pragmatic-review-report-v182.md#CR-01` | unplanned | ❌ crit. | yes |
| `docs/audits/pragmatic-review-report-v182.md#CR-03` | unplanned | ⚠️ med. | yes |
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

### Parked branches

Read-only `git branch --no-merged` at `9bf436ce` lists 40 branches. No parked branch is adopted. Four belong to running sessions: `claude/severity-scale-20261223` with `claude/close-row-reuse-20261223` (reviews v187 to v189, the next release), `claude/p1-unblock-and-repair-rules-20261222` and `guardian/held-decision-card-20261223`, which may land on `main` while this cycle runs (the guide's `## Merges of main`). `claude/p2-source-repair-20261223` is this package's own reading branch and holds P1's commits.

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change inside the cycle | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the exact target lineage, other than one that only a merge of `main` brings | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision (none does) | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | change scope or stop |
| paperwork spinning | the separate path-only run reaches its recorded threshold | attempt the subject, drop it, or keep writing about it |
| orchestration cap | the joined tree would exceed 4,420,000 B after subtraction | what goes, or a new cap |

No card waits for the operator, and no operator question is open. A missing writer base commit stays refused for good (`G-480`, "Refused"); a missing head is printed.

## Cost

Σ attempt costs: `Σ(2 + implementation_agents(round))` through 4 rounds. Round 1 has 4 implementation agents, so 6 sessions; a repair round has at most 4, so at most 6. The bound is 24 sessions, plus one planning session and one outcome session = 26. Expected: one round.

A close of any wave runs the tests that `tools/round_close.py` reaches, which is nearly the whole suite, and takes about 15 minutes of the whole host plus the queue; the full gate runs once, at the final close. Merging waves 2 and 3 would save one close and was decided against (the guide's `## Execution plan`). The comparison with the copies is one `resume` for each recorded cycle before and after; the slowest recorded one took 98 s.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact

Rows live in the committed live ledger that `round_close.py ledger-init` creates; the terminal ledger is written once at the terminator.
