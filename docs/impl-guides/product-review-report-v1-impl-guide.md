# Implementation Guide — Product Review v1 + Code Review v1 (merged)

**Sources:**
- `docs/audits/product-review-report-v1.md` (8 gaps + 8 proposals)
- `docs/audits/code-review-report-v1.md` (4 findings)
**Generated:** 2026-04-03
**Cards:** 20
**Phases:** Phase 1 (quick wins) → Phase 2 (medium) → Phase 3 (large)

---

## Implementation Cards

---

### IMPL-1: install.sh post-install verification

**Source:** product-review-report-v1.md#gap-1
**Severity/Priority:** low
**Workstream:** A — install.sh & infrastructure

#### Context
`install.sh` creates symlinks but only prints per-skill status. No verification that symlinks actually resolve back to valid SKILL.md files. A broken symlink (e.g., moved repo) passes silently.

#### What to do
1. After the symlinking loop, add a verification pass: resolve each symlink in `$SKILLS_DIR` that points into this repo, verify the target SKILL.md exists and is readable.
2. Print a summary line listing all successfully installed skill names: `Installed 10 skills: kickstart, learn-project, ...`
3. If any symlink is broken, print a warning with the skill name and target path.

#### Scope
- Files: `install.sh`

#### Definition of Done
- [ ] Running `install.sh` prints a summary with skill names
- [ ] Broken symlinks are detected and warned about
- [ ] Existing idempotent behavior preserved

#### Edge cases
- Symlink exists but target dir was deleted (broken symlink)
- Non-symlink directory in skills dir (already handled — skip)

#### Test scenarios
- **Manual:** Run install.sh, verify summary output lists all 10 skills
- **Manual:** Move a skill dir, run install.sh, verify warning for broken link

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: install.sh selective installation

**Source:** product-review-report-v1.md#gap-2
**Severity/Priority:** low
**Workstream:** A — install.sh & infrastructure

#### Context
`install.sh` always installs all skills. No way to install a subset (e.g., only review skills). Low-priority — most users want all skills.

#### What to do
1. Accept optional skill names as positional arguments: `./install.sh kickstart learn-project`
2. If arguments provided — install only those skills. If no arguments — install all (current behavior).
3. Validate that each argument corresponds to a directory with SKILL.md.

#### Scope
- Files: `install.sh`

#### Definition of Done
- [ ] `./install.sh` with no args installs all (backward compatible)
- [ ] `./install.sh kickstart learn-project` installs only those two
- [ ] Invalid skill name prints error and skips

#### Edge cases
- User passes a name that doesn't match any skill dir

#### Test scenarios
- **Manual:** `./install.sh kickstart` — only kickstart linked
- **Manual:** `./install.sh nonexistent` — error message, nothing linked

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Add `set -u` to shell scripts

**Source:** code-review-report-v1.md#3
**Severity/Priority:** 💡 low
**Workstream:** A — install.sh & infrastructure

#### Context
Both `install.sh` (line 8) and `uninstall.sh` (line 5) use `set -e` but not `set -u`. Without `-u`, undefined variables silently expand to empty strings. Currently all variables are defined, so this is preventive hardening for future edits.

#### What to do
1. Change `set -e` to `set -eu` in both `install.sh` and `uninstall.sh`.

#### Scope
- Files: `install.sh`, `uninstall.sh`

#### Definition of Done
- [ ] Both scripts have `set -eu`
- [ ] Both scripts still run successfully (`./install.sh` and `./uninstall.sh`)

#### Edge cases
- Verify no unquoted `$variable` usage that could break with `-u`. Current code only uses `$SKILLS_DIR`, `$REPO_DIR`, `$skill`, `$skill_name`, `$target`, `$installed`/`$removed`, `$link_target` — all assigned before use.

#### Test scenarios
- **Manual:** Run `./install.sh` then `./uninstall.sh` — both complete without errors.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: References symlink validation

**Source:** product-review-report-v1.md#gap-7
**Severity/Priority:** low
**Workstream:** A — install.sh & infrastructure

#### Context
Each skill dir has a `references -> ../references` symlink. If broken, skills silently skip shared content. No validation exists.

