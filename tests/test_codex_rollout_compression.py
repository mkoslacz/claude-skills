from __future__ import annotations

import importlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import codex_native, outcome_measurement_recovery, protected_runtime_record

try:
    ZSTD = importlib.import_module("compression.zstd")
except ImportError:
    ZSTD = None


class CodexRolloutCompressionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.path = Path(self.temporary.name) / "rollout.jsonl"
        self.rows = [
            {"type": "session_meta", "payload": {"id": "fixture"}},
            {"type": "response_item", "payload": {"role": "assistant"}},
        ]
        self.content = "".join(json.dumps(row) + "\n" for row in self.rows)

    def compressed_sibling(self, content: bytes | None = None) -> Path:
        assert ZSTD is not None
        sibling = self.path.with_name(self.path.name + ".zst")
        sibling.write_bytes(ZSTD.compress(content or self.content.encode()))
        return sibling

    @unittest.skipUnless(ZSTD is not None, "compression.zstd is unavailable")
    def test_reader_and_native_readers_use_zst_only_rollout(self) -> None:
        sibling = self.compressed_sibling()
        self.assertFalse(self.path.exists())
        self.assertEqual(
            codex_native.read_rollout_bytes(self.path), self.content.encode()
        )
        self.assertEqual(codex_native.rows(self.path), self.rows)
        self.assertEqual(protected_runtime_record._records(self.path), self.rows)
        self.assertEqual(outcome_measurement_recovery._read(self.path), self.content)
        self.assertTrue(sibling.is_file())

    def test_plain_file_wins_without_opening_sibling(self) -> None:
        plain = self.content.encode()
        self.path.write_bytes(plain)
        sibling = self.compressed_sibling(b"corrupt")
        read_bytes = Path.read_bytes

        def reject_sibling(candidate: Path) -> bytes:
            if candidate == sibling:
                raise AssertionError("compressed sibling was opened")
            return read_bytes(candidate)

        with (
            patch.object(codex_native.importlib, "import_module") as import_module,
            patch.object(Path, "read_bytes", autospec=True, side_effect=reject_sibling),
        ):
            self.assertEqual(codex_native.read_rollout_bytes(self.path), plain)
        import_module.assert_not_called()

    def test_missing_plain_and_sibling_preserve_reader_messages(self) -> None:
        with self.assertRaises(ValueError) as codex_error:
            codex_native.rows(self.path)
        self.assertEqual(
            str(codex_error.exception),
            f"CODEX_NATIVE_EVIDENCE: cannot read runtime record {self.path}",
        )
        with self.assertRaises(
            protected_runtime_record.ProtectedAdmissionError
        ) as protected_error:
            protected_runtime_record._records(self.path)
        self.assertEqual(
            str(protected_error.exception), f"cannot read native evidence: {self.path}"
        )
        with self.assertRaises(FileNotFoundError):
            outcome_measurement_recovery._read(self.path)

    def test_corrupt_sibling_has_a_distinct_refusal(self) -> None:
        sibling = self.path.with_name(self.path.name + ".zst")
        sibling.write_bytes(b"not zstandard")
        with self.assertRaisesRegex(
            ValueError, "corrupt.*compressed rollout sibling"
        ) as error:
            codex_native.rows(self.path)
        self.assertIn(str(sibling), str(error.exception))

    def test_bound_root_and_child_errors_keep_compression_reason(self) -> None:
        root_path = Path(self.temporary.name) / "root.jsonl"
        child_path = Path(self.temporary.name) / "child.jsonl"
        root_path.with_name(root_path.name + ".zst").write_bytes(b"corrupt")
        root_manifest = {
            "threadId": "root",
            "path": str(root_path),
            "children": [],
        }
        with self.assertRaisesRegex(
            protected_runtime_record.ProtectedAdmissionError,
            "root rollout file is unreadable: cannot read native evidence: corrupt",
        ):
            protected_runtime_record._codex_bound_rollouts([root_manifest])

        root_path.write_text(
            json.dumps({"type": "session_meta", "payload": {"id": "root"}}) + "\n"
        )
        child_sibling = child_path.with_name(child_path.name + ".zst")
        child_sibling.write_bytes(b"corrupt")
        child_manifest = {
            "threadId": "root",
            "path": str(root_path),
            "children": [
                {
                    "threadId": "child",
                    "parentThreadId": "root",
                    "sourceKind": "subAgent",
                    "path": str(child_path),
                }
            ],
        }
        with self.assertRaisesRegex(
            protected_runtime_record.ProtectedAdmissionError,
            "child child rollout file is unreadable: cannot read native evidence: corrupt",
        ):
            protected_runtime_record._codex_bound_rollouts([child_manifest])

    def test_non_jsonl_path_does_not_use_zst_sibling(self) -> None:
        path = self.path.with_suffix(".json")
        path.with_name(path.name + ".zst").write_bytes(b"compressed")
        with self.assertRaises(ValueError) as error:
            codex_native.rows(path)
        self.assertEqual(
            str(error.exception),
            f"CODEX_NATIVE_EVIDENCE: cannot read runtime record {path}",
        )

    def test_missing_compression_module_is_named_for_all_reader_routes(self) -> None:
        sibling = self.path.with_name(self.path.name + ".zst")
        sibling.write_bytes(b"module import is checked before decompression")

        def unavailable(name: str):
            self.assertEqual(name, "compression.zstd")
            raise ModuleNotFoundError(f"No module named {name}", name=name)

        with patch.object(
            codex_native.importlib, "import_module", side_effect=unavailable
        ):
            with self.assertRaisesRegex(ValueError, "compression.zstd") as codex_error:
                codex_native.rows(self.path)
            self.assertIn(str(sibling), str(codex_error.exception))
            with self.assertRaisesRegex(
                protected_runtime_record.ProtectedAdmissionError, "compression.zstd"
            ) as protected_error:
                protected_runtime_record._records(self.path)
            self.assertIn(str(sibling), str(protected_error.exception))
            with self.assertRaisesRegex(
                ValueError, "compression.zstd"
            ) as recovery_error:
                outcome_measurement_recovery._read(self.path)
            self.assertIn(str(sibling), str(recovery_error.exception))

    def test_recovery_reader_refuses_symlink_sibling(self) -> None:
        target = Path(self.temporary.name) / "target.zst"
        target.write_bytes(b"compressed")
        sibling = self.path.with_name(self.path.name + ".zst")
        try:
            sibling.symlink_to(target)
        except OSError as error:
            self.skipTest(f"symlinks unavailable: {error}")
        with self.assertRaises(OSError):
            outcome_measurement_recovery._read(self.path)


if __name__ == "__main__":
    unittest.main()
