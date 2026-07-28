# Claude Code & Codex Skills

## Overview
A collection of Claude Code and Codex skills forming a review-driven development toolkit. Skills are installed via symlinks to `~/.claude/skills/` and `~/.codex/skills/` and invoked as slash commands or natural-language triggers.

## Tech Stack
- Format: Markdown (SKILL.md files with YAML frontmatter)
- Installation: Bash scripts (`install.sh`, `uninstall.sh`) creating symlinks for both agents
- Review skills: pure markdown; the optional `brain-memory/setup/` bootstrap additionally uses Bash, jq and local agent CLIs
- Quality gate: `pyproject.toml` + `.github/workflows/tests.yml` — tests, ruff, mypy, branch coverage on push and PR; commands under Environment & Setup
- Licence: MIT (`LICENSE`); releases carry annotated `v*` tags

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
  untrusted-content.md       # data-not-instructions boundary (all 16 skills that read foreign content)
  version-display.md         # toolkit version resolution + display (all 17 skills)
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
- A skill that reads content it did not author cites `references/untrusted-content.md` at its first foreign read — never inline the rule

## Versioning

Semver, single source of truth `version.txt` at the repo root. Changelog in
`CHANGELOG.md`, [Keep a Changelog](https://keepachangelog.com/) format. Every
skill displays the toolkit version in its output, read from `version.txt`.

**The release step, in order:**

1. Bump `version.txt`. Major = a skill's contract changes under its callers;
   minor = a new skill, or a new capability inside one; patch = fixes and prose
   corrections.
2. Add the `## [{version}] - {YYYY-MM-DD}` entry at the top of `CHANGELOG.md`.
3. Run the gates: `python3 -m unittest discover -s tests -t .`, then
   `python3 -m ruff check .` and `python3 -m mypy`. CI runs all three on push and
   pull request since 1.22.0, but not before you commit — and the exact-string
   contract tests are what stop a prose edit shipping a skill that contradicts
   the code.
4. Commit, then **create an annotated tag on that commit**:
   `git tag -a v{version} -m "{version}"`. A lightweight tag is not acceptable
   here: `session-wrap-up` compares the manifest against
   `git tag --list 'v*' --sort=-version:refname | head -1`, so an untagged
   release makes that comparison silently degrade to "first release candidate".

**Tag only a commit whose `version.txt` actually holds that version.** The
mapping is recoverable at any time with
`git log --format='%h %s' -- version.txt` plus `git show {commit}:version.txt`.

**Changelog-only versions — six, deliberately untagged.** Each has a
`CHANGELOG.md` entry but no commit ever set `version.txt` to it: the bump was
squashed into the commit that landed the next version. Attaching a tag to the
squashing commit would claim a release boundary that never existed, so they
carry none.

| Version | Bump squashed into | Which released |
|---|---|---|
| `1.8.0` | `c4405081d` | `1.9.0` |
| `1.10.0`, `1.11.0`, `1.12.0` | `906c49828` | `1.12.1` |
| `1.19.0`, `1.20.0` | `298218d0e` | `1.21.0` |

Every other version is tagged, from `v1.0.0` onwards. Ask git rather than this
sentence: `git tag --list 'v*' --sort=-version:refname | head -1` must equal
`version.txt`.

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
Review skills have no runtime dependencies or build step, and `lineage/` stays stdlib-only at runtime. The dev toolchain is opt-in — `python3 -m pip install ruff mypy coverage`, or `pip install -e '.[dev]'` — and CI installs it per run; the four gates are `python3 -m unittest discover -s tests -t .`, `python3 -m ruff check .`, `python3 -m mypy`, and `python3 -m coverage run -m unittest discover -s tests -t . && python3 -m coverage report`. This project is **quality tier 2** — no mutation testing exists, and an absent tier is not a gap to fill in passing. The lineage graph's resolver/linter has offline `unittest` fixtures. `brain-memory/setup/` is an explicit, tested Bash/JQ bootstrap for local Codex and Claude Code configuration. `design-prototype/tools/` is the one part with real runtime dependencies, and they are installed **in the target prototype**, never here: Node ≥ 22 (for `zlib.zstd*`), `kiwi-schema`, `pako`, `puppeteer-core`, plus system `zip`/`unzip`.

## Current State
- 17 skills with bidirectional context management
- 24 review areas (17 core + 7 LLM/agentic, areas 18-24 N/A for non-AI projects)
- Skill instructions are English; the portable brain-memory operator prompt is Polish
- Shared references: claude-md-template.md, review-areas.md, memory-schema.md, suggested-updates-template.md, post-report-apply.md, quality-feedback-loop.md, baseline-allowlist.md, goal-loop.md, lineage-v4.md, untrusted-content.md, version-display.md
- impl-guide has a `--goal` mode that emits a handoff package (goal-doc + completion condition) for Claude Code's built-in `/goal` command — `/goal` then drives the implement → verify → re-plan loop autonomously
- brain-memory has a portable, machine-local bootstrap: `setup.sh --vault <absolute-path>` writes only marked pointer/hook entries, stores `vault_root` under XDG config, keeps MCP status separate, never auto-summarizes an untrusted Claude transcript, and provides V3 records with a semantic summary, delivery state and role-labelled provenance plus opt-in read-only structure and actual-retrieval checks. Its canonical bridge may expose only final `docs/impl-guides` and `docs/audits` as returned opaque artifact handles; it never mirrors or accepts the high-churn OpenClaw workspace stream.
- The review lineage graph is repo-local, content-addressed and append-only: immutable artifacts/runs, stable cases, per-artifact observations, presentation-only merged-review projections, and many-to-many repair attempts. The shared resolver/linter returns `complete` / `ambiguous` / `stale` / `unavailable` / `invalid`, rejects dynamic refs, records manual integration operations, and keeps work, evidence, release, and case outcomes separate. The generic `append` writer emits **ordinary lifecycle records only**: six provenance-establishing event types each have a dedicated writer (`ingest-review`, `register-artifact`, `ingest-merged-review`, `record-integration`, `impl-verify-record`) that runs the one check the graph cannot run for itself immediately before the CAS append. `project-cases` is the graph's only read path for per-case history — attempts with their hypothesis/root-cause digests, the earliest observation, the last ingress `match` — and is read-only. Only impl-verify may emit `verified_resolved`; a V3 vault note is only a pointer receipt. A recognized pre-hardening integration/progress schema gap has one safe route: archive the old ledger byte-for-byte, initialize a fresh current root from a verified snapshot, and run a new root review; never retrofit proof or reuse old guide/attempt authority. The sole non-authoritative exception is a byte-pinned, snapshot-verified detached legacy assessment in impl-verify; it appends no graph event and cannot feed planning or implementation.
- conversion-review is the first skill that audits a **live commercial system** rather than a repo: 28 conversion areas, a KPI tree the skill derives itself from the live product and the code, a P0/P1 tier model with a printed lexicographic ordering rule instead of a composite score, an evidence-tag discipline that bans invented uplift numbers, and a built-in delta mode (no `redo-` sibling). Since 1.13.0 it also carries an **artifact-maturity axis** (LIVE / STAGING / PROTOTYPE) orthogonal to the evidence mode, and it scores money only — regulatory exposure leaves as non-blocking side-notes for `/legal-review`
- ux-review covers UI, UX and client-side data architecture over **both** the running app and its source: 18 areas, a first-run pass with a consult log, a Screen Job Map as the referent for attention and space findings, stable `UX-nn` IDs and a built-in delta mode
- design-prototype is the toolkit's only **build** skill and its only non-Markdown deliverable. It ships a working `.fig` ↔ HTML pipeline (`tools/`: decode/inspect/render for reading a design system out of a `.fig`; dump-frames/generate-fig for writing one) plus drop-in prototype material (`templates/`: the floating settings panel and the review-hub page). Two format facts carry the whole export: the data chunk must be **zstd** (deflate makes Figma hang silently at "0 of 1 files") and the schema chunk is copied **verbatim** from a real Figma export. Its design contract is that every demo state is a URL parameter — which is what makes a state linkable, reviewable and exportable — and that `?nopanel=1` export mode is a pure function of the URL, ignoring `localStorage` so a stale click cannot leak into the exported frames
- legal-review is the newest skill and the only one whose deliverable is explicitly **not** a verdict: 24 areas across consumer law, data protection, accessibility and platform rules, a jurisdiction matrix built before the first check, an `Exposure` × `Confidence` model where `open` confidence demotes severity but `transposition-dependent` does not, and a report that splits into "fix now — engineering" and a one-page "ask counsel" table. Hard bans on invented articles, fine figures, drafted clauses and roadmap instruments as findings
- Skill ownership is fenced explicitly: product-review asks *does this capability exist*, conversion-review *what does it cost at this funnel step*, ux-review *can the user understand and operate this*, legal-review *is it permitted, and what exactly is the question for counsel*, extended-code-review *is the implementation sound*
- `lineage/` is eight modules, layered so each imports only downwards: `schema.py` (closed vocabularies, error types and validators) below `projection_handlers.py` (the twenty `_apply_*` handlers, mixed into `Graph`) below `model.py` (envelope, CAS and the writers). `model.py` re-exports the whole `schema` vocabulary, so `from lineage.model import …` is still the one import site. Beside them: `ingress.py` (review and merge admission), `resolver.py`, `snapshot.py`, `locator.py` (canonical document-locator parsing and ref binding), `projection.py` (the read-only `project-cases` path), plus `cli.py` — one `run_*` handler per subcommand — and `legacy_bootstrap.py`. Dependency-free stdlib, **354 offline `unittest` tests**
- How the current pipeline and lineage design was arrived at — the 1.17.0 rewrite-from-execution-evidence and the 1.18.0 currency window — is in [docs/pipeline-notes.md](docs/pipeline-notes.md#release-history)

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
- `register-artifact` binds an artifact's bytes but not its locator — `case_fc74fd0276d61a22b0baf5e2` — medium. Verified 2026-07-27 as `unresolved`, and the two "remaining bare sites" everyone listed were the wrong place: the bare `validate_document_ref` call inside `_apply_artifact` (`lineage/projection_handlers.py`) is on the projection path, so binding there would retro-validate every historical locator on every `load_graph` and must stay bare. The real gap is a third site nobody named — `register_finalized_artifact` (`lineage/model.py`) verifies bytes and never the `document_ref` revision, so an artifact at a revision absent from the graph is accepted. Every guide, report and receipt enters this way. Fix: call `bind_document_ref` beside the digest check, write-time only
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
pollution in the test run.

**All 16 are `implemented`, `unverified` — not fixed.** `/start-impl` ran the
whole guide `artifact_v4_plan_20260727_r2` in two rounds and eight attempts
(`attempt_v4_a_shared_refs` … `attempt_v4_h_model_split`), integrated as
`evt_v4_r1_integration` and `evt_v4_r2_integration`. Read state from the graph,
never from here:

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

### Closed work — kept for the lessons, not the cases

The pipeline review's 22 cases are `verified_resolved` on the graph and are not listed here. What that round proved — that a contract test must be mutation-probed against *the artifact the DoD names*, which mechanisms are validated and must not be "fixed", and the three cards that were rightly implemented against the code rather than against the card — is in [docs/pipeline-notes.md](docs/pipeline-notes.md#lessons-from-closed-work).

## Project Intelligence

### Critical Paths
- **Shared references pattern**: each skill dir has a `references -> ../references` symlink. This makes `references/filename.md` resolve correctly both in-repo and through Claude/Codex install symlinks. 11 shared files: claude-md-template, review-areas, memory-schema, suggested-updates-template, post-report-apply, quality-feedback-loop, baseline-allowlist, goal-loop, lineage-v4, untrusted-content, version-display
- **CLAUDE.md template unity**: three skills generate/update CLAUDE.md (learn-project, session-wrap-up, kickstart) — all reference `references/claude-md-template.md`. Template defines PI sub-categories and overflow rules (~5 per sub-section)
- **Memory is centralized with lifecycle**: all skills reference `references/memory-schema.md` — no inline instructions. Includes audit mechanism (>15 entries triggers review), staleness detection, consolidation rules
- **Dual memory layers**: session-wrap-up writes both project memory (`~/.claude/projects/{project}/memory/`) and global memory (`~/.claude/memory/`). Global = cross-project user preferences (communication style, decision patterns, universal feedback). Filter test: "would this help in a completely different tech stack?"

### Gotchas
- **`tests/` asserts exact strings inside SKILL.md files — the markdown layer is NOT untested.** `test_lineage_v4_code_product_contract.py`, `test_lineage_v4_conversion_ux_contract.py`, `test_lineage_v4_legacy_bootstrap.py`, `test_lineage_v4_merge.py`, `test_lineage_v4_routing_contract.py` and `test_brain_memory_local_only.py` read every skill's SKILL.md and assert literal headings and sentences — including line-wrapping and indentation. Any prose edit or vocabulary rename must run `python3 -m unittest discover -s tests -t .` before it is called done; a heading is not free to rename just because it is markdown
- **An exact-string test on a sentence the file also cross-references pins nothing.** These skills deliberately cite their own rules, so an unscoped `assertIn` passes even when the real instruction is deleted — the pointer satisfies it. Found by mutation sweep, twice, in tests written the same session. Scope every such assertion between two anchors (`start_impl_report_template`, `start_impl_lineage_block` are the helpers for this) and **mutation-check new pins**: break the subject, confirm the failure, restore. Three agents did this in one round and between them found one vacuous test and two vacuous assertions. **Corollary, from the verification that closed those 22 cases: probe the artifact the DoD names, not the nearest sentence.** Two of its 19 probes passed against prose the DoD never required — "A card carries no hypothesis" and the `Quality tier:` header line — while the things the DoD does require (the fenced card template, the whole tier-detection step) were pinned and caught the moment they were the mutation target. A probe that passes means "wrong target" at least as often as it means "vacuous test", and the two are told apart by re-reading the DoD, not by rewriting the test
- **`git merge-base --is-ancestor` cannot tell you whether cherry-picked work landed.** Cherry-pick mints a new hash, so the tagged commit is never an ancestor of `main` even when its content merged perfectly — measured `ancestor-of-main=no`, `patch-on-main=yes` on every tag this round. Use `git cherry main {tag}` (`-` = already in, `+` = not in) or `git log --cherry-pick --right-only main...{tag}` (empty = in). Ancestry is still the right check for the *other* question — did this agent build on the base I declared — and both uses now sit in `start-impl/SKILL.md` cross-referenced to each other. Beware when probing this: cherry-picking onto an unchanged parent reproduces the identical hash, so a naive experiment "proves" ancestry works
- **A fix that names its sites will be incomplete, and the guard is an absence test.** Three separate rounds hit this: a card named one site and had two (three times in one round); IMPL-4 fixed the guide-name composition in one skill and left six sites standing in two others; and `CASE_OPENING_ARTIFACT_TYPES` gained a type its counterpart in the resolver never did. A DoD phrased against whichever site the reviewer looked at is satisfied while the defect is live. Two habits fix it: `start-impl`'s "find all occurrences" step, which caught all three under-counts, and a test that asserts the **absence of the pattern across every file that could hold it** (`tests/test_lineage_v4_artifact_names.py`) rather than the presence of the fix in the file you touched. Where two sets must agree, assert the **containment direction** — `tests/test_lineage_v4_planning_window.py` does this for the case-opening / plannable pair, because equality would be the wrong assertion and a list drifts
- **Broken symlinks are silent**: if the user moves the repo after install, skill symlinks and references/ symlinks break without warning. No health check mechanism exists. A checkout with `core.symlinks=false` is the nastier variant — git materializes `{skill}/references` as a 13-byte regular file containing `../references` and then reports the tree **clean**, so `references/*.md` silently fails to resolve inside that skill while nothing looks wrong. `install.sh` does not create these inner links and cannot repair it. Check with `[ -L {skill}/references ]` across all 17, not with `git status` — verified intact at the v4 audit ref. **Claude Code's `isolation: "worktree"` creates exactly that checkout**: two agents in one round reported all 17 links materialized as 13-byte regular files with the index still at mode 120000. Run the check in the main tree only; inside a worktree it reports 17 failures for a repository that is correct, and an agent that "fixes" it commits regular files over 17 symlinks
- **The snapshot deliberately does not read `.gitignore`, so a gitignored cache still moves the code head.** `lineage/snapshot.py`'s own docstring says so, and installing the quality gate made it bite: `.coverage`, `.ruff_cache/` and `.mypy_cache/` are generated inside the audited tree, are ignored by git, and would enter the ref set — making the recorded head depend on when someone last ran the linter. Delete them before any `snapshot`. The durable fix is *not* to add them to `DEFAULT_EXCLUSIONS`: that constant is an input to every ref set already on the ledger, so changing it makes historical refs unreproducible
- **Line-number citations are already ~75% stale before anyone moves code.** Splitting `model.py` required updating 16 `model.py:NNN` / `cli.py:NNN` citations, and **12 were wrong at the base commit** — `model.py:509`, described as "inside `_apply_artifact`", was a dataclass comment; `:2514` pointed at `directory.mkdir`. Two arguments recorded in this very file rested on them. Cite the **symbol**, not the line; a symbol reference cannot drift on a move. Grep both `(model|cli)\.py:[0-9]+` **and** bare `` `:NNN` `` continuations — the second form sits on a different line from its anchor and survived the first sweep

Seven more — a pinned sentence colliding with changed behaviour, why an inlined reference drifts while an extracted one does not, the byte-cap fix, the `fs.readFileSync` `length` trap, and three install/settings facts — are in [docs/pipeline-notes.md](docs/pipeline-notes.md#gotchas--full-list)

### Things That Look Wrong But Aren't
- **Skills are globally installed** (`~/.claude/skills/` and `~/.codex/skills/`): available in every project, not per-repo — intentional
- **Pipeline is user-driven**: skills suggest next steps but never auto-invoke each other

### Tool & Workflow Notes
All 36 entries live in [docs/pipeline-notes.md](docs/pipeline-notes.md) — open the one section you need, never the whole file.

- **[Lineage graph operation](docs/pipeline-notes.md#lineage-graph-operation)** — 11 entries. What actually moves `current_refs`, why `STALE_CODE_HEAD` is a missing record rather than a refused permission, what `V4` versions, the admission/planning window, and the legacy-ledger cutover
- **[Implementation execution](docs/pipeline-notes.md#implementation-execution)** — 7 entries. Worktree isolation with `impl-save/{letter}` tag anchoring, why cherry-pick needs a committed base, exclusive file ownership and the deferrals it creates, per-card model routing, the `--goal` handoff
- **[Review skill design decisions](docs/pipeline-notes.md#review-skill-design-decisions)** — 9 entries. Why conversion-review scores money only and how its ordering rule degenerates without analytics, ux-review's deliberately split PREPARATION, legal-review's counsel handoff, vault-review's cross-repo read-only rule
- **[Skill mechanics and arguments](docs/pipeline-notes.md#skill-mechanics-and-arguments)** — 4 entries. Trigger matching against the `description` field, the optional argument each skill accepts, latest-changes-review's smart scope, kickstart's existing-project guard
- **[Quality, versioning and context flow](docs/pipeline-notes.md#quality-versioning-and-context-flow)** — 5 entries. The three quality tiers and where each one runs, the versioning policy's reach across five skills, review agentization and its total-failure mode, who writes CLAUDE.md versus memory
