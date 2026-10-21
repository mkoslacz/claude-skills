from __future__ import annotations

from contextlib import ExitStack, contextmanager, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from references import finding_guard
from tests.outcome_recovery_fixture import TOOLKIT, RecoveryFixture
from tests.test_round_close import git
from tools import outcome_measurement_recovery as recovery


@contextmanager
def moved(path: Path):
    saved = path.with_name(path.name + ".moved")
    path.rename(saved)
    try:
        yield
    finally:
        saved.rename(path)


def strings(value: object):
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, str):
        yield value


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
        cls.proof = proof = json.loads(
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

    def test_a_present_changed_consent_rollout_refuses_an_unpublished_draft(
        self,
    ) -> None:
        fixture = self.fixture
        published = self.result["publication_commit"]
        path = Path(fixture.authorization["native"])
        original = path.read_bytes()
        rows = [json.loads(line) for line in original.splitlines()]
        rows[-1]["payload"]["content"][0]["text"] += "changed"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        try:
            # Unpublish: HEAD returns to the measured base with the report staged.
            git(fixture.root, "reset", "--soft", published + "~1")
            with self.assertRaisesRegex(
                ValueError, "original failure or operator input changed"
            ):
                recovery.validate_report(
                    fixture.root, fixture.recovered_report, self.text
                )
            git(fixture.root, "reset", "--soft", published)
            proof = recovery.validate_report(
                fixture.root, fixture.recovered_report, self.text
            )
            self.assertEqual(proof.achieved_refs, {fixture.effect})
        finally:
            git(fixture.root, "reset", "--soft", published)
            path.write_bytes(original)

    def test_a_published_recovery_validates_with_every_host_path_removed(
        self,
    ) -> None:
        fixture = self.fixture
        repair = Path(fixture.repair["root"])
        evidence = {
            Path(self.proof["subject"]["failed_capture"]["evidence_directory"]),
            Path(
                self.proof["request"]["envelope"]["protected_execution"][
                    "evidence_directory"
                ]
            ),
        }
        named = {Path(value) for value in strings(self.proof) if value[:1] == "/"}
        host = sorted(
            path
            for path in named
            if not any(path.is_relative_to(kept) for kept in (fixture.root, TOOLKIT))
            and not path.is_relative_to(repair)
        )
        self.assertTrue(host)
        # The pinned repair commit stays: its Git objects are not host evidence.
        aside = [child for child in fixture.records.iterdir() if child != repair]
        with ExitStack() as stack:
            for path in sorted([*evidence, *aside]):
                stack.enter_context(moved(path))
            self.assertEqual([path for path in host if path.exists()], [])
            proof = recovery.validate_report(
                fixture.root, fixture.recovered_report, self.text
            )
            analysis = finding_guard.analyze(fixture.root)
        self.assertEqual(proof.publication_commit, self.result["publication_commit"])
        self.assertEqual(proof.achieved_refs, {fixture.effect})
        self.assertEqual(analysis.errors, [])
        self.assertIn(fixture.effect, analysis.accepted_recovery_closures)

    def test_a_published_recovery_rewritten_after_its_first_write_refuses(
        self,
    ) -> None:
        fixture = self.fixture
        published = self.result["publication_commit"]
        rewritten = self.text + "\nRewritten after its first write.\n"
        try:
            fixture.write(fixture.recovered_report, rewritten)
            fixture.commit("rewrite the published recovery")
            with self.assertRaisesRegex(ValueError, "published recovery was modified"):
                recovery.validate_report(
                    fixture.root, fixture.recovered_report, rewritten
                )
        finally:
            git(fixture.root, "reset", "--hard", "--quiet", published)


if __name__ == "__main__":
    unittest.main()
