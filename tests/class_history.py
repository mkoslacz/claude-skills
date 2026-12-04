from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import TypedDict


class ClassHistorySeed(TypedDict):
    commit: str
    paths: tuple[str, ...]
    sites: tuple[str, ...]


_SEED_FIELDS = {"commit", "paths", "sites"}
_CHILD = """
import contextlib
import importlib
import io
import json
import pathlib
import sys

module_name = sys.argv[1]
sys.path.insert(0, str(pathlib.Path('.').resolve()))
try:
    with contextlib.redirect_stdout(io.StringIO()):
        module = importlib.import_module(module_name)
        sites = module.class_history_sites(pathlib.Path('.'))
    if not isinstance(sites, (list, tuple, set)) or any(
        not isinstance(site, str) for site in sites
    ):
        raise TypeError('class_history_sites must return strings')
    print(json.dumps({'sites': list(sites)}))
except Exception as error:
    print(json.dumps({'error': f'{type(error).__name__}: {error}'}))
    raise SystemExit(1)
"""


def _module_name(path: Path) -> str:
    return f"tests.{path.stem}"


def _seed_error(module: str, row: int | str, detail: str) -> ValueError:
    return ValueError(f"{module}: CLASS_HISTORY_SEEDS {row}: {detail}")


def _literal_seed_rows(module: str, path: Path) -> list[object] | None:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError) as error:
        raise _seed_error(module, "module", f"cannot read module: {error}") from error

    values = []
    for statement in tree.body:
        if (
            isinstance(statement, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == "CLASS_HISTORY_SEEDS"
                for target in statement.targets
            )
        ) or (
            isinstance(statement, ast.AnnAssign)
            and isinstance(statement.target, ast.Name)
            and statement.target.id == "CLASS_HISTORY_SEEDS"
        ):
            values.append(statement.value)
        elif (
            isinstance(statement, ast.AugAssign)
            and isinstance(statement.target, ast.Name)
            and statement.target.id == "CLASS_HISTORY_SEEDS"
        ):
            raise _seed_error(module, "module", "must use a literal assignment")

    if not values:
        return None
    if len(values) != 1:
        raise _seed_error(module, "module", "must have exactly one declaration")
    try:
        rows = ast.literal_eval(values[0])
    except (ValueError, TypeError, SyntaxError) as error:
        raise _seed_error(
            module, "module", f"is not a literal value: {error}"
        ) from error
    if not isinstance(rows, (list, tuple)) or not rows:
        raise _seed_error(module, "module", "must be a non-empty list or tuple")
    return list(rows)


def _validated_seed(module: str, number: int, row: object) -> ClassHistorySeed:
    if not isinstance(row, dict) or set(row) != _SEED_FIELDS:
        raise _seed_error(
            module, number, f"must contain exactly {sorted(_SEED_FIELDS)}"
        )
    commit = row["commit"]
    paths = row["paths"]
    sites = row["sites"]
    if not isinstance(commit, str) or re.fullmatch(r"[0-9a-f]{40}", commit) is None:
        raise _seed_error(module, number, "commit must be a full lowercase Git SHA")
    if not isinstance(paths, (list, tuple)) or not paths:
        raise _seed_error(module, number, "paths must be a non-empty list or tuple")
    if any(
        not isinstance(path, str)
        or not path
        or "\\" in path
        or PurePosixPath(path).is_absolute()
        or ".." in PurePosixPath(path).parts
        for path in paths
    ):
        raise _seed_error(
            module, number, "paths must be safe repository-relative paths"
        )
    if len(set(paths)) != len(paths):
        raise _seed_error(module, number, "paths must be unique")
    if not isinstance(sites, (list, tuple)) or not sites:
        raise _seed_error(module, number, "sites must be a non-empty list or tuple")
    if any(not isinstance(site, str) or not site for site in sites):
        raise _seed_error(module, number, "sites must be non-empty strings")
    if len(set(sites)) != len(sites):
        raise _seed_error(module, number, "sites must be unique")
    return {"commit": commit, "paths": tuple(paths), "sites": tuple(sites)}


