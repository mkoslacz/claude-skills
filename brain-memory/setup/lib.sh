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
SESSION_QUALITY_PY="$SETUP_DIR/session_quality.py"
SESSION_QUALITY_CONFIG_KEY="brain_memory_session_quality_python"

# The explicit one-shot override is setup input. Normal later calls resolve the
# exact interpreter setup retained in the existing machine config.
brain_memory_python() {
  local config="${1:-}" configured=""
  if [ -n "${BRAIN_MEMORY_PYTHON:-}" ]; then
    printf '%s' "$BRAIN_MEMORY_PYTHON"
    return
  fi
  if [ -n "$config" ] && [ -f "$config" ]; then
    configured="$(jq -r --arg key "$SESSION_QUALITY_CONFIG_KEY" '.[$key] // empty' "$config" 2>/dev/null)"
  fi
  printf '%s' "${configured:-python3}"
}

brain_memory_session_quality_ready() {
  local interpreter
  interpreter="${1:-$(brain_memory_python)}"
  command -v "$interpreter" >/dev/null 2>&1 || return 127
  [ -r "$SESSION_QUALITY_PY" ] || return 126
  "$interpreter" -I -c 'import sys, yaml; assert sys.version_info >= (3, 12); assert hasattr(yaml, "SafeLoader"); assert int(yaml.__version__.split(".", 1)[0]) == 6' >/dev/null 2>&1
}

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

profile_server_name() {
  python3 "$PROFILE_PY" server-name --config "$1"
}

profile_registration_status() {
  python3 "$PROFILE_PY" validate-file --config "$1" --client "$2" --file "$3" --allow-missing >/dev/null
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

# --- Managed hook file helpers -----------------------------------------------
# $1: hooks file, $2: event (defaults to SessionStart).
session_hooks_shape_is_valid() {
  jq -es --arg event "${2:-SessionStart}" '
    length == 1 and (.[0] | type == "object" and
      (if has("hooks") then .hooks | type == "object" and
        (if has($event) then .[$event] | type == "array" and
          all(.[]; type == "object" and (.hooks | type == "array" and all(.[]; type == "object")))
        else true end)
      else true end))
  ' "$1" >/dev/null
}

# $1: hooks file, $2: command path, $3: event, $4: optional matcher.
session_hook_is_present() {
  session_hooks_shape_is_valid "$1" "${3:-SessionStart}" || return 1
  jq -e --arg path "$2" --arg event "${3:-SessionStart}" --arg matcher "${4:-}" '
    any(.hooks[$event][]?; ($matcher == "" or .matcher == $matcher) and
      any(.hooks[]?; .type == "command" and .command == $path))
  ' "$1"
}

JQ_WITHOUT_OWN_HANDLER='def without_own_handler($path):
  map(if any(.hooks[]?; .type == "command" and .command == $path) then
    .hooks |= map(select(.type != "command" or .command != $path)) |
    select((.hooks | length) > 0)
  else . end);'

strip_session_handler() {
  jq --arg path "$2" --arg event "${3:-SessionStart}" "$JQ_WITHOUT_OWN_HANDLER"'
    if .hooks[$event] then .hooks[$event] |= without_own_handler($path) else . end
  ' "$1"
}

merge_session_handler() {
  jq --slurpfile own "$3" --arg path "$2" --arg event "${4:-SessionStart}" "$JQ_WITHOUT_OWN_HANDLER"'
    .hooks[$event] = ((.hooks[$event] // []) | without_own_handler($path)) + $own[0].hooks[$event]
  ' "$1"
}

# --- bounded diagnostic probes -----------------------------------------------
# A diagnostic gets its own short bound. It never inherits the client's call
# timeout (OPENCLAW_MCP_TIMEOUT_SEC=150): a doctor that may wait that long per
# layer is indistinguishable from a hang for the operator reading it. GNU
# `timeout` does not ship on macOS and `gtimeout` is not guaranteed either, so
# the bound is enforced here, in bash, against a background child.
BRAIN_MEMORY_PROBE_TIMEOUT_SEC=5

# Runs a command with stdin from a file and stdout captured, under a
# whole-second bound. $1 bound, $2 stdout file, $3 stdin file, rest the command.
# Returns the child's own status, or 124 when the bound expired.
run_bounded() {
  local bound="$1" outfile="$2" infile="$3"
  shift 3
  local pid waited=0
  "$@" <"$infile" >"$outfile" 2>/dev/null &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    if [ "$waited" -ge "$bound" ]; then
      kill -TERM "$pid" 2>/dev/null || true
      sleep 1
      kill -KILL "$pid" 2>/dev/null || true
      wait "$pid" 2>/dev/null || true
      return 124
    fi
    sleep 1
    waited=$((waited + 1))
  done
  wait "$pid"
}

# One bounded stdio probe against the configured MCP endpoint, whatever its
# profile: the rendered endpoint is the single source of the command, its
# arguments and its environment, so no diagnostic layer derives a transport of
# its own. $1 config, $2 bound, $3 request file, $4 stdout file.
# 125 means the profile could not be rendered at all.
mcp_probe_run() {
  local config="$1" bound="$2" infile="$3" outfile="$4"
  local rendered command line
  rendered="$(profile_render "$config" claude 2>/dev/null)" || return 125
  command="$(printf '%s' "$rendered" | jq -r '.command')"
  local argv=() envv=()
  while IFS= read -r line; do
    [ -n "$line" ] && argv+=("$line")
  done < <(printf '%s' "$rendered" | jq -r '.args[]?')
  while IFS= read -r line; do
    [ -n "$line" ] && envv+=("$line")
  done < <(printf '%s' "$rendered" | jq -r '.env // {} | to_entries[] | "\(.key)=\(.value)"')
  run_bounded "$bound" "$outfile" "$infile" \
    env ${envv[@]+"${envv[@]}"} "$command" ${argv[@]+"${argv[@]}"}
}
