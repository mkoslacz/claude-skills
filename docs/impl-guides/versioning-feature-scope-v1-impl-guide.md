# Implementation Guide — Versioning Feature Scope

**Source:** docs/audits/versioning-feature-scope-v1.md
**Generated:** 2026-04-05
**Severity filter:** none (all findings included)
**Findings:** 7 → 7 cards

---

### IMPL-1: Create version source of truth and changelog for the toolkit

**Source:** versioning-feature-scope-v1#6, #partially-2
**Severity/Priority:** low (foundation for everything else)
**Workstream:** A — Infrastructure

#### Context
The toolkit has no version file and no changelog. All other cards depend on these existing. Decision from scope report: single semver for the whole toolkit (not per-skill).

#### What to do
1. Create `version.txt` at repo root with initial version (suggest `1.0.0` — the toolkit is functional and used in production; ask user to confirm).
2. Create `CHANGELOG.md` at repo root following [Keep a Changelog](https://keepachangelog.com/) format. Initial entry should summarize the current state (11 skills, review-driven development pipeline, shared references).
3. Update `CLAUDE.md` Versioning section — currently says "No versioning policy." Replace with the actual policy: format (semver in version.txt), display location (skill output headers), changelog location (CHANGELOG.md at root).

#### Scope
- New files: `version.txt`, `CHANGELOG.md`
- Modified: `CLAUDE.md` (Versioning subsection under Current State or dedicated section)

#### Definition of Done
- [ ] `version.txt` exists with a valid semver string
- [ ] `CHANGELOG.md` exists with Keep a Changelog structure and an initial entry
- [ ] `CLAUDE.md` no longer says "No versioning policy" — replaced with actual policy
- [ ] git commit with the initial version

#### Edge cases
- None — this is foundation setup

#### Test scenarios
- **Manual:** `cat version.txt` returns a valid semver; `CHANGELOG.md` renders correctly in GitHub

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3 (needs version.txt to reference), IMPL-4/5/6 (need CHANGELOG.md convention)

---

### IMPL-2: Update shared references for changelog awareness

**Source:** versioning-feature-scope-v1#5
**Severity/Priority:** medium
**Workstream:** A — Infrastructure

#### Context
`references/review-areas.md` area 11 checks for versioning policy but doesn't mention changelog. `references/claude-md-template.md` Versioning section doesn't include changelog guidance. Both need updating so review and bootstrap skills are changelog-aware.

#### What to do
1. In `references/review-areas.md`, area 11 bullet about versioning policy — add changelog check: "CHANGELOG.md exists and is maintained (entries for recent versions). Missing changelog alongside existing versioning policy = low finding."
2. In `references/claude-md-template.md`, Versioning section — add a line for changelog: `- Changelog: CHANGELOG.md at project root, Keep a Changelog format`

#### Scope
- Files: `references/review-areas.md`, `references/claude-md-template.md`

#### Definition of Done
- [ ] Area 11 mentions changelog presence check with severity guidance
- [ ] CLAUDE.md template includes changelog in Versioning section
- [ ] Existing review-areas content not disrupted

#### Edge cases
- Projects without versioning policy should NOT be flagged for missing changelog (changelog check only applies when versioning policy exists)

#### Test scenarios
- **Manual:** Read both files, verify changelog guidance is present and proportionate

#### Dependencies
- Blocked by: none
- Blocks: nothing directly (reference files are read by skills at runtime)

---

### IMPL-3: Add toolkit version display to skill output headers

**Source:** versioning-feature-scope-v1#1
**Severity/Priority:** medium
**Workstream:** B — Skill modifications

#### Context
Skills don't display the toolkit version when invoked. Users can't tell which version produced a given output — whether it's a saved report or an interactive session. Any skill's behavior can change between versions, so all 11 should show the version.

#### What to do
Add a version display instruction to ALL 11 skills. Read `version.txt` from the skills repo root (resolve via `~/.claude/skills/` → follow symlink → parent dir → `version.txt`).

**Report-generating skills** (output saved to `docs/`) — add to report metadata header:
- `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `product-review/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `merge-reviews/SKILL.md`
- Format: `**Toolkit version:** {version}` in the metadata block

**Interactive skills** (output in chat) — display version at the start of execution:
- `kickstart/SKILL.md`, `learn-project/SKILL.md`, `session-wrap-up/SKILL.md`, `latest-changes-review/SKILL.md`
- Format: brief line at the top of output, e.g., `*claude-skills v{version}*`

#### Scope
- Files: all 11 SKILL.md files — add version read + display instruction to each

#### Definition of Done
- [ ] All 11 skills display toolkit version in their output
- [ ] Version is read from `version.txt`, not hardcoded
- [ ] Report skills show version in metadata; interactive skills show it at output start
- [ ] Existing output formats not disrupted (version is additive)

#### Edge cases
- If `version.txt` doesn't exist (e.g., skills used from a fork without version setup) — gracefully skip, don't error

#### Test scenarios
- **Manual:** Invoke a report-generating skill and an interactive skill, verify both display toolkit version

#### Dependencies
- Blocked by: IMPL-1 (version.txt must exist)
- Blocks: nothing

---

### IMPL-4: session-wrap-up: generate/update CHANGELOG.md on version bump

**Source:** versioning-feature-scope-v1#2
**Severity/Priority:** medium
**Workstream:** B — Skill modifications

#### Context
session-wrap-up already has a "Version check" section (Phase 4) that recommends version bumps to the user. But when a bump is approved, it only updates the manifest and commits — no changelog entry is created. The changelog should be updated alongside the version bump.

#### What to do
In `session-wrap-up/SKILL.md`, Phase 4 "Version check" section, after the bump is approved:
1. Read existing `CHANGELOG.md` (or create if missing and versioning policy exists).
2. Add a new version entry at the top of the changelog with:
   - Version number and date
   - Summary of changes from this session (use the session's implementation summary, not raw commit messages)
   - Categorized as Added/Changed/Fixed/Removed per Keep a Changelog convention
3. Include CHANGELOG.md in the version bump commit.

Keep it proportional — session-wrap-up already knows what changed (it has conversation context). Don't over-engineer the changelog entry generation. A few bullet points per category is enough.

#### Scope
- Files: `session-wrap-up/SKILL.md` — extend Phase 4 version check section

#### Definition of Done
- [ ] session-wrap-up generates a changelog entry when version bump is approved
- [ ] Entry follows Keep a Changelog format (version, date, categorized changes)
- [ ] CHANGELOG.md included in the version bump commit
- [ ] Graceful handling if CHANGELOG.md doesn't exist (create it)

#### Edge cases
- First version bump ever (CHANGELOG.md doesn't exist) — create with initial + current entry
- User declines bump — no changelog update
- No code changes in session — no changelog needed even if bump happens (unlikely edge case)

#### Test scenarios
- **Manual:** Run session-wrap-up on a project with versioning, approve bump, verify CHANGELOG.md has new entry

#### Dependencies
- Blocked by: none (works independently, references CHANGELOG.md convention)
- Blocks: nothing

---

### IMPL-5: kickstart: create CHANGELOG.md for new projects

**Source:** versioning-feature-scope-v1#3
**Severity/Priority:** medium
**Workstream:** B — Skill modifications

#### Context
kickstart already sets up versioning (Phase 0c interview, Phase 1 version constant). But it doesn't create CHANGELOG.md. New projects should get a changelog from day one if they have a versioning policy.

#### What to do
In `kickstart/SKILL.md`, Phase 1 (code generation), after the version constant setup:
1. Create `CHANGELOG.md` with Keep a Changelog structure.
2. Add initial entry: version from the just-created manifest, "Initial release" with key features listed.
3. Add CHANGELOG.md to the generated files checklist in kickstart's output summary.

Small addition — just creating the file alongside other project scaffolding.

#### Scope
- Files: `kickstart/SKILL.md` — add CHANGELOG.md to Phase 1 generated files

#### Definition of Done
- [ ] kickstart creates CHANGELOG.md when setting up a project with versioning policy
- [ ] Initial entry has version, date, and "Initial release" summary
- [ ] CHANGELOG.md listed in kickstart's output file checklist

#### Edge cases
- User declines versioning in Phase 0c interview — no CHANGELOG.md created

#### Test scenarios
- **Manual:** Run kickstart, confirm versioning, verify CHANGELOG.md exists with initial entry

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: start-impl: append changelog entries after implementation

**Source:** versioning-feature-scope-v1#4
**Severity/Priority:** medium
**Workstream:** B — Skill modifications

#### Context
start-impl already has a "Version bump" phase post-implementation. If the bump is approved, changelog should be updated with what was implemented — the impl-guide cards provide a natural source for the entry content.

#### What to do
In `start-impl/SKILL.md`, "Version bump" section, after bump approval:
1. Read the implementation report (which cards were completed, what changed).
2. Generate a changelog entry summarizing the implementation round.
3. Categorize by Added/Changed/Fixed based on card nature.
4. Update CHANGELOG.md and include in the bump commit.

Pattern mirrors IMPL-4 (session-wrap-up). Keep the logic proportional — the implementation report already has the summary.

#### Scope
- Files: `start-impl/SKILL.md` — extend version bump section

#### Definition of Done
- [ ] start-impl generates changelog entry when version bump is approved post-implementation
- [ ] Entry references implemented cards or summarizes changes
- [ ] CHANGELOG.md updated and committed with version bump

#### Edge cases
- Partial implementation (some cards skipped) — only include completed cards in changelog
- No version bump approved — no changelog update

#### Test scenarios
- **Manual:** Run start-impl, approve bump, verify CHANGELOG.md has implementation summary

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Version and changelog display mechanism

**Source:** versioning-feature-scope-v1#7
**Severity/Priority:** low
**Workstream:** B — Skill modifications

#### Context
No way to view the toolkit version or changelog from CLI. Users should be able to check what version they're running and what changed.

#### What to do
This is toolkit-specific (not for target projects). Two approaches, pick the simpler one:

**Option A (recommended):** Add a note to `README.md` that `cat ~/.claude/skills/*/version.txt` or similar shows the version, and CHANGELOG.md is in the repo root. No new skill needed — the toolkit is small enough that this is sufficient.

**Option B:** Create a lightweight info display. When a user asks "what version of the skills am I running?" or similar, Claude can read version.txt and CHANGELOG.md directly. No special skill needed — Claude Code can already do this.

Given the toolkit is markdown-only with no runtime: document the convention in README.md. Don't create a new skill for something `cat` can do.

#### Scope
- Files: `README.md` — add a "Versioning" section with version check and changelog location

#### Definition of Done
- [ ] README.md documents how to check toolkit version and where changelog lives
- [ ] Instructions are simple (no new tooling)

#### Edge cases
- None

#### Test scenarios
- **Manual:** Follow README instructions, verify version is displayed

#### Dependencies
- Blocked by: IMPL-1 (version.txt and CHANGELOG.md must exist)
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| version.txt as toolkit version source | IMPL-1 | `version.txt` (repo root) | IMPL-3 (all 11 skills) |
| CHANGELOG.md maintenance convention | IMPL-1 | `CHANGELOG.md` (repo root) | IMPL-4, IMPL-5, IMPL-6 |
| Changelog check in reviews | IMPL-2 | `references/review-areas.md` | All review skills (area 11) |

**Note:** IMPL-1 creates both patterns. IMPL-3 through IMPL-7 consume them. IMPL-1 must complete before IMPL-3 and IMPL-7 execute; other cards are independent.

---

## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: Infrastructure** — IMPL-1, IMPL-2 — files: `version.txt`, `CHANGELOG.md`, `CLAUDE.md`, `references/review-areas.md`, `references/claude-md-template.md` — complexity: S
- **Agent 2 — Workstream B: Skill modifications** — IMPL-4, IMPL-5, IMPL-6 — files: `session-wrap-up/SKILL.md`, `kickstart/SKILL.md`, `start-impl/SKILL.md` — complexity: M

### Round 2 (after Round 1)
- **Agent 3 — Workstream B continued** — IMPL-3, IMPL-7 — requires: IMPL-1 (version.txt exists) + IMPL-4,5,6 complete (no SKILL.md conflicts) — files: all 11 SKILL.md files, `README.md` — complexity: M

### Round 3 (sequential) — Integration
- Verify all changes together, check cross-references, ensure no broken symlink paths

| Round | Agents | Cards | Complexity | Dependencies |
|-------|--------|-------|------------|--------------|
| 1     | 2 parallel | IMPL-1,2 + IMPL-4,5,6 | S + M | none |
| 2     | 1 | IMPL-3, IMPL-7 | M | Round 1 (IMPL-1 for version.txt, IMPL-4,5,6 for no SKILL.md conflicts) |
| 3     | 1 sequential | integration | S | Round 2 |

---

## NEXT STEP

Run `/start-impl` in a **new session** to execute this guide. Review the cards first — adjust priorities, remove or modify cards as needed. Fresh context ensures the implementing agents read current code without planning-phase assumptions.