def discover(root: Path) -> dict[str, tuple[ClassHistorySeed, ...]]:
    result: dict[str, tuple[ClassHistorySeed, ...]] = {}
    for path in sorted((root / "tests").glob("*.py")):
        module = _module_name(path)
        rows = _literal_seed_rows(module, path)
        if rows is not None:
            result[module] = tuple(
                _validated_seed(module, index, row)
                for index, row in enumerate(rows, start=1)
            )
    return result


def _git_environment() -> dict[str, str]:
    return {
        key: value
        for key, value in os.environ.items()
        if key != "PLUMBRULE_TEST_ARTIFACT_LAYOUT"
        and key != "GIT_CONFIG_COUNT"
        and re.fullmatch(r"GIT_CONFIG_(?:KEY|VALUE)_\d+", key) is None
    }


def _failure(module: str, seed: ClassHistorySeed, detail: str) -> list[str]:
    return [f"{module} seed {seed['commit']}: {detail}"]


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args],
        cwd=root,
        capture_output=True,
        env=_git_environment(),
        check=False,
    )


def _copy_tracked_tree(
    root: Path, destination: Path, paths: tuple[str, ...]
) -> str | None:
    inventory = _git(root, "ls-files", "-z")
    if inventory.returncode != 0:
        return inventory.stderr.decode("utf-8", errors="replace").strip()
    include_docs = any(path == "docs" or path.startswith("docs/") for path in paths)
    for raw_path in inventory.stdout.split(b"\0"):
        if not raw_path:
            continue
        relative = os.fsdecode(raw_path)
        if not include_docs and (relative == "docs" or relative.startswith("docs/")):
            continue
        source = root / relative
        target = destination / relative
        if not source.exists() and not source.is_symlink():
            return f"tracked path is absent from checkout: {relative}"
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            target.symlink_to(os.readlink(source))
        else:
            shutil.copy2(source, target)
    return None


def _overlay_seed(
    root: Path, destination: Path, module: str, seed: ClassHistorySeed
) -> list[str] | None:
    commit = seed["commit"]
    exists = _git(root, "cat-file", "-e", f"{commit}^{{commit}}")
    if exists.returncode != 0:
        return _failure(module, seed, "commit is absent from this repository")
    for path in seed["paths"]:
        source = _git(root, "show", f"{commit}:{path}")
        if source.returncode != 0:
            detail = source.stderr.decode("utf-8", errors="replace").strip()
            return _failure(
                module, seed, f"cannot read {path} at seed commit: {detail}"
            )
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() or target.exists():
            target.unlink()
        target.write_bytes(source.stdout)
    return None


def seed_failures(root: Path, module: str, seed: ClassHistorySeed) -> list[str]:
    root = root.resolve()
    with tempfile.TemporaryDirectory(prefix="plumbrule-class-history-") as temporary:
        destination = Path(temporary)
        copy_error = _copy_tracked_tree(root, destination, seed["paths"])
        if copy_error is not None:
            return _failure(module, seed, f"cannot copy tracked tree: {copy_error}")
        overlay_error = _overlay_seed(root, destination, module, seed)
        if overlay_error is not None:
            return overlay_error
        child = subprocess.run(
            [sys.executable, "-c", _CHILD, module],
            cwd=destination,
            capture_output=True,
            env=_git_environment(),
            text=True,
            check=False,
        )
        try:
            result = json.loads(child.stdout)
        except json.JSONDecodeError:
            detail = child.stderr.strip() or child.stdout.strip() or "no child output"
            return _failure(module, seed, f"child exited {child.returncode}: {detail}")
        if child.returncode != 0 or "error" in result:
            error = result.get("error", child.stderr.strip() or "child failed")
            return _failure(module, seed, f"census raised {error}")
        reported = set(result["sites"])
        return [
            f"{module} seed {seed['commit']}: missing site {site}"
            for site in seed["sites"]
            if site not in reported
        ]
