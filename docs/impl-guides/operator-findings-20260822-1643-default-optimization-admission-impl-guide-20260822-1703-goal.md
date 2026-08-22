# Goal — measure and safely activate default optimizations

**Toolkit version:** 10.0.0
**Generated:** 2026-08-22 17:03:41 +0200
**Goal doc:** `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md`
**Parent cycle:** `docs/impl-guides/review-cycle-capability-20260822-1703.md`
**Severity floor:** medium
**Start profile:** promoted
**Review Cycle pipeline:** capability
**Resume artifact:** none
**Entry projection:** `none`
**Source reports:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md`

## Goal

Measure every eligible economics optimization on the same protected evidence and make it the
strongest safe default only when its independent admission passes; retain a complete fallback when
it does not.

## Business acceptance criteria

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | Memoized reading changes the default only after one complete V3 shadow proves parity and fewer parser calls; otherwise `full-no-cache-v2` remains selected. | Read the B0/verification pair and `DefaultOptimizationAdmissionTests.test_memoized_reader_default_requires_admitted_shadow`. |
| BC-2 | Role-aware staging changes the default only after an actual executed-gate V3 shadow proves parity and fewer relevant fixed gate commands; otherwise `full-staged-v2` remains selected. | Read the transcript pair and `DefaultOptimizationAdmissionTests.test_role_aware_default_requires_admitted_execution_shadow`. |
| BC-3 | Compact transport becomes default only after verified bytes/digests/recovery/original-read parity; any refusal stays full-prefix plus originals. | Run the packet admission contract and inspect the protected transport reading. |
| BC-4 | A valid attributable evidence plan groups mutation work by default, while every unsafe input remains full-singleton with no in-run fallback. | Run the grouped-plan admission contract and matched action/restoration shadow. |
| BC-5 | Extended review routes only safe rows after protected parity and retains full fallback for unknown, ambiguous, and sensitive sources. | Run the extended route admission contract and inspect its seeded shadow. |
| BC-6 | Redo review preserves fresh-first, taxonomy, escalation, and full fallback before any routed default. | Run the redo route admission contract and inspect its seeded shadow. |
| BC-7 | Latest-changes review routes only positive-payback safe multi-file work and retains full coverage otherwise. | Run the latest route admission contract and inspect its seeded shadow. |
| BC-8 | Deterministic Node evidence reuse occurs only after protected recomputation; any changed binding reruns the ordinary command. | Run the reuse admission contract and mutate one binding. |
| BC-9 | Every target expected-effect command, full quality gate, protected admission, ordered outcome, target delta, and terminal BC row passes before success. | Read the complete implementation, verification, outcome, and terminal ledger evidence. |

## Loop playbook

1. A delivery round is one admitted `/start-impl` attempt plus its fresh independent verification.
   The first guide contains IMPL-01 through IMPL-09; its waves and outcome do not consume extra
   rounds. Before workers run, call `begin_implementation_attempt` with the complete exact card set.
2. Initial implementation creates V3 candidates and tests, then writes and commits an implementation
   report containing prospective B0 declarations. It never flips a default or runs a candidate arm
   before that commit.
3. A fresh no-history protected verifier, explicitly launched with an observable Terra/ultra receipt,
   runs exactly one control/candidate shadow per unchanged V3 revision. It records all raw facts and
   owns admission; an economy producer may provide deterministic evidence but never a verdict.
4. A rejected, incomplete, or materially regressive result retains the full fallback. An admitted
   result enters its exact effect branch; only that later guide may make a selector-only default
   change, followed by fresh verify and outcome.
5. Derive the legal phase through `references/review-cycle-phase-contract.py`. Every report contains
   its complete snapshot, then after staged-role check, commit, and digest returns only the compact
   eight-field projection. A target IV/EFF has its own exact guide; outside refs, decisions, version
   changes, or missing protected capability block the cycle.
6. After the ordered root and every effect branch drain, persist the full BC table and one terminal
   ledger, then let the protected owner mint the sole v1 terminal attestation.

## Durable turn evidence and compact transcript surface

- Durable reports contain package identity, phase snapshot, B0 vector, raw shadow digest/content,
  routing/admission facts, gates, target deltas, and every BC. A compact reply only locates this
  evidence and cannot change state.
- At SUCCESS or BLOCKED, one complete terminal ledger is checked, committed, and digested before the
  protected owner mints a frozen marker. The mechanical evaluator exact-matches only that marker.

## Guardrails

- Maximum delivery rounds: 5; attempt 6 blocks before workers or an implementation report.
- Stall: two consecutive observations with globally empty `left(n)` block.
- Missing independent capability, missing model/effort receipt, missing B0/result, retry, parity
  mismatch, scope entry, or incomplete full quality block blocks or retains fallback; none becomes a
  cheaper degradation.
- No source/guide/ledger from the old economics or blocked memo package is edited or reused. No
  registry, cache service, vendor matrix, or route decision state is created.

## Activation-ready condition

```text
Prowadź capability delivery dla docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703-goal.md wyłącznie według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Target to osiem OP z docs/audits/operator-findings-20260822-1643-default-optimization-admission.md. Przed /start-impl dopuść pełny zestaw IMPL-01…IMPL-09 przez begin_implementation_attempt. Pierwsza implementacja tworzy tylko V3 candidates, testy i prospektywny B0; po commicie impl-report świeży verifier Terra/ultra uruchamia dokładnie jeden control/candidate shadow na rewizję, zapisuje pełne dane i nie zmienia defaultu. Każdy nieudany lub niepełny shadow zachowuje full fallback; tylko admitted wynik może przez osobny exact effect guide zmienić jeden selector, potem musi przejść świeży verify i outcome. Po clean chain zmierz source root, następnie effect queue. Zachowaj ten Goal, First guide, Parent cycle, medium i promoted. Nowy ref poza targetem, decyzja, version, brak protected capability, niezielony gate, 2 puste left(n) lub próba 6 kończą BLOCKED. Przed SUCCESS/BLOCKED zapisz, sprawdź, commituj i zdigestuj jeden pełny ledger; tylko protected v1 attestation może zakończyć pętlę.
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md`
- Scope: none — the Goal carries the package condition; the first guide owns the target finding identities
- State: planned
- Evidence: package baseline `453b8b0c6fc50af6c90e6d6ad4cf1b9b3226da41`; no V3 candidate observation or cutover exists yet
- Next: direct phase-driver activation and the admitted initial implementation attempt
