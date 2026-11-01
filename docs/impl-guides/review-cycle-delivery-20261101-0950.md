# Cycle plan — delivery — 16.11.0: the project work root, a wrap-up sweep and question, and four consumer repairs

**Toolkit version:** 16.10.0
**Generated:** 2026-11-01 09:50:00
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261101-0950.md`
**Commit:** d8cd1952d225fdd9e43d73f19af63d087deb3cc5 — docs: 16.11.0 cycle — executor act, payload limit and root admission (X-08, G-143..G-146)
**Entry artifact:** `docs/audits/pragmatic-review-report-v38.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md`
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-goal.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope
Delivery entry. Target: `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, at `d8cd1952d225fdd9e43d73f19af63d087deb3cc5`. Route inputs: Mateusz's 2026-11-01 mandate (one ignored project work root for every worktree, clone, scratch directory and evidence run; a yes/no `/session-wrap-up` question at every cycle end; a wrap-up sweep; the remaining consumer reports ride along), carried in the session's launch prompt and the register `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md` (X-08 delegation of economy and standard cards to Codex Luna; G-143 payload choice; G-144 and G-145 root admission; G-146 learning-ingest scope). Three ordered roots: `docs/audits/pragmatic-review-report-v38.md` (CR-01..CR-05, first source), `docs/audits/pragmatic-review-report-v37.md` (CR-01..CR-05, admitted by `/add-to-cycle`, G-144) and `docs/audits/operator-findings-20261101-0941-learning-ingest.md` (OP-01, admitted by `/add-to-cycle`, G-145). Exact target refs: the 11 findings above, in 11 cards. Every other open ref (56 at emission) is legacy integrity outside planning scope; an entering ref outside this lineage fires the scope gate before carding. A toolkit or pipeline defect found while delivering goes through a scoped `/pragmatic-review` and `/add-to-cycle` into this release; a trivial own IV/EFF finding is repaired inline under `references/inline-repair.md`. Consumer repositories are read-only acceptance subjects read through shared clones under this project's work root.

## Steps
| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/pragmatic-review-report-v38.md docs/audits/pragmatic-review-report-v37.md docs/audits/operator-findings-20261101-0941-learning-ingest.md low --goal` | no | executed by the planning owner: guide, goal-doc, condition, three roots; resume artifact none |
| 2 | implement | `begin_implementation_attempt docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md`; initial: `/start-impl docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md`; repair: `/start-impl docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md {repair IDs} {exact verify report}` | no | preflight admission before agents; economy and standard cards delegated to Codex under `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08`; wave 1 as sibling runs `c21-w1` (delegated) and `c21-w1n` (native, IMPL-2 `high`), wave 2 as `c21-w2` (delegated, final) |
| 3 | verify | `/impl-verify docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md {newer impl report}` | yes | every route requires newer exact implementation evidence; protected verifier through `launch-verify` at Opus 5.5 `high` |
| 4a | scoped measure | `/outcome-review {source report} {current verification report} --scoped {exact finding refs}` | yes | explicitly verified subset only |
| 4b | closing measure | `/outcome-review {source report} {closing report path}` | yes | clean common head; one closing session per root, plus one per inline-repair source; drain effect branches |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} low` | no | replaces the current guide; continue at step 2 |
| 6 | code re-review (`full` only) | not applicable — delivery pipeline | — | — |

Each row uses `{PROFILE}` empty: the Start profile is `default`. Rows 2–3 are one delivery round; all guide execution waves stay inside that `/start-impl` and its fresh verification.

