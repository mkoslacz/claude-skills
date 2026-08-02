---
type: ai-session
session_contract: 3
date: 2026-07-25
occurred_at: 2026-07-25T10:00:00+02:00
recorded_at: 2026-07-25T10:00:00+02:00
tool: claude
capture: manual
topic: poprawny wpis po cutoverze
outcome: done
record_type: verification
delivery_state: verified
semantic_summary: "kompletny wpis v3; dowód: linter przechodzi; granica: dane testowe"
retrieval: [fixture, kontrakt v3, linter sesji, komplet pól, dane testowe]
artifacts: [repo:claude-skills:tests/fixtures/brain-memory/contract3-vault]
source_refs: [vault:AI/Sessions/__manifest.md]
provenance_refs: [verify:test:python3 -m unittest tests.test_brain_memory_contract]
canonical_files: [vault:AI/Sessions/__manifest.md]
decision_ids: []
---

# Fixture — poprawny wpis v3

## Cel
Dać linterowi jeden wpis, który musi przejść bez uwag.

## Co ustalono
- Komplet pól v3 i wymaganych sekcji nie generuje żadnego błędu.

## Stan wykonania i provenance

| Rola | Dokładna referencja | Stan / granica | Co i dlaczego |
|---|---|---|---|
| verify | `test:python3 -m unittest tests.test_brain_memory_contract` | verified | dane testowe, nie realna praca |

## Routing pamięci

| Element | Typ | Miejsce kanoniczne albo powód `session-only` | Akcja wykonana | Dowód / źródło | Weryfikacja |
|---|---|---|---|---|---|
| kontrakt sesji czytany z manifestu | środowisko | `repo:claude-skills` | zaktualizowano | brain-memory/setup/doctor.sh | n/d |

## Co powstało
`tests/fixtures/brain-memory/contract3-vault/` — vault testowy lintera.
