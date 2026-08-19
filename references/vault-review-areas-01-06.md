# vault-review — areas 01–06: Structure & conventions, and notes

Per-area checklists for `/vault-review`. The procedure, the area index, the key principles, the protocols and the report format stay in `vault-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `vault-review/SKILL.md` — moved, not rewritten.

---

### A. Structure & Conventions

#### 1. Folder Taxonomy & Routing Adherence

Does content live where the vault's own conventions say it should?

- Every top-level folder has a clear, documented purpose — no mystery folders.
- Content matches its folder — no bot mechanics inside knowledge folders (prompts in memory dirs), no knowledge inside runtime folders.
- Dead/legacy locations: superseded folders still present, empty placeholder dirs, parallel folders competing for the same content type (e.g., meeting preps with two or three homes).
- Misfiled one-offs — off-topic or sensitive files dumped into the wrong folder.
- Folder manifests/docs match reality (a manifest describing 3 files while the folder holds 29 is a finding).

#### 2. Naming & Frontmatter Consistency

Can a human or a bot find a note by predicting its name and parse it by predicting its fields?

- One naming scheme per folder — flag mixes of kebab-case, Title Case, "Last, First" within a folder.
- Date formats consistent (ISO everywhere, or documented exceptions).
- Frontmatter coverage per folder — measure %, flag folders whose format contract requires fields that are absent.
- Field-name variants for the same concept (`updated` vs `last-updated` vs `updated_at`).
- Filename pathologies: double/trailing spaces, NBSP, truncated names, diacritics variants of the same name.

#### 3. Junk, Machine State & Vault Bloat

Is the vault a knowledge base or a runtime dump?

- Machine state inside the vault: error/incident logs, queue JSON files, `.seen` markers, lockfiles — these belong in the bot's runtime directory, not the knowledge base.
- Backup litter (`.bak*`) next to live notes.
- Test and placeholder notes (`test.md`, untitled notes) in content folders.
- Unbounded-growth folders: append-only dirs with no archival/expiry policy — report counts and growth rate.
- Oversized single files (task boards, indexes) that degrade the Obsidian app or the bot's context budget.

### B. Notes

#### 4. Note Structure & Format Contract Adherence

Do generated notes match the format the bot's own contracts define?

- Sample each artifact type against its contract (required sections present, order, required frontmatter).
- Section duplication within a note; identical sentences/blocks repeated (generation loops).
- Markup hygiene: raw pipeline markers, escaped fragments, broken tables in note bodies.
- Human notes: judge only against conventions the human opted into — do not lint personal style.

#### 5. Language & Readability

Is content readable for its audience?

- Language policy adherence (e.g., Polish notes with English technical terms vs uncontrolled mixing) — if the bot tracks this itself, compare its numbers with yours.
- Generated prose: dense signal vs boilerplate, filler, and hedging noise.
- Summary quality: do executive summaries actually summarize and conclude, or restate metadata?
- Terminology consistency for entities and projects (glossary adherence, one name per thing).

#### 6. Inbox & Note Lifecycle

Do notes flow through their intended lifecycle or pile up?

- Unprocessed inbox items (quicknotes, drafts): count, age distribution, oldest item.
- Abandoned generations: folders that stopped receiving content months ago without being retired.
- Daily-note discipline: does the daily note serve its documented purpose, or has it become a dump for unrelated machine output?
- Processed-but-never-archived content accumulating in active folders.
