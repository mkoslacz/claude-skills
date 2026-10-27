import subprocess
import unittest
from pathlib import Path
from unittest import mock

from tools import outcome_measurement_recovery as recovery
from tools import worker_terminal_record as terminal


FULL_SHA = "a" * 40


class RecoveryReadMemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.previous_read_memo = terminal._READ_MEMO
        self.previous_subject_memo = recovery._SOURCE_SUBJECT_MEMO
        terminal._READ_MEMO = None
        recovery._SOURCE_SUBJECT_MEMO = None

    def tearDown(self) -> None:
        terminal._READ_MEMO = self.previous_read_memo
        recovery._SOURCE_SUBJECT_MEMO = self.previous_subject_memo

    @staticmethod
    def _git_result(
        command: list[str], **kwargs: object
    ) -> subprocess.CompletedProcess[bytes]:
        if "ls-tree" in command:
            output = b"100644 blob " + b"b" * 40 + b"\tfile.txt\0"
        else:
            output = b""
        return subprocess.CompletedProcess(command, 0, output, b"")

    def test_validate_report_scopes_full_sha_git_and_subject_memos(self) -> None:
        root = Path("/tmp/recovery-read-memo")
        spec = {"subject": "one"}
        subject_reader = mock.Mock(return_value={"nested": {"value": "original"}})
        proof = object()

        def validate_body(*args: object, **kwargs: object) -> object:
            self.assertIsInstance(terminal._READ_MEMO, dict)
            self.assertIsInstance(recovery._SOURCE_SUBJECT_MEMO, dict)
            for _ in range(2):
                terminal._commit_tree(root, FULL_SHA, "owner")
                terminal._ancestor(root, FULL_SHA, "c" * 40, "owner")
            first = recovery._source_subject(root, spec, live=False)
            first["nested"]["value"] = "changed"
            second = recovery._source_subject(root, spec, live=False)
            self.assertEqual(second["nested"]["value"], "original")
            return proof

        with (
            mock.patch.object(recovery, "_validate_report", side_effect=validate_body),
            mock.patch.object(recovery, "_source_subject_uncached", subject_reader),
            mock.patch.object(
                terminal.subprocess, "run", side_effect=self._git_result
            ) as git_run,
        ):
            self.assertIs(
                recovery.validate_report(root, "report.md", "report text"), proof
            )
            self.assertEqual(git_run.call_count, 2)
            self.assertEqual(subject_reader.call_count, 1)
            self.assertIsNone(terminal._READ_MEMO)
            self.assertIsNone(recovery._SOURCE_SUBJECT_MEMO)

            for _ in range(2):
                terminal._commit_tree(root, FULL_SHA, "owner")
                terminal._ancestor(root, FULL_SHA, "c" * 40, "owner")
            self.assertEqual(git_run.call_count, 6)

        commands = [call.args[0] for call in git_run.call_args_list]
        self.assertEqual(commands.count(commands[0]), 3)
        self.assertEqual(commands.count(commands[1]), 3)

    def test_validate_report_restores_memos_after_exception(self) -> None:
        root = Path("/tmp/recovery-read-memo")

        def fail(*args: object, **kwargs: object) -> None:
            self.assertIsInstance(terminal._READ_MEMO, dict)
            self.assertIsInstance(recovery._SOURCE_SUBJECT_MEMO, dict)
            raise RuntimeError("validation failed")

        with (
            mock.patch.object(recovery, "_validate_report", side_effect=fail),
            self.assertRaisesRegex(RuntimeError, "validation failed"),
        ):
            recovery.validate_report(root, "report.md", "report text")

        self.assertIsNone(terminal._READ_MEMO)
        self.assertIsNone(recovery._SOURCE_SUBJECT_MEMO)

    def test_live_subject_is_recomputed_and_committed_cache_is_copied(self) -> None:
        root = Path("/tmp/recovery-read-memo")
        spec = {"subject": "one"}
        subject_reader = mock.Mock(
            side_effect=[
                {"nested": {"value": "original"}},
                {"live": 1},
                {"live": 2},
            ]
        )
        recovery._SOURCE_SUBJECT_MEMO = {}

        with mock.patch.object(recovery, "_source_subject_uncached", subject_reader):
            first = recovery._source_subject(root, spec, live=False)
            first["nested"]["value"] = "changed"
            second = recovery._source_subject(root, spec, live=False)
            self.assertEqual(second["nested"]["value"], "original")
            self.assertEqual(
                recovery._source_subject(root, spec, live=True), {"live": 1}
            )
            self.assertEqual(
                recovery._source_subject(root, spec, live=True), {"live": 2}
            )

        self.assertEqual(subject_reader.call_count, 3)

    def test_committed_subject_is_not_memoized_outside_validation(self) -> None:
        subject_reader = mock.Mock(return_value={"subject": "one"})
        with mock.patch.object(recovery, "_source_subject_uncached", subject_reader):
            recovery._source_subject(Path("/tmp/recovery-read-memo"), {}, live=False)
            recovery._source_subject(Path("/tmp/recovery-read-memo"), {}, live=False)

        self.assertEqual(subject_reader.call_count, 2)
        self.assertIsNone(recovery._SOURCE_SUBJECT_MEMO)

    def test_short_ancestor_revision_is_not_memoized(self) -> None:
        terminal._READ_MEMO = {}
        root = Path("/tmp/recovery-read-memo")
        with mock.patch.object(
            terminal.subprocess, "run", side_effect=self._git_result
        ) as git_run:
            terminal._ancestor(root, "HEAD", FULL_SHA, "owner")
            terminal._ancestor(root, "HEAD", FULL_SHA, "owner")

        self.assertEqual(git_run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
