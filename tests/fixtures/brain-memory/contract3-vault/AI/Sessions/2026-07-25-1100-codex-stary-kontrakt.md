---
type: ai-session
session_contract: 2
date: 2026-07-25
occurred_at: 2026-07-25T11:00:00+02:00
recorded_at: 2026-07-25T11:00:00+02:00
tool: codex
capture: manual
topic: wpis po cutoverze deklarujący stary kontrakt
outcome: done
retrieval: [fixture, stary kontrakt, po cutoverze]
artifacts: []
source_refs: []
canonical_files: []
decision_ids: []
---

# Fixture — stary kontrakt po cutoverze

Poza numerem kontraktu ten wpis jest kompletny jak v2, więc jedyny błąd, jaki
może wygenerować, dotyczy niezadeklarowania obowiązującego kontraktu.

## Cel
Sprawdzić, że po cutoverze wymagany jest kontrakt z manifestu.

## Co ustalono
- Wpis po cutoverze bez bieżącego kontraktu jest błędem, nie ostrzeżeniem.

## Routing pamięci

| Element | Typ | Miejsce kanoniczne albo powód `session-only` | Akcja wykonana | Dowód / źródło | Weryfikacja |
|---|---|---|---|---|---|
| dane testowe | środowisko | `session-only: fixture` | nie aktualizowano — dane testowe | ten plik | n/d |