## Runtime checkpoints
| Value | Resolution |
|---|---|
| source report | `docs/audits/pragmatic-review-report-v38.md`; `docs/audits/pragmatic-review-report-v37.md`; `docs/audits/operator-findings-20261101-0941-learning-ingest.md` |
| baseline commit | `d8cd1952d225fdd9e43d73f19af63d087deb3cc5`; `git cat-file -t` returned `commit` |
| current guide | `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md` |
| Goal package identity | `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-goal.md` + `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md` + `docs/impl-guides/review-cycle-delivery-20261101-0950.md` |
| start profile | default |
| pending implementation attempt | none until `begin_implementation_attempt` admits round 1 |
| original roots | `docs/audits/pragmatic-review-report-v38.md`, `docs/audits/pragmatic-review-report-v37.md`, `docs/audits/operator-findings-20261101-0941-learning-ingest.md` (ordered) |
| resume artifact | none |
| resumed phase/evidence | new cycle; no delivery reports |
| cost | per executable `/start-impl` → fresh-verify attempt; waves stay inside that round |
| invocation interface | open |
| global open-set observation | `O(0)` recorded by `round_close.py ledger-init` in the live ledger: cardinality 67 expected at the package commit, exact target subset the 11 refs the cards cite |
| parked delivery | 90 branches with exact ahead counts below; none belongs to this target lineage |

## Delivery phase snapshot
Persisted in the live ledger under `docs/cycle-state/` and in each round's reports.

## Goal package and activation

Goal is not available in this session, so the condition below is the direct phase-driver directive.

~~~text
Prowadź docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-goal.md według references/prototype-delivery-phase-machine.md i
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
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w tym raporcie (drugi
argument), równolegle z repair; bez effect branch. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-10; nie osłabiaj testów.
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
| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between iterations; parked delivery read alongside it | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; block only before `/start-impl` attempt 6 | this plan |
| severity floor | low | operator argument |
| subject recurrence | per the guide's subject history and triage | `impl-guide` Step 1 |
| success | target refs and effect queue empty, all three roots measured, global gates green, BC-1..BC-10 pass; `round_close.py resume` reports `cycle_complete: true` | this plan |

## Open set at emission
| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/code-review-report-v13.md#CR-11` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/code-review-report-v15.md#CR-06` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/code-review-report-v15.md#CR-07` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-13` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-15` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-17` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13` | verification open | medium | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04` | verification open | high | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04` | unplanned | medium | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` | verification open | high | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02` | verification open | medium | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01` | verification open | medium | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02` | verification open | medium | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` | verification open | high | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02` | verification open | medium | no — legacy integrity, outside scope |
| `docs/audits/operator-findings-20261101-0941-learning-ingest.md#OP-01` | not attempted | low | yes — target |
| `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-01` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03` | verification open | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-03` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-05` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/audits/pragmatic-review-report-v37.md#CR-01` | not attempted | ⚠️ med. | yes — target |
| `docs/audits/pragmatic-review-report-v37.md#CR-02` | not attempted | ⚠️ med. | yes — target |
| `docs/audits/pragmatic-review-report-v37.md#CR-03` | not attempted | ⚠️ med. | yes — target |
| `docs/audits/pragmatic-review-report-v37.md#CR-04` | not attempted | ⚠️ med. | yes — target |
| `docs/audits/pragmatic-review-report-v37.md#CR-05` | not attempted | 💡 low | yes — target |
| `docs/audits/pragmatic-review-report-v38.md#CR-01` | not attempted | 💡 low | yes — target |
| `docs/audits/pragmatic-review-report-v38.md#CR-02` | not attempted | ⚠️ med. | yes — target |
| `docs/audits/pragmatic-review-report-v38.md#CR-03` | not attempted | ⚠️ med. | yes — target |
| `docs/audits/pragmatic-review-report-v38.md#CR-04` | not attempted | 💡 low | yes — target |
| `docs/audits/pragmatic-review-report-v38.md#CR-05` | not attempted | ⚠️ med. | yes — target |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19` | verification open | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-40` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-41` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-42` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08` | verification open | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13` | unplanned | 💡 low | no — legacy integrity, outside scope |
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-01` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745-verify-report-20260908-2020.md#IV-09` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md#IV-01` | unplanned | ⚠️ med. | no — legacy integrity, outside scope |
| `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02` | unplanned | 💡 low | no — legacy integrity, outside scope |

The table is `finding_guard.py open --root .` at `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` (67 refs, read with the uncommitted guide in the working tree, so the 11 target refs read `not attempted`). The live ledger's `O(0)` is the measured set at the package commit and supersedes this table if they differ.

## Parked delivery at emission

