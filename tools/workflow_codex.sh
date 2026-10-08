#!/bin/bash
# Detached executor entry point; the Workflow launcher owns the bounded wait.
set -euo pipefail
toolkit_tools=$(cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$toolkit_tools/workflow_codex.py" run "$@"
