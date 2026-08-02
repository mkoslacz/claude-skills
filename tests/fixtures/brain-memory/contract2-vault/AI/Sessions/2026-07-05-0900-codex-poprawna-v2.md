---
type: ai-session
session_contract: 2
date: 2026-07-05
occurred_at: 2026-07-05T09:00:00+02:00
recorded_at: 2026-07-05T09:00:00+02:00
tool: codex
capture: manual
topic: poprawny wpis w vaulcie na kontrakcie v2
outcome: done
retrieval: [fixture, kontrakt v2, linter sesji, komplet pól]
artifacts: []
source_refs: []
canonical_files: []
decision_ids: []
---

# Fixture — poprawny wpis v2

Brak `record_type`, `delivery_state`, `semantic_summary` i `provenance_refs`
jest tu poprawny, bo manifest tego vaultu deklaruje kontrakt 2.

## Cel
Sprawdzić, że wymagania v3 nie są narzucane vaultowi na v2.

## Co ustalono
- Walidacja idzie za numerem kontraktu z manifestu vaultu.

## Routing pamięci

| Element | Typ | Miejsce kanoniczne albo powód `session-only` | Akcja wykonana | Dowód / źródło | Weryfikacja |
|---|---|---|---|---|---|
| dane testowe | środowisko | `session-only: fixture` | nie aktualizowano — dane testowe | ten plik | n/d |
