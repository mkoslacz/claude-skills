#!/bin/bash
# Remove symlinks created by install.sh
# Only removes symlinks pointing into this repo — won't touch other skills.

set -e

SKILLS_DIR="$HOME/.claude/skills"
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

removed=0
for skill in "$REPO_DIR"/*/; do
  [ -f "$skill/SKILL.md" ] || continue

  skill_name="$(basename "$skill")"
  target="$SKILLS_DIR/$skill_name"

  if [ -L "$target" ]; then
    link_target="$(readlink "$target")"
    if [[ "$link_target" == "$REPO_DIR"* ]]; then
      rm "$target"
      echo "  removed: $skill_name"
      removed=$((removed + 1))
    fi
  fi
done

echo ""
echo "Done. $removed skill(s) unlinked."
