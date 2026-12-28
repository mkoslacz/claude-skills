"""Falsifying tests for the receipt-derived compact projection."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools.durable_projection import (
    PROJECTION_FIELDS,
    ProjectionRefused,
    _severity_rows,
    _target_refs,
    artifact_content_digest,
    project_artifact,
)
from tools.report_preflight import DraftError, bind_cost_receipt, draft_errors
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

    def test_committed_legacy_terminal_attestation_still_projects(self) -> None:
        root = Path(__file__).resolve().parents[1]
        artifact = (
            "docs/impl-guides/"
            "review-cycle-protected-prerequisites-20260930-2244-ledger-20261001-1217.md"
        )
        commit = "673158feb3928bf809853aee6f112b39ff0359b6"
        projection = project_artifact(root, artifact, commit)
        source = (
            "docs/audits/operator-findings-20260930-2244-protected-prerequisites.md"
        )
        self.assertEqual(PROJECTION_FIELDS, tuple(projection))
        self.assertEqual(
            {
                "artifact_path": artifact,
                "artifact_commit": commit,
                "artifact_sha256": "sha256:3fdc4c99e0de053d9ba72e80fa47b28fa8a19c3ad66d844271af08a4c87a9af5",
                "cost_vector": {
                    "coordination": {
                        "handoffs": 0,
                        "launches": 1,
                        "retries": 0,
                        "waits": 0,
                        "provenance": "event-identities",
                    },
                    "prompt_context_bytes": {
                        "context": self.value(
                            338627,
                            "protected-payload-binding-v1 payload_bytes + sum of source_tuple bytes",
                        ),
                        "prompt": self.value(
                            41243, "protected-payload-binding-v1 payload_bytes"
                        ),
                        "provenance": "runtime-cost-receipt-v1.local",
                    },
                    "wall_clock": self.value(
                        791.533,
                        "native admission start 2026-10-01T10:19:48.945Z to native terminal completion 2026-10-01T10:33:00.478Z",
                    ),
                },
                "gate_state": "success",
                "highest_severity_rows": [],
                "next_action": "none",
                "target_refs_and_counts": {
                    "closed": 3,
                    "count": 3,
                    "open": 0,
                    "open_refs": [],
                    "refs": [f"{source}#OP-0{number}" for number in (1, 2, 3)],
                },
            },
            projection,
        )

    def test_an_altered_legacy_terminal_ledger_is_refused(self) -> None:
        """The retained reader still tells a committed attestation from an edited one."""
        source = Path(__file__).resolve().parents[1]
        artifact = (
            "docs/impl-guides/"
            "review-cycle-protected-prerequisites-20260930-2244-ledger-20261001-1217.md"
        )
        commit = "673158feb3928bf809853aee6f112b39ff0359b6"
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name).resolve() / "copy"

        def git(*arguments: str, text: str | None = None) -> str:
            return subprocess.run(
                ["git", "-C", str(root), *arguments],
                input=text,
                capture_output=True,
                text=True,
                check=True,
            ).stdout

        subprocess.run(
            ["git", "clone", "-q", "--shared", "--no-checkout", str(source), str(root)],
            check=True,
        )
        original = git("show", f"{commit}:{artifact}")
        (root / artifact).parent.mkdir(parents=True)

        def rebound(text: str) -> str:
            digest = artifact_content_digest(text)
            return re.sub(
                r'("artifact_sha256":")(?:sha256:)?[0-9a-f]{64}',
                rf"\g<1>{digest}",
                text,
            )

        def refusal(text: str) -> str:
            (root / artifact).write_text(text, encoding="utf-8")
            git("read-tree", commit)
            blob = git("hash-object", "-w", "--stdin", text=text).strip()
            git("update-index", "--cacheinfo", f"100644,{blob},{artifact}")
            tree = git("write-tree").strip()
            changed = git(
                *("-c", "user.name=x", "-c", "user.email=x@example.invalid"),
                *("commit-tree", tree, "-p", commit, "-m", "x"),
            ).strip()
            git("update-ref", "--no-deref", "HEAD", changed)
            with self.assertRaises(ProjectionRefused) as refused:
                project_artifact(root, artifact, changed)
            return str(refused.exception)

        def changed_once(pattern: str, new: str) -> str:
            text, count = re.subn(pattern, new, original, count=1, flags=re.DOTALL)
            self.assertEqual(1, count, pattern)
            return text

        for name, text, message in (
            (
                "receipt bytes",
                changed_once(r'("prompt_bytes":\{[^}]*"value":)', r"\g<1>9"),
                "runtime cost receipt artifact digest is stale",
            ),
            (
                "bound receipt bytes",
                rebound(changed_once(r'("prompt_bytes":\{[^}]*"value":)', r"\g<1>9")),
                "terminal ledger receipt does not bind its owner's admitted launch",
            ),
            (
                "bound wall clock",
                rebound(
                    changed_once(r'("wall_clock_seconds":\{[^}]*"value":)', r"\g<1>9")
                ),
                "terminal ledger receipt wall clock is not its owner's "
                "admission-to-completion interval",
            ),
            (
                "header state",
                rebound(changed_once(r"\*\*State:\*\* success", "**State:** blocked")),
                "terminal ledger native result does not match its header state",
            ),
            (
                "assessment",
                rebound(
                    changed_once(
                        r"(## Independent terminal assessment\n\n)", r"\g<1>Edited. "
                    )
                ),
                "terminal ledger assessment differs from its native result",
            ),
        ):
            with self.subTest(name):
                self.assertEqual(message, refusal(text))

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


REVIEW_PATH = "docs/audits/code-review-report-v7.md"
REVIEW_DRAFT = """# Code Review — Full Audit v7

