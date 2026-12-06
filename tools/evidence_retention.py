#!/usr/bin/env python3
"""List and selectively prune evidence runs while retaining active evidence."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import cast
from urllib.parse import unquote, urlparse

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CLOSED = "Evidence status: closed"
COMMITTED_CLONE_REASON = "regenerable clone a committed artifact names"
CHAINED_CLONE_REASON = (
    "clone whose source chain ends at a clone a committed artifact names"
)
STATE_NAME = re.compile(r"^(STATE\.md|RESUME.*\.md)$")
PATH_TAIL = r"[^\s`'\"|()<>\[\]{}]*"
SHARE = Path.home() / ".local" / "share" / "plumbrule"
WORK_ROOT = Path(".plumbrule") / "tmp.noindex"
WORK_KINDS = ("worktrees", "clones", "scratch", "evidence", "waves")
EXCLUDE_LINE = "/.plumbrule/tmp.noindex/"


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}
    try:
        return subprocess.run(
            ["git", "--no-optional-locks", "-C", str(cwd), *args],
            capture_output=True,
            text=True,
            env=environment,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(f"git {' '.join(args)} in {cwd}: {error}") from error


def common_dir(repo: Path) -> Path:
    result = _git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if result.returncode:
        raise RuntimeError(f"not a Git repository {repo}: {result.stderr.strip()}")
    return Path(result.stdout.strip()).resolve()


def work_root(repo: Path) -> Path:
    """The project work root: ``.plumbrule/tmp.noindex`` in the primary checkout."""
    return common_dir(repo).parent / WORK_ROOT


def work_path(repo: Path, kind: str, owner: str | None = None) -> Path:
    """The path one work-root directory has; writes nothing."""
    if kind not in WORK_KINDS:
        raise RuntimeError(f"unknown work-root kind {kind!r}")
    if owner is not None and (
        owner in ("", ".", "..")
        or os.sep in owner
        or (os.altsep is not None and os.altsep in owner)
    ):
        raise RuntimeError(f"work-root owner must be one path component: {owner!r}")
    path = work_root(repo) / kind
    return path if owner is None else path / owner


def _legacy_roots() -> tuple[Path, Path]:
    return SHARE / "delivery-evidence", SHARE / "waves"


def _default_roots(repo: Path | None = None) -> tuple[Path, ...]:
    legacy = _legacy_roots()
    try:
        project_root = work_root(repo or Path.cwd())
    except RuntimeError:
        return legacy
    return project_root / "evidence", project_root / "waves", *legacy


def _roots_for_repositories(repos: Sequence[Path]) -> tuple[Path, ...]:
    return tuple(dict.fromkeys(root for repo in repos for root in _default_roots(repo)))


DEFAULT_ROOTS = _default_roots()


def excludes_work_root(common: Path) -> bool:
    """Whether *common*'s ``info/exclude`` carries the work-root line."""
    try:
        lines = (common / "info" / "exclude").read_text().splitlines()
    except OSError:
        return False
    return EXCLUDE_LINE in lines


def _ensure_work_root_excluded(common: Path) -> None:
    if not excludes_work_root(common):
        exclude = common / "info" / "exclude"
        exclude.parent.mkdir(parents=True, exist_ok=True)
        content = exclude.read_bytes() if exclude.is_file() else b""
        prefix = b"" if not content or content.endswith(b"\n") else b"\n"
        exclude.write_bytes(content + prefix + EXCLUDE_LINE.encode() + b"\n")


def provision_kind(repo: Path, kind: str) -> Path:
    """Create one kind's directory after excluding the work root once."""
    path = work_path(repo, kind)
    _ensure_work_root_excluded(common_dir(repo))
    path.mkdir(parents=True, exist_ok=True)
    return path


def provision_writer_scratch(worktree: Path) -> Path:
    """Provision an ignored scratch directory inside a writer's own worktree."""
    _ensure_work_root_excluded(common_dir(worktree))
    scratch = worktree.resolve() / WORK_ROOT / "scratch" / "writer"
    scratch.mkdir(parents=True, exist_ok=True)
    return scratch


def provision(repo: Path, kind: str, owner: str | None = None) -> Path:
    """Create one owner's directory, or a fresh unique one when owner is omitted."""
    work_path(repo, kind, owner)
    parent = provision_kind(repo, kind)
    if owner is None:
        return Path(tempfile.mkdtemp(dir=parent))
    path = parent / owner
    path.mkdir(exist_ok=True)
    return path


def regular_bytes(path: Path) -> int:
    total = 0

    def fail(error: OSError) -> None:
        raise error

    for directory, _, files in os.walk(path, followlinks=False, onerror=fail):
        for name in files:
            info = os.lstat(os.path.join(directory, name))
            if stat.S_ISREG(info.st_mode):
                total += info.st_size
    return total


