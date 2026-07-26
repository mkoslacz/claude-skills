#!/bin/bash
# Portable bootstrap for the shared Brain Memory on one machine.
# Default is a read-only plan. Writes require --apply.
set -euo pipefail

SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
APPLY=false
SKIP_MCP=false
VAULT=""
AGENTS="codex,claude"
TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
STAMP="$(date '+%Y%m%d-%H%M%S')"

MCP_NAME="openclaw_memory"
MCP_HOST="macbook-bot-mateusz"
MCP_USER="botmateusz"
MCP_REMOTE_COMMAND="OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=main OPENCLAW_MCP_CANONICAL_AGENT=main OPENCLAW_MCP_ARTIFACT_CORPORA=impl-guides,audits OPENCLAW_MCP_TIMEOUT_SEC=150 /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"
# Exact commands emitted by earlier brain-memory releases. They are a narrow
# migration allowlist, not a pattern: any other MCP remains user-owned and the
# bootstrap refuses to replace it.
MCP_LEGACY_REMOTE_COMMANDS=(
  "OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=main OPENCLAW_MCP_CANONICAL_AGENT=main OPENCLAW_MCP_TIMEOUT_SEC=150 /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"
  "OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=executor OPENCLAW_MCP_TIMEOUT_SEC=150 /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"
)
MCP_REMOTE_SCRIPT="/Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"
MCP_CODEX_TOOL_TIMEOUT_SEC="180"

usage() {
  cat <<'EOF'
Użycie:
  ./setup.sh --vault /absolutna/sciezka/do/brain [opcje]

Opcje:
  --agents codex,claude   Zakres (domyślnie: codex,claude)
  --dry-run               Pokaż plan bez zapisu (domyślnie)
  --apply                 Wykonaj zmiany; bez tej flagi tylko plan
  --skip-mcp              Nie konfiguruj MCP openclaw_memory
  --target-home PATH      Katalog domowy celu (do testów/migracji; domyślnie bieżący $HOME)
  -h, --help              Pomoc

Skrypt nie zgaduje ścieżki vaultu. Wymaga AI/__manifest.md i AI/Sessions/__manifest.md.
EOF
}

die() { echo "Błąd: $*" >&2; exit 1; }
note() { echo "• $*"; }
plan() { echo "PLAN: $*"; }

while [ "$#" -gt 0 ]; do
  case "$1" in
    --vault) VAULT="${2:-}"; shift 2 ;;
    --agents) AGENTS="${2:-}"; shift 2 ;;
    --dry-run) APPLY=false; shift ;;
    --apply) APPLY=true; shift ;;
    --skip-mcp) SKIP_MCP=true; shift ;;
    --target-home) TARGET_HOME="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Nieznana opcja: $1" ;;
  esac
done