#### What to do
1. In install.sh, after the skill symlinking loop, add a references check: for each installed skill dir, verify that `references` symlink exists and resolves to a directory containing the expected files (review-areas.md, claude-md-template.md, etc.).
2. Print warnings for any broken or missing references symlinks.

#### Scope
- Files: `install.sh`

#### Definition of Done
- [ ] install.sh checks references symlink in each skill dir
- [ ] Broken/missing symlinks produce a warning
- [ ] Warning lists the affected skill name

#### Edge cases
- Skill dir doesn't need references (none currently, but future-proof with a soft check)

#### Test scenarios
- **Manual:** Remove a references symlink, run install.sh, verify warning

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: Extend .gitignore with common editor/OS artifacts

**Source:** code-review-report-v1.md#4
**Severity/Priority:** 💡 low
**Workstream:** A — install.sh & infrastructure

#### Context
`.gitignore` only has `*.skill` and `.DS_Store`. Contributors using common editors could accidentally commit swap files or IDE directories.

#### What to do
1. Add common editor and OS artifacts to `.gitignore`: `*.swp`, `*~`, `.idea/`, `.vscode/`, `Thumbs.db`, `*.bak`.

#### Scope
- Files: `.gitignore`

#### Definition of Done
- [ ] `.gitignore` covers common editor artifacts (`*.swp`, `*~`, `.idea/`, `.vscode/`, `Thumbs.db`)

#### Edge cases
- None.

#### Test scenarios
- **Manual:** `git status` should not show any newly ignored tracked files.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: latest-changes-review --save flag

**Source:** product-review-report-v1.md#gap-3
**Severity/Priority:** low
**Workstream:** B — Skill quick patches

#### Context
`latest-changes-review` outputs to chat only. Sometimes a fast review surfaces something significant enough to persist. Currently no mechanism to save it.

#### What to do
1. Add `save` (or `--save`) as a recognized argument in the SKILL.md scope detection table.
2. When `save` is present alongside other scope args: run the review normally, then save the output to `docs/audits/latest-changes-review-{date}.md` instead of (or in addition to) chat.
3. Update the description frontmatter to mention the save option.
4. Update the GUIDELINES section — note that `--save` makes it a persisted record.

#### Scope
- Files: `latest-changes-review/SKILL.md`

#### Definition of Done
- [ ] `save` argument is documented in the scope detection table
- [ ] Instructions tell Claude to save output to `docs/audits/` when flag is present
- [ ] File naming uses date to avoid collisions
- [ ] Description frontmatter updated

#### Edge cases
- `save` combined with other args (e.g., `/latest-changes-review 5 save`)

#### Test scenarios
- **Manual:** Run `/latest-changes-review save` — verify file created in docs/audits/

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: impl-guide proposal filter

**Source:** product-review-report-v1.md#gap-5
**Severity/Priority:** medium
**Workstream:** B — Skill quick patches

#### Context
impl-guide consumes the entire report — all findings/proposals become cards. Known Issue in CLAUDE.md. User must manually edit the report to exclude proposals before running. Adding `include:`/`exclude:` argument would eliminate this friction.

#### What to do
1. In the INPUT section of impl-guide/SKILL.md, add filter argument syntax: `include:1,3,5` or `exclude:2,4` after the report path.
2. Numbers refer to the proposal/finding numbers in the source report.
3. In Step 1 (Parse), add a filtering step: if include/exclude is present, filter the findings list before generating cards.
4. Update the description frontmatter to mention the filter option.

#### Scope
- Files: `impl-guide/SKILL.md`

#### Definition of Done
- [ ] `include:` and `exclude:` arguments documented in INPUT section
- [ ] Step 1 has a filtering instruction
- [ ] Description frontmatter updated
- [ ] Known Issue in CLAUDE.md can be closed

#### Edge cases
- Both include and exclude provided — error, pick one
- Number doesn't match any finding — warn and skip

#### Test scenarios
- **Manual:** Run `/impl-guide report.md include:1,3` — verify only those proposals become cards

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: session-wrap-up allowlist delta view

