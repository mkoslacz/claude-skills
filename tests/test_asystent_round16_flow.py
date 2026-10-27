"""Pinned real history is read-only; these checks authorize no continuation."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_asystent_round14_flow import (
    GUIDE,
    PREFIX,
    SOURCE_ROOT,
    TOOLKIT,
    LIVE_LEDGER,
    synthetic_writer_call,
)
from tools import round_evidence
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

    def test_report2234_supplement2255_dispatches_only108_from_full_attempt_context(
        self,
    ) -> None:
        """All admission output is synthetic and remains in this disposable clone."""

        def command(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(args, capture_output=True, text=True, check=False)

        def git(root: Path, *args: str) -> str:
            result = command(
                "git", "-c", f"core.hooksPath={os.devnull}", "-C", str(root), *args
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

        source_head = git(SOURCE_ROOT, "rev-parse", "HEAD")
        source_status = git(
            SOURCE_ROOT, "status", "--porcelain=v1", "--untracked-files=all"
        )
        historical_pin = git(SOURCE_ROOT, "rev-parse", "b6d69e1^{commit}")
        self.assertEqual(historical_pin, "b6d69e1975dce183e8069c6bbd357d2c5bf409d0")
        report = GUIDE.replace(".md", "-verify-report-20260922-2234.md")
        supplement = PREFIX + "i1-alpha-recovery-measurement-repair-20260922-2255.md"
        ledger = "docs/cycle-state/review-cycle-delivery-20260920-1531-ledger-20260920-1531.md"
        with tempfile.TemporaryDirectory(
            prefix="plumbrule-round16-split-fixture-"
        ) as directory:
            temporary = Path(directory).resolve()
            root = temporary / "fixture"
            cloned = command(
                "git",
                "-c",
                f"core.hooksPath={os.devnull}",
                "clone",
                "--shared",
                "--quiet",
                str(SOURCE_ROOT),
                str(root),
            )
            self.assertEqual(cloned.returncode, 0, cloned.stderr)
            git(root, "checkout", "--quiet", "--detach", historical_pin)
            # The synthetic writer's reservation is a commit in this clone.
            git(root, "config", "user.name", "synthetic fixture")
            git(root, "config", "user.email", "fixture@example.invalid")
            evidence = (str(sys.executable), str(TOOLKIT / "tools/round_evidence.py"))
            preflight = command(
                *evidence,
                "repair-preflight",
                "--root",
                str(root),
                "--guide",
                GUIDE,
                "--verification",
                report,
                "--ledger",
                str(root / ledger),
                "--supplement",
                supplement,
                "--cards",
                "IMPL-108,IMPL-110,IMPL-111",
            )
            self.assertEqual(preflight.returncode, 0, preflight.stderr)
            admitted = json.loads(preflight.stdout)
            self.assertTrue(admitted["launch_admitted"])
            self.assertEqual(
                admitted["attempted_cards"],
                [f"{canonical_ref(GUIDE)}#IMPL-{number}" for number in (108, 110, 111)],
            )
            self.assertEqual(
                (admitted["state"]["spent_rounds"], admitted["state"]["round_bound"]),
                (15, 16),
            )
            context = temporary / "SYNTHETIC-attempt-context.json"
            context.write_text(preflight.stdout)
            calls = temporary / "SYNTHETIC-calls.json"
            calls.write_text(
                json.dumps(
                    [
                        synthetic_writer_call(
                            root,
                            round_evidence.repair_guide_text(
                                root, root / GUIDE, supplement, report
                            ),
                            report,
                            temporary,
                            supplement,
                        )
                    ]
                )
            )
            output = temporary / "SYNTHETIC-declaration.json"
            arguments = (
                *evidence,
                "declare",
                "--guide",
                str(root / GUIDE),
                "--wave",
                "1",
                "--calls",
                str(calls),
                "--output",
                str(output),
                "--verification",
                report,
                "--measurement-repairs",
                supplement,
                "--attempt-context",
                str(context),
            )
            # Exercise the missing-subset control against the same reservation the
            # successful launch below reads.
            refused = command(*arguments)
            self.assertNotEqual(refused.returncode, 0)
            self.assertEqual(
                refused.stderr.strip(),
                "round evidence blocked: repair dispatch requires explicit nonempty --cards",
            )
            self.assertFalse(output.exists())
            declared = command(*arguments, "--cards", "IMPL-108")
            self.assertEqual(declared.returncode, 0, declared.stderr)
            result = json.loads(output.read_text())
            self.assertEqual([row["agent"] for row in result["agents"]], ["Agent 1"])
            # The writer starts at the reservation commit made on the pin.
            self.assertEqual(git(root, "rev-parse", "HEAD~1"), historical_pin)
            self.assertEqual(
                git(root, "diff", "--name-only", historical_pin, "HEAD"), LIVE_LEDGER
            )
            self.assertEqual(git(root, "status", "--porcelain=v1"), "")
        self.assertEqual(git(SOURCE_ROOT, "rev-parse", "HEAD"), source_head)
        self.assertEqual(
            git(SOURCE_ROOT, "status", "--porcelain=v1", "--untracked-files=all"),
            source_status,
        )
