"""The readers of a committed `Source reports` correction.

`docs/audits/pragmatic-review-report-v159.md#CR-02` once corrected a committed
verification whose `Source reports` the launch refused. A committed value is not
judged now; the corrections already committed stay readable: the original stays
the attempt's verification, and the guard folds the successor's rows onto the
original's identities. The fixture is the
synthetic direct target-IV replan of `tests.test_round_close.build_replan_history`,
whose round-6 verification `v6` sources the replan guide `g1`.
"""

from __future__ import annotations

import json
import unittest
from typing import Any
from unittest.mock import patch

from tests import test_round_close as base
from tests.test_round_close import build_replan_history, drive, machine_refusal
from tools import cycle_fold, report_preflight
from tools import round_close as subject
from tools.refusal_route import next_step


class SourceReportsCorrectionTests(unittest.TestCase):
    def fixture(self) -> tuple[Any, dict[str, str]]:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        return helper, build_replan_history(helper)

    def declare(self, helper: Any, report: str, refs: tuple[str, ...]) -> None:
        path = helper.root / report
        path.write_text(
            path.read_text().replace(
                "**Previous verification-chain head:** none",
                "- **Source reports:** "
                + ", ".join(f"`{ref}`" for ref in refs)
                + "\n**Previous verification-chain head:** none",
            )
        )
        helper.commit()

    def public(
        self, helper: Any, paths: dict[str, str], verification: str
    ) -> tuple[int, str, str]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "resume",
                "--root",
                str(helper.root),
                "--guide",
                paths["g1"],
                "--verification",
                verification,
                "--ledger",
                str(helper.ledger),
            )
        # The next command names the caller's own root; two histories have two.
        return code, out.replace(str(helper.root), "ROOT"), err

    def restate(self, helper: Any, report: str, successor: str, value: str) -> None:
        """The committed form of a `Source reports` correction, written by hand."""
        text = (helper.root / report).read_text()
        restated = report_preflight._guard().restate_source_reports(text, report, value)
        (helper.root / successor).write_text(restated)

    def machine_reads(
        self, helper: Any, paths: dict[str, str], verification: str
    ) -> None:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            subject.resume_machine(
                root=helper.root,
                guide=paths["g1"],
                verification=verification,
                ledger=helper.ledger,
            )

    def launch(self, helper: Any, paths: dict[str, str], verification: str) -> str:
        """What the machine a launch asks refuses at *verification*."""
        refusal = machine_refusal(
            root=helper.root,
            guide=paths["g1"],
            verification=verification,
            ledger=helper.ledger,
        )
        return f"{refusal}\n"

    def test_a_committed_correction_keeps_the_original_attempt(self) -> None:
        helper, paths = self.fixture()
        v4, v5, v6 = paths["v4"], paths["v5"], paths["v6"]
        correction = v6.replace("20260101-1600", "20260101-1601")
        self.declare(helper, v6, (v5, f"{v4}#IV-01", f"{v5}#IV-02"))
        # A committed `Source reports` is not judged: a launch reads it as it is.
        self.machine_reads(helper, paths, v6)
        self.restate(helper, v6, correction, f"`{v5}`")
        helper.commit()
        resumed = self.public(helper, paths, v6)
        from_correction = self.public(helper, paths, correction)
        self.machine_reads(helper, paths, correction)
        guard = report_preflight._guard()
        chain = cycle_fold.guide_chain(cycle_fold.read(helper.root), paths["g1"])
        # The control: the same history whose round-6 report named the value itself.
        control, control_paths = self.fixture()
        self.declare(control, control_paths["v6"], (v5,))
        expected = self.public(control, control_paths, control_paths["v6"])
        self.assertEqual(
            ((0, ""), json.loads(expected[1]), (0, resumed[1]), [], v6),
            (
                (resumed[0], resumed[2]),
                json.loads(resumed[1]),
                from_correction[:2],
                guard.analyze(helper.root).errors,
                chain.head and chain.head.path,
            ),
        )

    def test_a_correction_changing_any_other_byte_is_refused_and_never_read(
        self,
    ) -> None:
        helper, paths = self.fixture()
        v6 = paths["v6"]
        correction = v6.replace("20260101-1600", "20260101-1601")
        self.declare(helper, v6, (paths["v4"],))
        self.restate(helper, v6, correction, f"`{paths['v5']}`")
        forged = helper.root / correction
        forged.write_text(
            forged.read_text().replace(
                f"| `{paths['g1']}#IMPL-4` | partial | gap remains |",
                f"| `{paths['g1']}#IMPL-4` | verified | gap remains |",
            )
        )
        helper.commit()
        guard = report_preflight._guard()
        # It restates nothing, so it stands as a second chain end (R10).
        status, out, _ = self.public(helper, paths, v6)
        fork, *others = json.loads(out)["contradictions"]
        self.assertTrue(all(correction in entry or v6 in entry for entry in others))
        self.assertEqual(
            (
                [
                    f"{correction}: supersedes `{v6}` but is not its restatement "
                    "with only `Source reports` corrected"
                ],
                f"round close blocked: resume: {fork}; {next_step()}\n",
                1,
            ),
            (
                [
                    error
                    for error in guard.analyze(helper.root).errors
                    if "restatement" in error
                ],
                self.launch(helper, paths, v6),
                status,
            ),
        )


if __name__ == "__main__":
    unittest.main()
