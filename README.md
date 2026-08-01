# Claude Code & Codex Review-Driven Development Toolkit

A review-driven development toolkit for [Claude Code](https://docs.anthropic.com/en/docs/claude-code) and Codex. Its skills provide persistent project knowledge, structured reviews, guided implementation workflows, design-prototype construction, and a portable shared operational memory.

## The Problem

Every coding-agent session starts from zero. It doesn't know your project conventions, hasn't seen the codebase, and will happily reinvent patterns that already exist. You end up re-explaining the same things, catching the same mistakes, and hoping nothing slips through.

These skills fix that by creating a **review-driven loop**: learn the project, review the code, plan improvements, implement them, verify, repeat. Each step feeds context to the next — across sessions, not just within one. The review lineage graph adds a repo-local, append-only record of cases, so a repeated report is tied to the same logical problem and exact evidence instead of being mistaken for a fresh loop. `V4` is the version of that graph's on-disk format and of the contract it enforces, not the toolkit version — see [what "V4" versions](references/lineage-v4.md#what-v4-versions).

### Upgrading an older V4 ledger

A lineage graph already written in the current lean V4 on-disk format continues
normally. An older ledger is deliberately not patched in place: it is archived
byte-for-byte beside the tree (this repository's own snapshot-manifest-era
ledger sits at `.review-lineage-archive/20260731-v4/` with its cutover receipt)
and a fresh root starts at the next review ingest, bound to a plain git commit
SHA on a clean tree. The archive is historical context, not graph authority; no
old guide, attempt, verification or `verified_resolved` state continues, and
still-open work crosses only as a markdown backlog export.
Run a new root review before planning again.

### V4 sidecar storage

After the explicit V4 storage cutover, the live graph is stored as immutable,
content-addressed Git transaction refs rather than event files in the checkout.
`.review-lineage/v4/events/` is then a read-only legacy source: it can be
replayed and imported byte-for-byte by the cutover procedure, but no active
writer may append to it or use it as a fallback. A clone receives the ledger
through the declared sidecar transport and validates it before reading or
writing; an ordinary branch fetch alone is not evidence that those refs arrived.

When a pipeline finalizes a report, `pipeline_settlement` atomically publishes
the run, the committed document's exact byte/ref binding, and the graph move in
one sidecar transaction. It records the producer's own document commit; it is
not an external movement, a repair claim, or a shortcut around an attempt.

## What You Get

### Skills at a glance

| Skill | Role |
|---|---|
| `/kickstart` | Bootstrap a new project with working conventions. |
| `/learn-project` | Discover an existing project and prepare its durable context. |
| `/design-prototype` | Build a fact-checked clickable prototype, stakeholder comment loop, and editable Figma export. |
| `/extended-code-review` | Audit the codebase across the full review areas. |
| `/redo-code-review` | Re-audit and compare against a previous review. |
| `/latest-changes-review` | Review the current diff and latest code change. |
| `/product-review` | Identify product gaps and development opportunities. |
| `/ux-review` | Audit the user experience, interface, and data architecture. |
| `/conversion-review` | Audit an e-commerce funnel for conversion loss. |
| `/legal-review` | Map regulatory exposure for counsel handoff. |
| `/vault-review` | Audit an agent-populated Obsidian vault and its bot configuration. |
| `/merge-reviews` | Merge explicitly selected review receipts without changing cases. |
| `/impl-guide` | Turn active cases into one immutable implementation guide. |
| `/start-impl` | Implement one exact guide through tracked attempts and integration. |
| `/impl-verify` | Independently verify one guide and record case outcomes. |
| `/open-threads` | Re-derive open work across named lineage graphs into a dated operational sweep. |
| `/session-wrap-up` | Preserve end-of-session project context and durable memory. |
| `/brain-memory` | Read and consciously record shared operational memory. |

### Setup & Onboarding

**`/kickstart`** — Bootstraps a new project from scratch. Creates directory structure, error handling patterns, configuration, tooling, and a CLAUDE.md that teaches future sessions how to work in this codebase.

**`/learn-project`** — Onboards Claude to an existing project. Scans the codebase, identifies conventions, architecture, and patterns, then generates a CLAUDE.md so every future session starts with full context.

### Design & Prototyping

**`/design-prototype`** — Builds the artifact the reviews then audit: a clickable, brand-accurate, fact-checked prototype of a product or a redesign. Static HTML screens at fixed viewport widths (desktop plus a separate mobile-web set), one token stylesheet borrowed from the design system and skinned with the brand, one shared interaction engine whose state carries across screens through `localStorage` and the URL, and concept variants gated by body data attributes rather than by forked scripts. Numbers, counts, facets, legal identity and commercial machinery are mined from the live product first — an invented figure is what loses a stakeholder meeting. Demo controls never enter the product UI: they live in a floating **Prototype · settings** panel (language · desktop ↔ mobile · signed out/in · card density · demo inventory), and every switch is also a URL parameter, which is what makes each state linkable, reviewable in isolation and exportable. Published prototypes can opt into allowlisted stakeholder pins and private reply/resolve threads, a lazy changelog and documented use-case sheets, and a CI refresh that regenerates committed review artifacts without adding a screen build step. Two deliverables, always: a review-hub landing page anyone can open, and one editable Figma `.fig` with every screen, language and state as a frame — generated by the bundled pipeline, which also **reads** `.fig` exports (fonts, colours, tokens, frames rendered back to HTML) with no Figma account, plugin or token.

### Code Review & Analysis

**`/extended-code-review`** — A thorough 24-area code audit. Checks everything from error handling and security to naming consistency and test coverage. Produces a detailed report with prioritized findings, and updates CLAUDE.md with discovered patterns and issues.

**`/redo-code-review`** — Re-runs the full audit and compares it against the previous version. Shows what improved, what regressed, and what's new. Use it after implementing fixes to measure progress.

**`/product-review`** — Analyzes the project from a product perspective. Inventories current features, identifies gaps, and proposes improvements sorted by impact vs effort.

**`/ux-review`** — A UI, UX and data-architecture audit of a running application, settled against its source code. It opens with a **first-run pass**: a walk to the product's primary outcome consulting nothing — no README, no source, no in-app help — keeping a consult log where every "I had to look this up" is a finding naming the screen that failed to explain itself. Only then does it read the docs and derive a **Screen Job Map** (what each screen is for, and the information the user needs, ranked) that gives attention and space findings something to be measured against. 18 areas: visual hierarchy and space economy, typography, contrast, spacing, navigation, forms, feedback, non-ideal states and recovery, loading and data freshness, responsiveness, interactive elements, consistency, accessibility, microcopy and localisation, user flows, edge cases, mobile, and self-explanation with a first-run budget — onboarding may exist for consent, permissions and login, but every screen that teaches a *feature* is a finding against the UI that could not explain itself. Code is read only as evidence for something the user experiences: whether a state exists at all, whether an async surface has a placeholder, what sets and clears a badge, whether a gesture is the only path. Measured values are the default evidence; screenshots are for what only the eye can settle. Re-running produces a delta report.

**`/conversion-review`** — A conversion-optimization audit of a running e-commerce product. It first derives the KPI tree itself — from the live product and the code, not from a briefing — then walks the funnel in a browser (mobile first, secondary markets, reject-all consent, failure paths), reading the code as evidence. 28 areas: instrumentation, conversion truth and behavioural-data granularity, marketing-automation capability (profiles, triggers, recommendations), consent architecture and consent-click burden, entry intent, search and dead ends, speed and silent breakage, viewport economics and attention hierarchy, decision support, offer and price integrity, trust and dark patterns, forward momentum (step justification, exit inventory, preselection, prefill, interaction cost), checkout, payment methods and authorization, promo and reference prices, purchase-path accessibility, AOV levers, the pre-conversion ladder for users who will not buy today, post-purchase surface, the post-conversion lifecycle (unpaid-order recovery, status communication, the wait before fulfilment) and marketplace supply. Findings are ranked P0 (purchase/booking) → P1 (AOV, acceptance rate, opt-ins, retention) by a printed lexicographic rule — no invented uplift percentages, no composite score. Nothing but money scores: regulatory exposure leaves as non-blocking side-notes for `/legal-review`, because a citation is the cheapest finding an auditor can produce and any ranking that lets it compete fills up with compliance the moment the analytics access is missing. It also classifies the artifact before it starts — a live product, a staging build or a clickable design prototype — and in PROTOTYPE mode it changes what counts as a finding at all: decisions the design has already made and will pay for, not everything a prototype has not built yet, with unresolved decisions recorded separately as handoff gaps. Re-running produces a delta report.

**`/legal-review`** — A consumer-law, data-protection, accessibility and platform-rule audit of a digital commerce product, for EU and CEE markets. **It never returns a verdict and it is not legal advice** — what it produces is the thing counsel never gets and always needs: a jurisdiction-split, evidenced map of what the product actually does, the instrument each behaviour engages, and a question that can be answered yes or no. 24 areas: trader identity, applicability and the document set; misleading and blacklisted practices, dark patterns, claim substantiation, review authenticity, ranking transparency; total price, reference prices, payment surcharges, subscriptions; pre-contractual information and the order button, the withdrawal right and its exemptions, terms versus what the backend enforces, package travel; consent and ePrivacy, lawful basis, data-subject rights as product surfaces, the marketing/transactional boundary; accessibility as an obligation, marketplace duties, app-store and card-scheme rules. Findings carry an exposure level and a confidence level (`settled` / `transposition-dependent` / `open`), and the report splits into two lists on purpose: what engineering can fix this week, and the one-page set of questions for a lawyer. No fine estimates, no invented articles, no drafted clauses.

**`/vault-review`** — A quality audit of an Obsidian knowledge vault populated by an AI agent (like OpenClaw). Scans notes, facts, intelligence, and artifacts across 20 areas, traces every systemic defect back to the bot's configuration files, and produces a repair & development guide for the bot. Runs in the vault; the report lands in the bot workspace's `docs/audits/`, ready for `/impl-guide`.

**`/latest-changes-review`** — A fast review of just your recent changes (uncommitted work + last meaningful commit). No report file — feedback goes straight to chat. Use it anytime for a quick sanity check before committing.

**`/merge-reviews`** — Creates a presentation-only merge of explicit code, product, UX, conversion and legal review receipts from the lineage graph. It may list candidates, but never chooses `latest`: every source needs its exact artifact ID/digest/run/ref receipt on one graph frontier. Grouped findings retain all canonical case IDs and source observations; the merge cannot open, relate, resolve, or otherwise change a case. It normalizes severity scales without overriding the ones the source reports already computed, and refuses to card anything a source marked non-actionable — a legal side-note, a counsel question, a handoff gap.

### Planning & Implementation

**`/impl-guide`** — Resolves explicit active cases and turns them into an immutable actionable plan. Breaks findings into cards with dependencies, groups them into parallel workstreams, and defines done criteria for each; it creates a planning run and guide artifact only. Add `--goal` to also emit a handoff package bound to the lineage graph, for Claude Code's built-in `/goal` command.

**`/start-impl`** — Executes an exact guide as a concrete attempt on an immutable code head. It launches parallel workstreams, records integration/reconciliation events, runs tests, and may mark work implemented — never a finding resolved.

**`/impl-verify`** — Verifies one exact guide + attempt + code ref. It records observations for every case and is the only step permitted to set `verified_resolved`; tests do not imply merge, deploy, or live verification. After a verified legacy archive cutover, an explicitly byte-pinned old guide may instead receive a read-only detached assessment — useful, but never graph closure or input to planning/implementation.

### Session Management

**`/session-wrap-up`** — Preserves everything Claude learned this session so the next one picks up seamlessly. Commits work, updates CLAUDE.md with new knowledge, writes project and global memory, and proposes command allowlist optimizations. Where a shared brain-memory vault is configured on the machine, it also consciously distils the session's durable results, routes each one to its canonical note, and appends a single V3 record directly to the local vault — never an auto-summarized transcript, OpenClaw dispatch, or admission-gated task. Its terminal continuation is a separate one-per-invocation pointer, never a second V3 session note.

**`/brain-memory`** — Uses Mateusz’s shared Obsidian `AI/` memory across Codex, Claude Code and OpenClaw: owner profile, working agreement, current state, semantic vault search and append-only session notes. Durable session knowledge is consciously distilled and routed to its canonical source; Codex/Claude V3 receipts are direct local writes and never depend on OpenClaw, MCP, admission capacity, or the bot host. V3 records also distinguish plan, implementation, verification and deployment with compact semantic summaries and provenance. Every completed top-level skill additionally has one compact `AI/Continuations/` pointer containing its exact advisory handoff; it is local-only, idempotent, non-recursive, and neither a report copy nor graph authority. Read-only checks validate both channels and exercise real MCP retrieval against local fixtures. Final impl guides and audits can be retrieved directly through bounded opaque artifact handles, without mirroring a worker stream into `AI/`. Its portable setup configures the local vault path per machine, preserves unrelated hooks, and keeps MCP connectivity separate from local vault access.

## Typical Workflows

### "I'm starting a new project"

```
Session 1:  /kickstart → write code → /latest-changes-review → /session-wrap-up
Session 2+: write code → /latest-changes-review → /session-wrap-up
```

Kickstart creates the project skeleton and CLAUDE.md. You write code, review changes as you go, and wrap up when done. Each subsequent session picks up where the last left off thanks to CLAUDE.md — just start coding.

### "I have an existing codebase and want to improve it"

```
Session 1:  /learn-project → /session-wrap-up
Session 2:  /extended-code-review → /session-wrap-up
Session 3:  /product-review → /session-wrap-up
Session 4:  /merge-reviews → /impl-guide → /session-wrap-up
Session 5:  /start-impl → /session-wrap-up
Session 6:  /impl-verify → /session-wrap-up
Session 7+: /redo-code-review → ... (repeat cycle)
```

Each skill gets its own session. They consume significant context (deep codebase scans, 24-area audits, parallel agent workstreams), so a fresh session means more room for thorough work. `/impl-verify` runs separately from `/start-impl` on purpose — fresh eyes catch things the implementer's session would gloss over. In a continued flow on the lineage graph, each step also receives the exact project/case/attempt/artifact IDs, immutable refs, and graph frontier; it never relies on whichever report happens to sort last.

### "Quick sanity check on my changes"

```
/latest-changes-review
```

One command, instant feedback in chat. No files generated, no ceremony. Works anytime — mid-session, before a commit, during a PR.

### "My AI assistant's Obsidian vault needs an audit"

```
Session 1 (cwd = the vault):         /vault-review → review the report
Session 2 (cwd = the bot workspace): /impl-guide → /session-wrap-up
Session 3 (cwd = the bot workspace): /start-impl → /session-wrap-up
```

The review runs where the content is (the vault, read-only), but the report and all fixes live where the bot is configured (its git-tracked workspace). Findings are classified [BOT]/[CONTENT]/[HUMAN]/[MIXED] — config fixes implement directly, content cleanups become cards with explicit backup steps.

### "My shop converts badly and I don't know where the money leaks"

```
Session 1:  /conversion-review → review the report (findings ranked P0 → P1)
Session 2:  /impl-guide docs/audits/conversion-review-report-v1.md critical → /session-wrap-up
Session 3:  /start-impl → /session-wrap-up
Session 4:  /impl-verify → /session-wrap-up
Session 5:  /conversion-review  (delta: what got fixed, what regressed, how the KPIs moved)
```

The review drives the running product in a browser and reads the code to settle what the browser
only raises. It never completes a real purchase and never enters real payment data — a checkout
that cannot be exercised in a sandbox is itself a finding. Without analytics access it still
produces the full finding list, labelled HEURISTIC, with the sizing marked as assumed. If it hands
back a non-empty legal side-notes table, run `/legal-review` rather than acting on the notes.

### "Is any of this actually allowed?"

```
Session 1:  /legal-review → review the report
Session 2:  the "Ask counsel" page → a human lawyer
Session 3:  /impl-guide docs/audits/legal-review-report-v1.md critical → /session-wrap-up
Session 4:  /start-impl → /session-wrap-up
Session 5:  /legal-review  (delta — and it re-checks the law, not only the product)
```

Run it on its own, or after `/conversion-review` when that review handed back side-notes. The report
deliberately splits in two: engineering work that can ship immediately, and a one-page set of
questions only a lawyer can answer. Nothing in the second list becomes a card — an agent
implementing its own guess at a legal answer is worse than the original defect. It is not legal
advice, it names no fine figures, and it never invents an article number.

### "I need to show them the redesign, not describe it"

```
Session 1:  /design-prototype  → screens + engine + panel + review hub → publish
Session 2+: /design-prototype  (workshop rounds, live with stakeholders)
Session N:  /ux-review | /conversion-review | /legal-review  → against the published URL
Session N+1: /impl-guide → /start-impl → /impl-verify
```

The prototype is a build artifact, not a review: it opens no case and writes no lineage event. It
becomes pipeline input the moment a review turns it into findings. Reviews run in a **new** session
against the published URL — the session that built the screens is the worst judge of them. Between
rounds, an approved variant is never edited in place: the next concept is a copy, and the losing one
is archived rather than deleted, because the decision trail is half of the next workshop's argument.

### "This is a design prototype, not a live shop"

Point `/conversion-review` at it anyway. It detects the artifact's maturity from the absence of a
backend, payment integration and tracking, switches to PROTOTYPE mode, and changes the question from
*where does money leak* to *which decisions this design has already made will cost money once built*
— plus what it gets right that a later cleanup would destroy. Everything the prototype has simply
not built yet is scaffolding and is out of scope; the decisions it leaves open are recorded
separately as handoff gaps, so the report stays about the design rather than about its maturity.

### "I want to plan and execute a big refactor"

```
Session 1:  /extended-code-review → /session-wrap-up
Session 2:  /impl-guide → /session-wrap-up
Session 3:  /start-impl → /session-wrap-up
Session 4:  /impl-verify → /session-wrap-up
Session 5:  /redo-code-review → /session-wrap-up  (compare with previous audit)
Session 6:  /impl-guide → ... (next iteration)
```

Each skill gets a fresh session with maximum context available. A full 24-area audit fills the context window — starting `/impl-guide` in a new session means it can fully focus on planning without leftover review context. `/start-impl` spawns parallel agents that need room. `/impl-verify` runs separately — fresh eyes catch things the implementer's session would overlook, same principle as having someone else review your code. Repeat the cycle until the delta review comes back clean.

## Pipeline

```
NEW PROJECT                    EXISTING PROJECT           DESIGN ARTIFACT
     │                                │                        │
 /kickstart                     /learn-project          /design-prototype
     │                                │                  (screens · engine ·
     └──────────┬─────────────────────┘                   panel · hub · .fig)
                │                                                │
           CLAUDE.md ready                                 published URL
                │                                                │
                │   ┌────────────────────────────────────────────┘
                │   │   the prototype is audited as a running artifact;
                ├───┘   it opens no case until a review turns it into findings
                │
        ┌───────┴────────┬────────────┬──────────────┬───────────────┐
        │                │            │              │               │
/extended-code-review  /product-review  /ux-review  /conversion-review  /legal-review
        │                │            │              │               │
        └───────┬────────┴────────────┴──────────────┴───────────────┘
                │
          /merge-reviews (optional — when two or more reports exist)
                │
  lineage graph writers + linter (exact cases, artifacts, attempts, immutable refs)
                │
           /impl-guide ──→ /start-impl (one exact attempt)
                │                    │
                │              integration / reconciliation events
           /impl-verify (only closure gate)
                │
        ┌───────┴───────┐
        │               │
   ✅ verified cases    active cases → /impl-guide (new immutable plan)
        │
  /redo-code-review (delta)
        │
  /session-wrap-up

  ─── autonomous loop ───
  /impl-guide --goal  ──→  emits a goal-doc + completion condition
                │
         paste condition after  /goal
                │
   /goal drives the loop each turn until the condition is met (or a guardrail stops it):
   resolve → /start-impl → /impl-verify → business-verify → /impl-guide (exact active cases) → repeat

  ─── at any time ───
/latest-changes-review (review latest code changes)

  ─── across explicitly named lineage graphs ───
/open-threads ──→ dated operational sweep (not a graph artifact) ──→ lawful per-artifact route

  ─── shared operational memory ───
/brain-memory (Codex / Claude Code / OpenClaw)

  ─── agent-populated vault (e.g. OpenClaw) ───
  /vault-review (run in the vault)
        │
   /impl-guide → /start-impl → /impl-verify (in the bot workspace)
```

## Installation

```bash
git clone https://github.com/mkoslacz/claude-skills.git ~/claude-skills
cd ~/claude-skills
./install.sh
```

This symlinks each skill to both `~/.claude/skills/` and `~/.codex/skills/`, making them available globally in Claude Code and Codex. Existing symlinks to another location are left untouched. Edits in this repo take effect immediately — no reinstall needed.

To remove:

```bash
./uninstall.sh
```

## Where Reports Go

| Report | Path |
|--------|------|
| Code review | `docs/audits/code-review-report-v{N}.md` |
| Product review | `docs/audits/product-review-report-v{N}.md` |
| UX review | `docs/audits/ux-review-report-v{N}.md` |
| Conversion review | `docs/audits/conversion-review-report-v{N}.md` |
| Legal review | `docs/audits/legal-review-report-v{N}.md` |
| Vault review | `{bot-workspace}/docs/audits/vault-review-report-v{N}.md` |
| Merged review | `docs/audits/merged-review-v{N}.md` |
| Implementation guide | `docs/impl-guides/{report-name}-impl-guide-{artifact_id}.md` |
| Goal-doc (`--goal`) | `docs/impl-guides/{name}-goal-{artifact_id}.md` |
| Implementation report | `docs/impl-guides/{name}-impl-report-{artifact_id}.md` |
| Verification report | `docs/impl-guides/{guide-name}-verify-report-{artifact_id}.md` |
| Latest changes review | Chat only — no file output |

Reports are versioned (`v1`, `v2`, ...) so you never overwrite previous runs.

`/design-prototype` writes no report. Its output is the prototype repository itself — screens, `tokens.css`, `proto.js`, `index.html` (the review hub), `preview-*.png`, `research/`, `tools/`, optional private `comments/` dumps, generated `changelog.json` and use-case documentation, and one current `.fig` — published as a URL and summarized in chat.

## How It Works

Each skill is a markdown file (`SKILL.md`) with YAML frontmatter and instructions for Claude Code and/or Codex. The review skills have no runtime dependency or build step. The optional `brain-memory/setup/` bootstrap additionally requires `bash`, `jq`, `python3` with its standard library, local agent CLIs and, for semantic search, a separately verified SSH/Tailscale path.

Skills are installed as symlinks from `~/.claude/skills/{skill-name}/` and `~/.codex/skills/{skill-name}/` pointing into this repo. They share common reference files (review checklists, templates, memory schemas) via a `references/` directory.

### Shared Brain Memory on another machine

After cloning the repository and running `./install.sh`, use the portable bootstrap from `brain-memory/setup/`:

```bash
cd brain-memory/setup
./setup.sh --vault "/absolute/path/to/brain" --agents codex,claude --dry-run
./setup.sh --vault "/absolute/path/to/brain" --agents codex,claude --apply
./doctor.sh
./doctor.sh --session-quality
./doctor.sh --continuation-quality
```

The vault path is stored only in that machine’s `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json`. If SSH host identity or Tailscale is not independently verified yet, use `--skip-mcp`; local vault memory remains available and MCP can be added later. See [the bootstrap guide](brain-memory/setup/README.md) and [the paste-ready other-machine prompt](brain-memory/setup/PROMPT-OTHER-MACHINE.md).

After its own gates, every top-level skill uses the shared terminal contract to
show one exact handoff and persist one compact append-only pointer under
`AI/Continuations/`. The writer is local-only: it never contacts a network,
MCP, SSH, or `Bot/Inbox`, and it does not invoke another skill, create a V3
session record, or alter lineage state. Its visible `memory_write` result is
either `available`, `unavailable`, `blocked`, or `write_failed`; use
`./doctor.sh --continuation-quality-only` to inspect just this channel before
the first record.

The key mechanism is **CLAUDE.md** — a project-level file that skills read and write. It acts as persistent memory across sessions: conventions, architecture, known issues, and project intelligence. When you run `/learn-project` or `/session-wrap-up`, they update CLAUDE.md so the next session inherits everything the previous one learned.

## Versioning

The toolkit uses a single semver version for all skills.

- **Check current version:** `cat version.txt` at the repo root
- **Changelog:** `CHANGELOG.md` at the repo root, following [Keep a Changelog](https://keepachangelog.com/) format
- **Where it appears:** report-generating skills include the version in report metadata; interactive skills display it at the start of output

## Adding a New Skill

```bash
mkdir my-skill
# Create my-skill/SKILL.md with name + description in YAML frontmatter
./install.sh
```

See existing skills for the pattern. The `description` field in frontmatter should include trigger phrases so the target agent knows when to suggest the skill.

## License

MIT — see [LICENSE](LICENSE) for the full text.
