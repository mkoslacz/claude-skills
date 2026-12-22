# Cycle plan — direct-change — source-repair P1: unblock, and new repair rules

**Toolkit version:** 16.13.7
**Generated:** 2026-12-22 22:46:15 CET
**Goal doc:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-goal.md`
**First guide:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261222-2140.md`
**Commit:** 015a7327cf2bbfa5f686ce85844a3f7b75180c3e — docs: add source-repair P1 operator findings — unblock the guardian, releases, gates and small fixes; new repair rules (OP-01..OP-12)
**Entry artifact:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Budget decision:** The operator accepted the program, its scope and its order in tmux `plumbrule-review` on 2026-12-22 (`docs/audits/operator-decisions-20261222-2133-source-repair-p1.md#G-466`, with `#G-467`). The delivery brief of that session selects `/review-cycle` with floor `medium` and round bound 5, guardian off (toolkit target). The stall window is the default.
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Target: this toolkit repository, worktree `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules`, branch `claude/p1-unblock-and-repair-rules-20261222`, which contains 16.13.7 (`0478d772`). The requested outcomes are topics 1 to 8 and "Repair rules" of `docs/specs/source-repair-program-20261222-2140.md`. No reference evidence: `direct-change`.

Exact target refs: `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-01`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-02`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-03`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-04`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-05`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-06`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-07`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-08`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-11`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-12`. Every other open ref is legacy integrity outside this cycle. Refs that only the merge of 16.13.8 brings are legacy integrity too: `G-466` keeps that delivery, P2, P3 and Q in other sessions.

Boundaries: each repair names its cause, one owner and what it deletes; new rule text replaces old text; no exemption list, no census, no wording-only test; no weaker protection of committed review data. `references/worker-execution-protocol.md` and `RECOVERY_CONTRACT` do not change. No wave touches `tools/wave_driver.py`, `tools/inner_redispatch.py`, `references/runtime-execution.md`, `references/execution-cost-controls.md` or `references/implementation-report-authorship.md` before `v16.13.8` is on origin and merged. Inside the cycle there is no `version.txt` or `CHANGELOG.md` edit, no `./install.sh`, `core.hooksPath` change, tag, push or release, and no write in a consumer repository. Every `SKILL.md` stays at most 48,000 B and orchestration code at most 4,420,000 B (4,393,636 B at the base; 4,412,260 B at the 16.13.8 writer commit). Self-target: `launch-verify`, `launch-outcome`, `round_close.py report` and the staged dispatcher run from this worktree's own `tools/`.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20261222-2140-source-repair-p1.md medium --goal` | yes | Fresh no-history planner. Done; guide, Goal doc and this plan are committed with the initial registers after package preflight. |
| 2 | implement | `/start-impl docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md` | no | Print `begin_implementation_attempt` admission for the exact current guide and cards first. Native Claude writers through `tools/wave_driver.py prepare` and the Workflow tool: wave 1 with three agents, wave 2 with one, wave 3 with one. |
| 2a | merge of 16.13.8 | the guide's `## Merge of 16.13.8` | no | Once, at a wave boundary after the tag is on origin, at the latest before wave 3 is prepared. The final close pairs each merged path and gets no `--collection`. |
| 2b | rehearsal and replay | the guide's `## Coordinator steps after integration` | no | Once, after the final close and before the implementation report is signed. Acceptance evidence for OP-02, OP-08 and OP-12. |
| 3 | verify | `/impl-verify docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md <newer exact implementation report>` | yes | Fresh independent no-history verifier through this worktree's `wave_driver.py launch-verify` and its Workflow, after the same-head host gate is bound. |
| 3a | repair | `/start-impl <current guide> <dirty IDs> <exact verification report>` | no | Same-guide repair takes precedence. Admit the exact selection before agents and repeat step 3 with a new report. Preserve all IVs. |
| 4b | closing measure | `/outcome-review docs/audits/operator-findings-20261222-2140-source-repair-p1.md <closing verification chain head>` | yes | Only after cumulative clean, complete global gates and an empty current-branch target, through this worktree's `wave_driver.py launch-outcome`. |
| 5 | re-plan | `/impl-guide <exact target IV or EFF report> medium` | yes | Check `references/inline-repair.md` eligibility first. Retain all five identity fields and counters, replace the current guide and return to step 2. |
| 6 | business verification | Check BC-1 through BC-7 in the Goal doc. | no | Record the complete table, no outstanding effect queue or target work, and the terminal result. |
| 7 | delivery status | the guide's `## Release steps, outside every card` | no | After success. Write `DELIVERY-STATUS.md` as the delivery brief asks and wait for the coordinating session. The release is not part of this cycle and spends no round. |

