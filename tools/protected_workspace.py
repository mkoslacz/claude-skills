"""Closed host operations for a read-only protected verifier.

The model never receives a writable source checkout or a general host command
runner. The app-server invokes this broker for the existing managed-probe
boundary and for exclusive evidence publication. Git administration stays in
the trusted helper; probe children retain its narrower native write boundary.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
from collections.abc import Mapping
from typing import Any

scratch = importlib.import_module("references.scratch_workspace")

TOOL_NAME = "plumbrule_workspace"
DYNAMIC_TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "name": TOOL_NAME,
        "description": (
            "Protected verifier host operations. Source/ref/owner are pinned by "
            "the launcher. Managed probes require prior protected admission. "
            "Report drafts remain outside the source checkout and never publish "
            "or close lifecycle work themselves."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"enum": ["run-probes", "audit", "save-report"]},
                "specs": {"type": "array", "items": {"type": "string"}},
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
For managed probes call plumbrule_workspace with action run-probes, source-relative
specs, and the existing explicit max_live_owners/max_managed_bytes/min_free_bytes
limits; it pins this checkout, exact base and fresh verifier owner, runs the canonical
managed helper on the host, and returns authentic probe and cleanup evidence.
Author independent new probes with spec_documents, a mapping from new source-relative
spec paths to their complete JSON text. Those bytes are validated and materialized only
inside the managed checkout; existing source paths cannot be replaced. The result retains
the exact generated spec bytes and their digests alongside native probe evidence.
Do not invoke the nested scratch shell route or reconstruct admission receipts.
Use action audit for the canonical managed-worktree audit. Use action save-report
with the complete report text to create an exclusive draft outside the source;
publication still requires the ordinary report preflight and lifecycle gates.
The tool cannot edit source files, run arbitrary host commands, overwrite evidence,
choose another base, or authorize another implementation attempt.
"""


class ProtectedWorkspaceError(ValueError):
    """A verifier requested authority outside its closed workspace contract."""


def assert_external_paths(root: Path, paths: Mapping[str, Path]) -> None:
    """Host output paths must not modify source, shared Git or toolkit files."""
    identity = scratch.resolve_repository(root)
    protected = (
        identity.source_root,
        identity.common_dir,
        Path(__file__).resolve().parents[1],
    )
    for name, path in paths.items():
        resolved = path.resolve()
        if any(resolved.is_relative_to(parent) for parent in protected):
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
        self, root: Path, expected_base: str, evidence_dir: Path | None = None
    ) -> None:
        self.root = root.resolve(strict=True)
        self.identity = scratch.resolve_repository(self.root)
        self.expected_base = scratch.resolve_full_sha(self.identity, expected_base)
        self.owner = "verifier:" + secrets.token_hex(16)
        self._assert_source()
        if evidence_dir is not None:
            assert_external_paths(self.root, {"evidence": evidence_dir})
        if evidence_dir is None:
            assert_external_paths(
                self.root, {"evidence parent": Path(tempfile.gettempdir())}
            )
            evidence_dir = Path(tempfile.mkdtemp(prefix="protected-verifier-"))
        else:
            evidence_dir.mkdir(mode=0o700, parents=False, exist_ok=False)
        self.evidence_dir = evidence_dir.resolve(strict=True)
        if self.evidence_dir.is_relative_to(self.root):
            raise ProtectedWorkspaceError("protected evidence must be outside source")
        self._directory_identity = self.evidence_dir.stat()
        self._admitted = False
        self._sequence = 0

    def _assert_source(self) -> None:
        if _git(self.root, "rev-parse", "HEAD") != self.expected_base:
            raise ProtectedWorkspaceError("PROTECTED_HEAD_CHANGED")
        if _git(self.root, "status", "--porcelain=v1", "--untracked-files=all"):
            raise ProtectedWorkspaceError("PROTECTED_SOURCE_DIRTY")

    def mark_admitted(self) -> None:
        """Host calls only after the native protected admission validator passes."""
        self._assert_source()
        self._admitted = True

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
            "run-probes": {
                "action",
                "specs",
                "spec_documents",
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
        timeout = arguments.get("timeout", scratch.CHILD_PROBE_TIMEOUT_SECONDS)
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ProtectedWorkspaceError("probe timeout must be finite and positive")
        status, evidence = scratch._run_probes(
            repository=self.root,
            ref=self.expected_base,
            owner=self.owner,
            specs=specs,
            overlays=(),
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
