# DIX: returning to the admitted dispatch path after hand-launched waves

State read on 2026-09-28 at 23:02, read-only: package `7dbaa54` (plan, guide, Goal), branch
`wip/20260826-1303-treemap-delivery` paused by the operator after wave 3 at `36932b2`. Waves 1–3
(Agents 1–11, `IMPL-01`..`IMPL-36`) are integrated in 44 commits since the package, launched by hand
after `wave_driver.py prepare` and `round_evidence.py declare` refused, so none of them was admitted
or reserved. Waves 4–5 (Agents 12–14, `IMPL-37`..`IMPL-45`) and the integration wave 6
(`IMPL-46`..`IMPL-48`, the orchestrating session) have not started. There is no live ledger and no
implementation or verification report; implementation attempt 1 of 8 is open.

This applies once the operator has pinned a toolkit that contains `round_close.py ledger-init`,
`wave_driver.py prepare --operator-pair` and zero-padded card ids in `prepare` (branch
`repair/cycle-bootstrap-gates-routing`), at a point where no writer runs.

## Never

- Revert, squash or re-implement integrated work, or reset any cost.
- Add rows to `## Internal dispatch cost` for launches that already happened: each row is a
  reservation made before its launch. No backdated admission, receipt or brief.
- Render a brief by hand or launch around a refusal.

## Re-implementing is not confirming

- **Re-implementing** recreates a card's change from an older base. It never applies to
  `IMPL-01`..`IMPL-36`: their code is already in `36932b2`.
- **Admitted confirmation** launches the card's generated brief through `prepare` from the
  integrated head. The writer reads the card's Definition of Done against the tree, completes only
  what is missing and otherwise changes nothing. A zero-byte writer still gets a capture, and
  `collect` admits it. Confirmation is new, reserved cost that produces the receipts the hand
  launches never had; it never relabels the spent launches.

## Steps

1. **Open the live ledger.** `python3 <toolkit>/tools/round_close.py ledger-init --root .
   --facts <package facts>` stages the ledger, stage table and O(0) snapshot. Stop and ask on any
   refusal; never edit the facts to fit.
2. **Record the spent, unadmitted launches** in a `## Deviations` section of that ledger, below
   the `| Iter |` table: waves, agents, commit range `7dbaa54..36932b2`, the operator's Opus/max
   directive, native cost where measured, and "launched without admission or reservation after
   the refusal". Re-run `round_close.py package-preflight --root . --facts <package facts>
   --ledger … --stages …`, then commit the three files through `lifecycle_gate_dispatch.py
   --execute --then-commit`.
3. **Operator decision, before any launch:**
   - **A (recommended):** an admitted confirmation of waves 1–3 (11 agents, in plan order),
     then waves 4–5 as planned, then the integration wave. One attempt; the verification covers
     all 48 cards.
   - **B:** only waves 4–5 and the integration wave now. The implementation report attempts
     `IMPL-37`..`IMPL-48`; `IMPL-01`..`IMPL-36` stay recorded under Deviations and open, and the
     next delivery round (2 of 8) confirms them through a repair dispatch. It costs less now,
     spends a delivery round, and defers their verification.
   - The plan's directive, Opus/max for every agent, travels to `wave_driver.py prepare` as
     `--operator-pair claude-opus-5-5:max=<the directive>` (a cardless helper's `rung` spells the
     same directive `--operator-pair claude-opus-5-5:max --reason <the directive>`). The pair
     covers every tier it does not place below, and `tier_honouring` reads the declared
     directive instead of flagging the tiers it collapses. Without it `prepare` resolves the
     table's pairs (`high` → Opus 5.5 `max`, `standard` → Sonnet 5 `xhigh`). Keeping or
     dropping the directive is the operator's call, recorded either way.
4. **Each wave, in plan order, right before its launch:**
   `wave_driver.py prepare <guide> <N> <current full head> --execution-budget <request>
   --operator-pair …`, where the request is `{"record": <ledger>, "feedback": "initial", "kind":
   "planned", "cycle": 0, "dispatch": "attempt1-wave<N>"}`. Then launch the generated
   `launch.workflow.js` through the Workflow tool, `round_evidence.py collect`, and integrate.
5. **Integration wave 6:** reserve it with `inner_redispatch.py --root . --guide <guide> --wave 6
   --agent integration --request <request> --reserve`, where the request is the step 4 shape with
   `"kind": "integration"`, the cycle still in use (0) and a new dispatch id
   (`attempt1-integration`). Then run the integration-owned full
   gate once with `round_evidence.py gate-run`, and write the implementation report, whose
   Deviations name the hand-launched waves, their commit range and their spent cost. Stage it and
   commit it through the dispatcher.
6. **Independent verification:** a fresh session runs `/impl-verify <guide> <implementation
   report>`, launched with an explicit model and effort once `protected_runtime_record.py
   --preflight` reads `ready`. Its readiness compares collected receipts with the attempted
   cards: under A every attempted card has one, and under B only `IMPL-37`..`IMPL-48` are
   attempted.

The round bound, the Goal package and the earlier refusals are unchanged by either option.

## Rehearsed on a frozen clone of `36932b2`

With the repair branch's toolkit, never against the live checkout:

- `ledger-init` admitted delivery round 1 of 8 with O(0) = 50 open refs.
- `package-preflight` passed with the Deviations section.
- The dispatcher committed the three files through Markdown readers only (the snapshot read as
  retained evidence), selecting no Python integration.
- `prepare` for waves 1, 2, 3, 4 and 5 each rendered generated briefs, declared (exit 0) and
  reserved one `attempt1-wave<N>` row at `claude-opus-5-5`/`max`, with the directive recorded as
  the resolution reason. Wave 1 refused before the zero-padded card fix (`WAVE_DRIVER_CARDS` on
  `IMPL-01`..`IMPL-06`).
- The integration checkpoint reserved one `kind: integration` row.
- Preparing an already reserved dispatch refused (`dispatch already reserved`).

Launch, `collect` over real writer records, `gate-run`, the report and the verification need real
agents and were not run here. `collect` and verifier readiness with zero-padded card ids are covered
by deterministic fixture tests in the toolkit (`tests/test_round_evidence.py`,
`tests/test_report_preflight.py`); those tests are not a DIX execution.
