# Cycle plan — direct-change — run-wave readability: per-wave stage rows and per-agent report files

**Toolkit version:** 16.12.97
**Generated:** 2026-12-19 23:15:00 CET
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261219-2315.md`
**Commit:** cabd91e7c737d937b35bcb74323043ef017e8281 — docs: add run-wave readability operator findings (OP-01..OP-04) and the accepted specification
**Entry artifact:** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md`
**First guide:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md`
**Goal doc:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Budget decision:** On 2026-12-19 the operator directed the run-status fallback delivery with a minor release in the guardian session (source E-01) and accepted the specification's mechanisms (E-02). The coordinator runs it as a toolkit `direct-change` review cycle in `run` mode: floor `low`, the default bound of five rounds and stall window 2. The operator set no other budget.
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Target: this toolkit repository, worktree `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpvejufv0b/rw`, branch `claude/rw-run-wave-readability-20261219`. The requested outcome comes from the operator's run-status fallback direction (intake 20261219-2145) and the agreed specification `docs/specs/rw-run-wave-readability-20261219-2230.md`. The binding shape constraints are in `docs/audits/pragmatic-review-report-v174.md` `## Priced and kept`. No reference evidence: `direct-change`. Exact target refs: `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04`. The four source readings print `{'stage_table_in_reservation_commit': False, 'impl_after_prepare': '**owed**', 'impl_after_close': '**owed**'}` (OP-01 and OP-02), `{'reports_dir': False, 'brief_lacks_own_report_path': True}` and `{'wrapper_exit': 0, 'out_published': True, 'report_copy': 'absent'}` at the entry commit. No card needs a decision. The guide adds one planner-derived requirement, measured at planning: a non-final close's handed `prepare` names HEAD after the end-row commit, because `prepare` at the integration head is refused once that commit exists. It is traced to the specification's "not fragile" acceptance. There is no separate status file, no new status word, column, store or CLI flag, and no dispatch-identity change. No merge to `main`, push, tag, release, `./install.sh`, `version.txt` or `CHANGELOG.md` change: the operator's minor release class belongs to the separate release act. Orchestration code stays at most 4,420,000 B (4,388,201 B at the base), and every `SKILL.md` at most 48,000 B (largest `review-cycle/SKILL.md` 47,490 B), with no card editing one. Every other open ref is legacy integrity outside this cycle.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md low --goal` | yes | Fresh no-history planner (`claude-opus-5-5`, xhigh). Done; guide and Goal doc are staged with this plan and the initial registers after package preflight. |
| 2 | implement | `/start-impl docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md` | no | Admit `begin_implementation_attempt` for this guide and its cards first; writers only through `tools/wave_driver.py prepare` and the Workflow tool. Repair appends the exact dirty IDs and the feedback verification report, retaining every IV. |
| 3 | verify | `/impl-verify docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md <new implementation report>` | yes | Fresh independent no-history verifier through `wave_driver.py launch-verify` and its Workflow, at the report HEAD after the host full gate ran on that HEAD. |
| 4b | closing measure | `/outcome-review docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md <closing verification report>` | yes | Only after cumulative clean, through `wave_driver.py launch-outcome`; measure all four effects on the common head and drain each effect branch in order. |
| 5 | re-plan | `/impl-guide <exact target IV or EFF report> low` | yes | Only after dirty repairs. Retain package identity, counters, root and profile; substitute the new guide later. |

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report and only original root | `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md` |
| baseline commit | `cabd91e7c737d937b35bcb74323043ef017e8281` passed `git cat-file -t` as `commit` |
| current guide | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md` |
| Goal package identity | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md`, `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md`, `docs/impl-guides/review-cycle-direct-change-20261219-2315.md` |
| start profile | default for every guide |
| pending implementation attempt | none until `begin_implementation_attempt` admits round 1 |
| original roots | `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md` |
| resume artifact | none |
| resumed phase/evidence | none — new package |
| cost | per executable `/start-impl` → fresh-verify attempt; waves stay inside that round |
| role transport | Claude Code orchestrator `claude-opus-5-5` (operator-chosen main session); fresh Claude no-history judgment owners for source authoring, planning, verification and outcome; Claude writers through `wave_driver.py prepare` and the Workflow tool |
| guardian | off — toolkit target |
| invocation interface | open |

