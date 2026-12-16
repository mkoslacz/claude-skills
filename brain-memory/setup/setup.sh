#!/bin/bash
# Portable bootstrap for the shared Brain Memory on one machine.
# Default is a read-only plan. Writes require --apply.
set -euo pipefail

SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
[ -r "$SETUP_DIR/lib.sh" ] || {
  echo "Błąd: brak $SETUP_DIR/lib.sh. Katalog brain-memory/setup musi pozostać kompletny." >&2
  exit 1
}
# shellcheck source=lib.sh
. "$SETUP_DIR/lib.sh"

APPLY=false
SKIP_MCP=false
VAULT=""
AGENTS="codex,claude"
PROFILE=""
HTTP_URL=""
HTTP_TIMEOUT=""
LOCAL_SERVER="${BRAIN_MEMORY_LOCAL_SERVER:-}"
REMOTE_SERVER="${BRAIN_MEMORY_REMOTE_SERVER:-}"
REMOTE_PROFILE_HOST="${BRAIN_MEMORY_REMOTE_HOST:-$MCP_HOST}"
REMOTE_PROFILE_USER="${BRAIN_MEMORY_REMOTE_USER:-$MCP_USER}"
TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
STAMP="$(date '+%Y%m%d-%H%M%S')"

usage() {
  cat <<'EOF'
Użycie:
  ./setup.sh --vault /absolutna/sciezka/do/brain [opcje]

Opcje:
  --agents codex,claude   Zakres (domyślnie: codex,claude)
  --dry-run               Pokaż plan bez zapisu (domyślnie)
  --apply                 Wykonaj zmiany; bez tej flagi tylko plan
  --skip-mcp              Nie konfiguruj MCP
  --profile NAME          Jawnie wybierz local_stdio, remote_ssh albo brain_vault_http
  --brain-vault-url URL   Adres endpointu brain_vault_http
  --brain-vault-timeout SEC  Limit klienta 5–120 s (domyślnie 30)
  --local-server PATH     Absolutny ssh_memory_server.py dla local_stdio
  --remote-server PATH    Absolutny ssh_memory_server.py dla remote_ssh
  --target-home PATH      Katalog domowy celu (do testów/migracji; domyślnie bieżący $HOME)
  -h, --help              Pomoc

Skrypt nie zgaduje ścieżki vaultu. Wymaga AI/__manifest.md i AI/Sessions/__manifest.md.
EOF
}

note() { echo "• $*"; }
plan() { echo "PLAN: $*"; }
die() {
  echo "Błąd: $*" >&2
  local entry
  for entry in "${BACKUPS[@]:-}"; do
    [ -n "$entry" ] || continue
    echo "Kopia zapasowa: ${entry%%::*} -> ${entry#*::}" >&2
  done
  exit 1
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --vault) VAULT="${2:-}"; shift 2 ;;
    --agents) AGENTS="${2:-}"; shift 2 ;;
    --dry-run) APPLY=false; shift ;;
    --apply) APPLY=true; shift ;;
    --skip-mcp) SKIP_MCP=true; shift ;;
    --profile) PROFILE="${2:-}"; shift 2 ;;
    --brain-vault-url) HTTP_URL="${2:-}"; shift 2 ;;
    --brain-vault-timeout) HTTP_TIMEOUT="${2:-}"; [ -n "$HTTP_TIMEOUT" ] || die "--brain-vault-timeout wymaga liczby."; shift 2 ;;
    --local-server) LOCAL_SERVER="${2:-}"; shift 2 ;;
    --remote-server) REMOTE_SERVER="${2:-}"; shift 2 ;;
    --remote-host) REMOTE_PROFILE_HOST="${2:-}"; shift 2 ;;
    --remote-user) REMOTE_PROFILE_USER="${2:-}"; shift 2 ;;
    --target-home) TARGET_HOME="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Nieznana opcja: $1" ;;
  esac
done

if { [ -n "$HTTP_URL" ] || [ -n "$HTTP_TIMEOUT" ]; } && [ "$PROFILE" != brain_vault_http ]; then
  die "Opcje --brain-vault-* wymagają --profile brain_vault_http."
fi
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
CODEX_HOOKS_WRITTEN=false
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

