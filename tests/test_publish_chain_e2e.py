"""One command after the verifier and one after the outcome owner (`wave_driver.py publish`)."""

from __future__ import annotations

import json
import subprocess
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tools import cycle_fold, wave_driver


class PublishChainTests(base.DeliveryFlowFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = chain.THREE_CARD_PACKAGE

    def setUp(self) -> None:
        super().setUp()
        self.launch: Path | None = None

    def launch_verify(self, path: str, report: str, **options: Any) -> dict[str, Any]:
        """The verifier's launch directory lies in its run, as the handover prints it."""
        waves, self.records = self.records, self.records / f"{path}-run-1"
        try:
            result = super().launch_verify(path, report, **options)
        finally:
            self.records = waves
        self.launch = waves / f"{path}-run-1" / f"verify-{path}"
        return result

    def _report_publish(
        self, path: str, report: str, facts: dict[str, Any], **options: Any
    ) -> dict[str, Any]:
        """While a launch waits, a report is the draft its agent leaves, not a commit."""
        if self.launch is None:
            return super()._report_publish(path, report, facts, **options)
        scratch = self.launch / (
            "verifier" if facts["role"] == "verification" else "outcome"
        )
        source = self.directory / "draft-facts.json"
        source.write_text(json.dumps(facts), encoding="utf-8")
        drafted = subprocess.run(
            [
                *("python3", str(base.ROOT / "tools" / "round_close.py"), "draft"),
                *("--root", str(self.root), "--facts", str(source)),
                *("--artifact-path", report),
            ],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, drafted.returncode, drafted.stderr)
        (scratch / "report.md").write_text(drafted.stdout, encoding="utf-8")
        (scratch / "artifact-path.txt").write_text(report + "\n", encoding="utf-8")
        return {}

    def verified(self, path: str) -> str:
        """A clean first round whose verifier has just returned its draft."""
        return self.first_chain_round(path, observe=False)[1]

    def publish(self, stop_after: str | None = None) -> tuple[int, dict[str, Any], str]:
        """`publish`, killed right after the step *stop_after* when one is named."""
        keep = wave_driver.StepLog.keep

        def killed(log: Any, step: Any, *rest: Any) -> Any:
            kept = keep(log, step, *rest)
            if step.name == stop_after:
                raise KeyboardInterrupt
            return kept

        out, err = StringIO(), StringIO()
        arguments = ["publish", str(self.launch), "--trailer", "Trailer: fixture"]
        with redirect_stdout(out), redirect_stderr(err):
            if stop_after is None:
                code = wave_driver.main(arguments)
                return code, json.loads(out.getvalue()), err.getvalue()
            with (
                patch.object(wave_driver.StepLog, "keep", killed),
                self.assertRaises(KeyboardInterrupt),
            ):
                wave_driver.main(arguments)
        return 0, {}, err.getvalue()

    def subjects(self, base_commit: str) -> list[str]:
        return base.git(
            self.root, "log", "--reverse", "--format=%s", f"{base_commit}..HEAD"
        ).splitlines()

    def outcome_returns(self, path: str, verification: str, launch: str) -> None:
        self.launch = Path(launch).parent
        self.publish_outcome(path, verification)

    def test_two_calls_take_a_clean_round_to_a_complete_cycle(self) -> None:
        verification = self.verified("publish_two")
        before = base.git(self.root, "rev-parse", "HEAD")
        code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.assertEqual(
            ["commit-report", "observe", "commit-observation", "resume"]
            + ["launch-outcome"],
            sorted(first["steps"], key=wave_driver.PUBLISH_STEPS.index),
        )
        self.outcome_returns("publish_two", verification, first["launch"]["workflow"])
        code, second, err = self.publish()
        self.assertEqual((0, "ok"), (code, second["status"]), err)
        self.assertEqual(
            "cycle complete: clean verification chain and achieved closing outcomes",
            second["next_action"],
        )
        self.assertEqual(
            [
                f"docs: add {Path(verification).stem}",
                "Record observation O(1)",
                f"docs: add {Path(second['report']).stem}",
                "Record observation O(2)",
            ],
            self.subjects(before),
        )
        self.assertEqual("", base.git(self.root, "status", "--porcelain"))
        text = (self.root / self.ledger).read_text(encoding="utf-8")
        self.assertEqual(
            [
                ("1", "1", "verify clean", "5 = 2 + 3 implementation agent(s)", "none"),
                ("2", "1", "outcome", "1 outcome session(s)", "success"),
            ],
            [
                tuple(
                    row[name]
                    for name in (
                        *("Iter", "Delivery round", "Phase", "Round cost"),
                        "Terminator",
                    )
                )
                for row in cycle_fold.read_ledger(text, self.ledger).rows[1:]
            ],
        )
        self.assertEqual(
            "Trailer: fixture",
            base.git(self.root, "log", "-1", "--format=%(trailers:only)").strip(),
        )
        self.assertTrue((self.records / "publish_two-run-1" / "STATE.md").is_file())
        head = base.git(self.root, "rev-parse", "HEAD")
        code, again, err = self.publish()
        self.assertEqual((0, second["next_action"]), (code, again["next_action"]), err)
        self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))

    def test_a_call_killed_after_any_step_goes_on_where_it_stopped(self) -> None:
        verification = self.verified("publish_killed")
        before = base.git(self.root, "rev-parse", "HEAD")
        for step in ("commit-report", "observe", "commit-observation", "resume"):
            self.publish(stop_after=step)
        self.publish(stop_after="launch-outcome")
        code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.assertEqual("done: ", first["steps"]["launch-outcome"][:6])
        self.outcome_returns(
            "publish_killed", verification, first["launch"]["workflow"]
        )
        for step in ("commit-report", "observe", "commit-observation", "resume"):
            self.publish(stop_after=step)
        self.publish(stop_after="close-evidence")
        code, second, err = self.publish()
        self.assertEqual((0, "ok"), (code, second["status"]), err)
        self.assertEqual(
            [
                f"docs: add {Path(verification).stem}",
                "Record observation O(1)",
                f"docs: add {Path(second['report']).stem}",
                "Record observation O(2)",
            ],
            self.subjects(before),
        )
        self.assertEqual("", base.git(self.root, "status", "--porcelain"))
        self.assertIn("cycle complete", second["next_action"])

    def test_a_refused_step_stops_the_call_with_its_own_refusal(self) -> None:
        self.verified("publish_refused")
        assert self.launch is not None
        before = base.git(self.root, "rev-parse", "HEAD")
        draft = self.launch / "verifier" / "report.md"
        good = draft.read_text(encoding="utf-8")
        draft.write_text(good.replace("| PASS |", "| MAYBE |", 1), encoding="utf-8")
        code, result, err = self.publish()
        self.assertEqual((1, "failed"), (code, result["status"]))
        self.assertEqual(["commit-report"], list(result["steps"]))
        self.assertIn("MAYBE", result["refusal"])
        self.assertTrue(err.strip().endswith("'Trailer: fixture'"), err)
        self.assertEqual(before, base.git(self.root, "rev-parse", "HEAD"))
        draft.write_text(good, encoding="utf-8")

        # The observation reads committed lifecycle documents only.
        self.publish(stop_after="commit-report")
        stray = self.root / Path(self.source).parent / "operator-findings-stray.md"
        stray.write_text("# Stray\n", encoding="utf-8")
        code, result, err = self.publish()
        self.assertEqual((1, "failed"), (code, result["status"]))
        self.assertEqual(["commit-report", "observe"], list(result["steps"]))
        self.assertIn("operator-findings-stray.md", result["refusal"])
        self.assertEqual(1, len(self.subjects(before)))
        stray.unlink()
        code, result, err = self.publish()
        self.assertEqual((0, "ok"), (code, result["status"]), err)
        self.assertEqual(2, len(self.subjects(before)))

        draft.write_text(good + "\n", encoding="utf-8")
        code, result, err = self.publish()
        self.assertEqual((1, ["commit-report"]), (code, list(result["steps"])))
        self.assertIn("a committed report is never rewritten", result["refusal"])
