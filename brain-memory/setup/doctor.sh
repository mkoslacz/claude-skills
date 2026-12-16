#!/bin/bash
# Read-only health check for a portable brain-memory installation.
set -euo pipefail

SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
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
QUALITY_NOTE=""
RETRIEVE_QUERY=""
RETRIEVE_MAX_RESULTS=5
RETRIEVE_MAX_BYTES=12000
RUN_RETRIEVE=false
RUN_BENCHMARK=false
REFRESH_INDEX=false
INDEX_ARGS=()

usage() {
  cat <<'EOF'
Użycie:
  ./doctor.sh [--target-home PATH] [--network] [--session-quality [--since YYYY-MM-DD-HHMM | --note BASENAME]]
  ./doctor.sh [--target-home PATH] --retrieve QUERY [--max-results N] [--max-bytes N]
  ./doctor.sh [--target-home PATH] --refresh-index [--if-stale] [--dry-run]
  ./doctor.sh [--target-home PATH] --benchmark

Bez --network sprawdza wyłącznie lokalną instalację i raportuje stan MCP
oddzielnie jako skonfigurowany, pominięty lub network-unverified.

--session-quality jest odczytowym linterem nowych wpisów sesji. Nie zapisuje
vaultu ani nie uruchamia hooków. Numer kontraktu i moment cutoveru pochodzą z
AI/Sessions/__manifest.md vaultu, nie z tego skryptu. Wpisy sprzed cutoveru są
historyczne; błędy ich YAML pozostają ostrzeżeniami. --since zawęża okno walidacji do
max(cutover, --since); po tym momencie brak zadeklarowanego kontraktu jest błędem.
--note sprawdza wyłącznie wskazany istniejący wpis, także sprzed cutoveru.
Przy zapisie notatki użyj --note; historyczne błędy innych wpisów jej nie blokują.
Bez --network ten tryb sprawdza sam wpis, bez kontroli instalacji klientów i MCP.

--retrieve uruchamia ograniczony odczyt przez interpreter zapisany przez setup.
Jeśli parser później zniknie, zwraca jawnie częściowy, leksykalny fallback bez
oceny provenance ani supersession. --benchmark wymaga działającego parsera.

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
    --note) QUALITY_NOTE="${2:-}"; [ -n "$QUALITY_NOTE" ] || { echo "--note wymaga nazwy wpisu." >&2; exit 64; }; shift 2 ;;
    --retrieve) RUN_RETRIEVE=true; RETRIEVE_QUERY="${2:-}"; shift 2 ;;
    --max-results) RETRIEVE_MAX_RESULTS="${2:-}"; shift 2 ;;
    --max-bytes) RETRIEVE_MAX_BYTES="${2:-}"; shift 2 ;;
    --refresh-index) REFRESH_INDEX=true; shift ;;
    --if-stale|--dry-run) INDEX_ARGS+=("$1"); shift ;;
    --benchmark) RUN_BENCHMARK=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Nieznana opcja: $1" >&2; exit 64 ;;
  esac
