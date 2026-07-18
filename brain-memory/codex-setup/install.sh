#!/bin/bash
# Compatibility entry point for Codex-only setup.
# The portable installer is the single source of truth and requires --vault.
set -euo pipefail

SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec "$SETUP_DIR/../setup/setup.sh" --agents codex "$@"
