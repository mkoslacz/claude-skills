#!/usr/bin/env python3
"""Validate a protected worker commit against its canonical launch brief."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from execution_contract import (
    MAX_JSON_INPUT_BYTES,
    ContractError,
    canonical_json,
    derive_workstream_handoff_policy,
    load_json,
    validate_workstream_handoff,
)


FULL_COMMIT_PATTERN = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
PROTECTED_TAG_PATTERN = re.compile(
    r"refs/tags/(impl-save/[A-Z][A-Z0-9_-]{0,31}-(?:[0-9a-f]{40}|[0-9a-f]{64}))\Z"
)
PROTECTED_TAG_NAME_PATTERN = re.compile(
    r"impl-save/[A-Z][A-Z0-9_-]{0,31}-(?P<commit>[0-9a-f]{40}|[0-9a-f]{64})\Z"
)
MAX_GITDIR_FILE_BYTES = 4 * 1024


@dataclass(frozen=True)
class RepositoryBinding:
    """One filesystem-bound worktree and the Git directory that owns it."""

    work_tree: Path
    git_dir: Path


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse a repository, one canonical brief, and one protected commit locator."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--worker-brief", type=Path, required=True)
    parser.add_argument("--handoff", type=Path, required=True)
    parser.add_argument(
        "--protected-ref",
        required=True,
        help="full commit hash or refs/tags/impl-save/<workstream>-<full commit hash>",
    )
    return parser.parse_args(argv)


def _git_transport(
    repository: RepositoryBinding, *arguments: str
) -> subprocess.CompletedProcess[bytes]:
    """Run one sterile Git subprocess bound to the physical worktree."""

    return subprocess.run(
        [
            "git",
            "--no-pager",
            "--no-lazy-fetch",
            "--no-replace-objects",
            "--git-dir",
            str(repository.git_dir),
            "--work-tree",
            str(repository.work_tree),
            *arguments,
        ],
        capture_output=True,
        check=False,
        cwd=repository.work_tree,
        env={
            **{
                key: value
                for key, value in os.environ.items()
                if not key.startswith("GIT_")
            },
            "GIT_TERMINAL_PROMPT": "0",
            # Git's repository-local info/grafts otherwise changes ancestry even
            # after the inherited environment has been stripped.
            "GIT_GRAFT_FILE": os.devnull,
            # Resolve the Git executable through system directories only; the
            # caller-controlled PATH is outside this gate's trust boundary.
            "PATH": os.defpath,
        },
    )


def _git(
    repository: RepositoryBinding, *arguments: str
) -> subprocess.CompletedProcess[bytes]:
    """Run a read-only Git command through the immutable repository binding."""

    return _git_transport(repository, *arguments)


def _read_git_path_file(path: Path, label: str, *, prefix: str = "") -> Path:
    """Read one bounded, standard Git path file without repairing its spelling."""

    try:
        payload = path.read_bytes()
    except OSError as error:
        raise ContractError(
            f"{label}: unavailable: could not read Git path file"
        ) from error
    if not payload or len(payload) > MAX_GITDIR_FILE_BYTES:
        raise ContractError(f"{label}: malformed: invalid Git path file size")
    try:
        rendered = payload.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ContractError(
            f"{label}: malformed: Git path file is not UTF-8"
        ) from error
    if not rendered.endswith("\n") or rendered.count("\n") != 1 or "\r" in rendered:
        raise ContractError(f"{label}: malformed: Git path file must contain one line")
    value = rendered[:-1]
    if prefix:
        if not value.startswith(prefix):
            raise ContractError(f"{label}: malformed: missing {prefix!r} prefix")
        value = value[len(prefix) :]
    if not value or value != value.strip() or "\x00" in value:
        raise ContractError(f"{label}: malformed: invalid Git path")
    return Path(value)


def _resolve_git_path(path: Path, value: Path, label: str) -> Path:
    """Resolve a Git-owned path relative to its pointer file when needed."""

    target = value if value.is_absolute() else path.parent / value
    try:
        resolved = target.resolve(strict=True)
    except OSError as error:
        raise ContractError(
            f"{label}: unavailable: referenced Git path is missing"
        ) from error
    return resolved


def _physical_git_dir(candidate: Path) -> Path:
    """Bind a candidate worktree to its own `.git` directory by filesystem data."""

    marker = candidate / ".git"
    try:
        marker.lstat()
    except OSError as error:
        raise ContractError("repository: unavailable: missing .git marker") from error
    if marker.is_symlink():
        raise ContractError("repository: malformed: .git marker must not be a symlink")
    if marker.is_dir():
        try:
            return marker.resolve(strict=True)
        except OSError as error:
            raise ContractError(
                "repository: unavailable: .git directory disappeared"
            ) from error
    if not marker.is_file():
        raise ContractError(
            "repository: malformed: .git marker must be a directory or file"
        )

    git_dir = _resolve_git_path(
        marker,
        _read_git_path_file(marker, "repository.gitdir", prefix="gitdir: "),
        "repository.gitdir",
    )
    if not git_dir.is_dir():
        raise ContractError(
            "repository.gitdir: malformed: referenced Git path is not a directory"
        )
    inverse = git_dir / "gitdir"
    if inverse.exists() or inverse.is_symlink():
        inverse_marker = _resolve_git_path(
            inverse,
            _read_git_path_file(inverse, "repository.gitdir", prefix=""),
            "repository.gitdir",
        )
        if not inverse_marker.is_file():
            raise ContractError(
                "repository.gitdir: malformed: linked-worktree marker is not a file"
            )
        try:
            expected_marker = marker.resolve(strict=True)
        except OSError as error:
            raise ContractError(
                "repository: unavailable: .git marker disappeared"
            ) from error
        if inverse_marker != expected_marker:
            raise ContractError(
                "repository.gitdir: malformed: linked-worktree marker does not bind to candidate"
            )
    elif (git_dir / "commondir").exists() or (git_dir / "commondir").is_symlink():
        raise ContractError(
            "repository.gitdir: malformed: linked-worktree Git directory lacks its marker"
        )
    return git_dir


def _decode(value: bytes, label: str) -> str:
    try:
        return value.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ContractError(f"{label}: malformed: Git output is not UTF-8") from error


def repository_root(path: Path) -> RepositoryBinding:
    """Resolve and validate the physical worktree selected by the caller."""

    try:
        candidate = path.resolve(strict=True)
    except OSError as error:
        raise ContractError("repository: unavailable: path does not exist") from error
    if not candidate.is_dir():
        raise ContractError("repository: malformed: must be an existing directory")
    repository = RepositoryBinding(candidate, _physical_git_dir(candidate))
    completed = _git(repository, "rev-parse", "--is-inside-work-tree")
    if completed.returncode != 0:
        raise ContractError("repository: unavailable: must be inside a Git worktree")
    if _decode(completed.stdout, "repository").strip() != "true":
        raise ContractError("repository: unavailable: must be inside a Git worktree")
    completed = _git(repository, "rev-parse", "--git-dir")
    if completed.returncode != 0:
        raise ContractError("repository: unavailable: could not inspect Git directory")
    try:
        observed_git_dir = Path(
            _decode(completed.stdout, "repository").strip()
        ).resolve(strict=True)
    except OSError as error:
        raise ContractError(
            "repository: unavailable: Git directory disappeared"
        ) from error
    if observed_git_dir != repository.git_dir:
        raise ContractError(
            "repository: malformed: Git directory does not equal the physical .git binding"
        )
    completed = _git(repository, "rev-parse", "--show-toplevel")
    if completed.returncode != 0:
        raise ContractError("repository: unavailable: could not inspect Git worktree")
    try:
        root = Path(_decode(completed.stdout, "repository").strip()).resolve(
            strict=True
        )
    except OSError as error:
        raise ContractError("repository: unavailable: Git root disappeared") from error
    if root != candidate:
        raise ContractError(
            "repository: malformed: Git worktree does not equal the supplied directory"
        )
    return repository


def _canonical_worker_brief(path: Path) -> object:
    """Read only the exact canonical JSON emitted by ``worker_brief.py``."""

    try:
        with path.open("rb") as handle:
            payload = handle.read(MAX_JSON_INPUT_BYTES + 1)
    except OSError as error:
        raise ContractError(
            f"worker_brief: unavailable: could not read {path}"
        ) from error
    if len(payload) > MAX_JSON_INPUT_BYTES:
        raise ContractError(
            f"worker_brief: malformed: exceeds {MAX_JSON_INPUT_BYTES} UTF-8 bytes"
        )
    try:
        rendered = payload.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ContractError("worker_brief: malformed: is not UTF-8 JSON") from error
    if rendered.endswith("\n"):
        rendered = rendered[:-1]
    try:
        parsed = json.loads(rendered)
    except json.JSONDecodeError as error:
        raise ContractError(
            f"worker_brief: malformed: invalid JSON: {error.msg}"
        ) from error
    if canonical_json(parsed) != rendered:
        raise ContractError(
            "worker_brief: brief_mismatch: must be exact canonical JSON emitted by "
            "worker_brief.py"
        )
    return parsed


def protected_commit(repository: RepositoryBinding, protected_ref: str) -> str:
    """Resolve only an unambiguous full hash or a protected tag bound to it."""

    if (
        not protected_ref
        or protected_ref != protected_ref.strip()
        or "\x00" in protected_ref
    ):
        raise ContractError("protected_ref: malformed: must be a trimmed Git locator")
    tag_match = PROTECTED_TAG_PATTERN.fullmatch(protected_ref)
    if not FULL_COMMIT_PATTERN.fullmatch(protected_ref) and tag_match is None:
        raise ContractError(
            "protected_ref: malformed: use a full commit hash or an explicit "
            "refs/tags/impl-save/<workstream>-<full commit hash>"
        )
    completed = _git(repository, "rev-parse", "--verify", f"{protected_ref}^{{commit}}")
    if completed.returncode != 0:
        raise ContractError("protected_ref: unavailable: does not resolve to a commit")
    commit = _decode(completed.stdout, "protected_ref").strip()
    if not FULL_COMMIT_PATTERN.fullmatch(commit):
        raise ContractError(
            "protected_ref: malformed: Git did not return a full commit hash"
        )
    if tag_match is None and protected_ref != commit:
        raise ContractError(
            "protected_ref: malformed: commit input must equal Git's full object hash"
        )
    tags = _git(repository, "tag", "--points-at", commit)
    if tags.returncode != 0:
        raise ContractError(
            "protected_ref: unavailable: could not inspect protection tags"
        )
    protected_tags = []
    for tag in _decode(tags.stdout, "protected_ref").splitlines():
        match = PROTECTED_TAG_NAME_PATTERN.fullmatch(tag)
        if match is not None and match.group("commit") == commit:
            protected_tags.append(tag)
    if not protected_tags:
        raise ContractError(
            "protected_ref: unprotected_commit: commit needs an equal impl-save protection tag"
        )
    if tag_match is not None:
        expected_tag = tag_match.group(1)
        if expected_tag not in protected_tags:
            raise ContractError(
                "protected_ref: unprotected_commit: explicit tag suffix must equal its commit"
            )
    return commit


def verify_base(repository: RepositoryBinding, base_commit: str, commit: str) -> None:
    """Require the protected commit to descend from its same-brief expected base."""

    completed = _git(repository, "merge-base", "--is-ancestor", base_commit, commit)
    if completed.returncode == 0:
        return
    if completed.returncode == 1:
        raise ContractError(
            "handoff.base_evidence.git_commit: stale_base: protected commit is not a "
            "descendant of the canonical worker-brief base"
        )
    raise ContractError(
        "handoff.base_evidence.git_commit: stale_base: could not verify canonical "
        "worker-brief base"
    )


def resolved_base_commit(repository: RepositoryBinding, base_commit: str) -> str:
    """Resolve the brief's Git spelling once before every same-commit check."""

    completed = _git(repository, "rev-parse", "--verify", f"{base_commit}^{{commit}}")
    if completed.returncode != 0:
        raise ContractError(
            "handoff.base_evidence.git_commit: stale_base: canonical worker-brief "
            "base is unavailable"
        )
    resolved = _decode(completed.stdout, "handoff.base_evidence.git_commit").strip()
    if not FULL_COMMIT_PATTERN.fullmatch(resolved):
        raise ContractError(
            "handoff.base_evidence.git_commit: stale_base: Git did not resolve a full base"
        )
    return resolved


