---
type: ai-session
session_contract: 3
date: 2026-07-25
occurred_at: 2026-07-25T14:00:00+02:00
recorded_at: 2026-07-25T14:00:00+02:00
tool: codex
capture: manual
topic: raport wdrożenia bez sekcji stanu
outcome: done
record_type: implementation-report
delivery_state: implemented
semantic_summary: "raport bez sekcji stanu; dowód: linter zgłasza brak sekcji; granica: dane testowe"
retrieval: [fixture, kontrakt v3, stan wykonania, provenance, linter sesji]
artifacts: []
source_refs: []
provenance_refs: []
canonical_files: []
decision_ids: []
---

# Fixture — raport bez `## Stan wykonania i provenance`

`record_type: implementation-report` niesie stan dostawy, więc manifest wymaga
sekcji stanu i provenance.

## Cel
Sprawdzić wymaganie sekcji stanu dla rekordów dostawy.

## Co ustalono
- Rekord dostawy bez sekcji stanu jest nieweryfikowalny.

## Routing pamięci

| Element | Typ | Miejsce kanoniczne albo powód `session-only` | Akcja wykonana | Dowód / źródło | Weryfikacja |
|---|---|---|---|---|---|
| dane testowe | środowisko | `session-only: fixture` | nie aktualizowano — dane testowe | ten plik | n/d |
