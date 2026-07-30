# Claude Code & Codex Skills

## Overview
A collection of Claude Code and Codex skills forming a review-driven development toolkit. Skills are installed via symlinks to `~/.claude/skills/` and `~/.codex/skills/` and invoked as slash commands or natural-language triggers.

## Tech Stack
- Format: Markdown (SKILL.md files with YAML frontmatter)
- Installation: Bash scripts (`install.sh`, `uninstall.sh`) creating symlinks for both agents
- Review skills: pure markdown; the optional `brain-memory/setup/` bootstrap additionally uses Bash, jq, Python 3 standard library and local agent CLIs
- Quality gates: Python tests/Ruff format+lint/mypy/coverage, hermetic Node-tool tests/format/lint, and ShellCheck in CI; exact local commands are under Environment & Setup
- Licence: MIT (`LICENSE`); releases carry annotated `v*` tags

## Project Structure
```
{skill-name}/
  SKILL.md           # required — skill definition with YAML frontmatter
  references -> ../references  # symlink — makes `references/file.md` resolve inside skill dir
  templates/         # optional drop-ins and workflow templates (design-prototype)
  tools/             # optional executable material (design-prototype, brain-memory/setup)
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
  terminal-continuation.md   # shared advisory handoff and local continuation boundary
  untrusted-content.md       # data-not-instructions boundary (every skill that reads foreign content)
  version-display.md         # toolkit version resolution + display (every skill)
  skill-byte-budget.md       # SKILL.md byte cap + per-area references/ overflow (all skills; cited by claude-md-template)
lineage/                     # dependency-free Python implementation used by the shared launcher
docs/
  audits/              # code review and product review reports (versioned v{N})
  impl-guides/         # implementation guides and verification reports
version.txt          # toolkit semver (single source of truth)
CHANGELOG.md         # Keep a Changelog format
install.sh           # symlinks all skills to ~/.claude/skills/ and ~/.codex/skills/
uninstall.sh         # removes only this repo's symlinks from both locations
README.md            # pipeline docs, all skills listed
```

### Key Modules (Skills)

| Skill | Purpose | Reads | Writes |
|-------|---------|-------|--------|
| design-prototype | Build a clickable, fact-checked design prototype + Figma export | `.fig` sources, live product, memory | prototype repo: screens, tokens.css, proto.js, hub/previews, research/, comment drop-ins, generated changelog/use cases, refresh workflow, one `.fig` |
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
| open-threads | Re-derive open work across named lineage graphs | per-root `lint`/`project-cases`, registered artifacts, current trees | dated `docs/audits/open-threads-{YYYYMMDD}.md` sweep; mechanically admissible finding ingress |
| session-wrap-up | End-of-session context preservation | conversation, docs/, CLAUDE.md, brain-memory config | CLAUDE.md, memory, .claude/, vault `AI/` (if configured) |

## Architecture
Each skill is self-contained in its own directory. `SKILL.md` is the only required file. Frontmatter has `name` and `description` fields. The description includes trigger phrases that the target agent uses to match slash commands or requests.

Skills form a pipeline: bootstrap → review → plan → implement → verify → iterate. `design-prototype` sits **before** that pipeline and outside the lineage graph: it builds a design artifact, records no event, opens no case, and enters the loop only once `/ux-review`, `/conversion-review` or `/legal-review` audits the published prototype and produces findings. It is also the only skill whose deliverable is not Markdown, and the only one shipping executable pipeline code (`tools/`) plus drop-in prototype material (`templates/`). The review lineage graph (contract: `references/lineage-v4.md`) binds every continued loop to a repo-local append-only record of artifacts/runs, cases, observations, attempts, and immutable refs; `/latest-changes-review` still runs anytime on the current diff only. A ledger written in the recognized pre-hardening V4 format version is archived byte-for-byte through a separate explicit cutover and replaced by a fresh snapshot-based root; it is never repaired in place or continued through its old guide/attempt. An explicit byte-pinned old guide can receive only a detached code/DoD/test assessment after that cutover; it creates no graph authority or closure and cannot start a new plan or attempt.

