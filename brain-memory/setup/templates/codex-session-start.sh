#!/bin/sh
# brain-memory-managed: v4
# Codex SessionStart hook. Reads only the local, machine-specific config.
# Sesja uruchomiona z briefem writera lub stage'a Plumbrule nie czyta vaulta ani nie zapisuje notatki sesyjnej; koordynator cyklu jest właścicielem pamięci.

if [ "${PLUMBRULE_DELEGATED_SESSION:-0}" = "1" ]; then
  exit 0
fi

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule"
CONFIG_FILE="$CONFIG_DIR/config.json"
LEGACY_CONFIG_FILE="${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory/config.json"

# Sekwencja, nie albo-albo. Wspólny config.json należy też do innych skilli, więc
# istnieje także na hoście bez namespace'u brain_memory; gałąź "albo-albo" nigdy
# nie sięgała wtedy po legacy config i hook umierał bez słowa.
VAULT=""
if [ -f "$CONFIG_FILE" ]; then
  VAULT="$(jq -er '.brain_memory.vault_root | strings | select(length > 0)' "$CONFIG_FILE" 2>/dev/null)" || VAULT=""
fi
if [ -z "$VAULT" ] && [ -f "$LEGACY_CONFIG_FILE" ]; then
  VAULT="$(jq -er '.vault_root | strings | select(length > 0)' "$LEGACY_CONFIG_FILE" 2>/dev/null)" || VAULT=""
fi
if [ -z "$VAULT" ]; then
  # Host bez żadnego pliku konfiguracji to host bez instalacji: cisza. Plik
  # obecny bez vaulta to niepełna migracja i musi być widoczna — jedna linia na
  # stderr, żeby stdout pozostał czystym kanałem hooka.
  if [ -f "$CONFIG_FILE" ] || [ -f "$LEGACY_CONFIG_FILE" ]; then
    printf 'brain-memory: brak brain_memory.vault_root w %s (ani vault_root w %s) — pamięć pozostaje wyłączona; uruchom brain-memory/setup/setup.sh\n' "$CONFIG_FILE" "$LEGACY_CONFIG_FILE" >&2
  fi
  exit 0
fi
[ -f "$VAULT/AI/__manifest.md" ] || exit 0

CONTEXT="Wspólna pamięć operacyjna Mateusza jest w $VAULT/AI/. Gdy zadanie dotyczy Mateusza, jego firmy, ludzi albo wcześniejszych ustaleń, przeczytaj AI/__manifest.md, AI/Working-Agreement.md i AI/Owner-Profile.md; przed zaczynaniem od zera przeszukaj AI/Sessions/.  Przed zakończeniem świadomie destyluj i zrutuj wiedzę: preferencję do AI/Working-Agreement, trwały fakt do AI/Owner-Profile lub AI/Environment, bieżącą decyzję/zobowiązanie do AI/Current-State lub projektu, a lekcję do właściwej procedury. Dla guide’a/reportu/wdrożenia zapisz też stan dostawy, dokładny dowód/ref i granicę live/deploy. Notatkę zapisuj dla kwalifikującego się zadania: gdy zapadła decyzja lub korekta, powstał nieoczywisty wynik albo następna sesja potrzebuje provenance, którego nie odzyska z samego artefaktu. Dla takiego zadania zapisz dokładnie jedną notatkę według AI/Sessions/__manifest.md z ## Routing pamięci. Czysto wykonawcza zmiana, której wynik da się odczytać z artefaktów, nie tworzy notatki. Notatka jest zwięzłym mostem, więc nie kopiuj treści artefaktu ani streamu. Decyzję zapisz z uzasadnieniem, lekcję z triggerem tylko gdy zmienia przyszłą pracę. Zapis nie jest zautomatyzowany; nie zapisuj transkryptu ani nie uznawaj pojedynczej obserwacji za preferencję."
LOCAL_RECEIPT_CONTEXT="Kwalifikujący się receipt V3 Codexa zapisujesz bezpośrednio lokalnie w $VAULT/AI/Sessions/: OpenClaw, openclaw_memory, host bota ani slot admission nie są warunkiem. Nie używaj Bot/Inbox, pipeline’u ani zastępczego dispatchu; gdy lokalny zapis jest niemożliwy, zgłoś dokładną przyczynę."
CONTEXT="$CONTEXT $LOCAL_RECEIPT_CONTEXT"

CONTEXT="$CONTEXT Bezpośrednio po zapisie notatki uruchom brain-memory/setup/doctor.sh --session-quality --note <basename>. Podstawowy MCP brain-vault udostępnia search_memory, read_memory_source, list_recent_sessions i memory_status. Opcjonalnie, gdy dostępny jest tylko starszy MCP openclaw_memory, użyj kanonicznego indeksu main do wyszukiwania znaczeniowego po vaulcie i finalnych artefaktach; do odczytu podawaj wyłącznie zwrócony uchwyt artifact://docs/..., nigdy ścieżkę workspace. Gdy żaden MCP nie jest dostępny, pracuj na lokalnym vaulcie."

jq -nc --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
