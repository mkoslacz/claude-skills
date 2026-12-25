#!/bin/sh
# brain-memory-managed: v5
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

CONTEXT="Wspólna pamięć AI Mateusza: $VAULT/AI/. Zasady są w sekcji „Wspólna pamięć operacyjna” globalnej instrukcji, procedura w skillu brain-memory."

jq -nc --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
