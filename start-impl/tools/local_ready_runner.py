#!/usr/bin/env python3
"""Run one compiled start-impl ready layer through explicit local argv vectors.

This is intentionally a process boundary, not a lineage writer or client
adapter.  Its external receipt records only local child-process lifecycle
facts; it cannot prove implementation quality, graph integration,
verification, handoff delivery, or UI presentation.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from execution_contract import (
    ContractError,
    compile_local_ready_launch_request,
    compile_local_ready_process_receipt,
    load_json,
    prepare_external_output,
    write_prepared_json,
)
from round_manifest import source_bound_compiled_manifest_guide_bytes


@dataclass
class RunningLaunch:
    """One child that was successfully created from a validated descriptor."""

    descriptor: dict[str, object]
    process: Any


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse one local-ready execution request."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args(argv)


def _record(
    descriptor: dict[str, object],
    *,
    started: bool,
    state: str,
    exit_code: int | None,
) -> dict[str, object]:
    """Keep every receipt row limited to the frozen process-fact schema."""

    return {
        "workstream_id": descriptor["workstream_id"],
        "argv_digest": descriptor["argv_digest"],
        "worktree": descriptor["worktree"],
        "started": started,
        "state": state,
        "exit_code": exit_code,
    }


def _reap_after_cancellation(
    launches: list[RunningLaunch],
) -> list[dict[str, object]]:
    """Terminate then reap unresolved children in descriptor order.

    This function is only reached after the full initial spawn loop has either
    completed or failed.  It therefore cannot turn the ready layer into a
    serial launch-and-wait execution path.
    """

    records: list[dict[str, object]] = []
    cancellation_requested: list[bool] = []
    for launch in launches:
        try:
            already_exited = launch.process.poll() is not None
        except OSError:
            already_exited = False
        if already_exited:
            cancellation_requested.append(False)
            continue
        try:
            launch.process.terminate()
            cancellation_requested.append(True)
        except OSError:
            cancellation_requested.append(False)
    for launch, cancelled in zip(launches, cancellation_requested, strict=True):
        exit_code = launch.process.wait()
        if cancelled:
            state = "cancelled"
        elif exit_code == 0:
            state = "exited"
        else:
            state = "failed"
        records.append(
            _record(
                launch.descriptor,
                started=True,
                state=state,
                exit_code=exit_code,
            )
        )
    return records


def run_local_ready_layer(
    launches: list[dict[str, object]],
) -> tuple[str, list[dict[str, object]]]:
    """Start all direct argv descriptors before the first wait or poll.

    Return the aggregate local runner outcome and its process-only rows.  A
    later spawn failure cancels/reaps every earlier child.  A nonzero child
    exit cancels/reaps every still-unobserved child.  No route returns success
    after either type of failure.
    """

    running: list[RunningLaunch] = []
    for descriptor in launches:
        argv = descriptor["argv"]
        worktree = descriptor["worktree"]
        assert isinstance(argv, list)
        assert isinstance(worktree, str)
        try:
            process = subprocess.Popen(argv, cwd=worktree, shell=False)
        except OSError:
            cancelled = _reap_after_cancellation(running)
            failure = _record(
                descriptor,
                started=False,
                state="spawn_failed",
                exit_code=None,
            )
            return "spawn_failed", [*cancelled, failure]
        running.append(RunningLaunch(descriptor=descriptor, process=process))

    records: list[dict[str, object]] = []
    for index, launch in enumerate(running):
        exit_code = launch.process.wait()
        if exit_code == 0:
            records.append(
                _record(
                    launch.descriptor,
                    started=True,
                    state="exited",
                    exit_code=exit_code,
                )
            )
            continue
        records.append(
            _record(
                launch.descriptor,
                started=True,
                state="failed",
                exit_code=exit_code,
            )
        )
        records.extend(_reap_after_cancellation(running[index + 1 :]))
        return "failed", records
    return "succeeded", records


def main(argv: list[str] | None = None) -> int:
    """Validate, run, then create the one external process receipt."""

    args = parse_args(argv or sys.argv[1:])
    try:
        root = Path(args.root)
        manifest = load_json(args.manifest)
        request = load_json(args.request)
        guide_bytes = source_bound_compiled_manifest_guide_bytes(root, manifest)
        launch_request = compile_local_ready_launch_request(
            request,
            manifest,
            root=root,
            guide_bytes=guide_bytes,
        )
        output = prepare_external_output(root, args.output)
        if output.path.exists():
            raise ContractError(
                f"output file already exists and will not be overwritten: {output.path}"
            )
        launches = launch_request["launches"]
        assert isinstance(launches, list)
        outcome, processes = run_local_ready_layer(launches)
        receipt = compile_local_ready_process_receipt(
            manifest_digest=launch_request["manifest_digest"],
            request_digest=launch_request["request_digest"],
            outcome=outcome,
            processes=processes,
        )
        write_prepared_json(output, receipt)
        print(
            json.dumps(
                {"status": outcome, "receipt": str(output.path)},
                ensure_ascii=False,
                sort_keys=True,
            )
        )
        return 0 if outcome == "succeeded" else 1
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
