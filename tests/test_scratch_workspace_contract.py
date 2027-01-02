"""Behavioral contracts for the Git-registry-owned mutation-probe workspace.

Each test creates a disposable repository.  The fixtures intentionally exercise Git and
the filesystem rather than inspecting instruction phrases: a linked worktree must behave
correctly when source configuration disables symlink checkout, when a process is killed,
and when unrelated temporary data sits beside the toolkit's exact managed prefix.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
from collections.abc import Callable, Sequence
import io
import json
import os
from pathlib import Path
import shutil
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any
import unittest
from unittest import mock

from tests.gate_scope import E2E_LEVEL, test_level
from references import scratch_workspace
from references.scratch_workspace import (
    CapacityAdmissionError,
    CapacityLimits,
    Lease,
    ScratchWorkspace as _ScratchWorkspace,
    ScratchWorkspaceError,
    ScratchWorkspaceSafetyError,
    audit_workspace,
    capacity_refusal,
    main,
    managed_root_for,
    recover_stale_workspaces,
    resolve_repository,
)
from tools import probe_runner


_TEST_CAPACITY = CapacityLimits(
    max_live_owners=32,
    max_managed_bytes=1 << 40,
    min_free_bytes=1,
)


def _module_subprocess_calls(tree: ast.AST, attribute: str) -> list[ast.Call]:
    """Every `subprocess.<attribute>(...)` call in one parsed module."""
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "subprocess"
        and node.func.attr == attribute
    ]


def _bounded_wait_targets(scope: ast.AST) -> set[str]:
    """Names waited on by a bounded `communicate(timeout=…)` inside one scope."""
    return {
        node.func.value.id
        for node in ast.walk(scope)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "communicate"
        and isinstance(node.func.value, ast.Name)
        and any(keyword.arg == "timeout" for keyword in node.keywords)
    }


def _unbounded_popen_lines(tree: ast.Module) -> list[int]:
    """Line numbers of `subprocess.Popen` calls that no bounded wait covers.

    `Popen` accepts no `timeout` keyword, so its deadline lives on the wait
    instead of on the call.  A call counts as bounded only when it is assigned to
    a plain name and that same name is waited on by a `communicate(timeout=…)`
    inside the innermost function the call sits in.  A `Popen` whose result is
    never assigned, one whose object is never waited on, and a `communicate()`
    carrying no `timeout` therefore all remain unbounded — the invariant is
    widened to a second shape, not relaxed, and no call site is exempted by line
    number.
    """
    assigned_names: dict[int, str] = {
        id(node.value): node.targets[0].id
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and isinstance(node.value, ast.Call)
    }
    scopes = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    unbounded: list[int] = []
    for call in _module_subprocess_calls(tree, "Popen"):
        holder = assigned_names.get(id(call))
        enclosing = [
            scope for scope in scopes if any(node is call for node in ast.walk(scope))
        ]
        if holder is None or not enclosing:
            unbounded.append(call.lineno)
            continue
        innermost = max(enclosing, key=lambda scope: scope.lineno)
        if holder not in _bounded_wait_targets(innermost):
            unbounded.append(call.lineno)
    return sorted(unbounded)


class ScratchWorkspace(_ScratchWorkspace):
    """Keep legacy lifecycle cases focused while production requires explicit limits."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        kwargs.setdefault("capacity_limits", _TEST_CAPACITY)
        super().__init__(*args, **kwargs)  # type: ignore[arg-type]


class CapacityRefusalTests(unittest.TestCase):
    def test_each_allocator_limit_refuses_at_its_boundary(self) -> None:
        limits = CapacityLimits(1, 100, 10)
        cases = (
            (("worker:one",), 0, 1, 100, "duplicate-owner"),
            (("worker:other",), 0, 1, 100, "max-live-owners-exceeded"),
            ((), 51, 50, 100, "max-managed-bytes-exceeded"),
            ((), 0, 50, 59, "min-free-bytes-reserve"),
        )
        for live_owners, managed, estimate, free, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(
                    capacity_refusal(
                        "worker:one", limits, live_owners, managed, estimate, free
                    ),
                    expected,
                )
        self.assertIsNone(capacity_refusal("worker:one", limits, (), 50, 50, 60))


@test_level(E2E_LEVEL)
class ScratchWorkspaceContractTests(unittest.TestCase):
    """Disposable-repository proof for the managed probe-worktree contract."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(
            prefix="scratch-workspace-contract-"
        )
        self.temp_root = Path(self.temporary.name)
        self.repository = self.temp_root / "source repo"
        self.platform_temp = self.temp_root / "platform temp"
        self.platform_temp.mkdir()
        self._git("init", "-q", self.repository)
        self._git(
            "-C", self.repository, "config", "user.email", "tests@example.invalid"
        )
        self._git(
            "-C", self.repository, "config", "user.name", "Scratch Workspace Tests"
        )
        (self.repository / "tracked.txt").write_text("base\n", encoding="utf-8")
        (self.repository / "owned.txt").write_text(
            "committed owner bytes\n", encoding="utf-8"
        )
        (self.repository / "deleted.txt").write_text(
            "delete in overlay\n", encoding="utf-8"
        )
        (self.repository / "targets").mkdir()
        (self.repository / "targets" / "value.txt").write_text(
            "link target\n", encoding="utf-8"
        )
        os.symlink("targets/value.txt", self.repository / "tracked-link")
        self._git("-C", self.repository, "add", ".")
        self._git("-C", self.repository, "commit", "-qm", "base")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()
        (self.repository / "tracked.txt").write_text("later commit\n", encoding="utf-8")
        self._git("-C", self.repository, "add", "tracked.txt")
        self._git("-C", self.repository, "commit", "-qm", "later")
        # A repository-level false value is the historical regression.  Worktree add and
        # reset must override it per command, without changing this value.
        self._git("-C", self.repository, "config", "core.symlinks", "false")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    @staticmethod
    def _git(*args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *(os.fspath(arg) for arg in args)],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    @staticmethod
    def _dash_c_keys(command: Sequence[str]) -> set[str]:
        """Return every config key passed as a `-c key=value` pair in one Git argv."""
        keys: set[str] = set()
        for index, token in enumerate(command):
            if token == "-c" and index + 1 < len(command):
                keys.add(command[index + 1].split("=", 1)[0])
        return keys

    @staticmethod
    def _tree_snapshot(root: Path) -> tuple[tuple[str, str, bytes | str], ...]:
        """A byte-and-link snapshot that does not follow symlinks."""
        items: list[tuple[str, str, bytes | str]] = []
        if not root.exists() and not root.is_symlink():
            return ()
        for current, directories, files in os.walk(root, followlinks=False):
            current_path = Path(current)
            names = sorted([*directories, *files])
            for name in names:
                path = current_path / name
                relative = path.relative_to(root).as_posix()
                if path.is_symlink():
                    items.append((relative, "symlink", os.readlink(path)))
                elif path.is_dir():
                    items.append((relative, "directory", ""))
                else:
                    items.append((relative, "file", path.read_bytes()))
        return tuple(items)

    @staticmethod
    def _xattr_snapshot(path: Path) -> tuple[tuple[str, bytes], ...]:
        """Return stable extended-attribute bytes when the host exposes `xattr`."""
        executable = shutil.which("xattr")
        if executable is None:
            return ()
        names = subprocess.run(
            [executable, os.fspath(path)],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if names.returncode:
            return ()
        attributes: list[tuple[str, bytes]] = []
        for name in sorted(filter(None, names.stdout.splitlines())):
            value = subprocess.run(
                [executable, "-p", name, os.fspath(path)],
                check=True,
                capture_output=True,
            ).stdout
            attributes.append((name, value))
        return tuple(attributes)

    def _write_host_metadata(self, path: Path, payload: bytes) -> None:
        path.write_bytes(payload)
        executable = shutil.which("xattr")
        if executable is None:
            return
        completed = subprocess.run(
            [
                executable,
                "-w",
                "com.openai.scratch-workspace-contract",
                "preserve-this-attribute",
                os.fspath(path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if sys.platform == "darwin":
            self.assertEqual(completed.returncode, 0, completed.stderr)

    def _host_metadata_snapshot(
        self, path: Path
    ) -> tuple[bytes, tuple[tuple[str, bytes], ...]]:
        return path.read_bytes(), self._xattr_snapshot(path)

    @staticmethod
    def _git_requiring_clean_metadata(metadata: Path) -> Callable[..., object]:
        """Model Git's observed refusal while checkout-local metadata remains.

        This is a model, not the reader.  It pins the fallback ordering under a
        refusal a future Git may stop producing, and under it the real
        `git worktree remove --force` never runs.  The unmocked reader for that
        removal is
        `test_real_git_teardown_removes_a_checkout_holding_host_metadata`.
        """
        original_run_git = scratch_workspace._run_git

        def run_git(*args: object, **kwargs: object) -> object:
            command = args[1]
            if (
                isinstance(command, (list, tuple))
                and tuple(os.fspath(part) for part in command)
                == (
                    "worktree",
                    "remove",
                    "--force",
                    os.fspath(metadata.parent),
                )
                and metadata.is_file()
            ):
                raise ScratchWorkspaceError(
                    "simulated metadata-sensitive Git worktree removal"
                )
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        return run_git

    def _crash_owner(
        self,
        owner: str = "worker:crashed",
        *,
        add_host_metadata: bool = False,
        external_temp_storage: bool = False,
        overlay: str = "",
    ) -> subprocess.CompletedProcess[str]:
        script = """
from pathlib import Path
import os
import signal
import sys
from references.scratch_workspace import CapacityLimits, ScratchWorkspace

with ScratchWorkspace(
    Path(sys.argv[1]),
    sys.argv[2],
    ref=sys.argv[3],
    capacity_limits=CapacityLimits(32, 1 << 40, 1),
    temporary_root=Path(sys.argv[4]),
    capabilities=(['external-temporary-storage'] if sys.argv[6] == 'external' else []),
    owned_paths=([sys.argv[7]] if sys.argv[7] else []),
) as workspace:
    path = workspace.prepare(([sys.argv[7]] if sys.argv[7] else []))
    if sys.argv[6] == "external":
        temp_path = workspace.external_temp_path
        assert temp_path is not None
        temp_path.joinpath("crash-owned.txt").write_text("lease")
    if sys.argv[5] == "metadata":
        (path / ".DS_Store").write_bytes(b"crashed-owner-metadata\\x00")
    os.kill(os.getpid(), signal.SIGKILL)
