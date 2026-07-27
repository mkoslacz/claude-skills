# Claude Code & Codex Skills

## Overview
A collection of Claude Code and Codex skills forming a review-driven development toolkit. Skills are installed via symlinks to `~/.claude/skills/` and `~/.codex/skills/` and invoked as slash commands or natural-language triggers.

## Tech Stack
- Format: Markdown (SKILL.md files with YAML frontmatter)
- Installation: Bash scripts (`install.sh`, `uninstall.sh`) creating symlinks for both agents
- Review skills: pure markdown; the optional `brain-memory/setup/` bootstrap additionally uses Bash, jq and local agent CLIs

## Project Structure
```
{skill-name}/
  SKILL.md           # required — skill definition with YAML frontmatter
  references -> ../references  # symlink — makes `references/file.md` resolve inside skill dir
references/          # shared files referenced by multiple skills
  claude-md-template.md  # canonical CLAUDE.md template (kickstart, learn-project, session-wrap-up)
  review-areas.md        # 24-area review checklist (extended-code-review, redo-code-review, latest-changes-review)
  memory-schema.md       # memory types, format, and read/write responsibilities (all skills that touch memory)
  suggested-updates-template.md  # shared format for Suggested CLAUDE.md/Memory Updates in reports
  post-report-apply.md       # shared POST-REPORT procedure for review/verification skills
  quality-feedback-loop.md   # quality tooling: tiers, fast/full split, policy, anti-patterns (all skills touching tests/coverage/mutation)
  baseline-allowlist.md      # tiered non-destructive commands for .claude/settings.json (kickstart, learn-project, session-wrap-up)
  goal-loop.md               # /goal handoff package: goal-doc template, condition string, guardrails (impl-guide --goal)
  lineage-v4.md              # immutable case graph, resolver/linter, preflight/postflight contract
lineage/                     # dependency-free Python implementation used by the shared launcher
docs/
  audits/              # code review and product review reports (versioned v{N})
  impl-guides/         # implementation guides and verification reports
version.txt          # toolkit semver (single source of truth)
CHANGELOG.md         # Keep a Changelog format
install.sh           # symlinks all skills to ~/.claude/skills/ and ~/.codex/skills/
uninstall.sh         # removes only this repo's symlinks from both locations
README.md            # pipeline docs, all 16 skills listed
```

### Key Modules (Skills)

| Skill | Purpose | Reads | Writes |
|-------|---------|-------|--------|
| kickstart | Bootstrap new project from scratch | memory, global memory | CLAUDE.md, code, docs/, .claude/ |
| learn-project | Discover existing project, generate CLAUDE.md | code, README, memory | CLAUDE.md, docs/ dirs |
| extended-code-review | Full 24-area audit | code, CLAUDE.md, memory | docs/audits/, CLAUDE.md |
| redo-code-review | Delta audit vs previous version | code, CLAUDE.md, memory, prev audit | docs/audits/, CLAUDE.md |
| latest-changes-review | Fast review of recent diff only | diff, CLAUDE.md, memory | (chat only) |
| product-review | Product analysis, feature gaps | code, CLAUDE.md, memory | docs/audits/, CLAUDE.md |
| ux-review | UI/UX/data-architecture audit (18 areas, first-run pass, self-delta) | running app, code, CLAUDE.md, memory | docs/audits/, CLAUDE.md |
| conversion-review | E-commerce conversion audit (28 areas, P0/P1, artifact-maturity modes, self-delta) | running product or prototype, code, analytics (optional), CLAUDE.md, memory | docs/audits/, CLAUDE.md |
| legal-review | Consumer-law / data-protection / accessibility / platform-rule audit (24 areas, counsel handoff, self-delta) | running product, published documents, code, CLAUDE.md, memory | docs/audits/, CLAUDE.md |
| vault-review | Quality audit of agent-populated Obsidian vault + bot repair guide | vault (read-only), bot workspace config, memory | bot workspace docs/audits/ + CLAUDE.md |
| brain-memory | Shared operational Obsidian memory across Codex, Claude Code and OpenClaw | local `AI/`, session log, optional MCP | consciously distil → route → prove → record in append-only `AI/Sessions/`; local agent configuration only via explicit bootstrap |
| merge-reviews | Presentation-only merge of explicit code/product/ux/conversion/legal receipts on the lineage graph | exact source receipts + reports + graph | docs/audits/ + detached merge receipt |
| impl-guide | Turn report into implementation cards | report, CLAUDE.md, memory | docs/impl-guides/ |
| start-impl | Execute impl-guide with parallel agents | guide, report, CLAUDE.md, memory | code, CLAUDE.md, docs/impl-guides/ |
| impl-verify | Verify implementation vs plan | code, guide, report, CLAUDE.md, memory | docs/impl-guides/, CLAUDE.md |
| session-wrap-up | End-of-session context preservation | conversation, docs/, CLAUDE.md, brain-memory config | CLAUDE.md, memory, .claude/, vault `AI/` (if configured) |

## Architecture
Each skill is self-contained in its own directory. `SKILL.md` is the only required file. Frontmatter has `name` and `description` fields. The description includes trigger phrases that the target agent uses to match slash commands or requests.