No opening or closing code audit applies to direct-change. An emitted EFF replaces only its branch. An achieved outcome emits no new work. Pass the resolved model and effort explicitly to every launched owner. Begin every independent brief with validated unchanged `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>` stdout and the mechanical launch envelope. Supply only the exact invocation and paths, `references/untrusted-content.md` and the prohibition on passing implementation reasoning. Serialize verification in a shared checkout. Unavailable independence blocks.

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report and original roots | `docs/audits/operator-findings-20261222-2140-source-repair-p1.md` |
| baseline commit | `git cat-file -t 015a7327cf2bbfa5f686ce85844a3f7b75180c3e` returned `commit` |
| current guide | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md` |
| Goal package identity | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-goal.md`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`, `docs/impl-guides/review-cycle-direct-change-20261222-2140.md` |
| start profile | default throughout, no promoted suffix |
| pending implementation attempt | none before admission, cleared by report acceptance |
| resume artifact and evidence | none, new source |
| cost | one implementation attempt and fresh verification per round; all three waves are one attempt |
| external precondition | tag `v16.13.8` on origin, for wave 3 only |
| role transport | Claude Code orchestrator (delivery session of the source-repair program); fresh Claude no-history judgment owners for source authoring, planning, verification and outcome; Claude writers through `wave_driver.py prepare` and the Workflow tool |
| guardian | off — toolkit target |
| invocation interface | open |

## Delivery phase snapshot

```text
entry_projection: none
root_sources: [docs/audits/operator-findings-20261222-2140-source-repair-p1.md]
work_source: docs/audits/operator-findings-20261222-2140-source-repair-p1.md
effect_source: none
outcome_pending: [docs/audits/operator-findings-20261222-2140-source-repair-p1.md]
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md
current_guide: docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-01, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-02, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-03, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-04, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-05, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-06, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-07, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-08, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-11, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-12]
O(0): finding_guard.py open --root . at 015a7327, cardinality 90; the live ledger's first row records its digest at ledger-init
left(0): []
entered(0): []
target_subset: [docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-01, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-02, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-03, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-04, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-05, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-06, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-07, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-08, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-11, docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-12]
entering_ref_accounting: []
severity_floor: medium
delivery_round: 0/5
```

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost and global and target deltas in authoritative reports and the live ledger. After staged-role checks, commit and digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

## Goal package and activation

Use this exact condition as the direct phase-driver directive in run mode after committed package replay; Goal is not activated.

~~~text
Prowadź `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb direct-change bez ponownego audytu kodu. Pozostań na gałęzi `claude/p1-unblock-and-repair-rules-20261222` i uruchamiaj narzędzia przez tools/plumbrule-env. Nie instaluj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Jedyne dozwolone scalenie to krok `Merge of 16.13.8` z przewodnika. Nie zapisuj niczego w repozytoriach konsumentów. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy historyczne i wpisy z tego scalenia pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md. Falę 3 przygotuj dopiero po scaleniu v16.13.8. Po integracji, a przed podpisaniem raportu, wykonaj kroki koordynatora z przewodnika. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty na tym samym przewodniku przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV. Wymagaj pełnej regresji, kontroli jakości i audytu spójności.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zastąp bieżący przewodnik, zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji całego zakresu, zamknięciu docelowych OP/IV/EFF bieżącej gałęzi i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head>. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-7.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Podaj jawnie model i wysiłek. Przekaż bez zmian wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem parametry uruchomienia z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Fale, fazy, pomiary i O(n) nie zużywają rund. Po rundzie 5 wolno dokończyć pomiary. Zatrzymaj się przed próbą 6 lub po dwóch kolejnych pustych left(n). Zatrzymaj się też przy braku niezależnego wykonawcy, zerze wykonanych kart, spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia źródła bez nowego EFF oraz pozytywnych BC i kontroli. Przy zakończeniu zapisz pełny rejestr końcowy tylko raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
~~~

## Termination

| Element | Value | Authority |
|---|---|---|
| progress | `left(n)` contains all globally departed refs. Record `entered(n)` separately without netting. | phase contract |
| stall window K | 2 consecutive observations without a departure | default |
| round bound | 5 cycle-wide attempts. Round 5 can complete verification and outcomes. Block before attempt 6. | delivery brief |
| severity floor | medium | delivery brief |
| subject recurrence | one attempted cycle without a fresh finding for OP-05 and OP-06, zero for the other ten; the first guide's prior-cycle lines name them. Recheck each new subject. | impl-guide Step 1 |
| success | Empty target lineage and effect queue, the root measured, final outcomes without EFF, complete checks and all BCs passing. | Goal doc |

