# Goal — the checker reads what authors write, and the process stops paying for the same measurement twice

**Toolkit version:** 9.0.0
**Generated:** 2026-08-18 15:15:08
**Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
**Severity floor:** medium
**Start profile:** default
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md`, `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`

## Goal

A guide written the way the toolkit teaches parses the way the author meant or is refused by name; a
failing checker says which cell is wrong instead of printing two lists; a wave cannot be dispatched
against a base its worktrees do not carry; no role measures the same tree twice; and the mandated
report cells that assert something measurable are guarded as a **set**, so the twenty-eighth arrives
guarded rather than by accident.

## Business acceptance criteria

Goal-level and immutable for the whole loop. NOT per-card DoD.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A card `**Source:**` line abbreviated after the first ref either resolves to every ref the author meant, or is refused by a named error. It is never silently reduced to one. | Drive `_extract_refs` over the reported four-ref line, the grouped+continuation mix, the real soft-wrapped `Source:` shape from a committed guide, and the two-antecedent case. Every one resolves fully or names a refusal. |
| BC-2 | Teaching that form changes the meaning of **no** committed artifact. | A/B `analyze()` over the whole tracked corpus with the shipped and patched guard: findings, cards, open count and error set identical. Re-measured, never cited. |
| BC-3 | A scope failure names the cell, the ref and the card, so an author fixes it without diffing two sorted lists by eye. | Build a fixture whose Scope and card sources differ, run `check`, and read the message. |
| BC-4 | A wave cannot be dispatched against a base its worktrees do not carry: the orchestrator verifies before launching, and a clean tree whose HEAD is an ancestor recovers by fast-forward instead of wasting the dispatch. | Both halves pinned by a test that fails when either is removed — the existing test pins neither. |
| BC-5 | A wave agent runs targeted tests only; the integrator runs the block whole; **a fresh verifier still measures the whole tree**. All three are stated, and the third is pinned as an agreement between `start-impl/SKILL.md` and `impl-verify/SKILL.md`. | Read the copied executor block and both skills; run the contract tests. The prohibition is closed by inversion, never by a phrase denylist. |
| BC-6 | No role runs the documented block twice. The staged state is the measurement state, and the failure path — unstage and re-run to separate a report defect from a tree defect — is stated in both skills. | `grep -c 're-run the full test suite'` reads 0 in both; the imperative `unstage` reads non-zero in both, matched on a word boundary. |
| BC-7 | Adding a bullet to the implementation-report template that no classification covers produces a **named** failure. | Add one, run the guard, read the message, remove it. |
| BC-8 | A committed artifact that is itself defective has a stated, checkable handling — and no fourth decision verb ships without an operator decision. | Read the new reference and its test; confirm the guide records any verb proposal rather than shipping it. |
| BC-9 | Both documented gate blocks pass whole on the integrated tree with Node 22 selected and every new file staged, and the test count does not drop. | Run both blocks verbatim at integration. Baseline: Python 985, Node 310 / 306 pass / 0 fail / 4 skipped. |

## Loop playbook

1. A `delivery_round` is one `/start-impl` attempt plus its fresh independent verify. Waves, retries,
   commits and clean outcome consume none. `begin_implementation_attempt` admits the exact attempt
   before agents run.
2. Derive the legal phase with `references/review-cycle-phase-contract.py` and print the complete
   snapshot every turn. Every re-plan copies this Goal doc, First guide, Parent cycle, floor and
   Start profile; the profile is `default`, so no `--runtime-profile` suffix is ever added.
3. `implement` emits an exact implementation report; `verify` is legal only against a newer one.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is
   recorded in `O(n)` and replanned through its own guide first.
5. Outcome measures the five ordered roots against the same closing chain head, in fresh sessions.
6. Run Business-verify for BC-1..BC-9 and print the pass/fail table before success.
7. `delivery` pipeline: no opening review, no closing re-audit. `requires_closing_reaudit=False`.

## Surface every turn

The complete phase snapshot; the five-value package identity copied by the current guide and newest
evidence; the BC pass/fail table; the test count, which must not drop.

## Guardrails

- **Max delivery rounds: 8** — raised from the default 5 by operator decision, 2026-08-18.
- Stall: two consecutive ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`. **Both**
  language blocks are the gate.
- Integrity: never delete or weaken a test; the count must not drop. Widening a guard is widening;
  exempting a call by line number is weakening and is forbidden.
- **A fix that lets a fresh verifier measure less than the whole tree is a failure of this goal, not
  a saving.** BC-5 and BC-6 both guard that boundary from opposite sides.
- Ceiling raises are operator-approved where justified, and every raise records why the rewrite was
  insufficient, which family bound it re-measured live, why that number, and what it costs the other
  readers. The integrator applies the number a card justified and never invents one.
- Scope, recurrence, material-decision and operator gates are `BLOCKED`, never success.
- Node 22 is mandatory for both suites; every Node invocation is wrapped in `timeout 900`.

## Iteration ledger

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
