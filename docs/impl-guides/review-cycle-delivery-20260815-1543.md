# Cycle plan — delivery — bounded parallel managed probes for production repositories

**Toolkit version:** 8.1.0
**Generated:** 2026-08-15 15:43:33 +0200
**Commit:** `fd064112ac3fe7d2cb9e8d0610b88dc1f4f6feda` — docs: review managed probe production readiness
**Commit validation:** `git cat-file -t fd064112ac3fe7d2cb9e8d0610b88dc1f4f6feda` returned `commit`
**Branch:** `main`
**Entry artifact:** `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`
**Goal loop available:** yes — the paste-ready condition below is emitted, but no goal or delivery skill was invoked
**Status:** planned; this artifact changes no implementation target

## Scope

**Route:** `delivery` from an existing implementation guide.

**Target:** this repository's managed mutation-probe execution boundary, capacity admission,
parallel owner lifecycle, active delivery instructions, and retired clone permission. Production
scope is macOS with `/usr/bin/sandbox-exec` and the Xcode-selected Git toolchain. Cross-platform
portability is explicitly excluded.

**Original source and effect root:**

- `docs/audits/latest-changes-review-20260815-1511.md`

**Fixed target source set:**

```text
T(0) = {
  docs/audits/latest-changes-review-20260815-1511.md#LCR-01,
  docs/audits/latest-changes-review-20260815-1511.md#LCR-02,
  docs/audits/latest-changes-review-20260815-1511.md#LCR-03
}
```

Only guide cards and later `IV-nn`/`EFF-nn` findings with exact source/naming chains to `T(0)` enter
this target lineage. The other 202 open refs in `O(0)` remain visible as legacy integrity evidence
and are never carded by this run without an operator scope decision.

**Recurrence waiver:** the operator explicitly waived the normal recurrence stop on 2026-08-15 for
these exact managed-probe subjects, after being shown the four prior implementation/fresh-verify
rounds and known cost. The waiver is conditioned on using their failure lessons, preventing disk
bloat, and retaining parallel agents. It does not admit portability, unrelated legacy findings, a
new subject, or an unbounded clone/sweeper/state mechanism.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | plan (complete at emission) | `/impl-guide docs/audits/latest-changes-review-20260815-1511.md low` | no | emitted `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`; no re-plan before the first attempt |
| 2 | preflight and implement | `begin_implementation_attempt(guide=docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md, round=1, cards=IMPL-01,IMPL-02,IMPL-03)`; then `/start-impl docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md IMPL-01,IMPL-02,IMPL-03` | no | resolve exact cost before agents; all guide waves belong to one delivery round |
| 3 | verify conformance | `/impl-verify {current_guide} {newer exact implementation report}` | yes | every verification names newer implementation evidence and retains the chain head |
| 4 | measure effect | `/outcome-review docs/audits/latest-changes-review-20260815-1511.md {clean closing verification report}` | yes | legal only after cumulative clean, no target IV, and all global gates; the source report is measured once per current branch |
| 5 | repair or re-plan | convergent dirty: preflight then `/start-impl {current_guide} {repair IDs} {exact verify report}`; target IV/EFF: `/impl-guide {newest exact verify/outcome report} low` | no | every emitted guide replaces `current_guide`; no non-target ref is imported |

Rows 2–3 are exactly one delivery round. A dirty repair repeats both rows and consumes the next
round. A guide or outcome consumes no delivery round. Outcome is never run on partial, failed,
blocked, not-checked, stale, or globally incomplete verification.

## Runtime checkpoints

| Value | Value at emission / update rule |
|---|---|
| source report | `docs/audits/latest-changes-review-20260815-1511.md`; immutable original root |
| baseline commit | `fd064112ac3fe7d2cb9e8d0610b88dc1f4f6feda`; validated as a commit |
| closure guide | `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`; immutable first closing guide |
| current guide | `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`; replace with every exact target IV/EFF re-plan |
| pending implementation attempt | `none`; set only after accepted preflight and clear only when its exact implementation report is accepted |
| newest implementation report | `none`; must be exact, committed, and newer than the verification chain head before verification |
| newest verification report | `none`; every pass is fresh and names the exact implementation report |
| attempt cost | round 1 is exactly `2 + 3 = 5` sessions: orchestrator, three implementation agents, fresh verifier; resolve every later selective attempt before admission |
| invocation interface | open; this guide changes probe routing but no `/start-impl` or `/impl-verify` positional grammar, so `invocation_interface_cards = []` |