**Source:** product-review-report-v1.md#gap-6
**Severity/Priority:** low
**Workstream:** B — Skill quick patches

#### Context
Phase 4 of session-wrap-up proposes allowlist entries but shows the full proposed settings block. User can't easily see what's new vs what already exists.

#### What to do
1. In session-wrap-up/SKILL.md Phase 4, add an instruction: before displaying proposed settings, read existing `.claude/settings.json` (if it exists), diff against proposed, and show only the delta — "Adding N new entries: ..." with the specific new lines.
2. If no existing settings.json — show full block as today (everything is new).

#### Scope
- Files: `session-wrap-up/SKILL.md`

#### Definition of Done
- [ ] Phase 4 instructions include a diff step
- [ ] Delta format shows only new entries when existing settings exist
- [ ] Full block shown when no prior settings exist

#### Edge cases
- settings.json exists but has different structure
- Proposed entries already exist (nothing to add)

#### Test scenarios
- **Manual:** Run session-wrap-up with existing settings.json — verify only new entries shown

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-9: Remove duplicate trigger phrase in impl-verify

**Source:** code-review-report-v1.md#2
**Severity/Priority:** 💡 low
**Workstream:** B — Skill quick patches

#### Context
`impl-verify/SKILL.md` frontmatter line 9 has "check implementation" appearing twice in the trigger phrases list.

#### What to do
1. Remove the second occurrence of "check implementation" from the `description` field in `impl-verify/SKILL.md` frontmatter.

#### Scope
- Files: `impl-verify/SKILL.md`

#### Definition of Done
- [ ] "check implementation" appears exactly once in impl-verify frontmatter
- [ ] YAML frontmatter remains valid

#### Edge cases
- None.

#### Test scenarios
- **Manual:** Read the frontmatter — no duplicate phrases.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-10: start-impl dry-run mode

**Source:** product-review-report-v1.md#proposal-8
**Severity/Priority:** P2 — easy win (low impact, low effort)
**Workstream:** B — Skill quick patches

#### Context
start-impl jumps straight to implementation. User can review the impl-guide, but can't see how start-impl will actually execute it (resolved dependencies, agent assignments, round structure). A dry-run showing the execution plan without implementing would add confidence.

#### What to do
1. In start-impl/SKILL.md, add `dry-run` as a recognized argument.
2. When `dry-run` is present: run the "BEFORE YOU START" steps (read guide, read report, read CLAUDE.md, scan for root causes), then print the execution plan with resolved details (rounds, agents, cards, file scopes, merged cards) and stop.
3. Do NOT run tests, launch agents, or modify any files.
4. Update description frontmatter.

#### Scope
- Files: `start-impl/SKILL.md`

#### Definition of Done
- [ ] `dry-run` argument documented in INPUT section
- [ ] Dry-run executes BEFORE YOU START steps only
- [ ] Prints resolved execution plan with agent assignments
- [ ] Does not modify any files or run tests
- [ ] Description frontmatter updated

#### Edge cases
- `dry-run` combined with a specific guide path

#### Test scenarios
- **Manual:** Run `/start-impl dry-run` — verify plan printed, no code changes

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-11: extended-code-review progress feedback

**Source:** product-review-report-v1.md#gap-4
**Severity/Priority:** medium
**Workstream:** C — extended-code-review enhancements

#### Context
When extended-code-review launches parallel agents (>10 source files), the user sees nothing until all agents complete. Known Issue in CLAUDE.md.

#### What to do
1. In the "Execution strategy" section of extended-code-review/SKILL.md, after each agent completes, instruct the lead to print a progress message: `"[Progress] Areas {X-Y} complete ({N} findings). Merging..."`.
2. After all agents complete and merging is done, print: `"[Progress] All areas reviewed. Assembling report..."`.
3. Same pattern for redo-code-review/SKILL.md (uses the same parallel agent approach).

Follow the pattern: start-impl already has per-workstream status tracking — adapt that style.

