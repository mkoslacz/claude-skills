#!/bin/bash
# Install claude skills by symlinking into the skills dir of every supported agent.
# Run from the repo root: ./install.sh
#
# Targets: Claude Code (~/.claude/skills) and Codex (~/.codex/skills).
# Both read the same SKILL.md format, so one repo serves both.
# Skip a target with: SKIP_CLAUDE=1 ./install.sh  /  SKIP_CODEX=1 ./install.sh
#
# This creates symlinks so edits in the repo take effect immediately.
# To uninstall, run ./uninstall.sh

set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

TARGETS=()
[ -n "$SKIP_CLAUDE" ] || TARGETS+=("$HOME/.claude/skills")
[ -n "$SKIP_CODEX" ]  || TARGETS+=("$HOME/.codex/skills")

total=0
for SKILLS_DIR in "${TARGETS[@]}"; do
  echo "→ $SKILLS_DIR"
  mkdir -p "$SKILLS_DIR"

  installed=0
  for skill in "$REPO_DIR"/*/; do
    [ -f "$skill/SKILL.md" ] || continue

    skill_name="$(basename "$skill")"
    target="$SKILLS_DIR/$skill_name"

    if [ -L "$target" ]; then
      link_target="$(readlink "$target")"
      if [[ "$link_target" == "$REPO_DIR/"* ]]; then
        echo "  update: $skill_name (re-linking own symlink)"
        rm "$target"
      else
        echo "  skip: $skill_name (symlink belongs to another location — leave it untouched)"
        continue
      fi
    elif [ -d "$target" ]; then
      echo "  skip: $skill_name (non-symlink directory exists — remove manually if you want to replace it)"
      continue
    else
      echo "  install: $skill_name"
    fi

    ln -s "$skill" "$target"
    installed=$((installed + 1))
  done

  echo "  $installed skill(s) linked"
  echo ""
  total=$((total + installed))
done

echo "Done. $total link(s) across ${#TARGETS[@]} agent(s)."
