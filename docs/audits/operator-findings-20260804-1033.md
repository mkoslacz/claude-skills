# Operator findings — the tier row the adopted habit produced, and the rule nobody can falsify

*claude-skills v5.10.0*

The 5.10.0 round added an `Integration` row to its implementation report's `Reasoning tier applied`
field, adopting the habit the operator kept when rejecting `…-0030.md#IV-04` rather than carding it.
The row is defective. Two findings come out of examining why, and neither is the row itself: the row
is in a committed, immutable artifact, and a finding whose only remedy is "a future report should be
better" is the class `outcome-review/SKILL.md` documents as a defect of the finding — the exact
ground on which `IV-04` was rejected. What is actionable is the rule hole that produced it and the
absence of anything that could have caught it.

## What was measured

The row, at `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-impl-report-20260804-1017.md:14`:

> **Integration** (the orchestrating session: probe execution, the gate block, the decision row,
> `AGENTS.md`, the advisory fix, every commit) — **the model this session runs on**, at the live
> effort the operator stated when asked: **`ultracode`**.

`references/runtime-execution.md:238` requires the tier "resolved to a **named model and a named
effort**", and `start-impl/SKILL.md:320` repeats it as "both named", naming the orchestrating-session
case explicitly. "The model this session runs on" is a description of a lookup, not a name.

An adversarial pass was run against both halves of the initial diagnosis, instructed to refute. It
**defeated one of them**, and this report records the narrower claim rather than the original:

- *"The row records `ultracode` in a coordinate whose scale does not contain it."* — **refuted.** The
  row says, in its own text, "Recorded as stated and **not mapped onto a calibration-table effort**".
  It never asserts `ultracode` is an effort value; it reports an operator answer verbatim, which is
  what `references/runtime-execution.md:78-79` instructs. The objection attacked a claim the artifact
  disclaims making.
- *"The model half is not named."* — **survives.** `:82-84`'s "a coordinate the chosen call cannot
  carry stays missing and is recorded" is scoped to a coordinate the launch call's parameter set
  cannot express. The orchestrating session's own model is not such a coordinate; it was simply not
  written down. *Cannot carry* and *did not name* are different failures.
- *"No harm, since nothing inherited the value."* — **survives in part.** `Workflow` carried a
  per-agent `effort` on all nine cards, so no card's resolution depended on this row. Unlike the
  2026-08-03 `settings.json` misread, which caused four cards to run on a substituted model, this
  corrupts no execution. It is a reporting defect, and is recorded as one.

A sweep of all 17 committed implementation and verification reports carrying the field: 8 predate the
rule (it landed in `cc3ca4d`, 2026-08-03 16:31) and are outside the class on the same presence-gating
convention `CLAUDE.md` records for `## Expected effects`; of the 9 that postdate it, **8 are
compliant and 1 is not** — this one. Three of the compliant eight make the identical rhetorical move
("the orchestrating session's own effort is a live value the operator stated") and all three land on
`Opus 5` / effort `max`: a named model and an on-scale value. So this is a **one-off, not a class**.

## Findings

| ID | Severity | Finding | Evidence | Recommendation |
|----|----------|---------|----------|----------------|
| OP-01 | ⚠️ med. | `references/runtime-execution.md` tells the orchestrator to **ask the operator** for the live effort when it cannot be observed, and never says what to do when the answer is not a value the chosen launch call's effort parameter accepts. Told to ask, the orchestrator asked, received a session-mode name, and had no branch for that case — so it wrote the raw answer into the effort half and left the model half as a description. The missing branch is the proximate cause of the defective row. | `references/runtime-execution.md:78-79` ("ask the operator") and `:102` ("resolve it at run time or ask") carry no off-scale case; `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` → `0`. Consequence measured at `…-1017.md:14`. | Extend the ask branch: an operator answer that is not a value the chosen call's effort parameter accepts is **not a resolution**. Record it verbatim, name it explicitly as off-scale, and resolve the effort half to the strongest available option with the degradation stated — the treatment an unmapped tier already gets. Never fold an off-scale answer into the model half to make the row look resolved. Add **nothing** to any effort vocabulary: `references/runtime-execution.md:51` deliberately carries no list of accepted values, because a stale list silently downgrades work, and a session mode is not a point on the effort scale. The rule belongs in `references/runtime-execution.md`, which only the **delivery** family reaches (4,359 B headroom); putting it in `references/review-lifecycle.md` would eat the `review` family's remaining 316 B for no semantic gain. |
| OP-02 | ⚠️ med. | The "resolved to a **named model and a named effort**" rule is stated in three places and enforced in none. Every existing assertion checks that the *prose* survives in `references/runtime-execution.md` or that the *label* matches across the two templates; not one opens a report under `docs/impl-guides/` and reads what a tier row actually says. A report can therefore satisfy every test in the suite while naming no model at all — which is exactly what happened, at 280/280 green. | `grep -rn "Reasoning tier applied" tests/*.py` → no match. `test_the_reasoning_tier_applied_label_matches_across_both_templates` compares a label extracted from the two SKILL.md templates and opens no report. `references/finding_guard.py` mentions neither "Reasoning tier" nor "named model". The defective row was caught by hand, not by a gate. | Guard the rule against report *content*, not against its own prose: an assertion that reads the `Reasoning tier applied` field of committed implementation and verification reports and fails when a row names a model by description rather than by name. Derive the subject set from the artifacts (`tracked_markdown_records()`), never from a literal file list — `CLAUDE.md` records five measured instances of a guard that could not fail, one of them "a sweep listing only already-clean files". Presence-gate it on the `cc3ca4d` boundary the way `## Expected effects` is gated, or the 8 pre-rule reports deadlock against the immutability guard with no legal repair. |

## Secondary observation — deliberately not minted as a finding

The guide already names its own Workstream D "**Integration**" (`…-0837.md:618`, card `IMPL-9`), and
the implementation report carries that row correctly at `:13` (`Sonnet 5` at `xhigh`, per-agent). The
defective row at `:14` is a *fifth*, self-invented row reusing the same word for the orchestrating
session's own uncarded labour. A reader scanning the field sees "Integration" twice meaning two
different things. This is real and worth knowing for the `/impl-verify` run about to read the file,
but its only remedy is naming discipline in a future report — the same unactionable shape as `IV-04`.
It is recorded here as prose rather than given an ID, so it neither disappears nor creates an
obligation the operator has to reject in a decision row.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260804-1033.md#OP-01` | `references/runtime-execution.md` states what to do when the operator's answer to the live-effort question is not a value the chosen launch call's effort parameter accepts | `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` | `0` |
| `docs/audits/operator-findings-20260804-1033.md#OP-02` | a test that fails when a committed implementation or verification report's `Reasoning tier applied` row names a model by description instead of by name | revert probe: point the assertion at `…-impl-report-20260804-1017.md:14` and confirm it fails; before that, `grep -rn "Reasoning tier applied" tests/*.py` | `no such test exists` — 0 matches, and the one test carrying that name compares a label across two templates without opening any report |

## Handoff
- Source: `operator request`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `measured at 902df9b on a clean tree; the defective row at docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-impl-report-20260804-1017.md:14; corpus sweep of 17 reports carrying the field — 8 pre-rule, 8 compliant, 1 defective; suite 280/280 green with the defect present`
- Next: `/impl-guide docs/audits/operator-findings-20260804-1033.md`
