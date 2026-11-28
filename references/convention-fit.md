# Convention fit

Read this file only when a step that cites it applies. That step keeps its subject, which is one
attempted card's new code (which its writer reads against these checks before writing it), a diff's
added code or the whole tree, and records each miss as its own finding; this file owns the inputs,
the three checks, the recording and the measured cases.

## Inputs

- The subject's code at the reviewed commit, or in the verified range of a verification's `## Diff review evidence`.
- The conventions the repository documents, `CLAUDE.md` or `AGENTS.md` and the files they import, and
  `docs/plumbrule/repo-conventions.md` when the target has it.
- Every dependency manifest and lock file at that commit (`composer.json`,
  `composer.lock`, `package.json`, its lock file, `pubspec.yaml`, `pubspec.lock`, `pyproject.toml`,
  …).
- For a card, its `Reuse:` line and the reason its Context gives for a new module, and the path of a new file beside that module.
- The layout rule and its source per `references/canonical-layout.md`.

## Checks

Run each check over every type, constant, enum case, helper, service and module in the subject,
and every inline literal (a spacing, size, font size or colour) whose value a token or constant holds.
Read the repository outside the subject's module first: a module that already diverges is never the
rule, and the host code outside it is. Judge and record a tree's layout under
`references/canonical-layout.md`, never against the tree itself. That reference's severity rule
governs layout departures; this file's `## Recording` severity applies to every other miss.

1. **Conventions.** Naming, with its role suffix; structure and layering, including where each file
   and directory lives; the framework's
   configuration conventions, such as routes declared in configuration with their API contract,
   and cache and log pools of the existing infrastructure; error and logging handling.
2. **Existing code.** No existing enum, constant, helper or service already holds the value or
   does the work. For a card, start from its `Reuse:` search. The Rule of Three decides when new
   code earns an abstraction, never whether existing code is reused.
3. **Existing mechanism.** Nothing is built from scratch that the repository implements or a
   declared dependency provides: routing, rate limiting, a clock, a cache, an ORM, validation, an
   HTTP client, state management, security, an API layer, logging or notifications.

## Recording

- Each miss is one finding of the citing skill (`IV-nn`, `LCR-nn` or `CR-nn`), at the severity its
  owner judges. Locate it at the symbol; its fix names the existing symbol or dependency with
  `path:line`.
- A symbol that misses several checks is one finding, not one per check.
- For a whole-tree subject, one kind of miss in one module is one finding listing its symbols.
- A duplication the citing skill already records (`impl-verify` 3a or a review's area 3) stays that
  finding, and this check cites it.
- For a card, `impl-verify`'s per-card rules stay as they are: one `**Convention fit:**` line after
  the card's `**Architecture:**` line, holding `✅` or the card's `IV-nn` ids and each new symbol's
  `` `search` → hit/none ``. Each `IV-nn` has the card as its Source and Type `Convention fit`.
  Reuse records nothing beyond `✅`.
- `pragmatic-review` keeps checks 2 and 3 only. Each miss is a removal candidate whose survivor is
  the existing symbol or dependency, judged after its recorded justification is read.

## Measured cases

| Case | New code | Existing equivalent | Verdict |
|---|---|---|---|
| Restated enum value | `CZK_CURRENCY_ID = 1` | the `\Model\Currency\ID` enum | IV-nn |
| Rebuilt framework component | `MobileApiRateLimiter` | the declared `symfony/rate-limiter` | IV-nn |
| Missing role suffix | an unsuffixed `enum PublicIdKind` | the host names enums `XyzEnum` and interfaces `XyzInterface` | IV-nn |
| Inline UI literal | `EdgeInsets.all(16)` on a Flutter screen | the `AppSpacing.lg` step, `16` | IV-nn |
| Reuse control | new code taking the enum, calling the declared limiter and carrying the suffix | the same three | none |

In a review, `IV-nn` stands for that review's own finding. A custom `MobileApiClock` is a second
finding only when a manifest, a lock file or the host already holds a clock.
