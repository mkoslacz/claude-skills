"""The round 17 → 18 public terminal over its real replan, split off `tests.test_asystent_round18_flow`.

`IMPL-9` of the merged-review v8 package: the module's three tests ran in one
process, 713 s alone on a quiet host, so one module's wall clock carried both
classes. The terminal class moves here unchanged, with the same skip condition
the module carries (the Asystent evidence repository). The replan class stays,
and the terminal test builds its clone through it by module attribute (`base`),
never by importing the TestCase, which would collect and run it a second time.
"""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests import test_asystent_round18_flow as base
from tests import test_terminal_owner as terminal_tests
from tests.test_asystent_round14_flow import PREFIX, SOURCE_ROOT
from tests.test_asystent_round18_flow import LEDGER, REPLAN, ROUND18, BOUND_PIN, run
from tests.test_launch_preconditions import launch_fixture
from tools import round_close, terminal_owner
from tools.worker_terminal_record import collect_receipts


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
        case = base.AsystentRound18ReplanTests()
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
