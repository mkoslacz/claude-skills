"""The old and the new version of a repository on its own real data, before verification.

A repository may commit one command that shows how two versions of it differ on the data
people really use. `wave_driver.py close-round --final` runs it once over the round's
base and the integrated head; the verifier then accounts for every difference. Tests
answer what somebody thought to ask; this answers what changed.

The list may hold private data, so it stays inside the repository's own `.git`, where no
`git add` finds it, and the cycle's documents name a difference only by its number and in
the verifier's own words. A comparison that cannot run stops nothing: it is said to the verifier instead.
"""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import subprocess
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from tools.worker_terminal_record import INTEGRATION_BOUNDARY

DECLARATION = ".plumbrule/version-comparison.json"
SCHEMA = "plumbrule-version-comparison-v1"
RESULT_SCHEMA = "version-comparison-v1"
RESULT_NAME = "version-comparison.json"
LIST_NAME = "version-comparison.txt"
STEP = "version-comparison"
LABEL = "Version comparison"
#: Reports and records of the cycle are committed after the comparison; they change no code.
_PRODUCT = tuple(f":(exclude){path}" for path in INTEGRATION_BOUNDARY)


def declared(root: Path, commit: str) -> bool:
    """Whether ``commit`` holds the declaration, readable or not."""
    shown = subprocess.run(
        ["git", "-C", str(root), "cat-file", "-e", f"{commit}:{DECLARATION}"],
        capture_output=True,
        check=False,
    )
    return shown.returncode == 0


def run(
    *,
    root: Path,
    old: str,
    new: str,
    old_tree: Callable[[], Path],
    new_tree: Path,
    directory: Path,
    environment: Mapping[str, str],
    consent: bool,
) -> dict[str, Any]:
    """Compare ``old`` with ``new``; keep the list and its record in ``directory``.

    The command is the one ``old`` declares, so the round never chooses it, and gets the
    paths of both checkouts as its last two arguments. Each line it prints is one
    difference; exit 0 says the comparison was made, whatever it found.
    """
    from tools import round_evidence

    record: dict[str, Any] = {"schema": RESULT_SCHEMA, "old": old, "new": new}
    listed: list[str] = []
    try:
        gate = round_evidence.integration_gate(root, old, DECLARATION, SCHEMA)
        if gate is None:
            raise ValueError(f"{old[:12]} declares none")
        if not consent:
            raise ValueError(
                "running the project's own command needs PLUMBRULE_ALLOW_PROJECT_GATE=1"
            )
        record["command"] = list(gate.argv)
        lock = Path(__file__).with_name("host_gate_lock.py")
        done = subprocess.run(
            [
                *(sys.executable, str(lock), "run", "--lock-class", gate.lock_class),
                *("--", *gate.argv, str(old_tree()), str(new_tree)),
            ],
            cwd=new_tree,
            env=dict(environment),
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        )
        (directory / f"{STEP}.err").write_text(done.stderr, encoding="utf-8")
        if done.returncode:
            raise ValueError(
                f"{shlex.join(gate.argv)} exited {done.returncode}; its errors are in "
                f"{directory / f'{STEP}.err'}"
            )
        listed = [line for line in done.stdout.splitlines() if line.strip()]
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        record["not_run"] = str(error)
    text = "".join(f"D{number}\t{line}\n" for number, line in enumerate(listed, 1))
    (directory / LIST_NAME).write_text(text, encoding="utf-8")
    record |= {
        "differences": len(listed),
        "list": str(directory / LIST_NAME),
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
    }
    (directory / RESULT_NAME).write_text(
        json.dumps(record, indent=1) + "\n", encoding="utf-8"
    )
    return record


