#!/bin/bash
# Detached executor entry point; the Workflow launcher owns the bounded wait.
# Usage: workflow_codex.sh RECORDED-INTERPRETER --spec <prefix>.launch.json
set -euo pipefail
interpreter=${1-}
spec=${3-}
if [[ $# -ne 3 || $interpreter != /* || $2 != --spec || $spec != *.launch.json ]]; then
	echo "usage: workflow_codex.sh RECORDED-INTERPRETER --spec <prefix>.launch.json" >&2
	exit 2
fi
# Reserve the run before anything can fail: `.started` names this PID, which exec
# keeps, so `wait` tells a dead wrapper from a slow one and a second start refuses.
set -o noclobber
echo $$ >"${spec%.launch.json}.started"
toolkit_tools=$(cd -- "$(dirname -- "$0")" && pwd)
exec "$interpreter" "$toolkit_tools/workflow_codex.py" run --spec "$spec"
