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
# These constants are for a personal bootstrap on a single machine.
# Environment-variable overrides are added only when a second deployment appears.
MCP_NAME="openclaw_memory"
MCP_HOST="macbook-bot-mateusz"
MCP_USER="botmateusz"
MCP_REMOTE_COMMAND="OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=executor /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"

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

# --- expected MCP configuration ------------------------------------------------
# The one description of the endpoint setup installs: setup refuses to replace
# anything that does not match it, and doctor reports exactly the same match.

# $1: captured `codex mcp get` output (stdout and stderr).
codex_mcp_output_is_expected() {
  local output="$1"
  printf '%s' "$output" | grep -Fq 'command: ssh' &&
    printf '%s' "$output" | grep -Fq 'BatchMode=yes' &&
    printf '%s' "$output" | grep -Fq 'StrictHostKeyChecking=yes' &&
    printf '%s' "$output" | grep -Fq 'ConnectTimeout=10' &&
    printf '%s' "$output" | grep -Fq "$MCP_USER@$MCP_HOST" &&
    printf '%s' "$output" | grep -Fq "$MCP_REMOTE_COMMAND"
}

# $1: path to the target home's .claude.json.
claude_mcp_config_is_expected() {
  local file="$1"
  [ -f "$file" ] || return 1
  jq -e --arg host "$MCP_USER@$MCP_HOST" --arg remote "$MCP_REMOTE_COMMAND" '
    .mcpServers.openclaw_memory? as $m |
    ($m | type == "object") and
    $m.type == "stdio" and
    $m.command == "ssh" and
    ($m.args == [
      "-o", "BatchMode=yes",
      "-o", "StrictHostKeyChecking=yes",
      "-o", "ConnectTimeout=10",
      $host,
      $remote
    ])
  ' "$file" >/dev/null 2>&1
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
