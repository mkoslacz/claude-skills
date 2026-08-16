# Goal — production-repo readiness for the review toolkit

**Toolkit version:** 8.1.1
**First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`
**Severity floor:** medium
**Start profile:** default
**Roots (ordered):** `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/code-review-report-v13.md`
**Entry projection:** `docs/audits/merged-review-v3.md`

## Business acceptance criteria

These are goal-level outcomes, not per-card DoD. `impl-verify` measures the cards; these decide
whether the goal was reached.

- **BC-1 — A guard run inside a repository the operator did not write executes nothing that
  repository chose.** Read: the `CR-01` repro prints `not executed`, and a test in
  `tests/test_foreign_repo_gate.py` fails when the insulation is removed.
- **BC-2 — A correctly written report cannot silently leave the lifecycle graph.** Read: a five-field
  Handoff activates its artifact for all three CommonMark bullet markers, and full-corpus `check`
  counts are unchanged by the widening.
- **BC-3 — The mandated probe route runs the toolkit's own documented probe command.** Read: a probe
  whose command is a bare `python3 -m unittest <real test>` returns `match` or `mismatch` through
  `run-probes`, never `refused / baseline-uncollected`.
- **BC-4 — No probe failure path leaves a repository permanently unable to probe.** Read: after a
  child leaves an unwritable directory, and after a stale owner's checkout is removed out of band,
  the next allocation succeeds and `audit --assert-clean` is clean.
- **BC-5 — A fired terminator can never become `success`.** Read: `finish_outcome` on a terminal
  machine raises, `declare_success` refuses whenever `terminal_reason` is set, and a direct-origin
  replan with an unrelated open target OP raises `ScopeViolation`.
- **BC-6 — Distinct concurrent owners neither refuse nor tear down each other's work.** Read: a peer
  mutating its own checkout during another owner's allocation causes neither
  `unsupported-managed-state` nor `checkout-exceeded-conservative-estimate`.
- **BC-7 — Every measured Python module carries a coverage floor, and the strict type gate opens
  every module under `references/` and `tools/`.** Read: the published block names a floor per
  module and `python3 -m mypy` reports more than 4 source files, exit 0.
- **BC-8 — The binding instruction file states no skill-payload fact its own tool contradicts.**
  Read: `grep -c '39,579 B\|29,947 B' CLAUDE.md` returns 0 and no exemption claim disagrees with
  `python3 tools/skill_payload_budget.py`.

## Loop playbook

1. `/start-impl {current guide}` — all guide execution waves inside one attempt.
2. `/impl-verify {current guide} {newer implementation report}` — fresh, independent session.
3. Dirty card → repair only that exact selection on the same guide, emit a newer implementation
   report, verify again. Each such repair is the next `delivery_round`.
4. Open target `IV-nn` → replan through its own exact IV guide before any further same-guide repair.
5. Cumulative clean → `/outcome-review {root} {closing report}` for each ordered root, in a fresh
   session. Outcome consumes no round.
6. Emitted `EFF-nn` replaces only its own branch.

## Guardrails

- **Severity floor:** `medium`. Success means no open ref of either root report sits at or above it,
  **except** `docs/audits/code-review-report-v13.md#CR-05`, which is an operator act
  (`gh auth refresh -h github.com -s user` plus a billing decision) outside every card's reach and is
  recorded as such in the cycle plan. It remains open and is reported as open.
- **Round bound:** 5 executable implementation → fresh-verification attempts, cycle-wide.
- **Stall window K:** 2 consecutive open-set observations with `left(n)` empty.
- **Operator gates:** a proposed decision row, a version bump, a scope change, a decision-needed
  card, a non-converging subject. Each stops the loop and asks.
- **The low-severity rows of both roots stay open by design.** They are below the floor; this goal
  does not chase zero.

## Activation condition

~~~text
Drive docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md to production-repo readiness under docs/impl-guides/review-cycle-delivery-20260816-2154.md. Each turn: run the next legal phase (start-impl -> fresh independent impl-verify against a newer implementation report -> exact repair on the same guide while dirty -> outcome-review per ordered root once cumulatively clean -> IV/EFF replan through its own guide), and print into the reply the phase snapshot, the exact O(n)/left(n)/entered(n) ref sets, the target subset, the current guide, the delivery_round, and the BC-1..BC-8 table with each criterion's actual reading. Roots in order: docs/audits/latest-changes-review-20260816-2146.md then docs/audits/code-review-report-v13.md. Severity floor medium; docs/audits/code-review-report-v13.md#CR-05 is an operator act outside card scope and its remaining open does not block success. Condition met when every BC-1..BC-8 reads as satisfied and no other open ref of either root sits at or above medium; OR when provably stuck — 5 delivery rounds consumed, or 2 consecutive observations with left(n) empty, or an operator gate fired — in which case print a BLOCKED summary naming the exact refs that would not move, the gate's exact question, and the complete handover, and treat that as the condition being met.
~~~
