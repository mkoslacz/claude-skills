# Goal — quality-lossless Review Cycle economics

**Toolkit version:** 10.0.0
**Generated:** 2026-08-21 21:47:36 +0200
**Goal doc:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-goal.md`
**First guide:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260821-2147.md`
**Severity floor:** low
**Start profile:** promoted
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Entry projection:** `none`
**Source reports:** `docs/audits/operator-findings-20260821-1949-review-cycle-economics.md`, `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md`, `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md`, `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md`, `docs/audits/code-review-report-v14.md`

## Goal

Make the Review Cycle's routing, evidence, mutation, gate, and projection costs measurably lower
without lowering protected semantic authority, losing evidence, or introducing a second lifecycle
or routing state store.

## Business acceptance criteria

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A B0 receipt predeclares all dimensions/tolerances and a D2 shadow refuses post-hoc dimensions, hidden retries, or an unchanged repeat. | Run the new receipt/admission tests and inspect the committed B0 evidence. |
| BC-2 | Lifecycle artifacts select a closed role-aware gate plan; untrusted Markdown never contributes argv. | Run role-plan/dispatcher tests including the marker-writing mutation. |
| BC-3 | Guard analysis is corpus-equivalent while duplicate content reads are bounded by distinct bytes. | Run memoization corpus and call-count tests. |
| BC-4 | Mutation grouping retains raw `A`, selected identities, attribution, serial restoration, and pilot stop. | Run grouping, packing, and managed-worktree tests plus their reversible probes. |
| BC-5 | Packets are exact/digest-pinned or fall back to full reads, and every worker keeps the recovery contract. | Run packet/protocol tests and inspect generated prompts. |
| BC-6 | Protected review, verification, outcome, gate, and terminal decisions run at the promoted-or-stronger floor; evidence runners cannot sign them. | Run routing/freshness/attestation tests and their seeded contradiction probes. |
| BC-7 | A future-cycle handover request causes neither lifecycle creation nor a gate before its receiving session. | Run EN/PL precedence and no-side-effect tests. |
| BC-8 | Full durable artifacts remain authoritative while compact chat/Goal projections locate complete evidence. | Run projection and terminal-attestation tests; inspect terminal ledger/report shape. |

## Loop playbook

1. Start only after an explicit execution authorization. Before each attempt, run
   `begin_implementation_attempt` for the exact guide/cards; its admission is the only permission
   to start the round.
2. Execute B0–B6 in the guide's stated serial order. Economy runners may collect deterministic
   evidence, but the promoted-or-stronger owner reads it and owns every verdict.
3. Emit a newer exact implementation report, then launch a no-history `/impl-verify` on a clean
   integrated commit with all writers terminal. A dirty result repairs only exact cards; an open
   target IV gets its own guide.
4. After cumulative clean, measure each ordered root separately with `/outcome-review` against the
   same verification head, then drain effect branches in order.
5. Print the complete phase snapshot, global `O(n)`/`left(n)`/`entered(n)`, target subset,
   B0/D2 receipt, and BC table every turn. A compact projection never replaces the durable report.

## Guardrails

- Max delivery rounds: 5; the sixth preflight blocks before agents.
- Stall: two consecutive global observations with empty `left(n)` blocks.
- Scope, version, decision-needed, recurrence, or non-green global-gate conditions block.
- No partial `merge-reviews`, no specification as a guide source, no duplicate closed
  `session-waste#OP-03`, and no state store/cache/vendor matrix.
- A missing protected freshness, strength, isolation, security, or observation capability is
  `BLOCKED`, never a cheap downgrade.

## Activation-ready condition (inactive — plan-only)

```text
Prowadź dostawę z docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-goal.md wyłącznie według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Aktywacja jest wymagana osobno; samo zapisanie pakietu nie uruchamia /start-impl. Po aktywacji przed każdą próbą użyj begin_implementation_attempt dla exact guide/cards; potem /start-impl, nowszy exact impl-report i świeży no-history /impl-verify. Dirty naprawia wyłącznie repair_cards; target IV najpierw przeplanuj. Outcome uruchamiaj dopiero po cumulative clean i osobno dla pięciu ordered roots. W każdej turze wypisz pełny snapshot, globalne O(n)/left(n)/entered(n), target_subset, B0/D2 receipt i BC-1..BC-8. Sukces tylko gdy target_open_refs są puste, outcomes/effect_queue opróżnione, global gates oraz BC zielone. BLOCKED przy próbie 6, dwóch pustych left(n), scope/decision/version/recurrence gate, braku protected capability lub czerwonym gate; wtedy zapisz immutable handover. Economy może zbierać dowód, nigdy nie wydaje werdyktu. Nie używaj partial merge, spec jako source, duplicate session-waste#OP-03 ani state store/cache/vendor matrix.
```

## Handoff

- Source: `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`
- Scope: none — the Goal carries the package condition; the first guide owns the 19 finding identities
- State: planned
- Evidence: package is inactive at `bcf28de086a2ef076758762cd8730a7c000b7338`
- Next: explicit authorization to activate the package and begin `/start-impl`
