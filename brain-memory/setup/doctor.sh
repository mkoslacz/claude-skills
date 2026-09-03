#!/bin/bash
# Read-only health check for a portable brain-memory installation.
set -euo pipefail

SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
[ -r "$SETUP_DIR/lib.sh" ] || {
  echo "Błąd: brak $SETUP_DIR/lib.sh. Katalog brain-memory/setup musi pozostać kompletny." >&2
  exit 1
}
# shellcheck source=lib.sh
. "$SETUP_DIR/lib.sh"

TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
CHECK_NETWORK=false
CHECK_SESSION_QUALITY=false
QUALITY_SINCE=""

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
z .config/plumbrule/config.json i wskaż go przez --target-home albo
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

CONFIG_BASE="$(config_base_for_home "$TARGET_HOME")"
CONFIG="$CONFIG_BASE/plumbrule/config.json"
LEGACY_CONFIG="$CONFIG_BASE/brain-memory/config.json"
PROFILE_CONFIG=false
# Klucz jest obecność namespace'u brain_memory, nie istnienie pliku. $CONFIG jest
# współdzielony (np. session-learnings trzyma tam skills_root), więc na hoście,
# który nigdy nie przeszedł migracji brain-memory, plik i tak istnieje. Test na
# istnienie pomijał wtedy fallback i wysyłał plik bez namespace'u do
# profile.py resolve, które słusznie odmawiało — i doctor kończył się, zanim
# wypisał cokolwiek. setup.sh:141 od zawsze robi to poprawnie (jq -e
# '.brain_memory != null'); to jest ten sam test.
if [ -f "$CONFIG" ] && jq -e . "$CONFIG" >/dev/null 2>&1; then
  if jq -e '.brain_memory != null' "$CONFIG" >/dev/null 2>&1; then
    SHARED_STATE=namespaced
  else
    SHARED_STATE=namespaceless
  fi
elif [ -f "$CONFIG" ]; then
  SHARED_STATE=unreadable
else
  SHARED_STATE=absent
fi

if [ "$SHARED_STATE" != namespaced ]; then
  if [ -f "$LEGACY_CONFIG" ]; then
    if [ "$CHECK_SESSION_QUALITY" != true ]; then
      fail "brak namespaced brain_memory w $CONFIG — uruchom setup.sh z jawnym --profile (legacy config nie wybiera transportu)"
    fi
    CONFIG="$LEGACY_CONFIG"
  else
    # Trzy rozróżnialne stany. Jeden komunikat „brak $CONFIG” twierdziłby, że
    # pliku nie ma, także wtedy, gdy on jest — a to jest teraz osiągalne.
    case "$SHARED_STATE" in
      absent)
        fail "brak pliku konfiguracji: nie ma ani $CONFIG, ani $LEGACY_CONFIG (wymagana namespaced konfiguracja brain_memory)"
        ;;
      namespaceless)
        fail "plik $CONFIG istnieje, ale nie ma w nim namespace'u brain_memory, a $LEGACY_CONFIG nie istnieje — migracja jest niepełna, uruchom setup.sh z jawnym --profile"
        ;;
      *)
        fail "plik $CONFIG istnieje, ale jest nieczytelny albo nie jest poprawnym JSON-em — napraw go, to nie jest stan sprzed migracji"
        ;;
    esac
    exit 1
  fi
fi

if [ "$CONFIG" = "$CONFIG_BASE/plumbrule/config.json" ]; then
  python3 "$SETUP_DIR/profile.py" resolve --config "$CONFIG" >/dev/null || {
    fail "niepoprawny profil w $CONFIG"
    exit 1
  }
  PROFILE_CONFIG=true
  VAULT="$(jq -r '.brain_memory.vault_root' "$CONFIG")"
else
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
fi

MCP_CONFIGURED="$(jq -r 'if .mcp_configured == true then "true" elif .mcp_configured == false then "false" elif .brain_memory != null then "true" else "unknown" end' "$CONFIG")"
has_agent() {
  jq -e --arg agent "$1" '((.installed_agents // []) | index($agent)) != null' "$CONFIG" >/dev/null
}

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
  # Nie zaszywaj numeru wersji markera. Zaszyte `v2` zgłaszało FAIL na hooku v3,
  # czyli na pliku **nowszym** niż to, co repo wtedy emitowało — a to jest stan
  # poprawny, nie usterka. Ta sama zasada, co przy wersji kontraktu sesji:
  # odczytaj ją, nie zgaduj. Wzorzec pochodzi z jednego miejsca — lib.sh — nie
  # jest tu duplikowany.
  local file="$1" label="$2"
  [ -f "$file" ] || { fail "$label: brak $file"; return; }
  if ! grep -Eq "$BRAIN_MEMORY_MARKER_PATTERN" "$file"; then
    fail "$label: brak markera brain-memory"
    return
  fi
  [ -x "$file" ] || { fail "$label: brak prawa wykonania"; return; }
  pass "$label"
}

