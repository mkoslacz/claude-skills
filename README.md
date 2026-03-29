# Claude Skills

Custom skills for Claude Code.

## Setup

```bash
git clone <repo-url> ~/claude-skills
cd ~/claude-skills
chmod +x install.sh uninstall.sh
./install.sh
```

This symlinks each skill to `~/.claude/skills/` so they're available globally in Claude Code. Edits in the repo take effect immediately.

## Skills

| Skill | Trigger | What it does |
|-------|---------|-------------|
| `session-wrap-up` | "wrap up", "end session", "done" | Updates CLAUDE.md with session learnings, commits, pushes, optimizes allowlist |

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
