# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_lang_proto_proposal_20260729`
- **Run:** `run_lang_proto_proposal_20260729`
- **Date:** 2026-07-29
- **Toolkit version:** 1.25.0
- **Source:** the operator's own request, stated in session, mid-run. No report
  precedes this document and none is owed — `## OPERATOR PROPOSAL` in
  `impl-guide/SKILL.md`.

**Why this is a second proposal rather than two more items on the first.**
`art_open_threads_proposal_20260729` is already finalized, hashed and ingested;
adding an item would change bytes that are digest-bound. And a case may only be
planned from the artifact that observed it — `_resolve_guide` refuses any other
source with `MISSING_REF:source_observation:{case_id}` — so these two items need
their own proposal and their own guide. That is the same constraint the sweep
skill exists to work with, arriving here first.

## Measurements this proposal was written against

Taken 2026-07-29 in `github.com/mkoslacz/discinventoryz`, at
`git ls-files` scope.

| | measured |
|---|---|
| tracked files containing Polish diacritics | 46 |
| Swift source files containing them | 25 of 25 |
| comment lines containing them under `Sources/` | 2,529 |

The operator's reading is confirmed, and the measurement also settles the
boundary they named. Two populations are mixed in those files and only one of
them is a defect:

- `Sources/DIXCLI/main.swift:6` — `/// Cała logika — parser argumentów,
  konwersje jednostek, dyspozytor poleceń` — a doc comment. This is the defect.
- `Sources/DIXCLICore/CLIParser.swift:186` — `"Nieprawidłowy rozmiar: \(raw).
  Użyj np. 512MiB albo 2GB."` — a message the CLI prints to its user. `dix` is a
  Polish-language tool; this string is **correct as it stands** and must not be
  translated.

No skill in this toolkit states which of those two is which, so nothing has ever
flagged the first or protected the second.

For the second item, measured in this repository: `design-prototype/SKILL.md`
carries `## WORKSHOP MODE (re-running on an existing prototype)` and its ten
phases run from `## PHASE 0 — Scope` to `## PHASE 10 — Verify` as one build.
Nothing addresses an existing project that has **no** prototype yet, and nothing
addresses an existing prototype missing a specific piece of the contract — a
settings panel, a review hub, a token stylesheet, a `.fig` export. Workshop mode
iterates what is there; it does not scaffold what is not.

## Everything in a repository is English except what a user reads

Outcome: every skill that writes repository content writes it in English, and
every skill that audits a repository reports non-English content as a finding —
code, identifiers, comments, documentation, reports, guides and commit messages
— while leaving user-facing strings in the language the product is written for.

Constraint the operator stated, in their terms: *ofc poza user stringami*. The
exemption is the product's own output — UI copy, CLI output, error messages a
user reads, localization catalogs, fixtures asserting them. A Polish-language
product keeps its Polish user strings; the code around them is English.

Assumption being planned under, because the operator did not settle it: an
existing repository is not mass-translated by this rule. The rule governs what a
skill writes from now on and what an audit reports; converting 2,529 existing
lines is a decision with its own cost, and it stays the operator's.

## A prototype can be scaffolded into an existing project and completed in place

Outcome: `design-prototype` invoked on an existing project that has no prototype
produces the prototype boilerplate for it, and invoked on an existing prototype
that is missing part of the contract adds the missing part rather than requiring
a rebuild.

Constraint the operator stated, in their terms: it must be able to *build
boilerplate / add missing prototype features in an existing project*.
