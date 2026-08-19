# vault-review — areas 07–10: Facts & memory

Per-area checklists for `/vault-review`. The procedure, the area index, the key principles, the protocols and the report format stay in `vault-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `vault-review/SKILL.md` — moved, not rewritten.

---

### C. Facts & Memory

#### 7. Fact Integrity

Can the facts be trusted mechanically?

- YAML validity across fact ledgers — parse-check a sample plus corruption-signature scans (quote escalation compounding per rewrite is a classic).
- Machine markup leaked into fact fields (`source_quote` containing raw protocol markers).
- Field correctness: IDs unique and well-formed, dates parseable, enum fields within their vocabulary, confidence values sane.
- Referential integrity: facts pointing at cards/threads/profiles that actually exist.

#### 8. Duplication & Entity Resolution

Is each real-world entity exactly one note?

- Duplicate person notes: name-order variants ("Last, First" vs "First Last"), diminutives (Ania vs Anna), diacritics variants, redirect stubs that accumulated divergent content.
- Duplicate project notes — the same initiative fragmented across differently-named files with conflicting formats.
- Duplicate ingestion artifacts (the same thread captured under two naming schemes).
- Identity-mapping coverage: raw platform IDs where names should be; unknown-speaker backlog size and age.
- Dedup effectiveness: the bot likely HAS dedup rules — measure whether recent content still duplicates (that is a root-cause finding, not a cleanup item).

#### 9. Staleness & Lifecycle Closure

Does anything ever get closed, archived, or superseded?

- Overdue open items: commitments/actions past their deadline — count, age distribution, closure rate over the last weeks.
- Superseded notes still looking authoritative: hand-era tables frozen months ago with no superseded marker, next to the ledger that replaced them.
- Stale manifests and how-to docs contradicting current reality.
- Archival policy: does one exist, is it applied, do "archive" sections actually receive items?
- Future-dated notes are not automatically stale — verify against the bot's scheduling conventions before flagging.

#### 10. Contradictions & Single Source of Truth

When two notes disagree, does the vault know which one wins?

- The same fact recorded differently in a profile vs a facts ledger vs a project note.
- Duplicate notes with divergent content and no canonical marker.
- Precedence rules documented (ledger beats profile? newest beats oldest?) and actually followed by the bot.
- Cross-check protocol: sample a few heavily-referenced entities and compare every note type that mentions them.
