# Cycle plan — direct-change — toolkit defects that block delegated and native Review Cycles

**Toolkit version:** 15.5.0
**Generated:** 2026-10-09T11:37:00
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261009-1137.md`
**Commit:** `ecbd11401dd0550cc72a91db1a3a9b5eba65fb74` — docs: report the toolkit defects that block delegated and native cycles [OP-01..OP-38]
**Entry artifact:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md`
**First guide:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`
**Goal doc:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-goal.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 10
**Budget decision:** operator act of 2026-10-08, about 23:05 CEST: "Zdejmuję limit rund, możesz pracować całą noc" (round limit removed), carried into this follow-up cycle by the operator's answer of 2026-10-09 recorded at `docs/cycle-state/review-cycle-direct-change-20261008-2231-decisions-20261008-2309.md` (D-01 answer, commit `b9d16593`): "Osobny cykl zaraz po tym". The termination contract still requires a finite hard bound, so this plan records 10 delivery rounds; the stall window and every gate are unchanged.
**Continuous mode:** entered explicitly by the operator on 2026-10-08, about 23:05 CEST ("wykonuj cykl w trybie samodzielnego podejmowania rekomendowanych decyzji prowadzących do osiągnięcia celu, a odkładania koniecznych dla mnie na potem w sposób nieblokujący"), and continued by the operator's 2026-10-09 approval of this follow-up cycle; `references/continuous-mode.md` owns the contract.
**Budget state:** approved
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no
**Pipeline:** direct-change
**Source reports:** `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix`, branch `codex/agent-routing-binding-20261007`

## Scope

`direct-change` entry. Target: this toolkit worktree and branch, starting from `ecbd11401dd0550cc72a91db1a3a9b5eba65fb74`. Requested outcomes: the thirty-eight target refs `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-01` to `#OP-38`, plus the routing cycle's still-open `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03`, `#OP-04`, `#OP-09` and `#OP-10`, which the operator moved here (decision-register rows D-02 and D-03 of the routing cycle, commits `b9d16593` and `b513762c`); each carries the executable reading in its source's `## Expected effects`.

Legacy refs outside planning scope: every other ref `finding_guard.py open --root .` lists at emission (`O(0)` below) stays visible as integrity evidence and is never carded without an operator-confirmed scope change.

Activation (operator answer of 2026-10-09, "Po zweryfikowanym cyklu: merge + install"): only after the protected terminal owner attests `SUCCESS` for this Goal, merge this branch into `codex/round12-toolkit-repairs` and run `./install.sh` from the live checkout `/Users/botmateusz/workspaces/claude/claude-skills`. A `BLOCKED` or `BOUND` terminal authorizes neither. Out of scope (operator boundary): push, PR, any `version.txt` or `CHANGELOG.md` change, and any merge, fast-forward or installation before that attestation.

## Execution runtime act

The operator named the execution runtime and delegation scope for this session's Review Cycle work on 2026-10-08 ("Record the execution-runtime/delegation-scope operator act for this cycle: economy and standard implementation use Codex gpt-6-luna at max under the toolkit's executor routing, retry/promoted rungs follow the existing ladder; review, verification and final judgement remain on required Claude routes. Codex children remain workspace-write with explicit model and effort and never commit.") and in the takeover instruction ("Delegate any remaining economy/standard implementation to Codex gpt-6-luna at max under the recorded routing policy"), and on 2026-10-09 approved this follow-up cycle in the same session. It binds every `/start-impl` dispatch of the invocation below under this plan and no other invocation.

| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |
|---|---|---|---|---|---|---|
| X-01 | claude-code:f56db553-cfbf-49d1-8417-0a91be8318a8 | codex | economy+standard | Operator act of 2026-10-08 carried into the follow-up cycle approved on 2026-10-09: economy and standard implementation cards run on Codex gpt-6-luna at max through the toolkit's executor routing; retry and promoted rungs follow the existing ladder; review, verification and final judgement stay on their Claude routes; Codex children are workspace-write with explicit model and effort and never commit. | Mateusz | approved |

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md low --goal` | no | executed during bootstrap; records guide, goal doc, condition, roots; resume artifact `none` |
| 2 | implement | preflight `begin_implementation_attempt docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md` with every card; initial `/start-impl docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`; repair `/start-impl docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md {repair IDs} {exact verify report}` | no | admission printed before agents; delegated standard cards follow act X-01 |
| 3 | verify | `/impl-verify docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md {newer impl report}` | yes | protected fresh no-history Claude owner at or above `standard/promoted` |
| 4a | scoped measure | `/outcome-review {root source} {current verification report} --scoped {exact finding refs}` | yes | explicitly verified subset only; never consumes a closing root |
| 4b | closing measure | `/outcome-review {root source} {closing verification report}` | yes | once per root, only after cumulative clean; every root accounted for |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} low` | no | copies the five-value Goal tuple; replaces the current guide |

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report | `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md` |
| baseline commit | `ecbd11401dd0550cc72a91db1a3a9b5eba65fb74`; `git cat-file -t ecbd11401dd0550cc72a91db1a3a9b5eba65fb74` returned `commit` |
| current guide | `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md` |
| Goal package identity | Goal doc `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-goal.md`, First guide `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`, Parent cycle `docs/impl-guides/review-cycle-direct-change-20261009-1137.md` |
| start profile | `default` |
| pending implementation attempt | `none` at emission |
| original roots | `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md`, `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md` |
| resume artifact | `none` |
| resumed phase/evidence | none — a new guide; no committed delivery report exists for it |
| cost | per executable `/start-impl` → fresh-verify attempt; waves stay inside that round |
| invocation interface | open — every named interface card is independently verified |