#### Scope
- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`

#### Definition of Done
- [ ] Progress messages defined in both skills' parallel execution sections
- [ ] Messages show which areas completed and finding count
- [ ] Known Issue in CLAUDE.md can be closed

#### Edge cases
- Sequential mode (<10 files) — no progress messages needed (already sequential)

#### Test scenarios
- **Manual:** Run extended-code-review on a project with >10 files, verify progress messages appear

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-12: Partial / selective review

**Source:** product-review-report-v1.md#proposal-5
**Severity/Priority:** P1 — strategic (medium impact, medium effort)
**Workstream:** C — extended-code-review enhancements

#### Context
Full 24-area audit is heavy and fills context. Sometimes user only cares about specific areas or a specific directory. No way to scope the review currently.

#### What to do
1. In extended-code-review/SKILL.md, add argument syntax in the description and input section: `areas:1,5,7` and/or `path:src/api/`
2. `areas:` filters which review areas to run (by number from review-areas.md)
3. `path:` limits the codebase scan to specific directories
4. When filters are present, skip the parallel agent strategy (fewer areas = no need for parallel) and run sequentially.
5. Output format stays the same — just fewer areas in the report.
6. Update redo-code-review similarly (same argument syntax).

#### Scope
- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`

#### Definition of Done
- [ ] `areas:` and `path:` arguments documented in both skills
- [ ] Filtered review runs only specified areas/paths
- [ ] Sequential execution when filtered (no agents for partial review)
- [ ] Report format unchanged, just fewer areas
- [ ] Description frontmatter updated with new argument syntax

#### Edge cases
- Invalid area number — warn and skip
- `path:` doesn't match any files — inform and stop
- Both `areas:` and `path:` combined — scope to intersection

#### Test scenarios
- **Manual:** Run `/extended-code-review areas:1,5` — verify only areas 1 and 5 reviewed

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-13: CLAUDE.md template monorepo guidance

**Source:** product-review-report-v1.md#gap-8
**Severity/Priority:** medium
**Workstream:** D — Templates & new skills

#### Context
`references/claude-md-template.md` assumes a single project root. Multi-service repositories (monorepos) need guidance on CLAUDE.md structure. Known Issue in CLAUDE.md.

#### What to do
1. Read `references/claude-md-template.md` in full.
2. Add a "Monorepo / Multi-Service" section after the main template content (or as a subsection of Project Structure).
3. Cover: root CLAUDE.md for shared conventions + per-service CLAUDE.md for service-specific patterns. Recommend keeping one root CLAUDE.md with service sections rather than splitting, unless services are truly independent repos.
4. Keep it proportional — 10-15 lines of guidance, not a full monorepo manifesto.

#### Scope
- Files: `references/claude-md-template.md`

#### Definition of Done
- [ ] Monorepo section added to template
- [ ] Guidance covers single vs split CLAUDE.md decision
- [ ] Known Issue in CLAUDE.md can be closed

#### Edge cases
- Projects with 20+ services — at some point per-service CLAUDE.md is necessary

#### Test scenarios
- **Manual:** Verify the new section reads well and doesn't bloat the template

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-14: Changelog generation skill

**Source:** product-review-report-v1.md#proposal-3
**Severity/Priority:** P1 — easy win (medium impact, low effort)
**Workstream:** D — Templates & new skills

#### Context
The toolkit tracks changes across sessions (CLAUDE.md updates, versioning, git history) but doesn't synthesize this into a user-facing changelog. Natural complement to session-wrap-up and versioning policy.

#### What to do
1. Create a new skill: `changelog/SKILL.md`
2. Input: optional argument for range (e.g., `v1.0.0..v2.0.0`, `last-week`, or two commit SHAs). Default: since last tag or last 20 commits.
3. Procedure: read git log for the range, read CLAUDE.md changes (if tracked in commits), group by type (feat/fix/chore/docs), generate markdown changelog.
4. Output: display in chat + save to `CHANGELOG.md` at project root (append to existing or create new).
5. Follow existing skill patterns: YAML frontmatter, trigger phrases, references symlink.

#### Scope
- New files: `changelog/SKILL.md`, `changelog/references -> ../references`

