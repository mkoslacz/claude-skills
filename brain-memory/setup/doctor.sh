#!/bin/bash
# Read-only health check for a portable brain-memory installation.
set -euo pipefail

TARGET_HOME="${BRAIN_MEMORY_TARGET_HOME:-$HOME}"
CHECK_NETWORK=false
CHECK_SESSION_QUALITY=false
CHECK_SESSION_QUALITY_ONLY=false
CHECK_CONTINUATION_QUALITY=false
CHECK_CONTINUATION_QUALITY_ONLY=false
CHECK_RETRIEVAL_QUALITY=false
QUALITY_SINCE=""
RETRIEVAL_FIXTURE=""
MCP_NAME="openclaw_memory"
MCP_HOST="macbook-bot-mateusz"
MCP_USER="botmateusz"
MCP_REMOTE_COMMAND="OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw OPENCLAW_MCP_DEFAULT_AGENT=main OPENCLAW_MCP_CANONICAL_AGENT=main OPENCLAW_MCP_ARTIFACT_CORPORA=impl-guides,audits OPENCLAW_MCP_TIMEOUT_SEC=150 /usr/local/bin/python3 /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py"
MCP_CODEX_TOOL_TIMEOUT_SEC="180"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
CONTINUATION_VALIDATOR="$SCRIPT_DIR/../tools/record-terminal-continuation.py"

usage() {
  cat <<'EOF'
Użycie: ./doctor.sh [--target-home PATH] [--network] [--session-quality [--since YYYY-MM-DD-HHMM]]
                   [--session-quality-only [--since YYYY-MM-DD-HHMM]]
                   [--continuation-quality]
                   [--continuation-quality-only]
                   [--retrieval-quality --fixture /absolutna/sciezka.json]

Bez --network sprawdza wyłącznie lokalną instalację i raportuje stan MCP
oddzielnie jako skonfigurowany, pominięty lub network-unverified.

--session-quality jest odczytowym linterem wpisów zgodnych z kontraktem
zadeklarowanym w manifeście. Nie zapisuje vaultu ani nie uruchamia hooków.
Z --since waliduje wyłącznie wpisy od tej chwili; historyczne kontrakty są legacy.
--session-quality-only pomija diagnostykę hooków i MCP.
--continuation-quality sprawdza wyłącznie append-only AI/Continuations/.
--continuation-quality-only pomija hooki, MCP i AI/Sessions/; brak katalogu
kontynuacji jest poprawny, dopóki żaden writer nie utworzył jeszcze rekordu.
--retrieval-quality uruchamia rzeczywisty test Codex-config → SSH → MCP → indeks
z prywatnego fixture; raportuje `INCONCLUSIVE` bez automatycznego reindeksu.
EOF
}
while [ "$#" -gt 0 ]; do
  case "$1" in
    --target-home) TARGET_HOME="${2:-}"; shift 2 ;;
    --network) CHECK_NETWORK=true; shift ;;
    --session-quality) CHECK_SESSION_QUALITY=true; shift ;;
    --session-quality-only) CHECK_SESSION_QUALITY=true; CHECK_SESSION_QUALITY_ONLY=true; shift ;;
    --continuation-quality) CHECK_CONTINUATION_QUALITY=true; shift ;;
    --continuation-quality-only) CHECK_CONTINUATION_QUALITY=true; CHECK_CONTINUATION_QUALITY_ONLY=true; shift ;;
    --since) QUALITY_SINCE="${2:-}"; shift 2 ;;
    --retrieval-quality) CHECK_RETRIEVAL_QUALITY=true; shift ;;
    --fixture) RETRIEVAL_FIXTURE="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Nieznana opcja: $1" >&2; exit 64 ;;
  esac
