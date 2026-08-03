#!/bin/bash
# brain-memory-managed: v2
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

SAVE_CONTEXT="Po trwałym wyniku — decyzji, artefakcie, trwałym fakcie, preferencji/korekcie Mateusza albo ważnym ślepym zaułku — przed zakończeniem świadomie destyluj i zrutuj wiedzę: preferencję do AI/Working-Agreement, trwały fakt do AI/Owner-Profile lub AI/Environment, bieżącą decyzję/zobowiązanie do AI/Current-State lub projektu, a lekcję do właściwej procedury. Następnie zapisz jedną notatkę według AI/Sessions/__manifest.md z ## Routing pamięci; decyzję zapisz z uzasadnieniem, a lekcję z triggerem. Zapis nie jest zautomatyzowany; nie zapisuj transkryptu ani nie uznawaj pojedynczej obserwacji za preferencję."
CONTEXT="$CONTEXT $SAVE_CONTEXT"

jq -n --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
