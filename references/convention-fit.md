# Convention fit

Read this file only when a step that cites it applies. That step keeps its subject, which is one
attempted card's new code (which its writer reads against these checks before writing it), a diff's
added code or the whole tree, and records each miss as its own finding; this file owns the inputs,
the four checks, the recording and the measured cases.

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
every inline literal it adds whose value a token or constant holds (including spacing, size, font
size or colour), and every other inline literal check 4 reads.
Read the repository outside the subject's module first: a module that already diverges is never the
rule, and the host code outside it is, with one exception. Never put an id of this toolkit's cards
or findings (`IMPL-`, `OP-`, `CR-`, `LCR-`, `IV-` or `EFF-` with a number), in any spelling such as
`test_impl_1_…`, into the target's code, comments, tests, test names, docstrings, labels or
messages. This also holds where the host already has such ids, and it wins over matching the
existing style. A test name says what the code does; the trace to the card stays in the commit
message, the guide and the report. An id the change adds is a miss, unless it is the program's own
data, as in a tool that reads these reports; existing lines with such ids are neither a clean-up
order nor a finding.
Judge and record a tree's layout under `references/canonical-layout.md`, never against the tree
itself. That reference's severity rule governs layout departures; this file's `## Recording`
severity applies to every other miss.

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
4. **Readability.** Each new name states its role in the domain, never its type, position or a
   private abbreviation, so a newcomer understands it at the call site without opening its definition.
   A new literal whose meaning its site does not state, such as a threshold, limit, duration,
   identifier or status string, gets a name: a constant, enum case or named argument. One value
   with one meaning at three or more sites in the subject or across the subject and host is one
   shared constant; use the count in `references/worker-execution-protocol.md` `### Step 3` rather
   than stating another rule. Not a miss: `0`, `1`, `-1`, an empty string or collection, a literal
   named at its site (a keyword argument, a constant's definition or an enum case), a test's own
   input or expected value, and copy the repository's localisation owns.

## Recording

- Each miss is one finding of the citing skill (`IV-nn`, `LCR-nn` or `CR-nn`), at the severity its
  owner judges. Locate it at the symbol; its fix names the existing symbol or dependency with
  `path:line`.
- A symbol that misses several checks is one finding, not one per check.
- For a whole-tree subject, one kind of miss in one module is one finding listing its symbols.
- A miss the citing skill already records (`impl-verify` 3a or a review's area 1, 3 or 9) stays that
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
