---
type: ai-session
session_contract: 3
date: 2026-07-25
occurred_at: 2026-07-25T12:00:00+02:00
recorded_at: 2026-07-25T12:00:00+02:00
tool: codex
capture: manual
topic: wpis v3 bez tabeli routingu
outcome: done
record_type: audit
delivery_state: not-applicable
semantic_summary: "wpis v3 bez routingu; dowód: linter zgłasza brak sekcji; granica: dane testowe"
retrieval: [fixture, kontrakt v3, brak routingu, linter sesji]
artifacts: []
source_refs: []
provenance_refs: []
canonical_files: []
decision_ids: []
---

# Fixture — wpis v3 bez `## Routing pamięci`

Komplet frontmattera v3, brakuje wyłącznie obowiązkowej sekcji routingu.

## Cel
Sprawdzić, że brak routingu jest błędem dla wpisu po cutoverze.

## Co ustalono
- Bez tabeli routingu wpis nie spełnia kontraktu.