done
case "$TARGET_HOME" in /*) ;; *) echo "--target-home musi być ścieżką absolutną." >&2; exit 64 ;; esac
[ -z "$QUALITY_SINCE" ] || [ "$CHECK_SESSION_QUALITY" = true ] || { echo "--since wymaga --session-quality." >&2; exit 64; }
[ -z "$QUALITY_SINCE" ] || [[ "$QUALITY_SINCE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}$ ]] || { echo "--since musi mieć format YYYY-MM-DD-HHMM." >&2; exit 64; }
[ "$CHECK_SESSION_QUALITY_ONLY" = false ] || [ "$CHECK_RETRIEVAL_QUALITY" = false ] || { echo "--session-quality-only nie łączy się z --retrieval-quality." >&2; exit 64; }
[ "$CHECK_CONTINUATION_QUALITY_ONLY" = false ] || [ "$CHECK_RETRIEVAL_QUALITY" = false ] || { echo "--continuation-quality-only nie łączy się z --retrieval-quality." >&2; exit 64; }
[ "$CHECK_CONTINUATION_QUALITY_ONLY" = false ] || [ "$CHECK_NETWORK" = false ] || { echo "--continuation-quality-only nie łączy się z --network." >&2; exit 64; }
[ "$CHECK_SESSION_QUALITY_ONLY" = false ] || [ "$CHECK_CONTINUATION_QUALITY" = false ] || { echo "--session-quality-only nie łączy się z kontrolą kontynuacji." >&2; exit 64; }
[ "$CHECK_CONTINUATION_QUALITY_ONLY" = false ] || [ "$CHECK_SESSION_QUALITY" = false ] || { echo "--continuation-quality-only nie łączy się z kontrolą sesji." >&2; exit 64; }
[ "$CHECK_RETRIEVAL_QUALITY" = false ] || [ -n "$RETRIEVAL_FIXTURE" ] || { echo "--retrieval-quality wymaga --fixture." >&2; exit 64; }
[ -z "$RETRIEVAL_FIXTURE" ] || case "$RETRIEVAL_FIXTURE" in /*) ;; *) echo "--fixture musi być ścieżką absolutną." >&2; exit 64 ;; esac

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
if [ "$CHECK_CONTINUATION_QUALITY_ONLY" = false ]; then
  [ -f "$VAULT/AI/Sessions/__manifest.md" ] && pass "szablon sesji" || fail "brak AI/Sessions/__manifest.md"
fi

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
  grep -Fqx '# brain-memory-managed: v3' "$file" && [ -x "$file" ] && pass "$label" || fail "$label: brak markera v3 lub prawa wykonania"
}

CODEX_SCRIPT="$TARGET_HOME/.codex/hooks/brain-memory-codex-session-start.sh"
CLAUDE_SCRIPT="$TARGET_HOME/.claude/hooks/brain-memory-claude-session-start.sh"

if [ "$CHECK_SESSION_QUALITY_ONLY" = false ] && [ "$CHECK_CONTINUATION_QUALITY_ONLY" = false ] && has_agent codex; then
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

if [ "$CHECK_SESSION_QUALITY_ONLY" = false ] && [ "$CHECK_CONTINUATION_QUALITY_ONLY" = false ] && has_agent claude; then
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

frontmatter() {
  awk '
    NR == 1 { if ($0 != "---") exit 2; inside = 1; next }
    inside && $0 == "---" { exit }
    inside { print }
  ' "$1"
}

field_value() {
  local note="$1" key="$2"
  frontmatter "$note" 2>/dev/null | awk -v key="$key" '
    index($0, key ":") == 1 {
      sub("^[^:]*:[[:space:]]*", "")
      print
      exit
    }
  ' || true
}

field_is() {
  [ "$(field_value "$1" "$2")" = "$3" ]
}

has_section() {
  grep -Fqx "$2" "$1"
}

section_data_rows() {
  awk -v heading="$2" '
    $0 == heading { inside = 1; next }
    /^## / { if (inside) exit }
    inside && /^\|/ {
      rows++
      if (rows > 2 && $0 !~ /^\|[[:space:]]*:?-{3,}/) data++
    }
    END { print data + 0 }
  ' "$1"
}

section_has_content() {
  awk -v heading="$2" '
    $0 == heading { inside = 1; next }
    /^## / { if (inside) exit }
    inside && $0 !~ /^[[:space:]]*$/ && $0 !~ /^\|/ { found = 1 }
    END { exit(found ? 0 : 1) }
  ' "$1"
}

section_has_trigger() {
  awk -v heading="$2" '
    $0 == heading { inside = 1; next }
    /^## / { if (inside) exit }
    inside && /Trigger/ { found = 1 }
    END { exit(found ? 0 : 1) }
  ' "$1"
}

trim_list_item() {
  printf '%s' "$1" | sed -E 's/^[[:space:]]+//; s/[[:space:]]+$//; s/^"//; s/"$//'
}

list_items() {
  local value="$1" body item
  [[ "$value" =~ ^\[[^]]*\]$ ]] || return 1
  body="${value#\[}"
  body="${body%\]}"
  [ -n "$(printf '%s' "$body" | tr -d '[:space:]')" ] || return 0
  IFS=',' read -r -a LIST_ITEMS <<< "$body"
  for item in "${LIST_ITEMS[@]}"; do
    trim_list_item "$item"
    printf '\n'
  done
}

inline_list_count() {
  local value="$1" item count=0
  [[ "$value" =~ ^\[[^]]*\]$ ]] || { printf '%s' '-1'; return; }
  while IFS= read -r item; do
    [ -n "$item" ] || { printf '%s' '-1'; return; }
    count=$((count + 1))
  done < <(list_items "$value")
  printf '%s' "$count"
}

require_field_match() {
  local note="$1" base="$2" key="$3" pattern="$4" value
  value="$(field_value "$note" "$key")"
  [[ "$value" =~ $pattern ]] || fail "sesja $base: brak lub niepoprawne pole $key"
}

validate_filename_and_time() {
  local note="$1" base="$2" stamp tool recorded recorded_stamp
  if [[ ! "$base" =~ ^([0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4})-(claude|codex|chatgpt-work|openclaw)-.+\.md$ ]]; then
    fail "sesja $base: niepoprawna nazwa pliku"
    return
  fi
  stamp="${BASH_REMATCH[1]}"
  tool="${BASH_REMATCH[2]}"
  [ "$(field_value "$note" tool)" = "$tool" ] || fail "sesja $base: tool nie zgadza się z nazwą pliku"
  recorded="$(field_value "$note" recorded_at)"
  if [[ ! "$recorded" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2} ]]; then
    fail "sesja $base: recorded_at nie ma czasu ISO"
    return
  fi
  recorded_stamp="${recorded:0:10}-${recorded:11:2}${recorded:14:2}"
  [ "$stamp" = "$recorded_stamp" ] || fail "sesja $base: timestamp nazwy nie zgadza się z recorded_at"
}

validate_common_session() {
  local note="$1" base="$2" contract="$3" routing_rows decision_ids
  require_field_match "$note" "$base" type '^ai-session$'
  require_field_match "$note" "$base" session_contract "^${contract}$"
  require_field_match "$note" "$base" date '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
  require_field_match "$note" "$base" occurred_at '^[0-9]{4}-[0-9]{2}-[0-9]{2}T'
  require_field_match "$note" "$base" recorded_at '^[0-9]{4}-[0-9]{2}-[0-9]{2}T'
  require_field_match "$note" "$base" tool '^(claude|codex|chatgpt-work|openclaw)$'
  require_field_match "$note" "$base" capture '^(manual|imported)$'
  require_field_match "$note" "$base" topic '.+'
  require_field_match "$note" "$base" outcome '^(done|partial|abandoned)$'
  require_field_match "$note" "$base" retrieval '^\['
  require_field_match "$note" "$base" artifacts '^\['
  require_field_match "$note" "$base" source_refs '^\['
  require_field_match "$note" "$base" canonical_files '^\['
  require_field_match "$note" "$base" decision_ids '^\['
  validate_filename_and_time "$note" "$base"

  has_section "$note" '## Cel' || fail "sesja $base: brak ## Cel"
  has_section "$note" '## Co ustalono' || fail "sesja $base: brak ## Co ustalono"
  has_section "$note" '## Routing pamięci' || fail "sesja $base: brak ## Routing pamięci"
  routing_rows="$(section_data_rows "$note" '## Routing pamięci')"
  [ "$routing_rows" -ge 1 ] || fail "sesja $base: ## Routing pamięci nie ma wiersza danych"

  decision_ids="$(field_value "$note" decision_ids)"
  if [ "$decision_ids" != '[]' ]; then
    has_section "$note" '## Decyzje' || fail "sesja $base: decision_ids wymaga ## Decyzje"
  fi
}

validate_v2_session() {
  validate_common_session "$1" "$2" 2
}

validate_provenance_refs() {
  local note="$1" base="$2" raw token role ref
  raw="$(field_value "$note" provenance_refs)"
  [ "$(inline_list_count "$raw")" -gt 0 ] || { fail "sesja $base: provenance_refs musi być niepuste"; return; }
  while IFS= read -r token; do
    role="${token%%:*}"
    ref="${token#*:}"
    case "$role" in plan|report|change|verify|live|source|decision) ;; *) fail "sesja $base: provenance_refs ma nieznaną rolę $role"; continue ;; esac
    [ -n "$ref" ] || { fail "sesja $base: provenance_refs ma pustą referencję"; continue; }
    if [[ "$ref" == repo:* ]]; then
      [[ "$ref" == repo:*@*:* ]] || fail "sesja $base: referencja repo wymaga repo:nazwa@ref:ścieżka"
    elif [[ "$ref" == host:* ]]; then
      [[ "$ref" == host:*:* ]] || fail "sesja $base: referencja host wymaga host:nazwa:ścieżka"
    elif [ "$role" = live ] && [[ "$ref" =~ ^https?:// ]]; then
      :
    elif [[ "$ref" == vault:* || "$ref" == test:* || "$ref" == command:* || "$ref" == live:* ]]; then
      :
    else
      fail "sesja $base: provenance_refs ma nieprzenośną referencję"
    fi
  done < <(list_items "$raw")
}

delivery_pair_is_valid() {
  local record_type="$1" delivery="$2"
  case "$record_type:$delivery" in
    implementation-guide:planned|implementation-guide:blocked|implementation-guide:superseded) return 0 ;;
    implementation-report:implemented|implementation-report:partial|implementation-report:blocked|implementation-report:superseded) return 0 ;;
    implementation:implemented|implementation:partial|implementation:blocked|implementation:superseded) return 0 ;;
    verification:verified|verification:partial|verification:blocked|verification:superseded) return 0 ;;
    release:merged|release:deployed|release:partial|release:blocked|release:superseded) return 0 ;;
    configuration:planned|configuration:implemented|configuration:verified|configuration:blocked|configuration:superseded) return 0 ;;
    decision:not-applicable|decision:superseded|audit:not-applicable|audit:superseded|investigation:not-applicable|investigation:superseded) return 0 ;;
    *) return 1 ;;
  esac
}

has_live_provenance() {
  has_provenance_role "$1" live
}

has_provenance_role() {
  local note="$1" wanted_role="$2" token
  while IFS= read -r token; do
    [[ "$token" == "$wanted_role":* ]] && return 0
  done < <(list_items "$(field_value "$note" provenance_refs)")
  return 1
}

validate_v3_session() {
  local note="$1" base="$2" record_type delivery summary retrieval_count artifacts_count source_count outcome review state_rows
  validate_common_session "$note" "$base" 3
  require_field_match "$note" "$base" record_type '^(implementation-guide|implementation-report|implementation|verification|release|decision|audit|investigation|configuration)$'
  require_field_match "$note" "$base" delivery_state '^(planned|implemented|partial|verified|merged|deployed|blocked|superseded|not-applicable)$'
  summary="$(field_value "$note" semantic_summary)"
  [ "${#summary}" -ge 24 ] || fail "sesja $base: semantic_summary musi mieć co najmniej 24 znaki"

  retrieval_count="$(inline_list_count "$(field_value "$note" retrieval)")"
  [ "$retrieval_count" -ge 3 ] && [ "$retrieval_count" -le 8 ] || fail "sesja $base: retrieval musi mieć 3–8 fraz"
  while IFS= read -r token; do
    [ "${#token}" -ge 3 ] || fail "sesja $base: retrieval ma zbyt krótką frazę"
    [[ "$token" != */* && "$token" != *.md ]] || fail "sesja $base: retrieval nie może być ścieżką ani nazwą pliku"
  done < <(list_items "$(field_value "$note" retrieval)")

  artifacts_count="$(inline_list_count "$(field_value "$note" artifacts)")"
  [ "$artifacts_count" -ge 0 ] || fail "sesja $base: artifacts nie jest listą inline"
  [ "$artifacts_count" -eq 0 ] || section_has_content "$note" '## Co powstało' || fail "sesja $base: artifacts wymaga ## Co powstało"

  record_type="$(field_value "$note" record_type)"
  delivery="$(field_value "$note" delivery_state)"
  delivery_pair_is_valid "$record_type" "$delivery" || fail "sesja $base: niedozwolona para record_type=$record_type i delivery_state=$delivery"
  case "$record_type" in
    implementation-guide|implementation-report|implementation|verification|release|configuration)
      [ "$delivery" != 'not-applicable' ] || fail "sesja $base: rekord implementacyjny nie może mieć delivery_state not-applicable"
      source_count="$(inline_list_count "$(field_value "$note" source_refs)")"
      [ "$source_count" -gt 0 ] || fail "sesja $base: rekord implementacyjny wymaga source_refs"
      validate_provenance_refs "$note" "$base"
      has_section "$note" '## Stan wykonania i provenance' || fail "sesja $base: brak ## Stan wykonania i provenance"
      state_rows="$(section_data_rows "$note" '## Stan wykonania i provenance')"
      [ "$state_rows" -ge 1 ] || fail "sesja $base: provenance nie ma wiersza danych"
      if has_section "$note" '## Lekcje wielokrotnego użycia'; then
        section_has_trigger "$note" '## Lekcje wielokrotnego użycia' || fail "sesja $base: lekcja implementacyjna wymaga Triggera"
      fi
      ;;
  esac

  if [ "$delivery" = deployed ] && ! has_live_provenance "$note"; then
    fail "sesja $base: delivery_state deployed wymaga dowodu live: w provenance_refs"
  fi
  case "$delivery" in
    planned)
      has_provenance_role "$note" plan || fail "sesja $base: delivery_state planned wymaga dowodu plan: w provenance_refs"
      ;;
    implemented|merged)
      has_provenance_role "$note" change || fail "sesja $base: delivery_state $delivery wymaga dowodu change: w provenance_refs"
      ;;
    verified)
      has_provenance_role "$note" verify || fail "sesja $base: delivery_state verified wymaga dowodu verify: w provenance_refs"
      ;;
  esac

  outcome="$(field_value "$note" outcome)"
  review="$(field_value "$note" review_after)"
  if [ "$outcome" = partial ] || [ "$outcome" = abandoned ] || [ "$delivery" = planned ] || [ "$delivery" = partial ] || [ "$delivery" = blocked ]; then
    [[ "$review" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || fail "sesja $base: stan otwarty wymaga review_after"
    if [ "$outcome" = partial ] || [ "$outcome" = abandoned ]; then
      has_section "$note" '## Co zostało otwarte' || fail "sesja $base: outcome $outcome wymaga ## Co zostało otwarte"
    fi
  elif [ -n "$review" ] && ! [[ "$review" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
    fail "sesja $base: review_after ma niepoprawną datę"
  fi
  if [[ "$review" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] && [[ "$review" < "$(date '+%Y-%m-%d')" || "$review" == "$(date '+%Y-%m-%d')" ]]; then
    warn "sesja $base: review_after jest wymagalny teraz ($review)"
  fi

  if [[ "$(field_value "$note" artifacts)$(field_value "$note" provenance_refs)" == *'host:'* ]] && [ -z "$(field_value "$note" writer_host)" ]; then
    fail "sesja $base: referencja host wymaga writer_host"
  fi
}

check_session_quality() {
  local session_dir="$VAULT/AI/Sessions" manifest note base stamp expected contract cutoff
  local total=0 validated=0 legacy=0
  [ -d "$session_dir" ] || { fail "sesje: brak katalogu $session_dir"; return; }
  manifest="$session_dir/__manifest.md"
  [ -f "$manifest" ] || { fail "sesje: brak $manifest"; return; }
  contract="$(field_value "$manifest" session_contract)"
  case "$contract" in
    2|3) pass "sesje: manifest session_contract v$contract" ;;
    *) fail "sesje: nieznany session_contract w manifeście"; return ;;
  esac
  cutoff="$QUALITY_SINCE"
  if [ -z "$cutoff" ] && [ "$contract" = 3 ]; then
    cutoff="$(field_value "$manifest" session_contract_cutover)"
    [[ "$cutoff" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}$ ]] || { fail "sesje: manifest v3 wymaga session_contract_cutover YYYY-MM-DD-HHMM"; return; }
  fi

  while IFS= read -r note; do
    [ -n "$note" ] || continue
    base="$(basename "$note")"
    stamp="${base:0:15}"
    total=$((total + 1))
    expected=true
    if [ -n "$cutoff" ] && [[ "$stamp" < "$cutoff" ]]; then
      expected=false
    fi
    if field_is "$note" session_contract "$contract"; then
      if [ "$expected" = true ]; then
        validated=$((validated + 1))
        case "$contract" in
          2) validate_v2_session "$note" "$base" ;;
          3) validate_v3_session "$note" "$base" ;;
        esac
      else
        legacy=$((legacy + 1))
      fi
    elif [ "$expected" = true ]; then
      fail "sesja $base: od ${cutoff:-początku} oczekiwany jest session_contract: $contract"
    else
      legacy=$((legacy + 1))
    fi
  done < <(find "$session_dir" -maxdepth 1 -type f -name '????-??-??-????-*.md' -print)

  [ "$legacy" -eq 0 ] || warn "sesje: $legacy wpisów historycznych poza zakresem bieżącego kontraktu"
  pass "sesje: sprawdzono $total wpisów; zwalidowano: $validated; kontrakt: v$contract"
}