#### Definition of Done
- [ ] `changelog/SKILL.md` with valid frontmatter
- [ ] Accepts range argument with sensible default
- [ ] Generates grouped changelog from git history
- [ ] Saves to CHANGELOG.md
- [ ] README and CLAUDE.md updated

#### Edge cases
- No tags in repo — fall back to commit count
- Merge commits vs squash commits — handle both

#### Test scenarios
- **Manual:** Run `/changelog` on a project with tagged releases — verify grouped output

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-15: Skill catalog / discovery command

**Source:** product-review-report-v1.md#proposal-4
**Severity/Priority:** P1 — easy win (medium impact, low effort)
**Workstream:** D — Templates & new skills

#### Context
User must remember skill names or check README. No built-in discovery beyond Claude Code's fuzzy matching. A `/skills` command would list all installed skills with descriptions and the pipeline diagram.

#### What to do
1. Create a new skill: `skill-catalog/SKILL.md`
2. Procedure: scan `~/.claude/skills/` for all installed skills, read each SKILL.md frontmatter, extract name + first line of description.
3. Output: formatted table of skills with names and one-line descriptions, plus the pipeline diagram from README.
4. Keep it lightweight — this is a reference command, not analysis.

#### Scope
- New files: `skill-catalog/SKILL.md`, `skill-catalog/references -> ../references`

#### Definition of Done
- [ ] `skill-catalog/SKILL.md` with valid frontmatter and trigger phrases (`/skills`, `/skill-catalog`, "list skills", "show skills", "what skills")
- [ ] Lists all installed skills with name and description
- [ ] Shows pipeline diagram
- [ ] README and CLAUDE.md updated

#### Edge cases
- Skills from other repos installed alongside claude-skills (show all, not just ours)

#### Test scenarios
- **Manual:** Run `/skills` — verify all 10+ skills listed with descriptions

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-16: Complete README "Adding a New Skill" section

**Source:** code-review-report-v1.md#1
**Severity/Priority:** ⚠️ medium
**Workstream:** D — Templates & new skills

#### Context
README.md lines 156-164 tell contributors to `mkdir`, create SKILL.md, and run `install.sh` — but omit three critical steps (references symlink, README update, CLAUDE.md update). The complete checklist exists in CLAUDE.md's "After implementing" section but isn't mirrored here.

#### What to do
1. Replace the "Adding a New Skill" section in README.md with a full checklist that includes:
   - Create directory + SKILL.md (already there)
   - Create `references -> ../references` symlink
   - Run `./install.sh`
   - Update README.md (skills table + pipeline diagram if applicable)
   - Update CLAUDE.md (skill count in Current State, Key Modules table)
   - Verify no overlap with existing skills
2. Keep it concise — a numbered list, not paragraphs.
3. Reference CLAUDE.md's "When Writing New Code" section as the canonical checklist.

#### Scope
- Files: `README.md`

#### Definition of Done
- [ ] README "Adding a New Skill" section includes all steps from CLAUDE.md "After implementing"
- [ ] References symlink step is explicitly mentioned
- [ ] Section remains concise (checklist, not prose)

#### Edge cases
- None — documentation fix.

#### Test scenarios
- **Manual:** Follow the README checklist for a hypothetical skill — every step should be actionable.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-17: Skill self-test framework

**Source:** product-review-report-v1.md#proposal-1
**Severity/Priority:** P0 — strategic (high impact, medium effort)
**Workstream:** E — Self-test framework

#### Context
No way to validate that skills produce expected output structure. Editing a skill can silently break frontmatter, reference resolution, or output format. As the toolkit grows (10 skills, 6 shared references), regression risk compounds.

#### What to do
1. Create a `tests/` directory at repo root.
2. Write a bash test script (`tests/test-skills.sh`) that validates:
   - Every skill dir has a valid SKILL.md with `name` and `description` in YAML frontmatter
   - Every skill dir has a `references` symlink that resolves
   - All 6 expected files exist in `references/`
   - `install.sh` runs without error
   - Symlinks in `~/.claude/skills/` resolve to valid SKILL.md files
3. Consider a structural test: parse each SKILL.md frontmatter with a simple grep/awk check (name field present, description field present).
4. Add a `## Testing` section to README.md explaining how to run tests.

