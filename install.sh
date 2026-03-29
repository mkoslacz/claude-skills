#!/bin/bash
# Install claude skills by symlinking to ~/.claude/skills/
# Run from the repo root: ./install.sh
#
# This creates symlinks so edits in the repo take effect immediately.
# To uninstall a skill, just remove the symlink.

set -e

SKILLS_DIR="$HOME/.claude/skills"
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

mkdir -p "$SKILLS_DIR"

installed=0
for skill in "$REPO_DIR"/*/; do
  [ -f "$skill/SKILL.md" ] || continue

  skill_name="$(basename "$skill")"
  target="$SKILLS_DIR/$skill_name"

  if [ -L "$target" ]; then
    echo "  update: $skill_name (re-linking)"
    rm "$target"
  elif [ -d "$target" ]; then
    echo "  skip: $skill_name (non-symlink directory exists — remove manually if you want to replace it)"
    continue
  else
    echo "  install: $skill_name"
  fi

  ln -s "$skill" "$target"
  installed=$((installed + 1))
done

echo ""
echo "Done. $installed skill(s) linked to $SKILLS_DIR"