def changed_files(
    repository: RepositoryBinding, base_commit: str, commit: str
) -> list[str]:
    """Derive the protected commit's complete, lexical file list inside the gate."""

    completed = _git(
        repository,
        "diff",
        "--no-ext-diff",
        "--name-only",
        "-z",
        "--no-renames",
        base_commit,
        commit,
    )
    if completed.returncode != 0:
        raise ContractError(
            "repository.diff: unavailable: could not inspect protected commit"
        )
    payload = completed.stdout
    if payload and not payload.endswith(b"\x00"):
        raise ContractError("repository.diff: malformed: expected NUL-delimited paths")
    raw_paths = [] if not payload else payload[:-1].split(b"\x00")
    paths = [_decode(path, "repository.diff") for path in raw_paths]
    if len(set(paths)) != len(paths):
        raise ContractError("repository.diff: malformed: repeated changed path")
    return sorted(paths)


def main(argv: list[str] | None = None) -> int:
    """Fail closed before merge without writing Git state, lineage, or a receipt."""

    args = parse_args(argv or sys.argv[1:])
    try:
        repository = repository_root(args.repository)
        brief = _canonical_worker_brief(args.worker_brief)
        policy = derive_workstream_handoff_policy(brief)
        base = policy["base"]
        assert isinstance(base, dict)
        base_commit = base["git_commit"]
        assert isinstance(base_commit, str)
        commit = protected_commit(repository, args.protected_ref)
        base_commit = resolved_base_commit(repository, base_commit)
        verify_base(repository, base_commit, commit)
        result = validate_workstream_handoff(
            brief,
            load_json(args.handoff),
            changed_files(repository, base_commit, commit),
        )
        print(canonical_json({**result, "protected_commit": commit}))
        return 0
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
