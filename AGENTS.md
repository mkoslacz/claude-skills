# Codex Skills

## Overview

This repository is a review-driven toolkit for Claude Code and Codex. Its
current skill coverage is discovered from `*/SKILL.md`; the README inventory
and contract tests derive from that same filesystem source.

Read [`CLAUDE.md`](CLAUDE.md) for the full project intelligence shared with Claude Code. This file is the Codex-specific entry point and must stay consistent with it.

## Installation

`./install.sh` creates safe symlinks for every skill in both:

- `~/.claude/skills/`
- `~/.codex/skills/`

It updates only symlinks already owned by this repository and leaves a same-named foreign symlink untouched. `./uninstall.sh` removes only this repository's symlinks.

The skills themselves are Markdown. The optional `brain-memory/setup/` bootstrap requires Bash, `jq`, `python3` with its standard library, the local Codex/Claude CLIs and, for semantic search, a separately verified SSH/Tailscale path.

## Project structure

```text
{skill-name}/
  SKILL.md
  references -> ../references
  tools/ templates/                 # optional executable material (design-prototype, brain-memory/setup)
references/                         # shared review, memory and quality material
lineage/                            # dependency-free append-only review lineage graph + linter (Git-ref sidecar after cutover)
docs/audits/                        # versioned review reports
docs/impl-guides/                   # implementation and verification reports
brain-memory/setup/                 # portable shared-memory bootstrap
version.txt                         # single semver source of truth
CHANGELOG.md
install.sh / uninstall.sh
```

Every skill has `SKILL.md` and a `references -> ../references` symlink. Keep shared content in `references/` rather than duplicating it between skills.

## Skills

| Skill | Role |
|---|---|
| design-prototype | Build a clickable, fact-checked design prototype and export it to an editable `.fig` |
| kickstart | Bootstrap a new project |
| learn-project | Discover an existing project and prepare its context |
| extended-code-review / redo-code-review / latest-changes-review | Full, delta and fast code review |
| product-review / ux-review / conversion-review / legal-review / vault-review | Product, visual, e-commerce-conversion, regulatory-exposure and Obsidian-vault reviews |
| merge-reviews | Consolidate explicit code, product, UX, conversion and legal review receipts |
| impl-guide / start-impl / impl-verify | Plan, implement and verify work |
| session-wrap-up | Preserve project context at session end |
| brain-memory | Shared Obsidian operational memory for Codex, Claude Code and OpenClaw |

## Shared Brain Memory

`brain-memory` is the portable procedure for Mateusz's shared Obsidian `AI/` memory: owner profile, working agreement, current state, session history and optional semantic search through `openclaw_memory`.

- Resolve the vault path only from `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json` (`vault_root`). Never copy a path from another machine.
- At relevant session start, read `<vault_root>/AI/__manifest.md`, then the working agreement and owner profile. Search `AI/Sessions/` before starting from zero.
- Write a new append-only `AI/Sessions/YYYY-MM-DD-HHMM-codex-<slug>.md` only for durable results: decisions, artifacts whose context is not recoverable from the artifact itself, non-obvious facts, useful failures, or user preferences. First distil and route every durable item to its canonical source, then record its routing, delivery state and evidence in the note.
- Codex and Claude Code write that qualifying V3 receipt directly to the configured local vault. OpenClaw, `openclaw_memory`, admission slots, and bot-host availability are never prerequisites; `Bot/Inbox` is not a receipt fallback.
- Every completed top-level skill also writes one compact, advisory append-only pointer under `AI/Continuations/` through the shared terminal contract. It is not a V3 session record, graph authority, Bot dispatch, or network/MCP action; retries with the same terminal facts are idempotent. The v2 payload binds the exact handoff to `continuation_id` and `handoff_digest`; `memory_write` and `handoff_delivery` remain independent, and repository code reports only `unobserved` or `host_required` delivery, never `shown`.
- Do not mirror OpenClaw worker streams or final reports into `AI/`. The canonical MCP may expose only final `docs/impl-guides` and `docs/audits` through returned opaque `artifact://docs/...` handles; call `read_memory_source` with that handle, never a workspace path. The builtin index's raw stream is gateway-filtered; use verified QMD only if strict index-level exclusion is required.
- Do not write to `Drafts/`, `Quicknotes/` or `Dashboards/`. `Bot/Inbox/` is the deliberate path to dispatch OpenClaw.
- Local vault access and MCP connectivity are separate. When MCP is unavailable, report `host-key-unverified` or `network-unverified` and continue with the local vault.

### Portable second-machine setup

The canonical files are:

- [`brain-memory/setup/README.md`](brain-memory/setup/README.md) — procedure and safety model;
- [`brain-memory/setup/PROMPT-OTHER-MACHINE.md`](brain-memory/setup/PROMPT-OTHER-MACHINE.md) — paste-ready Polish prompt for Codex;
- `setup.sh`, `doctor.sh`, `uninstall.sh` — dry-run-first installation, diagnostics and rollback.

The bootstrap stores the local path in XDG config, merges only marked global pointer blocks and SessionStart hooks, and preserves unrelated `hooks.json`, `settings.json`, `AGENTS.md`, and `CLAUDE.md` content.

