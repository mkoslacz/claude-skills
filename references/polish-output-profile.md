# Polish Operational-Output Profile

## Scope and boundary

This profile governs intentional Polish operator-facing output: shared-memory
V3 session records and paste-ready `/goal` conditions. Repository-facing artifacts remain English under [`references/repo-language-policy.md`](repo-language-policy.md):
source code, identifiers, comments, documentation, reports, guides, test names,
and commit messages do not become Polish because an operator also reads them.

Product-language strings remain governed by that policy's product-language
exemption. They are not Polish operational output. This profile never authorizes
bulk translation of existing engineering material.

## Rendered-prose rule

Render every surrounding sentence in idiomatic Polish. The narrow literal-token
whitelist covers only values that must retain protocol meaning: commands, paths,
code identifiers, opaque IDs, exact field names, exact machine states, versions,
hashes, and text copied byte-for-byte from a caller. Render those values in code
spans where Markdown permits it.

The whitelist is not an escape hatch for ordinary prose or generic technical
descriptors. In particular, a rendered sentence must use Polish words such as
`plan`, `próba`, `przypadek`, and `ustalenie`; only an actual literal
such as `IMPL-03`, `verified`, or `/impl-verify`
may remain unchanged. A word being familiar to an engineer does not make it a
protocol token.

## Verbatim machine tokens

Copy commands, paths, code identifiers, opaque IDs, versions, hashes, and exact
machine status values verbatim. Do not translate, expand, decline, pluralize, or
otherwise inflect them. Keep them in code spans when Markdown permits it.

Correct Polish prose keeps the surrounding grammar Polish: `IMPL-03`
ma status `verified`; uruchom `python3 -m unittest discover -s tests -t .`.
Do not turn `blocked` into an invented Polish status or alter an ID to fit a
sentence ending.

## Accepted technical vocabulary

Use Polish sentence structure. The established technical terms `test`, `commit`,
`branch`, `worktree`, `cache`, `log`, `timeout`, and `workflow` are accepted when
they name the actual engineering object or tool surface. Prefer a clear Polish
verb around them, and do not force a literal translation of a documented command
or interface label.

## Avoid hybrids and calques

Avoid hybrid verbs such as `zdeployuj`, `zmerguj`, `zrollbackuj`, `zdebuguj`, and
`wylistuj`; write `wdróż`, `połącz gałęzie`, `wycofaj zmianę`, `zdiagnozuj`, and
`wyświetl listę` instead. Avoid calques such as `zaadresować problem` and
`przesunąć igłę`; write `rozwiązać problem` and `osiągnąć mierzalny postęp`.

## Practical review rule

Before delivering Polish operational output, classify its reader. Keep a
repository artifact in English; otherwise use Polish only for the designated
operator-facing surface. Then scan every command, path, identifier, opaque ID,
and machine status for exact preservation, replace a hybrid or calque with plain
Polish, and leave unrelated engineering prose untranslated.