CONFIG_BASE="$(config_base_for_home "$TARGET_HOME")"
CONFIG_DIR="$CONFIG_BASE/brain-memory"
CONFIG_FILE="$CONFIG_DIR/config.json"
PLUMBRULE_DIR="$CONFIG_BASE/plumbrule"
PLUMBRULE_CONFIG="$PLUMBRULE_DIR/config.json"
MEMORY_CONFIG_PATH="$CONFIG_FILE"
CODEX_DIR="$TARGET_HOME/.codex"
CODEX_HOOK_DIR="$CODEX_DIR/hooks"
CODEX_HOOK_SCRIPT="$CODEX_HOOK_DIR/brain-memory-codex-session-start.sh"
CODEX_HOOKS_FILE="$CODEX_DIR/hooks.json"
CODEX_POINTER="$CODEX_DIR/AGENTS.md"
CLAUDE_DIR="$TARGET_HOME/.claude"
CLAUDE_HOOK_DIR="$CLAUDE_DIR/hooks"
CLAUDE_START_SCRIPT="$CLAUDE_HOOK_DIR/brain-memory-claude-session-start.sh"
CLAUDE_POST_SCRIPT="$CLAUDE_HOOK_DIR/brain-memory-claude-session-post-write.sh"
CLAUDE_SETTINGS="$CLAUDE_DIR/settings.json"
CLAUDE_POINTER="$CLAUDE_DIR/CLAUDE.md"

BACKUPS=()
TEMP_FILES=()
TEMP_DIRS=()
TEMP_PATH=""
PROFILE_ACTIVE=false
QUALITY_PYTHON=""
cleanup() {
  local file directory
  for file in "${TEMP_FILES[@]:-}"; do
    [ -n "$file" ] && [ -e "$file" ] && rm -f -- "$file"
  done
  for directory in "${TEMP_DIRS[@]:-}"; do
    [ -n "$directory" ] && [ -d "$directory" ] && rm -rf -- "$directory"
  done
  return 0
}
trap cleanup EXIT

