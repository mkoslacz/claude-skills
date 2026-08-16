"""Behavioral contracts for the Git-registry-owned mutation-probe workspace.

Each test creates a disposable repository.  The fixtures intentionally exercise Git and
the filesystem rather than inspecting instruction phrases: a linked worktree must behave
correctly when source configuration disables symlink checkout, when a process is killed,
and when unrelated temporary data sits beside the toolkit's exact managed prefix.
"""

from __future__ import annotations

import contextlib
from collections.abc import Callable
import io
import json
import os
from pathlib import Path
import shutil
import shlex
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from references import scratch_workspace
from references.scratch_workspace import (
    CapacityLimits,
    Lease,
    ScratchWorkspace as _ScratchWorkspace,
    ScratchWorkspaceError,
    ScratchWorkspaceSafetyError,
    audit_workspace,
    main,
    managed_root_for,
    recover_stale_workspaces,
    resolve_repository,
)


_TEST_CAPACITY = CapacityLimits(
    max_live_owners=32,
    max_managed_bytes=1 << 40,
    min_free_bytes=1,
)


class ScratchWorkspace(_ScratchWorkspace):
    """Keep legacy lifecycle cases focused while production requires explicit limits."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        kwargs.setdefault("capacity_limits", _TEST_CAPACITY)
        super().__init__(*args, **kwargs)  # type: ignore[arg-type]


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
        """Model Git's observed refusal while checkout-local metadata remains."""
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
        self, owner: str = "worker:crashed", *, add_host_metadata: bool = False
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
) as workspace:
    path = workspace.prepare()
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
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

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
                    "core.symlinks=true",
                    "worktree",
                    "add",
                ),
                [command[:8] for command in materializations],
            )
            self.assertGreaterEqual(
                sum(
                    command[:8]
                    == (
                        "-c",
                        f"core.hooksPath={os.devnull}",
                        "-c",
                        f"core.attributesFile={os.devnull}",
                        "-c",
                        "core.symlinks=true",
                        "reset",
                        "--hard",
                    )
                    for command in materializations
                ),
                2,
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
        root = managed_root_for(identity, self.platform_temp)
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
        self._add_fixture_worktree(
            scratch_workspace._owner_path_name("worker:live"), live_reason
        )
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
        self._add_fixture_worktree("unlocked", None)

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


if __name__ == "__main__":
    unittest.main()
