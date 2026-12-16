#!/bin/bash
# brain-memory-managed: v1
[ "${PLUMBRULE_DELEGATED_SESSION:-}" != 1 ] || exit 0
command -v jq >/dev/null 2>&1 || exit 0

path="$(jq -ers 'if length == 1 then .[0] else empty end |
  select(.hook_event_name == null or .hook_event_name == "PostToolUse") |
  select(.tool_name == null or .tool_name == "Write" or .tool_name == "Edit") |
  [.tool_input.file_path, .tool_input.filePath] | map(select(type == "string" and length > 0)) | first' 2>/dev/null)" || exit 0
case "$path" in *.md) ;; *) exit 0 ;; esac
base="${XDG_CONFIG_HOME:-$HOME/.config}"
shared="$base/plumbrule/config.json"
vault="$(jq -er '.brain_memory.vault_root | strings | select(startswith("/"))' "$shared" 2>/dev/null)" ||
  vault="$(jq -er '.vault_root | strings | select(startswith("/"))' "$base/brain-memory/config.json" 2>/dev/null)" || exit 0
sessions="$(CDPATH= cd -- "${vault%/}/AI/Sessions" 2>/dev/null && pwd -P)" || exit 0
parent="$(CDPATH= cd -- "$(dirname -- "$path")" 2>/dev/null && pwd -P)" || exit 0
[ "$parent" = "$sessions" ] || exit 0
name="$(basename -- "$path")"
case "$name" in __manifest.md|__index.md) exit 0 ;; esac
[ -f "$path" ] && [ ! -L "$path" ] || exit 0
skills_root="$(jq -er '.skills_root | strings | select(startswith("/"))' "$shared" 2>/dev/null)" || exit 0
doctor="$skills_root/brain-memory/setup/doctor.sh"
[ -r "$doctor" ] || exit 0
output="$(bash "$doctor" --session-quality --note "$name" 2>&1)" && exit 0
case "$?" in 69|126|127) exit 0 ;; esac
failures="$(printf '%s\n' "$output" | awk '/^FAIL / && ++count <= 5 {print substr($0, 1, 400)}')"
[ -n "$failures" ] || failures="FAIL kontrola sesji: uruchom ponownie doctor.sh --session-quality --note z nazwą tej notatki i sprawdź komunikat błędu."
jq -cn --arg context "$failures" '{hookSpecificOutput:{hookEventName:"PostToolUse",additionalContext:$context}}'
exit 0