CODEX_SCRIPT="$TARGET_HOME/.codex/hooks/brain-memory-codex-session-start.sh"
CLAUDE_SCRIPT="$TARGET_HOME/.claude/hooks/brain-memory-claude-session-start.sh"

if has_agent codex; then
  check_marker "$TARGET_HOME/.codex/AGENTS.md" "Codex"
  check_script "$CODEX_SCRIPT" "skrypt hooka Codexa"
  CODEX_HOOKS="$TARGET_HOME/.codex/hooks.json"
  if [ -f "$CODEX_HOOKS" ] && session_hook_is_present "$CODEX_HOOKS" "$CODEX_SCRIPT" >/dev/null 2>&1; then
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
  if [ -f "$CLAUDE_SETTINGS" ] && session_hook_is_present "$CLAUDE_SETTINGS" "$CLAUDE_SCRIPT" >/dev/null 2>&1; then
    pass "hook startu Claude'a"
  else
    fail "hook startu Claude'a: brak lub niepoprawny"
  fi
fi

# Session contracts this linter can check. The binding version for the vault
# comes from its manifest — this is only the implemented range.
SUPPORTED_CONTRACTS="2 3"
# record_type values for which manifest v3 requires a delivery state section.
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

# Extracts the frontmatter block (between --- and ---) from a file.
frontmatter_block() {
  awk '
    NR == 1 { if ($0 != "---") exit; next }
    /^---$/ { exit }
    { print }
  ' "$1"
}

# Reads a single field from the frontmatter block only, without comment parsing.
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

# Reads a single field's value out of an ALREADY-CAPTURED frontmatter block
# (as produced by frontmatter_block) instead of re-reading the note from
# disk. Mirrors frontmatter_value's exact matching and trimming rules
# (first line starting with "key:", strip leading whitespace, strip a
# trailing comment and the whitespace before it, strip trailing whitespace)
# so the two never drift apart despite reading from different sources.
block_field_value() {
  local block="$1" key="$2" line value
  while IFS= read -r line; do
    case "$line" in
      "$key":*)
        value="${line#*:}"
        value="${value#"${value%%[![:space:]]*}"}"
        value="${value%%#*}"
        value="${value%"${value##*[![:space:]]}"}"
        printf '%s\n' "$value"
        return 0
        ;;
    esac
  done <<< "$block"
}

receipt_profile_budget() {
  case "$1" in
    thin) printf '2500' ;;
    durable) printf '12000' ;;
  esac
}

