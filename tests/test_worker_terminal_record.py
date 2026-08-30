from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.worker_terminal_record import (
    SCHEMA,
    WorkerReceiptError,
    canonical_json,
    collect_receipts,
    parse_changed_paths,
)


HEAD = "a" * 40


def manifest() -> dict[str, object]:
    return {
        "workers": [
            {
                "owner": "worker:alpha",
                "cards": ["docs/impl-guides/guide.md#IMPL-03"],
                "owned_paths": ["owned.py", "removed.py"],
            },
            {
                "owner": "worker:beta",
                "cards": [],
                "owned_paths": ["other.py"],
            },
        ]
    }


def records(
    *, alpha_paths: list[str], beta_paths: list[str], alpha_status: str = "normal"
) -> list[dict[str, object]]:
    return [
        {
            "owner": "worker:alpha",
            "terminal_state": "complete" if alpha_status == "normal" else "blocked",
            "collector_status": alpha_status,
            "actual_changed_paths": alpha_paths,
            "final_head": HEAD,
            "workspace_closeout": "clean",
        },
        {
            "owner": "worker:beta",
            "terminal_state": "complete",
            "collector_status": "no-op",
            "actual_changed_paths": beta_paths,
            "final_head": HEAD,
            "workspace_closeout": "clean",
        },
    ]


class ChangedPathInventoryTests(unittest.TestCase):
    def test_nul_safe_inventory_retains_status_deleted_untracked_and_rename_ends(
        self,
    ) -> None:
        inventory = b" M owned.py\0D  removed.py\0?? untracked.py\0R  old.py\0new.py\0"
        self.assertEqual(
            parse_changed_paths(inventory),
            {"owned.py", "removed.py", "untracked.py", "old.py", "new.py"},
        )

    def test_name_status_inventory_is_also_nul_safe(self) -> None:
        self.assertEqual(
            parse_changed_paths(b"M\0owned.py\0R100\0old.py\0new.py\0"),
            {"owned.py", "old.py", "new.py"},
        )

    def test_malformed_rename_inventory_blocks(self) -> None:
        with self.assertRaisesRegex(WorkerReceiptError, "missing its destination"):
            parse_changed_paths(b"R  old.py\0")


class WorkerReceiptTests(unittest.TestCase):
    def test_normal_and_explicit_no_op_receipts_are_canonical(self) -> None:
        result = collect_receipts(
            manifest(),
            HEAD,
            "isolated",
            records(alpha_paths=["owned.py"], beta_paths=[]),
            b" M owned.py\0",
        )
        self.assertEqual([item["schema"] for item in result], [SCHEMA, SCHEMA])
        self.assertEqual(result[0]["actual_changed_paths"], ["owned.py"])
        self.assertEqual(result[1]["collector_status"], "no-op")
        self.assertEqual(canonical_json(list(result)), canonical_json(list(result)))

    def test_bounded_shutdown_is_terminal_evidence(self) -> None:
        result = collect_receipts(
            manifest(),
            HEAD,
            "isolated",
            records(
                alpha_paths=["owned.py"], beta_paths=[], alpha_status="bounded-shutdown"
            ),
            ["owned.py"],
        )
        self.assertEqual(result[0]["terminal_state"], "blocked")
        self.assertEqual(result[0]["collector_status"], "bounded-shutdown")

    def test_missing_receipt_is_not_reinterpreted_as_no_op(self) -> None:
        incomplete = records(alpha_paths=["owned.py"], beta_paths=[])[:1]
        with self.assertRaisesRegex(
            WorkerReceiptError, "missing terminal worker receipt"
        ):
            collect_receipts(manifest(), HEAD, "isolated", incomplete, ["owned.py"])

    def test_still_live_duplicate_and_head_mismatch_block(self) -> None:
        bad = records(alpha_paths=["owned.py"], beta_paths=[])
        bad[0]["terminal_state"] = "running"
        bad.append(dict(bad[1]))
        bad[-1]["owner"] = "worker:alpha"
        bad[1]["final_head"] = "b" * 40
        with self.assertRaisesRegex(
            WorkerReceiptError, "duplicate terminal worker receipt"
        ) as caught:
            collect_receipts(manifest(), HEAD, "isolated", bad, ["owned.py"])
        self.assertIn("still-live", str(caught.exception))
        self.assertIn("final HEAD differs", str(caught.exception))

    def test_unowned_untracked_deletion_and_rename_endpoint_block(self) -> None:
        bad = records(alpha_paths=["owned.py", "new.py"], beta_paths=[])
        with self.assertRaisesRegex(
            WorkerReceiptError, "outside its ownership boundary"
        ):
            collect_receipts(
                manifest(),
                HEAD,
                "isolated",
                bad,
                b" M owned.py\0?? untracked.py\0R  removed.py\0new.py\0",
            )

    def test_cross_owner_edit_and_global_union_are_both_checked(self) -> None:
        bad = records(alpha_paths=["other.py"], beta_paths=[])
        with self.assertRaisesRegex(
            WorkerReceiptError, "outside its ownership boundary"
        ) as caught:
            collect_receipts(
                manifest(), HEAD, "isolated", bad, ["other.py", "unseen.py"]
            )
        self.assertIn("outside ownership union", str(caught.exception))
        self.assertIn("global changed-path set differs", str(caught.exception))

    def test_parallel_shared_directory_refuses_without_attribution(self) -> None:
        with self.assertRaisesRegex(
            WorkerReceiptError, "parallel shared-directory execution refused"
        ):
            collect_receipts(
                manifest(),
                HEAD,
                "shared",
                records(alpha_paths=["owned.py"], beta_paths=[]),
                ["owned.py"],
            )

    def test_serial_shared_directory_can_attribute_each_owner(self) -> None:
        result = collect_receipts(
            manifest(),
            HEAD,
            "shared",
            records(alpha_paths=["owned.py"], beta_paths=[]),
            ["owned.py"],
            shared_serial=True,
        )
        self.assertEqual(len(result), 2)

    def test_no_op_with_a_path_and_malformed_record_block(self) -> None:
        bad = records(alpha_paths=["owned.py"], beta_paths=["other.py"])
        with self.assertRaisesRegex(WorkerReceiptError, "no-op receipt"):
            collect_receipts(
                manifest(), HEAD, "isolated", bad, ["owned.py", "other.py"]
            )


class WorkerReceiptCliTests(unittest.TestCase):
    def test_shipped_cli_emits_canonical_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "manifest.json").write_text(
                json.dumps(manifest()), encoding="utf-8"
            )
            (root / "records.json").write_text(
                json.dumps(records(alpha_paths=["owned.py"], beta_paths=[])),
                encoding="utf-8",
            )
            (root / "inventory").write_bytes(b" M owned.py\0")
            result = subprocess.run(
                [
                    sys.executable,
                    "tools/worker_terminal_record.py",
                    "--manifest",
                    str(root / "manifest.json"),
                    "--terminal-records",
                    str(root / "records.json"),
                    "--changed-inventory",
                    str(root / "inventory"),
                    "--expected-base",
                    HEAD,
                    "--workspace-mode",
                    "isolated",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)[0]["schema"], SCHEMA)


if __name__ == "__main__":
    unittest.main()
