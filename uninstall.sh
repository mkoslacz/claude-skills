#!/bin/bash
# Remove symlinks created by install.sh, from every supported agent's skills dir.
# Only removes symlinks pointing into this repo, or dangling symlinks that once
# did (see the dangling-link comment below) — never touches other skills.

set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

TARGETS=()
[ -n "$SKIP_CLAUDE" ] || TARGETS+=("$HOME/.claude/skills")
[ -n "$SKIP_CODEX" ]  || TARGETS+=("$HOME/.codex/skills")
[ -n "$SKIP_ANTIGRAVITY" ] || TARGETS+=("$HOME/.gemini/config/skills")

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
      if [ ! -e "$target" ]; then
        # Dangling: readlink still returns the dead target's recorded text,
        # but comparing it against the CURRENT $REPO_DIR is useless here —
        # after a whole-repository move every one of our own links is
        # dangling and every one of them still names the OLD path, never the
        # new one. That was the bug: this case fell through the prefix-only
        # check below and was silently skipped for every moved skill,
        # reporting "0 skill(s) unlinked" with 18 dangling links left behind.
        # install.sh:67-75 never has to decide provenance for a dangling
        # link: it protects nothing, and install is about to overwrite the
        # slot with a fresh, correct link regardless of what the dead target
        # was. uninstall has nothing to write back, so it must decide: a
        # dead target whose basename still matches this skill name looks
        # exactly like what install.sh creates for this position (ln -s
        # "$skill" "$target" always keeps the two basenames equal), so it is
        # safe to remove even though the recorded path is stale. A dead
        # target with a different basename never matched this skill's
        # install position at all — unlike install, uninstall has no
        # replacement to write, so the conservative choice is to name it and
        # leave it rather than guess; that is still strictly better than the
        # previous silent 0.
        if [ "$(basename "$link_target")" = "$skill_name" ]; then
          rm "$target"
          echo "  removed: $skill_name (dangling — dead target '$link_target' no longer exists)"
          removed=$((removed + 1))
        else
          echo "  skip: $skill_name (dangling symlink to '$link_target' — name doesn't match this skill; left untouched)"
        fi
      elif [[ "$link_target" == "$REPO_DIR/"* ]]; then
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
