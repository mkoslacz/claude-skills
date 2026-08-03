---
type: ai-session
session_contract: 2
date: 2026-07-19
occurred_at: 2026-07-19T09:00:00+02:00
recorded_at: 2026-07-19T09:00:00+02:00
tool: codex
capture: manual
topic: wpis sprzed cutoveru kontraktu v3
outcome: done
retrieval: [historia, kontrakt v2, append-only]
source_refs: []
canonical_files: []
decision_ids: []
---

# Fixture — wpis historyczny sprzed cutoveru

Celowo niekompletny: brakuje `artifacts:` oraz `## Routing pamięci`. Gdyby okno
walidacji nie respektowało cutoveru, ten plik dałby błędy — dokładnie te, które
prawdziwy vault zgłaszał przed naprawą.

## Cel
Utrwalić, że historii nie przerabia się pod nowszy kontrakt.

## Co ustalono
- Wpis sprzed cutoveru jest raportowany jako historyczny, nigdy jako błąd.