## Delivery phase snapshot

Persisted by the live ledger `docs/cycle-state/review-cycle-direct-change-20261009-1137-ledger-20261009-1138.md` and the stage table `docs/cycle-state/review-cycle-direct-change-20261009-1137-stages-20261009-1138.md` written by `round_close.py ledger-init`; every later snapshot lives in its authoritative report or ledger row.

## Continuous-mode records

| Record | File |
|---|---|
| iteration ledger | `docs/cycle-state/review-cycle-direct-change-20261009-1137-ledger-20261009-1138.md` |
| stage table | `docs/cycle-state/review-cycle-direct-change-20261009-1137-stages-20261009-1138.md` |
| decision register | `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md` |
| failure register | `docs/cycle-state/review-cycle-direct-change-20261009-1137-failures-20261009-1138.md` |

Each record follows `references/continuous-mode.md` `## Durable run state`: append-only, written when observed, complete or not written; an empty register is present state. Of the six operator gates below, five defer into the decision register while the run continues on everything independent of the entry, and the non-converging-subject gate still stops, per that reference's `## Operator gates in continuous mode`.

## Goal package and activation

Goal is unavailable to this orchestrator (it cannot submit `/goal`), so the condition below is the direct phase driver's directive; it grants no runtime authorization by itself.

~~~text
Prowadź docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-goal.md według references/prototype-delivery-phase-machine.md i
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
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w bieżącym raporcie (drugi
argument), równolegle z repair; EFF zwykły. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1, BC-2, BC-3, BC-4, BC-5, BC-6, BC-7; nie osłabiaj testów.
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
begin_implementation_attempt dla próby 11 po 10-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal.
~~~

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between iterations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 10 implementation → fresh-verify attempts, cycle-wide; block only before `/start-impl` attempt 11 | operator budget decision above |
| guide-me threshold | 1 unresolved decision-register entry; the walkthrough is emitted without waiting and the run continues | `references/continuous-mode.md` R11 |
| severity floor | low | every target finding is carded; three source findings are `low` |
| subject recurrence | attempted cycles 0 for thirty-six subjects and 1 for OP-37 and OP-38, below the threshold | `impl-guide` Step 1 |
| success | no open target ref at or above `low`, every stated acceptance check passing, target queue empty, global gates complete | this plan |

## Open set at emission