"""
        return subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                os.fspath(self.repository),
                owner,
                self.base_sha,
                os.fspath(self.platform_temp),
                "metadata" if add_host_metadata else "none",
                "external" if external_temp_storage else "default",
                overlay,
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def _attribute_fixture(self, name: str) -> tuple[Path, str]:
        """A disposable repository carrying pinned attribute leaves in two directories."""
        repository = self.temp_root / name
        self._git("init", "-q", repository)
        self._git("-C", repository, "config", "user.email", "tests@example.invalid")
        self._git("-C", repository, "config", "user.name", "Scratch Workspace Tests")
        (repository / ".gitattributes").write_text("* -text\n", encoding="utf-8")
        (repository / "sub").mkdir()
        (repository / "sub" / ".gitattributes").write_text(
            "leaf.txt -text\n", encoding="utf-8"
        )
        (repository / "sub" / "leaf.txt").write_text("leaf\n", encoding="utf-8")
        self._git("-C", repository, "add", ".")
        self._git("-C", repository, "commit", "-qm", "attribute fixture")
        return repository, self._git(
            "-C", repository, "rev-parse", "HEAD"
        ).stdout.strip()

    def _relocated_stale_lease(self) -> tuple[Path, Path]:
        """Crash one owner, then move the repository, leaving a prior-digest stale lease."""
        owner = "worker:relocated-refusals"
        crashed = self._crash_owner(owner)
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        old_identity = resolve_repository(self.repository)
        old_root = managed_root_for(old_identity, self.platform_temp)
        stale_path = old_root / scratch_workspace._owner_path_name(owner)
        self.assertTrue(stale_path.is_dir())
        moved = self.temp_root / "moved source repo"
        self.repository.rename(moved)
        self.repository = moved
        return stale_path, old_identity.common_dir

    def _add_fixture_worktree(self, name: str, reason: str | None) -> Path:
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        root.mkdir(parents=True, exist_ok=True)
        path = root / name
        command = [
            "-C",
            self.repository,
            "-c",
            "core.symlinks=true",
            "worktree",
            "add",
            "--detach",
        ]
        if reason is not None:
            command.extend(["--lock", "--reason", reason])
        command.extend([path, self.base_sha])
        self._git(*command)
        return path

    def _foreign_and_live_fixture(self) -> dict[str, Path]:
        """Build the five shapes recovery must never touch.

        A legacy `tmp.*/probe` tree, foreign platform-temp data, an unregistered sibling
        directory inside the managed root, one live typed lease, and one unlocked
        registry row.  Both `test_worktree_recovery_preserves_foreign_temp_data` and
        `test_next_run_reaps_only_stale_marked_workspaces` assert against these exact
        shapes, so the fixture is factored rather than duplicated.
        """
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        root.mkdir(parents=True, exist_ok=True)
        legacy_probe = self.platform_temp / "tmp.legacy" / "probe"
        legacy_probe.mkdir(parents=True)
        (legacy_probe / "keep.txt").write_text("legacy probe\n", encoding="utf-8")
        claude_501 = self.platform_temp / "claude-501"
        claude_501.mkdir()
        (claude_501 / "keep.txt").write_text(
            "foreign temporary data\n", encoding="utf-8"
        )
        unregistered = root / "unregistered-foreign"
        unregistered.mkdir()
        (unregistered / "keep.txt").write_text("not a registry row\n", encoding="utf-8")
        live_reason = Lease(
            identity.value,
            "worker:live",
            os.getpid(),
            # This process is alive with this exact start identity.
            ScratchWorkspace(
                self.repository,
                "worker:identity",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ).lease.process_start,
            "a" * 32,
            self.base_sha,
        ).to_reason()
        live = self._add_fixture_worktree(
            scratch_workspace._owner_path_name("worker:live"), live_reason
        )
        unlocked = self._add_fixture_worktree("unlocked", None)
        return {
            "legacy": legacy_probe,
            "claude": claude_501,
            "unregistered": unregistered,
            "live": live,
            "unlocked": unlocked,
        }

    def _rows_at(self, path: Path) -> tuple[scratch_workspace.WorktreeRecord, ...]:
        """Every Git registry row whose path is exactly this one."""
        return tuple(
            record
            for record in scratch_workspace.list_worktree_records(
                resolve_repository(self.repository)
            )
            if record.path.absolute() == path.absolute()
        )

    def _assert_owner_released(self, owner: str) -> None:
        """Zero registered rows and no physical path for this owner's checkout."""
        root = managed_root_for(resolve_repository(self.repository), self.platform_temp)
        path = root / scratch_workspace._owner_path_name(owner)
        self.assertEqual(
            self._rows_at(path), (), f"{owner} left a registry row at {path}"
        )
        self.assertIsNone(
            scratch_workspace._lstat(path),
            f"{owner} left its physical checkout at {path}",
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "the managed child boundary is macOS-only"
    )
    def test_serial_probes_reuse_one_workspace(self) -> None:
        """One owner's sequential probes share one checkout carrying one registry row."""
        owner = "worker:serial-reuse"
        workspace = ScratchWorkspace(
            self.repository,
            owner,
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with workspace:
            first = workspace.prepare()
            self.assertEqual(
                len(self._rows_at(first)), 1, "one row after the first probe"
            )
            (first / "tracked.txt").write_text("probe mutation\n", encoding="utf-8")
            second = workspace.prepare()
            self.assertEqual(first, second, "one owner must reuse one serial checkout")
            self.assertEqual(
                (second / "tracked.txt").read_text(encoding="utf-8"),
                "base\n",
                "the reused checkout must be reset to its pinned SHA",
            )
            self.assertEqual(
                len(self._rows_at(second)), 1, "one row after the second probe"
            )
            reason = workspace.lease.to_reason()
            self.assertEqual(
                sum(
                    1
                    for record in scratch_workspace.list_worktree_records(
                        resolve_repository(self.repository)
                    )
                    if record.locked_reason == reason
                ),
                1,
                "this owner's typed lease must hold exactly one row throughout",
            )
        self._assert_owner_released(owner)
        # The owner path name is a deterministic digest of the owner, so a third probe
        # cannot produce a different path for the same owner: the closed workspace
        # refuses outright, and only a distinct owner allocates elsewhere.
        with self.assertRaises(ScratchWorkspaceSafetyError):
            workspace.prepare()
        with ScratchWorkspace(
            self.repository,
            "worker:serial-reuse-successor",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as successor:
            third = successor.prepare()
            self.assertNotEqual(third, first, "a distinct owner takes a distinct path")

    @unittest.skipUnless(
        sys.platform == "darwin", "the managed child boundary is macOS-only"
    )
    def test_all_catchable_exit_paths_remove_owned_workspace(self) -> None:
        """Normal exit, a raised body, and a failed command each release the checkout."""
        normal_owner = "worker:exit-normal"
        with ScratchWorkspace(
            self.repository,
            normal_owner,
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as normal:
            self.assertTrue(normal.prepare().is_dir())
        self._assert_owner_released(normal_owner)

        raised_owner = "worker:exit-raised"
        raised = ScratchWorkspace(
            self.repository,
            raised_owner,
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with self.assertRaises(RuntimeError), raised.operation() as path:
            self.assertTrue(path.is_dir())
            raise RuntimeError("probe body failed")
        self._assert_owner_released(raised_owner)

        failed_owner = "worker:exit-failed-command"
        failed = ScratchWorkspace(
            self.repository,
            failed_owner,
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with failed:
            completed = failed.run(
                (sys.executable, "-c", "raise SystemExit(7)"), check=False
            )
            self.assertEqual(completed.returncode, 7, completed.stderr)
            failed.close()
            self._assert_owner_released(failed_owner)
        self._assert_owner_released(failed_owner)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "the managed child boundary is macOS-only"
    )
    def test_next_run_reaps_only_stale_marked_workspaces(self) -> None:
        """The next owner reclaims one dead typed lease and disturbs nothing else."""
        stale_owner = "worker:stale-reaped"
        crashed = self._crash_owner(stale_owner)
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        stale_path = root / scratch_workspace._owner_path_name(stale_owner)
        self.assertTrue(stale_path.is_dir())
        fixture = self._foreign_and_live_fixture()
        before = {name: self._tree_snapshot(path) for name, path in fixture.items()}
        legacy_xattr = self._xattr_snapshot(fixture["legacy"] / "keep.txt")

        # This is the exact reap `_allocate` runs under the registry lock before it takes
        # capacity: an unlocked row is unsupported managed state, so admission refuses
        # before allocation and only this call can be measured while one is present.
        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(report.reclaimed, (stale_path,), report)
        self.assertIn(fixture["live"], report.preserved, report)
        self.assertIn(fixture["unlocked"], report.preserved, report)
        self.assertIsNone(
            scratch_workspace._lstat(stale_path),
            "the dead typed lease kept its physical checkout",
        )
        for name, path in fixture.items():
            self.assertEqual(
                self._tree_snapshot(path),
                before[name],
                f"recovery disturbed the {name} fixture",
            )
        self.assertEqual(
            self._xattr_snapshot(fixture["legacy"] / "keep.txt"), legacy_xattr
        )
        self.assertEqual(
            len(self._rows_at(fixture["live"])), 1, "the live row was reaped"
        )
        self.assertEqual(
            len(self._rows_at(fixture["unlocked"])), 1, "the unlocked row was reaped"
        )

        # The next owner's own allocation performs that reap.  Capacity admission cannot
        # be proven while an unlocked row or an unregistered sibling sits in the managed
        # root, so drop exactly those two, strand a second dead lease, and allocate.
        self._git(
            "-C", self.repository, "worktree", "remove", "--force", fixture["unlocked"]
        )
        shutil.rmtree(fixture["unregistered"])
        second_owner = "worker:stale-reaped-again"
        second_crash = self._crash_owner(second_owner)
        self.assertLess(second_crash.returncode, 0, second_crash.stderr)
        second_stale = root / scratch_workspace._owner_path_name(second_owner)
        self.assertTrue(second_stale.is_dir())
        remaining = {
            name: path
            for name, path in fixture.items()
            if name not in {"unlocked", "unregistered"}
        }
        with ScratchWorkspace(
            self.repository,
            "worker:next-run",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as successor:
            self.assertTrue(successor.prepare().is_dir())
            self.assertEqual(
                self._rows_at(second_stale),
                (),
                "the next owner left the dead typed lease registered",
            )
            self.assertIsNone(scratch_workspace._lstat(second_stale))
            for name, path in remaining.items():
                self.assertEqual(
                    self._tree_snapshot(path),
                    before[name],
                    f"the next owner's allocation disturbed the {name} fixture",
                )

    @unittest.skipUnless(
        sys.platform == "darwin", "stale managed-worktree recovery is macOS-only"
    )
    def test_stale_recovery_removes_a_copied_directory_overlay(self) -> None:
        overlay = self.repository / "vendor-tree"
        (overlay / "composer").mkdir(parents=True)
        (overlay / "composer" / "autoload.php").write_bytes(b"copied vendor bytes\n")
        os.symlink("composer/autoload.php", overlay / "autoload.php")
        owner = "worker:stale-directory-overlay"
        crashed = self._crash_owner(owner, overlay="vendor-tree")
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        stale_path = root / scratch_workspace._owner_path_name(owner)
        self.assertEqual(
            (stale_path / "vendor-tree/composer/autoload.php").read_bytes(),
            b"copied vendor bytes\n",
        )
        self.assertEqual(
            os.readlink(stale_path / "vendor-tree/autoload.php"),
            "composer/autoload.php",
        )

        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )

        self.assertEqual(report.reclaimed, (stale_path,), report)
        self.assertFalse(stale_path.exists())

    def test_worktree_preserves_functional_probe_contract(self) -> None:
        """Exact SHA, explicit overlay, serial reset, symlinks, and source stability."""
        source_config = self._git(
            "-C", self.repository, "config", "--local", "--list", "--null"
        ).stdout
        source_tracked = (self.repository / "tracked.txt").read_bytes()
        source_link = os.readlink(self.repository / "tracked-link")
        (self.repository / "owned.txt").write_text("overlay bytes\n", encoding="utf-8")
        (self.repository / "deleted.txt").unlink()
        source_status = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout

        identity = resolve_repository(self.repository)
        materializations: list[tuple[str, ...]] = []
        original_run_git = scratch_workspace._run_git

        def record_materialization(*args: object, **kwargs: object) -> object:
            command = args[1]
            if isinstance(command, (list, tuple)):
                materializations.append(tuple(os.fspath(part) for part in command))
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        with (
            ScratchWorkspace(
                self.repository,
                "worker:one",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
                owned_paths=("owned.txt", "deleted.txt"),
            ) as workspace,
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                side_effect=record_materialization,
            ),
        ):
            self.assertIsNone(workspace.path, "no probe must allocate nothing")
            first = workspace.prepare(("owned.txt", "deleted.txt"))
            self.assertEqual(
                self._git("-C", first, "rev-parse", "HEAD").stdout.strip(),
                self.base_sha,
            )
            self.assertEqual(
                (first / "tracked.txt").read_text(encoding="utf-8"), "base\n"
            )
            self.assertEqual(
                (first / "owned.txt").read_text(encoding="utf-8"), "overlay bytes\n"
            )
            self.assertFalse((first / "deleted.txt").exists())
            self.assertTrue((first / "tracked-link").is_symlink())
            self.assertEqual(os.readlink(first / "tracked-link"), source_link)
            self.assertFalse((first / ".git" / "objects").exists())
            common = self._git(
                "-C", first, "rev-parse", "--path-format=absolute", "--git-common-dir"
            ).stdout.strip()
            self.assertEqual(Path(common).resolve(), identity.common_dir)

            (first / "tracked.txt").write_text("probe mutation\n", encoding="utf-8")
            second = workspace.prepare(("owned.txt", "deleted.txt"))
            self.assertEqual(first, second, "one owner reuses one serial checkout")
            self.assertEqual(
                (second / "tracked.txt").read_text(encoding="utf-8"), "base\n"
            )
            self.assertIn(
                (
                    "-c",
                    f"core.hooksPath={os.devnull}",
                    "-c",
                    f"core.attributesFile={os.devnull}",
                    "-c",
                    "submodule.recurse=false",
                    "-c",
                    "core.symlinks=true",
                    "worktree",
                    "add",
                ),
                [command[:10] for command in materializations],
            )
            self.assertGreaterEqual(
                sum(
                    command[:10]
                    == (
                        "-c",
                        f"core.hooksPath={os.devnull}",
                        "-c",
                        f"core.attributesFile={os.devnull}",
                        "-c",
                        "submodule.recurse=false",
                        "-c",
                        "core.symlinks=true",
                        "reset",
                        "--hard",
                    )
                    for command in materializations
                ),
                2,
            )
            # CR-05: `submodule.recurse` must be a `-c` key on every materialising command
            # this workspace runs, derived from the recorded argv rather than pinned to a
            # literal length — a repository-local `submodule.recurse=true` target otherwise
            # fails `reset --hard` only after the checkout already exists on disk.
            materializing_commands = [
                command
                for command in materializations
                if ("worktree" in command and "add" in command)
                or ("reset" in command and "--hard" in command)
                or ("clean" in command and "-ffdx" in command)
            ]
            self.assertTrue(
                materializing_commands,
                "no materialising command was captured; the derived-key assertion below "
                "would be vacuous",
            )
            for command in materializing_commands:
                self.assertIn(
                    "submodule.recurse",
                    self._dash_c_keys(command),
                    f"submodule.recurse missing from a materialising command: {command}",
                )
            with self.assertRaises(ScratchWorkspaceSafetyError):
                workspace.prepare(("tracked.txt",))

            with ScratchWorkspace(
                self.repository,
                "worker:two",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as other:
                other_path = other.prepare()
                self.assertNotEqual(first, other_path)
                active = audit_workspace(
                    self.repository, temporary_root=self.platform_temp
                )
                self.assertTrue(active.is_ok())
                self.assertEqual(active.managed_registered_count, 2)
                self.assertEqual(active.managed_path_count, 2)
                self.assertEqual(active.unique_common_directory_count, 1)
                self.assertEqual(active.private_object_stores, ())

        clean = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertTrue(clean.is_ok(assert_clean=True), clean.as_dict())
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            source_status,
        )
        # The current source's worktree bytes and local config did not change; the status
        # expectation above is only our deliberately-owned overlay mutation.
        self.assertEqual((self.repository / "tracked.txt").read_bytes(), source_tracked)
        self.assertEqual(os.readlink(self.repository / "tracked-link"), source_link)
        self.assertEqual(
            self._git(
                "-C", self.repository, "config", "--local", "--list", "--null"
            ).stdout,
            source_config,
        )

    def test_full_ref_and_declared_overlay_are_required_before_allocation(self) -> None:
        """Moving refs and undeclared overlays fail without leaving a managed checkout."""
        root = managed_root_for(resolve_repository(self.repository), self.platform_temp)
        for ref in ("HEAD", self.base_sha[:12], "0" * 40):
            with self.subTest(ref=ref), self.assertRaises(ScratchWorkspaceError):
                ScratchWorkspace(
                    self.repository,
                    "worker:strict-ref",
                    ref=ref,
                    temporary_root=self.platform_temp,
                )
        self._git(
            "-C", self.repository, "tag", "-am", "annotated", "v-tag", self.base_sha
        )
        tag_object = self._git(
            "-C", self.repository, "rev-parse", "v-tag^{tag}"
        ).stdout.strip()
        with self.assertRaises(ScratchWorkspaceSafetyError):
            ScratchWorkspace(
                self.repository,
                "worker:tag-object",
                ref=tag_object,
                temporary_root=self.platform_temp,
            )
        with self.assertRaises(ScratchWorkspaceSafetyError):
            ScratchWorkspace(
                self.repository,
                "anonymous",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            )
        self.assertFalse(
            root.exists(), "invalid constructor inputs must allocate nothing"
        )

        with ScratchWorkspace(
            self.repository,
            "worker:empty-overlay",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            with self.assertRaises(ScratchWorkspaceSafetyError):
                workspace.prepare(("owned.txt",))
            self.assertIsNone(workspace.path)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_reset_restores_raw_pinned_attributes_before_git_reads_them(self) -> None:
        """Every reset observes exact pinned attrs and no child-created attr leaf."""
        root_attributes = self.repository / ".gitattributes"
        nested_attributes = self.repository / "targets" / ".gitattributes"
        root_attributes.write_bytes(b"*.txt scratch-contract=root\n")
        root_attributes.chmod(0o755)
        nested_attributes.write_bytes(b"*.txt scratch-contract=nested\n")
        self._git(
            "-C", self.repository, "add", ".gitattributes", "targets/.gitattributes"
        )
        self._git("-C", self.repository, "commit", "-qm", "pinned safe attributes")
        pinned_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()
        expected = (
            root_attributes.read_bytes(),
            stat.S_IMODE(os.lstat(root_attributes).st_mode),
            nested_attributes.read_bytes(),
            stat.S_IMODE(os.lstat(nested_attributes).st_mode),
        )
        observations: list[tuple[bytes, int, bytes, int, bool]] = []
        original_run_git = scratch_workspace._run_git

        def observe_reset(*args: object, **kwargs: object) -> object:
            source = Path(os.fspath(args[0]))
            command = args[1]
            if (
                isinstance(command, (list, tuple))
                and "reset" in command
                and "--hard" in command
            ):
                observations.append(
                    (
                        source.joinpath(".gitattributes").read_bytes(),
                        stat.S_IMODE(
                            os.lstat(source.joinpath(".gitattributes")).st_mode
                        ),
                        source.joinpath("targets", ".gitattributes").read_bytes(),
                        stat.S_IMODE(
                            os.lstat(
                                source.joinpath("targets", ".gitattributes")
                            ).st_mode
                        ),
                        source.joinpath("untracked", "deep", ".gitattributes").exists(),
                    )
                )
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        with (
            ScratchWorkspace(
                self.repository,
                "worker:pinned-attributes",
                ref=pinned_sha,
                temporary_root=self.platform_temp,
            ) as workspace,
            mock.patch.object(scratch_workspace, "_run_git", side_effect=observe_reset),
        ):
            path = workspace.prepare()
            path.joinpath(".gitattributes").write_bytes(b"hostile root bytes\n")
            path.joinpath("targets", ".gitattributes").write_bytes(
                b"hostile nested bytes\n"
            )
            child_attributes = path / "untracked" / "deep" / ".gitattributes"
            child_attributes.parent.mkdir(parents=True)
            child_attributes.write_bytes(b"*.txt filter=hostile\n")
            workspace.prepare()

        self.assertEqual(
            observations,
            [(*expected, False), (*expected, False)],
        )
        self.assertEqual(root_attributes.read_bytes(), expected[0])
        self.assertEqual(nested_attributes.read_bytes(), expected[2])
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_teardown_cleans_owned_host_metadata_and_audits_clean(self) -> None:
        """Host metadata inside an exact registered checkout is owned teardown data."""
        with ScratchWorkspace(
            self.repository,
            "worker:owned-host-metadata",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            metadata = path / ".DS_Store"
            self._write_host_metadata(metadata, b"owned-host-metadata\x00")
            self.assertTrue(metadata.is_file())
            if sys.platform == "darwin":
                self.assertTrue(self._xattr_snapshot(metadata))
            with mock.patch.object(
                scratch_workspace,
                "_run_git",
                side_effect=self._git_requiring_clean_metadata(metadata),
            ):
                workspace.close()
        self.assertFalse(path.exists())
        clean = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertTrue(clean.is_ok(assert_clean=True), clean.as_dict())
        self.assertEqual(clean.managed_registered_count, 0)
        self.assertEqual(clean.managed_path_count, 0)
        self.assertEqual(clean.logical_bytes, 0)

    @unittest.skipUnless(
        sys.platform == "darwin",
        "the managed child boundary is macOS-only, and the metadata-sensitive "
        "worktree removal this measures is a Darwin filesystem behaviour",
    )
    def test_real_git_teardown_removes_a_checkout_holding_host_metadata(self) -> None:
        """Real Git, no patch: the recorded 255 `Directory not empty` teardown path.

        Host-conditional form of this card's falsifiability bullet.  Reverting the
        `clean -ffdx` in `_remove_registered_path` reddens this test only on a host
        whose real `git worktree remove --force` refuses while untracked host
        metadata remains inside the checkout — the host that produced the recorded
        255.  Anywhere else it is a green control, and that is a property of Git
        rather than a gap in these assertions: the removal has to delete a strict
        superset of what the clean deletes, so every obstruction that stops the
        clean stops the removal too, and every obstruction that stops only the
        removal sits on content the clean cannot help with.  Measured on Apple Git
        2.50.1 over eleven untracked shapes — plain metadata, nested repository,
        nested gitfile, unreadable empty directory, owner-unwritable directory with
        a file, `uchg` file, `uchg` directory, `uappnd` directory, socket, FIFO,
        registered nested worktree — there is none where the clean succeeds and the
        removal fails, so no assertion added here can make that mutation observable
        on this host.  The half of the same teardown that *is* observable on every
        host is `_restore_owner_directory_access`, which the owner-unwritable
        directory planted below reddens.
        """
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        family = root.parent
        family.mkdir(parents=True, exist_ok=True)
        beside_metadata = family / ".DS_Store"
        self._write_host_metadata(beside_metadata, b"beside-root-host-metadata\x00")
        before_beside = self._host_metadata_snapshot(beside_metadata)
        self.assertTrue(before_beside[1])

        with ScratchWorkspace(
            self.repository,
            "worker:real-git-host-metadata",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            metadata = path / ".DS_Store"
            self._write_host_metadata(metadata, b"real-git-host-metadata\x00")
            self.assertTrue(self._xattr_snapshot(metadata))
            # `_restore_owner_directory_access` is the other half of the same
            # teardown: without it `clean -ffdx` exits non-zero on this directory
            # and the metadata reaches `worktree remove` unremoved.
            wedge = path / "owner-unwritable"
            wedge.mkdir()
            (wedge / "residue.txt").write_text("probe residue\n", encoding="utf-8")
            wedge.chmod(0o500)
            # No `mock.patch` anywhere in this test: this is the real reader.
            workspace.close()

        self.assertEqual(
            [
                record.path
                for record in scratch_workspace.list_worktree_records(identity)
                if record.path.absolute() == path.absolute()
            ],
            [],
        )
        with self.assertRaises(FileNotFoundError):
            os.lstat(path)
        clean = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertTrue(clean.is_ok(assert_clean=True), clean.as_dict())
        self.assertEqual(clean.managed_registered_count, 0)
        self.assertEqual(clean.managed_path_count, 0)
        self.assertEqual(clean.logical_bytes, 0)
        self.assertEqual(self._host_metadata_snapshot(beside_metadata), before_beside)

        # The zero above is a real reading rather than a blind audit: the same
        # audit still reports a foreign root-level file it did not put there.
        root.mkdir(parents=True, exist_ok=True)
        foreign = root / ".DS_Store"
        self._write_host_metadata(foreign, b"foreign-root-host-metadata\x00")
        after = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(after.is_ok(assert_clean=True), after.as_dict())
        self.assertEqual(after.managed_registered_count, 0)
        self.assertEqual(after.managed_path_count, 1)
        self.assertIn("unregistered-path", after.rows[0].issues)
        self.assertEqual(foreign.read_bytes(), b"foreign-root-host-metadata\x00")

    def test_stale_recovery_cleans_owned_host_metadata(self) -> None:
        """The next owner reclaims a dead exact lease through the same clean teardown."""
        crashed = self._crash_owner(
            "worker:stale-host-metadata", add_host_metadata=True
        )
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        stale = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertEqual(stale.managed_registered_count, 1, stale.as_dict())
        self.assertEqual(stale.rows[0].lease_state, "stale")
        stale_path = Path(stale.rows[0].path)
        self.assertEqual(
            (stale_path / ".DS_Store").read_bytes(), b"crashed-owner-metadata\x00"
        )

        with (
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                side_effect=self._git_requiring_clean_metadata(
                    stale_path / ".DS_Store"
                ),
            ),
            ScratchWorkspace(
                self.repository,
                "worker:after-stale-host-metadata",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as next_owner,
        ):
            next_path = next_owner.prepare()
            self.assertFalse(stale_path.exists())
            self.assertNotEqual(stale_path, next_path)
            live = audit_workspace(self.repository, temporary_root=self.platform_temp)
            self.assertTrue(live.is_ok(), live.as_dict())
            self.assertEqual(live.managed_registered_count, 1)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_teardown_survives_a_child_left_unwritable_directory(self) -> None:
        """An unwritable leftover no longer wedges the repository for every later probe."""
        with ScratchWorkspace(
            self.repository,
            "worker:unwritable-residue",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            wedge = path / "child-left-unwritable"
            wedge.mkdir()
            (wedge / "residue.txt").write_text("child residue\n", encoding="utf-8")
            # An ordinary outcome for an arbitrary project's test suite: `git clean -ffdx`
            # exits 1 here, and teardown used to abandon the lease on that exit.
            wedge.chmod(0o500)
        self.assertFalse(path.exists())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

        with ScratchWorkspace(
            self.repository,
            "worker:after-unwritable-residue",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as later:
            self.assertTrue(later.prepare().is_dir())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_unwritable_repair_runs_only_after_the_registered_row_proof(self) -> None:
        """The chmod walk is charged to a proven lease, never to an unproven path."""
        identity = resolve_repository(self.repository)
        order: list[str] = []
        original_registered_row = scratch_workspace._registered_row
        original_restore = scratch_workspace._restore_owner_directory_access

        def record_row(*args: object, **kwargs: object) -> object:
            order.append("registered-row")
            return original_registered_row(*args, **kwargs)  # type: ignore[arg-type]

        def record_restore(*args: object, **kwargs: object) -> object:
            order.append("restore")
            return original_restore(*args, **kwargs)  # type: ignore[arg-type]

        with ScratchWorkspace(
            self.repository,
            "worker:restore-ordering",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            workspace.prepare()
            with (
                mock.patch.object(
                    scratch_workspace, "_registered_row", side_effect=record_row
                ),
                mock.patch.object(
                    scratch_workspace,
                    "_restore_owner_directory_access",
                    side_effect=record_restore,
                ),
            ):
                workspace.close()
        self.assertIn("restore", order)
        self.assertIn("registered-row", order)
        self.assertLess(order.index("registered-row"), order.index("restore"), order)

        foreign = self.platform_temp / "foreign-unwritable"
        (foreign / "locked").mkdir(parents=True)
        (foreign / "locked" / "control.txt").write_text("foreign\n", encoding="utf-8")
        (foreign / "locked").chmod(0o500)
        try:
            with self.assertRaises(ScratchWorkspaceSafetyError):
                scratch_workspace._remove_registered_path(
                    identity,
                    managed_root_for(identity, self.platform_temp),
                    foreign,
                    "not a lease",
                )
            self.assertEqual(stat.S_IMODE(os.lstat(foreign / "locked").st_mode), 0o500)
        finally:
            (foreign / "locked").chmod(0o700)

    def test_teardown_revalidates_the_row_after_clean_before_unlock(self) -> None:
        """A changed lease after exact clean is preserved without unlock or remove."""
        identity = resolve_repository(self.repository)
        commands: list[tuple[str, ...]] = []
        with ScratchWorkspace(
            self.repository,
            "worker:row-revalidation",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            reason = workspace.lease.to_reason()
            row = scratch_workspace._registered_row(
                identity, workspace.managed_root, path, reason
            )
            self.assertIsNotNone(row)
            original_run_git = scratch_workspace._run_git

            def record_git(*args: object, **kwargs: object) -> object:
                command = args[1]
                if isinstance(command, (list, tuple)):
                    commands.append(tuple(os.fspath(part) for part in command))
                return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

            with (
                mock.patch.object(
                    scratch_workspace, "_registered_row", side_effect=(row, None)
                ),
                mock.patch.object(
                    scratch_workspace, "_run_git", side_effect=record_git
                ),
                self.assertRaisesRegex(
                    ScratchWorkspaceSafetyError, "registered lease changed after clean"
                ),
            ):
                workspace.close()

        self.assertEqual(
            commands,
            [
                (
                    "-c",
                    f"core.hooksPath={os.devnull}",
                    "-c",
                    f"core.attributesFile={os.devnull}",
                    "-c",
                    "submodule.recurse=false",
                    "clean",
                    "-ffdx",
                )
            ],
        )
        scratch_workspace._remove_registered_path(
            identity, workspace.managed_root, path, reason
        )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_orphaned_path_after_git_remove_fails_closed(self) -> None:
        """Git failure or success after unregistering cannot hide surviving bytes."""
        for outcome in ("failure", "success"):
            with self.subTest(outcome=outcome):
                backup = self.temp_root / f"orphan-backup-{outcome}"
                before_tree: tuple[tuple[str, str, bytes | str], ...] = ()
                original_run_git = scratch_workspace._run_git

                with ScratchWorkspace(
                    self.repository,
                    f"worker:orphan-after-remove-{outcome}",
                    ref=self.base_sha,
                    temporary_root=self.platform_temp,
                ) as workspace:
                    path = workspace.prepare()
                    tracked = path / "tracked.txt"
                    tracked.write_bytes(f"orphan-evidence:{outcome}\x00".encode())

                    def unregister_but_restore_path(
                        *args: object,
                        expected_path: Path = path,
                        backup_path: Path = backup,
                        remove_outcome: str = outcome,
                        run_git: Callable[..., object] = original_run_git,
                        **kwargs: object,
                    ) -> object:
                        nonlocal before_tree
                        command = args[1]
                        if isinstance(command, (list, tuple)) and tuple(
                            os.fspath(part) for part in command[-4:]
                        ) == (
                            "worktree",
                            "remove",
                            "--force",
                            os.fspath(expected_path),
                        ):
                            before_tree = self._tree_snapshot(expected_path)
                            shutil.copytree(expected_path, backup_path, symlinks=True)
                            result = run_git(*args, **kwargs)
                            shutil.copytree(backup_path, expected_path, symlinks=True)
                            if remove_outcome == "failure":
                                raise ScratchWorkspaceError(
                                    "simulated Git failure after unregistering the path"
                                )
                            return result
                        return run_git(*args, **kwargs)

                    with (
                        mock.patch.object(
                            scratch_workspace,
                            "_run_git",
                            side_effect=unregister_but_restore_path,
                        ),
                        self.assertRaisesRegex(
                            ScratchWorkspaceSafetyError,
                            "exact physical path remains",
                        ),
                    ):
                        workspace.close()

                self.assertTrue(before_tree)
                self.assertEqual(self._tree_snapshot(path), before_tree)
                audit = audit_workspace(
                    self.repository, temporary_root=self.platform_temp
                )
                self.assertFalse(audit.is_ok(assert_clean=True), audit.as_dict())
                self.assertEqual(audit.managed_registered_count, 0)
                self.assertIn(os.fspath(path), audit.registry_path_divergence)
                row = next(row for row in audit.rows if row.path == os.fspath(path))
                self.assertIn("unregistered-path", row.issues)
                shutil.rmtree(path)
                scratch_workspace._empty_parent_if_safe(workspace.managed_root)

    def test_registry_row_after_successful_remove_fails_closed(self) -> None:
        """A successful remove cannot hide an exact row whose physical path vanished."""
        identity = resolve_repository(self.repository)
        original_run_git = scratch_workspace._run_git
        original_records = scratch_workspace.list_worktree_records
        removed = False

        with ScratchWorkspace(
            self.repository,
            "worker:registry-after-remove",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            registered_row = scratch_workspace._registered_row(
                identity, workspace.managed_root, path, workspace.lease.to_reason()
            )
            self.assertIsNotNone(registered_row)

            def record_remove(*args: object, **kwargs: object) -> object:
                nonlocal removed
                command = args[1]
                result = original_run_git(*args, **kwargs)  # type: ignore[arg-type]
                if isinstance(command, (list, tuple)) and tuple(
                    os.fspath(part) for part in command[-4:]
                ) == (
                    "worktree",
                    "remove",
                    "--force",
                    os.fspath(path),
                ):
                    removed = True
                return result

            def retain_removed_row(
                observed_identity: scratch_workspace.RepositoryIdentity,
            ) -> tuple[scratch_workspace.WorktreeRecord, ...]:
                records = original_records(observed_identity)
                if removed and observed_identity == identity:
                    return (*records, registered_row)
                return records

            with (
                mock.patch.object(
                    scratch_workspace, "_run_git", side_effect=record_remove
                ),
                mock.patch.object(
                    scratch_workspace,
                    "list_worktree_records",
                    side_effect=retain_removed_row,
                ),
            ):
                with self.assertRaisesRegex(
                    ScratchWorkspaceSafetyError, "exact registry row.*worktree removal"
                ):
                    workspace.close()

                self.assertTrue(removed)
                self.assertFalse(path.exists())
                audit = audit_workspace(
                    self.repository, temporary_root=self.platform_temp
                )
                self.assertFalse(audit.is_ok(assert_clean=True), audit.as_dict())
                self.assertEqual(audit.managed_registered_count, 1)
                self.assertEqual(audit.managed_path_count, 0)
                self.assertIn(os.fspath(path), audit.registry_path_divergence)
                self.assertIn("missing-or-symlinked-path", audit.rows[0].issues)

        clean = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertTrue(clean.is_ok(assert_clean=True), clean.as_dict())

    def test_root_metadata_and_unregistered_sibling_remain_foreign(self) -> None:
        """Root-level host metadata stays byte/xattr identical and keeps audit red."""
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        root.mkdir(parents=True)
        root_metadata = root / ".DS_Store"
        sibling = root / "unregistered-sibling"
        sibling.mkdir()
        sibling_metadata = sibling / ".DS_Store"
        self._write_host_metadata(root_metadata, b"root-host-metadata\x00")
        self._write_host_metadata(sibling_metadata, b"sibling-host-metadata\x00")
        before_root = self._host_metadata_snapshot(root_metadata)
        before_sibling = self._host_metadata_snapshot(sibling_metadata)
        if sys.platform == "darwin":
            self.assertTrue(before_root[1])
            self.assertTrue(before_sibling[1])

        workspace = ScratchWorkspace(
            self.repository,
            "worker:foreign-root-boundary",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with (
            workspace,
            self.assertRaisesRegex(
                scratch_workspace.CapacityAdmissionError,
                "unsupported-managed-state",
            ),
        ):
            workspace.prepare()
        self.assertIsNone(workspace.path)

        self.assertEqual(self._host_metadata_snapshot(root_metadata), before_root)
        self.assertEqual(self._host_metadata_snapshot(sibling_metadata), before_sibling)
        audit = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(audit.is_ok(assert_clean=True), audit.as_dict())
        self.assertEqual(audit.managed_registered_count, 0)
        self.assertEqual(audit.managed_path_count, 2)
        self.assertEqual(
            {Path(row.path).name for row in audit.rows},
            {".DS_Store", "unregistered-sibling"},
        )
        self.assertTrue(
            all("unregistered-path" in row.issues for row in audit.rows),
            audit.as_dict(),
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main(
                [
                    "audit",
                    "--repo",
                    os.fspath(self.repository),
                    "--temporary-root",
                    os.fspath(self.platform_temp),
                    "--assert-clean",
                    "--json",
                ]
            )
        self.assertEqual(status, 1, output.getvalue())

    @unittest.skipUnless(
        sys.platform == "darwin", "the managed child boundary is macOS-only"
    )
    def test_hard_links_publish_without_clobber_and_refuse_protected_endpoints(
        self,
    ) -> None:
        identity = resolve_repository(self.repository)
        outside = self.temp_root / "outside.txt"
        outside.write_bytes(b"outside sentinel")
        protected = [
            self.repository / "tracked.txt",
            identity.common_dir / "config",
            identity.common_dir / "index",
            outside,
        ]
        before = {path: path.read_bytes() for path in protected}
        script = """
import errno, json, os, tempfile
from pathlib import Path

root = Path.cwd()
protected = [Path(value) for value in json.loads(os.environ['LINK_TEST_PATHS'])]
protected.append(root / '.git')
git_pointer = (root / '.git').read_bytes()
with tempfile.TemporaryDirectory() as directory:
    work = Path(directory)
    assert work.is_relative_to(root)
    stage = work / 'stage'
    stage.write_bytes(b'new publication')
    published = work / 'published'
    os.link(stage, published)
    assert published.stat().st_ino == stage.stat().st_ino
    assert published.read_bytes() == b'new publication'
    other = work / 'other'
    other.write_bytes(b'competing publication')
    try:
        os.link(other, published)
    except FileExistsError:
        pass
    else:
        raise AssertionError('publication clobbered an existing pathname')
    assert published.read_bytes() == b'new publication'
    os.link(published, work / 'recovery')
    published.unlink()
    os.link(other, published)
    assert published.read_bytes() == b'competing publication'
    assert (work / 'recovery').read_bytes() == b'new publication'

    attempts = []
    for index, source in enumerate(protected):
        attempts.append((source, work / f'inward-{index}'))
        # New destination, so EEXIST cannot masquerade as sandbox containment.
        if source != root / '.git':
            attempts.append((stage, source.parent / f'escaped-{index}'))
        alias = work / f'alias-{index}'
        alias.symlink_to(source)
        attempts.append((alias, work / f'via-source-symlink-{index}'))
        if source != root / '.git':
            parent_alias = work / f'parent-alias-{index}'
            parent_alias.symlink_to(source.parent, target_is_directory=True)
            attempts.append((stage, parent_alias / f'escaped-symlink-{index}'))
    # WORKTREE_GIT's parent is writable; test that file itself separately.
    attempts.append((stage, root / '.git'))
    for source, destination in attempts:
        try:
            os.link(source, destination)
        except OSError as error:
            assert error.errno in (errno.EPERM, errno.EACCES), (source, destination, error)
        else:
            raise AssertionError(f'protected hard link allowed: {source} -> {destination}')
    assert (root / '.git').read_bytes() == git_pointer
print(json.dumps({'publication': 'PASS', 'protected_attempts': len(attempts)}))
"""
        with ScratchWorkspace(
            self.repository,
            "verifier:contained-hard-links",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            completed = workspace.run(
                (sys.executable, "-c", script),
                env={"LINK_TEST_PATHS": json.dumps([os.fspath(p) for p in protected])},
            )
            result = json.loads(completed.stdout)
            self.assertEqual(result["publication"], "PASS")
            self.assertEqual(result["protected_attempts"], 19)
        self.assertEqual({path: path.read_bytes() for path in protected}, before)
        self.assertFalse(list(self.temp_root.rglob("escaped-*")))
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "the managed child boundary is macOS-only"
    )
    def test_hard_link_capability_refusal_precedes_product_execution(self) -> None:
        workspace = ScratchWorkspace(
            self.repository,
            "verifier:unsupported-hard-links",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        denied_profile = scratch_workspace._CHILD_SANDBOX_PROFILE.replace(
            '(allow file-link (subpath (param "WRITABLE_ROOT")))', ""
        )
        with (
            mock.patch.object(
                scratch_workspace, "_CHILD_SANDBOX_PROFILE", denied_profile
            ),
            self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "environment-hard-link-capability"
            ),
        ):
            workspace.run((sys.executable, "-c", "raise AssertionError('product ran')"))
        self.assertIsNone(workspace.path)
        self.assertEqual(workspace.child_start_count, 0)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "the managed child boundary is macOS-only"
    )
    def test_public_probe_runner_measures_hard_link_publication_failure(self) -> None:
        source = (
            "import os\n"
            "def publish(source, destination):\n"
            "    os.link(source, destination)\n"
            "    return True\n"
        )
        (self.repository / "publication.py").write_text(
            source,
            encoding="utf-8",
        )
        (self.repository / "test_publication.py").write_text(
            "import pathlib, tempfile, unittest\n"
            "from publication import publish\n"
            "class PublicationTests(unittest.TestCase):\n"
            "    def test_publication(self):\n"
            "        with tempfile.TemporaryDirectory() as directory:\n"
            "            source = pathlib.Path(directory) / 'source'\n"
            "            destination = pathlib.Path(directory) / 'published'\n"
            "            source.write_bytes(b'publication')\n"
            "            self.assertTrue(publish(source, destination))\n"
            "            self.assertEqual(destination.read_bytes(), b'publication')\n",
            encoding="utf-8",
        )
        (self.repository / "publication-spec.json").write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "publication",
                            "target_path": "publication.py",
                            "payload_old": "return True",
                            "payload_new": "return False",
                            "command": f"{shlex.quote(sys.executable)} -B -m unittest test_publication -v",
                            "predicted_reddened_tests": ["test_publication"],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main(
                [
                    "run-probes",
                    "--repo",
                    os.fspath(self.repository),
                    "--ref",
                    self.base_sha,
                    "--owner",
                    "verifier:hard-link-publication",
                    "--spec",
                    "publication-spec.json",
                    "--overlay",
                    "publication.py",
                    "--overlay",
                    "test_publication.py",
                    "--max-live-owners",
                    "2",
                    "--max-managed-bytes",
                    str(1 << 30),
                    "--min-free-bytes",
                    "1",
                    "--json",
                ]
            )
        evidence = json.loads(output.getvalue())
        self.assertEqual(status, 0, evidence)
        result = evidence["results"][0]["evidence"]["results"][0]
        self.assertEqual(result["verdict"], "match", result)
        self.assertEqual(result["reddened"], ["test_publication"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual((self.repository / "publication.py").read_text(), source)

    def test_managed_swift_selectors_and_runner_handoff_cannot_be_overridden(
        self,
    ) -> None:
        with ScratchWorkspace(
            self.repository,
            "worker:swift-handoff",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            for selector in (
                "CLANG_MODULE_CACHE_PATH",
                "SWIFTPM_MODULECACHE_OVERRIDE",
                "DIRHELPER_USER_DIR_SUFFIX",
                "xcrun_verbose",
                "xcrun_nocache",
            ):
                with self.subTest(selector=selector):
                    with mock.patch.dict(os.environ, {selector: "/outside-cache"}):
                        child = workspace._child_environment(path, None, sys.executable)
                    self.assertNotIn(selector, child)
                    with self.assertRaisesRegex(ScratchWorkspaceSafetyError, selector):
                        workspace._child_environment(
                            path, {selector: "/outside-cache"}, sys.executable
                        )
            with (
                mock.patch.object(
                    scratch_workspace,
                    "_child_sandbox_executable",
                    return_value="/native",
                ),
                self.assertRaisesRegex(
                    ScratchWorkspaceSafetyError, "installed probe runner"
                ),
            ):
                workspace.run((sys.executable, "-c", "pass"), _managed_probe=True)

    def test_managed_context_closes_standalone_operations_and_guards_git_admin(
        self,
    ) -> None:
        """A standalone operation closes, and child writes stay out of shared Git admin."""
        standalone = ScratchWorkspace(
            self.repository,
            "worker:standalone",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            owned_paths=("owned.txt",),
        )
        with standalone.operation(("owned.txt",)) as path:
            (path / "owned.txt").write_text("standalone probe\n", encoding="utf-8")
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

        source_config = self._git(
            "-C", self.repository, "config", "--local", "--list", "--null"
        ).stdout
        indirect = ScratchWorkspace(
            self.repository,
            "worker:indirect-git",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        payload = (
            "import subprocess; g='g'+'it'; c='con'+'fig'; "
            "subprocess.run([g, c, '--local', 'probe.escape', 'true'], check=True)"
        )
        if sys.platform == "darwin":
            with self.assertRaises(ScratchWorkspaceError):
                indirect.run((sys.executable, "-c", payload))
            self.assertIsNotNone(indirect.path)
        else:
            with self.assertRaises(ScratchWorkspaceSafetyError):
                indirect.run((sys.executable, "-c", payload))
            self.assertIsNone(indirect.path)
        with self.assertRaises(ScratchWorkspaceSafetyError):
            indirect.run(("env", "git", "config", "--local", "core.symlinks", "true"))
        self.assertEqual(
            self._git(
                "-C", self.repository, "config", "--local", "--list", "--null"
            ).stdout,
            source_config,
        )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

        if sys.platform == "darwin":
            source_tracked = (self.repository / "tracked.txt").read_bytes()
            source_escape = ScratchWorkspace(
                self.repository,
                "worker:sandboxed-source-escape",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            )
            with self.assertRaises(ScratchWorkspaceError):
                source_escape.run(
                    (
                        sys.executable,
                        "-c",
                        "from pathlib import Path; import sys; "
                        "Path(sys.argv[1]).write_text('escaped\\n')",
                        os.fspath(self.repository / "tracked.txt"),
                    )
                )
            self.assertEqual(
                (self.repository / "tracked.txt").read_bytes(), source_tracked
            )
            source_config_path = (
                resolve_repository(self.repository).common_dir / "config"
            )
            source_config_bytes = source_config_path.read_bytes()
            hard_link_escape = ScratchWorkspace(
                self.repository,
                "worker:sandboxed-hard-link-escape",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            )
            try:
                with self.assertRaises(ScratchWorkspaceError):
                    hard_link_escape.run(
                        (
                            sys.executable,
                            "-c",
                            "import os, sys; from pathlib import Path; "
                            "os.link(sys.argv[1], 'linked-config'); "
                            "Path('linked-config').write_text('escaped\\n')",
                            os.fspath(source_config_path),
                        )
                    )
                self.assertEqual(source_config_path.read_bytes(), source_config_bytes)
            finally:
                if source_config_path.read_bytes() != source_config_bytes:
                    source_config_path.write_bytes(source_config_bytes)
            with ScratchWorkspace(
                self.repository,
                "worker:sandboxed-child",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as child:
                completed = child.run(
                    (
                        sys.executable,
                        "-c",
                        "from pathlib import Path; Path('child-only.txt').write_text('ok\\n')",
                    )
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(
                    (child.checkout_path / "child-only.txt").read_text(
                        encoding="utf-8"
                    ),
                    "ok\n",
                )

            source_refs = self._git("-C", self.repository, "show-ref", "--head").stdout
            with ScratchWorkspace(
                self.repository,
                "worker:sandboxed-git-read",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as git_read:
                completed = git_read.run(
                    ("git", "status", "--short"), env={"PATH": "/usr/bin"}
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertNotIn("xcrun_db", completed.stderr)
            self.assertEqual(source_config_path.read_bytes(), source_config_bytes)
            self.assertEqual(
                self._git("-C", self.repository, "show-ref", "--head").stdout,
                source_refs,
            )

            with ScratchWorkspace(
                self.repository,
                "worker:sandboxed-nested-git",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as nested_git:
                completed = nested_git.run(
                    (
                        sys.executable,
                        "-c",
                        "import subprocess; g='g'+'it'; "
                        "subprocess.run([g, 'init', '-q', 'nested'], check=True); "
                        "subprocess.run([g, '-C', 'nested', 'status', '--short'], check=True)",
                    ),
                    env={"PATH": "/usr/bin"},
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertNotIn("xcrun_db", completed.stderr)
                self.assertTrue((nested_git.checkout_path / "nested" / ".git").is_dir())
            self.assertEqual(source_config_path.read_bytes(), source_config_bytes)
            self.assertEqual(
                self._git("-C", self.repository, "show-ref", "--head").stdout,
                source_refs,
            )
            self.assertIn(
                '(allow file-write* (literal "/dev/null"))',
                scratch_workspace._CHILD_SANDBOX_PROFILE,
            )
            self.assertNotIn("/var", scratch_workspace._CHILD_SANDBOX_PROFILE)
            with mock.patch.dict(
                os.environ,
                {"DEVELOPER_DIR": os.fspath(self.temp_root / "attacker-toolchain")},
                clear=False,
            ):
                selected_git = scratch_workspace._child_git_executable()
            self.assertTrue(Path(selected_git).is_file())
            self.assertNotEqual(Path(selected_git).parent, Path("/usr/bin"))

            nested_script = """
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from references.scratch_workspace import CapacityLimits, ScratchWorkspace, ScratchWorkspaceSafetyError

g = "g" + "it"
config = "con" + "fig"
repository = Path.cwd() / "nested-source"
subprocess.run([g, "init", "-q", repository], check=True)
subprocess.run([g, "-C", repository, config, "user.email", "nested@example.invalid"], check=True)
subprocess.run([g, "-C", repository, config, "user.name", "Nested Workspace"], check=True)
(repository / "tracked.txt").write_text("nested base\\n", encoding="utf-8")
subprocess.run([g, "-C", repository, "add", "tracked.txt"], check=True)
subprocess.run([g, "-C", repository, "commit", "-qm", "nested base"], check=True)
base = subprocess.check_output([g, "-C", repository, "rev-parse", "HEAD"], text=True).strip()
config_path = repository / ("." + "git") / ("con" + "fig")
before = config_path.read_bytes()
inner = ScratchWorkspace(
    repository,
    "worker:nested-boundary",
    ref=base,
    capacity_limits=CapacityLimits(32, 1 << 40, 1),
    temporary_root=Path(tempfile.gettempdir()),
)
payload = (
    "import subprocess; g='g'+'it'; c='con'+'fig'; "
    "subprocess.run([g, c, '--local', 'probe.escape', 'true'], check=True)"
)
try:
    inner.run((sys.executable, "-c", payload))
except ScratchWorkspaceSafetyError as error:
    print("nested-run-refused", inner.path is None, inner.lease.process_start, str(error))
else:
    raise AssertionError("a nested generic child unexpectedly received a weaker boundary")
print("nested-config-stable", config_path.read_bytes() == before)
"""
            with ScratchWorkspace(
                self.repository,
                "worker:sandboxed-nested-helper",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as outer:
                nested = outer.run(
                    (
                        sys.executable,
                        "-c",
                        nested_script,
                        os.fspath(Path(__file__).resolve().parents[1]),
                    )
                )
                self.assertEqual(nested.returncode, 0, nested.stderr)
            self.assertIn("nested-run-refused True darwin-proc:", nested.stdout)
            self.assertIn(
                "cannot nest the native filesystem-write boundary", nested.stdout
            )
            self.assertIn("nested-config-stable True", nested.stdout)
            self.assertEqual(source_config_path.read_bytes(), source_config_bytes)
            self.assertEqual(
                self._git("-C", self.repository, "show-ref", "--head").stdout,
                source_refs,
            )

        unavailable = ScratchWorkspace(
            self.repository,
            "worker:sandbox-unavailable",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with (
            mock.patch.object(
                scratch_workspace,
                "_child_sandbox_executable",
                side_effect=ScratchWorkspaceSafetyError("sandbox unavailable"),
            ),
            self.assertRaisesRegex(ScratchWorkspaceSafetyError, "sandbox unavailable"),
        ):
            unavailable.run((sys.executable, "-c", "raise SystemExit(0)"))
        self.assertIsNone(unavailable.path)
        if sys.platform == "darwin":
            unavailable_toolchain = ScratchWorkspace(
                self.repository,
                "worker:toolchain-unavailable",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            )
            with (
                mock.patch.object(
                    scratch_workspace,
                    "_child_git_executable",
                    side_effect=ScratchWorkspaceSafetyError("toolchain unavailable"),
                ),
                self.assertRaisesRegex(
                    ScratchWorkspaceSafetyError, "toolchain unavailable"
                ),
            ):
                unavailable_toolchain.run((sys.executable, "-c", "raise SystemExit(0)"))
            self.assertIsNone(unavailable_toolchain.path)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(sys.platform == "darwin", "the managed child is macOS-only")
    def test_child_path_prepend_shadows_only_git(self) -> None:
        """The developer `bin` prepend no longer replaces the operator's own interpreter."""
        developer_git = Path(scratch_workspace._child_git_executable())
        operator_python = shutil.which("python3")
        self.assertIsNotNone(operator_python, "this host has no bare python3 to shadow")
        assert operator_python is not None
        script = (
            "import os, shutil, sys\n"
            "print('interpreter', os.path.realpath(sys.executable))\n"
            "print('resolved-git', shutil.which('g' + 'it'))\n"
            "print('path', os.environ['PATH'])\n"
        )
        with ScratchWorkspace(
            self.repository,
            "worker:child-path-shim",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            completed = workspace.run(("python3", "-c", script))
            self.assertEqual(completed.returncode, 0, completed.stderr)
            reported = dict(
                line.split(" ", 1) for line in completed.stdout.splitlines() if line
            )
            shims = (
                workspace.checkout_path / scratch_workspace._CHILD_SHIM_DIRECTORY_NAME
            )
            # The prepended directory is the whole boundary: only what it contains can be
            # resolved ahead of the operator's own entries.
            self.assertEqual(
                sorted(item.name for item in shims.iterdir()), ["git"], str(shims)
            )
            entries = reported["path"].split(os.pathsep)
            self.assertEqual(entries[0], os.fspath(shims))
            self.assertNotIn(os.fspath(developer_git.parent), entries)
            # The shadowed `git` still reaches the developer binary, never the xcrun shim,
            # while a bare `python3` reaches the operator's own interpreter.
            resolved_git = os.path.realpath(reported["resolved-git"])
            self.assertEqual(
                resolved_git, os.path.realpath(developer_git), completed.stdout
            )
            self.assertNotEqual(resolved_git, "/usr/bin/git")
            self.assertEqual(
                reported["interpreter"],
                os.path.realpath(operator_python),
                completed.stdout,
            )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_materialization_preserves_controlled_global_and_repository_config(
        self,
    ) -> None:
        """Per-command symlink setup never persists to either Git configuration scope."""
        global_config = self.temp_root / "controlled-global.gitconfig"
        global_config.write_text("[core]\n\tsymlinks = false\n", encoding="utf-8")
        identity = resolve_repository(self.repository)
        repository_config = identity.common_dir / "config"
        before_global = global_config.read_bytes()
        before_repository = repository_config.read_bytes()
        with (
            mock.patch.dict(
                os.environ,
                {"GIT_CONFIG_GLOBAL": os.fspath(global_config)},
                clear=False,
            ),
            ScratchWorkspace(
                self.repository,
                "worker:config-proof",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as workspace,
        ):
            workspace.prepare()
        self.assertEqual(global_config.read_bytes(), before_global)
        self.assertEqual(repository_config.read_bytes(), before_repository)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_host_git_disables_repository_fsmonitor_during_workspace_lifecycle(
        self,
    ) -> None:
        """A repository fsmonitor program cannot escape through host Git setup or cleanup."""
        marker = self.temp_root / "host-fsmonitor-ran"
        fsmonitor = self.temp_root / "host-fsmonitor.sh"
        fsmonitor.write_text(
            "#!/bin/sh\n"
            f"printf '%s\\n' invoked >> {shlex.quote(os.fspath(marker))}\n"
            "printf '%s\\n' token\n",
            encoding="utf-8",
        )
        fsmonitor.chmod(0o755)
        self._git(
            "-C", self.repository, "config", "core.fsmonitor", os.fspath(fsmonitor)
        )

        with ScratchWorkspace(
            self.repository,
            "worker:host-fsmonitor",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            workspace.prepare()

        self.assertFalse(
            marker.exists(),
            "repository-configured fsmonitor executed during a host Git invocation",
        )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_host_git_drops_caller_routing_and_config_environment(self) -> None:
        """A request for a B-only SHA cannot route a named A workspace to repository B."""
        peer_repository = self.temp_root / "redirect target"
        self._git("init", "-q", peer_repository)
        self._git("-C", peer_repository, "config", "user.email", "peer@example.invalid")
        self._git("-C", peer_repository, "config", "user.name", "Redirect Target Tests")
        (peer_repository / "peer-only.txt").write_text(
            "peer-only commit\n", encoding="utf-8"
        )
        self._git("-C", peer_repository, "add", "peer-only.txt")
        self._git("-C", peer_repository, "commit", "-qm", "peer only")
        peer_sha = self._git("-C", peer_repository, "rev-parse", "HEAD").stdout.strip()
        peer_worktrees_before = self._git(
            "-C", peer_repository, "worktree", "list", "--porcelain", "-z"
        ).stdout
        poisoned_environment = {
            "GIT_DIR": os.fspath(peer_repository / ".git"),
            "GIT_WORK_TREE": os.fspath(peer_repository),
            "GIT_INDEX_FILE": os.fspath(peer_repository / ".git" / "index"),
            "GIT_OBJECT_DIRECTORY": os.fspath(peer_repository / ".git" / "objects"),
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": os.fspath(
                peer_repository / ".git" / "objects"
            ),
            "GIT_CONFIG_GLOBAL": os.fspath(peer_repository / ".git" / "config"),
            "GIT_CONFIG_NOSYSTEM": "0",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.hooksPath",
            "GIT_CONFIG_VALUE_0": os.fspath(peer_repository),
        }

        with mock.patch.dict(os.environ, poisoned_environment, clear=False):
            resolved_root = scratch_workspace._run_git(
                self.repository, ["rev-parse", "--show-toplevel"]
            ).stdout
            resolved_root_from_input = scratch_workspace._run_git_input(
                self.repository, ["rev-parse", "--show-toplevel"], b""
            ).stdout
            self.assertEqual(resolved_root, f"{self.repository.resolve()}\n")
            self.assertEqual(
                resolved_root_from_input,
                os.fsencode(self.repository.resolve()) + b"\n",
            )
            with self.assertRaisesRegex(ScratchWorkspaceError, peer_sha):
                ScratchWorkspace(
                    self.repository,
                    "worker:redirected-request",
                    ref=peer_sha,
                    temporary_root=self.platform_temp,
                )

        self.assertEqual(
            self._git(
                "-C", peer_repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
            peer_worktrees_before,
        )

    def test_cleanup_keeps_shared_family_for_peer_capacity_interleaving(self) -> None:
        """One repository's close cannot remove the ancestor selected by another admission."""
        peer_repository = self.temp_root / "peer capacity repository"
        self._git("init", "-q", peer_repository)
        self._git("-C", peer_repository, "config", "user.email", "peer@example.invalid")
        self._git("-C", peer_repository, "config", "user.name", "Peer Capacity Tests")
        (peer_repository / "peer.txt").write_text("peer\n", encoding="utf-8")
        self._git("-C", peer_repository, "add", "peer.txt")
        self._git("-C", peer_repository, "commit", "-qm", "peer base")
        peer_sha = self._git("-C", peer_repository, "rev-parse", "HEAD").stdout.strip()

        owner = ScratchWorkspace(
            self.repository,
            "worker:ancestor-owner",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        family = owner.managed_root.parent
        estimate_started = threading.Event()
        continue_estimate = threading.Event()

        def paused_peer_estimate(
            identity: scratch_workspace.RepositoryIdentity,
            base_sha: str,
            allocation_root: Path,
        ) -> scratch_workspace.CheckoutEstimate:
            if allocation_root != family:
                raise AssertionError(
                    f"peer selected unexpected allocation ancestor: {allocation_root}"
                )
            estimate_started.set()
            if not continue_estimate.wait(timeout=10):
                raise AssertionError("test did not resume peer capacity estimation")
            return scratch_workspace._estimate_checkout_capacity(
                identity, base_sha, allocation_root
            )

        peer = ScratchWorkspace(
            peer_repository,
            "worker:ancestor-peer",
            ref=peer_sha,
            temporary_root=self.platform_temp,
            _capacity_estimator=paused_peer_estimate,
        )
        peer_errors: list[BaseException] = []

        def allocate_peer() -> None:
            try:
                with peer:
                    peer.prepare()
            except BaseException as error:
                peer_errors.append(error)

        thread = threading.Thread(target=allocate_peer, daemon=True)
        try:
            with owner:
                owner.prepare()
                self.assertTrue(family.is_dir())
                self.assertEqual(peer.managed_root.parent, family)
                thread.start()
                self.assertTrue(estimate_started.wait(timeout=10))
                owner.close()
        finally:
            continue_estimate.set()
            if thread.is_alive():
                thread.join(timeout=10)

        self.assertFalse(thread.is_alive(), "peer capacity admission did not finish")
        self.assertEqual(peer_errors, [])
        self.assertTrue(family.is_dir())

    def test_capacity_walk_treats_a_vanished_peer_entry_as_benign(self) -> None:
        """A live peer's file vanishing mid-walk no longer refuses an unrelated owner."""
        peer = ScratchWorkspace(
            self.repository,
            "worker:churning-peer",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with peer:
            peer_path = peer.prepare()
            victim = peer_path / "vanishes-mid-walk.txt"
            victim.write_text("about to vanish\n", encoding="utf-8")

            original_lstat = os.lstat
            vanished = False

            def flaky_lstat(target: object, *args: object, **kwargs: object) -> object:
                nonlocal vanished
                if not vanished and Path(os.fspath(target)) == victim:  # type: ignore[arg-type]
                    vanished = True
                    raise FileNotFoundError(2, "No such file or directory", victim)
                return original_lstat(target, *args, **kwargs)  # type: ignore[arg-type]

            with (
                mock.patch.object(
                    scratch_workspace.os, "lstat", side_effect=flaky_lstat
                ),
                ScratchWorkspace(
                    self.repository,
                    "worker:unrelated-owner",
                    ref=self.base_sha,
                    temporary_root=self.platform_temp,
                ) as owner,
            ):
                owner_path = owner.prepare()
                self.assertTrue(vanished, "the simulated concurrent delete never ran")
                self.assertTrue(owner_path.is_dir())
                evidence = owner.admission_evidence
                self.assertIsNotNone(evidence)
                assert evidence is not None
                self.assertTrue(evidence.admitted, evidence.as_dict())

            # A real, non-vanishing failure on the identical walk must still refuse.
            def broken_lstat(target: object, *args: object, **kwargs: object) -> object:
                if Path(os.fspath(target)) == victim:  # type: ignore[arg-type]
                    raise PermissionError(13, "Permission denied", victim)
                return original_lstat(target, *args, **kwargs)  # type: ignore[arg-type]

            with mock.patch.object(
                scratch_workspace.os, "lstat", side_effect=broken_lstat
            ):
                self.assertTrue(
                    scratch_workspace._path_metadata(victim.parent)[2],
                    "a genuine permission failure must still set failed",
                )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_every_module_subprocess_carries_an_explicit_bound(self) -> None:
        """No call in this module may wait on a child or on Git without a deadline.

        The module launches its probe child with `Popen` so the bound can reach the
        child's whole process group, and `Popen` takes no `timeout` keyword.  The
        deadline moves onto the wait, so the guard reads both shapes: a
        `subprocess.run` still needs its own `timeout=`, and a `subprocess.Popen`
        needs a `communicate(timeout=…)` on the very object it was assigned to,
        inside the function that launched it.
        """
        source = Path(scratch_workspace.__file__).resolve().read_text(encoding="utf-8")
        tree = ast.parse(source)
        unbounded = sorted(
            node.lineno
            for node in _module_subprocess_calls(tree, "run")
            if not any(keyword.arg == "timeout" for keyword in node.keywords)
        )
        self.assertEqual(
            unbounded, [], f"unbounded subprocess.run calls at {unbounded}"
        )
        # A floor, not a count: the widened half must keep having a subject, or a
        # module that stopped launching its child through `Popen` — and so lost the
        # group the bound is aimed at — would pass this guard vacuously.
        self.assertTrue(
            _module_subprocess_calls(tree, "Popen"),
            "the module no longer launches its child through subprocess.Popen, "
            "so the widened half of this guard has no subject",
        )
        unbounded_popens = _unbounded_popen_lines(tree)
        self.assertEqual(
            unbounded_popens,
            [],
            f"unbounded subprocess.Popen calls at {unbounded_popens}",
        )
        # The bound is chosen by what the command materializes, not by its call site.
        self.assertEqual(
            scratch_workspace._git_timeout_seconds(["rev-parse", "--show-toplevel"]),
            scratch_workspace.GIT_PLUMBING_TIMEOUT_SECONDS,
        )
        self.assertEqual(
            scratch_workspace._git_timeout_seconds(
                ["worktree", "list", "--porcelain", "-z"]
            ),
            scratch_workspace.GIT_PLUMBING_TIMEOUT_SECONDS,
        )
        for materializing in (
            ["-c", "core.hooksPath=/dev/null", "clean", "-ffdx"],
            ["-c", "core.symlinks=true", "reset", "--hard", self.base_sha],
            ["worktree", "add", "--detach", "/somewhere", self.base_sha],
            ["worktree", "remove", "--force", "/somewhere"],
        ):
            with self.subTest(command=materializing):
                self.assertEqual(
                    scratch_workspace._git_timeout_seconds(materializing),
                    scratch_workspace.GIT_CHECKOUT_TIMEOUT_SECONDS,
                )

    @staticmethod
    def _wait_for_the_group_to_die(group: int, bound: float = 5.0) -> bool:
        """Whether a process group stops answering signal 0 within `bound`.

        Signal 0 is the existence probe, and a zombie still answers it, so this
        polls instead of asserting once: `run()` reaps the group leader itself and
        a grandchild reparented to init is reaped a moment later.  What it must
        never report is a group still answering after `bound` — that is a kill
        that never landed.
        """
        deadline = time.monotonic() + bound
        while time.monotonic() < deadline:
            try:
                os.killpg(group, 0)
            except OSError:
                return True
            time.sleep(0.02)
        return False

    # Started without a session of its own, so the grandchild shares the child's
    # process group and only a group-wide signal reaches it.  The two markers are
    # separate on purpose: the reader waits for the second and then reads the
    # first, so it can never observe a half-written pid.
    _GRANDCHILD_PROBE_CHILD = (
        "import os, subprocess, sys, time\n"
        "from pathlib import Path\n"
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
        "Path('grandchild-pid').write_text(\n"
        "    f'{child.pid} {os.getpgid(0)}', encoding='utf-8'\n"
        ")\n"
        "Path('grandchild-ready').write_text('ready', encoding='utf-8')\n"
        "time.sleep(120)\n"
    )

    _SIGTERM_DEAF_PROBE_CHILD = (
        "import signal, time\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        "time.sleep(120)\n"
    )

    @unittest.skipUnless(sys.platform == "darwin", "the managed child is macOS-only")
    def test_a_grandchild_cannot_outlive_the_probe_child_bound(self) -> None:
        """The bound reaches the group the child started, not only its direct pid.

        `prepare()` runs before the clock the test polls against, because a window
        smaller than materializing a checkout plus starting an interpreter produces
        a green-looking run in which no grandchild was ever created.  So the
        grandchild is asserted alive while the bound is still running, and its whole
        process group asserted gone afterwards — the second assertion means nothing
        without the first.
        """
        # 12 s, not 4: under the concurrent runner with a delegated thread on the host the
        # child took longer than 4 s to allocate and reach its grandchild (F-16).
        bound = 12.0
        signals: list[int] = []
        original_killpg = os.killpg

        def record(group: int, number: int) -> None:
            signals.append(number)
            original_killpg(group, number)

        group: int | None = None
        try:
            with ScratchWorkspace(
                self.repository,
                "worker:grandchild-bound",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as workspace:
                checkout = workspace.prepare()
                failures: list[BaseException] = []

                def bounded_child() -> None:
                    try:
                        workspace.run(
                            (sys.executable, "-c", self._GRANDCHILD_PROBE_CHILD),
                            timeout=bound,
                        )
                    except BaseException as error:
                        failures.append(error)

                worker = threading.Thread(target=bounded_child)
                grandchild: int | None = None
                with mock.patch.object(os, "killpg", record):
                    worker.start()
                    try:
                        ready = checkout / "grandchild-ready"
                        deadline = time.monotonic() + bound
                        while time.monotonic() < deadline and not ready.exists():
                            time.sleep(0.02)
                        if ready.exists():
                            grandchild, group = (
                                int(part)
                                for part in (checkout / "grandchild-pid")
                                .read_text(encoding="utf-8")
                                .split()
                            )
                    finally:
                        worker.join(timeout=bound + 60)
                self.assertFalse(worker.is_alive(), "the bounded child never returned")
                self.assertIsNotNone(
                    grandchild,
                    "the child never reached its grandchild before the bound",
                )
                self.assertEqual(len(failures), 1, failures)
                refusal = failures[0]
                self.assertIsInstance(refusal, ScratchWorkspaceError)
                self.assertIn(f"exceeded its {bound:g}s bound", str(refusal))
                self.assertIsInstance(refusal.__cause__, subprocess.TimeoutExpired)
                # `SIGTERM` was enough for this group: the escalation below it exists
                # for a child that ignores the signal, which this one does not.
                self.assertEqual(signals, [signal.SIGTERM])
                assert group is not None
                self.assertTrue(
                    self._wait_for_the_group_to_die(group),
                    "the child's process group outlived the bound it was killed by",
                )
        finally:
            if group is not None:
                with contextlib.suppress(OSError):
                    os.killpg(group, signal.SIGKILL)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(sys.platform == "darwin", "the managed child is macOS-only")
    def test_a_child_deaf_to_sigterm_is_escalated_to_sigkill(self) -> None:
        """The grace is bounded, so ignoring `SIGTERM` cannot outlast the bound.

        The escalation is its own proof: the loop only reaches `SIGKILL` when the
        bounded reap after `SIGTERM` expired, which only happens when the child was
        still alive.  A child that had died politely would leave `SIGTERM` alone in
        the recorded sequence.
        """
        bound = 4.0
        signals: list[int] = []
        original_killpg = os.killpg

        def record(group: int, number: int) -> None:
            signals.append(number)
            original_killpg(group, number)

        with ScratchWorkspace(
            self.repository,
            "worker:sigterm-deaf-bound",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            workspace.prepare()
            with (
                mock.patch.object(
                    scratch_workspace, "CHILD_TERMINATION_GRACE_SECONDS", 0.3
                ),
                mock.patch.object(os, "killpg", record),
                self.assertRaises(ScratchWorkspaceError) as raised,
            ):
                workspace.run(
                    (sys.executable, "-c", self._SIGTERM_DEAF_PROBE_CHILD),
                    timeout=bound,
                )
            self.assertIn(f"exceeded its {bound:g}s bound", str(raised.exception))
            self.assertEqual(signals, [signal.SIGTERM, signal.SIGKILL])
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(sys.platform == "darwin", "the managed child is macOS-only")
    def test_a_teardown_failure_on_the_bound_path_is_never_reported_as_clean(
        self,
    ) -> None:
        """A swallowed `close()` failure is a stranded lease behind a clean report.

        `close()` latches `_closed` before the registry transaction, so once it
        fails no later call will retry the release — and the handler used to eat
        exactly that failure inside `contextlib.suppress(Exception)`, leaving the
        operator an error saying the bound had been cleanly enforced.  The order is
        asserted with it: the group is killed before the checkout is torn down, not
        after.
        """
        order: list[str] = []

        class _WedgedChild:
            """A child that never answers, without spending a real bound on it."""

            pid = -1
            returncode = None
            stdout = None
            stderr = None

            def communicate(self, timeout: float | None = None) -> tuple[str, str]:
                raise subprocess.TimeoutExpired(cmd=["stub"], timeout=timeout or 0.0)

        def refuse(*_args: object, **_kwargs: object) -> None:
            order.append("close")
            raise ScratchWorkspaceError("registry release refused")

        real_popen = subprocess.Popen

        def launch(*args: object, **kwargs: object) -> object:
            # `subprocess.run` builds a `Popen` of its own, so only the managed child
            # is stubbed here: it is the one launch that asks for its own session,
            # and the sandbox capability probe must still reach the real thing.
            if kwargs.get("start_new_session"):
                return _WedgedChild()
            return real_popen(*args, **kwargs)  # type: ignore[arg-type]

        with ScratchWorkspace(
            self.repository,
            "worker:bound-teardown-failure",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            workspace.prepare()
            with (
                mock.patch.object(scratch_workspace.subprocess, "Popen", launch),
                mock.patch.object(
                    _ScratchWorkspace,
                    "_kill_child_group",
                    side_effect=lambda _process, **_kwargs: order.append("kill"),
                ),
                mock.patch.object(scratch_workspace, "_remove_registered_path", refuse),
                self.assertRaises(ScratchWorkspaceError) as raised,
            ):
                workspace.run((sys.executable, "-c", "pass"), timeout=0.5)
            self.assertEqual(order, ["kill", "close"])
            message = str(raised.exception)
            self.assertIn("exceeded its 0.5s bound", message)
            self.assertIn("its managed checkout was not released", message)
            self.assertIn("registry release refused", message)
            self.assertIsInstance(raised.exception.__cause__, subprocess.TimeoutExpired)
            # The lease really is stranded, which is what the message now says: the
            # latch is set and the registration is still live.
            self.assertTrue(workspace._closed)
            stranded = audit_workspace(
                self.repository, temporary_root=self.platform_temp
            )
            self.assertEqual(stranded.managed_registered_count, 1)
            # Un-latch and release for real, so this case leaves nothing behind.
            workspace._closed = False
            workspace.close()
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_the_group_kill_gives_up_when_the_group_is_gone_or_the_drain_wedges(
        self,
    ) -> None:
        """Both fallbacks inside the group kill are bounded, not best-effort waits.

        In production they sit behind a real expired bound, so they are driven
        directly here: a group that died before the signal landed must not escalate
        against a pid that is no longer a group, and a drain that never reaches EOF
        — the measured shape, a grandchild still holding the capture pipes open —
        must close this end instead of outliving the bound it is enforcing.
        """
        closed: list[str] = []

        class _Stream:
            def __init__(self, name: str) -> None:
                self.name = name

            def close(self) -> None:
                closed.append(self.name)

        class _WedgedDrain:
            """A reaped child whose pipes some survivor is still holding open."""

            pid = 4242
            stdout = _Stream("stdout")
            stderr = _Stream("stderr")

            def wait(self, timeout: float | None = None) -> int:
                return 0

            def communicate(self, timeout: float | None = None) -> tuple[str, str]:
                raise subprocess.TimeoutExpired(cmd=["stub"], timeout=timeout or 0.0)

        def no_such_group(*_args: object) -> int:
            raise ProcessLookupError(3, "No such process")

        with (
            mock.patch.object(os, "getpgid", no_such_group),
            mock.patch.object(os, "killpg", no_such_group),
        ):
            _ScratchWorkspace._kill_child_group(_WedgedDrain())
        self.assertEqual(closed, ["stdout", "stderr"])

    @unittest.skipUnless(sys.platform == "darwin", "the managed child is macOS-only")
    def test_a_child_that_cannot_start_or_is_interrupted_still_releases_its_checkout(
        self,
    ) -> None:
        """The two non-bound failure paths keep the obligations the bound path has.

        Neither a child that never launched nor one interrupted mid-wait may leave
        the checkout registered, and the interrupted one has its group killed before
        the teardown — the exception the caller sees is its own, never a report that
        the checkout was released cleanly when it was not.
        """
        real_popen = subprocess.Popen
        killed: list[str] = []

        class _InterruptedChild:
            pid = -1
            returncode = None
            stdout = None
            stderr = None

            def communicate(self, timeout: float | None = None) -> tuple[str, str]:
                raise KeyboardInterrupt

        # Only the managed child asks for its own session; `subprocess.run` builds a
        # `Popen` of its own that must keep reaching the real thing.
        def refuse_to_launch(*args: object, **kwargs: object) -> object:
            if kwargs.get("start_new_session"):
                raise OSError(12, "Cannot allocate memory")
            return real_popen(*args, **kwargs)  # type: ignore[arg-type]

        def interrupt_the_wait(*args: object, **kwargs: object) -> object:
            if kwargs.get("start_new_session"):
                return _InterruptedChild()
            return real_popen(*args, **kwargs)  # type: ignore[arg-type]

        for owner, launcher, expected in (
            ("worker:child-launch-refused", refuse_to_launch, OSError),
            ("worker:child-interrupted", interrupt_the_wait, KeyboardInterrupt),
        ):
            with self.subTest(owner=owner):
                with ScratchWorkspace(
                    self.repository,
                    owner,
                    ref=self.base_sha,
                    temporary_root=self.platform_temp,
                ) as workspace:
                    workspace.prepare()
                    with (
                        mock.patch.object(
                            scratch_workspace.subprocess, "Popen", launcher
                        ),
                        mock.patch.object(
                            _ScratchWorkspace,
                            "_kill_child_group",
                            side_effect=lambda _process, **_kwargs: killed.append(
                                "kill"
                            ),
                        ),
                        self.assertRaises(expected),
                    ):
                        workspace.run((sys.executable, "-c", "pass"))
                    self.assertTrue(workspace._closed)
                self.assertTrue(
                    audit_workspace(
                        self.repository, temporary_root=self.platform_temp
                    ).is_ok(assert_clean=True)
                )
        # A child that never started has no group to kill; the interrupted one does.
        self.assertEqual(killed, ["kill"])

    def test_a_stuck_git_and_a_held_registry_lock_both_refuse_by_name(self) -> None:
        """One wedged peer must not hang every other owner of the repository forever."""
        identity = resolve_repository(self.repository)

        def hang(*_args: object, **kwargs: object) -> object:
            raise subprocess.TimeoutExpired(
                cmd=["git"], timeout=float(kwargs.get("timeout") or 0.0)
            )

        with (
            mock.patch.object(scratch_workspace.subprocess, "run", side_effect=hang),
            self.assertRaisesRegex(ScratchWorkspaceError, "exceeded its 60s bound"),
        ):
            scratch_workspace._run_git(self.repository, ["rev-parse", "HEAD"])

        released = threading.Event()
        acquired = threading.Event()
        failures: list[BaseException] = []

        def hold_the_lock() -> None:
            try:
                with scratch_workspace._registry_transaction(identity):
                    acquired.set()
                    released.wait(30)
            except BaseException as error:  # pragma: no cover - reported by the test
                failures.append(error)
                acquired.set()

        holder = threading.Thread(target=hold_the_lock)
        holder.start()
        try:
            self.assertTrue(acquired.wait(30), "the peer never took the registry lock")
            # A different thread's `flock` is a different descriptor, but the process-local
            # reentrancy guard is not: take the deadline on a real second process instead.
            waiter = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import sys\n"
                    "sys.path.insert(0, sys.argv[1])\n"
                    "from references import scratch_workspace\n"
                    "scratch_workspace.REGISTRY_LOCK_TIMEOUT_SECONDS = 0.5\n"
                    "identity = scratch_workspace.resolve_repository(sys.argv[2])\n"
                    "try:\n"
                    "    with scratch_workspace._registry_transaction(identity):\n"
                    "        print('unexpectedly acquired')\n"
                    "except scratch_workspace.ScratchWorkspaceSafetyError as error:\n"
                    "    print('refused', error)\n",
                    os.fspath(Path(__file__).resolve().parents[1]),
                    os.fspath(self.repository),
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
        finally:
            released.set()
            holder.join(30)
        self.assertEqual(failures, [])
        self.assertEqual(waiter.returncode, 0, waiter.stderr)
        self.assertIn("refused", waiter.stdout)
        self.assertIn("still held after 0.5s", waiter.stdout)
        self.assertNotIn("unexpectedly acquired", waiter.stdout)

    def test_run_probes_timeout_reaches_the_child(self) -> None:
        """`run-probes --timeout` is the CLI lever for the child's own wall-clock bound."""
        self.assertEqual(
            scratch_workspace._positive_number("2.5"),
            2.5,
        )
        for rejected in ("0", "-1", "nope", "inf"):
            with (
                self.subTest(value=rejected),
                self.assertRaises(scratch_workspace.argparse.ArgumentTypeError),
            ):
                scratch_workspace._positive_number(rejected)

        seen: list[float | None] = []

        def record(
            _self: _ScratchWorkspace, *_args: object, **kwargs: object
        ) -> subprocess.CompletedProcess[str]:
            seen.append(kwargs.get("timeout"))  # type: ignore[arg-type]
            raise ScratchWorkspaceError("probe child stopped before execution")

        # `run-probes` is a probe-spec boundary, so keep this plumbing control
        # schema-valid: pre-allocation selection now deliberately reads every
        # supplied spec before the mocked child boundary is reached.
        (self.repository / "timeout-spec.json").write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "timeout-plumbing",
                            "target_path": "owned.txt",
                            "payload_old": "committed owner bytes\n",
                            "payload_new": "changed owner bytes\n",
                            "command": "python3 -m unittest",
                            "predicted_reddened_tests": [],
                            "green_control": "the timeout reaches the child",
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        with mock.patch.object(_ScratchWorkspace, "run", record):
            status, payload = scratch_workspace._run_probes(
                repository=self.repository,
                ref=self.base_sha,
                owner="worker:timeout-plumbing",
                specs=("timeout-spec.json",),
                overlays=(),
                limits=_TEST_CAPACITY,
                child_timeout=3.5,
                temporary_root=self.platform_temp,
            )
        self.assertEqual(status, 1)
        self.assertEqual(seen, [3.5])
        self.assertEqual(payload["child_timeout_seconds"], 3.5)

    def _run_probe_batch_with_xcrun(
        self,
        commands: tuple[str, ...],
        xcrun: Callable[..., subprocess.CompletedProcess[str]],
    ) -> tuple[list[object], int, dict[str, Any]]:
        specs = {
            f"spec-{index}.json": json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": f"probe-{index}",
                            "target_path": "owned.txt",
                            "payload_old": "committed owner bytes\n",
                            "payload_new": "changed owner bytes\n",
                            "command": command,
                            "predicted_reddened_tests": [],
                            "green_control": "check batch setup",
                        }
                    ]
                }
            ).encode()
            for index, command in enumerate(commands)
        }
        events: list[object] = []
        query_homes: set[str] = set()
        child_homes: set[str] = set()
        run = subprocess.run

        def capture(
            argv: Sequence[str], **kwargs: Any
        ) -> subprocess.CompletedProcess[str]:
            if argv[0] == "/usr/bin/xcrun":
                events.append((tuple(argv[1:]), kwargs["env"].get("SDKROOT")))
                query_homes.add(kwargs["env"]["HOME"])
                self.assertEqual(30, kwargs["timeout"])
                self.assertTrue(
                    {"DEVELOPER_DIR", "TOOLCHAINS", "xcrun_nocache"}.isdisjoint(
                        kwargs["env"]
                    )
                )
                return xcrun(argv, **kwargs)
            return run(argv, **kwargs)

        def child(
            workspace: _ScratchWorkspace, argv: Sequence[str], **kwargs: Any
        ) -> subprocess.CompletedProcess[str]:
            path = workspace.prepare(kwargs["overlay"])
            child_homes.add(
                workspace._child_environment(path, None, sys.executable)["HOME"]
            )
            events.append(argv[argv.index("--spec") + 1])
            return subprocess.CompletedProcess(argv, 0, "probe result", "")

        with (
            mock.patch.dict(
                os.environ,
                dict.fromkeys(
                    ("DEVELOPER_DIR", "TOOLCHAINS", "SDKROOT", "xcrun_nocache"),
                    "inherited",
                ),
            ),
            mock.patch.object(subprocess, "run", side_effect=capture),
            mock.patch.object(
                _ScratchWorkspace, "run", autospec=True, side_effect=child
            ),
            mock.patch.object(
                scratch_workspace,
                "_validated_probe_evidence",
                return_value={
                    "counters": {"command_actions": 2, "restorations_verified": 1}
                },
            ),
        ):
            status, payload = scratch_workspace._run_probes(
                repository=self.repository,
                ref=self.base_sha,
                owner="worker:xcrun",
                specs=tuple(specs),
                overlays=(),
                limits=_TEST_CAPACITY,
                temporary_root=self.platform_temp,
                generated_specs=specs,
            )
        if query_homes:
            self.assertEqual(child_homes, query_homes)
        return events, status, payload

    def test_swift_batches_warm_both_sdk_spellings_once_before_any_child(self) -> None:
        sdk = self.temp_root / "MacOSX27.3.sdk"
        alias = sdk.with_name("MacOSX.sdk")
        alias.mkdir()
        (alias / "SDKSettings.json").write_text('{"Version": "27.3"}', encoding="utf-8")
        sdk.symlink_to(alias, target_is_directory=True)
        queries = (
            ("--show-sdk-platform-path",),
            *(
                ("--find", tool)
                for tool in ("swift", "vtool", "xctest", "metal", "git", "clang")
            ),
        )
        for commands, paths in (
            (("xcrun swift test", "xcrun xcodebuild test"), (sdk, alias)),
            (
                ("python3 -m unittest && ./swift test", "python3 -m unittest"),
                (alias, sdk),
            ),
            (("python3 -m unittest swift", "python3 -m unittest"), ()),
        ):
            with self.subTest(commands=commands):
                response = subprocess.CompletedProcess(
                    ["/usr/bin/xcrun"], 0, f"{(paths or (sdk,))[0]}\n", ""
                )
                expected_queries = (
                    [
                        (("--sdk", "macosx", "--show-sdk-path"), None),
                        (("--find", "xcodebuild"), None),
                        *((query, str(path)) for path in paths for query in queries),
                    ]
                    if paths
                    else []
                )
                events, status, payload = self._run_probe_batch_with_xcrun(
                    commands, mock.Mock(return_value=response)
                )
                self.assertEqual(status, 0, payload["error"])
                self.assertEqual(
                    events, [*expected_queries, "spec-0.json", "spec-1.json"]
                )

    def test_failed_or_timed_out_xcrun_leaves_probe_results_unchanged(self) -> None:
        sdk = self.temp_root / "MacOSX27.3.sdk"
        failed = subprocess.CompletedProcess(["/usr/bin/xcrun"], 1, "", "xcrun error")
        found = subprocess.CompletedProcess(["/usr/bin/xcrun"], 0, f"{sdk}\n", "")
        for responses, query_count in (
            ([failed], 1),
            ([FileNotFoundError()], 1),
            ([OSError()], 1),
            ([subprocess.TimeoutExpired("xcrun", 5)], 1),
            (
                [found, failed, subprocess.TimeoutExpired("xcrun", 5), *([found] * 12)],
                3,
            ),
        ):
            with self.subTest(responses=responses):
                events, status, payload = self._run_probe_batch_with_xcrun(
                    ("swift test",), mock.Mock(side_effect=responses)
                )
                self.assertEqual(status, 0, payload["error"])
                self.assertEqual(
                    events[0], (("--sdk", "macosx", "--show-sdk-path"), None)
                )
                self.assertEqual(len(events), query_count + 1)
                self.assertEqual(events[-1], "spec-0.json")
                self.assertIsNone(payload["error"])
                (result,) = payload["results"]
                self.assertEqual(
                    (
                        result["returncode"],
                        result["stdout"],
                        result["stderr"],
                        result["evidence_error"],
                    ),
                    (0, "probe result", "", None),
                )

    def test_a_spec_also_derived_from_the_diff_is_declared_exactly_once(self) -> None:
        """The spec exclusion, not the exactly-once rule, decides a doubly-named path."""
        (self.repository / "dual-spec.json").write_text(
            json.dumps({"probes": []}), encoding="utf-8"
        )
        status, payload = scratch_workspace._run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:dual-declared",
            specs=("dual-spec.json",),
            overlays=(),
            limits=_TEST_CAPACITY,
            overlay_from_diff=self.base_sha,
            temporary_root=self.platform_temp,
        )
        self.assertEqual(status, 1)
        self.assertIn("dual-spec.json: no probes specified", payload["error"])
        self.assertNotIn("declared exactly once", payload["error"])

        # The control the exclusion exists for: declared explicitly, the same path
        # is the duplicate the exactly-once rule refuses.
        status, payload = scratch_workspace._run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:dual-declared-explicit",
            specs=("dual-spec.json",),
            overlays=("dual-spec.json",),
            limits=_TEST_CAPACITY,
            temporary_root=self.platform_temp,
        )
        self.assertEqual(status, 1)
        self.assertIn(
            "spec and overlay paths must be declared exactly once", payload["error"]
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "the managed child boundary is macOS-only"
    )
    def test_reclaiming_the_last_lease_removes_the_now_empty_repository_root(
        self,
    ) -> None:
        """Both removal routes leave the shared family without this repository's root."""
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)

        present_owner = "worker:sole-stale-present"
        crashed = self._crash_owner(present_owner)
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        present_path = root / scratch_workspace._owner_path_name(present_owner)
        self.assertTrue(present_path.is_dir())
        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(report.reclaimed, (present_path,), report)
        self.assertIsNone(
            scratch_workspace._lstat(root),
            "the emptied repository root remained after removing its last checkout",
        )

        missing_owner = "worker:sole-stale-missing"
        crashed = self._crash_owner(missing_owner)
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        missing_path = root / scratch_workspace._owner_path_name(missing_owner)
        self.assertTrue(missing_path.is_dir())
        shutil.rmtree(missing_path)
        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(report.reclaimed, (missing_path,), report)
        self.assertIsNone(
            scratch_workspace._lstat(root),
            "the emptied repository root remained after a missing-path reclaim",
        )

    def test_capacity_admission_charges_only_the_owners_own_checkout(self) -> None:
        """A peer's mid-allocation write no longer mischarges or removes this owner's checkout."""
        peer = ScratchWorkspace(
            self.repository,
            "worker:capacity-peer",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with peer:
            peer_path = peer.prepare()
            noisy_bytes = b"x" * (4 * (1 << 20))

            def noisy_estimator(
                identity: scratch_workspace.RepositoryIdentity,
                base_sha: str,
                allocation_root: Path,
            ) -> scratch_workspace.CheckoutEstimate:
                (peer_path / "peer-mid-allocation-write.bin").write_bytes(noisy_bytes)
                return scratch_workspace._estimate_checkout_capacity(
                    identity, base_sha, allocation_root
                )

            with ScratchWorkspace(
                self.repository,
                "worker:capacity-owner",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
                _capacity_estimator=noisy_estimator,
            ) as owner:
                owner_path = owner.prepare()
                self.assertTrue(owner_path.is_dir())
                evidence = owner.admission_evidence
                self.assertIsNotNone(evidence)
                assert evidence is not None
                self.assertTrue(evidence.admitted, evidence.as_dict())
                self.assertIsNone(evidence.refusal_reason)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def _fixture_repository(self, name: str) -> tuple[Path, str]:
        """One independent disposable repository for an estimator-shape case."""
        repository = self.temp_root / name
        self._git("init", "-q", repository)
        self._git("-C", repository, "config", "user.email", "tests@example.invalid")
        self._git("-C", repository, "config", "user.name", "Scratch Workspace Tests")
        (repository / "tracked.txt").write_bytes(b"line\n" * 1_000)
        self._git("-C", repository, "add", ".")
        self._git("-C", repository, "commit", "-qm", "base")
        return repository, self._git(
            "-C", repository, "rev-parse", "HEAD"
        ).stdout.strip()

    def test_virtual_preflight_materializes_installed_runner_node_test_paths(
        self,
    ) -> None:
        """The immutable inventory carries Node tests without widening to all JS."""
        repository, _base = self._fixture_repository("virtual-node-tests")
        sources = {
            "suite/real.test.cjs": "test('declared Node title', () => {});\n",
            "node_modules/vendor.test.cjs": "test('vendored title', () => {});\n",
            ".hidden/hidden.test.cjs": "test('hidden title', () => {});\n",
            "plain.js": "test('not collected by default', () => {});\n",
            "tests/test_python.py": "def test_python():\n    pass\n",
        }
        for relative, content in sources.items():
            path = repository / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        self._git("-C", repository, "add", ".")
        self._git("-C", repository, "commit", "-qm", "test inventories")
        base = self._git("-C", repository, "rev-parse", "HEAD").stdout.strip()
        identity = resolve_repository(repository)
        entries, directories = scratch_workspace._pinned_tree_entries(identity, base)
        runner = scratch_workspace._resolved_probe_runner()
        (
            _requirements,
            _validator,
            _selector,
            node_test_path,
            _baseline_rule,
            python_test_path,
            _uses_swift,
        ) = scratch_workspace._probe_spec_tools(runner)

        self.assertTrue(node_test_path(Path("suite/real.test.cjs")))
        self.assertFalse(node_test_path(Path("plain.js")))
        without_node_tests = scratch_workspace._virtual_probe_files(
            identity,
            entries,
            directories,
            (),
            (Path("tracked.txt"),),
            lambda _path: False,
            python_test_path,
        )
        self.assertNotIn(
            "declared Node title", probe_runner._virtual_inventory(without_node_tests)
        )
        files = scratch_workspace._virtual_probe_files(
            identity,
            entries,
            directories,
            (),
            (Path("tracked.txt"),),
            node_test_path,
            python_test_path,
        )

        self.assertEqual(
            set(files),
            {"tracked.txt", "tests/test_python.py", "suite/real.test.cjs"},
        )
        self.assertEqual(
            probe_runner._virtual_inventory(files),
            {"test_python", "declared Node title"},
        )

    def test_virtual_preflight_materializes_python_tests_outside_tests(self) -> None:
        repository, _base = self._fixture_repository("virtual-python-tests")
        sources = {
            "trial/part/test_mod.py": "def test_x():\n    pass\n",
            "trial/part/helpers.py": "def test_helper():\n    pass\n",
            "tests/helpers.py": "def test_helpers_in_tests():\n    pass\n",
            "node_modules/vendor/test_vendor.py": "def test_vendor():\n    pass\n",
            ".hidden/test_hidden.py": "def test_hidden():\n    pass\n",
        }
        for relative, content in sources.items():
            path = repository / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        self._git("-C", repository, "add", ".")
        self._git("-C", repository, "commit", "-qm", "Python test inventories")
        base = self._git("-C", repository, "rev-parse", "HEAD").stdout.strip()
        identity = resolve_repository(repository)
        entries, directories = scratch_workspace._pinned_tree_entries(identity, base)
        runner = scratch_workspace._resolved_probe_runner()
        (
            _requirements,
            _validator,
            _selector,
            node_test_path,
            _baseline_rule,
            python_test_path,
            _uses_swift,
        ) = scratch_workspace._probe_spec_tools(runner)

        self.assertTrue(python_test_path(Path("trial/part/test_mod.py")))
        self.assertTrue(python_test_path(Path("tests/helpers.py")))
        self.assertFalse(python_test_path(Path("trial/part/helpers.py")))
        self.assertFalse(python_test_path(Path("node_modules/vendor/test_vendor.py")))
        self.assertFalse(python_test_path(Path(".hidden/test_hidden.py")))
        files = scratch_workspace._virtual_probe_files(
            identity,
            entries,
            directories,
            (),
            (Path("tracked.txt"),),
            node_test_path,
            python_test_path,
        )

        self.assertEqual(
            set(files),
            {"tracked.txt", "trial/part/test_mod.py", "tests/helpers.py"},
        )
        self.assertEqual(
            probe_runner._virtual_inventory(files),
            {"test_x", "test_helpers_in_tests"},
        )

    def test_estimator_bounds_the_ordinary_production_repository_shapes(self) -> None:
        """`* text=auto` and a submodule allocate instead of refusing before allocation."""
        (self.repository / ".gitattributes").write_text(
            "* text=auto\n", encoding="utf-8"
        )
        (self.repository / "crlf-candidate.txt").write_bytes(b"line\n" * 5_000)
        self._git(
            "-C",
            self.repository,
            "update-index",
            "--add",
            "--cacheinfo",
            f"160000,{self.base_sha},vendor/submodule",
        )
        self._git("-C", self.repository, "add", ".gitattributes", "crlf-candidate.txt")
        self._git("-C", self.repository, "commit", "-qm", "text=auto plus a submodule")
        base = self._git("-C", self.repository, "rev-parse", "HEAD").stdout.strip()

        with ScratchWorkspace(
            self.repository,
            "worker:production-shapes",
            ref=base,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            self.assertTrue(evidence.admitted, evidence.as_dict())
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertIn("CRLF worst case", estimate.method)
            self.assertIn("1 submodule entries", estimate.method)
            self.assertTrue((path / "vendor" / "submodule").is_dir())
            # The bound is only useful if it is never smaller than what landed on disk.
            _logical, allocated, failed = scratch_workspace._path_metadata(path)
            self.assertFalse(failed)
            self.assertIsNotNone(allocated)
            assert allocated is not None
            self.assertGreaterEqual(estimate.allocated_bytes, allocated)
            if sys.platform == "darwin":
                completed = workspace.run(
                    (sys.executable, "-c", "print('probed')"),
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertIn("probed", completed.stdout)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_estimator_still_refuses_only_the_unboundable_transforms(self) -> None:
        """A size a Git query cannot bound is named, never silently estimated wrong."""
        cases = (
            (
                "inexpressible-filter-name",
                lambda repository: (repository / ".gitattributes").write_text(
                    "tracked.txt filter=drive=r\n", encoding="utf-8"
                ),
                None,
                "cannot be neutralized per command",
            ),
            (
                "undecodable-filter-name",
                lambda repository: (repository / ".gitattributes").write_bytes(
                    b"tracked.txt filter=dr\xffiver\n"
                ),
                None,
                "declared checkout filter name is not decodable text",
            ),
            (
                "ambiguous-line-ending-config",
                None,
                ("core.autocrlf", ""),
                "checkout configuration core.autocrlf was ambiguous",
            ),
        )
        for name, write_attributes, config, expected in cases:
            with self.subTest(case=name):
                repository, base = self._fixture_repository(f"estimator-{name}")
                if write_attributes is not None:
                    write_attributes(repository)
                    self._git("-C", repository, "add", ".gitattributes")
                    self._git("-C", repository, "commit", "-qm", name)
                    base = self._git(
                        "-C", repository, "rev-parse", "HEAD"
                    ).stdout.strip()
                if config is not None:
                    self._git("-C", repository, "config", *config)
                with self.assertRaisesRegex(ScratchWorkspaceSafetyError, expected):
                    scratch_workspace._estimate_checkout_capacity(
                        resolve_repository(repository), base, self.platform_temp
                    )

        # A disabled sparse checkout is ordinary configuration and must not refuse.
        repository, base = self._fixture_repository("estimator-sparse-disabled")
        self._git("-C", repository, "config", "core.sparseCheckout", "false")
        self._git("-C", repository, "config", "core.autocrlf", "true")
        estimate = scratch_workspace._estimate_checkout_capacity(
            resolve_repository(repository), base, self.platform_temp
        )
        self.assertIn("repository line-ending config expands=True", estimate.method)
        self.assertIn(
            "CRLF worst case (every LF doubled) applied to 1 paths", estimate.method
        )
        self.assertIn("sparse checkout enabled=False", estimate.method)
        self.assertEqual(estimate.neutralized_filters, ())

    @staticmethod
    def _delegating_run_git(
        adds: list[tuple[str, ...]],
        listing: Callable[[bytes], bytes] | None = None,
    ) -> Callable[..., object]:
        """Delegate every Git call and rewrite only the estimator's own tree listing.

        Synthesising Git's *output* is what a malformed-listing case needs; synthesising
        the caller is not, so the estimator still runs from `prepare()` down the real
        chain.  The substitution is specific to one invocation: the estimator's listing is
        the only `ls-tree` carrying `-l`, and only its first call is answered differently,
        so a later query of the same shape would still see real Git.
        """
        original_run_git = scratch_workspace._run_git
        substituted: list[tuple[str, ...]] = []

        def run_git(*args: object, **kwargs: object) -> object:
            command = args[1]
            words = (
                tuple(os.fspath(part) for part in command)
                if isinstance(command, (list, tuple))
                else ()
            )
            if "worktree" in words and "add" in words:
                adds.append(words)
            completed = original_run_git(*args, **kwargs)  # type: ignore[arg-type]
            if (
                listing is None
                or substituted
                or words[:5] != ("ls-tree", "-r", "-z", "-l", "--full-tree")
            ):
                return completed
            substituted.append(words)
            stdout = completed.stdout
            assert isinstance(stdout, bytes)
            rewritten: subprocess.CompletedProcess[bytes] = subprocess.CompletedProcess(
                args=completed.args,
                returncode=completed.returncode,
                stdout=listing(stdout),
                stderr=completed.stderr,
            )
            return rewritten

        return run_git

    @staticmethod
    def _delegating_run_git_input(
        attributes: Callable[[bytes], bytes] | None = None,
    ) -> Callable[..., object]:
        """Delegate the plumbing query and rewrite only the estimator's `check-attr`."""
        original_run_git_input = scratch_workspace._run_git_input

        def run_git_input(*args: object, **kwargs: object) -> object:
            completed = original_run_git_input(*args, **kwargs)  # type: ignore[arg-type]
            command = args[1]
            words = (
                tuple(os.fspath(part) for part in command)
                if isinstance(command, (list, tuple))
                else ()
            )
            if attributes is None or "check-attr" not in words:
                return completed
            rewritten: subprocess.CompletedProcess[bytes] = subprocess.CompletedProcess(
                args=completed.args,
                returncode=completed.returncode,
                stdout=attributes(completed.stdout),
                stderr=completed.stderr,
            )
            return rewritten

        return run_git_input

    @staticmethod
    def _first_tree_entry_rewrite(
        replace: Callable[[bytes, bytes, bytes, bytes, bytes], bytes],
    ) -> Callable[[bytes], bytes]:
        """Rebuild a real `ls-tree -r -z -l` listing with its first record replaced."""

        def rewrite(listing: bytes) -> bytes:
            records = [record for record in listing.split(b"\0") if record]
            metadata, _separator, raw_path = records[0].partition(b"\t")
            mode, object_type, object_sha, size = metadata.split()
            records[0] = replace(mode, object_type, object_sha, size, raw_path)
            return b"\0".join(records) + b"\0"

        return rewrite

    @staticmethod
    def _attribute_field_rewrite(
        replace: Callable[[list[bytes]], list[bytes]],
    ) -> Callable[[bytes], bytes]:
        """Rebuild a real `check-attr -z` answer from its own NUL-separated fields."""

        def rewrite(attributes: bytes) -> bytes:
            fields = attributes.split(b"\0")
            if fields and fields[-1] == b"":
                fields.pop()
            return b"\0".join(replace(fields)) + b"\0"

        return rewrite

    def _assert_prepare_refuses_unmeasurable_git_output(
        self,
        name: str,
        expected: str,
        *,
        listing: Callable[[bytes], bytes] | None = None,
        attributes: Callable[[bytes], bytes] | None = None,
    ) -> None:
        """One disposable repository whose estimator sees output it cannot measure."""
        repository, base = self._fixture_repository(f"estimator-{name}")
        identity = resolve_repository(repository)
        workspace = ScratchWorkspace(
            repository,
            f"worker:{name}",
            ref=base,
            temporary_root=self.platform_temp,
        )
        adds: list[tuple[str, ...]] = []
        with (
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                side_effect=self._delegating_run_git(adds, listing),
            ),
            mock.patch.object(
                scratch_workspace,
                "_run_git_input",
                side_effect=self._delegating_run_git_input(attributes),
            ),
            workspace,
            self.assertRaises(scratch_workspace.CapacityAdmissionError) as raised,
        ):
            workspace.prepare()
        reason = raised.exception.evidence.refusal_reason or ""
        self.assertTrue(reason.startswith("estimate-unavailable:"), reason)
        self.assertIn(expected, reason)
        self.assertEqual(adds, [])
        self.assertIsNone(workspace.path)
        self.assertFalse(managed_root_for(identity, self.platform_temp).exists())

    def test_unmeasurable_tree_listings_refuse_before_any_worktree_add(self) -> None:
        """IV-03: every listing shape the estimator cannot parse refuses through `prepare()`.

        Real Git emits none of these, which is why each case substitutes the estimator's
        own `ls-tree` answer and nothing else.  The estimator is the sole gate before
        allocation, so an arm that quietly stopped refusing would allocate a repository
        against a number nobody could derive.
        """
        cases: tuple[
            tuple[str, Callable[[bytes, bytes, bytes, bytes, bytes], bytes], str], ...
        ] = (
            (
                "truncated-record",
                lambda mode, kind, sha, _size, path: (
                    b" ".join((mode, kind, sha)) + b"\t" + path
                ),
                "Git tree listing could not be measured conservatively",
            ),
            (
                "record-without-a-path-separator",
                lambda mode, kind, sha, size, path: b" ".join(
                    (mode, kind, sha, size, path)
                ),
                "Git tree listing could not be measured conservatively",
            ),
            (
                "undecodable-object-id",
                lambda mode, kind, _sha, size, path: (
                    b" ".join((mode, kind, b"3f" + b"\xff" * 38, size)) + b"\t" + path
                ),
                "Git tree entry has unsupported metadata",
            ),
            (
                "non-blob-entry",
                lambda _mode, _kind, sha, _size, path: (
                    b" ".join((b"040000", b"tree", sha, b"-")) + b"\t" + path
                ),
                "non-blob checkout entries cannot be estimated safely",
            ),
            (
                "unparseable-size-column",
                lambda mode, kind, sha, _size, path: (
                    b" ".join((mode, kind, sha, b"-")) + b"\t" + path
                ),
                "Git tree entry has unsupported size metadata",
            ),
            (
                "unsupported-mode",
                lambda _mode, kind, sha, size, path: (
                    b" ".join((b"100664", kind, sha, size)) + b"\t" + path
                ),
                "unsupported checkout entry mode: 100664",
            ),
            (
                "negative-size",
                lambda mode, kind, sha, _size, path: (
                    b" ".join((mode, kind, sha, b"-1")) + b"\t" + path
                ),
                "unsupported checkout entry mode: 100644",
            ),
        )
        for name, replace, expected in cases:
            with self.subTest(case=name):
                self._assert_prepare_refuses_unmeasurable_git_output(
                    name,
                    expected,
                    listing=self._first_tree_entry_rewrite(replace),
                )

    def test_unmeasurable_checkout_attributes_refuse_before_any_worktree_add(
        self,
    ) -> None:
        """IV-03: a `check-attr` answer that does not describe this tree refuses too.

        The count case drops one whole record; the ambiguity cases each keep the record
        count Git owes and break one property the estimator relies on — the path belongs
        to the listed tree, the attribute is one that was asked for, and no key is
        answered twice.
        """
        cases: tuple[tuple[str, Callable[[list[bytes]], list[bytes]], str], ...] = (
            (
                "missing-attribute-record",
                lambda fields: fields[:-3],
                "Git checkout attributes could not be measured conservatively",
            ),
            (
                "unlisted-attribute-path",
                lambda fields: [b"absent-from-the-pinned-tree.txt", *fields[1:]],
                "Git checkout materialization attributes were ambiguous",
            ),
            (
                "unrequested-attribute-name",
                lambda fields: [fields[0], b"diff", *fields[2:]],
                "Git checkout materialization attributes were ambiguous",
            ),
            (
                "duplicated-attribute-record",
                lambda fields: [*fields[:3], *fields[:3], *fields[6:]],
                "Git checkout materialization attributes were ambiguous",
            ),
        )
        for name, replace, expected in cases:
            with self.subTest(case=name):
                self._assert_prepare_refuses_unmeasurable_git_output(
                    name,
                    expected,
                    attributes=self._attribute_field_rewrite(replace),
                )

    def test_pass_through_git_spies_leave_an_ordinary_allocation_admitted(self) -> None:
        """The spies are honest: with nothing substituted, allocation still succeeds.

        Without this control a spy that swallowed calls, returned a stale answer, or
        refused on its own would make every refusal case above pass for the wrong reason.
        """
        repository, base = self._fixture_repository("estimator-pass-through")
        identity = resolve_repository(repository)
        workspace = ScratchWorkspace(
            repository,
            "worker:estimator-pass-through",
            ref=base,
            temporary_root=self.platform_temp,
        )
        adds: list[tuple[str, ...]] = []
        with (
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                side_effect=self._delegating_run_git(adds),
            ),
            mock.patch.object(
                scratch_workspace,
                "_run_git_input",
                side_effect=self._delegating_run_git_input(),
            ),
            workspace,
        ):
            path = workspace.prepare()
            self.assertEqual((path / "tracked.txt").read_bytes(), b"line\n" * 1_000)
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            self.assertTrue(evidence.admitted, evidence.as_dict())
            self.assertIsNone(evidence.refusal_reason)
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertIn("git ls-tree blob sizes", estimate.method)
            self.assertTrue(adds, "the spy never observed the real worktree add")
        self.assertFalse(managed_root_for(identity, self.platform_temp).exists())
        self.assertTrue(
            audit_workspace(repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_declared_checkout_filters_are_neutralized_instead_of_refused(self) -> None:
        """OP-01: every declared driver is removed per command and never executes.

        The two drivers are configured exactly the way a real repository configures them —
        `filter.lfs.*` is what `git lfs install` writes — and the program behind both writes
        a marker plus a byte into the source repository's shared `.git/lfs`.  Both are read
        back afterwards, so "the project's checkout program did not run" is measured rather
        than argued from the argv.
        """
        marker = self.temp_root / "project-smudge-ran"
        identity = resolve_repository(self.repository)
        lfs_root = identity.common_dir / "lfs"
        repository_config = identity.common_dir / "config"
        program = self.temp_root / "expanding-smudge.sh"
        program.write_text(
            "#!/bin/sh\n"
            f"printf '%s\\n' invoked >> {shlex.quote(os.fspath(marker))}\n"
            f"mkdir -p {shlex.quote(os.fspath(lfs_root))}\n"
            "printf '%s\\n' smudged >> "
            f"{shlex.quote(os.fspath(lfs_root / 'objects'))}\n"
            "sed 's/$/ expanded by the project filter/'\n",
            encoding="utf-8",
        )
        program.chmod(0o755)
        pointer = (
            "version https://git-lfs.github.com/spec/v1\n"
            f"oid sha256:{'1' * 64}\n"
            "size 12345\n"
        )
        (self.repository / ".gitattributes").write_text(
            "filtered.txt filter=expando\nasset.bin filter=lfs -text\n",
            encoding="utf-8",
        )
        (self.repository / "filtered.txt").write_bytes(b"line\n" * 200)
        (self.repository / "asset.bin").write_text(pointer, encoding="utf-8")
        self._git(
            "-C", self.repository, "add", ".gitattributes", "filtered.txt", "asset.bin"
        )
        self._git("-C", self.repository, "commit", "-qm", "declared checkout filters")
        base = self._git("-C", self.repository, "rev-parse", "HEAD").stdout.strip()
        for driver in ("expando", "lfs"):
            self._git(
                "-C",
                self.repository,
                "config",
                f"filter.{driver}.smudge",
                os.fspath(program),
            )
            self._git(
                "-C", self.repository, "config", f"filter.{driver}.required", "true"
            )
        blob_size = int(
            self._git(
                "-C", self.repository, "cat-file", "-s", f"{base}:filtered.txt"
            ).stdout
        )
        lfs_before = self._tree_snapshot(lfs_root)
        config_before = repository_config.read_bytes()

        with ScratchWorkspace(
            self.repository,
            "worker:declared-filters",
            ref=base,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            self.assertTrue(evidence.admitted, evidence.as_dict())
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertEqual(estimate.neutralized_filters, ("expando", "lfs"))
            self.assertIn(
                "2 declared checkout filters neutralized per command (expando, lfs)",
                estimate.method,
            )
            self.assertIn("materializes as its raw blob", estimate.method)
            # Neutralized, the filtered blob lands at exactly its known size and the LFS
            # path holds its pointer file — which is what makes the number exact.
            self.assertEqual((path / "filtered.txt").stat().st_size, blob_size)
            self.assertEqual((path / "asset.bin").read_text(encoding="utf-8"), pointer)
            # `reset --hard` smudges too, so a second materialization is its own proof.
            workspace.prepare()
            self.assertEqual((path / "filtered.txt").stat().st_size, blob_size)
            _logical, allocated, failed = scratch_workspace._path_metadata(path)
            self.assertFalse(failed)
            self.assertIsNotNone(allocated)
            assert allocated is not None
            self.assertGreaterEqual(estimate.allocated_bytes, allocated)

        self.assertFalse(
            marker.exists(),
            "a repository-configured checkout filter executed during materialization",
        )
        self.assertEqual(self._tree_snapshot(lfs_root), lfs_before)
        self.assertEqual(repository_config.read_bytes(), config_before)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_sparse_checkout_admits_and_names_an_input_outside_the_cone(self) -> None:
        """OP-02: the full-tree figure stays an upper bound; a missing input is named."""
        self._git("-C", self.repository, "config", "core.sparseCheckout", "true")
        sparse = resolve_repository(self.repository).common_dir / "info"
        sparse.mkdir(parents=True, exist_ok=True)
        (sparse / "sparse-checkout").write_text("/*\n!/owned.txt\n", encoding="utf-8")

        with ScratchWorkspace(
            self.repository,
            "worker:sparse-inside-cone",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertIn(
                "sparse checkout enabled=True, so this full-tree figure is an upper bound",
                estimate.method,
            )
            # The cone drops `owned.txt`, so the full-tree number over-counts — which is the
            # only direction an estimate is allowed to be wrong in.
            _logical, allocated, failed = scratch_workspace._path_metadata(path)
            self.assertFalse(failed)
            self.assertIsNotNone(allocated)
            assert allocated is not None
            self.assertGreaterEqual(estimate.allocated_bytes, allocated)
            self.assertFalse((path / "owned.txt").exists())
            self.assertTrue((path / "tracked.txt").is_file())

        outside = ScratchWorkspace(
            self.repository,
            "worker:sparse-outside-cone",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            owned_paths=("owned.txt",),
        )
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "owned.txt"), outside:
            outside.prepare()
        self.assertIsNone(outside.path)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_required_checkout_inputs_are_checked_without_sparse_checkout(self) -> None:
        """OP-02: the existence check is unconditional, not a sparse-checkout branch."""
        observed: list[tuple[str, ...]] = []
        original = _ScratchWorkspace._assert_required_paths_materialized

        def recording(
            workspace: _ScratchWorkspace, path: Path, required: object
        ) -> None:
            ordered = tuple(sorted(required, key=os.fspath))  # type: ignore[call-overload]
            observed.append(tuple(item.as_posix() for item in ordered))
            original(workspace, path, ordered)

        with (
            mock.patch.object(
                _ScratchWorkspace, "_assert_required_paths_materialized", recording
            ),
            ScratchWorkspace(
                self.repository,
                "worker:unconditional-input-check",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
                owned_paths=("owned.txt", "deleted.txt"),
            ) as workspace,
        ):
            path = workspace.prepare(("owned.txt",))
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertIn("sparse checkout enabled=False", estimate.method)
            self.assertTrue((path / "owned.txt").is_file())
            self.assertTrue((path / "deleted.txt").is_file())

        self.assertEqual(observed, [("deleted.txt", "owned.txt")])

    def test_working_tree_encoding_is_bounded_instead_of_refused(self) -> None:
        """OP-03: a re-encode is a worst case like CRLF, and the bounds compose in order."""
        payload = ("line\n" * 200).encode("utf-16")
        (self.repository / "encoded.txt").write_bytes(payload)
        (self.repository / "encoded-and-text.txt").write_bytes(payload)
        (self.repository / ".gitattributes").write_text(
            "encoded.txt working-tree-encoding=UTF-16 -text\n"
            "encoded-and-text.txt working-tree-encoding=UTF-16 text eol=crlf\n",
            encoding="utf-8",
        )
        self._git(
            "-C",
            self.repository,
            "add",
            ".gitattributes",
            "encoded.txt",
            "encoded-and-text.txt",
        )
        self._git("-C", self.repository, "commit", "-qm", "declared checkout encoding")
        base = self._git("-C", self.repository, "rev-parse", "HEAD").stdout.strip()
        blob_sizes = {
            name: int(
                self._git(
                    "-C", self.repository, "cat-file", "-s", f"{base}:{name}"
                ).stdout
            )
            for name in ("encoded.txt", "encoded-and-text.txt")
        }

        with ScratchWorkspace(
            self.repository,
            "worker:declared-encoding",
            ref=base,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            self.assertTrue(evidence.admitted, evidence.as_dict())
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertIn(
                "working-tree-encoding worst case (four bytes per code point plus a "
                "byte-order mark) applied to 2 paths",
                estimate.method,
            )
            self.assertIn(
                "CRLF worst case (every LF doubled) applied to 1 paths", estimate.method
            )
            # Git checks a blob out as ident, then line endings, then encoding, so the
            # composed bound for the doubly declared path applies encoding last.
            self.assertGreaterEqual(
                scratch_workspace._encoding_worst_case(blob_sizes["encoded.txt"]),
                (path / "encoded.txt").stat().st_size,
            )
            self.assertGreaterEqual(
                scratch_workspace._encoding_worst_case(
                    scratch_workspace._line_ending_worst_case(
                        blob_sizes["encoded-and-text.txt"]
                    )
                ),
                (path / "encoded-and-text.txt").stat().st_size,
            )
            _logical, allocated, failed = scratch_workspace._path_metadata(path)
            self.assertFalse(failed)
            self.assertIsNotNone(allocated)
            assert allocated is not None
            self.assertGreaterEqual(estimate.allocated_bytes, allocated)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_ident_keyword_expansion_is_bounded_instead_of_underestimated(self) -> None:
        """CR-02: `$Id$` is four bytes and expands to `$Id: <40 hex> $`, not five/forty-one.

        Measured against a real checkout: a keyword-dense blob made of nothing but
        back-to-back `$Id$` markers grows from 4,000 to 47,000 bytes.  The old constant
        (`size + (size // 5) * 41`) bounds that at 36,800 — 22% under what lands on disk —
        and the aggregate `estimate.allocated_bytes >= allocated` assertion passes even for
        that falsified constant because of 4,096-byte allocation rounding, so the
        load-bearing proof here is per path against the real checked-out size.
        """
        dense_size = 1000
        (self.repository / "ident-dense.txt").write_bytes(b"$Id$" * dense_size)
        composed_lines = 500
        (self.repository / "ident-crlf.txt").write_bytes(b"$Id$\n" * composed_lines)
        (self.repository / ".gitattributes").write_text(
            "ident-dense.txt ident\nident-crlf.txt ident text eol=crlf\n",
            encoding="utf-8",
        )
        self._git(
            "-C",
            self.repository,
            "add",
            ".gitattributes",
            "ident-dense.txt",
            "ident-crlf.txt",
        )
        self._git("-C", self.repository, "commit", "-qm", "declared ident keywords")
        base = self._git("-C", self.repository, "rev-parse", "HEAD").stdout.strip()
        blob_sizes = {
            name: int(
                self._git(
                    "-C", self.repository, "cat-file", "-s", f"{base}:{name}"
                ).stdout
            )
            for name in ("ident-dense.txt", "ident-crlf.txt")
        }

        with ScratchWorkspace(
            self.repository,
            "worker:declared-ident",
            ref=base,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            self.assertTrue(evidence.admitted, evidence.as_dict())
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertIn("$Id$ keyword worst case applied to 2 paths", estimate.method)
            # Per path, not aggregate — see the docstring above for why the aggregate
            # assertion is inert here.
            self.assertGreaterEqual(
                scratch_workspace._ident_worst_case(blob_sizes["ident-dense.txt"]),
                (path / "ident-dense.txt").stat().st_size,
            )
            # Git checks a blob out as ident, then line endings, so the composed bound for
            # the doubly declared path applies the CRLF worst case to the already-expanded
            # ident bytes, matching production's declared composition order.
            self.assertGreaterEqual(
                scratch_workspace._line_ending_worst_case(
                    scratch_workspace._ident_worst_case(blob_sizes["ident-crlf.txt"])
                ),
                (path / "ident-crlf.txt").stat().st_size,
            )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_relocated_pointer_repair_refuses_every_ambiguous_pointer(self) -> None:
        """A moved checkout is repaired only from an exact pointer, never guessed at.

        Every case below drives the real `recover_stale_workspaces` entry point against one
        genuinely relocated stale lease, so what is measured is that the destructive pair —
        `git clean -ffdx` and `worktree remove --force` — stays unreached: the lease is
        preserved and its bytes survive.  The last case repairs the pointer and proves the
        same entry point still reclaims the shape it is meant to.
        """
        stale_path, old_common = self._relocated_stale_lease()
        pointer = stale_path / ".git"
        original = pointer.read_bytes()
        control = stale_path / "control.txt"
        control.write_bytes(b"exact relocated bytes")
        new_common = resolve_repository(self.repository).common_dir
        (new_common / "worktrees" / "decoy-file").write_bytes(b"not an admin row\n")
        decoy_admin = new_common / "worktrees" / "decoy-admin"
        decoy_admin.mkdir()
        (decoy_admin / "gitdir").write_bytes(
            os.fsencode(self.temp_root / "nowhere" / ".git") + b"\n"
        )
        symlinked_admin = self.temp_root / "symlinked-admin"
        symlinked_admin.mkdir()
        (symlinked_admin / "gitdir").write_bytes(
            os.fsencode(self.temp_root / "elsewhere" / ".git") + b"\n"
        )
        (new_common / "worktrees" / "decoy-link").symlink_to(symlinked_admin)
        pointer_target = self.temp_root / "relocated-pointer-target"
        pointer_target.write_bytes(original)

        def gitdir(admin: Path) -> bytes:
            return b"gitdir: " + os.fsencode(admin) + b"\n"

        cases: tuple[tuple[str, Callable[[], None]], ...] = (
            # Each case starts from a removed pointer, so "missing" writes nothing back.
            ("missing-pointer", lambda: None),
            ("symlinked-pointer", lambda: pointer.symlink_to(pointer_target)),
            (
                "unsupported-contents",
                lambda: pointer.write_bytes(b"not a gitdir line\n"),
            ),
            (
                "relative-admin",
                lambda: pointer.write_bytes(b"gitdir: relative/worktrees/admin\n"),
            ),
            (
                "foreign-admin-family",
                lambda: pointer.write_bytes(gitdir(self.temp_root / "elsewhere" / "x")),
            ),
            (
                "missing-current-admin",
                lambda: pointer.write_bytes(
                    gitdir(old_common / "worktrees" / "absent-admin")
                ),
            ),
            (
                "non-directory-current-admin",
                lambda: pointer.write_bytes(
                    gitdir(old_common / "worktrees" / "decoy-file")
                ),
            ),
            (
                "symlinked-current-admin",
                lambda: pointer.write_bytes(
                    gitdir(old_common / "worktrees" / "decoy-link")
                ),
            ),
            (
                "mismatched-current-admin",
                lambda: pointer.write_bytes(
                    gitdir(old_common / "worktrees" / "decoy-admin")
                ),
            ),
        )
        for name, tamper in cases:
            with self.subTest(case=name):
                if pointer.is_symlink() or pointer.exists():
                    pointer.unlink()
                tamper()
                report = recover_stale_workspaces(
                    self.repository, temporary_root=self.platform_temp
                )
                self.assertEqual(report.reclaimed, ())
                self.assertIn(stale_path, report.preserved)
                self.assertEqual(control.read_bytes(), b"exact relocated bytes")

        pointer.unlink()
        pointer.write_bytes(original)
        repaired = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(repaired.reclaimed, (stale_path,))
        self.assertFalse(stale_path.exists())

    def test_attribute_sanitation_refuses_every_ambiguous_checkout_shape(self) -> None:
        """Reset restores pinned attributes only from an unambiguous checkout topology.

        A probe owns its checkout and may leave any of these shapes behind, so each case
        allocates for real, tampers the way a probe could, and then drives `prepare()` —
        the entry point a second serial operation actually uses.
        """

        def restore_mode(target: Path, mode: int) -> Callable[[], None]:
            # Teardown may already have released the checkout: `close()` restores owner
            # directory access and removes the lease, so the tampered path can be gone.
            def undo() -> None:
                with contextlib.suppress(FileNotFoundError):
                    target.chmod(mode)

            return undo

        def replaced_root(path: Path) -> Callable[[], None]:
            shutil.rmtree(path)
            path.symlink_to(self.temp_root)

            def undo() -> None:
                with contextlib.suppress(FileNotFoundError):
                    path.unlink()

            return undo

        def unreadable_directory(path: Path) -> Callable[[], None]:
            (path / "sub").chmod(0o000)
            return restore_mode(path / "sub", 0o700)

        def attribute_directory(path: Path) -> Callable[[], None]:
            (path / "sub" / ".gitattributes").unlink()
            (path / "sub" / ".gitattributes").mkdir()
            return lambda: None

        def unremovable_attribute(path: Path) -> Callable[[], None]:
            (path / "sub").chmod(0o500)
            return restore_mode(path / "sub", 0o700)

        def replaced_pinned_directory(path: Path) -> Callable[[], None]:
            shutil.rmtree(path / "sub")
            (path / "sub").write_text("no longer a directory\n", encoding="utf-8")
            return lambda: None

        def unwritable_restore(path: Path) -> Callable[[], None]:
            (path / ".gitattributes").unlink()
            (path / "sub" / ".gitattributes").unlink()
            path.chmod(0o500)
            return restore_mode(path, 0o700)

        cases: tuple[tuple[str, Callable[[Path], Callable[[], None]], str], ...] = (
            (
                "replaced-root",
                replaced_root,
                "managed checkout root changed before attribute sanitation",
            ),
            (
                "unreadable-directory",
                unreadable_directory,
                "cannot scan managed checkout attributes under",
            ),
            (
                "attribute-directory",
                attribute_directory,
                "managed .gitattributes has ambiguous non-regular type",
            ),
            (
                "unremovable-attribute",
                unremovable_attribute,
                "cannot remove managed .gitattributes",
            ),
            (
                "replaced-pinned-directory",
                replaced_pinned_directory,
                "pinned directory became a non-directory before reset",
            ),
            (
                "unwritable-restore",
                unwritable_restore,
                "cannot restore pinned .gitattributes",
            ),
        )
        for name, tamper, expected in cases:
            with self.subTest(case=name):
                repository, base = self._attribute_fixture(f"sanitize-{name}")
                temporary_root = self.temp_root / f"sanitize-temp-{name}"
                temporary_root.mkdir()
                workspace = ScratchWorkspace(
                    repository,
                    "worker:attribute-sanitation",
                    ref=base,
                    temporary_root=temporary_root,
                )
                with workspace:
                    path = workspace.prepare()
                    undo = tamper(path)
                    try:
                        with self.assertRaisesRegex(
                            ScratchWorkspaceSafetyError, expected
                        ):
                            workspace.prepare()
                    finally:
                        undo()

    def test_declared_overlay_snapshot_refuses_every_unmeasurable_source(self) -> None:
        """Every declared live input is proven measurable before anything is allocated."""

        def symlinked_parent(repository: Path) -> None:
            (repository / "real").mkdir()
            (repository / "real" / "leaf.txt").write_text("leaf\n", encoding="utf-8")
            os.symlink("real", repository / "link")

        def symlinked_spec(repository: Path) -> None:
            (repository / "spec-source.json").write_text("{}\n", encoding="utf-8")
            os.symlink("spec-source.json", repository / "probe.json")

        def unreadable_overlay(repository: Path) -> None:
            (repository / "secret.txt").write_text("secret\n", encoding="utf-8")
            (repository / "secret.txt").chmod(0o000)

        def sparse_spec(repository: Path) -> None:
            with open(repository / "probe.json", "wb") as stream:
                stream.truncate(1 << 20)

        cases: tuple[
            tuple[str, Callable[[Path], None], tuple[str, ...], tuple[str, ...], str],
            ...,
        ] = (
            (
                "symlinked-parent",
                symlinked_parent,
                ("link/leaf.txt",),
                (),
                "overlay source crosses a symlink component",
            ),
            (
                "missing-spec",
                lambda repository: None,
                ("probe.json",),
                ("probe.json",),
                "probe spec must exist as a regular source file",
            ),
            (
                "symlinked-spec",
                symlinked_spec,
                ("probe.json",),
                ("probe.json",),
                "probe spec must not be a symlink",
            ),
            (
                "unreadable-overlay",
                unreadable_overlay,
                ("secret.txt",),
                (),
                "cannot open overlay source without following symlinks",
            ),
            (
                "sparse-spec",
                sparse_spec,
                ("probe.json",),
                ("probe.json",),
                "probe spec must not be sparse",
            ),
        )
        for name, prepare_source, owned, required, expected in cases:
            with self.subTest(case=name):
                repository, base = self._fixture_repository(f"overlay-{name}")
                prepare_source(repository)
                temporary_root = self.temp_root / f"overlay-temp-{name}"
                temporary_root.mkdir()
                workspace = ScratchWorkspace(
                    repository,
                    "worker:overlay-snapshot",
                    ref=base,
                    temporary_root=temporary_root,
                    owned_paths=owned,
                    required_regular_paths=required,
                )
                try:
                    with (
                        self.assertRaises(
                            scratch_workspace.CapacityAdmissionError
                        ) as raised,
                        workspace,
                    ):
                        workspace.prepare()
                finally:
                    if name == "unreadable-overlay":
                        (repository / "secret.txt").chmod(0o600)
                self.assertIn(expected, raised.exception.evidence.refusal_reason or "")
                self.assertIsNone(workspace.path)
                self.assertFalse(workspace.allocation_attempted)

    def test_overlay_application_refuses_ambiguous_declarations_and_leaves(
        self,
    ) -> None:
        """A second serial operation refuses a duplicate, a symlink, and a directory leaf."""
        duplicate = ScratchWorkspace(
            self.repository,
            "worker:overlay-duplicate",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            owned_paths=("owned.txt",),
        )
        with duplicate:
            duplicate.prepare()
            with self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "may be declared only once"
            ):
                duplicate.prepare(("owned.txt", "owned.txt"))

        leaf = ScratchWorkspace(
            self.repository,
            "worker:overlay-directory-leaf",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            owned_paths=("owned.txt",),
        )
        with leaf:
            path = leaf.prepare(("owned.txt",))
            (path / "owned.txt").unlink()
            (path / "owned.txt").mkdir()
            with self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "recursively replace an overlay directory"
            ):
                leaf.prepare(("owned.txt",))

        traversal = ScratchWorkspace(
            self.repository,
            "worker:overlay-symlinked-parent",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            owned_paths=("targets/value.txt",),
        )
        with traversal:
            path = traversal.prepare()
            shutil.rmtree(path / "targets")
            (path / "targets").symlink_to(self.temp_root)
            with self.assertRaisesRegex(
                ScratchWorkspaceSafetyError,
                "traverse a symlink or non-directory parent",
            ):
                traversal.prepare(("targets/value.txt",))

        source_symlink = ScratchWorkspace(
            self.repository,
            "worker:overlay-symlinked-source",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            owned_paths=("targets/value.txt",),
        )
        with source_symlink:
            source_symlink.prepare()
            shutil.rmtree(self.repository / "targets")
            os.symlink(self.temp_root, self.repository / "targets")
            with self.assertRaisesRegex(
                ScratchWorkspaceSafetyError,
                "overlay source crosses a symlink component",
            ):
                source_symlink.prepare(("targets/value.txt",))

    def test_post_allocation_capacity_refusal_still_uses_root_wide_totals(self) -> None:
        """max-managed-bytes and min-free-bytes remain genuinely global post-checks."""
        peer = ScratchWorkspace(
            self.repository,
            "worker:global-limit-peer",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with peer:
            peer_path = peer.prepare()
            identity = resolve_repository(self.repository)
            root = managed_root_for(identity, self.platform_temp)
            baseline = scratch_workspace._capacity_snapshot(identity, root)
            # Leave enough headroom for the new owner's own small estimated checkout,
            # but not enough once the peer's mid-allocation write also lands on the root.
            tight_limits = CapacityLimits(
                max_live_owners=32,
                max_managed_bytes=baseline.allocated_bytes + (1 << 20),
                min_free_bytes=1,
            )
            noisy_bytes = b"x" * (2 * (1 << 20))

            def noisy_estimator(
                identity: scratch_workspace.RepositoryIdentity,
                base_sha: str,
                allocation_root: Path,
            ) -> scratch_workspace.CheckoutEstimate:
                (peer_path / "peer-mid-allocation-write.bin").write_bytes(noisy_bytes)
                return scratch_workspace._estimate_checkout_capacity(
                    identity, base_sha, allocation_root
                )

            owner = ScratchWorkspace(
                self.repository,
                "worker:global-limit-owner",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
                capacity_limits=tight_limits,
                _capacity_estimator=noisy_estimator,
            )
            with (
                self.assertRaises(scratch_workspace.CapacityAdmissionError) as caught,
                owner,
            ):
                owner.prepare()
            self.assertEqual(
                caught.exception.evidence.refusal_reason,
                "post-allocation-managed-bytes-exceeded",
            )
            self.assertIsNone(owner.path)

        calls = 0

        def draining_disk_usage(_path: Path) -> tuple[int, int, int]:
            nonlocal calls
            calls += 1
            # The first call is the pre-mutation `free_before` reading; every call after
            # models free space draining below the reserve once the checkout lands.
            free = (1 << 30) if calls == 1 else 0
            return (1 << 30, 0, free)

        drained_owner = ScratchWorkspace(
            self.repository,
            "worker:global-free-space-owner",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            capacity_limits=CapacityLimits(
                max_live_owners=32, max_managed_bytes=1 << 40, min_free_bytes=1
            ),
            _disk_usage_reader=draining_disk_usage,
        )
        with (
            self.assertRaises(scratch_workspace.CapacityAdmissionError) as caught,
            drained_owner,
        ):
            drained_owner.prepare()
        self.assertEqual(
            caught.exception.evidence.refusal_reason,
            "post-allocation-free-space-reserve",
        )
        self.assertIsNone(drained_owner.path)

        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_concurrent_distinct_owners_and_same_owner_race_are_bounded(self) -> None:
        """Distinct live owners isolate paths; a same-owner race can register only one."""
        workspaces = [
            ScratchWorkspace(
                self.repository,
                f"worker:concurrent-{index}",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
                owned_paths=("owned.txt",),
            )
            for index in range(2)
        ]
        start = threading.Barrier(2)
        attempts_done = threading.Event()
        release = threading.Event()
        lock = threading.Lock()
        paths: list[Path] = []
        errors: list[BaseException] = []
        attempts = 0

        def distinct_owner_worker(index: int, workspace: ScratchWorkspace) -> None:
            nonlocal attempts
            path: Path | None = None
            with workspace:
                try:
                    start.wait(timeout=20)
                    path = workspace.prepare(("owned.txt",))
                    path.joinpath("owned.txt").write_text(
                        f"owner {index}\n", encoding="utf-8"
                    )
                    with lock:
                        paths.append(path)
                except BaseException as error:
                    with lock:
                        errors.append(error)
                finally:
                    with lock:
                        attempts += 1
                        if attempts == len(workspaces):
                            attempts_done.set()
                if path is not None:
                    release.wait(timeout=20)

        threads = [
            threading.Thread(target=distinct_owner_worker, args=(index, workspace))
            for index, workspace in enumerate(workspaces)
        ]
        for thread in threads:
            thread.start()
        try:
            self.assertTrue(attempts_done.wait(timeout=30), errors)
            self.assertEqual(errors, [])
            self.assertEqual(len(paths), 2)
            self.assertEqual(len(set(paths)), 2)
            self.assertEqual(
                {
                    path.joinpath("owned.txt").read_text(encoding="utf-8")
                    for path in paths
                },
                {"owner 0\n", "owner 1\n"},
            )
            live = audit_workspace(self.repository, temporary_root=self.platform_temp)
            self.assertTrue(live.is_ok(), live.as_dict())
            self.assertEqual(live.managed_registered_count, 2)
            self.assertEqual(live.unique_common_directory_count, 1)
            self.assertEqual(live.private_object_stores, ())
        finally:
            release.set()
            for thread in threads:
                thread.join(timeout=30)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

        same_owner = [
            ScratchWorkspace(
                self.repository,
                "worker:single-live-owner",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            )
            for _ in range(2)
        ]
        start = threading.Barrier(2)
        attempts_done = threading.Event()
        release = threading.Event()
        successes: list[Path] = []
        errors = []
        attempts = 0

        def same_owner_worker(workspace: ScratchWorkspace) -> None:
            nonlocal attempts
            path: Path | None = None
            with workspace:
                try:
                    start.wait(timeout=20)
                    path = workspace.prepare()
                    with lock:
                        successes.append(path)
                except BaseException as error:
                    with lock:
                        errors.append(error)
                finally:
                    with lock:
                        attempts += 1
                        if attempts == len(same_owner):
                            attempts_done.set()
                if path is not None:
                    release.wait(timeout=20)

        original_run_git = scratch_workspace._run_git
        add_observation_lock = threading.Lock()
        active_adds = 0
        maximum_concurrent_adds = 0

        def observe_worktree_add(*args: object, **kwargs: object) -> object:
            nonlocal active_adds, maximum_concurrent_adds
            command = args[1]
            is_add = (
                isinstance(command, (list, tuple))
                and "worktree" in command
                and "add" in command
            )
            if not is_add:
                return original_run_git(*args, **kwargs)  # type: ignore[arg-type]
            with add_observation_lock:
                active_adds += 1
                maximum_concurrent_adds = max(maximum_concurrent_adds, active_adds)
            try:
                time.sleep(0.1)
                return original_run_git(*args, **kwargs)  # type: ignore[arg-type]
            finally:
                with add_observation_lock:
                    active_adds -= 1

        threads = [
            threading.Thread(target=same_owner_worker, args=(workspace,))
            for workspace in same_owner
        ]
        with mock.patch.object(
            scratch_workspace, "_run_git", side_effect=observe_worktree_add
        ):
            for thread in threads:
                thread.start()
            try:
                self.assertTrue(attempts_done.wait(timeout=30), errors)
                self.assertEqual(len(successes), 1, errors)
                self.assertEqual(len(errors), 1)
                self.assertIsInstance(errors[0], ScratchWorkspaceError)
                live = audit_workspace(
                    self.repository, temporary_root=self.platform_temp
                )
                self.assertTrue(live.is_ok(), live.as_dict())
                self.assertEqual(live.managed_registered_count, 1)
            finally:
                release.set()
                for thread in threads:
                    thread.join(timeout=30)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(maximum_concurrent_adds, 1)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_same_owner_process_allocation_is_serialized(self) -> None:
        """Two independently started owners yield one live lease without a Git lock collision."""
        try:
            import fcntl  # noqa: F401
        except ImportError:
            self.skipTest("the required registry transaction lock is unavailable")
        start = self.temp_root / "start-same-owner"
        release = self.temp_root / "release-same-owner"
        project_root = Path(__file__).resolve().parents[1]
        worker = """
from pathlib import Path
import sys
import time
from references.scratch_workspace import CapacityLimits, ScratchWorkspace

repo = Path(sys.argv[1])
base = sys.argv[2]
temporary = Path(sys.argv[3])
start = Path(sys.argv[4])
release = Path(sys.argv[5])
result = Path(sys.argv[6])
while not start.exists():
    time.sleep(0.01)
try:
    with ScratchWorkspace(
        repo,
        'worker:process-single-owner',
        ref=base,
        capacity_limits=CapacityLimits(32, 1 << 40, 1),
        temporary_root=temporary,
    ) as workspace:
        path = workspace.prepare()
        result.write_text('success:' + str(path), encoding='utf-8')
        while not release.exists():
            time.sleep(0.01)
except BaseException as error:
    result.write_text('error:' + type(error).__name__ + ':' + str(error), encoding='utf-8')
"""
        processes = [
            subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    worker,
                    os.fspath(self.repository),
                    self.base_sha,
                    os.fspath(self.platform_temp),
                    os.fspath(start),
                    os.fspath(release),
                    os.fspath(self.temp_root / f"same-owner-{index}.result"),
                ],
                cwd=project_root,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            for index in range(2)
        ]
        result_paths = [
            self.temp_root / f"same-owner-{index}.result" for index in range(2)
        ]
        try:
            start.touch()
            deadline = time.monotonic() + 30
            while not all(path.exists() for path in result_paths):
                if time.monotonic() >= deadline:
                    diagnostics = [process.poll() for process in processes]
                    self.fail(f"same-owner subprocesses did not report: {diagnostics}")
                time.sleep(0.02)
            outcomes = [path.read_text(encoding="utf-8") for path in result_paths]
            successes = [
                outcome for outcome in outcomes if outcome.startswith("success:")
            ]
            failures = [outcome for outcome in outcomes if outcome.startswith("error:")]
            self.assertEqual(len(outcomes), len(successes) + len(failures), outcomes)
            self.assertEqual(len(successes), 1, outcomes)
            self.assertEqual(len(failures), 1, outcomes)
            self.assertIn("CapacityAdmissionError", failures[0])
            live = audit_workspace(self.repository, temporary_root=self.platform_temp)
            self.assertTrue(live.is_ok(), live.as_dict())
            self.assertEqual(live.managed_registered_count, 1)
            self.assertEqual(live.managed_path_count, 1)
        finally:
            release.touch()
            for process in processes:
                try:
                    stdout, stderr = process.communicate(timeout=30)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    stdout, stderr = process.communicate(timeout=30)
                self.assertEqual(
                    process.returncode,
                    0,
                    f"same-owner worker failed: stdout={stdout!r} stderr={stderr!r}",
                )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_worktree_recovery_preserves_foreign_temp_data(self) -> None:
        """Only a dead valid lease is reclaimed; every ambiguity remains byte-identical."""
        crashed = self._crash_owner()
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        identity = resolve_repository(self.repository)
        preserved_fixture = self._foreign_and_live_fixture()
        legacy_probe = preserved_fixture["legacy"]
        claude_501 = preserved_fixture["claude"]
        unregistered = preserved_fixture["unregistered"]
        reused_reason = Lease(
            identity.value,
            "worker:pid-reused",
            os.getpid(),
            "definitely-not-this-process",
            "b" * 32,
            self.base_sha,
        ).to_reason()
        self._add_fixture_worktree(
            scratch_workspace._owner_path_name("worker:pid-reused"), reused_reason
        )
        self._add_fixture_worktree("malformed", "not-a-toolkit-lease")

        escaped_target = self.temp_root / "outside-managed-root"
        escaped_target.mkdir()
        (escaped_target / "keep.txt").write_text("outside target\n", encoding="utf-8")
        escaped = self._add_fixture_worktree(
            scratch_workspace._owner_path_name("worker:escape"),
            Lease(
                identity.value,
                "worker:escape",
                os.getpid(),
                "definitely-not-this-process",
                "c" * 32,
                self.base_sha,
            ).to_reason(),
        )
        shutil.rmtree(escaped)
        os.symlink(escaped_target, escaped)

        mismatched = self._add_fixture_worktree(
            "not-the-owner-derived-name",
            Lease(
                identity.value,
                "worker:path-mismatch",
                99_999_999,
                "dead-process",
                "d" * 32,
                self.base_sha,
            ).to_reason(),
        )
        duplicate_owner = "worker:duplicate-owner"
        duplicate_primary = self._add_fixture_worktree(
            scratch_workspace._owner_path_name(duplicate_owner),
            Lease(
                identity.value,
                duplicate_owner,
                99_999_999,
                "dead-process",
                "e" * 32,
                self.base_sha,
            ).to_reason(),
        )
        duplicate_other = self._add_fixture_worktree(
            "duplicate-owner-ambiguous-path",
            Lease(
                identity.value,
                duplicate_owner,
                99_999_999,
                "dead-process",
                "f" * 32,
                self.base_sha,
            ).to_reason(),
        )

        before = {
            "legacy": self._tree_snapshot(legacy_probe),
            "claude": self._tree_snapshot(claude_501),
            "unregistered": self._tree_snapshot(unregistered),
            "escaped_target": self._tree_snapshot(escaped_target),
            "mismatched": self._tree_snapshot(mismatched),
            "duplicate_primary": self._tree_snapshot(duplicate_primary),
            "duplicate_other": self._tree_snapshot(duplicate_other),
        }
        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(len(report.reclaimed), 1, report)
        self.assertGreaterEqual(len(report.preserved), 8, report)
        self.assertEqual(self._tree_snapshot(legacy_probe), before["legacy"])
        self.assertEqual(self._tree_snapshot(claude_501), before["claude"])
        self.assertEqual(self._tree_snapshot(unregistered), before["unregistered"])
        self.assertEqual(self._tree_snapshot(escaped_target), before["escaped_target"])
        self.assertEqual(self._tree_snapshot(mismatched), before["mismatched"])
        self.assertEqual(
            self._tree_snapshot(duplicate_primary), before["duplicate_primary"]
        )
        self.assertEqual(
            self._tree_snapshot(duplicate_other), before["duplicate_other"]
        )
        self.assertIn(mismatched, report.preserved)
        self.assertIn(duplicate_primary, report.preserved)
        self.assertIn(duplicate_other, report.preserved)
        self.assertTrue(escaped.is_symlink())

        audit = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(audit.is_ok(), audit.as_dict())
        self.assertTrue(any("unregistered-path" in item for item in audit.violations))
        self.assertTrue(any("unprovable" in item for item in audit.violations))
        self.assertTrue(any("owner-path-mismatch" in item for item in audit.violations))
        self.assertIn(duplicate_owner, audit.duplicate_owners)

    def test_recovery_reclaims_a_stale_lease_whose_checkout_directory_is_gone(
        self,
    ) -> None:
        """A reaped checkout directory no longer wedges the repository for every later probe."""
        crashed = self._crash_owner("worker:vanished-directory")
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        stale_path = root / scratch_workspace._owner_path_name(
            "worker:vanished-directory"
        )
        self.assertTrue(stale_path.is_dir())
        shutil.rmtree(stale_path)

        stuck = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(stuck.is_ok(), stuck.as_dict())
        self.assertTrue(
            any("missing-or-symlinked-path" in item for item in stuck.violations)
        )

        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(report.reclaimed, (stale_path,))
        self.assertEqual(report.preserved, ())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

        with ScratchWorkspace(
            self.repository,
            "worker:next-after-vanished-reclaim",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as next_owner:
            allocated = next_owner.prepare()
            self.assertTrue(allocated.is_dir())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_recovery_of_a_missing_path_still_preserves_every_ambiguous_lease(
        self,
    ) -> None:
        """A vanished directory alone is reclaimable; every other defect still refuses."""
        identity = resolve_repository(self.repository)

        live_owner = "worker:vanished-but-live"
        live_path = self._add_fixture_worktree(
            scratch_workspace._owner_path_name(live_owner),
            Lease(
                identity.value,
                live_owner,
                os.getpid(),
                # This process is alive with this exact start identity, so the lease is
                # "live" even though its checkout directory below is about to vanish.
                ScratchWorkspace(
                    self.repository,
                    "worker:vanished-but-live-identity",
                    ref=self.base_sha,
                    temporary_root=self.platform_temp,
                ).lease.process_start,
                "1" * 32,
                self.base_sha,
            ).to_reason(),
        )
        shutil.rmtree(live_path)

        unprovable_owner = "worker:vanished-but-unprovable"
        unprovable_path = self._add_fixture_worktree(
            scratch_workspace._owner_path_name(unprovable_owner),
            Lease(
                identity.value,
                unprovable_owner,
                os.getpid(),
                "definitely-not-this-process",
                "2" * 32,
                self.base_sha,
            ).to_reason(),
        )
        shutil.rmtree(unprovable_path)

        foreign_owner = "worker:vanished-but-foreign"
        foreign_path = self._add_fixture_worktree(
            scratch_workspace._owner_path_name(foreign_owner),
            Lease(
                f"sha256:{'9' * 64}",
                foreign_owner,
                99_999_999,
                "dead-process",
                "3" * 32,
                self.base_sha,
            ).to_reason(),
        )
        shutil.rmtree(foreign_path)

        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(report.reclaimed, ())
        self.assertEqual(
            set(report.preserved), {live_path, unprovable_path, foreign_path}
        )
        remaining = {
            record.path.absolute()
            for record in scratch_workspace.list_worktree_records(identity)
        }
        self.assertIn(live_path.absolute(), remaining)
        self.assertIn(unprovable_path.absolute(), remaining)
        self.assertIn(foreign_path.absolute(), remaining)

        audit = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(audit.is_ok(), audit.as_dict())
        self.assertTrue(any("lease-unprovable" in item for item in audit.violations))
        self.assertTrue(
            any("foreign-repository-lease" in item for item in audit.violations)
        )

    def test_bloat_audit_proves_one_common_object_store_and_zero_residue(self) -> None:
        """Linked worktrees share one common directory; a control has independent stores."""
        with (
            ScratchWorkspace(
                self.repository,
                "integrator:serial",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as serial,
            ScratchWorkspace(
                self.repository,
                "verifier:batch",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as verifier,
        ):
            first = serial.prepare()
            self.assertEqual(first, serial.prepare())
            verifier.prepare()
            live = audit_workspace(self.repository, temporary_root=self.platform_temp)
            self.assertTrue(live.is_ok(), live.as_dict())
            self.assertEqual(live.managed_registered_count, 2)
            self.assertEqual(live.managed_path_count, 2)
            self.assertEqual(live.unique_common_directory_count, 1)
            self.assertEqual(live.private_object_stores, ())

            control = self.temp_root / "clone control"
            control.mkdir()
            clones = [control / "one", control / "two"]
            for clone in clones:
                self._git("clone", "--local", "--no-hardlinks", self.repository, clone)
            control_common = {
                self._git(
                    "-C",
                    clone,
                    "rev-parse",
                    "--path-format=absolute",
                    "--git-common-dir",
                ).stdout.strip()
                for clone in clones
            }
            self.assertEqual(len(control_common), 2)
            self.assertTrue(
                all((clone / ".git" / "objects").is_dir() for clone in clones)
            )

        clean = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertTrue(clean.is_ok(assert_clean=True), clean.as_dict())
        self.assertEqual(clean.managed_registered_count, 0)
        self.assertEqual(clean.managed_path_count, 0)
        self.assertEqual(clean.logical_bytes, 0)
        self.assertEqual(clean.private_object_stores, ())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(
                main(
                    [
                        "audit",
                        "--repo",
                        os.fspath(self.repository),
                        "--temporary-root",
                        os.fspath(self.platform_temp),
                        "--assert-clean",
                        "--json",
                    ]
                ),
                0,
            )

    def test_bloat_audit_detects_crash_residue_without_deleting_it(self) -> None:
        """Audit reports a killed owner's stale lease and is byte-for-byte read-only."""
        crashed = self._crash_owner("worker:audit-crash")
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        root = managed_root_for(resolve_repository(self.repository), self.platform_temp)
        before = self._tree_snapshot(root)
        report = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(report.is_ok(), report.as_dict())
        self.assertEqual(report.managed_registered_count, 1)
        self.assertEqual(report.rows[0].lease_state, "stale")
        self.assertEqual(report.unique_common_directory_count, 1)
        self.assertEqual(
            self._tree_snapshot(root), before, "audit must not repair residue"
        )
        human_output = io.StringIO()
        with contextlib.redirect_stdout(human_output):
            self.assertEqual(
                main(
                    [
                        "audit",
                        "--repo",
                        os.fspath(self.repository),
                        "--temporary-root",
                        os.fspath(self.platform_temp),
                    ]
                ),
                1,
            )
        human = human_output.getvalue()
        for value in (
            "schema version:",
            "timestamp:",
            "base_sha=",
            "logical_bytes=",
            "allocated_byte_method=",
            "filesystem_caveat=",
            "registry/path divergence:",
        ):
            with self.subTest(human_field=value):
                self.assertIn(value, human)
        with ScratchWorkspace(
            self.repository,
            "worker:next-invocation",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as next_owner:
            next_owner.prepare()
            recovered = audit_workspace(
                self.repository, temporary_root=self.platform_temp
            )
            self.assertTrue(recovered.is_ok(), recovered.as_dict())
            self.assertEqual(recovered.managed_registered_count, 1)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_audit_flags_malformed_git_admin_without_following_or_repairing_it(
        self,
    ) -> None:
        """A replaced linked-worktree .git file stays an auditable structural failure."""
        with ScratchWorkspace(
            self.repository,
            "worker:malformed-git-admin",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            git_file = path / ".git"
            original = git_file.read_bytes()
            git_file.unlink()
            git_file.mkdir()
            (git_file / "objects").mkdir()
            before = self._tree_snapshot(path)
            try:
                report = audit_workspace(
                    self.repository, temporary_root=self.platform_temp
                )
                self.assertFalse(report.is_ok(), report.as_dict())
                self.assertTrue(
                    any("malformed-git-admin" in issue for issue in report.violations)
                )
                self.assertEqual(
                    report.private_object_stores, (os.fspath(git_file / "objects"),)
                )
                self.assertEqual(
                    self._tree_snapshot(path),
                    before,
                    "audit must not repair or follow a malformed Git-admin entry",
                )
            finally:
                shutil.rmtree(git_file)
                git_file.write_bytes(original)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_catchable_failures_and_administration_commands_leave_no_owned_residue(
        self,
    ) -> None:
        """A nonzero child, Python exception, signals, and Git administration all fail safely."""
        workspace = ScratchWorkspace(
            self.repository,
            "worker:failure",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        expected_error = (
            ScratchWorkspaceError
            if sys.platform == "darwin"
            else ScratchWorkspaceSafetyError
        )
        with self.assertRaises(expected_error):
            workspace.run((sys.executable, "-c", "raise SystemExit(7)"))
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )
        with (
            ScratchWorkspace(
                self.repository,
                "worker:exception",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ) as exception_owner,
            self.assertRaisesRegex(RuntimeError, "probe failure"),
            exception_owner.operation(),
        ):
            raise RuntimeError("probe failure")
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )
        with self.assertRaises(ScratchWorkspaceSafetyError):
            ScratchWorkspace(
                self.repository,
                "worker:git-admin",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ).run(("git", "config", "core.symlinks", "false"))

        setup_owner = ScratchWorkspace(
            self.repository,
            "worker:setup-failure",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        original_run_git = scratch_workspace._run_git
        injected = False

        def fail_after_registration(*args: object, **kwargs: object) -> object:
            nonlocal injected
            result = original_run_git(*args, **kwargs)  # type: ignore[arg-type]
            command = args[1]
            if (
                not injected
                and isinstance(command, (list, tuple))
                and "worktree" in command
                and "add" in command
            ):
                injected = True
                raise ScratchWorkspaceError(
                    "simulated setup failure after registration"
                )
            return result

        with (
            mock.patch.object(
                scratch_workspace, "_run_git", side_effect=fail_after_registration
            ),
            self.assertRaisesRegex(ScratchWorkspaceError, "simulated setup failure"),
            setup_owner,
        ):
            setup_owner.prepare()
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

        signal_script = """
from pathlib import Path
import os
import signal
import sys
from references.scratch_workspace import CapacityLimits, ScratchWorkspace

with ScratchWorkspace(
    Path(sys.argv[1]),
    'worker:signal',
    ref=sys.argv[2],
    capacity_limits=CapacityLimits(32, 1 << 40, 1),
    temporary_root=Path(sys.argv[3]),
) as workspace:
    workspace.prepare()
    os.kill(os.getpid(), getattr(signal, sys.argv[4]))
"""
        for signal_name in ("SIGINT", "SIGTERM"):
            with self.subTest(signal_name=signal_name):
                terminated = subprocess.run(
                    [
                        sys.executable,
                        "-c",
                        signal_script,
                        os.fspath(self.repository),
                        self.base_sha,
                        os.fspath(self.platform_temp),
                        signal_name,
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )
                self.assertNotEqual(terminated.returncode, 0)
                self.assertTrue(
                    audit_workspace(
                        self.repository, temporary_root=self.platform_temp
                    ).is_ok(assert_clean=True)
                )

    def test_sigint_mid_allocation_releases_the_checkout_without_exit_cleanup(
        self,
    ) -> None:
        """A SIGINT after registration but before `_allocate` returns still releases it.

        `signal_script` above proves the already-working case: a SIGINT delivered once
        `prepare()` has already returned relies on the normal `with` exit calling `close()`
        with an exact path.  This drives the interrupt while still inside `_allocate` — the
        exact window `_path` used to stay `None` through — so the release can only have come
        from the allocation guard or the handler's own reentrant `close()`, never `__exit__`
        finding a path it was handed after the fact.
        """
        script = """
from pathlib import Path
import os
import signal
import sys
from references.scratch_workspace import CapacityLimits, ScratchWorkspace

original_materialize = ScratchWorkspace._materialize_overlay


def interrupt_after_registration(self, *args, **kwargs):
    os.kill(os.getpid(), signal.SIGINT)
    return original_materialize(self, *args, **kwargs)


ScratchWorkspace._materialize_overlay = interrupt_after_registration

with ScratchWorkspace(
    Path(sys.argv[1]),
    'worker:interrupted-mid-allocation',
    ref=sys.argv[2],
    capacity_limits=CapacityLimits(32, 1 << 40, 1),
    temporary_root=Path(sys.argv[3]),
) as workspace:
    workspace.prepare()
"""
        terminated = subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                os.fspath(self.repository),
                self.base_sha,
                os.fspath(self.platform_temp),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertNotEqual(
            terminated.returncode, 0, terminated.stdout + terminated.stderr
        )
        self.assertIn("KeyboardInterrupt", terminated.stderr)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_interrupt_before_worktree_add_releases_nothing_and_does_not_error(
        self,
    ) -> None:
        """An interrupt before `worktree add` has produced anything is a clean no-op."""

        def interrupting_estimator(
            identity: scratch_workspace.RepositoryIdentity,
            base_sha: str,
            allocation_root: Path,
        ) -> scratch_workspace.CheckoutEstimate:
            raise KeyboardInterrupt

        workspace = ScratchWorkspace(
            self.repository,
            "worker:interrupted-before-add",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            _capacity_estimator=interrupting_estimator,
        )
        with self.assertRaises(KeyboardInterrupt), workspace:
            workspace.prepare()
        self.assertIsNone(workspace.path)
        self.assertFalse(workspace.allocation_attempted)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_external_temp_placement_is_canonical_and_outside_git(self) -> None:
        """The temp capability rejects Git roots and caller-supplied symlink routes."""
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        observed = scratch_workspace._validate_external_temp_placement(
            identity, root, self.platform_temp
        )
        self.assertTrue(observed["outside_git"])
        self.assertEqual(
            observed["physical_temp_root"],
            os.fspath(self.platform_temp.resolve(strict=True)),
        )
        self.assertNotEqual(observed["show_toplevel"]["exit_code"], 0)
        self.assertNotEqual(observed["git_dir"]["exit_code"], 0)
        prior_digest_root = root.parent / ("0" * 64)
        prior_digest = scratch_workspace._validate_external_temp_placement(
            identity, prior_digest_root, self.platform_temp
        )
        self.assertEqual(
            prior_digest["checked_directory"], os.fspath(self.platform_temp.resolve())
        )

        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "inside a Git"):
            scratch_workspace._validate_external_temp_placement(
                identity,
                managed_root_for(identity, self.repository),
                self.repository,
            )

        with mock.patch.dict(
            os.environ,
            {
                "GIT_DIR": os.fspath(identity.common_dir),
                "GIT_WORK_TREE": os.fspath(self.platform_temp),
            },
        ):
            with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "inside a Git"):
                scratch_workspace._validate_external_temp_placement(
                    identity,
                    managed_root_for(identity, self.repository),
                    self.repository,
                )
            external_under_routed_environment = (
                scratch_workspace._validate_external_temp_placement(
                    identity, root, self.platform_temp
                )
            )
        self.assertNotEqual(
            external_under_routed_environment["show_toplevel"]["exit_code"], 0
        )

        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "shared Git"):
            scratch_workspace._validate_external_temp_placement(
                identity,
                managed_root_for(identity, identity.common_dir),
                identity.common_dir,
            )

        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "canonical managed-root"
        ):
            scratch_workspace._validate_external_temp_placement(
                identity,
                root / "redirected",
                self.platform_temp,
            )

        alias = self.temp_root / "platform-temp-alias"
        alias.symlink_to(self.platform_temp, target_is_directory=True)
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "unsafe path component"
        ):
            scratch_workspace._validate_external_temp_placement(
                identity, managed_root_for(identity, alias), alias
            )
        checkout_alias = self.temp_root / "checkout-temp-alias"
        checkout_alias.symlink_to(self.repository, target_is_directory=True)
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "unsafe path component"
        ):
            scratch_workspace._validate_external_temp_placement(
                identity,
                managed_root_for(identity, checkout_alias),
                checkout_alias,
            )

    @unittest.skipUnless(sys.platform == "darwin", "the managed child is macOS-only")
    def test_external_temp_is_capacity_counted_and_removed_with_its_lease(self) -> None:
        """The owned resource contributes bytes before another owner is admitted."""
        workspace = ScratchWorkspace(
            self.repository,
            "worker:external-temp-capacity",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            capabilities=("external-temporary-storage",),
        )
        with workspace:
            worktree = workspace.prepare()
            temp_path = workspace.external_temp_path
            self.assertIsNotNone(temp_path)
            assert temp_path is not None
            self.assertTrue(temp_path.is_dir())
            self.assertFalse(temp_path.is_relative_to(self.repository))
            temp_info = os.lstat(temp_path)
            self.assertEqual(
                workspace.lease.external_temp_identity,
                (temp_info.st_dev, temp_info.st_ino),
            )
            saved_temp = temp_path.with_name(temp_path.name + "-saved")
            temp_path.rename(saved_temp)
            temp_path.mkdir(mode=0o700)
            try:
                with self.assertRaisesRegex(
                    ScratchWorkspaceSafetyError, "different identity"
                ):
                    workspace._child_environment(
                        worktree, None, scratch_workspace._child_git_executable()
                    )
            finally:
                shutil.rmtree(temp_path)
                saved_temp.rename(temp_path)
            temporary = subprocess.run(
                ["git", "-C", os.fspath(temp_path), "rev-parse", "--show-toplevel"],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(temporary.returncode, 0, temporary.stdout)
            payload = b"lease-owned temporary bytes" * 1024
            (temp_path / "payload.bin").write_bytes(payload)

            identity = resolve_repository(self.repository)
            root = managed_root_for(identity, self.platform_temp)
            snapshot = scratch_workspace._capacity_snapshot(identity, root)
            _work_logical, work_allocated, work_failed = (
                scratch_workspace._path_metadata(worktree)
            )
            temp_logical, temp_allocated, temp_failed = (
                scratch_workspace._path_metadata(temp_path)
            )
            self.assertFalse(work_failed or temp_failed)
            self.assertIsNotNone(work_allocated)
            self.assertIsNotNone(temp_allocated)
            assert work_allocated is not None and temp_allocated is not None
            self.assertEqual(snapshot.allocated_bytes, work_allocated + temp_allocated)
            self.assertGreaterEqual(snapshot.logical_bytes, len(payload))
            audit = audit_workspace(self.repository, temporary_root=self.platform_temp)
            self.assertTrue(audit.is_ok(), audit.as_dict())
            self.assertEqual(audit.managed_registered_count, 1)
            self.assertEqual(audit.managed_path_count, 2)
            self.assertEqual(len(audit.rows), 1)
            self.assertGreaterEqual(audit.rows[0].logical_bytes or 0, len(payload))

            refused = ScratchWorkspace(
                self.repository,
                "worker:external-temp-capacity-refused",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
                capacity_limits=CapacityLimits(32, snapshot.allocated_bytes, 1),
            )
            with (
                refused,
                self.assertRaises(CapacityAdmissionError),
            ):
                refused.prepare()
            self.assertEqual(
                refused.admission_evidence.refusal_reason,
                "max-managed-bytes-exceeded",
            )
            self.assertIsNone(refused.path)

        self.assertFalse(temp_path.exists())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_external_temp_collision_after_admission_is_never_adopted_or_deleted(
        self,
    ) -> None:
        """A path appearing after capacity admission remains foreign through rollback."""
        workspace = ScratchWorkspace(
            self.repository,
            "worker:external-temp-collision",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            capabilities=("external-temporary-storage",),
        )
        temp_path = workspace.external_temp_path
        assert temp_path is not None
        foreign_file = temp_path / "foreign.txt"
        original_mkdir = Path.mkdir
        introduced = False

        def add_foreign_path(path: Path, *args: object, **kwargs: object) -> None:
            nonlocal introduced
            if path == temp_path and not introduced:
                self.assertTrue(workspace.admission_evidence)
                assert workspace.admission_evidence is not None
                self.assertTrue(workspace.admission_evidence.admitted)
                original_mkdir(path, mode=0o700)
                foreign_file.write_text("introduced after admission")
                introduced = True
            original_mkdir(path, *args, **kwargs)

        with (
            mock.patch.object(Path, "mkdir", new=add_foreign_path),
            workspace,
            self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "refusing to adopt an existing"
            ),
        ):
            workspace.prepare()

        self.assertTrue(introduced)
        self.assertFalse(workspace.allocation_created)
        self.assertEqual(workspace.child_start_count, 0)
        self.assertEqual(foreign_file.read_text(), "introduced after admission")
        identity = resolve_repository(self.repository)
        self.assertFalse(
            any(
                record.path
                == workspace.managed_root
                / scratch_workspace._owner_path_name(workspace.owner)
                for record in scratch_workspace.list_worktree_records(identity)
            )
        )
        audit = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(audit.is_ok(), audit.as_dict())
        self.assertIn(os.fspath(temp_path), audit.as_dict()["registry_path_divergence"])
        shutil.rmtree(temp_path)
        workspace.managed_root.rmdir()

    def test_external_temp_allocation_rolls_back_after_registered_setup_failure(
        self,
    ) -> None:
        """A post-allocation setup error removes both paths through the same lease."""
        workspace = ScratchWorkspace(
            self.repository,
            "worker:external-temp-rollback",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
            capabilities=("external-temporary-storage",),
        )
        temp_path = workspace.external_temp_path
        assert temp_path is not None
        with (
            workspace,
            mock.patch.object(
                workspace,
                "_materialize_overlay",
                side_effect=ScratchWorkspaceError("simulated materialization failure"),
            ),
            self.assertRaisesRegex(ScratchWorkspaceError, "simulated materialization"),
        ):
            workspace.prepare()
        self.assertFalse(temp_path.exists())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "stale process identity is native macOS"
    )
    def test_stale_recovery_removes_the_lease_owned_external_temp(self) -> None:
        """A crash leaves one typed lease whose own temp is removed by normal recovery."""
        owner = "worker:stale-external-temp"
        crashed = self._crash_owner(owner, external_temp_storage=True)
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        worktree = root / scratch_workspace._owner_path_name(owner)
        temp_path = scratch_workspace._external_temp_path(root, owner)
        self.assertTrue(worktree.is_dir())
        self.assertEqual((temp_path / "crash-owned.txt").read_text(), "lease")
        record = next(
            row
            for row in scratch_workspace.list_worktree_records(identity)
            if row.path == worktree
        )
        lease = Lease.from_reason(record.locked_reason or "")
        self.assertIsNotNone(lease)
        assert lease is not None
        temp_info = os.lstat(temp_path)
        self.assertEqual(
            lease.external_temp_identity, (temp_info.st_dev, temp_info.st_ino)
        )
        audit = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(audit.is_ok(), audit.as_dict())
        self.assertEqual(audit.managed_path_count, 2)

        recovered = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(recovered.reclaimed, (worktree,))
        self.assertFalse(temp_path.exists())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "stale process identity is native macOS"
    )
    def test_stale_recovery_preserves_a_replaced_external_temp_directory(self) -> None:
        """A stale lease cannot delete a same-name resource with a different inode."""
        owner = "worker:replaced-external-temp"
        crashed = self._crash_owner(owner, external_temp_storage=True)
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        identity = resolve_repository(self.repository)
        root = managed_root_for(identity, self.platform_temp)
        worktree = root / scratch_workspace._owner_path_name(owner)
        temp_path = scratch_workspace._external_temp_path(root, owner)
        record = next(
            row
            for row in scratch_workspace.list_worktree_records(identity)
            if row.path == worktree
        )
        lease = Lease.from_reason(record.locked_reason or "")
        self.assertIsNotNone(lease)
        assert lease is not None
        original_identity = lease.external_temp_identity
        directory_fd = os.open(temp_path, os.O_RDONLY)
        try:
            shutil.rmtree(temp_path)
            temp_path.mkdir(mode=0o700)
            foreign_file = temp_path / "foreign.txt"
            foreign_file.write_bytes(b"replacement must survive")
            temp_info = os.lstat(temp_path)
            self.assertNotEqual(original_identity, (temp_info.st_dev, temp_info.st_ino))

            preserved = recover_stale_workspaces(
                self.repository, temporary_root=self.platform_temp
            )
            self.assertEqual(preserved.reclaimed, ())
            self.assertEqual(preserved.preserved, (worktree,))
            self.assertEqual(foreign_file.read_bytes(), b"replacement must survive")
            self.assertIn(
                "external-temp-ownership-mismatch",
                audit_workspace(self.repository, temporary_root=self.platform_temp)
                .rows[0]
                .issues,
            )

            shutil.rmtree(temp_path)
            recovered = recover_stale_workspaces(
                self.repository, temporary_root=self.platform_temp
            )
            self.assertEqual(recovered.reclaimed, (worktree,))
            self.assertTrue(
                audit_workspace(
                    self.repository, temporary_root=self.platform_temp
                ).is_ok(assert_clean=True)
            )
        finally:
            os.close(directory_fd)

    @unittest.skipUnless(
        sys.platform == "darwin", "stale process identity is native macOS"
    )
    def test_relocated_stale_lease_recovers_its_exact_external_temp_resource(
        self,
    ) -> None:
        """Prior-digest worktrees retain the lease identity used for temp cleanup."""
        owner = "worker:relocated-external-temp"
        crashed = self._crash_owner(owner, external_temp_storage=True)
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        old_identity = resolve_repository(self.repository)
        old_root = managed_root_for(old_identity, self.platform_temp)
        worktree = old_root / scratch_workspace._owner_path_name(owner)
        temp_path = scratch_workspace._external_temp_path(old_root, owner)
        self.assertTrue(temp_path.is_dir())
        moved = self.temp_root / "moved external temp source"
        self.repository.rename(moved)
        self.repository = moved

        recovered = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(recovered.reclaimed, (worktree,))
        self.assertFalse(temp_path.exists())
        self.assertFalse(old_root.exists())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def test_child_profile_keeps_default_and_scopes_explicit_capabilities(self) -> None:
        """Only the leased temp root and literal no-sandbox ps child are added."""
        default = scratch_workspace._child_sandbox_profile()
        self.assertEqual(default, scratch_workspace._CHILD_SANDBOX_PROFILE)
        external = scratch_workspace._child_sandbox_profile(
            external_temp_path=self.platform_temp / "owner-tmp",
            process_inspection=True,
        )
        self.assertIn('(allow file-write* (subpath (param "TEMP_ROOT")))', external)
        self.assertIn(
            '(allow process-exec (literal "/bin/ps") (with no-sandbox))', external
        )
        self.assertNotIn("/usr/bin/ps", external)
        self.assertNotIn("arbitrary", external)

    def test_lease_schema_rejects_unsafe_or_partial_authority(self) -> None:
        """The lock reason is typed compact data, not an permissive marker surrogate."""
        identity = resolve_repository(self.repository)
        valid = Lease(
            identity.value,
            "worker:lease",
            os.getpid(),
            ScratchWorkspace(
                self.repository,
                "worker:start",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            ).lease.process_start,
            "d" * 32,
            self.base_sha,
        )
        parsed = Lease.from_reason(valid.to_reason())
        self.assertEqual(parsed, valid)
        granted = Lease(
            repository=valid.repository,
            owner=valid.owner,
            pid=valid.pid,
            process_start=valid.process_start,
            nonce=valid.nonce,
            base_sha=valid.base_sha,
            capabilities=("external-temporary-storage", "process-inspection"),
            external_temp_identity=(1, 2),
        )
        self.assertEqual(Lease.from_reason(granted.to_reason()), granted)
        granted_payload = json.loads(granted.to_reason())
        self.assertEqual(
            granted_payload["capabilities"],
            ["external-temporary-storage", "process-inspection"],
        )
        for invalid_capabilities in (
            ["process-inspection", "external-temporary-storage"],
            ["process-inspection", "process-inspection"],
            ["arbitrary-executable"],
            "process-inspection",
        ):
            invalid_payload = {**granted_payload, "capabilities": invalid_capabilities}
            self.assertIsNone(Lease.from_reason(json.dumps(invalid_payload)))
        for invalid_identity in ([1, 0], [True, 2], [-1, 2], [1], "1:2"):
            invalid_payload = {
                **granted_payload,
                "external_temp_identity": invalid_identity,
            }
            self.assertIsNone(Lease.from_reason(json.dumps(invalid_payload)))
        unbound_external = dict(granted_payload)
        unbound_external.pop("external_temp_identity")
        self.assertIsNone(Lease.from_reason(json.dumps(unbound_external)))
        identity_without_capability = dict(granted_payload)
        identity_without_capability["capabilities"] = ["process-inspection"]
        self.assertIsNone(Lease.from_reason(json.dumps(identity_without_capability)))
        payload = json.loads(valid.to_reason())
        payload.pop("nonce")
        self.assertIsNone(Lease.from_reason(json.dumps(payload)))
        with self.assertRaises(ScratchWorkspaceSafetyError):
            ScratchWorkspace(
                self.repository,
                "../unsafe",
                ref=self.base_sha,
                temporary_root=self.platform_temp,
            )
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "40-character"):
            ScratchWorkspace(
                self.repository,
                "worker:moving-ref",
                ref="HEAD",
                temporary_root=self.platform_temp,
            )


@test_level(E2E_LEVEL)
class ScratchWorkspaceHelperOutcomeTests(unittest.TestCase):
    """Outcome assertions for the module's least-covered classification helpers.

    Every case here names the value a helper returns or the refusal it raises.  A
    coverage floor answers whether a line ran; these answer what the line decided,
    which is the only reading a later round can compare against.
    """

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(
            prefix="scratch-workspace-helpers-"
        )
        self.temp_root = Path(self.temporary.name)
        self.repository = self.temp_root / "helper repo"
        self.repository.mkdir()
        self._git("init", "-q", self.repository)
        self._git(
            "-C", self.repository, "config", "user.email", "tests@example.invalid"
        )
        self._git("-C", self.repository, "config", "user.name", "Helper Tests")
        (self.repository / "tracked.txt").write_text("base\n", encoding="utf-8")
        (self.repository / "sparse.txt").write_text("sparse\n", encoding="utf-8")
        (self.repository / "nested").mkdir()
        (self.repository / "nested" / "leaf.txt").write_text("leaf\n", encoding="utf-8")
        os.symlink("tracked.txt", self.repository / "link.txt")
        self._git("-C", self.repository, "add", ".")
        self._git("-C", self.repository, "commit", "-qm", "base")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()
        self.identity = scratch_workspace.resolve_repository(self.repository)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    @staticmethod
    def _git(*args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *(os.fspath(arg) for arg in args)],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def _lease(self, owner: str = "worker:helper", pid: int = 4242) -> Lease:
        return Lease(
            repository=self.identity.value,
            owner=owner,
            pid=pid,
            process_start="darwin-proc:1:2",
            nonce="0123456789abcdef",
            base_sha=self.base_sha,
        )

    def _foreign_lease(self) -> Lease:
        return Lease(
            repository="sha256:" + "1" * 64,
            owner="worker:foreign",
            pid=4243,
            process_start="darwin-proc:1:3",
            nonce="0123456789abcdef",
            base_sha=self.base_sha,
        )

    def test_argparse_scalars_name_the_value_they_refuse(self) -> None:
        """Both CLI scalar readers return the parsed value or name their bound."""
        self.assertEqual(scratch_workspace._positive_integer("7"), 7)
        for rejected in ("not-a-number", "0", "-3"):
            with self.assertRaises(argparse.ArgumentTypeError) as raised:
                scratch_workspace._positive_integer(rejected)
            self.assertEqual(str(raised.exception), "must be a positive integer")
        self.assertEqual(scratch_workspace._positive_number("1.5"), 1.5)
        for rejected in ("not-a-number", "0", "-1.5", "nan", "inf"):
            with self.assertRaises(argparse.ArgumentTypeError) as raised:
                scratch_workspace._positive_number(rejected)
            self.assertEqual(str(raised.exception), "must be a positive number")

    def test_lexical_containment_excludes_the_root_and_every_escape(self) -> None:
        """A root is not below itself, and a sibling prefix is not containment."""
        root = self.temp_root / "root"
        root.mkdir()
        self.assertFalse(scratch_workspace._lexically_below(root, root))
        self.assertTrue(scratch_workspace._lexically_below(root / "child", root))
        self.assertFalse(
            scratch_workspace._lexically_below(self.temp_root / "root-sibling", root)
        )
        self.assertFalse(scratch_workspace._lexically_below(self.temp_root, root))

    def test_symlink_component_check_refuses_missing_escaping_and_linked(self) -> None:
        """Each rejected shape answers True; only a real nested leaf answers False."""
        root = self.temp_root / "walk"
        (root / "real").mkdir(parents=True)
        (root / "real" / "leaf.txt").write_text("leaf\n", encoding="utf-8")
        os.symlink(root / "real", root / "linked")
        self.assertFalse(
            scratch_workspace._path_has_symlink_component(
                root / "real" / "leaf.txt", root
            )
        )
        self.assertTrue(
            scratch_workspace._path_has_symlink_component(
                root / "linked" / "leaf.txt", root
            )
        )
        self.assertTrue(scratch_workspace._path_has_symlink_component(root, root))
        self.assertTrue(
            scratch_workspace._path_has_symlink_component(
                self.temp_root / "elsewhere", root
            )
        )
        self.assertTrue(
            scratch_workspace._path_has_symlink_component(
                root / "absent" / "leaf.txt", root
            )
        )
        linked_root = self.temp_root / "linked-root"
        os.symlink(root, linked_root)
        self.assertTrue(
            scratch_workspace._path_has_symlink_component(
                linked_root / "real", linked_root
            )
        )
        file_root = self.temp_root / "file-root"
        file_root.write_text("not a directory\n", encoding="utf-8")
        self.assertTrue(
            scratch_workspace._path_has_symlink_component(file_root / "leaf", file_root)
        )
        self.assertTrue(
            scratch_workspace._path_has_symlink_component(
                self.temp_root / "absent-root" / "leaf",
                self.temp_root / "absent-root",
            )
        )

    def test_managed_root_issue_names_each_hostile_prefix(self) -> None:
        """The classifier returns one exact word per hostile shape, else None."""
        directory = self.temp_root / "prefix"
        directory.mkdir()
        self.assertIsNone(scratch_workspace._managed_root_issue(directory))
        self.assertIsNone(
            scratch_workspace._managed_root_issue(self.temp_root / "absent")
        )
        link = self.temp_root / "prefix-link"
        os.symlink(directory, link)
        self.assertEqual(
            scratch_workspace._managed_root_issue(link), "managed-root-symlink"
        )
        regular = self.temp_root / "prefix-file"
        regular.write_text("not a directory\n", encoding="utf-8")
        self.assertEqual(
            scratch_workspace._managed_root_issue(regular),
            "managed-root-not-directory",
        )
        with mock.patch.object(
            scratch_workspace.os, "lstat", side_effect=PermissionError(13)
        ):
            self.assertEqual(
                scratch_workspace._managed_root_issue(directory),
                "managed-root-unreadable",
            )

    def test_direct_paths_reads_one_prefix_and_never_follows_it(self) -> None:
        """A sorted child tuple for a real prefix; an empty tuple for every other shape."""
        root = self.temp_root / "direct"
        root.mkdir()
        (root / "b").mkdir()
        (root / "a").write_text("a\n", encoding="utf-8")
        self.assertEqual(
            [path.name for path in scratch_workspace._direct_paths(root)], ["a", "b"]
        )
        self.assertEqual(scratch_workspace._direct_paths(self.temp_root / "gone"), ())
        link = self.temp_root / "direct-link"
        os.symlink(root, link)
        self.assertEqual(scratch_workspace._direct_paths(link), ())
        regular = self.temp_root / "direct-file"
        regular.write_text("x\n", encoding="utf-8")
        self.assertEqual(scratch_workspace._direct_paths(regular), ())
        with mock.patch.object(
            scratch_workspace.os, "scandir", side_effect=PermissionError(13)
        ):
            self.assertEqual(scratch_workspace._direct_paths(root), ())

    def test_path_metadata_counts_bytes_and_flags_an_unreadable_subtree(self) -> None:
        """A vanished entry counts zero; an unreadable one sets the failure flag."""
        root = self.temp_root / "measure"
        root.mkdir()
        (root / "leaf.txt").write_bytes(b"0123456789")
        logical, allocated, failed = scratch_workspace._path_metadata(root)
        self.assertGreaterEqual(logical, 10)
        self.assertIsNotNone(allocated)
        self.assertFalse(failed)
        with mock.patch.object(
            scratch_workspace.os, "scandir", side_effect=PermissionError(13)
        ):
            _, _, scandir_failed = scratch_workspace._path_metadata(root)
        self.assertTrue(scandir_failed)
        with mock.patch.object(
            scratch_workspace.os, "lstat", side_effect=PermissionError(13)
        ):
            unreadable_logical, _, lstat_failed = scratch_workspace._path_metadata(root)
        self.assertEqual(unreadable_logical, 0)
        self.assertTrue(lstat_failed)
        with mock.patch.object(
            scratch_workspace.os, "lstat", side_effect=FileNotFoundError(2)
        ):
            vanished_logical, _, vanished_failed = scratch_workspace._path_metadata(
                root
            )
        self.assertEqual(vanished_logical, 0)
        self.assertFalse(vanished_failed)

    def test_free_bytes_refuses_every_reader_that_cannot_prove_a_count(self) -> None:
        """A usable reader returns its integer; each unusable one names its refusal."""
        self.assertEqual(
            scratch_workspace._free_bytes(self.temp_root, lambda _p: (1, 2, 3)), 3
        )

        def raising(_path: Path) -> tuple[int, int, int]:
            raise OSError(5, "device is gone")

        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "free-space measurement failed"
        ):
            scratch_workspace._free_bytes(self.temp_root, raising)
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "free-space measurement failed"
        ):
            scratch_workspace._free_bytes(self.temp_root, lambda _p: (1, 2))
        for unusable in ((1, 2, True), (1, 2, -1), (1, 2, "3")):
            with self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "non-negative integer"
            ):
                scratch_workspace._free_bytes(
                    self.temp_root, lambda _p, value=unusable: value
                )

    def test_child_argv_validation_names_each_refused_shape(self) -> None:
        """An admitted argv comes back as a tuple; every refusal names its reason."""
        self.assertEqual(
            _ScratchWorkspace._validate_child_command(["python3", "-c", "pass"]),
            ("python3", "-c", "pass"),
        )
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "non-empty argv"):
            _ScratchWorkspace._validate_child_command([])
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "may not contain NUL"):
            _ScratchWorkspace._validate_child_command(["python3", "-c", "pa\x00ss"])
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "shell child execution"
        ):
            _ScratchWorkspace._validate_child_command(["/bin/sh", "-c", "true"])

    def _derivation_git(
        self, changed: str, untracked: str = ""
    ) -> Callable[..., subprocess.CompletedProcess[str]]:
        """Answer the derivation's two reads and refuse any other Git call.

        No real Git output can carry a `.git` component or an absolute path, so
        the unsafe leaf the branch exists for cannot be produced by the source
        repository.  Only these two reads are stubbed; every leaf rule the branch
        depends on is still the module's own code deciding.
        """

        def fake_git(
            source_root: Path, args: Sequence[str], **_kwargs: object
        ) -> subprocess.CompletedProcess[str]:
            self.assertEqual(source_root, self.identity.source_root)
            if args[0] == "diff":
                return subprocess.CompletedProcess(["git"], 0, changed, "")
            self.assertEqual(args[0], "ls-files")
            return subprocess.CompletedProcess(["git"], 0, untracked, "")

        return fake_git

    def test_a_derived_overlay_path_the_leaf_rules_reject_is_named(self) -> None:
        """The unsafe branch is the only term that changes this derivation's result."""
        with mock.patch.object(
            scratch_workspace, "_run_git", self._derivation_git("tracked.txt\0")
        ):
            self.assertEqual(
                scratch_workspace._derive_diff_overlay_paths(self.identity, "HEAD"),
                (Path("tracked.txt"),),
            )
        with (
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                self._derivation_git("tracked.txt\0", ".git/config\0"),
            ),
            self.assertRaises(ScratchWorkspaceSafetyError) as raised,
        ):
            scratch_workspace._derive_diff_overlay_paths(self.identity, "HEAD")
        self.assertEqual(
            str(raised.exception),
            "--overlay-from-diff derived unsafe overlay paths: .git/config",
        )

    def test_owner_directory_access_is_restored_on_directories_alone(self) -> None:
        """The narrow repair adds owner bits to real directories and nothing else."""
        lease = self.temp_root / "lease"
        inner = lease / "inner"
        inner.mkdir(parents=True)
        leaf = inner / "leaf.txt"
        leaf.write_text("leaf\n", encoding="utf-8")
        link = lease / "link-to-inner"
        link.symlink_to(inner)
        leaf.chmod(0o400)
        inner.chmod(0o000)
        lease.chmod(0o500)
        try:
            scratch_workspace._restore_owner_directory_access(lease)
            for directory in (lease, inner):
                self.assertEqual(
                    stat.S_IMODE(directory.lstat().st_mode) & 0o700,
                    0o700,
                    f"{directory} kept a mode its own owner cannot clean",
                )
            self.assertEqual(stat.S_IMODE(leaf.lstat().st_mode), 0o400)
            self.assertTrue(link.is_symlink())
            self.assertEqual(os.readlink(link), os.fspath(inner))
        finally:
            for directory in (lease, inner):
                with contextlib.suppress(OSError):
                    directory.chmod(0o700)

    def test_registry_lock_holders_names_leases_or_refuses_to_claim(self) -> None:
        """The refusal hint reports live leases, no lease, or an unreadable registry."""
        self.assertEqual(
            scratch_workspace._registry_lock_holders(self.identity),
            "no live managed lease for this repository holds it",
        )
        lease = self._lease()
        records = (
            scratch_workspace.WorktreeRecord(
                path=self.temp_root / "held",
                head=self.base_sha,
                locked_reason=lease.to_reason(),
                fields={},
            ),
            scratch_workspace.WorktreeRecord(
                path=self.temp_root / "foreign",
                head=self.base_sha,
                locked_reason=self._foreign_lease().to_reason(),
                fields={},
            ),
            scratch_workspace.WorktreeRecord(
                path=self.temp_root / "unlocked",
                head=self.base_sha,
                locked_reason=None,
                fields={},
            ),
        )
        with mock.patch.object(
            scratch_workspace, "list_worktree_records", return_value=records
        ):
            reported = scratch_workspace._registry_lock_holders(self.identity)
        self.assertTrue(
            reported.startswith("live managed leases: worker:helper (pid 4242, "),
            reported,
        )
        self.assertNotIn("worker:foreign", reported)
        with mock.patch.object(
            scratch_workspace,
            "list_worktree_records",
            side_effect=ScratchWorkspaceError("registry unreadable"),
        ):
            self.assertEqual(
                scratch_workspace._registry_lock_holders(self.identity),
                "the live managed leases could not be read (registry unreadable)",
            )

    def test_lease_state_reports_unprovable_rather_than_reclaimable(self) -> None:
        """A PID this process may not signal is never classified as stale."""
        lease = self._lease(pid=os.getpid())
        with mock.patch.object(
            scratch_workspace.os, "kill", side_effect=PermissionError(1)
        ):
            self.assertEqual(scratch_workspace._lease_state(lease), "unprovable")
        with mock.patch.object(
            scratch_workspace.os, "kill", side_effect=ProcessLookupError(3)
        ):
            self.assertEqual(scratch_workspace._lease_state(lease), "stale")
        with mock.patch.object(scratch_workspace.os, "kill", return_value=None):
            self.assertEqual(scratch_workspace._lease_state(lease), "unprovable")

    def test_non_darwin_start_identity_falls_back_to_the_process_table(self) -> None:
        """Without a readable proc record the reader answers from `ps`, or not at all."""
        stat_fields = ["S", *(str(index) for index in range(1, 19)), "991122"]
        with mock.patch.object(scratch_workspace.sys, "platform", "linux"):
            observed = scratch_workspace._process_start_identity(os.getpid())
            self.assertIsNotNone(observed)
            assert observed is not None
            self.assertTrue(
                observed.startswith(("proc-start:", "ps-lstart:")), observed
            )
            with (
                mock.patch.object(
                    scratch_workspace.Path, "read_text", side_effect=OSError("no /proc")
                ),
                mock.patch.object(
                    scratch_workspace.subprocess,
                    "run",
                    side_effect=subprocess.TimeoutExpired(["ps"], 1.0),
                ),
            ):
                self.assertIsNone(
                    scratch_workspace._process_start_identity(os.getpid())
                )
            with mock.patch.object(
                scratch_workspace.Path,
                "read_text",
                return_value="17 (a b) " + " ".join(stat_fields) + "\n",
            ):
                self.assertEqual(
                    scratch_workspace._process_start_identity(17),
                    "proc-start:991122",
                )

    def test_missing_overlay_index_state_separates_sparse_from_absent(self) -> None:
        """Skip-worktree answers True, an ordinary path False, an ambiguous row refuses."""
        self.assertFalse(
            scratch_workspace._missing_path_is_skip_worktree(
                self.identity.source_root, Path("untracked.txt")
            )
        )
        self.assertFalse(
            scratch_workspace._missing_path_is_skip_worktree(
                self.identity.source_root, Path("tracked.txt")
            )
        )
        self._git(
            "-C", self.repository, "update-index", "--skip-worktree", "sparse.txt"
        )
        self.assertTrue(
            scratch_workspace._missing_path_is_skip_worktree(
                self.identity.source_root, Path("sparse.txt")
            )
        )
        with (
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                return_value=subprocess.CompletedProcess(
                    ["git"], 0, stdout=b"H one\x00H two\x00", stderr=b""
                ),
            ),
            self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "cannot prove index state"
            ),
        ):
            scratch_workspace._missing_path_is_skip_worktree(
                self.identity.source_root, Path("sparse.txt")
            )

    def test_virtual_input_topology_names_every_unreproducible_structure(self) -> None:
        """Safe targets come back; each collision or pinned-parent clash refuses."""
        entries = {
            Path("nested/leaf.txt"): scratch_workspace._PinnedTreeEntry(
                kind="blob", object_sha="0" * 40, mode="100644"
            )
        }
        self.assertEqual(
            scratch_workspace._validate_virtual_input_topology(
                (Path("spec.json"),),
                ["target.txt", "../escape"],
                {},
                frozenset(),
            ),
            (Path("target.txt"),),
        )
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "declared spec/overlay paths"
        ):
            scratch_workspace._validate_virtual_input_topology(
                (Path("a"), Path("a/b")), [], {}, frozenset()
            )
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "probe target and declared input paths"
        ):
            scratch_workspace._validate_virtual_input_topology(
                (Path("a/b"),), ["a"], {}, frozenset()
            )
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "would replace a pinned directory"
        ):
            scratch_workspace._validate_virtual_input_topology(
                (Path("nested"),), [], {}, frozenset({Path("nested")})
            )
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "crosses a pinned non-directory parent"
        ):
            scratch_workspace._validate_virtual_input_topology(
                (Path("nested/leaf.txt/deeper"),), [], entries, frozenset()
            )

    def test_overlay_snapshot_materialization_reproduces_or_refuses(self) -> None:
        """A symlink and a deletion land exactly; a directory and a bad kind refuse."""
        root = self.temp_root / "materialize"
        root.mkdir()
        link = root / "link"
        scratch_workspace._copy_overlay_snapshot(
            scratch_workspace._OverlaySnapshot(
                Path("link"), "symlink", b"targets/value.txt", None, None, None
            ),
            link,
        )
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(link), "targets/value.txt")
        doomed = root / "doomed.txt"
        doomed.write_text("gone\n", encoding="utf-8")
        scratch_workspace._copy_overlay_snapshot(
            scratch_workspace._OverlaySnapshot(
                Path("doomed.txt"), "missing", b"", None, None, None
            ),
            doomed,
        )
        self.assertFalse(doomed.exists())
        scratch_workspace._copy_overlay_snapshot(
            scratch_workspace._OverlaySnapshot(
                Path("doomed.txt"), "missing", b"", None, None, None
            ),
            doomed,
        )
        directory = root / "directory"
        directory.mkdir()
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "recursively replace an overlay directory"
        ):
            scratch_workspace._copy_overlay_snapshot(
                scratch_workspace._OverlaySnapshot(
                    Path("directory"), "regular", b"x", 0o644, None, None
                ),
                directory,
            )
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "unsupported admitted overlay snapshot kind"
        ):
            scratch_workspace._copy_overlay_snapshot(
                scratch_workspace._OverlaySnapshot(
                    Path("fifo"), "fifo", b"", None, None, None
                ),
                root / "fifo",
            )

    def test_declared_overlay_snapshots_carry_a_symlink_target(self) -> None:
        """A declared symlink leaf is snapshotted as its target bytes, never followed."""
        snapshots, estimate = scratch_workspace._snapshot_declared_overlays(
            self.identity.source_root,
            (Path("link.txt"), Path("tracked.txt")),
            self.temp_root,
        )
        by_path = {snapshot.relative: snapshot for snapshot in snapshots}
        self.assertEqual(by_path[Path("link.txt")].kind, "symlink")
        self.assertEqual(by_path[Path("link.txt")].data, b"tracked.txt")
        self.assertEqual(by_path[Path("tracked.txt")].kind, "regular")
        self.assertGreater(estimate.logical_bytes, 0)
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "must not contain duplicates"
        ):
            scratch_workspace._snapshot_declared_overlays(
                self.identity.source_root,
                (Path("tracked.txt"), Path("tracked.txt")),
                self.temp_root,
            )
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "required regular inputs"
        ):
            scratch_workspace._snapshot_declared_overlays(
                self.identity.source_root,
                (Path("tracked.txt"),),
                self.temp_root,
                required_regular_paths=frozenset({Path("spec.json")}),
            )
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "must not be a symlink"
        ):
            scratch_workspace._snapshot_declared_overlays(
                self.identity.source_root,
                (Path("link.txt"),),
                self.temp_root,
                required_regular_paths=frozenset({Path("link.txt")}),
            )

    def test_directory_overlay_snapshot_copies_and_resets_only_its_tree(self) -> None:
        library = self.repository / "lib"
        library.mkdir()
        (library / "pinned.txt").write_bytes(b"keep this pinned sibling\n")
        self._git("-C", self.repository, "add", "lib/pinned.txt")
        self._git("-C", self.repository, "commit", "-qm", "pinned sibling")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()
        vendor = library / "vendor"
        (vendor / "bin").mkdir(parents=True)
        tool = vendor / "bin" / "tool"
        tool.write_bytes(b"vendor tool bytes\n")
        tool.chmod(0o755)
        (vendor / "bin").chmod(0o750)
        os.symlink("bin/tool", vendor / "current")
        source_bytes = tool.read_bytes()

        snapshots, estimate = scratch_workspace._snapshot_declared_overlays(
            self.identity.source_root,
            (Path("lib/vendor"),),
            self.temp_root,
        )
        snapshot = snapshots[0]
        entries = {entry.relative.as_posix(): entry for entry in snapshot.entries}
        unit = scratch_workspace._allocation_unit(self.temp_root)
        entry_count = sum(
            entry.kind in {"directory", "symlink"} for entry in snapshot.entries
        )
        expected_logical = len(source_bytes) + len(b"bin/tool") + entry_count + 1
        expected_allocated = (
            scratch_workspace._round_allocation(len(source_bytes), unit)
            + scratch_workspace._round_allocation(len(b"bin/tool"), unit)
            + entry_count * unit
            + unit
        )
        self.assertEqual(snapshot.kind, "directory-tree")
        self.assertEqual(entries["bin"].kind, "directory")
        self.assertEqual(entries["bin/tool"].data, source_bytes)
        self.assertEqual(entries["bin/tool"].mode, 0o755)
        self.assertEqual(entries["bin"].mode, 0o750)
        self.assertEqual(entries["current"].kind, "symlink")
        self.assertEqual(entries["current"].data, b"bin/tool")
        self.assertEqual(estimate.logical_bytes, expected_logical)
        self.assertEqual(estimate.allocated_bytes, expected_allocated)

        destination = self.temp_root / "copied vendor"
        destination.parent.mkdir(parents=True, exist_ok=True)
        scratch_workspace._copy_overlay_snapshot(snapshot, destination)
        copied_tool = destination / "bin/tool"
        self.assertEqual(copied_tool.read_bytes(), source_bytes)
        self.assertEqual(stat.S_IMODE(copied_tool.stat().st_mode), 0o755)
        self.assertEqual(stat.S_IMODE((destination / "bin").stat().st_mode), 0o750)
        self.assertEqual(os.readlink(destination / "current"), "bin/tool")
        self.assertFalse(os.path.samefile(tool, copied_tool))

        with ScratchWorkspace(
            self.repository,
            "worker:directory-overlay-reset",
            ref=self.base_sha,
            temporary_root=self.temp_root,
            owned_paths=("lib/vendor",),
        ) as workspace:
            checkout = workspace.prepare(("lib/vendor",))
            copied = checkout / "lib/vendor"
            self.assertEqual((copied / "bin/tool").read_bytes(), source_bytes)
            self.assertEqual(
                (checkout / "lib/pinned.txt").read_bytes(),
                b"keep this pinned sibling\n",
            )
            (copied / "extra.txt").write_bytes(b"remove on reset\n")
            (copied / "bin/tool").write_bytes(b"mutated copy\n")
            workspace.prepare(("lib/vendor",))
            self.assertEqual((copied / "bin/tool").read_bytes(), source_bytes)
            self.assertFalse((copied / "extra.txt").exists())
            self.assertEqual(
                (checkout / "lib/pinned.txt").read_bytes(),
                b"keep this pinned sibling\n",
            )
        self.assertEqual(tool.read_bytes(), source_bytes)

    def test_directory_overlay_snapshot_refuses_unsafe_or_unmeasurable_trees(
        self,
    ) -> None:
        tree = self.repository / "unsafe-tree"
        tree.mkdir()
        (tree / "file.txt").write_bytes(b"safe\n")
        outside = self.temp_root / "outside.txt"
        outside.write_bytes(b"outside\n")
        cases = (
            (
                "absolute-link",
                lambda: os.symlink(outside, tree / "link"),
                "absolute symlink",
            ),
            (
                "escaping-link",
                lambda: os.symlink("../../outside.txt", tree / "link"),
                "escaping symlink",
            ),
        )
        for name, prepare, expected in cases:
            with self.subTest(case=name):
                (tree / "link").unlink(missing_ok=True)
                prepare()
                with self.assertRaisesRegex(ScratchWorkspaceSafetyError, expected):
                    scratch_workspace._snapshot_declared_overlays(
                        self.identity.source_root,
                        (Path("unsafe-tree"),),
                        self.temp_root,
                    )
        (tree / "link").unlink(missing_ok=True)
        os.symlink(".", tree / "a")
        os.symlink("a/../outside.txt", tree / "link")
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "escaping symlink"):
            scratch_workspace._snapshot_declared_overlays(
                self.identity.source_root,
                (Path("unsafe-tree"),),
                self.temp_root,
            )
        (tree / "a").unlink()
        (tree / "link").unlink()
        (tree / "inside").mkdir()
        (tree / "inside" / "target.txt").write_bytes(b"inside\n")
        os.symlink("inside", tree / "a")
        os.symlink("a/target.txt", tree / "link")
        snapshots, _ = scratch_workspace._snapshot_declared_overlays(
            self.identity.source_root,
            (Path("unsafe-tree"),),
            self.temp_root,
        )
        links = {
            entry.relative.as_posix()
            for entry in snapshots[0].entries
            if entry.kind == "symlink"
        }
        self.assertEqual(links, {"a", "link"})
        (tree / "a").unlink()
        (tree / "link").unlink()
        shutil.rmtree(tree / "inside")
        if hasattr(os, "mkfifo"):
            os.mkfifo(tree / "pipe")
            with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "special file"):
                scratch_workspace._snapshot_declared_overlays(
                    self.identity.source_root,
                    (Path("unsafe-tree"),),
                    self.temp_root,
                )
            (tree / "pipe").unlink()

        original_scandir = os.scandir

        def changed_after_scan(path: str | os.PathLike[str]) -> object:
            iterator = original_scandir(path)
            if Path(path).resolve() == tree.resolve():
                (tree / "late.txt").write_bytes(b"changed during snapshot\n")
            return iterator

        with (
            mock.patch.object(
                scratch_workspace.os, "scandir", side_effect=changed_after_scan
            ),
            self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "changed during snapshot"
            ),
        ):
            scratch_workspace._snapshot_declared_overlays(
                self.identity.source_root,
                (Path("unsafe-tree"),),
                self.temp_root,
            )

        (tree / "late.txt").unlink(missing_ok=True)
        with (
            mock.patch.object(
                scratch_workspace.os,
                "scandir",
                side_effect=PermissionError("fixture unreadable directory"),
            ),
            self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "cannot read directory overlay entries"
            ),
        ):
            scratch_workspace._snapshot_declared_overlays(
                self.identity.source_root,
                (Path("unsafe-tree"),),
                self.temp_root,
            )

        original_open = os.open

        def unreadable_file(
            path: str | os.PathLike[str], flags: int, *args: object, **kwargs: object
        ) -> int:
            if Path(path).resolve() == (tree / "file.txt").resolve():
                raise PermissionError("fixture unreadable file")
            return original_open(path, flags, *args, **kwargs)

        with (
            mock.patch.object(
                scratch_workspace.os, "open", side_effect=unreadable_file
            ),
            self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "cannot read directory overlay file"
            ),
        ):
            scratch_workspace._snapshot_declared_overlays(
                self.identity.source_root,
                (Path("unsafe-tree"),),
                self.temp_root,
            )

    def test_owner_closeout_evidence_states_what_it_could_not_prove(self) -> None:
        """An unproven closeout is never clean and carries its error verbatim."""
        unproven = scratch_workspace._unproven_owner_closeout(
            "worker:helper", "resolve failed"
        )
        self.assertFalse(unproven.clean)
        self.assertEqual(unproven.proof_error, "resolve failed")
        self.assertIsNone(unproven.path)
        self.assertIs(unproven.as_dict()["clean"], False)
        unallocated = scratch_workspace._unallocated_owner_closeout(
            self.identity, "worker:helper", self.temp_root
        )
        self.assertTrue(unallocated.clean)
        self.assertTrue(unallocated.lease_absent)
        self.assertTrue(unallocated.path_absent)
        self.assertIn("worker", os.fspath(unallocated.path or ""))

    def test_git_input_helper_reports_the_failing_command(self) -> None:
        """A non-zero plumbing query raises with its exit code and stderr text."""
        completed = scratch_workspace._run_git_input(
            self.identity.source_root, ["hash-object", "-t", "blob", "--stdin"], b"x\n"
        )
        self.assertEqual(len(completed.stdout.strip()), 40)
        with self.assertRaisesRegex(ScratchWorkspaceError, "Git command failed"):
            scratch_workspace._run_git_input(
                self.identity.source_root,
                ["hash-object", "-t", "not-a-type", "--stdin"],
                b"x\n",
            )

    def test_checkout_config_values_refuses_an_ambiguous_reading(self) -> None:
        """An empty recorded value is ambiguous rather than silently absent."""
        self.assertEqual(
            scratch_workspace._checkout_config_values(self.identity, "core.autocrlf"),
            (),
        )
        self._git("-C", self.repository, "config", "core.eol", "lf")
        self.assertEqual(
            scratch_workspace._checkout_config_values(self.identity, "core.eol"),
            (b"lf",),
        )
        with (
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                return_value=subprocess.CompletedProcess(
                    ["git"], 0, stdout=b"\x00", stderr=b""
                ),
            ),
            self.assertRaisesRegex(ScratchWorkspaceSafetyError, "was ambiguous"),
        ):
            scratch_workspace._checkout_config_values(self.identity, "core.eol")
        with (
            mock.patch.object(
                scratch_workspace,
                "_run_git",
                return_value=subprocess.CompletedProcess(
                    ["git"], 2, stdout=b"", stderr=b"bad config line"
                ),
            ),
            self.assertRaisesRegex(
                ScratchWorkspaceSafetyError, "cannot prove checkout configuration"
            ),
        ):
            scratch_workspace._checkout_config_values(self.identity, "core.eol")


# Each fact separately, so hollowing out any one of them reddens by name rather than
# leaving a shorter note that still mentions sockets.
SOCKET_LENGTH_NOTE_PARTS = (
    "sun_path",
    "104 bytes",
    "111 B",
    "194 B",
    "213 B",
    ".scratch-child-tmp",
    "HOME",
    "relative",
)


def sandbox_profile_socket_note() -> str:
    """The module docstring that follows the child sandbox profile, or ``""``.

    Read structurally rather than by substring: the note is only where a reader of
    the profile will meet it if it is the string expression immediately after the
    `_CHILD_SANDBOX_PROFILE` assignment, which is where the card put it. A copy that
    drifted to the bottom of the module answers a question nobody asks there.
    """

    source = Path(scratch_workspace.__file__).resolve().read_text(encoding="utf-8")
    body = ast.parse(source).body
    for index, node in enumerate(body[:-1]):
        targets = getattr(node, "targets", [])
        if not any(
            isinstance(target, ast.Name) and target.id == "_CHILD_SANDBOX_PROFILE"
            for target in targets
        ):
            continue
        following = body[index + 1]
        if isinstance(following, ast.Expr) and isinstance(
            following.value, ast.Constant
        ):
            value = following.value.value
            return value if isinstance(value, str) else ""
        return ""
    return ""


def sandbox_profile_socket_note_defects(note: str) -> list[str]:
    """IMPL-4 / OP-04 — every measured fact the profile's socket note fails to carry.

    `sun_path` is the one limit a probed fixture cannot negotiate with, and nothing
    beside the profile said so: two rounds of socket-fixture repair each measured the
    lengths again from scratch and each chose a root the next round had to undo.
    """

    return [
        f"references/scratch_workspace.py's sandbox-profile note omits {part!r}"
        for part in SOCKET_LENGTH_NOTE_PARTS
        if part not in note
    ]


@test_level(E2E_LEVEL)
class SandboxProfileSocketNoteTests(unittest.TestCase):
    """IMPL-4 — the measured `sun_path` lengths are recorded beside the profile."""

    def test_the_note_sits_beside_the_profile_and_carries_every_measured_fact(
        self,
    ) -> None:
        note = sandbox_profile_socket_note()
        self.assertTrue(note, "no docstring follows the _CHILD_SANDBOX_PROFILE binding")
        self.assertEqual(sandbox_profile_socket_note_defects(note), [])

    def test_a_note_missing_a_measured_fact_is_named(self) -> None:
        defects = sandbox_profile_socket_note_defects("sockets are hard")
        self.assertEqual(len(defects), len(SOCKET_LENGTH_NOTE_PARTS))
        self.assertTrue(
            all("references/scratch_workspace.py" in defect for defect in defects)
        )

    def test_the_profile_itself_is_unchanged_by_the_note(self) -> None:
        # The note is a sibling statement, never profile text: a rule reads the
        # profile for its own literals and must not meet prose there.
        self.assertNotIn("sun_path", scratch_workspace._CHILD_SANDBOX_PROFILE)
        self.assertIn(
            '(allow file-write* (subpath (param "WRITABLE_ROOT")))',
            scratch_workspace._CHILD_SANDBOX_PROFILE,
        )


if __name__ == "__main__":
    unittest.main()
