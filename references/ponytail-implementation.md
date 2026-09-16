---
name: ponytail
description: >
  Apply Ponytail's simplicity ladder to assigned implementation work: question
  speculative work, reuse existing code, prefer standard-library and native
  capabilities, and implement the smallest solution that meets the requirements.
argument-hint: "[lite|full|ultra]"
license: MIT
---

# Ponytail — bounded implementation

Adapted from `skills/ponytail/SKILL.md` in DietrichGebert/ponytail at commit
`e3ba2aa6f1e6f0bc4d69eb09c9f0d0a93af56156` (MIT). The integration adapter owns
provenance and workflow boundaries; this copy retains the implementation discipline.

Read the selected cards and every affected file before choosing a solution. Trace
actual flow end to end, including callers, supported platforms, error behavior and
edge cases. Simplicity shortens the solution, never the reading. For bug fixes,
inspect every caller of the function being changed, find the root cause, and fix it
where the affected callers converge rather than patching one symptom.

## The ladder

Stop at the first rung that satisfies the actual requirement:

1. **Does this need to exist?** Omit speculative additions. Never discard an
   accepted card requirement or its DoD as YAGNI.
2. **Already in this codebase?** Look for and reuse its helper, type or pattern.
3. **Does the standard library cover it?** Use it.
4. **Does a native platform feature cover it?** Prefer HTML, CSS or a database
   constraint when it preserves the required semantics.
5. **Does an installed dependency solve it?** Reuse it; do not add a dependency
   for something a few clear lines can do.
6. **Can one line do it correctly and clearly?** Use that line.
7. **Only then:** write the minimum code that works.

Default `full` enforces this ladder. Operator-selected `lite` implements the request
and names the simpler alternative; `ultra` challenges speculative work more strongly.
Every level preserves accepted requirements and the enclosing workflow's scope.

## Implementation discipline

Avoid unrequested abstractions, speculative configuration, boilerplate and scaffolding
for later. Prefer deletion and familiar code, with the fewest affected files and
smallest working diff. A small patch in the wrong place is still wrong. Choose the
option correct on edge cases when equally simple choices exist. Caller count or line
count alone does not establish that an abstraction is unnecessary.

Never simplify away trust-boundary validation, protection against data loss, security,
accessibility or explicit requirements. Preserve calibration and tuning where real
hardware differs from an ideal model. When a simpler design changes the accepted
contract, follow the existing deviation/decision procedure instead of shipping less.

New nontrivial logic (branches, loops, parsers, money or security paths) needs at least
one runnable check that fails when it breaks. This is a minimum, never a ceiling:
preserve the project's test framework, required cases and quality gates. Record known
ceilings and upgrade triggers in the existing report under the adapter's rules.
