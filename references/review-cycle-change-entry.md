# Review Cycle change entries

Load this reference only after `review-cycle/SKILL.md` has selected `capability` or
`direct-change`. The skill owns dispatch, execution mode, untrusted-content handling, scope gates,
and termination. This file owns only source-report authoring and plan-cost wording for the
selected route.

## Route-specific inputs

- `capability` requires one exact target, at least one concrete reference artifact or
  specification, and one or more independently checkable requested outcomes. When only
  the reference is missing, ask only for that reference evidence and stop; never silently
  downgrade to `direct-change` or import backlog.
- `direct-change` requires one exact target and independently checkable outcomes without reference
  evidence defining them. Select `capability` automatically when the request binds
  an outcome to a supplied reference; mere nearby or integrity evidence does not select it.
- An explicitly named existing report or guide selects `delivery`, never either change
  entry. Both change entries write the same canonical operator-findings report and make
  it the first `/impl-guide` source; they do not create separate executors or lifecycles.

## Mandatory researched intake

After the route-specific input check above and before deriving or minting any source
finding, **MUST** read and complete `references/operator-intake-research.md`. This is
the mandatory conditional dispatch for both `capability` and `direct-change`; it is
not used for `delivery`. Do not allocate the report path or write an `OP-nn` row
until that contract's named-material inspection, evidence/conflict/assumption
ledgers, deterministic web decision, and material gates are complete. An open gate
is surfaced in the conversation and stops without an artifact. A cleared intake is
persisted only in the ordinary operator-findings report described below; never add
a research report, sidecar, or second lifecycle store.

## Derive the source findings

Treat the selected route's target and requested, checkable outcomes as the contract. For
`capability`, the supplied reference document, design, URL, screenshot, or previous
implementation is required evidence. For `direct-change`, no reference evidence is owed.

1. Resolve one exact target. If the request does not identify one, ask only for the
   target and stop.
2. Split the requested change into independently verifiable outcomes. Keep two
   outcomes separate when either could pass while the other fails. If an outcome
   cannot be checked, ask only for the missing acceptance condition and stop.
3. Consume the reconciled intake from `references/operator-intake-research.md`.
   Preserve its stable `B-nn` IDs, evidence/conflict/assumption ledgers, web
   use/skip record, and cleared gate decisions. The two routes use the same report
   shape; do not repeat or weaken the intake research here.
4. Write a new minute-stamped operator-findings report at the path and in the
   shape `operator-brief` owns. Repository-facing prose is English even when the
   incoming brief is Polish.
5. Mint exactly one stable `OP-nn` row per independently verifiable requested
   outcome. Do not import a nearby report, inferred backlog, or pre-existing open ref.

The coordinator dispatches items 4 and 5 — the OP rows, their severity and Expected effects — to
the resolved judgment owner (`## Independent judgment routing`) with the operator's original request,
never a summary of it; intake transport and operator gates stay with the coordinator.

## Required report shape

The report is the ordinary source artifact `operator-brief` specifies, governed by
`references/review-lifecycle.md`. It is not respelled here; what this route binds
on top of that shape is:

- metadata names the operator request, exact target, and every supplied reference;
- `## Brief coverage`, `## Research evidence`, `## Conflicts`, `## Assumptions`,
  and `## Gate decisions` precede `## Findings` and preserve the shared intake
  contract's complete trace. Intake IDs are report-local evidence, not lifecycle
  identities and never enter Handoff Scope;
- `## Findings` contains one `OP-nn` row per requested outcome, with severity, area,
  the observed gap, and the requested mechanism;
- `## Expected effects` contains one matching row per finding. `Read how` is an
  executable command where the repository can supply one; otherwise it is a
  reproducible named observation. The value at emission records the failing or
  absent behavior before implementation;
- `## Handoff` has all five fields. `Source` names the operator request and supplied
  references, `Scope` lists every new `OP-nn`, `State` is `reviewed`, `Evidence`
  names the reachable baseline commit plus the strongest reading, and `Next` is
  `/impl-guide {exact report path} {severity floor}{PROFILE} --goal`. The main skill resolves
  `{PROFILE}` from the cycle plan's Start profile before writing this artifact; the placeholder
  never persists. The parent has already reserved its exact cycle-plan path and passes it to
  impl-guide, so the first guide and goal-doc record one Parent-cycle identity even when the guide
  contains no standard card.
- `## Execution preview` precedes Handoff and contains one row per `OP-nn` in the
  shared contract's shape. After the lifecycle check, print `What will be done`
  with one matching item per preview row and the exact report path.

Before emitting the cycle plan, run the lifecycle check required by
`references/review-lifecycle.md`, then commit the new source report. It is the only source of the
first guide. The global open set remains visible as integrity evidence, but no legacy
ref becomes a card unless the operator passes the scope gate.

## Plan cost

For either change entry, write the first resolved attempt cost in the cycle plan's `## Cost`
section, the pre-implementation checkpoint for every dirty repair or later IV/EFF guide, never
invented agent counts.

## Route examples

- `direct-change`: “In `checkout/`, add a retry action and make failed payments
  observable, then implement and verify it with Review Cycle.” Target and two checkable
  outcomes are sufficient; no reference is owed.
- `capability`: “Zaktualizuj ten prototyp według `new-design.fig`, dodaj komentarze i
  przeprowadź implementację oraz weryfikację przez Review Cycle.” The supplied design
  file is required reference evidence.
- “Run Review Cycle on `docs/audits/report.md`.” The named existing report selects
  `delivery`; do not remint its findings.
