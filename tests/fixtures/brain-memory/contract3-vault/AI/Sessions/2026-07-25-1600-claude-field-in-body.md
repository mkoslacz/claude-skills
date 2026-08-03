---
type: ai-session
session_contract: 3
date: 2026-07-25
occurred_at: 2026-07-25T16:00:00+02:00
recorded_at: 2026-07-25T16:00:00+02:00
tool: claude
capture: manual
topic: required field in body not frontmatter
record_type: audit
delivery_state: not-applicable
semantic_summary: "field in body; dowód: linter catches partial grep"
retrieval: [fixture, kontrakt v3, frontmatter, linter sesji]
artifacts: []
source_refs: []
provenance_refs: []
canonical_files: []
decision_ids: []
---

# Fixture — outcome field only in body, not frontmatter

This note deliberately omits the required `outcome:` field from the frontmatter
to test that the linter respects frontmatter boundaries and does not pass on
a body-line match.

## Cel
Sprawdzić, że wymagane pola są walidowane wyłącznie w frontmatterze.

## Co ustalono
- Walidacja pól musi być ograniczona do bloku frontmattera.
- outcome: done — to nie powinno spowodować PASSu w walidacji

## Routing pamięci

| Element | Typ | Miejsce kanoniczne albo powód `session-only` | Akcja wykonana | Dowód / źródło | Weryfikacja |
|---|---|---|---|---|---|
| dane testowe | środowisko | `session-only: fixture` | nie aktualizowano — dane testowe | ten plik | n/d |