done
case "$TARGET_HOME" in /*) ;; *) echo "--target-home musi być ścieżką absolutną." >&2; exit 64 ;; esac
[ -z "$QUALITY_SINCE" ] || [ "$CHECK_SESSION_QUALITY" = true ] || { echo "--since wymaga --session-quality." >&2; exit 64; }
[ -z "$QUALITY_NOTE" ] || [ "$CHECK_SESSION_QUALITY" = true ] || { echo "--note wymaga --session-quality." >&2; exit 64; }
[ -z "$QUALITY_NOTE" ] || [ -z "$QUALITY_SINCE" ] || { echo "Wybierz --note albo --since." >&2; exit 64; }
[ -z "$QUALITY_SINCE" ] || [[ "$QUALITY_SINCE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}$ ]] || { echo "--since musi mieć format YYYY-MM-DD-HHMM." >&2; exit 64; }
[[ "$RETRIEVE_MAX_RESULTS" =~ ^[1-9][0-9]*$ ]] || { echo "--max-results musi być dodatnią liczbą całkowitą." >&2; exit 64; }
[[ "$RETRIEVE_MAX_BYTES" =~ ^[1-9][0-9]*$ ]] || { echo "--max-bytes musi być dodatnią liczbą całkowitą." >&2; exit 64; }
[ "$RETRIEVE_MAX_RESULTS" -le 20 ] || { echo "--max-results musi być między 1 a 20." >&2; exit 64; }
[ "$RETRIEVE_MAX_BYTES" -ge 256 ] && [ "$RETRIEVE_MAX_BYTES" -le 65536 ] || { echo "--max-bytes musi być między 256 a 65536." >&2; exit 64; }
if { [ "$RUN_RETRIEVE" = true ] || [ "$RUN_BENCHMARK" = true ]; } && { [ "$CHECK_NETWORK" = true ] || [ "$CHECK_SESSION_QUALITY" = true ]; }; then
  echo "--retrieve/--benchmark nie łączą się z --network ani --session-quality." >&2
  exit 64
fi
[ "$RUN_RETRIEVE" = false ] || [ -n "$RETRIEVE_QUERY" ] || { echo "--retrieve wymaga niepustego QUERY." >&2; exit 64; }
[ "$RUN_RETRIEVE" = false ] || [ "$RUN_BENCHMARK" = false ] || { echo "Wybierz --retrieve albo --benchmark." >&2; exit 64; }

if [ "$REFRESH_INDEX" = true ]; then
  if [ "$CHECK_NETWORK" = true ] || [ "$CHECK_SESSION_QUALITY" = true ] || [ "$RUN_RETRIEVE" = true ] || [ "$RUN_BENCHMARK" = true ]; then
    echo "--refresh-index wymaga osobnego uruchomienia." >&2
    exit 64
  fi
elif [ "${#INDEX_ARGS[@]}" -gt 0 ]; then
  echo "--if-stale i --dry-run wymagają --refresh-index." >&2
  exit 64
fi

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
    if [ "$CHECK_SESSION_QUALITY" != true ] && [ "$RUN_RETRIEVE" != true ] && [ "$RUN_BENCHMARK" != true ] && [ "$REFRESH_INDEX" != true ]; then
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
  MCP_NAME="$(profile_server_name "$CONFIG")"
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

QUALITY_PYTHON="$(brain_memory_python "$CONFIG")"
TOOLKIT_ROOT="$(CDPATH= cd -- "$SETUP_DIR/../.." && pwd -P)"

lexical_retrieve() {
  local session_dir="$VAULT/AI/Sessions" file base refs_json
  local refs=()
  if [ ! -d "$session_dir" ]; then
    jq -n --arg vault "$VAULT" '{
      schema: "brain-memory-session-quality-v1",
      operation: "retrieve",
      status: "blocked",
      route: "lexical-fallback",
      reason: "sessions-unavailable",
      vault: $vault
    }'
    return 1
  fi
  while IFS= read -r -d '' file; do
    base="$(basename "$file")"
    [[ "$base" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}-.+\.md$ ]] || continue
    if grep -Fqi -- "$RETRIEVE_QUERY" "$file"; then
      refs+=("vault:AI/Sessions/$base")
      [ "${#refs[@]}" -ge "$RETRIEVE_MAX_RESULTS" ] && break
    fi
  done < <(find "$session_dir" -maxdepth 1 -type f -name '*.md' -print0)
  if [ -n "${refs[0]:-}" ]; then
    refs_json="$(jq -n --args '$ARGS.positional' "${refs[@]}")"
  else
    refs_json="[]"
  fi
  jq -n \
    --arg vault "$VAULT" \
    --arg query "$RETRIEVE_QUERY" \
    --argjson max_results "$RETRIEVE_MAX_RESULTS" \
    --argjson max_bytes "$RETRIEVE_MAX_BYTES" \
    --argjson refs "$refs_json" \
    '{
      ref: null,
      answer_status: "unresolved",
      freshness: {state: "unavailable"},
      supersession: {state: "unavailable"},
      provenance: {state: "unavailable"}
    } as $shape |
    (reduce $refs[] as $ref ({answers: [], bytes: 0, omitted: 0};
      ($shape + {ref: $ref}) as $item |
      ($item | tojson | utf8bytelength) as $size |
      if .bytes + $size <= $max_bytes then
        .answers += [$item] | .bytes += $size
      else .omitted += 1 end
    )) as $bounded |
    {
      schema: "brain-memory-session-quality-v1",
      operation: "retrieve",
      status: "partial",
      route: "lexical-fallback",
      reason: "configured-yaml-runtime-unavailable",
      vault: $vault,
      query: $query,
      limits: {
        max_results: $max_results,
        max_content_bytes: $max_bytes,
        returned_content_bytes: $bounded.bytes,
        content_scope: "sum of compact UTF-8 JSON answer objects, including metadata",
        omitted_by_content_budget: $bounded.omitted
      },
      active_answers: $bounded.answers,
      excluded_superseded: []
    }'
}

check_session_quality() {
  local interpreter root status
  interpreter="$QUALITY_PYTHON"
  root="$(CDPATH= cd -- "$SETUP_DIR/../.." && pwd -P)"
  if ! brain_memory_session_quality_ready "$interpreter"; then
    fail "sesje: skonfigurowany runtime PyYAML jest niedostępny; uruchom ponownie setup.sh --apply"
    # EX_UNAVAILABLE lets the post-write hook distinguish a missing runtime from a failed note.
    return 69
  fi
  local command=(
    "$interpreter" -I "$SESSION_QUALITY_PY" validate --vault "$VAULT" --format doctor
    --repo-root "plumbrule=$root"
    --repo-root "claude-skills=$root"
    --repo-root "github.com/mkoslacz/claude-skills=$root"
  )
  [ -z "$QUALITY_SINCE" ] || command+=(--since "$QUALITY_SINCE")
  [ -z "$QUALITY_NOTE" ] || command+=("--note=$QUALITY_NOTE")
  set +e
  "${command[@]}"
  status=$?
  set -e
  [ "$status" -eq 0 ] || ok=false
}

if [ "$REFRESH_INDEX" = true ]; then
  if ! brain_memory_session_quality_ready "$QUALITY_PYTHON"; then
    echo "FAIL indeks: brak skonfigurowanego runtime PyYAML" >&2
    exit 1
  fi
  exec "$QUALITY_PYTHON" -I "$SESSION_QUALITY_PY" refresh-index --vault "$VAULT" ${INDEX_ARGS[@]+"${INDEX_ARGS[@]}"}
fi

if [ "$RUN_RETRIEVE" = true ]; then
  if brain_memory_session_quality_ready "$QUALITY_PYTHON"; then
    exec "$QUALITY_PYTHON" -I "$SESSION_QUALITY_PY" retrieve \
      --vault "$VAULT" --query "$RETRIEVE_QUERY" \
      --max-results "$RETRIEVE_MAX_RESULTS" --max-bytes "$RETRIEVE_MAX_BYTES" \
      --repo-root "plumbrule=$TOOLKIT_ROOT" \
      --repo-root "claude-skills=$TOOLKIT_ROOT" \
      --repo-root "github.com/mkoslacz/claude-skills=$TOOLKIT_ROOT"
  fi
  lexical_retrieve
  exit $?
fi

if [ "$RUN_BENCHMARK" = true ]; then
  if ! brain_memory_session_quality_ready "$QUALITY_PYTHON"; then
    echo "Brak skonfigurowanego runtime PyYAML; benchmark nie ma leksykalnego odpowiednika." >&2
    exit 1
  fi
  exec "$QUALITY_PYTHON" -I "$SESSION_QUALITY_PY" benchmark
fi

if [ "$CHECK_SESSION_QUALITY" = true ] && [ -n "$QUALITY_NOTE" ] && [ "$CHECK_NETWORK" = false ]; then
  check_session_quality || exit "$?"
  if [ "$ok" = true ]; then exit 0; else exit 1; fi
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

CLAUDE_POST_SCRIPT="$TARGET_HOME/.claude/hooks/brain-memory-claude-session-post-write.sh"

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
  check_script "$CLAUDE_POST_SCRIPT" "skrypt PostToolUse Claude'a"
  if [ -f "$CLAUDE_SETTINGS" ] && session_hook_is_present "$CLAUDE_SETTINGS" "$CLAUDE_POST_SCRIPT" PostToolUse 'Write|Edit' >/dev/null 2>&1; then
    pass "handler PostToolUse Claude'a"
  else
    fail "handler PostToolUse Claude'a: brak lub niepoprawny"
  fi
fi


if [ "$CHECK_SESSION_QUALITY" = true ]; then
  check_session_quality || ok=false
fi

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
check_http_network() {
  if [ "$CHECK_NETWORK" != true ]; then
    warn "MCP transport HTTP: network-unverified (uruchom z --network)"
    return
  fi
  local output status=0
  output="$(run_bounded "$BRAIN_MEMORY_PROBE_TIMEOUT_SEC" /dev/stdout /dev/null \
    python3 "$PROFILE_PY" probe-http --config "$CONFIG" --timeout "$BRAIN_MEMORY_PROBE_TIMEOUT_SEC")" || status=$?
  if [ "$status" = 0 ] && jq -e '.status == "ok"' <<< "$output" >/dev/null; then
    pass "MCP HTTP: initialize i memory_status"
  elif [ "$status" = 124 ]; then
    warn "MCP HTTP: network-unverified (przekroczono limit czasu)"
  else
    warn "MCP HTTP: network-unverified (błąd transportu lub niepoprawna odpowiedź initialize/memory_status)"
  fi
}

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
if [ "$MCP_NAME" = brain-vault ]; then
  check_http_network
else
  check_network
  check_semantic_layers
fi

if [ "$ok" = true ]; then
  pass "lokalna konfiguracja jest spójna"
else
  exit 1
fi