profile_namespace() {
  local source_json="{}" server endpoint chosen_profile="$PROFILE" stored_profile=""
  if [ -f "$PLUMBRULE_CONFIG" ]; then
    source_json="$(cat "$PLUMBRULE_CONFIG")" || die "Nie można odczytać $PLUMBRULE_CONFIG."
    jq -e 'type == "object"' <<< "$source_json" >/dev/null || die "Niepoprawny JSON w $PLUMBRULE_CONFIG."
  fi
  local existing=false
  if jq -e '.brain_memory != null' <<< "$source_json" >/dev/null; then
    existing=true
    profile_resolve "$PLUMBRULE_CONFIG" >/dev/null || die "Niepoprawny profil w $PLUMBRULE_CONFIG."
    stored_profile="$(jq -r '.brain_memory.profile' <<< "$source_json")"
  fi
  if [ "$SKIP_MCP" = true ] && [ -z "$PROFILE" ] && [ "$existing" = false ] && [ ! -f "$PLUMBRULE_CONFIG" ]; then
    return
  fi
  local candidate
  candidate="$(mktemp)"
  TEMP_FILES+=("$candidate")
  case "$PROFILE:$stored_profile" in
    local_stdio:local_stdio) if [ -z "$LOCAL_SERVER" ]; then chosen_profile=""; fi ;;
    remote_ssh:remote_ssh) if [ -z "$REMOTE_SERVER" ]; then chosen_profile=""; fi ;;
  esac
  case "$chosen_profile" in
    '')
      [ "$existing" = true ] || die "Brak jawnego profilu. Użyj --profile local_stdio albo --profile remote_ssh; transport nie jest zgadywany. Dostępny jest też --profile brain_vault_http."
      endpoint="$(jq '.brain_memory' <<< "$source_json")"
      ;;
    local_stdio)
      server="$LOCAL_SERVER"
      case "$server" in /*) ;; *) die "Profil local_stdio wymaga --local-server PATH (absolutny ssh_memory_server.py)." ;; esac
      endpoint="$(jq -n --arg server "$server" '{schema_version:1,profile:"local_stdio",local_stdio:{command:"/usr/local/bin/python3",args:[$server],env:{OPENCLAW_MCP_REMOTE_OPENCLAW:"/usr/local/bin/openclaw",OPENCLAW_MCP_DEFAULT_AGENT:"main",OPENCLAW_MCP_CANONICAL_AGENT:"main",OPENCLAW_MCP_ARTIFACT_CORPORA:"impl-guides,audits",OPENCLAW_MCP_TIMEOUT_SEC:"150"},timeout:150}}')"
      ;;
    remote_ssh)
      server="$REMOTE_SERVER"
      case "$server" in /*) ;; *) die "Profil remote_ssh wymaga --remote-server PATH (absolutny ssh_memory_server.py)." ;; esac
      endpoint="$(jq -n --arg server "$server" --arg host "$REMOTE_PROFILE_HOST" --arg user "$REMOTE_PROFILE_USER" '{schema_version:1,profile:"remote_ssh",remote_ssh:{user:$user,host:$host,options:["BatchMode=yes","StrictHostKeyChecking=yes","ConnectTimeout=10"],command:("OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=main /usr/local/bin/python3 " + $server)}}')"
      ;;
    brain_vault_http)
      [ -n "$HTTP_URL" ] || die "Profil brain_vault_http wymaga --brain-vault-url URL."
      if [ -n "$HTTP_TIMEOUT" ]; then
        [[ "$HTTP_TIMEOUT" =~ ^[0-9]+$ ]] || die "--brain-vault-timeout wymaga liczby całkowitej 5–120."
      fi
      endpoint="$(jq -n --arg url "$HTTP_URL" --arg timeout "$HTTP_TIMEOUT" '{schema_version:1, profile:"brain_vault_http", brain_vault_http:({url:$url} + (if $timeout == "" then {} else {timeout:($timeout|tonumber)} end))}')"
      ;;
    *) die "Nieznany profil: $PROFILE. Dozwolone: local_stdio, remote_ssh, brain_vault_http." ;;
  esac
  jq --argjson endpoint "$endpoint" --arg vault "$VAULT" '.brain_memory = ($endpoint | .vault_root = $vault)' <<< "$source_json" > "$candidate"
  PROFILE_RESOLVED="$(profile_resolve "$candidate")" || die "Niepoprawny jawnie wybrany profil."
  PROFILE_CANDIDATE="$candidate"
  MCP_NAME="$(profile_server_name "$candidate")"
  PROFILE_ACTIVE=true
  MEMORY_CONFIG_PATH="$PLUMBRULE_CONFIG"
}

write_profile() {
  [ "$PROFILE_ACTIVE" = true ] || return 0
  local result
  result="$(jq --arg runtime_key "$SESSION_QUALITY_CONFIG_KEY" --arg runtime "$QUALITY_PYTHON" \
    --argjson agents "$(printf '%s\n' "${REQUESTED_AGENTS[@]}" | jq -R . | jq -s .)" \
    --argjson mcp "$MCP_CONFIGURED" \
    '.[$runtime_key] = $runtime | .installed_agents = $agents | .mcp_configured = $mcp' "$PROFILE_CANDIDATE")"
  if [ "$APPLY" = false ]; then
    plan "zapis namespaced brain_memory w $PLUMBRULE_CONFIG"
  elif [ ! -f "$PLUMBRULE_CONFIG" ] || ! jq -e --argjson result "$result" '. == $result' "$PLUMBRULE_CONFIG" >/dev/null; then
    mkdir -p "$PLUMBRULE_DIR"
    temp_near "$PLUMBRULE_DIR"
    backup_once "$PLUMBRULE_CONFIG"
    printf '%s\n' "$result" > "$TEMP_PATH"
    chmod 600 "$TEMP_PATH"
    mv "$TEMP_PATH" "$PLUMBRULE_CONFIG"
    note "Zapisano profil brain-memory: $PLUMBRULE_CONFIG"
  fi
}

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

prepare_session_quality_runtime() {
  local config="" candidate resolved bootstrap temp_root runtime target
  if [ -f "$PLUMBRULE_CONFIG" ] && jq -e '.brain_memory != null' "$PLUMBRULE_CONFIG" >/dev/null 2>&1; then
    config="$PLUMBRULE_CONFIG"
  elif [ -f "$CONFIG_FILE" ]; then
    config="$CONFIG_FILE"
  fi
  candidate="$(brain_memory_python "$config")"
  if brain_memory_session_quality_ready "$candidate"; then
    resolved="$("$candidate" -c 'import sys; print(sys.executable)')" ||
      die "Nie można rozwiązać wybranego interpretera jakości sesji: $candidate"
    case "$resolved" in
      /*) ;;
      *) die "Interpreter jakości sesji nie rozwiązał się do ścieżki absolutnej: $resolved" ;;
    esac
    QUALITY_PYTHON="$resolved"
    return
  fi

  target="$CONFIG_DIR/runtime"
  runtime="$target/bin/python"
  if [ "$APPLY" = false ]; then
    QUALITY_PYTHON="$runtime"
    plan "utworzenie prywatnego runtime $target i instalacja PyYAML>=6,<7"
    return
  fi
  [ ! -e "$target" ] ||
    die "Istniejący prywatny runtime $target nie ma działającego PyYAML; nie nadpisuję go automatycznie."
  bootstrap="$candidate"
  command -v "$bootstrap" >/dev/null 2>&1 ||
    die "Brak wybranego BRAIN_MEMORY_PYTHON/interpretera bootstrapowego $bootstrap do utworzenia prywatnego runtime."
  "$bootstrap" -c 'import sys; assert sys.version_info >= (3, 12)' >/dev/null 2>&1 ||
    die "Wybrany BRAIN_MEMORY_PYTHON/interpreter bootstrapowy $bootstrap nie jest działającym Pythonem 3.12+ potrzebnym do instalacji PyYAML."
  temp_root="$(mktemp -d "${TMPDIR:-/tmp}/brain-memory-runtime.XXXXXX")"
  TEMP_DIRS+=("$temp_root")
  "$bootstrap" -m venv "$temp_root/runtime" ||
    die "Nie udało się utworzyć prywatnego runtime przez $bootstrap -m venv."
  PIP_REQUIRE_VIRTUALENV=true "$temp_root/runtime/bin/python" -m pip install --disable-pip-version-check --no-input 'PyYAML>=6,<7' ||
    die "Nie udało się zainstalować PyYAML>=6,<7 w prywatnym runtime $target."
  brain_memory_session_quality_ready "$temp_root/runtime/bin/python" ||
    die "Prywatny runtime powstał, ale nie przechodzi importu PyYAML/SafeLoader."
  mkdir -p "$CONFIG_DIR"
  mv "$temp_root/runtime" "$target"
  QUALITY_PYTHON="$runtime"
  note "Zainstalowano prywatny runtime jakości sesji: $target"
}

owned_script_or_absent() {
  local path="$1"
  [ ! -e "$path" ] && return 0
  grep -Eq "$BRAIN_MEMORY_MARKER_PATTERN" "$path" || die "$path już istnieje, ale nie jest skryptem brain-memory. Nie nadpisuję go."
}

write_config() {
  [ "$PROFILE_ACTIVE" = true ] && return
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
    --arg runtime_key "$SESSION_QUALITY_CONFIG_KEY" \
    --arg runtime "$QUALITY_PYTHON" \
    --arg installed_at "$(date --iso-8601=seconds 2>/dev/null || date '+%Y-%m-%dT%H:%M:%S%z')" \
    --argjson agents "$(printf '%s\n' "${REQUESTED_AGENTS[@]}" | jq -R . | jq -s .)" \
    --argjson mcp_configured "$MCP_CONFIGURED" \
    '{schema_version: 1, vault_root: $vault, installed_agents: $agents, mcp_configured: $mcp_configured, installed_at: $installed_at} | .[$runtime_key] = $runtime' > "$tmp"
  chmod 600 "$tmp"
  # installed_at changes by design, so retain an existing identical logical
  # installation only when every durable field already agrees.
  if [ -e "$CONFIG_FILE" ] && jq -e \
    --arg vault "$VAULT" \
    --arg runtime_key "$SESSION_QUALITY_CONFIG_KEY" \
    --arg runtime "$QUALITY_PYTHON" \
    --argjson agents "$(printf '%s\n' "${REQUESTED_AGENTS[@]}" | jq -R . | jq -s .)" \
    --argjson mcp_configured "$MCP_CONFIGURED" \
    '.schema_version == 1 and .vault_root == $vault and .[$runtime_key] == $runtime and .installed_agents == $agents and .mcp_configured == $mcp_configured' \
    "$CONFIG_FILE" >/dev/null 2>&1; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$CONFIG_FILE"
  mv "$tmp" "$CONFIG_FILE"
  note "Zapisano lokalną konfigurację: $CONFIG_FILE"
}

pointer_block() {
  local tool="$1" reminder=""
  if [ "$tool" = Codexa ]; then
    reminder='Bezpośrednio po zapisie notatki uruchom `brain-memory/setup/doctor.sh --session-quality --note <basename>`.'
  fi
  cat <<EOF
<!-- brain-memory:start -->
## Wspólna pamięć operacyjna

Sesja uruchomiona z briefem writera lub stage'a Plumbrule nie czyta vaulta ani nie zapisuje notatki sesyjnej; koordynator cyklu jest właścicielem pamięci.

Lokalna ścieżka vaultu jest w \`$MEMORY_CONFIG_PATH\` (\`brain_memory.vault_root\`). Gdy zadanie dotyczy Mateusza, jego firmy, ludzi albo wcześniejszych ustaleń, najpierw przeczytaj \`<vault_root>/AI/__manifest.md\`, \`AI/Working-Agreement.md\` i \`AI/Owner-Profile.md\`; przed zaczynaniem od zera przeszukaj \`AI/Sessions/\`.

Podstawowy MCP \`brain-vault\` udostępnia \`search_memory\`, \`read_memory_source\`, \`list_recent_sessions\` i \`memory_status\`. Jeżeli dostępny jest tylko starszy MCP \`openclaw_memory\`, użyj kanonicznego indeksu \`main\` do wyszukiwania znaczeniowego po całym vaulcie i finalnych artefaktach; przekazuj do odczytu wyłącznie zwrócone uchwyty \`artifact://docs/...\`, nigdy ścieżkę workspace. Gdy żaden MCP nie jest dostępny, kontynuuj na lokalnym vaulcie i zgłoś jego stan osobno. Świadomie destyluj i zrutuj wiedzę przed zapisem: preferencję do \`AI/Working-Agreement.md\`, trwały fakt do \`AI/Owner-Profile.md\` lub \`AI/Environment.md\`, bieżącą decyzję/zobowiązanie do \`AI/Current-State.md\` albo projektu, a lekcję do właściwej procedury. Dla guide’a/reportu/wdrożenia zapisz stan dostawy, dowody z refem lub commitem i granicę live/deploy. Notatkę zapisuj dla kwalifikującego się zadania: gdy zapadła decyzja lub korekta, powstał nieoczywisty wynik albo następna sesja potrzebuje provenance, którego nie odzyska z samego artefaktu. Dla takiego zadania zapisz dokładnie jedną notatkę według \`AI/Sessions/__manifest.md\` z \`## Routing pamięci\`. Czysto wykonawcza zmiana, której wynik da się odczytać z artefaktów, nie tworzy notatki. Notatka jest zwięzłym mostem między sesjami: nie kopiuj treści artefaktu ani streamu, nie zapisuj automatycznie transkryptu ani nie uznawaj pojedynczej obserwacji za preferencję. Nie pisz do \`Drafts/\`, \`Quicknotes/\` ani \`Dashboards/\`.

Dla Codexa i Claude Code kwalifikujący się wpis V3 zapisujesz **bezpośrednio lokalnie** w \`<vault_root>/AI/Sessions/\`: OpenClaw, \`openclaw_memory\`, host bota ani slot admission nie są warunkiem tego zapisu. Nie wysyłaj receiptu do \`Bot/Inbox\`, nie czekaj na pipeline i nie twórz zastępczego dispatchu. Reguły pipeline’u dotyczą wyłącznie aktora OpenClaw; gdy lokalny vault nie jest dostępny do zapisu, zgłoś dokładnie ten stan.

$reminder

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
  if [ -x "$target" ] && cmp -s "$target" "$tmp"; then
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
    session_hooks_shape_is_valid "$CODEX_HOOKS_FILE" || die "Niepoprawny $CODEX_HOOKS_FILE. Nie zmieniam go."
    merge_session_handler "$CODEX_HOOKS_FILE" "$CODEX_HOOK_SCRIPT" "$desired" > "$tmp"
  else
    cp "$desired" "$tmp"
  fi
  session_hook_is_present "$tmp" "$CODEX_HOOK_SCRIPT" >/dev/null || die "Nie udało się zbudować hooka Codexa."
  if [ -e "$CODEX_HOOKS_FILE" ] && cmp -s "$CODEX_HOOKS_FILE" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$CODEX_HOOKS_FILE"
  chmod 600 "$tmp"
  mv "$tmp" "$CODEX_HOOKS_FILE"
  CODEX_HOOKS_WRITTEN=true
  note "Scalono hook Codexa: $CODEX_HOOKS_FILE"
}

render_claude_settings_hooks() {
  jq -n --arg start "$CLAUDE_START_SCRIPT" --arg post "$CLAUDE_POST_SCRIPT" '
    {hooks: {
      SessionStart: [{hooks: [{type: "command", command: $start, timeout: 10}]}],
      PostToolUse: [{matcher: "Write|Edit", hooks: [{type: "command", command: $post, timeout: 10}]}]
    }}
  '
}

merge_claude_settings() {
  if [ "$APPLY" = false ]; then
    plan "scalenie hooków SessionStart i PostToolUse brain-memory w $CLAUDE_SETTINGS"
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
    session_hooks_shape_is_valid "$CLAUDE_SETTINGS" || die "Niepoprawny $CLAUDE_SETTINGS. Nie zmieniam go."
    session_hooks_shape_is_valid "$CLAUDE_SETTINGS" PostToolUse || die "Niepoprawny PostToolUse w $CLAUDE_SETTINGS. Nie zmieniam go."
    temp_near "$CLAUDE_DIR"
    merge_session_handler "$CLAUDE_SETTINGS" "$CLAUDE_START_SCRIPT" "$desired" > "$TEMP_PATH"
    merge_session_handler "$TEMP_PATH" "$CLAUDE_POST_SCRIPT" "$desired" PostToolUse > "$tmp"
  else
    cp "$desired" "$tmp"
  fi
  session_hook_is_present "$tmp" "$CLAUDE_START_SCRIPT" >/dev/null || die "Nie udało się zbudować hooków Claude'a."
  session_hook_is_present "$tmp" "$CLAUDE_POST_SCRIPT" PostToolUse 'Write|Edit' >/dev/null || die "Nie udało się zbudować hooka PostToolUse."
  if [ -e "$CLAUDE_SETTINGS" ] && cmp -s "$CLAUDE_SETTINGS" "$tmp"; then
    rm -f -- "$tmp"
    return
  fi
  backup_once "$CLAUDE_SETTINGS"
  chmod 600 "$tmp"
  mv "$tmp" "$CLAUDE_SETTINGS"
  note "Scalono hooki Claude'a: $CLAUDE_SETTINGS"
}

check_mcp_conflict() {
  local client="$1" file="$2" status=0
  [ "$SKIP_MCP" = false ] || return 0
  profile_registration_status "$PROFILE_CANDIDATE" "$client" "$file" || status=$?
  case "$status" in
    0|3) return 0 ;;
    *) die "$client ma istniejący, inny MCP '$MCP_NAME' lub niepoprawny plik $file. Nie zastępuję go automatycznie." ;;
  esac
}

install_client_mcp() {
  local client="$1" bin="$2" file="$3" status=0
  [ "$SKIP_MCP" = false ] || { note "Pomijam MCP $client (--skip-mcp)."; return; }
  profile_registration_status "$PROFILE_CANDIDATE" "$client" "$file" || status=$?
  case "$status" in
    0) note "MCP $client '$MCP_NAME' już jest zgodny."; return ;;
    3) ;;
    *) die "$client ma istniejący, inny MCP '$MCP_NAME'. Nie zastępuję go automatycznie." ;;
  esac
  [ -n "$bin" ] && command -v "$bin" >/dev/null || die "Nie znaleziono CLI $client."
  if [ "$APPLY" = false ]; then
    plan "dodanie MCP $client '$MCP_NAME' przez $bin"
    return
  fi
  backup_once "$file"
  local argv=(mcp add) endpoint item
  if [ "$client" = claude ]; then argv+=(--scope user); fi
  if [ "$(jq -r '.profile' <<< "$PROFILE_RESOLVED")" = brain_vault_http ]; then
    endpoint="$(jq -r '.endpoint.url' <<< "$PROFILE_RESOLVED")"
    if [ "$client" = claude ]; then
      argv+=(--transport http "$MCP_NAME" "$endpoint")
    else
      argv+=("$MCP_NAME" --url "$endpoint")
    fi
  else
    if [ "$client" = codex ]; then argv+=("$MCP_NAME"); fi
    while IFS= read -r item; do argv+=(--env "$item"); done < <(profile_endpoint_env "$PROFILE_CANDIDATE" "$client")
    endpoint="$(profile_endpoint_command "$PROFILE_CANDIDATE" "$client")"
    if [ "$client" = claude ]; then argv+=("$MCP_NAME"); fi
    argv+=(-- "$endpoint")
    while IFS= read -r item; do argv+=("$item"); done < <(profile_endpoint_args "$PROFILE_CANDIDATE" "$client")
  fi
  "$bin" "${argv[@]}" || die "Nie udało się dodać MCP $client. Przywróć backup konfiguracji wskazany wyżej."
  profile_registration_status "$PROFILE_CANDIDATE" "$client" "$file" || die "MCP $client nie przeszedł walidacji po dodaniu."
  note "Dodano MCP $client: $MCP_NAME"
}

note "Vault: $VAULT"
note "Katalog domowy celu: $TARGET_HOME"
note "Agenci: $AGENTS"
[ "$APPLY" = true ] || note "Tryb bez zapisu. Dodaj --apply, aby wykonać plan."

if [ "$HAS_CODEX" = true ]; then
  CODEX_BIN="$(codex_binary)"
  [ -n "$CODEX_BIN" ] || die "Nie znaleziono Codexa. Ustaw BRAIN_MEMORY_CODEX_BIN albo zainstaluj Codex."
fi

# Validate both selected registrations before writing either one.
profile_namespace
if [ "$HAS_CODEX" = true ]; then check_mcp_conflict codex "$CODEX_DIR/config.toml"; fi
if [ "$HAS_CLAUDE" = true ]; then check_mcp_conflict claude "$TARGET_HOME/.claude.json"; fi

prepare_session_quality_runtime
if [ "$HAS_CODEX" = true ]; then install_client_mcp codex "$CODEX_BIN" "$CODEX_DIR/config.toml"; fi
if [ "$HAS_CLAUDE" = true ]; then install_client_mcp claude claude "$TARGET_HOME/.claude.json"; fi
write_profile

write_config

if [ "$HAS_CODEX" = true ]; then
  install_managed_script "$SETUP_DIR/templates/codex-session-start.sh" "$CODEX_HOOK_SCRIPT"
  merge_codex_hooks
  replace_pointer_block "$CODEX_POINTER" "Codexa"
fi

if [ "$HAS_CLAUDE" = true ]; then
  command -v claude >/dev/null 2>&1 || die "Nie znaleziono Claude Code."
  owned_script_or_absent "$CLAUDE_POST_SCRIPT"
  install_managed_script "$SETUP_DIR/templates/claude-session-post-write.sh" "$CLAUDE_POST_SCRIPT"
  install_managed_script "$SETUP_DIR/templates/claude-session-start.sh" "$CLAUDE_START_SCRIPT"
  merge_claude_settings
  replace_pointer_block "$CLAUDE_POINTER" "Claude Code"
fi

if [ "$APPLY" = true ]; then
  note "Setup zakończony. Uruchom ./doctor.sh --target-home $TARGET_HOME"
  # An explicit if, not `[ … ] && note`: a trailing short-circuit is the last
  # command of the script, so a fully successful claude-only apply exited 1.
  if [ "$CODEX_HOOKS_WRITTEN" = true ]; then
    note "W Codexie otwórz nową interaktywną sesję i ręcznie zatwierdź hook przez /hooks."
  fi
else
  note "Jeżeli plan jest poprawny, uruchom ponownie dokładnie to samo polecenie z --apply."
fi