Stop on any operator gate, zero cards implemented, a weakened test, an unexplained test-count drop or a failed required check. At SUCCESS or BLOCKED write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED terminates with an immutable handover and cannot establish success.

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
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-01` | unplanned | high | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-02` | unplanned | high | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-03` | unplanned | high | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-04` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-05` | unplanned | high | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-06` | unplanned | high | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-07` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-08` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09` | unplanned | high | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-11` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-12` | unplanned | medium | yes |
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
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745-verify-report-20260908-2020.md#IV-09` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02` | unplanned | 💡 low | legacy integrity |

### Parked branches

Read-only `git branch --no-merged` and `git rev-list --count` against `015a7327`, with the last column restricted to audit, guide and cycle-state roots. No parked branch is adopted. `guardian/native-writer-resume-20261222` is the running 16.13.8 delivery, not a parked one.

| Branch | Ahead | Lifecycle commits |
|---|---|---|
| `backup/b13-pre-reset-0207` | 4 | 0 |
| `claude/b12-ai-review-concurrency-and-cycle-fixes-20261213` | 2 | 2 |
| `claude/foreign-repo-dispatch-refusal-spec-20261008` | 1 | 0 |
| `claude/probe-repair-20261007` | 6 | 4 |
| `claude/three-toolkit-fixes-20261015` | 3 | 2 |
| `codex/spa-php-probe-calibration-20261016` | 7 | 0 |
| `codex/spa-php-probe-calibration-r2-20261016` | 11 | 0 |
| `codex/spa-protected-sol-override-20261015` | 1 | 0 |
| `codex/spa-signer-override-20261015` | 1 | 0 |
| `codex/training-global-gate-recovery-16171` | 1 | 1 |
| `feat/swift-probe-runner-20261005` | 10 | 2 |
| `guardian/inline-iv-outcome-20261222` | 1 | 1 |
| `guardian/native-writer-resume-20261222` | 5 | 4 |
| `guardian/preflight-admission-20261209` | 2 | 2 |
| `guardian/reportkit-prevhead-20261209` | 5 | 3 |
| `wip/20260910-r29-wave1-impl5` | 1 | 0 |
| `wip/20260910-r29-wave1-impl6` | 1 | 0 |
| `wip/20260913-1320-review-cycle` | 21 | 6 |
| `wip/cleanup-20261107/c23-1612-20261103-outcome-22-scratch-g198-c` | 1 | 0 |
| `wip/cleanup-20261107/c23-1612-20261103-outcome-23-scratch-g198-c` | 1 | 0 |
| `wip/cleanup-20261107/c23-1612-20261103-records.noindex-c23-16127-w1-launch-verify-verifier-stage-clone` | 1 | 1 |
| `wip/cleanup-20261107/c23-1612-20261103-v16125-plan-probe` | 1 | 0 |
| `wip/cleanup-20261107/c23-1612-20261103-v16126-plan-probe` | 1 | 0 |
| `wip/cleanup-20261107/c23-1612-20261103-v16127-plan-probe` | 1 | 0 |
| `wip/cleanup-20261107/c23-1612-20261103-v66-clone` | 1 | 0 |
| `wip/cleanup-20261107/c23-1612-20261103-v66-toolkit` | 1 | 0 |
| `wip/cleanup-20261107/c23-1612-20261103-v67-clone` | 1 | 1 |
| `wip/cleanup-20261107/c23-1612-20261103-v67-obs-16124` | 1 | 1 |
| `wip/cleanup-20261107/c23-1612-20261103-v67-obs-16125` | 1 | 1 |
| `wip/cleanup-20261107/c23-1612-20261103-v68-clone` | 1 | 1 |
| `wip/cleanup-20261107/c23-1612-20261103-v70-work-target` | 1 | 1 |
| `wip/cleanup-20261107/claude-skills-.claude-worktrees-wf_c386a86c-6da-1` | 1 | 0 |
| `wip/cleanup-20261107/claude-skills-worktrees-review-cycle-r30-20260913` | 22 | 6 |
| `wip/cleanup-20261107/nop-scratch-tk` | 1 | 0 |
| `wip/cleanup-20261107/v71-review-20261107-work` | 1 | 0 |
| `worktree-wf_9c42ab6d-952-8` | 1 | 0 |

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change inside the cycle | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the exact target lineage, other than one that only the merge of 16.13.8 brings | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision (none does) | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | change scope or stop |
| paperwork spinning | the separate path-only run reaches its recorded threshold | attempt the subject, drop it, or keep writing about it |
| orchestration cap | the joined tree would exceed 4,420,000 B after subtraction | what goes, or a new cap |

## Cost

Σ attempt costs: `Σ(2 + implementation_agents(round))` through 5 rounds. Round 1 has 5 implementation agents, so 7 sessions; a repair round has at most 5, so at most 7. The bound is 35 sessions, plus one planning session and one outcome session = 37. Expected: one round (7) + planning + outcome = 9. The merge inside the attempt adds no session. `bytes(guide)` = 120,520 B.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact

Rows live in the committed live ledger that `round_close.py ledger-init` creates; the terminal ledger is written once at the terminator.
