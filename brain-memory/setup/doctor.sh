#!/bin/bash
# Read-only health check for a portable brain-memory installation.
set -euo pipefail

TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
CHECK_NETWORK=false
MCP_NAME="openclaw_memory"
MCP_HOST="macbook-bot-mateusz"
MCP_USER="botmateusz"
MCP_REMOTE_COMMAND="OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=executor /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"

usage() {
  cat <<'EOF'
Użycie: ./doctor.sh [--target-home PATH] [--network]

Bez --network sprawdza wyłącznie lokalną instalację i raportuje stan MCP
oddzielnie jako skonfigurowany, pominięty lub network-unverified.
EOF
}
while [ "$#" -gt 0 ]; do
  case "$1" in
    --target-home) TARGET_HOME="${2:-}"; shift 2 ;;
    --network) CHECK_NETWORK=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Nieznana opcja: $1" >&2; exit 64 ;;
  esac
done
case "$TARGET_HOME" in /*) ;; *) echo "--target-home musi być ścieżką absolutną." >&2; exit 64 ;; esac

ok=true
pass() { printf 'OK   %s\n' "$*"; }
warn() { printf 'WARN %s\n' "$*"; }
fail() { printf 'FAIL %s\n' "$*"; ok=false; }
command -v jq >/dev/null 2>&1 || { fail "brak jq"; exit 1; }

if [ "$TARGET_HOME" = "$HOME" ]; then
  CONFIG_BASE="${XDG_CONFIG_HOME:-$TARGET_HOME/.config}"
else
  CONFIG_BASE="$TARGET_HOME/.config"
fi
CONFIG="$CONFIG_BASE/brain-memory/config.json"
if [ ! -f "$CONFIG" ]; then
  fail "brak $CONFIG"
  exit 1
fi

if ! jq -e '
  .schema_version == 1 and
  (.vault_root | type == "string" and length > 0) and
  (.installed_agents | type == "array") and
  all(.installed_agents[]; . == "codex" or . == "claude")
' "$CONFIG" >/dev/null 2>&1; then
  fail "niepoprawna konfiguracja $CONFIG"
  exit 1
fi

VAULT="$(jq -r '.vault_root' "$CONFIG")"
MCP_CONFIGURED="$(jq -r 'if .mcp_configured == true then "true" elif .mcp_configured == false then "false" else "unknown" end' "$CONFIG")"
has_agent() { jq -e --arg agent "$1" '(.installed_agents | index($agent)) != null' "$CONFIG" >/dev/null; }

[ -f "$VAULT/AI/__manifest.md" ] && pass "vault: $VAULT" || fail "brak AI/__manifest.md w $VAULT"
[ -f "$VAULT/AI/Sessions/__manifest.md" ] && pass "szablon sesji" || fail "brak AI/Sessions/__manifest.md"

check_marker() {
  local file="$1" label="$2" starts ends
  [ -f "$file" ] || { fail "$label: brak $file"; return; }
  starts="$(grep -Fc '<!-- brain-memory:start -->' "$file" || true)"
  ends="$(grep -Fc '<!-- brain-memory:end -->' "$file" || true)"
  [ "$starts" = 1 ] && [ "$ends" = 1 ] && pass "$label: wskaźnik" || fail "$label: markery nie są dokładnie raz"
}
check_script() {
  local file="$1" label="$2"
  [ -f "$file" ] || { fail "$label: brak $file"; return; }
  grep -Fqx '# brain-memory-managed: v1' "$file" && [ -x "$file" ] && pass "$label" || fail "$label: brak markera lub prawa wykonania"
}

CODEX_SCRIPT="$TARGET_HOME/.codex/hooks/brain-memory-codex-session-start.sh"
CLAUDE_SCRIPT="$TARGET_HOME/.claude/hooks/brain-memory-claude-session-start.sh"

if has_agent codex; then
  check_marker "$TARGET_HOME/.codex/AGENTS.md" "Codex"
  check_script "$CODEX_SCRIPT" "skrypt hooka Codexa"
  CODEX_HOOKS="$TARGET_HOME/.codex/hooks.json"
  if [ -f "$CODEX_HOOKS" ] && jq -e --arg script "$CODEX_SCRIPT" '
    any(.hooks.SessionStart[]?; any(.hooks[]?; .type == "command" and .command == $script))
  ' "$CODEX_HOOKS" >/dev/null 2>&1; then
    pass "handler SessionStart Codexa"
    warn "zaufanie hooka Codexa: sprawdź ręcznie przez /hooks (doctor nie odczytuje tego stanu)"
  else
    fail "handler SessionStart Codexa: brak lub niepoprawny"
  fi
fi

if has_agent claude; then
  check_marker "$TARGET_HOME/.claude/CLAUDE.md" "Claude"
  check_script "$CLAUDE_SCRIPT" "skrypt hooka startu Claude'a"
  CLAUDE_SETTINGS="$TARGET_HOME/.claude/settings.json"
  if [ -f "$CLAUDE_SETTINGS" ] && jq -e --arg start "$CLAUDE_SCRIPT" '
    any(.hooks.SessionStart[]?; any(.hooks[]?; .type == "command" and .command == $start))
  ' "$CLAUDE_SETTINGS" >/dev/null 2>&1; then
    pass "hook startu Claude'a"
  else
    fail "hook startu Claude'a: brak lub niepoprawny"
  fi
fi

codex_binary() {
  if [ -n "${BRAIN_MEMORY_CODEX_BIN:-}" ]; then
    printf '%s' "$BRAIN_MEMORY_CODEX_BIN"
  elif [ -x /Applications/ChatGPT.app/Contents/Resources/codex ]; then
    printf '%s' /Applications/ChatGPT.app/Contents/Resources/codex
  elif command -v codex >/dev/null 2>&1; then
    command -v codex
  fi
}

check_codex_mcp() {
  local bin output
  if [ "$TARGET_HOME" != "$HOME" ]; then
    warn "MCP Codexa: niezweryfikowany dla --target-home (CLI odczytałby prawdziwy katalog domowy)"
    return
  fi
  bin="$(codex_binary)"
  [ -n "$bin" ] || { fail "MCP Codexa: brak binarki Codexa"; return; }
  output="$($bin mcp get "$MCP_NAME" 2>&1 || true)"
  if printf '%s' "$output" | grep -Fq 'command: ssh' &&
    printf '%s' "$output" | grep -Fq 'BatchMode=yes' &&
    printf '%s' "$output" | grep -Fq 'StrictHostKeyChecking=yes' &&
    printf '%s' "$output" | grep -Fq 'ConnectTimeout=10' &&
    printf '%s' "$output" | grep -Fq "$MCP_USER@$MCP_HOST" &&
    printf '%s' "$output" | grep -Fq "$MCP_REMOTE_COMMAND"; then
    pass "MCP Codexa: konfiguracja"
  else
    fail "MCP Codexa: brak albo inna konfiguracja $MCP_NAME"
  fi
}

check_claude_mcp() {
  local file="$TARGET_HOME/.claude.json"
  if [ ! -f "$file" ]; then
    fail "MCP Claude'a: brak $file"
    return
  fi
  if jq -e --arg host "$MCP_USER@$MCP_HOST" --arg remote "$MCP_REMOTE_COMMAND" '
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
  ' "$file" >/dev/null 2>&1; then
    pass "MCP Claude'a: konfiguracja"
  else
    fail "MCP Claude'a: brak albo inna konfiguracja $MCP_NAME"
  fi
}

case "$MCP_CONFIGURED" in
  true)
    has_agent codex && check_codex_mcp
    has_agent claude && check_claude_mcp
    ;;
  false) warn "MCP: celowo pominięty podczas bootstrapu (--skip-mcp)" ;;
  *) warn "MCP: konfiguracja nieznana (stary config — uruchom setup ponownie)" ;;
esac

check_network() {
  if [ "$MCP_CONFIGURED" != true ]; then
    warn "MCP: network-unverified (brak zadeklarowanej konfiguracji MCP)"
    return
  fi
  if ! command -v ssh-keygen >/dev/null 2>&1 || ! ssh-keygen -F "$MCP_HOST" >/dev/null 2>&1; then
    warn "MCP: host-key-unverified — najpierw porównaj odcisk klucza hosta poza tym skryptem i dodaj zaufany wpis dla $MCP_HOST"
    return
  fi
  if [ "$CHECK_NETWORK" = true ]; then
    if ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 "$MCP_USER@$MCP_HOST" true >/dev/null 2>&1; then
      pass "MCP: Tailscale/SSH do OpenClaw"
    else
      warn "MCP: network-unverified (DNS, Tailscale, SSH lub bot nie odpowiada)"
    fi
  else
    warn "MCP: network-unverified (uruchom z --network po weryfikacji VPN/Tailscale i klucza hosta)"
  fi
}
check_network

if [ "$ok" = true ]; then
  pass "lokalna konfiguracja jest spójna"
else
  exit 1
fi
