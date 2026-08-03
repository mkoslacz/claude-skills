#!/bin/bash
# Read-only health check for a portable brain-memory installation.
set -euo pipefail

TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
CHECK_NETWORK=false
CHECK_SESSION_QUALITY=false
QUALITY_SINCE=""
MCP_NAME="openclaw_memory"
MCP_HOST="macbook-bot-mateusz"
MCP_USER="botmateusz"
MCP_REMOTE_COMMAND="OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=executor /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"

usage() {
  cat <<'EOF'
Użycie: ./doctor.sh [--target-home PATH] [--network] [--session-quality [--since YYYY-MM-DD-HHMM]]

Bez --network sprawdza wyłącznie lokalną instalację i raportuje stan MCP
oddzielnie jako skonfigurowany, pominięty lub network-unverified.

--session-quality jest odczytowym linterem nowych wpisów sesji. Nie zapisuje
vaultu ani nie uruchamia hooków. Numer kontraktu i moment cutoveru pochodzą z
AI/Sessions/__manifest.md vaultu, nie z tego skryptu. Wpisy sprzed cutoveru są
historyczne i nigdy nie są walidowane. --since zawęża okno walidacji do
max(cutover, --since); po tym momencie brak zadeklarowanego kontraktu jest błędem.

Aby sprawdzić inny vault (np. fixture w testach), przygotuj osobny katalog domowy
z .config/brain-memory/config.json i wskaż go przez --target-home albo
BRAIN_MEMORY_TARGET_HOME. Nie modyfikuj w tym celu konfiguracji użytkownika.
EOF
}
while [ "$#" -gt 0 ]; do
  case "$1" in
    --target-home) TARGET_HOME="${2:-}"; shift 2 ;;
    --network) CHECK_NETWORK=true; shift ;;
    --session-quality) CHECK_SESSION_QUALITY=true; shift ;;
    --since) QUALITY_SINCE="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Nieznana opcja: $1" >&2; exit 64 ;;
  esac