`O(0)`: `c121df3989811f2c5d69a242f0c9c74db07f3ec5b1c12540fbcb2b88691b24c5` · 94 open refs (`finding_guard.py open --root .` at the package base `ecbd1140`), of which the 42 target refs below are this cycle's lineage. Parked branches beside it: 85 branches not merged into HEAD, each with its `git rev-list --count HEAD..<branch>` commit count — `claude/eff-stall-terminal-20261008` 1, `claude/foreign-repo-dispatch-refusal-spec-20261008` 3, `claude/probe-repair-20261007` 6, `codex/round12-toolkit-repairs` 2, `feat/swift-probe-runner-20261005` 10, `wip/20260910-r29-wave1-impl5` 1, `wip/20260910-r29-wave1-impl6` 1, `wip/20260913-1320-review-cycle` 21, `worktree-wf_182ab8bb-e7d-1` 1, `worktree-wf_182ab8bb-e7d-2` 1, `worktree-wf_182ab8bb-e7d-3` 1, `worktree-wf_2abbd25b-916-1` 1, `worktree-wf_2abbd25b-916-2` 1, `worktree-wf_345545c7-1a8-1` 1, `worktree-wf_345545c7-1a8-2` 1, `worktree-wf_345545c7-1a8-3` 1, `worktree-wf_345545c7-1a8-4` 1, `worktree-wf_345545c7-1a8-5` 1, `worktree-wf_345545c7-1a8-6` 1, `worktree-wf_345545c7-1a8-7` 1, `worktree-wf_345545c7-1a8-8` 1, `worktree-wf_345545c7-1a8-9` 1, `worktree-wf_4aee008f-cea-1` 1, `worktree-wf_4aee008f-cea-2` 1, `worktree-wf_4aee008f-cea-3` 1, `worktree-wf_4aee008f-cea-4` 1, `worktree-wf_5525126d-8d8-1` 1, `worktree-wf_601685d7-23a-1` 1, `worktree-wf_601685d7-23a-2` 1, `worktree-wf_62dd1b69-e5e-1` 1, `worktree-wf_62dd1b69-e5e-2` 1, `worktree-wf_65cd4f9e-768-1` 1, `worktree-wf_65cd4f9e-768-2` 1, `worktree-wf_65cd4f9e-768-3` 1, `worktree-wf_65cd4f9e-768-4` 1, `worktree-wf_7122c548-2a6-1` 1, `worktree-wf_7122c548-2a6-2` 1, `worktree-wf_72739d21-2aa-1` 1, `worktree-wf_72739d21-2aa-2` 1, `worktree-wf_76b18e83-5ab-1` 1, `worktree-wf_76b18e83-5ab-2` 1, `worktree-wf_76b18e83-5ab-3` 1, `worktree-wf_76b18e83-5ab-4` 1, `worktree-wf_76b18e83-5ab-5` 1, `worktree-wf_76b18e83-5ab-6` 1, `worktree-wf_76b18e83-5ab-7` 1, `worktree-wf_76b18e83-5ab-8` 1, `worktree-wf_80b31df8-c83-2` 1, `worktree-wf_84821e19-83a-1` 1, `worktree-wf_86ef2d7b-ca0-1` 1, `worktree-wf_86ef2d7b-ca0-3` 1, `worktree-wf_8d000dc3-17e-1` 1, `worktree-wf_8d000dc3-17e-2` 1, `worktree-wf_9c42ab6d-952-8` 1, `worktree-wf_a16a0416-681-1` 1, `worktree-wf_a2cbac19-b4a-1` 1, `worktree-wf_a2cbac19-b4a-15` 1, `worktree-wf_a2cbac19-b4a-16` 1, `worktree-wf_a2cbac19-b4a-2` 1, `worktree-wf_a2cbac19-b4a-3` 1, `worktree-wf_a2cbac19-b4a-4` 1, `worktree-wf_a2cbac19-b4a-5` 1, `worktree-wf_a2cbac19-b4a-8` 1, `worktree-wf_b3d5249d-113-1` 1, `worktree-wf_c5a2c4e0-b11-1` 1, `worktree-wf_c7bae37c-f22-1` 1, `worktree-wf_c7bae37c-f22-2` 1, `worktree-wf_c7bae37c-f22-3` 1, `worktree-wf_c7bae37c-f22-4` 1, `worktree-wf_c7bae37c-f22-5` 1, `worktree-wf_c7bae37c-f22-8` 1, `worktree-wf_d6548ae1-dd8-1` 1, `worktree-wf_d6548ae1-dd8-2` 1, `worktree-wf_d6548ae1-dd8-3` 1, `worktree-wf_d6548ae1-dd8-4` 1, `worktree-wf_d6548ae1-dd8-5` 1, `worktree-wf_d825490b-c67-1` 1, `worktree-wf_da79d2c4-26f-1` 1, `worktree-wf_da79d2c4-26f-2` 1, `worktree-wf_da79d2c4-26f-3` 1, `worktree-wf_da79d2c4-26f-4` 1, `worktree-wf_da79d2c4-26f-5` 1, `worktree-wf_f3be4275-327-1` 1, `worktree-wf_f3be4275-327-2` 1, `worktree-wf_f3c2400c-c7d-1` 1.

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
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` | not verified | high | legacy integrity |
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02` | not verified | medium | legacy integrity |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-03` | verification open | medium | yes |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-04` | verification open | medium | yes |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-09` | verification open | medium | yes |
| `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-10` | verification open | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-01` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-02` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-03` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-04` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-05` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-06` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-07` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-08` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-09` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10` | unplanned | low | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-11` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-12` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-13` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-14` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-15` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-16` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-17` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-18` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-19` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-20` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-21` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-22` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-23` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-24` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-25` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-26` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-27` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-28` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-29` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-30` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-31` | unplanned | low | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-32` | unplanned | low | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-33` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-34` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35` | unplanned | high | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-36` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-37` | unplanned | medium | yes |
| `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-38` | unplanned | medium | yes |
| `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03` | unplanned | ⚠️ med. | legacy integrity |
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

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the exact target lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | change scope or stop |
| paperwork spinning | the separate path-only run reaches its recorded threshold | attempt the subject, drop it, or keep writing about it |

## Cost

Σ attempt costs `Σ(2 + implementation_agents(round))` through 10 rounds plus guide and outcome sessions. Round 1: `2 + implementation_agents(1)` = 2 + 8 = 10 sessions (the initial `/start-impl` orchestration, the fresh protected `/impl-verify`, and eight implementation agents), plus each delegated workstream's Workflow launcher, integrator, reviewer and fix stages, the report drafter and signer, and one closing outcome session per root.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact

`Iter` is the `O(n)` observation, never the delivery-round counter. Rows live in the live ledger named above and, at a terminator, in one new minute-stamped terminal ledger beside this plan.
