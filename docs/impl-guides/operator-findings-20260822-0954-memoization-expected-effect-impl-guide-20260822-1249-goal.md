# Goal — independently observe the memoized reader without changing its default

**Toolkit version:** 10.0.0
**Generated:** 2026-08-22 12:49:21 +0200
**Goal doc:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260822-1249.md`
**Severity floor:** medium
**Start profile:** promoted
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Entry projection:** `none`
**Source reports:** `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`

## Goal

Record one reproducible, independently verified observation of the explicit memoized Markdown
reader against the full default on the same defect, while leaving every default route unchanged.

## Business acceptance criteria

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | The omitted reader route parses equal input twice; only an explicit candidate parses it once, and the full reader/staged defaults remain selected. | Run `tests.test_finding_guard.MarkdownReaderCandidateDefaultTests`. |
| BC-2 | A fresh pair of actual guard-path runs on the same committed base and staged malformed guide has the same normalized defect/exit, with strictly fewer canonical parser calls in the candidate arm. | Read the B0 declaration and paired structured observation in the fresh verification report. |
| BC-3 | B0 precedes the candidate, records every cost dimension/tolerance/noise/retry rule, and the outcome makes no admission, cutover, or default-change claim. | Inspect the implementation/verification/outcome reports and their default-route checks. |

## Loop playbook

1. Before the one-card implementation attempt, use `begin_implementation_attempt` for the exact
   guide/card.  Round 1 is the implementation report plus its fresh independent verification; the
   guide, its workstream, and outcome do not spend a second round.
2. The implementation report records a prospective B0 control and commits before the candidate is
   run.  The protected fresh verifier, not an economy runner, runs the two arms once on the exact
   same staged seed and owns the report's verdict.
3. The actual default remains `full-no-cache-v2`; `candidate-memoized-v2` is an explicit
   evidence-only arm.  `full-staged-v2` remains the lifecycle default.  Neither raw count nor time
   can change a route or a reasoning tier in this package.
4. Verify only against the newer exact implementation report.  A dirty target IV gets a new exact
   guide; an outside ref, decision, version change, or missing protected capability is `BLOCKED`.
5. After cumulative clean, run fresh `/outcome-review` on the one root.  Persist every complete
   snapshot in its authoritative report, then write one terminal ledger before a protected owner
   mints the only terminal attestation.

## Durable turn evidence and compact transcript surface

- Each nonterminal report carries the complete phase snapshot, target deltas, routing/admission
  facts, B0 vector, BC evidence, and gate results.  A compact response is only a locator and never
  lifecycle authority.
- The terminal ledger is written exactly once, checked and committed before the protected owner
  mints its frozen v1 marker.  A cheap transcript evaluator only exact-matches that marker; it
  never evaluates prose or evidence itself.

## Guardrails

- Maximum delivery rounds: 5; `begin_implementation_attempt` blocks attempt 6 before agents or a
  report exist.
- Stall: two consecutive observations with globally empty `left(n)` are `BLOCKED`.
- A missing protected capability, incomplete whole regression/quality gates, outside scope, or
  missing same-commit control is `BLOCKED`, never a cheaper degradation.
- This package creates no routing store, cache service, vendor matrix, decision row, or default
  transition.  It does not reopen the earlier blocked package.

## Activation-ready condition

```text
Prowadź delivery dla docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249-goal.md według references/prototype-delivery-phase-machine.md oraz references/review-cycle-phase-contract.py. Jedyny target to docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01. Dopuść dokładnie IMPL-01 przez begin_implementation_attempt. Najpierw emituj i commituj impl-report z prospektywnym B0; po nim świeży protected verifier wykonuje po jednym full-no-cache-v2 i candidate-memoized-v2 na tym samym commitcie i staged seedzie. Zapisuje identyczność błędu/exit, parsowania, czas, retry i unavailable telemetry; nie zmienia defaultu ani nie wydaje D2/cutover. Potem świeżo zmierz OP-01. Zachowaj ten Goal, First guide, Parent cycle, medium i promoted w każdym artefakcie. Nowy ref poza targetem, decyzja, version, brak protected capability, 2 puste left(n) lub próba 6 kończą BLOCKED. Przed SUCCESS/BLOCKED zapisz, sprawdź i commituj jeden pełny ledger; tylko protected v1 attestation może zakończyć pętlę.
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md`
- Scope: none — the Goal carries the package condition; the first guide owns the target finding identity
- State: planned
- Evidence: package baseline `a3a2e86fffd7b827c68ccea680ced4a1aca1a14f`; no candidate observation in this package yet
- Next: direct phase-driver activation and the admitted initial implementation attempt