Codex hook trust is a human step: after setup, inspect and trust the exact hook through `/hooks`; never use `--dangerously-bypass-hook-trust`. Session persistence is consciously manual — no untrusted Claude transcript receives broad write permission. `openclaw_memory` uses strict SSH host-key checking; validate the host fingerprint through an independent channel before enabling it.

ChatGPT Work desktop can use the vault only after the user grants local-folder access. Cloud ChatGPT and cloud Work need a separately approved remote MCP or tunnel and must not be reported as automatically connected.

## Working conventions

- Keep skill instructions in English; the user-facing second-machine prompt is Polish.
- Read existing skills and shared references before adding a skill.
- New skills require YAML frontmatter, a precise procedure, an output format, a `references` symlink, README/CLAUDE updates, a version bump and changelog entry when appropriate.
- Review reports live in `docs/audits/`; implementation artifacts live in `docs/impl-guides/`; reruns use a new immutable artifact ID/digest rather than overwriting a prior report.
- Continued review → plan → implementation → verification flows use `references/lineage-v4.md` — the operating contract read at entry, with `lineage-v4-ingress`, `lineage-v4-artifacts` and `lineage-v4-recovery` read on demand — and the shared local writers/linter. The repo-local event graph is authority; semantic search, `latest`, a branch name, and an `artifact://docs/...` retrieval handle are not.
- `CLAUDE.md` and `AGENTS.md` hold portable project knowledge. Personal user preferences belong in operational memory, not repository documentation.
- Run `./install.sh` after changing a skill. Do not replace external symlinks or unrelated configuration.

## Current state

- Version: `1.19.0`.
- Skills are dynamically discovered from `*/SKILL.md`; 24 code-review areas (17 core + 7 LLM/agentic); conversion-review carries its own 28 conversion areas; ux-review its own 18 UI/UX/data-architecture areas; legal-review its own 24 consumer-law, data-protection, accessibility and platform-rule areas; design-prototype is a build skill outside the lineage graph and ships a working `.fig` ↔ HTML pipeline.
- Shared core references include `claude-md-template`, `review-areas`, `memory-schema`, `suggested-updates-template`, `post-report-apply`, `quality-feedback-loop`, `baseline-allowlist`, `goal-loop`, `lineage-v4` (plus its on-demand `-ingress`, `-artifacts` and `-recovery` companions), `review-ingress` (the one recipe all five review producers run), the on-demand mode companions `active-backlog-companion`, `impl-guide-active-backlog`, `impl-guide-proposal` and `conversion-review-modes`, `terminal-continuation`, `untrusted-content`, `version-display`, `skill-byte-budget`, `repo-language-policy`, and `polish-output-profile`; the `references/` directory is authoritative.
- `brain-memory` includes a tested portable bootstrap, safe prompt, diagnostics, Codex/Claude skill installation, strict MCP safety boundaries, and a V3 conscious distil→route→prove→record contract. It keeps compact semantic summaries, delivery state and role-labelled provenance separate, validates only new records after a cutover, and can exercise real MCP retrieval from a local fixture without polluting the vault index.
- The review lineage graph is dependency-free, repo-local and append-only, with immutable artifact/run/case/observation/attempt relations, explicit presentation-only merged-review projections, CAS/reconciliation, separate work/evidence/integration/release/case states, and offline fixtures. After the storage cutover, immutable transaction refs in Git's common directory are authority; `.review-lineage/v4/events/` remains read-only legacy input for byte-for-byte migration/replay and never a live-write or fallback path. The declared sidecar transport, `sidecar-fetch`, validation, and lint are required before a clone reads or writes the graph. `pipeline_settlement` atomically publishes a producer's run, artifact/document byte binding, and that producer's committed source move; it never records external movement or repair evidence. Merge inputs are explicit receipts, never `latest`; only impl-verify can set `verified_resolved`; a qualifying V3 session receipt and an independent advisory continuation pointer may both live in the vault, but neither has graph authority. An older ledger is archived byte-for-byte through an explicit fresh-root cutover (this repository's own manifest-era archive: `.review-lineage-archive/20260731-v4/`); it is never repaired with synthetic events or continued through its old guide/attempt, and source admissions on the fresh root bind to a plain git commit SHA on a clean tree. What `V4` versions, and what it does not, is defined in [`references/lineage-v4.md`](references/lineage-v4.md).
- `legal-review` owns regulatory exposure for the whole toolkit and returns a counsel handoff rather than a verdict; `conversion-review` scores money only and emits non-blocking legal side-notes to it.
- Known limitation: a new Codex hook waits for manual trust. MCP health depends on DNS/Tailscale/SSH and is deliberately not inferred from a local vault being present.

## Critical project intelligence

- The shared-reference symlink pattern is essential: moving the repository breaks skills silently unless links are reinstalled.
- `install.sh` is idempotent for this repository's own links; run it instead of manually recreating symlinks.
- The review/implementation pipeline is user-driven. `/impl-guide --goal` prepares the handoff for Claude Code's built-in `/goal`; it is not a separate loop orchestrator.
- For large reviews and implementation work, follow the existing worktree/tag recovery protocol documented in [`CLAUDE.md`](CLAUDE.md).
