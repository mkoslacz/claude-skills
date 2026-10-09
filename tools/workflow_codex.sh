#!/bin/bash
# Executor entry point; `workflow_codex.py launch` owns the detached session.
# Usage: workflow_codex.sh RECORDED-INTERPRETER --spec <prefix>.launch.json
set -euo pipefail
interpreter=${1-}
spec=${3-}
if [[ $# -ne 3 || $interpreter != /* || $2 != --spec || $spec != *.launch.json ]]; then
	echo "usage: workflow_codex.sh RECORDED-INTERPRETER --spec <prefix>.launch.json" >&2
	exit 2
fi
# Both directories resolve before the cd below, which a relative $0 would not survive.
toolkit_tools=$(cd -- "$(dirname -- "$0")" && pwd)
spec_dir=$(cd -- "$(dirname -- "$spec")" && pwd)
spec="$spec_dir/$(basename -- "$spec")"
cd -- "$spec_dir"
# Reserve the run before anything can fail: `.started` names this PID, which exec
# keeps, so `wait` tells a dead wrapper from a slow one and a second start refuses.
# Only this wrapper writes it; `launch` reads the reservation back.
started="${spec%.launch.json}.started"
if [[ -e $started ]]; then
	echo "DELEGATED_EXECUTOR_STARTED: another wrapper owns this run" >&2
	exit 2
fi
set -o noclobber
echo $$ >"$started"
export PLUMBRULE_DELEGATED_SESSION=1
exec "$interpreter" "$toolkit_tools/workflow_codex.py" run --spec "$spec"
