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

if [ "$CWD" = "$VAULT" ] || [[ "$CWD" == "$VAULT/"* ]]; then
  CONTEXT="Pracujesz w vaulcie Obsidian Mateusza. Wspólna pamięć AI jest w $VAULT/AI/ — przeczytaj $VAULT/AI/__manifest.md, $VAULT/AI/Working-Agreement.md i $VAULT/AI/Owner-Profile.md, zanim zapytasz go o kontekst. Mapa vaulta: $VAULT/AI/Vault-Map.md. Bieżące projekty: $VAULT/AI/Current-State.md. Historia sesji: $VAULT/AI/Sessions/ — przeszukaj, zanim zaczniesz coś od zera. Procedurę obsługi pamięci opisuje skill brain-memory."
else
  CONTEXT="Pamięć operacyjna Mateusza (kim jest, jak z nim pracować, historia wcześniejszych sesji — także z innych projektów) leży w $VAULT/AI/. Sięgnij po nią, gdy potrzebujesz kontekstu o nim, jego firmie, ludziach albo o tym, czy coś już było robione. Jeżeli MCP openclaw_memory jest dostępny, użyj go do wyszukiwania znaczeniowego po całym vaulcie; w przeciwnym razie pracuj na lokalnej kopii. Procedurę opisuje skill brain-memory."
fi

CONTEXT="$CONTEXT Zapis wartościowej sesji nie jest automatyczny: gdy powstanie decyzja, artefakt, trwały fakt albo ważny ślepy zaułek, zapisz jedną notatkę w AI/Sessions/ według AI/Sessions/__manifest.md."

jq -n --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