done
case "$TARGET_HOME" in /*) ;; *) echo "--target-home musi być ścieżką absolutną." >&2; exit 64 ;; esac
[ -z "$QUALITY_SINCE" ] || [ "$CHECK_SESSION_QUALITY" = true ] || { echo "--since wymaga --session-quality." >&2; exit 64; }
[ -z "$QUALITY_SINCE" ] || [[ "$QUALITY_SINCE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}$ ]] || { echo "--since musi mieć format YYYY-MM-DD-HHMM." >&2; exit 64; }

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
  grep -Fqx '# brain-memory-managed: v2' "$file" && [ -x "$file" ] && pass "$label" || fail "$label: brak markera v2 lub prawa wykonania"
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

# Kontrakty sesji, które ten linter potrafi sprawdzić. Numer obowiązujący dla
# vaultu pochodzi z jego manifestu — tu jest tylko zakres zaimplementowany.
SUPPORTED_CONTRACTS="2 3"
# record_type, dla których manifest v3 wymaga sekcji stanu dostawy.
DELIVERY_SECTION_TYPES="implementation-guide implementation-report implementation verification release configuration"
BASE_REQUIRED_FIELDS=(
  '^type: ai-session$'
  '^date: [0-9]{4}-[0-9]{2}-[0-9]{2}$'
  '^occurred_at: [0-9]{4}-[0-9]{2}-[0-9]{2}T'
  '^recorded_at: [0-9]{4}-[0-9]{2}-[0-9]{2}T'
  '^tool: (claude|codex|chatgpt-work|openclaw)$'
  '^capture: (manual|imported)$'
  '^topic: .+'
  '^outcome: (done|partial|abandoned)$'
  '^retrieval: '
  '^artifacts: '
  '^source_refs: '
  '^canonical_files: '
  '^decision_ids: '
)
CONTRACT3_REQUIRED_FIELDS=(
  '^record_type: (implementation-guide|implementation-report|implementation|verification|release|decision|audit|investigation|configuration)$'
  '^delivery_state: (planned|implemented|partial|verified|merged|deployed|blocked|superseded|not-applicable)$'
  '^semantic_summary: .+'
  '^provenance_refs: '
)

# Odczytuje pojedyncze pole wyłącznie z bloku frontmattera, bez komentarza.
frontmatter_value() {
  awk -v key="$2" '
    NR == 1 { if ($0 != "---") exit; next }
    /^---$/ { exit }
    index($0, key ":") == 1 {
      value = substr($0, length(key) + 2)
      sub(/^[[:space:]]+/, "", value)
      sub(/[[:space:]]*#.*$/, "", value)
      sub(/[[:space:]]+$/, "", value)
      print value
      exit
    }
  ' "$1"
}

has_section() {
  grep -Fqx "$2" "$1"
}

allowed_delivery_states() {
  case "$1" in
    implementation-guide) printf 'planned blocked superseded' ;;
    implementation-report | implementation) printf 'implemented partial blocked superseded' ;;
    verification) printf 'verified partial blocked superseded' ;;
    release) printf 'merged deployed partial blocked superseded' ;;
    configuration) printf 'planned implemented verified blocked superseded' ;;
    decision | audit | investigation) printf 'not-applicable superseded' ;;
  esac
}

validate_session() {
  local note="$1" base="$2" contract="$3"
  local pattern routing_rows record_type delivery_state artifacts allowed
  for pattern in "${BASE_REQUIRED_FIELDS[@]}"; do
    grep -Eq "$pattern" "$note" || fail "sesja $base: brak lub niepoprawne pole $pattern"
  done

  has_section "$note" '## Cel' || fail "sesja $base: brak ## Cel"
  has_section "$note" '## Co ustalono' || fail "sesja $base: brak ## Co ustalono"
  has_section "$note" '## Routing pamięci' || fail "sesja $base: brak ## Routing pamięci"
  routing_rows="$(awk '
    /^## Routing pamięci$/ { inside = 1; next }
    /^## / { if (inside) exit }
    inside && /^\|/ { count++ }
    END { print count + 0 }
  ' "$note")"
  [ "$routing_rows" -ge 3 ] || fail "sesja $base: ## Routing pamięci nie ma tabeli i co najmniej jednego wpisu"

  if [ "$(frontmatter_value "$note" 'decision_ids')" != "[]" ]; then
    has_section "$note" '## Decyzje' || fail "sesja $base: decision_ids wymaga ## Decyzje"
  fi

  if [ "$contract" -ge 3 ]; then
    for pattern in "${CONTRACT3_REQUIRED_FIELDS[@]}"; do
      grep -Eq "$pattern" "$note" || fail "sesja $base: brak lub niepoprawne pole $pattern"
    done
    record_type="$(frontmatter_value "$note" 'record_type')"
    delivery_state="$(frontmatter_value "$note" 'delivery_state')"
    allowed="$(allowed_delivery_states "$record_type")"
    if [ -n "$allowed" ] && [ -n "$delivery_state" ]; then
      case " $allowed " in
        *" $delivery_state "*) ;;
        *) fail "sesja $base: niedozwolona para record_type: $record_type / delivery_state: $delivery_state" ;;
      esac
    fi
    if [ -n "$record_type" ]; then
      case " $DELIVERY_SECTION_TYPES " in
        *" $record_type "*)
          has_section "$note" '## Stan wykonania i provenance' ||
            fail "sesja $base: record_type: $record_type wymaga ## Stan wykonania i provenance"
          ;;
      esac
    fi
    artifacts="$(frontmatter_value "$note" 'artifacts')"
    if [ -n "$artifacts" ] && [ "$artifacts" != "[]" ]; then
      has_section "$note" '## Co powstało' ||
        fail "sesja $base: niepuste artifacts wymaga ## Co powstało"
    fi
  fi

  if grep -Eqi 'preferencj|korekt' "$note" && ! grep -Fq 'AI/Working-Agreement' "$note"; then
    warn "sesja $base: wygląda na preferencję/korektę bez śladu routingu do AI/Working-Agreement"
  fi
}

check_session_quality() {
  local session_dir="$VAULT/AI/Sessions" manifest note base stamp
  local contract cutover window
  local total=0 current=0 historical=0 legacy=0
  [ -d "$session_dir" ] || { fail "sesje: brak katalogu $session_dir"; return; }
  manifest="$session_dir/__manifest.md"
  [ -f "$manifest" ] || { fail "sesje: brak $manifest"; return; }

  contract="$(frontmatter_value "$manifest" 'session_contract')"
  cutover="$(frontmatter_value "$manifest" 'session_contract_cutover')"
  if [ -z "$contract" ]; then
    warn "sesje: manifest nie deklaruje session_contract; pomijam walidację treści"
    return
  fi
  case " $SUPPORTED_CONTRACTS " in
    *" $contract "*) pass "sesje: manifest deklaruje session_contract: $contract" ;;
    *)
      warn "sesje: manifest deklaruje session_contract: $contract, którego ten linter nie zna; pomijam walidację"
      return
      ;;
  esac
  if [ -n "$cutover" ] && ! [[ "$cutover" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}$ ]]; then
    warn "sesje: niepoprawny session_contract_cutover: $cutover; traktuję jak brak"
    cutover=""
  fi

  # Kontrakt wiąże tylko wpisy od cutoveru; --since może to okno zawęzić.
  window="$cutover"
  if [ -n "$QUALITY_SINCE" ] && { [ -z "$window" ] || [[ "$QUALITY_SINCE" > "$window" ]]; }; then
    window="$QUALITY_SINCE"
  fi
  if [ -n "$window" ]; then
    pass "sesje: okno walidacji kontraktu $contract od $window"
  else
    warn "sesje: manifest nie deklaruje cutoveru; walidowane są tylko wpisy same deklarujące kontrakt $contract"
  fi

  while IFS= read -r note; do
    [ -n "$note" ] || continue
    base="$(basename "$note")"
    stamp="${base:0:15}"
    total=$((total + 1))
    if [ -n "$window" ] && [[ "$stamp" < "$window" ]]; then
      historical=$((historical + 1))
      continue
    fi
    if [ "$(frontmatter_value "$note" 'session_contract')" = "$contract" ]; then
      current=$((current + 1))
      validate_session "$note" "$base" "$contract"
    elif [ -n "$window" ]; then
      fail "sesja $base: po $window oczekiwany jest session_contract: $contract"
    else
      legacy=$((legacy + 1))
    fi
  done < <(find "$session_dir" -maxdepth 1 -type f -name '????-??-??-????-*.md' -print)

  [ "$historical" -eq 0 ] || warn "sesje: $historical wpisów sprzed $window jest historycznych (append-only, nie walidowane)"
  [ "$legacy" -eq 0 ] || warn "sesje: $legacy wpisów poza kontraktem $contract (pozostawione append-only)"
  pass "sesje: sprawdzono $total wpisów; kontrakt $contract: $current"
}

[ "$CHECK_SESSION_QUALITY" = true ] && check_session_quality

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
