#!/bin/sh
# brain-memory-managed: v1
# Codex SessionStart hook. Reads only the local, machine-specific config.

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory"
CONFIG_FILE="$CONFIG_DIR/config.json"

VAULT="$(jq -er '.vault_root | strings | select(length > 0)' "$CONFIG_FILE" 2>/dev/null)" || exit 0
[ -f "$VAULT/AI/__manifest.md" ] || exit 0

CONTEXT="Wspólna pamięć operacyjna Mateusza jest w $VAULT/AI/. Gdy zadanie dotyczy Mateusza, jego firmy, ludzi albo wcześniejszych ustaleń, przeczytaj AI/__manifest.md, AI/Working-Agreement.md i AI/Owner-Profile.md; przed zaczynaniem od zera przeszukaj AI/Sessions/. Jeżeli MCP openclaw_memory jest dostępny, użyj go do wyszukiwania znaczeniowego po całym vaulcie; w przeciwnym razie pracuj na lokalnym vaulcie. Jeżeli sesja przyniesie decyzję, artefakt albo nieoczywisty wniosek, przed zakończeniem zapisz notatkę w AI/Sessions/ według AI/Sessions/__manifest.md — zapis nie jest zautomatyzowany."

jq -nc --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
