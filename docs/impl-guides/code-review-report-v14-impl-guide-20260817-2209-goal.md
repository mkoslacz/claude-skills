# Goal — the toolkit is safe to run inside a hostile repository and its own gate cannot hang

**Toolkit version:** 8.2.0
**Generated:** 2026-08-17 22:09:28
**Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
**First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
**Severity floor:** medium
**Start profile:** default
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/code-review-report-v14.md`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`

## Goal

The toolkit's mandated gate can be run inside a repository whose owner is hostile without executing
that repository's chosen program or being lied to by it; the toolkit's own published quality gate
cannot wait forever without saying so; and the two rules this repository keeps re-breaking — a claim
in the binding instruction file, and a lineage cell in an implementation report — are each policed by
a guard that fails closed when its own subject set shrinks.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD —
per-card DoD is verified by impl-verify; these verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A repository the toolkit audits cannot get a program executed during a guard run through any of the five measured mechanisms: a config-declared `filter.<d>.clean`, a default `.git/hooks/post-index-change`, a `core.hooksPath` hook, a promisor repository's `core.sshCommand`, and a submodule-owned `filter.<d>.clean`. | Build each disposable repository with a marker program, run `python3 references/finding_guard.py check --root <repo> --base HEAD`, and confirm the marker file was never created. Each fixture must dirty the index (`sleep 1; touch`, or a content change) or the probe is inert. |
| BC-2 | A repository cannot make the guard report a falsehood. A constant-output clean filter on `docs/audits/*` no longer lets a rewritten committed report read as `ok` / exit 0; a guarded path carrying a `filter` attribute produces a refusal naming the driver and the path, never a bare immutability error and never a silent pass. | Drive both fixtures through the guard and read the exit code and message. Measured at emission: the rewritten report yields `finding guard: ok`, exit 0. |
| BC-3 | The documented `npm run test` cannot wait without bound. Its nested coverage command carries a bound the runtime actually enforces, exceeding it produces a failure naming the budget and the group kill, and no grandchild process survives the bound. | From `design-prototype/tools` with Node 22 first on `PATH`, run the card's own bound test (sub-second budget, cheap sleeping command) and confirm the named failure plus `process.kill(grandchild, 0)` throwing `ESRCH`. Then `timeout 900 npm run test` returns rc=0 with `# fail 0`. |
| BC-4 | An operator reading the published quality-gate block learns, before running it, that `npm run test` spawns a nested full-suite coverage run on Node 22, that other majors skip it, and what its bound is — and learns the same thing from all three copies. | `read_gate_blocks(ROOT)` returns exactly one distinct value, and that value contains the disclosure line. `python3 -m unittest tests.test_version_consistency` green. |
| BC-5 | Neither recurring rule can drift silently again. The binding instruction file's estimator claims are checked against a subject set **derived from production and floored**, and every tracked implementation report's `Previous verification-chain head` is checked against a subject set **derived from the tracked corpus and floored**. Adding a ninth estimator shape, or a non-conformant implementation report, fails closed with a named message. | Run each guard's own non-vacuity companion and mutation probe; confirm both redden. Confirm neither guard ships an exception dict, and that each module comment states the absence is deliberate. |
| BC-6 | The estimator's stated invariant — never smaller than what lands on disk — holds on the `ident` branch against a real checkout, per path rather than in aggregate. | Check out a keyword-dense `ident` blob in a disposable repository and confirm `_ident_worst_case(blob_size) >= on-disk size`, and the same for the `ident`+`crlf` composition. Measured at emission: 36,800 against 47,000 on disk. |
| BC-7 | Both documented quality-gate blocks pass whole on the integrated tree — the Python block and the Node block — with Node 22 selected and every new file staged. | Run both blocks verbatim from `CLAUDE.md` at the integration wave. A card's own language block passing is not evidence for this criterion. |

## Loop playbook (what each turn does)

1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Outcome after clean, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and print its complete snapshot. Every `/impl-guide` IV, EFF, or full re-plan
   copies this Goal doc, First guide, Parent cycle, severity floor, and Start profile onto the new
   guide. Start profile is `default`, so no `--runtime-profile` suffix is ever added.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is first
   recorded in `O(n)` and replanned through its exact IV guide before another implementation attempt.
   Clean verification may enter outcome only with empty target OP/IV/EFF, complete global checks,
   and the supplied closing chain head.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   The three roots are measured **in the order recorded above**, each against that same head, then
   effect branches drain in order. An emitted EFF replaces only its branch; achieved emits nothing.
6. Run **Business-verify** for every BC and print the pass/fail table before success.
7. This is a `delivery` pipeline: no opening review and no closing `/redo-code-review`. Construct the
   oracle with `requires_closing_reaudit=False`.

## Surface every turn (so the evaluator can judge)

- The complete mandatory phase snapshot from `references/prototype-delivery-phase-machine.md`,
  including all pointers, pending implementation admission, queues, global sets, target subset, and
  entering-ref accounting.
- The stable Goal doc, First guide, Parent cycle, severity floor, and Start profile copied by the
  current guide and newest implementation/verification evidence.
- BC pass/fail table.
- Test count (must not drop vs previous iteration). Baseline at emission: **Python 921**,
  **Node 305** (301 pass / 4 skipped on Node 22).

## Guardrails

- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The fifth may
  reach its cumulative-clean outcome; a sixth `begin_implementation_attempt` is `BLOCKED` before
  agents or an implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`. **Both**
  language blocks are the gate; one language's block alone is an incomplete gate.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations. Widening the
  `subprocess`-bound AST guard for `IMPL-04` is a widening, not a weakening — an exemption by line
  number would be a weakening and is forbidden.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.
- **`docs/audits/code-review-report-v14.md#CR-06` is deliberately outside this package.** It stays
  open; it is not a stall, not a failure, and adopting it mid-loop is a scope change.
- Node 22 is mandatory for both suites; every Node suite invocation is wrapped in `timeout 900`.

## Iteration ledger (printed each turn; immutable handover artifact on stop)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
