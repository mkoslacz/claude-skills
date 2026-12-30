"""The one owner of lifecycle path types and of the conversion between them.

A `LifecycleRef` is a folded identity: `docs/audits/x.md` names the same artifact
whichever root holds it. A `PhysicalPath` is the repository-relative POSIX spelling
that exists on disk or in Git. Only this module constructs either type, so mypy
refuses a folded identity where a Git, history or content read wants a real path.

A leaf: it loads `references/finding_guard.py` itself and imports no `tools`
module, so every `tools` module can import it, and the guardian's copied launcher
is not broken by it.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import NewType

LifecycleRef = NewType("LifecycleRef", str)
PhysicalPath = NewType("PhysicalPath", str)

# `finding_guard.ARTIFACT_KINDS` under the bare root, and `finding_guard.TOOLKIT_ROOT`.
ARTIFACT_ROOTS = ("docs/audits/", "docs/impl-guides/")
TOOLKIT_ROOT = "docs/plumbrule/"


class LifecyclePathError(ValueError):
    """A value resolves to no spelling, or to more than one."""

    def __init__(
        self,
        value: str,
        candidates: tuple[PhysicalPath, ...],
        present: tuple[PhysicalPath, ...],
    ) -> None:
        self.value = value
        #: Every spelling tried, the exact one first.
        self.candidates = candidates
        #: The spellings that exist, in the order of ``candidates``.
        self.present = present
        super().__init__(f"artifact path {value!r} resolves to {len(present)} files")


class AbsentArtifact(LifecyclePathError):
    """No spelling of the value exists."""


class AmbiguousArtifact(LifecyclePathError):
    """The identity exists under both artifact roots."""


class GitReadFailed(RuntimeError):
    """A Git read exited non-zero; its status and stderr are the caller's to word."""

    def __init__(self, argv: Sequence[str], returncode: int, detail: str) -> None:
        self.argv = tuple(argv)
        self.returncode = returncode
        self.detail = detail
        super().__init__(f"{' '.join(argv)}: exit {returncode}: {detail}")


