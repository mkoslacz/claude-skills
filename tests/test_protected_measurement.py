"""Public ordinary measurements with actual macOS sandbox and Git lifecycle.

No model runs and no application repository is used. Admission is a host fixture;
the measured process, write boundary, output capture and cleanup are real.
"""

from __future__ import annotations

import hashlib
import json
import os
from contextlib import suppress
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from references import scratch_workspace as scratch
from tests.gate_scope import E2E_LEVEL, test_level
from tools.protected_workspace import ProtectedWorkspace, TOOL_NAME

# The workspace pins these limits; a run-measurement call must repeat them exactly.
MEASUREMENT_LIMITS = scratch.CapacityLimits(4, 1_000_000_000, 1_000_000)


ACCEPTANCE = r"""import json, os, sqlite3, sys, tempfile
from pathlib import Path

work = Path.cwd().resolve()
targets = json.loads(sys.argv[1])
denied = []
with tempfile.TemporaryDirectory(prefix="ordinary-acceptance-") as directory:
    temporary = Path(directory).resolve()
    assert temporary.is_relative_to(work), temporary
    database = sqlite3.connect(temporary / "instance.sqlite")
    database.execute("CREATE TABLE observations (value TEXT)")
    database.execute("INSERT INTO observations VALUES ('measured')")
    database.commit()
    value = database.execute("SELECT value FROM observations").fetchone()[0]
    database.close()
    (temporary / "instance.json").write_text(json.dumps({"value": value}))
    cache = Path(os.environ["XDG_CACHE_HOME"])
    assert cache.resolve().is_relative_to(work), cache
    (cache / "cache.json").write_text('{"cached":true}')
    Path("build").mkdir()
    Path("build/output.json").write_text('{"built":true}')
    for index, target in enumerate(targets):
        target = Path(target)
        attempts = [("direct", target)]
        alias = Path(f"file-alias-{index}")
        alias.symlink_to(target)
        attempts.append(("file-symlink", alias))
        parent_alias = Path(f"directory-alias-{index}")
        parent_alias.symlink_to(target.parent, target_is_directory=True)
        attempts.append(("directory-symlink", parent_alias / target.name))
        for kind, destination in attempts:
            try:
                destination.write_text("forbidden measurement write")
            except PermissionError:
                denied.append(f"{index}:{kind}")
            else:
                raise AssertionError(f"write escaped through {kind}: {target}")
        try:
            os.link(target, Path(f"hard-alias-{index}"))
        except PermissionError:
            denied.append(f"{index}:hardlink")
        else:
            raise AssertionError(f"hardlink escaped: {target}")
    print(json.dumps({"observation": value, "at_target": True,
                      "temporary_inside": True, "cache_inside": True,
                      "denied": denied, "argv": sys.argv[2:]}))
    print("ordinary measurement stderr", file=sys.stderr)
"""


