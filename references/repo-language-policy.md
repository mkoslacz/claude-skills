# Repository Language Policy

## Repository-facing default

**Write repository-facing content in English unless it is a user-facing string
covered by the product-language exemption below.** Apply this rule to source
code, identifiers, comments, docstrings, documentation, reports,
implementation guides, test names, and commit messages. An audit reports a
violation of this rule when it finds one; it does not silently translate the
repository.

Classify a change by its intended reader and behavior, not by which language
appears in nearby lines. A repository can serve users in any language while its
engineering record remains readable to its maintainers in English.

## Polish operational-output exception

Shared-memory V3 session records, terminal continuations and their rendered
handoffs, and paste-ready `/goal` conditions are intentional Polish
operator-facing output. Follow
[`references/polish-output-profile.md`](polish-output-profile.md) for that narrow
exception: it preserves machine tokens verbatim and does not cover source code,
identifiers, comments, documentation, reports, guides, test names, or commit
messages. The repository-facing English default remains intact.

## Product-language exemption

Keep content in the product's user language when a product user reads it or
when a test must assert that exact user-facing text. This exemption covers UI
copy, CLI output, user-visible error messages, localization catalogues,
database seeds containing product copy, fixtures asserting those strings, and
content authored by product users. It does not cover the comment or docstring
that explains such text to an engineer.

## Ambiguous cases decided

| Material | Decision | Why |
|----------|----------|-----|
| A log line | English | An operator or maintainer reads operational logs, not a product user. |
| A database seed containing product copy | Exempt | The seed becomes text a product user receives. |
| A test asserting a Polish user-visible string | Exempt | The assertion preserves a product-language contract. |
| A comment explaining a Polish string | English | The comment addresses a repository maintainer. |
| A CLI parser's error printed to the product user | Exempt | Its reader is the user of the product, even when it originates in code. |
| A terminal handoff or `memory_write` result for an operator | Polish operational output | It is the bounded operator-facing continuation surface, not engineering prose. |
| An implementation report quoting a user string | English around the quote; quoted string exempt | The report is engineering prose while the literal remains product copy. |

## Diff check and migration boundary

When reviewing a diff, identify whether each changed string is repository
engineering material or product-language output before flagging it. Never use a
diacritic scan alone: it cannot distinguish a comment from a localized message.

This policy governs what a skill writes from now on and what an audit reports
from now on. It does **not** authorize a mass translation of an existing
repository. A migration is a separate operator decision, scoped and planned on
its own evidence.
