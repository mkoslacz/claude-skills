# Cycle plan — delivery — B-15 gate-command guard, writer report gate, pre-close docs, Codex verifier floor and orchestration headroom

**Toolkit version:** 16.12.90
**Generated:** 2026-12-15 00:10:16 CET
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261215-0010.md`
**Commit:** e2d2159ca1f0f97b815819f70e168cc74a1f6836 — docs: add Package B-15 operator-findings source report (OP-01..OP-05)
**Entry artifact:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md`
**First guide:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`
**Goal doc:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-goal.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Budget decision:** The operator requested a full autonomous Review Cycle run on 2026-12-15 with no bound named, so the default bound of five delivery attempts applies.
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Deliver `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-01`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-02`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-03`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-04`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-05`. The source report's Handoff names floor `low`; every target finding is high or medium. Every other open ref is legacy integrity outside this cycle's scope. Work stays in `/Users/botmateusz/workspaces/claude/claude-skills-b15` on branch `claude/b15-gate-command-writer-report-and-headroom-20261214`: no merge to `main`, no `./install.sh`, no `version.txt` or `CHANGELOG.md` change, no push and no tags. Every `SKILL.md` stays at most 48,000 B with zero `tools/skill_payload_budget.py` warnings; orchestration code must reach at most 4,380,000 B while `ORCHESTRATION_CODE_CAP_BYTES` stays `4_420_000`. Baseline at `e2d2159c`: largest skill `impl-verify` 47,484 B, orchestration code 4,414,199 B.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md low --goal` | yes | Fresh planner `claude-opus-5-5` at `xhigh` (`launch_preconditions.py rung --task-class planning`). Done; package tuple frozen. |
| 2 | implement | `/start-impl docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md` | no | Admit `begin_implementation_attempt` for this guide and its cards first. For repairs append the exact dirty IDs and the feedback verification path, retaining every IV. Native Claude Workflow writers through `tools/wave_driver.py prepare`; no executor act. |
| 3 | verify | `/impl-verify docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md <new implementation report>` | yes | Before each dispatch snapshot the post-report HEAD, run the full published host gate, bind the log and supply the descriptor in admission. Independent verifier at the protected judgment floor. |
| 4b | closing measure | `/outcome-review docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md <closing verification>` | yes | After cumulative clean, measure all five effects on the common head and drain each effect branch in order. |
| 5 | re-plan | `/impl-guide <exact target IV or EFF report> low` | yes | Only after dirty repairs. Substitute the newly admitted guide in later invocations. Retain package identity, counters, root and profile. |

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report and only original root | `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md` |
| baseline commit | `e2d2159ca1f0f97b815819f70e168cc74a1f6836` passed `git cat-file -t` as `commit` |
| current guide | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md` |
| Goal package identity | `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-goal.md`, `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`, `docs/impl-guides/review-cycle-delivery-20261215-0010.md` |
| start profile | default for every guide |
| pending implementation attempt | none until `begin_implementation_attempt` admits round 1 |
| original roots | `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md` |
| resume artifact | none |
| resumed phase/evidence | none — new package |
| cost | per executable `/start-impl` → fresh-verify attempt; waves stay inside that round |
| role transport | Claude Code orchestrator `claude-opus-5-5` at `high` (operator-chosen main session); fresh Claude judgment owners for planning, verification and outcome |
| guardian | off — toolkit target (target and configured `skills_root` share one Git common directory) |
| invocation interface | open |

## Delivery phase snapshot

Delivery round 0 of 5. The first guide is the current and closure guide. The sole root is the work source and pending outcome. The effect queue, effect source, projection, preceding implementation, verification head and repair selection are empty. The live ledger owns complete observations and stage evidence.

## Goal package and activation

The direct phase driver uses this condition as its directive; Goal is not activated.

~~~text
Prowadź docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-goal.md według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Tylko Review Cycle `run` lub jawna decyzja operatora upoważnia do pracy wielu agentów w podanych granicach. Samo przygotowanie warunku jej nie uruchamia.
Wybierz dozwoloną fazę. W raporcie lub rejestrze zapisz pełny stan, BC, dobór i dopuszczenie wykonawców, wyniki kontroli, zmiany zbioru celów i koszty. Po sprawdzeniu roli w indeksie, commicie i obliczeniu skrótu zwróć tylko artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector, next_action. Ten skrót nie zastępuje dowodów.
Przed /start-impl wywołaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero po dopuszczeniu uruchom /start-impl <guide>, a przy naprawie /start-impl <guide> <repair-IDs> <exact-verify-report>. Po nowszym raporcie wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw na tym samym przewodniku karty nadal wymagające zmian. Zachowaj wszystkie otwarte IV w kolejnej weryfikacji. Dopiero po domknięciu kart przygotuj przewodnik IV. Każdy /impl-guide zachowuje goal_doc, first_guide, parent_cycle, severity_floor i start_profile. Przekaż --runtime-profile promoted tylko dla start_profile=promoted.
Zamknij gałąź po pełnej weryfikacji, regresji, kontroli jakości i całościowym audycie, gdy zbiór otwartych OP/IV/EFF tej gałęzi jest pusty. Dla każdego źródła uruchom osobno /outcome-review <current-source> <verification_chain_head> na tym samym końcu łańcucha. Rozlicz effect_queue po kolei. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Zapisz wyniki BC-1..BC-4. Nie osłabiaj testów ani nie zmniejszaj ich liczby.
Każdy /impl-verify i /outcome-review wykonuje osobny agent bez historii z jawnie wybranym modelem i poziomem rozumowania. Najpierw przekaż zweryfikowany, dosłowny wynik `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>` zgodnie z references/worker-execution-protocol.md, następnie komplet parametrów z references/runtime-execution.md. Podaj tylko wywołanie, ścieżki, references/untrusted-content.md i zakaz przekazywania rozumowania wykonawców. W v2 oceniający wybiera read-source, w v1 czyta oryginały w całości.
delivery_round obejmuje jedną próbę /start-impl i niezależną weryfikację. Fale, fazy, zadania, pomiary skutków i O(n) nie zużywają rund. Po weryfikacji rundy 5 wolno zamknąć cykl. Zatrzymaj go jako BLOCKED przed próbą 6 lub po dwóch kolejnych pustych left(n), przy braku niezależnej oceny albo chronionego wykonania, niespełnionej kontroli, zerze wykonanych kart, zmianie wersji lub zakresu, braku zbieżności, jałowej dokumentacji lub decyzji operatora do podjęcia (w tym rejected/discharged/landed).
SUCCESS wymaga pustych target_open_refs i effect_queue, osiągnięcia skutków wszystkich źródeł oraz spełnienia BC i kontroli. W SUCCESS lub BLOCKED zapisz pełny rejestr końcowy dokładnie raz, sprawdź rolę w indeksie, zatwierdź i oblicz skrót. Na żądanie operatora chroniony właściciel wystawia poświadczenie. Wtedy liczy się wyłącznie zgodny wiersz z terminal_goal_handoff(expected, marker, state). W pozostałych przypadkach wystarcza dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
~~~

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between iterations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; block only before `/start-impl` attempt 6 | this plan (default 5) |
| severity floor | low | source report Handoff |
| subject recurrence | every subject has zero attempted cycles at intake (guide `### Lineage and attempts`) | `impl-guide` Step 1 |
| success | machine target and effect queue empty, every effect achieved, BC-1..BC-4 pass, global gates green, `cycle_complete` from resume | this plan |

