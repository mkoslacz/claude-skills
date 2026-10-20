from __future__ import annotations

from contextlib import contextmanager, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from references import finding_guard
from tests.outcome_recovery_fixture import RecoveryFixture
from tools import outcome_measurement_recovery as recovery


@contextmanager
def moved(path: Path):
    saved = path.with_name(path.name + ".moved")
    path.rename(saved)
    try:
        yield
    finally:
        saved.rename(path)


class RecoveryCommittedEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        base = Path(cls.directory.name).resolve()
        root = base / "consumer"
        root.mkdir()
        with redirect_stdout(io.StringIO()):
            cls.fixture = RecoveryFixture(root, base / "native")
            cls.result = cls.fixture.publish_recovery()
        cls.text = (root / cls.fixture.recovered_report).read_text()
        proof = json.loads(
            cls.text.split(recovery.HEADING + "\n", 1)[1]
            .split("```json\n", 1)[1]
            .split("\n```", 1)[0]
        )
        metadata = json.loads(Path(proof["context"]).read_text())
        wrapper = json.loads(Path(metadata["record"]).read_text())
        cls.fresh_native = Path(wrapper["path"])

    def test_validate_report_uses_captured_evidence_for_pruned_rollouts(self) -> None:
        fixture = self.fixture
        for label, rollout in (
            ("intact", None),
            ("original-pruned", Path(fixture.original_native)),
            ("consent-pruned", Path(fixture.authorization["native"])),
            ("fresh-pruned", self.fresh_native),
        ):
            with self.subTest(rollout=label):
                if rollout is None:
                    proof = recovery.validate_report(
                        fixture.root, fixture.recovered_report, self.text
                    )
                else:
                    self.assertFalse(Path(str(rollout) + ".zst").exists())
                    with moved(rollout):
                        proof = recovery.validate_report(
                            fixture.root, fixture.recovered_report, self.text
                        )
                self.assertEqual(
                    proof.publication_commit, self.result["publication_commit"]
                )
                self.assertEqual(proof.achieved_refs, {fixture.effect})

    def test_finding_guard_admits_all_three_published_rollout_variants(self) -> None:
        fixture = self.fixture
        for label, rollout in (
            ("intact", None),
            ("original-pruned", Path(fixture.original_native)),
            ("consent-pruned", Path(fixture.authorization["native"])),
            ("fresh-pruned", self.fresh_native),
        ):
            with self.subTest(rollout=label):
                if rollout is None:
                    analysis = finding_guard.analyze(fixture.root)
                else:
                    with moved(rollout):
                        analysis = finding_guard.analyze(fixture.root)
                self.assertEqual(analysis.errors, [])
                self.assertIn(fixture.effect, analysis.accepted_recovery_closures)

    def test_unpublished_draft_still_refuses_a_missing_original_rollout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            root = base / "consumer"
            root.mkdir()
            with redirect_stdout(io.StringIO()):
                fixture = RecoveryFixture(root, base / "native")
                _, draft = fixture.report_draft()
            fixture.write(fixture.recovered_report, draft.read_text())
            with moved(Path(fixture.original_native)):
                errors = finding_guard.analyze(root).errors
        self.assertTrue(
            any(
                "not-read recovery:" in error
                and "DELEGATED_CHILDREN_UNREADABLE" in error
                for error in errors
            ),
            errors,
        )

    def test_present_consent_rollout_mismatch_still_refuses(self) -> None:
        path = Path(self.fixture.authorization["native"])
        original = path.read_bytes()
        rows = [json.loads(line) for line in original.splitlines()]
        rows[-1]["payload"]["content"][0]["text"] += "changed"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        try:
            with self.assertRaisesRegex(
                ValueError, "original failure or operator input changed"
            ):
                recovery.validate_report(
                    self.fixture.root, self.fixture.recovered_report, self.text
                )
        finally:
            path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
