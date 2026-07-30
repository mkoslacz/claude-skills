"""Fail-closed cutover tests for a V4 ledger written before hardening."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lineage import (
    LEGACY_PROFILE,
    LedgerError,
    bootstrap_legacy_ledger,
    create_snapshot,
    ingest_review,
    legacy_bootstrap_preflight,
    legacy_detached_verify_preflight,
    load_graph,
    recover_legacy_bootstrap,
    resolve,
    verify_legacy_archive,
)
from lineage.linter import lint
from lineage.cli import main as cli_main
from lineage.model import (
    GraphError,
    append_event,
    events_path,
    graph_heads,
    init_ledger,
)

from tests.lineage_test_support import LedgerHarness, digest


class LegacyBootstrapTests(unittest.TestCase):
    """The only supported migration is archive → fresh root → fresh review."""

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    @staticmethod
    def bytes_under(root: Path) -> dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file()
        }

    def legacy_fixture(
        self,
        *,
        partial_proof: bool = False,
        include_progress: bool = True,
        malformed_extra: bool = False,
    ) -> tuple[LedgerHarness, str, str]:
        h = self.harness()
        case_id = "case-legacy-bootstrap"
        h.open_case(case_id)
        guide_file = h.root / "legacy-bootstrap-guide.md"
        guide_bytes = b"# Archived legacy guide\n\n- Verify the real implementation.\n"
        guide_file.write_bytes(guide_bytes)
        guide = h.guide(
            "legacy-bootstrap",
            h.base_refs,
            case_ids=[case_id],
            content_digest="sha256:" + hashlib.sha256(guide_bytes).hexdigest(),
            document_ref=(
                f"repo:github.com/acme/web@{h.base_refs[0]['head']}:legacy-bootstrap-guide.md"
            ),
        )
        h.legacy_guide_file = guide_file
        h.legacy_guide_bytes = guide_bytes
        h.start_attempt("attempt-legacy-bootstrap", guide, [case_id], h.base_refs)
        integration_payload: dict[str, object] = {
            "operation": "manual_hotfix",
            "expected_head_set": h.base_refs,
            "result_ref_set": h.base_refs,
            "attempt_ids": [],
            "case_ids": [case_id],
            "attempt_source_ref_sets": [],
            "reason": "pre-hardening docs-only integration record",
        }
        if partial_proof:
            integration_payload["integration_proof_run_id"] = "run-not-a-real-proof"
        integration = h.unchecked(
            "evt-legacy-proofless-integration",
            "integration_recorded",
            integration_payload,
            parents=h.heads,
            scope=h.scope(h.base_refs),
        )
        progress = None
        if include_progress:
            progress = h.unchecked(
                "evt-legacy-minimal-progress",
                "attempt_progressed",
                {"attempt_id": "attempt-legacy-bootstrap", "work_state": "in_progress"},
                parents=[integration["event_id"]],
                scope=h.scope(h.base_refs),
            )
        if malformed_extra:
            h.unchecked(
                "evt-legacy-malformed-extra",
                "case_opened",
                {"case_id": "case-malformed-extra"},
                parents=[(progress or integration)["event_id"]],
            )
        return h, case_id, guide

    def snapshot_and_request(
        self, h: LedgerHarness
    ) -> tuple[dict[str, object], dict[str, object]]:
        source = h.root / "service.py"
        if not source.exists():
            source.write_text("def run():\n    return 1\n", encoding="utf-8")
        snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        request: dict[str, object] = {
            "mode": "fresh_root",
            "legacy_profile": LEGACY_PROFILE,
            "migration_id": "migration-legacy-bootstrap",
            "project_id": h.project["project_id"],
            "project_key": h.project["project_key"],
            "repo_id": h.primary_repo_id,
            "repo_key": "github.com/acme/web",
        }
        return snapshot, request

    def action_request(
        self, preflight: dict[str, object], request: dict[str, object]
    ) -> dict[str, object]:
        return {
            **request,
            "expected_legacy_ledger_digest": preflight["legacy_ledger_digest"],
            "expected_legacy_event_inventory": preflight["legacy_event_inventory"],
            "expected_source_snapshot_digest": preflight["source_snapshot_digest"],
            "expected_source_ref_set": preflight["source_ref_set"],
        }

    def test_preflight_is_read_only_and_surfaces_every_known_legacy_gap(self) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        before = self.bytes_under(h.root / ".review-lineage")

        self.assertEqual("invalid", lint(h.root)["status"])
        self.assertEqual(
            "invalid",
            resolve(
                h.root,
                {
                    "flow": "impl-guide",
                    "project_id": h.project["project_id"],
                    "project_key": h.project["project_key"],
                    "expected_graph_heads": ["evt-legacy-minimal-progress"],
                    "case_ids": ["case-legacy-bootstrap"],
                },
            )["status"],
        )

        result = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        self.assertEqual("unavailable", result["status"])
        self.assertIn("LEGACY_LEDGER_BOOTSTRAP_REQUIRED", result["reasons"])
        self.assertTrue(
            any(
                reason.startswith("LEGACY_PROOFLESS_INTEGRATION:")
                for reason in result["reasons"]
            )
        )
        self.assertTrue(
            any(
                reason.startswith("LEGACY_MINIMAL_ATTEMPT_PROGRESS:")
                for reason in result["reasons"]
            )
        )
        self.assertIn("NO_IN_PLACE_EVENT_REPAIR", result["reasons"])
        self.assertIn("FRESH_ROOT_REVIEW_REQUIRED", result["reasons"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

    def test_cli_preflight_cutover_and_archive_verification(self) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        temporary = tempfile.TemporaryDirectory(prefix="legacy-bootstrap-cli-")
        self.addCleanup(temporary.cleanup)
        directory = Path(temporary.name)
        snapshot_path = directory / "snapshot.json"
        request_path = directory / "request.json"
        snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
        request_path.write_text(json.dumps(request), encoding="utf-8")

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(
                12,
                cli_main(
                    [
                        "legacy-bootstrap-preflight",
                        "--root",
                        str(h.root),
                        "--snapshot",
                        str(snapshot_path),
                        "--request",
                        str(request_path),
                    ]
                ),
            )
        preflight = json.loads(stdout.getvalue())
        action_path = directory / "action.json"
        action_path.write_text(
            json.dumps(self.action_request(preflight, request)), encoding="utf-8"
        )

        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(
                0,
                cli_main(
                    [
                        "bootstrap-legacy-ledger",
                        "--root",
                        str(h.root),
                        "--snapshot",
                        str(snapshot_path),
                        "--request",
                        str(action_path),
                        "--confirm-fresh-root",
                    ]
                ),
            )
        archive_id = preflight["legacy_archive_id"]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(
                0,
                cli_main(
                    [
                        "verify-legacy-archive",
                        "--root",
                        str(h.root),
                        "--archive-id",
                        archive_id,
                    ]
                ),
            )

    def test_cutover_archives_exact_event_bytes_and_requires_a_real_new_review(
        self,
    ) -> None:
        h, old_case, old_guide = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        (events_path(h.root).parent / ".append.lock").unlink(missing_ok=True)
        old_events = self.bytes_under(events_path(h.root))
        old_v4 = self.bytes_under(events_path(h.root).parent)

        result = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        self.assertEqual("complete", result["status"])
        archive_events = self.bytes_under(
            h.root
            / ".review-lineage"
            / "legacy"
            / result["legacy_archive_id"]
            / "v4"
            / "events"
        )
        self.assertEqual(old_events, archive_events)
        archive_v4 = self.bytes_under(
            h.root / ".review-lineage" / "legacy" / result["legacy_archive_id"] / "v4"
        )
        self.assertEqual(old_v4, archive_v4)
        self.assertEqual(
            "complete",
            verify_legacy_archive(h.root, result["legacy_archive_id"])["status"],
        )

        graph = load_graph(h.root)
        self.assertEqual(2, len(graph.events))
        self.assertFalse(graph.runs)
        self.assertFalse(graph.artifacts)
        self.assertFalse(graph.cases)
        self.assertFalse(graph.attempts)
        self.assertEqual("complete", lint(h.root)["status"])
        self.assertIn("FRESH_ROOT_REVIEW_REQUIRED", result["warnings"])
        old_request = {
            "flow": "start-impl",
            "project_id": h.project["project_id"],
            "project_key": h.project["project_key"],
            "expected_graph_heads": list(graph_heads(h.root)),
            "case_ids": [old_case],
            "guide_artifact_id": old_guide,
            "guide_artifact_digest": digest("old-guide"),
            "guide_run_id": "run-legacy-bootstrap",
            "attempt_id": "attempt-legacy-bootstrap",
            "mode": "resume",
            "expected_head_set": snapshot["ref_set"],
        }
        self.assertEqual("unavailable", resolve(h.root, old_request)["status"])

        # A separate, current source review is the first legal authority after
        # the cutover.  The old guide never re-enters the new graph.
        fresh_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        temporary = tempfile.TemporaryDirectory(prefix="legacy-bootstrap-report-")
        self.addCleanup(temporary.cleanup)
        report = Path(temporary.name) / "fresh-root-review.md"
        report.write_text("# Fresh root review\n", encoding="utf-8")
        fresh = ingest_review(
            h.root,
            snapshot_manifest=fresh_snapshot,
            artifact_file=report,
            project_id=h.project["project_id"],
            project_key=h.project["project_key"],
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            review_run_id="run-fresh-after-legacy",
            artifact_id="artifact-fresh-after-legacy",
            document_ref=(
                f"repo:github.com/acme/web@{fresh_snapshot['snapshot_digest']}:docs/audits/fresh-root-review.md"
            ),
            findings=[
                {
                    "producer_key": "CR-FRESH-1",
                    "fingerprint": digest("fresh-after-legacy"),
                    "title": "Fresh finding after cutover",
                }
            ],
            expected_graph_heads=graph_heads(h.root),
        )
        self.assertEqual("complete", fresh["status"])
        self.assertEqual("complete", lint(h.root)["status"])
        self.assertNotIn(old_guide, load_graph(h.root).artifacts)

    def test_byte_pinned_archived_guide_can_only_enter_a_detached_read_only_assessment(
        self,
    ) -> None:
        h, old_case, old_guide = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        # Called for the cutover it performs; this test asserts on the detached
        # preflight and the resulting graph, not on the cutover receipt.
        bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        current_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        before = self.bytes_under(h.root / ".review-lineage")

        import lineage.legacy_bootstrap as bootstrap_module

        with patch.object(
            bootstrap_module, "_read_git_blob", return_value=h.legacy_guide_bytes
        ):
            detached = legacy_detached_verify_preflight(
                h.root,
                snapshot_manifest=current_snapshot,
                guide_file=h.legacy_guide_file,
            )

        self.assertEqual("complete", detached["status"])
        self.assertEqual("detached-legacy-verification", detached["lineage_mode"])
        self.assertEqual("none", detached["v4_authority"])
        self.assertFalse(detached["may_set_verified_resolved"])
        self.assertEqual([], detached["allowed_v4_writes"])
        self.assertFalse(detached["appended"])
        self.assertIn("NO_V4_EVENTS_APPENDED", detached["warnings"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))
        active = load_graph(h.root)
        self.assertNotIn(old_guide, active.artifacts)
        self.assertNotIn(old_case, active.cases)
        self.assertFalse(
            any(
                event["event_type"] == "verification_recorded"
                for event in active.events.values()
            )
        )
        self.assertEqual("complete", lint(h.root)["status"])

    def test_detached_assessment_rejects_changed_guide_or_archive_without_writes(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        cutover = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        current_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        before = self.bytes_under(h.root / ".review-lineage")
        h.legacy_guide_file.write_text("# Changed guide\n", encoding="utf-8")
        changed = legacy_detached_verify_preflight(
            h.root,
            snapshot_manifest=current_snapshot,
            guide_file=h.legacy_guide_file,
            archive_id=cutover["legacy_archive_id"],
        )
        self.assertEqual("invalid", changed["status"])
        self.assertIn("SNAPSHOT_CHANGED:legacy-bootstrap-guide.md", changed["reasons"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

        changed_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        digest_mismatch = legacy_detached_verify_preflight(
            h.root,
            snapshot_manifest=changed_snapshot,
            guide_file=h.legacy_guide_file,
            archive_id=cutover["legacy_archive_id"],
        )
        self.assertEqual("unavailable", digest_mismatch["status"])
        self.assertIn("LEGACY_GUIDE_DIGEST_MISMATCH", digest_mismatch["reasons"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

        # The receipt is part of the archive proof, so even a re-digested
        # semantic downgrade cannot turn it into a detached authority.
        archive = h.root / ".review-lineage" / "legacy" / cutover["legacy_archive_id"]
        receipt_path = archive / "bootstrap-receipt.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        receipt["authority"] = "continuable"
        unsigned = {
            key: value for key, value in receipt.items() if key != "receipt_digest"
        }
        from lineage.model import sha256

        receipt["receipt_digest"] = sha256(unsigned)
        receipt_path.write_text(
            json.dumps(receipt, sort_keys=True) + "\n", encoding="utf-8"
        )
        # Restore the guide so the archive boundary, rather than source drift,
        # is the reason for the next read-only rejection.
        h.legacy_guide_file.write_bytes(h.legacy_guide_bytes)
        restored_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        archive_before = self.bytes_under(h.root / ".review-lineage")
        archive_result = legacy_detached_verify_preflight(
            h.root,
            snapshot_manifest=restored_snapshot,
            guide_file=h.legacy_guide_file,
            archive_id=cutover["legacy_archive_id"],
        )
        self.assertEqual("invalid", archive_result["status"])
        self.assertIn(
            "LEGACY_BOOTSTRAP_RECEIPT_AUTHORITY_INVALID", archive_result["reasons"]
        )
        self.assertEqual(archive_before, self.bytes_under(h.root / ".review-lineage"))

    def test_detached_preflight_cli_is_read_only_and_contract_docs_keep_the_boundary(
        self,
    ) -> None:
        h, old_case, old_guide = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        cutover = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        current_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        temporary = tempfile.TemporaryDirectory(prefix="legacy-detached-verify-cli-")
        self.addCleanup(temporary.cleanup)
        snapshot_path = Path(temporary.name) / "snapshot.json"
        snapshot_path.write_text(json.dumps(current_snapshot), encoding="utf-8")
        before = self.bytes_under(h.root / ".review-lineage")
        stdout = io.StringIO()

        import lineage.legacy_bootstrap as bootstrap_module

        with (
            patch.object(
                bootstrap_module, "_read_git_blob", return_value=h.legacy_guide_bytes
            ),
            contextlib.redirect_stdout(stdout),
        ):
            self.assertEqual(
                0,
                cli_main(
                    [
                        "legacy-detached-verify-preflight",
                        "--root",
                        str(h.root),
                        "--snapshot",
                        str(snapshot_path),
                        "--guide-file",
                        str(h.legacy_guide_file),
                        "--archive-id",
                        cutover["legacy_archive_id"],
                    ]
                ),
            )
        result = json.loads(stdout.getvalue())
        self.assertEqual("complete", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))
        active = load_graph(h.root)
        self.assertNotIn(old_case, active.cases)
        self.assertNotIn(old_guide, active.artifacts)

        root = Path(__file__).resolve().parents[1]
        reference = (root / "references" / "lineage-v4.md").read_text(encoding="utf-8")
        verify_skill = (root / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        for text in (reference, verify_skill):
            self.assertIn("legacy-detached-verify-preflight", text)
        self.assertIn("allowed_v4_writes: []", verify_skill)
        self.assertIn("never authorizes a V4 write", reference)
        self.assertIn("no V4 events", verify_skill)
        self.assertIn("never V4", reference)
        self.assertIn("do not manufacture a placeholder V4 request", verify_skill)
        self.assertIn("Do not create a report under `docs/` yet", verify_skill)
        self.assertIn("For a detached legacy report, stop", verify_skill)

    def test_detached_assessment_rejects_malformed_receipt_boundary_without_traceback_or_writes(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        cutover = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        current_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        receipt_path = (
            h.root
            / ".review-lineage"
            / "legacy"
            / cutover["legacy_archive_id"]
            / "bootstrap-receipt.json"
        )
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        receipt["not_reconstructed"] = [{}]
        unsigned = {
            key: value for key, value in receipt.items() if key != "receipt_digest"
        }
        from lineage.model import sha256

        receipt["receipt_digest"] = sha256(unsigned)
        receipt_path.write_text(
            json.dumps(receipt, sort_keys=True) + "\n", encoding="utf-8"
        )
        before = self.bytes_under(h.root / ".review-lineage")

        result = legacy_detached_verify_preflight(
            h.root,
            snapshot_manifest=current_snapshot,
            guide_file=h.legacy_guide_file,
            archive_id=cutover["legacy_archive_id"],
        )

        self.assertEqual("invalid", result["status"])
        self.assertIn("LEGACY_BOOTSTRAP_RECEIPT_BOUNDARY_INVALID", result["reasons"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

    def test_detached_assessment_rejects_noncanonical_snapshot_scope_and_exclusions(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        cutover = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        before = self.bytes_under(h.root / ".review-lineage")
        wrong_component = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component="other-component",
        )
        scope_result = legacy_detached_verify_preflight(
            h.root,
            snapshot_manifest=wrong_component,
            guide_file=h.legacy_guide_file,
            archive_id=cutover["legacy_archive_id"],
        )
        self.assertEqual("invalid", scope_result["status"])
        self.assertIn(
            "LEGACY_DETACHED_VERIFY_SNAPSHOT_SCOPE_MISMATCH", scope_result["reasons"]
        )

        excluded_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
            exclusions=[".git", ".review-lineage", "service.py"],
        )
        exclusion_result = legacy_detached_verify_preflight(
            h.root,
            snapshot_manifest=excluded_snapshot,
            guide_file=h.legacy_guide_file,
            archive_id=cutover["legacy_archive_id"],
        )
        self.assertEqual("invalid", exclusion_result["status"])
        self.assertIn(
            "LEGACY_DETACHED_VERIFY_NONCANONICAL_SNAPSHOT_EXCLUSIONS",
            exclusion_result["reasons"],
        )
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

    def test_historical_guide_requires_its_document_ref_repository_in_ref_set(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        cutover = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        from lineage.legacy_bootstrap import (
            _historical_guide_for_path,
            _read_verified_legacy_archive,
        )

        _archive, _receipt, records, _inventory, _ledger_digest, _receipt_digest = (
            _read_verified_legacy_archive(h.root, cutover["legacy_archive_id"])
        )
        altered_records = copy.deepcopy(records)
        guide_record = next(
            record
            for record in altered_records
            if record["event"]["event_type"] == "artifact_registered"
            and record["event"]["payload"].get("artifact_type") == "guide"
        )
        guide_record["event"]["payload"]["ref_set"][0]["repo_id"] = "repo-foreign"
        before = self.bytes_under(h.root / ".review-lineage")

        import lineage.legacy_bootstrap as bootstrap_module

        with (
            patch.object(
                bootstrap_module, "_read_git_blob", return_value=h.legacy_guide_bytes
            ),
            self.assertRaises(GraphError) as captured,
        ):
            _historical_guide_for_path(
                altered_records,
                relative_path=h.legacy_guide_file.relative_to(h.root).as_posix(),
                repository={
                    "repo_id": h.primary_repo_id,
                    "repo_key": "github.com/acme/web",
                },
                guide_bytes=h.legacy_guide_bytes,
                root=h.root,
            )

        self.assertEqual("LEGACY_GUIDE_DOCUMENT_REF_MISMATCH", str(captured.exception))
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

    def test_archive_name_must_match_its_pinned_ledger_digest(self) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        cutover = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        archive = h.root / ".review-lineage" / "legacy" / cutover["legacy_archive_id"]
        renamed = archive.with_name("legacy_v4_aaaaaaaaaaaaaaaaaaaaaaaa")
        archive.rename(renamed)
        before = self.bytes_under(h.root / ".review-lineage")

        result = verify_legacy_archive(h.root, renamed.name)

        self.assertEqual("invalid", result["status"])
        self.assertIn("LEGACY_BOOTSTRAP_ARCHIVE_ID_MISMATCH", result["reasons"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

    def test_detached_assessment_rejects_tampered_fresh_root_binding_without_writes(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        cutover = bootstrap_legacy_ledger(
            h.root,
            snapshot_manifest=snapshot,
            request=self.action_request(preflight, request),
            confirmed_fresh_root=True,
        )
        current_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        archive = h.root / ".review-lineage" / "legacy" / cutover["legacy_archive_id"]
        receipt_path = archive / "bootstrap-receipt.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        receipt["fresh_root"]["events"][0]["event_digest"] = "sha256:" + ("0" * 64)
        unsigned = {
            key: value for key, value in receipt.items() if key != "receipt_digest"
        }
        from lineage.model import sha256

        receipt["receipt_digest"] = sha256(unsigned)
        receipt_path.write_text(
            json.dumps(receipt, sort_keys=True) + "\n", encoding="utf-8"
        )
        before = self.bytes_under(h.root / ".review-lineage")

        import lineage.legacy_bootstrap as bootstrap_module

        with patch.object(
            bootstrap_module, "_read_git_blob", return_value=h.legacy_guide_bytes
        ):
            result = legacy_detached_verify_preflight(
                h.root,
                snapshot_manifest=current_snapshot,
                guide_file=h.legacy_guide_file,
                archive_id=cutover["legacy_archive_id"],
            )

        self.assertEqual("invalid", result["status"])
        self.assertIn("LEGACY_DETACHED_VERIFY_FRESH_ROOT_NOT_ACTIVE", result["reasons"])
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

    def test_partial_or_unpaired_legacy_shapes_never_authorize_a_cutover(self) -> None:
        for label, partial_proof, include_progress in [
            ("partial-proof", True, True),
            ("unpaired-proofless", False, False),
        ]:
            with self.subTest(label=label):
                h, _, _ = self.legacy_fixture(
                    partial_proof=partial_proof, include_progress=include_progress
                )
                snapshot, request = self.snapshot_and_request(h)
                before = self.bytes_under(h.root / ".review-lineage")
                result = legacy_bootstrap_preflight(
                    h.root, snapshot_manifest=snapshot, request=request
                )
                self.assertEqual("invalid", result["status"])
                self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

    def test_any_extra_semantic_defect_or_identity_mismatch_rejects_legacy_profile(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture(malformed_extra=True)
        snapshot, request = self.snapshot_and_request(h)
        before = self.bytes_under(h.root / ".review-lineage")
        malformed = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        self.assertEqual("invalid", malformed["status"])
        self.assertTrue(
            malformed["reasons"][0].startswith("LEGACY_PROFILE_EXTRA_INVALIDITY:")
        )
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

        valid, _, _ = self.legacy_fixture()
        valid_snapshot, valid_request = self.snapshot_and_request(valid)
        identity_mismatch = legacy_bootstrap_preflight(
            valid.root,
            snapshot_manifest=valid_snapshot,
            request={
                **valid_request,
                "project_id": "project-other",
                "project_key": "acme/other",
            },
        )
        self.assertEqual("invalid", identity_mismatch["status"])
        self.assertIn("LEGACY_PROJECT_IDENTITY_MISMATCH", identity_mismatch["reasons"])

    def test_pinned_inventory_tampering_and_confirmation_fail_without_writes(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        action = self.action_request(preflight, request)
        before = self.bytes_under(h.root / ".review-lineage")
        self.assertEqual(
            "invalid",
            bootstrap_legacy_ledger(h.root, snapshot_manifest=snapshot, request=action)[
                "status"
            ],
        )
        stale = {**action, "expected_legacy_ledger_digest": "sha256:" + "0" * 64}
        self.assertEqual(
            "stale",
            bootstrap_legacy_ledger(
                h.root,
                snapshot_manifest=snapshot,
                request=stale,
                confirmed_fresh_root=True,
            )["status"],
        )
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

        # A bootstrap action is bound to the exact reviewed source snapshot,
        # not merely to the old ledger inventory.
        (h.root / "service.py").write_text(
            "def run():\n    return 2\n", encoding="utf-8"
        )
        changed_snapshot = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )
        self.assertEqual(
            "stale",
            bootstrap_legacy_ledger(
                h.root,
                snapshot_manifest=changed_snapshot,
                request=action,
                confirmed_fresh_root=True,
            )["status"],
        )

        # Envelope/file tampering cannot be classified as a safe historic
        # profile, even when it has the old-looking event ID and payload.
        target = next(events_path(h.root).glob("*.json"))
        target.write_text("{}\n", encoding="utf-8")
        self.assertEqual(
            "invalid",
            legacy_bootstrap_preflight(
                h.root, snapshot_manifest=snapshot, request=request
            )["status"],
        )

    def test_normal_writers_and_a_current_graph_cannot_enter_legacy_mode(self) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        before = self.bytes_under(h.root / ".review-lineage")
        with self.assertRaises(GraphError):
            append_event(
                h.root,
                {
                    "event_id": "evt-cannot-repair-legacy",
                    "event_type": "case_opened",
                    "project": h.project,
                    "scope": [],
                    "payload": {
                        "case_id": "case-cannot-repair-legacy",
                        "fingerprint": digest("cannot-repair"),
                        "title": "must not append through an invalid ancestor",
                        "history_incomplete": False,
                    },
                },
                "evt-legacy-minimal-progress",
            )
        with self.assertRaises(GraphError):
            init_ledger(
                h.root,
                project_id=h.project["project_id"],
                project_key=h.project["project_key"],
                repo_id=h.primary_repo_id,
                repo_key="github.com/acme/web",
                initial_ref_set=snapshot["ref_set"],
            )
        self.assertEqual(before, self.bytes_under(h.root / ".review-lineage"))

        current = self.harness()
        current_snapshot, current_request = self.snapshot_and_request(current)
        no_migration = legacy_bootstrap_preflight(
            current.root,
            snapshot_manifest=current_snapshot,
            request=current_request,
        )
        self.assertEqual("invalid", no_migration["status"])
        self.assertIn("LEGACY_BOOTSTRAP_NOT_REQUIRED", no_migration["reasons"])

    def test_interrupted_cutover_blocks_normal_graph_use_until_explicit_recovery(
        self,
    ) -> None:
        h, _, _ = self.legacy_fixture()
        snapshot, request = self.snapshot_and_request(h)
        preflight = legacy_bootstrap_preflight(
            h.root, snapshot_manifest=snapshot, request=request
        )
        action = self.action_request(preflight, request)
        import lineage.legacy_bootstrap as bootstrap_module

        with patch.object(
            bootstrap_module,
            "_activate_stage",
            side_effect=LedgerError("INJECTED_ACTIVATION_FAILURE"),
        ):
            interrupted = bootstrap_legacy_ledger(
                h.root,
                snapshot_manifest=snapshot,
                request=action,
                confirmed_fresh_root=True,
            )
        self.assertEqual("unavailable", interrupted["status"])
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            load_graph(h.root)
        source = h.root / "service.py"
        source.write_text("def run():\n    return 99\n", encoding="utf-8")
        stale_recovery = recover_legacy_bootstrap(h.root)
        self.assertEqual("stale", stale_recovery["status"])
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            load_graph(h.root)
        source.write_text("def run():\n    return 1\n", encoding="utf-8")
        recovered = recover_legacy_bootstrap(h.root)
        self.assertEqual("complete", recovered["status"])
        self.assertEqual("complete", lint(h.root)["status"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