def open_handle_paths() -> list[str] | None:
    try:
        result = subprocess.run(
            ["lsof", "-n", "-P", "-F", "pn"],
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0 or not result.stdout:
        return None
    paths: list[str] = []
    pid: int | None = None
    try:
        for line in result.stdout.splitlines():
            if line.startswith("p"):
                pid = int(line[1:])
            elif line.startswith("n") and pid != os.getpid():
                paths.append(line[1:])
    except ValueError:
        return None
    return paths


def _held(paths: list[str] | None) -> set[tuple[str, ...]] | None:
    if paths is None:
        return None
    held: set[tuple[str, ...]] = set()
    for path in paths:
        candidate = Path(path).expanduser()
        if not candidate.is_absolute():
            continue
        parts = candidate.absolute().parts
        held.update(parts[:index] for index in range(1, len(parts) + 1))
    return held


def _root_forms(root: Path) -> list[str]:
    forms = {str(root)}
    home = Path.home().resolve()
    try:
        relative = root.relative_to(home)
    except ValueError:
        pass
    else:
        forms.add("~/" + relative.as_posix())
    return sorted(forms)


def _citation_paths(text: str, forms: Sequence[str]) -> set[str]:
    cited: set[str] = set()
    for form in forms:
        pattern = re.escape(form) + "/(" + PATH_TAIL + ")"
        for match in re.finditer(pattern, text):
            relative = match.group(1).rstrip(".,;:/")
            if relative:
                cited.add(relative)
    return cited


def _repository_citations(
    repo: Path, forms: Sequence[str]
) -> tuple[set[str], set[str]]:
    if _git(repo, "rev-parse", "--git-dir").returncode:
        raise RuntimeError(f"cannot read citations from non-repository {repo}")
    needles = [argument for form in forms for argument in ("-e", form + "/")]
    committed: set[str] = set()
    working: set[str] = set()
    head = _git(repo, "rev-parse", "--verify", "HEAD")
    if head.returncode == 0:
        heads = {e["HEAD"] for e in _worktree_entries(repo) or () if "HEAD" in e}
        result = _git(repo, "grep", "-I", "-h", "-F", *needles, "HEAD", *heads, "--")
        if result.returncode not in (0, 1):
            raise RuntimeError(
                f"cannot read committed citations in {repo}: {result.stderr.strip()}"
            )
        committed.update(_citation_paths(result.stdout, forms))
    elif head.returncode != 128:
        raise RuntimeError(f"cannot read HEAD in {repo}: {head.stderr.strip()}")

    if _git(repo, "rev-parse", "--show-toplevel").returncode == 0:
        result = _git(repo, "grep", "-I", "-h", "--untracked", "-F", *needles, "--")
        if result.returncode not in (0, 1):
            raise RuntimeError(
                f"cannot read working-tree citations in {repo}: {result.stderr.strip()}"
            )
        working.update(_citation_paths(result.stdout, forms))
    return committed, committed | working


def state_files(run: Path) -> list[Path]:
    return sorted(
        path
        for path in run.iterdir()
        if STATE_NAME.fullmatch(path.name) and path.is_file() and not path.is_symlink()
    )


def closed_state(run: Path) -> bool | None:
    files = state_files(run)
    if not files:
        return None
    try:
        return all(
            CLOSED in path.read_text(errors="replace").splitlines() for path in files
        )
    except OSError:
        return False


def checkouts(run: Path) -> list[Path]:
    found: list[Path] = []

    def fail(error: OSError) -> None:
        if not isinstance(error, FileNotFoundError):
            raise error

    for directory, dirs, _ in os.walk(run, followlinks=False, onerror=fail):
        here = Path(directory)
        if here != run and os.path.lexists(here / ".git"):
            found.append(here)
            dirs[:] = []
        else:
            dirs[:] = [
                name
                for name in dirs
                if not os.path.islink(os.path.join(directory, name))
            ]
    return found


def _is_repository(path: Path) -> bool:
    return path.is_dir() and _git(path, "rev-parse", "--git-dir").returncode == 0


def _worktree_source(checkout: Path) -> Path | None:
    try:
        marker = (checkout / ".git").read_text().strip()
        prefix, separator, value = marker.partition(":")
        if prefix != "gitdir" or not separator:
            return None
        gitdir = Path(value.strip()).expanduser()
        if not gitdir.is_absolute():
            gitdir = checkout / gitdir
        gitdir = gitdir.resolve()
        common_text = (gitdir / "commondir").read_text().strip()
        common = (gitdir / common_text).resolve()
    except OSError:
        return None
    source = common.parent if common.name == ".git" else common
    return source if _is_repository(source) else None


def _clone_source(checkout: Path) -> Path | None:
    objects = checkout / ".git" / "objects"
    alternates = objects / "info" / "alternates"
    try:
        lines = alternates.read_text().splitlines()
    except OSError:
        lines = []
    for line in lines:
        candidate = Path(line.strip()).expanduser()
        if not candidate.is_absolute():
            candidate = objects / candidate
        object_dir = candidate.resolve()
        gitdir = object_dir.parent
        source = gitdir.parent if gitdir.name == ".git" else gitdir
        if _is_repository(source):
            return source

    remote = _git(checkout, "config", "--get", "remote.origin.url")
    if remote.returncode != 0:
        return None
    value = remote.stdout.strip()
    parsed = urlparse(value)
    if parsed.scheme == "file":
        source = Path(unquote(parsed.path))
    elif parsed.scheme:
        return None
    else:
        source = Path(value).expanduser()
        if not source.is_absolute():
            source = checkout / source
    source = source.resolve()
    return source if _is_repository(source) else None


def _worktree_entries(repo: Path) -> list[dict[str, str]] | None:
    result = _git(repo, "worktree", "list", "--porcelain")
    if result.returncode:
        return None
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in result.stdout.splitlines() + [""]:
        if not line:
            if current:
                entries.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        current.setdefault(key, value)
    return entries


def _checkout_info(checkout: Path) -> dict[str, object]:
    marker = checkout / ".git"
    info: dict[str, object] = {
        "kind": None,
        "source": None,
        "head": None,
        "regenerable": False,
    }
    if marker.is_symlink():
        return info
    if marker.is_file():
        kind = "worktree"
        source = _worktree_source(checkout)
    elif marker.is_dir():
        kind = "clone"
        source = _clone_source(checkout)
    else:
        return info
    info["kind"] = kind
    if source is None:
        return info
    info["source"] = str(source.resolve())

    head = _git(checkout, "rev-parse", "HEAD")
    if head.returncode:
        return info
    commit = head.stdout.strip()
    info["head"] = commit
    status = _git(checkout, "status", "--porcelain=v1", "--untracked-files=all")
    if status.returncode or status.stdout.strip():
        return info

    if kind == "worktree":
        entries = _worktree_entries(source)
        if entries is None:
            return info
        checkout_path = checkout.resolve()
        registration = next(
            (
                entry
                for entry in entries
                if entry.get("worktree")
                and Path(entry["worktree"]).resolve() == checkout_path
            ),
            None,
        )
        if (
            registration is None
            or "locked" in registration
            or "prunable" in registration
        ):
            return info
        commits = [commit]
    else:
        source_refs = _git(source, "for-each-ref", "--format=%(objectname)")
        if source_refs.returncode:
            return info
        source_tips = set(source_refs.stdout.splitlines())
        refs = _git(checkout, "for-each-ref", "--format=%(objectname) %(refname)")
        if refs.returncode:
            return info
        commits = [commit]
        for line in refs.stdout.splitlines():
            fields = line.split()
            if len(fields) == 2 and not fields[1].startswith("refs/remotes/"):
                commits.append(fields[0])
        commits = list(dict.fromkeys(oid for oid in commits if oid not in source_tips))

    for object_id in commits:
        contains = _git(
            source,
            "for-each-ref",
            "--count=1",
            "--contains",
            object_id,
            "--format=%(refname)",
        )
        if contains.returncode or not contains.stdout.strip():
            return info
    info["regenerable"] = True
    return info


def _has_citation(paths: set[str], relative: str) -> bool:
    return any(path == relative or path.startswith(relative + "/") for path in paths)


def _keep_borrowed(entries: list[dict[str, object]]) -> None:
    checkouts: dict[Path, tuple[dict[str, object], dict[str, object]]] = {}

    def add_borrowed_reason(entry: dict[str, object]) -> None:
        reasons = cast(list[str], entry["reasons"])
        entry["reasons"] = sorted(set(reasons) | {"borrowed-checkout"})

    for entry in entries:
        root = Path(str(entry["root"]))
        rows = cast(list[dict[str, object]], entry["_checkouts"])
        for row in rows:
            checkouts[(root / str(row["path"])).resolve()] = (entry, row)

    while True:
        sources: set[Path] = set()
        for entry in entries:
            if entry.get("status") == "prunable":
                continue
            free = cast(list[dict[str, object]], entry["prunable"])
            free_paths = {str(row["path"]) for row in free}
            rows = cast(list[dict[str, object]], entry["_checkouts"])
            for row in rows:
                if row.get("path") not in free_paths and isinstance(
                    row.get("source"), str
                ):
                    sources.add(Path(str(row["source"])).resolve())

        changed = False
        for source in sources:
            target = checkouts.get(source)
            if target is None:
                continue
            entry, row = target
            if entry.get("status") == "prunable":
                entry["status"] = "keep"
                add_borrowed_reason(entry)
                entry["prunable"] = []
                changed = True
                continue

            free = cast(list[dict[str, object]], entry["prunable"])
            kept = [item for item in free if item.get("path") != row["path"]]
            if len(kept) != len(free):
                entry["prunable"] = kept
                add_borrowed_reason(entry)
                changed = True
        if not changed:
            return


def _free_source_chains(
    entries: list[dict[str, object]], ends: dict[Path, Path], held: set[tuple[str, ...]]
) -> None:
    freed_by = dict(ends)
    while True:
        changed = False
        for entry in entries:
            root = Path(str(entry["root"]))
            rows = cast(list[dict[str, object]], entry["_checkouts"])
            for row in rows:
                checkout = (root / str(row["path"])).resolve()
                if checkout in freed_by:
                    continue
                if row.get("kind") != "clone" or row.get("regenerable") is not True:
                    continue
                source = row.get("source")
                if not isinstance(source, str):
                    continue
                source_repo = freed_by.get(Path(source).resolve())
                if source_repo is None or checkout.parts in held:
                    continue
                head = row.get("head")
                if not isinstance(head, str):
                    continue
                contains = _git(
                    source_repo,
                    "for-each-ref",
                    "--count=1",
                    "--contains",
                    head,
                    "--format=%(refname)",
                )
                if contains.returncode or not contains.stdout.strip():
                    continue

                freed_by[checkout] = source_repo
                row["freed_by"] = CHAINED_CLONE_REASON
                if entry.get("status") == "keep":
                    relative = str(row["path"])
                    free = cast(list[dict[str, object]], entry["prunable"])
                    item = {
                        key: row[key]
                        for key in ("path", "kind", "bytes", "head", "source")
                    }
                    entry["prunable"] = [
                        item,
                        *(item for item in free if item.get("path") != relative),
                    ]
                changed = True
        if not changed:
            return


def classify(
    roots: Sequence[Path],
    repos: Sequence[Path] = (),
    *,
    process_table_reader: Callable[[], list[str] | None] | None = None,
    sizes: bool = True,
) -> dict[str, object]:
    resolved_roots = list(dict.fromkeys(path.expanduser().resolve() for path in roots))
    resolved_repos = list(dict.fromkeys(path.expanduser().resolve() for path in repos))
    runs = [
        (root, child)
        for root in resolved_roots
        if root.is_dir()
        for child in sorted(root.iterdir())
        if child.is_dir() and not child.is_symlink()
    ]
    states = {run: closed_state(run) for _, run in runs}
    read_process_table = process_table_reader or open_handle_paths
    held = _held(read_process_table())
    citations: dict[Path, set[str]] = {root: set() for root in resolved_roots}
    committed_citations: dict[Path, set[str]] = {root: set() for root in resolved_roots}
    repo_identities = {repo: _repository_identity(repo) for repo in resolved_repos}
    for root in resolved_roots:
        forms = _root_forms(root)
        for repo in resolved_repos:
            committed, all_citations = _repository_citations(repo, forms)
            committed_citations[root].update(committed)
            citations[root].update(all_citations)
    for _, run in runs:
        if states[run] is True:
            continue
        for path in run.iterdir():
            if path.is_file() and not path.is_symlink():
                try:
                    text = path.read_text(errors="replace")
                except OSError as error:
                    raise RuntimeError(
                        f"cannot read citation source {path}: {error}"
                    ) from error
                for root in resolved_roots:
                    citations[root].update(_citation_paths(text, _root_forms(root)))

    entries: list[dict[str, object]] = []
    chain_ends: dict[Path, Path] = {}
    for root, run in runs:
        reasons: set[str] = set()
        state = states[run]
        if state is None:
            reasons.add("not-closed")
        elif state is False:
            reasons.add("active-state")
        if held is None or run.absolute().parts in held:
            reasons.add("open-handle")
        run_citations = {
            path
            for path in citations[root]
            if path.split("/", maxsplit=1)[0] == run.name
        }
        if run_citations:
            reasons.add("cited")
        checkout_rows: list[dict[str, object]] = []
        free_checkouts: list[dict[str, object]] = []
        done_checkouts: list[dict[str, object]] = []
        for checkout in checkouts(run):
            info = _checkout_info(checkout)
            relative = checkout.relative_to(root).as_posix()
            checkout_cited = _has_citation(run_citations, relative)
            row = {
                "path": relative,
                "kind": info["kind"],
                "bytes": regular_bytes(checkout) if sizes else None,
                "head": info["head"],
                "source": info["source"],
                "regenerable": info["regenerable"],
                "cited": checkout_cited,
            }
            checkout_rows.append(row)
            source_repo = None
            if (
                info["regenerable"]
                and info["kind"] == "clone"
                and held is not None
                and checkout.absolute().parts not in held
                and _has_citation(committed_citations[root], relative)
            ):
                source = info["source"]
                if isinstance(source, str):
                    source_identity = _repository_identity(Path(source))
                    source_repo = next(
                        (
                            repo
                            for repo, identity in repo_identities.items()
                            if identity == source_identity
                        ),
                        None,
                    )
            if source_repo is not None:
                row["freed_by"] = COMMITTED_CLONE_REASON
                done_checkouts.append(row)
                chain_ends[checkout.resolve()] = source_repo
            if not info["regenerable"]:
                reasons.add("unregenerable-checkout")
            elif not checkout_cited:
                free_checkouts.append(row)
        status = "keep" if reasons else "prunable"
        can_prune_inside = (
            bool(reasons)
            and reasons <= {"cited", "unregenerable-checkout"}
            and state is True
        )
        prunable_checkouts = {str(row["path"]): row for row in done_checkouts}
        if can_prune_inside:
            for row in free_checkouts:
                prunable_checkouts.setdefault(str(row["path"]), row)
        entries.append(
            {
                "name": run.name,
                "root": str(root),
                "bytes": regular_bytes(run) if sizes else None,
                "status": status,
                "reasons": sorted(reasons),
                "prunable": [
                    {
                        key: value
                        for key, value in row.items()
                        if key in ("path", "kind", "bytes", "head", "source")
                    }
                    for row in prunable_checkouts.values()
                ]
                if reasons
                else [],
                "_checkouts": checkout_rows,
            }
        )
    _free_source_chains(entries, chain_ends, held if held is not None else set())
    _keep_borrowed(entries)
    return {
        "root": str(resolved_roots[0]) if resolved_roots else None,
        "roots": [str(root) for root in resolved_roots],
        "runs": entries,
    }


def _removal_record(root: Path, removed: Sequence[dict[str, object]]) -> Path:
    stamp = datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%S%fZ")
    path = root / f"removal-{stamp}.json"
    while os.path.lexists(path):
        stamp = datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%S%fZ")
        path = root / f"removal-{stamp}.json"
    path.write_text(
        json.dumps({"removed": list(removed)}, indent=2, sort_keys=True) + "\n"
    )
    return path


def _remove_unit(root: Path, item: dict[str, object]) -> None:
    target = root / str(item["path"])
    kind = item["kind"]
    if kind == "worktree":
        source = item.get("source")
        if not isinstance(source, str):
            raise RuntimeError(f"missing worktree source for {target}")
        result = _git(Path(source), "worktree", "remove", str(target))
        if result.returncode:
            raise RuntimeError(
                f"cannot remove worktree {target}: {result.stderr.strip()}"
            )
    elif kind == "clone" or kind == "run":
        if os.path.lexists(target):
            shutil.rmtree(target)


def _removal_plan(
    document: Mapping[str, object],
) -> dict[Path, list[dict[str, object]]]:
    root_values = document.get("roots")
    run_values = document.get("runs")
    if not isinstance(root_values, list) or not isinstance(run_values, list):
        raise RuntimeError("invalid classification result")
    root_paths = [Path(root) for root in root_values if isinstance(root, str)]
    plans: dict[Path, list[dict[str, object]]] = {root: [] for root in root_paths}
    for entry in run_values:
        if not isinstance(entry, dict):
            continue
        root = Path(str(entry["root"]))
        rows = entry.get("_checkouts", [])
        checkouts_in_run = rows if isinstance(rows, list) else []
        if entry["status"] == "prunable":
            plans[root].append(
                {"path": entry["name"], "kind": "run", "bytes": entry["bytes"]}
            )
            for checkout in checkouts_in_run:
                if isinstance(checkout, dict):
                    plans[root].append(
                        {
                            key: checkout[key]
                            for key in ("path", "kind", "bytes", "head", "source")
                        }
                    )
        else:
            free = entry.get("prunable", [])
            if isinstance(free, list):
                plans[root].extend(item for item in free if isinstance(item, dict))
    return plans


def _apply_removal_plan(
    plans: Mapping[Path, Sequence[dict[str, object]]], apply: bool
) -> list[dict[str, object]]:
    removed = [
        dict(item, root=str(root)) for root, items in plans.items() for item in items
    ]
    if not apply:
        return removed
    priority = {"worktree": 0, "clone": 1, "run": 2}
    for root, items in plans.items():
        if not items:
            continue
        for item in sorted(items, key=lambda entry: priority[str(entry["kind"])]):
            _remove_unit(root, item)
        _removal_record(
            root,
            [
                {key: value for key, value in item.items() if key != "root"}
                for item in items
            ],
        )
    return removed


def prune(
    roots: Sequence[Path],
    repos: Sequence[Path] = (),
    *,
    apply: bool = False,
    process_table_reader: Callable[[], list[str] | None] | None = None,
) -> dict[str, object]:
    document = classify(roots, repos, process_table_reader=process_table_reader)
    root_values = document.get("roots")
    if not isinstance(root_values, list):
        raise RuntimeError("invalid classification result")
    root_paths = [Path(root) for root in root_values if isinstance(root, str)]
    plans = _removal_plan(document)
    removed = _apply_removal_plan(plans, apply)
    result: dict[str, object] = {
        "roots": [str(root) for root in root_paths],
        "applied": apply,
        "removed": removed,
    }
    return result


def _append_marker(path: Path) -> None:
    try:
        content = path.read_bytes()
    except OSError as error:
        raise RuntimeError(f"cannot read state file {path}: {error}") from error
    if CLOSED in content.decode("utf-8", errors="replace").splitlines():
        return
    prefix = b"" if not content or content.endswith((b"\n", b"\r")) else b"\n"
    path.write_bytes(content + prefix + CLOSED.encode("utf-8") + b"\n")


def _mark_closed(run: Path) -> None:
    files = state_files(run)
    if not files:
        with (run / "STATE.md").open("xb") as marker:
            marker.write(CLOSED.encode("utf-8") + b"\n")
        return
    for path in files:
        _append_marker(path)


def _resolved_guide(repo: Path, value: object) -> Path | None:
    if not isinstance(value, str) or not value:
        return None
    path = Path(value).expanduser()
    return (path if path.is_absolute() else repo / path).resolve()


def _repository_identity(path: Path) -> Path:
    resolved = path.expanduser().resolve()
    try:
        return common_dir(resolved)
    except RuntimeError:
        return resolved


def _declared_repositories(run: Path) -> list[Path]:
    declared: list[Path] = []

    def fail(error: OSError) -> None:
        if not isinstance(error, FileNotFoundError):
            raise error

    for directory, dirs, files in os.walk(run, followlinks=False, onerror=fail):
        here = Path(directory)
        if here != run and os.path.lexists(here / ".git"):
            dirs[:] = []
            continue
        dirs[:] = [
            name for name in dirs if not os.path.islink(os.path.join(directory, name))
        ]
        launch = here / "launch-input.json"
        if "launch-input.json" not in files or launch.is_symlink():
            continue
        try:
            data = json.loads(launch.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and isinstance(data.get("root"), str):
            value = data["root"].strip()
            if value:
                declared.append(_repository_identity(Path(value)))
    return declared


def _worktree_prune_step(repo: Path, apply: bool) -> dict[str, object]:
    before = _worktree_entries(repo)
    if before is None:
        raise RuntimeError(f"cannot read worktrees for {repo}")
    arguments = ["worktree", "prune"]
    if not apply:
        arguments.append("--dry-run")
    result = _git(repo, *arguments)
    if result.returncode:
        raise RuntimeError(f"git worktree prune refused: {result.stderr.strip()}")
    after = _worktree_entries(repo)
    if after is None:
        raise RuntimeError(f"cannot read worktrees after pruning {repo}")
    before_paths = {entry["worktree"] for entry in before if "worktree" in entry}
    after_paths = {entry["worktree"] for entry in after if "worktree" in entry}
    if apply:
        removed = sorted(before_paths - after_paths)
    else:
        output = result.stdout + result.stderr
        removed = sorted(
            match.group(1)
            for match in re.finditer(
                r"^(?:Would prune|Pruning|Removing)\s+(.+)$", output, re.MULTILINE
            )
        )
    return {
        "removed": [
            {"path": path, "reason": "stale worktree registration"} for path in removed
        ],
        "kept": [
            {
                "path": path,
                "reason": (
                    "primary checkout"
                    if Path(path).resolve() == repo
                    else "registered worktree"
                ),
            }
            for path in sorted(after_paths - set(removed))
        ],
        "output": (result.stdout + result.stderr).strip(),
    }


def sweep(
    repo: Path,
    roots: Sequence[Path] | None = None,
    *,
    upstream: str = "main",
    apply: bool = False,
    process_table_reader: Callable[[], list[str] | None] | None = None,
) -> dict[str, object]:
    """Prune safe evidence and writer residue while reporting each decision."""
    from tools import codex_wave

    repo = repo.expanduser().resolve()
    repo_identity = _repository_identity(repo)
    selected_roots = tuple(_roots_for_repositories((repo,)) if roots is None else roots)
    read_process_table = process_table_reader or open_handle_paths
    handles = read_process_table()
    held = _held(handles)
    document = classify(
        selected_roots,
        [repo],
        process_table_reader=lambda: handles,
        sizes=False,
    )
    work_root_path = work_root(repo).resolve()
    run_values = document.get("runs")
    if not isinstance(run_values, list):
        raise RuntimeError("invalid classification result")
    for entry in run_values:
        if not isinstance(entry, dict):
            continue
        root = Path(str(entry["root"])).resolve()
        run = root / str(entry["name"])
        raw_reasons = entry.get("reasons", [])
        reasons = (
            {reason for reason in raw_reasons if isinstance(reason, str)}
            if isinstance(raw_reasons, list)
            else set()
        )
        additional_reasons: set[str] = set()
        if not root.is_relative_to(work_root_path):
            declared = _declared_repositories(run)
            if not declared:
                additional_reasons.add("unattributed")
            elif any(identity != repo_identity for identity in declared):
                additional_reasons.add("foreign-run")
        checkouts_in_run = entry.get("_checkouts", [])
        if isinstance(checkouts_in_run, list):
            for checkout in checkouts_in_run:
                if not isinstance(checkout, dict) or checkout.get("kind") != "worktree":
                    continue
                source = checkout.get("source")
                if (
                    isinstance(source, str)
                    and _repository_identity(Path(source)) != repo_identity
                ):
                    additional_reasons.add("foreign-worktree")
        if additional_reasons:
            reasons.update(additional_reasons)
            entry["status"] = "keep"
            entry["reasons"] = sorted(reasons)
            entry["prunable"] = []

    _keep_borrowed(run_values)

    plans = _removal_plan(document)
    for root, items in plans.items():
        for item in items:
            target = root / str(item["path"])
            try:
                item["bytes"] = regular_bytes(target)
            except OSError as error:
                raise RuntimeError(
                    f"cannot measure bytes for removal {target}: {error}"
                ) from error
    run_entries: dict[tuple[Path, str], dict[str, object]] = {}
    for entry in run_values:
        if isinstance(entry, dict):
            run_entries[(Path(str(entry["root"])), str(entry["name"]))] = entry
    evidence_removed: list[dict[str, object]] = []
    for root, items in plans.items():
        for item in items:
            kind = str(item["kind"])
            path = str(item["path"])
            run_name = path if kind == "run" else path.split("/", maxsplit=1)[0]
            run_entry = run_entries.get((root, run_name))
            checkout_rows = (run_entry or {}).get("_checkouts", [])
            if not isinstance(checkout_rows, list):
                checkout_rows = []
            reason = (
                "closed, uncited run"
                if kind == "run"
                else "checkout in closed, uncited run"
                if run_entry is not None and run_entry["status"] == "prunable"
                else next(
                    (
                        str(checkout["freed_by"])
                        for checkout in checkout_rows
                        if isinstance(checkout, dict)
                        and checkout.get("path") == path
                        and isinstance(checkout.get("freed_by"), str)
                    ),
                    "uncited regenerable checkout",
                )
            )
            evidence_removed.append(dict(item, root=str(root), reason=reason))
    _apply_removal_plan(plans, apply)
    evidence_kept = [
        {
            "root": str(entry["root"]),
            "run": str(entry["name"]),
            "reasons": list(entry.get("reasons", [])),
        }
        for entry in run_values
        if isinstance(entry, dict) and entry.get("status") == "keep"
    ]

    worktrees = _worktree_entries(repo)
    if worktrees is None:
        raise RuntimeError(f"cannot read worktrees for {repo}")
    current = Path.cwd().resolve()
    keep: dict[str, str] = {}
    for entry in worktrees:
        raw_path = entry.get("worktree")
        if not raw_path:
            continue
        checkout_path = Path(raw_path).expanduser().resolve()
        hold_reasons: list[str] = []
        if checkout_path == current:
            hold_reasons.append("current")
        if any(
            checkout_path.is_relative_to(Path(root).expanduser().resolve())
            for root in selected_roots
        ):
            hold_reasons.append("swept-root")
        if held is None:
            hold_reasons.append("process-table-unreadable")
        elif checkout_path.parts in held:
            hold_reasons.append("open-handle")
        if hold_reasons:
            keep[str(checkout_path)] = "; ".join(hold_reasons)

    worktree_prune = _worktree_prune_step(repo, apply)
    writer_result = codex_wave.prune_writers(
        root=repo,
        upstream=upstream,
        keep=keep,
        dry_run=not apply,
    )
    dispositions = writer_result["dispositions"]
    writer_removed = [
        row for row in dispositions if row.get("disposition") == "removed"
    ]
    writer_kept = [
        row
        for row in dispositions
        if row.get("disposition") in ("kept", "dirty-skipped")
    ]
    return {
        "schema": "evidence-retention-sweep-v1",
        "repo": str(repo),
        "roots": [str(path.expanduser().resolve()) for path in selected_roots],
        "applied": apply,
        "steps": [
            {
                "name": "evidence-runs",
                "removed": evidence_removed,
                "kept": evidence_kept,
            },
            {"name": "git-worktree-prune", **worktree_prune},
            {
                "name": "writer-residue",
                "removed": writer_removed,
                "kept": writer_kept,
            },
        ],
    }


def close(
    run: Path,
    resume: Path,
    repo: Path,
    waves_root: Path | None = None,
) -> dict[str, object]:
    try:
        record = json.loads(resume.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise RuntimeError(f"unreadable resume record: {error}") from error
    if not isinstance(record, dict) or record.get("schema") != "round-close-resume-v1":
        raise RuntimeError("resume record is not round-close-resume-v1")
    if record.get("cycle_complete") is not True:
        raise RuntimeError(
            "resume record does not report cycle_complete true; a cycle that ended "
            "BLOCKED, by an operator decision or before 16.7.0 is closed by the "
            'operator appending the line "Evidence status: closed" to each of the '
            "run's state files (STATE.md and every RESUME*.md; a run with none takes "
            "a STATE.md holding the line) (operator-findings-20261023-2127 C-01)"
        )

    run = run.expanduser()
    if run.is_symlink():
        raise RuntimeError(f"no run directory {run}")
    run = run.resolve()
    repo = repo.expanduser().resolve()
    waves_roots = (
        (waves_root.expanduser().resolve(),)
        if waves_root is not None
        else (
            work_path(repo, "waves").resolve(),
            (SHARE / "waves").expanduser().resolve(),
        )
    )
    if not run.is_dir():
        raise RuntimeError(f"no run directory {run}")
    guides = {
        guide
        for guide in (_resolved_guide(repo, record.get("guide")),)
        if guide is not None
    }
    chain = record.get("guide_chain", [])
    if isinstance(chain, list):
        for item in chain:
            if isinstance(item, dict):
                guide = _resolved_guide(repo, item.get("guide"))
                if guide is not None:
                    guides.add(guide)

    _mark_closed(run)
    closed_runs = [str(run)]
    for waves_root in dict.fromkeys(waves_roots):
        if not waves_root.is_dir():
            continue
        for candidate in sorted(waves_root.iterdir()):
            if not candidate.is_dir() or candidate.is_symlink():
                continue
            launch = candidate / "launch-input.json"
            if not launch.is_file() or launch.is_symlink():
                continue
            try:
                data = json.loads(launch.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(data, dict):
                continue
            declared_root = data.get("root")
            if not isinstance(declared_root, str):
                continue
            same_repo = _repository_identity(
                Path(declared_root)
            ) == _repository_identity(repo)
            guide = _resolved_guide(repo, data.get("guide"))
            if same_repo and guide in guides:
                _mark_closed(candidate)
                closed_runs.append(str(candidate.resolve()))
    return {"closed": closed_runs}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("list", "prune"):
        command = commands.add_parser(name)
        command.add_argument("--root", type=Path, action="append", default=[])
        command.add_argument("--repo", type=Path, action="append", default=[])
        if name == "prune":
            command.add_argument("--apply", action="store_true")
    closing = commands.add_parser("close")
    closing.add_argument("run", type=Path)
    closing.add_argument("--resume", type=Path, required=True)
    closing.add_argument("--repo", type=Path, required=True)
    closing.add_argument("--waves-root", type=Path)
    sweeping = commands.add_parser("sweep")
    sweeping.add_argument("--root", type=Path, action="append", default=[])
    sweeping.add_argument("--repo", type=Path, required=True)
    sweeping.add_argument("--upstream", default="main")
    sweeping.add_argument("--apply", action="store_true")
    rooting = commands.add_parser("root")
    rooting.add_argument("kind", choices=WORK_KINDS)
    rooting.add_argument("owner", nargs="?")
    rooting.add_argument("--repo", type=Path, default=Path("."))
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "root":
            print(provision(args.repo, args.kind, args.owner))
            return 0
        if args.command == "close":
            result = close(args.run, args.resume, args.repo, args.waves_root)
        elif args.command == "sweep":
            roots = args.root or _roots_for_repositories((args.repo,))
            result = sweep(
                args.repo,
                roots,
                upstream=args.upstream,
                apply=args.apply,
            )
        else:
            if args.root:
                roots = args.root
            elif args.repo:
                roots = _roots_for_repositories(args.repo)
            else:
                roots = DEFAULT_ROOTS
            if args.command == "list":
                result = classify(roots, args.repo)
                entries = result.get("runs")
                if not isinstance(entries, list):
                    raise RuntimeError("invalid classification result")
                for entry in entries:
                    entry.pop("_checkouts", None)
            else:
                result = prune(roots, args.repo, apply=args.apply)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"EVIDENCE_RETENTION: {error}", file=sys.stderr)
        return 1
    json.dump(result, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
