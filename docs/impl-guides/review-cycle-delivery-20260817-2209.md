# Cycle plan — delivery — code review v14, the Node quality gate, and chain-head lineage

**Toolkit version:** 8.2.0
**Generated:** 2026-08-17 22:09:28
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
**Commit:** `3e5e1c3e5c67daf4d3206e6e112bcca9dde5c30b` — docs: verify IV-03 and re-audit the delta as code review v14
**Entry artifact:** `docs/audits/code-review-report-v14.md`
**First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
**Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
**Severity floor:** medium
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Three ordered original source reports, exactly as the operator named them:

1. `docs/audits/code-review-report-v14.md`
2. `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`
3. `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`

There is **no merge projection**: the guide carries the three roots directly, so `entry_projection`
is `none` and every card cites its original finding identity. A projection would have added a
presentation artifact the operator did not ask for and that this planner, having read all three
reports in full, does not need.

**Target subset — 11 refs, all `unplanned` / `no guide` at emission:**

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/code-review-report-v14.md#CR-01` | not attempted | ❌ crit. | yes — IMPL-01 |
| `docs/audits/code-review-report-v14.md#CR-02` | not attempted | ⚠️ med. | yes — IMPL-02 |
| `docs/audits/code-review-report-v14.md#CR-03` | not attempted | ⚠️ med. | yes — IMPL-04 |
| `docs/audits/code-review-report-v14.md#CR-04` | not attempted | ⚠️ med. | yes — IMPL-07 |
| `docs/audits/code-review-report-v14.md#CR-05` | not attempted | 💡 low | yes — IMPL-03 (operator-selected below floor) |
| `docs/audits/code-review-report-v14.md#CR-07` | not attempted | 💡 low | yes — IMPL-10 (operator-selected below floor) |
| `docs/audits/code-review-report-v14.md#CR-08` | not attempted | 💡 low | yes — IMPL-11 (operator-selected below floor) |
| `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-01` | not attempted | ❌ critical | yes — IMPL-05 |
| `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-02` | not attempted | ⚠️ medium | yes — IMPL-06 |
| `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-03` | not attempted | ⚠️ medium | yes — IMPL-09 |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md#IV-01` | not attempted | ⚠️ med. | yes — IMPL-08 |

**Explicitly outside planning scope.** `docs/audits/code-review-report-v14.md#CR-06` clears the
severity filter and is deliberately not carded, on the operator's judgement that its value is below
threshold. It is **not** a proposed rejection and receives no decision row: it stays open, is
reported as open, and adopting it mid-loop would be a scope change (gate 3).

The remaining **212 legacy refs** are integrity evidence outside planning scope. They stay visible in
every global `O(n)` and are never adopted without an operator-confirmed scope change. The operator
directed a separate triage round for the v11/v12 chains first — running their `## Expected effects`
rows and sorting each into already-satisfied (a `landed` decision), still-live (a card), or defective
reader (an `EFF` class) — so none of them is carded here.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/code-review-report-v14.md medium --goal` | no | executed during bootstrap; emitted the first guide, the goal-doc and the condition, carrying all three roots |
| 2 | implement | preflight `begin_implementation_attempt` for the exact guide/cards, then `/start-impl docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`; repair: `/start-impl {current guide} {repair IDs} {exact verify report}` | no | admission before agents; then resolve cost |
| 3 | verify | `/impl-verify {current guide} {newer impl report}` | yes | requires newer exact implementation evidence |
| 4 | measure | `/outcome-review {root} {closing chain head}` — three roots, in the recorded order, against the same head | yes | clean common head; then drain effect branches |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} medium` | no | output replaces the current guide; continue at step 2 |

`{PROFILE}` is empty on every row: Start profile is `default`.

