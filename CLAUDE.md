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
  tools/ templates/  # optional — executable material (design-prototype, brain-memory/setup)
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
README.md            # pipeline docs, all 17 skills listed
```

### Key Modules (Skills)

| Skill | Purpose | Reads | Writes |
|-------|---------|-------|--------|
| design-prototype | Build a clickable, fact-checked design prototype + Figma export | `.fig` sources, live product, memory | prototype repo: screens, tokens.css, proto.js, index.html hub, previews, research/, tools/, one `.fig` |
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

Skills form a pipeline: bootstrap → review → plan → implement → verify → iterate. `design-prototype` sits **before** that pipeline and outside the lineage graph: it builds a design artifact, records no event, opens no case, and enters the loop only once `/ux-review`, `/conversion-review` or `/legal-review` audits the published prototype and produces findings. It is also the only skill whose deliverable is not Markdown, and the only one shipping executable pipeline code (`tools/`) plus drop-in prototype material (`templates/`). The review lineage graph (contract: `references/lineage-v4.md`) binds every continued loop to a repo-local append-only record of artifacts/runs, cases, observations, attempts, and immutable refs; `/latest-changes-review` still runs anytime on the current diff only. A ledger written in the recognized pre-hardening V4 format version is archived byte-for-byte through a separate explicit cutover and replaced by a fresh snapshot-based root; it is never repaired in place or continued through its old guide/attempt. An explicit byte-pinned old guide can receive only a detached code/DoD/test assessment after that cutover; it creates no graph authority or closure and cannot start a new plan or attempt.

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
Review skills have no runtime dependencies or build step. The lineage graph's resolver/linter uses only Python's standard library and has offline `unittest` fixtures. `brain-memory/setup/` is an explicit, tested Bash/JQ bootstrap for local Codex and Claude Code configuration. `design-prototype/tools/` is the one part with real runtime dependencies, and they are installed **in the target prototype**, never here: Node ≥ 22 (for `zlib.zstd*`), `kiwi-schema`, `pako`, `puppeteer-core`, plus system `zip`/`unzip`.

## Current State
- 17 skills with bidirectional context management
- 24 review areas (17 core + 7 LLM/agentic, areas 18-24 N/A for non-AI projects)
- Skill instructions are English; the portable brain-memory operator prompt is Polish
- Shared references: claude-md-template.md, review-areas.md, memory-schema.md, suggested-updates-template.md, post-report-apply.md, quality-feedback-loop.md, baseline-allowlist.md, goal-loop.md, lineage-v4.md
- impl-guide has a `--goal` mode that emits a handoff package (goal-doc + completion condition) for Claude Code's built-in `/goal` command — `/goal` then drives the implement → verify → re-plan loop autonomously
- brain-memory has a portable, machine-local bootstrap: `setup.sh --vault <absolute-path>` writes only marked pointer/hook entries, stores `vault_root` under XDG config, keeps MCP status separate, never auto-summarizes an untrusted Claude transcript, and provides V3 records with a semantic summary, delivery state and role-labelled provenance plus opt-in read-only structure and actual-retrieval checks. Its canonical bridge may expose only final `docs/impl-guides` and `docs/audits` as returned opaque artifact handles; it never mirrors or accepts the high-churn OpenClaw workspace stream.
- The review lineage graph is repo-local, content-addressed and append-only: immutable artifacts/runs, stable cases, per-artifact observations, presentation-only merged-review projections, and many-to-many repair attempts. The shared resolver/linter returns `complete` / `ambiguous` / `stale` / `unavailable` / `invalid`, rejects dynamic refs, records manual integration operations, and keeps work, evidence, release, and case outcomes separate. The generic `append` writer emits **ordinary lifecycle records only**: six provenance-establishing event types each have a dedicated writer (`ingest-review`, `register-artifact`, `ingest-merged-review`, `record-integration`, `impl-verify-record`) that runs the one check the graph cannot run for itself immediately before the CAS append. `project-cases` is the graph's only read path for per-case history — attempts with their hypothesis/root-cause digests, the earliest observation, the last ingress `match` — and is read-only. Only impl-verify may emit `verified_resolved`; a V3 vault note is only a pointer receipt. A recognized pre-hardening integration/progress schema gap has one safe route: archive the old ledger byte-for-byte, initialize a fresh current root from a verified snapshot, and run a new root review; never retrofit proof or reuse old guide/attempt authority. The sole non-authoritative exception is a byte-pinned, snapshot-verified detached legacy assessment in impl-verify; it appends no graph event and cannot feed planning or implementation.
- conversion-review is the first skill that audits a **live commercial system** rather than a repo: 28 conversion areas, a KPI tree the skill derives itself from the live product and the code, a P0/P1 tier model with a printed lexicographic ordering rule instead of a composite score, an evidence-tag discipline that bans invented uplift numbers, and a built-in delta mode (no `redo-` sibling). Since 1.13.0 it also carries an **artifact-maturity axis** (LIVE / STAGING / PROTOTYPE) orthogonal to the evidence mode, and it scores money only — regulatory exposure leaves as non-blocking side-notes for `/legal-review`
- ux-review covers UI, UX and client-side data architecture over **both** the running app and its source: 18 areas, a first-run pass with a consult log, a Screen Job Map as the referent for attention and space findings, stable `UX-nn` IDs and a built-in delta mode
- design-prototype is the toolkit's only **build** skill and its only non-Markdown deliverable. It ships a working `.fig` ↔ HTML pipeline (`tools/`: decode/inspect/render for reading a design system out of a `.fig`; dump-frames/generate-fig for writing one) plus drop-in prototype material (`templates/`: the floating settings panel and the review-hub page). Two format facts carry the whole export: the data chunk must be **zstd** (deflate makes Figma hang silently at "0 of 1 files") and the schema chunk is copied **verbatim** from a real Figma export. Its design contract is that every demo state is a URL parameter — which is what makes a state linkable, reviewable and exportable — and that `?nopanel=1` export mode is a pure function of the URL, ignoring `localStorage` so a stale click cannot leak into the exported frames
- legal-review is the newest skill and the only one whose deliverable is explicitly **not** a verdict: 24 areas across consumer law, data protection, accessibility and platform rules, a jurisdiction matrix built before the first check, an `Exposure` × `Confidence` model where `open` confidence demotes severity but `transposition-dependent` does not, and a report that splits into "fix now — engineering" and a one-page "ask counsel" table. Hard bans on invented articles, fine figures, drafted clauses and roadmap instruments as findings
- Skill ownership is fenced explicitly: product-review asks *does this capability exist*, conversion-review *what does it cost at this funnel step*, ux-review *can the user understand and operate this*, legal-review *is it permitted, and what exactly is the question for counsel*, extended-code-review *is the implementation sound*
- `lineage/` is six modules: `model.py` (events, projection, writers), `ingress.py` (review and merge admission), `resolver.py`, `snapshot.py`, `locator.py` (canonical document-locator parsing and ref binding), `projection.py` (the read-only `project-cases` path), plus `cli.py` and `legacy_bootstrap.py`. Dependency-free stdlib, **333 offline `unittest` tests**
- **The four pipeline skills were rewritten against evidence from executing them (1.17.0).** An attempt is now defined once as *one coherent repair strategy — in practice one workstream*, and both `impl-guide` and `start-impl` use that unit: the hypothesis and both digests moved from the card to the workstream (attempt-group) header, and `start-impl` loops its preflight, `attempt_started` and progress append per attempt. The three digest inputs are fixed in the contract as `sha256({"hypothesis": …})` / `sha256({"root_cause": …})` / `sha256({"attempt_id", "work_state", "evidence"})`, with `case_ids` deliberately excluded so a narrowed retry cannot mint a fresh digest for an unchanged strategy. `start-impl` also gained: the last-snapshot-follows-the-last-in-scope-write rule with its file list, worktree teardown, the committed-tree precondition in both its halves (dirty paths *and* untracked inputs invisible to a worktree), expected-base verification in the agent prompt plus an ancestry check before each pick, `project-cases` in place of hand-parsing the event log, a Lineage block that repeats per attempt / per integration / per movement record, a quality tier detected once and interpolated into every prompt, a `## Findings` table, and a collect-process-findings step before finalization. `impl-guide` gained a route for its own planning-run observations (skill-side; `CASE_OPENING_ARTIFACT_TYPES` untouched), a short guide-naming rule, the digest read from the `artifact_registered` event, and its own collection step
- **Admission and planning share one currency window (1.18.0).** A registered report can be admitted *and* planned from while the recorded head chain carries its ref forward; `implementation_report` is a valid `/impl-guide` source, so every case-opening artifact type is plannable. Only `source_ref_set` relaxes — `expected_head_set`, `verified_ref_set` and `audited_ref_set` stay strict, because each describes the head a caller is acting on now. Artifact document names are one shared rule (`{subject-slug}-{artifact_id}.md`) owned by `references/lineage-v4.md`, and no skill resolves a document by filename
- Versioning: semver in `version.txt` at repo root, changelog in `CHANGELOG.md` (Keep a Changelog format)