This is structural validation, not functional testing (can't test Claude's output). Focus on catching broken references, missing frontmatter, and dead symlinks.

#### Scope
- New files: `tests/test-skills.sh`

#### Definition of Done
- [ ] `tests/test-skills.sh` exists and is executable
- [ ] Validates frontmatter, references, symlinks for all skills
- [ ] All checks pass on current repo state
- [ ] README.md updated with testing instructions

#### Edge cases
- Running tests without prior install.sh (should handle gracefully)

#### Test scenarios
- **Manual:** Run test script — all checks pass
- **Manual:** Break a frontmatter field — test catches it

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-18: Skill composition / workflow templates

**Source:** product-review-report-v1.md#proposal-2
**Severity/Priority:** P1 — strategic (high impact, high effort)
**Workstream:** F — Skill composition

#### Context
User must manually run skills one by one, remembering the next step. README documents common sequences but they're not actionable. A workflow command would reduce friction for the most common sequences.

#### What to do
1. Create a new skill: `workflow/SKILL.md`
2. Define 3-4 built-in workflow templates as named sequences:
   - `review-and-plan`: extended-code-review → impl-guide
   - `full-cycle`: extended-code-review → impl-guide → start-impl → impl-verify
   - `product-cycle`: product-review → impl-guide → start-impl → impl-verify
   - `quick-improve`: latest-changes-review → (if findings) → session-wrap-up
3. The skill should NOT auto-invoke other skills (pipeline is user-driven — this is by design). Instead, it should: display the sequence, run the first skill, and after completion suggest the next step with the exact command.
4. Essentially a guided checklist — tracks where the user is in the workflow and prompts the next step.
5. Add to README pipeline section, update CLAUDE.md skill count.

#### Scope
- New files: `workflow/SKILL.md`, `workflow/references -> ../references`

#### Definition of Done
- [ ] `workflow/SKILL.md` with valid frontmatter and trigger phrases
- [ ] 3-4 named workflow templates defined
- [ ] Each template shows the sequence and guides through it step by step
- [ ] Does NOT auto-invoke skills — suggests next command
- [ ] README and CLAUDE.md updated

#### Edge cases
- User wants to skip a step in the workflow
- User is mid-workflow and wants to switch to a different one

#### Test scenarios
- **Manual:** Run `/workflow review-and-plan` — verify it runs extended-code-review and then suggests impl-guide

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-19: Report comparison view

**Source:** product-review-report-v1.md#proposal-6
**Severity/Priority:** P2 — quality of life (medium impact, medium effort)
**Workstream:** G — Advanced features

#### Context
redo-code-review shows delta in a single report but doesn't provide a focused side-by-side view of area-by-area rating changes over time. For tracking trends across multiple review iterations, a dedicated comparison would help.

#### What to do
1. Create a new skill: `report-compare/SKILL.md`
2. Input: two report paths (e.g., `/report-compare v1.md v2.md`)
3. Procedure: parse both reports, extract per-area ratings, compare findings by area, identify new/resolved/unchanged findings.
4. Output: comparison table showing rating changes per area, new findings, resolved findings, persistent findings.
5. Keep lightweight — this is a diff view, not a new review.

#### Scope
- New files: `report-compare/SKILL.md`, `report-compare/references -> ../references`

#### Definition of Done
- [ ] Accepts two report paths as arguments
- [ ] Outputs area-by-area rating comparison
- [ ] Shows new vs resolved vs persistent findings
- [ ] README and CLAUDE.md updated

