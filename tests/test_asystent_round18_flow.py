"""Pinned real history of the round 17 → 18 target-IV replan, read-only.

The public resume, the replan's public admission and the terminal owner run on
disposable clones. The owner transport is the fake native fixture: this proves
the toolkit path over the exact committed bytes, never a product verdict, a new
attempt or any change to the evidence repository.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.test_asystent_round14_flow import PREFIX, SOURCE_ROOT, TOOLKIT
from tests.test_launch_preconditions import launch_fixture
from tests import test_terminal_owner as terminal_tests
from tools import round_close, terminal_owner
from tools.round_close import canonical_ref
from tools.worker_terminal_record import collect_receipts

BOUND_PIN = "ebc7e4e1da49c1f3ae3cbad64412953a40340d55"
ADMISSION_PIN = "f44e100f8169a8f78cd3e2c4e594d32abd171e19"
RECOVERY = PREFIX + "i1-alpha-recovery-impl-guide-20260920-1531.md"
ROUND17 = RECOVERY.replace(".md", "-verify-report-20260924-1115.md")
REPLAN = PREFIX + "i1-alpha-recovery-iv-impl-guide-20260924-1144.md"
ROUND18 = PREFIX + "i1-alpha-recovery-iv-verify-report-20260924-1543.md"
LEDGER = "docs/cycle-state/review-cycle-delivery-20260920-1531-ledger-20260924-0829.md"
REPLAN_CARDS = ",".join(f"IMPL-{number}" for number in range(114, 122))


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, check=False)


@unittest.skipUnless(
    (SOURCE_ROOT / ".git").exists(), "Asystent evidence repository unavailable"
)
class AsystentRound18ReplanTests(unittest.TestCase):
    def clone(self, pin: str) -> Path:
        before = run("git", "-C", str(SOURCE_ROOT), "status", "--porcelain=v1")
        head = run("git", "-C", str(SOURCE_ROOT), "rev-parse", "HEAD").stdout
        scratch = tempfile.TemporaryDirectory(prefix="plumbrule-round18-readonly-")
        self.addCleanup(scratch.cleanup)

        def unchanged() -> None:
            self.assertEqual(
                before.stdout,
                run("git", "-C", str(SOURCE_ROOT), "status", "--porcelain=v1").stdout,
            )
            self.assertEqual(
                head, run("git", "-C", str(SOURCE_ROOT), "rev-parse", "HEAD").stdout
            )

        self.addCleanup(unchanged)
        root = Path(scratch.name) / "fixture"
        cloned = run("git", "clone", "--shared", "--quiet", str(SOURCE_ROOT), str(root))
        self.assertEqual(cloned.returncode, 0, cloned.stderr)
        checked = run(
            "git",
            "-C",
            str(root),
            "-c",
            f"core.hooksPath={os.devnull}",
            "checkout",
            "--quiet",
            "--detach",
            pin,
        )
        self.assertEqual(checked.returncode, 0, checked.stderr)
        return root

    def public_resume(self, root: Path, guide: str, verification: str) -> dict:
        resumed = run(
            sys.executable,
            str(TOOLKIT / "tools/round_close.py"),
            "resume",
            "--root",
            str(root),
            "--guide",
            guide,
            "--verification",
            verification,
            "--ledger",
            str(root / LEDGER),
        )
        self.assertEqual(resumed.returncode, 0, resumed.stderr)
        return dict(json.loads(resumed.stdout))

    def test_public_resume_crosses_the_replan_and_stays_bound_at_eighteen(self):
        root = self.clone(BOUND_PIN)
        state = self.public_resume(root, REPLAN, ROUND18)
        self.assertEqual(
            (18, 18, None, "exhausted", False),
            (
                state["spent_rounds"],
                state["round_bound"],
                state["next_attempt"],
                state["budget_state"],
                state["launch_admitted"],
            ),
        )
        self.assertTrue(state["next_action"].startswith("BOUND"))
        self.assertEqual([f"{canonical_ref(REPLAN)}#IMPL-116"], state["dirty"])
        self.assertEqual(7, len(state["verified"]))
        self.assertEqual({"OP": 0, "IV": 1, "EFF": 0}, state["open_counts"])
        self.assertEqual(
            "de932a2fc5611e6164866ed6a8a0440bc9f329a9e4a5f28ba9c3288d78db159c",
            state["open_set_digest"],
        )
        self.assertEqual(9, state["ledger_iteration"])
        self.assertEqual(
            [
                (RECOVERY, None, ROUND17, list(range(12, 18))),
                (REPLAN, ROUND17, ROUND18, [18]),
            ],
            [
                (
                    segment["guide"],
                    segment["source_verification"],
                    segment["head"],
                    segment["rounds"],
                )
                for segment in state["guide_chain"]
            ],
        )

    def test_the_replan_s_first_attempt_is_admitted_publicly_without_a_driver(self):
        root = self.clone(ADMISSION_PIN)
        state = self.public_resume(root, REPLAN, ROUND17)
        self.assertEqual(
            ("implement", 17, 18, 18),
            (
                state["phase"],
                state["spent_rounds"],
                state["round_bound"],
                state["next_attempt"],
            ),
        )
        preflight = [
            sys.executable,
            str(TOOLKIT / "tools/round_evidence.py"),
            "repair-preflight",
            "--root",
            str(root),
            "--guide",
            REPLAN,
            "--verification",
            ROUND17,
            "--ledger",
            str(root / LEDGER),
            "--cards",
        ]
        admitted = run(*preflight, REPLAN_CARDS)
        self.assertEqual(admitted.returncode, 0, admitted.stderr)
        self.assertTrue(json.loads(admitted.stdout)["launch_admitted"])
        partial = run(*preflight, "IMPL-114,IMPL-115")
        self.assertNotEqual(partial.returncode, 0)
        self.assertIn("repair selection", partial.stderr)


@unittest.skipUnless(
    (SOURCE_ROOT / ".git").exists(), "Asystent evidence repository unavailable"
)
class AsystentRound18TerminalTests(unittest.TestCase):
    """The public terminal owner over the exact bytes; the owner transport is a fake."""

    # Reuse the account-free fresh stdio fixture, including generated admission
    # and accepted native parameters. The exact eighteen-round source stays in
    # its disposable clone; sandbox capabilities are tested independently.
    codex_fixture = terminal_tests.TerminalOwnerTests.codex_fixture

    def dispatch(self) -> tuple[dict, list[dict]]:
        native_steps = self.codex_fixture()

        def steps(step, argv, *, cwd=None):
            if step == "terminal/gate":
                return "fixture staged-role gate passed"
            return native_steps(step, argv, cwd=cwd)

        with patch.object(round_close, "run_step", side_effect=steps):
            # Admission replays the full retained history; preserve this
            # historical fixture's bound rather than the tiny fixture's 30 s.
            result = terminal_owner.launch(self.context, timeout=1800)
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        admissions = [
            row for row in messages if row.get("id") == "tool-0" and "result" in row
        ]
        self.assertEqual(1, len(admissions))
        self.assertTrue(admissions[0]["result"]["success"], admissions)
        admitted = json.loads(admissions[0]["result"]["contentItems"][0]["text"])
        self.assertEqual("thread-fixture", admitted["state"]["execution_owner"])
        return result, messages

    def test_public_terminal_attests_bound_eighteen_over_the_real_replan(self):
        case = AsystentRound18ReplanTests()
        root = case.clone(BOUND_PIN)
        self.addCleanup(case.doCleanups)
        self.root = root
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.records = Path(scratch.name)
        _, self.context = launch_fixture(self.records)
        head = run("git", "-C", str(root), "rev-parse", "HEAD").stdout.strip()
        owner = "orchestrator-fixture"
        receipt = collect_receipts(
            [{"owner": owner, "cards": [], "owned_paths": [], "role": "integration"}],
            head,
            "isolated",
            [
                {
                    "owner": owner,
                    "final_head": head,
                    "actual_changed_paths": [],
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "collector_status": "no-op",
                }
            ],
            [],
            root=root,
        )[0]
        (self.records / "collected.json").write_text(
            json.dumps(
                {
                    "receipts": [receipt],
                    "writers": [
                        {
                            "owner": owner,
                            "final_head": head,
                            "joined_at": "2026-01-01T03:00:00Z",
                            "workspace_closeout": "clean",
                            "terminal_receipt": receipt,
                        }
                    ],
                }
            )
        )
        (self.records / "commit.txt").write_text("docs: fixture terminal ledger\n")
        output = PREFIX + "review-cycle-delivery-20260920-1531-ledger-20260924-1900.md"
        self.context.write_text(
            json.dumps(
                {
                    "task_class": "verification",
                    "orchestrator_runtime": "codex",
                    "execution_runtime": "codex",
                    "record": str(self.records / "native.json"),
                    "catalogue": str(self.records / "models.json"),
                    "calls": str(self.records / "calls.json"),
                    "terminal_owner": {
                        "schema": terminal_owner.ROLE,
                        "root": str(root),
                        "guide": REPLAN,
                        "verification": ROUND18,
                        "ledger": LEDGER,
                        "outcomes": [],
                        "output": output,
                        "expected_base": head,
                        "orchestrator_owner": owner,
                        "collected": [str(self.records / "collected.json")],
                        "message_file": str(self.records / "commit.txt"),
                    },
                }
            )
        )
        self.result = {
            "schema": terminal_owner.RESULT,
            "state": "blocked",
            "assessment": "Fake transport fixture: 18 of 18 spent, IMPL-116 partial; no product success.",
            "business_criteria": [
                {"id": criterion, "passed": False, "evidence": ROUND18 + " fixture"}
                for criterion in round_close.resume_machine(
                    root=root,
                    guide=REPLAN,
                    verification=ROUND18,
                    ledger=root / LEDGER,
                )[0].terminal_package_context.business_criterion_ids
            ],
            "global_gates": [
                {"id": name, "passed": True, "evidence": ROUND18 + " global checks"}
                for name in ("full regression", "quality gates", "holistic audit")
            ],
            "costs": {
                "tokens": "unavailable",
                "money": "unavailable",
                "wall clock": "fake native fixture",
                "coordination": "1 fake owner launch",
            },
        }
        previous = Path.cwd()
        os.chdir(self.records)
        self.addCleanup(os.chdir, previous)
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, {"CODEX_HOME": str(self.records)}).start()
        result, _ = self.dispatch()
        self.assertFalse(result["product_success"])
        self.assertEqual((18, 18), (result["spent_rounds"], result["round_bound"]))
        self.assertEqual(
            ["review-cycle-terminal-goal-handoff/v1", "blocked"],
            result["goal_handoff"].split(":")[:2],
        )
        self.assertTrue((root / output).exists())
        self.assertEqual(
            "", run("git", "-C", str(root), "status", "--porcelain").stdout
        )
        self.assertEqual(result, terminal_owner.collect(self.context))
        self.assertEqual(1, len(json.loads((self.records / "calls.json").read_text())))


if __name__ == "__main__":
    unittest.main()
