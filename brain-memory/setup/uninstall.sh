#!/bin/bash
# Remove only files and handlers owned by brain-memory. Default is a dry run.
set -euo pipefail

APPLY=false
REMOVE_CONFIG=false
AGENTS="codex,claude"
TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
STAMP="$(date '+%Y%m%d-%H%M%S')"
MCP_NAME="openclaw_memory"

usage() {
  cat <<'EOF'
Użycie:
  ./uninstall.sh [--agents codex,claude] [--apply] [--remove-config] [--target-home PATH]

Bez --apply lub z --dry-run pokazuje tylko plan. Domyślnie nie usuwa MCP ani lokalnego config.json.
--remove-config usuwa wyłącznie ~/.config/brain-memory/config.json po zrobieniu backupu.
EOF
}

die() { echo "Błąd: $*" >&2; exit 1; }
note() { echo "• $*"; }
plan() { echo "PLAN: $*"; }

while [ "$#" -gt 0 ]; do
  case "$1" in
    --agents) AGENTS="${2:-}"; shift 2 ;;
    --dry-run) APPLY=false; shift ;;
    --apply) APPLY=true; shift ;;
    --remove-config) REMOVE_CONFIG=true; shift ;;
    --target-home) TARGET_HOME="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Nieznana opcja: $1" ;;
  esac
