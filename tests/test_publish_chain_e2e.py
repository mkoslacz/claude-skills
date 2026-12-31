"""One command after the verifier and one after the outcome owner (`wave_driver.py publish`)."""

from __future__ import annotations

import json
import re
import subprocess
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from io import StringIO
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

from tests import test_admission_parity_e2e as parity
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.test_standing_model import chosen
from tools import (
    cycle_fold,
    report_facts,
    review_evidence,
    round_close,
    second_model,
    wave_driver,
)


class PublishChainTests(base.DeliveryFlowFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = chain.THREE_CARD_PACKAGE

    def setUp(self) -> None:
        super().setUp()
        self.launch: Path | None = None
        self.kill_report_steps = False
        self.second_start = Mock(side_effect=self.write_second_reading)
        self.enterContext(
            patch.multiple(
                second_model,
                start=self.second_start,
                opening_note=lambda root: "who reads",
            )
        )

    @staticmethod
    def write_second_reading(
        *, answer: Path, since: str, head: str, **_inputs: Any
    ) -> None:
        answer.write_text(
            f"Second model: fixture read {since}..{head} successfully.\n",
            encoding="utf-8",
        )

    def copy_second_reading(self, disposition: str | None = None) -> None:
        assert self.launch is not None
        answer = self.launch / "second-model.md"
        line = answer.read_text(encoding="utf-8").splitlines()[0]
        with (self.launch / "outcome" / "report.md").open(
            "a", encoding="utf-8"
        ) as draft:
            draft.write(f"\n## Second model\n\n{line}\n\n")
            draft.write("| Item | Evidence | Disposition |\n|---|---|---|\n")
            if disposition:
                draft.write(
                    f"| 1 — fixture regression | reproduced on the measured commit | {disposition} |\n"
                )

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
        if (self.launch / "second-model.md").is_file():
            self.copy_second_reading()

    def test_achieved_measurement_can_open_an_effect_repair(self) -> None:
        verification = self.verified("publish_effect")
        verifier = self.launch
        code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.launch = Path(first["launch"]["workflow"]).parent
        prior_head = base.git(self.root, "rev-parse", "HEAD")
        package_base = base.git(self.root, "log", "-1", "--format=%H", "--", self.plan)
        self.second_start.assert_called_once_with(
            root=self.root,
            base=package_base,
            since=package_base,
            head=prior_head,
            goal=self.goal,
            writer="claude",
            answer=self.launch / "second-model.md",
        )
        self.launch = verifier
        code, kept, err = self.publish()
        self.assertEqual((0, first["launch"]), (code, kept["launch"]), err)
        self.assertEqual(1, self.second_start.call_count)
        self.launch = Path(first["launch"]["workflow"]).parent
        outcome = self.publish_outcome("publish_effect", verification)
        draft = self.launch / "outcome" / "report.md"
        ref = f"{self.source}#{self.package_cards[0].finding}"
        card = f"{self.guide}#{self.package_cards[0].card}"
        effect = f"{outcome}#EFF-01"
        written = draft.read_text(encoding="utf-8").replace(
            "## Handoff",
            f"""## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|---|---|---|---|---|---|---|
| EFF-01 | A | ⚠️ med. | `{ref}` | `{card}` | The change introduces a regression | Restore the previous behavior |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{effect}` | fixture output | `python3 -c "print('fixture')"` | absent |

## Handoff""",
        )
        draft.write_text(
            written.replace("- Scope: none", "- Scope: EFF-01"),
            encoding="utf-8",
        )
        self.copy_second_reading("EFF-01")
        code, result, err = self.publish()
        self.assertEqual((0, "ok"), (code, result["status"]), err)
        self.assertFalse(result["cycle_complete"])
        state = round_close.cycle_state(
            self.root, self.guide, ledger=self.root / self.ledger
        )
        self.assertEqual(
            [base.alias(self.artifact_root, effect)], state.effect_pending[0]["refs"]
        )

        # Found in the last round of the budget it stays open: the operator
        # decides about another round, and nothing calls the cycle complete.
        last = replace(state, bound=state.spent)
        self.assertEqual((False, "budget"), (last.complete, last.next_step()[0]))
        self.assertIsNone(last.due_outcome)
        self.assertEqual(state.effect_pending, last.effect_pending)

        # A second source can be read after another report and observation were committed.
        another = self.directory / "another-source-launch"
        another.mkdir()
        inputs = wave_driver.OutcomeLaunchInputs(
            source="docs/plumbrule/audits/another-source.md",
            verification=verification,
            guide=self.guide,
            head=base.git(self.root, "rev-parse", "HEAD"),
            model="opus",
            effort="xhigh",
            run_nonce="another-source",
            target=None,
            out=another,
        )
        self.second_start.reset_mock()
        wave_driver._start_second_model(
            self.root, inputs, self.goal, self.root / self.ledger, {}
        )
        self.second_start.assert_not_called()
        self.assertIn(
            outcome, (another / "second-model.md").read_text(encoding="utf-8")
        )

        repair = parity.AdmissionParityFixture.effect_guide(self, outcome, (effect,))
        admitted = self.step(
            "publish_effect",
            "repair-preflight",
            "round_evidence.py",
            *("repair-preflight", "--root", str(self.root), "--guide", repair),
            *("--verification", verification, "--ledger", str(self.root / self.ledger)),
            *("--cards", "IMPL-1"),
        )
        self.assertTrue(admitted["launch_admitted"])
        self.assertEqual(2, admitted["state"]["next_attempt"])
        product = self.root / "src/e.py"
        product.write_text("print('fixture')\n", encoding="utf-8")
        base.git(self.root, "add", "--", "src/e.py")
        base.git(
            self.root,
            "commit",
            "-m",
            "repair regression",
            "-m",
            "Executed-by: codex fixture high",
        )
        repair_head = base.git(self.root, "rev-parse", "HEAD")
        repair_launch = self.directory / "repair-launch"
        repair_launch.mkdir()
        wave_driver._start_second_model(
            self.root,
            replace(inputs, head=repair_head, guide=repair, out=repair_launch),
            self.goal,
            self.root / self.ledger,
            {},
        )
        self.second_start.assert_called_once_with(
            root=self.root,
            base=package_base,
            since=prior_head,
            head=repair_head,
            goal=self.goal,
            writer="codex",
            answer=repair_launch / "second-model.md",
        )
        self.assertEqual(
            "codex",
            wave_driver._second_model_writer(self.root, prior_head, repair_head),
        )

    def test_publish_waits_and_requires_the_status_line_in_its_section(self) -> None:
        self.second_start.side_effect = None
        verification = self.verified("publish_second_wait")
        code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.outcome_returns(
            "publish_second_wait", verification, first["launch"]["workflow"]
        )
        assert self.launch is not None
        answer = self.launch / "second-model.md"
        head = base.git(self.root, "rev-parse", "HEAD")
        code, pending, _err = self.publish()
        self.assertEqual(1, code)
        self.assertIn(str(answer), pending["refusal"])
        self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))
        self.write_second_reading(answer=answer, since=head, head=head)
        code, omitted, _err = self.publish()
        self.assertEqual(1, code)
        self.assertIn(wave_driver.SECOND_MODEL_HEADING, omitted["refusal"])
        status = answer.read_text(encoding="utf-8").strip()
        self.assertIn(status, omitted["refusal"])
        self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))
        # An item the report leaves out, or an EFF it names and never emits, would close
        # the cycle over a reproduced regression.
        draft = self.launch / "outcome" / "report.md"
        written = draft.read_text(encoding="utf-8")
        body = (
            "| # | new or inherited | severity |\n|---|---|---|\n| 1 | new | Low |\n"
            "\nCases run: 4\n"
        )
        status = (
            f"Second model: fixture read {head}..{head} in 1 min, 9 tokens: "
            f"{second_model._reported(body)}"
        )
        answer.write_text(f"{status}\n\n{body}", encoding="utf-8")
        for disposition, row, said in (
            (None, "", "needs a settlement for item 1"),
            (
                None,
                "| 1 | — | — |\n",
                "say in Evidence or Disposition what became of it",
            ),
            ("EFF-01", "", "EFF-01 stands"),
        ):
            draft.write_text(written, encoding="utf-8")
            self.copy_second_reading(disposition)
            if row:
                with draft.open("a", encoding="utf-8") as report:
                    report.write(row)
            code, dropped, _err = self.publish()
            self.assertEqual(1, code)
            self.assertIn(said, dropped["refusal"])
        self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))
        draft.write_text(written, encoding="utf-8")
        self.copy_second_reading("inherited")
        code, completed, err = self.publish()
        self.assertEqual(
            (0, True, status),
            (code, completed["cycle_complete"], completed["second_model_warning"]),
            err,
        )

    def test_publish_requires_a_distinct_settlement_for_each_item_in_the_status(
        self,
    ) -> None:
        self.second_start.side_effect = None
        verification = self.verified("publish_second_truncated")
        code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.outcome_returns(
            "publish_second_truncated", verification, first["launch"]["workflow"]
        )
        assert self.launch is not None
        answer = self.launch / "second-model.md"
        log = answer.with_name(answer.name + ".log")
        draft = self.launch / "outcome" / "report.md"
        written = draft.read_text(encoding="utf-8")
        head = base.git(self.root, "rev-parse", "HEAD")
        prefix = f"Second model: fixture read {head}..{head} in 1 min, 123 new and 45 cached tokens: "
        status = prefix + "1 new, 1 inherited, 10 cases run"
        table = (
            "| # | new or inherited | severity |\n|---|---|---|\n| 4 | new | Low |\n"
        )
        unknown = prefix + (
            "1 new, 1 inherited, INCOMPLETE: 1 neither new nor inherited, so settle each, 10 cases run"
        )
        log.write_text(table + "| 9 | inherited | Low |\n| 12 | other | Low |\n")
        for line, body, rows, expected, visible in (
            (status, "", (4,), 2, 0),
            (status, table, (9, 12), 2, 1),
            (unknown, table, (4, 4, 9), 3, 1),
            (unknown, table, (9, 12, 13), 3, 1),
        ):
            with self.subTest(rows=rows):
                answer.write_text(f"{line}\n\n{body}", encoding="utf-8")
                draft.write_text(written, encoding="utf-8")
                self.copy_second_reading()
                with draft.open("a", encoding="utf-8") as report:
                    report.writelines(
                        f"| {item} | reproduced | inherited |\n" for item in rows
                    )
                code, dropped, err = self.publish()
                self.assertEqual(1, code, err)
                refusal = dropped["refusal"]
                reason = refusal.partition(f"{draft}: ")[2].partition(": ")[0]
                self.assertEqual(
                    f"the first line reports {expected} items, but the answer contains {visible}",
                    reason,
                )
                self.assertIn(str(log), refusal)
                self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))

        answer.write_text(f"{status}\n\n{table}", encoding="utf-8")
        draft.write_text(written, encoding="utf-8")
        self.copy_second_reading()
        with draft.open("a", encoding="utf-8") as report:
            report.writelines(
                f"| {item} | reproduced | inherited |\n" for item in (4, 9, 12)
            )  # a row more than the first line asks for does no harm
        # The copy may be cut inside a character.
        answer.write_bytes(f"{status}\n\n{table}\n—".encode()[:-1])
        for _ in range(2):
            code, completed, err = self.publish()
            self.assertEqual((0, True), (code, completed["cycle_complete"]), err)
            self.assertEqual(
                f"{status}, INCOMPLETE: the first line reports 2 items, but the answer contains 1",
                completed["second_model_warning"],
            )

    def test_start_failure_warns_and_the_cycle_still_closes(self) -> None:
        problem = "subscription unavailable"
        self.second_start.side_effect = RuntimeError(problem)
        verification = self.verified("publish_second_warning")
        code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.outcome_returns(
            "publish_second_warning", verification, first["launch"]["workflow"]
        )
        assert self.launch is not None
        status = (self.launch / "second-model.md").read_text(encoding="utf-8").strip()
        self.assertEqual("WARNING", status.partition(":")[0])
        self.assertIn(problem, status)
        code, completed, err = self.publish()
        self.assertEqual(
            (0, True, status),
            (code, completed["cycle_complete"], completed["second_model_warning"]),
            err,
        )

    def test_a_cycle_opened_before_the_step_sends_no_code_unannounced(self) -> None:
        plan = self.root / self.plan
        plan.write_text(
            re.sub(r"(?m)^\*\*Second model:.*\n", "", plan.read_text(encoding="utf-8")),
            encoding="utf-8",
        )
        base.git(self.root, "commit", "--amend", "-q", "-a", "--no-edit")
        out = self.directory / "older-cycle"
        out.mkdir()
        launch: dict[str, Any] = {}
        wave_driver._start_second_model(
            self.root,
            wave_driver.OutcomeLaunchInputs(
                source=self.source,
                verification="none",
                guide=self.guide,
                head=base.git(self.root, "rev-parse", "HEAD"),
                model="opus",
                effort="xhigh",
                run_nonce="older",
                target=None,
                out=out,
            ),
            self.goal,
            self.root / self.ledger,
            launch,
        )
        self.second_start.assert_not_called()
        self.assertEqual(
            (str(out / "second-model.md"), launch["second_model_warning"]),
            (launch["second_model"], (out / "second-model.md").read_text().strip()),
        )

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
        # The same clean cycle with a launch recorded before second-model support.
        outcome_launch = Path(first["launch"]["workflow"]).parent
        (outcome_launch / "second-model.md").unlink()
        record = outcome_launch / "launch-inputs.json"
        recorded = json.loads(record.read_text(encoding="utf-8"))
        del recorded["launch"]["second_model"]
        record.write_text(json.dumps(recorded), encoding="utf-8")
        self.outcome_returns("publish_two", verification, first["launch"]["workflow"])
        code, second, err = self.publish()
        self.assertEqual((0, "ok"), (code, second["status"]), err)
        self.assertIs(second["cycle_complete"], True)
        self.assertIsNone(second.get("second_model_warning"))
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

    def test_publish_names_a_refusal_written_only_to_json_stdout(self) -> None:
        def refused(_kit: Path) -> None:
            code, result, _ = self.publish(*self.author[:-1], "max")
            self.assertEqual((1, "failed"), (code, result["status"]))
            self.assertIn("below the required floor", result["refusal"])
            self.assertIsNone(result["launch"])

        self.on_signed = refused  # type: ignore[method-assign]
        self.verified("publish_json_refusal")

    def test_publish_raises_a_weak_verifier_effort_to_the_required_pair(self) -> None:
        def weak(_kit: Path) -> None:
            self.author = (*self.author[:-1], "medium")

        self.on_signed = weak  # type: ignore[method-assign]
        self.verified("publish_weak")
        launch = self.published["launch"]
        self.assertEqual("high", launch["arguments"]["effort"])
        self.assertEqual(
            "WAVE_DRIVER_VERIFIER_FLOOR", launch["advisory_warning"]["code"]
        )

    def test_a_standing_choice_carries_both_judges_without_a_flag(self) -> None:
        def flagless(_kit: Path) -> None:
            self.author = self.author[:2]

        self.on_signed = flagless  # type: ignore[method-assign]
        with chosen({"claude_model": "opus"}):
            self.verified("publish_standing")
            code, first, err = self.publish()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        self.assertEqual(
            ["high", "high"],
            [
                launch["arguments"]["effort"]
                for launch in (self.published["launch"], first["launch"])
            ],
        )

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