## Open set at emission

O(0) SHA-256 `6aadf6bcb3906b3fbde0f59552fd01b8cbace81cb7ed6998b3b007f0fde0200c` over 83 canonically ordered refs. Initial left and entered sets are empty. The five B-15 refs are the target subset.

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
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-01` | unplanned | high | B-15 |
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-02` | unplanned | high | B-15 |
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-03` | unplanned | medium | B-15 |
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-04` | unplanned | medium | B-15 |
| `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-05` | unplanned | medium | B-15 |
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

### Parked branches at intake

Counts use `HEAD..<branch>` from `e2d2159ca1f0f97b815819f70e168cc74a1f6836`, with lifecycle counts limited to declared audit, implementation and cycle-state roots. Parked refs are reported, not re-planned.

| Branch | Commits ahead | Lifecycle commits ahead |
|---|---:|---:|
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
| `guardian/gitlink-gate-overlay-20261214` | 1 | 1 |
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
| version bump | `CHANGELOG.md` or `version.txt` would change — excluded by the operator | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the exact target lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision — none at intake | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | change scope or stop |
| paperwork spinning | the separate path-only run reaches its recorded threshold | attempt the subject, drop it, or keep writing about it |

## Cost

Initial attempt: `/start-impl` plus fresh `/impl-verify` plus two implementation agents = 4 sessions. One planner and one closing outcome session give 6 planned sessions before report signing or repair. Five attempts of this two-writer size plus the planner and a single outcome use 22 sessions; re-plans and repeated outcomes are additional if needed. The first guide is 45,753 B.