Read with `git branch --no-merged d8cd1952d225fdd9e43d73f19af63d087deb3cc5 --format='%(refname:short)'` and `git rev-list --count d8cd1952d225fdd9e43d73f19af63d087deb3cc5..<branch>`, checking nothing out; the cycle's own branch `claude/delivery-overhead-cuts-20261013` is HEAD. The 79 `worktree-wf_*` branches are the harness residue v37 `CR-03` counts; IMPL-8's first sweep removes the integrated ones, and `codex/spa-signer-override-20261015` is never touched.

| Branch | Ahead commits | Disposition |
|---|---|---|
| `claude/foreign-repo-dispatch-refusal-spec-20261008` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `claude/probe-repair-20261007` | 6 | outside the target lineage; reported, not adopted or re-planned |
| `claude/three-toolkit-fixes-20261015` | 3 | outside the target lineage; reported, not adopted or re-planned |
| `codex/spa-php-probe-calibration-20261016` | 7 | outside the target lineage; reported, not adopted or re-planned |
| `codex/spa-php-probe-calibration-r2-20261016` | 11 | outside the target lineage; reported, not adopted or re-planned |
| `codex/spa-protected-sol-override-20261015` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `codex/spa-signer-override-20261015` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `feat/swift-probe-runner-20261005` | 10 | outside the target lineage; reported, not adopted or re-planned |
| `wip/20260910-r29-wave1-impl5` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `wip/20260910-r29-wave1-impl6` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `wip/20260913-1320-review-cycle` | 21 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_182ab8bb-e7d-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_182ab8bb-e7d-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_182ab8bb-e7d-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_2abbd25b-916-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_2abbd25b-916-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-5` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-6` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-7` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-8` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_345545c7-1a8-9` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_4aee008f-cea-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_4aee008f-cea-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_4aee008f-cea-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_4aee008f-cea-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_5525126d-8d8-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_5b7c7e17-a4a-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_601685d7-23a-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_601685d7-23a-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_62dd1b69-e5e-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_62dd1b69-e5e-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_65cd4f9e-768-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_65cd4f9e-768-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_65cd4f9e-768-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_65cd4f9e-768-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_6a72c192-9ab-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_7122c548-2a6-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_7122c548-2a6-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_72739d21-2aa-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_72739d21-2aa-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-5` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-6` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-7` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_76b18e83-5ab-8` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_80b31df8-c83-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_84821e19-83a-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_86ef2d7b-ca0-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_86ef2d7b-ca0-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_8d000dc3-17e-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_8d000dc3-17e-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_9c42ab6d-952-8` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a16a0416-681-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-15` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-16` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-5` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_a2cbac19-b4a-8` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_b3d5249d-113-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_c5a2c4e0-b11-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_c7bae37c-f22-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_c7bae37c-f22-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_c7bae37c-f22-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_c7bae37c-f22-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_c7bae37c-f22-5` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_c7bae37c-f22-8` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_d6548ae1-dd8-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_d6548ae1-dd8-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_d6548ae1-dd8-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_d6548ae1-dd8-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_d6548ae1-dd8-5` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_d825490b-c67-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_da79d2c4-26f-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_da79d2c4-26f-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_da79d2c4-26f-3` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_da79d2c4-26f-4` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_da79d2c4-26f-5` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_f3be4275-327-1` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_f3be4275-327-2` | 1 | outside the target lineage; reported, not adopted or re-planned |
| `worktree-wf_f3c2400c-c7d-1` | 1 | outside the target lineage; reported, not adopted or re-planned |

## Operator gates
| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref (standing instruction "nie pytaj tylko działaj": the recommended option is taken and recorded in a register) |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act (the 16.11.0 release is part of the mandate) |
| scope change | `entered(n)` contains a ref outside the exact target lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision (none at emission) | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | change scope or stop |
| paperwork spinning | the separate path-only run reaches its recorded threshold | attempt the subject, drop it, or keep writing about it |

## Cost
Σ attempt costs: `Σ(2 + 7)` through 5 rounds = 45, plus 1 guide session and 3 closing outcome sessions = 49 sessions at most. `bytes(guide)` = 120156 B.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact
`Iter` is the `O(n)` observation, never the delivery-round counter.
| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
