"""E2E contracts for explicit, presentation-only V4 review merges."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage import (
    GraphError,
    create_snapshot,
    ingest_merged_review,
    ingest_review,
    load_graph,
    merge_review_preflight,
    register_finalized_artifact,
    resolve,
    review_case_fingerprint,
    verify_finalized_artifact,
)

# `append_event` is package-internal: it refuses only the verification closure,
# so it is reached through `lineage.model` rather than the package surface.
from lineage.model import append_event, graph_heads
from lineage.snapshot import file_digest


class MergedReviewTests(unittest.TestCase):
    project_id = "project-merged-review"
    project_key = "example/merged-review"
    repo_id = "repo-merged-review"
    repo_key = "github.com/example/merged-review"
    component = "toolkit"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-merge-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "src").mkdir()
        (root / "src" / "service.py").write_text(
            "def run():\n    return 1\n", encoding="utf-8"
        )
        artifacts = base / "artifacts"
        artifacts.mkdir()
        return temporary, root, artifacts

    def snapshot(self, root: Path) -> dict[str, object]:
        return create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )

    def source_reports(
        self, root: Path, artifacts: Path, manifest: dict[str, object]
    ) -> dict[str, dict[str, object]]:
        reports: dict[str, dict[str, object]] = {}
        for name, producer_key, title in (
            ("code", "CR-1", "Input validation"),
            ("product", "PR-1", "Missing self-service flow"),
            ("conversion", "CONV-1", "Checkout friction"),
            ("ux", "UX-1", "Confusing form recovery"),
        ):
            report = artifacts / f"{name}.md"
            report.write_text(f"# {name.title()} report\n\n{title}\n", encoding="utf-8")
            result = ingest_review(
                root,
                snapshot_manifest=manifest,
                artifact_file=report,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                review_run_id=f"run-{name}-review",
                artifact_id=f"artifact-{name}-review",
                document_ref=(
                    f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/{name}-review.md"
                ),
                findings=[
                    {
                        "producer_key": producer_key,
                        "fingerprint": review_case_fingerprint(name, {"title": title}),
                        "title": title,
                    }
                ],
                expected_graph_heads=graph_heads(root),
            )
            self.assertEqual("complete", result["status"])
            reports[name] = {"result": result, "path": report}
        return reports

    def merge_request(
        self,
        manifest: dict[str, object],
        reports: dict[str, dict[str, object]],
        *,
        artifact_id: str = "artifact-merged-review",
        merge_run_id: str = "run-merged-review",
    ) -> dict[str, object]:
        mappings = {
            name: report["result"]["case_mapping"][0]  # type: ignore[index]
            for name, report in reports.items()
        }
        source_artifacts = [
            {
                "artifact_id": report["result"]["artifact_id"],  # type: ignore[index]
                "artifact_digest": report["result"]["artifact_digest"],  # type: ignore[index]
                "source_run_id": report["result"]["review_run_id"],  # type: ignore[index]
                "source_ref_set": manifest["ref_set"],
                "source_file": str(report["path"]),
            }
            # Deliberately reverse input order: no filename/date/version may
            # become an accidental source selector.
            for report in reversed(list(reports.values()))
        ]

        def row(name: str) -> dict[str, Any]:
            return {
                "source_artifact_id": reports[name]["result"]["artifact_id"],  # type: ignore[index]
                "case_id": mappings[name]["case_id"],
                "observation_id": mappings[name]["observation_id"],
            }

        return {
            "flow": "merge-reviews",
            "project_id": self.project_id,
            "project_key": self.project_key,
            "merge_run_id": merge_run_id,
            "artifact_id": artifact_id,
            "document_ref": (
                f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/{artifact_id}.md"
            ),
            "source_ref_set": manifest["ref_set"],
            "source_artifacts": source_artifacts,
            "presentation_rows": [
                {
                    "presentation_key": "MR-01",
                    "source_observations": [row("code"), row("ux")],
                },
                {"presentation_key": "MR-02", "source_observations": [row("product")]},
                {
                    "presentation_key": "MR-03",
                    "source_observations": [row("conversion")],
                },
            ],
            "expected_graph_heads": list(
                graph_heads(reports["code"]["path"].parent.parent / "repository")
            ),
        }

    def test_four_source_merge_is_atomic_presentation_and_preserves_case_state(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.snapshot(root)
        reports = self.source_reports(root, artifacts, manifest)
        request = self.merge_request(manifest, reports)
        request["expected_graph_heads"] = list(graph_heads(root))
        merged = artifacts / "merged.md"
        merged.write_text("# Merged review\n\nAll four sources.\n", encoding="utf-8")
        result = ingest_merged_review(
            root,
            artifact_file=merged,
            **{key: value for key, value in request.items() if key != "flow"},
        )
        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])

        graph = load_graph(root)
        self.assertEqual("merge", graph.runs["run-merged-review"]["run_type"])
        self.assertEqual(
            "merged_review", graph.artifacts["artifact-merged-review"]["artifact_type"]
        )
        self.assertEqual(4, len(graph.cases))
        self.assertEqual(4, len(graph.observations))
        self.assertTrue(all(not targets for targets in graph.case_edges.values()))
        self.assertEqual(3, len(graph.merge_projections))
        self.assertEqual(
            2,
            len(
                graph.merge_projections[("artifact-merged-review", "MR-01")]["case_ids"]
            ),
        )
        self.assertTrue(all(case["outcome"] == "open" for case in graph.cases.values()))
        self.assertEqual(
            sorted(report["result"]["artifact_id"] for report in reports.values()),  # type: ignore[index]
            result["source_artifact_ids"],
        )

        case_ids = [
            report["result"]["case_mapping"][0]["case_id"]
            for report in reports.values()
        ]  # type: ignore[index]
        guide_request = {
            "flow": "impl-guide",
            "project_id": self.project_id,
            "project_key": self.project_key,
            "expected_graph_heads": result["graph_heads"],
            "source_artifact_id": result["artifact_id"],
            "source_artifact_digest": result["artifact_digest"],
            "source_run_id": result["merge_run_id"],
            "source_ref_set": manifest["ref_set"],
            "merge_source_artifacts": request["source_artifacts"],
            "case_ids": case_ids,
        }
        gate = resolve(root, guide_request)
        self.assertEqual("complete", gate["status"])
        self.assertEqual(5, len(gate["source_artifact_ids"]))

        missing_source = {
            **guide_request,
            "merge_source_artifacts": request["source_artifacts"][:-1],
        }
        self.assertEqual("stale", resolve(root, missing_source)["status"])

    def test_guide_artifact_must_carry_merged_and_full_raw_source_set(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.snapshot(root)
        reports = self.source_reports(root, artifacts, manifest)
        request = self.merge_request(manifest, reports)
        request["expected_graph_heads"] = list(graph_heads(root))
        merged = artifacts / "merged.md"
        merged.write_text("# Merged review\n", encoding="utf-8")
        result = ingest_merged_review(
            root,
            artifact_file=merged,
            **{key: value for key, value in request.items() if key != "flow"},
        )
        source_ids = [result["artifact_id"], *result["source_artifact_ids"]]
        case_ids = [
            report["result"]["case_mapping"][0]["case_id"]
            for report in reports.values()
        ]  # type: ignore[index]
        project = {"project_id": self.project_id, "project_key": self.project_key}
        scope = [{"repo_id": self.repo_id, "component": self.component}]
        append_event(
            root,
            {
                "event_id": "evt-plan-merged-review",
                "event_type": "run_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "run_id": "run-plan-merged-review",
                    "run_type": "planning",
                    "ref_set": manifest["ref_set"],
                    "input_artifact_ids": source_ids,
                    "status": "completed",
                },
            },
            graph_heads(root),
        )
        guide = artifacts / "guide.md"
        guide.write_text("# Guide\n", encoding="utf-8")
        guide_event = {
            "event_id": "evt-guide-merged-review",
            "event_type": "artifact_registered",
            "project": project,
            "scope": scope,
            "payload": {
                "artifact_id": "artifact-guide-merged-review",
                "artifact_type": "guide",
                "document_ref": f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/impl-guides/guide.md",
                "content_digest": file_digest(guide),
                "ref_set": manifest["ref_set"],
                "run_id": "run-plan-merged-review",
                "based_on": source_ids,
                "case_ids": case_ids,
                "source_artifact_ids": source_ids,
            },
        }
        register_finalized_artifact(root, guide_event, graph_heads(root), guide)
        self.assertIn("artifact-guide-merged-review", load_graph(root).artifacts)

        append_event(
            root,
            {
                "event_id": "evt-plan-missing-raw-source",
                "event_type": "run_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "run_id": "run-plan-missing-raw-source",
                    "run_type": "planning",
                    "ref_set": manifest["ref_set"],
                    "input_artifact_ids": source_ids[:-1],
                    "status": "completed",
                },
            },
            graph_heads(root),
        )
        bad_event = {
            **guide_event,
            "event_id": "evt-guide-missing-raw-source",
            "payload": {
                **guide_event["payload"],
                "artifact_id": "artifact-guide-missing-raw-source",
                "run_id": "run-plan-missing-raw-source",
                "based_on": source_ids[:-1],
                "source_artifact_ids": source_ids[:-1],
            },
        }
        with self.assertRaisesRegex(GraphError, "GUIDE_MERGED_SOURCE_SET_MISMATCH"):
            register_finalized_artifact(root, bad_event, graph_heads(root), guide)

    def test_merge_blocks_graphless_or_unavailable_sources_and_detects_tampering(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.snapshot(root)
        graphless = merge_review_preflight(
            root,
            {
                "flow": "merge-reviews",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "merge_run_id": "run-graphless-merge",
                "artifact_id": "artifact-graphless-merge",
                "document_ref": f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/merged.md",
                "source_ref_set": manifest["ref_set"],
                "source_artifacts": [],
                "presentation_rows": [],
                "expected_graph_heads": ["GENESIS"],
            },
        )
        self.assertEqual("unavailable", graphless["status"])
        self.assertEqual("MERGE_REQUIRES_SOURCE_GRAPH", graphless["reasons"][0])

        reports = self.source_reports(root, artifacts, manifest)
        request = self.merge_request(manifest, reports)
        request["expected_graph_heads"] = list(graph_heads(root))
        merged = artifacts / "merged.md"
        merged.write_text("# Merged review\n", encoding="utf-8")
        unavailable = ingest_merged_review(
            root,
            artifact_file=merged,
            **{
                **{key: value for key, value in request.items() if key != "flow"},
                "source_available": False,
            },
        )
        self.assertEqual("unavailable", unavailable["status"])
        self.assertFalse(unavailable["appended"])
        before = graph_heads(root)
        result = ingest_merged_review(
            root,
            artifact_file=merged,
            **{key: value for key, value in request.items() if key != "flow"},
        )
        self.assertEqual("complete", result["status"])
        self.assertEqual(
            "complete",
            verify_finalized_artifact(root, result["artifact_id"], merged)["status"],
        )
        merged.write_text("# Tampered merged review\n", encoding="utf-8")
        self.assertEqual(
            "invalid",
            verify_finalized_artifact(root, result["artifact_id"], merged)["status"],
        )
        self.assertNotEqual(before, graph_heads(root))

    def test_merge_preflight_rejects_wrong_source_digest_without_append(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.snapshot(root)
        reports = self.source_reports(root, artifacts, manifest)
        request = self.merge_request(manifest, reports)
        request["expected_graph_heads"] = list(graph_heads(root))
        request["source_artifacts"][0]["artifact_digest"] = "sha256:" + "0" * 64  # type: ignore[index]
        before = graph_heads(root)
        result = merge_review_preflight(root, request)
        self.assertEqual("stale", result["status"])
        self.assertIn("ARTIFACT_DIGEST_MISMATCH", result["reasons"][0])
        self.assertEqual(before, graph_heads(root))

    def test_invalid_merge_request_does_not_append(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.snapshot(root)
        report = artifacts / "invalid-merge.md"
        report.write_text("# Invalid merge\n", encoding="utf-8")
        result = ingest_merged_review(
            root,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            merge_run_id="run-invalid-merge",
            artifact_id="artifact-invalid-merge",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/invalid-merge.md",
            source_ref_set=manifest["ref_set"],
            source_artifacts=None,  # type: ignore[arg-type]
            presentation_rows=[],
            expected_graph_heads=["GENESIS"],
        )
        self.assertEqual("invalid", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(("GENESIS",), graph_heads(root))

    def test_merge_and_planning_skill_contracts_require_explicit_receipts(self) -> None:
        root = Path(__file__).resolve().parents[1]
        merge_skill = (root / "merge-reviews" / "SKILL.md").read_text(encoding="utf-8")
        guide_skill = (root / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        for token in (
            "presentation-only",
            "ingest-merged-review",
            "artifact ID/digest, producing run ID",
            "or `latest`",
            "Canonical case IDs",
        ):
            self.assertIn(token, merge_skill)
        for token in (
            "merge_source_artifacts",
            "every raw review artifact",
            "not initialize a ledger",
        ):
            self.assertIn(token, guide_skill)


def merge_unified_findings_section(raw: str) -> str:
    """The `## Unified Findings` section of merge-reviews' OUTPUT FORMAT template.

    Scoped between its own heading and the next one (`## Open counsel
    questions`) rather than searched for across the whole file: `## GUIDELINES`
    deliberately restates both `Canonical case IDs` and the `Match` rule in its
    own words, so an unscoped `assertIn` for either would still pass with the
    schema row itself deleted. `test_the_guidelines_cross_reference_is_outside_this_scope`
    below checks that this boundary is real.
    """

    start = raw.index("## Unified Findings")
    end = raw.index("## Open counsel questions", start)
    return raw[start:end]


class MergeReviewsMatchColumnContractTests(unittest.TestCase):
    """IMPL-11: `Match` is carried through the merge boundary (case_8d66cd3c051904aa0f6b7fdf).

    `merge-reviews/SKILL.md` is markdown read by an agent, not code exercised by
    the graph fixtures above, so this is pinned as a text contract the same way
    `tests/test_lineage_v4_routing_contract.py` pins the routing preflight.
    """

    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.raw = (root / "merge-reviews" / "SKILL.md").read_text(encoding="utf-8")
        self.section = merge_unified_findings_section(self.raw)

    def test_unified_findings_header_carries_match(self) -> None:
        self.assertIn(
            "| # | Source | ID | Canonical case IDs | Area | Severity | Location | Problem | Recommendation | Match |",
            self.section,
        )

    def test_worked_example_rows_each_show_a_match_value(self) -> None:
        for row_ending in (
            "| ... | ... | ... | new / related |",
            "| ... | ... | ... | regression |",
            "| ... | ... | ... | new |",
        ):
            with self.subTest(row_ending=row_ending):
                self.assertIn(row_ending, self.section)

    def test_match_is_carried_unchanged_and_asserts_nothing_about_case_state(
        self,
    ) -> None:
        for fragment in (
            "`Match` carries the row's source observation's ingress verdict unchanged",
            "in the same order as `Canonical case IDs` for a grouped row",
            "this is presentation grouping and asserts nothing about case state",
            "it is display, not lifecycle, so it creates no case operation, `case_related`, or closure",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_all_three_match_sources_are_named(self) -> None:
        for fragment in (
            "`extended-code-review`'s `Match` column",
            "`redo-code-review`'s `Status` column where the source is a delta report",
            "`project-cases`' `last_ingress_match`",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_no_ingress_match_recorded_is_a_reason_never_a_blank_or_a_guess(
        self,
    ) -> None:
        self.assertIn("NO_INGRESS_MATCH_RECORDED", self.section)
        self.assertIn(
            'e.g. "Match unpopulated — this source predates the `Match`/`Status` column and `project-cases` returned `NO_INGRESS_MATCH_RECORDED`."',
            self.section,
        )
        self.assertIn("Never guess `new` for an absent value", self.section)

    def test_the_guidelines_cross_reference_is_outside_this_scope(self) -> None:
        # `## GUIDELINES` restates the same rule in its own words ("Never guess
        # a `Match` verdict"). It must be absent from the scoped slice above —
        # otherwise the scoping in this file would be decorative rather than
        # load-bearing, exactly the failure mode this module's own docstring
        # warns about.
        self.assertNotIn("Never guess a `Match` verdict", self.section)
        self.assertIn("Never guess a `Match` verdict", self.raw)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