## Known Issues & Tech Debt

Case IDs are authority; `CR-`/`IMPL-` keys are report-local. Read outcomes and
attempt history from the graph, never from this file:

```bash
python3 references/lineage-v4.py project-cases --root . --case-id {case_id}
```

Low-impact and cosmetic items live in [docs/tech-debt.md](docs/tech-debt.md).
All 22 pipeline-review cases and 10 of the 13 v3 cases are `verified_resolved`
and gone from this list; the three v3 cases below are the ones verification
demonstrated were **not** fixed.

**An engineering verdict in a report changes no case outcome — only a
`verification_recorded` event does.** One earlier verification run was BLOCKED
and appended nothing (`docs/impl-guides/…-verify-report-BLOCKED-20260727.md`,
deliberately unregistered); it is kept because its findings unblocked the
pipeline, not because it has authority.

### Open cases on the graph

- `init_ledger` runs before finding validation, so malformed input returns `appended: false` yet leaves bootstrap events behind — `case_90ded47282637a0fc9000cb4` — **critical**. Verified 2026-07-27 as `unresolved`. The validation-ordering half is fixed, but bootstrap and the review receipt remain **two transactions**, so a competitor landing between them still returns `appended: false` with `project_registered` + `repository_registered` on disk. Fix: journal both as one batch, or roll the bootstrap back when the receipt append raises `StaleGraphHead`
- `register-artifact` binds an artifact's bytes but not its locator — `case_fc74fd0276d61a22b0baf5e2` — medium. Verified 2026-07-27 as `unresolved`, and the two "remaining bare sites" everyone listed were the wrong place: `model.py:509` is inside `_apply_artifact`, so binding there would retro-validate every historical locator on every `load_graph` and must stay bare. The real gap is a third site nobody named — `register_finalized_artifact` (`lineage/model.py:2514`) verifies bytes and never the `document_ref` revision, so an artifact at a revision absent from the graph is accepted. Every guide, report and receipt enters this way. Fix: call `bind_document_ref` beside the digest check, write-time only
- Snapshot exclusions replaced the mandatory defaults instead of unioning with them — `case_8649476f85e85e6bd722eb35` — medium. **The defect is gone at the verified ref**, but the second half was delivered by an attemptless movement record rather than by either attempt, and the contract is explicit that a movement never stands in for work. Closing it on movement-delivered code would be exactly the substitution the contract forbids. Route to closure: one attempt over this case at the current head, then verify