## Audit Metadata
- **Date:** 2026-09-25 11:18:56
- **Commit:** `{commit}` — seed
- **Cost vector:** fixture: two reviewer launches and one relaunch retry, all measured; tokens and spend `unavailable`

## Findings (sorted by severity)

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 5 | ❌ crit. | `a.py:1` | a defect | fix it |
| CR-02 | 1 | 💡 low | `b.py:2` | a critical-path wording nit | rename it |
| CR-03 | 2 | ⚠️ med. | `c.py:3` | a high-level naming slip | rename it |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/code-review-report-v7.md#CR-01` | line count of `a.py` | `wc -l a.py` | 1 |
| `docs/audits/code-review-report-v7.md#CR-02` | line count of `b.py` | `wc -l b.py` | 1 |
| `docs/audits/code-review-report-v7.md#CR-03` | line count of `c.py` | `wc -l c.py` | 1 |

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `{commit}`
- Next: `/impl-guide docs/audits/code-review-report-v7.md`
"""
MISSING = (
    "compact projection needs exactly one embedded runtime-cost-receipt-v1; "
    "this draft has none"
)


class AuthoredReviewReceiptTests(unittest.TestCase):
    """An authored review report (the DIX v7 shape) and its receipt: valid,
    missing and malformed, through the producer, the preflight and the projection."""

    _git = DurableProjectionTests._git

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self._git(self.root, "init", "-q")
        self._git(self.root, "config", "user.email", "tests@example.invalid")
        self._git(self.root, "config", "user.name", "Projection tests")
        (self.root / "seed.txt").write_text("seed\n", encoding="utf-8")
        self._git(self.root, "add", "seed.txt")
        self._git(self.root, "commit", "-q", "-m", "seed")
        self.seed = self._git(self.root, "rev-parse", "HEAD")
        self.draft = REVIEW_DRAFT.format(commit=self.seed)
        value = DurableProjectionTests.value
        self.cost: dict[str, Any] = {
            "artifact_commit": self.seed,
            "events": [
                {"id": "reviewer-launch-1", "kind": "launch"},
                {"id": "reviewer-relaunch", "kind": "retry"},
                {"id": "reviewer-launch-2", "kind": "launch"},
            ],
            "local": {
                "context_bytes": value(240, "local context bytes, both attempts"),
                "prompt_bytes": value(120, "local prompt bytes, both attempts"),
                "wall_clock_seconds": value(61.5, "local clock, both attempts"),
            },
        }

    def errors(self, text: str, *, require: bool = True) -> list[str]:
        return draft_errors(
            text,
            artifact_path=REVIEW_PATH,
            role="source",
            require_cost_receipt=require,
        )

    def commit(self, text: str, *, artifact_path: str = REVIEW_PATH) -> str:
        report = self.root / artifact_path
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(text, encoding="utf-8")
        self._git(self.root, "add", artifact_path)
        self._git(self.root, "commit", "-q", "-m", "review report")
        return self._git(self.root, "rev-parse", "HEAD")

    def rebind(self, text: str, old: str, new: str) -> str:
        """Hand-edit the receipt and bind its digest again, as a careful forger would."""
        edited = text.replace(old, new, 1)
        self.assertNotEqual(text, edited)
        start = edited.index('"artifact_sha256":"') + len('"artifact_sha256":"')
        zeroed = edited[:start] + "0" * 64 + edited[start + 64 :]
        return zeroed.replace("0" * 64, artifact_content_digest(zeroed), 1)

    def test_a_valid_receipt_binds_passes_preflight_and_projects_the_review(
        self,
    ) -> None:
        bound = bind_cost_receipt(self.draft, artifact_path=REVIEW_PATH, cost=self.cost)
        self.assertEqual([], self.errors(bound))
        self.assertLess(
            bound.index("## Runtime cost receipt"), bound.index("## Handoff")
        )
        projection = project_artifact(self.root, REVIEW_PATH, self.commit(bound))
        self.assertEqual(
            {
                "count": 3,
                "refs": [f"{REVIEW_PATH}#CR-0{number}" for number in (1, 2, 3)],
            },
            projection["target_refs_and_counts"],
        )
        # The severity cell decides; the word in CR-02's Problem cell does not.
        self.assertEqual(
            [{"id": "CR-01", "severity": "critical"}],
            projection["highest_severity_rows"],
        )
        coordination = projection["cost_vector"]["coordination"]
        self.assertEqual((2, 1), (coordination["launches"], coordination["retries"]))
        self.assertNotIn("tokens", projection["cost_vector"])
        self.assertEqual(
            "local clock, both attempts",
            projection["cost_vector"]["wall_clock"]["provenance"],
        )

    def test_a_missing_receipt_is_refused_by_name_when_projection_is_intended(
        self,
    ) -> None:
        self.assertEqual([MISSING], self.errors(self.draft))
        self.assertEqual([], self.errors(self.draft, require=False))
        with self.assertRaisesRegex(
            ProjectionRefused, "exactly one embedded runtime-cost-receipt-v1"
        ):
            project_artifact(self.root, REVIEW_PATH, self.commit(self.draft))

    def test_a_malformed_receipt_is_named_and_never_passes_as_unavailable(
        self,
    ) -> None:
        bound = bind_cost_receipt(self.draft, artifact_path=REVIEW_PATH, cost=self.cost)
        payload = bound.split("```json\n", 1)[1].split("\n```", 1)[0]
        pretty = bound.replace(payload, json.dumps(json.loads(payload), indent=2), 1)
        malformed = self.errors(pretty)
        self.assertIn("embedded runtime cost receipt is malformed JSON", malformed)
        self.assertNotIn(MISSING, malformed)
        with self.assertRaisesRegex(ProjectionRefused, "malformed JSON"):
            project_artifact(self.root, REVIEW_PATH, self.commit(pretty))
        unmeasured = self.rebind(
            bound,
            '"wall_clock_seconds":{"provenance":"local clock, both attempts","value":61.5}',
            '"wall_clock_seconds":{"provenance":"local clock, both attempts","value":"unavailable"}',
        )
        self.assertIn(
            "runtime cost wall_clock_seconds value is not a non-negative number",
            self.errors(unmeasured),
        )
        undercounted = self.rebind(bound, '"retries":1', '"retries":0')
        self.assertIn(
            "runtime cost receipt coordination retries disagrees with event identities",
            self.errors(undercounted),
        )
        for local in ("unavailable", {"provenance": "none", "value": "unavailable"}):
            with self.subTest(local=local), self.assertRaises(DraftError):
                bind_cost_receipt(
                    self.draft,
                    artifact_path=REVIEW_PATH,
                    cost={
                        **self.cost,
                        "local": {**self.cost["local"], "wall_clock_seconds": local},
                    },
                )
        with self.assertRaisesRegex(DraftError, "already carries"):
            bind_cost_receipt(bound, artifact_path=REVIEW_PATH, cost=self.cost)

    def test_scope_refs_keep_other_artifacts_and_expand_groups(self) -> None:
        handoff = (
            "Handoff\n- Scope: `CR-01`, `docs/audits/other.md#OP-03`, "
            "`docs/plumbrule/impl-guides/g.md#{IMPL-1,IMPL-2}`, IV-04\n"
        )
        self.assertEqual(
            {
                "count": 5,
                "refs": [
                    f"{REVIEW_PATH}#CR-01",
                    "docs/audits/other.md#OP-03",
                    "docs/plumbrule/impl-guides/g.md#IMPL-1",
                    "docs/plumbrule/impl-guides/g.md#IMPL-2",
                    f"{REVIEW_PATH}#IV-04",
                ],
            },
            _target_refs(handoff, REVIEW_PATH),
        )

    def test_a_severity_cell_decides_and_prose_is_only_a_fallback(self) -> None:
        medium = "| CR-03 | 2 | ⚠️ med. | `c.py:3` | x | y |\n| CR-04 | 1 | 💡 low | `d.py:4` | x | y |\n"
        self.assertEqual(
            [{"id": "CR-03", "severity": "medium"}], _severity_rows(medium)
        )
        ungraded = "| OP-01 | Investigation completeness | high / P0 | read it |\n"
        self.assertEqual(
            [{"id": "OP-01", "severity": "high"}], _severity_rows(ungraded)
        )

    def test_binding_refuses_what_it_cannot_bind_or_the_projection_would_misread(
        self,
    ) -> None:
        for name, draft, cost in (
            ("extra key", self.draft, {**self.cost, "notes": "free text"}),
            (
                "missing local",
                self.draft,
                {k: v for k, v in self.cost.items() if k != "local"},
            ),
            ("no Handoff", self.draft.split("## Handoff")[0], self.cost),
            (
                "two Handoffs",
                self.draft + "\n## Handoff\n- Source: `x`\n",
                self.cost,
            ),
            (
                "heading present",
                self.draft.replace(
                    "## Handoff", "## Runtime cost receipt\n\nnone\n\n## Handoff"
                ),
                self.cost,
            ),
        ):
            with self.subTest(name), self.assertRaises(DraftError):
                bind_cost_receipt(draft, artifact_path=REVIEW_PATH, cost=cost)
        # The projection reads the first raw `## Handoff`, so a quoted template
        # before the real one would be projected: no receipt, the full report.
        quoted = self.draft.replace(
            "## Expected effects",
            "```markdown\n## Handoff\n- Source: `template`\n```\n\n## Expected effects",
        )
        with self.assertRaisesRegex(DraftError, "exactly one Handoff"):
            bind_cost_receipt(quoted, artifact_path=REVIEW_PATH, cost=self.cost)

    def test_naming_the_schema_in_prose_is_neither_a_receipt_nor_a_block(
        self,
    ) -> None:
        prose = self.draft.replace(
            "| a defect |", "| the `runtime-cost-receipt-v1` fence is read LF-only |"
        )
        self.assertEqual([MISSING], self.errors(prose))
        bound = bind_cost_receipt(prose, artifact_path=REVIEW_PATH, cost=self.cost)
        self.assertEqual([], self.errors(bound))

    def test_the_digest_selects_the_receipt_never_a_fence_naming_its_schema(
        self,
    ) -> None:
        bound = bind_cost_receipt(self.draft, artifact_path=REVIEW_PATH, cost=self.cost)
        receipt = bound.split("## Runtime cost receipt\n\n```json\n", 1)[1]
        receipt = receipt.split("\n```", 1)[0]
        digest = json.loads(receipt)["artifact_sha256"]
        # A single-receipt report reads back the exact digest its binder bound.
        self.assertEqual(digest, artifact_content_digest(bound))
        # A canonical fence that only names the schema is not a second receipt.
        mention = (
            '```json\n{"note":"a runtime-cost-receipt-v1 is named, not embedded"}\n'
            "```\n\n"
        )
        named = bound.replace("## Expected effects", mention + "## Expected effects")
        rebound = named.replace(digest, artifact_content_digest(named), 1)
        self.assertEqual([], self.errors(rebound))
        projection = project_artifact(self.root, REVIEW_PATH, self.commit(rebound))
        self.assertEqual(
            (2, 1),
            (
                projection["cost_vector"]["coordination"]["launches"],
                projection["cost_vector"]["coordination"]["retries"],
            ),
        )
        # A second canonical receipt is two receipts, never a choice between them.
        twice = named.replace(mention, "```json\n" + receipt + "\n```\n\n")
        with self.assertRaises(ProjectionRefused) as refused:
            artifact_content_digest(twice)
        self.assertEqual(
            "cannot derive artifact digest without one receipt fence",
            str(refused.exception),
        )

    def test_only_the_code_rendered_header_makes_a_terminal_ledger(self) -> None:
        header = (
            "# Terminal ledger\n\n**State:** blocked\n"
            f"**Admission HEAD:** `{self.seed}`\n\n"
        )
        historical = header + "state: BLOCKED\nstop_reason: round bound\n"
        for name, text, message in (
            (
                "historical ledger",
                historical,
                "terminal ledger carries no runtime-cost-receipt-v1 of its owner's "
                "run (it predates that receipt); the full ledger is the "
                "authoritative evidence",
            ),
            (
                "hand-authored title",
                historical.replace("**State:** blocked", "**State:** BLOCKED"),
                "authoritative artifact must contain exactly one embedded "
                "runtime-cost-receipt-v1",
            ),
            (
                "short admission HEAD",
                historical.replace(self.seed, self.seed[:12]),
                "authoritative artifact must contain exactly one embedded "
                "runtime-cost-receipt-v1",
            ),
        ):
            with (
                self.subTest(name),
                self.assertRaises(ProjectionRefused) as refused,
            ):
                project_artifact(self.root, REVIEW_PATH, self.commit(text))
            self.assertEqual(message, str(refused.exception))

    def test_hand_written_ledger_with_a_receipt_projects_its_handoff(self) -> None:
        path = "docs/impl-guides/guide-terminal-ledger-20260101-1200.md"
        text = bind_cost_receipt(
            "# Terminal ledger\n\n"
            "stop_reason: global gate\n"
            "phase_at_stop: verify\n"
            "latest_impl_report: docs/impl-guides/guide-impl-report-20260101-1100.md\n"
            "verification_chain_head: none\n"
            "failed_global_checks: full regression\n\n"
            "## Handoff\n"
            "- Source: operator\n"
            "- Scope: none\n"
            "- State: `blocked`\n"
            "- Evidence: full regression failed\n"
            "- Next: `operator resumption act`\n",
            artifact_path=path,
            cost=self.cost,
        )
        commit = self.commit(text, artifact_path=path)
        projection = project_artifact(self.root, path, commit)
        self.assertEqual(PROJECTION_FIELDS, tuple(projection))
        self.assertEqual(
            ("`blocked`", "`operator resumption act`", 2),
            (
                projection["gate_state"],
                projection["next_action"],
                projection["cost_vector"]["coordination"]["launches"],
            ),
        )

    def test_the_receipt_commit_must_be_head_or_its_ancestor(self) -> None:
        stray = bind_cost_receipt(
            self.draft,
            artifact_path=REVIEW_PATH,
            cost={**self.cost, "artifact_commit": "b" * 40},
        )
        self.assertEqual([], self.errors(stray))
        self.assertIn(
            "runtime cost receipt artifact commit is not HEAD or an ancestor of it",
            draft_errors(
                stray,
                artifact_path=REVIEW_PATH,
                role="source",
                root=self.root,
                require_cost_receipt=True,
            ),
        )
        bound = bind_cost_receipt(self.draft, artifact_path=REVIEW_PATH, cost=self.cost)
        self.assertEqual(
            [],
            draft_errors(
                bound,
                artifact_path=REVIEW_PATH,
                role="source",
                root=self.root,
                require_cost_receipt=True,
            ),
        )

    def test_crlf_bytes_are_refused_before_publication_as_the_projection_would(
        self,
    ) -> None:
        from tests.test_round_close import drive

        draft, cost = self.root / "crlf.md", self.root / "cost.json"
        draft.write_bytes(self.draft.replace("\n", "\r\n").encode())
        cost.write_text(json.dumps(self.cost), encoding="utf-8")
        code, _, err = drive(
            "cost-receipt",
            "--draft",
            str(draft),
            "--artifact-path",
            REVIEW_PATH,
            "--cost",
            str(cost),
        )
        self.assertEqual(1, code)
        self.assertIn("CR line endings", err)
        # A bound LF draft rewritten with CRLF: the preflight reads the bytes
        # that would be committed, so it refuses where the projection would.
        bound = bind_cost_receipt(self.draft, artifact_path=REVIEW_PATH, cost=self.cost)
        draft.write_bytes(bound.replace("\n", "\r\n").encode())
        code, out, _ = drive(
            "preflight",
            "--root",
            str(self.root),
            "--draft",
            str(draft),
            "--artifact-path",
            REVIEW_PATH,
            "--role",
            "source",
            "--require-cost-receipt",
        )
        self.assertEqual(1, code)
        self.assertTrue(json.loads(out)["errors"])
        with self.assertRaises(ProjectionRefused):
            project_artifact(
                self.root, REVIEW_PATH, self.commit(draft.read_bytes().decode())
            )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_review_skill_routes_its_projection_through_those_commands(
        self,
    ) -> None:
        from tools import round_close

        toolkit = Path(__file__).resolve().parents[1]
        skill = " ".join(
            (toolkit / "extended-code-review/SKILL.md").read_text().split()
        )
        reference = (toolkit / "references/report-draft-preflight.md").read_text()
        heading = "## Runtime cost receipt for an authored report"
        self.assertIn(
            "`references/report-draft-preflight.md` → "
            + heading.removeprefix("## ").capitalize(),
            skill,
        )
        self.assertIn(
            "- **Cost vector:** {every attempt, a restarted or aborted", skill
        )
        self.assertIn("never recorded as `unavailable`", skill)
        section = reference.split(heading, 1)[1].split("\n## ", 1)[0]
        commands = round_close._parser()._subparsers._group_actions[0].choices
        for command, flag in (
            ("cost-receipt", "--cost"),
            ("preflight", "--require-cost-receipt"),
        ):
            with self.subTest(command=command):
                self.assertIn(f"round_close.py {command} ", section)
                self.assertIn(flag, section)
                self.assertIn(flag, commands[command].format_usage())

    def test_the_published_commands_bind_and_require_the_receipt(self) -> None:
        from tests.test_round_close import drive

        draft, cost = self.root / "draft.md", self.root / "cost.json"
        draft.write_text(self.draft, encoding="utf-8")
        cost.write_text(json.dumps(self.cost), encoding="utf-8")
        preflight = [
            "preflight",
            "--root",
            str(self.root),
            "--artifact-path",
            REVIEW_PATH,
            "--role",
            "source",
            "--require-cost-receipt",
            "--draft",
        ]
        code, out, _ = drive(*preflight, str(draft))
        self.assertEqual((1, [MISSING]), (code, json.loads(out)["errors"]))
        code, out, err = drive(
            "cost-receipt",
            "--draft",
            str(draft),
            "--artifact-path",
            REVIEW_PATH,
            "--cost",
            str(cost),
        )
        self.assertEqual(0, code, err)
        bound = self.root / "bound.md"
        bound.write_text(out, encoding="utf-8")
        code, out, _ = drive(*preflight, str(bound))
        self.assertEqual((0, True), (code, json.loads(out)["mechanically_valid"]))


if __name__ == "__main__":
    unittest.main()
