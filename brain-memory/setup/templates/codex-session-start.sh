#!/bin/sh
# brain-memory-managed: v2
# Codex SessionStart hook. Reads only the local, machine-specific config.

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory"
CONFIG_FILE="$CONFIG_DIR/config.json"

VAULT="$(jq -er '.vault_root | strings | select(length > 0)' "$CONFIG_FILE" 2>/dev/null)" || exit 0
[ -f "$VAULT/AI/__manifest.md" ] || exit 0

CONTEXT="Wspólna pamięć operacyjna Mateusza jest w $VAULT/AI/. Gdy zadanie dotyczy Mateusza, jego firmy, ludzi albo wcześniejszych ustaleń, przeczytaj AI/__manifest.md, AI/Working-Agreement.md i AI/Owner-Profile.md; przed zaczynaniem od zera przeszukaj AI/Sessions/. Jeżeli MCP openclaw_memory jest dostępny, użyj go do wyszukiwania znaczeniowego po całym vaulcie; w przeciwnym razie pracuj na lokalnym vaulcie. Po trwałym wyniku — decyzji, artefakcie, trwałym fakcie, preferencji/korekcie Mateusza albo ważnym ślepym zaułku — przed zakończeniem świadomie destyluj i zrutuj wiedzę: preferencję do AI/Working-Agreement, trwały fakt do AI/Owner-Profile lub AI/Environment, bieżącą decyzję/zobowiązanie do AI/Current-State lub projektu, a lekcję do właściwej procedury. Następnie zapisz jedną notatkę według AI/Sessions/__manifest.md z ## Routing pamięci; decyzję zapisz z uzasadnieniem, a lekcję z triggerem. Zapis nie jest zautomatyzowany; nie zapisuj transkryptu ani nie uznawaj pojedynczej obserwacji za preferencję."

jq -nc --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
