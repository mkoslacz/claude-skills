"""Closed host operations for a read-only protected verifier.

The model never receives a writable source checkout or a general host command
runner. The app-server invokes this broker for the existing managed-probe
boundary and for exclusive evidence publication. Git administration stays in
the trusted helper; probe children retain its narrower native write boundary.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import secrets
import stat
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from typing import Any

from tools import evidence_retention, host_gate_lock

scratch = importlib.import_module("references.scratch_workspace")
DEFAULT_CAPACITY_LIMITS = scratch.CapacityLimits(
    max_live_owners=1,
    max_managed_bytes=1_000_000_000,
    min_free_bytes=100_000_000,
)

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
TOOL_NAME = "plumbrule_workspace"
DYNAMIC_TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "name": TOOL_NAME,
        "description": (
            "Protected verifier host operations. Source/ref/owner are pinned by "
            "the launcher. Probes and ordinary measurements require admission. "
            "Report drafts remain outside the source checkout and never publish "
            "or close lifecycle work themselves."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "enum": ["run-probes", "run-measurement", "audit", "save-report"]
                },
                "kind": {"enum": ["reading", "acceptance", "gate"]},
                "lock_class": {"enum": list(host_gate_lock.LOCK_CLASSES)},
                "command": {
                    "type": "array",
                    "minItems": 1,
                    "items": {"type": "string"},
                },
                "capabilities": {
                    "type": "array",
                    "uniqueItems": True,
                    "items": {
                        "type": "string",
                        "enum": [
                            "external-temporary-storage",
                            "process-inspection",
                        ],
                    },
                },
                "max_output_bytes": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 67108864,
                },
                "specs": {"type": "array", "items": {"type": "string"}},
                "dependency_overlays": {
                    "type": "array",
                    "uniqueItems": True,
                    "items": {"type": "string"},
                },
                "spec_documents": {
                    "type": "object",
                    "additionalProperties": {"type": "string"},
                },
                "max_live_owners": {"type": "integer", "minimum": 1},
                "max_managed_bytes": {"type": "integer", "minimum": 1},
                "min_free_bytes": {"type": "integer", "minimum": 1},
                "timeout": {"type": "number", "exclusiveMinimum": 0},
                "text": {"type": "string"},
            },
            "required": ["action"],
            "additionalProperties": False,
        },
    }
]

PROMPT_BRIDGE = """The source checkout and ordinary shell remain read-only.
Perform verification and report mechanics yourself; do not spawn or delegate to child agents.
Use the generated protected-admission tool before judging implementation meaning.
Copy its report_envelope verbatim into the Verification moment Protected admission field.
For ordinary Read how readings, acceptance sweeps and required non-reusable gates,
call plumbrule_workspace action run-measurement, kind reading/acceptance/gate,
command as the exact argv (including an existing sh -c gate block), explicit timeout,
max_output_bytes (at most 64 MiB) and the three capacity limits below. A gate or
acceptance holds the whole host gate pool unless lock_class names light or medium. Capabilities
are omitted by default. Request `external-temporary-storage` only for a documented
prerequisite that must observe a temp directory outside Git; request
`process-inspection` only for the documented native `/bin/ps` own-PID check. Those
capabilities are lease-bound; the external temp resource is counted and removed with
the checkout, while only the exact `/bin/ps` child receives its narrow no-sandbox
execution rule and its caller stays sandboxed. The command protects source and shared
Git, records raw output/native exit and proves cleanup.
The host pins the capacity limits in the protected-admission envelope (defaults:
max_live_owners=1, max_managed_bytes=1,000,000,000, min_free_bytes=100,000,000);
copy that exact set into every run-probes and run-measurement call.
Keep child processes in the foreground/process group; do not launch detached daemons.
Follow full-measurements.md for measurement ownership and existing gate-reuse decisions.
A valid measurement can report a negative product result; it is not a mutation probe,
test-count adapter or reusable full-gate-run record. Cite its saved evidence path/hash.
For managed probes call plumbrule_workspace with action run-probes, source-relative
specs, and the existing explicit max_live_owners/max_managed_bytes/min_free_bytes
limits; it pins this checkout, exact base and fresh verifier owner, runs the canonical
managed helper on the host, and returns authentic probe and cleanup evidence.
Author independent new probes with spec_documents, a mapping from new source-relative
spec paths to their complete JSON text. Those bytes are validated and materialized only
inside the managed checkout; existing source paths cannot be replaced. The result retains
the exact generated spec bytes and their digests alongside native probe evidence.
A Git-ignored dependency directory the probes need (for example lib/vendor) goes in
dependency_overlays; it is copied into the managed checkout, never into the source.
Do not invoke the nested scratch shell route or reconstruct admission receipts.
Use action audit for the canonical managed-worktree audit. Use action save-report
with the complete report text to create an exclusive draft outside the source;
publication still requires the ordinary report preflight and lifecycle gates.
The tool cannot edit source files, run arbitrary host commands, overwrite evidence,
choose another base, or authorize another implementation attempt.
"""


def _gate_lock_wait_seconds(timeout: float) -> float:
    if os.environ.get(host_gate_lock.WAIT_ENVIRONMENT):
        return host_gate_lock.wait_bound()
    return max(float(timeout), host_gate_lock.DEFAULT_WAIT_SECONDS)


class ProtectedWorkspaceError(ValueError):
    """A verifier requested authority outside its closed workspace contract."""


def _excluded_work_root(repo: Path) -> Path | None:
    """*repo*'s work root while its ``info/exclude`` carries the resolver's line."""
    try:
        common = evidence_retention.common_dir(repo)
    except RuntimeError:
        return None
    if not evidence_retention.excludes_work_root(common):
        return None
    return common.parent / evidence_retention.WORK_ROOT


def assert_external_paths(root: Path, paths: Mapping[str, Path]) -> None:
    """Host output paths must not modify source, shared Git or toolkit files.

    A work root inside a protected checkout is carved out of it, but only for
    that checkout: a path the work root holds that also lies under another
    protected parent (a linked worktree inside it, the shared Git directory)
    stays refused.
    """
    identity = scratch.resolve_repository(root)
    protected = (identity.source_root, identity.common_dir, TOOLKIT_ROOT)
    work_roots = [
        work
        for work in (
            _excluded_work_root(identity.source_root),
            _excluded_work_root(TOOLKIT_ROOT),
        )
        if work is not None
    ]
    for name, path in paths.items():
        resolved = path.resolve()
        if any(
            resolved.is_relative_to(parent)
            and not any(
                resolved.is_relative_to(work) and work.is_relative_to(parent)
                for work in work_roots
            )
            for parent in protected
        ):
            raise ProtectedWorkspaceError(
                f"PROTECTED_OUTPUT_PATH: {name} must be outside source, shared Git and toolkit"
            )


def _git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "-C", str(root), *arguments],
        check=True,
        capture_output=True,
        text=True,
        timeout=scratch.GIT_PLUMBING_TIMEOUT_SECONDS,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
    )
    return result.stdout.strip()


class ProtectedWorkspace:
    """One launch's pinned, host-owned scratch/evidence scope; never a store."""

    def __init__(
        self,
        root: Path,
        expected_base: str,
        evidence_dir: Path | None = None,
        *,
        capacity_limits: Any = DEFAULT_CAPACITY_LIMITS,
    ) -> None:
        self.root = root.resolve(strict=True)
        self.identity = scratch.resolve_repository(self.root)
        self.expected_base = scratch.resolve_full_sha(self.identity, expected_base)
        self.owner = "verifier:" + secrets.token_hex(16)
        self._assert_source()
        if evidence_dir is not None:
            assert_external_paths(self.root, {"evidence": evidence_dir})
        if evidence_dir is None:
            parent = evidence_retention.provision_kind(self.root, "scratch")
            assert_external_paths(self.root, {"evidence parent": parent})
            evidence_dir = Path(
                tempfile.mkdtemp(prefix="protected-verifier-", dir=parent)
            )
        else:
            evidence_dir.mkdir(mode=0o700, parents=False, exist_ok=False)
        self.evidence_dir = evidence_dir.resolve(strict=True)
        assert_external_paths(self.root, {"evidence": self.evidence_dir})
        self._directory_identity = self.evidence_dir.stat()
        if not isinstance(capacity_limits, scratch.CapacityLimits):
            raise ProtectedWorkspaceError("invalid protected workspace capacity limits")
        self.capacity_limits = capacity_limits
        self._admitted = False
        self.measurement_owner = self.owner
        self._sequence = 0

    def _assert_source(self) -> None:
        if _git(self.root, "rev-parse", "HEAD") != self.expected_base:
            raise ProtectedWorkspaceError("PROTECTED_HEAD_CHANGED")
        if _git(self.root, "status", "--porcelain=v1", "--untracked-files=all"):
            raise ProtectedWorkspaceError("PROTECTED_SOURCE_DIRTY")

    def mark_admitted(self, execution_owner: str | None = None) -> None:
        """Host calls only after the native protected admission validator passes."""
        self._assert_source()
        if execution_owner is not None:
            if not isinstance(execution_owner, str) or not execution_owner.strip():
                raise ProtectedWorkspaceError("protected measurement owner is missing")
            self.measurement_owner = execution_owner
        self._admitted = True

    def capacity_readiness(
        self,
        limits: Any,
        dependency_overlays: Sequence[str] = (),
    ) -> dict[str, int]:
        """Prove free space for the pinned checkout and declared dependency overlays."""
        self._assert_source()
        if not isinstance(limits, scratch.CapacityLimits):
            raise ProtectedWorkspaceError("explicit managed capacity limits required")
        if isinstance(dependency_overlays, (str, bytes)) or not isinstance(
            dependency_overlays, Sequence
        ):
            raise ProtectedWorkspaceError("dependency_overlays must be a path list")
        dependencies = self._dependency_overlays(list(dependency_overlays))
        allocation_root = scratch._nearest_existing_directory(
            scratch.managed_root_for(self.identity)
        )
        pinned = scratch._estimate_checkout_capacity(
            self.identity, self.expected_base, allocation_root
        )
        _, live = scratch._snapshot_declared_overlays(
            self.root, dependencies, allocation_root
        )
        estimate = scratch._combined_checkout_estimate(pinned, live)
        free_bytes = scratch._free_bytes(allocation_root, scratch.shutil.disk_usage)
        required = (
            limits.max_live_owners * estimate.allocated_bytes + limits.min_free_bytes
        )
        if free_bytes < required:
            shortfall = required - free_bytes
            raise ProtectedWorkspaceError(
                "PROTECTED_CAPACITY_UNAVAILABLE: "
                f"free {free_bytes} < {limits.max_live_owners}×estimate "
                f"{estimate.allocated_bytes} + reserve {limits.min_free_bytes} "
                f"(shortfall {shortfall}); free at least {shortfall} bytes"
            )
        return {
            "estimate_bytes": estimate.allocated_bytes,
            "free_bytes": free_bytes,
        }

    def _save(self, name: str, content: str) -> dict[str, Any]:
        current = self.evidence_dir.lstat()
        if self.evidence_dir.is_symlink() or (
            current.st_dev,
            current.st_ino,
        ) != (self._directory_identity.st_dev, self._directory_identity.st_ino):
            raise ProtectedWorkspaceError("protected evidence directory replaced")
        path = self.evidence_dir / name
        # O_EXCL rejects both existing regular files and symlinks. No model input
        # reaches name: only the closed host names below are allowed.
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(content)
        return {
            "path": str(path),
            "sha256": hashlib.sha256(content.encode()).hexdigest(),
        }

    def save_evidence(self, name: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        """Publish authentic host observations; never exposed as a model tool."""
        if name not in {"admission.json", "readiness.json"}:
            raise ProtectedWorkspaceError("unknown protected evidence name")
        if name == "admission.json":
            from tools.protected_runtime_record import canonical_json

            return self._save(name, canonical_json(payload) + "\n")
        return self._save(name, json.dumps(payload, indent=2) + "\n")

    def readiness(self, binary: Path) -> dict[str, Any]:
        """Exercise actual Codex denial and required host powers before dispatch."""
        self._assert_source()
        sandbox = scratch._child_sandbox_executable()
        git = scratch._child_git_executable()
        if not callable(getattr(os, "waitid", None)):
            raise ProtectedWorkspaceError(
                "protected measurement process supervision unavailable"
            )
        if scratch._process_start_identity(os.getpid()) is None:
            raise ProtectedWorkspaceError("protected host process identity unavailable")
        # Check target Git administration and scratch publication, removing the
        # capability files immediately. No product checkout is materialised here.
        for parent in (self.identity.common_dir, self.evidence_dir):
            descriptor, capability_path = tempfile.mkstemp(
                prefix="protected-capability-", dir=parent
            )
            os.close(descriptor)
            Path(capability_path).unlink()
        with scratch._registry_transaction(self.identity):
            administration = self.identity.common_dir / "worktrees"
            created = not administration.exists()
            if created:
                administration.mkdir()
            try:
                descriptor, capability_path = tempfile.mkstemp(
                    prefix="protected-capability-", dir=administration
                )
                os.close(descriptor)
                Path(capability_path).unlink()
            finally:
                if created:
                    administration.rmdir()
        with tempfile.TemporaryDirectory(
            prefix="protected-sandbox-check-"
        ) as temporary:
            outside = Path(temporary).resolve()
            candidates = [
                self.root / (".protected-denial-" + secrets.token_hex(8)),
                self.evidence_dir / "sandbox-must-not-write",
                outside / "sandbox-must-not-write",
            ]
            script = (
                "import json; from pathlib import Path\n"
                "paths=json.loads("
                + repr(json.dumps([str(p) for p in candidates]))
                + ")\n"
                "denied=[]\n"
                "for value in paths:\n"
                " try: Path(value).write_text('unexpected sandbox write')\n"
                " except PermissionError: denied.append(value)\n"
                "print(json.dumps(denied))\n"
            )
            command = [
                str(binary),
                "sandbox",
                "-P",
                ":read-only",
                "-C",
                str(self.root),
                sys.executable,
                "-I",
                "-B",
                "-c",
                script,
            ]
            observed = subprocess.run(
                command,
                check=False,
                capture_output=True,
                text=True,
                timeout=scratch.GIT_PLUMBING_TIMEOUT_SECONDS,
            )
            expected = [str(path) for path in candidates]
            leaked = [path for path in candidates if path.exists()]
            for path in leaked:
                path.unlink()
            if (
                observed.returncode
                or leaked
                or observed.stdout.strip() != json.dumps(expected)
            ):
                raise ProtectedWorkspaceError(
                    "PROTECTED_SANDBOX_UNAVAILABLE: actual read-only boundary failed: "
                    + observed.stderr.strip()
                )
        result = {
            "schema": "protected-workspace-readiness-v1",
            "binary": str(binary),
            "source": str(self.root),
            "expected_base": self.expected_base,
            "sandbox": ":read-only",
            "source_evidence_and_outside_writes": "denied",
            "host_git_administration": "available",
            "host_managed_child_boundary": sandbox,
            "host_git": git,
            "model_task_started": False,
        }
        self.save_evidence("readiness.json", result)
        return result

    def handle(self, name: str, arguments: Mapping[str, Any]) -> dict[str, Any]:
        if name != TOOL_NAME or not isinstance(arguments, Mapping):
            raise ProtectedWorkspaceError("unknown protected workspace operation")
        action = arguments.get("action")
        allowed = {
            "audit": {"action"},
            "save-report": {"action", "text"},
            "run-measurement": {
                "action",
                "kind",
                "command",
                "timeout",
                "max_output_bytes",
                "capabilities",
                "lock_class",
                "max_live_owners",
                "max_managed_bytes",
                "min_free_bytes",
            },
            "run-probes": {
                "action",
                "specs",
                "spec_documents",
                "dependency_overlays",
                "max_live_owners",
                "max_managed_bytes",
                "min_free_bytes",
                "timeout",
            },
        }
        if (
            not isinstance(action, str)
            or action not in allowed
            or set(arguments) - allowed[action]
        ):
            raise ProtectedWorkspaceError("unknown protected workspace fields/action")
        if action == "save-report":
            content = arguments.get("text")
            if (
                not isinstance(content, str)
                or not content.strip()
                or len(content.encode()) > 4 * 1024 * 1024
            ):
                raise ProtectedWorkspaceError(
                    "report text must be nonempty and at most 4 MiB"
                )
            self._sequence += 1
            return self._save(f"report-draft-{self._sequence}.md", content)
        self._assert_source()
        if action == "audit":
            return dict(scratch.audit_workspace(self.root).as_dict())
        if not self._admitted:
            raise ProtectedWorkspaceError("PROTECTED_ADMISSION_REQUIRED")
        if action == "run-measurement":
            return self._measure(arguments)
        documents = arguments.get("spec_documents", {})
        if not isinstance(documents, Mapping) or not all(
            isinstance(path, str) and isinstance(content, str)
            for path, content in documents.items()
        ):
            raise ProtectedWorkspaceError("spec_documents must map paths to JSON text")
        if (
            sum(len(content.encode()) for content in documents.values())
            > 4 * 1024 * 1024
        ):
            raise ProtectedWorkspaceError("generated probe specs exceed 4 MiB")
        specs = arguments.get("specs", list(documents))
        if (
            not isinstance(specs, list)
            or not specs
            or not all(isinstance(value, str) for value in specs)
        ):
            raise ProtectedWorkspaceError("probe specs must be a nonempty path list")
        for value in specs:
            relative = scratch._safe_relative_path(value)
            # Verification reads exact committed source. There is no broker path
            # for writing specs, overlays or implementation into the source tree.
            if self.root.joinpath(relative).is_symlink():
                raise ProtectedWorkspaceError("probe spec cannot be a symlink")
        try:
            limits = scratch.CapacityLimits(
                max_live_owners=arguments["max_live_owners"],
                max_managed_bytes=arguments["max_managed_bytes"],
                min_free_bytes=arguments["min_free_bytes"],
            )
        except KeyError as error:
            raise ProtectedWorkspaceError(
                "explicit managed capacity limits required"
            ) from error
        if limits != self.capacity_limits:
            raise ProtectedWorkspaceError(
                "run-probes capacity limits differ from the pinned workspace limits"
            )
        timeout = arguments.get("timeout", scratch.CHILD_PROBE_TIMEOUT_SECONDS)
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ProtectedWorkspaceError("probe timeout must be finite and positive")
        dependencies = self._dependency_overlays(
            arguments.get("dependency_overlays", [])
        )
        status, evidence = scratch._run_probes(
            repository=self.root,
            ref=self.expected_base,
            owner=self.owner,
            specs=specs,
            overlays=dependencies,
            limits=limits,
            child_timeout=timeout,
            generated_specs={
                path: content.encode("utf-8") for path, content in documents.items()
            },
        )
        self._assert_source()
        self._sequence += 1
        saved = self._save(
            f"managed-probes-{self._sequence}.json",
            json.dumps(evidence, indent=2) + "\n",
        )
        return {"exit_code": status, "evidence": evidence, **saved}

    def _dependency_overlays(self, values: Any) -> tuple[Path, ...]:
        """Admit only Git-ignored, untracked directories as dependency overlays.

        Verification reads exact committed source, so a dependency overlay may
        carry nothing the pinned base tracks: each entry is a source-relative
        directory reached without a symlink, Git ignores it, and the base tracks
        no path under it. The managed helper copies it into the managed checkout
        as a directory tree; nothing is written to the source.
        """
        if not isinstance(values, list) or not all(
            isinstance(value, str) for value in values
        ):
            raise ProtectedWorkspaceError("dependency_overlays must be a path list")
        if len(set(values)) != len(values):
            raise ProtectedWorkspaceError("dependency_overlays repeats a path")
        admitted: list[Path] = []
        for value in values:
            relative = scratch._safe_relative_path(value)
            current = self.root
            info: os.stat_result | None = None
            for part in relative.parts:
                current = current / part
                try:
                    info = current.lstat()
                except OSError as error:
                    raise ProtectedWorkspaceError(
                        f"dependency overlay is missing: {value}"
                    ) from error
                if stat.S_ISLNK(info.st_mode):
                    raise ProtectedWorkspaceError(
                        f"dependency overlay crosses a symlink: {value}"
                    )
            if info is None or not stat.S_ISDIR(info.st_mode):
                raise ProtectedWorkspaceError(
                    f"dependency overlay is not a directory: {value}"
                )
            # check-ignore takes literal paths after `--`; it rejects
            # --literal-pathspecs, which only the ls-tree pathspec below needs.
            ignored = subprocess.run(
                [
                    "git",
                    "-c",
                    "core.fsmonitor=false",
                    "-C",
                    str(self.root),
                    "check-ignore",
                    "-q",
                    "--",
                    relative.as_posix(),
                ],
                capture_output=True,
                text=True,
                timeout=scratch.GIT_PLUMBING_TIMEOUT_SECONDS,
                env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
            )
            if ignored.returncode != 0:
                raise ProtectedWorkspaceError(
                    f"dependency overlay is not ignored by Git: {value}"
                )
            if _git(
                self.root,
                "--literal-pathspecs",
                "ls-tree",
                "-r",
                "--name-only",
                self.expected_base,
                "--",
                relative.as_posix(),
            ):
                raise ProtectedWorkspaceError(
                    f"dependency overlay holds a tracked path: {value}"
                )
            admitted.append(relative)
        return tuple(admitted)

    def _measure(self, arguments: Mapping[str, Any]) -> dict[str, Any]:
        from tools.managed_measurement import InterruptedMeasurement, run_measurement

        kind, command = arguments.get("kind"), arguments.get("command")
        capabilities = arguments.get("capabilities", [])
        if (
            not isinstance(capabilities, list)
            or any(not isinstance(value, str) for value in capabilities)
            or len(capabilities) != len(set(capabilities))
            or not set(capabilities) <= scratch._MEASUREMENT_CAPABILITIES
        ):
            raise ProtectedWorkspaceError(
                "measurement capabilities must be a unique list of supported values"
            )
        if kind not in ("reading", "acceptance", "gate"):
            raise ProtectedWorkspaceError(
                "measurement kind must be reading, acceptance or gate"
            )
        lock_class = arguments.get("lock_class", "heavy")
        if lock_class not in host_gate_lock.LOCK_CLASSES:
            raise ProtectedWorkspaceError(
                "measurement lock_class must be light, medium or heavy"
            )
        if (
            not isinstance(command, list)
            or not command
            or not all(isinstance(part, str) and "\x00" not in part for part in command)
            or not command[0].strip()
            or sum(len(part.encode()) for part in command) > 1024 * 1024
        ):
            raise ProtectedWorkspaceError(
                "measurement command must be a nonempty exact argv list, at most 1 MiB"
            )
        try:
            scratch.ScratchWorkspace._validate_child_command(
                command, ordinary_measurement=True
            )
            limits = scratch.CapacityLimits(
                max_live_owners=arguments["max_live_owners"],
                max_managed_bytes=arguments["max_managed_bytes"],
                min_free_bytes=arguments["min_free_bytes"],
            )
        except (KeyError, scratch.ScratchWorkspaceSafetyError) as error:
            raise ProtectedWorkspaceError(
                f"measurement command/explicit capacity limits: {error}"
            ) from error
        if limits != self.capacity_limits:
            raise ProtectedWorkspaceError(
                "run-measurement capacity limits differ from the pinned workspace limits"
            )
        timeout = arguments.get("timeout")
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ProtectedWorkspaceError(
                "measurement timeout must be explicit, finite and positive"
            )
        output_limit = arguments.get("max_output_bytes")
        if (
            isinstance(output_limit, bool)
            or not isinstance(output_limit, int)
            or not 0 < output_limit <= 64 * 1024 * 1024
        ):
            raise ProtectedWorkspaceError(
                "measurement max_output_bytes must be explicit, positive and at most 64 MiB"
            )
        interruption: InterruptedMeasurement | None = None
        try:
            serialized: contextlib.AbstractContextManager[object] = (
                host_gate_lock.hold(
                    f"protected {kind} measurement for {self.owner}",
                    wait_seconds=_gate_lock_wait_seconds(timeout),
                    lock_class=lock_class,
                )
                if kind in ("acceptance", "gate")
                else contextlib.nullcontext()
            )
            with serialized:
                evidence = run_measurement(
                    root=self.root,
                    expected_base=self.expected_base,
                    owner=self.owner,
                    measurement_owner=self.measurement_owner,
                    kind=kind,
                    command=command,
                    capabilities=capabilities,
                    limits=limits,
                    timeout=timeout,
                    max_output_bytes=output_limit,
                )
        except InterruptedMeasurement as interrupted:
            interruption = interrupted
            evidence = interrupted.evidence
        except host_gate_lock.HostGateInterrupted as interrupted:
            # A Ctrl-C while waiting cancels the broker as it does mid-measurement.
            raise KeyboardInterrupt(str(interrupted)) from interrupted
        except (
            host_gate_lock.HostGateBusy,
            host_gate_lock.HostGateUnavailable,
        ) as error:
            raise ProtectedWorkspaceError(
                f"{error}; the {kind} measurement did not run"
            ) from error
        self._assert_source()
        evidence["source_unchanged"] = True
        self._sequence += 1
        saved = self._save(
            f"measurement-{self._sequence}.json", json.dumps(evidence, indent=2) + "\n"
        )
        if interruption is not None:
            raise interruption.cause
        result = evidence["measurement_result"]
        preview = {
            **evidence,
            "measurement_result": {
                **result,
                "stdout": result["stdout"][:8000],
                "stderr": result["stderr"][:8000],
            },
        }
        return {
            "exit_code": result["returncode"],
            "measurement_valid": evidence["measurement_valid"],
            "output_is_preview": len(result["stdout"]) > 8000
            or len(result["stderr"]) > 8000,
            "evidence": preview,
            **saved,
        }
