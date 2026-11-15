"""Fresh ordinary measurements in the existing leased native write boundary.

This is a protected broker operation, not a probe spec, gate-reuse producer or
general host runner. The host owns evidence and Git administration; the command
can write only its disposable snapshot, including redirected temporary state.
"""

from __future__ import annotations

import hashlib
import importlib
import os
from pathlib import Path
import subprocess
import time
from collections.abc import Sequence
from typing import Any

scratch = importlib.import_module("references.scratch_workspace")


class InterruptedMeasurement(BaseException):
    """Let the broker save the interrupted evidence, then propagate cancellation."""

    def __init__(self, cause: KeyboardInterrupt | SystemExit, evidence: dict[str, Any]):
        self.cause, self.evidence = cause, evidence
        super().__init__(str(cause))


def _error_record(error: BaseException) -> dict[str, Any]:
    record: dict[str, Any] = {"type": type(error).__name__, "message": str(error)}
    if isinstance(error, scratch.MeasurementGroupCleanupError):
        record["diagnostic"] = error.diagnostic
    return record


def run_measurement(
    *,
    root: Path,
    expected_base: str,
    owner: str,
    measurement_owner: str,
    kind: str,
    command: list[str],
    capabilities: Sequence[str] = (),
    limits: Any,
    timeout: float,
    max_output_bytes: int,
) -> dict[str, Any]:
    """Capture one exact native command, then prove this owner's closeout.

    Negative native return codes indicate interrupted, invalid measurements.
    Positive exits remain valid observations, including shell-style exit codes.
    """
    workspace = scratch.ScratchWorkspace(
        root,
        owner=owner,
        ref=expected_base,
        capacity_limits=limits,
        capabilities=capabilities,
    )
    started = time.monotonic()
    result: dict[str, Any] = {
        "returncode": None,
        "observed_returncode": None,
        "stdout": "",
        "stderr": "",
        "timed_out": False,
        "output_limit_exceeded": False,
        "interrupted": False,
        "primary_error": None,
        "cleanup_errors": [],
    }
    integrity: dict[str, Any] = {
        "unchanged": False,
        "head": None,
        "tracked_changes": None,
    }
    errors: list[str] = []
    native_command: list[str] | None = None
    interruption: KeyboardInterrupt | SystemExit | None = None
    caught: BaseException | None = None
    # Validate availability before allocation, just as the probe route does.
    sandbox = None
    try:
        sandbox = scratch._child_sandbox_executable()
        scratch._child_git_executable()
        if not callable(getattr(os, "waitid", None)):
            raise scratch.ScratchWorkspaceSafetyError(
                "measurement process supervision unavailable"
            )
        with workspace:
            completed = workspace.run(
                command,
                timeout=timeout,
                check=False,
                _measurement_output_bytes=max_output_bytes,
            )
            native_command = list(completed.args)
            result.update(
                returncode=completed.returncode,
                stdout=completed.stdout,
                stderr=completed.stderr,
            )
            path = workspace.checkout_path
            head = scratch._run_git(path, ["rev-parse", "HEAD"]).stdout.strip()
            changed = scratch._run_git(
                path,
                ["diff", "--name-only", "--no-renames", "--no-ext-diff", "HEAD", "--"],
            ).stdout.splitlines()
            integrity = {
                "unchanged": head == expected_base and not changed,
                "head": head,
                "tracked_changes": changed,
            }
            if not integrity["unchanged"]:
                errors.append("MEASUREMENT_TRACKED_INPUTS_CHANGED")
    except (Exception, KeyboardInterrupt, SystemExit) as error:
        caught = error
        if isinstance(error, (KeyboardInterrupt, SystemExit)):
            interruption = error
            result["interrupted"] = True
    finally:
        # Signal/exception cleanup is also owned by ScratchWorkspace.__exit__.
        # An ambiguous release remains an explicit failure, never a clean claim.
        try:
            workspace.close()
        except Exception as error:
            errors.append(f"measurement cleanup: {type(error).__name__}: {error}")
            if workspace.measurement_capture is not None:
                workspace.measurement_capture.cleanup_errors.append(error)
    capture = workspace.measurement_capture
    if capture is not None:
        native_command = capture.command
        primary = capture.primary_error
        result.update(
            returncode=capture.returncode,
            observed_returncode=capture.observed_returncode,
            stdout=capture.stdout,
            stderr=capture.stderr,
            timed_out=isinstance(primary, subprocess.TimeoutExpired),
            output_limit_exceeded=isinstance(
                primary, scratch.MeasurementOutputLimitError
            ),
            primary_error=_error_record(primary) if primary is not None else None,
            cleanup_errors=[_error_record(error) for error in capture.cleanup_errors],
        )
        if isinstance(primary, (KeyboardInterrupt, SystemExit)):
            interruption = primary
            result["interrupted"] = True
        if capture.returncode is not None and capture.returncode < 0:
            result["interrupted"] = True
            errors.append("MEASUREMENT_INTERRUPTED_BY_SIGNAL")
        if primary is not None:
            errors.append(f"{type(primary).__name__}: {primary}")
        errors.extend(
            f"measurement cleanup: {type(error).__name__}: {error}"
            for error in capture.cleanup_errors
        )
        if caught is primary or any(
            caught is error for error in capture.cleanup_errors
        ):
            caught = None
    if caught is not None:
        errors.append(f"{type(caught).__name__}: {caught}")
        if result["primary_error"] is None:
            result["primary_error"] = _error_record(caught)
    try:
        closeout = scratch._owner_closeout(workspace)
    except scratch.ScratchWorkspaceError as error:
        closeout = scratch._unproven_owner_closeout(owner, str(error))
    if not closeout.clean:
        errors.append("MEASUREMENT_OWNER_CLOSEOUT_UNPROVEN")
    capacity = workspace.admission_evidence
    evidence = {
        "schema": "protected-measurement-v1",
        "kind": kind,
        "capabilities": list(workspace.capabilities),
        "source": os.fspath(root),
        "expected_base": expected_base,
        "owner": owner,
        "measurement_owner": measurement_owner,
        "command": command,
        "native_command": native_command,
        "cwd": closeout.path,
        "sandbox": {
            "executable": sandbox,
            "profile_sha256": hashlib.sha256(
                scratch._child_sandbox_profile(
                    external_temp_path=workspace.external_temp_path,
                    process_inspection=workspace.lease.process_inspection,
                ).encode()
            ).hexdigest(),
            "caller_remains_sandboxed": True,
            "process_inspection_exception": (
                '(allow process-exec (literal "/bin/ps") (with no-sandbox))'
                if workspace.lease.process_inspection
                else None
            ),
        },
        "external_temp_placement": workspace.external_temp_placement,
        "external_temp_resource_identity": (
            {
                "device": workspace.lease.external_temp_identity[0],
                "inode": workspace.lease.external_temp_identity[1],
            }
            if workspace.lease.external_temp_identity is not None
            else None
        ),
        "limits": limits.as_dict(),
        "timeout": timeout,
        "max_output_bytes": max_output_bytes,
        "duration_seconds": time.monotonic() - started,
        "capacity_admission": capacity.as_dict() if capacity is not None else None,
        "allocation_attempted": workspace.allocation_attempted,
        "allocation_created": workspace.allocation_created,
        "child_start_count": workspace.child_start_count,
        "measurement_result": result,
        "output_encoding": "utf-8; invalid bytes replaced",
        "snapshot_integrity": integrity,
        "owner_closeout": closeout.as_dict(),
        "measurement_valid": not errors
        and result["returncode"] is not None
        and integrity["unchanged"],
        "errors": errors,
        "reusable_gate_record": False,
    }
    if interruption is not None:
        raise InterruptedMeasurement(interruption, evidence)
    return evidence
