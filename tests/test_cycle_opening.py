"""`round_close.py open-cycle`: the package of a new cycle from its guide and a Goal draft."""

from __future__ import annotations

import json
import re
import shlex
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from tests import test_delivery_flow_e2e as base
from tools import cycle_opening, cycle_fold, round_close, second_model, wave_driver
from tools.refusal_route import untail
from tools.round_evidence import FULL_GATE_BOUNDARY, FULL_GATE_BOUNDARY_SCHEMA_V2

DRAFT = """# Goal — fixture delivery flow

## Goal
The fixture prints its new value.

## Business acceptance criteria
| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | Fixture source exists. | Run `python3 -c "print({'a': 1})"`. |

## Scope
Only the fixture sources.
"""


class OpenCycleTests(base.DeliveryFlowFixture):
    artifact_root = base.LAYOUT_NEW_ROOT

    def setUp(self) -> None:
        """The state a planner leaves: a guide without Goal doc, plan or ledger."""
        super().setUp()
        base.git(self.root, "rm", "-r", "-q", self.goal, self.plan, "docs/cycle-state")
        base.git(self.root, "commit", "-q", "-m", "a planner has just returned")
        self.head = base.git(self.root, "rev-parse", "HEAD")
        self.draft = self.directory / "goal-draft.md"
        self.draft.write_text(DRAFT, encoding="utf-8")
        self.enterContext(patch.object(second_model, "opening_note", self.opening_note))

    def opening_note(self, root: Path) -> str:
        self.assertEqual(self.root, root)
        return "The other model may read the change. See its settings to disable it."

    def open_cycle(self, *extra: str) -> tuple[int, str, str]:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = round_close.main(
                [
                    *("open-cycle", "--root", str(self.root), "--guide", self.guide),
                    *("--goal-draft", str(self.draft), "--pipeline", "direct-change"),
                    *("--round-bound", "2", "--goal-loop", "yes", *extra),
                ]
            )
        return code, out.getvalue(), err.getvalue()

    def test_one_command_commits_a_package_the_first_wave_launches_from(self) -> None:
        code, out, err = self.open_cycle("--trailer", "Trailer: fixture")
        self.assertEqual(0, code, err)
        opened = json.loads(out)
        self.assertEqual(self.opening_note(self.root), opened["opening_note"])
        self.assertEqual("missing", opened["full_gate_boundary"])
        self.assertEqual("", base.git(self.root, "status", "--porcelain"))
        self.assertEqual(
            sorted(
                [self.goal, self.plan, opened["ledger"]]
                + [opened["ledger"].replace("-ledger-", "-stages-")]
            ),
            [
                path
                for path in base.git(
                    self.root, "diff", "--name-only", self.head, "HEAD"
                ).splitlines()
                if "open-refs" not in path
            ],
        )
        self.assertEqual(
            "Trailer: fixture",
            base.git(
                self.root, "log", "-1", "--format=%(trailers:key=Trailer)"
            ).strip(),
        )
        for path in (self.goal, self.plan):
            text = (self.root / path).read_bytes().decode()
            self.assertEqual(
                [], re.findall(r"\{[^{}\n']+\}", text), f"an open value in {path}"
            )
        self.assertLessEqual(len(opened["condition"]), cycle_opening.CONDITION_LIMIT)
        self.assertRegex(
            text,
            r"(?m)^\| `docs/audits/\S+#OP-01` \| not attempted \| medium \| yes \|$",
        )
        state = round_close.cycle_state(
            self.root, self.guide, ledger=self.root / opened["ledger"]
        )
        self.assertEqual((2, 0, ()), (state.bound, state.spent, state.contradictions))

        # A relative ledger is read from `--root`, wherever the command is started.
        with redirect_stdout(StringIO()) as resumed, redirect_stderr(StringIO()):
            arguments = ["resume", "--root", str(self.root), "--guide", self.guide]
            arguments += ["--verification", "none", "--ledger", opened["ledger"]]
            self.assertEqual(0, round_close.main(arguments))
        self.assertEqual(0, json.loads(resumed.getvalue())["ledger_iteration"])

        # A repeated call finds the committed ledger and changes nothing.
        code, again, err = self.open_cycle()
        self.assertEqual((0, opened), (code, json.loads(again)), err)

        # The printed command launches the wave without a hand-written request.
        prepare = shlex.split(opened["prepare"])[2:]
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as launched:
            code = wave_driver.main(
                [
                    *(*prepare, "--install-command", "none"),
                    *("--records-root", str(self.records)),
                    *("--claude-catalogue", str(self.claude_catalogue)),
                ]
            )
        self.assertEqual(0, code, launched.getvalue())
        text = base.git(self.root, "show", f"HEAD:{opened['ledger']}")
        self.assertIn(
            "| attempt1-wave1 |", text.partition("## Internal dispatch cost")[2]
        )

    def test_files_somebody_else_left_stay_as_they_are(self) -> None:
        ledger = f"docs/cycle-state/{Path(self.plan).stem}-ledger-20261130-0101.md"
        table = round_close.LEDGER_TABLE
        theirs = {
            self.goal: "their goal\n",
            self.plan: "their plan\n",
            ledger.replace("-ledger-", "-stages-"): "their stages\n",
            ledger: f"# Ledger\n\n**Cycle plan:** `{self.plan}`\n\n{table}\n",
        }
        for path, text in theirs.items():
            with self.subTest(path=path):
                (self.root / path).parent.mkdir(parents=True, exist_ok=True)
                (self.root / path).write_text(text, encoding="utf-8")
                base.git(self.root, "add", "--", path)
                code, _out, err = self.open_cycle()
                self.assertEqual(1, code, err)
                self.assertEqual(
                    f"A  {path}", base.git(self.root, "status", "--porcelain")
                )
                self.assertEqual(text, (self.root / path).read_bytes().decode())
                # Only the index holds it now: nothing on disk warns of the loss.
                (self.root / path).unlink()
                self.assertEqual(1, self.open_cycle()[0])
                self.assertEqual(
                    text.strip(), base.git(self.root, "show", f":{path}").strip()
                )
                base.git(self.root, "rm", "-q", "-f", "--", path)

    def test_a_staged_version_of_the_guide_is_not_replaced(self) -> None:
        guide = self.root / self.guide
        committed = guide.read_bytes()
        guide.write_bytes(committed + b"\nstaged only\n")
        base.git(self.root, "add", "--", self.guide)
        guide.write_bytes(committed)
        code, _out, err = self.open_cycle()
        self.assertEqual(1, code)
        self.assertIn("the index holds another version", err)
        self.assertIn("staged only", base.git(self.root, "show", f":{self.guide}"))

    def test_a_plan_only_package_stays_plan_only(self) -> None:
        code, out, err = self.open_cycle("--plan-only")
        self.assertEqual((0, None), (code, json.loads(out)["prepare"]), err)
        code, again, err = self.open_cycle()
        self.assertEqual((0, json.loads(out)), (code, json.loads(again)), err)

    def test_open_cycle_reads_the_boundary_committed_at_head(self) -> None:
        code, out, err = self.open_cycle("--plan-only")
        self.assertEqual(
            (0, "missing"), (code, json.loads(out)["full_gate_boundary"]), err
        )
        path = self.root / FULL_GATE_BOUNDARY
        path.parent.mkdir(exist_ok=True)
        for contents, state in (
            ("{}", "malformed"),
            (
                json.dumps(
                    {
                        "schema": FULL_GATE_BOUNDARY_SCHEMA_V2,
                        "unread": ["docs/cycle-state/"],
                        "reason": "the fixture gate does not read the ledger",
                    }
                ),
                "declared",
            ),
        ):
            with self.subTest(state=state):
                path.write_text(contents, encoding="utf-8")
                base.git(self.root, "add", "--", FULL_GATE_BOUNDARY)
                base.git(self.root, "commit", "-q", "-m", state)
                code, out, err = self.open_cycle("--plan-only")
                self.assertEqual(
                    (0, state), (code, json.loads(out)["full_gate_boundary"]), err
                )

    def test_a_section_nobody_wrote_stops_the_package(self) -> None:
        for name in cycle_opening.JUDGED_SECTIONS:
            with self.subTest(section=name):
                self.draft.write_text(
                    re.sub(rf"(?ms)^## {name}\n.*?(?=^## |\Z)", f"## {name}\n\n", DRAFT)
                )
                code, _out, err = self.open_cycle()
                self.assertEqual(1, code)
                self.assertIn(f"empty or absent: {name}", err)
                self.assertEqual("", base.git(self.root, "status", "--porcelain"))

    def test_a_template_value_without_a_source_stops_the_package(self) -> None:
        with self.assertRaisesRegex(round_close.RoundCloseError, r"\{owner\}"):
            cycle_opening.filled("**Owner:** {owner}", {"name": "x"})

    def test_a_refused_or_stopped_call_starts_over_with_one_ledger(self) -> None:
        # A stray staged file is foreign to the package: the commit refuses it.
        (self.root / "stray.txt").write_text("stray\n", encoding="utf-8")
        base.git(self.root, "add", "stray.txt")
        code, _out, err = self.open_cycle("--plan-only")
        self.assertEqual(1, code)
        self.assertIn("stray.txt", err)
        again = shlex.split(str(untail(err.strip())[1]))
        self.assertEqual(["--goal-loop", "yes", "--plan-only"], again[-3:])
        self.assertEqual(self.head, base.git(self.root, "rev-parse", "HEAD"))
        base.git(self.root, "rm", "-q", "--cached", "-f", "stray.txt")
        (self.root / "stray.txt").unlink()
        self.assertEqual("", base.git(self.root, "status", "--porcelain"))
        with (
            patch.object(round_close, "run_step", side_effect=KeyboardInterrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            self.open_cycle()
        self.assertEqual("", base.git(self.root, "status", "--porcelain"))
        code, out, err = self.open_cycle()
        self.assertEqual(0, code, err)
        ledgers = list((self.root / "docs/cycle-state").glob("*-ledger-*.md"))
        self.assertEqual([self.root / json.loads(out)["ledger"]], ledgers)
        self.assertEqual("", base.git(self.root, "status", "--porcelain"))
        rows = cycle_fold.read_ledger(ledgers[0].read_bytes().decode(), "x").rows
        self.assertEqual(["0"], [row["Iter"] for row in rows])
