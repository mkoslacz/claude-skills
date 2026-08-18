---
type: ai-session
session_contract: 2
date: 2026-08-18
occurred_at: 2026-08-18T09:00:00+02:00
recorded_at: 2026-08-18T09:00:00+02:00
tool: codex
capture: manual
topic: notatka spoza wzorca nazwy pliku sesji
outcome: done
retrieval: [fixture, kontrakt v2, poza wzorcem nazwy]
artifacts: []
source_refs: []
canonical_files: []
decision_ids: []
---

# Fixture — notatka poza wzorcem nazwy pliku

Treść tego pliku jest w pełni zgodna z kontraktem 2, ale jego nazwa nie
pasuje do wzorca `????-??-??-????-*.md`, więc `find` w `check_session_quality`
nigdy jej nie widzi. Ma to udowodnić, że linter ostrzega o pominiętych
plikach zamiast po cichu zgłosić `sprawdzono 0 wpisów`.

## Cel
Sprawdzić, że linter ostrzega, gdy zgodna notatka nie pasuje do wzorca nazwy.

## Co ustalono
- `check_session_quality` musi liczyć i zgłaszać pominięte pliki `*.md`,
  wykluczając `__manifest.md`.

## Routing pamięci

| Element | Typ | Miejsce kanoniczne albo powód `session-only` | Akcja wykonana | Dowód / źródło | Weryfikacja |
|---|---|---|---|---|---|
| dane testowe | środowisko | `session-only: fixture` | nie aktualizowano — dane testowe | ten plik | n/d |