## Delivery phase snapshot

```text
entry_projection: none
root_sources: [docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md]
work_source: docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md
effect_source: none
outcome_pending: [docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md]
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md
current_guide: docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01, docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02, docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03, docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04]
O(0): finding_guard.py open --root . at cabd91e7, cardinality 82; the live ledger's first row records it at ledger-init
left(0): []
entered(0): []
target_subset: [docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01, docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02, docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03, docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04]
entering_ref_accounting: []
severity_floor: low
delivery_round: 0/5
```

## Goal package and activation

The direct phase driver uses this condition as its directive; Goal is not activated.

~~~text
Prowadź docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md według references/prototype-delivery-phase-machine.md i
references/review-cycle-phase-contract.py. Review Cycle `run` lub jawna aktywacja przez operatora
zezwala na bounded multi-agent; samo wygenerowanie condition nie zezwala.
Wyznacz fazę; zapisz pełny snapshot, BC, routing/admission, gates, target delta i cost
w report/ledger. Po staged-role check, commit i digest wypisz compact projection:
artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action; bez authority.
Przed /start-impl: begin_implementation_attempt exact guide/cards; tylko admitted attempt uruchamia
agentów. Initial: /start-impl <guide>; repair: /start-impl <guide> <repair-IDs>
<exact-verify-report>. Verify wymaga nowszego reportu: /impl-verify <guide> <exact-impl-report>.
Najpierw napraw cumulatively dirty cards na tym samym guide; pełna regresja, gates i holistic audit.
Każdy otwarty IV zachowaj w repair verify. IV guide dopiero po domknięciu dirty cards.
Closing outcome dopiero po
clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Zapisz pass/fail BC-1..BC-5; nie osłabiaj testów.
Fresh /impl-verify, każdy /outcome-review i /redo-code-review: osobny no-history agent z jawnym model+effort i validated
exact stdout `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root
<resolved-toolkit>` bez zmian, zgodnie z references/worker-execution-protocol.md → Stable launch prefix.
Potem complete mechanical
launch envelope z references/runtime-execution.md; semantic input tylko
exact invocation/paths, references/untrusted-content.md i zakaz implementation reasoning;
v2: owner wybiera read-source; v1 czyta pełne oryginały.
brak fresh execution kończy BLOCKED; brak protected capability kończy BLOCKED.
Gdy pipeline=full, pozostaw oracle w outcome: fresh /redo-code-review. Target CR:
/impl-guide <exact-redo-report> <severity_floor><PROFILE>; PROFILE="" dla start_profile=default;
PROFILE=" --runtime-profile promoted" dla start_profile=promoted; nie wpisuj nazwy modelu ani
dostawcy. accept_full_reaudit z nowym guide/report ledger zachowuje counters i wraca do implement.
Bez target CR zapisz checkpoint, dopiero wtedy state=success. SUKCES wymaga pustych
target_open_refs/effect_queue, zmierzonych roots, outcome bez EFF i zielonych gates/BC.
delivery_round = /start-impl→fresh verify próba; outcome/waves/workstreams/phases/O(n) nie liczą się.
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
~~~

## Termination

| Element | Value | Authority |
|---|---|---|
| progress | exact departures from the preceding open set, read beside the parked-delivery read below | finding_guard.py open; git branch --no-merged HEAD |
| stall window K | 2 consecutive empty departure sets | goal-loop default |
| round bound | 5 attempts, stop before attempt 6 | coordinator default; no operator amendment |
| severity floor | low | coordinator, all four targets low |
| subject recurrence | initial delivery for each target, no prior attempt on these subjects (guide `### Lineage and attempts`). Recheck entering subjects and path-only history on every observation. | impl-guide Step 1 |
| success | target and queue empty, clean verification, global checks passed, all BCs and effects achieved, cycle_complete | phase contract |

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
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01` | unplanned | low | yes |
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02` | unplanned | low | yes |
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03` | unplanned | low | yes |
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04` | unplanned | low | yes |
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