def private_directory(root: Path, run_id: str) -> Path:
    """Where the list of one run is kept: a folder Git never lists, stages or commits.

    ``run_id`` may be a whole path, and one joined as it stands would lead out of `.git`.
    """
    shown = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--absolute-git-dir"],
        capture_output=True,
        text=True,
        check=True,
    )
    name = re.sub(r"[^\w-]+", "_", run_id)[-60:]
    digest = hashlib.sha256(run_id.encode()).hexdigest()[:12]
    directory = Path(shown.stdout.strip()) / f"plumbrule-{STEP}" / f"{name}-{digest}"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def load(path: Path, root: Path, head: str, base: str | None) -> dict[str, Any]:
    """The record a close wrote. One that cannot be read, or that compared other versions
    than this round's, says so to the verifier instead of a result.

    ``head`` is what the verifier judges. The round began at ``base``, as its launch
    records say; without them nothing shows which old version was the right one.
    """

    def git(*arguments: str) -> bool:
        done = subprocess.run(
            ["git", "-C", str(root), *arguments], capture_output=True, check=False
        )
        return done.returncode == 0

    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        old, new = str(record["old"]), str(record["new"])
        reason = record.get("not_run")
        if base is None:
            reason = "no launch record says at which commit this round began"
        elif not (
            old == base
            and git("merge-base", "--is-ancestor", old, new)
            and git("merge-base", "--is-ancestor", new, head)
            and git("diff", "--quiet", new, head, "--", ".", *_PRODUCT)
        ):
            reason = (
                f"{path} compared {old[:12]} with {new[:12]}, not this round's code"
            )
        if not reason:
            return {**record, "differences": int(record["differences"])}
    except (OSError, ValueError, KeyError, TypeError) as error:
        reason = f"{path}: {error}"
    return {"new": head, "differences": 0, "not_run": str(reason)}


def summary(record: Mapping[str, Any]) -> str:
    """One line for the step table, without a word of the compared data."""
    if reason := record.get("not_run"):
        return f"WARNING: the versions were not compared: {reason}"
    return (
        f"{record['differences']} difference(s) between {record['old'][:12]} and "
        f"{record['new'][:12]} in {record['list']}"
    )


def question(record: Mapping[str, Any]) -> dict[str, Any]:
    """What the verifier's envelope carries: the record and the two answers it owes."""
    new = str(record["new"])[:12]
    account = (
        "say that the versions were not compared and why"
        if record.get("not_run")
        else "every number of `list` (`D1`, or a range `D3-D9` of one kind): `intended` "
        "and the card it comes from, or `defect` and its `IV-nn` row; say in your own "
        "words what changed and never copy the compared content, which may be private; "
        "`none` when the list is empty"
    )
    return {
        **record,
        "answer": [
            f"- **{LABEL} {new}:** {account}",
            f"- **Lost behaviour {new}:** what the old version did and the new one no "
            "longer does, also where the comparison does not reach, each with its "
            "evidence and verdict, or `none` with what you compared",
        ],
    }


def unaccounted(record: Mapping[str, Any], report: str) -> str:
    """What the verifier's report leaves out, as a warning; empty when nothing."""
    if not record or record.get("not_run"):
        return ""
    lines = report.splitlines()
    start = next(
        (n for n, line in enumerate(lines) if f"**{LABEL}" in line), len(lines)
    )
    said = lines[start : start + 1]
    for line in lines[start + 1 :]:
        if re.match(r"- \*\*|#{1,6} ", line):
            break
        said.append(line)
    text = "\n".join(said)
    count = int(record["differences"])
    named: set[int] = set()
    for first, last in re.findall(r"\bD(\d+)(?:[-–]D(\d+))?\b", text):
        named |= set(range(int(first), min(int(last or first), count) + 1))
    missing = [n for n in range(1, count + 1) if n not in named]
    if said and not missing:
        return ""
    return (
        f"WARNING: the report accounts for no {LABEL.lower()}"
        if not said
        else f"WARNING: the report does not account for {', '.join(f'D{n}' for n in missing[:20])}"
        + (f" and {len(missing) - 20} more" if len(missing) > 20 else "")
    ) + f" of {record['list']}"