[ -n "$VAULT" ] || { usage >&2; die "Podaj --vault."; }
case "$VAULT" in /*) ;; *) die "--vault musi być ścieżką absolutną." ;; esac
case "$TARGET_HOME" in /*) ;; *) die "--target-home musi być ścieżką absolutną." ;; esac

# The agent CLIs always write their MCP configuration for the process' real
# home directory.  A different target home is therefore safe only when MCP is
# explicitly skipped (the mode used by tests and by file-only migrations).
if [ "$SKIP_MCP" = false ] && [ "$TARGET_HOME" != "$HOME" ]; then
  die "--target-home inny niż bieżący $HOME wymaga --skip-mcp; CLI Codexa i Claude'a nie potrafią bezpiecznie skierować MCP do innego katalogu domowego."
fi

VAULT="$(CDPATH= cd -- "$VAULT" && pwd -P)"
[ -f "$VAULT/AI/__manifest.md" ] || die "Brak $VAULT/AI/__manifest.md."
[ -f "$VAULT/AI/Sessions/__manifest.md" ] || die "Brak $VAULT/AI/Sessions/__manifest.md."
command -v jq >/dev/null 2>&1 || die "Brak jq — jest wymagany do bezpiecznego scalania konfiguracji."

HAS_CODEX=false
HAS_CLAUDE=false
IFS=',' read -r -a REQUESTED_AGENTS <<< "$AGENTS"
for agent in "${REQUESTED_AGENTS[@]}"; do
  case "$agent" in
    codex) HAS_CODEX=true ;;
    claude) HAS_CLAUDE=true ;;
    *) die "Nieznany agent '$agent'. Dozwolone: codex,claude." ;;
  esac
done

MCP_CONFIGURED=true
[ "$SKIP_MCP" = true ] && MCP_CONFIGURED=false

if [ "$TARGET_HOME" = "$HOME" ]; then
  CONFIG_BASE="${XDG_CONFIG_HOME:-$TARGET_HOME/.config}"
else
  CONFIG_BASE="$TARGET_HOME/.config"
fi
CONFIG_DIR="$CONFIG_BASE/brain-memory"
CONFIG_FILE="$CONFIG_DIR/config.json"
CODEX_DIR="$TARGET_HOME/.codex"
CODEX_HOOK_DIR="$CODEX_DIR/hooks"
CODEX_HOOK_SCRIPT="$CODEX_HOOK_DIR/brain-memory-codex-session-start.sh"
CODEX_HOOKS_FILE="$CODEX_DIR/hooks.json"
CODEX_POINTER="$CODEX_DIR/AGENTS.md"
CLAUDE_DIR="$TARGET_HOME/.claude"
CLAUDE_HOOK_DIR="$CLAUDE_DIR/hooks"
CLAUDE_START_SCRIPT="$CLAUDE_HOOK_DIR/brain-memory-claude-session-start.sh"
CLAUDE_SETTINGS="$CLAUDE_DIR/settings.json"
CLAUDE_POINTER="$CLAUDE_DIR/CLAUDE.md"

BACKUPS=()
TEMP_FILES=()
TEMP_PATH=""
cleanup() {
  local file
  for file in "${TEMP_FILES[@]:-}"; do
    [ -n "$file" ] && [ -e "$file" ] && rm -f -- "$file"
  done
  return 0
}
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
    BACKUPS+=("$path::$backup")
    note "Kopia: $backup"
  else
    plan "backup $path -> $backup"
  fi
}

owned_script_or_absent() {
  local path="$1"
  [ ! -e "$path" ] && return 0
  grep -Eq '^# brain-memory-managed: v[123]$' "$path" || die "$path już istnieje, ale nie jest skryptem brain-memory. Nie nadpisuję go."
}

write_config() {
  if [ "$APPLY" = false ]; then
    plan "zapis lokalnej konfiguracji $CONFIG_FILE (600) z vault_root=$VAULT"
    return
  fi
  mkdir -p "$CONFIG_DIR"
  local tmp
  temp_near "$CONFIG_DIR"
  tmp="$TEMP_PATH"
  jq -n \
    --arg vault "$VAULT" \
    --arg installed_at "$(date --iso-8601=seconds 2>/dev/null || date '+%Y-%m-%dT%H:%M:%S%z')" \
    --argjson agents "$(printf '%s\n' "${REQUESTED_AGENTS[@]}" | jq -R . | jq -s .)" \
    --argjson mcp_configured "$MCP_CONFIGURED" \
    '{schema_version: 1, vault_root: $vault, installed_agents: $agents, mcp_configured: $mcp_configured, installed_at: $installed_at}' > "$tmp"
  chmod 600 "$tmp"
  # installed_at changes by design, so retain an existing identical logical
  # installation only when every durable field already agrees.
  if [ -e "$CONFIG_FILE" ] && jq -e \
    --arg vault "$VAULT" \
    --argjson agents "$(printf '%s\n' "${REQUESTED_AGENTS[@]}" | jq -R . | jq -s .)" \
    --argjson mcp_configured "$MCP_CONFIGURED" \
    '.schema_version == 1 and .vault_root == $vault and .installed_agents == $agents and .mcp_configured == $mcp_configured' \
    "$CONFIG_FILE" >/dev/null 2>&1; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$CONFIG_FILE"
  mv "$tmp" "$CONFIG_FILE"
  note "Zapisano lokalną konfigurację: $CONFIG_FILE"
}

pointer_block() {
  local tool="$1"
  cat <<EOF
<!-- brain-memory:start -->
## Wspólna pamięć operacyjna

Lokalna ścieżka vaultu jest w \`$CONFIG_FILE\` (\`vault_root\`). Gdy zadanie dotyczy Mateusza, jego firmy, ludzi albo wcześniejszych ustaleń, najpierw przeczytaj \`<vault_root>/AI/__manifest.md\`, \`AI/Working-Agreement.md\` i \`AI/Owner-Profile.md\`; przed zaczynaniem od zera przeszukaj \`AI/Sessions/\`.

Jeżeli MCP \`openclaw_memory\` jest dostępny, użyj kanonicznego indeksu \`main\` do wyszukiwania znaczeniowego po całym vaulcie i finalnych artefaktach; przekazuj do odczytu wyłącznie zwrócone uchwyty \`artifact://docs/...\`, nigdy ścieżkę workspace. Gdy MCP nie jest dostępny, kontynuuj na lokalnym vaulcie i zgłoś jego stan osobno. Po trwałym wyniku — decyzji, trwałym fakcie, preferencji/korekcie Mateusza, ważnym ślepym zaułku albo artefakcie **wyłącznie wtedy**, gdy potrzebny jest kontekst nieodzyskiwalny z artefaktu (powód, ref, dowód, granica live/deploy lub lekcja) — świadomie destyluj i zrutuj wiedzę przed zapisem: preferencję do \`AI/Working-Agreement.md\`, trwały fakt do \`AI/Owner-Profile.md\` lub \`AI/Environment.md\`, bieżącą decyzję/zobowiązanie do \`AI/Current-State.md\` albo projektu, a lekcję do właściwej procedury. Dla guide’a/reportu/wdrożenia zapisz stan dostawy, dowody z refem lub commitem i granicę live/deploy. Utwórz jedną notatkę według \`AI/Sessions/__manifest.md\` tylko jako zwięzły most między sesjami z \`## Routing pamięci\`; nie kopiuj treści artefaktu ani streamu, nie zapisuj automatycznie transkryptu ani nie uznawaj pojedynczej obserwacji za preferencję. Nie pisz do \`Drafts/\`, \`Quicknotes/\` ani \`Dashboards/\`.

Dla Codexa i Claude Code kwalifikujący się wpis V3 zapisujesz **bezpośrednio lokalnie** w \`<vault_root>/AI/Sessions/\`: OpenClaw, \`openclaw_memory\`, host bota ani slot admission nie są warunkiem tego zapisu. Nie wysyłaj receiptu do \`Bot/Inbox\`, nie czekaj na pipeline i nie twórz zastępczego dispatchu. Reguły pipeline’u dotyczą wyłącznie aktora OpenClaw; gdy lokalny vault nie jest dostępny do zapisu, zgłoś dokładnie ten stan.

Ta sekcja jest zarządzana przez \`brain-memory/setup/setup.sh\` dla $tool. Zmieniaj ją przez ponowne uruchomienie setupu, nie ręcznie.
<!-- brain-memory:end -->
EOF
}

replace_pointer_block() {
  local target="$1" tool="$2" directory block tmp
  directory="$(dirname "$target")"
  if [ "$APPLY" = false ]; then
    plan "scalenie zarządzanego wskaźnika brain-memory w $target"
    return
  fi
  mkdir -p "$directory"
  temp_near "$directory"
  block="$TEMP_PATH"
  pointer_block "$tool" > "$block"
  temp_near "$directory"
  tmp="$TEMP_PATH"
  if [ -e "$target" ]; then
    awk -v begin='<!-- brain-memory:start -->' -v end='<!-- brain-memory:end -->' -v block_file="$block" '
      BEGIN {
        while ((getline line < block_file) > 0) block = block line ORS
        close(block_file)
      }
      $0 == begin {
        if (inside || seen) exit 41
        printf "%s", block
        inside = 1
        seen = 1
        next
      }
      $0 == end {
        if (!inside) exit 42
        inside = 0
        next
      }
      !inside { print }
      END {
        if (inside) exit 43
        if (!seen) {
          if (NR > 0) print ""
          printf "%s", block
        }
      }
    ' "$target" > "$tmp" || die "Niespójne markery brain-memory w $target."
  else
    cp "$block" "$tmp"
  fi
  if [ -e "$target" ] && cmp -s "$target" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$target"
  chmod 600 "$tmp"
  mv "$tmp" "$target"
  note "Zaktualizowano wskaźnik: $target"
}

install_managed_script() {
  local source="$1" target="$2"
  owned_script_or_absent "$target"
  if [ "$APPLY" = false ]; then
    plan "instalacja zarządzanego hooka $target"
    return
  fi
  mkdir -p "$(dirname "$target")"
  local tmp
  temp_near "$(dirname "$target")"
  tmp="$TEMP_PATH"
  install -m 700 "$source" "$tmp"
  if [ -e "$target" ] && cmp -s "$target" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$target"
  mv "$tmp" "$target"
  note "Zainstalowano hook: $target"
}

render_codex_hooks() {
  jq -n --arg script_path "$CODEX_HOOK_SCRIPT" '
    {hooks: {SessionStart: [{
      matcher: "startup|resume|clear|compact",
      hooks: [{
        type: "command",
        command: $script_path,
        timeout: 5,
        statusMessage: "Ładuję wspólną pamięć AI…"
      }]
    }]}}
  '
}

merge_codex_hooks() {
  if [ "$APPLY" = false ]; then
    plan "scalenie tylko handlera brain-memory w $CODEX_HOOKS_FILE"
    return
  fi
  mkdir -p "$CODEX_HOOK_DIR"
  local desired tmp
  temp_near "$CODEX_DIR"
  desired="$TEMP_PATH"
  render_codex_hooks > "$desired"
  temp_near "$CODEX_DIR"
  tmp="$TEMP_PATH"
  if [ -e "$CODEX_HOOKS_FILE" ]; then
    jq -e 'type == "object" and ((.hooks // {}) | type == "object") and ((.hooks.SessionStart? // []) | type == "array")' "$CODEX_HOOKS_FILE" >/dev/null || die "Niepoprawny $CODEX_HOOKS_FILE. Nie zmieniam go."
    jq --slurpfile own "$desired" --arg script_path "$CODEX_HOOK_SCRIPT" '
      def without_own_handler:
        .hooks = [.hooks[]? | select(.type != "command" or .command != $script_path)];
      .hooks = ((.hooks // {}) |
        .SessionStart = (((.SessionStart // []) |
          map(without_own_handler) |
          map(select((.hooks | length) > 0))) + $own[0].hooks.SessionStart))
    ' "$CODEX_HOOKS_FILE" > "$tmp"
  else
    cp "$desired" "$tmp"
  fi
  jq -e --arg script_path "$CODEX_HOOK_SCRIPT" '
    any(.hooks.SessionStart[]?; any(.hooks[]?; .type == "command" and .command == $script_path))
  ' "$tmp" >/dev/null || die "Nie udało się zbudować hooka Codexa."
  if [ -e "$CODEX_HOOKS_FILE" ] && cmp -s "$CODEX_HOOKS_FILE" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$CODEX_HOOKS_FILE"
  chmod 600 "$tmp"
  mv "$tmp" "$CODEX_HOOKS_FILE"
  note "Scalono hook Codexa: $CODEX_HOOKS_FILE"
}

render_claude_settings_hooks() {
  jq -n --arg start "$CLAUDE_START_SCRIPT" '
    {hooks: {
      SessionStart: [{hooks: [{type: "command", command: $start, timeout: 10}]}]
    }}
  '
}

merge_claude_settings() {
  if [ "$APPLY" = false ]; then
    plan "scalenie hooka SessionStart brain-memory w $CLAUDE_SETTINGS"
    return
  fi
  mkdir -p "$CLAUDE_DIR"
  local desired tmp
  temp_near "$CLAUDE_DIR"
  desired="$TEMP_PATH"
  render_claude_settings_hooks > "$desired"
  temp_near "$CLAUDE_DIR"
  tmp="$TEMP_PATH"
  if [ -e "$CLAUDE_SETTINGS" ]; then
    jq -e 'type == "object" and ((.hooks // {}) | type == "object") and ((.hooks.SessionStart? // []) | type == "array")' "$CLAUDE_SETTINGS" >/dev/null || die "Niepoprawny $CLAUDE_SETTINGS. Nie zmieniam go."
    jq --slurpfile own "$desired" --arg start "$CLAUDE_START_SCRIPT" '
      def without_handler($path):
        .hooks = [.hooks[]? | select(.type != "command" or .command != $path)];
      .hooks = ((.hooks // {}) |
        .SessionStart = (((.SessionStart // []) | map(without_handler($start)) | map(select((.hooks | length) > 0))) + $own[0].hooks.SessionStart))
    ' "$CLAUDE_SETTINGS" > "$tmp"
  else
    cp "$desired" "$tmp"
  fi
  jq -e --arg start "$CLAUDE_START_SCRIPT" '
    any(.hooks.SessionStart[]?; any(.hooks[]?; .type == "command" and .command == $start))
  ' "$tmp" >/dev/null || die "Nie udało się zbudować hooków Claude'a."
  if [ -e "$CLAUDE_SETTINGS" ] && cmp -s "$CLAUDE_SETTINGS" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$CLAUDE_SETTINGS"
  chmod 600 "$tmp"
  mv "$tmp" "$CLAUDE_SETTINGS"
  note "Scalono hooki Claude'a: $CLAUDE_SETTINGS"
}

codex_binary() {
  if [ -n "${BRAIN_MEMORY_CODEX_BIN:-}" ]; then
    printf '%s' "$BRAIN_MEMORY_CODEX_BIN"
  elif [ -x /Applications/ChatGPT.app/Contents/Resources/codex ]; then
    printf '%s' /Applications/ChatGPT.app/Contents/Resources/codex
  elif command -v codex >/dev/null 2>&1; then
    command -v codex
  fi
}

codex_mcp_output_has_expected_transport() {
  local output="$1"
  printf '%s' "$output" | grep -Fq 'command: ssh' &&
    printf '%s' "$output" | grep -Fq 'BatchMode=yes' &&
    printf '%s' "$output" | grep -Fq 'StrictHostKeyChecking=yes' &&
    printf '%s' "$output" | grep -Fq 'ConnectTimeout=10' &&
    printf '%s' "$output" | grep -Fq "$MCP_USER@$MCP_HOST" &&
    printf '%s' "$output" | grep -Fq "$MCP_REMOTE_COMMAND"
}

codex_mcp_output_has_legacy_managed_transport() {
  local output="$1" remote
  printf '%s' "$output" | grep -Fq 'command: ssh' &&
    printf '%s' "$output" | grep -Fq 'BatchMode=yes' &&
    printf '%s' "$output" | grep -Fq 'StrictHostKeyChecking=yes' &&
    printf '%s' "$output" | grep -Fq 'ConnectTimeout=10' &&
    printf '%s' "$output" | grep -Fq "$MCP_USER@$MCP_HOST" || return 1
  for remote in "${MCP_LEGACY_REMOTE_COMMANDS[@]}"; do
    printf '%s' "$output" | grep -Fq "$remote" && return 0
  done
  return 1
}

codex_mcp_output_has_expected_timeout() {
  local output="$1"
  printf '%s' "$output" | grep -Fq "tool_timeout_sec: $MCP_CODEX_TOOL_TIMEOUT_SEC"
}

existing_codex_mcp_has_expected_transport() {
  local bin="$1" output
  output="$("$bin" mcp get "$MCP_NAME" 2>&1 || true)"
  codex_mcp_output_has_expected_transport "$output"
}

existing_codex_mcp_is_expected() {
  local bin="$1" output
  output="$("$bin" mcp get "$MCP_NAME" 2>&1 || true)"
  codex_mcp_output_has_expected_transport "$output" &&
    codex_mcp_output_has_expected_timeout "$output"
}

set_codex_mcp_tool_timeout() {
  local with_backup="${1:-true}" config tmp mode
  config="$CODEX_DIR/config.toml"
  [ -f "$config" ] || die "Brak $config po konfiguracji MCP Codexa."
  temp_near "$CODEX_DIR"
  tmp="$TEMP_PATH"
  awk -v timeout="$MCP_CODEX_TOOL_TIMEOUT_SEC" '
    $0 == "[mcp_servers.openclaw_memory]" {
      if (in_section || section_count > 0) bad = 1
      in_section = 1
      section_count++
      print
      next
    }
    /^\[/ {
      if (in_section) {
        if (!saw_timeout) print "tool_timeout_sec = " timeout
        in_section = 0
      }
      print
      next
    }
    {
      if (in_section && $0 ~ /^[[:space:]]*tool_timeout_sec[[:space:]]*=/) {
        if (saw_timeout) bad = 1
        saw_timeout = 1
        print "tool_timeout_sec = " timeout
        next
      }
      print
    }
    END {
      if (in_section && !saw_timeout) print "tool_timeout_sec = " timeout
      if (section_count != 1 || bad) exit 44
    }
  ' "$config" > "$tmp" || die "Nie udało się bezpiecznie ustawić limitu MCP w $config."
  if cmp -s "$config" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  [ "$with_backup" = true ] && backup_once "$config"
  mode="$(stat -f '%Lp' "$config" 2>/dev/null || printf '%s' 600)"
  chmod "$mode" "$tmp"
  mv "$tmp" "$config"
  note "Ustawiono limit narzędzia MCP Codexa: ${MCP_CODEX_TOOL_TIMEOUT_SEC}s"
}

set_codex_mcp_remote_command() {
  local config tmp mode replacement
  config="$CODEX_DIR/config.toml"
  [ -f "$config" ] || die "Brak $config po konfiguracji MCP Codexa."
  replacement="args = [\"-o\", \"BatchMode=yes\", \"-o\", \"StrictHostKeyChecking=yes\", \"-o\", \"ConnectTimeout=10\", \"$MCP_USER@$MCP_HOST\", \"$MCP_REMOTE_COMMAND\"]"
  temp_near "$CODEX_DIR"
  tmp="$TEMP_PATH"
  awk -v replacement="$replacement" '
    $0 == "[mcp_servers.openclaw_memory]" {
      if (in_section || section_count > 0) bad = 1
      in_section = 1
      section_count++
      print
      next
    }
    /^\[/ { in_section = 0; print; next }
    {
      if (in_section && $0 ~ /^[[:space:]]*args[[:space:]]*=/) {
        if (saw_args) bad = 1
        saw_args = 1
        print replacement
        next
      }
      print
    }
    END { if (section_count != 1 || !saw_args || bad) exit 44 }
  ' "$config" > "$tmp" || die "Nie udało się bezpiecznie zaktualizować transportu MCP w $config."
  backup_once "$config"
  mode="$(stat -f '%Lp' "$config" 2>/dev/null || printf '%s' 600)"
  chmod "$mode" "$tmp"
  mv "$tmp" "$config"
  note "Zaktualizowano zarządzany transport MCP Codexa: $MCP_NAME"
}

install_codex_mcp() {
  [ "$SKIP_MCP" = true ] && { note "Pomijam MCP Codexa (--skip-mcp)."; return; }
  local bin
  bin="${CODEX_BIN:-$(codex_binary)}"
  [ -n "$bin" ] || die "Nie znaleziono Codexa. Ustaw BRAIN_MEMORY_CODEX_BIN albo zainstaluj Codex."
  if "$bin" mcp get "$MCP_NAME" >/dev/null 2>&1; then
    if existing_codex_mcp_is_expected "$bin"; then
      note "MCP Codexa '$MCP_NAME' już jest zgodny."
      return
    fi
    if ! existing_codex_mcp_has_expected_transport "$bin"; then
      if ! codex_mcp_output_has_legacy_managed_transport "$("$bin" mcp get "$MCP_NAME" 2>&1 || true)"; then
        die "Codex ma istniejący, inny MCP '$MCP_NAME'. Nie zastępuję go automatycznie."
      fi
      if [ "$APPLY" = false ]; then
        plan "aktualizacja rozpoznanego, starszego transportu MCP Codexa '$MCP_NAME'"
        return
      fi
      set_codex_mcp_remote_command
    fi
    if [ "$APPLY" = false ]; then
      plan "ustawienie limitu narzędzia MCP Codexa '$MCP_NAME' na ${MCP_CODEX_TOOL_TIMEOUT_SEC}s"
      return
    fi
    set_codex_mcp_tool_timeout true
    existing_codex_mcp_is_expected "$bin" || die "MCP Codexa nie przeszedł walidacji limitu po aktualizacji."
    note "Zaktualizowano limit MCP Codexa: $MCP_NAME"
    return
  fi
  if [ "$APPLY" = false ]; then
    plan "dodanie MCP Codexa '$MCP_NAME' przez $bin"
    return
  fi
  backup_once "$CODEX_DIR/config.toml"
  "$bin" mcp add "$MCP_NAME" -- \
    ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
    "$MCP_USER@$MCP_HOST" "$MCP_REMOTE_COMMAND" || die "Nie udało się dodać MCP Codexa. Przywróć backup konfiguracji wskazany wyżej."
  set_codex_mcp_tool_timeout false
  existing_codex_mcp_is_expected "$bin" || die "MCP Codexa nie przeszedł walidacji po dodaniu."
  note "Dodano MCP Codexa: $MCP_NAME"
}

existing_claude_mcp_is_expected() {
  local file="$TARGET_HOME/.claude.json"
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

existing_claude_mcp_is_legacy_managed() {
  local file="$TARGET_HOME/.claude.json" remote
  [ -f "$file" ] || return 1
  for remote in "${MCP_LEGACY_REMOTE_COMMANDS[@]}"; do
    if jq -e --arg host "$MCP_USER@$MCP_HOST" --arg remote "$remote" '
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
      return 0
    fi
  done
  return 1
}

set_claude_mcp_remote_command() {
  local file="$TARGET_HOME/.claude.json" tmp mode
  temp_near "$TARGET_HOME"
  tmp="$TEMP_PATH"
  jq --arg host "$MCP_USER@$MCP_HOST" --arg remote "$MCP_REMOTE_COMMAND" '
    .mcpServers.openclaw_memory.args = [
      "-o", "BatchMode=yes",
      "-o", "StrictHostKeyChecking=yes",
      "-o", "ConnectTimeout=10",
      $host,
      $remote
    ]
  ' "$file" > "$tmp" || die "Nie udało się zaktualizować transportu MCP w $file."
  backup_once "$file"
  mode="$(stat -f '%Lp' "$file" 2>/dev/null || printf '%s' 600)"
  chmod "$mode" "$tmp"
  mv "$tmp" "$file"
  note "Zaktualizowano zarządzany transport MCP Claude'a: $MCP_NAME"
}

install_claude_mcp() {
  [ "$SKIP_MCP" = true ] && { note "Pomijam MCP Claude'a (--skip-mcp)."; return; }
  command -v claude >/dev/null 2>&1 || die "Nie znaleziono Claude Code."
  local file="$TARGET_HOME/.claude.json"
  if [ -f "$file" ] && jq -e '.mcpServers.openclaw_memory? != null' "$file" >/dev/null 2>&1; then
    if existing_claude_mcp_is_expected; then
      note "MCP Claude'a '$MCP_NAME' już jest zgodny."
      return
    fi
    if ! existing_claude_mcp_is_legacy_managed; then
      die "Claude ma istniejący, inny MCP '$MCP_NAME'. Nie zastępuję go automatycznie."
    fi
    if [ "$APPLY" = false ]; then
      plan "aktualizacja rozpoznanego, starszego transportu MCP Claude'a '$MCP_NAME'"
      return
    fi
    set_claude_mcp_remote_command
    existing_claude_mcp_is_expected || die "MCP Claude'a nie przeszedł walidacji po aktualizacji."
    return
  fi
  if [ "$APPLY" = false ]; then
    plan "dodanie MCP Claude'a '$MCP_NAME' w scope=user"
    return
  fi
  backup_once "$file"
  claude mcp add --scope user "$MCP_NAME" -- \
    ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
    "$MCP_USER@$MCP_HOST" "$MCP_REMOTE_COMMAND" || die "Nie udało się dodać MCP Claude'a. Przywróć backup konfiguracji wskazany wyżej."
  existing_claude_mcp_is_expected || die "MCP Claude'a nie przeszedł walidacji po dodaniu."
  note "Dodano MCP Claude'a: $MCP_NAME"
}

note "Vault: $VAULT"
note "Katalog domowy celu: $TARGET_HOME"
note "Agenci: $AGENTS"
[ "$APPLY" = true ] || note "Tryb bez zapisu. Dodaj --apply, aby wykonać plan."

if [ "$HAS_CODEX" = true ]; then
  CODEX_BIN="$(codex_binary)"
  [ -n "$CODEX_BIN" ] || die "Nie znaleziono Codexa. Ustaw BRAIN_MEMORY_CODEX_BIN albo zainstaluj Codex."
fi

# MCP instalujemy przed hookami i wskaźnikami: konflikt nazw zatrzymuje setup
# zanim zmieni lokalne pliki pamięci.
if [ "$HAS_CODEX" = true ]; then install_codex_mcp; fi
if [ "$HAS_CLAUDE" = true ]; then install_claude_mcp; fi

write_config

if [ "$HAS_CODEX" = true ]; then
  install_managed_script "$SETUP_DIR/templates/codex-session-start.sh" "$CODEX_HOOK_SCRIPT"
  merge_codex_hooks
  replace_pointer_block "$CODEX_POINTER" "Codexa"
fi

if [ "$HAS_CLAUDE" = true ]; then
  command -v claude >/dev/null 2>&1 || die "Nie znaleziono Claude Code."
  install_managed_script "$SETUP_DIR/templates/claude-session-start.sh" "$CLAUDE_START_SCRIPT"
  merge_claude_settings
  replace_pointer_block "$CLAUDE_POINTER" "Claude Code"
fi

if [ "$APPLY" = true ]; then
  note "Setup zakończony. Uruchom ./doctor.sh --target-home $TARGET_HOME"
  [ "$HAS_CODEX" = true ] && note "W Codexie otwórz nową interaktywną sesję i ręcznie zatwierdź hook przez /hooks."
else
  note "Jeżeli plan jest poprawny, uruchom ponownie dokładnie to samo polecenie z --apply."
fi