Read-only local non-ancestors of `cabd91e7`. Counts use HEAD..branch, then restrict that range to audit and implementation roots. No parked work enters scope.

| Branch | Commits | Lifecycle commits |
|---|---|---|
| backup/b13-pre-reset-0207 | 4 | 0 |
| claude/b12-ai-review-concurrency-and-cycle-fixes-20261213 | 2 | 0 |
| claude/foreign-repo-dispatch-refusal-spec-20261008 | 1 | 0 |
| claude/probe-repair-20261007 | 6 | 4 |
| claude/three-toolkit-fixes-20261015 | 3 | 2 |
| codex/spa-php-probe-calibration-20261016 | 7 | 0 |
| codex/spa-php-probe-calibration-r2-20261016 | 11 | 0 |
| codex/spa-protected-sol-override-20261015 | 1 | 0 |
| codex/spa-signer-override-20261015 | 1 | 0 |
| codex/training-global-gate-recovery-16171 | 1 | 1 |
| feat/swift-probe-runner-20261005 | 10 | 2 |
| guardian/preflight-admission-20261209 | 2 | 2 |
| guardian/reportkit-prevhead-20261209 | 5 | 2 |
| wip/20260910-r29-wave1-impl5 | 1 | 0 |
| wip/20260910-r29-wave1-impl6 | 1 | 0 |
| wip/20260913-1320-review-cycle | 21 | 3 |
| wip/cleanup-20261107/c23-1612-20261103-outcome-22-scratch-g198-c | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-outcome-23-scratch-g198-c | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-records.noindex-c23-16127-w1-launch-verify-verifier-stage-clone | 1 | 1 |
| wip/cleanup-20261107/c23-1612-20261103-v16125-plan-probe | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-v16126-plan-probe | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-v16127-plan-probe | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-v66-clone | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-v66-toolkit | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-v67-clone | 1 | 1 |
| wip/cleanup-20261107/c23-1612-20261103-v67-obs-16124 | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-v67-obs-16125 | 1 | 0 |
| wip/cleanup-20261107/c23-1612-20261103-v68-clone | 1 | 1 |
| wip/cleanup-20261107/c23-1612-20261103-v70-work-target | 1 | 1 |
| wip/cleanup-20261107/claude-skills-.claude-worktrees-wf_c386a86c-6da-1 | 1 | 0 |
| wip/cleanup-20261107/claude-skills-worktrees-review-cycle-r30-20260913 | 22 | 3 |
| wip/cleanup-20261107/nop-scratch-tk | 1 | 0 |
| wip/cleanup-20261107/v71-review-20261107-work | 1 | 0 |
| worktree-wf_9c42ab6d-952-8 | 1 | 0 |

## Operator gates

| Gate | Trigger | Question |
|---|---|---|
| proposed decision row | rejected, discharged or landed | Confirm or decline each row? |
| version bump | release files would change | Authorize a separate release? |
| scope change | outside lineage enters | Include or leave outside? |
| decision-needed card | unresolved choice | Which option for that exact card? |
| non-converging subject | unratified attempt threshold | Change scope or stop? |
| paperwork spinning | separate path-only threshold | Attempt, drop or continue documenting? |

## Cost

The first guide is 51,464 B. Two writer agents plus start and verification cost four sessions per attempt: `attempt_cost = 2 + 2`. One source author, one planner and one outcome add three sessions. That makes seven sessions for a clean first attempt, or twenty-three for five equally sized attempts (`3 + 5 × 4`). Add any further planning and outcome sessions separately.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact

The live cycle-state register owns the observations. Freeze the terminal copy separately.

| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator | Round bound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
