#!/bin/bash
# brain-memory-managed: v3
# Claude SessionStart hook. Keeps the prompt short outside the vault itself.

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule"
CONFIG_FILE="$CONFIG_DIR/config.json"
if [ -f "$CONFIG_FILE" ]; then
  VAULT="$(jq -er '.brain_memory.vault_root | strings | select(length > 0)' "$CONFIG_FILE" 2>/dev/null)" || exit 0
else
  VAULT="$(jq -er '.vault_root | strings | select(length > 0)' "${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory/config.json" 2>/dev/null)" || exit 0
fi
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
  CONTEXT="Pamięć operacyjna Mateusza (kim jest, jak z nim pracować, historia wcześniejszych sesji — także z innych projektów) leży w $VAULT/AI/. Sięgnij po nią, gdy potrzebujesz kontekstu o nim, jego firmie, ludziach albo o tym, czy coś już było robione. Jeżeli MCP openclaw_memory jest dostępny, użyj go do wyszukiwania znaczeniowego po vaulcie i finalnych artefaktach; do odczytu podawaj wyłącznie zwrócony uchwyt artifact://docs/..., nigdy ścieżkę workspace. W przeciwnym razie pracuj na lokalnej kopii. Procedurę opisuje skill brain-memory."
fi

SAVE_CONTEXT="Przed zakończeniem świadomie destyluj i zrutuj wiedzę: preferencję do AI/Working-Agreement, trwały fakt do AI/Owner-Profile lub AI/Environment, bieżącą decyzję/zobowiązanie do AI/Current-State lub projektu, a lekcję do właściwej procedury. Dla guide’a/reportu/wdrożenia zapisz stan dostawy, dokładny dowód/ref i granicę live/deploy. Każdą sesję kończysz dokładnie jedną notatką według AI/Sessions/__manifest.md z ## Routing pamięci — routowanie bywa puste, notatka nigdy; notatka jest zwięzłym mostem, więc nie kopiuj treści artefaktu ani streamu. Decyzję zapisz z uzasadnieniem, lekcję z triggerem tylko gdy zmienia przyszłą pracę. Zapis nie jest zautomatyzowany; nie zapisuj transkryptu ani nie uznawaj pojedynczej obserwacji za preferencję."
LOCAL_RECEIPT_CONTEXT="Kwalifikujący się receipt V3 Claude Code zapisujesz bezpośrednio lokalnie w $VAULT/AI/Sessions/: OpenClaw, openclaw_memory, host bota ani slot admission nie są warunkiem. Nie używaj Bot/Inbox, pipeline’u ani zastępczego dispatchu; gdy lokalny zapis jest niemożliwy, zgłoś dokładną przyczynę."
CONTEXT="$CONTEXT $SAVE_CONTEXT $LOCAL_RECEIPT_CONTEXT"

jq -n --arg ctx "$CONTEXT" \
  '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
