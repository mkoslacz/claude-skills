# Ponytail integration

Bundled from [Ponytail](https://github.com/DietrichGebert/ponytail) v4.10.0,
commit `e3ba2aa6f1e6f0bc4d69eb09c9f0d0a93af56156`, checked against main on 2026-09-16.
Upstream paths are `skills/<name>/SKILL.md`; MIT notice: `ponytail-LICENSE`.

| Caller | Upstream name | Local reference |
|---|---|---|
| extended-code-review | ponytail-audit | references/ponytail-audit.md |
| latest-changes-review | ponytail-review | references/ponytail-review.md |
| start-impl | ponytail | references/ponytail-implementation.md |

Review copies are unchanged; implementation is adapted to card execution, omitting
persona, global persistence, output limits and mode examples. Read the caller's
bundled instructions directly: no plugin, hooks, Node or network needed. Use this
revision even if another is installed. Missing files mean an incomplete install:
report unavailable, continue ordinary work, never claim Ponytail ran. Update the
three files and license together from one reviewed commit; retain these adaptations.

## Boundaries

The enclosing skill owns scope, severity, reports, gates and lifecycle. Ponytail is
invocation-local; never change global mode or start a debt ledger. Trace callers,
platforms and edge cases before judging replacements. Fewer lines or one caller is
not proof of redundancy. Preserve explicit requirements, validation, security,
data-loss protection and accessibility; examples do not prove equivalence.

## Reviews

Use the existing reviewers and source inventory once. Respect selected areas and
exact diff portions; surrounding code is evidence, not extra finding scope. Carry
both resolved instruction paths and assigned scope to workers. Retain correctness,
security and performance checks excluded only from Ponytail's own complexity lens.
Deduplicate by root cause/location into the caller's CR-nn or LCR-nn findings,
expected effects and Handoff; no separate report or source fixes. Preserve useful
tags in recommendations. Savings are estimates, never severity or achieved effects.
“Lean already. Ship.” ends only the complexity pass, never the enclosing review.

## Implementation

Default to full, honoring operator level/off overrides. Apply the ladder within
selected cards, owned files and every DoD. Contract-changing alternatives follow
the existing decision procedure; never drop requirements or add unrelated cleanup.
Pass both resolved paths and these bounds to workers; use them sequentially too.
Keep the project's test framework, required cases, gates and independent verification:
one runnable check is a minimum, not a ceiling. Put deliberate ceilings and upgrade
triggers in workstream/implementation reports under start-impl's rationale rule,
not ponytail comments. Simplification never verifies or resolves a card.
