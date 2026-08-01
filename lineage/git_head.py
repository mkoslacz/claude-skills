"""Git-bound code-head identity for the lean root.

The manifest era named a tree by walking every file into a canonical manifest;
its digest changed on any write, which is why the carry-forward machinery and
the snapshot ritual existed at the scale they did.  The lean root instead
binds an observation to **a plain git commit SHA on a clean working tree**:

* ``head`` is ``git:<commit-sha>`` — the commit checked out when the document
  was written;
* ``tree`` is ``git-tree:<tree-sha>`` — that commit's tree object;
* ``content_digest`` is a sha256 over the canonical ``{git_head, git_tree}``
  pair, satisfying the schema's content field with a value any host can
  re-derive from the commit alone.

Both ref forms were always admitted by :mod:`lineage.schema`
(``GIT_PATTERN`` / ``GIT_TREE_PATTERN``); the cutover merely makes them the
forms this toolkit emits.

A dirty tree is refused, not snapshotted: an observation of uncommitted state
names no revision anyone can return to, so the stale-head guarantee would be
fiction.  This is the write-time half of stale-head detection — the graph-side
half (``STALE_CODE_HEAD`` raised against ``current_refs``) lives in the
projection handlers and is unchanged.

Everything here shells out to the local ``git`` — no network, stdlib only.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from typing import Any

from .schema import canonical_json, sha256


class GitHeadError(ValueError):
    """The working tree cannot supply a clean, pinned git head."""


# These are local metadata reads; ten seconds tolerates a briefly contended
# filesystem while still bounding a wedged Git process or credential prompt.
_GIT_TIMEOUT_SECONDS = 10
_QUOTED_HOST_PATH = re.compile(r"(?<=['\"])(?:(?:[A-Za-z]:)?[\\/])[^'\"]+")
_HOST_PATH = re.compile(r"(?<![A-Za-z0-9_])(?:(?:[A-Za-z]:)?[\\/])[^\s'\":]+")
_REPOSITORY_SELECTING_GIT_ENVIRONMENT_KEYS = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
)


def _isolated_git_environment() -> dict[str, str]:
    """Keep the caller environment except Git's repository selectors.

    ``git -C`` does not win over inherited ``GIT_DIR`` / ``GIT_WORK_TREE`` /
    ``GIT_INDEX_FILE`` / ``GIT_COMMON_DIR``.  Passing those through would let
    a hook or wrapper bind an admission to another repository.  Everything
    else, including ``HOME`` and ``PATH``, remains intact: Git and its local
    helpers retain the normal host environment while the repository identity
    stays attached to the explicit ``-C`` root.
    """

    environment = dict(os.environ)
    for key in _REPOSITORY_SELECTING_GIT_ENVIRONMENT_KEYS:
        environment.pop(key, None)
    return environment


def _git_subcommand(args: tuple[str, ...]) -> str:
    return args[0] if args else "-"


def _git_argument(args: tuple[str, ...]) -> str:
    return args[1] if len(args) > 1 else "-"


def _bounded_stderr(stderr: str | bytes | None) -> str:
    """Keep one actionable Git diagnostic without exposing host paths."""

    if isinstance(stderr, bytes):
        stderr = stderr.decode("utf-8", errors="replace")
    if not isinstance(stderr, str):
        return "-"
    line = next((item.strip() for item in stderr.splitlines() if item.strip()), "-")
    line = _QUOTED_HOST_PATH.sub("<path>", line)
    return _HOST_PATH.sub("<path>", line)[:160]


def _git(root: Path | str, *args: str) -> str:
    subcommand = _git_subcommand(args)
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,
            timeout=_GIT_TIMEOUT_SECONDS,
            env=_isolated_git_environment(),
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise GitHeadError(f"GIT_TIMEOUT:{subcommand}") from exc
    except OSError as exc:
        raise GitHeadError("GIT_UNAVAILABLE") from exc
    if completed.returncode != 0:
        raise GitHeadError(
            "GIT_HEAD_UNAVAILABLE:"
            f"{subcommand}:{_git_argument(args)}:{_bounded_stderr(completed.stderr)}"
        )
    return completed.stdout.strip()


def git_content_digest(head_sha: str, tree_sha: str) -> str:
    """The derivable content digest of a clean checkout at one commit."""

    return sha256({"git_head": f"git:{head_sha}", "git_tree": f"git-tree:{tree_sha}"})


def current_git_ref_set(
    root: Path | str, *, repo_id: str, component: str
) -> list[dict[str, Any]]:
    """Read the clean working tree's identity as a one-ref V4 ref set.

    Refuses a dirty tree (``GIT_TREE_DIRTY:<n>`` with the count of pending
    paths) and a root that is not a git checkout.  Untracked and modified
    paths count equally: either one makes the tree differ from the commit the
    ref would name.
    """

    head_sha = _git(root, "rev-parse", "HEAD")
    tree_sha = _git(root, "rev-parse", "HEAD^{tree}")
    status = _git(root, "status", "--porcelain")
    if status:
        raise GitHeadError(f"GIT_TREE_DIRTY:{len(status.splitlines())}")
    return [
        {
            "repo_id": repo_id,
            "component": component,
            "head": f"git:{head_sha}",
            "tree": f"git-tree:{tree_sha}",
            "content_digest": git_content_digest(head_sha, tree_sha),
        }
    ]


def require_ref_set_matches_git(
    root: Path | str, ref_set: Any, *, repo_id: str
) -> None:
    """Refuse a stated source ref set that does not describe this checkout.

    The check a dedicated writer runs immediately before admission: the graph
    can validate a ref's *shape*, but only the host can say whether the stated
    commit is what is actually checked out here, and whether the tree is
    clean.  One ref per repository component is compared; a ref set naming a
    repository this root is not a checkout of cannot be verified here and is
    refused rather than trusted.
    """

    if not isinstance(ref_set, list) or not ref_set:
        raise GitHeadError("GIT_REF_SET_REQUIRED")
    for ref in ref_set:
        if not isinstance(ref, dict):
            raise GitHeadError("GIT_REF_SET_REQUIRED")
        if ref.get("repo_id") != repo_id:
            raise GitHeadError("SOURCE_REF_SET_REPOSITORY_MISMATCH")
    head_sha = _git(root, "rev-parse", "HEAD")
    tree_sha = _git(root, "rev-parse", "HEAD^{tree}")
    status = _git(root, "status", "--porcelain")
    if status:
        raise GitHeadError(f"GIT_TREE_DIRTY:{len(status.splitlines())}")
    expected = {
        "head": f"git:{head_sha}",
        "tree": f"git-tree:{tree_sha}",
        "content_digest": git_content_digest(head_sha, tree_sha),
    }
    for ref in ref_set:
        for field, value in expected.items():
            if ref.get(field) != value:
                raise GitHeadError(
                    f"SOURCE_HEAD_STALE:{field}:{ref.get(field)}:{value}"
                )


def canonical_ref_json(ref_set: list[dict[str, Any]]) -> str:
    """Canonical JSON of a ref set, for receipts and error payloads."""

    return canonical_json(ref_set)
