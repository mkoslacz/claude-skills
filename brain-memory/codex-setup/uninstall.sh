#!/bin/bash
# Compatibility entry point for removing the Codex part only.
set -euo pipefail

SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec "$SETUP_DIR/../setup/uninstall.sh" --agents codex "$@"
