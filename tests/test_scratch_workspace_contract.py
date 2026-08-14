"""Behavioral contracts for the Git-registry-owned mutation-probe workspace.

Each test creates a disposable repository.  The fixtures intentionally exercise Git and
the filesystem rather than inspecting instruction phrases: a linked worktree must behave
correctly when source configuration disables symlink checkout, when a process is killed,
and when unrelated temporary data sits beside the toolkit's exact managed prefix.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

from references import scratch_workspace
from references.scratch_workspace import (
    Lease,
    ScratchWorkspace,
    ScratchWorkspaceError,
    ScratchWorkspaceSafetyError,
    audit_workspace,
    main,
    managed_root_for,
    recover_stale_workspaces,
    resolve_repository,
)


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

    def _crash_owner(
        self, owner: str = "worker:crashed"
    ) -> subprocess.CompletedProcess[str]:
        script = """
from pathlib import Path
import os
import signal
import sys
from references.scratch_workspace import ScratchWorkspace

with ScratchWorkspace(Path(sys.argv[1]), sys.argv[2], ref=sys.argv[3], temporary_root=Path(sys.argv[4])) as workspace:
    workspace.prepare()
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
                ("-c", "core.symlinks=true", "worktree", "add"),
                [command[:4] for command in materializations],
            )
            self.assertGreaterEqual(
                sum(
                    command[:4] == ("-c", "core.symlinks=true", "reset", "--hard")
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

    def test_managed_context_closes_standalone_operations_and_guards_git_admin(
        self,
    ) -> None:
        """A standalone operation closes, and argv cannot proxy a Git-admin command."""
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
        with self.assertRaises(ScratchWorkspaceSafetyError):
            indirect.run(
                (
                    sys.executable,
                    "-c",
                    "import subprocess; subprocess.run(['git', 'config', '--local', "
                    "'core.symlinks', 'true'], check=True)",
                )
            )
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

        threads = [
            threading.Thread(target=same_owner_worker, args=(workspace,))
            for workspace in same_owner
        ]
        for thread in threads:
            thread.start()
        try:
            self.assertTrue(attempts_done.wait(timeout=30), errors)
            self.assertEqual(len(successes), 1, errors)
            self.assertEqual(len(errors), 1)
            self.assertIsInstance(errors[0], ScratchWorkspaceError)
            live = audit_workspace(self.repository, temporary_root=self.platform_temp)
            self.assertTrue(live.is_ok(), live.as_dict())
            self.assertEqual(live.managed_registered_count, 1)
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
        self._add_fixture_worktree("live", live_reason)
        reused_reason = Lease(
            identity.value,
            "worker:pid-reused",
            os.getpid(),
            "definitely-not-this-process",
            "b" * 32,
            self.base_sha,
        ).to_reason()
        self._add_fixture_worktree("pid-reused", reused_reason)
        self._add_fixture_worktree("malformed", "not-a-toolkit-lease")
        self._add_fixture_worktree("unlocked", None)

        escaped_target = self.temp_root / "outside-managed-root"
        escaped_target.mkdir()
        (escaped_target / "keep.txt").write_text("outside target\n", encoding="utf-8")
        escaped = self._add_fixture_worktree(
            "symlink-escape",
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

        before = {
            "legacy": self._tree_snapshot(legacy_probe),
            "claude": self._tree_snapshot(claude_501),
            "unregistered": self._tree_snapshot(unregistered),
            "escaped_target": self._tree_snapshot(escaped_target),
        }
        report = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(len(report.reclaimed), 1, report)
        self.assertGreaterEqual(len(report.preserved), 5, report)
        self.assertEqual(self._tree_snapshot(legacy_probe), before["legacy"])
        self.assertEqual(self._tree_snapshot(claude_501), before["claude"])
        self.assertEqual(self._tree_snapshot(unregistered), before["unregistered"])
        self.assertEqual(self._tree_snapshot(escaped_target), before["escaped_target"])
        self.assertTrue(escaped.is_symlink())

        audit = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertFalse(audit.is_ok(), audit.as_dict())
        self.assertTrue(any("unregistered-path" in item for item in audit.violations))
        self.assertTrue(any("unprovable" in item for item in audit.violations))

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
        with self.assertRaises(ScratchWorkspaceError):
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
from references.scratch_workspace import ScratchWorkspace

with ScratchWorkspace(Path(sys.argv[1]), 'worker:signal', ref=sys.argv[2], temporary_root=Path(sys.argv[3])) as workspace:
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
