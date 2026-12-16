#!/bin/bash
# Remove only files and handlers owned by brain-memory. Default is a dry run.
set -euo pipefail

SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
[ -r "$SETUP_DIR/lib.sh" ] || {
  echo "Błąd: brak $SETUP_DIR/lib.sh. Katalog brain-memory/setup musi pozostać kompletny." >&2
  exit 1
}
# shellcheck source=lib.sh
. "$SETUP_DIR/lib.sh"

APPLY=false
REMOVE_CONFIG=false
AGENTS="codex,claude"
TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
STAMP="$(date '+%Y%m%d-%H%M%S')"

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

CONFIG_BASE="$(config_base_for_home "$TARGET_HOME")"
CONFIG_FILE="$CONFIG_BASE/brain-memory/config.json"
CODEX_DIR="$TARGET_HOME/.codex"
CODEX_HOOKS_FILE="$CODEX_DIR/hooks.json"
CODEX_HOOK_SCRIPT="$CODEX_DIR/hooks/brain-memory-codex-session-start.sh"
CODEX_POINTER="$CODEX_DIR/AGENTS.md"
CLAUDE_DIR="$TARGET_HOME/.claude"
CLAUDE_SETTINGS="$CLAUDE_DIR/settings.json"
CLAUDE_START_SCRIPT="$CLAUDE_DIR/hooks/brain-memory-claude-session-start.sh"
CLAUDE_POST_SCRIPT="${CLAUDE_START_SCRIPT%/*}/brain-memory-claude-session-post-write.sh"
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

owned_script() { [ -f "$1" ] && grep -Eq "$BRAIN_MEMORY_MARKER_PATTERN" "$1"; }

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
  session_hooks_shape_is_valid "$CODEX_HOOKS_FILE" || die "Niepoprawny $CODEX_HOOKS_FILE."
  local tmp
  temp_near "$CODEX_DIR"
  tmp="$TEMP_PATH"
  strip_session_handler "$CODEX_HOOKS_FILE" "$CODEX_HOOK_SCRIPT" > "$tmp"
  if cmp -s "$CODEX_HOOKS_FILE" "$tmp"; then rm -f -- "$tmp"; return; fi
  backup_once "$CODEX_HOOKS_FILE"
  chmod 600 "$tmp"
  mv "$tmp" "$CODEX_HOOKS_FILE"
  note "Usunięto handler Codexa z: $CODEX_HOOKS_FILE"
}

remove_claude_handlers() {
  [ -e "$CLAUDE_SETTINGS" ] || return 0
  if [ "$APPLY" = false ]; then plan "usunięcie tylko hooka brain-memory z $CLAUDE_SETTINGS"; return; fi
  session_hooks_shape_is_valid "$CLAUDE_SETTINGS" || die "Niepoprawny $CLAUDE_SETTINGS."
  local tmp
  temp_near "$CLAUDE_DIR"
  tmp="$TEMP_PATH"
  session_hooks_shape_is_valid "$CLAUDE_SETTINGS" PostToolUse || die "Niepoprawny PostToolUse w $CLAUDE_SETTINGS."
  temp_near "$CLAUDE_DIR"
  strip_session_handler "$CLAUDE_SETTINGS" "$CLAUDE_START_SCRIPT" > "$TEMP_PATH"
  strip_session_handler "$TEMP_PATH" "$CLAUDE_POST_SCRIPT" PostToolUse > "$tmp"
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
  remove_managed_script "$CLAUDE_POST_SCRIPT"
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
