# Convention fit

Read this file only when `impl-verify` 2f applies: an attempted card adds code. It owns the
per-card convention-fit check. It reuses the conventions sources 2d names and 3a's duplication
`IV-nn` without restating either; what it adds is the per-card recording and the check against
existing code and declared libraries.

## Inputs

- The card's new code, in the verified range of `## Diff review evidence`.
- The conventions 2d names, and `docs/plumbrule/repo-conventions.md` when the target has it.
- Every dependency manifest and lock file at the verified commit (`composer.json`,
  `composer.lock`, `package.json`, its lock file, `pubspec.yaml`, `pubspec.lock`, `pyproject.toml`,
  …).
- The card's `Reuse:` line, and the reason its Context gives for a new module.

## Checks

Run each check over every type, constant, enum case, helper, service and module the card adds.
Read the repository outside the card's module first: a module that already diverges is never the
rule, and the host code outside it is.

1. **Conventions.** Naming, with its role suffix; structure and layering; the framework's
   configuration conventions, such as routes declared in configuration with their API contract,
   and cache and log pools of the existing infrastructure; error and logging handling.
2. **Existing code.** No existing enum, constant, helper or service already holds the value or
   does the work. Start from the card's `Reuse:` search.
3. **Existing mechanism.** Nothing is built from scratch that the repository implements or a
   declared dependency provides: routing, rate limiting, a clock, a cache, an ORM, validation, an
   HTTP client, state management, security, an API layer, logging or notifications.

## Recording

- One `**Convention fit:**` line per card, after its `**Architecture:**` line, holding `✅` or the
  card's `IV-nn` ids, and each new symbol's `` `search` → hit/none ``.
- One `IV-nn` per miss: its Source the card, its Type `Convention fit`, its Location the new
  symbol, at the severity the verifier judges, and its Recommendation naming the existing symbol
  or dependency with `path:line`.
- A symbol that misses several checks is one `IV-nn`, not one per check.
- A duplication of repository code is recorded once, as 3a's `IV-nn`, and this check cites it.
- Reuse records nothing beyond the card's `✅` line.

## Measured cases

| Case | New code | Existing equivalent | Verdict |
|---|---|---|---|
| Restated enum value | `CZK_CURRENCY_ID = 1` | the `\Model\Currency\ID` enum | IV-nn |
| Rebuilt framework component | `MobileApiRateLimiter` | the declared `symfony/rate-limiter` | IV-nn |
| Missing role suffix | an unsuffixed `enum PublicIdKind` | the host names enums `XyzEnum` and interfaces `XyzInterface` | IV-nn |
| Reuse control | new code taking the enum, calling the declared limiter and carrying the suffix | the same three | none |

A custom `MobileApiClock` is a second `IV-nn` only when a manifest, a lock file or the host
already holds a clock.