check_continuation_quality() {
  local continuation_dir manifest manifest_contract note base stamp skill continuation_id continuation_contract portable size validation
  local total=0 validated=0
  continuation_dir="$VAULT/AI/Continuations"
  if [ ! -e "$continuation_dir" ]; then
    warn "kontynuacje: brak katalogu — writer nie zapisał jeszcze żadnego wskaźnika"
    pass "kontynuacje: sprawdzono 0 wpisów; zwalidowano: 0; kontrakty: v1/v2"
    return
  fi
  if [ -L "$continuation_dir" ] || [ ! -d "$continuation_dir" ]; then
    fail "kontynuacje: AI/Continuations musi być zwykłym katalogiem bez dowiązań"
    return
  fi
  manifest="$continuation_dir/__manifest.md"
  if [ -L "$manifest" ] || [ ! -f "$manifest" ]; then
    fail "kontynuacje: brak bezpiecznego __manifest.md"
    return
  fi
  manifest_contract="$(field_value "$manifest" continuation_contract)"
  if { [ "$manifest_contract" != 1 ] && [ "$manifest_contract" != 2 ]; } ||
    [ "$(field_value "$manifest" channel)" != AI/Continuations ] ||
    [ "$(field_value "$manifest" writer)" != record-terminal-continuation.py ]; then
    fail "kontynuacje: niepoprawny manifest continuation v1/v2"
    return
  fi
  pass "kontynuacje: manifest continuation v$manifest_contract"
  if ! command -v python3 >/dev/null 2>&1 || [ ! -f "$CONTINUATION_VALIDATOR" ]; then
    fail "kontynuacje: brak lokalnego walidatora kontraktu Python"
    return
  fi
  if find "$continuation_dir" -maxdepth 1 -type l -print -quit | grep -q .; then
    fail "kontynuacje: katalog zawiera dowiązanie symboliczne"
  fi
  while IFS= read -r note; do
    [ -n "$note" ] || continue
    base="$(basename "$note")"
    total=$((total + 1))
    if [[ ! "$base" =~ ^([0-9]{8}-[0-9]{6}Z)-record-terminal-continuation-([A-Za-z][A-Za-z0-9_.-]{1,127})-(tc_[a-f0-9]{20})\.md$ ]]; then
      fail "kontynuacja $base: niepoprawna nazwa pliku"
      continue
    fi
    stamp="${BASH_REMATCH[1]}"
    skill="${BASH_REMATCH[2]}"
    continuation_id="${BASH_REMATCH[3]}"
    size="$(wc -c < "$note")"
    if [ "$size" -gt 65536 ]; then
      fail "kontynuacja $base: przekracza limit 65536 B"
      continue
    fi
    continuation_contract="$(field_value "$note" continuation_contract)"
    if { [ "$continuation_contract" != 1 ] && [ "$continuation_contract" != 2 ]; } ||
      [ "$(field_value "$note" type)" != terminal-continuation ] ||
      [ "$(field_value "$note" writer)" != record-terminal-continuation.py ] ||
      [ "$(field_value "$note" continuation_id)" != "$continuation_id" ] ||
      [ "$(field_value "$note" skill)" != "$skill" ] ||
      [ "$(field_value "$note" memory_write)" != available ]; then
      fail "kontynuacja $base: niepoprawne pola kontraktu"
      continue
    fi
    if [ "$continuation_contract" = 2 ]; then
      [[ "$(field_value "$note" handoff_digest)" =~ ^sha256:[a-f0-9]{64}$ ]] || {
        fail "kontynuacja $base: v2 nie ma poprawnego handoff_digest"; continue;
      }
      [ "$(field_value "$note" handoff_delivery)" = host_required ] || {
        fail "kontynuacja $base: v2 musi mieć handoff_delivery host_required"; continue;
      }
    fi
    portable="$(field_value "$note" portable_reference)"
    if [ "$portable" != "vault:AI/Continuations/$base" ]; then
      fail "kontynuacja $base: portable_reference nie wskazuje własnego pliku"
      continue
    fi
    [[ "$(field_value "$note" terminal_key)" =~ ^sha256:[a-f0-9]{64}$ ]] || {
      fail "kontynuacja $base: terminal_key nie jest digestem"; continue;
    }
    [[ "$(field_value "$note" occurred_at)" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$ ]] || {
      fail "kontynuacja $base: occurred_at nie ma czasu UTC"; continue;
    }
    [[ "$(field_value "$note" primary_action)" =~ ^[a-z][a-z_]+$ ]] || {
      fail "kontynuacja $base: brak primary_action"; continue;
    }
    [[ "$(field_value "$note" proactive_action)" =~ ^[a-z][a-z_]+$ ]] || {
      fail "kontynuacja $base: brak proactive_action"; continue;
    }
    [ -n "$(field_value "$note" review_trigger)" ] || {
      fail "kontynuacja $base: brak review_trigger"; continue;
    }
    if ! validation="$(python3 "$CONTINUATION_VALIDATOR" --validate-record "$note" 2>/dev/null)"; then
      fail "kontynuacja $base: nie spełnia pełnego kontraktu rekordu ($validation)"
      continue
    fi
    validated=$((validated + 1))
  done < <(find "$continuation_dir" -maxdepth 1 -type f -name '*.md' ! -name '__manifest.md' -print)
  pass "kontynuacje: sprawdzono $total wpisów; zwalidowano: $validated; kontrakty: v1/v2"
}

