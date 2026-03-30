# Claude Skills

Custom skills for Claude Code — a review-driven development toolkit.

## Setup

```bash
git clone <repo-url> ~/claude-skills
cd ~/claude-skills
chmod +x install.sh uninstall.sh
./install.sh
```

This symlinks each skill to `~/.claude/skills/` so they're available globally in Claude Code. Edits in the repo take effect immediately.

## Skills

### Bootstrap

| Skill | Trigger | What it does |
|-------|---------|-------------|
| `/kickstart` | "new project", "bootstrap", "scaffold" | Bootstraps a new project with structure, error handling, config, tooling, CLAUDE.md |
| `/learn-project` | "learn project", "onboard", "set up context" | Deep discovery of an existing project — generates CLAUDE.md with conventions |

### Review & Analysis

| Skill | Trigger | What it does |
|-------|---------|-------------|
| `/extended-code-review` | "code review", "full audit" | Full 22-area code audit → `docs/audits/code-review-report-v{N}.md` |
| `/redo-code-review` | "redo code review", "re-review" | Re-audit with delta comparison to previous version |
| `/product-review` | "product review", "feature gap analysis" | Product analysis — missing features, gaps, roadmap → `docs/audits/product-review-report-v{N}.md` |

### Implementation

| Skill | Trigger | What it does |
|-------|---------|-------------|
| `/impl-guide` | "impl guide", "break into tasks" | Transforms any report into implementation cards with parallel agent workstreams → `docs/impl-guides/` |
| `/impl-verify` | "impl verify", "check implementation" | Verifies implementation against the plan — DoD, tests, architecture → findings for next iteration |

### Session

| Skill | Trigger | What it does |
|-------|---------|-------------|
| `/session-wrap-up` | "wrap up", "end session", "done" | Commits work, updates CLAUDE.md with session learnings, optimizes allowlist |

## Pipeline

```
NEW PROJECT                    EXISTING PROJECT
     │                                │
 /kickstart                     /learn-project
     │                                │
     └──────────┬─────────────────────┘
                │
           CLAUDE.md ready
                │
        ┌───────┴───────┐
        │               │
/extended-code-review  /product-review
        │               │
        └───────┬───────┘
                │
           /impl-guide ──→ implementation (parallel agents)
                │
           /impl-verify
                │
        ┌───────┴───────┐
        │               │
   ✅ complete    findings → /impl-guide (next iteration)
        │
  /redo-code-review (delta)
        │
  /session-wrap-up
```

## Output locations

| Report | Path |
|--------|------|
| Code review | `docs/audits/code-review-report-v{N}.md` |
| Product review | `docs/audits/product-review-report-v{N}.md` |
| Implementation guide | `docs/impl-guides/{report-name}-impl-guide.md` |
| Verification report | `docs/impl-guides/{guide-name}-verify-report.md` |
| Implementation report | `docs/impl-guides/{name}-impl-report.md` |

## Adding a new skill

```bash
mkdir my-skill
# write my-skill/SKILL.md (required)
# optionally add my-skill/references/, my-skill/scripts/, etc.
./install.sh
```

## Uninstall

```bash
./uninstall.sh
```
