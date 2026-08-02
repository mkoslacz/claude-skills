"""Focused contracts for the local ready-layer process runner."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from typing import Any
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"
RUNNER_PATH = REPOSITORY_ROOT / "start-impl" / "tools" / "local_ready_runner.py"


def load_contract() -> Any:
    """Load the execution contract without depending on package installation."""

    spec = importlib.util.spec_from_file_location(
        "local_ready_execution_contract_test", CONTRACT_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_runner() -> Any:
    """Load the hyphenated skill-local runner with sibling imports enabled."""

    tool_directory = str(RUNNER_PATH.parent)
    sys.path.insert(0, tool_directory)
    try:
        spec = importlib.util.spec_from_file_location(
            "local_ready_runner_test", RUNNER_PATH
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(tool_directory)


CONTRACT = load_contract()
RUNNER = load_runner()


def digest(letter: str) -> str:
    return f"sha256:{letter * 64}"


def ref_set() -> list[dict[str, str]]:
    return [
        {
            "repo_id": "repo_fixture",
            "component": "fixture",
            "head": digest("a"),
            "tree": f"tree:{digest('a')}",
            "content_digest": digest("a"),
        }
    ]


def compiled_manifest(*, workstream_ids: list[str]) -> dict[str, object]:
    """Make one legal compiled layer with all listed workstreams ready."""

    return CONTRACT.compile_round_manifest(
        {
            "guide_digest": digest("b"),
            "legacy_v1": True,
            "base_ref_set": ref_set(),
            "workstreams": [
                {
                    "id": identifier,
                    "cards": [f"IMPL-{index + 1}"],
                    "ownership": [f"{identifier.lower()}.py"],
                    "depends_on": [],
                }
                for index, identifier in enumerate(workstream_ids)
            ],
            "planned_ready_layer": workstream_ids,
            "expected_launch_count": len(workstream_ids),
        }
    )


def make_worktree(path: Path) -> Path:
    path.mkdir()
    path.joinpath(".git").mkdir()
    return path


def launch_descriptor(identifier: str, worktree: Path) -> dict[str, object]:
    return {
        "workstream_id": identifier,
        "argv": [sys.executable, "-c", "pass"],
        "worktree": str(worktree),
    }


class FakeProcess:
    """A deterministic child that records lifecycle calls without a real process."""

    def __init__(self, label: str, events: list[str], exit_code: int) -> None:
        self.label = label
        self.events = events
        self.exit_code = exit_code
        self.terminated = False
        self.waited = False

    def poll(self) -> int | None:
        self.events.append(f"poll:{self.label}")
        return self.exit_code if self.waited else None

    def terminate(self) -> None:
        self.events.append(f"terminate:{self.label}")
        self.terminated = True

    def wait(self) -> int:
        self.events.append(f"wait:{self.label}")
        self.waited = True
        return self.exit_code


class LocalReadyRunnerExecutionTests(unittest.TestCase):
    """The runner fans out first and fails closed after any local failure."""

    def _descriptors(self, count: int) -> list[dict[str, object]]:
        return [
            {
                "workstream_id": chr(ord("A") + index),
                "argv": ["tool", str(index)],
                "argv_digest": digest(chr(ord("a") + index)),
                "worktree": f"/private/tmp/worktree-{index}",
            }
            for index in range(count)
        ]

    def test_spawns_all_descriptors_before_first_wait(self) -> None:
        events: list[str] = []
        processes = [
            FakeProcess("A", events, 0),
            FakeProcess("B", events, 0),
            FakeProcess("C", events, 0),
        ]

        def fake_popen(argv: list[str], *, cwd: str, shell: bool) -> FakeProcess:
            self.assertFalse(shell)
            events.append(f"spawn:{Path(cwd).name}")
            return processes.pop(0)

        with patch.object(RUNNER.subprocess, "Popen", side_effect=fake_popen):
            outcome, rows = RUNNER.run_local_ready_layer(self._descriptors(3))

        self.assertEqual("succeeded", outcome)
        self.assertEqual(
            ["spawn:worktree-0", "spawn:worktree-1", "spawn:worktree-2"],
            events[:3],
        )
        self.assertEqual(["exited", "exited", "exited"], [row["state"] for row in rows])

    def test_spawn_failure_cancels_and_reaps_prior_children_without_success(
        self,
    ) -> None:
        events: list[str] = []
        first = FakeProcess("A", events, -15)
        calls = 0

        def fake_popen(argv: list[str], *, cwd: str, shell: bool) -> FakeProcess:
            nonlocal calls
            calls += 1
            events.append(f"spawn:{Path(cwd).name}")
            if calls == 2:
                raise OSError("injected spawn failure")
            return first

        with patch.object(RUNNER.subprocess, "Popen", side_effect=fake_popen):
            outcome, rows = RUNNER.run_local_ready_layer(self._descriptors(3))

        self.assertEqual("spawn_failed", outcome)
        self.assertTrue(first.terminated)
        self.assertTrue(first.waited)
        self.assertIn("terminate:A", events)
        self.assertIn("wait:A", events)
        self.assertEqual(["cancelled", "spawn_failed"], [row["state"] for row in rows])
        self.assertNotEqual("succeeded", outcome)

    def test_child_failure_cancels_and_reaps_remaining_children(self) -> None:
        events: list[str] = []
        processes = [
            FakeProcess("A", events, 0),
            FakeProcess("B", events, 7),
            FakeProcess("C", events, -15),
        ]

        def fake_popen(argv: list[str], *, cwd: str, shell: bool) -> FakeProcess:
            events.append(f"spawn:{Path(cwd).name}")
            return processes.pop(0)

        with patch.object(RUNNER.subprocess, "Popen", side_effect=fake_popen):
            outcome, rows = RUNNER.run_local_ready_layer(self._descriptors(3))

        self.assertEqual("failed", outcome)
        self.assertEqual(
            ["spawn:worktree-0", "spawn:worktree-1", "spawn:worktree-2"],
            events[:3],
        )
        self.assertEqual(
            ["exited", "failed", "cancelled"], [row["state"] for row in rows]
        )
        self.assertIn("terminate:C", events)
        self.assertIn("wait:C", events)
        self.assertNotEqual("succeeded", outcome)


class LocalReadyRunnerContractTests(unittest.TestCase):
    """Launch data must be digest-bound, bijective, and worktree-isolated."""

    def test_manifest_and_request_mismatches_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            first = make_worktree(base / "first")
            second = make_worktree(base / "second")
            third = make_worktree(base / "third")
            manifest = compiled_manifest(workstream_ids=["A", "B"])
            request = {
                "schema": CONTRACT.LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
                "manifest_digest": CONTRACT.sha256_digest(manifest),
                "launches": [
                    launch_descriptor("A", first),
                    launch_descriptor("B", second),
                ],
            }
            compiled = CONTRACT.compile_local_ready_launch_request(
                request, manifest, root=root
            )
            self.assertEqual(
                ["A", "B"], [item["workstream_id"] for item in compiled["launches"]]
            )

            for changed in (
                {**request, "manifest_digest": digest("c")},
                {**request, "launches": [launch_descriptor("A", first)]},
                {
                    **request,
                    "launches": [
                        launch_descriptor("A", first),
                        launch_descriptor("A", third),
                    ],
                },
                {
                    **request,
                    "launches": [
                        {**launch_descriptor("A", first), "argv": "tool --flag"},
                        launch_descriptor("B", second),
                    ],
                },
                {
                    **request,
                    "launches": [
                        {
                            **launch_descriptor("A", first),
                            "argv": ["bash", "-c", "echo unsafe"],
                        },
                        launch_descriptor("B", second),
                    ],
                },
                {
                    **request,
                    "launches": [
                        launch_descriptor("A", root),
                        launch_descriptor("B", second),
                    ],
                },
            ):
                with (
                    self.subTest(changed=changed),
                    self.assertRaises(CONTRACT.ContractError),
                ):
                    CONTRACT.compile_local_ready_launch_request(
                        changed, manifest, root=root
                    )

    def test_serialised_ready_layer_deviation_is_refused(self) -> None:
        deviating = CONTRACT.compile_round_manifest(
            {
                "guide_digest": digest("b"),
                "legacy_v1": True,
                "base_ref_set": ref_set(),
                "workstreams": [
                    {
                        "id": "A",
                        "cards": ["IMPL-1"],
                        "ownership": ["a.py"],
                        "depends_on": [],
                    },
                    {
                        "id": "B",
                        "cards": ["IMPL-2"],
                        "ownership": ["b.py"],
                        "depends_on": [],
                    },
                ],
                "planned_ready_layer": ["A"],
                "expected_launch_count": 1,
            }
        )
        with self.assertRaises(CONTRACT.ContractError):
            CONTRACT.validate_compiled_round_manifest(deviating)

    def test_shared_or_nested_worktrees_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            parent = make_worktree(base / "worktree")
            nested = make_worktree(parent / "nested")
            manifest = compiled_manifest(workstream_ids=["A", "B"])
            request = {
                "schema": CONTRACT.LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
                "manifest_digest": CONTRACT.sha256_digest(manifest),
                "launches": [
                    launch_descriptor("A", parent),
                    launch_descriptor("B", nested),
                ],
            }
            with self.assertRaisesRegex(CONTRACT.ContractError, "distinct"):
                CONTRACT.compile_local_ready_launch_request(
                    request, manifest, root=root
                )


class LocalReadyRunnerCliTests(unittest.TestCase):
    """The external CLI writes process-only evidence and never the ledger."""

    def test_cli_writes_only_external_process_receipt_and_never_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            ledger_file = root / ".review-lineage" / "v4" / "events" / "sentinel.json"
            ledger_file.parent.mkdir(parents=True)
            ledger_file.write_text('{"untouched":true}\n', encoding="utf-8")
            before = ledger_file.read_bytes()
            worktrees = [
                make_worktree(base / f"worktree-{identifier}")
                for identifier in ("A", "B", "C")
            ]
            manifest = compiled_manifest(workstream_ids=["A", "B", "C"])
            manifest_path = base / "manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            request = {
                "schema": CONTRACT.LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
                "manifest_digest": CONTRACT.sha256_digest(manifest),
                "launches": [
                    launch_descriptor(identifier, worktree)
                    for identifier, worktree in zip(
                        ("A", "B", "C"), worktrees, strict=True
                    )
                ],
            }
            request_path = base / "request.json"
            request_path.write_text(json.dumps(request), encoding="utf-8")
            receipt_path = base / "receipt.json"

            completed = subprocess.run(
                [
                    sys.executable,
                    str(RUNNER_PATH),
                    "--root",
                    str(root),
                    "--manifest",
                    str(manifest_path),
                    "--request",
                    str(request_path),
                    "--output",
                    str(receipt_path),
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(
                0, completed.returncode, completed.stdout + completed.stderr
            )
            self.assertEqual(before, ledger_file.read_bytes())
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual(
                {
                    "schema",
                    "identity",
                    "outcome",
                    "processes",
                },
                set(receipt),
            )
            self.assertEqual(
                CONTRACT.LOCAL_READY_PROCESS_RECEIPT_SCHEMA, receipt["schema"]
            )
            self.assertEqual("succeeded", receipt["outcome"])
            self.assertEqual(
                ["exited", "exited", "exited"],
                [item["state"] for item in receipt["processes"]],
            )
            rendered = json.dumps(receipt, sort_keys=True)
            for forbidden in ("lineage", "delivery", "verification", "ui", "handoff"):
                self.assertNotIn(forbidden, rendered.casefold())

    def test_cli_revalidates_source_bound_manifest_before_local_ready(self) -> None:
        """A source-bound manifest reaches local dispatch only through resolved bytes."""

        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            worktree = make_worktree(base / "worktree")
            guide = b"""\
