"""Pinned real history is read-only; these checks authorize no continuation."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_asystent_round14_flow import GUIDE, PREFIX, SOURCE_ROOT, TOOLKIT
from tools.round_close import canonical_ref

PIN = "6f943be94df6711b6bba8b84fe51457916c790e7"
REPORT = GUIDE.replace(".md", "-verify-report-20260923-0216.md")
LEDGER = PREFIX + "review-cycle-delivery-20260920-1531-ledger-20260923-0238.md"


@unittest.skipUnless(
    (SOURCE_ROOT / ".git").exists(), "Asystent evidence repository unavailable"
)
class AsystentRound16FlowTests(unittest.TestCase):
    def test_public_resume_and_preflight_keep_bound_and_canonical_open_set(
        self,
    ) -> None:
        def command(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(args, capture_output=True, text=True, check=False)

        before = command(
            "git", "-C", str(SOURCE_ROOT), "status", "--porcelain=v1"
        ).stdout
        with tempfile.TemporaryDirectory(
            prefix="plumbrule-round16-readonly-"
        ) as directory:
            root = Path(directory) / "fixture"
            cloned = command(
                "git", "clone", "--shared", "--quiet", str(SOURCE_ROOT), str(root)
            )
            self.assertEqual(cloned.returncode, 0, cloned.stderr)
            checked = command(
                "git",
                "-C",
                str(root),
                "-c",
                f"core.hooksPath={os.devnull}",
                "checkout",
                "--quiet",
                "--detach",
                PIN,
            )
            self.assertEqual(checked.returncode, 0, checked.stderr)
            resumed = command(
                sys.executable,
                str(TOOLKIT / "tools/round_close.py"),
                "resume",
                "--root",
                str(root),
                "--guide",
                GUIDE,
                "--verification",
                REPORT,
                "--ledger",
                str(root / LEDGER),
            )
            self.assertEqual(resumed.returncode, 0, resumed.stderr)
            state = json.loads(resumed.stdout)
            self.assertEqual(
                (state["spent_rounds"], state["round_bound"], state["next_attempt"]),
                (16, 16, None),
            )
            self.assertFalse(state["launch_admitted"])
            self.assertEqual(state["open_counts"], {"OP": 13, "IV": 21, "EFF": 0})
            self.assertEqual(
                state["open_set_digest"],
                "a9d5c6294830060c4486c36ca698977b5d1e0ae7dd08ea0a420988e516562362",
            )
            self.assertEqual(state["dirty"], [f"{canonical_ref(GUIDE)}#IMPL-108"])
            self.assertEqual(len(state["verified"]), 5)
            refused = command(
                sys.executable,
                str(TOOLKIT / "tools/round_evidence.py"),
                "repair-preflight",
                "--root",
                str(root),
                "--guide",
                GUIDE,
                "--verification",
                REPORT,
                "--ledger",
                str(root / LEDGER),
                "--cards",
                "IMPL-108",
            )
            self.assertEqual(refused.returncode, 1, refused.stderr)
            self.assertEqual(json.loads(refused.stdout)["reason"], "BOUND")
            self.assertEqual(
                command("git", "-C", str(root), "status", "--porcelain=v1").stdout, ""
            )
        self.assertEqual(
            command("git", "-C", str(SOURCE_ROOT), "status", "--porcelain=v1").stdout,
            before,
        )
