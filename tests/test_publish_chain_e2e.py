"""One command after the verifier and one after the outcome owner (`wave_driver.py publish`)."""

from __future__ import annotations

import json
import subprocess
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from datetime import UTC, datetime
from io import StringIO
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tools import cycle_fold, report_facts, review_evidence, wave_driver


class PublishChainTests(base.DeliveryFlowFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = chain.THREE_CARD_PACKAGE

    def setUp(self) -> None:
        super().setUp()
        self.launch: Path | None = None
        self.kill_report_steps = False

    def stub_implementation_report(
        self, path: str, run_ids: tuple[str, ...], **options: Any
    ) -> str:
        """The report as a run writes it: kit, the author's judgment, `publish`."""
        run = self.records / run_ids[-1]
        kit = run / "report-kit"
        self.step(
            path,
            "report-kit",
            "round_close.py",
            *("report-kit", "--root", str(self.root), "--guide", self.guide),
            *("--run-dir", str(run), "--collection", str(run / "collect.json")),
            *("--output-dir", str(kit), "--runtime", "claude-code"),
            *("--catalogue", str(self.claude_catalogue)),
        )
        self.answers = self.judgment(kit, options["cards"])
        self.sign(kit)
        route = json.loads((kit / "signer-run" / "signer-route.json").read_text())
        workflow = self.directory / "wf_signer"
        workflow.mkdir()
        (workflow / "agent-fixture1.jsonl").write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": "fixture1",
                    "timestamp": datetime.now(UTC).isoformat(),
                    **route["route"]["arguments"],
                }
            )
            + "\n",
            encoding="utf-8",
        )
        self.launch = kit
        self.author = ("--native", str(workflow), "--model", "opus")
        self.author += ("--effort", "xhigh")
        self.on_signed(kit)
        if self.kill_report_steps:
            for step in ("authorship", "commit-report", "launch-verify"):
                self.publish(*self.author, stop_after=step)
        code, result, err = self.publish(*self.author)
        self.assertEqual((0, "ok"), (code, result["status"]), err)
        self.launch = Path(result["launch"]["workflow"]).parent
        self.published = result
        return str(result["report"])

    def on_signed(self, kit: Path) -> None:
        """A test's look at the kit between the author's signature and `publish`."""

    def launch_verify(self, path: str, report: str, **options: Any) -> dict[str, Any]:
        """`publish` has launched the verifier already."""
        return {"status": "ok", "command": "launch-verify"}

    def judgment(self, kit: Path, cards: tuple[str, ...]) -> dict[str, Any]:
        """What only the author knows: every place the filled facts leave open."""
        facts = json.loads((kit / "facts-draft.json").read_text(encoding="utf-8"))
        diff = json.loads((kit / "diff.json").read_text(encoding="utf-8"))
        changed = diff["changed_paths"][0]["path"]
        self.open = [
            name
            for place in report_facts.open_values(facts)
            if (name := place.rpartition(" → ")[2]) != "Card results"
        ]
        head = facts["cost"]["artifact_commit"]
        special = {"Final tests": f"1, `true` exit 0, measured at `{head}`"}
        return {
            **{name: special.get(name, "none") for name in self.open},
            "State": "implemented",
            **{
                card: {"outcome": "implemented", "evidence": f"`{head}`; {changed}"}
                for card in cards
            },
            "judgments": [
                {
                    "rule": rule,
                    "subject": changed,
                    "decision": "pass",
                    "evidence": f"{changed} changes only its one fixture value",
                }
                for rule in review_evidence.RULES
            ],
            "comment_decisions": [],
        }

    def sign(self, kit: Path) -> subprocess.CompletedProcess[str]:
        (kit / "judgment.json").write_text(json.dumps(self.answers), encoding="utf-8")
        signed = subprocess.run(
            ["python3", str(base.ROOT / "tools" / "report_kit.py"), "sign", str(kit)],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, signed.returncode, signed.stderr)
        return signed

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

    def publish(
        self, *extra: str, stop_after: str | None = None
    ) -> tuple[int, dict[str, Any], str]:
        """`publish`, killed right after the step *stop_after* when one is named."""
        keep = wave_driver.StepLog.keep

        def killed(log: Any, step: Any, *rest: Any, **named: Any) -> Any:
            kept = keep(log, step, *rest, **named)
            if step.name == stop_after:
                raise KeyboardInterrupt
            return kept

        out, err = StringIO(), StringIO()
        arguments = ["publish", str(self.launch), "--trailer", "Trailer: fixture"]
        arguments += extra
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
            sorted(first["steps"], key=wave_driver.PUBLISH_STEPS["verification"].index),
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
        self.kill_report_steps = True
        verification = self.verified("publish_killed")
        before, verifier = base.git(self.root, "rev-parse", "HEAD"), self.launch
        for step in ("commit-report", "observe", "commit-observation", "resume"):
            self.publish(stop_after=step)
        # Inside the launch, between two of its own steps, and right after it.
        self.publish(stop_after="merge")
        self.publish(stop_after="launch-outcome")
        code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.assertEqual("done: ", first["steps"]["launch-outcome"][:6])
        self.outcome_returns(
            "publish_killed", verification, first["launch"]["workflow"]
        )
        self.publish(stop_after="commit-report")
        # The verifier's call, repeated here, owes the last row like the owner's own.
        outcome, self.launch = self.launch, verifier
        self.publish(stop_after="observe")
        self.launch = outcome
        for step in ("observe", "commit-observation", "resume", "close-evidence"):
            self.publish(stop_after=step)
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

    def test_a_launch_stopped_while_it_is_recorded_leaves_no_half(self) -> None:
        @dataclass
        class Inputs:
            out: Path

        inputs = Inputs(self.directory / "launch-verify-x")
        inputs.out.mkdir()
        with (
            patch.object(Path, "replace", side_effect=KeyboardInterrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            wave_driver._record_launch("launch-verify", self.root, inputs, {})
        kept = (inputs.out.parent, "launch-verify")
        self.assertIsNone(wave_driver._kept_launch(*kept))
        wave_driver._record_launch("launch-verify", self.root, inputs, {})
        self.assertIsNotNone(wave_driver._kept_launch(*kept))

    def test_publish_commits_only_what_the_author_signed(self) -> None:
        def changed(kit: Path) -> None:
            judgment, draft = kit / "judgment.json", kit / "report-draft.md"
            signed, text = judgment.read_bytes(), draft.read_bytes()
            head = base.git(self.root, "rev-parse", "HEAD")
            answers = {**self.answers, "Warnings": "written after the signature"}
            for path, content in (
                (judgment, json.dumps(answers).encode()),
                (judgment, json.dumps({**self.answers, "Warnings": " "}).encode()),
                (draft, b"not a report\n"),
            ):
                with self.subTest(changed=path.name, content=content[-40:]):
                    path.write_bytes(content)
                    code, result, _err = self.publish(*self.author)
                    self.assertEqual((1, "failed"), (code, result["status"]))
                    self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))
                    self.assertEqual("", base.git(self.root, "status", "--porcelain"))
                judgment.write_bytes(signed)
                draft.write_bytes(text)

        self.on_signed = changed  # type: ignore[method-assign]
        self.verified("publish_signed")
        self.assertEqual("ok", self.published["status"])

    def test_a_refused_step_stops_the_call_with_its_own_refusal(self) -> None:
        self.verified("publish_refused")
        assert self.launch is not None
        before = base.git(self.root, "rev-parse", "HEAD")
        draft = self.launch / "verifier" / "report.md"
        good = draft.read_bytes()
        draft.write_bytes(good.replace(b"| PASS |", b"| MAYBE |", 1))
        code, result, err = self.publish()
        self.assertEqual((1, "failed"), (code, result["status"]))
        self.assertEqual(["commit-report"], list(result["steps"]))
        self.assertIn("MAYBE", result["refusal"])
        self.assertIn("--trailer 'Trailer: fixture'", err)
        self.assertEqual(before, base.git(self.root, "rev-parse", "HEAD"))
        draft.write_bytes(good)

        # A file somebody else left at the report's path stays, and the next command
        # keeps every option of the refused one.
        recorded = (self.launch / "verifier" / "artifact-path.txt").read_bytes()
        note = self.root / recorded.decode().strip()
        note.write_text("a note\n", encoding="utf-8")
        stop = ("--gate", "a question", "--terminator", "operator gate")
        code, result, err = self.publish(*stop)
        self.assertEqual((1, "a note\n"), (code, note.read_bytes().decode()))
        self.assertIn("--gate 'a question' --terminator 'operator gate'", err)
        base.git(self.root, "add", "--", recorded.decode().strip())
        note.unlink()
        code, _result, err = self.publish()
        self.assertEqual(1, code)
        self.assertIn("the index holds another version", err)
        self.assertEqual(
            "a note",
            base.git(self.root, "show", f":{note.relative_to(self.root)}").strip(),
        )
        base.git(
            self.root, "rm", "-q", "--cached", "--", str(note.relative_to(self.root))
        )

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

        # A remark somebody staged in the ledger and took back on disk is not lost.
        ledger = self.root / self.ledger
        held = ledger.read_bytes()
        ledger.write_bytes(held + b"\na remark\n")
        base.git(self.root, "add", "--", self.ledger)
        ledger.write_bytes(held)
        code, result, err = self.publish()
        self.assertEqual((1, "failed"), (code, result["status"]))
        self.assertIn("the index holds another version", err)
        self.assertIn("a remark", base.git(self.root, "show", f":{self.ledger}"))
        base.git(self.root, "add", "--", self.ledger)
        code, result, err = self.publish()
        self.assertEqual((0, "ok"), (code, result["status"]), err)
        self.assertEqual(2, len(self.subjects(before)))

        draft.write_bytes(good + b"\n")
        code, result, err = self.publish()
        self.assertEqual((1, ["commit-report"]), (code, list(result["steps"])))
        self.assertIn("a committed report is never rewritten", result["refusal"])