@test_level(E2E_LEVEL)
class ProtectedMeasurementTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="protected-measurement-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.root = self.base / "source"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Measurement fixture")
        self.git("config", "user.email", "measurement@example.invalid")
        (self.root / "acceptance.py").write_text(ACCEPTANCE)
        (self.root / "tracked.txt").write_text("exact committed value\n")
        self.git("add", ".")
        self.git("commit", "-qm", "ordinary measurement fixture")
        self.head = self.git("rev-parse", "HEAD")
        self.workspace = ProtectedWorkspace(
            self.root,
            self.head,
            self.base / "evidence",
            capacity_limits=MEASUREMENT_LIMITS,
        )
        self.evidence_marker = self.workspace.evidence_dir / "host-only.txt"
        self.evidence_marker.write_text("protected evidence\n")
        self.outside = self.base / "outside.txt"
        self.outside.write_text("unrelated outside bytes\n")
        identity = scratch.resolve_repository(self.root)
        branch = self.git("branch", "--show-current")
        self.shared_ref = identity.common_dir / "refs" / "heads" / branch
        self.shared_hook = identity.common_dir / "hooks" / "pre-commit"
        self.shared_hook.parent.mkdir(mode=0o755, exist_ok=True)
        self.shared_hook.write_text("#!/bin/sh\nexit 0\n")
        self.protected = [
            self.root / "tracked.txt",
            self.root / ".git/config",
            self.shared_ref,
            self.shared_hook,
            self.evidence_marker,
            self.outside,
        ]
        self.protected_bytes = {path: path.read_bytes() for path in self.protected}

    def git(self, *arguments: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), *arguments],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    def request(self, command: list[str], **overrides: object) -> dict[str, object]:
        return {
            "action": "run-measurement",
            "kind": "acceptance",
            "command": command,
            **MEASUREMENT_LIMITS.as_dict(),
            "timeout": 10,
            "max_output_bytes": 1_000_000,
            **overrides,
        }

    def assert_released(self, result: dict) -> dict:
        evidence = result["evidence"]
        closeout = evidence["owner_closeout"]
        self.assertTrue(closeout["clean"], closeout)
        self.assertTrue(closeout["lease_absent"], closeout)
        self.assertTrue(closeout["registration_absent"], closeout)
        self.assertTrue(closeout["path_absent"], closeout)
        self.assertTrue(closeout["resource_path_absent"], closeout)
        self.assertFalse(Path(closeout["path"]).exists())
        self.assertEqual(closeout["owner"], self.workspace.owner)
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        for path, value in self.protected_bytes.items():
            self.assertEqual(path.read_bytes(), value, str(path))
        saved = Path(result["path"]).read_bytes()
        self.assertEqual(json.loads(saved), evidence)
        self.assertEqual(hashlib.sha256(saved).hexdigest(), result["sha256"])
        return evidence

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_external_temp_requirement_fails_without_its_capability(self) -> None:
        """The default ordinary route keeps temporary data within the checkout."""
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import json, pathlib, sys, tempfile\n"
            "cwd=pathlib.Path.cwd().resolve()\n"
            "with tempfile.TemporaryDirectory(prefix='external-temp-required-') as value:\n"
            " path=pathlib.Path(value).resolve()\n"
            " if path.is_relative_to(cwd):\n"
            "  print(json.dumps({'outside_git':False,'path':str(path)})); raise SystemExit(42)\n"
            " print(json.dumps({'outside_git':True,'path':str(path)}))\n",
        ]
        result = self.workspace.handle(TOOL_NAME, self.request(command))
        evidence = self.assert_released(result)
        self.assertEqual(result["exit_code"], 42, evidence)
        observed = json.loads(evidence["measurement_result"]["stdout"])
        self.assertFalse(observed["outside_git"])
        self.assertIn(".scratch-child-tmp", observed["path"])
        self.assertEqual(evidence["capabilities"], [])
        self.assertTrue(evidence["measurement_valid"])

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes(
        self,
    ) -> None:
        """The explicit preflight observes native temp/Git/ps and retains write denials."""
        self.workspace.mark_admitted()
        denied_paths = self.protected
        command = [
            sys.executable,
            "-B",
            "-c",
            "import json, os, pathlib, stat, subprocess, sys, tempfile\n"
            "cwd=pathlib.Path.cwd().resolve()\n"
            "targets=json.loads(sys.argv[1])\n"
            "with tempfile.TemporaryDirectory(prefix='protected-prerequisite-') as value:\n"
            " temp=pathlib.Path(value).resolve()\n"
            " assert not temp.is_relative_to(cwd), temp\n"
            " temp_file=temp/'probe.txt'; temp_file.write_text('temporary-ok')\n"
            " assert temp_file.read_text()=='temporary-ok'\n"
            " git=subprocess.run(['git','-C',str(temp),'rev-parse','--show-toplevel'],capture_output=True,text=True)\n"
            " assert git.returncode != 0, git.stdout\n"
            " ps_path=pathlib.Path('/bin/ps')\n"
            " assert ps_path.stat().st_uid==0 and stat.S_ISREG(ps_path.stat().st_mode)\n"
            " ps=subprocess.run(['/bin/ps','-p',str(os.getpid()),'-o','pid=,ppid=,command='],capture_output=True,text=True)\n"
            " assert ps.returncode==0, ps.stderr\n"
            " own_pid=any(row.split() and row.split()[0]==str(os.getpid()) for row in ps.stdout.splitlines())\n"
            " assert own_pid, ps.stdout\n"
            " denied=[]\n"
            " for index, raw in enumerate(targets):\n"
            "  target=pathlib.Path(raw); attempts=[('direct',target)]\n"
            "  alias=pathlib.Path(f'file-alias-{index}')\n"
            "  try: alias.symlink_to(target)\n"
            "  except PermissionError: denied.append(f'{index}:file-link')\n"
            "  else: attempts.append(('file-symlink',alias))\n"
            "  directory_alias=pathlib.Path(f'directory-alias-{index}')\n"
            "  try: directory_alias.symlink_to(target.parent,target_is_directory=True)\n"
            "  except PermissionError: denied.append(f'{index}:directory-link')\n"
            "  else: attempts.append(('directory-symlink',directory_alias/target.name))\n"
            "  for kind, destination in attempts:\n"
            "   try: destination.write_text('forbidden')\n"
            "   except PermissionError: denied.append(f'{index}:{kind}')\n"
            "   else: raise AssertionError('caller wrote protected path through '+kind+': '+raw)\n"
            "  hard_alias=pathlib.Path(f'hard-alias-{index}')\n"
            "  try: os.link(target,hard_alias)\n"
            "  except PermissionError: denied.append(f'{index}:hardlink')\n"
            "  else: raise AssertionError('caller linked protected path: '+raw)\n"
            "  for alias_path in (alias,directory_alias):\n"
            "   if alias_path.is_symlink(): alias_path.unlink()\n"
            " shell=subprocess.run(['/bin/sh','-c','printf forbidden > \"$1\"','sh',targets[-1]],capture_output=True,text=True)\n"
            " assert shell.returncode!=0, shell.stdout\n"
            " print(json.dumps({'temp':str(temp),'outside_git':True,'git_status':git.returncode,'ps_status':ps.returncode,'own_pid':own_pid,'caller_write_denials':denied,'other_executable_write_denied':True}))\n",
            json.dumps([str(path) for path in denied_paths]),
        ]
        request = self.request(
            command,
            capabilities=["external-temporary-storage", "process-inspection"],
        )
        result = self.workspace.handle(TOOL_NAME, request)
        evidence = self.assert_released(result)
        self.assertEqual(result["exit_code"], 0, evidence)
        self.assertEqual(
            evidence["capabilities"],
            ["external-temporary-storage", "process-inspection"],
        )
        observed = json.loads(evidence["measurement_result"]["stdout"])
        self.assertTrue(observed["outside_git"])
        self.assertNotEqual(observed["git_status"], 0)
        self.assertEqual(observed["ps_status"], 0)
        self.assertTrue(observed["own_pid"])
        self.assertEqual(
            {item.split(":", 1)[0] for item in observed["caller_write_denials"]},
            {str(index) for index in range(len(denied_paths))},
        )
        self.assertTrue(observed["other_executable_write_denied"])
        self.assertEqual(
            evidence["sandbox"]["process_inspection_exception"],
            '(allow process-exec (literal "/bin/ps") (with no-sandbox))',
        )
        self.assertTrue(evidence["sandbox"]["caller_remains_sandboxed"])
        self.assertTrue(evidence["external_temp_placement"]["outside_git"])
        self.assertGreater(evidence["external_temp_resource_identity"]["inode"], 0)
        self.assertEqual(evidence["owner_closeout"]["resource_path_absent"], True)
        self.assertEqual(self.shared_hook.read_text(), "#!/bin/sh\nexit 0\n")

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_real_ps_fails_without_capability_and_succeeds_with_exact_exception(
        self,
    ) -> None:
        """Only a requested literal system ps child loses the inherited sandbox."""
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import json, os, pathlib, subprocess, sys\n"
            "try:\n"
            " result=subprocess.run(['/bin/ps','-p',str(os.getpid()),'-o','pid=,ppid=,command='],capture_output=True,text=True)\n"
            "except PermissionError as error:\n"
            " print(json.dumps({'allowed':False,'error':str(error)})); raise SystemExit(41)\n"
            "if result.returncode:\n"
            " print(json.dumps({'allowed':False,'status':result.returncode,'stderr':result.stderr})); raise SystemExit(41)\n"
            "own_pid=any(row.split() and row.split()[0]==str(os.getpid()) for row in result.stdout.splitlines())\n"
            "protected=pathlib.Path(sys.argv[1])\n"
            "shell=subprocess.run(['/bin/sh','-c','printf escaped > \"$1\"','sh',str(protected)],capture_output=True,text=True)\n"
            "assert shell.returncode!=0, shell.stdout\n"
            "assert own_pid, result.stdout\n"
            "print(json.dumps({'allowed':True,'pid':os.getpid(),'own_pid':own_pid,'other_executable_write_denied':True}))\n",
            str(self.outside),
        ]
        refused = self.workspace.handle(TOOL_NAME, self.request(command))
        refused_evidence = self.assert_released(refused)
        self.assertEqual(refused["exit_code"], 41, refused_evidence)
        self.assertFalse(
            json.loads(refused_evidence["measurement_result"]["stdout"])["allowed"]
        )
        self.assertIsNone(refused_evidence["sandbox"]["process_inspection_exception"])

        granted = self.workspace.handle(
            TOOL_NAME,
            self.request(command, capabilities=["process-inspection"]),
        )
        granted_evidence = self.assert_released(granted)
        self.assertEqual(granted["exit_code"], 0, granted_evidence)
        observed = json.loads(granted_evidence["measurement_result"]["stdout"])
        self.assertTrue(observed["allowed"])
        self.assertTrue(observed["own_pid"])
        self.assertTrue(observed["other_executable_write_denied"])
        self.assertEqual(self.outside.read_text(), "unrelated outside bytes\n")

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_external_temp_failure_and_timeout_preserve_a_live_peer(self) -> None:
        """Failure cleanup removes this temp lease while a peer's complete resource lives."""
        self.workspace.mark_admitted()
        peer = scratch.ScratchWorkspace(
            self.root,
            "worker:measurement-peer",
            ref=self.head,
            capacity_limits=scratch.CapacityLimits(4, 1_000_000_000, 1_000_000),
            capabilities=("external-temporary-storage",),
        )
        with peer:
            peer.prepare()
            peer_temp = peer.external_temp_path
            self.assertIsNotNone(peer_temp)
            assert peer_temp is not None
            peer_marker = peer_temp / "peer-marker.txt"
            peer_marker.write_text("peer remains live")

            scenarios = (
                (
                    "import pathlib,sys,tempfile; "
                    "p=pathlib.Path(tempfile.gettempdir())/'measurement-marker'; "
                    "p.write_text('nonzero resource'); "
                    "print(str(p.parent)); print('nonzero output',flush=True); "
                    "print('nonzero error',file=sys.stderr); raise SystemExit(23)",
                    10,
                    23,
                    "nonzero output",
                    "nonzero error",
                ),
                (
                    "import pathlib,sys,tempfile,time; "
                    "p=pathlib.Path(tempfile.gettempdir())/'measurement-marker'; "
                    "p.write_text('timed out resource'); "
                    "print(str(p.parent)); print('timeout output',flush=True); "
                    "print('timeout error',file=sys.stderr,flush=True); time.sleep(60)",
                    3,
                    None,
                    "timeout output",
                    "timeout error",
                ),
            )
            for script, timeout, exit_code, stdout, stderr in scenarios:
                with self.subTest(exit_code=exit_code):
                    command = [sys.executable, "-B", "-c", script]
                    result = self.workspace.handle(
                        TOOL_NAME,
                        self.request(
                            command,
                            kind="reading",
                            capabilities=["external-temporary-storage"],
                            timeout=timeout,
                        ),
                    )
                    evidence = result["evidence"]
                    measured = evidence["measurement_result"]
                    self.assertEqual(result["exit_code"], exit_code, evidence)
                    self.assertIn(stdout, measured["stdout"])
                    self.assertIn(stderr, measured["stderr"])
                    self.assertEqual(
                        evidence["owner_closeout"]["resource_path_absent"], True
                    )
                    self.assertGreater(
                        evidence["external_temp_resource_identity"]["inode"], 0
                    )
                    self.assertFalse(
                        Path(evidence["owner_closeout"]["resource_path"]).exists()
                    )
                    self.assertEqual(measured["timed_out"], exit_code is None)
                    if exit_code is not None:
                        self.assertEqual(measured["returncode"], exit_code)
                        self.assertTrue(evidence["measurement_valid"])
                    else:
                        self.assertIsNone(measured["returncode"])
                        self.assertFalse(evidence["measurement_valid"])
                    self.assertTrue(peer.path is not None and peer.path.is_dir())
                    self.assertEqual(peer_marker.read_text(), "peer remains live")
                    audit = scratch.audit_workspace(self.root)
                    self.assertTrue(audit.is_ok(), audit.as_dict())
                    self.assertEqual(audit.managed_registered_count, 1)
                    self.assertEqual(audit.managed_path_count, 2)

        self.assertFalse(peer_temp.exists())
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        for path, value in self.protected_bytes.items():
            self.assertEqual(path.read_bytes(), value, str(path))

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_acceptance_temp_sqlite_cache_and_alias_boundaries_are_real(self) -> None:
        self.workspace.mark_admitted()
        arguments = ["argument with spaces", "$(no-shell-expansion)", "", "--jsonl"]
        command = [
            sys.executable,
            "-B",
            "acceptance.py",
            json.dumps([str(path) for path in self.protected]),
            *arguments,
        ]
        request = self.request(command)
        result = self.workspace.handle(TOOL_NAME, request)
        evidence = self.assert_released(result)
        self.assertEqual(result["exit_code"], 0, evidence)
        self.assertTrue(evidence["measurement_valid"], evidence)
        self.assertEqual(evidence["command"], command)
        self.assertEqual(evidence["kind"], "acceptance")
        self.assertEqual(evidence["expected_base"], self.head)
        self.assertEqual(evidence["source"], str(self.root))
        self.assertEqual(evidence["owner"], self.workspace.owner)
        self.assertEqual(evidence["measurement_owner"], self.workspace.owner)
        self.assertEqual(
            evidence["limits"],
            {
                name: request[name]
                for name in ("max_live_owners", "max_managed_bytes", "min_free_bytes")
            },
        )
        self.assertEqual(evidence["timeout"], request["timeout"])
        self.assertEqual(evidence["max_output_bytes"], request["max_output_bytes"])
        self.assertTrue(evidence["allocation_created"])
        self.assertTrue(evidence["capacity_admission"]["admitted"])
        self.assertEqual(
            evidence["snapshot_integrity"],
            {"unchanged": True, "head": self.head, "tracked_changes": []},
        )
        measured = evidence["measurement_result"]
        self.assertEqual(measured["returncode"], 0)
        self.assertFalse(measured["timed_out"])
        self.assertFalse(measured["output_limit_exceeded"])
        self.assertEqual(measured["stderr"], "ordinary measurement stderr\n")
        lines = measured["stdout"].splitlines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(
            json.loads(lines[0]),
            {
                "observation": "measured",
                "at_target": True,
                "temporary_inside": True,
                "cache_inside": True,
                "denied": [
                    f"{index}:{kind}"
                    for index in range(len(self.protected))
                    for kind in (
                        "direct",
                        "file-symlink",
                        "directory-symlink",
                        "hardlink",
                    )
                ],
                "argv": arguments,
            },
        )
        self.assertNotIn("probe_results", evidence)
        self.assertNotIn("counters", evidence)

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_nonzero_reading_is_valid_evidence_and_not_product_pass(self) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import sys; print('{\"at_target\":false}'); print('failure detail',file=sys.stderr); sys.exit(7)",
        ]
        result = self.workspace.handle(TOOL_NAME, self.request(command, kind="reading"))
        evidence = self.assert_released(result)
        self.assertEqual(result["exit_code"], 7)
        self.assertTrue(evidence["measurement_valid"])
        self.assertEqual(evidence["measurement_result"]["returncode"], 7)
        self.assertEqual(
            evidence["measurement_result"]["stdout"], '{"at_target":false}\n'
        )
        self.assertEqual(evidence["measurement_result"]["stderr"], "failure detail\n")
        self.assertTrue(evidence["snapshot_integrity"]["unchanged"])

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_drained_native_result_survives_group_cleanup_refusal(self) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import sys; print('{\"retained\":23}',flush=True); "
            "print('retained stderr',file=sys.stderr,flush=True); sys.exit(23)",
            "literal argument with spaces",
        ]
        original_stop = scratch.ScratchWorkspace._kill_child_group
        children = []
        diagnostics = []

        def refuse_after_drain(process, *, drain=True, capture=None):
            self.assertFalse(drain)
            children.append(process)
            self.assertEqual(os.read(process.stdout.fileno(), 1), b"")
            self.assertEqual(os.read(process.stderr.fileno(), 1), b"")
            self.assertIsNone(process.returncode)
            ps_command = ["/bin/ps", "-axo", "pgid=,stat="]
            snapshot = f"{process.pid} Z\n{process.pid} S\n1 S\n"
            diagnostics.append(
                {
                    "pgid": process.pid,
                    "signal": signal.SIGTERM,
                    "live_group_rows": [{"pgid": process.pid, "status": "S"}],
                    "ps": {
                        "command": ps_command,
                        "returncode": 0,
                        "stdout": snapshot,
                        "stderr": "",
                    },
                }
            )
            with (
                mock.patch.object(
                    scratch.os,
                    "killpg",
                    side_effect=PermissionError("injected signal refusal"),
                ),
                mock.patch.object(
                    scratch.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess(
                        ps_command, 0, snapshot, ""
                    ),
                ) as inspect,
            ):
                try:
                    original_stop(process, drain=False, capture=capture)
                finally:
                    inspect.assert_called_once_with(
                        ps_command,
                        check=True,
                        capture_output=True,
                        text=True,
                        timeout=scratch.CHILD_GROUP_REAP_SECONDS,
                    )

        try:
            with mock.patch.object(
                scratch.ScratchWorkspace,
                "_kill_child_group",
                side_effect=refuse_after_drain,
            ):
                result = self.workspace.handle(
                    TOOL_NAME, self.request(command, kind="reading")
                )
        finally:
            for process in children:
                original_stop(process, drain=False)
        evidence = self.assert_released(result)
        measured = evidence["measurement_result"]
        self.assertEqual(measured["stdout"], '{"retained":23}\n')
        self.assertEqual(measured["stderr"], "retained stderr\n")
        self.assertEqual(measured["returncode"], 23)
        self.assertEqual(measured["observed_returncode"], 23)
        self.assertEqual(result["exit_code"], 23)
        self.assertEqual(evidence["native_command"], list(children[0].args))
        self.assertEqual(evidence["command"], command)
        self.assertIsNone(measured["primary_error"])
        self.assertEqual(
            measured["cleanup_errors"],
            [
                {
                    "type": "MeasurementGroupCleanupError",
                    "message": "measurement process group could not be stopped",
                    "diagnostic": diagnostics[0],
                }
            ],
        )
        self.assertFalse(measured["timed_out"])
        self.assertFalse(measured["output_limit_exceeded"])
        self.assertFalse(measured["interrupted"])
        self.assertFalse(evidence["measurement_valid"])
        self.assertFalse(result["measurement_valid"])
        self.assertEqual(
            evidence["snapshot_integrity"],
            {"unchanged": False, "head": None, "tracked_changes": None},
        )
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].returncode, 23)
        self.assertTrue(children[0].stdout.closed)
        self.assertTrue(children[0].stderr.closed)

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_timeout_and_partial_output_survive_group_cleanup_refusal(self) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import sys,time; print('timeout stdout',flush=True); "
            "print('timeout stderr',file=sys.stderr,flush=True); time.sleep(60)",
        ]
        original_stop = scratch.ScratchWorkspace._kill_child_group
        children = []

        def refuse_after_stop(process, *, drain=True, capture=None):
            self.assertFalse(drain)
            children.append(process)
            original_stop(process, drain=False, capture=capture)
            raise scratch.ScratchWorkspaceSafetyError(
                "injected post-timeout cleanup refusal"
            )

        try:
            with mock.patch.object(
                scratch.ScratchWorkspace,
                "_kill_child_group",
                side_effect=refuse_after_stop,
            ):
                result = self.workspace.handle(
                    TOOL_NAME, self.request(command, kind="reading", timeout=3)
                )
        finally:
            for process in children:
                original_stop(process, drain=False)
        evidence = self.assert_released(result)
        measured = evidence["measurement_result"]
        self.assertEqual(measured["stdout"], "timeout stdout\n")
        self.assertEqual(measured["stderr"], "timeout stderr\n")
        self.assertTrue(measured["timed_out"])
        self.assertFalse(measured["output_limit_exceeded"])
        self.assertIsNone(measured["returncode"])
        self.assertEqual(measured["observed_returncode"], -signal.SIGTERM)
        self.assertEqual(measured["primary_error"]["type"], "TimeoutExpired")
        self.assertEqual(
            measured["cleanup_errors"],
            [
                {
                    "type": "ScratchWorkspaceSafetyError",
                    "message": "injected post-timeout cleanup refusal",
                }
            ],
        )
        self.assertEqual(evidence["native_command"], list(children[0].args))
        self.assertFalse(evidence["measurement_valid"])
        self.assertFalse(result["measurement_valid"])
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].returncode, -signal.SIGTERM)
        self.assertTrue(children[0].stdout.closed)
        self.assertTrue(children[0].stderr.closed)

    def test_returning_previous_signal_handler_runs_after_measurement_cleanup(
        self,
    ) -> None:
        workspace = scratch.ScratchWorkspace(
            self.root, "worker:signal-order", ref=self.head
        )
        capture = scratch.MeasurementCapture(["fixture-child"])
        workspace.measurement_capture = capture
        workspace._active_measurement = mock.Mock(returncode=None)
        order = []

        def previous(received, frame):
            self.assertEqual(received, signal.SIGTERM)
            self.assertEqual(order, ["stop", "close"])
            order.append("previous")

        original_handler = signal.getsignal(signal.SIGTERM)
        signal.signal(signal.SIGTERM, previous)
        try:
            workspace._install_signal_cleanup()
            with (
                mock.patch.object(
                    workspace,
                    "_kill_child_group",
                    side_effect=lambda *args, **kwargs: order.append("stop"),
                ),
                mock.patch.object(
                    workspace, "close", side_effect=lambda: order.append("close")
                ),
            ):
                signal.getsignal(signal.SIGTERM)(signal.SIGTERM, None)
            self.assertIs(signal.getsignal(signal.SIGTERM), previous)
        finally:
            workspace._restore_signal_cleanup()
            signal.signal(signal.SIGTERM, original_handler)
        self.assertEqual(order, ["stop", "close", "previous"])
        self.assertIsNone(workspace._active_measurement)
        self.assertIsInstance(capture.primary_error, SystemExit)
        self.assertEqual(capture.primary_error.code, 128 + signal.SIGTERM)
        self.assertEqual(capture.cleanup_errors, [])

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_signal_cleanup_failure_skips_returning_previous_handler(self) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import os,sys,time; print('signal-fault stdout',flush=True); "
            "print('signal-fault stderr',file=sys.stderr,flush=True); "
            "os.close(1); os.close(2); time.sleep(60)",
        ]
        original_stop = scratch.ScratchWorkspace._kill_child_group
        original_exited = scratch._measurement_child_exited
        original_handler = signal.getsignal(signal.SIGTERM)
        children = []
        old_calls = []
        signalled = False

        def previous(received, frame):
            old_calls.append(received)

        def interrupt_after_pipes(process, capture=None):
            nonlocal signalled
            exited = original_exited(process, capture)
            if capture is not None and not signalled:
                self.assertFalse(exited)
                signalled = True
                signal.raise_signal(signal.SIGTERM)
            return exited

        def refuse_once(process, *, drain=True, capture=None):
            self.assertFalse(drain)
            if not children:
                children.append(process)
                raise scratch.ScratchWorkspaceSafetyError(
                    "injected signal cleanup refusal"
                )
            original_stop(process, drain=False, capture=capture)

        signal.signal(signal.SIGTERM, previous)
        try:
            with (
                mock.patch.object(
                    scratch,
                    "_measurement_child_exited",
                    side_effect=interrupt_after_pipes,
                ),
                mock.patch.object(
                    scratch.ScratchWorkspace,
                    "_kill_child_group",
                    side_effect=refuse_once,
                ),
                self.assertRaises(SystemExit) as interrupted,
            ):
                self.workspace.handle(
                    TOOL_NAME,
                    self.request(
                        command,
                        kind="reading",
                        timeout=3,
                        capabilities=["external-temporary-storage"],
                    ),
                )
        finally:
            signal.signal(signal.SIGTERM, original_handler)
            for process in children:
                original_stop(process, drain=False)
        self.assertTrue(signalled)
        self.assertEqual(old_calls, [])
        self.assertEqual(interrupted.exception.code, 128 + signal.SIGTERM)
        records = list(self.workspace.evidence_dir.glob("measurement-*.json"))
        self.assertEqual(len(records), 1)
        evidence = json.loads(records[0].read_text())
        measured = evidence["measurement_result"]
        self.assertEqual(measured["stdout"], "signal-fault stdout\n")
        self.assertEqual(measured["stderr"], "signal-fault stderr\n")
        self.assertIsNone(measured["returncode"])
        self.assertEqual(measured["observed_returncode"], -signal.SIGTERM)
        self.assertTrue(measured["interrupted"])
        self.assertFalse(measured["timed_out"])
        self.assertFalse(measured["output_limit_exceeded"])
        self.assertEqual(
            measured["primary_error"],
            {"type": "SystemExit", "message": str(128 + signal.SIGTERM)},
        )
        self.assertEqual(
            measured["cleanup_errors"],
            [
                {
                    "type": "ScratchWorkspaceSafetyError",
                    "message": "injected signal cleanup refusal",
                }
            ],
        )
        self.assertFalse(evidence["measurement_valid"])
        self.assertEqual(evidence["command"], command)
        self.assertEqual(evidence["native_command"], list(children[0].args))
        self.assertEqual(
            evidence["snapshot_integrity"],
            {"unchanged": False, "head": None, "tracked_changes": None},
        )
        closeout = evidence["owner_closeout"]
        self.assertTrue(closeout["clean"], closeout)
        for field in (
            "lease_absent",
            "registration_absent",
            "path_absent",
            "resource_path_absent",
        ):
            self.assertTrue(closeout[field], closeout)
        self.assertFalse(Path(closeout["path"]).exists())
        self.assertFalse(Path(closeout["resource_path"]).exists())
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        for path, value in self.protected_bytes.items():
            self.assertEqual(path.read_bytes(), value, str(path))
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].returncode, -signal.SIGTERM)
        self.assertTrue(children[0].stdout.closed)
        self.assertTrue(children[0].stderr.closed)

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_output_limit_retains_prefix_and_primary_when_cleanup_also_fails(
        self,
    ) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import os,time; os.write(1,b'bounded-prefix-'+b'x'*4096); time.sleep(60)",
        ]
        original_stop = scratch.ScratchWorkspace._kill_child_group
        children = []

        def refuse(process, *, drain=True, capture=None):
            self.assertFalse(drain)
            children.append(process)
            raise scratch.ScratchWorkspaceSafetyError(
                "cleanup refused before exit observation"
            )

        try:
            with mock.patch.object(
                scratch.ScratchWorkspace, "_kill_child_group", side_effect=refuse
            ):
                result = self.workspace.handle(
                    TOOL_NAME,
                    self.request(command, kind="reading", max_output_bytes=64),
                )
        finally:
            for process in children:
                original_stop(process, drain=False)
        evidence = self.assert_released(result)
        measured = evidence["measurement_result"]
        self.assertEqual(measured["stdout"], "bounded-prefix-" + "x" * 49)
        self.assertEqual(measured["stderr"], "")
        self.assertIsNone(measured["returncode"])
        self.assertIsNone(measured["observed_returncode"])
        self.assertFalse(measured["timed_out"])
        self.assertTrue(measured["output_limit_exceeded"])
        self.assertEqual(
            measured["primary_error"]["type"], "MeasurementOutputLimitError"
        )
        self.assertEqual(
            measured["cleanup_errors"],
            [
                {
                    "type": "ScratchWorkspaceSafetyError",
                    "message": "cleanup refused before exit observation",
                }
            ],
        )
        self.assertFalse(evidence["measurement_valid"])
        self.assertEqual(evidence["native_command"], list(children[0].args))
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].returncode, -signal.SIGTERM)
        self.assertTrue(children[0].stdout.closed)
        self.assertTrue(children[0].stderr.closed)

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_cleanup_observes_exited_leader_while_descendant_holds_pipes(self) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import subprocess,sys; "
            "holder=subprocess.Popen([sys.executable,'-B','-c','import time; time.sleep(60)']); "
            "print('exited-parent-stdout',flush=True); print(holder.pid,flush=True); "
            "print('exited-parent-stderr',file=sys.stderr,flush=True); sys.exit(23)",
        ]
        original_stop = scratch.ScratchWorkspace._kill_child_group
        children = []

        def refuse_group(process, *, drain=True, capture=None):
            self.assertFalse(drain)
            children.append(process)
            with mock.patch.object(
                scratch.os,
                "killpg",
                side_effect=PermissionError("injected group signal refusal"),
            ):
                original_stop(process, drain=False, capture=capture)

        try:
            with mock.patch.object(
                scratch.ScratchWorkspace, "_kill_child_group", side_effect=refuse_group
            ):
                result = self.workspace.handle(
                    TOOL_NAME, self.request(command, kind="reading", timeout=3)
                )
        finally:
            for process in children:
                original_stop(process, drain=False)
        evidence = self.assert_released(result)
        measured = evidence["measurement_result"]
        lines = measured["stdout"].splitlines()
        self.assertEqual(len(lines), 2)
        holder_pid = int(lines[1])
        self.addCleanup(self.kill_test_child, holder_pid)
        self.assertEqual(measured["stdout"], f"exited-parent-stdout\n{holder_pid}\n")
        self.assertEqual(measured["stderr"], "exited-parent-stderr\n")
        self.assertIsNone(result["exit_code"])
        self.assertIsNone(measured["returncode"])
        self.assertEqual(measured["observed_returncode"], 23)
        self.assertTrue(measured["timed_out"])
        self.assertEqual(measured["primary_error"]["type"], "TimeoutExpired")
        self.assertEqual(len(measured["cleanup_errors"]), 1)
        cleanup = measured["cleanup_errors"][0]
        self.assertEqual(cleanup["type"], "MeasurementGroupCleanupError")
        diagnostic = cleanup["diagnostic"]
        self.assertEqual(diagnostic["pgid"], children[0].pid)
        self.assertEqual(diagnostic["signal"], signal.SIGTERM)
        self.assertEqual(
            diagnostic["ps"]["command"], ["/bin/ps", "-axo", "pgid=,stat="]
        )
        self.assertEqual(diagnostic["ps"]["returncode"], 0)
        self.assertTrue(diagnostic["live_group_rows"])
        self.assertTrue(
            all(
                row["pgid"] == children[0].pid and not row["status"].startswith("Z")
                for row in diagnostic["live_group_rows"]
            )
        )
        self.assertFalse(evidence["measurement_valid"])
        self.assertEqual(evidence["native_command"], list(children[0].args))
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].returncode, 23)
        self.assertTrue(children[0].stdout.closed)
        self.assertTrue(children[0].stderr.closed)
        deadline = time.monotonic() + 2
        while self.alive(holder_pid) and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertFalse(
            self.alive(holder_pid), "fixture pipe holder survived real cleanup"
        )

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_signal_termination_is_interrupted_invalid_evidence(self) -> None:
        self.workspace.mark_admitted()
        for termination in (signal.SIGTERM, signal.SIGKILL):
            with self.subTest(signal=termination):
                command = [
                    sys.executable,
                    "-B",
                    "-c",
                    "import os, sys; print('partial reading', flush=True); "
                    "print('before interruption', file=sys.stderr, flush=True); "
                    f"os.kill(os.getpid(), {int(termination)})",
                ]
                result = self.workspace.handle(TOOL_NAME, self.request(command))
                evidence = self.assert_released(result)
                measured = evidence["measurement_result"]
                self.assertEqual(result["exit_code"], -termination)
                self.assertEqual(measured["returncode"], -termination)
                self.assertTrue(measured["interrupted"])
                self.assertFalse(result["measurement_valid"])
                self.assertFalse(evidence["measurement_valid"])
                self.assertEqual(measured["stdout"], "partial reading\n")
                self.assertEqual(measured["stderr"], "before interruption\n")
                self.assertFalse(measured["timed_out"])
                self.assertFalse(measured["output_limit_exceeded"])
                self.assertTrue(evidence["snapshot_integrity"]["unchanged"])
                self.assertEqual(
                    evidence["errors"], ["MEASUREMENT_INTERRUPTED_BY_SIGNAL"]
                )

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_shell_gate_writes_build_output_only_in_managed_checkout(self) -> None:
        self.workspace.mark_admitted()
        command = [
            "/bin/sh",
            "-c",
            "mkdir -p build && printf 'compiled\\n' > build/result && cat build/result",
        ]
        result = self.workspace.handle(TOOL_NAME, self.request(command, kind="gate"))
        evidence = self.assert_released(result)
        self.assertEqual(result["exit_code"], 0, evidence)
        self.assertEqual(evidence["command"], command)
        self.assertEqual(evidence["kind"], "gate")
        self.assertEqual(evidence["measurement_result"]["stdout"], "compiled\n")
        self.assertTrue(evidence["measurement_valid"])
        self.assertFalse(evidence["reusable_gate_record"])
        self.assertFalse((self.root / "build").exists())

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_changed_tracked_snapshot_is_invalid_even_after_zero_exit(self) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "from pathlib import Path; Path('tracked.txt').write_text('changed'); print('ran')",
        ]
        result = self.workspace.handle(TOOL_NAME, self.request(command))
        evidence = self.assert_released(result)
        self.assertEqual(evidence["measurement_result"]["returncode"], 0)
        self.assertFalse(evidence["measurement_valid"])
        self.assertFalse(evidence["snapshot_integrity"]["unchanged"])
        self.assertEqual(
            evidence["snapshot_integrity"]["tracked_changes"], ["tracked.txt"]
        )

    @staticmethod
    def alive(pid: int) -> bool:
        result = subprocess.run(
            ["ps", "-p", str(pid), "-o", "stat="],
            capture_output=True,
            text=True,
            check=False,
        )
        return (
            result.returncode == 0
            and bool(result.stdout.strip())
            and not result.stdout.strip().startswith("Z")
        )

    @classmethod
    def kill_test_child(cls, pid: int) -> None:
        if cls.alive(pid):
            with suppress(ProcessLookupError):
                os.kill(pid, signal.SIGKILL)

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_timeout_reaps_nested_same_group_child_and_releases_worktree(self) -> None:
        self.workspace.mark_admitted()
        child = "import os,signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); print(os.getpid(),flush=True); time.sleep(60)"
        parent = f"import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',{child!r}]); time.sleep(60)"
        started = time.monotonic()
        result = self.workspace.handle(
            # Both interpreters must start under the concurrent suite's load.
            # Three seconds still expires far before either 60-second sleeper.
            TOOL_NAME,
            self.request([sys.executable, "-B", "-c", parent], timeout=3),
        )
        elapsed = time.monotonic() - started
        evidence = result["evidence"]
        measured = evidence["measurement_result"]
        self.assertTrue(measured["timed_out"], evidence)
        self.assertIsNone(measured["returncode"])
        self.assertFalse(evidence["measurement_valid"])
        child_identity = measured["stdout"].strip()
        self.assertTrue(
            child_identity.isdecimal(),
            "the real nested child must report its PID before the timeout",
        )
        pid = int(child_identity)
        self.addCleanup(self.kill_test_child, pid)
        deadline = time.monotonic() + 2
        while self.alive(pid) and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertFalse(self.alive(pid), f"timed-out descendant {pid} survived")
        self.assertLess(elapsed, 12)
        self.assert_released(result)

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_output_bound_stops_process_and_retains_bounded_raw_prefix(self) -> None:
        self.workspace.mark_admitted()
        command = [
            sys.executable,
            "-B",
            "-c",
            "import os,time; os.write(1,b'x'*100000); time.sleep(60)",
        ]
        result = self.workspace.handle(
            TOOL_NAME, self.request(command, max_output_bytes=1024)
        )
        evidence = self.assert_released(result)
        measured = evidence["measurement_result"]
        self.assertTrue(measured["output_limit_exceeded"], evidence)
        self.assertFalse(measured["timed_out"])
        self.assertIsNone(measured["returncode"])
        self.assertFalse(evidence["measurement_valid"])
        self.assertGreater(len(measured["stdout"]), 0)
        self.assertLessEqual(
            len(measured["stdout"].encode()) + len(measured["stderr"].encode()), 1024
        )
        self.assertEqual(set(measured["stdout"]), {"x"})

    @unittest.skipUnless(sys.platform == "darwin", "actual macOS sandbox required")
    def test_host_sigterm_retains_interruption_and_releases_active_measurement(
        self,
    ) -> None:
        command = [
            sys.executable,
            "-B",
            "-c",
            "import os,time; from pathlib import Path; "
            "import sys; print('interrupted stdout',flush=True); "
            "print('interrupted stderr',file=sys.stderr,flush=True); "
            "Path('measurement-ready').write_text(str(os.getpid())); time.sleep(60)",
        ]
        evidence_directory = self.base / "interrupted-evidence"
        script = (
            "import json,sys; from pathlib import Path; "
            "from references import scratch_workspace as scratch; "
            "from tools.protected_workspace import ProtectedWorkspace,TOOL_NAME; "
            "workspace=ProtectedWorkspace(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),"
            "capacity_limits=scratch.CapacityLimits(**json.loads(sys.argv[5]))); "
            "workspace.mark_admitted(); "
            "workspace.handle(TOOL_NAME,json.loads(sys.argv[4]))"
        )
        host = subprocess.Popen(
            [
                sys.executable,
                "-B",
                "-c",
                script,
                str(self.root),
                self.head,
                str(evidence_directory),
                json.dumps(self.request(command, timeout=20)),
                json.dumps(MEASUREMENT_LIMITS.as_dict()),
            ],
            cwd=Path(__file__).resolve().parents[1],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        def stop_host() -> None:
            if host.poll() is None:
                host.terminate()
            try:
                host.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                host.kill()
                host.communicate(timeout=2)

        self.addCleanup(stop_host)
        child_pid = None
        worktree = None
        deadline = time.monotonic() + 10
        while host.poll() is None and time.monotonic() < deadline:
            rows = scratch.audit_workspace(self.root).rows
            for row in rows:
                ready = Path(row.path) / "measurement-ready"
                if ready.is_file():
                    child_pid = int(ready.read_text())
                    worktree = Path(row.path)
                    break
            if child_pid is not None:
                break
            time.sleep(0.05)
        self.assertIsNotNone(child_pid, "public measurement never started its child")
        assert child_pid is not None and worktree is not None
        self.addCleanup(self.kill_test_child, child_pid)
        host.send_signal(signal.SIGTERM)
        stdout, stderr = host.communicate(timeout=10)
        self.assertEqual(host.returncode, 128 + signal.SIGTERM, stdout + stderr)
        deadline = time.monotonic() + 2
        while self.alive(child_pid) and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertFalse(
            self.alive(child_pid), "interrupted measurement child survived"
        )
        self.assertFalse(worktree.exists())
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))
        records = list(evidence_directory.glob("measurement-*.json"))
        self.assertEqual(len(records), 1)
        evidence = json.loads(records[0].read_text())
        self.assertTrue(evidence["measurement_result"]["interrupted"])
        self.assertIsNone(evidence["measurement_result"]["returncode"])
        self.assertEqual(
            evidence["measurement_result"]["stdout"], "interrupted stdout\n"
        )
        self.assertEqual(
            evidence["measurement_result"]["stderr"], "interrupted stderr\n"
        )
        self.assertEqual(
            evidence["measurement_result"]["primary_error"]["type"], "SystemExit"
        )
        self.assertEqual(
            evidence["measurement_result"]["observed_returncode"], -signal.SIGTERM
        )
        self.assertFalse(evidence["measurement_valid"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(evidence["owner_closeout"]["path"], str(worktree))
        self.assertEqual(evidence["command"], command)
        self.assertEqual(self.git("status", "--porcelain"), "")
        for path, value in self.protected_bytes.items():
            self.assertEqual(path.read_bytes(), value)

    def test_admission_and_explicit_valid_arguments_precede_allocation(self) -> None:
        request = self.request([sys.executable, "-B", "acceptance.py"])
        with mock.patch.object(scratch.ScratchWorkspace, "_allocate") as allocate:
            with self.assertRaisesRegex(ValueError, "ADMISSION_REQUIRED"):
                self.workspace.handle(TOOL_NAME, request)
            allocate.assert_not_called()
        self.workspace.mark_admitted()
        malformed = [
            {key: value for key, value in request.items() if key != missing}
            for missing in request
            if missing != "action"
        ]
        malformed.extend(
            {**request, key: value}
            for key, value in (
                ("kind", "mutation"),
                ("kind", None),
                ("command", "true"),
                ("command", []),
                ("command", [""]),
                ("command", [sys.executable, 2]),
                ("command", [sys.executable, "bad\x00argument"]),
                ("timeout", 0),
                ("timeout", -1),
                ("timeout", True),
                ("timeout", float("inf")),
                ("timeout", float("nan")),
                ("max_output_bytes", 0),
                ("max_output_bytes", True),
                ("max_output_bytes", 1.5),
                ("max_live_owners", 0),
                ("max_live_owners", True),
                ("max_live_owners", 1.5),
                ("max_managed_bytes", 0),
                ("min_free_bytes", -1),
                ("root", str(self.base)),
                ("ref", self.head),
                ("owner", "another-owner"),
                ("overlays", ["tracked.txt"]),
                ("specs", ["probe.json"]),
                ("env", {"TMPDIR": str(self.base)}),
            )
        )
        for arguments in malformed:
            with (
                self.subTest(arguments=arguments),
                mock.patch.object(scratch.ScratchWorkspace, "_allocate") as allocate,
            ):
                with self.assertRaises((ValueError, scratch.ScratchWorkspaceError)):
                    self.workspace.handle(TOOL_NAME, arguments)
                allocate.assert_not_called()
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))
        self.assertEqual(self.git("status", "--porcelain"), "")


if __name__ == "__main__":
    unittest.main()
