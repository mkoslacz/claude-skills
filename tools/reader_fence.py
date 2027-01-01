"""Generate the command fence shared by triage and the closing second reader."""

from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path

SANDBOX = "/usr/bin/sandbox-exec"
LANG = "en_US.UTF-8"
SYSTEM_READS = (
    "/System",
    "/Library/Apple",
    "/usr/bin",
    "/usr/lib",
    "/usr/libexec",
    "/usr/share",
    "/bin",
    "/sbin",
    "/private/etc",
    "/opt/homebrew",
    "/usr/local/bin",
    "/usr/local/lib",
)
TRIAGE_PATH = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"


def _literal(value: str | Path) -> str:
    return json.dumps(str(value), ensure_ascii=False)


def _paths(paths: tuple[str | Path, ...], kind: str) -> str:
    return " ".join(f"({kind} {_literal(path)})" for path in paths)


def _script(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)


def install(
    work: Path,
    *,
    toolchain: str,
    trial_path: str | None = None,
    dependencies: tuple[Path, ...] = (),
) -> None:
    trial = trial_path is not None
    home, repo = work / "home", work / "repo"
    writes = (home, repo) if trial else (home,)
    # `/System/Volumes` holds the data volume and mounted updates under second names:
    # a triage agent once listed 624,460 real files there.
    reads = (
        '(deny file-read* (subpath "/Users") (subpath "/Volumes") (subpath "/System/Volumes") (subpath "/private/tmp") (subpath "/private/var/folders"))\n'
        f"(allow file-read* {_paths((*dependencies, work), 'subpath')})"
        # A virtual environment's Python and Git resolve their paths from the root down.
        + "".join(
            f"\n(allow file-read-metadata {_paths(tuple(path.parents), 'literal')})"
            for path in (*dependencies, work)
        )
    )
    (work / "profile.sb").write_text(
        f"""(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write* {_paths(writes, "subpath")} (literal "/dev/null") (literal "/dev/tty"))
{reads}
(deny mach-lookup)
(deny job-creation)
""",
        encoding="utf-8",
    )
    path = f"{work}/bin:{trial_path if trial else TRIAGE_PATH}"
    shell_env = {"HOME": str(home), "PATH": path, "LANG": LANG}
    if trial:
        shell_env["TMPDIR"] = str(home)
    # Claude appends a directory-reporting redirect. It belongs outside the trial.
    python = "" if trial else " PYTHONDONTWRITEBYTECODE=1"
    _script(
        work / "fence",
        f"""#!/bin/bash
set -o pipefail
{SANDBOX} -f {shlex.quote(str(work / "profile.sb"))} /usr/bin/env -i HOME={shlex.quote(str(home))} TMPDIR={shlex.quote(str(home))} \\
\tPATH={shlex.quote(path)}{python} LANG={LANG} \\
\t/bin/bash -c "${{1% && pwd -P >| *}}" 2>&1 | /bin/cat
""",
    )
    _script(
        work / "probe",
        """#!/bin/bash
if /bin/ls /Users >/dev/null 2>&1; then
\techo "TRIAGE_NOT_FENCED: this command runs only inside the sandbox" >&2
\texit 1
fi
exec "$@"
""",
    )
    # The Codex transport keeps its login and network. Its tools use the native
    # filesystem permissions, with approvals and integration tools disabled.
    grants = {":minimal": "read", "/opt/homebrew": "read"}
    if toolchain:
        grants[toolchain] = "read"
    for path in (
        "/tmp",
        "/private/tmp",
        "/private/var/folders",
        "/System/Volumes",
    ):
        grants[path] = "deny"
    grants[str(work)] = "read"
    if trial:
        grants.update({str(path): "read" for path in (*SYSTEM_READS, *dependencies)})
        grants.update({str(path): "write" for path in writes})
    else:
        shell_env["PATH"] = f"{work}/bin:/opt/homebrew/bin:/usr/bin:/bin"

    def table(entries: dict[str, str]) -> str:
        return ",".join(
            f"{_literal(key)}={_literal(value)}" for key, value in entries.items()
        )

    configuration = [
        "-c",
        "approval_policy=never",
        "-c",
        "web_search=disabled",
        "-c",
        "project_doc_max_bytes=0",
        "-c",
        "allow_login_shell=false",
        "-c",
        "default_permissions=reader",
        "-c",
        "permissions.reader.filesystem={" + table(grants) + "}",
        "-c",
        'shell_environment_policy={inherit="none",set={' + table(shell_env) + "}}",
    ]
    if trial:
        configuration.extend(("-c", "permissions.reader.network.enabled=false"))
    config = shlex.join(configuration)
    # Starting above the review repo keeps its project config out of the transport.
    cwd = work if trial else repo
    probe = (
        f"""if [[ ${{1-}} == --probe ]]; then
    shift
    cd -- {shlex.quote(str(cwd))}
    exec "$binary" sandbox -P reader {config} -- /usr/bin/env -i {shlex.join([f"{key}={value}" for key, value in shell_env.items()])} "$@"
fi
"""
        if trial
        else ""
    )
    _script(
        work / "second-reader",
        f"""#!/bin/bash
# Usage: second-reader <codex binary> <model> <effort> <answer file> [codex options] <question
set -euo pipefail
binary=$1
shift
flags=(--ignore-user-config --ignore-rules {config})
{probe}run=("$binary" exec --model "$1" -c "model_reasoning_effort=$2" --output-last-message "$3")
shift 3
PLUMBRULE_DELEGATED_SESSION=1 exec "${{run[@]}}" --cd {shlex.quote(str(cwd))}{" --skip-git-repo-check" if trial else ""} "${{flags[@]}}" \\
\t--no-subagents --disable multi_agent_v2 --disable apps --disable plugins --disable hooks \\
\t--disable image_generation --disable browser_use --disable computer_use "$@" -
""",
    )


if __name__ == "__main__":
    toolchain = subprocess.run(
        ["/usr/bin/xcode-select", "-p"], capture_output=True, text=True, check=False
    ).stdout.strip()
    install(Path(sys.argv[1]), toolchain=toolchain)
