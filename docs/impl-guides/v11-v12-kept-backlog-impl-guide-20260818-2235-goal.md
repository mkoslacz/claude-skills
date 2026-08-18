# Goal — the kept v11/v12 backlog is delivered, and nothing in it was closed on a claim

**Toolkit version:** 9.0.0
**Generated:** 2026-08-18 22:35:00
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
**Severity floor:** medium
**Start profile:** default
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/code-review-report-v11.md`, `docs/audits/code-review-report-v12.md`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md`, `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`

## Goal

The part of the v11/v12 backlog that the operator judged worth money — capability, maintainability,
economy, performance — is delivered and independently verified, and the part that is not is closed by
decision rather than left to rot. The lifecycle guard stops accepting three shapes of artifact that
lie to it. The prototype pipeline stops spawning children it cannot bound and stops leaking staging
directories that hold client assets. The setup tooling stops reporting a clean sweep that matched
nothing.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD —
per-card DoD is verified by impl-verify; these verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The lifecycle guard refuses three artifact shapes it currently accepts silently: a guide that verifies a card it mints itself, a card credited with a finding it names only in prose, and a case-variant finding ID that creates no identity. Each refusal names the artifact and the offending row. | Drive the three fixture roots in IMPL-01, IMPL-02 and IMPL-03's readings. Measured at emission: `open findings: 0 / 1` with exit 0 for the self-verifying guide; the disclaiming card credited with `#IMPL-01`; and `cr-07 named anywhere: False`. All three must invert. |
| BC-2 | The standing-approval allowlist is guarded by a **derived** rule, not by six spellings. Every command in `references/baseline-allowlist.md`'s `## NOT included` section is rejected, and every entry live in `.claude/settings.json` and in the template is still admitted. | Run IMPL-05's reading and the documented-versus-guarded sweep. Measured at emission: 7 of 7 hostile spellings admitted, and 7 documented-destructive commands unguarded. Both must reach 0 with zero false positives across all 118 live entries. |
| BC-3 | No converter or coverage child the prototype pipeline spawns can run unbounded, and none leaks a staging directory holding prototype assets. `generate-fig`'s three children, `dump-frames`, `dump-dom`, `run-node-coverage` and the use-case capture each carry a bound the runtime enforces. | Run each card's reading. Measured at emission: `generate-fig` `run()` carries `stdio` alone and the file mentions `timeout` zero times; `run-node-coverage` passes `cwd` alone; `dump-frames` kills a bare pid with `SIGKILL` and no `detached`; the happy path leaves a `figout-*` directory behind. |
| BC-4 | `brain-memory`'s doctor cannot report a clean session sweep that matched nothing, and its managed-marker version has one definition point that `uninstall.sh` shares. | Run IMPL-13 and IMPL-15's readings. Measured at emission: three contract-conforming notes present and `OK sesje: sprawdzono 0 wpisów`; `uninstall.sh` pinned to `v[12]` while the template emits `v3`, with the setup-contract test never reading `uninstall.sh`. |
| BC-5 | A rule the toolkit documents is honoured by the code that reads it. The pipe escape both delivery skills promise either works or is withdrawn from both, and a probe row's reddened-set cell must name a test rather than any backticked span. | Run IMPL-36 and IMPL-37's readings. Measured at emission: a four-column row parses as five cells with `Read how` truncated; a cell naming only a refusal code is accepted. |
| BC-6 | Nothing in this round is closed on a claim. Every card's outcome is recorded by an independent verification that re-ran the reading itself, and every reading in this guide is executable as written and anchored on a symbol, a derived count or a behaviour — never on an absolute line range. | The verification report's own evidence cells must contain measured values, not restatements of the implementation report. The verifier re-runs all 39 readings. |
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
   The four roots are measured **in the order recorded above**, each against that same head, then
   effect branches drain in order. An emitted EFF replaces only its branch; achieved emits nothing.
6. Run **Business-verify** for every BC and print the pass/fail table before success.
7. This is a `delivery` pipeline: no opening review and no closing `/redo-code-review`. Construct the
   oracle with `requires_closing_reaudit=False`.

## Condition

Run until every card on `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md` reaches
an independently verified outcome or an operator-confirmed decision row, every BC above passes its
own verification, and no ref rooted in the four source reports listed above remains open at or above
`medium`. Stop earlier on any of: `K = 2` consecutive open-set observations with an empty `left(n)`;
an attempt to begin delivery round 6; or an operator gate. Every stop writes a report.
