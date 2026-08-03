# Operator findings — two tier-rule homes the v10 plan does not reach

*claude-skills v5.6.0*

Captured while resolving the orchestrator's own reasoning tier for
`/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`, immediately
before that round starts. Both rows are about **where a tier rule lives**, not about any card's
implementation, so neither reopens a verification outcome.

`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md` is committed and immutable,
so `IMPL-25`'s Scope cannot be widened in place. OP-01 exists precisely because that Scope is now
fixed and one instance of the rule it rewrites sits outside it.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | `start-impl/SKILL.md:71-72`; `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-25` (Scope) | `start-impl` is a **third home** for the `max()` rule that `docs/audits/operator-findings-20260803-1413.md#OP-01` set out to replace: step 2 of "How to launch a round" instructs the orchestrator to launch each agent "at the resolved tier (mixed cards take the highest; a card with no tier defaults to `high`)" — the silent uplift, stated as procedure, with no requirement to record which cards were uplifted. `IMPL-25` rewrites the rule in `impl-guide/SKILL.md` and `references/runtime-execution.md`; its `#### Scope` names only those two files, and in the shared-working-directory mode this round will run, file ownership is a hard boundary, so the executing agent may not touch `start-impl/SKILL.md`. The result would be a repository whose planner forbids mixed bundles, whose adapter resolves them, and whose executor still silently maxes them without recording anything. Re-measured at `e39f1f8`: the wording is present and unqualified. | Add `start-impl/SKILL.md` to Workstream N's file ownership at launch, and extend that card's work: step 2 keeps working for a knowingly-kept mixed bundle but must require the implementation report to name the uplifted cards and the round boundary the split would have cost — the same record `IMPL-25` puts in the adapter. `start-impl/SKILL.md:295` already has the `Reasoning tier applied` field to carry it. Widening one workstream's ownership at launch is the orchestrator's call and needs no new guide; what must not happen is the round finishing with two of three homes fixed. |
| OP-02 | 💡 | `impl-verify/SKILL.md:21-23`; `references/runtime-execution.md` (Step 2) | Dangling authority citation. `impl-verify` states the rule "Verification runs at a reasoning tier at least as strong as the tier the card was implemented at — never `economy`" and cites `(references/runtime-execution.md)` for it. The adapter never states it: Step 2 maps `high | standard | economy` onto runtime options and says nothing about verification tiers, and a repository-wide grep finds the rule only in `impl-verify/SKILL.md` and one CHANGELOG line recording its arrival. So the file that owns tier resolution does not carry the one tier rule that constrains a whole skill, and the citation implies an authority that is not there. Measured consequence, not hypothetical: `docs/impl-guides/…-verify-report-20260803-1357.md:13-14` justifies its own tier by quoting "the adapter's rule", paraphrased from a text the adapter does not contain — the reviewer trusted the citation rather than the file. | Put the rule where the citation points: one line in `references/runtime-execution.md` Step 2 stating that a verification card resolves at least as strong as the tier of the work it verifies and never at `economy`, next to the existing "never use `economy` for planning or verification cards" bullet it belongs beside. Leave `impl-verify`'s sentence as the citing line. Consider a pointer-hygiene check that a cited file actually contains the rule attributed to it — but only if a second instance is measured; one dangling attribution is not yet a class. |

## Boundary

OP-01 is a planning-coverage gap created by the immutability rule, not a defect in the guide's
reasoning — the guide's own Execution plan applies the tier-first rule correctly. OP-02 is a
documentation-authority gap; the rule itself is stated, followed, and was satisfied in the last
verification, so nothing about past outcomes changes.

Neither finding argues for new machinery. OP-01 is one ownership line at launch plus a sentence in
an existing card's work; OP-02 is one sentence in the adapter.

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02`
- State: `reviewed`
- Evidence: `measured at e39f1f8: start-impl/SKILL.md:71-72 carries the max() wording unqualified; IMPL-25 Scope names only impl-guide/SKILL.md and references/runtime-execution.md; repo-wide grep finds the verification-tier rule only in impl-verify/SKILL.md:21-23 and CHANGELOG.md:107, never in references/runtime-execution.md`
- Next: `hand OP-01 to the orchestrator as a Workstream N ownership widening at /start-impl; plan OP-02 with the next guide`