## Delivery phase snapshot at emission

```text
entry_projection: none
root_sources: [docs/audits/latest-changes-review-20260815-1511.md]
work_source: docs/audits/latest-changes-review-20260815-1511.md
effect_source: none
outcome_pending: [docs/audits/latest-changes-review-20260815-1511.md]
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md
current_guide: docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [docs/audits/latest-changes-review-20260815-1511.md#LCR-01, docs/audits/latest-changes-review-20260815-1511.md#LCR-02, docs/audits/latest-changes-review-20260815-1511.md#LCR-03]
O(0): [the exact ordered 205-ref global value in § Open set at emission; no identity omitted]
left(0): []
entered(0): []
target_subset: [docs/audits/latest-changes-review-20260815-1511.md#LCR-01, docs/audits/latest-changes-review-20260815-1511.md#LCR-02, docs/audits/latest-changes-review-20260815-1511.md#LCR-03]
entering_ref_accounting: [
  {ref: docs/audits/latest-changes-review-20260815-1511.md#LCR-01, subject: managed-probe executable boundary, prior_cycle_count: 4, current_cycle_cost: guide=1; first_attempt=5},
  {ref: docs/audits/latest-changes-review-20260815-1511.md#LCR-02, subject: managed-probe disk capacity and residue, prior_cycle_count: 4, current_cycle_cost: guide=1; first_attempt=5},
  {ref: docs/audits/latest-changes-review-20260815-1511.md#LCR-03, subject: retired clone route, prior_cycle_count: 5, current_cycle_cost: guide=1; first_attempt=5}
]
delivery_round: 0/5
```

## Business acceptance criteria

| Criterion | Required observable |
|---|---|
| BC-1 — one safe route | Every active worker/integrator/verifier generic mutation probe uses the toolkit-resolved `scratch_workspace.py run-probes` CLI and mechanically reaches `ScratchWorkspace.run()`; no executable direct runner or caller-owned `operation()` bypass remains. A foreign target's source status, config, refs, index, and files are unchanged. |
| BC-2 — real parallel owners | At least two distinct role-qualified owners execute overlapping controlled batches when explicit capacity permits. Each exact owner closes while tolerating its live peer; after all join, global managed registrations, paths, logical bytes, allocated bytes, private object stores, and violations are zero. |
| BC-3 — refuse before bloat | Live-owner, aggregate managed-byte, free-reserve, or unsafe-estimate refusal happens before root creation and `git worktree add`, records its evidence, and adds zero registrations, paths, or checkout bytes. No clone/private object store is created. |
| BC-4 — exact crash/relocation recovery | `SIGKILL` and source relocation expose and later reclaim only an exact stale typed lease obtained from the current Git worktree registry. Live, malformed, ambiguous, unregistered, and foreign controls remain byte-identical; no broad temp scan exists. |
| BC-5 — regression boundary | Retired local-clone permission count is zero; no pre-existing test is removed or skipped; all focused mutation, full Python coverage/static, Node 22 audit/test/coverage/format/lint, ShellCheck, payload-budget, lifecycle, and final managed-audit gates pass. |

Portability is not an acceptance criterion and must not be added to this cycle.

## Goal handoff

The condition below is ready to paste after `/goal` and is below the 4,000-character bound
(3777 characters). It carries the whole cycle and does not itself invoke a skill.

~~~text
Pracuj tylko w `/Users/botmateusz/workspaces/claude/claude-skills`. Przeczytaj w całości `docs/impl-guides/review-cycle-delivery-20260815-1543.md`, `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md` i `docs/audits/latest-changes-review-20260815-1511.md`. Prowadź `delivery` z floor `low` wyłącznie dla LCR-01..03 i ich dokładnej linii IV/EFF. Pozostałe 202 refy O(0) są tylko globalnym dowodem integralności; portability Linux/Windows jest poza zakresem.

Przed startem zaakceptuj `begin_implementation_attempt` dla rundy 1, tego guide'a i IMPL-01,02,03, rozwiąż koszt, potem uruchom `/start-impl docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md IMPL-01,IMPL-02,IMPL-03`. Zachowaj ownership z guide'a: IMPL-03 economy; IMPL-01 i IMPL-02 równolegle na rozłącznych plikach; integracja dopiero po joinie. Każdy agent raportuje commit startowy.

