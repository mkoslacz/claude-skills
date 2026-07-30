"""Tests for the fail-closed bootstrap and detached artifact proof contract."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from lineage import (
    GraphError,
    LedgerError,
    create_snapshot,
    ingest_proposal,
    ingest_review,
    load_graph,
    resolve,
    review_case_fingerprint,
)
from lineage import ingress, model
from lineage.linter import lint
from lineage.model import (
    ROOT_BOOTSTRAP_SOURCE_KINDS,
    append_event,
    events_path,
    graph_heads,
    init_ledger,
    init_ledger_with_receipt,
    initialization_transaction_path,
    recover_initialization,
    register_finalized_artifact,
    verify_finalized_artifact,
)
from lineage.snapshot import file_digest, verify_snapshot


class LineageV4BootstrapTests(unittest.TestCase):
    repo_id = "repo-bootstrap"
    repo_key = "github.com/example/bootstrap"
    component = "toolkit"

    def make_repository(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-bootstrap-")
        root = Path(temporary.name)
        (root / "src").mkdir()
        (root / "src" / "module.py").write_text("value = 1\n", encoding="utf-8")
        (root / "README.md").write_text("snapshot fixture\n", encoding="utf-8")
        (root / ".git").mkdir()
        (root / ".git" / "ignored-state").write_text("not source\n", encoding="utf-8")
        return temporary, root

    def snapshot(self, root: Path) -> dict[str, object]:
        return create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )

    def event_files(self, root: Path) -> list[Path]:
        directory = events_path(root)
        return sorted(directory.glob("*.json")) if directory.is_dir() else []

    def event_types(self, root: Path) -> list[str]:
        """Return the on-disk event types in parent order."""

        graph = load_graph(root)
        return [
            graph.events[event_id]["event_type"] for event_id in graph.topological_order
        ]

    def bootstrap_ingest(
        self,
        root: Path,
        report: Path,
        *,
        manifest: dict[str, object],
        run: str = "run-genesis-batch",
        artifact: str = "artifact-genesis-batch",
    ) -> dict[str, object]:
        """Run the one ingress that has to create a graph and a receipt at once."""

        return ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=report,
            project_id="project-genesis",
            project_key="example/genesis",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id=run,
            artifact_id=artifact,
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/{artifact}.md",
            findings=[
                {
                    "producer_key": "CR-1",
                    "fingerprint": "sha256:" + "1" * 64,
                    "title": "Genesis and its receipt are one transaction",
                }
            ],
            expected_graph_heads="GENESIS",
        )

    def ingest_losing_to_competitor(
        self,
        root: Path,
        report: Path,
        manifest: dict[str, object],
        *,
        project_id: str,
        project_key: str,
    ) -> dict[str, Any]:
        """Land a competing genesis in the only instant that is still a race.

        The competitor initializes after the preflight has answered `complete`
        and before the transaction takes its locks — everything after that point
        is under both locks, so there is no later moment to land in.
        """

        real_preflight = ingress.root_review_preflight
        competitor: list[dict[str, Any]] = []

        def preflight_then_competitor(*args: Any, **kwargs: Any) -> dict[str, Any]:
            answer = real_preflight(*args, **kwargs)
            if not competitor:
                competitor.extend(
                    init_ledger(
                        root,
                        project_id=project_id,
                        project_key=project_key,
                        repo_id=self.repo_id,
                        repo_key=self.repo_key,
                        initial_ref_set=manifest["ref_set"],  # type: ignore[arg-type]
                    )
                )
            return answer

        with patch(
            "lineage.ingress.root_review_preflight",
            side_effect=preflight_then_competitor,
        ):
            result = self.bootstrap_ingest(root, report, manifest=manifest)
        return {
            "result": result,
            "event_ids": {event["event_id"] for event in competitor},
        }

    def genesis_workspace(
        self,
    ) -> tuple[tempfile.TemporaryDirectory[str], Path, Path, dict[str, object]]:
        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        # The report is finalized *before* the snapshot, exactly as a real root
        # review is: the ingress rebuilds the manifest against the tree, so a
        # file written afterwards would make the source unverifiable.
        report = root / "root-review.md"
        report.write_text("# Root review\n\nCR-1\n", encoding="utf-8")
        return temporary, root, report, self.snapshot(root)

    def test_snapshot_is_deterministic_and_detects_every_in_scope_change(self) -> None:
        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        first = self.snapshot(root)
        second = self.snapshot(root)
        self.assertEqual(first, second)
        self.assertEqual("complete", verify_snapshot(root, first)["status"])

        # Labels only. Each mutation is applied inline in the loop below against
        # that iteration's own `fresh_root`; an earlier dict of lambdas here was
        # never called, and had it been it would have mutated `root` instead.
        mutations = ("bytes", "extra", "missing")
        if hasattr(os, "symlink"):
            (root / "link").symlink_to("README.md")
            symlink_manifest = self.snapshot(root)
            (root / "link").unlink()
            (root / "link").symlink_to("src/module.py")
            self.assertIn(
                "SNAPSHOT_CHANGED:link",
                verify_snapshot(root, symlink_manifest)["reasons"],
            )
            (root / "link").unlink()
        for label in mutations:
            with self.subTest(label=label):
                fresh_temporary, fresh_root = self.make_repository()
                self.addCleanup(fresh_temporary.cleanup)
                manifest = self.snapshot(fresh_root)
                if label == "bytes":
                    (fresh_root / "src" / "module.py").write_text(
                        "value = 2\n", encoding="utf-8"
                    )
                elif label == "extra":
                    (fresh_root / "src" / "extra.py").write_text(
                        "extra = True\n", encoding="utf-8"
                    )
                else:
                    (fresh_root / "README.md").unlink()
                result = verify_snapshot(fresh_root, manifest)
                self.assertEqual("invalid", result["status"])
        executable_temporary, executable_root = self.make_repository()
        self.addCleanup(executable_temporary.cleanup)
        executable_manifest = self.snapshot(executable_root)
        module = executable_root / "src" / "module.py"
        module.chmod(module.stat().st_mode | 0o111)
        self.assertIn(
            "SNAPSHOT_CHANGED:src/module.py",
            verify_snapshot(executable_root, executable_manifest)["reasons"],
        )

    def test_initialization_is_recoverable_without_genesis_fallback(self) -> None:
        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        refs = self.snapshot(root)["ref_set"]
        assert isinstance(refs, list)
        from lineage import model

        real_write = model._write_event_file
        calls = 0

        def fail_after_first(directory: Path, event: dict[str, object]) -> Path:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("injected crash boundary")
            return real_write(directory, event)

        with (
            patch("lineage.model._write_event_file", side_effect=fail_after_first),
            self.assertRaises(OSError),
        ):
            init_ledger(
                root,
                project_id="project-bootstrap",
                project_key="example/bootstrap",
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=refs,
            )
        self.assertTrue(initialization_transaction_path(root).exists())
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            load_graph(root)
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            graph_heads(root)

        project_event, repository_event = init_ledger(
            root,
            project_id="project-bootstrap",
            project_key="example/bootstrap",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        self.assertFalse(initialization_transaction_path(root).exists())
        graph = load_graph(root)
        self.assertEqual((repository_event["event_id"],), graph.heads)
        self.assertIn(project_event["event_id"], graph.events)

    def test_artifact_registration_is_bound_to_final_bytes_and_detects_tampering(
        self,
    ) -> None:
        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        snapshot = self.snapshot(root)
        refs = snapshot["ref_set"]
        assert isinstance(refs, list)
        init_ledger(
            root,
            project_id="project-artifact",
            project_key="example/artifact",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        append_event(
            root,
            {
                "event_id": "evt-run-final-artifact",
                "event_type": "run_recorded",
                "project": {
                    "project_id": "project-artifact",
                    "project_key": "example/artifact",
                },
                "scope": [{"repo_id": self.repo_id, "component": self.component}],
                "payload": {
                    "run_id": "run-final-artifact",
                    "run_type": "review",
                    "ref_set": refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
            graph_heads(root),
        )
        report = root / "final-report.md"
        report.write_text(
            "# Final report\n\nImmutable review bytes.\n", encoding="utf-8"
        )
        event = {
            "event_id": "evt-artifact-final-bytes",
            "event_type": "artifact_registered",
            "project": {
                "project_id": "project-artifact",
                "project_key": "example/artifact",
            },
            "scope": [{"repo_id": self.repo_id, "component": self.component}],
            "payload": {
                "artifact_id": "artifact-final-bytes",
                "artifact_type": "review",
                "document_ref": f"repo:{self.repo_key}@{snapshot['snapshot_digest']}:docs/audits/final-report.md",
                "content_digest": file_digest(report),
                "ref_set": refs,
                "run_id": "run-final-artifact",
                "based_on": [],
            },
        }
        register_finalized_artifact(root, event, graph_heads(root), report)
        files_before = len(self.event_files(root))
        self.assertEqual(
            "complete",
            verify_finalized_artifact(root, "artifact-final-bytes", report)["status"],
        )
        report.write_text("# Final report\n\nTampered.\n", encoding="utf-8")
        self.assertEqual(
            "invalid",
            verify_finalized_artifact(root, "artifact-final-bytes", report)["status"],
        )

        malformed = {
            **event,
            "event_id": "evt-artifact-wrong-bytes",
            "payload": {
                **event["payload"],
                "artifact_id": "artifact-wrong-bytes",
                "content_digest": "sha256:" + "0" * 64,
            },
        }
        before = graph_heads(root)
        with self.assertRaisesRegex(GraphError, "ARTIFACT_DIGEST_BYTES_MISMATCH"):
            register_finalized_artifact(root, malformed, before, report)
        self.assertEqual(before, graph_heads(root))

        # The locator is bound as well as the bytes: an artifact recorded at a
        # revision nobody admitted, or under a repository key nobody registered,
        # is refused at the write that would make it authoritative.  The file is
        # restored first so the digest check passes and the locator is provably
        # what refuses these two.
        report.write_text(
            "# Final report\n\nImmutable review bytes.\n", encoding="utf-8"
        )
        unadmitted_revision = {
            **event,
            "event_id": "evt-artifact-unadmitted-revision",
            "payload": {
                **event["payload"],
                "artifact_id": "artifact-unadmitted-revision",
                "document_ref": f"repo:{self.repo_key}@sha256:{'b' * 64}:docs/audits/final-report.md",
            },
        }
        with self.assertRaisesRegex(
            GraphError, "DOCUMENT_REF_REVISION_NOT_ADMITTED:document_ref"
        ):
            register_finalized_artifact(root, unadmitted_revision, before, report)
        self.assertEqual(before, graph_heads(root))
        self.assertEqual(files_before, len(self.event_files(root)))

        unregistered_repository = {
            **event,
            "event_id": "evt-artifact-unregistered-repository",
            "payload": {
                **event["payload"],
                "artifact_id": "artifact-unregistered-repository",
                "document_ref": (
                    f"repo:github.com/example/never-registered@{snapshot['snapshot_digest']}"
                    ":docs/audits/final-report.md"
                ),
            },
        }
        with self.assertRaisesRegex(
            GraphError, "DOCUMENT_REF_REPOSITORY_NOT_ADMITTED:document_ref"
        ):
            register_finalized_artifact(root, unregistered_repository, before, report)
        self.assertEqual(before, graph_heads(root))
        self.assertEqual(files_before, len(self.event_files(root)))

    def test_an_unbindable_locator_already_on_the_ledger_still_projects(self) -> None:
        """The projection path stays a bare syntax check, on purpose.

        Binding inside `_apply_artifact` would re-derive every historical
        locator on each `load_graph`, and an event is immutable — a recorded
        fact would become a verdict that moves.  So an `artifact_registered`
        that reached the ledger before the write-time binding existed, or
        through the internal writer, must still materialize.
        """

        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        snapshot = self.snapshot(root)
        refs = snapshot["ref_set"]
        assert isinstance(refs, list)
        init_ledger(
            root,
            project_id="project-bare-locator",
            project_key="example/bare-locator",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        project = {
            "project_id": "project-bare-locator",
            "project_key": "example/bare-locator",
        }
        scope = [{"repo_id": self.repo_id, "component": self.component}]
        append_event(
            root,
            {
                "event_id": "evt-run-bare-locator",
                "event_type": "run_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "run_id": "run-bare-locator",
                    "run_type": "review",
                    "ref_set": refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
            graph_heads(root),
        )
        append_event(
            root,
            {
                "event_id": "evt-artifact-bare-locator",
                "event_type": "artifact_registered",
                "project": project,
                "scope": scope,
                "payload": {
                    "artifact_id": "artifact-bare-locator",
                    "artifact_type": "review",
                    # Syntactically valid, and bound to nothing: neither the
                    # repository key nor the revision appears in the ref set.
                    "document_ref": f"repo:example/legacy-key@sha256:{'c' * 64}:docs/audits/legacy.md",
                    "content_digest": "sha256:" + "d" * 64,
                    "ref_set": refs,
                    "run_id": "run-bare-locator",
                    "based_on": [],
                },
            },
            graph_heads(root),
        )
        self.assertIn("artifact-bare-locator", load_graph(root).artifacts)

    def test_bootstrap_ingest_commits_genesis_and_its_receipt_as_one_batch(
        self,
    ) -> None:
        _, root, report, manifest = self.genesis_workspace()
        result = self.bootstrap_ingest(root, report, manifest=manifest)
        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])
        self.assertEqual(
            ["project_registered", "repository_registered", "review_ingested"],
            self.event_types(root),
        )
        self.assertEqual(1, len(load_graph(root).heads))
        self.assertEqual(3, len(self.event_files(root)))
        self.assertFalse(initialization_transaction_path(root).exists())

    def test_a_competitor_winning_the_genesis_race_leaves_no_events_from_this_ingress(
        self,
    ) -> None:
        """The gap between genesis and its receipt is where the old defect lived.

        A competitor is landed after the preflight has answered `complete` and
        before the transaction takes its locks — the one instant at which the
        caller's asserted `GENESIS` can still go stale.  Everything from the
        compare-and-swap to the last event file now happens under both locks,
        so this ingress writes nothing at all rather than leaving its own
        `project_registered` and `repository_registered` behind.
        """

        _, root, report, manifest = self.genesis_workspace()
        competitor = self.ingest_losing_to_competitor(
            root,
            report,
            manifest,
            project_id="project-competitor",
            project_key="example/competitor",
        )
        result = competitor["result"]
        self.assertNotEqual("complete", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(
            competitor["event_ids"],
            {e["event_id"] for e in load_graph(root).events.values()},
        )
        self.assertNotIn("review_ingested", self.event_types(root))

    def test_a_byte_identical_competing_genesis_does_not_absorb_this_receipt(
        self,
    ) -> None:
        """The idempotent answer is wrong the moment a receipt rides along.

        `init_ledger` returns the existing events when a repeat call carries
        identical inputs.  A caller that also brought a receipt must not get
        that answer: it would report success for a `review_ingested` nobody
        wrote.  The clock is frozen so the competitor's genesis is byte-for-byte
        the one this ingress would have written — without that, the two differ
        by their `recorded_at` and the guard is never reached.
        """

        with patch("lineage.model.utc_now", return_value="2030-01-01T00:00:00Z"):
            _, root, report, manifest = self.genesis_workspace()
            competitor = self.ingest_losing_to_competitor(
                root,
                report,
                manifest,
                project_id="project-genesis",
                project_key="example/genesis",
            )
        self.assertEqual("stale", competitor["result"]["status"])
        self.assertIn("LEDGER_ALREADY_INITIALIZED", competitor["result"]["reasons"])
        self.assertFalse(competitor["result"]["appended"])
        self.assertEqual(
            ["project_registered", "repository_registered"], self.event_types(root)
        )

    def test_a_refused_postflight_removes_the_whole_bootstrap_batch(self) -> None:
        """A ledger the postflight will not accept must not survive at all.

        The postflight runs while the transaction still holds both locks, so no
        other writer can have observed the batch and nothing can point at it.
        Removing it is a transaction abort, not a rewrite of append-only history
        — and it is the difference between `appended: false` and `appended:
        false` plus an unusable genesis somebody has to clean up by hand.
        """

        _, root, report, manifest = self.genesis_workspace()
        with patch(
            "lineage.ingress.lint",
            return_value={"status": "ambiguous", "errors": [], "warnings": []},
        ):
            result = self.bootstrap_ingest(root, report, manifest=manifest)
        self.assertEqual("unavailable", result["status"])
        self.assertIn("REVIEW_INGRESS_POSTFLIGHT_FAILED", result["reasons"])
        self.assertFalse(result["appended"])
        self.assertNotIn("event_id", result)
        self.assertNotIn("event_digest", result)
        self.assertNotIn("postflight", result)
        self.assertEqual([], self.event_files(root))
        self.assertFalse(initialization_transaction_path(root).exists())

    def test_a_genesis_append_has_no_parent_to_compare_and_still_lands(self) -> None:
        """The one event with no parents cannot lose a clock comparison."""

        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        append_event(
            root,
            {
                "event_id": "evt-genesis-no-parents",
                "event_type": "project_registered",
                "project": {
                    "project_id": "project-genesis-clock",
                    "project_key": "example/genesis-clock",
                },
                "scope": [],
                "payload": {},
                # Deliberately far in the past: with nothing to compare against,
                # no timestamp can be an inversion.
                "recorded_at": "2020-01-01T00:00:00Z",
            },
            "GENESIS",
        )
        self.assertEqual(["project_registered"], self.event_types(root))

    def interrupt_bootstrap_batch(
        self, root: Path, report: Path, manifest: dict[str, object]
    ) -> None:
        """Leave a committed three-event journal that no event file backs yet."""

        real_write = model._write_event_file
        calls = 0

        def fail_on_the_receipt(directory: Path, event: dict[str, object]) -> Path:
            nonlocal calls
            calls += 1
            if calls == 3:
                raise OSError("injected crash inside the initialization batch")
            return real_write(directory, event)

        with (
            patch("lineage.model._write_event_file", side_effect=fail_on_the_receipt),
            self.assertRaises(OSError),
        ):
            self.bootstrap_ingest(root, report, manifest=manifest)

    def test_a_recovered_batch_must_match_the_shape_and_receipt_the_caller_asked_for(
        self,
    ) -> None:
        """Recovery finishes one exact batch, never a differently-shaped one.

        A journal holding a genesis *and* a receipt cannot answer a caller that
        only asked for a genesis, and a journal holding one receipt cannot
        answer a caller carrying a different one — either would report a
        transaction the caller never requested as its own.
        """

        _, root, report, manifest = self.genesis_workspace()
        self.interrupt_bootstrap_batch(root, report, manifest)
        with self.assertRaisesRegex(
            GraphError, "INITIALIZATION_RECOVERY_INPUT_MISMATCH"
        ):
            init_ledger(
                root,
                project_id="project-genesis",
                project_key="example/genesis",
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=manifest["ref_set"],  # type: ignore[arg-type]
            )

        _, other_root, other_report, other_manifest = self.genesis_workspace()
        self.interrupt_bootstrap_batch(other_root, other_report, other_manifest)
        journal = json.loads(
            initialization_transaction_path(other_root).read_text(encoding="utf-8")
        )
        # The same review, re-identified: a valid receipt that is not the one
        # this journal committed to, which is the only difference under test.
        other_receipt = {
            key: value
            for key, value in journal["events"][2].items()
            if key in {"event_type", "project", "scope", "payload"}
        }
        other_receipt["event_id"] = "evt-a-different-receipt"
        with self.assertRaisesRegex(
            GraphError, "INITIALIZATION_RECOVERY_INPUT_MISMATCH"
        ):
            init_ledger_with_receipt(
                other_root,
                project_id="project-genesis",
                project_key="example/genesis",
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=other_manifest["ref_set"],  # type: ignore[arg-type]
                receipt_event=other_receipt,
            )

    def test_recover_init_completes_an_interrupted_three_event_batch(self) -> None:
        """An interruption inside the batch is completed, never half-applied.

        The journal is what makes the receipt part of the same transaction, so
        it must hold all three events; a two-event journal would mean the
        receipt was still being appended separately afterwards.
        """

        _, root, report, manifest = self.genesis_workspace()
        real_write = model._write_event_file
        calls = 0

        def fail_on_the_receipt(directory: Path, event: dict[str, object]) -> Path:
            nonlocal calls
            calls += 1
            if calls == 3:
                raise OSError("injected crash inside the initialization batch")
            return real_write(directory, event)

        with (
            patch("lineage.model._write_event_file", side_effect=fail_on_the_receipt),
            self.assertRaises(OSError),
        ):
            self.bootstrap_ingest(root, report, manifest=manifest)

        journal = json.loads(
            initialization_transaction_path(root).read_text(encoding="utf-8")
        )
        self.assertEqual(
            ["project_registered", "repository_registered", "review_ingested"],
            [event["event_type"] for event in journal["events"]],
        )
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            load_graph(root)

        recovered = recover_initialization(root)
        assert recovered is not None
        self.assertEqual(
            ["project_registered", "repository_registered", "review_ingested"],
            [event["event_type"] for event in recovered],
        )
        self.assertEqual(
            ["project_registered", "repository_registered", "review_ingested"],
            self.event_types(root),
        )
        self.assertEqual(1, len(load_graph(root).heads))
        self.assertFalse(initialization_transaction_path(root).exists())

    # -- IMPL-4: a proposal-rooted graph carries its own bootstrap marker --
    #
    # `ROOT_BOOTSTRAP_SOURCE_KINDS` used to name only the four artifact types
    # that had looked at *some* code (a verification run, an implementation, a
    # delta review, a session note).  `proposal` observed none at all — it is
    # the operator's own intent, finalized and hashed — and because it was
    # absent from the set, a graph rooted on nothing but that intent produced
    # no marker and no warning: the root with the least evidence was the only
    # one that stayed silent.  These fixtures root a graph the way
    # `impl-guide`'s own OPERATOR PROPOSAL flow would, through the real
    # `ingest_proposal` entry point (`items` key included) rather than the
    # generic `ingest_review`, which `tests/test_lineage_v4_partial_bootstrap.py`
    # already exercises for the other four kinds.

    def proposal_document(
        self,
        root: Path,
        text: str = "# Proposal\n\nAdd the missing feature.\n",
        *,
        name: str = "proposal.md",
    ) -> Path:
        # Written before any snapshot of `root` is taken: the ingress rebuilds
        # the manifest against the tree at ingest time, so a document added
        # afterwards would make the source unverifiable (SOURCE_SNAPSHOT_STALE).
        document = root / name
        document.write_text(text, encoding="utf-8")
        return document

    def ingest_proposal_root(
        self,
        root: Path,
        manifest: dict[str, object],
        document: Path,
        *,
        run: str = "run-proposal-root",
        artifact: str = "artifact-proposal-root",
        bootstrap: dict[str, str] | None = None,
        expected_graph_heads: object = "GENESIS",
    ) -> dict[str, object]:
        # "impl-guide-proposal" matches the literal producer string the real
        # OPERATOR PROPOSAL flow passes (`impl-guide/SKILL.md`), not the plain
        # skill name — the two differ, and this is the fingerprint's producer.
        fingerprint = review_case_fingerprint(
            "impl-guide-proposal",
            {
                "type": "capability",
                "severity": "n/a",
                "location": "n/a",
                "problem": f"{artifact}: the operator's feature does not exist yet",
            },
        )
        return ingest_proposal(
            root,
            snapshot_manifest=manifest,
            artifact_file=document,
            project_id="project-proposal-root",
            project_key="example/proposal-root",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            proposal_run_id=run,
            artifact_id=artifact,
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/proposals/{artifact}.md",
            items=[
                {
                    "producer_key": f"{artifact}:item-1",
                    "fingerprint": fingerprint,
                    "title": "The operator's feature does not exist yet",
                }
            ],
            expected_graph_heads=expected_graph_heads,
            bootstrap=bootstrap,
        )

    def test_a_graph_rooted_only_on_a_proposal_stays_silent_without_a_declared_marker(
        self,
    ) -> None:
        """Reproduces review row 6 exactly: `bootstrap` is caller-supplied.

        Nothing forces a skill emitting a proposal to pass one, so this is the
        realistic failure mode, not a contrived one — a caller that never
        thought to ask for the marker gets a graph that looks exactly as
        healthy as a full review's.
        """

        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        document = self.proposal_document(root)
        manifest = self.snapshot(root)
        result = self.ingest_proposal_root(root, manifest, document, bootstrap=None)

        self.assertEqual("complete", result["status"], result)
        self.assertTrue(result["appended"])
        graph = load_graph(root)
        self.assertIsNone(graph.root_bootstrap)
        self.assertEqual(1, len(graph.cases))
        self.assertEqual([], lint(root)["warnings"])

    def test_a_proposal_rooted_graph_can_now_carry_its_own_marker(self) -> None:
        """The fix: `proposal` is admissible wherever `bootstrap.source_kind` is.

        Before `proposal` joined `ROOT_BOOTSTRAP_SOURCE_KINDS`, this exact call
        — a `bootstrap` naming `source_kind: "proposal"` — was refused with
        `UNKNOWN_ROOT_BOOTSTRAP_SOURCE_KIND:proposal`, which is why no caller
        could ever attach one.
        """

        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        document = self.proposal_document(root)
        manifest = self.snapshot(root)
        bootstrap = {
            "source_kind": "proposal",
            "reason": "rooted on an operator proposal; no code was observed",
        }
        result = self.ingest_proposal_root(
            root, manifest, document, bootstrap=bootstrap
        )

        self.assertEqual("complete", result["status"], result)
        self.assertTrue(result["appended"])
        graph = load_graph(root)
        self.assertEqual(bootstrap, graph.root_bootstrap)
        self.assertEqual(1, len(graph.cases))

        integrity = lint(root)
        self.assertEqual("complete", integrity["status"], integrity)
        self.assertIn(
            "ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal", integrity["warnings"]
        )

    def test_the_proposal_warning_text_is_distinguishable_from_every_partial_source_one(
        self,
    ) -> None:
        """`proposal` gets its own value in the one shared warning string.

        The four pre-existing kinds describe a root that saw *some* code and
        less than a full review would; `proposal` saw none.  Both travel
        through the same warning-attachment mechanism (`lint`, and the
        resolver's `_attach_root_bootstrap_warning`), so what makes the two
        readable apart is the `source_kind` value itself: never the same
        string as any of the other four.
        """

        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        document = self.proposal_document(root)
        manifest = self.snapshot(root)
        bootstrap = {"source_kind": "proposal", "reason": "no code was observed"}
        result = self.ingest_proposal_root(
            root, manifest, document, bootstrap=bootstrap
        )
        self.assertEqual("complete", result["status"], result)

        proposal_warning = next(
            warning
            for warning in lint(root)["warnings"]
            if warning.startswith("ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:")
        )
        self.assertEqual(
            "ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal", proposal_warning
        )
        for other_kind in sorted(ROOT_BOOTSTRAP_SOURCE_KINDS - {"proposal"}):
            with self.subTest(other_kind=other_kind):
                self.assertNotEqual(
                    "ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:" + other_kind,
                    proposal_warning,
                )

    def test_a_proposal_joining_an_existing_graph_carries_no_marker(self) -> None:
        """The marker is about the root, never about a later arrival.

        A second proposal admitted onto a graph that already exists leaves
        `root_bootstrap` exactly as the root left it — here, unset, because
        the root below was rooted without declaring one.  Attempting to
        attach one this late is refused outright by the pre-existing
        GENESIS-only guard (`BOOTSTRAP_FLAG_REQUIRES_GENESIS`), exercised here
        through the real `ingest_proposal` entry point rather than the
        generic review one.

        All three documents are written before the one snapshot below: the
        ingress re-verifies the manifest against the live tree at every ingest,
        so writing a document *between* ingests would make the next one stale
        against a manifest that already predates it.
        """

        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        first_document = self.proposal_document(root)
        second_document = self.proposal_document(
            root, "# Proposal 2\n\nAdd a second feature.\n", name="proposal-2.md"
        )
        third_document = self.proposal_document(
            root, "# Proposal 3\n\nAdd a third feature.\n", name="proposal-3.md"
        )
        manifest = self.snapshot(root)

        first = self.ingest_proposal_root(
            root, manifest, first_document, bootstrap=None
        )
        self.assertEqual("complete", first["status"], first)

        later = self.ingest_proposal_root(
            root,
            manifest,
            second_document,
            run="run-proposal-later",
            artifact="artifact-proposal-later",
            bootstrap=None,
            expected_graph_heads=list(load_graph(root).heads),
        )
        self.assertEqual("complete", later["status"], later)
        self.assertIsNone(load_graph(root).root_bootstrap)

        refused = self.ingest_proposal_root(
            root,
            manifest,
            third_document,
            run="run-proposal-refused",
            artifact="artifact-proposal-refused",
            bootstrap={"source_kind": "proposal", "reason": "retrofitting a marker"},
            expected_graph_heads=list(load_graph(root).heads),
        )
        self.assertEqual("invalid", refused["status"], refused)
        self.assertIn("BOOTSTRAP_FLAG_REQUIRES_GENESIS", refused["reasons"])
        self.assertIsNone(load_graph(root).root_bootstrap)

    def test_the_resolver_surfaces_the_proposal_marker_on_every_flow(self) -> None:
        """`_attach_root_bootstrap_warning` is generic; this fixture proves it.

        `resolve` wraps every flow's response with the same attachment,
        including the two flows — `root-review` and `merge-reviews` — that
        never reach `resolve_graph` at all, because they own their own
        root-aware preflights in `lineage/ingress.py`.  Those are exactly the
        two skills that would *cure* a partial (or, here, an empty) root, so a
        warning that skipped them would hide the recommendation from the only
        audience able to act on it.
        """

        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        document = self.proposal_document(root)
        manifest = self.snapshot(root)
        bootstrap = {"source_kind": "proposal", "reason": "no code was observed"}
        result = self.ingest_proposal_root(
            root, manifest, document, bootstrap=bootstrap
        )
        self.assertEqual("complete", result["status"], result)
        graph = load_graph(root)
        heads = list(graph.heads)
        expected = "ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal"
        case_id = next(iter(graph.cases))

        guide = resolve(
            root,
            {
                "flow": "impl-guide",
                "project_id": "project-proposal-root",
                "project_key": "example/proposal-root",
                "expected_graph_heads": heads,
                "source_artifact_id": "artifact-proposal-root",
                "source_artifact_digest": graph.artifacts["artifact-proposal-root"][
                    "content_digest"
                ],
                "source_run_id": "run-proposal-root",
                "source_ref_set": manifest["ref_set"],
                "case_ids": [case_id],
            },
        )
        self.assertEqual("complete", guide["status"], guide)
        self.assertIn(expected, guide["warnings"])

        review = resolve(
            root,
            {
                "flow": "root-review",
                "project_id": "project-proposal-root",
                "project_key": "example/proposal-root",
                "repo_id": self.repo_id,
                "repo_key": self.repo_key,
                "expected_graph_heads": heads,
                "source_ref_set": manifest["ref_set"],
                "review_run_id": "run-review-after-proposal",
                "artifact_id": "artifact-review-after-proposal",
                "document_ref": f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/review-after-proposal.md",
            },
        )
        self.assertEqual("complete", review["status"], review)
        self.assertIn(expected, review["warnings"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
