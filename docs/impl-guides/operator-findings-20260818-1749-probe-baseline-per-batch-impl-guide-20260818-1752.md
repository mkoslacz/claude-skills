# Implementation Guide — reuse a probe batch's baseline when it is provably the same

**Toolkit version:** 9.0.0
**Source:** `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
**Generated:** 2026-08-18 17:52:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`

## Scope and triage

One card, one finding, admitted into the running cycle by **operator decision on 2026-08-18**.

This is a **scope change, recorded as one**. The cycle's target lineage was fixed at eight refs when
`docs/impl-guides/review-cycle-delivery-20260818-1443.md` was committed, and this ref entered the open
set afterwards. The previous cycle taught what happens when that is glossed over: the executable
oracle refused two operator-approved refs because `target_subset ⊆ O(n)` cannot hold for a ref that
did not exist at construction, and its returned `next_action` read *"operator must explicitly approve
a new scoped run"*. The operator approved this one explicitly and directed that it join the running
cycle rather than wait.

The mechanical consequence is stated rather than hidden: the cycle's committed plan lists eight target
refs and this is a ninth. It carries the same Goal package identity as the first guide, so the
five-value tuple stays intact, and the cycle ledger records the gate as fired and answered. The plan
itself is immutable and is **not** edited.

The finding was measured while answering a different question — whether a running probe batch had
hung. It had not; the parent was parked on a live child at 1:16 CPU. The cost is structural.

---

### IMPL-01: Reuse a batch baseline only when it is provably identical, and say when it was

**Source:** `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** H — probe batch economics
**Reasoning tier:** standard

#### Context

`_run_probe` runs a baseline before every mutation, and `measure()` calls it once per probe, so a
batch of N probes costs 2N runs of the probe command. Measured on this cycle's own wave-2 batch: six
probes, **one** distinct command, **one** distinct target, `tests.test_finding_guard` at 200 tests and
~163 s — twelve runs, about 33 minutes, where seven would answer the same question in about 19.

The per-probe baseline is deliberate. `tools/probe_runner.py:138-141` states the reason: a scoped
command is measured against its own baseline. That reason holds when probes carry **different**
commands. It stops holding when consecutive probes share one command and the tool has already
verified the tree was restored byte-identically — the very condition that makes the second baseline
provably equal to the first, and one `_run_probe` already checks.

#### What to do

Carry a batch baseline forward across consecutive probes in one spec, and re-measure the moment its
premise fails.

1. **Reuse only when both conditions hold**: the probe's command is identical to the one the carried
   baseline was measured with, **and** the preceding probe's restore was verified byte-identical.
   Either failing re-measures. Different target, different command, or an unverified restore all
   force a fresh baseline.
2. **Make the reuse visible in the result.** A probe whose baseline was inherited must say so, so a
   reader of a `## Probe results` table can tell a measured baseline from a carried one. An invisible
   optimisation in a tool whose whole job is producing trustworthy evidence is the wrong trade.
3. **`restore-failed` keeps abandoning the remainder** exactly as it does today, and a carried
   baseline is discarded at that point rather than surviving into an abandoned tail.

#### Scope

- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`
- New files: none

#### Definition of Done

- [ ] A two-probe spec sharing one command and one target performs **3** command runs, not 4, and each
      result records whether its baseline was measured or inherited.
- [ ] A two-probe spec with **different** commands still performs 4 runs, and neither result claims an
      inherited baseline.
- [ ] A batch whose first probe ends `restore-failed` abandons the remainder as today, and no carried
      baseline survives that path.
- [ ] The `uncollected` refusals still fire on both halves — `baseline-uncollected:` when the run
      before the mutation never reached the tests, `probed-uncollected:` when the mutation collapsed
      it. A carried baseline must not let a non-measurement pass as a measurement; this is the
      property CLAUDE.md records as the reason those refusals exist, and it is the one most at risk
      from this change.
- [ ] The set-difference semantics are unchanged: reddened tests are still reported against a baseline
      of the **same** command.
- [ ] `tools/*` coverage floor still passes at `--fail-under=83`.
- [ ] A revert probe is specified with its measured reddened set — and note the recursion honestly:
      this card changes the probe runner, so its own probe measures the tool under test. Run it, and
      say in the report that the tool measured itself and what that does and does not prove.
- [ ] `python3 -m unittest tests.test_probe_runner` green, and the module's test count does not drop.

#### Edge cases

- **A command that writes to its own target.** `_run_probe` opens the mutation window *before* the
  baseline for exactly that case. A carried baseline must not reintroduce the hole that window
  closes — if the command can write the target, the premise of reuse is gone.
- **The tool is measured by its own mechanism.** Say so plainly rather than presenting a self-probe as
  independent evidence.

#### Test scenarios

- **Unit:** the two-probe same-command case (3 runs), the different-command case (4 runs), the
  `restore-failed` tail, and both `uncollected` refusals under a carried baseline.
- **Integration:** `tests.test_probe_runner` whole, plus the `tools/*` coverage floor.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

One card, one workstream, one guide execution wave. It joins the running cycle's **wave 3**, whose
other agents own disjoint files (`references/review-lifecycle.md`, `references/committed-artifact-repair.md`,
`tests/test_report_content_contract.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`). No other card
in this cycle touches `tools/probe_runner.py` or `tests/test_probe_runner.py`.

### Guide execution wave 1 — `standard`
- **Agent 1 — Workstream H: probe batch economics** — IMPL-01 — files: `tools/probe_runner.py`, `tests/test_probe_runner.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Folded into the parent cycle's integration wave: both documented gate blocks whole, the byte
  cascade, and every revert probe executed by the integrator.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 1 | 1 | M | standard | default | none |
| 2     | 1 sequential | integration | S | standard | default | wave 1 |

## Handoff
- Source: `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
- Scope: `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`
- State: `planned`
- Evidence: `60d5f0b`; the per-probe baseline confirmed in `tools/probe_runner.py`'s own docstring and in `measure()`'s loop; the live wave-2 batch measured at 6 probes / 1 command / 1 target
- Next: `/start-impl docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