Wiążący kontrakt: jeden toolkit-resolved `scratch_workspace.py run-probes`; probe_runner wyłącznie przez `ScratchWorkspace.run()`. Bez clone/private object store/daemon/markera/drugiego registry/refa/sweepera/shared-Git config write. Admission pod istniejącą transakcją sprawdza max owners, max managed bytes, free reserve i konserwatywną estymację przed root/worktree add; niepewna estymacja lub przekroczony limit = odmowa z zerową alokacją. Dwa różne ownery wykonują nakładające się probe'y; duplicate i trzeci ponad cap odpadają przed alokacją. Worker dowodzi tylko własnego cleanupu i toleruje żywego peer ownera; globalne `audit --assert-clean` dopiero po joinie oraz w świeżym verifierze. Relocation/SIGKILL odzyskują tylko exact stale typed lease z registry Git; foreign/unregistered/live pozostają nietknięte.

Po nowym impl-report uruchom świeże `/impl-verify {current_guide} {exact_impl_report}`. Dirty bez IV: preflight następnej rundy i selektywne `/start-impl {current_guide} {repair_IDs} {exact_verify_report}`. Target IV: najpierw `/impl-guide {exact_verify_report} low`; wynik zastępuje current_guide. Dopiero po cumulative clean i pełnych gates: `/outcome-review docs/audits/latest-changes-review-20260815-1511.md {closing_verify_report}`. Target EFF planuj z dokładnego outcome reportu i prowadź jego gałąź do efektu.

BC: (1) wszystkie aktywne mutation probes dochodzą mechanicznie do `run()`, a foreign source status/config/refs/files są bez zmian; (2) dwa ownery działają równolegle, owner-local closeout nie widzi peer residue, a post-join audit ma zero; (3) każdy cap/reserve/unsafe-estimate refusal poprzedza `worktree add` i dodaje zero path/registration/bytes; (4) relocation/crash odzyskują tylko exact stale lease i zachowują foreign controls; (5) clone approval=0, brak prywatnego object store, wszystkie stare/nowe testy i pełne Python/Node/ShellCheck/lifecycle gates są zielone.

Po każdej fazie wypisz: entry_projection, root_sources, work_source, effect_source, outcome_pending, effect_queue, current_effect_source, closure_guide, current_guide, pending_implementation_attempt, latest_impl_report, verification_chain_head, repair_cards, invocation_interface_cards, target_open_refs, globalne O(n)/left(n)/entered(n), target_subset, entering_ref_accounting, delivery_round. Nowy non-target ref uruchamia scope gate przed cardingiem.

Sukces tylko gdy LCR-01..03 i cała target IV/EFF lineage są niezależnie zamknięte, latest outcome nie emituje EFF, roots/effects są drained, BC i global gates są zielone, a phase machine daje success. Limit 5 implementacja→fresh verify; stop przed rundą 6. Dwa kolejne globalnie puste left(n), recurrence poza waiverem tych tematów, scope/version/material/operator gate, zero kart lub niepełny global gate kończą `BLOCKED` z nowym immutable ledgerem i pełnym handoverem — bez dalszej pracy i bez sukcesu.
~~~

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | exact global refs in `left(n) = O(n-1) - O(n)`, never a count | review-cycle contract |
| stall window K | 2 consecutive observations with globally empty `left(n)` | goal-loop default |
| round bound | 5 implementation → fresh-verification attempts cycle-wide; block before attempt 6 | goal-loop default |
| severity floor | `low` for the exact target lineage only | operator scope |
| subject recurrence | LCR-01: 4 prior cycles; LCR-02: 4; LCR-03 clone subject: 5; current exact-subject waiver recorded above | implementation guide recurrence analysis plus operator confirmation |
| success | phase machine reaches success; `T(0)` and all target IV/EFF are independently closed; BC-1..BC-5 pass; global gates complete; original root and every effect branch are drained; newest outcome emits no EFF | this plan |