done
case "$TARGET_HOME" in /*) ;; *) die "--target-home musi być ścieżką absolutną." ;; esac
command -v jq >/dev/null 2>&1 || die "Brak jq."

HAS_CODEX=false
HAS_CLAUDE=false
IFS=',' read -r -a REQUESTED_AGENTS <<< "$AGENTS"
for agent in "${REQUESTED_AGENTS[@]}"; do
  case "$agent" in codex) HAS_CODEX=true ;; claude) HAS_CLAUDE=true ;; *) die "Nieznany agent '$agent'." ;; esac
done

if [ "$TARGET_HOME" = "$HOME" ]; then
  CONFIG_BASE="${XDG_CONFIG_HOME:-$TARGET_HOME/.config}"
else
  CONFIG_BASE="$TARGET_HOME/.config"
fi
CONFIG_FILE="$CONFIG_BASE/brain-memory/config.json"
CODEX_DIR="$TARGET_HOME/.codex"
CODEX_HOOKS_FILE="$CODEX_DIR/hooks.json"
CODEX_HOOK_SCRIPT="$CODEX_DIR/hooks/brain-memory-codex-session-start.sh"
CODEX_POINTER="$CODEX_DIR/AGENTS.md"
CLAUDE_DIR="$TARGET_HOME/.claude"
CLAUDE_SETTINGS="$CLAUDE_DIR/settings.json"
CLAUDE_START_SCRIPT="$CLAUDE_DIR/hooks/brain-memory-claude-session-start.sh"
CLAUDE_POINTER="$CLAUDE_DIR/CLAUDE.md"
TEMP_FILES=()
TEMP_PATH=""
cleanup() { local file; for file in "${TEMP_FILES[@]:-}"; do [ -n "$file" ] && [ -e "$file" ] && rm -f -- "$file"; done; return 0; }
trap cleanup EXIT

temp_near() {
  local directory="$1"
  mkdir -p "$directory"
  TEMP_PATH="$(mktemp "$directory/.brain-memory.XXXXXX")"
  TEMP_FILES+=("$TEMP_PATH")
}

backup_once() {
  local path="$1"
  [ -e "$path" ] || return 0
  local backup="$path.brain-memory-backup-$STAMP"
  if [ "$APPLY" = true ]; then
    cp -p "$path" "$backup"
    note "Kopia: $backup"
  else
    plan "backup $path -> $backup"
  fi
}

owned_script() { [ -f "$1" ] && grep -Eq '^# brain-memory-managed: v[12]$' "$1"; }

remove_managed_script() {
  local path="$1"
  [ -e "$path" ] || return 0
  owned_script "$path" || die "$path nie ma markera brain-memory; nie usuwam go."
  if [ "$APPLY" = false ]; then
    plan "usuniecie zarządzanego skryptu $path"
    return
  fi
  backup_once "$path"
  rm -f -- "$path"
  note "Usunięto zarządzany skrypt: $path"
}

remove_pointer_block() {
  local target="$1" directory tmp
  [ -e "$target" ] || return 0
  if [ "$APPLY" = false ]; then
    plan "usunięcie wyłącznie bloku brain-memory z $target"
    return
  fi
  directory="$(dirname "$target")"
  temp_near "$directory"
  tmp="$TEMP_PATH"
  awk -v begin='<!-- brain-memory:start -->' -v end='<!-- brain-memory:end -->' '
    $0 == begin { if (inside || seen) exit 41; inside=1; seen=1; next }
    $0 == end { if (!inside) exit 42; inside=0; next }
    !inside { print }
    END { if (inside) exit 43 }
  ' "$target" > "$tmp" || die "Niespójne markery brain-memory w $target."
  if cmp -s "$target" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$target"
  chmod 600 "$tmp"
  mv "$tmp" "$target"
  note "Usunięto blok brain-memory z: $target"
}

remove_codex_handler() {
  [ -e "$CODEX_HOOKS_FILE" ] || return 0
  if [ "$APPLY" = false ]; then plan "usunięcie tylko handlera brain-memory z $CODEX_HOOKS_FILE"; return; fi
  jq -e 'type == "object" and ((.hooks // {}) | type == "object") and ((.hooks.SessionStart? // []) | type == "array")' "$CODEX_HOOKS_FILE" >/dev/null || die "Niepoprawny $CODEX_HOOKS_FILE."
  local tmp
  temp_near "$CODEX_DIR"
  tmp="$TEMP_PATH"
  jq --arg script_path "$CODEX_HOOK_SCRIPT" '
    def without_own_handler:
      .hooks = [.hooks[]? | select(.type != "command" or .command != $script_path)];
    .hooks = ((.hooks // {}) | .SessionStart = ((.SessionStart // []) | map(without_own_handler) | map(select((.hooks | length) > 0))))
  ' "$CODEX_HOOKS_FILE" > "$tmp"
  if cmp -s "$CODEX_HOOKS_FILE" "$tmp"; then rm -f -- "$tmp"; return; fi
  backup_once "$CODEX_HOOKS_FILE"
  chmod 600 "$tmp"
  mv "$tmp" "$CODEX_HOOKS_FILE"
  note "Usunięto handler Codexa z: $CODEX_HOOKS_FILE"
}

remove_claude_handlers() {
  [ -e "$CLAUDE_SETTINGS" ] || return 0
  if [ "$APPLY" = false ]; then plan "usunięcie tylko hooka brain-memory z $CLAUDE_SETTINGS"; return; fi
  jq -e 'type == "object" and ((.hooks // {}) | type == "object") and ((.hooks.SessionStart? // []) | type == "array")' "$CLAUDE_SETTINGS" >/dev/null || die "Niepoprawny $CLAUDE_SETTINGS."
  local tmp
  temp_near "$CLAUDE_DIR"
  tmp="$TEMP_PATH"
  jq --arg start "$CLAUDE_START_SCRIPT" '
    def without_handler($path): .hooks = [.hooks[]? | select(.type != "command" or .command != $path)];
    .hooks = ((.hooks // {}) |
      .SessionStart = ((.SessionStart // []) | map(without_handler($start)) | map(select((.hooks | length) > 0))))
  ' "$CLAUDE_SETTINGS" > "$tmp"
  if cmp -s "$CLAUDE_SETTINGS" "$tmp"; then rm -f -- "$tmp"; return; fi
  backup_once "$CLAUDE_SETTINGS"
  chmod 600 "$tmp"
  mv "$tmp" "$CLAUDE_SETTINGS"
  note "Usunięto hook Claude'a z: $CLAUDE_SETTINGS"
}

note "Katalog domowy celu: $TARGET_HOME"
[ "$APPLY" = true ] || note "Tryb bez zapisu. Dodaj --apply, aby wykonać plan."

if [ "$HAS_CODEX" = true ]; then
  remove_codex_handler
  remove_managed_script "$CODEX_HOOK_SCRIPT"
  remove_pointer_block "$CODEX_POINTER"
fi
if [ "$HAS_CLAUDE" = true ]; then
  remove_claude_handlers
  remove_managed_script "$CLAUDE_START_SCRIPT"
  remove_pointer_block "$CLAUDE_POINTER"
fi
if [ "$REMOVE_CONFIG" = true ] && [ -e "$CONFIG_FILE" ]; then
  jq -e '.schema_version == 1 and (.vault_root | type == "string")' "$CONFIG_FILE" >/dev/null || die "$CONFIG_FILE nie wygląda jak konfiguracja brain-memory."
  if [ "$APPLY" = false ]; then
    plan "usunięcie lokalnej konfiguracji $CONFIG_FILE"
  else
    backup_once "$CONFIG_FILE"
    rm -f -- "$CONFIG_FILE"
    note "Usunięto lokalną konfigurację: $CONFIG_FILE"
  fi
fi

note "MCP '$MCP_NAME' pozostawiono celowo bez zmian. Usuń go wyłącznie świadomie CLI danego agenta."
