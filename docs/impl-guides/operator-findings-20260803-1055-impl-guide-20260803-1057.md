# Implementation Guide — always-on open count and model×effort calibration

**Source report:** `docs/audits/operator-findings-20260803-1055.md`
**Generated:** 2026-08-03 10:57
**Severity filter:** low (all findings become cards)
**Toolkit version:** 5.4.1

Two findings, three cards, one workstream (the contract-test module couples them).

### IMPL-1: `check` reports the open count on success

**Source:** `docs/audits/operator-findings-20260803-1055.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — guard and skills
**Reasoning tier:** standard

#### Context
`check` is the one command every lifecycle step runs unconditionally, but its success line reports
only totals. Open-work visibility should not depend on a human remembering `open` or wrap-up.

#### What to do
1. In `references/finding_guard.py` `main()`, extend the success line of `check` to include the
   derived open count: `finding guard: ok (N findings, M cards, K open)`. Reuse
   `open_findings(analysis)` — the analysis is already built; no second parse. `open`'s own output
   stays unchanged.
2. Regression test in `tests/test_finding_guard.py`: a fixture with one closed and one open finding
   asserts the success line carries `1 open`; the zero-open case says `0 open`. Revert-check.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `check` success output includes the open count derived from the same analysis
- [ ] Tests pin the format for open>0 and open==0; revert of the output change reddens them
- [ ] Full Python gates pass; live repo prints `… 45 open` (current state)

#### Edge cases
- Errors path unchanged — the count appears only on the success line.
- No-HEAD warning path still prints the success line with the count.

#### Test scenarios
- **Unit:** the two fixtures above. **Integration:** live `check --base HEAD` output inspected.

#### Dependencies
- Blocked by: none · Blocks: nothing

### IMPL-2: Calibration table and `economy` tier in the runtime adapter

**Source:** `docs/audits/operator-findings-20260803-1055.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — guard and skills
**Reasoning tier:** standard

#### Context
The adapter maps `high | standard` with no calibration of concrete model×effort combinations per
runtime family. The research evidence and the exact recommended combos are in the source report —
read its "Research evidence" section; do not re-research.

#### What to do
1. In `references/runtime-execution.md`, extend the tier vocabulary to
   `high | standard | economy` and define `economy`: well-specified, tightly scoped work (exact
   DoD, ≤3 files, revert-checkable tests) whose guide quality and independent verification carry
   the quality burden; never for planning or verification cards.
2. Add a new section `## Advisory calibration (measured 2026-08-03)` with a table mapping tier →
   recommended model×effort per runtime family, exactly per the source report: Claude family —
   `high`: Fable 5 xhigh/high or Opus 5 xhigh; `standard`: Sonnet 5 xhigh or Opus 5 medium;
   `economy`: Haiku 4.5 (no `effort` parameter — do not send one; it errors) or Sonnet 5 low.
   GPT-5.6 family — `high`: Sol xhigh/max; `standard`: Sol high or Luna xhigh; `economy`: Luna
   xhigh/medium; note Terra is skipped because Luna/Sol dominate it on the Pareto frontier, and
   note Luna-xhigh-vs-Opus-4.8 coding evidence in one line. Include the pricing per MTok in the
   table for cost reasoning.
3. State the staleness contract in the same section: the runtime's enumerated values always win;
   the table is dated advisory calibration; an unknown or unavailable combo degrades to the
   strongest available option and the degradation is recorded in the implementation report (the
   existing rule); revisit the table when either vendor ships a new family.
4. Keep the "nothing here names a vendor model" line in the file's intro accurate by rewording it:
   the *mapping rules* stay name-free; the dated advisory table is the one deliberate exception
   and says so.

#### Scope
- Files: `references/runtime-execution.md`

#### Definition of Done
- [ ] Tier vocabulary is `high | standard | economy` with the economy boundary stated
- [ ] Calibration table present with date, both families, efforts, prices, Terra-skip rationale,
      and the Haiku-has-no-effort warning
- [ ] Staleness contract stated; degradation rule unchanged
- [ ] Payload budget and behaviour-family ceilings still pass (adapter is on-demand for start-impl)

#### Edge cases
- A runtime exposing neither family (unknown vendor): the generic rule (strongest available,
  record) already covers it — say so under the table.

#### Test scenarios
- Covered by IMPL-3's contract tests.

#### Dependencies
- Blocked by: none · Blocks: IMPL-3

### IMPL-3: Wire the tier into the delivery skills and pin with tests

**Source:** `docs/audits/operator-findings-20260803-1055.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — guard and skills
**Reasoning tier:** standard

#### Context
Cards are authored by `impl-guide`, executed by `start-impl`, verified by `impl-verify`; all three
must speak the extended vocabulary or the new tier is dead text.

#### What to do
1. `impl-guide/SKILL.md`: in the reasoning-tier section, add `economy` with its assignment rule
   (assign only when the card is well-specified mechanical work per the adapter's definition;
   when uncertain keep `standard`; planning/verification-related cards never below `standard`).
   Update the card-format line `**Reasoning tier:** {high OR standard}` to include economy.
2. `start-impl/SKILL.md`: where tiers resolve via the adapter, mention that after enumerating the
   runtime's accepted values the executor consults the adapter's advisory calibration table for
   the concrete model×effort pick, records the resolved combo per workstream in the
   implementation report (existing reporting field), and never sends `effort` to a model that
   rejects it.
3. `impl-verify/SKILL.md`: one sentence — verification runs at a tier ≥ the tier the card was
   implemented at, never `economy`.
4. `tests/test_lightweight_contract.py`: pin the wiring — runtime-execution.md contains the
   `economy` tier and the `## Advisory calibration` section with both family names and the
   Haiku no-effort warning; impl-guide names all three tiers; impl-verify carries the ≥-tier rule.
   Removal-check each.

#### Scope
- Files: `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
  `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] All three skills speak the three-tier vocabulary consistently with the adapter
- [ ] Contract tests pin adapter table + skill wiring; each reddens when its wiring is removed
- [ ] Payload budget and per-family invocation ceilings pass (delivery family has 5.4 kB headroom;
      if the additions crack the ceiling, trim wording — do not raise the ceiling)

#### Edge cases
- The behaviour-tier context-budget test recomputes from the tree; if `measured_max` shifts above
  the recorded ceiling, STOP and report rather than editing `context-budget.json` (that file's
  update rule requires a written reason — leave it to the orchestrator).

#### Test scenarios
- **Unit:** contract tests above. **Integration:** full gates.

#### Dependencies
- Blocked by: IMPL-2 · Blocks: nothing

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.

### Round 1
- **Agent 1 — Workstream A: guard and skills** — IMPL-1, IMPL-2, IMPL-3 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/runtime-execution.md`,
  `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
  `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard

### Round 2 (sequential) — Integration
- Full gates, lossless check, commit, version bump.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 1 | IMPL-1..IMPL-3 | M | standard | none |
| 2     | 1 sequential | integration | S | standard | Round 1 |

## Handoff
- Source: `docs/audits/operator-findings-20260803-1055.md`
- Scope: `docs/audits/operator-findings-20260803-1055.md#{OP-01,OP-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057.md`