A round bound, two-observation global stall, unwaived recurrence, non-target entered ref, version or
material decision, operator gate, no executable cards, or any incomplete regression/quality/holistic
gate is terminal `BLOCKED`. Emit one new immutable minute-stamped ledger with the complete snapshot,
stop reason, unresolved refs/queues, evidence, and one next operator action. Do not continue or
convert blocked exhaustion into success.

## Open set at emission — exact global `O(0)`

The following is the complete output of `python3 references/finding_guard.py open --root .` after
the guide was emitted. It is one observation (`n = 0`), not a delivery round. Native state, date,
severity, finding identity, and evidence are retained exactly.

<details>
<summary>Exact O(0): 205 open refs of 521 total</summary>

```text
open findings: 205 / 521
| State | Emitted | Severity | Finding | Evidence |
|---|---|---|---|---|
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-11` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-13` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-14` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-15` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-16` | no guide |
| verification open | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-17` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-18` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-20` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-21` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-23` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-27` | no guide |
| verification open | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-28` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| verification open | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-29` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-32` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-33` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-35` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-36` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-37` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-39` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-40` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-41` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-42` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-43` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-44` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-45` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-46` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-47` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-48` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-49` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-50` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-51` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-52` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-53` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-54` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-55` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-56` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-57` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-58` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-59` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-60` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-61` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-62` | no guide |
| verification open | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-65` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-66` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v11.md#CR-67` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-69` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-70` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-71` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-72` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-73` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-74` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-75` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-76` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-77` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-78` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v11.md#CR-79` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-07` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-08` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-09` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-10` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-11` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-12` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-13` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-14` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-16` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-17` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-18` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-19` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-20` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-21` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-22` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-23` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-24` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-25` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-26` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-27` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-28` | no guide |
| unplanned | — | ⚠️ med. | `docs/audits/code-review-report-v12.md#CR-29` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-30` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-31` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-32` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-33` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-34` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-35` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-36` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-37` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-38` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-39` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-40` | no guide |
| unplanned | — | 💡 low | `docs/audits/code-review-report-v12.md#CR-41` | no guide |
| not attempted | 2026-08-15 | ❌ crit. | `docs/audits/latest-changes-review-20260815-1511.md#LCR-01` | docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01, docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-02 |
| not attempted | 2026-08-15 | ⚠️ med. | `docs/audits/latest-changes-review-20260815-1511.md#LCR-02` | docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-01 |
| not attempted | 2026-08-15 | 💡 low | `docs/audits/latest-changes-review-20260815-1511.md#LCR-03` | docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md#IMPL-03 |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/audits/operator-findings-20260806-1238.md#OP-01` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/audits/operator-findings-20260806-1238.md#OP-02` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/audits/operator-findings-20260806-1238.md#OP-03` | no guide |
| verification open | 2026-08-06 | ⚠️ med. | `docs/audits/operator-findings-20260806-2119.md#OP-04` | docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md:partial |
| verification open | 2026-08-14 | critical | `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md#OP-01` | docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md:partial, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md:verified, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md:partial, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md:verified, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md:partial, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md:partial |
| verification open | 2026-08-14 | critical | `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01` | docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md:partial, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-1814.md:verified, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md:partial, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2006.md:verified, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md:partial, docs/impl-guides/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212.md:partial |
| unplanned | 2026-08-07 | 💡 low | `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | no guide |
| unplanned | 2026-08-07 | 💡 low | `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | no guide |
| verification open | 2026-08-06 | 💡 low | `docs/audits/outcome-review-operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416-20260806-2008.md#EFF-01` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md:blocked, docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md:blocked |
| verification open | 2026-08-06 | ⚠️ med. | `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#EFF-01` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md:partial, docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md:partial |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-01` | no guide |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-03` | no guide |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-04` | no guide |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-06` | no guide |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-07` | no guide |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-08` | no guide |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-09` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-13` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-19` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-20` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-21` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-24` | no guide |
| unplanned | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-25` | no guide |
| verification open | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-04` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-12` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-22` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | 2026-08-04 | 💡 low | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-23` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01` | no guide |
| unplanned | 2026-08-04 | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-02` | no guide |
| unplanned | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#IV-01` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-13` | no guide |
| verification open | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-01` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| verification open | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-02` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-03` | no guide |
| unplanned | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-04` | no guide |
| verification open | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-05` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-06` | no guide |
| verification open | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-07` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-08` | no guide |
| verification open | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-10` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-11` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-12` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-13` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-14` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-15` | no guide |
| verification open | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-02` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md:partial |
| verification open | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-04` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md:partial |
| verification open | 2026-08-05 | ❌ crit. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md:partial |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-07` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-08` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-09` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-10` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-11` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-12` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-13` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-14` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-15` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-16` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-17` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-18` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-19` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-20` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-21` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-22` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-25` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-26` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-27` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-01` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-02` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-03` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-04` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-05` | no guide |
| unplanned | 2026-08-05 | ⚠️ med. | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-06` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-07` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-08` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-09` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-11` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-14` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-15` | no guide |
| unplanned | 2026-08-05 | 💡 low | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-16` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-01` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-02` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-03` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-04` | no guide |
| unplanned | 2026-08-06 | 💡 low | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-05` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-06` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-01` | no guide |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-02` | no guide |
| unplanned | 2026-08-06 | 💡 low | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-03` | no guide |
| verification open | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-05` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md:partial, docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md:partial |
| unplanned | 2026-08-06 | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-01` | no guide |
| unplanned | 2026-08-06 | 💡 low | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-02` | no guide |
| unplanned | 2026-08-06 | 💡 low | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-03` | no guide |
| unplanned | 2026-08-06 | 💡 low | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-04` | no guide |
oldest open: 2026-08-04; newest: 2026-08-15; emitted on 6 distinct days
```

