#!/usr/bin/env python3
"""Plan and build a clean local branch from a private working copy."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import evidence_retention, round_evidence


def _load_finding_guard() -> Any:
    # Loaded by path, as tools/report_preflight.py does: mypy checks
    # references/ as top-level modules, so a package import names it twice.
    path = Path(__file__).resolve().parents[1] / "references" / "finding_guard.py"
    spec = importlib.util.spec_from_file_location("_pr_export_finding_guard", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


finding_guard = _load_finding_guard()


UNCODED_CUT_ROOTS = {
    "docs/learnings/": "session-learnings/SKILL.md",
    "docs/context/": "learn-project/SKILL.md",
    "docs/specs/": "operator-brief/SKILL.md",
    "docs/handover/": "tools/terminal_recovery.py",
}
FINDING_ID_PATTERN = re.compile(r"\b(?:CR|IV|OP|EFF)-\d+\b")
LEAK_PATTERNS = {
    "absolute-path": re.compile(r"/Users/"),
    "session-link": re.compile(r"claude\.ai/code/session_"),
    "evidence-path": re.compile(r"\.plumbrule/tmp\.noindex"),
    "finding-id": FINDING_ID_PATTERN,
}
BRANCH_MARKERS = ("codex", "claude", "chatgpt", "openclaw")
HUNK_HEADER = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


class ExportError(RuntimeError):
    """A requested repository operation could not be completed."""


@dataclass(frozen=True)
class Change:
    path: str
    status: str


def _git(
    root: Path,
    *args: str,
    env: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[bytes]:
    command = [
        "git",
        "--no-optional-locks",
        "--literal-pathspecs",
        "-C",
        str(root),
        *args,
    ]
    result = subprocess.run(command, capture_output=True, env=env, check=False)
    if check and result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ExportError(detail or f"git {args[0]} failed with {result.returncode}")
    return result


def _commit(root: Path, value: str) -> str:
    result = _git(
        root, "rev-parse", "--verify", "--end-of-options", f"{value}^{{commit}}"
    )
    return result.stdout.decode("ascii").strip()


def _is_ancestor(root: Path, older: str, newer: str) -> bool:
    return (
        _git(root, "merge-base", "--is-ancestor", older, newer, check=False).returncode
        == 0
    )


def _changes(root: Path, base: str, head: str) -> list[Change]:
    result = _git(root, "diff", "--name-status", "--no-renames", "-z", base, head)
    tokens = result.stdout.split(b"\0")
    if tokens and not tokens[-1]:
        tokens.pop()
    if len(tokens) % 2:
        raise ExportError("Git returned an incomplete changed-path inventory")
    return [
        Change(
            tokens[index + 1].decode("utf-8", errors="surrogateescape"),
            tokens[index].decode("ascii"),
        )
        for index in range(0, len(tokens), 2)
    ]


def _blob(root: Path, commit: str, path: str) -> str:
    result = _git(root, "show", f"{commit}:{path}")
    return result.stdout.decode("utf-8", errors="replace")


def _lifecycle_roots() -> tuple[str, ...]:
    return tuple(
        prefix
        for prefix in round_evidence.LIFECYCLE_ROOTS
        if prefix not in finding_guard.BARE_ARTIFACT_ROOTS
    )


def _legacy_lifecycle_reason(
    root: Path, change: Change, base: str, head: str, warnings: list[dict[str, Any]]
) -> str | None:
    if not change.path.endswith(".md") or not any(
        change.path.startswith(prefix) for prefix in finding_guard.BARE_ARTIFACT_ROOTS
    ):
        return None
    source_commit = base if change.status.startswith("D") else head
    content = _blob(root, source_commit, change.path)
    try:
        role, _shape, _reason = finding_guard._classify_lifecycle(
            change.path, content, committed=True
        )
    except ValueError as error:
        warnings.append(
            {
                "path": change.path,
                "kind": "lifecycle-unparseable",
                "reason": str(error),
            }
        )
        return "reader could not classify committed lifecycle Markdown"
    if role is not finding_guard.StagedRole.UNKNOWN:
        return f"committed lifecycle role: {role.value}"
    return None


def _cut_reason(
    root: Path,
    change: Change,
    base: str,
    head: str,
    warnings: list[dict[str, Any]],
) -> str | None:
    if change.path.startswith(finding_guard.TOOLKIT_ROOT):
        return "toolkit lifecycle root"
    if any(change.path.startswith(prefix) for prefix in _lifecycle_roots()):
        return "cycle-state root"
    work_root = evidence_retention.WORK_ROOT.parts[0] + "/"
    if change.path.startswith(work_root):
        return "evidence work root"
    for prefix, owner in UNCODED_CUT_ROOTS.items():
        if change.path.startswith(prefix):
            return f"root named by {owner}"
    return _legacy_lifecycle_reason(root, change, base, head, warnings)


def _line_kinds(line: str) -> list[str]:
    return [kind for kind, pattern in LEAK_PATTERNS.items() if pattern.search(line)]


def _added_line_warnings(
    root: Path, base: str, head: str, change: Change
) -> list[dict[str, Any]]:
    if change.status.startswith("D"):
        return []
    result = _git(
        root,
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--unified=0",
        base,
        head,
        "--",
        change.path,
    )
    warnings: list[dict[str, Any]] = []
    line_number = 0
    in_hunk = False
    for line in result.stdout.decode("utf-8", errors="replace").splitlines():
        header = HUNK_HEADER.match(line)
        if header:
            line_number = int(header.group(1))
            in_hunk = True
        elif not in_hunk and line.startswith(("+++ ", "--- ")):
            continue
        elif line.startswith("+"):
            warnings.extend(
                {"path": change.path, "line": line_number, "kind": kind}
                for kind in _line_kinds(line[1:])
            )
            line_number += 1
        elif line.startswith(" "):
            line_number += 1
    return warnings


def plan_export(root: Path, base: str, head: str) -> dict[str, list[dict[str, Any]]]:
    root = root.resolve(strict=True)
    base_commit = _commit(root, base)
    head_commit = _commit(root, head)
    cut: list[dict[str, Any]] = []
    kept: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    for change in _changes(root, base_commit, head_commit):
        reason = _cut_reason(root, change, base_commit, head_commit, warnings)
        if reason is not None:
            cut.append({"path": change.path, "reason": reason})
            continue
        kept.append({"path": change.path, "status": change.status})
        warnings.extend(_added_line_warnings(root, base_commit, head_commit, change))
    return {"cut": cut, "kept": kept, "warnings": warnings}


def _tree_entry(root: Path, head: str, path: str) -> tuple[str, str] | None:
    result = _git(root, "ls-tree", "-z", "--full-tree", head, "--", path)
    if not result.stdout:
        return None
    metadata, _path = result.stdout.split(b"\t", 1)
    mode, object_type, object_id = metadata.decode("ascii").split()
    if object_type != "blob":
        raise ExportError(f"changed path is not a file: {path}")
    return mode, object_id


def _index_git(
    root: Path, environment: dict[str, str], *args: str
) -> subprocess.CompletedProcess[bytes]:
    return _git(root, "-c", "core.splitIndex=false", *args, env=environment)


def _new_tree(root: Path, base: str, head: str, kept: list[dict[str, Any]]) -> str:
    with tempfile.TemporaryDirectory(prefix="pr-export-index-") as temporary:
        environment = {**os.environ, "GIT_INDEX_FILE": str(Path(temporary) / "index")}
        _index_git(root, environment, "read-tree", base)
        for item in kept:
            path = str(item["path"])
            status = str(item["status"])
            if status.startswith("D"):
                _index_git(
                    root, environment, "update-index", "--force-remove", "--", path
                )
                continue
            entry = _tree_entry(root, head, path)
            if entry is None:
                raise ExportError(f"changed path is missing from head: {path}")
            mode, object_id = entry
            _index_git(
                root,
                environment,
                "update-index",
                "--add",
                "--cacheinfo",
                mode,
                object_id,
                path,
            )
        return (
            _index_git(root, environment, "write-tree").stdout.decode("ascii").strip()
        )


def _branch_exists(root: Path, branch: str) -> bool:
    return (
        _git(
            root,
            "show-ref",
            "--verify",
            "--quiet",
            f"refs/heads/{branch}",
            check=False,
        ).returncode
        == 0
    )


def _branch_name_valid(root: Path, branch: str) -> bool:
    result = _git(root, "check-ref-format", "--branch", branch, check=False)
    return result.returncode == 0 and result.stdout.decode().strip() == branch


def _build_refusals(
    root: Path, base: str, head: str, branch: str, message: str, update: bool
) -> list[str]:
    refusals = [
        f"branch name contains forbidden marker: {marker}"
        for marker in BRANCH_MARKERS
        if marker in branch.casefold()
    ]
    valid_name = _branch_name_valid(root, branch)
    if not valid_name:
        refusals.append("branch name is not a valid local branch name")
    exists = _branch_exists(root, branch) if valid_name else False
    if exists and not update:
        refusals.append("branch already exists; use --update to extend it")
    if update and not exists:
        refusals.append("--update requires an existing branch")
    if update and exists:
        tip = _commit(root, f"refs/heads/{branch}")
        if not _is_ancestor(root, base, tip):
            refusals.append("base is not an ancestor of the existing branch")
    if not _is_ancestor(root, base, head):
        refusals.append("base is not an ancestor of head")
    if any(_line_kinds(line) for line in message.splitlines()):
        refusals.append("commit message contains a leak pattern")
    return refusals


def build_export(
    root: Path,
    base: str,
    head: str,
    branch: str,
    message_file: Path,
    update: bool,
) -> tuple[dict[str, list[dict[str, Any]]], str]:
    root = root.resolve(strict=True)
    plan = plan_export(root, base, head)
    base_commit = _commit(root, base)
    head_commit = _commit(root, head)
    message = message_file.read_bytes().decode("utf-8", errors="replace")
    refusals = _build_refusals(root, base_commit, head_commit, branch, message, update)
    if refusals:
        raise RefusalError(refusals)
    old_tip = _commit(root, f"refs/heads/{branch}") if update else base_commit
    tree = _new_tree(root, base_commit, head_commit, plan["kept"])
    commit_args = ["commit-tree", tree, "-p", old_tip, "-F", str(message_file)]
    new_commit = _git(root, *commit_args).stdout.decode("ascii").strip()
    if update:
        _git(
            root,
            "update-ref",
            f"refs/heads/{branch}",
            new_commit,
            old_tip,
        )
    else:
        _git(root, "branch", "--no-track", branch, new_commit)
    return plan, new_commit


class RefusalError(ExportError):
    def __init__(self, reasons: list[str]) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = reasons


def _print_plan(plan: dict[str, list[dict[str, Any]]]) -> None:
    for heading in ("cut", "kept", "warnings"):
        print(f"{heading.title()}:")
        for item in plan[heading]:
            detail = item.get("reason", item.get("status", item.get("kind", "")))
            line = f" line {item['line']}" if "line" in item else ""
            print(f"- {item['path']}{line}: {detail}")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "build"):
        command = commands.add_parser(name)
        command.add_argument("--root", type=Path, default=Path("."))
        command.add_argument("--base", required=True)
        command.add_argument("--head", default="HEAD")
        command.add_argument("--json", action="store_true")
        if name == "build":
            command.add_argument("--branch", required=True)
            command.add_argument("--message-file", type=Path, required=True)
            command.add_argument("--update", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    try:
        if arguments.command == "plan":
            plan = plan_export(arguments.root, arguments.base, arguments.head)
            if arguments.json:
                print(json.dumps(plan, ensure_ascii=True, sort_keys=True))
            else:
                _print_plan(plan)
            return 0
        plan, commit = build_export(
            arguments.root,
            arguments.base,
            arguments.head,
            arguments.branch,
            arguments.message_file,
            arguments.update,
        )
        if arguments.json:
            print(
                json.dumps(
                    {**plan, "branch": arguments.branch, "commit": commit},
                    ensure_ascii=True,
                    sort_keys=True,
                )
            )
        else:
            _print_plan(plan)
            print(f"Built branch: {arguments.branch}")
            print(f"Commit: {commit}")
        return 0
    except RefusalError as error:
        for reason in error.reasons:
            print(f"refused: {reason}", file=sys.stderr)
        return 2
    except (ExportError, OSError, ValueError) as error:
        print(f"pr-export: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
