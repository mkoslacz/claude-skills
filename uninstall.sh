#!/bin/bash
# Remove symlinks created by install.sh, from every supported agent's skills dir.
# Only removes symlinks pointing into this repo — won't touch other skills.

set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

TARGETS=()
[ -n "$SKIP_CLAUDE" ] || TARGETS+=("$HOME/.claude/skills")
[ -n "$SKIP_CODEX" ]  || TARGETS+=("$HOME/.codex/skills")

total=0
for SKILLS_DIR in "${TARGETS[@]}"; do
  [ -d "$SKILLS_DIR" ] || continue
  echo "→ $SKILLS_DIR"

  removed=0
  for skill in "$REPO_DIR"/*/; do
    [ -f "$skill/SKILL.md" ] || continue

    skill_name="$(basename "$skill")"
    target="$SKILLS_DIR/$skill_name"

    if [ -L "$target" ]; then
      link_target="$(readlink "$target")"
      if [[ "$link_target" == "$REPO_DIR/"* ]]; then
        rm "$target"
        echo "  removed: $skill_name"
        removed=$((removed + 1))
      fi
    fi
  done

  echo "  $removed skill(s) unlinked"
  echo ""
  total=$((total + removed))
done

echo "Done. $total link(s) removed."