# A backlog dump is four or more consecutive table rows whose first cell is a
# bare lifecycle finding ref and nothing else. Three refs is exactly what a thin
# receipt is allowed to carry, so the fourth row is the signal. Interval
# quantifiers are avoided on purpose: not every awk on the supported hosts
# implements them, and a silently non-matching regular expression here would
# turn this warning off without saying so.
has_backlog_dump() {
  awk '
    {
      if ($0 ~ /^\|/) {
        cell = $0
        sub(/^\|[[:space:]]*/, "", cell)
        sub(/[[:space:]]*\|.*$/, "", cell)
        gsub(/`/, "", cell)
        if (cell ~ /^([A-Za-z0-9_.\/-]+#)?[A-Z][A-Z]+-[0-9]+$/) {
          run++
          if (run >= 4) found = 1
          next
        }
      }
      run = 0
    }
    END { exit(found ? 0 : 1) }
  ' "$1"
}

validate_session() {
  local note="$1" base="$2" contract="$3"
  local pattern routing_rows record_type delivery_state artifacts allowed
  local profile budget size
  local block
  block="$(frontmatter_block "$note")"

  for pattern in "${BASE_REQUIRED_FIELDS[@]}"; do
    grep -Eq "$pattern" <<< "$block" || fail "sesja $base: brak lub niepoprawne pole $pattern"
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

  if [ "$(block_field_value "$block" 'decision_ids')" != "[]" ]; then
    has_section "$note" '## Decyzje' || fail "sesja $base: decision_ids wymaga ## Decyzje"
  fi

  if [ "$contract" -ge 3 ]; then
    for pattern in "${CONTRACT3_REQUIRED_FIELDS[@]}"; do
      grep -Eq "$pattern" <<< "$block" || fail "sesja $base: brak lub niepoprawne pole $pattern"
    done
    record_type="$(block_field_value "$block" 'record_type')"
    delivery_state="$(block_field_value "$block" 'delivery_state')"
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
    artifacts="$(block_field_value "$block" 'artifacts')"
    if [ -n "$artifacts" ] && [ "$artifacts" != "[]" ]; then
      has_section "$note" '## Co powstało' ||
        fail "sesja $base: niepuste artifacts wymaga ## Co powstało"
    fi
  fi

  # Proportionality, not structure: both of these WARN and never fail, so a
  # disproportionate receipt is reported without a vault ever being rejected for
  # it. The profile is a discipline over sections and size; it adds no value to
  # the manifest-owned record_type / delivery_state vocabulary.
  profile="$(block_field_value "$block" 'receipt_profile')"
  if [ -n "$profile" ]; then
    budget="$(receipt_profile_budget "$profile")"
    if [ -z "$budget" ]; then
      warn "sesja $base: nieznany receipt_profile: $profile; pomijam budżet"
    else
      size="$(wc -c < "$note" | tr -d '[:space:]')"
      if [ "$size" -gt "$budget" ]; then
        warn "sesja $base: profil $profile ma budżet $budget B, a wpis ma $size B"
      fi
    fi
  fi
  if has_backlog_dump "$note"; then
    warn "sesja $base: zrzut backlogu — zacytuj raport i identyfikatory zamiast kopiować tabelę findingów"
  fi

  if grep -Eqi 'preferencj|korekt' "$note" && ! grep -Fq 'AI/Working-Agreement' "$note"; then
    warn "sesja $base: wygląda na preferencję/korektę bez śladu routingu do AI/Working-Agreement"
  fi
}

check_session_quality() {
  local session_dir="$VAULT/AI/Sessions" manifest note base stamp
  local contract cutover window skipped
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

  # Contract binds only entries from cutover; --since can narrow this window.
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
  # __manifest.md never matches the session-note glob and is not a session —
  # excluding it by name is what keeps this warning silent on every healthy
  # vault instead of firing on the manifest alone.
  skipped="$(find "$session_dir" -maxdepth 1 -type f -name '*.md' ! -name '????-??-??-????-*.md' ! -name '__manifest.md' -print | wc -l | tr -d '[:space:]')"
  [ "$skipped" -eq 0 ] || warn "sesje: pominięto $skipped plik(ów) *.md niepasujących do wzorca nazwy sesji (bez __manifest.md)"
  pass "sesje: sprawdzono $total wpisów; kontrakt $contract: $current"
}

[ "$CHECK_SESSION_QUALITY" = true ] && check_session_quality

check_codex_mcp() {
  if [ "$PROFILE_CONFIG" = true ] && codex_mcp_config_is_expected "$CONFIG" "$TARGET_HOME/.codex/config.toml"; then
    pass "MCP Codexa: konfiguracja"
    return 0
  fi
  fail "MCP Codexa: brak albo inna konfiguracja $MCP_NAME"
  return 1
}

check_claude_mcp() {
  local file="$TARGET_HOME/.claude.json"
  if [ ! -f "$file" ]; then
    fail "MCP Claude'a: brak $file"
    return 1
  fi
  if [ "$PROFILE_CONFIG" = true ] && claude_mcp_config_is_expected "$CONFIG" "$file"; then
    pass "MCP Claude'a: konfiguracja"
    return 0
  fi
  fail "MCP Claude'a: brak albo inna konfiguracja $MCP_NAME"
  return 1
}

# Registration is the first of the five layers and owns one verdict line of its
# own. The per-client lines above are its detail: on a host with no client
# installed they print nothing at all, and the layer would otherwise have no
# verdict an operator could read.
check_registration() {
  local registered=true clients=false
  case "$MCP_CONFIGURED" in
    true) ;;
    false)
      warn "MCP rejestracja: celowo pominięta podczas bootstrapu (--skip-mcp)"
      return
      ;;
    *)
      warn "MCP rejestracja: konfiguracja nieznana (stary config — uruchom setup ponownie)"
      return
      ;;
  esac
  if has_agent codex; then
    clients=true
    check_codex_mcp || registered=false
  fi
  if has_agent claude; then
    clients=true
    check_claude_mcp || registered=false
  fi
  if [ "$clients" != true ]; then
    warn "MCP rejestracja: konfiguracja zadeklarowana, ale żaden klient nie jest zainstalowany"
  elif [ "$registered" = true ]; then
    pass "MCP rejestracja: klienci mają konfigurację $MCP_NAME"
  else
    warn "MCP rejestracja: co najmniej jeden klient nie ma konfiguracji $MCP_NAME"
  fi
}
check_registration

check_network() {
  if [ "$MCP_CONFIGURED" != true ]; then
    warn "MCP transport: network-unverified (brak zadeklarowanej konfiguracji MCP)"
    return
  fi
  if [ "$PROFILE_CONFIG" = true ] && [ "$(jq -r '.brain_memory.profile' "$CONFIG")" = local_stdio ]; then
    warn "MCP transport: local stdio (sieć/SSH nie są używane)"
    return
  fi
  local host="$MCP_HOST" user="$MCP_USER"
  if [ "$PROFILE_CONFIG" = true ]; then
    host="$(jq -r '.brain_memory.remote_ssh.host' "$CONFIG")"
    user="$(jq -r '.brain_memory.remote_ssh.user' "$CONFIG")"
  fi
  if ! command -v ssh-keygen >/dev/null 2>&1 || ! ssh-keygen -F "$host" >/dev/null 2>&1; then
    warn "MCP: host-key-unverified — najpierw porównaj odcisk klucza hosta poza tym skryptem i dodaj zaufany wpis dla $host"
    return
  fi
  if [ "$CHECK_NETWORK" = true ]; then
    if ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 "$user@$host" true >/dev/null 2>&1; then
      pass "MCP transport: Tailscale/SSH do OpenClaw"
    else
      warn "MCP transport: network-unverified (DNS, Tailscale, SSH lub bot nie odpowiada)"
    fi
  else
    warn "MCP transport: network-unverified (uruchom z --network po weryfikacji VPN/Tailscale i klucza hosta)"
  fi
}
check_network

# --- semantic layers ---------------------------------------------------------
# Registration answers whether a client is configured and transport whether the
# host is reachable. Neither says whether the server answers, whether it indexes
# the corpus this machine declares, or whether a query returns — so "registered
# but the index is empty" was indistinguishable from "host unreachable". Each
# layer below prints its own verdict, and a failure in one never suppresses the
# lines after it.
#
# Every layer warns and never fails: local lexical retrieval is the default, so
# an unavailable or slow semantic server must never block session startup.
INIT_REQUEST='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"brain-memory-doctor","version":"1"}}}'
STATUS_REQUEST='{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"memory_status","arguments":{}}}'
QUERY_REQUEST='{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_memory","arguments":{"query":"brain-memory doctor health check","limit":1}}}'
PROBE_OBJECT=""

# The identity this machine declares, read from its own configuration. The
# remote profile carries the agent inside its command line and declares no
# corpora, so its corpus check is the agent alone.
declared_agent() {
  jq -r 'if .brain_memory.profile == "local_stdio"
         then (.brain_memory.local_stdio.env.OPENCLAW_MCP_CANONICAL_AGENT // "")
         else ((.brain_memory.remote_ssh.command // "")
               | [scan("OPENCLAW_MCP_DEFAULT_AGENT=([^ ]+)")]
               | if length > 0 then .[0][0] else "" end) end' "$CONFIG" 2>/dev/null || printf ''
}

declared_corpora() {
  jq -r '.brain_memory.local_stdio.env.OPENCLAW_MCP_ARTIFACT_CORPORA // ""' "$CONFIG" 2>/dev/null || printf ''
}

# $1 response file, $2 request id. Prints the first object carrying that id.
# 1 = no such response, 2 = the server's output is not parseable JSON.
probe_object() {
  local out
  out="$(jq -c --argjson id "$2" 'select(.id == $id)' "$1" 2>/dev/null)" || return 2
  [ -n "$out" ] || return 1
  printf '%s\n' "$out" | head -n 1
}

# Runs one bounded layer probe and classifies everything that is not a
# server-level result. $1 label, $2 dir, $3 name, $4 id, rest: request lines
# appended after initialize. On 0, PROBE_OBJECT holds the server's response.
probe_layer() {
  local label="$1" dir="$2" name="$3" id="$4"
  shift 4
  local infile="$dir/$name.in" outfile="$dir/$name.out" rc=0 status=0
  {
    printf '%s\n' "$INIT_REQUEST"
    [ "$#" -eq 0 ] || printf '%s\n' "$@"
  } >"$infile"
  mcp_probe_run "$CONFIG" "$BRAIN_MEMORY_PROBE_TIMEOUT_SEC" "$infile" "$outfile" || rc=$?
  if [ "$rc" -eq 124 ]; then
    warn "$label: brak odpowiedzi w ciągu ${BRAIN_MEMORY_PROBE_TIMEOUT_SEC}s (limit diagnostyki, nie limit klienta)"
    return 1
  fi
  if [ "$rc" -eq 125 ]; then
    warn "$label: nie można wyrenderować endpointu profilu"
    return 1
  fi
  PROBE_OBJECT="$(probe_object "$outfile" "$id")" || status=$?
  if [ "$status" -eq 2 ]; then
    warn "$label: odpowiedź serwera nie jest poprawnym JSON-em (błąd parsowania)"
    return 1
  fi
  if [ "$status" -ne 0 ]; then
    warn "$label: serwer nie odpowiedział (transport zakończył się kodem $rc)"
    return 1
  fi
  if ! printf '%s' "$PROBE_OBJECT" | jq -e 'has("result")' >/dev/null 2>&1; then
    warn "$label: serwer odpowiedział błędem zamiast wyniku"
    return 1
  fi
  return 0
}

check_mcp_readiness() {
  if probe_layer "MCP gotowość" "$1" readiness 1; then
    pass "MCP gotowość: serwer odpowiedział na initialize"
  fi
}

check_mcp_corpus() {
  local agent corpora item missing="" old_ifs
  agent="$(declared_agent)"
  corpora="$(declared_corpora)"
  # The layer has already printed its own verdict; 0 keeps the two lines after
  # it reachable instead of ending the run on this one's failure.
  probe_layer "MCP korpus" "$1" corpus 2 "$STATUS_REQUEST" || return 0
  # A containment check over the server's own answer, not a parse of a response
  # shape this repository does not own: the declared agent and every declared
  # corpus must appear in what the server reports about itself.
  if [ -n "$agent" ] && ! printf '%s' "$PROBE_OBJECT" | grep -Fq "$agent"; then
    missing="agent $agent"
  fi
  old_ifs="$IFS"
  IFS=,
  for item in $corpora; do
    [ -n "$item" ] || continue
    printf '%s' "$PROBE_OBJECT" | grep -Fq "$item" || missing="$missing korpus $item"
  done
  IFS="$old_ifs"
  if [ -n "$missing" ]; then
    warn "MCP korpus: serwer nie zgłasza zadeklarowanej tożsamości ($missing)"
  else
    pass "MCP korpus: serwer zgłasza agenta ${agent:-nieokreślonego} i korpusy ${corpora:-brak}"
  fi
}

check_mcp_query() {
  if probe_layer "MCP zapytanie" "$1" query 3 "$QUERY_REQUEST"; then
    pass "MCP zapytanie: próbne wyszukanie wróciło"
  fi
}

check_semantic_layers() {
  local reason="" dir
  if [ "$MCP_CONFIGURED" != true ]; then
    reason="brak zadeklarowanej konfiguracji MCP"
  elif [ "$PROFILE_CONFIG" != true ]; then
    reason="konfiguracja legacy nie wybiera profilu"
  elif [ "$(jq -r '.brain_memory.profile' "$CONFIG")" != local_stdio ] && [ "$CHECK_NETWORK" != true ]; then
    reason="profil zdalny wymaga --network"
  fi
  if [ -n "$reason" ]; then
    warn "MCP gotowość: pominięta ($reason)"
    warn "MCP korpus: pominięty ($reason)"
    warn "MCP zapytanie: pominięte ($reason)"
    return
  fi
  dir="$(mktemp -d)"
  check_mcp_readiness "$dir"
  check_mcp_corpus "$dir"
  check_mcp_query "$dir"
  rm -rf "$dir"
}
check_semantic_layers

if [ "$ok" = true ]; then
  pass "lokalna konfiguracja jest spójna"
else
  exit 1
fi
