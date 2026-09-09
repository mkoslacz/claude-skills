"""Falsifying tests for the receipt-derived compact projection."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tools.durable_projection import (
    PROJECTION_FIELDS,
    ProjectionRefused,
    artifact_content_digest,
    project_artifact,
)
from tools.protected_runtime_record import (
    RuntimeCostReceiptError,
    produce_runtime_cost_receipt,
    validate_runtime_cost_receipt,
)


class DurableProjectionTests(unittest.TestCase):
    HEAD = "a" * 40

    @staticmethod
    def value(number: int | float, provenance: str) -> dict[str, Any]:
        return {"provenance": provenance, "value": number}

    def receipt(
        self,
        *,
        path: str = "docs/report.md",
        commit: str = HEAD,
        digest: str = "0" * 64,
        events: list[dict[str, str]] | None = None,
        native: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        events = events if events is not None else []
        counts = {
            "launches": sum(event["kind"] == "launch" for event in events),
            "handoffs": sum(event["kind"] == "handoff" for event in events),
            "waits": sum(event["kind"] == "wait" for event in events),
            "retries": sum(event["kind"] == "retry" for event in events),
        }
        return {
            "artifact_commit": commit,
            "artifact_path": path,
            "artifact_sha256": digest,
            "coordination": {**counts, "provenance": "event-identities"},
            "events": events,
            "local": {
                "context_bytes": self.value(240, "context-bytes"),
                "prompt_bytes": self.value(120, "prompt-bytes"),
                "wall_clock_seconds": self.value(1.25, "local-clock"),
            },
            "native": native if native is not None else {},
            "schema": "runtime-cost-receipt-v1",
        }

    def test_native_dimensions_are_preserved_and_missing_dimensions_are_omitted(
        self,
    ) -> None:
        receipt = self.receipt(
            native={
                "tokens": {
                    "cached_input": self.value(3, "native-cache"),
                    "input": self.value(10, "native-input"),
                    "output": self.value(5, "native-output"),
                }
            }
        )
        self.assertEqual(validate_runtime_cost_receipt(receipt), [])
        self.assertNotIn("money", receipt["native"])

    def test_duplicate_event_ids_and_missing_local_event_are_rejected(self) -> None:
        events = [{"id": "launch-1", "kind": "launch"}] * 2
        duplicate = self.receipt(events=events)
        self.assertTrue(
            any(
                "repeats an event ID" in error
                for error in validate_runtime_cost_receipt(duplicate)
            )
        )
        missing = self.receipt()
        del missing["local"]["context_bytes"]
        self.assertTrue(validate_runtime_cost_receipt(missing))

    def test_producer_counts_thirteen_extra_calls_from_event_identities(self) -> None:
        events = [{"id": f"launch-{index}", "kind": "launch"} for index in range(13)]
        payload = json.loads(
            produce_runtime_cost_receipt(
                artifact_path="docs/report.md",
                artifact_commit=self.HEAD,
                artifact_sha256="0" * 64,
                events=events,
                local=self.receipt()["local"],
            )
        )
        self.assertEqual(payload["coordination"]["launches"], 13)
        self.assertEqual(len(payload["events"]), 13)

    def test_producer_refuses_manual_or_malformed_accounting(self) -> None:
        with self.assertRaises(RuntimeCostReceiptError):
            produce_runtime_cost_receipt(
                artifact_path="docs/report.md",
                artifact_commit=self.HEAD,
                artifact_sha256="0" * 64,
                events=[{"id": "launch-1", "kind": "launch"}],
                local={**self.receipt()["local"], "coordination": {"launches": 99}},
            )

    def _git(self, root: Path, *args: str) -> str:
        result = subprocess.run(
            ("git", "-C", str(root), *args),
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def _committed_fixture(
        self, *, manual: str = ""
    ) -> tuple[Path, str, dict[str, Any]]:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self._git(root, "init", "-q")
        self._git(root, "config", "user.email", "tests@example.invalid")
        self._git(root, "config", "user.name", "Projection tests")
        (root / "seed.txt").write_text("seed\n", encoding="utf-8")
        self._git(root, "add", "seed.txt")
        self._git(root, "commit", "-q", "-m", "seed")
        seed = self._git(root, "rev-parse", "HEAD")

        events = [
            {"id": f"launch-{index}", "kind": "launch"} for index in range(13)
        ] + [
            {"id": "retry-1", "kind": "retry"},
            {"id": "handoff-1", "kind": "handoff"},
            {"id": "wait-1", "kind": "wait"},
        ]
        receipt = self.receipt(commit=seed, events=events)
        receipt_text = json.dumps(
            receipt, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        )
        body = (
            "# Report\n\n"
            "## Findings\n\n| ID | Severity |\n|---|---|\n| `OP-01` | `high` |\n\n"
            "## Runtime cost receipt\n\n```json\n"
            + receipt_text
            + "\n```\n\n"
            + manual
            + "\n## Handoff\n"
            "- Source: `operator`\n"
            "- Scope: `docs/audits/source.md#OP-01`\n"
            "- State: verified\n"
            "- Evidence: committed\n"
            "- Next: none\n"
        )
        receipt["artifact_sha256"] = artifact_content_digest(body)
        receipt_text = json.dumps(
            receipt, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        )
        body = body.replace(
            json.dumps(
                self.receipt(commit=seed, events=events),
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True,
            ),
            receipt_text,
        )
        artifact = root / "docs" / "report.md"
        artifact.parent.mkdir()
        artifact.write_text(body, encoding="utf-8")
        self._git(root, "add", "docs/report.md")
        self._git(root, "commit", "-q", "-m", "report")
        return root, self._git(root, "rev-parse", "HEAD"), receipt

    def test_committed_projection_has_exactly_eight_fields_and_thirteen_fixture_shape(
        self,
    ) -> None:
        root, commit, _ = self._committed_fixture()
        projection = project_artifact(root, "docs/report.md", commit)
        self.assertEqual(tuple(projection), PROJECTION_FIELDS)
        self.assertEqual(projection["cost_vector"]["coordination"]["launches"], 13)
        self.assertEqual(projection["cost_vector"]["coordination"]["retries"], 1)
        self.assertNotIn("money", projection["cost_vector"])
        self.assertEqual(
            projection["cost_vector"]["prompt_context_bytes"]["prompt"]["value"], 120
        )

    def test_stale_digest_manual_vector_and_wrong_artifact_are_refused(self) -> None:
        root, commit, receipt = self._committed_fixture()
        artifact = root / "docs" / "report.md"
        self.assertEqual(
            project_artifact(root, "docs/report.md", commit)["artifact_commit"], commit
        )
        text = artifact.read_text(encoding="utf-8")
        changed = text.replace(
            '"wall_clock_seconds":{"provenance":"local-clock","value":1.25}',
            '"wall_clock_seconds":{"provenance":"local-clock","value":9.25}',
            1,
        )
        self.assertNotEqual(changed, text)
        self.assertTrue(receipt["artifact_sha256"])
        artifact.write_text(changed, encoding="utf-8")
        self._git(root, "add", "docs/report.md")
        self._git(root, "commit", "-q", "-m", "tamper")
        with self.assertRaises(ProjectionRefused):
            project_artifact(
                root, "docs/report.md", self._git(root, "rev-parse", "HEAD")
            )
        with self.assertRaises(ProjectionRefused):
            project_artifact(root, "docs/missing.md", commit)

    def test_manual_cost_vector_with_valid_receipt_uses_only_receipt_values(
        self,
    ) -> None:
        root, commit, _ = self._committed_fixture(
            manual="- **Cost vector:** launches 1\n"
        )
        projection = project_artifact(root, "docs/report.md", commit)
        self.assertEqual(projection["cost_vector"]["coordination"]["launches"], 13)

    def test_published_script_projects_from_a_foreign_working_directory(self) -> None:
        root, commit, _ = self._committed_fixture(
            manual="- **Cost vector:** launches 1\n"
        )
        script = Path(__file__).resolve().parents[1] / "tools" / "durable_projection.py"
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                str(script),
                "--root",
                str(root),
                "--artifact",
                "docs/report.md",
                "--commit",
                commit,
            ],
            cwd=root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        projection = json.loads(result.stdout)
        self.assertEqual(set(PROJECTION_FIELDS), set(projection))
        self.assertEqual(13, projection["cost_vector"]["coordination"]["launches"])

    def test_manual_cost_vector_without_receipt_is_refused(self) -> None:
        root, _, _ = self._committed_fixture(manual="- **Cost vector:** launches 1\n")
        artifact = root / "docs" / "report.md"
        text = artifact.read_text()
        start = text.index("```json")
        end = text.index("```", start + len("```json")) + len("```")
        artifact.write_text(text[:start] + text[end:])
        self._git(root, "add", "docs/report.md")
        self._git(root, "commit", "-q", "-m", "remove receipt")
        commit = self._git(root, "rev-parse", "HEAD")
        with self.assertRaises(ProjectionRefused):
            project_artifact(root, "docs/report.md", commit)

    def test_manual_cost_vector_with_stale_digest_is_refused(self) -> None:
        root, _, _ = self._committed_fixture(manual="- **Cost vector:** launches 1\n")
        artifact = root / "docs" / "report.md"
        artifact.write_text(artifact.read_text().replace("launches 1", "launches 99"))
        self._git(root, "add", "docs/report.md")
        self._git(root, "commit", "-q", "-m", "change bullet without receipt digest")
        with self.assertRaises(ProjectionRefused):
            project_artifact(
                root, "docs/report.md", self._git(root, "rev-parse", "HEAD")
            )


if __name__ == "__main__":
    unittest.main()
