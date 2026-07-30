"""Compact documentation contract for the local ready-layer runner."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
REFERENCE = REPOSITORY_ROOT / "references" / "start-impl-local-ready-runner.md"
RUNNER = REPOSITORY_ROOT / "start-impl" / "tools" / "local_ready_runner.py"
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
                "start-impl/local-ready-launch-request/v1",
                "start-impl/local-ready-process-receipt/v1",
            ):
                with self.subTest(runner_literal=literal):
                    self.assertIn(literal, source)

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
