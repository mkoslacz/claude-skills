# vault-review — areas 17–20: Graph & safety, and bot behavior

Per-area checklists for `/vault-review`. The procedure, the area index, the key principles, the protocols and the report format stay in `vault-review/SKILL.md`; this file holds only the checks for the areas named above. Cited from that file's `## REVIEW AREAS` index.

Content is verbatim from `vault-review/SKILL.md` — moved, not rewritten.

---

### F. Graph & Safety

#### 17. Link Graph Health

Do links connect the vault or litter it?

- Broken wikilink rate — overall and per source folder. Count by-design breakage separately (template placeholders, append-only ledgers pointing at pruned targets) so the headline number is honest.
- Systematic breakage patterns: renames without link updates, diacritics/alias mismatches, links to targets that were mass-deleted.
- Orphan notes in curated folders — no inbound links, never referenced by any surface.
- Hub notes (indexes, MOCs, guides) current and correctly linked.

#### 18. Sensitive Data Placement

Is sensitive content where it should be — and only there?

- Highly sensitive material (compensation, health, legal, credentials) sitting in general-purpose folders without labeling or protection.
- Propagation: sensitive content copied by the bot into derived artifacts (briefs, cards, reports) where it multiplies.
- Exposure surface: is the vault synced or committed anywhere that widens access?
- Report the class of data and the path — NEVER quote the values (see SAFETY PROTOCOL).

### G. Bot Behavior

#### 19. Write-Protocol Compliance & Data-Loss Evidence

Does the bot's write path preserve knowledge?

- Evidence of erased or overwritten sections: recovered-from-backup annotations, truncated histories, entries that vanish between versions.
- Protocol bypasses: files written outside the sanctioned write pipeline where one exists.
- Corruption compounding across rewrites: quote escalation, format drift on every touch of the same file.
- Idempotency: repeated runs appending repeated content (duplicate sections, duplicate log entries).
- Known-dangerous write semantics (e.g., section overwrite-by-default on re-emission) with vault evidence they actually fired.

#### 20. Bot Self-Monitoring & Config Drift

Does the bot's own quality loop work, and is its configuration coherent?

- Bot quality logs and self-feedback: do they catch real issues — and are caught issues ever FIXED? Flag→noise instead of flag→fix is a broken feedback loop and a top-severity finding.
- Duplicate or contradictory instruction sources: the same behavior defined both in vault-side prompt notes and in the bot workspace config — which one wins, and do they agree?
- Deprecated config still referenced: legacy dirs, renamed files, case mismatches in paths.
- Self-monitoring bloat: volume of monitoring output vs its value (thousands of incident notes nobody reads).
- Cross-check: did the bot's own quality system already know about this audit's top findings? If yes and nothing changed, say so explicitly.
