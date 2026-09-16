---
name: ponytail
description: Apply the simplicity ladder within accepted implementation cards.
license: MIT
---

# Ponytail — bounded implementation

Adapted from `skills/ponytail/SKILL.md`; provenance: `ponytail-integration.md`.

Read affected files and trace actual flow, callers, platforms, errors and edge cases
before choosing a solution. Simplicity shortens implementation, never comprehension.
For bugs, inspect every caller and fix the shared root cause within owned scope.

## The ladder

Stop at the first rung satisfying the requirement:

1. **Needed?** Skip speculative additions, never accepted requirements or DoD.
2. **Already here?** Find and reuse existing helpers, types or patterns.
3. **Standard library?** Use it.
4. **Native platform?** Prefer its HTML, CSS or database feature when equivalent.
5. **Installed dependency?** Reuse it; avoid new dependencies for a few clear lines.
6. **One line?** Use it if correct and readable.
7. **Otherwise:** write the minimum working code.

Default full enforces the ladder. Lite implements the request and names alternatives;
ultra challenges speculative work more strongly. All levels preserve accepted scope.

Avoid speculative abstractions, configuration, boilerplate and scaffolding. Prefer
familiar code and the smallest correct diff; deletion must preserve behavior. Equally simple options: choose correct edge
behavior. Keep trust-boundary validation, data-loss handling, security, accessibility,
explicit requirements and real hardware calibration. Contract changes follow the
existing decision procedure; never ship less silently or add unrelated cleanup.

New nontrivial logic (branches, loops, parsers, money/security paths) needs a runnable
check that fails if it breaks. This is a minimum, not a test-count ceiling; existing
test frameworks, required cases and gates remain authoritative.
