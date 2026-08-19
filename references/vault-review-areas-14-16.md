# vault-review — areas 14–16: Artifacts

Per-area checklists for `/vault-review`. The procedure, the area index, the key principles, the protocols and the report format stay in `vault-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `vault-review/SKILL.md` — moved, not rewritten.

---

### E. Artifacts

#### 14. Ingestion Fidelity (mail / chat / transcripts / docs)

Do ingestion artifacts faithfully and usefully represent their sources?

- Contract adherence per artifact type: required sections, links back to the source, participants resolved to people notes.
- Traceability both ways: artifact → source (IDs, paths) and artifact → derived facts/cards navigable.
- Duplicate ingestion: the same source producing two artifacts.
- Participant/speaker resolution backlog: raw platform IDs in participant fields, unknown-speaker notes awaiting resolution.
- Coverage gaps: sources known to exist that stopped producing artifacts (dead connectors).

#### 15. Task Board Health

Is the board a working surface or a graveyard?

- Board size vs what the Kanban plugin and the bot's context budget can handle; card count per column.
- Stale cards: age distribution per column; months-old items sitting in active columns.
- Board↔card-file integrity: board links to missing card files, card files not on the board, truncated or corrupted link targets.
- Structural leaks: non-column headings or card body content that leaked into the board file itself.
- Column semantics respected: bot queue vs human queue vs review column used as designed.

#### 16. Follow-ups & Commitments Loop

Does the promise-tracking loop actually close?

- Follow-up drafts: created vs delivered vs orphaned counts.
- Commitment closure rate and escalation cadence (are T0/T+1 style reminders honored or piling up?).
- Duplicate or contradictory reminders targeting the same person and commitment.
- Outcome capture: when a commitment resolves in the real world, does the vault learn it — or does the loop only ever open?
