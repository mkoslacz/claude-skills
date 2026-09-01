#!/bin/sh
# brain-memory-managed: v3
# Codex SessionStart hook. Reads only the local, machine-specific config.

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule"
CONFIG_FILE="$CONFIG_DIR/config.json"

if [ -f "$CONFIG_FILE" ]; then
  VAULT="$(jq -er '.brain_memory.vault_root | strings | select(length > 0)' "$CONFIG_FILE" 2>/dev/null)" || exit 0
else
  VAULT="$(jq -er '.vault_root | strings | select(length > 0)' "${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory/config.json" 2>/dev/null)" || exit 0
fi
[ -f "$VAULT/AI/__manifest.md" ] || exit 0

CONTEXT="Wspólna pamięć operacyjna Mateusza jest w $VAULT/AI/. Gdy zadanie dotyczy Mateusza, jego firmy, ludzi albo wcześniejszych ustaleń, przeczytaj AI/__manifest.md, AI/Working-Agreement.md i AI/Owner-Profile.md; przed zaczynaniem od zera przeszukaj AI/Sessions/. Jeżeli MCP openclaw_memory jest dostępny, użyj kanonicznego indeksu main do wyszukiwania znaczeniowego po vaulcie i finalnych artefaktach; do odczytu podawaj wyłącznie zwrócony uchwyt artifact://docs/..., nigdy ścieżkę workspace. W przeciwnym razie pracuj na lokalnym vaulcie. Przed zakończeniem świadomie destyluj i zrutuj wiedzę: preferencję do AI/Working-Agreement, trwały fakt do AI/Owner-Profile lub AI/Environment, bieżącą decyzję/zobowiązanie do AI/Current-State lub projektu, a lekcję do właściwej procedury. Dla guide’a/reportu/wdrożenia zapisz też stan dostawy, dokładny dowód/ref i granicę live/deploy. Każdą sesję kończysz dokładnie jedną notatką według AI/Sessions/__manifest.md z ## Routing pamięci — routowanie bywa puste, notatka nigdy; notatka jest zwięzłym mostem, więc nie kopiuj treści artefaktu ani streamu. Decyzję zapisz z uzasadnieniem, lekcję z triggerem tylko gdy zmienia przyszłą pracę. Zapis nie jest zautomatyzowany; nie zapisuj transkryptu ani nie uznawaj pojedynczej obserwacji za preferencję."
LOCAL_RECEIPT_CONTEXT="Kwalifikujący się receipt V3 Codexa zapisujesz bezpośrednio lokalnie w $VAULT/AI/Sessions/: OpenClaw, openclaw_memory, host bota ani slot admission nie są warunkiem. Nie używaj Bot/Inbox, pipeline’u ani zastępczego dispatchu; gdy lokalny zapis jest niemożliwy, zgłoś dokładną przyczynę."
CONTEXT="$CONTEXT $LOCAL_RECEIPT_CONTEXT"

jq -nc --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
