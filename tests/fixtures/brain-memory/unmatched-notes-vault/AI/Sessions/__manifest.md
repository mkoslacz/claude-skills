---
type: ai-memory
scope: sessions-index
updated: 2026-08-18
maintainer: fixture
audience: llm
session_contract: 2
session_contract_cutover: 2026-08-01-0000
---

# AI/Sessions/ — fixture notatki spoza wzorca nazwy pliku

Ten manifest sam jest depth-1 plikiem `*.md` w `AI/Sessions/`, który nigdy nie
pasuje do wzorca nazwy sesji `????-??-??-????-*.md` — dokładnie tak jak w
prawdziwym vaulcie. Linter musi wykluczyć `__manifest.md` z liczby pominiętych
plików po nazwie, licząc tylko `notatka-poza-glob.md`.