Shared content lives in top-level `references/` and is referenced by skills via `references/filename.md`. Each skill dir has a `references -> ../references` symlink so the path resolves both in-repo and through the Claude/Codex install symlinks.

### Context Management Flow
Context flows bidirectionally across skills with a clear portability boundary:
- **CLAUDE.md** (in git, shared): project state, conventions, architecture, project decisions, external references — everything a contributor needs. Written by session-wrap-up, start-impl, learn-project, kickstart. Read by all skills.
- **docs/** (in git, shared): full review reports, implementation guides, verification reports — detailed artifacts that would bloat CLAUDE.md.
- **Memory** (local, personal): two layers — **project memory** (`~/.claude/projects/{project}/memory/`, Phase 3) for project-specific user context, **global memory** (`~/.claude/memory/`, Phase 3b) for cross-project user preferences (communication style, decision patterns, universal feedback). Both written only by session-wrap-up. Read by all context-gathering skills. A third layer, **shared brain memory** (the Obsidian vault's `AI/` folder, Phase 3c), is the only one visible outside this client — Codex and the assistant bot read it too; session-wrap-up writes a qualifying V3 receipt directly to the configured local vault via conscious distil → route → record. A separate terminal continuation writes one local, advisory `AI/Continuations/` pointer per completed top-level invocation; it binds the handoff to an immutable digest, keeps `memory_write` separate from `handoff_delivery`, and never turns a local write, stdout, or hook into a `shown` UI claim. It never multiplies V3 records, contacts MCP/Bot/network, or changes graph authority. Both channels rely only on the configured local vault; OpenClaw, MCP, admission capacity, and bot-host availability are not prerequisites.
- **Three further mechanics — who applies CLAUDE.md updates, what "New Patterns This Guide Introduces" is for, and the Known Issues lifecycle that makes `impl-verify` the only closure gate — are in [docs/pipeline-notes.md](docs/pipeline-notes.md#gotchas--full-list).**
- **"Suggested Memory Updates"**: review skills and start-impl output only user/feedback observations (including anti-patterns) — personal preferences, not project knowledge. Session-wrap-up harvests and applies these.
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
- End with terminal facts and the shared terminal-continuation marker; it owns the advisory next action after the skill's own gates
- A skill that reads content it did not author cites `references/untrusted-content.md` at its first foreign read — never inline the rule
- Every skill cites `references/version-display.md` and keeps only its own `**Display target:**` clause at the call site
- A `SKILL.md` has a stated byte budget (`references/skill-byte-budget.md`); over it, per-area checklists move to top-level `references/` as `{skill}-areas-{NN}-{NN}.md` and only the area index stays
- When a finding names several measurements, the DoD binds each or says which are out of scope — v4 finding 11 named file size *and* function length, and the length half closed by omission
- A budget's **exception** is stated by criterion, not by a measured byte count: `skill-byte-budget.md`'s `start-impl` carve-out quoted 69,474 bytes and the file was 76,688 six days later. The reasoning held; only the number rotted — the same enumeration-drift the derivation rule fixes elsewhere
- **A finding's claim about a file is not evidence until someone re-opens the file.** Five cards across two rounds were planned against premises false at the base. Two in the v4 round (`legal-review`'s description, `project-cases`' `title`); three on 2026-07-29 — a report's ref sets called git-diffable when `create_snapshot` always writes a content digest, the `recorded_at` recovery route called safe when restating a future parent *is* ahead of the host clock, and a join placed on `graph.observations`, which holds no `producer_key` at all (216 observations, five keys each; the pair lives in `graph.review_projections`). That last one would have reported every row of every artifact unadmitted forever. The contract guards a *fix* that names too few sites; nothing guards a *finding* naming a site that does not exist. Implementing agents catch it only because "card conflicts with the code → trust the code" sends them to the file — all three were caught that way, and each shipped a different route than its own hypothesis
- **A DoD bullet whose deliverable is a record now carries `**(record-required)**`** and closes only on pasted output — `impl-guide` writes the marker, `start-impl` refuses the bare conclusion at Step 4 and re-checks it at the merge. Its two siblings, `**(orchestrator-only)**` and `**(orchestrator-confirms)**`, move *who* satisfies an item; this one moves *what counts as* satisfying it
- **A DoD's predicted value can be wrong while the capability is right.** IMPL-1 of the findings-graph round required `lint` to report "zero unadmitted rows"; it reports 56 across 7 artifacts, including the 14 this file already calls "remaining to be planned". Record the measured number, not the predicted one
- A card's DoD and its case are different things, and they can legitimately disagree. Pipeline-contract IMPL-1 fixed and guarded its defect while skipping the DoD bullet that asked it to inventory the sibling call sites: the case is `verified_resolved` on the defect, the card is ⚠️, and the gap travels as a finding. Marking such a case `unresolved` would map to evidence `failed` and force a re-attempt on something demonstrably fixed

## Versioning

Semver, single source of truth `version.txt` at the repo root. Changelog in
`CHANGELOG.md`, [Keep a Changelog](https://keepachangelog.com/) format. Every
skill displays the toolkit version in its output, read from `version.txt`.

**The release step, in order:**

1. Bump `version.txt`. Major = a skill's contract changes under its callers;
   minor = a new skill, or a new capability inside one; patch = fixes and prose
   corrections.
2. Add the `## [{version}] - {YYYY-MM-DD}` entry at the top of `CHANGELOG.md`.
3. Run the gates: `python3 -m unittest discover -s tests -t .`, then `ruff` and
   `mypy` in the cache-redirected forms given under Environment & Setup, never
   the bare command. CI runs all three on push and pull request since 1.22.0,
   but not before you commit — and the exact-string contract tests are what
   stop a prose edit shipping a skill that contradicts the code.
4. Commit, then **create an annotated tag on that commit**:
   `git tag -a v{version} -m "{version}"`. A lightweight tag is not acceptable
   here: `session-wrap-up` compares the manifest against
   `git tag --list 'v*' --sort=-version:refname | head -1`, so an untagged
   release makes that comparison silently degrade to "first release candidate".

**Tag only a commit whose `version.txt` actually holds that version.** The
mapping is recoverable at any time with
`git log --format='%h %s' -- version.txt` plus `git show {commit}:version.txt`.

**Six versions are deliberately untagged** — a `CHANGELOG.md` entry each, but no
commit ever set `version.txt` to them; which squashed into which is in
[docs/pipeline-notes.md](docs/pipeline-notes.md#quality-versioning-and-context-flow).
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
- [ ] Update CLAUDE.md's derived skill inventory and Known Issues if relevant
- [ ] Verify no overlap with existing skills' responsibilities

## Environment & Setup
```bash
git clone https://github.com/mkoslacz/claude-skills.git ~/claude-skills
cd ~/claude-skills
./install.sh    # symlinks all skills to ~/.claude/skills/ and ~/.codex/skills/
./uninstall.sh  # removes only symlinks pointing into this repo, for both clients
```
`lineage/` stays stdlib-only; install Python tooling with `python3 -m pip install ruff mypy coverage`. Run the tier-2 gates with caches outside the tree: `PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache python3 -m unittest discover -s tests -t .`; `PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache python3 -m ruff format --check --cache-dir /tmp/claude-skills-ruff-cache .`; `PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache python3 -m ruff check --cache-dir /tmp/claude-skills-ruff-cache .`; `PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache MYPY_CACHE_DIR=/tmp/claude-skills-mypy-cache python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache`; and `PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache COVERAGE_FILE=/tmp/claude-skills-coverage python3 -m coverage run --branch -m unittest discover -s tests -t . && COVERAGE_FILE=/tmp/claude-skills-coverage python3 -m coverage report`. Bare mypy preserves the deliberate `lineage` + evaluator scope; do not pass a path. No mutation gate. For Node ≥22 run `(cd design-prototype/tools && npm ci && npm run test && npm run format:check && npm run lint)`; `npm ci` creates `design-prototype/tools/node_modules/`, never a root dependency tree. ShellCheck uses `git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error` for shipped shell entry points and generated hook templates. Tool dependencies remain declared and locked under `design-prototype/tools/` for copied target prototypes.

### Implementation execution commands

Start-impl compiles planning and worker payloads instead of treating a guide as
a worker prompt. The commands are:

    python3 start-impl/tools/round_manifest.py --request /private/tmp/round.json \
      --output /private/tmp/round-manifest.json
    python3 start-impl/tools/worker_brief.py --request /private/tmp/brief.json \
      --format json
    python3 start-impl/tools/quality_gate_receipt.py --root . \
      --request /private/tmp/gate.json --output /private/tmp/gate-receipt.json
    python3 start-impl/tools/local_ready_runner.py --root . \
      --manifest /private/tmp/round-manifest.json \
      --request /private/tmp/local-ready-launch-request.json \
      --output /private/tmp/local-ready-process-receipt.json
    python3 tools/skill_payload_budget.py --root . --format markdown

Quality receipts stay outside the repository and are reusable only on exact
identity equality. A round manifest is compiler-derived from caller-asserted
planning data, not a lineage integration or host dispatch/queue/wait fact, and
none of these commands writes lineage events or starts attempts. `--format
markdown` is inspection-only; dispatch uses canonical JSON. The payload checker reports the invocation kernel
and the actual compiled worker-brief byte size; start-impl has no budget
exception.

The local ready runner consumes a compiled manifest plus exact local argv and
isolated-worktree descriptors. Its external receipt is process-only: it proves
neither graph mutation nor verification nor user-facing delivery. Its full
contract is [`references/start-impl-local-ready-runner.md`](references/start-impl-local-ready-runner.md).

## Current State
- Skills are discovered from `*/SKILL.md`; the README inventory is checked against that filesystem source
- 24 review areas (17 core + 7 LLM/agentic, areas 18-24 N/A for non-AI projects)
- Skill instructions are English; the portable brain-memory operator prompt is Polish
- Shared references: use the authoritative `references/` inventory under Project Structure; do not maintain a live count in prose.
- impl-guide has a `--goal` mode that emits a handoff package (goal-doc + completion condition) for Claude Code's built-in `/goal` command — `/goal` then drives the implement → verify → re-plan loop autonomously
- brain-memory's portable bootstrap resolves a machine-local vault, keeps local vault, MCP/network, and Bot boundaries separate, and writes conscious V3 receipts only when warranted. The shared terminal contract adds one local, advisory `AI/Continuations/` pointer per completed top-level skill without multiplying V3 sessions or graph state; it binds `handoff_digest` while exposing independent `memory_write` and `handoff_delivery` facts, and repository code never claims `shown`. Use `doctor.sh --continuation-quality` to inspect it.
- The review lineage graph is repo-local, content-addressed, and append-only. [`references/lineage-v4.md`](references/lineage-v4.md) owns the full authority/lifecycle contract; only impl-verify may set `verified_resolved`, and a V3 vault note or terminal continuation is only a pointer.
- Four skills sit outside the repo-auditing norm; their design arguments — conversion's money-only axis, UX's Screen Job Map, legal's counsel handoff, and design-prototype's `.fig` ↔ HTML, comment and generated-artifact contracts — are in [docs/pipeline-notes.md](docs/pipeline-notes.md#review-skill-design-decisions). The Key Modules table owns their I/O
- Skill ownership is fenced explicitly: product-review asks *does this capability exist*, conversion-review *what does it cost at this funnel step*, ux-review *can the user understand and operate this*, legal-review *is it permitted, and what exactly is the question for counsel*, extended-code-review *is the implementation sound*
- `lineage/` layers so each module imports only downwards: `schema.py` (closed vocabularies, error types and validators) below `projection_handlers.py` (the twenty `_apply_*` handlers, mixed into `Graph`) below `model.py` (envelope, CAS and the writers). `model.py` re-exports the whole `schema` vocabulary, so `from lineage.model import …` is still the one import site. Beside them: `ingress.py` (review and merge admission), `resolver.py`, `snapshot.py`, `locator.py` (canonical document-locator parsing and ref binding), `attempt_header.py` (guide-bound attempt-header parsing), `findings_table.py` (canonical `## Findings` table reading, importing nothing from `lineage`), `projection.py` (the read-only `project-cases` path), `active_planning.py`, `linter.py` (`lint`), `profile_instrumentation.py` (opt-in context-local stage collection), `profile_harness.py` (derived routine census and disposable diagnostic runner), plus `cli.py` — one `run_*` handler per subcommand — and `legacy_bootstrap.py`; with the two package entry points that is 18 files. List and count are checked against `lineage/*.py` by `tests/test_claude_md_enumerations.py`; never fix either by hand. Dependency-free stdlib, a fully offline `unittest` suite, branch coverage **78.3%** gated at `fail_under=73` plus a diff-coverage gate on PRs
- How the current pipeline and lineage design was arrived at — the 1.17.0 rewrite-from-execution-evidence and the 1.18.0 currency window — is in [docs/pipeline-notes.md](docs/pipeline-notes.md#release-history)

## Known Issues & Tech Debt

Case IDs are authority; `CR-`/`IMPL-` keys are report-local. Read outcomes and
attempt history from the graph, never from this file:

```bash
# one case: attempts, earliest observation
python3 references/lineage-v4.py project-cases --root . --case-id {case_id}
# every case on the graph — what both sections are derived against
python3 references/lineage-v4.py project-cases --root .
```

**Both sections are re-derived, never edited in place.** Run the second command,
then the first per ID here: anything but `open` leaves *Open cases*. For *Not
graph cases*, match each subject against the `title` the same full-graph run
returns for every case — that is the only subject text the graph holds, and
`references/lineage-v4.md` `#### Matching a described subject to a case` states
how to report it. A match becomes a bullet with its ID; a miss is reported with
the number of titles compared. A case whose `absent` list carries
`TITLE_TRUNCATED` is inconclusive, never a miss — name it by ID and settle it
against its `earliest_observation` artifact.
`ambiguous` (divergent frontier) or `unavailable` (unknown ID) blocks it — say
so, don't fall back to reading. **No test asserts these outcomes**: the ledger
changes on every legitimate append, so one would fail on each; it belongs to the
post-report procedure. Last re-derived 2026-07-29, after the implementation
round admitted its own findings, over **113** cases — 93 `verified_resolved`
and 20 `open`, eight of which carry one `implemented` attempt each.

Low-impact and cosmetic items live in [docs/tech-debt.md](docs/tech-debt.md).
**Every case planned before 2026-07-29 is `verified_resolved`** — the last 20,
the process-debt round, closed against `sha256:b68e01fb…` by four verification
reports run as one session, one per guide, all four postflights `complete` with
`outstanding_case_ids` empty:
[v5-process](docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md) (12),
[pc-process](docs/impl-guides/pc-process-verify-art_pd_pcp_verify_20260728.md) (5),
[v5-verify](docs/impl-guides/v5-verify-findings-art_pd_v5v_verify_20260728.md) (2),
[pc-verify](docs/impl-guides/pc-verify-findings-art_pd_pcv_verify_20260728.md) (1).

**An engineering verdict in a report changes no case outcome — only a
`verification_recorded` event does.** One earlier verification run was BLOCKED
and appended nothing (`docs/impl-guides/…-verify-report-BLOCKED-20260727.md`,
deliberately unregistered); it is kept because its findings unblocked the
pipeline, not because it has authority.

### Open cases on the graph

**20 cases.** Eight carry exactly one attempt, all `implemented` / `unverified`
and integrated by the 2026-07-29 run; twelve have `attempt_count: 0`.

- **5 defects + 3 capabilities — implemented, awaiting `/impl-verify`.** The
  five came from the process-debt round's two verification reports
  ([verify-round-debt](docs/impl-guides/verify-round-debt-art_v5p_findings_plan_20260729.md),
  [attempt-hypothesis-provenance](docs/impl-guides/attempt-hypothesis-provenance-art_pcp_findings_plan_20260729.md));
  the three are the findings-on-graph proposal
  ([findings-graph-plan](docs/impl-guides/findings-graph-plan-art_fg_plan_20260729.md)).
  **`implemented` is not resolved** — only an `impl-verify` event closes one, so
  they stay here until that runs.
- **8 process defects** the 2026-07-29 run observed while executing itself,
  admitted from its own `## Findings` table by `art_impl_20260729` — the first
  use of `ingest-findings --artifact-file`. Unplanned.
- **4 capabilities** from the prototype stakeholder-loop proposals, **in
  implementation and awaiting integration / `/impl-verify`**:
  `art_prototype_loop_plan_20260728` covers exactly those four cases across 15
  cards. Read the guide's `case_ids` and the graph for authoritative state,
  never this summary prose.

The 2026-07-29 run took the three guides sequentially — all three edit
`start-impl/SKILL.md`; its receipts are the four `*_integration_20260729`
artifacts.

### Not graph cases — no review has observed these, so nothing can plan them

Seven items, in
[docs/pipeline-notes.md](docs/pipeline-notes.md#unobserved-debt--not-graph-cases):
the commit/cherry-pick recovery tension, the exclusion set not being bound to
the ref it produced, the POST-REPORT write that invalidates its own snapshot,
`legal-review` and `vault-review` not being graph nodes, silent parallel agent
execution, the template's missing monorepo guidance, and `/impl-verify`'s
missing capability-specific DoD check. Getting one planned means getting it
**observed** first — a scoped review, or a row in the next audit's findings
table.

**A keyword hit is not a match — read the title.** The 2026-07-28 re-derivation
over all 97 titles found one of these seven was a graph case all along; that
entry is rewritten above, and the episode is in
[docs/pipeline-notes.md](docs/pipeline-notes.md#gotchas--full-list).

### Closed work — kept for the lessons, not the cases

The pipeline review's 22 cases are `verified_resolved` and not listed here. What that round proved — mutation-probe against *the artifact the DoD names*, which mechanisms are validated and must not be "fixed", when to implement against the code rather than the card — is in [docs/pipeline-notes.md](docs/pipeline-notes.md#lessons-from-closed-work).

## Project Intelligence

### Critical Paths
- **Shared references pattern**: each skill dir has a `references -> ../references` symlink. This makes `references/filename.md` resolve correctly both in-repo and through Claude/Codex install symlinks. The top-level `references/` inventory is authoritative; do not mirror it as a counted prose list.
- **CLAUDE.md template unity**: three skills generate/update CLAUDE.md (learn-project, session-wrap-up, kickstart) — all reference `references/claude-md-template.md`. Template defines PI sub-categories and overflow rules (~5 per sub-section)
- **Memory is centralized with lifecycle**: all skills reference `references/memory-schema.md` — no inline instructions. Includes audit mechanism (>15 entries triggers review), staleness detection, consolidation rules
- **Dual memory layers**: session-wrap-up writes both project memory (`~/.claude/projects/{project}/memory/`) and global memory (`~/.claude/memory/`). Global = cross-project user preferences (communication style, decision patterns, universal feedback). Filter test: "would this help in a completely different tech stack?"
- **Design-prototype tools**: preserve the tested comments, frame-dump and changelog safety/boundedness contracts.

### Gotchas
- **`tests/` asserts exact strings inside SKILL.md files — the markdown layer is NOT untested.** `test_lineage_v4_code_product_contract.py`, `test_lineage_v4_conversion_ux_contract.py`, `test_lineage_v4_legacy_bootstrap.py`, `test_lineage_v4_merge.py`, `test_lineage_v4_routing_contract.py` and `test_brain_memory_local_only.py` read every skill's SKILL.md and assert literal headings and sentences — including line-wrapping and indentation. Any prose edit or vocabulary rename must run `python3 -m unittest discover -s tests -t .` before it is called done; a heading is not free to rename just because it is markdown
- **An exact-string test on a sentence the file also cross-references pins nothing.** These skills deliberately cite their own rules, so an unscoped `assertIn` passes even when the real instruction is deleted — the pointer satisfies it. Found by mutation sweep, twice, in tests written the same session. Scope every such assertion between two anchors (`start_impl_report_template`, `start_impl_lineage_block` are the helpers for this) and **mutation-check new pins**: break the subject, confirm the failure, restore. Three agents did this in one round and between them found one vacuous test and two vacuous assertions. **Corollary, from the verification that closed those 22 cases: probe the artifact the DoD names, not the nearest sentence.** Two of its 19 probes passed against prose the DoD never required — "A card carries no hypothesis" and the `Quality tier:` header line — while the things the DoD does require (the fenced card template, the whole tier-detection step) were pinned and caught the moment they were the mutation target. A probe that passes means "wrong target" at least as often as it means "vacuous test", and the two are told apart by re-reading the DoD, not by rewriting the test
- **`git merge-base --is-ancestor` cannot tell you whether cherry-picked work landed.** Cherry-pick mints a new hash, so the tagged commit is never an ancestor of `main` even when its content merged perfectly — measured `ancestor-of-main=no`, `patch-on-main=yes` on every tag this round. Use `git cherry main {tag}` (`-` = already in, `+` = not in) or `git log --cherry-pick --right-only main...{tag}` (empty = in). Ancestry is still the right check for the *other* question — did this agent build on the base I declared — and both uses now sit in `start-impl/SKILL.md` cross-referenced to each other. Beware when probing this: cherry-picking onto an unchanged parent reproduces the identical hash, so a naive experiment "proves" ancestry works
- **A fix that names its sites will be incomplete, and the guard is an absence test.** Five rounds have hit this ([first three](docs/pipeline-notes.md#gotchas--full-list)). A DoD phrased against whichever site the reviewer looked at is satisfied while the defect is live. Two habits fix it: `start-impl`'s "find all occurrences" step, and a test asserting the **absence of the pattern across every file that could hold it** (`tests/test_lineage_v4_artifact_names.py`) rather than the presence of the fix where you touched. Where two sets must agree, assert the **containment direction** (`tests/test_lineage_v4_planning_window.py`) — equality is the wrong assertion and a list drifts. **The shape to copy**: `SilentRequestDefaultInventoryTests` classifies every `request.get` default in `lineage/cli.py` from the source, asserts no unguarded one survives, and separately asserts the classifier is not vacuously empty. All three parts are needed — the first two both pass when the matcher is broken. It also found four sites the card's own wording would have missed (fail-open scalars), which is the rule applying to the card that states it. **Derive the set instead where you can**: `FINDINGS_TABLE_ARTIFACT_TYPES` is `CASE_OPENING_ARTIFACT_TYPES` minus one member, so a future case-opening type is covered by default rather than silently exempt
- **Scope an exact-string pin between anchors *and* assert the cross-reference is absent from the slice.** `MergeReviewsMatchColumnContractTests` (`tests/test_lineage_v4_merge.py`) goes one step past the anchor rule: it asserts the restating sentence is **not** inside the scoped region, so a pointer provably cannot satisfy the pin. Anchors alone still let a nearby cross-reference pass; this is the shape to copy
- **Broken symlinks are silent, and a worktree makes a healthy repo look broken.** `install.sh` now fails loudly on a non-resolving `{skill}/references`, and a test asserts every skill — but that test **skips** inside Claude Code's `isolation: "worktree"`, which is a `core.symlinks=false` checkout where every link materializes as a 13-byte regular file and `git status` still reports clean. Run the check in the main tree only; an agent that "fixes" it from inside a worktree commits regular files over the real symlinks. Full history in [docs/pipeline-notes.md](docs/pipeline-notes.md#gotchas--full-list)
- **The snapshot deliberately does not read `.gitignore`, so an ignored non-metadata file remains in scope.** Fixed at the source: the gate commands under Environment & Setup redirect `.coverage`, `.ruff_cache/` and `.mypy_cache/` outside the tree, and running all four verbatim was re-measured on 2026-07-28 to leave the digest identical. Generic generated paths still belong in `.review-lineage/snapshot-exclusions.json`, which changes fresh heads only. `.DS_Store` is the narrow global exception: it is host-local Finder metadata with no reviewable source meaning at any depth, so it belongs in `DEFAULT_EXCLUSIONS`; each manifest persists its complete effective set and `verify_snapshot` replays that set exactly, keeping a later default change out of historical verification. Full history in [docs/pipeline-notes.md](docs/pipeline-notes.md#gotchas--full-list)
- **A probe that "passes" may be pointed at nothing, and the byte count will not tell you.** One verification session produced four vacuous probes in a row, each reporting `BYTE-IDENTICAL` over a usage error or a short-circuit — one of them the same 288 bytes as the real answer. Assert on the exit code **and** the output's first characters before believing any purity comparison or CLI reproduction ([shapes](docs/pipeline-notes.md#gotchas--full-list))
- **Line-number citations are already ~75% stale before anyone moves code** ([the measurement](docs/pipeline-notes.md#gotchas--full-list)). Cite the **symbol**, not the line; a symbol reference cannot drift on a move. Grep both `(model|cli)\.py:[0-9]+` **and** bare `` `:NNN` `` continuations — the second form sits on a different line from its anchor and survived the first sweep

The overflow — a defect surviving a large suite on a boundary no test crosses, a two-commit refactor halved by a single-commit pick, a gate carrying a second rule documented in another skill's `SKILL.md`, a marker phrase satisfied by prose that merely quotes it, a report-the-result DoD bullet closing by omission, a Files-changed column that comes from card scope rather than the diff, hand-authored `recorded_at` blocking the ledger for the length of the offset, the four vacuous-probe shapes, a pinned sentence colliding with changed behaviour, why an inlined reference drifts, the byte-cap fix, the silent-symlink history, the `fs.readFileSync` `length` trap, and three install/settings facts — is in [docs/pipeline-notes.md](docs/pipeline-notes.md#gotchas--full-list). Count it there, not here

### Things That Look Wrong But Aren't
- **Skills are globally installed** (`~/.claude/skills/` and `~/.codex/skills/`): available in every project, not per-repo — intentional
- **Pipeline is user-driven**: skills suggest next steps but never auto-invoke each other

### Tool & Workflow Notes
All 37 entries live in [docs/pipeline-notes.md](docs/pipeline-notes.md) — open the one section you need, never the whole file.

- **[Lineage graph operation](docs/pipeline-notes.md#lineage-graph-operation)** — 11 entries. What actually moves `current_refs`, why `STALE_CODE_HEAD` is a missing record rather than a refused permission, what `V4` versions, the admission/planning window, and the legacy-ledger cutover
- **[Implementation execution](docs/pipeline-notes.md#implementation-execution)** — 7 entries. Worktree isolation with immutable `impl-save/{letter}-<commit>` tag anchoring, why cherry-pick needs a committed base, exclusive file ownership and the deferrals it creates, per-card model routing, the `--goal` handoff
- **[Review skill design decisions](docs/pipeline-notes.md#review-skill-design-decisions)** — 10 entries. Why design-prototype's zstd/URL-parameter contract holds, why conversion-review scores money only and how its ordering rule degenerates without analytics, ux-review's deliberately split PREPARATION, legal-review's counsel handoff, vault-review's cross-repo read-only rule
- **[Skill mechanics and arguments](docs/pipeline-notes.md#skill-mechanics-and-arguments)** — 4 entries. Trigger matching against the `description` field, the optional argument each skill accepts, latest-changes-review's smart scope, kickstart's existing-project guard
- **[Quality, versioning and context flow](docs/pipeline-notes.md#quality-versioning-and-context-flow)** — 6 entries. The three quality tiers and where each one runs, the versioning policy's reach across five skills, the six untagged changelog-only versions, review agentization and its total-failure mode, who writes CLAUDE.md versus memory