#### Opened by code review v4 (2026-07-27) — 16 cases

Full text in [docs/audits/code-review-report-v4.md](docs/audits/code-review-report-v4.md);
receipt run `run_code_review_v4_20260727` / artifact `art_code_review_v4_20260727`.
The two criticals, because they change what a contributor should do first:

- **No skill establishes an untrusted-content boundary** — `case_1122c119a6d24c153dab0f24` — **critical**. Not one of the 17 skills tells the agent that a fetched page, a foreign report or an agent-written vault note is data rather than instructions, while `conversion-review`, `ux-review` and `legal-review` drive live third-party sites and `vault-review` reads another agent's output. `references/review-areas.md:148` demands exactly this of every project the toolkit audits. Fix: one shared `references/untrusted-content.md`, cited from every skill that reads content it did not author
- **Nothing runs the test suite automatically** — `case_4aa68fb19a7b523f10a925ec` — **critical**. No CI, no git hook, no linter, formatter or type checker is installed or configured, so the exact-string assertions that are this project's only defence against prompt drift fire only when a human remembers. By `references/quality-feedback-loop.md`'s own tier-1 rule that is a high finding, and the file prescribing those tiers lives here

The other 14 (9 medium, 5 low) cover the new `design-prototype` Node tools
(`execSync` interpolation, an untimed child process, no `package.json`), the
missing `LICENSE` and git tags, `CLAUDE.md`'s own size, the `lineage-v4.md`
monolith, `model.py` at 2,774 lines, absent branch coverage, and stdout
pollution in the test run. Read them from the graph, never from here:

```bash
python3 references/lineage-v4.py project-cases --root .
```

### Not graph cases — no review has observed these, so nothing can plan them

- **Crash-resilient commits and single-commit cherry-pick recovery are in tension, and nothing reconciles them.** Agents are told to commit when done; an agent lost to an API stall had committed nothing. Instructing per-card commits then collides with `git cherry-pick impl-save/{letter}`, which takes exactly one commit and would silently take only the last. Pick one — recover with a range (`{base}..impl-save/X`), or mandate squash-before-tag. An agent guessing differently from the orchestrator loses work either way — medium
- **Nothing records which exclusion set produced a given ref.** The manifest holds the exclusions; the ref set does not. This project's convention (defaults ∪ `docs/audits` ∪ `docs/impl-guides`) lives in no event, so telling "the code moved" from "I snapshotted differently" depends on a human knowing it — and getting it wrong appends a permanent identity movement to an append-only ledger. Fix: carry the exclusion set or its digest in the ref set or the registering event — medium
- **The provenance boundary exists only at the CLI layer.** `append_event` is exported in `lineage/__init__.py` `__all__` carrying just the `verification_recorded` refusal, while `append_lifecycle_event` holds the real refusal set. Three layers, the middle one public and half-guarded, so a new in-tree caller reaching for the public name silently bypasses the boundary. Either move the refusal down and give the test harness an explicit internal writer, or drop `append_event` from `__all__` — medium
- **Every review skill invalidates the snapshot it just admitted.** The mandated POST-REPORT step writes CLAUDE.md *after* ingest, and `CLAUDE.md` is inside the audited tree while only `docs/audits` / `docs/impl-guides` are excluded — so `verify-snapshot` returns `SNAPSHOT_CHANGED:CLAUDE.md` immediately afterwards. **Demonstrated three times.** For `/start-impl` the fix is ordering, and IMPL-12 now mandates it. **`/impl-verify` has no such escape:** its `verified_ref_set` must equal the head the *graph already holds*, not one it is about to create, so it cannot pull its documentation write ahead of the ref it verifies without verifying a tree that is not on disk. Verify at the recorded head, record, then write — and expect the next graph-touching skill to need a movement record. That is correct behaviour, not a bug to route around — medium
- **`Match` is dropped at the merge boundary.** `merge-reviews`' findings schema has no such column, so a `regression` flag is lost exactly where planning consumes it. Distinct from `case_373ae0f84de280040b83386e` — that one is the missing source, this is the missing sink — medium
- **`legal-review` and `vault-review` are review skills that are not graph nodes.** They emit no ingress, so their findings cannot become cases or be planned by `/impl-guide`. Deliberate today, recorded so it is a decision rather than an oversight — medium
- **No progress feedback during parallel agent execution** in `extended-code-review` and `start-impl` — the user waits in silence — medium
- **The CLAUDE.md template has no monorepo / multi-service guidance** — medium
- **`/impl-verify` has no capability-specific DoD check.** The graph now enforces the vocabulary (1.21.0) — a capability closes as `verified_delivered` and its attempt names `approach_digest` — but the skill still verifies a proposal case the same way it verifies a defect. What it should check is the stated outcome, not the disappearance of a fault. Nothing is wrong today; the guidance is prose the skill does not yet operationalize — low

### The pipeline review's 22 cases — CLOSED 2026-07-27, all verified

`PROC-1…15` are no longer listed here. They had no case because the report
carrying them could not admit them, so a scoped review
(`docs/audits/pipeline-review-20260727.md`) re-observed each one against the
code and its ingest opened **22 cases** — the route the contract already
prescribed: *when the graph refuses to record something true, produce the
artifact type whose job is observing code, never reclassify a run to get past a
gate*.

`/start-impl` executed all 22 across three rounds and **nine** attempts
(`docs/impl-guides/pipeline-review-20260727-impl-guide-artifact_pipeline_plan_20260727.md`)
— the guide planned eight groups and the run added the ninth, its deferral
attempt. `/impl-verify` then closed **all 22 as `verified_resolved`**
(`docs/impl-guides/pipeline-verify-artifact_pipeline_verify_report_20260727.md`,
`evt_pipeline_verification_recorded`, outcome `passed`, verified ref
`sha256:dc80d9d7…`). 76/76 DoD points, 315/315 tests at that ref, no outstanding
guide cases. Its own four findings were then fixed directly in 1.18.0 — see the
resolved entries above — which is why they never became cases. Read state from the graph, never from this file:

```bash
python3 references/lineage-v4.py project-cases --root .
```

The verification did not take the contract tests on trust. Because the whole
change set is markdown pinned by exact-string assertions, and a vacuous
`assertIn` is this repository's known failure mode, it ran **19 hand-mutation
probes** — delete the sentence a DoD rests on, re-run the owning module, restore
— and all 19 were caught. Two probes initially passed against *prose*; probing
the artifact the DoD actually names (the fenced card template, the tier-detection
step) caught both. That is the reusable lesson: **probe what the DoD names, not
the nearest sentence.**

**Mechanisms that run validated — do not "fix" these:** tag anchoring recovered
all six agent commits with no worktree loss; exclusive file ownership produced
zero collisions across six agents (its cost is PROC-3, not a collision); the
exact-string contract tests caught a real cross-workstream contradiction no
reviewer would have seen in either diff alone; and confirming only what costs
something held up — three operator questions across roughly forty tool-driven
decisions, each of which changed what happened next.

Three cards were implemented **against the code rather than against the card**,
each proved behaviourally first, and the verification confirmed all three were
right to deviate: IMPL-1's "this only widens what is accepted" safety claim was
false (a carried-forward observation could reopen a `verified_resolved` case);
IMPL-6's guide-published digest formula double-encoded; IMPL-11 inherited a
deadline from the source review that `allowed_transitions["implemented"]`
contradicts. When a card and the code disagree, write the test that decides it.

## Project Intelligence

### Critical Paths
- **Shared references pattern**: each skill dir has a `references -> ../references` symlink. This makes `references/filename.md` resolve correctly both in-repo and through Claude/Codex install symlinks. 9 shared files: claude-md-template, review-areas, memory-schema, suggested-updates-template, post-report-apply, quality-feedback-loop, baseline-allowlist, goal-loop, lineage-v4
- **CLAUDE.md template unity**: three skills generate/update CLAUDE.md (learn-project, session-wrap-up, kickstart) — all reference `references/claude-md-template.md`. Template defines PI sub-categories and overflow rules (~5 per sub-section)
- **Memory is centralized with lifecycle**: all skills reference `references/memory-schema.md` — no inline instructions. Includes audit mechanism (>15 entries triggers review), staleness detection, consolidation rules
- **Dual memory layers**: session-wrap-up writes both project memory (`~/.claude/projects/{project}/memory/`) and global memory (`~/.claude/memory/`). Global = cross-project user preferences (communication style, decision patterns, universal feedback). Filter test: "would this help in a completely different tech stack?"

