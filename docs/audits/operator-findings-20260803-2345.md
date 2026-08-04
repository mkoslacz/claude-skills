# Operator findings — probe execution is re-invented every round

## Review moment
- **Date:** 2026-08-03 23:45
- **Branch:** `main`
- **Commit:** `d68dbf6` — docs: operator findings on tier resolution, and two guides over every open ref [OP-01..OP-04]
- **Source:** operator conversation, 2026-08-03, raised mid dual-guide implementation round (Guide A
  IMPL-1..8, Guide B IMPL-1..2, uncommitted at review time)
- **Reviewer:** operator (Mateusz), recorded by Claude
- **Toolkit version:** 5.8.0

## Context

The operator, watching the integrator execute this round's probe ledger by hand, asked:

> *czy w ogóle te proby nie powinny być jakoś sformalizowane w skilach, skoro przy każdym wywołaniu
> od nowa jest projektowany sterownik?*

— the probes should be formalized in the skills, because a driver is being designed from scratch on
every invocation. The observation is correct and the round it was raised in supplies its own
evidence, measured below rather than asserted.

The repository's regression-guard discipline (`CLAUDE.md`'s "Derive a regression guard from the
invariant" gotcha) already treats the revert probe as the load-bearing check that proves a guard —
or, as of this round, a probe itself — can fail. What it has never had is a declared format for a
probe, a runner that checks a probe's payload against the artifact before trusting its result, or a
named home to record that result. Every round re-derives all three from scratch, by hand, and this
round measures what that costs.

## Findings

| ID | Type | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| OP-01 | Unformalized procedure | ⚠️ med. | `references/review-lifecycle.md:135-139`; `impl-verify/SKILL.md`; `start-impl/SKILL.md`; `CLAUDE.md:277,300` (uncommitted) | **No skill or reference defines a probe format or a runner.** `grep -rln 'probesSpecified\|probe spec\|revert probe' --include=SKILL.md . references/` returns nothing (exit 1) — the phrase exists in no skill template. `grep -c probe impl-verify/SKILL.md start-impl/SKILL.md` returns `0` and `0`: neither implementation nor verification template has a field for a probe. The only place "revert probe" is named at all is `references/review-lifecycle.md:135-139`, and that passage defines it purely as the admissible *form* of an expected effect (observable / read-how / value-at-emission) — not a spec schema, not a runner, not a recorded-result home. `CLAUDE.md` mandates the discipline and assigns execution to "whoever integrates the round" (lines 277, 300 in the current working copy), but that is repository gotcha prose, not a field a card or guide can cite. **This round's own cost, measured:** 18 probes were executed; per the integrator's ledger, "18 executed, 17 MATCH, 1 MISMATCH, 2 not executable as specified." The two unexecutable specs failed for reasons intrinsic to hand-authored payloads — one carried a trailing prose paragraph inside its payload, one described code the author had since revised — and four further probes were initially reported unexecutable by the integrator's own hand-written driver because its instruction-line regex was case-sensitive, executing fine once the driver itself was patched. That is six of eighteen probes (a third) whose outcome turned on the ad-hoc driver rather than on the invariant under test. **A vacuous probe shipped and execution did not catch it:** `PROBE-7A`'s "new" wrapping was byte-identical to the wrapping the bullet already carried at HEAD, so it was green before the fix and green after it, exercising neither rule — caught only by the adversarial audit, not by execution. `CLAUDE.md`'s own text (line ~296, uncommitted) already names this the fifth instance of the repository's vacuous-guard pattern and the first inside a probe rather than a guard; the existing counter-measure, the revert probe, cannot catch a probe that is itself vacuous, because nothing validates the probe's payload against the artifact before it runs. **Also ad hoc: the recording heading.** `## Integrator probe execution` is used as a literal heading in three committed reports (`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md:353`, `…-1449-verify-report-20260803-2104.md:314`, `…-1441-verify-report-20260803-2106.md:445`) and appears in no `SKILL.md` or `references/` file (`grep -rn '## Integrator probe execution' --include=SKILL.md . references/` returns nothing). A fourth report already flagged this as an edge case and deliberately left it alone: `…-2140.md:337` reads "an ad-hoc `## Integrator probe execution` heading that appears in no skill template. Note it; do not fix it in this card." | Name the shape without designing the mechanism: (1) a declared probe **spec** — a byte-exact payload plus its predicted set-difference — with a stated home; `references/review-lifecycle.md` already owns the sibling `## Expected effects` rubric (observable / read-how / value), so a probe spec is a natural extension of that same file rather than a third home. (2) A **runner** that validates a probe's payload against the current artifact *before* measuring — reject a stale or malformed payload the way `finding_guard.py` rejects a malformed lifecycle row, rather than reporting "not executable" only after a human tries it by hand; this is what would have caught the case-sensitive-regex misses and the two malformed payloads without a human noticing after the fact. (3) A **recorded home** for the result that isn't invented per round — the lifecycle already has a per-card outcome-plus-evidence row shape (`## Card results`, `## Card verification`); a probe result is the same shape one level down, not a new ad hoc heading. Leave the exact schema, the runner's implementation, and which file(s) change to a guide. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260803-2345.md#OP-01` | whether any `SKILL.md` or shared reference declares a probe spec format or a probe runner | `grep -rln 'probesSpecified\|probe spec\|revert probe' --include=SKILL.md . references/` | no match, exit code 1 — the phrase exists nowhere in a skill template; the only related text is the revert-probe rubric at `references/review-lifecycle.md:135-139`, which defines an expected-effect *form*, not a probe spec, a runner, or a recorded-result home |

## Boundary

Binding on any guide built from this report:

- **No new closure mechanism.** `verified` and a confirmed `rejected` remain the only two closures
  (`references/review-lifecycle.md:25-26`). A probe result is evidence inside an implementation or
  verification report's existing `Evidence` cell, never a new `Handoff` `State` value.
- **No persisted probe-result store.** A runner may validate a payload against the live artifact at
  the moment it runs; it must not become a registry, event log, or generated manifest recording probe
  history across rounds — the same constraint `CLAUDE.md`'s "Structure" section already places on the
  rest of the toolkit.
- **Does not replace the revert probe.** The concept is sound and stays; the gap is that its driver
  and recording home are re-derived by hand every round, not that revert-probing itself is wrong.
- **Not `outcome-review`'s scope.** `outcome-review` measures whether an already-closed finding's
  expected effect landed against the current artifact. This finding is about the machinery that
  executes a probe *during* a round, upstream of any closure — a different skill's job.
- **Does not mandate a probe on every card.** Scope stays what it is today — a probe is warranted
  where a card's DoD is existence-shaped (the revert-probe case), not a floor added to every card.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `measured at d68dbf6: grep -rln 'probesSpecified|probe spec|revert probe' --include=SKILL.md . references/ -> no match (exit 1); grep -c probe impl-verify/SKILL.md start-impl/SKILL.md -> 0, 0; grep -rn '## Integrator probe execution' docs/impl-guides/*.md -> 3 heading hits (…-2053.md:353, …-2104.md:314, …-2106.md:445) plus …-2140.md:337 naming it an unfixed edge case; this round's own ledger (scratchpad/integrator-measurements.md): 18 executed, 17 MATCH, 1 MISMATCH, 2 not executable as specified, plus 4 more initially unexecutable on a case-sensitive driver regex, and PROBE-7A vacuous (caught by audit, not execution)`
- Next: `/impl-guide docs/audits/operator-findings-20260803-2345.md`