</details>

### Target overlay

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-01` | not attempted | critical | yes — source target |
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-02` | not attempted | medium | yes — source target |
| `docs/audits/latest-changes-review-20260815-1511.md#LCR-03` | not attempted | low | yes — source target |

All other 202 rows are legacy integrity evidence. A future `entered(n)` ref outside the exact
target lineage triggers the scope gate before it can become a card.

## Operator gates

| Gate | What pauses the loop | Required decision |
|---|---|---|
| proposed decision row | a skill proposes `rejected` or `landed` instead of implementation/verification evidence | confirm or decline each exact ref |
| recurrence | a subject outside the explicit waiver, or a materially different recurrence/cost shape, enters | authorize one bounded continuation or stop |
| scope | `entered(n)` includes a non-target ref, or portability/legacy work is proposed | start a separate cycle or leave it outside |
| capacity semantics | safe estimation requires silently changing checkout semantics, a universal percentage, or an unbounded output claim | choose a material policy explicitly |
| interface drift | either parallel workstream wants to change the fixed `run-probes` grammar or add another executable route | reconcile one interface before work continues |
| version bump | the implementation is otherwise releasable and changes user-visible skill behavior | choose the next version/release boundary |
| global gate | regression, lifecycle, quality, holistic audit, source-integrity proof, or post-join managed audit is incomplete/non-green | repair through an admitted round or stop blocked as the phase contract requires |

## Cost

- Guide/cycle planning: 1 session already consumed.
- Clean path: first attempt `2 + 3 = 5`, then one fresh outcome session; total `1 + 5 + 1 = 7`.
- Five-round same-shape attempt ceiling: `1 + 5 × (2 + 3) + 1 = 27` sessions including the
  original-root outcome, before any additional IV/EFF guide/outcome sessions.
- Every later selective repair, IV guide, or EFF branch resolves its actual agent count and outcome
  count before admission. The five-round bound caps attempts, but no hidden agent estimate is
  substituted for an exact later guide.

## Iteration ledger — printed in replies, persisted once only at a terminator

`Iter` counts global open-set observations; `Delivery round` counts only accepted
`/start-impl` → fresh-verification attempts. Never append to this immutable plan.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---:|---|---|---|---|---|---|---:|---|---|---|
| 0 | 0/5 | planned | exact 205-ref O(0) above | [] | [] | docs/audits/latest-changes-review-20260815-1511.md#LCR-01; docs/audits/latest-changes-review-20260815-1511.md#LCR-02; docs/audits/latest-changes-review-20260815-1511.md#LCR-03 | `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md` | guide 1; next attempt 5 | baseline | current-subject recurrence waived | — |

At any terminator, write the accumulated rows once to
`docs/impl-guides/review-cycle-delivery-20260815-1543-ledger-YYYYMMDD-HHMM.md`; never append to this
plan or create a runtime registry.