### Gotchas
- **`tests/` asserts exact strings inside SKILL.md files — the markdown layer is NOT untested.** `test_lineage_v4_code_product_contract.py`, `test_lineage_v4_conversion_ux_contract.py`, `test_lineage_v4_legacy_bootstrap.py`, `test_lineage_v4_merge.py`, `test_lineage_v4_routing_contract.py` and `test_brain_memory_local_only.py` read every skill's SKILL.md and assert literal headings and sentences — including line-wrapping and indentation. Any prose edit or vocabulary rename must run `python3 -m unittest discover -s tests -t .` before it is called done; a heading is not free to rename just because it is markdown
- **A pinned sentence and a changed behaviour will collide, and the code wins.** `test_lineage_v4_routing_contract.py` pins the movement procedure's step-3 sentence verbatim; the same round's writer change rewrote that step to use `record-integration`. The test failed, correctly. The resolution is always to update the assertion to the new true sentence — never to keep prose that describes a command the code refuses. Parallel workstreams make this routine: one agent pins a statement while another invalidates it
- **An exact-string test on a sentence the file also cross-references pins nothing.** These skills deliberately cite their own rules, so an unscoped `assertIn` passes even when the real instruction is deleted — the pointer satisfies it. Found by mutation sweep, twice, in tests written the same session. Scope every such assertion between two anchors (`start_impl_report_template`, `start_impl_lineage_block` are the helpers for this) and **mutation-check new pins**: break the subject, confirm the failure, restore. Three agents did this in one round and between them found one vacuous test and two vacuous assertions. **Corollary, from the verification that closed those 22 cases: probe the artifact the DoD names, not the nearest sentence.** Two of its 19 probes passed against prose the DoD never required — "A card carries no hypothesis" and the `Quality tier:` header line — while the things the DoD does require (the fenced card template, the whole tier-detection step) were pinned and caught the moment they were the mutation target. A probe that passes means "wrong target" at least as often as it means "vacuous test", and the two are told apart by re-reading the DoD, not by rewriting the test
- **`git merge-base --is-ancestor` cannot tell you whether cherry-picked work landed.** Cherry-pick mints a new hash, so the tagged commit is never an ancestor of `main` even when its content merged perfectly — measured `ancestor-of-main=no`, `patch-on-main=yes` on every tag this round. Use `git cherry main {tag}` (`-` = already in, `+` = not in) or `git log --cherry-pick --right-only main...{tag}` (empty = in). Ancestry is still the right check for the *other* question — did this agent build on the base I declared — and both uses now sit in `start-impl/SKILL.md` cross-referenced to each other. Beware when probing this: cherry-picking onto an unchanged parent reproduces the identical hash, so a naive experiment "proves" ancestry works
- **A fix that names its sites will be incomplete, and the guard is an absence test.** Three separate rounds hit this: a card named one site and had two (three times in one round); IMPL-4 fixed the guide-name composition in one skill and left six sites standing in two others; and `CASE_OPENING_ARTIFACT_TYPES` gained a type its counterpart in the resolver never did. A DoD phrased against whichever site the reviewer looked at is satisfied while the defect is live. Two habits fix it: `start-impl`'s "find all occurrences" step, which caught all three under-counts, and a test that asserts the **absence of the pattern across every file that could hold it** (`tests/test_lineage_v4_artifact_names.py`) rather than the presence of the fix in the file you touched. Where two sets must agree, assert the **containment direction** — `tests/test_lineage_v4_planning_window.py` does this for the case-opening / plannable pair, because equality would be the wrong assertion and a list drifts
- **Broken symlinks are silent**: if the user moves the repo after install, skill symlinks and references/ symlinks break without warning. No health check mechanism exists. A checkout with `core.symlinks=false` is the nastier variant — git materializes `{skill}/references` as a 13-byte regular file containing `../references` and then reports the tree **clean**, so `references/*.md` silently fails to resolve inside that skill while nothing looks wrong. `install.sh` does not create these inner links and cannot repair it. Check with `[ -L {skill}/references ]` across all 17, not with `git status` — verified intact at the v4 audit ref
- **A line-based size cap does not bind a file written in paragraphs.** `references/claude-md-template.md:122` caps CLAUDE.md at 500 lines; this file passes at 288 while carrying 56,362 bytes — 196 chars per line. Any budget meant to control context cost has to be stated in bytes or tokens, and the same trap applies to every "max N lines" rule the toolkit ships
- **An extracted shared reference stays identical; an inlined one drifts.** Measured at the v4 audit: `post-report-apply.md`, cited by 8 skills, has one version. The version-display paragraph, copied into all 17 SKILL.md files instead of extracted, has **five** distinct variants by content hash. The `references/` mechanism works — every duplication finding is somewhere it was not used
- **`fs.readFileSync` accepts no `length` option.** `design-prototype/tools/generate-fig.js:56` passes one; Node silently ignores it and reads the whole file (verified on v25.8.2: 4096 of 4096 bytes). An option name that reads like a bound but is not is worse than no bound at all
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
- **Review agentization for large projects**: extended-code-review and redo-code-review launch parallel agents per area cluster (5 agents for 24 areas) on projects with >10 source files. Area 17 agent runs quality scripts and reports real numbers. Smaller projects are reviewed sequentially. **It is not resilient, and the failure is total**: in the v4 audit all five agents died — two on API errors, three on 600 s stream stalls — and a dead agent returns nothing recoverable, only a one-line summary of where it stopped. The review was completed sequentially instead. A sequential fallback needs to be an explicit branch in the skill rather than an improvisation, and the coverage consequence belongs in NOT CHECKED
- **Versioning policy is cross-cutting**: kickstart sets it up (interview → code → CLAUDE.md + CHANGELOG.md), learn-project detects it, review area 11 flags missing policy and missing changelog (severity scaled by project type), start-impl asks about bump post-implementation and generates changelog entry, session-wrap-up compares manifest version against git tags and generates changelog entry on bump. All 17 skills display toolkit version in output (report metadata or chat header) read from `version.txt`. Policy lives in CLAUDE.md Versioning section. Format: semver + git SHA, displayed per project type
- **merge-reviews is an explicit receipt merge**: filenames/version order may discover candidates only. It requires >=2 finalized review artifact ID/digest/run/ref receipts on one exact frontier, creates one atomic `review_merged` event, and maps every source observation exactly once into presentation rows. Grouped rows retain every canonical case ID and never emit `case_related`, observations, attempts, integration, or closure. A merged-source guide carries both the merged artifact and every raw source receipt.
- **start-impl worktree isolation with tag anchoring**: agents run in `isolation: "worktree"` and must commit + tag (`impl-save/{letter}`) before finishing. Tags survive worktree cleanup (which deletes branches even with commits ahead of main). Orchestrator recovery priority: tag → hash → branch → worktree path → LOSS. Cherry-pick conflicts resolved by scope ownership. Mandatory round-level commit before next round; every merge/cherry-pick/rebase/hotfix/revert/rollback/override is also an integration event on the lineage graph, with exact head sets.
- **Cherry-pick needs a real base, and an uncommitted tree is not one.** Worktree agents branch from committed `HEAD`, so if the main tree carries uncommitted work on the same paths, `git cherry-pick` refuses outright. Committing that work first is not bureaucracy: it is what turns the merge into a genuine three-way against the agents' actual base and makes conflicts visible instead of silently overwriting whichever side lands last. Copying files out of the worktree directory is the fallback that loses exactly that protection
- **Exclusive file ownership per workstream defers work; it does not remove it.** Every card whose behaviour is documented in a file another workstream owns can only *report* the required text. Four cards across two rounds all named `references/lineage-v4.md`. Those deferrals need their own attempt at the end of the round — the earlier attempts are already `implemented`, and `implemented` has no onward transition, so their leftover DoD cannot be recorded against them
- **The orchestrator owns the files no workstream claimed.** IMPL-5 made a merge receipt field mandatory and broke two test files belonging to nobody; both fixes were one line each, and no agent could legitimately make them. Budget for this: a call-contract change reaches every caller, and the ownership map only covers callers somebody thought about
- **What `V4` versions**: `V4` is the format version of the review lineage graph's continuity contract and on-disk event log — not the name of the mechanism, and not a rung on a version ladder. Several unrelated numeric vocabularies coexist here — toolkit semver in `version.txt`, report `v{N}`, brain-memory `V3`. Single source of truth: `references/lineage-v4.md`, section *What "V4" versions*
- **An ingress carries the head; every other flow still records a movement (1.21.0).** The treadmill was real: `current_refs` advanced only on integration while *everything* moves the tree — most often the pipeline's own documentation writes — so the graph went stale after nearly every session and the next flow had to append a three-event `manual_hotfix` first. `ingest-review` / `ingest-proposal` already rebuild a canonical snapshot and compare it to the tree, which is **stronger** evidence than a movement record's operator-typed reason string, so they now move the head inside their own atomic event (`observed` head move, warning `CODE_HEAD_CARRIED_BY_OBSERVATION`). Narrow by construction: one graph head, `expected_head_set` == `current_refs`, and the new head must equal the snapshot actually verified; an identity move is refused. Only a caller that verified its snapshot may do it — `root_review_preflight(source_ref_set_verified=True)` — because a hand-written ref set that disagrees may be a stale *request*, which is the other state sharing `STALE_CODE_HEAD`
- **A case is a `defect` or a `capability`, and closing means different things (1.21.0).** `kind` comes from the artifact type that opened the case; a defect closes `verified_resolved`, a capability `verified_delivered`. An attempt over capability cases names `approach_digest` instead of `root_cause_digest` — one slot, one job (`BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares it), but the old name forced a diagnosis of a fault that never existed. Both fictions are refused: `CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE`, `DEFECT_ATTEMPT_REQUIRES_ROOT_CAUSE`. The wire field keeps its spelling and an undeclared `kind` replays as `defect`, so no historical event changes meaning
- **Historical note — a review pins the code head; it never advances it.** Still true of the *review event itself*; what changed in 1.21.0 is that the ingress may carry the head alongside it. `current_refs` moves on `repository_registered`, `repository_component_registered`, `integration_recorded`, `reconciliation_recorded` and an ingress-carried `observed` move (`lineage/model.py:470, :486, :1225, :1277`), so any work done outside `start-impl` leaves the graph's head behind the tree and every flow fails `STALE_CODE_HEAD` — review, re-review ingress, `attempt_started` (`:1018`) and `observation_recorded` (`:967`) alike. It reads as a deadlock (review needs a current head → head needs an integration → integration needs an attempt → attempt needs the vanished head) but it is not: the missing thing is the *record*, not the permission. `references/lineage-v4.md` > `### Out-of-pipeline code movement` is the standard route — an attemptless `manual_hotfix` that moves the ref and asserts nothing else — and all nine graph-touching skills carve exactly this one stale result out of their BLOCKED branch. More than one graph head is a different state: that is reconciliation, not movement
- **Admission and planning now share one window — and the asymmetry that remains is the principled half.** `_apply_observation` and `ingest_findings` share `ref_set_is_current_or_carried_forward` (`lineage/model.py:307`), and since 1.18.0 `_resolve_guide` gates `source_ref_set` through `_carried_forward_ref_gate` (`lineage/resolver.py`), which applies the same test. So a report admits its findings *and* can be planned from while the head chain carries its ref into `current_refs`, refusing only a ref reachable solely through `revert`/`rollback`/`override`. One extra condition applies to observation and not to planning: a carried-forward observation whose case is already `verified_resolved` stays refused, because there the head moved *because* the defect was fixed — pure carry-forward let a report written before a fix reopen the case that fix closed, and `tests/test_lineage_v4_hardening.py:310` caught it. **The three ref sets that stay strict are strict on purpose:** `expected_head_set`, `verified_ref_set` and `audited_ref_set` each assert something about the head a caller is acting on *now* — where an attempt opens, what a verification observed, what a re-review audited — so a carried-forward answer there is a wrong answer, not an old document. `source_ref_set` records where an immutable artifact was written, which never stops being true. That distinction is the whole content of the change; a blanket relaxation would have been the easy version and the wrong one, and `tests/test_lineage_v4_planning_window.py` pins all four gates on both sides
- **A stale ref and a moved head are the same error string, and only one of them wants an append.** `STALE_CODE_HEAD` fires both when the graph's head is behind the tree (movement record) and when the caller's stated ref is behind the graph's head (the request is old — fix it, append nothing). The resolver returns `expected_ref_set` and `actual_ref_set` so the two are distinguishable: **take a fresh snapshot and compare it against `actual_ref_set` before concluding the code moved.** If they match, nothing moved. Following the carve-out without that check appends an identity movement — `expected_head_set` equal to `result_ref_set` — and the model accepts it, so the ledger keeps a permanent record of a move that never happened. A prompt written before an earlier movement lands in exactly this state
- **A round-level integration binds only the attempts it names — and that is fine, because the head chain is evidence.** Verification used to need the verified ref to equal an attempt's own integration result, which made every earlier round unverifiable and looked like it demanded a supplementary re-binding integration over all attempts. It does not. The graph records each move as `expected_head_set → result_ref_set`, and `impl-verify` now walks that chain backwards. **The reflex worth keeping is the opposite one: when a lineage rule seems to demand a new record, check first whether the ledger already contains the fact.** Writing a `integration_recorded` naming seven attempts for a head produced mostly by unrelated work would have put a misleading provenance claim in an append-only ledger, permanently, to work around a resolver that was not reading its own data
- **A case does not have to come from an audit (1.20.0)**: `CASE_OPENING_ARTIFACT_TYPES` has four members — `review`, `verification_report`, `implementation_report`, `proposal`. `/impl-guide` invoked with what to build (not a report path) writes the operator's own words to a document, and `ingest-proposal` hashes those bytes against a verified snapshot before opening one case per outcome. The boundary that held was never "only audits may be evidence" — it is that **a plan may not be its own evidence**, so `guide` stays out of the set and `planning` out of `OBSERVING_RUN_TYPES`. The artifact requirement is untouched and is the point: dictated bytes still get finalized, hashed and bound to a tree, because otherwise `/impl-verify` has nothing to check the delivered thing against and the case dies with the session. `INGRESS_SOURCE_KINDS` pairs the two legal (artifact, run) kinds so dictated bytes cannot be filed under a review run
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