Rows 2–3 are exactly one delivery round: all four guide execution waves sit inside that one
`/start-impl` and its fresh verification. Every dirty repair repetition of rows 2–3 is the next
delivery round. Row 4 is legal only after cumulative clean and consumes no round; an IV/EFF row 1
only prepares its later first implementation attempt. There is no row 6 — this is `delivery`, so no
opening review and no closing `/redo-code-review`.

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source reports | the three exact ordered paths above |
| baseline commit | `3e5e1c3e5c67daf4d3206e6e112bcca9dde5c30b`; `git cat-file -t` returned `commit` |
| current guide | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md` |
| Goal package identity | Goal doc + First guide + this Cycle plan as Parent cycle; copied into every in-loop guide and report |
| start profile | `default`; no `--runtime-profile` suffix is ever added |
| pending implementation attempt | none — the wave-1 preflight admission has not been run yet |
| original roots | the three ordered guide source paths; never substituted by a projection or package |
| resume artifact | none — a new source |
| resumed phase/evidence | not applicable; this chain starts at `implement` from `delivery_round` 0 |
| cost | resolved below before implementation |
| invocation interface | open — the three-argument repair and two-argument verification forms are the active invocations |

## Delivery phase snapshot

```text
entry_projection: none
root_sources: [docs/audits/code-review-report-v14.md, docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md, docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md]
work_source: docs/audits/code-review-report-v14.md
effect_source: none
outcome_pending: [docs/audits/code-review-report-v14.md, docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md, docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md]
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md
current_guide: docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [the 11 refs tabulated under ## Scope]
severity_floor: medium
delivery_round: 0/5
```

## Goal package and activation

`/goal` is not available in this session, so this condition is the **direct phase-driver directive**:
the loop is driven here, in this conversation, against the same package. It is recorded verbatim so a
later session can resume the identical contract.

~~~text
Prowadź dostawę z docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md wyłącznie
według references/prototype-delivery-phase-machine.md i wykonywalnego
references/review-cycle-phase-contract.py. Aktywacja tej condition przez Review Cycle `run` zezwala w
każdej turze tej ograniczonej pętli na multi-agent orchestration; samo wygenerowanie condition nie
zezwala. W każdej turze wyznacz legalną fazę i wypisz: entry_projection, root_sources, work_source,
effect_source, outcome_pending, effect_queue, current_effect_source, closure_guide, current_guide,
pending_implementation_attempt, latest_impl_report, verification_chain_head, repair_cards,
invocation_interface_cards, target_open_refs, goal_doc, first_guide, parent_cycle, severity_floor,
start_profile, globalne O(n), left(n), entered(n), target_subset, dla każdego entering ref jego
subject/cycle count/cost oraz delivery_round. Implement: przed każdym /start-impl wykonaj
begin_implementation_attempt dla exact guide/cards; tylko admitted pending attempt uruchamia agentów,
a impl-report jedynie ją akceptuje; pierwsza próba = /start-impl
docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md. Repair używa
/start-impl <guide> <repair-IDs> <exact-verify-report>. Nie uruchamiaj verify bez nowszego exact
impl-reportu: użyj /impl-verify <guide> <exact-impl-report>. Dirty naprawia tylko exact repair_cards,
ale zawsze uruchamia pełną regresję, OBA bloki quality gates (Python i Node) i holistic audit. Otwarty
target IV najpierw wpisz do O(n) i przeplanuj przez jego exact IV guide — nie jest same-guide repair i
blokuje kolejną próbę. Outcome wolno zacząć tylko po clean cumulative verify, pustym target OP/IV/EFF
i zielonych global gates. Każdy re-plan przez /impl-guide kopiuje z goal-doc goal_doc, first_guide,
parent_cycle, severity_floor i start_profile; start_profile=default, więc nigdy nie dodawaj
--runtime-profile. Zmierz każdy z trzech rootów osobno w świeżej sesji przez
/outcome-review <root> <verification_chain_head> przeciw temu samemu exact chain head, w zapisanej
kolejności, potem opróżniaj effect_queue kolejno: EFF zastępuje tylko head własnej gałęzi, achieved nic
nie emituje. Sprawdź BC-1..BC-7 i wypisz tabelę pass/fail; nie osłabiaj testów, liczba testów nie może
spaść (baseline Python 921, Node 305). Node 22 obowiązkowy, każdy przebieg suity Node opakowany w
timeout 900. Fresh /impl-verify i każdy /outcome-review uruchamiaj jako osobny no-history agent,
przekazując wyłącznie exact invocation/paths, references/untrusted-content.md i zakaz implementation
reasoning; brak fresh execution kończy BLOCKED. docs/audits/code-review-report-v14.md#CR-06 oraz 212
legacy refów są poza scope — ich pojawienie się w target_subset to scope gate. SUKCES wyłącznie gdy
automat ma state=success: target_open_refs puste, trzy rooty zmierzone, effect_queue pusta, latest
outcome każdej gałęzi nie emituje EFF, oba bloki global gates i wszystkie BC zielone. delivery_round to
wyłącznie jedna próba /start-impl→świeży niezależny verify. Dopiero szósta preflight
begin_implementation_attempt po piątym verify, dwa kolejne globalnie puste left(n), proposed decision
(rejected/discharged/landed), version bump, scope change, decision-needed card, recurrence/non-convergence,
niezielony global gate albo zero wdrożonych kart kończy state=BLOCKED z nowym immutable handoverem;
BLOCKED nigdy nie jest sukcesem.
~~~

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between ledger observations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; block only before `/start-impl` attempt 6 | goal-loop default |
| severity floor | medium | operator argument |
| subject recurrence | Subject B (target-repo Git config executes a program): 2 prior cycles. Subject A (a rule in prose that no code derives): 3 prior cycles. Both recorded in the guide's triage; gate fired and was answered in advance by the operator's launching instruction. | `impl-guide` Step 1 |
| success | no open target ref at or above `medium`, three roots measured, effect queue drained, both language gate blocks green, BC-1..BC-7 pass | this plan |

## Open set at emission

`O(0)` = 223 refs / 592 findings, derived with
`python3 references/finding_guard.py open --root .` at `3e5e1c3`.

The 11 target refs are tabulated under `## Scope`. The 212 legacy refs, exact identities grouped by
report (the grouping the lifecycle contract authorises so a long path is not repeated):

| Legacy refs | Count |
|---|---|
| `docs/audits/code-review-report-v11.md#{CR-11,CR-13,CR-14,CR-15,CR-16,CR-17,CR-18,CR-20,CR-21,CR-23,CR-27,CR-28,CR-29,CR-32,CR-33,CR-35,CR-36,CR-37,CR-39,CR-40,CR-41,CR-42,CR-43,CR-44,CR-45,CR-46,CR-47,CR-48,CR-49,CR-50,CR-51,CR-52,CR-53,CR-54,CR-55,CR-56,CR-57,CR-58,CR-59,CR-60,CR-61,CR-62,CR-65,CR-66,CR-67,CR-69,CR-70,CR-71,CR-72,CR-73,CR-74,CR-75,CR-76,CR-77,CR-78,CR-79}` | 56 |
| `docs/audits/code-review-report-v12.md#{CR-07,CR-08,CR-09,CR-10,CR-11,CR-12,CR-13,CR-14,CR-16,CR-17,CR-18,CR-19,CR-20,CR-21,CR-22,CR-23,CR-24,CR-25,CR-26,CR-27,CR-28,CR-29,CR-30,CR-31,CR-32,CR-33,CR-34,CR-35,CR-36,CR-37,CR-38,CR-39,CR-40,CR-41}` | 34 |
| `docs/audits/code-review-report-v13.md#{CR-05,CR-07,CR-10,CR-11}` | 4 |
| `docs/audits/code-review-report-v14.md#{CR-06}` | 1 |
| `docs/audits/latest-changes-review-20260816-2146.md#{LCR-13,LCR-14,LCR-15,LCR-16,LCR-17}` | 5 |
| `docs/audits/operator-findings-20260806-1238.md#{OP-01,OP-02,OP-03}` | 3 |
| `docs/audits/operator-findings-20260806-2119.md#{OP-04}` | 1 |
| `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#{OP-01}` | 1 |
| `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#{OP-01}` | 1 |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#{EFF-01,EFF-02}` | 2 |
| `docs/audits/outcome-review-operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416-20260806-2008.md#{EFF-01}` | 1 |
| `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#{EFF-01}` | 1 |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#{IV-01,IV-03,IV-04,IV-06,IV-07,IV-08,IV-09,IV-10,IV-11,IV-12,IV-13,IV-14,IV-15,IV-16,IV-17,IV-18,IV-19,IV-20,IV-21,IV-22,IV-23,IV-24,IV-25}` | 23 |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#{IV-04,IV-12,IV-19,IV-22,IV-23}` | 5 |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#{IV-01,IV-02}` | 2 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#{IV-01}` | 1 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#{IV-13}` | 1 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#{IV-01,IV-02,IV-03,IV-04,IV-05,IV-06,IV-07,IV-08,IV-09,IV-10,IV-11,IV-12,IV-13,IV-14,IV-15}` | 15 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#{IV-02,IV-04,IV-05,IV-07,IV-08,IV-09,IV-10,IV-11,IV-12,IV-13,IV-14,IV-15,IV-16,IV-17,IV-18,IV-19,IV-20,IV-21,IV-22,IV-23,IV-24,IV-25,IV-26,IV-27,IV-28}` | 25 |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#{IV-01,IV-02,IV-03,IV-04,IV-05,IV-06,IV-07,IV-08,IV-09,IV-10,IV-11,IV-12,IV-13,IV-14,IV-15,IV-16}` | 16 |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#{IV-01,IV-02,IV-03,IV-04,IV-05,IV-06}` | 6 |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#{IV-01,IV-02,IV-03}` | 3 |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#{IV-05}` | 1 |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#{IV-01,IV-02,IV-03,IV-04}` | 4 |

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | **fired and answered: the operator approved the bump in the launching conversation on 2026-08-17.** `IMPL-07` records its correction under the new version's section. The classification is proposed as **major** — `IMPL-01` makes the guard *refuse* a repository whose guarded paths carry a `filter` attribute, so a checkout that previously returned `ok` now returns a named refusal, which is the same upgrade-path shape this repository has previously classified as breaking. The exact number is fixed at the wave-3 step against what actually landed, never earlier |
| scope change | `entered(n)` contains a ref outside the 11-ref target lineage — including `#CR-06` and the 212 legacy refs | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | decide whether to change scope or stop |

**Fired and answered in advance.** The non-converging-subject gate fired on both Subject A (3 prior
cycles) and Subject B (2 prior cycles) during Step 1, before any card was written. The operator's
launching instruction supplied the answer for both — card the **class** for Subject B, card the
**guard** for Subject A — so the loop recorded the accounting and continued rather than stopping to
re-ask a question already answered. The accounting is in the guide's triage section.

**Reported, not fixed.** `docs/audits/code-review-report-v13.md#CR-05` — CI has created no job in 29
recorded runs. It needs `gh auth refresh -h github.com -s user` and an Actions billing decision, both
operator acts outside any card. Consequence for this cycle: **the documented local gate blocks are
the only quality signal this round will have**, and no card's DoD may depend on a CI result.

## Cost

Resolved before implementation, per executable `/start-impl` → fresh-verify attempt:

```text
attempt_cost(1) = 2 + 8 agents = 10        # 4 wave-1 + 3 wave-2 + 1 wave-3 sequential
attempt_cost(2..5) = 2 + (repair agents)   # resolved at each dirty repair, not guessed here
guide_sessions   = 1 (this bootstrap)
outcome_sessions = 3 (one per ordered root, each fresh)
```

Round 1 is `10`. Rounds 2–5 are resolved at the pre-implementation checkpoint of each dirty repair,
because the repair selection does not exist yet; the plan records the checkpoint rather than
inventing an agent count. With guide and outcome sessions, the floor for a clean single-round
delivery is `1 + 10 + 3 = 14` sessions.

## Iteration ledger — one row per open-set observation, printed into the reply as it runs

`Iter` is the `O(n)` observation, never the delivery-round counter.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|

The ledger is printed into the reply on every observation and written once, at the terminator, to
`docs/impl-guides/review-cycle-delivery-20260817-2209-ledger-YYYYMMDD-HHMM.md`. It is never appended
to this file, which is a committed lifecycle artifact.

## Handoff
- Source: `docs/audits/code-review-report-v14.md`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`
- Scope: none — this plan owns no finding or card identity; the eleven target refs are carried by `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md` and tabulated above under `## Scope`
- State: `planned`
- Evidence: `3e5e1c3`; `O(0)` = 223 open / 592 findings; `git cat-file -t 3e5e1c3…` returned `commit`
- Next: `/start-impl docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