Skills form a pipeline: bootstrap → review → plan → implement → verify → iterate. The review lineage graph (contract: `references/lineage-v4.md`) binds every continued loop to a repo-local append-only record of artifacts/runs, cases, observations, attempts, and immutable refs; `/latest-changes-review` still runs anytime on the current diff only. A ledger written in the recognized pre-hardening V4 format version is archived byte-for-byte through a separate explicit cutover and replaced by a fresh snapshot-based root; it is never repaired in place or continued through its old guide/attempt. An explicit byte-pinned old guide can receive only a detached code/DoD/test assessment after that cutover; it creates no graph authority or closure and cannot start a new plan or attempt.

Shared content lives in top-level `references/` and is referenced by skills via `references/filename.md`. Each skill dir has a `references -> ../references` symlink so the path resolves both in-repo and through the Claude/Codex install symlinks.

### Context Management Flow
Context flows bidirectionally across skills with a clear portability boundary:
- **CLAUDE.md** (in git, shared): project state, conventions, architecture, project decisions, external references — everything a contributor needs. Written by session-wrap-up, start-impl, learn-project, kickstart. Read by all skills.
- **docs/** (in git, shared): full review reports, implementation guides, verification reports — detailed artifacts that would bloat CLAUDE.md.
- **Memory** (local, personal): two layers — **project memory** (`~/.claude/projects/{project}/memory/`, Phase 3) for project-specific user context, **global memory** (`~/.claude/memory/`, Phase 3b) for cross-project user preferences (communication style, decision patterns, universal feedback). Both written only by session-wrap-up. Read by all context-gathering skills. A third layer, **shared brain memory** (the Obsidian vault's `AI/` folder, Phase 3c), is the only one visible outside this client — Codex and the assistant bot read it too; session-wrap-up writes a qualifying V3 receipt directly to the configured local vault via conscious distil → route → record. It skips silently only when `~/.config/brain-memory/config.json` is absent; OpenClaw, MCP, admission capacity, and bot-host availability are not prerequisites.
- **Review skills apply CLAUDE.md updates directly**: review skills (extended-code-review, redo-code-review, impl-verify, product-review, ux-review, conversion-review, legal-review, vault-review) update CLAUDE.md immediately after generating their report — Known Issues, PI additions, pattern changes. The report keeps a "Suggested CLAUDE.md Updates" section as a record of what was changed.
- **"Suggested Memory Updates"**: review skills and start-impl output only user/feedback observations (including anti-patterns) — personal preferences, not project knowledge. Session-wrap-up harvests and applies these.
- **"New Patterns This Guide Introduces"**: impl-guide previews architectural patterns before execution so implementing agents know what foundations to build first.
- **Known Issues lifecycle**: review skills feed observations into stable cases on the lineage graph; start-impl records work only; impl-verify is the only closure gate; redo-code-review can record regression but cannot call absence a fix. This prevents stale tech debt and repeated fixes.
- **Portability rule**: would another contributor or new machine need this? → CLAUDE.md. Is it about the user personally? → memory.

## Key Conventions

### Naming
- Directories: kebab-case matching the skill name
- Skill files: always `SKILL.md` (uppercase)
- Output reports: `docs/audits/` for reviews, `docs/impl-guides/` for implementation; every rerun/revision uses a new immutable artifact ID/digest, never an overwrite

### Skill Structure
- YAML frontmatter: `name` + `description` (with trigger phrases)
- Body: markdown instructions for Claude — procedures, formats, guidelines
- Language: English for skill instructions; operator-facing bootstrap prompts may be Polish
- Shared content in `references/` — skills reference it, don't inline it

### Writing Skills
- Be specific: file paths, commands, formats — not vague instructions
- Include pragmatism notes — don't over-engineer for small projects
- Output format must be defined (markdown template in code block)
- Versioned output files: `v{N}` suffix, auto-increment
- Reference shared files instead of duplicating content
- End with a NEXT STEP section: which skill next + whether new session or current

## When Writing New Code

### Before implementing
- [ ] Read existing skills to understand the pattern
- [ ] Check README.md pipeline diagram for where the skill fits
- [ ] Check `references/` for content that could be shared

### During implementation
- [ ] YAML frontmatter with name + description including trigger phrases
- [ ] Clear procedure (numbered steps)
- [ ] Output format defined in code block
- [ ] Save procedure with versioned file naming
- [ ] Guidelines/tips section at the end

### After implementing
- [ ] Run `./install.sh` to verify symlink creation
- [ ] Update README.md skills table and pipeline diagram
- [ ] Update CLAUDE.md (skill count, Known Issues if relevant)
- [ ] Verify no overlap with existing skills' responsibilities

## Environment & Setup
```bash
git clone https://github.com/mkoslacz/claude-skills.git ~/claude-skills
cd ~/claude-skills
./install.sh    # symlinks all skills to ~/.claude/skills/ and ~/.codex/skills/
./uninstall.sh  # removes only symlinks pointing into this repo, for both clients
```
Review skills have no runtime dependencies or build step. The lineage graph's resolver/linter uses only Python's standard library and has offline `unittest` fixtures. `brain-memory/setup/` is an explicit, tested Bash/JQ bootstrap for local Codex and Claude Code configuration.

## Current State
- 16 skills with bidirectional context management
- 24 review areas (17 core + 7 LLM/agentic, areas 18-24 N/A for non-AI projects)
- Skill instructions are English; the portable brain-memory operator prompt is Polish
- Shared references: claude-md-template.md, review-areas.md, memory-schema.md, suggested-updates-template.md, post-report-apply.md, quality-feedback-loop.md, baseline-allowlist.md, goal-loop.md, lineage-v4.md
- impl-guide has a `--goal` mode that emits a handoff package (goal-doc + completion condition) for Claude Code's built-in `/goal` command — `/goal` then drives the implement → verify → re-plan loop autonomously
- brain-memory has a portable, machine-local bootstrap: `setup.sh --vault <absolute-path>` writes only marked pointer/hook entries, stores `vault_root` under XDG config, keeps MCP status separate, never auto-summarizes an untrusted Claude transcript, and provides V3 records with a semantic summary, delivery state and role-labelled provenance plus opt-in read-only structure and actual-retrieval checks. Its canonical bridge may expose only final `docs/impl-guides` and `docs/audits` as returned opaque artifact handles; it never mirrors or accepts the high-churn OpenClaw workspace stream.
- The review lineage graph is repo-local, content-addressed and append-only: immutable artifacts/runs, stable cases, per-artifact observations, presentation-only merged-review projections, and many-to-many repair attempts. The shared resolver/linter returns `complete` / `ambiguous` / `stale` / `unavailable` / `invalid`, rejects dynamic refs, records manual integration operations, and keeps work, evidence, release, and case outcomes separate. The generic `append` writer emits **ordinary lifecycle records only**: six provenance-establishing event types each have a dedicated writer (`ingest-review`, `register-artifact`, `ingest-merged-review`, `record-integration`, `impl-verify-record`) that runs the one check the graph cannot run for itself immediately before the CAS append. `project-cases` is the graph's only read path for per-case history — attempts with their hypothesis/root-cause digests, the earliest observation, the last ingress `match` — and is read-only. Only impl-verify may emit `verified_resolved`; a V3 vault note is only a pointer receipt. A recognized pre-hardening integration/progress schema gap has one safe route: archive the old ledger byte-for-byte, initialize a fresh current root from a verified snapshot, and run a new root review; never retrofit proof or reuse old guide/attempt authority. The sole non-authoritative exception is a byte-pinned, snapshot-verified detached legacy assessment in impl-verify; it appends no graph event and cannot feed planning or implementation.
- conversion-review is the first skill that audits a **live commercial system** rather than a repo: 28 conversion areas, a KPI tree the skill derives itself from the live product and the code, a P0/P1 tier model with a printed lexicographic ordering rule instead of a composite score, an evidence-tag discipline that bans invented uplift numbers, and a built-in delta mode (no `redo-` sibling). Since 1.13.0 it also carries an **artifact-maturity axis** (LIVE / STAGING / PROTOTYPE) orthogonal to the evidence mode, and it scores money only — regulatory exposure leaves as non-blocking side-notes for `/legal-review`
- ux-review covers UI, UX and client-side data architecture over **both** the running app and its source: 18 areas, a first-run pass with a consult log, a Screen Job Map as the referent for attention and space findings, stable `UX-nn` IDs and a built-in delta mode
- legal-review is the newest skill and the only one whose deliverable is explicitly **not** a verdict: 24 areas across consumer law, data protection, accessibility and platform rules, a jurisdiction matrix built before the first check, an `Exposure` × `Confidence` model where `open` confidence demotes severity but `transposition-dependent` does not, and a report that splits into "fix now — engineering" and a one-page "ask counsel" table. Hard bans on invented articles, fine figures, drafted clauses and roadmap instruments as findings
- Skill ownership is fenced explicitly: product-review asks *does this capability exist*, conversion-review *what does it cost at this funnel step*, ux-review *can the user understand and operate this*, legal-review *is it permitted, and what exactly is the question for counsel*, extended-code-review *is the implementation sound*
- `lineage/` is six modules: `model.py` (events, projection, writers), `ingress.py` (review and merge admission), `resolver.py`, `snapshot.py`, `locator.py` (canonical document-locator parsing and ref binding), `projection.py` (the read-only `project-cases` path), plus `cli.py` and `legacy_bootstrap.py`. Dependency-free stdlib, 143 offline `unittest` tests
- Versioning: semver in `version.txt` at repo root, changelog in `CHANGELOG.md` (Keep a Changelog format)

## Known Issues & Tech Debt

All thirteen v3 cases are **still open**. Each now carries exactly one attempt
(`artifact_v3_plan_20260727`, integrated 2026-07-27) and every attempt stands at
`work_state: implemented`, `evidence_state: unverified`. **Implemented is not
fixed.** Only `/impl-verify` on this exact guide + attempt + verified ref set can
move any of them to `verified_resolved`, and until it runs, each line below
still describes an open problem. Case IDs are authority; the `CR-` keys are
report-local. Read attempt history with
`python3 references/lineage-v4.py project-cases --root . --case-id {case_id}`,
never from this file.

- Generic `append` writes every privileged event except verification closure — `project_registered`, `repository_registered`, `review_ingested`, `review_merged`, `artifact_registered`, `integration_recorded` are all hand-writable. Demonstrated, not inferred: the v3 movement record was written this way — `case_fcbca89741168f5c346e6e68` — critical — attempt `attempt_v3_wsb_20260727`, unverified. The refusal landed one layer out from where the finding located it, in `append_lifecycle_event` (the CLI `append` route) rather than `append_event`, because refusing there breaks ~60 baseline tests built through `tests/lineage_test_support.py`. Whether that satisfies the finding is the verification's call
- Ingress validates the caller's frontier then appends against re-read heads, so an event landing in between is silently accepted — `case_c68a0318943ba1f644159199` — critical — attempt `attempt_v3_wsa_20260727`, unverified. The card's "single locked transaction" was delivered as a CAS property, not one lock: `init_ledger` and `_append_event` each take `flock`, so an outer lock self-deadlocks
- `init_ledger` runs before finding validation, so malformed input returns `appended: false` yet leaves bootstrap events behind — `case_90ded47282637a0fc9000cb4` — critical — attempt `attempt_v3_wsa_20260727`, unverified
- Artifact finalization order is contradictory across the three pipeline skills, and `impl-guide/SKILL.md` was not executable — it prescribed `register-artifact` before the `run_recorded` its own artifact resolves. The order proven to work is **run → register-artifact → dependent event** — `case_800bf52e2ea77617c8e0ac57` — medium — attempt `attempt_v3_wsd_20260727`, unverified
- `expected_graph_heads` defaulted to `GENESIS` at the ingest entry point while the preflight beside it required an explicit value — `case_cbc040022b42b4ea238c4a39` — medium — attempts `attempt_v3_wsa_20260727` (ingress half) + `attempt_v3_wsg_20260727` (reference wording), unverified
- `document_ref` is syntax-checked only; nothing binds its embedded revision to the admitted ref set — `case_fc74fd0276d61a22b0baf5e2` — medium — attempts `attempt_v3_wsa_20260727` + `attempt_v3_wsg_20260727`, unverified. Binding covers the two ingress sites only; `lineage/model.py:509` and `lineage/legacy_bootstrap.py` still call the bare syntax check
- Merge never re-reads the raw local bytes of source reports — `case_2190d1fac61ab01e3754eb7e` — medium — attempts `attempt_v3_wsa_20260727` + `attempt_v3_wsg_20260727`, unverified
- Snapshot exclusions **replaced** the mandatory `.git` / `.review-lineage` defaults instead of unioning with them — `case_8649476f85e85e6bd722eb35` — medium — attempts `attempt_v3_wsc_20260727` + `attempt_v3_wsg_20260727`, unverified
- **One missing read-only projection command is four documented gaps.** The graph records per-case attempts, the earliest observation and the ingress `match` verdict; no CLI or resolver response returned any of them, so impl-verify's `Attempts` column, the delta reports' first-observed column (dropped IMPL-18) and the saved-report `Match` verdict were all unfillable — `case_373ae0f84de280040b83386e` — medium — attempts `attempt_v3_wse_20260727` + `attempt_v3_wsg_20260727`, unverified
- The routing preflight (~130 lines wired by name into nine skills) and the out-of-pipeline movement route have no test coverage, while smaller contract statements are pinned by exact-string assertions — `case_0ffc4d4065ef030abdf3e65b` — medium — attempt `attempt_v3_wsf_20260727`, unverified
- The attemptless integration path (`attempt_ids: []`, case-scope check skipped) is untested although it is the documented movement route — `case_2646a34f54ab730a65e91c82` — low — attempt `attempt_v3_wsf_20260727`, unverified
- `integration.case_ids` had to be non-empty even when `attempt_ids` is empty and nothing was repaired, forcing a movement record to name cases it did not fix — `case_dd63e4b49cd1fd1df53548cf` — low — attempts `attempt_v3_wsb_20260727` + `attempt_v3_wsg_20260727`, unverified. The rule now lives at `lineage/model.py:1203`; `evt_movement_20260727_integration` remains immutable under the old rule and is not retro-validated
- Snapshot manifest write was direct and non-atomic; an invalid target raised an unstructured traceback — `case_e137031a220fc3c7afc7d366` — low — attempt `attempt_v3_wsb_20260727`, unverified

Not graph cases:
- **The canonical snapshot walks the filesystem, so it swallows agent worktrees.** `/start-impl` runs its agents in `isolation: "worktree"`, which materializes full repository copies under `.claude/worktrees/agent-*`. `snapshot` does not consult the git index, so `.gitignore` does not exclude them: the first post-round snapshot recorded **738 files instead of 128**, four nested repositories and their `.git` directories included, as the audited head. Found this round and worked around by removing the worktrees before snapshotting. `.claude/worktrees` belongs in `DEFAULT_EXCLUSIONS` — medium
- **Agent worktrees can be created from a stale base.** Both Round 2 agents received worktrees at the previous commit rather than current `main`, so Round 1's code was absent from their trees; both detected it themselves and fast-forwarded before writing. An agent that does not check would implement against a tree that no longer exists and produce a commit that cherry-picks cleanly onto contradictory code. Every worktree agent prompt should state the expected base commit — medium
- **Every review skill invalidates the snapshot it just admitted.** The mandated POST-REPORT step writes CLAUDE.md *after* ingest, and `CLAUDE.md` is inside the audited tree while only `docs/audits` / `docs/impl-guides` are excluded — so `verify-snapshot` returns `SNAPSHOT_CHANGED:CLAUDE.md` immediately afterwards. **Demonstrated twice now**, and the second occurrence cost this session's opening move: `/start-impl` opened on `STALE_CODE_HEAD` and had to record a movement (`evt_movement_claudemd_20260727_integration`) before it could begin. The fix is ordering, not tooling — write CLAUDE.md before the snapshot the integration will pin, which is what this round did — medium
- `case["events"]` is initialized at `lineage/model.py:897` and never appended to by anything — a declared, dead field — low
- `lineage/cli.py` dispatch ends in a bare `lint` fall-through, so a subcommand registered without a dispatch branch silently runs `lint` instead of erroring — low
- Durable atomic JSON write now has two implementations: shared `write_atomic_json` in `lineage/model.py` and a private copy in `lineage/legacy_bootstrap.py`. Same shape, different error vocabulary — low
- `StaleGraphHead` subclasses `GraphError`, so any `except GraphError` not preceded by `except StaleGraphHead` reports a CAS failure as `invalid` rather than `stale`. Fixed in `ingress.py`; `legacy_bootstrap.py` unchecked — low
- `lineage/ingress.py` imports `canonical_json` and never uses it — cosmetic
- session-wrap-up/SKILL.md loaded via skill system may show stale text until symlink cache refreshes — the file itself is correct — cosmetic
- No progress feedback during parallel agent execution in extended-code-review and start-impl — user waits in silence — medium
- CLAUDE.md template has no monorepo / multi-service guidance — medium
- Goal mode (`impl-guide --goal`): the `/goal` evaluator counter can reset on session resume (`--resume`), so its transcript-only max-iteration guard remains imperfect; lineage graph evidence preserves genealogy but cannot change the evaluator's internal counter — low
- Unconsumed action key: the root-review preflight returns `"action": "initialize_and_ingest_review"` at `lineage/ingress.py:195` and nothing in `lineage/`, `tests/` or any skill reads it — informational or half-wired is undecidable from the code; for a code review with the graph as its subject, not a doc fix — low
- `Match` is dropped at the merge boundary: `merge-reviews` findings schema has no such column, so a `regression` flag is lost exactly where planning consumes it. Distinct from `case_373ae0f84de280040b83386e` — that one is the missing source, this one is the missing sink — medium
- `legal-review` and `vault-review` are review skills that are not graph nodes: they emit no ingress, so their findings cannot become cases or be planned by `/impl-guide`. Deliberate today, recorded so it is a decision rather than an oversight — medium

## Project Intelligence

### Critical Paths
- **Shared references pattern**: each skill dir has a `references -> ../references` symlink. This makes `references/filename.md` resolve correctly both in-repo and through Claude/Codex install symlinks. 9 shared files: claude-md-template, review-areas, memory-schema, suggested-updates-template, post-report-apply, quality-feedback-loop, baseline-allowlist, goal-loop, lineage-v4
- **CLAUDE.md template unity**: three skills generate/update CLAUDE.md (learn-project, session-wrap-up, kickstart) — all reference `references/claude-md-template.md`. Template defines PI sub-categories and overflow rules (~5 per sub-section)
- **Memory is centralized with lifecycle**: all skills reference `references/memory-schema.md` — no inline instructions. Includes audit mechanism (>15 entries triggers review), staleness detection, consolidation rules
- **Dual memory layers**: session-wrap-up writes both project memory (`~/.claude/projects/{project}/memory/`) and global memory (`~/.claude/memory/`). Global = cross-project user preferences (communication style, decision patterns, universal feedback). Filter test: "would this help in a completely different tech stack?"

### Gotchas
- **`tests/` asserts exact strings inside SKILL.md files — the markdown layer is NOT untested.** `test_lineage_v4_code_product_contract.py`, `test_lineage_v4_conversion_ux_contract.py`, `test_lineage_v4_legacy_bootstrap.py`, `test_lineage_v4_merge.py`, `test_lineage_v4_routing_contract.py` and `test_brain_memory_local_only.py` read every skill's SKILL.md and assert literal headings and sentences — including line-wrapping and indentation. Any prose edit or vocabulary rename must run `python3 -m unittest discover -s tests -t .` before it is called done; a heading is not free to rename just because it is markdown
- **A pinned sentence and a changed behaviour will collide, and the code wins.** `test_lineage_v4_routing_contract.py` pins the movement procedure's step-3 sentence verbatim; the same round's writer change rewrote that step to use `record-integration`. The test failed, correctly. The resolution is always to update the assertion to the new true sentence — never to keep prose that describes a command the code refuses. Parallel workstreams make this routine: one agent pins a statement while another invalidates it
- **Broken symlinks are silent**: if the user moves the repo after install, skill symlinks and references/ symlinks break without warning. No health check mechanism exists. A checkout with `core.symlinks=false` is the nastier variant — git materializes `{skill}/references` as a 13-byte regular file containing `../references` and then reports the tree **clean**, so `references/*.md` silently fails to resolve inside that skill while nothing looks wrong. `install.sh` does not create these inner links and cannot repair it. Check with `[ -L {skill}/references ]` across all 16, not with `git status`
- **Symlinks are instant**: edits to SKILL.md take effect immediately, no reinstall needed
- **install.sh is idempotent**: safe to run multiple times. uninstall.sh only removes symlinks pointing into this repo
- **"Always Allow" in Claude Code is session-scoped**: doesn't persist to settings.json. Baseline allowlist (`references/baseline-allowlist.md`) + session-wrap-up Phase 4 ensure `.claude/settings.json` stays populated. Step 7 also promotes useful project-specific commands back to the shared baseline after user confirmation — the baseline grows organically from real usage

### Things That Look Wrong But Aren't
- **Skills are globally installed** (`~/.claude/skills/` and `~/.codex/skills/`): available in every project, not per-repo — intentional
- **Pipeline is user-driven**: skills suggest next steps but never auto-invoke each other

### Tool & Workflow Notes
- **Skill trigger matching**: the target agent matches the `description` field in frontmatter — include all natural phrases a user might say
- **latest-changes-review smart scope**: reviews uncommitted + last code-changing commit, skipping context-only commits. Accepts numeric arg. Old name "quick-fix" still works
- **start-impl root cause philosophy**: cards are symptoms → grep for all occurrences, fix at right abstraction level (≤2 inline, 3+ extract shared mechanism)
- **Review skills write CLAUDE.md directly, memory stays with session-wrap-up**: review skills apply CLAUDE.md updates immediately post-report. Memory suggestions stay in reports — session-wrap-up is the sole memory writer
- **kickstart has an existing-project guard**: Phase 0 checks for source code. If not empty, offers `/learn-project` instead
- **Quality feedback loop is tiered**: tier 1 (tests/lint/build — always), tier 2 (coverage — projects with meaningful business logic), tier 3 (mutation/security/size — mature projects). Fallback hierarchy: mutation+coverage → coverage only → skip. `references/quality-feedback-loop.md` is single source of truth. Mutation runs only in full tier (final check, impl-verify, redo-code-review), not per-card
- **Quality feedback loop is operational, not just documented**: start-impl runs fast tier (tests+coverage) per card, full tier (mutation+integration+e2e) once in Final Check. impl-verify and redo-code-review report actual metrics. Coverage is a soft gate — mutation score is the real quality signal
- **Review agentization for large projects**: extended-code-review and redo-code-review launch parallel agents per area cluster (5 agents for 24 areas) on projects with >10 source files. Area 17 agent runs quality scripts and reports real numbers. Smaller projects are reviewed sequentially
- **Versioning policy is cross-cutting**: kickstart sets it up (interview → code → CLAUDE.md + CHANGELOG.md), learn-project detects it, review area 11 flags missing policy and missing changelog (severity scaled by project type), start-impl asks about bump post-implementation and generates changelog entry, session-wrap-up compares manifest version against git tags and generates changelog entry on bump. All 16 skills display toolkit version in output (report metadata or chat header) read from `version.txt`. Policy lives in CLAUDE.md Versioning section. Format: semver + git SHA, displayed per project type
- **merge-reviews is an explicit receipt merge**: filenames/version order may discover candidates only. It requires >=2 finalized review artifact ID/digest/run/ref receipts on one exact frontier, creates one atomic `review_merged` event, and maps every source observation exactly once into presentation rows. Grouped rows retain every canonical case ID and never emit `case_related`, observations, attempts, integration, or closure. A merged-source guide carries both the merged artifact and every raw source receipt.
- **start-impl worktree isolation with tag anchoring**: agents run in `isolation: "worktree"` and must commit + tag (`impl-save/{letter}`) before finishing. Tags survive worktree cleanup (which deletes branches even with commits ahead of main). Orchestrator recovery priority: tag → hash → branch → worktree path → LOSS. Cherry-pick conflicts resolved by scope ownership. Mandatory round-level commit before next round; every merge/cherry-pick/rebase/hotfix/revert/rollback/override is also an integration event on the lineage graph, with exact head sets.
- **Cherry-pick needs a real base, and an uncommitted tree is not one.** Worktree agents branch from committed `HEAD`, so if the main tree carries uncommitted work on the same paths, `git cherry-pick` refuses outright. Committing that work first is not bureaucracy: it is what turns the merge into a genuine three-way against the agents' actual base and makes conflicts visible instead of silently overwriting whichever side lands last. Copying files out of the worktree directory is the fallback that loses exactly that protection
- **Exclusive file ownership per workstream defers work; it does not remove it.** Every card whose behaviour is documented in a file another workstream owns can only *report* the required text. Four cards across two rounds all named `references/lineage-v4.md`. Those deferrals need their own attempt at the end of the round — the earlier attempts are already `implemented`, and `implemented` has no onward transition, so their leftover DoD cannot be recorded against them
- **The orchestrator owns the files no workstream claimed.** IMPL-5 made a merge receipt field mandatory and broke two test files belonging to nobody; both fixes were one line each, and no agent could legitimately make them. Budget for this: a call-contract change reaches every caller, and the ownership map only covers callers somebody thought about
- **What `V4` versions**: `V4` is the format version of the review lineage graph's continuity contract and on-disk event log — not the name of the mechanism, and not a rung on a version ladder. Several unrelated numeric vocabularies coexist here — toolkit semver in `version.txt`, report `v{N}`, brain-memory `V3`. Single source of truth: `references/lineage-v4.md`, section *What "V4" versions*
- **A review pins the code head; it never advances it.** `current_refs` moves only on `repository_registered`, `repository_component_registered`, `integration_recorded` and `reconciliation_recorded` (`lineage/model.py:470, :486, :1225, :1277`), so any work done outside `start-impl` leaves the graph's head behind the tree and every flow fails `STALE_CODE_HEAD` — review, re-review ingress, `attempt_started` (`:1018`) and `observation_recorded` (`:967`) alike. It reads as a deadlock (review needs a current head → head needs an integration → integration needs an attempt → attempt needs the vanished head) but it is not: the missing thing is the *record*, not the permission. `references/lineage-v4.md` > `### Out-of-pipeline code movement` is the standard route — an attemptless `manual_hotfix` that moves the ref and asserts nothing else — and all nine graph-touching skills carve exactly this one stale result out of their BLOCKED branch. More than one graph head is a different state: that is reconciliation, not movement
- **Graph continuation authority**: directory order, `latest`, semantic search, branch names, graphless bootstrap guides, and `artifact://docs/...` are never authority. Review ingress, merge-reviews, impl-guide, start-impl, impl-verify, and redo review share `references/lineage-v4.py` preflight/postflight; continued flows name exact project/artifact/run/case/attempt IDs, graph frontier, and immutable ref sets.
- **Legacy ledger cutover**: an old ledger that is digest-valid but written in a schema-incompatible earlier V4 format version stays `invalid` under normal lint/resolve. `legacy-bootstrap-preflight` is read-only and recognizes only the documented pre-hardening profile; an explicit confirmed action archives its event bytes beside the active ledger and starts a clean current root. It imports no proof, case, attempt, verification, deployment, live state, or `verified_resolved`; only a new snapshot-verified root review can re-enter the pipeline. `/impl-verify` may answer a narrower historical code/DoD/test question only after a read-only archive/blob/snapshot/fresh-root preflight, and its detached report remains outside the lineage graph.
- **Skill argument patterns**: learn-project and kickstart accept optional brief (project context upfront), extended-code-review accepts area numbers (e.g., `1,5,7`), impl-guide accepts severity filter (`critical`/`medium`/`low`), start-impl accepts card IDs (e.g., `IMPL-1,IMPL-3`). All arguments are optional — skills work without them as before
- **Per-card model routing**: impl-guide assigns `Model: opus` or `Model: sonnet` to each card based on complexity/scope. start-impl reads the field and passes it to Agent tool's `model` parameter. Orchestrator always runs on session model. Default is `opus` when field is missing or uncertain. Mixed-model workstreams use the highest model
- **Goal mode handoff (`impl-guide --goal`)**: the toolkit does NOT build a loop orchestrator — Claude Code's built-in `/goal` IS the orchestrator. A stable `goal_id` has immutable goal-doc revisions; each turn prints the exact graph project/frontier/guide/case/attempt/verify refs rather than selecting a newer report. The `/goal` evaluator reads only the transcript, so every turn surfaces metrics and a BLOCKED resolver status when needed. Its condition treats success and provably stuck as completion, requires a new RCA after repeated same-case failure, and never lets a mutable goal-doc ledger replace graph history. Single source of truth: `references/goal-loop.md`.
- **conversion-review drives production read-only and self-deltas**: it is the only skill whose subject is a running commercial site, so its SAFETY PROTOCOL is load-bearing, not boilerplate: the agent never types card data (sandbox test cards included — the harness forbids it, so the payment step is operator-driven, artifact-supplied, or NOT CHECKED), production is "no-commit" rather than the fiction of "read-only", a user-provided stop-line names the controls that must not be clicked, pacing is capped against WAF trips, and a bot challenge stops the run instead of degrading it silently. Unlike code review it has no `redo-` sibling — a second run auto-detects the previous report and switches to delta mode. Pipeline compatibility is carried by one derived `Severity` column (P0+Blocker → critical; P0 Friction/Leak or P1+Blocker → medium; rest → low, then one demotion where the *mechanism* is `[HYPOTHESIS]`), because `/impl-guide` and `/merge-reviews` key on that word and know nothing about Tier/Class/Decision. Browser work is never parallelized across agents (shared session state); only static code checks are delegated
- **conversion-review scores money and nothing else — this is a ranking-mechanics decision, not a philosophical one.** A regulatory citation needs no traffic data, no reach and no money mechanism, so it is the cheapest row an auditor can produce; while LEGAL was a Tier that sorted first and mapped straight to severity, any run without analytics access filled its top with compliance. The v1.13.0 fix removes the tier, the `[REGULATORY]` evidence tag and the must-fix block, and emits **legal side-notes**: no ID, no severity, no card, no rank, explicitly non-blocking, handed to `/legal-review`. The area checks themselves stayed — a fake counter, a bundled consent, an unbacked reference price all cost real money — but each now argues its own money mechanism instead of leaning on "and it's also illegal". Legal survives in one place only, and correctly: as a **veto on recommendations** in ANTI-PATTERNS
- **The ordering rule degenerates without data, and that was the second half of the same bug.** Steps 2–4 sort by Tier → Class → Reach, but in HEURISTIC mode every Reach cell is assumed, so the sort collapses to whatever order the screens were visited in — which is why LEGAL-first was doing all the discriminating. The replacement is **funnel-position monotonicity**: everyone at the payment step passed the results page, so within a Class an earlier step outranks a later one by construction. Two stated exceptions (segment-confined findings, high-value demand shapes) and a header line naming the ordering basis actually used
- **Evidence tags attach to two different claims.** The observation (`y=1803`, a stale TTL, a hardcoded string) and the mechanism (*and therefore users do X, worth Y*) fail independently, and a precisely measured number lends its credibility to a guessed consequence. Rows now carry `observation/mechanism` tags, and a `[HYPOTHESIS]` mechanism caps the row at medium/`TEST` no matter how solid the measurement — the honest shape of any report written without analytics
- **conversion-review area 10 counted the search bar as chrome**, which inverted the finding on every travel and marketplace entry page: the hero search *is* the funnel's first micro-conversion, and the same file two bullets later said so ("where the next step needs data the user has not given, that input is the CTA"). The rule that produced a number won over the rule that produced a judgement. Fixed by classifying **by the step's next micro-conversion, not by the component's name** — a search bar on a results page is chrome, the same component on the entry page is the CTA — and by requiring one written line per step (*the next step is X; the control that produces X is Y*) before any fold measurement. That line is deliberately narrower than ux-review's Screen Job Map and does not replace it; ceding the interpretive frame while keeping the measurement is what broke the area in the first place
- **PROTOTYPE mode changes the question, not just the tolerances.** A skill written for a live shop, pointed at a clickable design prototype, reports everything the prototype has not built — which is everything. Detection is by signals rather than by asking (no order persistence, no payment integration, no real tracking, seeded data, static host, a README saying "redesign"); two negatives are enough. In that mode Cluster A produces no findings at all (there is nothing to instrument, and running it puts five guaranteed absences at the top of the report and frames the whole audit as a maturity complaint), the mandatory walkthrough set is replaced, scaffolding is declared out of scope in the header, and an absence is a finding **only where the design's own thesis requires it** — everything else becomes a `HAND-nn` handoff gap in a separate table, capped at medium. "What this design gets right" is mandatory and comes before the findings, because the most expensive failure of a design review is a correct decision quietly removed during the build
- **ux-review's ordering is the design, not a detail**: PREPARATION is split in two because the old version made its own headline check impossible — it required reading README, CLAUDE.md and the code *before* opening the app, so the reviewer could never notice that the app failed to explain itself. Part A reads only enough to launch; the FIRST-RUN PASS walks to the primary outcome consulting nothing and logs every lookup as a finding; Part B then reads everything and derives the Screen Job Map. The map is the referent without which "is the most important content on top" cannot fail — the reviewer would otherwise infer importance from whatever the layout already emphasises. Code access is fenced by a guard clause (*a finding whose fix changes nothing the user can perceive is not your finding; never open code to look for problems, only to name the cause of one you have seen*) — that clause, not the area list, is what keeps it out of extended-code-review. Evidence hierarchy is inverted from the old file: computed values are the default for anything measurable, screenshots are only for what the eye must settle, which is both the largest context saving and the reason findings carry numbers. Capture has no numeric cap — coverage is shaped by rule (one primary flow at mobile, dense screens at desktop, everything else a sampling axis) and every skip lands in NOT CHECKED
- **legal-review's deliverable is a counsel handoff, not a verdict — and that constraint is what makes it useful.** An AI compliance ruling is worse than none because it gets relied on, so every finding is `behaviour → instrument → question answerable yes/no`, and the report ends in two lists: engineering work that ships now, and a one-page table of questions for a lawyer. `Confidence` (`settled` / `transposition-dependent` / `open`) demotes severity for `open` but deliberately **not** for `transposition-dependent` — the obligation is real there, only its shape is local. Ranking is by `Exposure` (what would be asked for) explicitly **not** by penalty size: fine maxima are banned because they rank by the least likely outcome and read as manipulation. Other hard bans: invented articles or act names (`transposition not identified` is the honest cell), drafting publishable legal copy, roadmap instruments as rows, and contacting a regulator. A `[REGULATORY]` tag can never be a row's only evidence — the instrument establishes the rule, never the facts. Two safety rules are specific to this skill: never submit a withdrawal/deletion/complaint form (each starts a statutory clock on a real obligation), and never recommend a change whose only effect is to make the evidence harder to find
- **vault-review is cross-repo and vault-read-only**: runs with the Obsidian vault as cwd but saves its report and applies CLAUDE.md updates in the bot workspace repo (for OpenClaw: `~/.openclaw/workspace/docs/audits/`), because the vault usually isn't a git repo. The vault is strictly read-only during review — the bot's fs watchers trigger agent runs on any write. Findings carry a [BOT]/[CONTENT]/[HUMAN]/[MIXED] class plus a Root Cause column pointing at bot config files, so impl-guide can split config fixes from content cleanups