### IMPL-1: Local-ready source card

#### Definition of Done

- [ ] **(record-required)** Keep local dispatch source-bound.
"""
            guide_digest = "sha256:" + hashlib.sha256(guide).hexdigest()
            marker_text = "Keep local dispatch source-bound."
            manifest = CONTRACT.compile_round_manifest(
                {
                    "guide_digest": guide_digest,
                    "guide": {
                        "artifact_id": "art_local_ready_source_fixture",
                        "digest": guide_digest,
                        "source_ref": f"git:{'d' * 40}:docs/guide.md",
                    },
                    "base_ref_set": ref_set(),
                    "workstreams": [
                        {
                            "id": "A",
                            "cards": ["IMPL-1"],
                            "ownership": ["a.py"],
                            "depends_on": [],
                        }
                    ],
                    "planned_ready_layer": ["A"],
                    "expected_launch_count": 1,
                    "record_required": [
                        {
                            "card_id": "IMPL-1",
                            "ordinal": 1,
                            "text": marker_text,
                            "text_fingerprint": "sha256:"
                            + hashlib.sha256(marker_text.encode("utf-8")).hexdigest(),
                            "key": "guide_marker_dod_01",
                        }
                    ],
                },
                guide_bytes=guide,
            )
            manifest_path = base / "source-manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            request_path = base / "request.json"
            request_path.write_text(
                json.dumps(
                    {
                        "schema": CONTRACT.LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
                        "manifest_digest": CONTRACT.sha256_digest(manifest),
                        "launches": [launch_descriptor("A", worktree)],
                    }
                ),
                encoding="utf-8",
            )
            receipt_path = base / "receipt.json"
            stdout = StringIO()
            with (
                patch.object(
                    RUNNER,
                    "source_bound_compiled_manifest_guide_bytes",
                    return_value=guide,
                ) as resolver,
                redirect_stdout(stdout),
            ):
                status = RUNNER.main(
                    [
                        "--root",
                        str(root),
                        "--manifest",
                        str(manifest_path),
                        "--request",
                        str(request_path),
                        "--output",
                        str(receipt_path),
                    ]
                )
            self.assertEqual(0, status, stdout.getvalue())
            resolver.assert_called_once()
            self.assertEqual("succeeded", json.loads(stdout.getvalue())["status"])
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual("succeeded", receipt["outcome"])

            no_bytes_stdout = StringIO()
            with (
                patch.object(
                    RUNNER,
                    "source_bound_compiled_manifest_guide_bytes",
                    return_value=None,
                ),
                patch.object(RUNNER.subprocess, "Popen", side_effect=AssertionError),
                redirect_stdout(no_bytes_stdout),
            ):
                no_bytes_status = RUNNER.main(
                    [
                        "--root",
                        str(root),
                        "--manifest",
                        str(manifest_path),
                        "--request",
                        str(request_path),
                        "--output",
                        str(base / "no-bytes-receipt.json"),
                    ]
                )
            self.assertEqual(2, no_bytes_status)
            self.assertIn(
                "source-bound guide compilation requires immutable guide bytes",
                no_bytes_stdout.getvalue(),
            )

    def test_unsafe_output_refuses_before_any_spawn(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "repo"
            root.mkdir()
            worktree = make_worktree(base / "worktree")
            manifest = compiled_manifest(workstream_ids=["A"])
            manifest_path = base / "manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            request_path = base / "request.json"
            request_path.write_text(
                json.dumps(
                    {
                        "schema": CONTRACT.LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
                        "manifest_digest": CONTRACT.sha256_digest(manifest),
                        "launches": [launch_descriptor("A", worktree)],
                    }
                ),
                encoding="utf-8",
            )
            stdout = StringIO()
            with (
                patch.object(RUNNER.subprocess, "Popen", side_effect=AssertionError),
                redirect_stdout(stdout),
            ):
                status = RUNNER.main(
                    [
                        "--root",
                        str(root),
                        "--manifest",
                        str(manifest_path),
                        "--request",
                        str(request_path),
                        "--output",
                        str(root / "inside.json"),
                    ]
                )
            self.assertEqual(2, status)
            self.assertEqual("refused", json.loads(stdout.getvalue())["status"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