@lru_cache(maxsize=1)
def _guard() -> ModuleType:
    path = Path(__file__).resolve().parents[1] / "references" / "finding_guard.py"
    spec = importlib.util.spec_from_file_location("_draft_finding_guard", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def canonical_ref(value: str) -> LifecycleRef:
    """The lifecycle reader's identity, for comparisons, sets and digests."""
    return LifecycleRef(str(_guard()._canonical_artifact_path(value)))


def toolkit_root_spelling(ref: str) -> str:
    """A bare artifact spelling moved under `docs/plumbrule/`; any other ``ref`` as is.

    Outside this module only a legacy open-set digest reads it: a spelling, never a
    path that exists.
    """
    if ref.startswith(ARTIFACT_ROOTS):
        return TOOLKIT_ROOT + ref.removeprefix("docs/")
    return ref


def _candidates(value: str) -> tuple[PhysicalPath, ...]:
    """The exact spelling first, then the identity's spelling under either root."""
    identity = canonical_ref(value)
    return tuple(
        PhysicalPath(spelling)
        for spelling in dict.fromkeys(
            (value, identity, toolkit_root_spelling(identity))
        )
    )


def _resolved(
    value: str, candidates: tuple[PhysicalPath, ...], present: Sequence[PhysicalPath]
) -> PhysicalPath:
    if len(present) == 1:
        return present[0]
    refusal = AmbiguousArtifact if present else AbsentArtifact
    raise refusal(value, candidates, tuple(present))


def physical_path(root: Path, value: str) -> PhysicalPath:
    """The one spelling of ``value`` that is a file under ``root``."""
    candidates = _candidates(value)
    present = [path for path in candidates if (root / path).is_file()]
    return _resolved(value, candidates, present)


def _git_text(root: Path, *arguments: str) -> str:
    argv = ["git", "-C", str(root), *arguments]
    result = subprocess.run(argv, capture_output=True, text=True, check=False)
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise GitReadFailed(argv, result.returncode, detail)
    return result.stdout.strip()


def _modes(
    root: Path, commit: str, candidates: tuple[PhysicalPath, ...]
) -> dict[PhysicalPath, str]:
    # One `ls-tree` answers every candidate; a name it was not asked for sends each
    # candidate back to its own listing.
    listed = _git_text(root, "ls-tree", "-z", commit, "--", *candidates)
    entries = {
        name: meta
        for record in listed.split("\0")
        if record
        for meta, _, name in [record.partition("\t")]
    }
    if not entries.keys() <= set(candidates):
        entries = {
            path: _git_text(root, "ls-tree", commit, "--", path) for path in candidates
        }
    return {path: entries[path].split()[0] for path in candidates if entries.get(path)}


def committed_modes(root: Path, commit: str, value: str) -> dict[PhysicalPath, str]:
    """Each spelling of ``value`` present at ``commit``, exact first, with its Git mode."""
    return _modes(root, commit, _candidates(value))


@lru_cache(maxsize=256)
def committed_regular_path(root: Path, commit: str, value: str) -> PhysicalPath:
    """The one regular Git blob that ``value`` names at ``commit``, else a ValueError."""
    try:
        modes = committed_modes(root, commit, value)
    except GitReadFailed as failure:
        raise ValueError(
            f"source: exit {failure.returncode}: {failure.detail}"
        ) from None
    if not all(mode in {"100644", "100755"} for mode in modes.values()):
        raise ValueError("source must be a regular Git blob")
    if len(modes) != 1:
        raise ValueError(f"source has missing or ambiguous physical identity: {value}")
    return next(iter(modes))


def committed_physical_path(root: Path, commit: str, value: str) -> PhysicalPath:
    """The one spelling of ``value`` that Git holds at ``commit``."""
    candidates = _candidates(value)
    return _resolved(value, candidates, list(_modes(root, commit, candidates)))


def blob_at(root: Path, commit: str, path: PhysicalPath) -> bytes:
    """The bytes `git show <commit>:<path>` prints."""
    argv = ["git", "-C", str(root), "show", f"{commit}:{path}"]
    result = subprocess.run(argv, capture_output=True, check=False)
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise GitReadFailed(argv, result.returncode, detail)
    return result.stdout


def history(
    root: Path, head: str, path: PhysicalPath
) -> list[tuple[str, PhysicalPath]]:
    """``(commit, path at that commit)`` for every commit touching ``path``, oldest first.

    `--follow` walks forward only; with `--reverse` Git drops the history beyond
    a rename. `-M100%` follows exact moves, including lifecycle root migrations.
    A copy starts a new history. A merge lists what it brings in against its
    first parent, and paths stay unquoted. Git 2.56 also lists
    commits of a merged branch that touch only other files, so an entry counts
    only where it names the path followed so far.
    """
    listed = _git_text(
        root,
        "-c",
        "core.quotePath=false",
        "log",
        "--follow",
        "-M100%",
        "--diff-merges=first-parent",
        "--format=%x00%H",
        "--name-status",
        head,
        "--",
        path,
    )
    entries = []
    for chunk in listed.split("\0"):
        commit, *lines = [line for line in chunk.splitlines() if line] or [""]
        for change, *names in (line.split("\t") for line in lines):
            if names[-1] == path:
                entries.append((commit, path))
                if change == "C100":
                    return entries[::-1]
                if change == "R100":
                    path = PhysicalPath(names[0])
                break
    return entries[::-1]


def read_artifact(
    root: Path,
    path: PhysicalPath,
    *,
    encoding: str | None = None,
    errors: str | None = None,
) -> str:
    """`Path.read_text` of the file, universal newlines and the caller's decoding."""
    return (root / path).read_text(encoding=encoding, errors=errors)


def read_artifact_bytes(root: Path, path: PhysicalPath) -> bytes:
    """`Path.read_bytes` of the file."""
    return (root / path).read_bytes()