[ "$CHECK_SESSION_QUALITY" = true ] && check_session_quality
[ "$CHECK_CONTINUATION_QUALITY" = true ] && check_continuation_quality
if [ "$CHECK_SESSION_QUALITY_ONLY" = true ]; then
  [ "$ok" = true ] && pass "tylko jakość sesji: zakończono" || exit 1
  exit 0
fi
if [ "$CHECK_CONTINUATION_QUALITY_ONLY" = true ]; then
  [ "$ok" = true ] && pass "tylko jakość kontynuacji: zakończono" || exit 1
  exit 0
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
    printf '%s' "$output" | grep -Fq "$MCP_REMOTE_COMMAND" &&
    printf '%s' "$output" | grep -Fq "tool_timeout_sec: $MCP_CODEX_TOOL_TIMEOUT_SEC"; then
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

check_retrieval_quality() {
  local script status
  script="$(cd "$(dirname "$0")" && pwd -P)/retrieval-eval.py"
  [ -f "$RETRIEVAL_FIXTURE" ] || { fail "retrieval: brak fixture $RETRIEVAL_FIXTURE"; return; }
  [ -x "$script" ] || { fail "retrieval: brak wykonywalnego $script"; return; }
  if [ "$TARGET_HOME" != "$HOME" ]; then
    warn "retrieval: INCONCLUSIVE dla --target-home (ewaluator celowo używa tylko rzeczywistego configu Codexa)"
    return
  fi
  if "$script" --fixture "$RETRIEVAL_FIXTURE"; then
    pass "retrieval: wymagane przypadki przeszły"
    return
  fi
  status=$?
  if [ "$status" -eq 75 ]; then
    warn "retrieval: INCONCLUSIVE (indeks brudny, sieć lub MCP nie odpowiedziały); nie reindeksowano"
  else
    fail "retrieval: regresja lub niepoprawny fixture"
  fi
}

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
[ "$CHECK_RETRIEVAL_QUALITY" = true ] && check_retrieval_quality

if [ "$ok" = true ]; then
  pass "lokalna konfiguracja jest spójna"
else
  exit 1
fi
