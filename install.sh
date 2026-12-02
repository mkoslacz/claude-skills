#!/bin/bash
# Install claude skills by symlinking into the skills dir of every supported agent.
# Run from the repo root: ./install.sh
#
# Targets: Claude Code (~/.claude/skills), Codex (~/.codex/skills) and, when
# Antigravity is installed (`agy` on PATH or ~/.gemini/config present), agy
# (~/.gemini/config/skills, read by both the agy App and CLI).
# All read the same SKILL.md format, so one repo serves them all.
# Skip a target with: SKIP_CLAUDE=1 / SKIP_CODEX=1 / SKIP_ANTIGRAVITY=1 ./install.sh
#
# This creates symlinks so edits in the repo take effect immediately.
# To uninstall, run ./uninstall.sh

set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

TARGETS=()
[ -n "$SKIP_CLAUDE" ] || TARGETS+=("$HOME/.claude/skills")
[ -n "$SKIP_CODEX" ]  || TARGETS+=("$HOME/.codex/skills")
if [ -z "$SKIP_ANTIGRAVITY" ] && { command -v agy >/dev/null 2>&1 || [ -d "$HOME/.gemini/config" ]; }; then
  TARGETS+=("$HOME/.gemini/config/skills")
fi

# Every skill's shared rules resolve through its own inner `references`
# symlink (`references/foo.md` inside SKILL.md, made real by `{skill}/references
# -> ../references`). This check is about the repository, not an install
# target, so it runs regardless of SKIP_CLAUDE/SKIP_CODEX and before any
# linking — installing a skill whose references can't resolve would silently
# ship a broken skill to both agents.
broken_refs=()
for skill in "$REPO_DIR"/*/; do
  [ -f "$skill/SKILL.md" ] || continue
  skill_name="$(basename "$skill")"
  if [ ! -L "$skill/references" ] || [ ! -e "$skill/references" ]; then
    broken_refs+=("$skill_name")
  fi
done

if [ "${#broken_refs[@]}" -gt 0 ]; then
  echo "ERROR: the following skill(s) have a missing or non-resolving 'references' symlink:" >&2
  for name in "${broken_refs[@]}"; do
    echo "  - $name/references" >&2
  done
  echo "" >&2
  echo "Repair each with:" >&2
  for name in "${broken_refs[@]}"; do
    echo "  rm -f \"$REPO_DIR/$name/references\" && ln -s ../references \"$REPO_DIR/$name/references\"" >&2
  done
  echo "" >&2
  echo "(If this is a Claude Code isolation: \"worktree\" checkout, or any other" >&2
  echo "core.symlinks=false checkout, this is expected: the symlinks are genuinely" >&2
  echo "materialized as regular files here, so installing from this checkout would" >&2
  echo "really ship broken references. Run install.sh from a normal checkout instead" >&2
  echo "of repairing this one.)" >&2
  exit 1
fi

# The dispatcher admits lifecycle commits through its own Git subprocess, which
# sets core.hooksPath=/dev/null. A commit that reaches this hook is therefore
# outside that admitted route and is refused below. `--no-verify` bypasses this
# safety net, and a fresh clone has no active hook until ./install.sh runs.
if git -C "$REPO_DIR" rev-parse --show-toplevel >/dev/null 2>&1; then
  git -C "$REPO_DIR" config --local core.hooksPath hooks
fi

total=0
for SKILLS_DIR in "${TARGETS[@]}"; do
  echo "→ $SKILLS_DIR"
  mkdir -p "$SKILLS_DIR"

  pruned=0
  agent_dir="$SKILLS_DIR"
  for entry in "$agent_dir"/*; do  # scan AGENT_DIR for retired skill links
    [ -L "$entry" ] || continue

    retired_name="$(basename "$entry")"
    [ -f "$REPO_DIR/$retired_name/SKILL.md" ] && continue

    link_target="$(readlink "$entry")"
    if [ ! -e "$entry" ] || [[ "$link_target" == "$REPO_DIR/"* ]]; then
      echo "  prune: $retired_name (retired skill link — target '$link_target' is no longer tracked)"
      rm "$entry"
      pruned=$((pruned + 1))
    fi
  done

  installed=0
  for skill in "$REPO_DIR"/*/; do
    [ -f "$skill/SKILL.md" ] || continue

    skill_name="$(basename "$skill")"
    target="$SKILLS_DIR/$skill_name"

    if [ -L "$target" ]; then
      link_target="$(readlink "$target")"
      if [ ! -e "$target" ]; then
        # A dangling symlink protects nothing, so it is safely replaceable
        # regardless of where its dead target points: after a repository move
        # every stale link points at the old, no-longer-existing path and the
        # documented remedy (rerun ./install.sh) must actually recover it.
        # Foreign links that still resolve are refused below, unchanged.
        echo "  update: $skill_name (replacing dangling symlink — old target '$link_target' no longer exists)"
        rm "$target"
      elif [[ "$link_target" == "$REPO_DIR/"* ]]; then
        echo "  update: $skill_name (re-linking own symlink)"
        rm "$target"
      else
        echo "  skip: $skill_name (symlink belongs to another location — leave it untouched)"
        continue
      fi
    elif [ -d "$target" ]; then
      echo "  skip: $skill_name (non-symlink directory exists — remove manually if you want to replace it)"
      continue
    elif [ -e "$target" ]; then
      echo "  skip: $skill_name (non-symlink file exists — remove manually if you want to replace it)"
      continue
    else
      echo "  install: $skill_name"
    fi

    ln -s "$skill" "$target"
    installed=$((installed + 1))
  done

  echo "  $installed skill(s) linked"
  echo "  $pruned retired skill link(s) pruned"
  echo ""
  total=$((total + installed))
done

echo "Done. $total link(s) across ${#TARGETS[@]} agent(s)."

# Linking the skills is not the same as being able to run them: every lifecycle
# skill shells out to `finding_guard.py`, which reads Markdown with an
# implementation of CommonMark rather than a scanner of its own. Without that
# import the guard exits on its first line, so say it here rather than letting
# the first review discover it. This is a warning, not a failure — installing
# packages is the operator's call, and the links themselves are sound.
if ! python3 -c "import markdown_it" >/dev/null 2>&1; then
  echo ""
  echo "WARNING: python3 here has no markdown-it-py, which finding_guard.py requires."
  echo "         The skills are linked, but the lossless check will not run until you"
  echo "         install it:  python3 -m pip install markdown-it-py"
fi

GUARDIAN_REGISTER="$REPO_DIR/tools/guardian_register.py"
PLUMBRULE_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule/config.json"
if [ -f "$GUARDIAN_REGISTER" ] && [ -f "$PLUMBRULE_CONFIG" ]; then
  python="${PLUMBRULE_PYTHON:-python3}"
  if skills_root="$("$python" -c 'import json,sys; value=json.load(open(sys.argv[1], encoding="utf-8")).get("skills_root"); print(value if isinstance(value, str) else "")' "$PLUMBRULE_CONFIG" 2>/dev/null)" && [ -n "$skills_root" ]; then
    if ! "$python" "$GUARDIAN_REGISTER" --root "$skills_root"; then
      echo "Guardian registration failed; install.sh continues with linked skills."
    fi
  fi
fi
