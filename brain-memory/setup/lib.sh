#!/bin/bash
# Shared definitions for the brain-memory setup directory.
#
# setup.sh writes the MCP configuration and the SessionStart handlers that
# doctor.sh validates and uninstall.sh removes. Holding those three views of
# one contract in three files let them drift silently — doctor could keep
# passing a configuration setup no longer writes. This file is their single
# definition point.
#
# It is sourced, never executed. The setup directory travels as a unit, so a
# script that cannot read this file stops instead of guessing.

# --- MCP endpoint identity ---------------------------------------------------
# The profile resolver is the authority for transport and endpoint shape. The
# local stdio branch is intentionally explicit; these values never infer it.
# These
# values remain only as defaults for an explicitly selected remote profile;
# neither setup nor doctor infers a profile from them.
MCP_NAME="openclaw_memory"
MCP_HOST="macbook-bot-mateusz"
MCP_USER="botmateusz"
MCP_REMOTE_COMMAND="OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=main /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"
PROFILE_PY="$SETUP_DIR/profile.py"

# --- local configuration location --------------------------------------------
# XDG_CONFIG_HOME describes the current user's real home only. A --target-home
# pointing elsewhere is a fixture or a migration target, whose configuration
# lives at the documented default path.
config_base_for_home() {
  if [ "$1" = "$HOME" ]; then
    printf '%s' "${XDG_CONFIG_HOME:-$1/.config}"
  else
    printf '%s' "$1/.config"
  fi
}

# --- managed-script marker ---------------------------------------------------
# The one definition of what marks a script as ours, and the one pattern
# doctor.sh, setup.sh and uninstall.sh all match against instead of each
# carrying its own copy. A version-pinned copy here previously flagged an
# installed hook *newer* than this checkout as "not a brain-memory script"
# instead of the correct read: newer than this checkout, not foreign.
BRAIN_MEMORY_MARKER_PATTERN='^# brain-memory-managed: v[0-9]+$'

# --- codex binary -------------------------------------------------------------
codex_binary() {
  if [ -n "${BRAIN_MEMORY_CODEX_BIN:-}" ]; then
    printf '%s' "$BRAIN_MEMORY_CODEX_BIN"
  elif [ -x /Applications/ChatGPT.app/Contents/Resources/codex ]; then
    printf '%s' /Applications/ChatGPT.app/Contents/Resources/codex
  elif command -v codex >/dev/null 2>&1; then
    command -v codex
  fi
}

# --- profile and entry validation -------------------------------------------
profile_resolve() {
  python3 "$PROFILE_PY" resolve --config "$1"
}

profile_render() {
  python3 "$PROFILE_PY" render --config "$1" --client "$2"
}

codex_mcp_config_is_expected() {
  python3 "$PROFILE_PY" validate-file --config "$1" --client codex --file "$2" >/dev/null
}

claude_mcp_config_is_expected() {
  python3 "$PROFILE_PY" validate-file --config "$1" --client claude --file "$2" >/dev/null
}

profile_endpoint_command() {
  profile_render "$1" "$2" | jq -r '.command'
}

profile_endpoint_args() {
  profile_render "$1" "$2" | jq -r '.args[]'
}

profile_endpoint_env() {
  profile_render "$1" "$2" | jq -r '.env // {} | to_entries[] | "\(.key)=\(.value)"'
}

# --- SessionStart handler files -------------------------------------------------
# $1: hooks file. True when the file has the object shape both merges assume.
session_hooks_shape_is_valid() {
  jq -e 'type == "object" and ((.hooks // {}) | type == "object") and ((.hooks.SessionStart? // []) | type == "array")' "$1" >/dev/null
}

# $1: hooks file, $2: handler command path. Callers keep their own redirection.
session_hook_is_present() {
  jq -e --arg path "$2" '
    any(.hooks.SessionStart[]?; any(.hooks[]?; .type == "command" and .command == $path))
  ' "$1"
}

# One definition of "this handler is ours", shared by every merge and removal.
JQ_WITHOUT_OWN_HANDLER='def without_own_handler($path):
  .hooks = [.hooks[]? | select(.type != "command" or .command != $path)];'

# Removes only our own handler and drops entries left without any hooks.
# $1: hooks file, $2: handler command path.
strip_session_handler() {
  jq --arg path "$2" "$JQ_WITHOUT_OWN_HANDLER"'
    .hooks = ((.hooks // {}) |
      .SessionStart = ((.SessionStart // []) |
        map(without_own_handler($path)) |
        map(select((.hooks | length) > 0))))
  ' "$1"
}

# The same removal, then appends the freshly rendered handler.
# $1: hooks file, $2: handler command path, $3: file holding the rendered hooks.
merge_session_handler() {
  jq --slurpfile own "$3" --arg path "$2" "$JQ_WITHOUT_OWN_HANDLER"'
    .hooks = ((.hooks // {}) |
      .SessionStart = (((.SessionStart // []) |
        map(without_own_handler($path)) |
        map(select((.hooks | length) > 0))) + $own[0].hooks.SessionStart))
  ' "$1"
}
