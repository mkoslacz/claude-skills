# Cycle plan — delivery — cutover and speed

**Toolkit version:** 10.0.0
**Generated:** 2026-08-25 00:34:26 +0200
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
**Commit:** `2e5e687b880ed0f4fa580486d77a3169dc7a584f` — docs: promote the cutover-and-speed specification [OP-01..OP-05]
**Entry artifact:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`
**First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
**Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
**Severity floor:** medium
**Start profile:** promoted
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no — no `/goal` command is exposed by this runtime, so `run` drives the phases directly

## Scope

Target: `/Users/botmateusz/workspaces/claude/claude-skills` (branch `main`). The entry artifact is
the source report promoted from the operator-accepted specification
`docs/specs/cutover-and-speed-20260824-2105.md`. The guide plans **25** exact source refs
across seven reports: the five findings this package emits, plus every still-open recurrence of the
same subjects, cited as additional `**Source:**` refs per the recurrence convention. The remaining
94 open refs are legacy integrity evidence outside this cycle's target lineage
and are not planned here.

Explicitly out of scope, by operator decision: `…-2348-suite-speed-and-loop-guard.md#OP-11` and
`#OP-12` (gate tiering, lane declarations — decision D2, revisit after a quiet post-cutover profile
exists); `…-20260821-1455.md#EFF-01` and the pre-2026-08-20 backlog; CI repair.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20260825-0016-cutover-and-speed.md medium --runtime-profile promoted --goal` | no | executed during bootstrap; guide, goal-doc and condition recorded below |
| 2 | implement | `{preflight: begin_implementation_attempt exact guide/cards; initial: /start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md; repair: /start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md {repair IDs} {exact verify report}}` | no | preflight admission before agents |
| 3 | verify | `/impl-verify docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md {newer impl report}` | yes | launched no-history agent with explicit model and effort selectors |
| 4 | measure | `/outcome-review docs/audits/operator-findings-20260825-0016-cutover-and-speed.md {closing report path}` | yes | clean common head only |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} medium --runtime-profile promoted` | no | its output replaces the current guide; continue at step 2 |
| 6 | code re-review | not applicable — pipeline is `delivery` | — | no opening review and no closing re-audit |

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report | `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` |
| baseline commit | `2e5e687b880ed0f4fa580486d77a3169dc7a584f`; `git cat-file -t 2e5e687b880ed0f4fa580486d77a3169dc7a584f` returned `commit` |
| current guide | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md` |
| Goal package identity | Goal doc `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md` + First guide `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md` + this Cycle plan as Parent cycle |
| start profile | `promoted`, copied into every `/impl-guide` in the loop |
| pending implementation attempt | none at emission; admitted before agents |
| original roots | `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` |
| resume artifact | none — a new source |
| resumed phase/evidence | not applicable — new chain, `delivery_round` 0 |
| cost | per executable `/start-impl` → fresh-verify attempt; guide execution waves stay inside that round |
| invocation interface | open — the three-argument repair form and two-argument verify form are active |

## Delivery phase snapshot

At emission: no pending implementation admission, empty ordered queue, `O(0)` of 119 refs
recorded below, target subset 25 refs, no entering refs yet. Every later observation's
complete evidence is persisted in its authoritative report and accumulated into the terminal ledger
exactly once.

## Goal package and activation

No `/goal` command is exposed by this runtime, so this condition is the **direct phase-driver
directive** rather than a submitted string. It is recorded here verbatim so the driver and any
successor read the same contract.

~~~text
Prowadź dostawę z docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md wyłącznie według references/prototype-delivery-phase-machine.md i
wykonywalnego references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na bounded
multi-agent. W turze wyznacz fazę i zapisz pełny snapshot, BC, routing/admission, gates, target
delta i cost w authoritative report/ledger. Po staged-role check, commit i digest wypisz tylko
compact projection: artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action. Przed /start-impl wykonaj
begin_implementation_attempt exact guide/cards; tylko admitted attempt uruchamia agentów.
Initial: /start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md; repair: /start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md <repair-IDs> <exact-verify-report>.
Verify wymaga nowszego reportu: /impl-verify docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md <exact-impl-report>. Dirty naprawia tylko
exact repair_cards, ale zawsze uruchamia pełną regresję, quality gates i holistic audit — w OBU
językach, bo obie suity czytają swoje pliki. Otwarty target IV najpierw wpisz do O(n) i przeplanuj
przez jego exact IV guide. Outcome wolno zacząć tylko po clean cumulative verify, pustym target
OP/IV/EFF i zielonych global gates. Re-plan przez /impl-guide kopiuje goal_doc, first_guide,
parent_cycle, severity_floor i start_profile; --runtime-profile promoted zawsze, bo
start_profile=promoted. Root zmierz w świeżej sesji przez /outcome-review docs/audits/operator-findings-20260825-0016-cutover-and-speed.md
<verification_chain_head>, potem opróżniaj effect_queue kolejno. Sprawdź BC-1..BC-8 i zapisz pełną
tabelę pass/fail w ledgerze; nie osłabiaj testów — spadek liczby testów jest legalny wyłącznie o
dokładnie te testy, które zawierały moduły usuwane przez IMPL-02, i musi być tak zaraportowany.
ZAKAZ trzeciego stanu: żadna karta nie kończy się terminal implemented/verified za "candidate
prepared"; każda karta mechaniczna kończy się jako default w kodzie albo usunięta, a uczciwy
failed/blocked z pomiarem jest trzecim dopuszczalnym końcem. Fresh /impl-verify i każdy
/outcome-review uruchamiaj jako osobny no-history agent z jawnymi selektorami model i effort —
to one trafiają do harness launch record, który jest jedynym code-owned źródłem
direct_launch_receipt. Każdy generated brief zaczyna validated exact stdout `python3
<resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>`, w tym
verbatim: a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only
<base> and PROCEEDS; only a divergent or dirty tree stops. Brak fresh execution kończy BLOCKED.
Próba begin_implementation_attempt dla próby 6 po 5 verify, dwa puste left(n), proposed decision
(rejected/discharged/landed)/version bump/scope change/decision-needed card/non-converging subject
gate, niezielony gate lub zero kart kończy BLOCKED z immutable handoverem. Każdy terminal BLOCKED
kończy turę wypisując walkthrough guide-me w odpowiedzi — dokładne pytanie, dlaczego nie da się go
rozstrzygnąć tutaj, i jeden wiersz na opcję z jej kosztem — i kopiuje go do ledgera nazywając
guide-me ścieżką. Przy SUCCESS lub BLOCKED zapisz accumulated full terminal ledger dokładnie raz,
staged-role check, commit i digest. BLOCKED nigdy nie pasuje do SUCCESS, choć kończy pętlę.
~~~

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between consecutive observations, as a set | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; blocks only before `/start-impl` attempt 6 | this plan |
| severity floor | medium | operator argument |
| subject recurrence | the candidate subject has consumed 5 prior cycles; the gate fired and is waived by operator decision D3, recorded in the guide's triage notes | `impl-guide` Step 1.7 |
| success | no open ref of `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` at or above `medium`, every BC-1..BC-8 passing, target/queue empty and global gates complete | this plan |

## Open set at emission

`O(0)` = 119 refs; target subset = 25.

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/code-review-report-v11.md#CR-72` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-73` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-76` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-77` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v13.md#CR-07` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v13.md#CR-10` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v13.md#CR-11` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-13` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-14` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-15` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-16` | unplanned | 💡 low | legacy integrity |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-17` | unplanned | 💡 low | legacy integrity |
| `docs/audits/operator-findings-20260806-2119.md#OP-04` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01` | verification open | critical | legacy integrity |
| `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01` | verification open | critical | legacy integrity |
| `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01` | verification open | ⚠️ medium | legacy integrity |
| `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-04` | unplanned | ❌ crit. | legacy integrity |
| `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-01` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-02` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-03` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-04` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-05` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-06` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-07` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-08` | verification open | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-01` | unplanned | ⚠️ medium | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-02` | unplanned | ⚠️ medium | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-03` | unplanned | ⚠️ medium | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04` | unplanned | ❌ critical | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05` | unplanned | ⚠️ medium | yes |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` | unplanned | ⚠️ medium | legacy integrity |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-12` | unplanned | 💡 low | legacy integrity |
| `docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md#OP-01` | unplanned | ⚠️ medium | yes |
| `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md#OP-01` | unplanned | 💡 low | yes |
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-01` | unplanned | ❌ critical | yes |
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02` | unplanned | ❌ critical | yes |
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-03` | unplanned | ⚠️ medium | yes |
| `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-04` | unplanned | ❌ critical | yes |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-01` | unplanned | ❌ critical | yes |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02` | unplanned | ❌ critical | yes |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03` | unplanned | ⚠️ medium | yes |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-04` | unplanned | ❌ critical | yes |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-05` | unplanned | ⚠️ medium | yes |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416-20260806-2008.md#EFF-01` | verification open | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#EFF-01` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260819-1440-session-learnings-skills-20260821-1455.md#EFF-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-13` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-19` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-20` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-21` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-24` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-25` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-04` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-12` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19` | verification open | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-22` | verification open | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-23` | verification open | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-13` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-01` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-02` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-05` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-07` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-14` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-15` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-02` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-04` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-20` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-21` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-22` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-25` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-26` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-27` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-07` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-08` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-09` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-11` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-14` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-15` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-16` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md#IV-01` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-05` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-03` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-05` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-02` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-03` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-04` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md#IV-04` | unplanned | ⚠️ med. | legacy integrity |

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged` or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the 25-ref target lineage | include it or leave it outside |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question — no card in this guide carries one at emission |
| non-converging subject | recurrence reaches the recorded threshold | decide whether to change scope or stop |

**Fired and waived at emission:** the non-converging-subject gate. The candidate subject has
consumed five prior cycles and all three gate arms are exceeded. The operator was given this exact
count in the engagement brief's `WHY` section and answered in advance; specification decision D3
reads verbatim *"This row is the explicit operator authorization for the one new package."* Recorded
here rather than passed silently, per this skill's rule that no gate passes silently.

## Cost

`attempt_cost(1) = 2 + 8 = 10` — one `/start-impl`, one fresh `/impl-verify`, and eight
implementation agents across guide execution waves 1-8, all inside that single attempt.
`guide_sessions = 1` (this bootstrap), `outcome_sessions = 1`. Round 1 therefore costs 12 sessions.
Attempts 2-5 are dirty repairs whose agent counts do not exist yet; each resolves its own
`attempt_cost` at its pre-implementation checkpoint rather than being invented here.
`bytes(guide)` = 65931 B.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact

`Iter` is the `O(n)` observation, never the delivery-round counter. Accumulated in memory and
written exactly once, at the terminator, to
`docs/impl-guides/review-cycle-delivery-20260825-0023-ledger-YYYYMMDD-HHMM.md`.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
