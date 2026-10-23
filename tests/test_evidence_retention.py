from __future__ import annotations

import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from collections.abc import Sequence
from pathlib import Path
from unittest.mock import patch

from tools import evidence_retention as subject

TOOL = Path(__file__).resolve().parents[1] / "tools" / "evidence_retention.py"
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_OPTIONAL_LOCKS": "0",
    "GIT_AUTHOR_NAME": "fixture",
    "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
    "GIT_COMMITTER_NAME": "fixture",
    "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        cwd=cwd,
        env={**GIT_ENV, "HOME": os.environ["HOME"]},
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def repository(path: Path) -> Path:
    path.mkdir(parents=True)
    git(path, "init", "--quiet", "-b", "main")
    (path / "tracked.txt").write_text("base\n", encoding="utf-8")
    git(path, "add", "tracked.txt")
    git(path, "commit", "--quiet", "-m", "base")
    return path


def clone(source: Path, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    git(source.parent, "clone", "--quiet", "--shared", str(source), str(destination))
    return destination


def worktree(source: Path, destination: Path, *, locked: bool = False) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    git(source, "worktree", "add", "--quiet", "--detach", str(destination), "HEAD")
    if locked:
        git(source, "worktree", "lock", str(destination))
    return destination


def make_run(root: Path, name: str, state: str = "closed") -> Path:
    run = root / name
    run.mkdir(parents=True)
    if state == "closed":
        (run / "STATE.md").write_text(
            "# Run\nEvidence status: closed\n", encoding="utf-8"
        )
    elif state == "active":
        (run / "STATE.md").write_text(
            "# Run\nEvidence status: active\n", encoding="utf-8"
        )
    return run


def file_digest(path: Path) -> str:
    entries: list[str] = []
    for directory, dirs, files in os.walk(path, followlinks=False):
        names = files + [
            name for name in dirs if os.path.islink(os.path.join(directory, name))
        ]
        for name in names:
            full = Path(directory) / name
            relative = full.relative_to(path).as_posix()
            info = os.lstat(full)
            if stat.S_ISLNK(info.st_mode):
                entries.append(f"L {relative} {os.readlink(full)}")
            elif stat.S_ISREG(info.st_mode):
                entries.append(
                    f"F {relative} {hashlib.sha256(full.read_bytes()).hexdigest()}"
                )
    return hashlib.sha256("\n".join(sorted(entries)).encode()).hexdigest()


def registrations(repo: Path) -> str:
    return git(repo, "worktree", "list", "--porcelain")


class EvidenceRetentionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="evidence-retention-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.home = self.base / "home"
        self.home.mkdir()
        home_environment = patch.dict(os.environ, {"HOME": str(self.home)})
        home_environment.start()
        self.addCleanup(home_environment.stop)
        self.root = self.base / "root"
        self.root.mkdir()
        self.outside = self.base / "outside"
        self.outside.mkdir()

    def invoke(
        self,
        *args: str | Path,
        home: Path | None = None,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        environment = {**os.environ, "PYTHONPATH": ""}
        if home is not None:
            environment["HOME"] = str(home)
        return subprocess.run(
            [sys.executable, str(TOOL), *(str(argument) for argument in args)],
            cwd=cwd or self.base,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )

    def main(self, *args: str | Path) -> tuple[int, str]:
        output = io.StringIO()
        with (
            patch.object(subject, "open_handle_paths", return_value=[]),
            redirect_stdout(output),
        ):
            status = subject.main([str(argument) for argument in args])
        return status, output.getvalue()

    def classified(
        self,
        *repos: Path,
        root: Path | None = None,
        process_paths: Sequence[str] = (),
    ) -> dict[str, object]:
        return subject.classify(
            [root or self.root],
            repos,
            process_table_reader=lambda: list(process_paths),
        )

    @staticmethod
    def entry(document: dict[str, object], name: str) -> dict[str, object]:
        entries = document["runs"]
        assert isinstance(entries, list)
        return next(
            item for item in entries if isinstance(item, dict) and item["name"] == name
        )

    def test_logical_byte_walk_does_not_follow_symlinks(self) -> None:
        run = self.root / "run"
        run.mkdir()
        (run / "ten-bytes.txt").write_bytes(b"0123456789")
        (self.outside / "large.bin").write_bytes(b"x" * 1000)
        (run / "link").symlink_to(self.outside / "large.bin")
        self.assertEqual(subject.regular_bytes(run), 10)

    def test_list_names_only_direct_child_directories(self) -> None:
        names = {make_run(self.root, name).name for name in ("one", "two", "three")}
        (self.root / "loose.txt").write_text("loose\n", encoding="utf-8")
        (self.root / "linked-run").symlink_to(self.outside, target_is_directory=True)
        status, output = self.main("list", "--root", self.root)
        self.assertEqual(status, 0)
        document = json.loads(output)
        self.assertEqual({entry["name"] for entry in document["runs"]}, names)

    def test_list_reports_bytes_and_keeps_root_and_worktree_registration_unchanged(
        self,
    ) -> None:
        source = repository(self.base / "source")
        run = make_run(self.root, "run")
        (run / "ten-bytes.txt").write_bytes(b"0123456789")
        (self.outside / "large.bin").write_bytes(b"x" * 1000)
        (run / "link").symlink_to(self.outside / "large.bin")
        worktree(source, run / "worktrees" / "A")
        before = (file_digest(self.root), registrations(source))
        output = io.StringIO()
        with (
            patch.object(subject, "open_handle_paths", return_value=[]),
            redirect_stdout(output),
        ):
            status = subject.main(
                ["list", "--root", str(self.root), "--repo", str(source)]
            )
        after = (file_digest(self.root), registrations(source))
        document = json.loads(output.getvalue())
        entry = self.entry(document, "run")
        self.assertEqual(status, 0)
        self.assertEqual(entry["bytes"], subject.regular_bytes(run))
        self.assertEqual(entry["status"], "prunable")
        self.assertEqual(before, after)

    def test_list_subprocess_runs_outside_repository_with_repository_pythonpath_filtered(
        self,
    ) -> None:
        run = make_run(self.root, "run")
        (run / "result.txt").write_text("result\n", encoding="utf-8")
        outside_repo = self.base / "outside-repository"
        outside_repo.mkdir()
        result = self.invoke("list", "--root", self.root, cwd=outside_repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [entry["name"] for entry in json.loads(result.stdout)["runs"]], ["run"]
        )
