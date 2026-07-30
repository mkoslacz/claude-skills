"""Compact documentation contract for the local ready-layer runner."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
REFERENCE = REPOSITORY_ROOT / "references" / "start-impl-local-ready-runner.md"
RUNNER = REPOSITORY_ROOT / "start-impl" / "tools" / "local_ready_runner.py"
CONTRACT = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"
KERNEL = REPOSITORY_ROOT / "start-impl" / "SKILL.md"
DISPATCH = REPOSITORY_ROOT / "references" / "start-impl-dispatch.md"
MANIFEST = REPOSITORY_ROOT / "references" / "start-impl-round-manifest.md"
COMMAND_REGISTRY = REPOSITORY_ROOT / "CLAUDE.md"

EXACT_CLI = (
    "python3 start-impl/tools/local_ready_runner.py --root . --manifest "
    "/private/tmp/round-manifest.json --request "
    "/private/tmp/local-ready-launch-request.json --output "
    "/private/tmp/local-ready-process-receipt.json"
)
REQUIRED_REFERENCE_LITERALS = (
    EXACT_CLI,
    '"schema": "start-impl/local-ready-launch-request/v1"',
    '"manifest_digest"',
    '"launches"',
    '"workstream_id"',
    '"argv"',
    '"worktree"',
    '"schema": "start-impl/local-ready-process-receipt/v1"',
    '"identity"',
    '"request_digest"',
    '"outcome": "succeeded"',
    '"processes"',
    '"argv_digest"',
    '"started": true',
    '"state": "exited"',
    '"exit_code": 0',
    "all-start-before-wait",
    "`attempt_dispatch.py`",
    "process-only",
    "outside the repository",
    "does not prove graph mutation, verification, or user-facing delivery",
)
FORBIDDEN_RECEIPT_CLAIMS = (
    "the receipt proves graph mutation",
    "the receipt proves verification",
    "the receipt proves user-facing delivery",
    "the receipt proves ui rendering",
    "the receipt proves handoff delivery",
)


def load_execution_contract() -> object:
    """Load the sibling contract without depending on a package install."""

    spec = importlib.util.spec_from_file_location(
        "local_ready_runner_docs_contract", CONTRACT
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def normalise(text: str) -> str:
    """Make the wrapped Markdown command comparable as one argv line."""

    return " ".join(text.replace("\\\n", " ").split())


def assert_reference_contract(text: str) -> None:
    """Reject stale public spelling or an affirmative evidence upgrade."""

    rendered = normalise(text)
    if EXACT_CLI not in rendered:
        raise AssertionError("local ready runner CLI is stale or incomplete")
    for claim in FORBIDDEN_RECEIPT_CLAIMS:
        if claim in text.lower():
            raise AssertionError(f"process receipt is promoted into evidence: {claim}")
    for literal in REQUIRED_REFERENCE_LITERALS:
        if literal not in rendered:
            raise AssertionError(f"local ready runner contract omits {literal}")


class LocalReadyRunnerDocumentationTests(unittest.TestCase):
    """Keep the documented frozen interface and authority boundary aligned."""

    def test_reference_pins_cli_schema_and_process_only_boundary(self) -> None:
        assert_reference_contract(REFERENCE.read_text(encoding="utf-8"))
        if RUNNER.exists():
            source = RUNNER.read_text(encoding="utf-8")
            for literal in (
                "--root",
                "--manifest",
                "--request",
                "--output",
                "compile_local_ready_launch_request",
                "compile_local_ready_process_receipt",
            ):
                with self.subTest(runner_literal=literal):
                    self.assertIn(literal, source)
            contract = load_execution_contract()
            self.assertEqual(
                "start-impl/local-ready-launch-request/v1",
                contract.LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
            )
            self.assertEqual(
                "start-impl/local-ready-process-receipt/v1",
                contract.LOCAL_READY_PROCESS_RECEIPT_SCHEMA,
            )

    def test_kernel_and_command_registry_link_to_the_single_procedure(self) -> None:
        self.assertIn(
            "references/start-impl-local-ready-runner.md",
            KERNEL.read_text(encoding="utf-8"),
        )
        self.assertNotIn(
            "local_ready_runner.py --root .", KERNEL.read_text(encoding="utf-8")
        )
        for document in (DISPATCH, MANIFEST):
            with self.subTest(document=document.name):
                self.assertIn(
                    "start-impl-local-ready-runner.md",
                    document.read_text(encoding="utf-8"),
                )
        registry = COMMAND_REGISTRY.read_text(encoding="utf-8")
        self.assertIn("python3 start-impl/tools/local_ready_runner.py", registry)
        self.assertIn("--manifest /private/tmp/round-manifest.json", registry)
        self.assertIn(
            "--request /private/tmp/local-ready-launch-request.json", registry
        )
        self.assertIn(
            "--output /private/tmp/local-ready-process-receipt.json", registry
        )

    def test_contract_rejects_stale_command_and_promoted_delivery_evidence(
        self,
    ) -> None:
        reference = REFERENCE.read_text(encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "CLI is stale"):
            assert_reference_contract(reference.replace("--manifest", "--stale", 1))
        promoted = reference.replace(
            "The receipt\ndoes not prove graph mutation, verification, or user-facing delivery.",
            "The receipt proves user-facing delivery.",
            1,
        )
        with self.assertRaisesRegex(AssertionError, "promoted into evidence"):
            assert_reference_contract(promoted)
