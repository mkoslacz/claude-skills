---
type: ai-session
session_contract: 4
occurred_at: 2026-08-18T09:00:00+02:00
tool: codex
topic: notatka spoza wzorca nazwy pliku sesji
outcome: done
delivery_state: not-applicable
semantic_summary: "fixture; notatka zgodna z formatem 4 poza wzorcem nazwy"
retrieval: [fixture, format 4, poza wzorcem nazwy]
---

# Fixture — notatka poza wzorcem nazwy pliku

Treść tego pliku jest w pełni zgodna z kontraktem 4, ale jego nazwa nie
pasuje do wzorca `????-??-??-????-*.md`, więc `find` w `check_session_quality`
nigdy jej nie widzi. Ma to udowodnić, że linter ostrzega o pominiętych
plikach zamiast po cichu zgłosić `sprawdzono 0 wpisów`.

## Cel
Sprawdzić, że linter ostrzega, gdy zgodna notatka nie pasuje do wzorca nazwy.

## Co ustalono
- `check_session_quality` musi liczyć i zgłaszać pominięte pliki `*.md`,
  wykluczając `__manifest.md`.

## Dowody i źródła
- Ten plik: dane testowe.