#### Edge cases
- Reports from different projects or incompatible formats
- Reports with different area counts (e.g., one includes LLM areas, other doesn't)

#### Test scenarios
- **Manual:** Compare code-review-report-v1 with v2 — verify rating delta table

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-20: Custom review areas

**Source:** product-review-report-v1.md#proposal-7
**Severity/Priority:** P2 — strategic (medium impact, high effort)
**Workstream:** G — Advanced features

#### Context
Domain-specific concerns (HIPAA compliance, accessibility AA, i18n) don't fit standard 24 areas. No plugin-like extension point for user-defined review areas.

#### What to do
1. Define a convention: if a project has `docs/custom-review-areas.md` (or a path configured in CLAUDE.md), extended-code-review appends those areas to the standard 24.
2. Custom area format: same structure as entries in `references/review-areas.md` — area number (starting at 25), name, description, what to check.
3. In extended-code-review/SKILL.md and redo-code-review/SKILL.md, add a step: check for custom areas file, if found, append to the area list.
4. Custom areas always run sequentially (no parallel agent grouping — too unpredictable).

#### Scope
- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`
- Convention: `docs/custom-review-areas.md` in target projects

#### Definition of Done
- [ ] Convention for custom areas file documented
- [ ] Review skills detect and include custom areas
- [ ] Custom areas numbered from 25+
- [ ] CLAUDE.md updated with custom areas convention

#### Edge cases
- Custom area conflicts with built-in area name
- Malformed custom area file

#### Test scenarios
- **Manual:** Create a custom-review-areas.md with one area, run extended-code-review, verify area 25 appears in report

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Structural test script for skills | IMPL-17 | `tests/test-skills.sh` | All future skill development |
| Custom review areas convention | IMPL-20 | `docs/custom-review-areas.md` (in target projects) | IMPL-20 only (extended/redo-code-review) |
| Workflow template skill | IMPL-18 | `workflow/SKILL.md` | IMPL-18 only |

**Note:** IMPL-17 creates the test infrastructure — run it before adding new skills (IMPL-14, 15, 18, 19) so new skills can be validated immediately.

---

## Execution plan

### Round 1 (parallel) — Quick wins & medium fixes
- **Agent 1 — Workstream A: install.sh & infrastructure** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5 — files: `install.sh`, `uninstall.sh`, `.gitignore` — complexity: S
- **Agent 2 — Workstream B: Skill quick patches** — IMPL-6, IMPL-7, IMPL-8, IMPL-9, IMPL-10 — files: `latest-changes-review/SKILL.md`, `impl-guide/SKILL.md`, `session-wrap-up/SKILL.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md` — complexity: S
- **Agent 3 — Workstream C: extended-code-review enhancements** — IMPL-11, IMPL-12 — files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` — complexity: M
- **Agent 4 — Workstream D: Templates & new skills** — IMPL-13, IMPL-14, IMPL-15, IMPL-16 — files: `references/claude-md-template.md`, `changelog/SKILL.md`, `skill-catalog/SKILL.md`, `README.md` — complexity: M

### Round 2 (after Round 1) — Large features
- **Agent 5 — Workstream E: Self-test framework** — IMPL-17 — files: `tests/test-skills.sh` — complexity: M
- **Agent 6 — Workstream F: Skill composition** — IMPL-18 — files: `workflow/SKILL.md` — complexity: M
- **Agent 7 — Workstream G: Advanced features** — IMPL-19, IMPL-20 — files: `report-compare/SKILL.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` — complexity: L

### Round 3 (sequential) — Integration
- Update README.md: add new skills to table and pipeline diagram (if not already done by Agent 4)
- Update CLAUDE.md: skill count (10 → 14), close resolved Known Issues (impl-guide filter, progress feedback, monorepo), add new PI entries for new skills
- Run `./install.sh` — verify all new skills install correctly
- If IMPL-17 was implemented: run `tests/test-skills.sh` to validate everything

| Round | Agents | Cards | Complexity | Dependencies |
|-------|--------|-------|------------|--------------|
| 1     | 4 parallel | 12 | S-M | none |
| 2     | 3 parallel | 4 | M-L | Round 1 (Workstream G touches extended-code-review, needs C done) |
| 3     | 1 sequential | integration | S | Round 2 |

### Phasing note

Round 1 maps to **Phase 1** from the product review roadmap (quick wins, <1 day each). Round 2 maps to **Phase 2-3** (medium to large effort). The user should consider whether Round 2 cards are worth implementing now — IMPL-18 (composition), IMPL-19 (comparison), and IMPL-20 (custom areas) are "warto" (nice-to-have) and could be deferred without impacting daily use.
