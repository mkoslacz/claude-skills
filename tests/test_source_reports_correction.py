"""`round_close.py correct-source` and the readers of its correction.

`docs/audits/pragmatic-review-report-v159.md#CR-02`: a committed verification whose
only defect is a `Source reports` value resume refuses has one lawful successor, the
original's bytes with that line corrected. Resume reads the corrected value there
and nowhere else: the original stays the attempt's verification, and the guard
folds the successor's rows onto the original's identities. The fixture is the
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
from tools import report_preflight
from tools import round_close as subject
from tools.refusal_route import next_step


def refusal(report: str) -> str:
    """resume's refusal of *report*'s Source reports, routed to `correct-source`."""

    return (
        "round close blocked: resume: report Source reports differ from Goal roots; "
        + next_step(
            subject.NEXT_CORRECT_SOURCE.replace("<verification report>", report)
        )
        + "\n"
    )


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
            return drive(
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

    def launch(self, helper: Any, paths: dict[str, str], verification: str) -> str:
        """What the machine a launch asks refuses at *verification*."""
        refusal = machine_refusal(
            root=helper.root,
            guide=paths["g1"],
            verification=verification,
            ledger=helper.ledger,
        )
        return f"{refusal}\n"

    def test_a_launch_reads_the_corrected_value_and_keeps_the_original_attempt(
        self,
    ) -> None:
        helper, paths = self.fixture()
        v4, v5, v6 = paths["v4"], paths["v5"], paths["v6"]
        correction = v6.replace("20260101-1600", "20260101-1601")
        self.declare(helper, v6, (v5, f"{v4}#IV-01", f"{v5}#IV-02"))
        # `resume` judges no committed `Source reports`; only a launch refuses it.
        uncorrected = self.public(helper, paths, v6)
        refused = self.launch(helper, paths, v6)
        written = subject.correct_source(
            root=helper.root, report=v6, output=helper.root / correction
        )
        again = None
        try:
            subject.correct_source(
                root=helper.root,
                report=v6,
                output=helper.root / v6.replace("20260101-1600", "20260101-1602"),
            )
        except subject.RoundCloseError as error:
            again = str(error)
        helper.commit()
        resumed = self.public(helper, paths, v6)
        from_correction = self.public(helper, paths, correction)
        launch_from_correction = self.launch(helper, paths, correction)
        guard = report_preflight._guard()
        g1_text = (helper.root / paths["g1"]).read_text()
        # The control: the same history whose round-6 report named the value itself.
        control, control_paths = self.fixture()
        self.declare(control, control_paths["v6"], (v5,))
        expected = self.public(control, control_paths, control_paths["v6"])
        self.assertEqual(
            (
                refusal(v6),
                {
                    "schema": "round-close-source-correction-v1",
                    "supersedes": v6,
                    "report": correction,
                    "source_reports": [v5],
                    "committed": False,
                },
                f"correct-source: {correction} already supersedes {v6}; "
                + next_step(subject.NEXT_RESUME),
                (0, ""),
                json.loads(expected[1]),
                (0, resumed[1]),
                f"round close blocked: resume: {correction} corrects the Source "
                f"reports of {v6}; resume from {v6}; "
                + next_step(subject.NEXT_RESUME.replace("<verification report>", v6))
                + "\n",
                (0, resumed[1]),
                [],
                v6,
            ),
            (
                refused,
                written,
                again,
                (resumed[0], resumed[2]),
                json.loads(resumed[1]),
                from_correction[:2],
                launch_from_correction,
                uncorrected[:2],
                guard.analyze(helper.root).errors,
                subject._observation_verification_head(
                    helper.root, paths["g1"], g1_text
                ),
            ),
        )

    def test_correct_source_refuses_every_other_report_and_name(self) -> None:
        helper, paths = self.fixture()
        v5, v6 = paths["v5"], paths["v6"]
        accepted_root, accepted_paths = self.fixture()
        self.declare(accepted_root, accepted_paths["v6"], (v5,))
        self.declare(helper, v6, (paths["v4"],))
        refusals = []
        for root, report, output in (
            (accepted_root.root, accepted_paths["v6"], v6.replace("1600", "1601")),
            (helper.root, paths["i6"], paths["i6"].replace("1500", "1501")),
            (helper.root, v6, v6.replace("20260101-1600", "20260101-1559")),
            (
                helper.root,
                v6,
                v5.rpartition("-verify-report-")[0] + "-verify-report-20991231-2359.md",
            ),
        ):
            try:
                subject.correct_source(root=root, report=report, output=root / output)
            except subject.RoundCloseError as error:
                refusals.append(str(error))
        same_guide = (
            "correct-source: the successor is the same guide's verification report "
            "with a later stamp; " + next_step(subject.NEXT_CORRECT_SOURCE)
        )
        self.assertEqual(
            [
                f"correct-source: resume already accepts the Source reports of "
                f"{accepted_paths['v6']}; " + next_step(subject.NEXT_RESUME),
                "correct-source: needs one committed verification report that "
                f"supersedes none; {next_step()}",
                same_guide,
                same_guide,
            ],
            refusals,
        )

    def test_a_correction_changing_any_other_byte_is_refused_and_never_read(
        self,
    ) -> None:
        helper, paths = self.fixture()
        v6 = paths["v6"]
        correction = v6.replace("20260101-1600", "20260101-1601")
        self.declare(helper, v6, (paths["v4"],))
        subject.correct_source(
            root=helper.root, report=v6, output=helper.root / correction
        )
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
        self.assertEqual(
            (
                [
                    f"{correction}: supersedes `{v6}` but is not its restatement "
                    "with only `Source reports` corrected"
                ],
                refusal(v6),
                (1, 1),
            ),
            (
                [
                    error
                    for error in guard.analyze(helper.root).errors
                    if "restatement" in error
                ],
                self.launch(helper, paths, v6),
                (status, len(json.loads(out)["contradictions"])),
            ),
        )


if __name__ == "__main__":
    unittest.main()
