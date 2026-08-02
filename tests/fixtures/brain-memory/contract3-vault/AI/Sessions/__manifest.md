---
type: ai-memory
scope: sessions-index
updated: 2026-07-24
maintainer: fixture
audience: llm
session_contract: 3
session_contract_cutover: 2026-07-24-1720
---

# AI/Sessions/ — fixture

Kontrakt v3 obowiązuje wyłącznie wpisy od `session_contract_cutover`. Wpisy
wcześniejsze są historyczne i append-only.

`## Routing pamięci` jest obowiązkowe. `## Stan wykonania i provenance` jest
obowiązkowe dla `implementation-guide`, `implementation-report`,
`implementation`, `verification`, `release` i `configuration`. `## Co powstało`
jest obowiązkowe, gdy `artifacts:` nie jest puste.

Dozwolone pary: guide → `planned` / `blocked` / `superseded`; report lub
implementation → `implemented` / `partial` / `blocked` / `superseded`;
verification → `verified` / `partial` / `blocked` / `superseded`; release →
`merged` / `deployed` / `partial` / `blocked` / `superseded`; configuration →
`planned` / `implemented` / `verified` / `blocked` / `superseded`; decision,
audit i investigation → `not-applicable` / `superseded`.
