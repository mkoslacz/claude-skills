"""Behavioral contracts for the managed mutation-probe workspace."""

from __future__ import annotations

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from references import scratch_workspace as scratch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class ScratchWorkspaceContractTests(unittest.TestCase):
    """Measure clone ownership and filesystem state, not reassuring prose."""

    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.temporary_root = Path(self.temporary_directory.name)
        self.temporary_root.chmod(0o700)
        self.source = self.temporary_root / "source repo-ź"
        self._make_repository(self.source)
        self.head = self._git(self.source, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def _git(self, directory: Path, *arguments: str) -> str:
        result = subprocess.run(
            ["git", "-C", str(directory), *arguments],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def _make_repository(self, path: Path) -> None:
        path.mkdir(parents=True)
        self._git(path, "init")
        self._git(path, "config", "user.email", "scratch@example.test")
        self._git(path, "config", "user.name", "Scratch test")
        (path / "tracked.txt").write_text("base\n", encoding="utf-8")
        (path / "references").mkdir()
        (path / "references" / "contract.txt").write_text("shared\n", encoding="utf-8")
        skill = path / "sample-skill"
        skill.mkdir()
        os.symlink("../references", skill / "references")
        self._git(path, "add", ".")
        self._git(path, "commit", "-m", "fixture")

    def _repository_snapshot(self, path: Path) -> tuple[str, str, bytes, bytes]:
        """Capture the source artifacts a managed probe is forbidden to mutate."""

        raw_index = Path(self._git(path, "rev-parse", "--git-path", "index"))
        index = raw_index if raw_index.is_absolute() else path / raw_index
        return (
            self._git(path, "rev-parse", "HEAD"),
            self._git(path, "status", "--porcelain"),
            (path / "tracked.txt").read_bytes(),
            index.read_bytes(),
        )

    @property
    def managed_root(self) -> Path:
        return self.temporary_root.resolve() / scratch.MANAGED_ROOT_NAME

    def _workspace_entries(self) -> list[Path]:
        if not self.managed_root.exists():
            return []
        return sorted(self.managed_root.iterdir())

    def _assert_no_owned_workspace(self) -> None:
        self.assertEqual([], self._workspace_entries())

    def _marker_payload(
        self,
        workspace_name: str,
        *,
        source: Path | None = None,
        owner: str = "stale-owner",
        pid: int | None = None,
        process_identity: str | None = None,
    ) -> dict[str, object]:
        identity = scratch._resolve_repository_identity(source or self.source)
        candidate = self.managed_root / workspace_name
        checkout = candidate / scratch.CHECKOUT_NAME
        candidate.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not checkout.exists():
            checkout.mkdir(mode=0o700)
        checkout_status = checkout.stat()
        state = scratch._process_state(os.getpid())
        self.assertIsNotNone(state.identity)
        return {
            "format": scratch.FORMAT,
            "workspace_id": workspace_name,
            "lease_token": "a" * 32,
            "creator_principal": scratch._current_principal(),
            "source_repository": str(identity.root),
            "source_common_dir": str(identity.common_dir),
            "source_root_device": identity.root_device,
            "source_root_inode": identity.root_inode,
            "source_common_device": identity.common_device,
            "source_common_inode": identity.common_inode,
            "owner": owner,
            "pid": os.getpid() if pid is None else pid,
            "process_identity": state.identity
            if process_identity is None
            else process_identity,
            "base_ref": self._git(source or self.source, "rev-parse", "HEAD"),
            "checkout_device": checkout_status.st_dev,
            "checkout_inode": checkout_status.st_ino,
        }

    def _write_candidate(
        self,
        name: str,
        *,
        source: Path | None = None,
        marker: dict[str, object] | None = None,
    ) -> Path:
        self.managed_root.mkdir(mode=0o700, exist_ok=True)
        self.managed_root.chmod(0o700)
        candidate = self.managed_root / name
        candidate.mkdir(mode=0o700, exist_ok=True)
        (candidate / scratch.CHECKOUT_NAME).mkdir(mode=0o700, exist_ok=True)
        payload = marker or self._marker_payload(name, source=source)
        (candidate / scratch.LEASE_FILENAME).write_text(
            json.dumps(payload), encoding="utf-8"
        )
        return candidate

    def test_serial_probes_reuse_one_workspace(self) -> None:
        source_bytes = (self.source / "tracked.txt").read_bytes()
        source_status = self._git(self.source, "status", "--porcelain")
        owner = scratch.ScratchWorkspace(
            self.source,
            owner="start-impl:attempt-1:agent-1",
            ref="HEAD",
            temporary_root=self.temporary_root,
        )

        with mock.patch.object(
            owner, "_clone_exact_ref", wraps=owner._clone_exact_ref
        ) as clone_exact_ref:
            with owner:
                self.assertFalse(
                    self.managed_root.exists(), "no probe means no allocation"
                )
                with owner.operation() as checkout:
                    first_path = owner.workspace_path
                    (checkout / "tracked.txt").write_text("mutated\n", encoding="utf-8")
                    (checkout / "untracked.txt").write_text(
                        "remove me\n", encoding="utf-8"
                    )
                    self.assertTrue(
                        (checkout / "sample-skill" / "references").is_symlink()
                    )
                with owner.operation() as checkout:
                    second_path = owner.workspace_path
                    self.assertEqual(first_path, second_path)
                    self.assertEqual(
                        "base\n",
                        (checkout / "tracked.txt").read_text(encoding="utf-8"),
                    )
                    self.assertFalse((checkout / "untracked.txt").exists())
                self.assertEqual([first_path], self._workspace_entries())
            self.assertEqual(
                1,
                clone_exact_ref.call_count,
                "one serial owner must allocate exactly one local clone",
            )

        self._assert_no_owned_workspace()
        self.assertEqual(source_bytes, (self.source / "tracked.txt").read_bytes())
        self.assertEqual(source_status, self._git(self.source, "status", "--porcelain"))

    def test_a_shared_platform_temp_parent_can_hold_a_private_managed_root(
        self,
    ) -> None:
        """A normal mode-01777 `/tmp` parent is not itself the deletion boundary."""

        shared_parent = self.temporary_root / "shared-platform-temp"
        shared_parent.mkdir(mode=0o700)
        shared_parent.chmod(0o1777)
        try:
            with scratch.ScratchWorkspace(
                self.source,
                owner="shared-parent-owner",
                temporary_root=shared_parent,
            ) as workspace:
                self.assertTrue(workspace.checkout_path.exists())
                managed_root = shared_parent / scratch.MANAGED_ROOT_NAME
                self.assertEqual(0o700, managed_root.stat().st_mode & 0o777)
        finally:
            shared_parent.chmod(0o700)

    def test_parallel_owners_receive_distinct_workspaces(self) -> None:
        first = scratch.ScratchWorkspace(
            self.source,
            owner="start-impl:attempt-1:agent-1",
            temporary_root=self.temporary_root,
        )
        second = scratch.ScratchWorkspace(
            self.source,
            owner="start-impl:attempt-1:agent-2",
            temporary_root=self.temporary_root,
        )
        with first, second:
            self.assertNotEqual(first.checkout_path, second.checkout_path)
            self.assertEqual(2, len(self._workspace_entries()))
        self._assert_no_owned_workspace()

    def test_same_live_owner_cannot_allocate_a_second_workspace(self) -> None:
        first = scratch.ScratchWorkspace(
            self.source, owner="one-owner", temporary_root=self.temporary_root
        )
        second = scratch.ScratchWorkspace(
            self.source, owner="one-owner", temporary_root=self.temporary_root
        )
        with first, second:
            first_path = first.checkout_path
            with self.assertRaises(scratch.ScratchWorkspaceSafetyError):
                _ = second.checkout_path
            self.assertEqual([first_path.parent], self._workspace_entries())

    def test_owned_overlay_preserves_a_link_and_refuses_parent_escape(self) -> None:
        (self.source / "tracked.txt").write_text("uncommitted\n", encoding="utf-8")
        with scratch.ScratchWorkspace(
            self.source, owner="overlay-owner", temporary_root=self.temporary_root
        ) as workspace:
            with workspace.operation(
                copy_paths=("tracked.txt", "sample-skill/references")
            ) as checkout:
                self.assertEqual(
                    "uncommitted\n",
                    (checkout / "tracked.txt").read_text(encoding="utf-8"),
                )
                self.assertTrue((checkout / "sample-skill" / "references").is_symlink())
            with self.assertRaises(scratch.ScratchWorkspaceSafetyError):
                workspace.prepare(copy_paths=("../outside",))
        self._assert_no_owned_workspace()

    def test_overlay_refuses_git_administration_in_a_linked_worktree(self) -> None:
        """An owned overlay cannot turn the clone into the source worktree."""

        linked = self.temporary_root / "linked source worktree"
        self._git(self.source, "worktree", "add", "--detach", str(linked), "HEAD")
        before = self._repository_snapshot(linked)
        source_git_file = (linked / ".git").read_bytes()

        with (
            scratch.ScratchWorkspace(
                linked,
                owner="linked-worktree-overlay-owner",
                temporary_root=self.temporary_root,
            ) as workspace,
            self.assertRaises(scratch.ScratchWorkspaceSafetyError),
        ):
            workspace.prepare(copy_paths=(".git",))

        self.assertEqual(before, self._repository_snapshot(linked))
        self.assertEqual(source_git_file, (linked / ".git").read_bytes())
        self._assert_no_owned_workspace()

    @unittest.skipIf(os.name == "nt", "POSIX FIFOs provide the no-hang contract")
    def test_fifo_workspace_marker_is_preserved_without_blocking_recovery(self) -> None:
        candidate = self._write_candidate("workspace-marker-fifo")
        marker = candidate / scratch.LEASE_FILENAME
        marker.unlink()
        os.mkfifo(marker)

        started = time.monotonic()
        report = scratch.ScratchWorkspace.recover_stale(
            self.temporary_root, source=self.source
        )

        self.assertLess(time.monotonic() - started, 1)
        self.assertNotIn(candidate, report.reaped)
        self.assertTrue(marker.exists())

    @unittest.skipIf(os.name == "nt", "POSIX FIFOs provide the no-hang contract")
    def test_overlay_fifo_and_file_replacement_are_refused_without_hanging(
        self,
    ) -> None:
        fifo = self.source / "owned-fifo"
        os.mkfifo(fifo)
        with scratch.ScratchWorkspace(
            self.source,
            owner="overlay-fifo-owner",
            temporary_root=self.temporary_root,
        ) as workspace:
            _ = workspace.checkout_path
            started = time.monotonic()
            with self.assertRaises(scratch.ScratchWorkspaceSafetyError):
                workspace.prepare(copy_paths=("owned-fifo",))
            self.assertLess(time.monotonic() - started, 3)
        self._assert_no_owned_workspace()

        race = self.source / "race-file"
        race.write_text("regular before open\n", encoding="utf-8")
        script = r"""
import os
from pathlib import Path
import sys

sys.path.insert(0, sys.argv[3])
from references import scratch_workspace as scratch

source = Path(sys.argv[1])
temporary_root = Path(sys.argv[2])
race = source / "race-file"
original_open = os.open
state = {"swapped": False}

with scratch.ScratchWorkspace(
    source,
    owner="overlay-replacement-owner",
    temporary_root=temporary_root,
) as workspace:
    _ = workspace.checkout_path

    def replace_before_open(path, flags, mode=0o777, *, dir_fd=None):
        if (
            not state["swapped"]
            and os.fspath(path) == "race-file"
            and dir_fd is not None
        ):
            state["swapped"] = True
            race.unlink()
            os.mkfifo(race)
        if dir_fd is None:
            return original_open(path, flags, mode)
        return original_open(path, flags, mode, dir_fd=dir_fd)

    scratch.os.open = replace_before_open
    try:
        try:
            workspace.prepare(copy_paths=("race-file",))
        except scratch.ScratchWorkspaceSafetyError:
            print("REFUSED")
        else:
            raise SystemExit("replacement was accepted")
    finally:
        scratch.os.open = original_open
"""
        started = time.monotonic()
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                str(self.source),
                str(self.temporary_root),
                str(REPOSITORY_ROOT),
            ],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("REFUSED", result.stdout)
        self._assert_no_owned_workspace()

    def test_all_catchable_exit_paths_remove_owned_workspace(self) -> None:
        with self.subTest("success"):
            with scratch.ScratchWorkspace(
                self.source,
                owner="catchable-success",
                temporary_root=self.temporary_root,
            ) as workspace:
                workspace.run([sys.executable, "-c", "print('ok')"])
            self._assert_no_owned_workspace()

        with self.subTest("clone failure after marker"):
            workspace = scratch.ScratchWorkspace(
                self.source, owner="catchable-clone", temporary_root=self.temporary_root
            )
            with (
                workspace,
                mock.patch.object(
                    workspace,
                    "_clone_exact_ref",
                    side_effect=scratch.ScratchWorkspaceError(
                        "simulated clone failure"
                    ),
                ),
                self.assertRaises(scratch.ScratchWorkspaceError),
            ):
                _ = workspace.checkout_path
            self._assert_no_owned_workspace()

        with self.subTest("marker write failure before clone"):
            workspace = scratch.ScratchWorkspace(
                self.source,
                owner="catchable-marker-write",
                temporary_root=self.temporary_root,
            )
            with (
                workspace,
                mock.patch.object(
                    workspace,
                    "_write_marker",
                    side_effect=scratch.ScratchWorkspaceError(
                        "simulated marker write failure"
                    ),
                ),
                self.assertRaises(scratch.ScratchWorkspaceError),
            ):
                _ = workspace.checkout_path
            self._assert_no_owned_workspace()

        with self.subTest("nonzero command"):
            with (
                self.assertRaises(subprocess.CalledProcessError),
                scratch.ScratchWorkspace(
                    self.source,
                    owner="catchable-command",
                    temporary_root=self.temporary_root,
                ) as workspace,
            ):
                workspace.run([sys.executable, "-c", "raise SystemExit(7)"])
            self._assert_no_owned_workspace()

        with self.subTest("exception"):
            with (
                self.assertRaisesRegex(RuntimeError, "simulated"),
                scratch.ScratchWorkspace(
                    self.source,
                    owner="catchable-exception",
                    temporary_root=self.temporary_root,
                ) as workspace,
            ):
                _ = workspace.checkout_path
                raise RuntimeError("simulated exception")
            self._assert_no_owned_workspace()

        for signum in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=signal.Signals(signum).name):
                self._assert_signal_cleanup(signum)

    def _assert_signal_cleanup(self, signum: signal.Signals) -> None:
        signal_root = self.temporary_root / f"signal-{signum.name}"
        signal_root.mkdir(mode=0o700)
        signal_root.chmod(0o700)
        ready = signal_root / "ready"
        script = """
import os
from pathlib import Path
import sys
import time
sys.path.insert(0, sys.argv[4])
from references.scratch_workspace import ScratchWorkspace
with ScratchWorkspace(Path(sys.argv[1]), owner=sys.argv[2], ref='HEAD', temporary_root=Path(sys.argv[3])) as workspace:
    Path(sys.argv[5]).write_text(str(workspace.checkout_path), encoding='utf-8')
    while True:
        time.sleep(0.05)
"""
        process = subprocess.Popen(
            [
                sys.executable,
                "-c",
                script,
                str(self.source),
                f"signal-owner:{signum.name}",
                str(signal_root),
                str(REPOSITORY_ROOT),
                str(ready),
            ],
            cwd=REPOSITORY_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            deadline = time.monotonic() + 8
            while not ready.exists() and time.monotonic() < deadline:
                if process.poll() is not None:
                    stdout, stderr = process.communicate()
                    self.fail(f"signal child exited early: {stdout}\n{stderr}")
                time.sleep(0.02)
            self.assertTrue(ready.exists(), "signal child did not allocate in time")
            process.send_signal(signum)
            self.assertNotEqual(0, process.wait(timeout=8))
        finally:
            if process.poll() is None:
                process.kill()
            stdout, stderr = process.communicate()
        self.assertEqual("", stdout)
        root = signal_root / scratch.MANAGED_ROOT_NAME
        self.assertFalse(root.exists() and any(root.iterdir()))

    def test_next_run_reaps_only_stale_marked_workspaces(self) -> None:
        state = scratch._process_state(os.getpid())
        self.assertIsNotNone(state.identity)
        stale_name = "workspace-stale-owner"
        stale = self._write_candidate(
            stale_name,
            marker=self._marker_payload(
                stale_name, process_identity=f"different:{state.identity}"
            ),
        )
        malformed = self.managed_root / "workspace-malformed"
        malformed.mkdir(mode=0o700)
        (malformed / scratch.LEASE_FILENAME).write_text("not-json", encoding="utf-8")
        foreign = self.managed_root / "foreign-unmarked"
        foreign.mkdir(mode=0o700)
        outside = self.temporary_root / "outside-target"
        outside.mkdir()
        (outside / "sentinel").write_text("leave me", encoding="utf-8")
        escaped = self.managed_root / "workspace-path-escape"
        os.symlink(outside, escaped)
        legacy_probe = self.temporary_root / "tmp.legacy" / "probe"
        legacy_probe.mkdir(parents=True)
        legacy_501 = self.temporary_root / "claude-501"
        legacy_501.mkdir()

        report = scratch.ScratchWorkspace.recover_stale(
            self.temporary_root, source=self.source
        )
        self.assertIn(stale, report.reaped, report)
        self.assertFalse(stale.exists())
        with scratch.ScratchWorkspace(
            self.source, owner="live-owner", temporary_root=self.temporary_root
        ) as live:
            live_path = live.checkout_path
            live_report = scratch.ScratchWorkspace.recover_stale(
                self.temporary_root, source=self.source
            )
            self.assertNotIn(live_path.parent, live_report.reaped)
            self.assertTrue(live_path.exists())
            self.assertTrue(malformed.exists())
            self.assertTrue(foreign.exists())
            self.assertTrue(escaped.is_symlink())
            self.assertEqual(
                "leave me", (outside / "sentinel").read_text(encoding="utf-8")
            )
            self.assertTrue(legacy_probe.exists())
            self.assertTrue(legacy_501.exists())
        self.assertTrue(malformed.exists())
        self.assertTrue(foreign.exists())
        self.assertTrue(escaped.is_symlink())

    def test_a_marker_with_an_unsafe_lease_token_is_preserved(self) -> None:
        unsafe_name = "workspace-unsafe-token"
        unsafe = self._write_candidate(
            unsafe_name,
            marker={
                **self._marker_payload(unsafe_name),
                "lease_token": "../unsafe-token",
                "process_identity": "different-process",
            },
        )

        report = scratch.ScratchWorkspace.recover_stale(
            self.temporary_root, source=self.source
        )

        self.assertNotIn(unsafe, report.reaped)
        self.assertTrue(unsafe.exists())

    def test_marker_symlink_is_preserved_and_second_signal_waits_for_cleanup(
        self,
    ) -> None:
        self.managed_root.mkdir(mode=0o700)
        marker_link = self.managed_root / "workspace-marker-link"
        marker_link.mkdir(mode=0o700)
        outside_marker = self.temporary_root / "outside-marker"
        outside_marker.write_text("do not read through me", encoding="utf-8")
        os.symlink(outside_marker, marker_link / scratch.LEASE_FILENAME)
        report = scratch.ScratchWorkspace.recover_stale(
            self.temporary_root, source=self.source
        )
        self.assertNotIn(marker_link, report.reaped)
        self.assertTrue((marker_link / scratch.LEASE_FILENAME).is_symlink())

        workspace = scratch.ScratchWorkspace(
            self.source, owner="second-signal", temporary_root=self.temporary_root
        )
        with workspace:
            owned_path = workspace.workspace_path
            original_remove = workspace._remove_own_workspace

            def remove_after_recording_second_signal() -> None:
                workspace._handle_signal(signal.SIGTERM, None)
                original_remove()

            with (
                mock.patch.object(
                    workspace,
                    "_remove_own_workspace",
                    remove_after_recording_second_signal,
                ),
                self.assertRaises(SystemExit) as exited,
            ):
                workspace._handle_signal(signal.SIGINT, None)
            self.assertEqual(128 + signal.SIGTERM, exited.exception.code)
            self.assertFalse(owned_path.exists())

        normal_close = scratch.ScratchWorkspace(
            self.source, owner="normal-close-signal", temporary_root=self.temporary_root
        )
        with normal_close:
            normal_path = normal_close.workspace_path
            original_normal_remove = normal_close._remove_own_workspace

            def remove_after_signal_during_normal_close() -> None:
                normal_close._handle_signal(signal.SIGTERM, None)
                original_normal_remove()

            with (
                mock.patch.object(
                    normal_close,
                    "_remove_own_workspace",
                    remove_after_signal_during_normal_close,
                ),
                self.assertRaises(SystemExit) as exited,
            ):
                normal_close.close()
            self.assertEqual(128 + signal.SIGTERM, exited.exception.code)
            self.assertFalse(normal_path.exists())

    def test_crash_residue_is_reaped_by_its_next_matching_invocation(self) -> None:
        crash_root = self.temporary_root / "crash-root"
        crash_root.mkdir(mode=0o700)
        crash_root.chmod(0o700)
        script = """
import os
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[3])
from references.scratch_workspace import ScratchWorkspace
with ScratchWorkspace(Path(sys.argv[1]), owner='crashed-owner', ref='HEAD', temporary_root=Path(sys.argv[2])) as workspace:
    print(workspace.checkout_path, flush=True)
    os._exit(23)
"""
        crashed = subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                str(self.source),
                str(crash_root),
                str(REPOSITORY_ROOT),
            ],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(23, crashed.returncode)
        root = crash_root / scratch.MANAGED_ROOT_NAME
        self.assertEqual(1, len(list(root.iterdir())))
        report = scratch.ScratchWorkspace.recover_stale(crash_root, source=self.source)
        self.assertEqual(1, len(report.reaped))
        self.assertEqual([], list(root.iterdir()))

    @unittest.skipIf(os.name == "nt", "POSIX directory permissions are required")
    def test_crash_residue_with_permission_stripped_checkout_is_reaped(self) -> None:
        crash_root = self.temporary_root / "crash-read-only-root"
        crash_root.mkdir(mode=0o700)
        crash_root.chmod(0o700)
        script = """
import os
from pathlib import Path
import sys

sys.path.insert(0, sys.argv[3])
from references.scratch_workspace import ScratchWorkspace

with ScratchWorkspace(
    Path(sys.argv[1]),
    owner='crashed-read-only-owner',
    ref='HEAD',
    temporary_root=Path(sys.argv[2]),
) as workspace:
    checkout = workspace.checkout_path
    nested = checkout / 'probe-created'
    nested.mkdir()
    (nested / 'nested.txt').write_text('probe\\n', encoding='utf-8')
    os.chmod(nested, 0)
    os.chmod(checkout, 0)
    os._exit(23)
"""
        crashed = subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                str(self.source),
                str(crash_root),
                str(REPOSITORY_ROOT),
            ],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(23, crashed.returncode, crashed.stderr)
        root = crash_root / scratch.MANAGED_ROOT_NAME
        self.assertEqual(1, len(list(root.iterdir())))

        report = scratch.ScratchWorkspace.recover_stale(crash_root, source=self.source)

        self.assertEqual(1, len(report.reaped), report)
        self.assertEqual([], list(root.iterdir()))

    def test_distinct_repositories_do_not_cross_reap(self) -> None:
        other_source = self.temporary_root / "other" / "same-name"
        self._make_repository(other_source)
        other_name = "workspace-other-repository"
        other_state = scratch._process_state(os.getpid())
        self.assertIsNotNone(other_state.identity)
        other_candidate = self._write_candidate(
            other_name,
            source=other_source,
            marker=self._marker_payload(
                other_name,
                source=other_source,
                process_identity=f"different:{other_state.identity}",
            ),
        )
        report = scratch.ScratchWorkspace.recover_stale(
            self.temporary_root, source=self.source
        )
        self.assertNotIn(other_candidate, report.reaped)
        self.assertTrue(other_candidate.exists())

    def test_batch_cli_runs_serial_commands_without_a_shared_tree_write(self) -> None:
        commands = json.dumps(
            [
                [
                    sys.executable,
                    "-c",
                    "from pathlib import Path; Path('probe-one').write_text('1')",
                ],
                [
                    sys.executable,
                    "-c",
                    "from pathlib import Path; assert not Path('probe-one').exists()",
                ],
            ]
        )
        result = subprocess.run(
            [
                sys.executable,
                str(REPOSITORY_ROOT / "references" / "scratch_workspace.py"),
                "batch",
                "--source",
                str(self.source),
                "--ref",
                self.head,
                "--owner",
                "integrator:batch-1",
                "--temporary-root",
                str(self.temporary_root),
                "--commands-json",
                commands,
            ],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        lifecycle = next(
            line
            for line in result.stderr.splitlines()
            if line.startswith("SCRATCH_WORKSPACE_LIFECYCLE=")
        )
        receipt = json.loads(lifecycle.split("=", 1)[1])
        self.assertEqual("integrator:batch-1", receipt["owner"])
        self.assertEqual("released", receipt["release"])
        self.assertIsNotNone(receipt["workspace_path"])
        self._assert_no_owned_workspace()
        self.assertFalse((self.source / "probe-one").exists())

    @unittest.skipIf(os.name == "nt", "the POSIX supervisor has the import boundary")
    def test_tracked_top_level_stdlib_shadow_cannot_break_the_probe_supervisor(
        self,
    ) -> None:
        """The supervisor must not import source-controlled ``json.py``."""

        shadow = self.source / "json.py"
        shadow.write_text(
            "raise RuntimeError('source shadow executed')\n", encoding="utf-8"
        )
        self._git(self.source, "add", "json.py")
        self._git(self.source, "commit", "-m", "tracked source shadow")
        source_before = self._repository_snapshot(self.source)

        with scratch.ScratchWorkspace(
            self.source,
            owner="stdlib-shadow-owner",
            temporary_root=self.temporary_root,
        ) as workspace:
            completed = workspace.run([sys.executable, "-c", "pass"])

        self.assertEqual(0, completed.returncode)
        self.assertEqual(source_before, self._repository_snapshot(self.source))
        self._assert_no_owned_workspace()

    def test_overlay_mirrors_owned_rename_deletion_and_executable_mode(self) -> None:
        source_status_before = self._git(self.source, "status", "--porcelain")
        renamed = self.source / "renamed executable"
        (self.source / "tracked.txt").rename(renamed)
        renamed.chmod(0o755)
        (self.source / "references" / "contract.txt").unlink()
        changed_source_status = self._git(self.source, "status", "--porcelain")

        with (
            scratch.ScratchWorkspace(
                self.source,
                owner="overlay-semantic-owner",
                temporary_root=self.temporary_root,
            ) as workspace,
            workspace.operation(
                copy_paths=("tracked.txt", "renamed executable", "references")
            ) as checkout,
        ):
            self.assertFalse((checkout / "tracked.txt").exists())
            copied = checkout / "renamed executable"
            self.assertEqual("base\n", copied.read_text(encoding="utf-8"))
            self.assertTrue(copied.stat().st_mode & 0o111)
            self.assertFalse((checkout / "references" / "contract.txt").exists())
            self.assertTrue((checkout / "sample-skill" / "references").is_symlink())

        self.assertNotEqual(source_status_before, changed_source_status)
        self.assertEqual(
            changed_source_status, self._git(self.source, "status", "--porcelain")
        )

    def test_git_routing_environment_cannot_redirect_reset_or_probe(self) -> None:
        sentinel = self.temporary_root / "sentinel repository"
        self._make_repository(sentinel)
        sentinel_keep = sentinel / "must-survive"
        sentinel_keep.write_text("sentinel\n", encoding="utf-8")
        sentinel_bytes = sentinel_keep.read_bytes()
        source_bytes = (self.source / "tracked.txt").read_bytes()
        source_status = self._git(self.source, "status", "--porcelain")
        poisoned_environment = {
            "GIT_DIR": str(sentinel / ".git"),
            "GIT_WORK_TREE": str(sentinel),
            "GIT_COMMON_DIR": str(sentinel / ".git"),
            "GIT_INDEX_FILE": str(sentinel / ".git" / "index"),
            "GIT_CONFIG_PARAMETERS": "'core.worktree=./outside'",
        }

        with (
            mock.patch.dict(os.environ, poisoned_environment, clear=False),
            scratch.ScratchWorkspace(
                self.source,
                owner="git-environment-owner",
                temporary_root=self.temporary_root,
            ) as workspace,
        ):
            workspace.run(["git", "clean", "-ffdx"])

        self.assertEqual(sentinel_bytes, sentinel_keep.read_bytes())
        self.assertEqual(source_bytes, (self.source / "tracked.txt").read_bytes())
        self.assertEqual(source_status, self._git(self.source, "status", "--porcelain"))

    def test_source_or_source_nested_managed_root_is_refused_without_changes(
        self,
    ) -> None:
        source_before = self._repository_snapshot(self.source)
        source_nested_root = self.source / scratch.MANAGED_ROOT_NAME
        self.assertFalse(source_nested_root.exists())

        with (
            self.assertRaises(scratch.ScratchWorkspaceSafetyError),
            scratch.ScratchWorkspace(
                self.source,
                owner="source-as-temp-root-owner",
                temporary_root=self.source,
            ),
        ):
            pass

        self.assertEqual(source_before, self._repository_snapshot(self.source))
        self.assertFalse(source_nested_root.exists())

        source_at_final_root = self.temporary_root / scratch.MANAGED_ROOT_NAME
        self._make_repository(source_at_final_root)
        final_root_before = self._repository_snapshot(source_at_final_root)

        with (
            self.assertRaises(scratch.ScratchWorkspaceSafetyError),
            scratch.ScratchWorkspace(
                source_at_final_root,
                owner="final-root-inside-source-owner",
                temporary_root=self.temporary_root,
            ),
        ):
            pass

        self.assertEqual(
            final_root_before, self._repository_snapshot(source_at_final_root)
        )

    @unittest.skipIf(os.name == "nt", "the fixture uses a POSIX hook executable")
    def test_fake_home_global_git_hook_cannot_run_during_managed_operations(
        self,
    ) -> None:
        fake_home = self.temporary_root / "fake-home"
        hooks = fake_home / "global-hooks"
        hooks.mkdir(parents=True)
        sentinel = self.temporary_root / "global-hook-ran"
        hook = hooks / "post-checkout"
        hook.write_text(
            '#!/bin/sh\nprintf invoked > "$HOOK_SENTINEL"\n', encoding="utf-8"
        )
        hook.chmod(0o755)
        (fake_home / ".gitconfig").write_text(
            f"[core]\n\thooksPath = {hooks}\n", encoding="utf-8"
        )

        with (
            mock.patch.dict(
                os.environ,
                {"HOME": str(fake_home), "HOOK_SENTINEL": str(sentinel)},
                clear=False,
            ),
            scratch.ScratchWorkspace(
                self.source,
                owner="fake-home-hook-owner",
                temporary_root=self.temporary_root,
            ) as workspace,
        ):
            workspace.run([sys.executable, "-c", "print('probe')"])

        self.assertFalse(sentinel.exists(), "ambient global Git hook must not run")
        self._assert_no_owned_workspace()

    def test_marker_publish_residue_with_a_valid_hardlink_is_recovered(self) -> None:
        stale_name = "workspace-publish-residue"
        marker = self._marker_payload(
            stale_name, process_identity="different-process-identity"
        )
        candidate = self._write_candidate(stale_name, marker=marker)
        temporary_marker = (
            candidate / f".{scratch.LEASE_FILENAME}.{marker['lease_token']}.tmp"
        )
        os.link(candidate / scratch.LEASE_FILENAME, temporary_marker)

        report = scratch.ScratchWorkspace.recover_stale(
            self.temporary_root, source=self.source
        )

        self.assertIn(candidate, report.reaped)
        self.assertFalse(candidate.exists())

    def test_cleanup_refusal_keeps_the_live_owner_lease_exclusive(self) -> None:
        workspace = scratch.ScratchWorkspace(
            self.source, owner="quarantine-owner", temporary_root=self.temporary_root
        )
        workspace.__enter__()
        _ = workspace.checkout_path
        try:
            with (
                mock.patch.object(
                    scratch.ScratchWorkspace,
                    "_remove_directory_tree",
                    side_effect=OSError("simulated refusal"),
                ),
                self.assertRaises(scratch.ScratchWorkspaceSafetyError),
            ):
                workspace.close()
            self.assertFalse(workspace._closed)
            with (
                scratch.ScratchWorkspace(
                    self.source,
                    owner="quarantine-owner",
                    temporary_root=self.temporary_root,
                ) as contender,
                self.assertRaises(scratch.ScratchWorkspaceSafetyError),
            ):
                _ = contender.checkout_path
        finally:
            workspace.close()
        self._assert_no_owned_workspace()

    def test_malformed_deterministic_quarantine_blocks_owner_reallocation(self) -> None:
        owner = "damaged-quarantine-owner"
        with scratch.ScratchWorkspace(
            self.source, owner=owner, temporary_root=self.temporary_root
        ) as naming_workspace:
            workspace_name = naming_workspace._workspace_name
        self.assertIsNotNone(workspace_name)
        root = scratch.ScratchWorkspace.managed_root(self.temporary_root, create=True)
        quarantine = root / f"{scratch.DELETING_PREFIX}{workspace_name}-damaged"
        quarantine.mkdir(mode=0o700)
        (quarantine / "foreign-data").write_text("preserve\n", encoding="utf-8")

        with (
            scratch.ScratchWorkspace(
                self.source, owner=owner, temporary_root=self.temporary_root
            ) as contender,
            self.assertRaises(scratch.ScratchWorkspaceSafetyError),
        ):
            _ = contender.checkout_path

        self.assertTrue(quarantine.exists())
        self.assertEqual(
            "preserve\n", (quarantine / "foreign-data").read_text(encoding="utf-8")
        )

    def test_signal_is_delivered_after_cleanup_refusal(self) -> None:
        workspace = scratch.ScratchWorkspace(
            self.source, owner="signal-refusal", temporary_root=self.temporary_root
        )
        with workspace:
            _ = workspace.checkout_path
            with (
                mock.patch.object(
                    workspace,
                    "_remove_own_workspace",
                    side_effect=scratch.ScratchWorkspaceSafetyError(
                        "simulated refusal"
                    ),
                ),
                self.assertRaises(SystemExit) as exited,
            ):
                workspace._handle_signal(signal.SIGTERM, None)
            self.assertEqual(128 + signal.SIGTERM, exited.exception.code)
            self.assertFalse(workspace._closed)
            workspace.close()
        self._assert_no_owned_workspace()

    @unittest.skipIf(os.name == "nt", "dedicated POSIX process groups are required")
    def test_background_probe_child_is_reaped_before_workspace_reset(self) -> None:
        command = """
import subprocess
import sys
child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(300)'])
print(child.pid, flush=True)
"""
        with scratch.ScratchWorkspace(
            self.source,
            owner="background-child-owner",
            temporary_root=self.temporary_root,
        ) as workspace:
            completed = workspace.run([sys.executable, "-c", command])
        child_pid = int(completed.stdout.strip())
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            try:
                os.kill(child_pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.02)
        else:
            self.fail(f"background child {child_pid} survived its probe owner")
        self._assert_no_owned_workspace()

    @unittest.skipIf(os.name == "nt", "descriptor permission repair is POSIX-only")
    def test_read_only_overlay_and_probe_permission_mutation_leave_no_residue(
        self,
    ) -> None:
        owned_directory = self.source / "read-only-owned-overlay"
        owned_directory.mkdir()
        (owned_directory / "nested.txt").write_text("overlay\n", encoding="utf-8")
        owned_directory.chmod(0o500)
        try:
            with (
                scratch.ScratchWorkspace(
                    self.source,
                    owner="read-only-overlay-owner",
                    temporary_root=self.temporary_root,
                ) as workspace,
                workspace.operation(
                    copy_paths=("read-only-owned-overlay",)
                ) as checkout,
            ):
                self.assertEqual(
                    "overlay\n",
                    (checkout / "read-only-owned-overlay" / "nested.txt").read_text(
                        encoding="utf-8"
                    ),
                )
            self._assert_no_owned_workspace()
        finally:
            owned_directory.chmod(0o700)

        command = """
import os
from pathlib import Path

Path('probe-created').mkdir()
Path('probe-created/nested.txt').write_text('probe\\n', encoding='utf-8')
os.chmod('probe-created', 0)
os.chmod('.', 0)
"""
        with scratch.ScratchWorkspace(
            self.source,
            owner="probe-permission-owner",
            temporary_root=self.temporary_root,
        ) as workspace:
            workspace.run([sys.executable, "-c", command])

        self._assert_no_owned_workspace()
        self.assertFalse((self.source / "probe-created").exists())

    def test_owner_token_and_empty_batch_receipt_are_machine_readable(self) -> None:
        artifact = "docs/impl-guides/żółć/very-long-report-name.md"
        token = subprocess.run(
            [
                sys.executable,
                str(REPOSITORY_ROOT / "references" / "scratch_workspace.py"),
                "owner-token",
                "--value",
                artifact,
            ],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, token.returncode, token.stderr)
        self.assertEqual(scratch.owner_token(artifact), token.stdout.strip())

        empty = subprocess.run(
            [
                sys.executable,
                str(REPOSITORY_ROOT / "references" / "scratch_workspace.py"),
                "batch",
                "--source",
                str(self.source),
                "--ref",
                self.head,
                "--owner",
                "receipt-owner",
                "--temporary-root",
                str(self.temporary_root),
                "--commands-json",
                "[]",
            ],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, empty.returncode, empty.stderr)
        lifecycle = next(
            line
            for line in empty.stderr.splitlines()
            if line.startswith("SCRATCH_WORKSPACE_LIFECYCLE=")
        )
        receipt = json.loads(lifecycle.split("=", 1)[1])
        self.assertEqual("not-allocated", receipt["release"])
        self.assertIsNone(receipt["workspace_path"])
        self._assert_no_owned_workspace()

    def test_managed_root_is_private_and_namespaced_to_the_current_user(self) -> None:
        if hasattr(os, "getuid"):
            self.assertIn(f"uid-{os.getuid()}", scratch.MANAGED_ROOT_NAME)
        root = scratch.ScratchWorkspace.managed_root(self.temporary_root, create=True)
        self.assertEqual(0o700, root.stat().st_mode & 0o777)
