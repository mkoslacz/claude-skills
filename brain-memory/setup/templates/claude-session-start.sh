#!/bin/bash
# brain-memory-managed: v1
# Claude SessionStart hook. Keeps the prompt short outside the vault itself.

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory"
CONFIG_FILE="$CONFIG_DIR/config.json"
VAULT="$(jq -er '.vault_root | strings | select(length > 0)' "$CONFIG_FILE" 2>/dev/null)" || exit 0
[ -d "$VAULT/AI" ] || exit 0

INPUT=""
while IFS= read -r -t 2 line; do
  INPUT="$INPUT$line"
done

CWD="$(printf '%s' "$INPUT" | jq -r '.cwd // empty' 2>/dev/null)"
[ -n "$CWD" ] || CWD="$PWD"

if [ "${CWD:0:${#VAULT}}" = "$VAULT" ]; then
  CONTEXT="Pracujesz w vaulcie Obsidian Mateusza. Wspólna pamięć AI jest w AI/ — przeczytaj AI/__manifest.md, AI/Working-Agreement.md i AI/Owner-Profile.md, zanim zapytasz go o kontekst. Mapa vaulta: AI/Vault-Map.md. Bieżące projekty: AI/Current-State.md. Historia sesji: AI/Sessions/ — przeszukaj, zanim zaczniesz coś od zera. Procedurę obsługi pamięci opisuje skill brain-memory."
else
  CONTEXT="Pamięć operacyjna Mateusza (kim jest, jak z nim pracować, historia wcześniejszych sesji — także z innych projektów) leży w $VAULT/AI/. Sięgnij po nią, gdy potrzebujesz kontekstu o nim, jego firmie, ludziach albo o tym, czy coś już było robione. Do wyszukiwania semantycznego po całym vaulcie jest MCP openclaw_memory. Procedurę opisuje skill brain-memory."
fi

CONTEXT="$CONTEXT Zapis wartościowej sesji nie jest automatyczny: gdy powstanie decyzja, artefakt, trwały fakt albo ważny ślepy zaułek, zapisz jedną notatkę w AI/Sessions/ według AI/Sessions/__manifest.md."

jq -n --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
