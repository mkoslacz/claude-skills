"""The orchestrator's half of closing a round is one tool, driven by a fixture.

`IMPL-1` and `IMPL-7` of the round-12 package. The close chain was a scratch script
rewritten every round and broke five times in one day, so the subject here is the
ordering and the refusals rather than any one command's output: writers integrate in
plan order with one integration capture, a failing step is named and commits nothing
after it, a step already in the tree is reported done, and the ledger observation's
digest and left/entered lists are computed from two real open sets rather than typed.
"""

from __future__ import annotations

import importlib.util
import hashlib
import io
import json
import re
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from collections.abc import Callable
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from functools import partial
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

from tests.artifact_layout import identity
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import round_close as subject
from tools.lifecycle_paths import physical_path
from tools import cycle_fold, report_preflight
from tools.refusal_route import next_step, untail
from tools import inner_redispatch as redispatch_routes, wave_driver


ROOT = Path(__file__).resolve().parents[1]
#: The tool a handover's route runs, at the toolkit's own resolved path.
ROUND_CLOSE_TOOL = ROOT / "tools" / "round_close.py"
RUNTIME_REFERENCE = ROOT / "references" / "runtime-execution.md"
ADMISSION_REFUSAL = (
    "expected exactly one reader-visible '## Protected independent admission' "
    "section, found 0"
)
FIRST_REPORT_REF = identity("docs/audits/first-report.md#OP-01")
SECOND_REPORT_REF = identity("docs/audits/second-report.md#OP-01")
REPORT_GUIDE_REF = identity("docs/impl-guides/guide.md")
REPORT_GOAL_REF = identity("docs/impl-guides/goal.md")
REPORT_FIRST_GUIDE_REF = identity("docs/impl-guides/first.md")

REPORT = """*fixture*

# Findings report {name}

## Findings

| ID | Severity | Location | Problem | Recommendation |
|----|----------|----------|---------|----------------|
| OP-01 | medium | src/a.py | a defect | fix it |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/{name}#OP-01` | a marker | `python3 -c "print(1)"` | absent |

## Handoff
- Source: `operator`
- Scope: `OP-01`
- State: `open`
- Evidence: `uncommitted`
- Next: `none`
"""

LEDGER = """# Iteration ledger — fixture

| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | \
exact entered(n) | exact target subset | Current guide | Round cost | Progress | \
Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|

## A prose section the appended row must never reach
"""

STAGE_OLDER_REF = identity("docs/impl-guides/older.md")
STAGE_CURRENT_REF = identity("docs/impl-guides/current.md")
STAGE_EXAMPLE_IMPL_REF = identity("docs/impl-guides/example-impl-report.md")
STAGE_REORDERED_REF = identity("docs/impl-guides/reordered.md")
STAGES = f"""# Stage table — fixture

| Lifecycle (guide) | impl | impl-verify | outcome-review |
|---|---|---|---|
| `{STAGE_OLDER_REF}` | done | done | done |

## A prose section the appended row must never reach
"""


def git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise AssertionError(f"git {arguments} {result.returncode}: {result.stderr}")
    return result.stdout.strip()


def drive(*argv: str) -> tuple[int, str, str]:
    """Run the shipped CLI, so the published invocation is what is measured."""

    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = subject.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def succeeds(case: unittest.TestCase, *argv: str) -> dict[str, Any]:
    code, out, err = drive(*argv)
    case.assertEqual(0, code, err)
    return dict(json.loads(out))


def head_successor(root: Path, report: str, successor: str) -> None:
    """The committed form of a previous-head correction, written by hand: the
    same attempt, its head restated as `none`."""
    text = (root / report).read_text()
    text = subject._HEAD_SOURCE_LINE.sub(r"\1, `none`", text)
    text = subject._HEAD_FIELD_LINE.sub(r"\1 `none`", text)
    (root / successor).write_text(
        text.rstrip("\n")
        + f"\n\n{subject.SUPERSEDED_HEADING}\n\nThis report supersedes `{report}` "
        "for the same delivery round and the same attempted card subset. It corrects "
        "only its previous verification-chain head.\n"
    )


def machine_refusal(*, admitted: bool = False, **arguments: Any) -> str:
    """What the phase machine, which every launch still asks, refuses here.

    `resume` prints the state of such a history and names no launch. A fixture whose
    reports carry a real admission passes ``admitted``.
    """
    with (
        nullcontext()
        if admitted
        else patch.object(subject, "validate_record_bytes", return_value=[])
    ):
        try:
            subject.resume_machine(**arguments)
        except ValueError as error:
            return f"round close blocked: {error}"
    raise AssertionError("the phase machine reads this history")


def refuses(case: unittest.TestCase, *argv: str) -> str:
    code, _, err = drive(*argv)
    case.assertEqual(1, code, err)
    return err


def tail(route: str | None = None) -> str:
    """The `Next:` tail `tools/round_close.py` appends to a refusal (`OP-03`)."""

    return f"; {next_step(route)}"


#: `wave_driver`'s tail on a wave-1 dispatch an earlier run already reserved.
RESERVED_TAIL = tail(
    wave_driver._driver(
        "close-round",
        1,
        "<the run id that reserved it>",
        "--workflow-dir <its Workflow directory>",
    )
)


#: The true `run_step`, captured before any test patches `subject.run_step` —
#: a fake gate still needs the real one to run the `git` calls around it.
ORIGINAL_RUN_STEP = subject.run_step


def _patched_gate(result_lines: list[str] | None = None, *, refuse: bool = False):
    """Fake only the `lifecycle_gate_dispatch.py` call; every other step is real.

    The real gate is heavy, external machinery this module does not own;
    faking it is how `report()`'s own ordering (validate, write, stage, gate,
    roll back on refusal) is tested without running it.
    """

    def fake(step: str, argv: list[str], *, cwd: Path | None = None) -> str:
        if any("lifecycle_gate_dispatch.py" in str(part) for part in argv):
            if refuse:
                raise subject.RoundCloseError("report/gate: exit 1: refused for test")
            return "\n".join(result_lines or ["chore: report", "a" * 40])
        return ORIGINAL_RUN_STEP(step, argv, cwd=cwd)

    return patch.object(subject, "run_step", side_effect=fake)


class GitFixture(unittest.TestCase):
    """One repository per test, with git available or the case skipped."""

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the round close drives real git")

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.root = self.directory / "repository"
        (self.root / "src").mkdir(parents=True)
        git(self.root, "init", "--quiet", "--initial-branch", "main")
        git(self.root, "config", "user.email", "close@example.com")
        git(self.root, "config", "user.name", "Close")

    def commit(self, message: str, *, first: bool = False) -> str:
        """Commit the tree; ``first`` drops the history a builder has rewritten."""
        if first:
            git(self.root, "update-ref", "-d", "HEAD")
        # A cost reservation commits itself, so a fixture commit may follow it empty.
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--allow-empty", "--message", message)
        return git(self.root, "rev-parse", "HEAD")


class RefusalRouteTailTests(unittest.TestCase):
    """OP-03: `tools/round_close.py` is swept, so its table declares it complete."""

    def test_removing_one_tail_names_that_site_in_the_complete_file(self) -> None:
        from tests import refusal_routes_round_close as table
        from tests.test_refusal_route_census import (
            prospective_rule_defects,
            raise_sites,
        )

        path = "tools/round_close.py"
        source = (ROOT / path).read_text(encoding="utf-8")
        tailed = '"integrate --wave must be a positive wave number"\n'
        untailed = source.replace(
            tailed + '            f"; {next_step(NEXT_INTEGRATE_WAVE)}"\n', tailed
        )
        tables = {path: (table.ROUTES, table.COMPLETE)}
        readings = []
        for text in (source, untailed):
            with tempfile.TemporaryDirectory() as directory:
                (Path(directory) / "tools").mkdir()
                (Path(directory) / path).write_text(text, encoding="utf-8")
                readings.append(prospective_rule_defects(Path(directory), tables))
                if text is untailed:
                    site = next(
                        site.line
                        for site in raise_sites(Path(directory))[path]
                        if site.message.startswith("integrate --wave must be")
                    )
        self.assertEqual(
            (True, [], [f"{path}:{site}: unswept in a COMPLETE file"]),
            (table.COMPLETE, *readings),
        )


class RoundCloseIntegrateTests(GitFixture):
    """IMPL-1: the wave integrates in plan order, or the failing step is named."""

    def setUp(self) -> None:
        super().setUp()
        for name in ("a.py", "b.py"):
            (self.root / "src" / name).write_text(f"# {name}\n", encoding="utf-8")
        self.base = self.commit("fixture base")
        self.writers = tuple(
            self.produce(f"writer-{index}", name, f"# {name} from writer {index}\n")
            for index, name in enumerate(("a.py", "b.py"), start=1)
        )
        self.message = self.directory / "integration-message.txt"
        self.message.write_text("chore: the round's integration\n", encoding="utf-8")

    def produce(self, branch: str, name: str, body: str) -> str:
        """One writer's producing commit, left reachable but off the main line."""

        git(self.root, "switch", "--quiet", "--create", branch, self.base)
        (self.root / "src" / name).write_text(body, encoding="utf-8")
        producing = self.commit(f"feat: {branch} produced {name}")
        git(self.root, "switch", "--quiet", "main")
        return producing

    def arguments(self, *extra: str) -> tuple[str, ...]:
        return (
            "integrate",
            "--root",
            str(self.root),
            "--base",
            self.base,
            *(argument for writer in self.writers for argument in ("--writer", writer)),
            *extra,
        )

    def test_a_two_writer_wave_integrates_in_order_with_one_integration_capture(
        self,
    ) -> None:
        picks = succeeds(self, *self.arguments())
        self.assertEqual(
            ["picked", "picked"], [step["state"] for step in picks["steps"]]
        )
        # The integrator's own bytes are staged only once every writer is in, which
        # is why the picks run on a clean checkout and this second pass commits.
        (self.root / "src" / "c.py").write_text("# integrator\n", encoding="utf-8")
        git(self.root, "add", "--all", "--")
        capture = self.directory / "integration-capture.json"
        result = succeeds(
            self,
            *self.arguments(
                "--message-file",
                str(self.message),
                "--capture-output",
                str(capture),
                "--wave",
                "1",
            ),
        )
        subjects = git(
            self.root, "log", "--format=%s", f"{self.base}..HEAD"
        ).splitlines()
        self.assertEqual(
            [
                "chore: the round's integration",
                "feat: writer-2 produced b.py",
                "feat: writer-1 produced a.py",
            ],
            subjects,
            "the writers must land in the order they were passed, integrator last",
        )
        self.assertEqual(
            ["done", "done", "committed", "captured"],
            [step["state"] for step in result["steps"]],
        )
        self.assertEqual(
            result["integration_commit"], git(self.root, "rev-parse", "HEAD")
        )
        self.assertTrue(capture.exists(), "the integration capture must be retained")
        observed_head = json.loads(capture.read_text())["observed_head"]
        self.assertEqual(
            f"orchestrator:integration-w1-{observed_head[:12]}",
            json.loads(capture.read_text())["owner"],
        )

    def test_a_committed_reservation_stays_below_the_writer_cherry_picks(self) -> None:
        # CR-04: the reservation is a commit the wave base contains, so writer
        # picks run on a clean index and nothing is pending or restaged.
        from tools import inner_redispatch

        guide = self.root / "guide.md"
        guide.write_text(
            "**Start profile:** default\n\n## Execution plan\n\n"
            "**Internal redispatch limit:** 1\n\n### Guide execution wave 1\n"
            "- **Agent 1 — Workstream A: writer** — IMPL-1 — files: `src/a.py` — complexity: M — reasoning: high\n"
        )
        ledger = self.root / "execution.md"
        ledger.write_text("# Execution for `guide.md`\n")
        self.commit("existing execution record")
        self.base = inner_redispatch.admit(
            root=self.root,
            guide=guide,
            wave=1,
            agents=["Agent 1"],
            request={
                "record": "execution.md",
                "feedback": "initial",
                "kind": "planned",
                "cycle": 0,
                "dispatch": "writer-batch",
            },
        )["commit"]
        self.assertEqual(self.base, git(self.root, "rev-parse", "HEAD"))
        self.writers = (self.produce("cost-writer", "a.py", "# paid writer\n"),)
        reserved = ledger.read_bytes()
        result = succeeds(self, *self.arguments())
        self.assertEqual(result["steps"][0]["state"], "picked")
        self.assertEqual((self.root / "src/a.py").read_text(), "# paid writer\n")
        self.assertEqual(ledger.read_bytes(), reserved)
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assertEqual(self.base, git(self.root, "rev-parse", "HEAD~1"))
        self.assertEqual(
            len(inner_redispatch._rows(git(self.root, "show", "HEAD:execution.md"))), 1
        )

    def test_a_completed_step_is_reported_done_and_never_repeated(self) -> None:
        capture = self.directory / "integration-capture.json"
        first = succeeds(
            self,
            *self.arguments(
                "--message-file", str(self.message), "--capture-output", str(capture)
            ),
        )
        head = git(self.root, "rev-parse", "HEAD")
        second = succeeds(
            self,
            *self.arguments(
                "--message-file", str(self.message), "--capture-output", str(capture)
            ),
        )
        self.assertEqual(
            ["done", "done", "done", "done"],
            [step["state"] for step in second["steps"]],
        )
        self.assertEqual(head, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(first["head"], second["head"])
        # Nothing was committed on the second pass, so the round has no integration
        # commit of its own to report a second time.
        self.assertIsNone(second["integration_commit"])

    def test_a_failing_step_is_named_and_no_integration_commit_follows_it(self) -> None:
        colliding = self.produce("writer-3", "a.py", "# a.py from a third writer\n")
        capture = self.directory / "integration-capture.json"
        error = refuses(
            self,
            "integrate",
            "--root",
            str(self.root),
            "--base",
            self.base,
            "--writer",
            self.writers[0],
            "--writer",
            colliding,
            "--message-file",
            str(self.message),
            "--capture-output",
            str(capture),
        )
        self.assertIn(f"integrate/cherry-pick {colliding}", error)
        self.assertNotIn(
            "chore: the round's integration",
            git(self.root, "log", "--format=%s", f"{self.base}..HEAD"),
            "a refused step must not be followed by the integration commit",
        )
        self.assertFalse(capture.exists(), "a refused round takes no capture")

    def test_a_commit_that_landed_between_cutting_and_integrating_is_preserved(
        self,
    ) -> None:
        (self.root / "docs.md").write_text(
            "# unrelated documentation\n", encoding="utf-8"
        )
        self.commit("unrelated documentation change")
        result = succeeds(self, *self.arguments())
        self.assertEqual(
            ["picked", "picked"], [step["state"] for step in result["steps"]]
        )
        self.assertEqual(
            "# unrelated documentation\n", (self.root / "docs.md").read_text()
        )
        self.assertEqual(result["head"], git(self.root, "rev-parse", "HEAD"))

    def test_a_second_run_picks_onto_a_partial_close_without_after_close(self) -> None:
        succeeds(
            self,
            "integrate",
            "--root",
            str(self.root),
            "--base",
            self.base,
            "--writer",
            self.writers[0],
        )
        second = succeeds(
            self,
            "integrate",
            "--root",
            str(self.root),
            "--base",
            self.base,
            "--writer",
            self.writers[1],
        )

        self.assertEqual("picked", second["steps"][0]["state"])
        self.assertEqual(second["head"], git(self.root, "rev-parse", "HEAD"))

    def test_an_out_of_band_commit_after_a_partial_close_is_preserved(self) -> None:
        succeeds(
            self,
            "integrate",
            "--root",
            str(self.root),
            "--base",
            self.base,
            "--writer",
            self.writers[0],
        )
        (self.root / "docs.md").write_text(
            "unrelated documentation\n", encoding="utf-8"
        )
        self.commit("out-of-band documentation commit")

        result = succeeds(
            self,
            "integrate",
            "--root",
            str(self.root),
            "--base",
            self.base,
            "--writer",
            self.writers[1],
        )
        self.assertEqual("picked", result["steps"][0]["state"])
        self.assertEqual(
            "unrelated documentation\n", (self.root / "docs.md").read_text()
        )
        self.assertEqual(result["head"], git(self.root, "rev-parse", "HEAD"))

    def test_head_that_does_not_contain_the_wave_base_refuses(
        self,
    ) -> None:
        git(self.root, "switch", "--orphan", "unrelated-history")
        (self.root / "unrelated.txt").write_text("unrelated\n", encoding="utf-8")
        unrelated_head = self.commit("unrelated root")
        error = refuses(
            self,
            "integrate",
            "--root",
            str(self.root),
            "--base",
            self.base,
            "--writer",
            self.writers[0],
        )
        self.assertIn("does not contain the wave base", error)
        self.assertEqual(unrelated_head, git(self.root, "rev-parse", "HEAD"))

    def test_after_close_is_an_unknown_integrate_option(self) -> None:
        with redirect_stderr(io.StringIO()) as captured, self.assertRaises(SystemExit):
            subject._parser().parse_args(
                [
                    "integrate",
                    "--root",
                    str(self.root),
                    "--base",
                    self.base,
                    "--writer",
                    self.writers[0],
                    "--after-close",
                    "earlier.json",
                ]
            )
        self.assertIn("unrecognized arguments: --after-close", captured.getvalue())

    def test_a_dirty_checkout_refuses_while_writer_commits_are_still_pending(
        self,
    ) -> None:
        (self.root / "src" / "c.py").write_text("# integrator\n", encoding="utf-8")
        git(self.root, "add", "--all", "--")
        self.assertIn("integrate/dirty", refuses(self, *self.arguments()))

    def test_a_stale_capture_file_is_reported_done_rather_than_overwritten(
        self,
    ) -> None:
        capture = self.directory / "integration-capture.json"
        succeeds(self, *self.arguments("--capture-output", str(capture)))
        first = capture.read_text(encoding="utf-8")
        self.assertIn("orchestrator:integration", first)
        # A pre-existing file is reported done, never rewritten: the stale-capture
        # failure this tool exists to stop is a second write onto the first one.
        result = succeeds(self, *self.arguments("--capture-output", str(capture)))
        self.assertEqual("done", result["steps"][-1]["state"])
        self.assertEqual(first, capture.read_text(encoding="utf-8"))

    PLAN = "docs/impl-guides/review-cycle-direct-change-20261009-1137.md"
    FAILURES = (
        "docs/cycle-state/review-cycle-direct-change-20261009-1137-failures-"
        "20261009-1138.md"
    )
    DECISIONS = (
        "docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-"
        "20261009-1138.md"
    )
    #: Named by another plan's stem while its own Cycle plan line names `PLAN`.
    FOREIGN = (
        "docs/cycle-state/review-cycle-direct-change-20261008-2231-failures-"
        "20261009-1138.md"
    )
    #: Register-shaped, but below the registers' own directory.
    NESTED = (
        "docs/cycle-state/evidence/review-cycle-direct-change-20261009-1137-"
        "failures-20261009-1138.md"
    )
    FAILURE_TABLE = (
        "| # | Guard | Property | Reading | Artifact |\n|---|---|---|---|---|\n"
    )
    DECISION_ROW = "| D-01 | gate | question | default | re-test | queued |\n"
    LATER_DECISION = "| D-02 | gate | another question | default | re-test | queued |\n"

    def with_registers(self) -> None:
        """The cycle's own registers, in the wave base the writers are cut from."""
        tables = {
            self.FAILURES: self.FAILURE_TABLE,
            self.FOREIGN: self.FAILURE_TABLE,
            self.NESTED: self.FAILURE_TABLE,
            self.DECISIONS: "| # | Gate | Question | Default | Re-test | Status |\n"
            "|---|---|---|---|---|---|\n" + self.DECISION_ROW,
        }
        for path, text in (
            (self.PLAN, "# Cycle plan\n"),
            *(
                (
                    register,
                    f"# Register\n\n**Cycle plan:** `{self.PLAN}`\n\n{table}\n"
                    "Prose after the table stays where it is.\n",
                )
                for register, table in tables.items()
            ),
        ):
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text, encoding="utf-8")
        self.base = self.commit("the cycle's registers")
        self.writers = tuple(
            self.produce(f"register-writer-{index}", name, f"# {name} beside a row\n")
            for index, name in enumerate(("a.py", "b.py"), start=1)
        )

    def append_to(self, path: str, after: str, row: str) -> str:
        register = self.root / path
        text = register.read_text(encoding="utf-8").replace(after, after + row, 1)
        register.write_text(text, encoding="utf-8")
        return text

    def test_an_appended_failure_register_row_survives_the_writer_picks(self) -> None:
        # OP-18: continuous mode writes a failure row when it is observed, mid-wave.
        self.with_registers()
        appended = self.append_to(
            self.FAILURES,
            self.FAILURE_TABLE,
            "| F-01 | a guard | its property | the reading | `abc1234` |\n",
        )
        result = succeeds(self, *self.arguments())
        self.assertEqual(
            ["picked", "picked"], [step["state"] for step in result["steps"]]
        )
        self.assertEqual(
            appended, (self.root / self.FAILURES).read_text(encoding="utf-8")
        )
        self.assertEqual(
            self.FAILURES, git(self.root, "diff", "--cached", "--name-only")
        )
        self.assertEqual(appended.strip(), git(self.root, "show", f":{self.FAILURES}"))

    def test_an_appended_decision_register_row_is_restaged_after_the_picks(
        self,
    ) -> None:
        self.with_registers()
        appended = self.append_to(
            self.DECISIONS, self.DECISION_ROW, self.LATER_DECISION
        )
        git(self.root, "add", "--", self.DECISIONS)
        result = succeeds(self, *self.arguments())
        self.assertEqual(
            ["picked", "picked"], [step["state"] for step in result["steps"]]
        )
        self.assertEqual(
            [
                "feat: register-writer-2 produced b.py",
                "feat: register-writer-1 produced a.py",
            ],
            git(self.root, "log", "--format=%s", f"{self.base}..HEAD").splitlines(),
        )
        self.assertEqual(appended.strip(), git(self.root, "show", f":{self.DECISIONS}"))
        self.assertEqual(
            (self.DECISIONS, ""),
            (
                git(self.root, "diff", "--cached", "--name-only"),
                git(self.root, "diff", "--name-only"),
            ),
        )

    def test_a_rewritten_register_row_or_any_other_dirty_path_refuses_by_name(
        self,
    ) -> None:
        self.with_registers()
        decisions = (self.root / self.DECISIONS).read_text(encoding="utf-8")
        foreign = (self.root / self.FOREIGN).read_text(encoding="utf-8")
        row = "| F-01 | guard | property | reading | x |\n"
        cases = (
            (
                "rewritten",
                self.DECISIONS,
                decisions.replace("| queued |", "| answered |"),
            ),
            (
                "inserted before a row",
                self.DECISIONS,
                decisions.replace(
                    self.DECISION_ROW, self.LATER_DECISION + self.DECISION_ROW
                ),
            ),
            (
                "another plan's stem",
                self.FOREIGN,
                foreign.replace(self.FAILURE_TABLE, self.FAILURE_TABLE + row),
            ),
            (
                "below the registers' directory",
                self.NESTED,
                foreign.replace(self.FAILURE_TABLE, self.FAILURE_TABLE + row),
            ),
            ("other path", "src/c.py", "# integrator\n"),
        )
        for name, path, text in cases:
            with self.subTest(case=name):
                target = self.root / path
                target.write_text(text, encoding="utf-8")
                error = refuses(self, *self.arguments())
                self.assertEqual(
                    "round close blocked: integrate/dirty: only rows appended to the "
                    "cycle's own registers may be pending while writer commits are "
                    f"picked ({path}){tail(subject.NEXT_GAP_COMMIT)}\n",
                    error,
                )
                self.assertEqual(self.base, git(self.root, "rev-parse", "HEAD"))
                if path == "src/c.py":
                    target.unlink()
                else:
                    git(self.root, "checkout", "--", path)
                self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_a_dirty_integrator_path_is_routed_to_a_gap_commit_adopted_at_launch_verify(
        self,
    ) -> None:
        # OP-03/OP-07: the refusal ends with the working route, a gap commit
        # adopted path by path at `launch-verify`, never "stage ... afterwards".
        self.with_registers()
        (self.root / "src/c.py").write_text("# integrator\n", encoding="utf-8")
        error = refuses(self, *self.arguments())
        self.assertEqual(
            (
                "--integration-path P --integration-repair 'P=… <sha7>'",
                f"{subject.NEXT_GAP_COMMIT}\n",
            ),
            (
                error.rpartition(" launch-verify with ")[2].rstrip("\n"),
                error.rpartition("; Next: ")[2],
            ),
        )

    def test_declared_pending_integration_paths_land_in_the_integration_commit(
        self,
    ) -> None:
        paths = ("src/c.py", "src/d.py")
        contents = {path: f"# integrator {path}\n" for path in paths}
        for path, content in contents.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        result = succeeds(
            self,
            *self.arguments(
                "--integration-path",
                paths[0],
                "--integration-path",
                paths[1],
                "--integration-path",
                "src/absent.py",
                "--message-file",
                str(self.message),
            ),
        )
        self.assertEqual(
            [
                "chore: the round's integration",
                "feat: writer-2 produced b.py",
                "feat: writer-1 produced a.py",
            ],
            git(self.root, "log", "--format=%s", f"{self.base}..HEAD").splitlines(),
        )
        self.assertEqual(
            [contents[path].strip() for path in paths],
            [
                git(self.root, "show", f"{result['integration_commit']}:{path}")
                for path in paths
            ],
        )
        self.assertFalse((self.root / "src/absent.py").exists())

    def test_a_pending_integration_path_a_writer_touches_is_refused(self) -> None:
        path = "src/a.py"
        (self.root / path).write_text("# integrator edit\n", encoding="utf-8")
        git(self.root, "add", "--", path)
        self.assertEqual(
            f"round close blocked: integrate/records: writer {self.writers[0]} "
            f"touches the pending record {path}{tail(subject.NEXT_COMMIT_THEN_INTEGRATE)}\n",
            refuses(
                self,
                *self.arguments("--integration-path", path),
            ),
        )
        self.assertEqual(self.base, git(self.root, "rev-parse", "HEAD"))

    def test_a_writer_touching_an_appended_register_refuses_by_name(self) -> None:
        # The cost rows' proof holds for a register: no writer commit touches it.
        self.with_registers()
        git(self.root, "switch", "--quiet", "--create", "register-toucher", self.base)
        self.append_to(
            self.FAILURES, self.FAILURE_TABLE, "| F-09 | a | writer's | own | row |\n"
        )
        toucher = self.commit("feat: a writer that edits the register")
        git(self.root, "switch", "--quiet", "main")
        self.writers = (toucher,)
        appended = self.append_to(
            self.FAILURES,
            self.FAILURE_TABLE,
            "| F-01 | guard | property | reading | x |\n",
        )
        self.assertEqual(
            f"round close blocked: integrate/records: writer {toucher} touches the "
            f"pending record {self.FAILURES}"
            f"{tail(subject.NEXT_COMMIT_THEN_INTEGRATE)}\n",
            refuses(self, *self.arguments()),
        )
        self.assertEqual(self.base, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(
            appended, (self.root / self.FAILURES).read_text(encoding="utf-8")
        )

    def test_each_waves_integration_capture_defaults_to_a_wave_qualified_owner(
        self,
    ) -> None:
        # OP-21: a round takes one integration capture per wave.
        default = self.directory / "wave-2-capture.json"
        result = succeeds(
            self, *self.arguments("--wave", "2", "--capture-output", str(default))
        )
        observed_head = json.loads(default.read_text())["observed_head"]
        self.assertEqual(
            (
                f"orchestrator:integration-w2-{observed_head[:12]}",
                f"orchestrator:integration-w2-{observed_head[:12]}",
            ),
            (json.loads(default.read_text())["owner"], result["steps"][-1]["owner"]),
        )
        explicit = self.directory / "explicit-capture.json"
        succeeds(
            self,
            *self.arguments(
                "--wave",
                "2",
                "--integration-owner",
                "orchestrator:integration-final",
                "--capture-output",
                str(explicit),
            ),
        )
        self.assertEqual(
            "orchestrator:integration-final", json.loads(explicit.read_text())["owner"]
        )
        with self.assertRaisesRegex(subject.RoundCloseError, "integration owner"):
            subject._require_capture_owner("orchestrator:integration-w2-0123456789ab")
        self.assertEqual(
            "round close blocked: integrate --wave must be a positive wave number"
            f"{tail(subject.NEXT_INTEGRATE_WAVE)}\n",
            refuses(self, *self.arguments("--wave", "0")),
        )

    def test_base_anchored_capture_covers_orchestrator_and_writers_once(self) -> None:
        lifecycle_path = "docs/impl-guides/between-waves.md"
        lifecycle = self.root / lifecycle_path
        lifecycle.parent.mkdir(parents=True, exist_ok=True)
        lifecycle.write_text("# Lifecycle update\n", encoding="utf-8")
        orchestrator_commit = self.commit("lifecycle update")
        capture = self.directory / "integration-capture.json"
        arguments = self.arguments(
            "--wave",
            "1",
            "--capture-base",
            self.base,
            "--capture-output",
            str(capture),
        )

        result = succeeds(self, *arguments)

        captured = json.loads(capture.read_text(encoding="utf-8"))
        self.assertEqual(self.base, captured["expected_base"])
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), captured["observed_head"])
        self.assertIn(
            orchestrator_commit,
            git(
                self.root, "rev-list", f"{self.base}..{captured['observed_head']}"
            ).split(),
        )
        self.assertTrue(
            {lifecycle_path, "src/a.py", "src/b.py"}.issubset(
                captured["produced_entries"]
            )
        )
        self.assertEqual([capture], list(self.directory.glob("*capture*.json")))
        self.assertIsNotNone(result["capture"])

        first_bytes = capture.read_bytes()
        rerun = succeeds(self, *arguments)

        self.assertEqual(first_bytes, capture.read_bytes())
        self.assertIsNone(rerun["capture"])
        self.assertEqual([capture], list(self.directory.glob("*capture*.json")))

    def agent_capture(self, base: str, agent: str) -> dict[str, Any]:
        """A Codex writer's capture of the integrated checkout, as `collect` reads it."""
        from tools import round_evidence

        token = agent.replace(" ", "-")
        native = self.directory / f"{token}.jsonl"
        native.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": "2026-10-09T10:00:00Z",
                        "payload": {"session_id": f"writer:{token}"},
                    },
                    {"type": "event_msg", "payload": {"type": "task_complete"}},
                )
            ),
            encoding="utf-8",
        )
        return round_evidence.capture(
            self.root, base, agent=agent, runtime="codex", record=native
        )

    def test_default_integration_captures_of_two_waves_merge_into_one_admission(
        self,
    ) -> None:
        from tools import round_evidence

        guide = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: first** — IMPL-1 — files: `src/a.py`, "
            "`src/b.py` — complexity: M — reasoning: high\n\n"
            "### Guide execution wave 2 (after wave 1)\n"
            "- **Agent 2 — Workstream B: second** — IMPL-2 — files: `src/a.py` — "
            "complexity: M — reasoning: high\n"
        )
        empty = self.record_only("record-writer", self.base)
        self.writers = (self.writers[0], empty, self.writers[1])
        waves: list[tuple[int, dict[str, Any], dict[str, Any], str]] = []
        for wave, picks in (
            (1, ["picked", "empty (record-only)", "picked"]),
            (2, ["picked"]),
        ):
            if wave == 2:
                self.base = git(self.root, "rev-parse", "HEAD")
                self.writers = (
                    self.produce("wave-2-writer", "a.py", "# a.py from wave 2\n"),
                )
            capture = self.directory / f"wave-{wave}-integration.json"
            result = succeeds(
                self,
                *self.arguments("--wave", str(wave), "--capture-output", str(capture)),
            )
            self.assertEqual(picks, [step["state"] for step in result["steps"][:-1]])
            integration = json.loads(capture.read_text(encoding="utf-8"))
            writer = self.agent_capture(self.base, f"Agent {wave}")
            waves.append(
                (wave, writer, integration, git(self.root, "rev-parse", "HEAD"))
            )
        head = waves[-1][3]

        def admission(owner: str | None) -> dict[str, Any]:
            return round_evidence.admitted_probe(
                self.root,
                [
                    round_evidence.generate_round(
                        self.root,
                        guide,
                        wave,
                        [
                            writer,
                            {**integration, "owner": owner or integration["owner"]},
                        ],
                        wave_head,
                    )
                    for wave, writer, integration, wave_head in waves
                ],
                head,
                required_cards=["IMPL-1", "IMPL-2"],
            )

        self.assertEqual(
            sorted(
                f"orchestrator:integration-w{wave}-{integration['observed_head'][:12]}"
                for wave, _writer, integration, _wave_head in waves
            ),
            sorted(
                row["owner"]
                for row in admission(None)["writers"]
                if row["owner"].startswith("orchestrator:")
            ),
        )
        # One owner shared by every wave is what the merged admission refused.
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "admitted by more than one collection"
        ):
            admission(subject.INTEGRATION_CAPTURE_OWNER)

    def record_only(self, branch: str, parent: str) -> str:
        """A writer's empty record-only commit (`OP-22`)."""
        git(self.root, "switch", "--quiet", "--create", branch, parent)
        git(self.root, "commit", "--quiet", "--allow-empty", "--message", branch)
        commit = git(self.root, "rev-parse", "HEAD")
        git(self.root, "switch", "--quiet", "main")
        return commit

    def test_an_empty_record_only_writer_commit_is_reported_without_a_pick(
        self,
    ) -> None:
        empty = self.record_only("record-writer", self.base)
        self.writers = (self.writers[0], empty, self.writers[1])
        result = succeeds(self, *self.arguments())
        self.assertEqual(
            ["picked", "empty (record-only)", "picked"],
            [step["state"] for step in result["steps"]],
        )
        self.assertFalse((self.root / ".git" / "CHERRY_PICK_HEAD").exists())
        self.assertEqual(
            2, len(git(self.root, "rev-list", f"{self.base}..HEAD").splitlines())
        )
        self.assertEqual(
            ["done", "empty (record-only)", "done"],
            [step["state"] for step in succeeds(self, *self.arguments())["steps"]],
        )

    def test_a_writer_descending_from_an_unpicked_empty_commit_counts_as_applied(
        self,
    ) -> None:
        empty = self.record_only("record-writer", self.base)
        git(self.root, "switch", "--quiet", "--create", "descendant", empty)
        (self.root / "src" / "a.py").write_text(
            "# a.py after a record\n", encoding="utf-8"
        )
        descendant = self.commit("feat: a writer after the record-only commit")
        git(self.root, "switch", "--quiet", "main")
        self.writers = (descendant,)
        self.assertEqual(
            "picked", succeeds(self, *self.arguments())["steps"][0]["state"]
        )
        head = git(self.root, "rev-parse", "HEAD")
        self.assertTrue(subject._already_applied(self.root, descendant, head))
        (self.root / "src" / "c.py").write_text("# integrator\n", encoding="utf-8")
        git(self.root, "add", "--all", "--")
        result = succeeds(self, *self.arguments("--message-file", str(self.message)))
        self.assertEqual(
            ["done", "committed"], [step["state"] for step in result["steps"]]
        )


def last_stage(register: Path) -> list[str]:
    lines = register.read_text().splitlines()
    return subject._register_rows(lines, subject.STAGE_HEADER, step="test")[2][-1][1]


def newest_row(register: Path) -> dict[str, str]:
    ledger = subject._checked_ledger(register.read_text(), "test", "Progress")
    return dict(ledger.rows[-1])


class RoundCloseObserveTests(GitFixture):
    """IMPL-1: the ledger row's digest and its left and entered lists are computed."""

    def setUp(self) -> None:
        super().setUp()
        (self.root / "docs/audits").mkdir(parents=True)
        self.write_report("first-report.md")
        self.commit("one open finding")
        self.ledger = self.root / "ledger.md"
        self.ledger.write_text(LEDGER, encoding="utf-8")
        # These arithmetic/register fixtures intentionally have no delivery guide.
        # The row the state computes is exercised with committed histories in
        # test_observation_targets; here the state is a settled stand-in.
        guide = "docs/impl-guides/guide.md"

        class Reading:
            """The open set as the state reads it, at each call anew."""

            facts = None

            @property
            def opened(_self) -> frozenset[str]:
                return frozenset(subject.open_refs(self.root))

        state = SimpleNamespace(
            cycle=Reading(),
            contradictions=(),
            running=False,
            ledger=SimpleNamespace(spent=lambda index: 1),
            completed=0,
            window=2,
            bound=1,
            phase="verify",
            stop=None,
            guide=SimpleNamespace(ref=identity(guide), path=guide),
            open_targets=frozenset(),
            settled=True,
            owed=(),
            line="complete",
        )
        for name, stand_in in (
            ("cycle_state", state),
            ("_check_first_observation", None),
        ):
            patcher = patch.object(subject, name, return_value=stand_in)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write_report(self, name: str) -> None:
        (self.root / "docs/audits" / name).write_text(
            REPORT.format(name=name), encoding="utf-8"
        )

    def observe(self, iteration: int, *extra: str) -> dict[str, Any]:
        return succeeds(self, *self.observe_argv(iteration, *extra))

    def observe_argv(self, iteration: int, *extra: str) -> tuple[str, ...]:
        return (
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.ledger),
            "--iter",
            str(iteration),
            "--delivery-round",
            str(iteration),
            "--phase",
            "verify",
            "--guide",
            "docs/impl-guides/guide.md",
            "--target-subset",
            "docs/audits/first-report.md#OP-01",
            "--round-cost",
            "one agent",
            "--progress",
            "measured",
            "--gate",
            "none fired",
            "--terminator",
            "none",
            *extra,
        )

    def test_a_predecessor_this_ledger_never_recorded_is_refused(self) -> None:
        # Another cycle's snapshot, or any set this ledger did not observe at
        # O(n-1), would turn the next left/entered into a reading of that set.
        first = self.observe(0)
        foreign = self.directory / "another-cycle-open-refs-0.json"
        foreign.write_text(
            json.dumps({"refs": [identity("docs/audits/elsewhere.md#OP-09")]}),
            encoding="utf-8",
        )
        self.write_report("second-report.md")
        self.commit("one finding enters")
        held = subject.open_set_digest(
            frozenset({identity("docs/audits/elsewhere.md#OP-09")})
        )
        self.assertEqual(
            "round close blocked: observe/previous: "
            f"`{foreign}` holds `{held}` · 1, but this ledger's O(0) is "
            f"`{first['digest']}` · 1; pass the snapshot that observation retained"
            f"{tail(subject.NEXT_OBSERVE)}\n",
            refuses(self, *self.observe_argv(1, "--previous", str(foreign))),
        )
        second = self.observe(1, "--previous", first["snapshot"])
        self.assertEqual([SECOND_REPORT_REF], second["entered"])

    def test_a_ledger_that_cannot_answer_for_its_predecessor_is_refused(self) -> None:
        first = self.observe(0)
        text = self.ledger.read_text(encoding="utf-8")
        row = next(line for line in text.splitlines() if line.startswith("| 0 |"))
        cut = text.replace(row, "| 0 | 0 | verify |", 1)
        cases = (
            (
                text.replace("| O(n) digest + cardinality |", "| O(n) |", 1),
                f"observe/previous: {self.ledger} has no single "
                "`O(n) digest + cardinality` column, so no predecessor can be "
                "checked against it",
            ),
            (
                cut,
                "observe/ledger: "
                + "; ".join(cycle_fold.read_ledger(cut, str(self.ledger)).faults),
            ),
        )
        for damaged, detail in cases:
            with self.subTest(detail=detail):
                self.ledger.write_text(damaged, encoding="utf-8")
                self.assertEqual(
                    f"round close blocked: {detail}{tail()}\n",
                    refuses(
                        self, *self.observe_argv(1, "--previous", first["snapshot"])
                    ),
                )
                self.assertEqual(damaged, self.ledger.read_text(encoding="utf-8"))

    def test_a_retained_snapshot_never_stands_in_for_another_set(self) -> None:
        first = self.observe(0)
        self.write_report("second-report.md")
        self.commit("the open set moves after O(0) was retained")
        self.assertEqual(
            "round close blocked: observe/snapshot: "
            f"`{first['snapshot']}` already retains another open set "
            f"(`{first['digest']}`); an observation never rewrites one"
            f"{tail(subject.NEXT_OBSERVE)}\n",
            refuses(self, *self.observe_argv(0)),
        )

    def test_alias_only_snapshot_change_has_no_open_set_movement(self) -> None:
        first = self.observe(0)
        previous = self.directory / "physical-observation.json"
        previous.write_text(
            json.dumps(
                {
                    "refs": [
                        ref.replace("docs/", "docs/plumbrule/", 1)
                        for ref in first["refs"]
                    ]
                }
            )
        )
        second = self.observe(1, "--previous", str(previous))
        self.assertEqual(
            ([], [], 1, first["digest"]),
            (
                second["left"],
                second["entered"],
                second["cardinality"],
                second["digest"],
            ),
        )

    def test_two_open_sets_give_the_digest_and_the_left_and_entered_lists(self) -> None:
        first = self.observe(0)
        self.assertEqual([FIRST_REPORT_REF], first["refs"])
        self.assertEqual(1, first["cardinality"])
        self.assertEqual([], first["left"])
        self.assertEqual([], first["entered"])
        self.assertEqual(
            subject.open_set_digest(first["refs"]),
            first["digest"],
            "the ledger's digest is the sorted open set's own sha256",
        )

        previous = self.directory / "observation-0.json"
        previous.write_text(json.dumps(first), encoding="utf-8")
        self.write_report("second-report.md")
        (self.root / "docs/audits" / "first-report.md").unlink()
        self.commit("one finding leaves, another enters")

        second = self.observe(1, "--previous", str(previous))
        self.assertEqual([FIRST_REPORT_REF], second["left"])
        self.assertEqual([SECOND_REPORT_REF], second["entered"])
        self.assertEqual(1, second["previous_cardinality"])
        self.assertNotEqual(first["digest"], second["digest"])

        rows = [
            line
            for line in self.ledger.read_text(encoding="utf-8").splitlines()
            if line.startswith(("| 0 |", "| 1 |"))
        ]
        self.assertEqual(2, len(rows), rows)
        self.assertIn("— (first observation)", rows[0])
        # OP-02: that cell belongs to iteration 0 and to no other row. A later
        # iteration carrying it is an unmeasured movement wearing the first
        # observation's clothes, which is what the refusal below now stops.
        self.assertNotIn("— (first observation)", rows[1])
        self.assertEqual(
            rows[:1],
            [
                line
                for line in self.ledger.read_text(encoding="utf-8").splitlines()
                if "— (first observation)" in line
            ],
            "only iteration 0's row may carry the first-observation cells",
        )
        # Left, and no typed target: the target cell is the state's.
        self.assertEqual(1, rows[1].count(f"`{FIRST_REPORT_REF}`"), rows[1])
        self.assertTrue(
            self.ledger.read_text(encoding="utf-8").index("| 1 |")
            < self.ledger.read_text(encoding="utf-8").index("## A prose section"),
            "the row belongs inside the table, never after the register's prose",
        )

    def test_an_observation_already_written_for_that_iteration_is_reported_done(
        self,
    ) -> None:
        self.observe(0)
        again = self.observe(0)
        self.assertEqual("done", again["ledger"]["state"])
        self.assertEqual(
            1,
            self.ledger.read_text(encoding="utf-8").count("| 0 |"),
            "an observation is written once, never twice",
        )

    def test_a_later_iteration_without_a_predecessor_refuses_and_writes_no_row(
        self,
    ) -> None:
        """OP-02: the missing measurement is a refusal, never a first-observation
        cell. `— (first observation)` is iteration 0's own legitimate cell, so an
        iteration that substitutes it for an unmeasured movement is indistinguishable
        from the cycle's real start — in the two cells the stall terminator reads."""

        before = self.ledger.read_text(encoding="utf-8")
        error = refuses(
            self,
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.ledger),
            "--iter",
            "15",
            "--delivery-round",
            "15",
            "--phase",
            "verify",
            "--guide",
            "docs/impl-guides/guide.md",
            "--round-cost",
            "one agent",
            "--progress",
            "measured",
            "--gate",
            "none fired",
            "--terminator",
            "none",
        )
        self.assertIn("observe/previous", error)
        self.assertIn("round 14", error, "the refusal names the round that owed it")
        self.assertIn("round-14", error, "and the directory its close retained it in")
        self.assertEqual(
            before,
            self.ledger.read_text(encoding="utf-8"),
            "a refused observation writes no ledger row at all",
        )
        self.assertFalse(
            (self.root / subject.EVIDENCE_ROOT / "round-15").exists(),
            "and retains no snapshot either",
        )

    def tree_bytes(self) -> dict[str, bytes]:
        return {
            str(path.relative_to(self.root)): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
        }

    def test_a_terminator_outside_the_closed_vocabulary_refuses_without_a_write(
        self,
    ) -> None:
        admitted = subject._phase_contract().LEDGER_TERMINATORS
        before = self.tree_bytes()
        for value in (
            "continue",
            "floor met",
            "bound",
            "gate (BLOCKED)",
            "Stall",
            " stall",
            "",
        ):
            with self.subTest(terminator=value):
                error = refuses(self, *self.observe_argv(0, "--terminator", value))
                self.assertEqual(before, self.tree_bytes())
                route = untail(error.strip())[1]
                self.assertIsNotNone(route)
                self.assertTrue(
                    route.startswith(
                        "python3 <resolved-toolkit>/tools/round_close.py observe "
                    )
                )
                self.assertIn(f"--terminator {'|'.join(admitted)} ", route)
                self.assertNotIn("<terminator>", route)

    def test_each_admitted_terminator_writes_its_row(self) -> None:
        for value in subject._phase_contract().LEDGER_TERMINATORS:
            with self.subTest(terminator=value):
                self.ledger.write_text(LEDGER, encoding="utf-8")
                shutil.rmtree(self.root / subject.EVIDENCE_ROOT, ignore_errors=True)
                written = self.observe(0, "--terminator", value)
                self.assertEqual("appended", written["ledger"]["state"])
                self.assertTrue(written["ledger"]["row"].endswith(f"| {value} |"))

    def test_each_observation_retains_the_snapshot_the_next_one_consumes(self) -> None:
        first = self.observe(0)
        retained = Path(first["snapshot"])
        self.assertEqual(
            (
                self.root
                / subject.EVIDENCE_ROOT
                / "round-0"
                / f"{self.ledger.stem}-open-refs-0.json"
            ).resolve(),
            retained,
        )
        self.assertEqual(
            {
                "schema": "round-close-open-refs-v1",
                "iteration": 0,
                "delivery_round": 0,
                "digest": first["digest"],
                "cardinality": 1,
                "refs": [FIRST_REPORT_REF],
            },
            json.loads(retained.read_text(encoding="utf-8")),
        )
        # Re-running the same observation reports the file it already wrote, exactly
        # as the ledger row above it is reported done rather than written twice.
        again = self.observe(0)
        self.assertEqual(first["snapshot"], again["snapshot"])
        # The retained snapshot is the predecessor the next iteration is given, so
        # the refusal above is a state the loop can always leave.
        self.write_report("second-report.md")
        self.commit("one finding enters")
        second = self.observe(1, "--previous", str(retained))
        self.assertEqual([SECOND_REPORT_REF], second["entered"])
        self.assertEqual(1, second["previous_cardinality"])

    def test_a_guard_that_prints_no_open_row_refuses_rather_than_writing_an_empty_set(
        self,
    ) -> None:
        (self.root / "docs/audits" / "first-report.md").unlink()
        self.commit("no findings left")
        error = refuses(
            self,
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.ledger),
            "--iter",
            "0",
            "--delivery-round",
            "0",
            "--phase",
            "verify",
            "--guide",
            "docs/impl-guides/guide.md",
            "--round-cost",
            "none",
            "--progress",
            "none",
            "--gate",
            "none",
            "--terminator",
            "none",
        )
        self.assertIn("observe/open", error)


class OpenSetDigestAgreementTests(unittest.TestCase):
    """The ledger's digest and the phase machine's are one value, not two claims."""

    def test_phase_observation_collapses_aliases_before_delta_and_digest(self) -> None:
        contract = subject._phase_contract()
        bare = identity("docs/audits/source.md#OP-01")
        physical = bare.replace("docs/", "docs/plumbrule/", 1)
        snapshot = contract.IterationSnapshot.derive(
            iteration=1,
            previous_open=frozenset({physical}),
            current_open=frozenset({bare, physical}),
            target_subset=frozenset({physical}),
        )
        self.assertEqual(frozenset({bare}), snapshot.open_set)
        self.assertEqual(frozenset({bare}), snapshot.target_subset)
        self.assertFalse(snapshot.left | snapshot.entered)
        self.assertEqual(subject.open_set_digest([bare]), snapshot.open_set_digest)
        self.assertIn("|1;", snapshot.render())
        contract._normalise_iteration_snapshot(snapshot, boundary="test")

    def test_the_digest_matches_the_phase_machine_s_own_open_set_digest(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "round_close_phase_contract_probe",
            ROOT / "references" / "review-cycle-phase-contract.py",
        )
        assert spec is not None and spec.loader is not None
        contract = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = contract
        spec.loader.exec_module(contract)
        refs = frozenset(
            {
                identity("docs/audits/b.md#OP-02"),
                identity("docs/audits/a.md#OP-01"),
                identity("docs/impl-guides/g-verify-report-1.md#IV-01"),
            }
        )
        self.assertEqual(
            contract._open_set_digest(refs),
            subject.open_set_digest(refs),
            "an O(n) digest written to the ledger must be the one the machine "
            "recomputes, or the two registers disagree about the same open set",
        )


class RoundCloseStageRowTests(unittest.TestCase):
    """IMPL-1: the stage-table row is appended once, inside its own table."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.stages = Path(scratch.name) / "stages.md"
        self.stages.write_text(STAGES, encoding="utf-8")

    def append(self, guide: str) -> dict[str, Any]:
        return succeeds(
            self,
            "stage-row",
            "--stages",
            str(self.stages),
            "--guide",
            guide,
            "--impl",
            f"done — `{STAGE_EXAMPLE_IMPL_REF}`",
            "--impl-verify",
            "**owed**",
            "--outcome-review",
            "**owed**",
        )

    def test_the_row_lands_in_the_table_and_a_second_pass_reports_it_done(self) -> None:
        first = self.append(STAGE_CURRENT_REF)
        self.assertEqual("appended", first["stages"]["state"])
        text = self.stages.read_text(encoding="utf-8")
        self.assertLess(
            text.index(STAGE_CURRENT_REF),
            text.index("## A prose section"),
        )
        self.assertGreater(
            text.index(STAGE_CURRENT_REF),
            text.index(STAGE_OLDER_REF),
            "the row appends after the table's existing rows",
        )
        row = next(
            line
            for line in text.splitlines()
            if line.startswith(f"| `{STAGE_CURRENT_REF}`")
        )
        self.assertEqual(4, len(row.strip().strip("|").split("|")))
        second = self.append(STAGE_CURRENT_REF)
        self.assertEqual("done", second["stages"]["state"])
        self.assertNotIn("this round", self.stages.read_text(encoding="utf-8"))

    def test_the_register_header_controls_the_four_written_cells(self) -> None:
        self.stages.write_text(
            STAGES.replace(
                "| Lifecycle (guide) | impl | impl-verify | outcome-review |",
                "| Lifecycle (guide) | outcome-review | impl-verify | impl |",
            ),
            encoding="utf-8",
        )
        self.append(STAGE_REORDERED_REF)
        row = next(
            line
            for line in self.stages.read_text(encoding="utf-8").splitlines()
            if line.startswith(f"| `{STAGE_REORDERED_REF}`")
        )
        self.assertEqual(
            [
                f"`{STAGE_REORDERED_REF}`",
                "**owed**",
                "**owed**",
                f"done — `{STAGE_EXAMPLE_IMPL_REF}`",
            ],
            [cell.strip() for cell in row.strip().strip("|").split("|")],
        )

    def test_a_header_column_without_a_stage_value_refuses_by_name(self) -> None:
        self.stages.write_text(
            STAGES.replace(
                "| Lifecycle (guide) | impl | impl-verify | outcome-review |",
                "| Lifecycle (guide) | impl | impl-verify | outcome-review | Note |",
            ).replace("|---|---|---|---|", "|---|---|---|---|---|"),
            encoding="utf-8",
        )
        before = self.stages.read_text(encoding="utf-8")
        error = refuses(
            self,
            "stage-row",
            "--stages",
            str(self.stages),
            "--guide",
            STAGE_CURRENT_REF,
            "--impl",
            f"done — `{STAGE_EXAMPLE_IMPL_REF}`",
            "--impl-verify",
            "**owed**",
            "--outcome-review",
            "**owed**",
        )
        self.assertIn("unsupported column", error)
        self.assertIn("Note", error)
        self.assertEqual(before, self.stages.read_text(encoding="utf-8"))

    def test_a_raw_bar_in_a_cell_refuses_rather_than_breaking_the_table(self) -> None:
        error = refuses(
            self,
            "stage-row",
            "--stages",
            str(self.stages),
            "--guide",
            "docs/impl-guides/current|broken.md",
            "--impl",
            f"done — `{STAGE_EXAMPLE_IMPL_REF}`",
            "--impl-verify",
            "**owed**",
            "--outcome-review",
            "**owed**",
        )
        self.assertIn("raw bar", error)

    def test_a_register_without_that_table_refuses_by_name(self) -> None:
        self.stages.write_text("# Nothing to append to\n", encoding="utf-8")
        self.assertIn(
            "Lifecycle (guide)",
            refuses(
                self,
                "stage-row",
                "--stages",
                str(self.stages),
                "--guide",
                STAGE_CURRENT_REF,
                "--impl",
                f"done — `{STAGE_EXAMPLE_IMPL_REF}`",
                "--impl-verify",
                "**owed**",
                "--outcome-review",
                "**owed**",
            ),
        )

    def test_a_narrative_status_cell_refuses_before_anything_is_written(self) -> None:
        before = self.stages.read_text(encoding="utf-8")
        error = refuses(
            self,
            "stage-row",
            "--stages",
            str(self.stages),
            "--guide",
            STAGE_CURRENT_REF,
            "--impl",
            "the agent headed its rows differently but all three are fine",
            "--impl-verify",
            "**owed**",
            "--outcome-review",
            "**owed**",
        )
        self.assertIn("stage-row/impl", error)
        self.assertIn("not bounded", error)
        self.assertEqual(
            before,
            self.stages.read_text(encoding="utf-8"),
            "a refused status cell must never reach the register file",
        )

    def test_a_bounded_done_cell_names_its_exact_report_path(self) -> None:
        result = self.append(STAGE_CURRENT_REF)
        self.assertEqual(
            1,
            self.stages.read_text(encoding="utf-8").count(
                f"done — `{STAGE_EXAMPLE_IMPL_REF}`"
            ),
        )
        self.assertEqual("appended", result["stages"]["state"])

    def stage(self, guide: str, *cells: str) -> tuple[str, ...]:
        impl, verify, outcome = cells
        return (
            "stage-row",
            "--stages",
            str(self.stages),
            "--guide",
            guide,
            "--impl",
            impl,
            "--impl-verify",
            verify,
            "--outcome-review",
            outcome,
        )

    def test_a_later_status_moves_the_same_guides_row_from_owed_to_done(self) -> None:
        # OP-33: the first row is owed in every column, so a stage-row matching
        # the guide alone could never record a stage finishing.
        guide = STAGE_CURRENT_REF
        report = f"done — `{identity('docs/impl-guides/current-impl-report.md')}`"
        check = f"done — `{identity('docs/impl-guides/current-verify-report.md')}`"
        moves = (
            (("**owed**", "**owed**", "**owed**"), "appended"),
            (("**owed**", "**owed**", "**owed**"), "done"),
            (("**in flight**", "**owed**", "**owed**"), "appended"),
            ((report, "**in flight**", "**owed**"), "appended"),
            ((report, check, "**owed**"), "appended"),
            ((report, check, "**owed**"), "done"),
        )
        for cells, state in moves:
            with self.subTest(cells=cells):
                result = succeeds(self, *self.stage(guide, *cells))
                self.assertEqual(state, result["stages"]["state"])
                self.assertEqual(
                    [f"`{guide}`", *cells],
                    last_stage(self.stages),
                )
        text = self.stages.read_text(encoding="utf-8")
        self.assertEqual(
            4,
            sum(line.startswith(f"| `{guide}` |") for line in text.splitlines()),
            "every forward move is its own appended row; none is rewritten",
        )
        self.assertLess(text.rindex(guide), text.index("## A prose section"))

    def test_a_done_stage_never_moves_back_to_owed(self) -> None:
        guide = STAGE_CURRENT_REF
        done = f"done — `{identity('docs/impl-guides/current-impl-report.md')}`"
        succeeds(self, *self.stage(guide, done, "**owed**", "**owed**"))
        before = self.stages.read_text(encoding="utf-8")
        for back in ("**owed**", "**in flight**"):
            with self.subTest(back=back):
                self.assertEqual(
                    f"round close blocked: stage-row/impl: `{guide}` is already "
                    f"{done}; a stage moves only forward (owed, in flight, done), "
                    f"never to {back}{tail(subject.NEXT_STAGE_ROW)}\n",
                    refuses(self, *self.stage(guide, back, "**owed**", "**owed**")),
                )
                self.assertEqual(before, self.stages.read_text(encoding="utf-8"))

    #: A guide verified in its first delivery round, and the reports of its second.
    I1, V1 = "done — `i1.md`", "done — `v1.md`"
    I2, V2 = "done — `i2.md`", "done — `v2.md`"

    def test_a_new_implementation_report_opens_the_guides_next_delivery_round(
        self,
    ) -> None:
        guide = STAGE_CURRENT_REF
        # Another guide naming the same reports constrains nothing here.
        succeeds(
            self,
            *self.stage(
                identity("docs/impl-guides/other.md"),
                self.I2,
                self.V2,
                "**owed**",
            ),
        )
        succeeds(self, *self.stage(guide, self.I1, self.V1, "**owed**"))
        for cells, state in (
            ((self.I2, "**owed**", "**owed**"), "appended"),
            ((self.I2, "**in flight**", "**owed**"), "appended"),
            ((self.I2, self.V2, "**owed**"), "appended"),
            ((self.I2, self.V2, "**owed**"), "done"),
        ):
            with self.subTest(cells=cells):
                result = succeeds(self, *self.stage(guide, *cells))
                self.assertEqual(state, result["stages"]["state"])
                self.assertEqual(
                    [f"`{guide}`", *cells],
                    last_stage(self.stages),
                )
        rows = [
            line
            for line in self.stages.read_bytes().decode().splitlines()
            if line.startswith(f"| `{guide}` |")
        ]
        self.assertEqual(4, len(rows), "round 1's row stays; round 2 appends three")

    def test_a_pre_verify_resumption_opens_the_next_round_without_a_verification(
        self,
    ) -> None:
        # A Global-gate stop before verification: the resumed round's report I2
        # follows I1 with impl-verify still in flight (consumer, 16.12.93).
        guide = STAGE_CURRENT_REF
        succeeds(self, *self.stage(guide, self.I1, "**owed**", "**owed**"))
        succeeds(self, *self.stage(guide, self.I1, "**in flight**", "**owed**"))
        for cells in (
            (self.I2, "**owed**", "**owed**"),
            (self.I2, "**in flight**", "**owed**"),
            (self.I2, self.V2, "**owed**"),
        ):
            with self.subTest(cells=cells):
                result = succeeds(self, *self.stage(guide, *cells))
                self.assertEqual("appended", result["stages"]["state"])
        before = self.stages.read_bytes()
        self.assertEqual(
            f"round close blocked: stage-row/impl: `{guide}` recorded {self.I1} "
            "in an earlier delivery round; a later round names its own reports"
            f"{tail(subject.NEXT_STAGE_ROW)}\n",
            refuses(self, *self.stage(guide, self.I1, "**owed**", "**owed**")),
        )
        self.assertEqual(before, self.stages.read_bytes())

    def test_a_new_round_never_reuses_the_verification_it_follows(self) -> None:
        guide = STAGE_CURRENT_REF
        succeeds(self, *self.stage(guide, self.I1, self.V1, "**owed**"))
        before = self.stages.read_bytes()
        self.assertEqual(
            f"round close blocked: stage-row/impl-verify: `{guide}` recorded {self.V1} "
            "in an earlier delivery round; a later round names its own reports"
            f"{tail(subject.NEXT_STAGE_ROW)}\n",
            refuses(self, *self.stage(guide, self.I2, self.V1, "**owed**")),
        )
        self.assertEqual(before, self.stages.read_bytes())

    def test_a_later_round_never_moves_back_or_reuses_an_earlier_rounds_report(
        self,
    ) -> None:
        guide = STAGE_CURRENT_REF
        for cells in (
            (self.I1, self.V1, "**owed**"),
            (self.I2, "**owed**", "**owed**"),
            (self.I2, self.V2, "**owed**"),
        ):
            succeeds(self, *self.stage(guide, *cells))
        before = self.stages.read_bytes()
        earlier = (
            "in an earlier delivery round; a later round names its own reports"
            f"{tail(subject.NEXT_STAGE_ROW)}\n"
        )
        for cells, refusal in (
            (
                (self.I2, "**in flight**", "**owed**"),
                f"round close blocked: stage-row/impl-verify: `{guide}` is already "
                f"{self.V2}; a stage moves only forward (owed, in flight, done), "
                f"never to **in flight**{tail(subject.NEXT_STAGE_ROW)}\n",
            ),
            (
                (self.I1, "**owed**", "**owed**"),
                f"round close blocked: stage-row/impl: `{guide}` recorded {self.I1} "
                + earlier,
            ),
            (
                (self.I2, self.V1, "**owed**"),
                f"round close blocked: stage-row/impl-verify: `{guide}` recorded "
                f"{self.V1} " + earlier,
            ),
        ):
            with self.subTest(cells=cells):
                self.assertEqual(refusal, refuses(self, *self.stage(guide, *cells)))
                self.assertEqual(before, self.stages.read_bytes())

    def test_an_outcome_review_never_moves_back_into_a_later_round(self) -> None:
        guide = STAGE_CURRENT_REF
        reviewed = "done — `o1.md`"
        succeeds(self, *self.stage(guide, self.I1, self.V1, reviewed))
        before = self.stages.read_bytes()
        self.assertEqual(
            f"round close blocked: stage-row/outcome-review: `{guide}` is already "
            f"{reviewed}; a stage moves only forward (owed, in flight, done), "
            f"never to **owed**{tail(subject.NEXT_STAGE_ROW)}\n",
            refuses(self, *self.stage(guide, self.I2, "**owed**", "**owed**")),
        )
        self.assertEqual(before, self.stages.read_bytes())

    @staticmethod
    def wave_cell(wave: int, waves: int, state: str) -> str:
        return (
            f"**in flight** — wave {wave} of {waves} {state} · dispatch `d-1` "
            "· run `records/run-1`"
        )

    def test_the_renderer_is_relative_inside_the_root_and_absolute_outside(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve() / "repository"
            outside = Path(directory).resolve() / "elsewhere" / "run-1"

            def render(run: Path, state: str = "launched") -> str:
                return subject.stage_in_flight_cell(
                    wave=1, waves=2, state=state, dispatch="d-1", run=run, root=root
                )

            self.assertEqual(
                self.wave_cell(1, 2, "launched"), render(root / "records" / "run-1")
            )
            self.assertEqual(
                self.wave_cell(1, 2, "collected"),
                render(root / "records" / "run-1", "collected"),
            )
            self.assertEqual(
                f"**in flight** — wave 1 of 2 launched · dispatch `d-1` · run `{outside}`",
                render(outside),
            )
            for wave, waves, state in (
                (0, 2, "launched"),
                (1, 0, "launched"),
                (1, 2, "done"),
            ):
                with (
                    self.subTest(wave=wave, waves=waves, state=state),
                    self.assertRaises(subject.RoundCloseError),
                ):
                    subject.stage_in_flight_cell(
                        wave=wave,
                        waves=waves,
                        state=state,
                        dispatch="d-1",
                        run=outside,
                        root=root,
                    )

    def test_the_status_shape_admits_each_supported_cell_and_refuses_each_other(
        self,
    ) -> None:
        launched = self.wave_cell(1, 2, "launched")
        supported = (
            "**owed**",
            "**in flight**",
            f"done — `{STAGE_EXAMPLE_IMPL_REF}`",
            launched,
            self.wave_cell(12, 12, "collected"),
        )
        out_of_scope = (
            self.wave_cell(0, 2, "launched"),
            self.wave_cell(1, 0, "launched"),
            self.wave_cell(1, 2, "finished"),
            launched.replace(" · dispatch `d-1`", ""),
            launched.replace(" · run `records/run-1`", ""),
            launched + " and more",
            "**owed** — wave 1 of 2 launched · dispatch `d-1` · run `r`",
            f"done — `{STAGE_EXAMPLE_IMPL_REF}` — wave 1 of 2 launched",
            "wave 1 of 2 launched",
            "the first wave is running",
        )
        for cell in supported:
            with self.subTest(supported=cell):
                self.assertIsNotNone(subject.STAGE_STATUS_SHAPE.match(cell))
        for cell in out_of_scope:
            with self.subTest(out_of_scope=cell):
                self.assertIsNone(subject.STAGE_STATUS_SHAPE.match(cell))

    def test_a_wave_cell_moves_between_in_flight_cells_and_never_back_from_done(
        self,
    ) -> None:
        guide = STAGE_CURRENT_REF
        report = f"done — `{STAGE_EXAMPLE_IMPL_REF}`"
        owed = "**owed**"
        for cells, state in (
            (("**in flight**", owed, owed), "appended"),
            ((self.wave_cell(1, 2, "launched"), owed, owed), "appended"),
            ((self.wave_cell(1, 2, "launched"), owed, owed), "done"),
            ((self.wave_cell(1, 2, "collected"), owed, owed), "appended"),
            ((self.wave_cell(2, 2, "launched"), owed, owed), "appended"),
            ((self.wave_cell(2, 2, "collected"), owed, owed), "appended"),
            (("**in flight**", owed, owed), "appended"),
            ((report, owed, owed), "appended"),
        ):
            with self.subTest(cells=cells):
                result = succeeds(self, *self.stage(guide, *cells))
                self.assertEqual(state, result["stages"]["state"])
                self.assertEqual(
                    [f"`{guide}`", *cells],
                    last_stage(self.stages),
                )
        before = self.stages.read_bytes()
        for back in (
            "**in flight**",
            self.wave_cell(1, 2, "launched"),
            self.wave_cell(2, 2, "collected"),
        ):
            with self.subTest(back=back):
                self.assertEqual(
                    f"round close blocked: stage-row/impl: `{guide}` is already "
                    f"{report}; a stage moves only forward (owed, in flight, done), "
                    f"never to {back}{tail(subject.NEXT_STAGE_ROW)}\n",
                    refuses(self, *self.stage(guide, back, owed, owed)),
                )
                self.assertEqual(before, self.stages.read_bytes())

    def test_an_owed_or_done_cell_never_takes_a_wave_suffix_from_the_register(
        self,
    ) -> None:
        guide = STAGE_CURRENT_REF
        succeeds(self, *self.stage(guide, "**owed**", "**owed**", "**owed**"))
        before = self.stages.read_bytes()
        for impl in (
            "**owed** — wave 1 of 2 launched · dispatch `d-1` · run `r`",
            self.wave_cell(0, 2, "launched"),
        ):
            with self.subTest(impl=impl):
                self.assertIn(
                    "not bounded",
                    refuses(self, *self.stage(guide, impl, "**owed**", "**owed**")),
                )
                self.assertEqual(before, self.stages.read_bytes())


class RoundCloseReportTests(unittest.TestCase):
    """IMPL-1: the report is rendered from the shipped template, not from prose."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.guide = self.directory / "guide.md"
        self.guide.write_text(
            "### IMPL-1: first\n\ntext\n\n#### Scope\n"
            "- Files: `tools/round_close.py`\n- New files: none\n"
            "- Dependencies: none\n\n#### Definition of Done\n- [ ] done\n\n"
            "### IMPL-2: second\n\ntext\n\n#### Scope\n"
            "- Files: none — a measurement-only card changes no bytes\n"
            "- New files: none\n- Dependencies: none\n",
            encoding="utf-8",
        )
        self.template = subject.report_template(ROOT / "start-impl" / "SKILL.md")
        self.labels, self.sections = subject.template_shape(self.template)

    def facts(self, cards: list[str]) -> dict[str, Any]:
        return {
            "title": "fixture",
            "delivery_round": "1 of 50",
            "source": f"`{REPORT_GUIDE_REF}`, `none`",
            "summary": dict.fromkeys(self.labels, "recorded"),
            "cards": [
                {
                    "card": f"{REPORT_GUIDE_REF}#{card}",
                    "outcome": "implemented",
                    "evidence": "a commit",
                }
                for card in cards
            ],
            "sections": dict.fromkeys(self.sections, "none"),
        }

    def test_every_published_summary_label_and_section_is_rendered(self) -> None:
        rendered = subject.render_report(
            self.template, self.guide, self.facts(["IMPL-1", "IMPL-2"])
        )
        for label in self.labels:
            self.assertIn(f"- **{label}:** recorded", rendered)
        for heading in self.sections:
            self.assertIn(f"## {heading}", rendered)
        self.assertIn(f"| `{REPORT_GUIDE_REF}#IMPL-1` | implemented |", rendered)
        self.assertTrue(self.labels and self.sections, "the template must publish both")

    def test_report_author_unwraps_report_kit_route_resolution(self) -> None:
        resolution = self.directory / "resolution.json"
        route = {"runtime": "codex", "model": "gpt-6-luna", "effort": "max"}
        resolution.write_text(
            json.dumps(
                {
                    "schema": "report-kit-route-v1",
                    "role": "drafter",
                    "route": route,
                }
            ),
            encoding="utf-8",
        )
        native = self.directory / "native.jsonl"
        author = {"role": "drafter"}
        with patch.object(
            subject.implementation_authorship,
            "record_author",
            return_value=author,
        ) as record_author:
            result = subject.report_author(
                role="drafter",
                resolution=resolution,
                native=native,
                root=self.directory,
            )
        record_author.assert_called_once_with("drafter", route, native, report=None)
        self.assertEqual(
            {"schema": subject.implementation_authorship.SCHEMA, "drafter": author},
            result,
        )

    def test_render_report_supplies_the_template_card_walk_table(self) -> None:
        from tests.test_report_content_contract_2 import (
            PRODUCED_SECTION_CONTRACTS,
            produced_section_violates,
        )

        table = subject._table_header_rows(
            subject._section_body_lines(
                self.template.splitlines(), subject.CARD_WALK_HEADING
            )
        )[0]
        row = "| `edge 1` | `guide.md#IMPL-1` | `tests.test_x` | `old` → `new` | `match` |"
        supplied = "\n".join((table[0], "|---|---|---|---|---|", row))
        cases = (
            ("reviewer note", False),
            ("", False),
            (supplied, True),
        )
        for body, supplied_table in cases:
            with self.subTest(body=body):
                facts = self.facts(["IMPL-1"])
                facts["sections"]["Card walk"] = body
                rendered = subject.render_report(self.template, self.guide, facts)
                section = subject._section_body_lines(
                    rendered.splitlines(), subject.CARD_WALK_HEADING
                )
                self.assertEqual(section[1], table[0])
                self.assertEqual(rendered.count(table[0]), 1)
                if supplied_table:
                    self.assertEqual("\n".join(section[1:]).rstrip("\n"), supplied)
                else:
                    self.assertIn("\n".join(table), "\n".join(section))
                if body == "reviewer note":
                    self.assertFalse(
                        produced_section_violates(
                            rendered, PRODUCED_SECTION_CONTRACTS[0]
                        )
                    )

    def test_a_card_the_guide_does_not_carry_refuses(self) -> None:
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, self.facts(["IMPL-9"]))
        self.assertIn("IMPL-9", str(raised.exception))
        self.assertIn("does not carry", str(raised.exception))

    def test_a_summary_label_the_facts_omit_refuses(self) -> None:
        facts = self.facts(["IMPL-1"])
        dropped = self.labels[0]
        del facts["summary"][dropped]
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, facts)
        self.assertIn(dropped, str(raised.exception))

    def test_evidence_asserting_no_files_when_the_guide_names_one_refuses(
        self,
    ) -> None:
        # IV-03: the round-12 report claimed `IMPL-41` was measurement-only
        # (`Scope `Files: none``) while its guide's own `#### Scope` named a
        # real file — the report stated a fact its own guide contradicted.
        facts = self.facts(["IMPL-1"])
        facts["cards"][0]["evidence"] = (
            "all three are measurement-only cards (Scope `Files: none`)"
        )
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, facts)
        message = str(raised.exception)
        self.assertIn("IMPL-1", message)
        self.assertIn("Files: none", message)
        self.assertIn("tools/round_close.py", message)

    def test_evidence_asserting_files_when_the_guide_names_none_refuses(
        self,
    ) -> None:
        facts = self.facts(["IMPL-2"])
        facts["cards"][0]["evidence"] = "implemented (Scope `Files: tools/x.py`)"
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, facts)
        self.assertIn("IMPL-2", str(raised.exception))

    def test_evidence_matching_the_guide_s_own_scope_is_accepted(self) -> None:
        facts = self.facts(["IMPL-1", "IMPL-2"])
        facts["cards"][0]["evidence"] = (
            "implemented (Scope `Files: tools/round_close.py`)"
        )
        facts["cards"][1]["evidence"] = "measurement-only (Scope `Files: none`)"
        rendered = subject.render_report(self.template, self.guide, facts)
        self.assertIn("Scope `Files: tools/round_close.py`", rendered)

    def test_evidence_naming_no_scope_claim_is_unchecked(self) -> None:
        rendered = subject.render_report(
            self.template, self.guide, self.facts(["IMPL-1"])
        )
        self.assertIn("a commit", rendered)

    def test_evidence_quoting_a_mapping_literal_without_a_commit_refuses(
        self,
    ) -> None:
        # IMPL-4 (round 18): round 16's report quoted a reading like
        # `{'ownership_guard_line': 424242}` with no commit naming it, and
        # nothing refused. The card dict is a literal, not a mutation, so
        # IV-01's own AST reader (a tracked `tests/*.py` file building an
        # `evidence` cell that quotes a mapping literal) finds it.
        facts = self.facts(["IMPL-1"])
        facts["cards"] = [
            {
                "card": f"{REPORT_GUIDE_REF}#IMPL-1",
                "outcome": "implemented",
                "evidence": "reading re-run: {'ownership_guard_line': 424242}",
            }
        ]
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, facts)
        message = str(raised.exception)
        self.assertIn("IMPL-1", message)
        self.assertIn("quotes a mapping literal", message)
        self.assertIn("no commit", message)

    def test_evidence_quoting_an_unterminated_mapping_literal_refuses(
        self,
    ) -> None:
        # OP-01/F-88: the same reading with only its closing brace deleted used
        # to sail through — the commit-naming branch above needs a matched pair,
        # so truncating a defective cell further was the cheapest way to pass.
        facts = self.facts(["IMPL-1"])
        facts["cards"] = [
            {
                "card": f"{REPORT_GUIDE_REF}#IMPL-1",
                "outcome": "implemented",
                "evidence": "reading re-run: {'ownership_guard_line': 424242",
            }
        ]
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, facts)
        message = str(raised.exception)
        self.assertIn("IMPL-1", message)
        self.assertIn("unterminated mapping literal", message)

    def test_evidence_closing_its_mapping_literal_but_ending_in_trailing_whitespace_refuses(
        self,
    ) -> None:
        # IV-01 (round 20): the mapping literal closes, but the cell itself
        # still ends in trailing whitespace — the residue of an upstream
        # fixed-budget elision — and nothing named this class of truncation.
        facts = self.facts(["IMPL-1"])
        facts["cards"] = [
            {
                "card": f"{REPORT_GUIDE_REF}#IMPL-1",
                "outcome": "implemented",
                "evidence": "reading re-run: {'x': 1} ",
            }
        ]
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, facts)
        message = str(raised.exception)
        self.assertIn("IMPL-1", message)
        self.assertIn("trailing whitespace", message)

    def test_evidence_quoting_a_mapping_literal_naming_a_different_commit_refuses(
        self,
    ) -> None:
        facts = self.facts(["IMPL-1"])
        facts["summary"]["Result commit"] = "`abc1234`"
        facts["cards"] = [
            {
                "card": f"{REPORT_GUIDE_REF}#IMPL-1",
                "outcome": "implemented",
                "evidence": "reading re-run: {'x': 1} at `deadbee`",
            }
        ]
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.render_report(self.template, self.guide, facts)
        message = str(raised.exception)
        self.assertIn("`deadbee`", message)
        self.assertIn("`abc1234`", message)

    def test_evidence_quoting_a_mapping_literal_naming_the_report_s_own_commit_is_accepted(
        self,
    ) -> None:
        facts = self.facts(["IMPL-1"])
        facts["summary"]["Result commit"] = "`abc1234567`"
        facts["cards"] = [
            {
                "card": f"{REPORT_GUIDE_REF}#IMPL-1",
                "outcome": "implemented",
                "evidence": "reading re-run: {'x': 1} at `abc1234`",
            }
        ]
        rendered = subject.render_report(self.template, self.guide, facts)
        self.assertIn("{'x': 1} at `abc1234`", rendered)


class RoundCloseFactsShapeTests(unittest.TestCase):
    """IMPL-4: the Card walk header and Handoff Source shapes are pinned.

    OP-20/E-20: a wrong `## Card walk` header or a Handoff `- Source:` copying
    the whole standalone `**Source:**` line each cost a full ~90s gate cycle to
    discover; `validate_facts_shapes` catches both before anything is written.
    """

    def setUp(self) -> None:
        self.template = subject.report_template(ROOT / "start-impl" / "SKILL.md")
        self.good_card_walk = (
            "| Point | Card | Test | Change applied (old → new) | "
            "Applied result |\n"
            "|-------|------|------|-----------------------------|"
            "----------------|"
        )

    def rendered(self, *, card_walk_body: str, handoff_body: str) -> str:
        lines = [
            "# Implementation Report — fixture",
            "",
            "**Delivery round:** 1 of 50",
            f"**Source:** `{REPORT_GUIDE_REF}`, `none`",
            "",
            "## Summary",
            "- **Total cards:** N | ok N | bad N | pending N",
            "",
            "## Card results",
            "",
            "| Card | Outcome | Evidence |",
            "|------|---------|----------|",
            f"| `{REPORT_GUIDE_REF}#IMPL-1` | implemented | a commit |",
            "",
            "## Card walk",
            "",
            card_walk_body,
            "",
            "## Handoff",
            "",
            handoff_body,
        ]
        return "\n".join(lines) + "\n"

    def test_a_matching_card_walk_header_and_handoff_source_pass(self) -> None:
        rendered = self.rendered(
            card_walk_body=self.good_card_walk,
            handoff_body=f"- Source: `{REPORT_GUIDE_REF}`",
        )
        subject.validate_facts_shapes(self.template, rendered)  # must not raise

    def test_an_ascii_to_in_the_card_walk_header_refuses(self) -> None:
        bad_card_walk = self.good_card_walk.replace("old → new", "old to new")
        rendered = self.rendered(
            card_walk_body=bad_card_walk,
            handoff_body=f"- Source: `{REPORT_GUIDE_REF}`",
        )
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.validate_facts_shapes(self.template, rendered)
        self.assertIn("Card walk", str(raised.exception))

    def test_a_handoff_source_copying_the_whole_standalone_line_refuses(
        self,
    ) -> None:
        rendered = self.rendered(
            card_walk_body=self.good_card_walk,
            handoff_body=f"- Source: `{REPORT_GUIDE_REF}`, `none`",
        )
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.validate_facts_shapes(self.template, rendered)
        self.assertIn("Handoff", str(raised.exception))

    def test_a_placeholder_section_body_is_left_unchecked(self) -> None:
        rendered = self.rendered(card_walk_body="none", handoff_body="none")
        subject.validate_facts_shapes(self.template, rendered)  # must not raise


class RoundCloseReportCommandTests(GitFixture):
    """IMPL-4: `report` validates first and leaves no trace on a refused gate.

    E-20 measured five times in one hour: a shape defect discovered only after
    the ~90s gate, and a refused gate leaving a staged file the next attempt's
    exclusive write would not overwrite. The real gate is faked (`_patched_gate`)
    so the ordering itself — validate, write, stage, gate, roll back — is what
    is under test, not the external dispatcher.
    """

    def setUp(self) -> None:
        super().setUp()
        (self.root / "docs/impl-guides").mkdir(parents=True)
        self.guide = self.root / "docs/impl-guides" / "guide.md"
        self.guide.write_text(
            f"**Goal doc:** `{REPORT_GOAL_REF}`\n"
            f"**First guide:** `{REPORT_FIRST_GUIDE_REF}`\n"
            "**Parent cycle:** `none — standalone goal`\n"
            "**Severity floor:** medium\n"
            "**Start profile:** default\n\n"
            "### IMPL-1: first\n\ntext\n\n#### Scope\n"
            "- Files: `a.py`\n- New files: none\n- Dependencies: none\n",
            encoding="utf-8",
        )
        self.base = self.commit("guide")
        self.template = subject.report_template(ROOT / "start-impl" / "SKILL.md")
        self.labels, self.sections = subject.template_shape(self.template)
        self.message = self.directory / "message.txt"
        self.message.write_text("chore: report\n", encoding="utf-8")
        self.output = self.root / "docs/impl-guides" / "guide-impl-report.md"
        self.capture_output = self.directory / "capture.json"

    def facts(self, **overrides: Any) -> dict[str, Any]:
        base: dict[str, Any] = {
            "title": "fixture",
            "delivery_round": "1 of 50",
            "source": f"`{REPORT_GUIDE_REF}`, `none`",
            "summary": dict.fromkeys(self.labels, "recorded"),
            "cards": [
                {
                    "card": f"{REPORT_GUIDE_REF}#IMPL-1",
                    "outcome": "implemented",
                    "evidence": "a commit",
                }
            ],
            "sections": dict.fromkeys(self.sections, "none"),
        }
        base["summary"].update(
            {
                "Source guide": f"`{REPORT_GUIDE_REF}`",
                "Goal doc": f"`{REPORT_GOAL_REF}`",
                "First guide": f"`{REPORT_FIRST_GUIDE_REF}`",
                "Parent cycle": "`none — standalone goal`",
                "Severity floor": "medium",
                "Start profile": "default",
                "Previous verification-chain head": "`none`",
                "Attempted card subset": f"`{REPORT_GUIDE_REF}#IMPL-1`",
            }
        )
        base["sections"]["Handoff"] = (
            f"- Source: `{REPORT_GUIDE_REF}`\n"
            f"- Scope: `{REPORT_GUIDE_REF}#IMPL-1`\n"
            "- State: implemented\n- Evidence: a commit\n- Next: verify"
        )
        base.update(overrides)
        return base

    def write_facts(self, facts: dict[str, Any]) -> Path:
        from tests.report_authorship_fixture import signed_authorship

        try:
            rendered = subject.render_report(self.template, self.guide, facts)
        except subject.RoundCloseError:
            pass  # The producer must still name the original malformed-facts defect.
        else:
            facts["authorship"] = signed_authorship(rendered, self.directory, self.base)
        path = self.directory / "facts.json"
        path.write_text(json.dumps(facts), encoding="utf-8")
        return path

    def call(self, facts_path: Path, *, message: Path | None = None) -> dict[str, Any]:
        return subject.report(
            root=self.root,
            guide=self.guide,
            facts_file=facts_path,
            output=self.output,
            message_file=self.message if message is None else message,
            capture_base=self.base,
            capture_output=self.capture_output,
            skill=ROOT / "start-impl" / "SKILL.md",
        )

    def test_a_missing_message_file_refuses_before_anything_is_read(self) -> None:
        missing = self.directory / "absent.txt"
        with self.assertRaises(subject.RoundCloseError) as raised:
            self.call(self.write_facts(self.facts()), message=missing)
        self.assertIn("report/message-file", str(raised.exception))
        self.assertFalse(self.output.exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_a_bad_facts_shape_refuses_before_writing_anything(self) -> None:
        facts = self.facts()
        facts["sections"]["Card walk"] = (
            "| Point | Card | Test | Change applied (old to new) | "
            "Applied result |\n"
            "|-------|------|------|-----------------------------|"
            "----------------|"
        )
        with self.assertRaises(subject.RoundCloseError) as raised:
            self.call(self.write_facts(facts))
        self.assertIn("Card walk", str(raised.exception))
        self.assertFalse(self.output.exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_a_refused_gate_leaves_the_index_exactly_as_it_found_it(self) -> None:
        with _patched_gate(refuse=True), self.assertRaises(subject.RoundCloseError):
            self.call(self.write_facts(self.facts()))
        self.assertFalse(
            self.output.exists(), "a refused gate must not leave the file behind"
        )
        self.assertEqual(
            "",
            git(self.root, "status", "--porcelain"),
            "a refused gate must leave nothing staged",
        )

    def test_unsigned_implementation_facts_cannot_bypass_authorship_with_a_role_label(
        self,
    ) -> None:
        for label in ("implementation", "verification"):
            with self.subTest(label=label):
                path = self.write_facts(self.facts(role=label))
                facts = json.loads(path.read_text())
                del facts["authorship"]["signer"]
                del facts["authorship"]["decisions"]
                del facts["authorship"]["admission"]
                path.write_text(json.dumps(facts))
                with self.assertRaisesRegex(
                    subject.RoundCloseError, "REPORT_UNSIGNED_DRAFT"
                ):
                    self.call(path)
                self.assertFalse(self.output.exists())
                self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_a_second_attempt_after_a_refusal_is_not_blocked_by_the_first(
        self,
    ) -> None:
        with _patched_gate(refuse=True), self.assertRaises(subject.RoundCloseError):
            self.call(self.write_facts(self.facts()))
        with _patched_gate(result_lines=["chore: report", "a" * 40]):
            result = self.call(self.write_facts(self.facts()))
        self.assertTrue(self.output.exists())
        self.assertEqual("a" * 40, result["committed_head"])

    def test_a_first_pass_naming_another_guides_verification_refuses_unwritten(
        self,
    ) -> None:
        # F-01: publication read only that the cells agree. Now it also reads the
        # guide's own chain: this guide has no verification, so its head is none.
        other_path = "docs/impl-guides/other-verify-report-20260101-1000.md"
        other = identity(other_path)
        (self.root / other_path).write_text(
            f"**Source:** `{identity('docs/impl-guides/other.md')}`, "
            f"`{identity('docs/impl-guides/other-impl-report-20260101-0900.md')}`, `none`\n",
            encoding="utf-8",
        )
        self.base = self.commit("replan source")
        facts = self.facts(source=f"`{REPORT_GUIDE_REF}`, `{other}`")
        facts["summary"]["Previous verification-chain head"] = f"`{other}`"
        with (
            _patched_gate(refuse=True),
            self.assertRaises(subject.RoundCloseError) as raised,
        ):
            self.call(self.write_facts(facts))
        self.assertEqual(
            str(raised.exception).split(": ", 1)[1],
            f"Source names `{other}` as the previous verification-chain head, but "
            "its guide's own chain had no verification before this attempt: record "
            "`none`; a replan source or other execution feedback is Verification "
            f"feedback{tail(subject.NEXT_REPORT)}",
        )
        self.assertFalse(self.output.exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_a_successful_gate_writes_and_stages_the_report(self) -> None:
        with _patched_gate(result_lines=["chore: report", "b" * 40]):
            result = self.call(self.write_facts(self.facts()))
        self.assertTrue(self.output.exists())
        relative = str(self.output.relative_to(self.root))
        self.assertIn(
            relative,
            git(self.root, "status", "--porcelain"),
            "the successful write must be staged",
        )
        self.assertEqual("b" * 40, result["committed_head"])


class CompactReportStdoutTests(unittest.TestCase):
    def fixture(self) -> RoundCloseReportCommandTests:
        case = RoundCloseReportCommandTests(
            "test_a_bad_facts_shape_refuses_before_writing_anything"
        )
        case.setUp()
        self.addCleanup(case.doCleanups)
        return case

    def arguments(self, case: RoundCloseReportCommandTests) -> list[str]:
        facts = RoundCloseReportCommandTests.write_facts(
            case, RoundCloseReportCommandTests.facts(case)
        )
        return [
            "report",
            "--root",
            str(case.root),
            "--guide",
            str(case.guide),
            "--facts",
            str(facts),
            "--output",
            str(case.output),
            "--message-file",
            str(case.message),
            "--capture-base",
            case.base,
            "--capture-output",
            str(case.capture_output),
            "--skill",
            str(ROOT / "start-impl" / "SKILL.md"),
        ]

    def test_green_report_prints_only_its_canonical_receipt(self) -> None:
        case = self.fixture()
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            _patched_gate(result_lines=["gate progress", "chore: report", "a" * 40]),
            patch.object(sys, "argv", ["round_close.py", *self.arguments(case)]),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            status = subject.main()

        receipt = json.loads(stdout.getvalue())
        self.assertEqual(0, status)
        self.assertEqual(1, len(stdout.getvalue().splitlines()))
        self.assertEqual(
            {
                "schema",
                "guide",
                "report",
                "cards",
                "committed_head",
                "capture_owner",
                "capture_owner_forwarded",
                "capture_owner_effective",
            },
            set(receipt),
        )
        self.assertEqual("a" * 40, receipt["committed_head"])
        self.assertNotIn("gate progress", stdout.getvalue())
        self.assertEqual("", stderr.getvalue())

    def test_red_report_refusal_keeps_the_dispatchers_complete_stderr(self) -> None:
        case = self.fixture()
        stdout, stderr = io.StringIO(), io.StringIO()
        gate_stderr = (
            "FAIL: test_broken (tests.test_x.ProbeTests.test_broken)\n"
            "AssertionError: fixture failed"
        )
        original_run = subprocess.run

        def red_gate(argv, **options):
            if any("lifecycle_gate_dispatch.py" in str(part) for part in argv):
                return subprocess.CompletedProcess(
                    argv, 1, stdout="gate stdout", stderr=gate_stderr
                )
            return original_run(argv, **options)

        with (
            patch.object(subject.subprocess, "run", side_effect=red_gate),
            patch.object(sys, "argv", ["round_close.py", *self.arguments(case)]),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            status = subject.main()

        self.assertEqual(1, status)
        self.assertEqual("", stdout.getvalue())
        self.assertIn(gate_stderr, stderr.getvalue())
        self.assertIn("test_broken", stderr.getvalue())


class RoundCloseRetainTests(unittest.TestCase):
    """IMPL-7: the round's generated inputs are retained inside the repository."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.root = self.directory / "repository"
        self.root.mkdir()
        self.records = self.directory / "records"
        self.records.mkdir()

    def retain(self, *extra: str) -> dict[str, Any]:
        return succeeds(
            self,
            "retain",
            "--root",
            str(self.root),
            "--round",
            "12",
            "--from",
            str(self.records),
            *extra,
        )

    def round_directory(self) -> Path:
        return self.root / "docs" / "cycle-state" / "evidence" / "round-12"

    def test_three_small_files_are_copied_and_a_large_one_is_refused_by_name(
        self,
    ) -> None:
        for name in ("capture.json", "collection.json", "gate.txt"):
            (self.records / name).write_text("{}\n", encoding="utf-8")
        (self.records / "rollout.jsonl").write_text("{}\n", encoding="utf-8")
        (self.records / "huge.json").write_text(
            "x" * (subject.RETAINED_BYTE_LIMIT + 1), encoding="utf-8"
        )
        (self.records / "worktree").mkdir()
        result = self.retain()
        self.assertEqual(
            ["capture.json", "collection.json", "gate.txt"],
            sorted(entry["name"] for entry in result["copied"]),
        )
        refused = {entry["name"]: entry["reason"] for entry in result["refused"]}
        self.assertIn("huge.json", refused)
        self.assertIn(str(subject.RETAINED_BYTE_LIMIT), refused["huge.json"])
        self.assertIn("rollout.jsonl", refused)
        self.assertIn("worktree", refused)
        self.assertEqual(
            {"capture.json", "collection.json", "gate.txt", "RETENTION.md"},
            {path.name for path in self.round_directory().iterdir()},
        )

    def test_a_name_resolving_outside_the_records_directory_refuses(self) -> None:
        (self.directory / "elsewhere.json").write_text("{}\n", encoding="utf-8")
        error = refuses(
            self,
            "retain",
            "--root",
            str(self.root),
            "--round",
            "12",
            "--from",
            str(self.records),
            "--file",
            "../elsewhere.json",
        )
        self.assertIn("outside the records directory", error)
        self.assertFalse(self.round_directory().exists())

    def test_a_records_directory_that_is_gone_is_retained_as_an_empty_round(
        self,
    ) -> None:
        self.records.rmdir()
        result = self.retain()
        self.assertEqual([], result["copied"])
        note = (self.round_directory() / "RETENTION.md").read_text(encoding="utf-8")
        self.assertIn("absent at retention time", note)
        self.assertIn(str(self.records), note)
        self.assertEqual(
            {"RETENTION.md"}, {path.name for path in self.round_directory().iterdir()}
        )


def budget_decision(bound: int, parent: str = "none — standalone goal") -> str:
    return (
        "**Status:** approved\n"
        "**Goal doc:** `docs/impl-guides/first-guide-goal.md`\n"
        "**First guide:** `docs/impl-guides/first-guide.md`\n"
        f"**Cycle plan:** `{parent}`\n"
        f"**New round bound:** {bound}\n"
    )


class RoundCloseReplayTests(unittest.TestCase):
    """IMPL-1: the phase machine is replayed over the registers, not narrated."""

    GUIDE = "docs/impl-guides/first-guide.md"
    SOURCE = "docs/audits/source.md"
    GUIDE_REF = identity("docs/impl-guides/first-guide.md")
    SOURCE_REF = identity("docs/audits/source.md")

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.ledger = self.directory / "ledger.md"
        self.ledger.write_text(
            LEDGER.replace(
                "|---|---|---|---|---|---|---|---|---|---|---|---|",
                "|---|---|---|---|---|---|---|---|---|---|---|---|\n"
                "| 0 | 0 | intake | `"
                + "a" * 64
                + "` · 1 | — | — | — | `"
                + self.GUIDE_REF
                + "` | 0 | baseline | none fired | none |",
            ),
            encoding="utf-8",
        )
        self.stages = self.directory / "stages.md"
        self.stages.write_text(
            STAGES.replace(f"`{STAGE_OLDER_REF}`", f"`{self.GUIDE_REF}`"),
            encoding="utf-8",
        )
        self.facts = self.directory / "replay-facts.json"
        self.write_package_artifacts()
        self.facts.write_text(json.dumps(self.package()), encoding="utf-8")
        git(self.directory, "init", "--quiet")
        git(self.directory, "config", "user.email", "resume@example.invalid")
        git(self.directory, "config", "user.name", "Resume")
        git(self.directory, "add", "--all", "--")
        git(self.directory, "commit", "--quiet", "--message", "initial package")

    def write_package_artifacts(
        self, *, bound: int = 50, parent: str = "none — standalone goal"
    ) -> None:
        goal = str(Path(self.GUIDE).with_name(Path(self.GUIDE).stem + "-goal.md"))
        goal_ref = identity(goal)
        parent_ref = identity(parent)
        package = (
            f"**Goal doc:** `{goal_ref}`\n**First guide:** `{self.GUIDE_REF}`\n"
            f"**Parent cycle:** `{parent_ref}`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        docs = {
            goal: f"# Goal\n\n{package}**Source reports:** `{self.SOURCE_REF}`\n"
            f"**Round bound:** {bound}\n\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n| BC-1 | preserved | read product |\n",
            self.GUIDE: f"# Implementation guide\n\n{package}\n## Cards\n\n"
            f"### IMPL-1: Product path\n\n**Source:** `{self.SOURCE_REF}#OP-01`\n"
            "\n#### Scope\n- Files: `src/path.py`\n\n## Execution plan\n\n"
            "### Guide execution wave 1\n\n"
            "- **Agent 1 — Workstream A: Product** — IMPL-1 — files: `src/path.py` — complexity: M — reasoning: high\n",
            self.SOURCE: "# Source\n\n## Findings\n\n| ID | Severity | Description |\n"
            "|---|---|---|\n| OP-01 | medium | preserved requirement |\n",
        }
        if parent != "none — standalone goal":
            docs[parent] = f"# Cycle\n\n{package}**Round bound:** {bound}\n"
        for path, text in docs.items():
            target = self.directory / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")

    def package(self) -> dict[str, Any]:
        return {
            "pointers": {
                "root_sources": [self.SOURCE_REF],
                "work_source": self.SOURCE_REF,
                "closure_guide": self.GUIDE_REF,
                "current_guide": self.GUIDE,
                "severity_floor": "medium",
                "round_bound": 50,
                "target_open_refs": [f"{self.SOURCE_REF}#OP-01"],
                "global_open_set": [f"{self.SOURCE_REF}#OP-01"],
            },
            "terminal_context": {
                "goal_doc": identity(
                    str(Path(self.GUIDE).with_name(Path(self.GUIDE).stem + "-goal.md"))
                ),
                "goal_sha256": hashlib.sha256(
                    (
                        self.directory
                        / Path(self.GUIDE).with_name(Path(self.GUIDE).stem + "-goal.md")
                    ).read_bytes()
                ).hexdigest(),
                "first_guide": self.GUIDE_REF,
                "parent_cycle": identity("none — standalone goal"),
                "entry_guide": self.GUIDE,
                "severity_floor": "medium",
                "start_profile": "default",
                "business_criterion_ids": ["BC-1"],
            },
            "target_cards": [f"{self.GUIDE_REF}#IMPL-1"],
            "target_findings": [f"{self.SOURCE_REF}#OP-01"],
            "attempted_cards": [f"{self.GUIDE_REF}#IMPL-1"],
        }

    def replay(self) -> dict[str, Any]:
        return succeeds(
            self,
            "replay",
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.ledger),
            "--stages",
            str(self.stages),
        )

    def test_the_admission_the_machine_returns_is_printed_with_its_round(self) -> None:
        result = self.replay()
        self.assertEqual("implement", result["phase"])
        self.assertIsNone(result["blocked"])
        self.assertEqual(
            {
                "guide": self.GUIDE,
                "delivery_round": 1,
                "round_bound": 50,
                "attempted_cards": [f"{self.GUIDE_REF}#IMPL-1"],
            },
            result["admission"],
        )
        self.assertEqual("0", result["previous_observation"][0])

    def test_package_commands_match_the_machine_without_starting_it(self) -> None:
        contract = subject._phase_contract()
        for spent in (0, 3, 50):
            with self.subTest(spent=spent):
                if spent:
                    self.prepare_committed_resume(spent=spent, bound=50)
                facts = subject._package_facts(self.facts)
                pointers, context = subject._package_bootstrap(contract, facts)
                if spent:
                    from dataclasses import replace

                    pointers = replace(
                        pointers,
                        current_guide=subject.canonical_ref(pointers.current_guide),
                    )
                    context = replace(context, entry_guide=pointers.current_guide)
                cards = frozenset(facts["target_cards"])
                findings = frozenset(facts["target_findings"])
                machine = contract.DeliveryPhaseMachine(
                    pointers=pointers,
                    target_cards=cards,
                    target_findings=findings,
                    terminal_context=context,
                )
                machine._install_delivery_round(spent)
                blocked = machine.begin_implementation_attempt(
                    guide=pointers.current_guide, attempted_cards=cards
                )
                attempt = machine.pointers.pending_implementation_attempt
                expected = (
                    None
                    if attempt is None
                    else {
                        "guide": attempt.guide,
                        "delivery_round": attempt.delivery_round,
                        "round_bound": attempt.round_bound,
                        "attempted_cards": sorted(attempt.attempted_cards),
                    }
                )
                with patch.object(
                    contract, "DeliveryPhaseMachine", side_effect=AssertionError
                ):
                    result = self.replay()
                    identity = succeeds(
                        self, "package-preflight", "--facts", str(self.facts)
                    )
                    if blocked is None:
                        draft = self.preflight()
                        self.assertEqual(
                            {**result, "schema": "package-preflight-v1"}, draft
                        )
                self.assertEqual("package-identity-preflight-v1", identity["schema"])
                self.assertEqual(
                    (
                        str(machine.phase),
                        expected,
                        None if blocked is None else blocked.render(),
                        None,
                    ),
                    (
                        result["phase"],
                        result["admission"],
                        result["blocked"],
                        result["inherited_verification_head"],
                    ),
                )

    def test_both_package_readers_refuse_cost_over_the_bound(self) -> None:
        self.prepare_committed_resume(spent=51, bound=50)
        expected = "round close blocked: committed ledger spent rounds exceed the active round bound\n"
        self.assertEqual(expected, self.refusal())
        self.assertEqual(
            expected,
            refuses(
                self,
                "package-preflight",
                "--root",
                str(self.directory),
                "--facts",
                str(self.facts),
                "--ledger",
                str(self.ledger),
                "--stages",
                str(self.stages),
            ),
        )

    def test_committed_cost_keeps_the_package_refusal_reasons(self) -> None:
        self.prepare_committed_resume(spent=3, bound=50)
        cases = (
            (
                "terminal_context",
                "entry_guide",
                "docs/impl-guides/other.md",
                "committed ledger terminal context must equal the current package and guide",
            ),
            (
                "terminal_context",
                "severity_floor",
                "low",
                "committed ledger terminal context must equal the current package and guide",
            ),
            (
                "pointers",
                "closure_guide",
                "docs/impl-guides/other.md",
                "committed ledger bootstrap closure guide must equal the package first guide",
            ),
            (
                "pointers",
                "target_open_refs",
                [],
                "committed ledger bootstrap target refs must equal the current target findings",
            ),
        )
        original = self.facts.read_text(encoding="utf-8")
        package_argv = [
            "package-preflight",
            "--root",
            str(self.directory),
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.ledger),
            "--stages",
            str(self.stages),
        ]
        for section, key, value, reason in cases:
            with self.subTest(field=key):
                facts = json.loads(original)
                facts[section][key] = value
                self.save_facts(facts)
                expected = f"round close blocked: {reason}\n"
                self.assertEqual(
                    (expected, expected),
                    (self.refusal(), refuses(self, *package_argv)),
                )

    def test_a_stage_table_naming_another_guide_refuses_the_replay(self) -> None:
        self.stages.write_text(STAGES, encoding="utf-8")
        error = refuses(
            self,
            "replay",
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.ledger),
            "--stages",
            str(self.stages),
        )
        self.assertIn("replay/stages", error)
        self.assertIn(STAGE_OLDER_REF, error)

    def test_an_older_guides_forward_move_keeps_the_newest_guide_in_flight(
        self,
    ) -> None:
        # OP-33: moving an older guide forward appends its row after the newest
        # guide's; the guide in flight is still the newest the table introduces.
        older = STAGE_OLDER_REF
        self.stages.write_text(
            STAGES.replace(
                f"| `{older}` | done | done | done |",
                f"| `{older}` | **owed** | **owed** | **owed** |\n"
                f"| `{self.GUIDE}` | **owed** | **owed** | **owed** |",
            ),
            encoding="utf-8",
        )
        moved = succeeds(
            self,
            "stage-row",
            "--stages",
            str(self.stages),
            "--guide",
            older,
            "--impl",
            "**in flight**",
            "--impl-verify",
            "**owed**",
            "--outcome-review",
            "**owed**",
        )
        self.assertEqual("appended", moved["stages"]["state"])
        self.assertEqual(
            f"`{older}`",
            last_stage(self.stages)[0],
        )
        self.assertEqual(self.GUIDE, self.replay()["admission"]["guide"])

    def test_a_card_outside_the_target_selection_is_refused_by_the_machine(
        self,
    ) -> None:
        facts = self.package()
        facts["attempted_cards"] = [f"{self.GUIDE_REF}#IMPL-2"]
        self.facts.write_text(json.dumps(facts), encoding="utf-8")
        self.assertIn("repair selection", self.refusal())

    def refusal(self) -> str:
        return refuses(
            self,
            "replay",
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.ledger),
            "--stages",
            str(self.stages),
        )

    def prepare_committed_resume(self, *, spent: int = 28, bound: int = 50) -> None:
        parent = "docs/impl-guides/cycle.md"
        goal = str(Path(self.GUIDE).with_name(Path(self.GUIDE).stem + "-goal.md"))
        self.write_package_artifacts(bound=bound, parent=parent)
        row = (
            f"| 27 | {spent} | outcome review | `{'a' * 64}` · 1 | **empty** | "
            f"**empty** | `{self.SOURCE_REF}#OP-01` | `{self.GUIDE_REF}` | measured | "
            "**ELI5:** retained | gate | none |"
        )
        self.ledger.write_text(
            LEDGER.replace(
                "# Iteration ledger — fixture\n",
                f"# Iteration ledger — fixture\n\n**Cycle plan:** `{identity(parent)}`\n",
            ).replace(
                "|---|---|---|---|---|---|---|---|---|---|---|---|\n",
                "|---|---|---|---|---|---|---|---|---|---|---|---|\n" + row + "\n",
            ),
            encoding="utf-8",
        )
        facts = self.package()
        facts["pointers"]["round_bound"] = bound
        facts["terminal_context"].update(
            goal_doc=identity(goal),
            goal_sha256=hashlib.sha256(
                (self.directory / goal).read_bytes()
            ).hexdigest(),
            parent_cycle=identity(parent),
        )
        self.facts.write_text(json.dumps(facts), encoding="utf-8")
        git(self.directory, "init", "--quiet")
        git(self.directory, "config", "user.email", "resume@example.invalid")
        git(self.directory, "config", "user.name", "Resume")
        git(self.directory, "add", "--all", "--")
        git(self.directory, "commit", "--quiet", "--message", "resume facts")

    def test_committed_ledger_resumes_cost_only_at_the_next_round(self) -> None:
        self.prepare_committed_resume()
        result = self.replay()
        self.assertEqual(result["committed_ledger_cost"]["spent_rounds"], 28)
        self.assertEqual(result["admission"]["delivery_round"], 29)
        self.assertEqual(result["prior_verdict"], "unavailable")
        self.assertIsNone(result["inherited_verification_head"])

    def test_budget_amendments_bind_each_visible_field_and_monotonic_limit(
        self,
    ) -> None:
        self.prepare_committed_resume(spent=5, bound=5)
        root = self.directory.resolve()
        package = subject._resume_package_tuple((root / self.GUIDE).read_text())
        first = "docs/cycle-state/decisions-1.md"
        (root / first).parent.mkdir()
        approved = budget_decision(10, package["Parent cycle"])
        (root / first).write_text(approved + "**New stall window:** 3\n")
        cases = [
            (approved.replace(line, replacement), line.split(":")[0][2:])
            for line in approved.splitlines()
            for replacement in (
                "",
                line + "\n" + line,
                f"<!-- {line} -->",
                line + " invalid",
            )
        ]
        cases.extend(
            (approved.replace("10", value), "New round bound")
            for value in ("0", "-1", "5", "4", "5.5", "+10")
        )
        cases.extend(
            (
                approved.replace("10", "15") + f"**New stall window:** {window}\n",
                "New stall window",
            )
            for window in ("", "one", "2.5", "1", "2")
        )
        for index, (text, _) in enumerate(cases):
            (root / f"docs/cycle-state/bad-decisions-{index}.md").write_text(text)
        git(root, "add", "docs/cycle-state")
        git(root, "commit", "-qm", "approval fixtures")
        for index, (text, label) in enumerate(cases):
            path = f"docs/cycle-state/bad-decisions-{index}.md"
            chain = [first, path] if label == "New stall window" else [path]
            with (
                self.subTest(text=text),
                self.assertRaises(subject.RoundCloseError) as error,
            ):
                subject._resume_budget(root, package, chain)
            self.assertIn(path, str(error.exception))
            self.assertIn(label, str(error.exception))
            self.assertEqual(1, str(error.exception).count("Next:"))
        for path in (
            first,
            "docs/cycle-state/../cycle-state/decisions-1.md",
            self.GUIDE,
        ):
            with (
                self.subTest(path=path),
                self.assertRaises(subject.RoundCloseError) as error,
            ):
                subject._resume_budget(root, package, [first, path])
            self.assertIn(path, str(error.exception))
        alias = "docs/cycle-state/decisions-link.md"
        (root / alias).symlink_to(root / first)
        with self.assertRaisesRegex(subject.RoundCloseError, "committed file directly"):
            subject._resume_budget(root, package, [alias])
        parent = subject.artifact_file(root, package["Parent cycle"])
        parent.write_text(
            parent.read_text().replace("**Round bound:** 5", "**Round bound:** 10")
        )
        git(root, "commit", "-qam", "disagreeing original plan")
        with self.assertRaisesRegex(
            subject.RoundCloseError, "parent cycle Round bound differs"
        ):
            subject._resume_budget(root, package, [first])
        parent.write_text(parent.read_text().replace(self.GUIDE_REF, "other.md"))
        git(root, "commit", "-qam", "disagreeing original identity")
        with self.assertRaisesRegex(
            subject.RoundCloseError, "parent cycle package identity"
        ):
            subject._resume_budget(root, package, [first])

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_unverified_observation_refuses_uncommitted_or_changed_decision_before_writes(
        self,
    ) -> None:
        self.prepare_committed_resume(spent=5, bound=5)
        (self.directory / self.SOURCE).write_text(REPORT.format(name="source.md"))
        git(self.directory, "commit", "-qam", "initial findings")
        path = "docs/cycle-state/decisions-approval.md"
        approval = self.directory / path
        approval.parent.mkdir()
        approval.write_text(budget_decision(10, "docs/impl-guides/cycle.md"))
        for reason in (
            "unavailable",
            "uncommitted changes",
            "ledger Cycle plan differs",
        ):
            if reason == "uncommitted changes":
                git(self.directory, "add", path)
                git(self.directory, "commit", "-qm", "approval")
                approval.write_text(approval.read_text().replace("10", "15"))
            if reason == "ledger Cycle plan differs":
                approval.write_text(budget_decision(10, "docs/impl-guides/cycle.md"))
                self.ledger.write_text(
                    self.ledger.read_text().replace("cycle.md", "wrong.md")
                )
            before = self.ledger.read_bytes()
            error = refuses(
                self,
                "observe",
                "--root",
                str(self.directory),
                "--ledger",
                str(self.ledger),
                "--guide",
                self.GUIDE,
                "--iter",
                "0",
                "--delivery-round",
                "5",
                "--phase",
                "initial",
                "--round-cost",
                "5",
                "--progress",
                "ready",
                "--gate",
                "none",
                "--terminator",
                "none",
                "--budget-amendment",
                path,
            )
            if reason != "ledger Cycle plan differs":
                self.assertIn(path, error)
            self.assertIn(reason, error)
            self.assertEqual(before, self.ledger.read_bytes())
            self.assertFalse((self.directory / subject.EVIDENCE_ROOT).exists())

    def test_stale_or_contradictory_committed_ledger_refuses(self) -> None:
        self.prepare_committed_resume()
        self.ledger.write_text(
            self.ledger.read_text(encoding="utf-8") + "\nchanged\n",
            encoding="utf-8",
        )
        self.assertEqual(
            self.refusal(),
            "round close blocked: replay/ledger: committed ledger path has staged "
            f"or working-tree changes{tail(subject.NEXT_COMMIT)}\n",
        )

    def test_spent_bound_prevents_a_resumed_launch(self) -> None:
        self.prepare_committed_resume(spent=50, bound=50)
        result = self.replay()
        self.assertIsNone(result["admission"])
        self.assertIn("delivery round bound reached", result["blocked"])
        self.assertEqual(result["prior_verdict"], "unavailable")
        argv = ["package-preflight", "--root", str(self.directory)]
        argv += ["--facts", str(self.facts), "--ledger", str(self.ledger)]
        argv += ["--stages", str(self.stages)]
        refusal = refuses(self, *argv)
        self.assertIn("no executable next attempt", refusal)
        # The BOUND handover's route: the budget amendment, then this command.
        command = shlex.join(["python3", str(ROUND_CLOSE_TOOL), *argv])
        self.assertEqual(
            "Next: " + subject.NEXT_BUDGET_AMENDMENT.format(command=command),
            refusal.splitlines()[-1],
        )

    def preflight(self) -> dict[str, Any]:
        return succeeds(
            self,
            "package-preflight",
            "--root",
            str(self.directory),
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.ledger),
            "--stages",
            str(self.stages),
        )

    def save_facts(self, facts: dict[str, Any]) -> None:
        self.facts.write_text(json.dumps(facts), encoding="utf-8")

    def assert_refused(self, diagnostic: str) -> None:
        """Run the CLI and inspect its live refusal, separate from fixture reads."""
        self.assertIn(diagnostic, self.refusal())

    def test_invalid_intake_is_rejected_before_any_package_files_are_read(self) -> None:
        for bound in ("unlimited", "bez limitu", "14", True, 14.5, 0, -1):
            with self.subTest(bound=bound):
                facts = self.package()
                facts["pointers"]["round_bound"] = bound
                self.save_facts(facts)
                self.assertIn(
                    "positive int",
                    refuses(self, "package-preflight", "--facts", str(self.facts)),
                )
        facts = self.package()
        facts["terminal_context"]["goal_doc"] = "docs/impl-guides/source-goal.md"
        self.save_facts(facts)
        self.assertIn(
            "derived from the exact first guide",
            refuses(self, "package-preflight", "--facts", str(self.facts)),
        )
        self.save_facts(self.package())
        identity = succeeds(self, "package-preflight", "--facts", str(self.facts))
        self.assertEqual("package-identity-preflight-v1", identity["schema"])
        self.assertIn("no execution admission", identity["limitation"])
        self.assertIn(
            "needs --root, --ledger and --stages",
            refuses(
                self,
                "package-preflight",
                "--facts",
                str(self.facts),
                "--root",
                str(self.directory),
            ),
        )

    def test_identity_preflight_accepts_product_ids_and_rejects_malformed_refs(
        self,
    ) -> None:
        source = "docs/audits/product-review-report-v1.md"

        for identifier in ("PROD-11", "PR-01"):
            with self.subTest(identifier=identifier):
                ref = f"{source}#{identifier}"
                facts = self.package()
                facts["pointers"]["root_sources"] = [source]
                facts["pointers"]["work_source"] = source
                facts["pointers"]["target_open_refs"] = [ref]
                facts["pointers"]["global_open_set"] = [ref]
                facts["target_findings"] = [ref]
                self.save_facts(facts)
                identity = succeeds(
                    self, "package-preflight", "--facts", str(self.facts)
                )
                self.assertEqual("package-identity-preflight-v1", identity["schema"])

        malformed_refs = (
            (f"{source}#PROD-11 extra", "not one exact Markdown identity"),
            (f"{source}#PROD-11#OP-01", "one exact Markdown path"),
            (
                "docs/audits/product-review-report-*.md#PROD-11",
                "discovery syntax",
            ),
        )
        for ref, diagnostic in malformed_refs:
            with self.subTest(ref=ref):
                facts = self.package()
                facts["pointers"]["root_sources"] = [source]
                facts["pointers"]["work_source"] = source
                facts["pointers"]["target_open_refs"] = [ref]
                facts["pointers"]["global_open_set"] = [ref]
                facts["target_findings"] = [ref]
                self.save_facts(facts)
                self.assertIn(
                    diagnostic,
                    refuses(self, "package-preflight", "--facts", str(self.facts)),
                )

    def test_preflight_binds_goal_sources_cards_budget_and_final_ownership(
        self,
    ) -> None:
        self.assertEqual("package-preflight-v1", self.preflight()["schema"])
        cases = (
            (
                "goal_doc",
                "**First guide:**",
                "**First guide:** `foreign.md` ",
                "Goal tuple",
            ),
            ("goal_doc", "BC-1 | preserved", "BC-2 | preserved", "Goal digest"),
            (
                "goal_doc",
                "**Round bound:** 50",
                "**Round bound:** unlimited",
                "Goal digest",
            ),
            ("first_guide", "#OP-01`", "#OP-02`", "target findings"),
            (
                "first_guide",
                "- Files: `src/path.py`",
                "- Files: `src/path.py`, `cli/control.py`",
                "ownership",
            ),
        )
        for field, before, after, message in cases:
            with self.subTest(field=field, after=after):
                path = self.directory / physical_path(
                    self.directory, self.package()["terminal_context"][field]
                )
                original = path.read_text()
                path.write_text(original.replace(before, after))
                try:
                    self.assert_refused(message)
                finally:
                    path.write_text(original)
        facts = self.package()
        goal = self.directory / physical_path(
            self.directory, facts["terminal_context"]["goal_doc"]
        )
        goal.write_text(
            goal.read_text().replace(
                "**Round bound:** 50", "**Budget state:** pending\n**Round bound:** 50"
            )
        )
        self.save_facts(self.package())
        self.assert_refused("budget is not approved")

    def test_package_budget_ignores_fenced_approval_and_refuses_duplicates(
        self,
    ) -> None:
        facts = self.package()
        goal = self.directory / physical_path(
            self.directory, facts["terminal_context"]["goal_doc"]
        )
        original = goal.read_text()
        for metadata, expected in (
            (
                "```md\n**Budget state:** approved\n```\n**Budget state:** pending\n",
                "budget is not approved",
            ),
            (
                "**Budget state:** approved\n**Budget state:** pending\n",
                "duplicate Budget state",
            ),
            ("**Round bound:** 50\n", "duplicate Round bound"),
        ):
            with self.subTest(metadata=metadata):
                goal.write_text(
                    original.replace(
                        "## Business acceptance criteria",
                        metadata + "\n## Business acceptance criteria",
                    )
                )
                self.save_facts(self.package())
                self.assert_refused(expected)
        goal.write_text(original)

    def prepare_metadata_correction(self) -> tuple[str, str]:
        """Asystent shape: attempted wrong Goal, eleven costs, new clean branch."""
        self.prepare_committed_resume(spent=11, bound=14)
        old_facts = json.loads(self.facts.read_text())
        old_goal = old_facts["terminal_context"]["goal_doc"]
        malformed_goal = "docs/impl-guides/source-goal.md"
        old_parent = old_facts["terminal_context"]["parent_cycle"]
        old_guide = self.GUIDE
        for name in (old_goal, old_parent, old_guide):
            path = self.directory / physical_path(self.directory, name)
            path.write_text(
                path.read_text().replace(old_goal, identity(malformed_goal))
            )
        (self.directory / physical_path(self.directory, old_goal)).rename(
            self.directory / malformed_goal
        )
        git(self.directory, "add", "--all", "--")
        git(
            self.directory,
            "commit",
            "--quiet",
            "--message",
            "eleven attempted rounds with malformed Goal",
        )
        predecessor_commit = git(self.directory, "rev-parse", "HEAD").strip()
        predecessor_hash = hashlib.sha256(self.ledger.read_bytes()).hexdigest()
        old_ledger = self.ledger
        self.GUIDE = "docs/impl-guides/recovery-guide.md"
        self.GUIDE_REF = identity(self.GUIDE)
        parent = "docs/impl-guides/recovery-cycle.md"
        self.write_package_artifacts(bound=14, parent=parent)
        goal = self.directory / "docs/impl-guides/recovery-guide-goal.md"
        goal.write_text(
            goal.read_text().replace(
                "## Business acceptance criteria",
                (
                    f"**Migration predecessor:** `{identity(malformed_goal)}`, `{identity(old_guide)}`, `{old_parent}`\n\n"
                    "## Business acceptance criteria"
                ),
            )
        )
        self.ledger = self.directory / "successor-ledger.md"
        self.ledger.write_text(
            old_ledger.read_text()
            .replace(old_parent, identity(parent))
            .replace(identity(old_guide), identity(self.GUIDE))
            + f"\n**Cost predecessor:** `ledger.md` at `{predecessor_commit}`\n"
            + f"**Predecessor SHA-256:** `{predecessor_hash}`\n"
        )
        self.stages.write_text(
            STAGES.replace(f"`{STAGE_OLDER_REF}`", f"`{identity(self.GUIDE)}`")
        )
        facts = self.package()
        facts["pointers"]["round_bound"] = 14
        facts["terminal_context"]["parent_cycle"] = identity(parent)
        self.save_facts(facts)
        return predecessor_commit, predecessor_hash

    def test_eleven_attempt_metadata_correction_preflight_then_real_replay(
        self,
    ) -> None:
        predecessor_commit, predecessor_hash = self.prepare_metadata_correction()
        preview = self.preflight()
        self.assertEqual(12, preview["admission"]["delivery_round"])
        self.assertEqual(14, preview["admission"]["round_bound"])
        self.assertEqual(
            predecessor_hash,
            preview["metadata_correction_predecessor"]["ledger_sha256"],
        )
        self.assertEqual(11, preview["committed_ledger_cost"]["spent_rounds"])
        self.assertIsNone(preview["inherited_verification_head"])
        self.assertEqual("unavailable", preview["prior_verdict"])
        self.assert_refused("staged or working-tree changes")
        git(self.directory, "add", "--all", "--")
        git(
            self.directory,
            "commit",
            "--quiet",
            "--message",
            "explicit metadata successor",
        )
        replay = self.replay()
        self.assertEqual(12, replay["admission"]["delivery_round"])
        self.assertEqual(
            predecessor_commit,
            replay["metadata_correction_predecessor"]["ledger_commit"],
        )
        self.assertIsNone(replay["inherited_verification_head"])
        self.assertEqual(
            predecessor_hash,
            hashlib.sha256((self.directory / "ledger.md").read_bytes()).hexdigest(),
        )
        self.assertEqual(
            [identity(f"{self.SOURCE}#OP-01")],
            json.loads(self.facts.read_text())["target_findings"],
        )
        # The permanent predecessor proves baseline 11, not a lifetime ceiling.
        text = self.ledger.read_text()
        row = next(line for line in text.splitlines() if line.startswith("| 27 |"))
        self.ledger.write_text(
            text.replace(row, row + "\n" + row.replace("| 27 | 11 |", "| 28 | 12 |"))
        )
        git(self.directory, "add", "--all", "--")
        git(self.directory, "commit", "--quiet", "--message", "record twelfth attempt")
        next_replay = self.replay()
        self.assertEqual(13, next_replay["admission"]["delivery_round"])
        self.assertEqual(12, next_replay["committed_ledger_cost"]["spent_rounds"])
        self.assertEqual(
            11, next_replay["metadata_correction_predecessor"]["spent_rounds"]
        )
        self.assertEqual(13, self.preflight()["admission"]["delivery_round"])
        for altered in (0, 10):
            self.ledger.write_text(
                self.ledger.read_text().replace("| 27 | 11 |", f"| 27 | {altered} |")
            )
            self.assert_refused("preserved exactly in the baseline")
            self.ledger.write_text(
                self.ledger.read_text().replace(f"| 27 | {altered} |", "| 27 | 11 |")
            )

    def test_metadata_correction_cannot_reset_cost_or_rewrite_requirements(
        self,
    ) -> None:
        self.prepare_metadata_correction()
        original = self.ledger.read_text()
        self.ledger.write_text(
            original + "\n**Cost predecessor:** `foreign.md` at `" + "a" * 40 + "`\n"
        )
        self.assert_refused("duplicate Cost predecessor")
        self.ledger.write_text(original.replace("| 27 | 11 |", "| 27 | 0 |"))
        self.assert_refused("delivery rounds must be preserved")
        self.ledger.write_text(
            original.replace(
                "**Predecessor SHA-256:** `", "**Predecessor SHA-256:** `0"
            )
        )
        self.assert_refused("ledger digest differs")
        self.ledger.write_text(original)
        source = self.directory / self.SOURCE
        source.write_text(
            source.read_text().replace("preserved requirement", "weakened requirement")
        )
        self.assert_refused("cannot rewrite source requirements")
        source.write_text(
            source.read_text().replace("weakened requirement", "preserved requirement")
        )
        goal = self.directory / physical_path(
            self.directory, self.package()["terminal_context"]["goal_doc"]
        )
        goal.write_text(goal.read_text().replace("BC-1 | preserved", "BC-1 | weakened"))
        facts = json.loads(self.facts.read_text())
        facts["terminal_context"]["goal_sha256"] = hashlib.sha256(
            goal.read_bytes()
        ).hexdigest()
        self.save_facts(facts)
        self.assert_refused("cannot change business criteria")

    def test_exact_iv_source_and_partial_open_subset_remain_valid(self) -> None:
        verify = "docs/impl-guides/source-verify-report-20260920-1300.md"
        path = self.directory / verify
        path.write_text(
            "# Verification\n\n## Findings\n\n| ID | Severity | Description |\n|---|---|---|\n| IV-01 | medium | correction |\n"
        )
        guide = self.directory / self.GUIDE
        guide.write_text(
            guide.read_text().replace(
                f"`{identity(self.SOURCE)}#OP-01`",
                f"`{identity(self.SOURCE)}#OP-01`, `{identity(verify)}#IV-01`",
            )
        )
        facts = self.package()
        facts["pointers"]["work_source"] = identity(verify)
        facts["target_findings"].append(f"{identity(verify)}#IV-01")
        facts["pointers"]["target_open_refs"] = [f"{identity(verify)}#IV-01"]
        facts["pointers"]["global_open_set"] = [f"{identity(verify)}#IV-01"]
        self.save_facts(facts)
        self.assertEqual(1, self.preflight()["admission"]["delivery_round"])


class SplitRegisterTests(unittest.TestCase):
    """Display, replay and append must agree even when register rows are split."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.register = Path(scratch.name) / "register.md"

    @staticmethod
    def ledger_table(iteration: int) -> str:
        return (
            "| Iter | Progress |\n|---|---|\n"
            f"| {iteration} | **ELI5:** iteration {iteration} |\n"
        )

    def test_numeric_latest_wins_across_headers_and_headerless_blocks(self) -> None:
        for later_header in (False, True):
            for first, later in ((24, 25), (25, 24)):
                with self.subTest(later_header=later_header, first=first, later=later):
                    continuation = self.ledger_table(later)
                    if not later_header:
                        continuation = continuation.splitlines(keepends=True)[-1]
                    self.register.write_text(
                        self.ledger_table(first)
                        + "\n## Later block\n\n"
                        + continuation,
                        encoding="utf-8",
                    )
                    self.assertEqual(
                        "25",
                        newest_row(self.register)["Iter"],
                    )
                    self.assertEqual(
                        "**ELI5:** iteration 25",
                        subject.read_progress_cell(self.register),
                    )

    def test_empty_first_table_does_not_hide_a_later_row(self) -> None:
        self.register.write_text(
            "| Iter | Progress |\n|---|---|\n\n## Continuation\n\n"
            "| 25 | **ELI5:** latest |\n",
            encoding="utf-8",
        )
        self.assertEqual("**ELI5:** latest", subject.read_progress_cell(self.register))

    def test_unrelated_numeric_table_cannot_replace_the_latest_observation(
        self,
    ) -> None:
        self.register.write_text(
            self.ledger_table(25)
            + "\n| Count | Example |\n|---|---|\n| 999 | wrong |\n",
            encoding="utf-8",
        )
        self.assertEqual(
            "**ELI5:** iteration 25", subject.read_progress_cell(self.register)
        )
        self.register.write_text("| Count | Example |\n|---|---|\n| 999 | wrong |\n")
        with self.assertRaisesRegex(subject.RoundCloseError, "no table starting"):
            subject.read_progress_cell(self.register)

    def test_malformed_newest_row_refuses_instead_of_falling_back(self) -> None:
        self.register.write_text(
            self.ledger_table(24) + "\n## Later block\n\n| 25 |\n", encoding="utf-8"
        )
        for reader in (
            subject.read_progress_cell,
            newest_row,
        ):
            with (
                self.subTest(reader=reader),
                self.assertRaisesRegex(
                    subject.RoundCloseError, "is no row of its table"
                ),
            ):
                reader(self.register)

    def test_repeated_header_cannot_silently_reorder_cells(self) -> None:
        self.register.write_text(
            self.ledger_table(24)
            + "\n| Iter | Extra | Progress |\n|---|---|---|\n| 25 | x | **ELI5:** latest |\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(subject.RoundCloseError, "changes its schema"):
            subject.read_progress_cell(self.register)

    def test_append_is_idempotent_across_blocks_and_keeps_the_newest_block(
        self,
    ) -> None:
        for header in (True, False):
            with self.subTest(header=header):
                later = self.ledger_table(25)
                if not header:
                    later = later.splitlines(keepends=True)[-1]
                before = (
                    self.ledger_table(24)
                    + "\n## Later block\n\n"
                    + later
                    + "\n## Tail\n"
                )
                self.register.write_text(before, encoding="utf-8")
                result = subject.append_row(
                    self.register,
                    subject.LEDGER_HEADER,
                    ("25", "**ELI5:** iteration 25"),
                    identity=0,
                    step="observe",
                )
                self.assertEqual("done", result["state"])
                self.assertEqual(before, self.register.read_text())
                subject.append_row(
                    self.register,
                    subject.LEDGER_HEADER,
                    ("26", "**ELI5:** iteration 26"),
                    identity=0,
                    step="observe",
                )
                self.assertEqual(
                    self.register.read_text(),
                    before.replace(
                        "\n\n## Tail", "\n| 26 | **ELI5:** iteration 26 |\n\n## Tail"
                    ),
                )

    def test_stage_register_uses_final_matching_block_and_global_identity(self) -> None:
        later = (
            "| Lifecycle (guide) | impl | impl-verify | outcome-review |\n"
            "|---|---|---|---|\n| `docs/impl-guides/new.md` | done | done | pending |\n"
        )
        before = STAGES + "\n" + later
        self.register.write_text(before, encoding="utf-8")
        self.assertEqual(
            "`docs/impl-guides/new.md`",
            last_stage(self.register)[0],
        )
        result = subject.append_row(
            self.register,
            subject.STAGE_HEADER,
            ("`docs/impl-guides/new.md`", "done", "done", "pending"),
            identity=0,
            step="stage",
        )
        self.assertEqual("done", result["state"])
        self.assertEqual(before, self.register.read_text())


def _unadmitted_resume_history(
    case: unittest.TestCase, *, recovered: bool, outcome: str = "verified"
) -> dict[str, Any]:
    """Build one fresh Goal attempt, optionally backed by an unadmitted act."""
    fixture = RoundCloseReplayTests()
    fixture.setUp()
    case.addCleanup(fixture.doCleanups)
    root, guide, ledger = fixture.directory, fixture.GUIDE, fixture.ledger
    source = fixture.SOURCE
    guide_ref, source_ref = identity(guide), identity(source)
    original = f"{source_ref}#OP-01"
    implementation = "docs/impl-guides/first-guide-impl-report-20260101-1000.md"
    verification = "docs/impl-guides/first-guide-verify-report-20260101-1100.md"
    implementation_ref = identity(implementation)
    verification_ref = identity(verification)

    (root / guide).write_text(
        (root / guide).read_text(encoding="utf-8")
        + f"\n## Handoff\n- Source: `{source_ref}`\n"
        f"- Scope: `{source_ref}#OP-01`\n- State: `planned`\n"
        "- Evidence: `fixture`\n- Next: `/start-impl`\n",
        encoding="utf-8",
    )
    (root / source).write_text(
        (root / source).read_text(encoding="utf-8")
        + "\n## Handoff\n- Source: `operator`\n- Scope: `OP-01`\n"
        "- State: `open`\n- Evidence: `fixture`\n- Next: `/impl-guide`\n",
        encoding="utf-8",
    )
    git(root, "add", "--all")
    git(root, "commit", "--quiet", "--message", "fixture handoff")

    product = root / "src" / "path.py"
    product.parent.mkdir(parents=True, exist_ok=True)
    product.write_text("VALUE = 'recovered'\n", encoding="utf-8")
    git(root, "add", "--", "src/path.py")
    git(root, "commit", "--quiet", "--message", "card bytes [IMPL-1]")
    product_commit = git(root, "rev-parse", "HEAD")
    decision_path = "docs/audits/operator-decisions-fixture.md"
    decision = f"{decision_path}#UW-01"
    if recovered:
        register = root / decision_path
        register.parent.mkdir(parents=True, exist_ok=True)
        register.write_text(
            "| Decision | Guide | Cards | Commits | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| UW-01 | {guide} | IMPL-1 | {product_commit} | missing return | "
            "Mateusz | approved |\n",
            encoding="utf-8",
        )
        git(root, "add", "--", register.relative_to(root).as_posix())
        git(root, "commit", "--quiet", "--message", "approved recovery act")

    guide_text = (root / guide).read_text(encoding="utf-8")
    package = "\n".join(
        line
        for line in guide_text.splitlines()
        if line.startswith("**") and not line.startswith("**Source:")
    )
    deviation = (
        "unadmitted-writer: IMPL-1 — launch not admitted; decision `"
        + decision
        + f"`; commits `{product_commit}`; native record none; tier unknown; "
        "model unknown; effort unknown; cost unknown"
    )
    impl_text = f"""# Implementation report
**Delivery round:** 1 of 50
**Source:** `{guide_ref}`, `none`
{package}
- **Wave gate exit status:** wave 1: 0 (marker present, log 12B)
- **Result commit:** `{product_commit}`

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{guide_ref}#IMPL-1` | implemented | recovered bytes |

## Deviations from plan
{"- " + deviation if recovered else "none"}

## Handoff
- Source: `{guide_ref}`
- Scope: `{guide_ref}#IMPL-1`
- State: `implemented`
- Evidence: `recovered card bytes`
- Next: `/impl-verify`
"""
    (root / implementation).write_text(impl_text, encoding="utf-8")
    verification_open: list[str] = []
    finding_rows = ""
    if outcome == "partial":
        iv = f"{verification_ref}#IV-01"
        verification_open = [iv]
        finding_rows = (
            "\n## Findings\n| ID | Card | Severity | Problem |\n"
            "|---|---|---|---|\n| IV-01 | IMPL-1 | medium | measurement remains open |\n"
        )
    verify_outcome = outcome
    verification_text = f"""# Verification
**Delivery round:** 1 of 50
**Source:** `{guide_ref}`, `{implementation_ref}`, `none`
{package}
**Previous verification-chain head:** `none`
## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 1/1 |
| quality gates | PASS | `./check.sh` exit 0; stages 1/1 |
| holistic audit | PASS | See `## Holistic audit`; completed independent walk |

## Holistic audit
Independent walk found the remaining product gap recorded below.

## Protected independent admission

```json
{{"fixture": "independence validation is isolated in these chain tests"}}
```

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{guide_ref}#IMPL-1` | {verify_outcome} | independent observed behavior |
{finding_rows}
## Handoff
- Source: `{guide_ref}`
- Scope: `{guide_ref}#IMPL-1`{", IV-01" if outcome == "partial" else ""}
- State: `{verify_outcome}`
- Evidence: `independent fixture verification`
- Next: `none`
"""
    (root / verification).write_text(verification_text, encoding="utf-8")

    opened = [original, *verification_open] if verification_open else []
    digest = subject.open_set_digest(opened)
    left = original if not verification_open else "none"
    entered = (
        ", ".join(f"`{ref}`" for ref in verification_open)
        if verification_open
        else "none"
    )
    target_subset = ", ".join(f"`{ref}`" for ref in opened) if opened else "none"
    progress = "verified" if outcome == "verified" else "partial"
    first = (
        f"| 0 | 0 | intake | `{subject.open_set_digest([original])}` · 1 | "
        f"none | none | `{original}` | `{guide_ref}` | 0 | baseline | none fired | none |"
    )
    last = (
        f"| 1 | 1 | verify-complete | `{digest}` · {len(opened)} | `{left}` | "
        f"{entered} | {target_subset} | `{guide_ref}` | 1 | {progress} | none | none |"
    )
    (root / ledger.relative_to(root)).write_text(
        "**Cycle plan:** `none — standalone goal`\n\n"
        + LEDGER.replace(
            "\n## A prose section",
            "\n" + first + "\n" + last + "\n\n## A prose section",
        ),
        encoding="utf-8",
    )
    git(root, "add", "--all")
    git(root, "commit", "--quiet", "--message", "fresh round verification")
    return {
        "fixture": fixture,
        "root": root,
        "guide": guide,
        "implementation": implementation,
        "verification": verification,
        "ledger": ledger,
        "deviation": deviation,
    }


class RoundCloseResumeTests(unittest.TestCase):
    """A reduced round-12 history: historical cost + corrected report + fresh verdict."""

    def setUp(self) -> None:
        fixture = RoundCloseReplayTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.fixture = fixture
        self.root = fixture.directory
        self.guide = fixture.GUIDE
        self.ledger = fixture.ledger
        self.impl = "docs/impl-guides/first-guide-impl-report-20260101-1000.md"
        self.verification = (
            "docs/impl-guides/first-guide-verify-report-20260101-1100.md"
        )
        guide_ref = identity(self.guide)
        self.guide_ref = guide_ref
        source_ref = identity(fixture.SOURCE)
        impl_ref = identity(self.impl)
        verification_ref = identity(self.verification)
        self.verification_ref = verification_ref
        guide = self.root / self.guide
        guide.write_text(
            guide.read_text()
            + f"\n### IMPL-2: Still dirty\n\n**Source:** `{source_ref}#OP-02`\n"
        )
        source_file = self.root / fixture.SOURCE
        source_file.write_text(
            source_file.read_text().replace(
                "| OP-01 | medium | preserved requirement |",
                "| OP-01 | medium | preserved requirement |\n| OP-02 | medium | remaining requirement |",
            )
        )
        package = "\n".join(
            line
            for line in guide.read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        implemented = f"""# Implementation report
**Delivery round:** 4 of 50
**Source:** `{guide_ref}`, `none`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{guide_ref}#IMPL-1` | implemented | changed behavior |
| `{guide_ref}#IMPL-2` | implemented | remaining product gap |
"""
        (self.root / self.impl).write_text(implemented)
        old = self.impl.replace("1000", "0950")
        (self.root / old).write_text(implemented)
        (self.root / self.impl).write_text(
            implemented
            + f"\n## Superseded report\n\nThis report supersedes `{old}` for the same delivery round and the same attempted card subset.\n"
        )
        verify = f"""# Verification
**Delivery round:** 4 of 50
**Source:** `{guide_ref}`, `{impl_ref}`, `none`
{package}
**Previous verification-chain head:** `none`
## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 4/4 |
| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |
| holistic audit | PASS | See `## Holistic audit`; completed independent walk |

## Holistic audit
Independent walk found the remaining product gap recorded below.

## Protected independent admission

```json
{{"fixture": "independence validation is isolated in these chain tests"}}
```

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{guide_ref}#IMPL-1` | verified | independent observed behavior |
| `{guide_ref}#IMPL-2` | partial | independent remaining product gap |

## Findings
| ID | Card | Severity | Problem |
|---|---|---|---|
| IV-01 | IMPL-2 | medium | rejected measurement |
"""
        (self.root / self.verification).write_text(verify)
        card_refs = f"`{guide_ref}#IMPL-1`, `{guide_ref}#IMPL-2`"
        for path, source, scope, state in (
            (fixture.SOURCE, "operator", "OP-01, OP-02", "open"),
            (
                self.guide,
                source_ref,
                f"`{source_ref}#OP-01`, `{source_ref}#OP-02`",
                "planned",
            ),
            (self.impl, guide_ref, card_refs, "implemented"),
            (old, guide_ref, card_refs, "implemented"),
            (self.verification, guide_ref, card_refs + ", IV-01", "partial"),
        ):
            artifact = self.root / path
            artifact.write_text(
                artifact.read_text()
                + f"\n## Handoff\n- Source: `{source}`\n- Scope: {scope}\n- State: `{state}`\n- Evidence: `fixture`\n- Next: `none`\n"
            )
        original = f"{source_ref}#OP-01"
        remaining = f"{source_ref}#OP-02"
        entered = f"{verification_ref}#IV-01"
        first = f"| 0 | 3 | intake | `{subject.open_set_digest([original, remaining])}` · 2 | none | none | `{original}`, `{remaining}` | `{guide_ref}` | 3 | baseline | none | none |"
        last = f"| 1 | 4 | verify-complete | `{subject.open_set_digest([remaining, entered])}` · 2 | `{original}` | `{entered}` | `{remaining}`, `{entered}` | `{guide_ref}` | 1 | verified | none | none |"
        text = "**Cycle plan:** `none — standalone goal`\n\n" + LEDGER.replace(
            "\n## A prose section",
            "\n" + first + "\n" + last + "\n\n## A prose section",
        )
        self.ledger.write_text(text)
        self.commit(first=True)

    def commit(self, *, first: bool = False) -> None:
        """Commit the tree; ``first`` makes it the history's first commit.

        A builder that rewrites what an earlier builder committed starts over: no
        cycle may rewrite its committed rows, findings or bound (R11, R12).
        """
        if first:
            git(self.root, "update-ref", "-d", "HEAD")
        git(self.root, "add", "--all")
        git(self.root, "commit", "-qm", "fixture update")

    def resume(self) -> tuple[Any, dict[str, Any]]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return subject.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=self.verification,
                ledger=self.ledger,
            )

    def test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified(
        self,
    ) -> None:
        recovered = _unadmitted_resume_history(self, recovered=True)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            _machine, recovered_result = subject.resume_machine(
                root=recovered["root"],
                guide=recovered["guide"],
                verification=recovered["verification"],
                ledger=recovered["ledger"],
            )
        card_ref = identity(f"{recovered['guide']}#IMPL-1")
        self.assertEqual(
            (1, 1, 2),
            (
                recovered_result["spent_rounds"],
                recovered_result["completed_current_rounds"],
                recovered_result["next_attempt"],
            ),
        )
        self.assertIn(card_ref, recovered_result["verified"])
        self.assertNotIn(card_ref, recovered_result["dirty"])
        self.assertEqual(
            ["IMPL-1"],
            [row["card"] for row in recovered_result["unadmitted_writer"]],
        )

        ordinary = _unadmitted_resume_history(self, recovered=False)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            _machine, ordinary_result = subject.resume_machine(
                root=ordinary["root"],
                guide=ordinary["guide"],
                verification=ordinary["verification"],
                ledger=ordinary["ledger"],
            )
        self.assertEqual(
            tuple(
                recovered_result[key]
                for key in (
                    "spent_rounds",
                    "completed_current_rounds",
                    "verified",
                    "next_attempt",
                )
            ),
            tuple(
                ordinary_result[key]
                for key in (
                    "spent_rounds",
                    "completed_current_rounds",
                    "verified",
                    "next_attempt",
                )
            ),
        )
        self.assertEqual([], ordinary_result["unadmitted_writer"])

        partial = _unadmitted_resume_history(self, recovered=True, outcome="partial")
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            _machine, partial_result = subject.resume_machine(
                root=partial["root"],
                guide=partial["guide"],
                verification=partial["verification"],
                ledger=partial["ledger"],
            )
        partial_ref = identity(f"{partial['guide']}#IMPL-1")
        self.assertEqual(1, partial_result["spent_rounds"])
        self.assertEqual([partial_ref], partial_result["dirty"])
        self.assertEqual([partial_ref], partial_result["repair_selection"])
        self.assertEqual(
            f"/start-impl {partial['guide']} IMPL-1 {partial['verification']}",
            partial_result["repair_invocation"],
        )

    def test_a_spent_bound_at_resume_names_the_budget_amendment(self) -> None:
        """`_guide_segments` keeps committed history inside the bound, so the
        attempt's own admission spends it here, through the real BOUND stop."""

        machine_class = subject._phase_contract().DeliveryPhaseMachine
        begin = machine_class.begin_implementation_attempt

        def at_bound(machine: Any, **attempt: Any) -> Any:
            machine._round_bound = machine._spent_delivery_round
            return begin(machine, **attempt)

        with (
            patch.object(machine_class, "begin_implementation_attempt", at_bound),
            self.assertRaises(subject.RoundCloseError) as refused,
        ):
            self.resume()
        lines = str(refused.exception).splitlines()
        command = shlex.join(
            [
                *("python3", str(ROUND_CLOSE_TOOL), "resume"),
                *("--root", str(self.root.resolve()), "--guide", self.guide),
                *("--verification", self.verification, "--ledger", str(self.ledger)),
            ]
        )
        self.assertEqual(
            (
                "stop_reason: round bound",
                "Next: " + subject.NEXT_BUDGET_AMENDMENT.format(command=command),
            ),
            (lines[1], lines[-1]),
        )

    def test_holistic_iv_resume_keeps_dirty_selection_and_spent_rounds(self) -> None:
        report = self.root / self.verification
        report.write_text(
            report.read_text().replace(
                "| ID | Card | Severity | Problem |\n|---|---|---|---|\n| IV-01 | IMPL-2 | medium | rejected measurement |",
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                "| IV-01 | Regression | medium | holistic | tests/ | excessive cost | fix cost |",
            )
        )
        self.commit()
        machine, result = self.resume()
        ref = identity(f"{self.verification}#IV-01")
        self.assertEqual(machine.open_target_ivs, {ref: frozenset()})
        self.assertEqual(result["open_target_ivs"], [ref])
        self.assertEqual(result["dirty"], [identity(f"{self.guide}#IMPL-2")])
        self.assertEqual(result["verified"], [identity(f"{self.guide}#IMPL-1")])
        self.assertEqual((result["spent_rounds"], result["next_attempt"]), (4, 5))
        self.assertEqual(result["phase"], "verify dirty")
        from tools import round_evidence

        with patch.object(subject, "validate_record_bytes", return_value=[]):
            repaired = round_evidence.repair_preflight(
                self.root.resolve(),
                self.guide,
                self.verification,
                self.ledger,
                None,
                ["IMPL-2"],
            )
        self.assertTrue(repaired["launch_admitted"])
        self.assertEqual(repaired["state"]["spent_rounds"], 4)
        self.assertEqual(repaired["state"]["open_target_ivs"], [ref])

    def test_a_padded_history_admits_its_repair_by_either_card_spelling(
        self,
    ) -> None:
        # A guide spelling its cards `IMPL-01` (DIX) is repaired by the same card
        # whether the admission names `IMPL-2` or `IMPL-02`; the phase machine
        # compared the caller's spelling with the guide's and refused.
        import re

        for path in self.root.rglob("*.md"):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            padded = re.sub(r"IMPL-([12])\b", r"IMPL-0\1", text)
            if padded != text:
                path.write_text(padded, encoding="utf-8")
        self.commit()
        from tools import round_evidence

        for cards in (["IMPL-2"], ["IMPL-02"]):
            with (
                self.subTest(cards=cards),
                patch.object(subject, "validate_record_bytes", return_value=[]),
            ):
                repaired = round_evidence.repair_preflight(
                    self.root.resolve(),
                    self.guide,
                    self.verification,
                    self.ledger,
                    None,
                    cards,
                )
                self.assertEqual(
                    (True, [f"{self.guide_ref}#IMPL-02"]),
                    (repaired["launch_admitted"], repaired["attempted_cards"]),
                )

    def test_ordinary_iv_with_nonexistent_card_still_refuses_resume(self) -> None:
        report = self.root / self.verification
        report.write_text(
            report.read_text().replace("| IV-01 | IMPL-2 |", "| IV-01 | IMPL-999 |")
        )
        self.commit()
        with self.assertRaisesRegex(Exception, "non-target cards"):
            self.resume()

    def test_completed_round_restores_outcomes_head_cost_and_exact_next_selection(
        self,
    ) -> None:
        machine, result = self.resume()
        self.assertEqual(self.verification, result["verification_head"])
        self.assertEqual([f"{self.guide_ref}#IMPL-1"], result["verified"])
        self.assertEqual([f"{self.guide_ref}#IMPL-2"], result["dirty"])
        self.assertEqual([f"{self.verification_ref}#IV-01"], result["open_target_ivs"])
        self.assertEqual(
            (3, 1, 4, 50, 5),
            tuple(
                result[k]
                for k in (
                    "historical_rounds",
                    "completed_current_rounds",
                    "spent_rounds",
                    "round_bound",
                    "next_attempt",
                )
            ),
        )
        self.assertFalse(result["launch_admitted"])
        contract = subject._phase_contract()
        self.assertEqual(1, result["ledger_iteration"])
        self.assertEqual(
            frozenset(
                {
                    f"{self.verification_ref}#IV-01",
                    f"{identity(self.fixture.SOURCE)}#OP-02",
                }
            ),
            machine.pointers.global_open_set,
        )
        next_observation = contract.IterationSnapshot.derive(
            iteration=2,
            previous_open=machine.pointers.global_open_set,
            current_open=machine.pointers.global_open_set,
            target_subset=machine.pointers.target_subset,
        )
        # Without a re-measured regression, routing and admission coincide.
        self.assertEqual(result["dirty"], result["repair_selection"])
        self.assertEqual(
            f"/start-impl {self.guide} IMPL-2 {self.verification}",
            result["repair_invocation"],
        )
        self.assertIsNone(machine.record_iteration(next_observation))
        self.assertIsNone(
            machine.begin_implementation_attempt(
                guide=self.guide_ref,
                attempted_cards=frozenset(result["repair_selection"]),
            )
        )
        self.assertEqual(
            5, machine.pointers.pending_implementation_attempt.delivery_round
        )
        self.assertEqual(
            self.verification_ref,
            machine.pointers.pending_implementation_attempt.verification_feedback,
        )

    def test_a_mixed_regression_publishes_admission_beside_the_routing_set(
        self,
    ) -> None:
        paths = build_mixed_regression_history(self)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            machine, result = subject.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=paths["v5"],
                ledger=self.ledger,
            )
        first, second = f"{self.guide_ref}#IMPL-1", f"{self.guide_ref}#IMPL-2"
        self.assertEqual("verify dirty", result["phase"])
        self.assertIsNone(result["stop_reason"])
        # Routing is the cumulative union, in which IMPL-1 stays verified ...
        self.assertEqual([first], result["verified"])
        self.assertEqual([second], result["dirty"])
        # ... while admission selects the latest measured rows, and is published.
        self.assertEqual([first, second], result["repair_selection"])
        self.assertEqual(
            f"/start-impl {self.guide} IMPL-1,IMPL-2 {paths['v5']}",
            result["repair_invocation"],
        )
        self.assertEqual(
            frozenset(result["repair_selection"]),
            machine.required_implementation_cards(),
        )
        # Differential: the guard's report-side selection is the contract's, and
        # its rule accepts exactly the published invocation.
        guard = report_preflight._guard()
        text = (self.root / paths["v5"]).read_text()
        committed = guard._verified_card_refs(
            artifact
            for artifact in guard.analyze(self.root).artifacts
            if artifact.path != paths["v5"]
        )

        def refusals(command: str) -> list[str]:
            report, _ = guard._artifact_from_text(
                paths["v5"], text.replace("- Next: `none`", f"- Next: `{command}`")
            )
            return guard.repair_invocation_refusals(report, committed)

        report, _ = guard._artifact_from_text(paths["v5"], text)
        self.assertEqual(
            machine.required_implementation_cards(),
            {
                card
                for card, outcome in report.verifications.items()
                if outcome in guard.TERMINAL_OUTCOMES
            },
        )
        self.assertEqual([], refusals(result["repair_invocation"]))
        self.assertEqual(
            [
                f"{paths['v5']}: `/start-impl` repair in Handoff Next names "
                "{IMPL-2}, but the admitted same-guide repair is exactly this "
                "report's partial/failed/blocked rows {IMPL-1, IMPL-2} (phase "
                "contract required_implementation_cards); missing IMPL-1"
            ],
            refusals(f"/start-impl {self.guide} IMPL-2 {paths['v5']}"),
        )
        # The replayed ledger pointer, and so every handover rendering it,
        # follows admission rather than routing.
        self.assertEqual(frozenset({first, second}), machine.pointers.repair_cards)
        self.assertEqual(
            [f"repair_cards: [{first}, {second}]"],
            [
                line
                for line in machine.pointers.render().splitlines()
                if line.startswith("repair_cards:")
            ],
        )
        # IV carry is untouched: the regression row and the carried IV stay open.
        self.assertEqual(
            [
                f"{identity(paths['v4'])}#IV-01",
                f"{identity(paths['v5'])}#IV-02",
            ],
            result["open_target_ivs"],
        )
        with self.assertRaises(Exception) as refused:
            machine.begin_implementation_attempt(
                guide=self.guide_ref, attempted_cards=frozenset(result["dirty"])
            )
        self.assertEqual(
            (
                "ScopeViolation",
                "implementation attempt must equal the repair selection; "
                f"expected {[first, second]}, got {[second]}",
            ),
            (type(refused.exception).__name__, str(refused.exception)),
        )
        self.assertIsNone(
            machine.begin_implementation_attempt(
                guide=self.guide_ref,
                attempted_cards=frozenset(result["repair_selection"]),
            )
        )

    def test_bootstrap_refuses_completed_current_reports_instead_of_forgetting_them(
        self,
    ) -> None:
        error = refuses(
            self,
            "replay",
            "--facts",
            str(self.fixture.facts),
            "--ledger",
            str(self.ledger),
            "--stages",
            str(self.fixture.stages),
        )
        self.assertIn("cost-only bootstrap", error)
        self.assertIn("use resume", error)

    def test_resume_refuses_uncommitted_report_and_wrong_current_cost(self) -> None:
        check = self.root / self.verification
        check.write_text(check.read_text() + "\nchanged\n")
        with self.assertRaisesRegex(subject.RoundCloseError, "uncommitted changes"):
            self.resume()
        self.commit()
        self.ledger.write_text(
            self.ledger.read_text().replace("| 1 | 4 |", "| 1 | 5 |")
        )
        self.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "do not cover ledger"):
            self.resume()

    def test_resume_refuses_pending_budget_and_parent_bound_drift(self) -> None:
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        # The package region is the header, Summary and Verification moment only.
        goal.write_text("**Budget state:** pending\n" + goal.read_text())
        self.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "budget is not approved"):
            self.resume()
        goal.write_text(
            goal.read_text().replace(
                "**Budget state:** pending", "**Budget state:** approved"
            )
        )
        parent = "docs/impl-guides/cycle.md"
        for path in (self.root / "docs/impl-guides").glob("*.md"):
            path.write_text(
                path.read_text().replace(
                    "**Parent cycle:** `none — standalone goal`",
                    f"**Parent cycle:** `{parent}`",
                )
            )
        parent_text = "\n".join(
            line for line in goal.read_text().splitlines() if line.startswith("**")
        )
        (self.root / parent).write_text(
            parent_text.replace("**Round bound:** 50", "**Round bound:** 51")
        )
        self.ledger.write_text(
            self.ledger.read_text().replace(
                "**Cycle plan:** `none — standalone goal`",
                f"**Cycle plan:** `{parent}`",
            )
        )
        self.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "Round bound differs"):
            self.resume()

    def test_resume_refuses_a_parent_stall_window_that_differs_from_the_goal(
        self,
    ) -> None:
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(
            goal.read_text().replace(
                "**Round bound:** 50",
                "**Round bound:** 50\n**Stall window:** 4",
            )
        )
        parent = "docs/impl-guides/cycle.md"
        for path in (self.root / "docs/impl-guides").glob("*.md"):
            path.write_text(
                path.read_text().replace(
                    "**Parent cycle:** `none — standalone goal`",
                    f"**Parent cycle:** `{parent}`",
                )
            )
        parent_text = "\n".join(
            line
            for line in goal.read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Stall window:")
        )
        (self.root / parent).write_text(parent_text)
        self.ledger.write_text(
            self.ledger.read_text().replace(
                "**Cycle plan:** `none — standalone goal`",
                f"**Cycle plan:** `{parent}`",
            )
        )
        self.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "^resume: parent cycle Stall window differs from Goal; Next: none at ",
        ):
            self.resume()

    def test_resume_accepts_default_stall_window_when_goal_omits_it(self) -> None:
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        parent = "docs/impl-guides/cycle.md"
        for path in (self.root / "docs/impl-guides").glob("*.md"):
            path.write_text(
                path.read_text().replace(
                    "**Parent cycle:** `none — standalone goal`",
                    f"**Parent cycle:** `{parent}`",
                )
            )
        parent_lines = [
            line for line in goal.read_text().splitlines() if line.startswith("**")
        ]
        parent_lines.append("**Stall window:** 2")
        (self.root / parent).write_text("\n".join(parent_lines) + "\n")
        self.ledger.write_text(
            self.ledger.read_text().replace(
                "**Cycle plan:** `none — standalone goal`",
                f"**Cycle plan:** `{parent}`",
            )
        )
        self.commit()
        _, result = self.resume()
        self.assertEqual(result["stall_window"], 2)

    def test_tokenless_implementation_report_is_classified_and_discovered(self) -> None:
        tokenless = (
            Path(self.guide)
            .with_name("cheatboard-implementation-report-20261205-round1.md")
            .as_posix()
        )
        report_text = (
            "# Implementation report\n\n"
            f"**Source:** `{self.guide_ref}`, `none`\n\n"
            "## Card results\n"
            "| Card | Outcome | Evidence |\n"
            "|---|---|---|\n"
            f"| `{self.guide_ref}#IMPL-1` | implemented | ok |\n\n"
            "## Handoff\n"
            f"- Source: `{self.guide_ref}`\n"
            f"- Scope: `{self.guide_ref}#IMPL-1`\n"
            "- State: `implemented`\n"
            "- Evidence: `abc1234`\n"
            "- Next: `none`\n"
        )
        (self.root / tokenless).write_text(report_text, encoding="utf-8")
        self.commit()
        self.assertTrue(subject._is_implementation_report(tokenless, report_text))
        self.assertFalse(
            subject._is_implementation_report(
                self.guide, (self.root / self.guide).read_text(encoding="utf-8")
            )
        )
        found = subject._head_texts(
            self.root,
            subject.IMPLEMENTATION_REPORT_PATTERNS,
            implementation_only=True,
        )
        self.assertIn(tokenless, found)
        self.assertNotIn(self.guide, found)

    def test_resume_refuses_a_ledger_pointing_at_another_current_guide(self) -> None:
        text = self.ledger.read_text()
        lines = [
            line.replace(f"`{self.guide_ref}`", "`docs/impl-guides/successor.md`")
            if line.startswith("| 1 |")
            else line
            for line in text.splitlines()
        ]
        self.ledger.write_text("\n".join(lines) + "\n")
        self.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "Current guide differs"):
            self.resume()

    def test_historical_report_bound_may_be_lower_but_never_exceed_current_budget(
        self,
    ) -> None:
        path = self.root / self.verification
        original = path.read_text()
        path.write_text(original.replace("4 of 50", "4 of 4"))
        self.commit()
        self.assertEqual(self.resume()[1]["round_bound"], 50)
        for invalid in ("4 of 3", "4 of 51"):
            path.write_text(original.replace("4 of 50", invalid))
            self.commit()
            with (
                self.subTest(invalid=invalid),
                self.assertRaisesRegex(subject.RoundCloseError, "recorded bound"),
            ):
                self.resume()

    def test_resume_requires_actual_protected_admission_not_report_prose(self) -> None:
        with self.assertRaisesRegex(subject.RoundCloseError, "resume:"):
            subject.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=self.verification,
                ledger=self.ledger,
            )
        check = self.root / self.verification
        check.write_text(
            check.read_text().replace(
                "## Protected independent admission", "## Claimed independent admission"
            )
        )
        self.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, "missing protected independent admission"
        ):
            self.resume()

    def test_measurement_verification_receipt_refuses_missing_or_ambiguous_evidence(
        self,
    ) -> None:
        valid = f"## Repair measurement verification\n\n| Adjudication | Outcome | Evidence |\n|---|---|---|\n| `{self.verification}#IV-01` | checked | independent conjunction retained |\n"
        self.assertEqual(
            frozenset({f"{identity(self.verification)}#IV-01"}),
            subject._measurement_corrections_checked(valid),
        )
        for text in (
            valid.replace("| checked |", "| assumed |"),
            valid.replace("independent conjunction retained", ""),
            valid + valid.splitlines()[-1] + "\n",
        ):
            with self.subTest(text=text), self.assertRaises(subject.RoundCloseError):
                subject._measurement_corrections_checked(text)

    #: The decision register whose D-02 parks IMPL-2 (`references/continuous-mode.md` R6).
    PARKING_REGISTER = "docs/cycle-state/fixture-decisions-20260101-1000.md"

    def replace_once(self, path: Path, old: str, new: str) -> None:
        text = path.read_text()
        self.assertEqual(1, text.count(old), f"fixture drifted: {path.name}")
        path.write_text(text.replace(old, new))

    def two_dirty_cards(self) -> dict[str, str]:
        """Round 4 leaves IMPL-1 and IMPL-2 dirty, and its IV names IMPL-2."""
        guide, report = self.guide_ref, self.root / self.verification
        self.replace_once(
            report,
            f"| `{guide}#IMPL-1` | verified | independent observed behavior |",
            f"| `{guide}#IMPL-1` | partial | independent observed gap |",
        )
        self.replace_once(
            report,
            "| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
            "| IV-01 | IMPL-2 | medium | rejected measurement |",
            "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|---|\n"
            "| IV-01 | DoD gap | medium | IMPL-2 | src/path.py | rejected measurement "
            "| repair it |",
        )
        refs = {
            "original": f"{identity(self.fixture.SOURCE)}#OP-01",
            "remaining": f"{identity(self.fixture.SOURCE)}#OP-02",
            "entered": f"{self.verification_ref}#IV-01",
        }
        opened = [refs["original"], refs["remaining"], refs["entered"]]
        self.replace_once(
            self.ledger,
            f"| 1 | 4 | verify-complete | `{subject.open_set_digest([refs['remaining'], refs['entered']])}` "
            f"· 2 | `{refs['original']}` | `{refs['entered']}` | `{refs['remaining']}`, "
            f"`{refs['entered']}` |",
            f"| 1 | 4 | verify-complete | `{subject.open_set_digest(opened)}` · 3 | none "
            f"| `{refs['entered']}` | `{refs['original']}`, `{refs['remaining']}`, "
            f"`{refs['entered']}` |",
        )
        return refs

    def park_impl2(self) -> None:
        register = self.root / self.PARKING_REGISTER
        register.parent.mkdir(parents=True, exist_ok=True)
        register.write_text(
            "# Decision register — fixture\n\n"
            "| # | Gate / card ref | The exact question | Conservative default held "
            "while unanswered | Re-test command | Status |\n"
            "|---|---|---|---|---|---|\n"
            f"| D-02 | decision-needed card `{self.guide_ref}#IMPL-2` | Admit its scope? "
            "| parked | `python3 -c 'print(1)'` | open |\n"
        )

    def round_five(self, refs: dict[str, str], attempted: list[str]) -> str:
        """Commit round 5's reports and observation for the *attempted* cards."""
        guide, guide_path, verification4 = (
            self.guide_ref,
            self.guide,
            self.verification_ref,
        )
        impl5 = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
        verify5 = "docs/impl-guides/first-guide-verify-report-20260101-1300.md"
        package = "\n".join(
            line
            for line in (self.root / guide_path).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        rows = "".join(
            f"| `{guide}#{card}` | implemented | round-5 change |\n"
            for card in attempted
        )
        scope = ", ".join(f"`{guide}#{card}`" for card in attempted)
        (self.root / impl5).write_text(
            f"# Implementation report\n**Delivery round:** 5 of 50\n"
            f"**Source:** `{guide}`, `{verification4}`\n{package}\n\n"
            f"## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n{rows}\n"
            f"## Handoff\n- Source: `{guide}`\n- Scope: {scope}\n"
            "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        second = "partial" if "IMPL-2" in attempted else "not checked"
        (self.root / verify5).write_text(
            f"# Verification\n**Delivery round:** 5 of 50\n"
            f"**Source:** `{guide}`, `{impl5}`, `{verification4}`\n{package}\n"
            f"- **Previous verification-chain head:** `{verification4}`\n"
            "## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 4/4 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; completed independent "
            "walk |\n\n## Holistic audit\nIndependent walk of round 5.\n\n"
            + ADMISSION_BLOCK
            + "\n## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide}#IMPL-1` | verified | independent observed behavior |\n"
            f"| `{guide}#IMPL-2` | {second} | round-5 reading |\n\n"
            "## Carried target IVs\n| Finding | Card |\n|---|---|\n"
            f"| `{refs['entered']}` | `{guide}#IMPL-2` |\n\n"
            f"## Handoff\n- Source: `{guide}`\n- Scope: `{guide}#IMPL-1`, "
            f"`{guide}#IMPL-2`, `{refs['entered']}`\n- State: `partial`\n"
            "- Evidence: `fixture`\n- Next: `none`\n"
        )
        opened = [refs["remaining"], refs["entered"]]
        lines = self.ledger.read_text().split("\n")
        index = max(i for i, line in enumerate(lines) if line.startswith("| 1 | 4 |"))
        lines.insert(
            index + 1,
            f"| 2 | 5 | verify-complete | `{subject.open_set_digest(opened)}` · 2 "
            f"| `{refs['original']}` | none | "
            + ", ".join(f"`{ref}`" for ref in opened)
            + f" | `{guide}` | 1 | verified | none | none |",
        )
        self.ledger.write_text("\n".join(lines))
        self.commit()
        return verify5

    def test_a_round_that_parked_a_card_resumes_and_the_card_stays_dirty(
        self,
    ) -> None:
        # OP-27: `repair-preflight --parked` admitted round 5 without IMPL-2, and
        # every later resume, repair preflight and terminal replayed that attempt
        # without its parked card and raised ScopeViolation.
        from tools import round_evidence

        refs = self.two_dirty_cards()
        self.park_impl2()
        self.commit()
        first, second = f"{self.guide_ref}#IMPL-1", f"{self.guide_ref}#IMPL-2"
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            admitted = round_evidence.repair_preflight(
                self.root.resolve(),
                self.guide,
                self.verification,
                self.ledger,
                None,
                ["IMPL-1"],
                parked=[f"{self.PARKING_REGISTER}#D-02"],
            )
        self.assertEqual(
            (True, [first], [second]),
            (
                admitted["launch_admitted"],
                admitted["attempted_cards"],
                admitted["parked_cards"],
            ),
        )
        verify5 = self.round_five(refs, ["IMPL-1"])
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            machine, result = subject.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=verify5,
                ledger=self.ledger,
            )
        self.assertEqual(
            ("verify dirty", None, [first], [second], [second], 5, 6),
            tuple(
                result[key]
                for key in (
                    "phase",
                    "stop_reason",
                    "verified",
                    "dirty",
                    "repair_selection",
                    "spent_rounds",
                    "next_attempt",
                )
            ),
        )
        # Parking left the selection only: IMPL-2 is still a dirty target card,
        # so the phase cannot reach SUCCESS while it is parked.
        self.assertEqual(
            (True, True),
            (second in machine.target_cards, second in machine._dirty_target_cards()),
        )
        # The round after the parked one is admitted again.
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            repaired = round_evidence.repair_preflight(
                self.root.resolve(),
                self.guide,
                verify5,
                self.ledger,
                None,
                ["IMPL-2"],
            )
        self.assertEqual(
            (True, [second], 5),
            (
                repaired["launch_admitted"],
                repaired["attempted_cards"],
                repaired["state"]["spent_rounds"],
            ),
        )

    def test_an_omission_no_entry_parked_when_its_report_was_added_still_refuses(
        self,
    ) -> None:
        # The entry must already be committed when the attempt's report is added:
        # parking it afterwards cannot admit an attempt that omitted the card.
        refs = self.two_dirty_cards()
        self.commit()
        verify5 = self.round_five(refs, ["IMPL-1"])
        self.park_impl2()
        self.commit()
        first, second = f"{self.guide_ref}#IMPL-1", f"{self.guide_ref}#IMPL-2"
        with (
            patch.object(subject, "validate_record_bytes", return_value=[]),
            self.assertRaises(Exception) as refused,
        ):
            subject.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=verify5,
                ledger=self.ledger,
            )
        self.assertEqual(
            (
                "ScopeViolation",
                "implementation attempt must equal the repair selection; "
                f"expected {[first, second]}, got {[first]}",
            ),
            (type(refused.exception).__name__, str(refused.exception)),
        )

    def test_an_evidence_only_admission_is_bound_into_the_attempt_context(
        self,
    ) -> None:
        # v136 CR-01: `## Evidence-only repair` needs no product edit. Its
        # admission records `evidence_only`, which every context reader re-derives
        # and the final close reads; an ordinary admission keeps its bytes.
        from tools import round_evidence, wave_driver

        self.two_dirty_cards()
        self.commit()
        argv = [
            "repair-preflight",
            "--root",
            str(self.root.resolve()),
            "--guide",
            self.guide,
            "--verification",
            self.verification,
            "--ledger",
            str(self.ledger),
            "--cards",
            "IMPL-1,IMPL-2",
        ]
        contexts = []
        for extra in ((), ("--evidence-only",)):
            with (
                patch.object(subject, "validate_record_bytes", return_value=[]),
                redirect_stdout(io.StringIO()) as out,
            ):
                self.assertEqual(0, round_evidence.main([*argv, *extra]))
            context = Path(tempfile.mkdtemp(dir=self.root / ".git")) / "context.json"
            context.write_text(out.getvalue())
            contexts.append(context)
            with patch.object(subject, "validate_record_bytes", return_value=[]):
                self.assertEqual(
                    (),
                    round_evidence.repair_dispatch_context(
                        self.root.resolve(),
                        self.guide,
                        self.verification,
                        None,
                        ["IMPL-1"],
                        context,
                    ),
                )
        ordinary, admitted = (json.loads(path.read_text()) for path in contexts)
        # Up to 16.13.16 the machine's summary also said `cycle_complete`. A context
        # saved by either version holds under the other; any other key does not.
        read = partial(
            round_evidence.repair_dispatch_context,
            *(self.root.resolve(), self.guide, self.verification, None, ["IMPL-1"]),
        )
        fresh = round_evidence.repair_preflight
        saved = {**ordinary, "state": {**ordinary["state"], "cycle_complete": False}}
        other = {**ordinary, "state": {**ordinary["state"], "spent_rounds": 9}}
        for name, held, answer in (
            ("saved by the old version", saved, None),
            ("read by the old version", ordinary, saved),
        ):
            with self.subTest(name):
                contexts[0].write_text(json.dumps(held))
                with (
                    patch.object(subject, "validate_record_bytes", return_value=[]),
                    patch.object(
                        round_evidence,
                        "repair_preflight",
                        fresh if answer is None else Mock(return_value=answer),
                    ),
                ):
                    self.assertEqual((), read(contexts[0]))
        contexts[0].write_text(json.dumps(other))
        with (
            patch.object(subject, "validate_record_bytes", return_value=[]),
            self.assertRaisesRegex(ValueError, "stale or altered"),
        ):
            read(contexts[0])
        contexts[0].write_text(json.dumps(ordinary))
        self.assertEqual(
            (
                {**ordinary, "inputs": {**ordinary["inputs"], "evidence_only": True}},
                [False, True],
            ),
            (
                admitted,
                [
                    wave_driver.evidence_only_admission({"attempt_context": str(path)})
                    for path in contexts
                ],
            ),
        )
        for value in (False, "yes"):
            with self.subTest(value=value):
                contexts[1].write_text(
                    json.dumps(
                        {
                            **admitted,
                            "inputs": {**admitted["inputs"], "evidence_only": value},
                        }
                    )
                )
                with (
                    patch.object(subject, "validate_record_bytes", return_value=[]),
                    self.assertRaisesRegex(
                        round_evidence.RoundEvidenceError,
                        "invalid evidence-only entry",
                    ),
                ):
                    round_evidence.repair_dispatch_context(
                        self.root.resolve(),
                        self.guide,
                        self.verification,
                        None,
                        ["IMPL-1"],
                        contexts[1],
                    )
                self.assertFalse(
                    wave_driver.evidence_only_admission(
                        {"attempt_context": str(contexts[1])}
                    )
                )


ADMISSION_BLOCK = """## Protected independent admission

```json
{"fixture": "independence validation is isolated in these chain tests"}
```
"""


def _ledger_row(
    number: int,
    delivery: int,
    phase: str,
    open_set: set[str],
    left: set[str],
    entered: set[str],
    guide: str,
) -> str:
    def refs(values: set[str]) -> str:
        return ", ".join(f"`{ref}`" for ref in sorted(values)) or "none"

    return (
        f"| {number} | {delivery} | {phase} | `{subject.open_set_digest(open_set)}` · "
        f"{len(open_set)} | {refs(left)} | {refs(entered)} | {refs(open_set)} | "
        f"`{guide}` | 1 | fixture | none | none |"
    )


def build_replan_history(
    helper: RoundCloseResumeTests,
    *,
    bound: int = 6,
    sixth_bound: int | None = None,
    decision: bool = True,
    historical_card: bool = False,
    remeasured: bool = False,
    with_replan_guide: bool = True,
    through_round_six: bool = True,
    holistic: bool = False,
    first_pass_head: str | None = None,
    replan_guide: str = "docs/impl-guides/replan-impl-guide-20260101-1400.md",
) -> dict[str, str]:
    """The round 17 → 18 shape, reduced to the fewest artifacts that keep it.

    Round 4 (verify V4: IMPL-1 verified, IMPL-2 partial, IV-01) is the setUp's.
    A historical reader adjudication IV then enters the target subset in the same
    round (the real O(6)); round 5 repairs IMPL-2 on the same guide, carries
    V4#IV-01 and emits V5#IV-02 (the real round 17); an operator decision removes
    the adjudication IV (the real O(8)); a target-IV replan guide sources V5 and
    round 6 runs on it with one card still partial (the real round 18, IMPL-116).
    The adjudication binds a root finding (OP-03) that an earlier guide outside
    this package closed, as OP-16 was. With ``historical_card`` the operator
    decision is absent and the replan cards the adjudication IV instead, so its
    own verification closes it. ``first_pass_head`` is what round 6's report
    names as its previous head (a key of the returned paths, or `none`): the
    Asystent `0608` defect names the replan source `v5`. Round 6's reports are
    named from ``replan_guide``, as `/start-impl` and `/impl-verify` name them.
    """
    decision = decision and not historical_card
    root, g0, source = helper.root, helper.guide, helper.fixture.SOURCE
    v4 = helper.verification
    g0_ref, source_ref, v4_ref = identity(g0), identity(source), identity(v4)
    package = "\n".join(
        line
        for line in (root / g0).read_text().splitlines()
        if line.startswith("**") and not line.startswith("**Source:")
    )
    goal = root / "docs/impl-guides/first-guide-goal.md"
    goal.write_text(
        goal.read_text().replace("**Round bound:** 50", f"**Round bound:** {bound}")
    )
    for artifact in root.rglob("*.md"):
        artifact.write_text(
            artifact.read_text().replace(
                "**Delivery round:** 4 of 50", f"**Delivery round:** 4 of {bound}"
            )
        )
    typed = "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n|---|---|---|---|---|---|---|\n"
    (root / v4).write_text(
        (root / v4)
        .read_text()
        .replace(
            "| ID | Card | Severity | Problem |\n|---|---|---|---|\n| IV-01 | IMPL-2 | medium | rejected measurement |",
            typed
            + f"| IV-01 | DoD gap | medium | {'holistic' if holistic else 'IMPL-2'} | `src/path.py` | rejected measurement | repair it |",
        )
    )
    original = "docs/impl-guides/source-impl-guide-20251201-1000.md"
    closure = "docs/impl-guides/source-impl-guide-20251201-1000-verify-report-20251201-1100.md"
    original_ref, closure_ref = identity(original), identity(closure)
    goal_ref = identity("docs/impl-guides/first-guide-goal.md")
    source_file = root / source
    source_file.write_text(
        source_file.read_text()
        .replace(
            "| OP-02 | medium | remaining requirement |",
            "| OP-02 | medium | remaining requirement |\n| OP-03 | medium | earlier closed requirement |",
        )
        .replace("- Scope: OP-01, OP-02", "- Scope: OP-01, OP-02, OP-03")
    )
    (root / original).write_text(
        f"""# Implementation guide — earlier delivery

## Cards

### IMPL-0: Earlier requirement

**Source:** `{source_ref}#OP-03`

#### Scope
- Files: `src/earlier.py`

## Handoff
- Source: `{source_ref}`
- Scope: `{source_ref}#OP-03`
- State: `planned`
- Evidence: `fixture`
- Next: `none`
"""
    )
    (root / closure).write_text(
        f"""# Verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{original_ref}#IMPL-0` | verified | earlier independent reading |

## Handoff
- Source: `{original_ref}`
- Scope: `{original_ref}#IMPL-0`
- State: `verified`
- Evidence: `fixture`
- Next: `none`
"""
    )
    helper.commit(first=True)
    closure_sha = hashlib.sha256((root / closure).read_bytes()).hexdigest()
    adjudication = "docs/audits/historical-reader-adjudication-fixture-20260101-1130.md"
    adjudication_ref = identity(adjudication)
    (root / adjudication).write_text(
        f"""# Historical Reader Adjudication — fixture

**Source:** `{g0_ref}`, `{source_ref}#OP-03`, `{original_ref}#IMPL-0`, `{closure_ref}`

## Verification moment
- **Impl guide:** `{original_ref}`
- **Original card:** `{original_ref}#IMPL-0`
- **Historical closure:** `{closure_ref}`
- **Goal doc:** `{goal_ref}`
- **Source reports:** `{source_ref}`

## Findings (sorted by severity)

| ID | Type | Severity | Card | Location | Problem | Recommendation |
|----|------|----------|------|----------|---------|----------------|
| IV-01 | Probe defect | medium | IMPL-0 | `acceptance/probe.py::read` | reader polls too briefly | poll the whole window |

## Reader adjudications

| Finding | Source | Card | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `{adjudication_ref}#IV-01` | `{source_ref}#OP-03` | `{original_ref}#IMPL-0` | `acceptance/probe.py::read` | source requirement; at_target; all other acceptance conjuncts |

## Historical closure attestation

| Source | Original card | Closure | Closure SHA256 | Reader scope | Preserved acceptance | Evidence |
|---|---|---|---|---|---|---|
| `{source_ref}#OP-03` | `{original_ref}#IMPL-0` | `{closure_ref}` | `{closure_sha}` | `acceptance/probe.py::read` | source requirement; at_target; all other acceptance conjuncts | fixture readings |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{adjudication_ref}#IV-01` | probe verdict | `python3 -c "print(1)"` | off target |

## Handoff
- Source: `{g0_ref}`, `{source_ref}`, `{original_ref}`, `{closure_ref}`
- Scope: IV-01
- State: `reviewed`
- Evidence: `fixture`
- Next: `none`
"""
    )
    op2, iv1 = f"{source_ref}#OP-02", f"{v4_ref}#IV-01"
    adj = f"{adjudication_ref}#IV-01"
    ledger_text = helper.ledger.read_text()
    rows = [
        _ledger_row(
            2,
            4,
            "historical-reader-adjudication",
            {op2, iv1, adj},
            set(),
            {adj},
            g0_ref,
        )
    ]
    helper.ledger.write_text(
        ledger_text.replace(
            "\n\n## A prose section", "\n" + rows[0] + "\n\n## A prose section"
        )
    )
    helper.commit()
    i5 = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
    i5_ref = identity(i5)
    # The legacy shape abstains on a regressed card and carries it by an IV only;
    # the re-measured shape records the regression's real outcome beside its IV.
    impl_one_row = (
        f"| `{g0_ref}#IMPL-1` | partial | re-measured: its declared scope changed and the observable regressed |"
        if remeasured
        else f"| `{g0_ref}#IMPL-1` | not checked | outside the repair attempt |"
    )
    remeasured_set = (
        f"`{g0_ref}#IMPL-2`, `{g0_ref}#IMPL-1`" if remeasured else f"`{g0_ref}#IMPL-2`"
    )
    v5 = "docs/impl-guides/first-guide-verify-report-20260101-1300.md"
    v5_ref = identity(v5)
    (root / i5).write_text(
        f"""# Implementation report
**Delivery round:** 5 of {bound}
**Source:** `{g0_ref}`, `{v4_ref}`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{g0_ref}#IMPL-2` | implemented | remaining gap repaired |

## Handoff
- Source: `{g0_ref}`
- Scope: `{g0_ref}#IMPL-2`
- State: `implemented`
- Evidence: `fixture`
- Next: `none`
"""
    )
    (root / v5).write_text(
        f"""# Verification
**Delivery round:** 5 of {bound}
**Source:** `{g0_ref}`, `{i5_ref}`, `{v4_ref}`
{package}
- **Previous verification-chain head:** `{v4_ref}`

## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 5/5 |
| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |
| holistic audit | PASS | See `## Holistic audit`; completed independent walk |

## Holistic audit
Independent walk found a regression of IMPL-1's observable, recorded below.

{ADMISSION_BLOCK}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
{impl_one_row}
| `{g0_ref}#IMPL-2` | verified | independent observed repair |

## Verification chain

- Attempted set: `{g0_ref}#IMPL-2`
- Re-measured set: {remeasured_set}

## Carried target IVs

| Finding | Card |
|---|---|
| `{iv1}` | {"holistic" if holistic else f"`{g0_ref}#IMPL-2`"} |

## Findings
{typed}| IV-02 | Regression | medium | IMPL-1 | `src/path.py` | regressed observable | restore it |

## Handoff
- Source: `{g0_ref}`
- Scope: `{g0_ref}#IMPL-1`, `{g0_ref}#IMPL-2`, IV-02, `{iv1}`
- State: `partial`
- Evidence: `fixture`
- Next: `none`
"""
    )
    iv2 = f"{v5_ref}#IV-02"
    rows.append(
        _ledger_row(
            3,
            5,
            "verify-complete — IV replan required",
            {iv1, adj, iv2},
            {op2},
            {iv2},
            g0_ref,
        )
    )
    helper.ledger.write_text(
        helper.ledger.read_text().replace(
            "\n\n## A prose section", "\n" + rows[-1] + "\n\n## A prose section"
        )
    )
    helper.commit()
    if decision:
        commit = git(root, "rev-parse", "HEAD")
        decision_path = "docs/audits/operator-decisions-20260101-1330.md"
        (root / decision_path).write_text(
            f"""# Operator decision — landed

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `{adj}` | landed | operator, fixture session | the reader correction landed as a direct commit | the reader reads off target | `{commit}` | `python3 -c "print(1)"` | at target |

## Handoff
- Source: `{adjudication_ref}`
- Scope: `{adj}`
- State: `decided`
- Evidence: `{commit}`
- Next: `none`
"""
        )
        rows.append(
            _ledger_row(
                4, 5, "operator decision — landed", {iv1, iv2}, {adj}, set(), g0_ref
            )
        )
        helper.ledger.write_text(
            helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + rows[-1] + "\n\n## A prose section"
            )
        )
        helper.commit()
    if not with_replan_guide:
        return {"g0": g0, "v4": v4, "i5": i5, "v5": v5, "adjudication": adjudication}
    g1 = replan_guide
    g1_ref = identity(g1)
    historical_section = (
        f"\n### IMPL-5: Record the checked historical reader correction\n\n"
        f"**Source:** `{adj}`\n\n#### Scope\n- Files: `acceptance/probe.py`\n"
        if historical_card
        else ""
    )
    historical_agent = ", IMPL-5" if historical_card else ""
    historical_scope = f", `{adj}`" if historical_card else ""
    (root / g1).write_text(
        f"""# Implementation guide — target-IV replan

**Source:** `{v5_ref}`
{package}

## Cards

### IMPL-3: Restore the regressed observable

**Source:** `{iv2}`

#### Scope
- Files: `src/path.py`

### IMPL-4: Close the carried gap

**Source:** `{iv1}`

#### Scope
- Files: `src/other.py`
{historical_section}
## Execution plan

### Guide execution wave 1

- **Agent 1 — Workstream A: Product** — IMPL-3, IMPL-4{historical_agent} — files: `src/path.py`, `src/other.py` — complexity: M — reasoning: high

## Handoff
- Source: `{v5_ref}`
- Scope: `{iv2}`, `{iv1}`{historical_scope}
- State: `planned`
- Evidence: `fixture`
- Next: `none`
"""
    )
    helper.commit()
    paths = {
        "g0": g0,
        "v4": v4,
        "i5": i5,
        "v5": v5,
        "g1": g1,
        "adjudication": adjudication,
        "original": original,
        "closure": closure,
    }
    if not through_round_six:
        return paths
    if sixth_bound is not None:
        bound = sixth_bound
    i6 = g1.removesuffix(".md") + "-impl-report-20260101-1500.md"
    historical_result = (
        f"\n| `{g1_ref}#IMPL-5` | implemented | record-only: correction already checked |"
        if historical_card
        else ""
    )
    historical_verified = (
        f"\n| `{g1_ref}#IMPL-5` | verified | fresh positive reading at target; negative control off target |"
        if historical_card
        else ""
    )
    historical_card_scope = f", `{g1_ref}#IMPL-5`" if historical_card else ""
    v6 = g1.removesuffix(".md") + "-verify-report-20260101-1600.md"
    i6_ref = identity(i6)
    head6 = paths.get(first_pass_head or "", "none")
    head6_ref = identity(head6)
    (root / i6).write_text(
        f"""# Implementation report
**Delivery round:** 6 of {bound}
**Source:** `{g1_ref}`, `{head6_ref}`
{package}

## Summary
- **Wave gate exit status:** wave 1: 0 (marker present, log 12B)

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{g1_ref}#IMPL-3` | implemented | observable restored |
| `{g1_ref}#IMPL-4` | implemented | gap narrowed |{historical_result}

## Handoff
- Source: `{g1_ref}`
- Scope: `{g1_ref}#IMPL-3`, `{g1_ref}#IMPL-4`{historical_card_scope}
- State: `implemented`
- Evidence: `fixture`
- Next: `none`
"""
    )
    (root / v6).write_text(
        f"""# Verification
**Delivery round:** 6 of {bound}
**Source:** `{g1_ref}`, `{i6_ref}`, `none`
{package}
**Previous verification-chain head:** none
## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 6/6 |
| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |
| holistic audit | PASS | See `## Holistic audit`; completed independent walk |

## Holistic audit
Independent walk: IMPL-4's gap remains.

{ADMISSION_BLOCK}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{g1_ref}#IMPL-3` | verified | independent restored observable |
| `{g1_ref}#IMPL-4` | partial | gap remains |{historical_verified}

## Handoff
- Source: `{g1_ref}`
- Scope: `{g1_ref}#IMPL-3`, `{g1_ref}#IMPL-4`{historical_card_scope}
- State: `partial`
- Evidence: `fixture`
- Next: `none`
"""
    )
    rows.append(
        _ledger_row(
            5 if decision else 4,
            6,
            "verify-complete — BOUND",
            {iv1} if decision or historical_card else {iv1, adj},
            {iv2, adj} if historical_card else {iv2},
            set(),
            g1_ref,
        )
    )
    helper.ledger.write_text(
        helper.ledger.read_text().replace(
            "\n\n## A prose section", "\n" + rows[-1] + "\n\n## A prose section"
        )
    )
    helper.commit()
    paths.update(i6=i6, v6=v6)
    return paths


def build_mixed_regression_history(helper: RoundCloseResumeTests) -> dict[str, str]:
    """Asystent 1146's shape: a verified card re-measured `partial` beside a dirty one.

    Round 4 (V4: IMPL-1 verified, IMPL-2 partial, IV-01) is the setUp's. Round 5
    repairs IMPL-2 on the same guide, carries V4#IV-01, re-measures IMPL-1 and
    records it `partial` with its regression row V5#IV-02, and IMPL-2 stays
    `partial`. The optimistic union keeps IMPL-1 closed, so the routing set is
    `{IMPL-2}`; the contract admits only `{IMPL-1, IMPL-2}`.
    """
    root, g0, v4 = helper.root, helper.guide, helper.verification
    package = "\n".join(
        line
        for line in (root / g0).read_text().splitlines()
        if line.startswith("**") and not line.startswith("**Source:")
    )
    # A carried IV keeps its card through the typed row's Source cell.
    (root / v4).write_text(
        (root / v4)
        .read_text()
        .replace(
            "| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
            "| IV-01 | IMPL-2 | medium | rejected measurement |",
            "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|---|\n"
            "| IV-01 | DoD gap | medium | IMPL-2 | `src/path.py` | rejected "
            "measurement | repair it |",
        )
    )
    i5 = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
    v5 = "docs/impl-guides/first-guide-verify-report-20260101-1300.md"
    (root / i5).write_text(
        f"""# Implementation report
**Delivery round:** 5 of 50
**Source:** `{g0}`, `{v4}`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{g0}#IMPL-2` | implemented | remaining gap narrowed |

## Handoff
- Source: `{g0}`
- Scope: `{g0}#IMPL-2`
- State: `implemented`
- Evidence: `fixture`
- Next: `none`
"""
    )
    (root / v5).write_text(
        f"""# Verification
**Delivery round:** 5 of 50
**Source:** `{g0}`, `{i5}`, `{v4}`
{package}
- **Previous verification-chain head:** `{v4}`

## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 5/5 |
| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |
| holistic audit | PASS | See `## Holistic audit`; completed independent walk |

## Holistic audit
Independent walk: IMPL-1's observable regressed and IMPL-2's gap remains.

{ADMISSION_BLOCK}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{g0}#IMPL-1` | partial | re-measured: its declared scope changed and the observable regressed |
| `{g0}#IMPL-2` | partial | gap remains |

## Verification chain

- Attempted set: `{g0}#IMPL-2`
- Re-measured set: `{g0}#IMPL-2`, `{g0}#IMPL-1`

## Carried target IVs

| Finding | Card |
|---|---|
| `{v4}#IV-01` | `{g0}#IMPL-2` |

## Findings
| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-02 | Regression | medium | IMPL-1 | `src/path.py` | regressed observable | restore it |

## Handoff
- Source: `{g0}`
- Scope: `{g0}#IMPL-1`, `{g0}#IMPL-2`, IV-02, `{v4}#IV-01`
- State: `partial`
- Evidence: `fixture`
- Next: `none`
"""
    )
    op2, iv1, iv2 = f"{helper.fixture.SOURCE}#OP-02", f"{v4}#IV-01", f"{v5}#IV-02"
    row = _ledger_row(2, 5, "verify-complete", {op2, iv1, iv2}, set(), {iv2}, g0)
    helper.ledger.write_text(
        helper.ledger.read_text().replace(
            "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
        )
    )
    helper.commit()
    return {"g0": g0, "v4": v4, "i5": i5, "v5": v5}


def decision_report(ref: str, commit: str, *, word: str = "landed") -> str:
    """One operator decision report closing ``ref`` with a committed row."""

    tail = (
        f' `{commit}` | `python3 -c "print(1)"` | at target |'
        if word == "landed"
        else ""
    )
    head = (
        " Delivery commit | Read how | Value at decision |" if word == "landed" else ""
    )
    rule = "---|---|---|" if word == "landed" else ""
    return f"""# Operator decision — {word}

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |{head}
|---|---|---|---|---|{rule}
| `{ref}` | {word} | operator, fixture session | the IV's fix landed as a direct commit | the reading turns again |{tail}

## Handoff
- Source: `{ref.rpartition("#")[0]}`
- Scope: `{ref}`
- State: `decided`
- Evidence: `{commit}`
- Next: `ledger observation of the closure`
"""


class LegacyAttemptedSubsetResumeTests(unittest.TestCase):
    """Committed implementation reports are history: resume selects their Card results.

    The attempted-card field became a contract after reports had been committed
    with other shapes of it. Resume reads committed blobs only, so each round's
    attempted selection is that report's Card results — never a malformed
    declaration turned into an empty or partial selection, and never a scrape of
    IDs out of prose — and a verification's re-measured cards stay apart from it.
    """

    def helper(self) -> RoundCloseResumeTests:
        helper = RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        return helper

    @staticmethod
    def with_summary(helper: RoundCloseResumeTests, path: str, summary: str) -> None:
        report = helper.root / path
        report.write_text(
            report.read_text().replace(
                "\n## Card results", f"\n## Summary\n{summary}\n\n## Card results", 1
            )
        )
        helper.commit()

    @staticmethod
    def selections(
        run: Callable[[], tuple[Any, dict[str, Any]]],
    ) -> tuple[Any, dict[str, Any], list[tuple[frozenset[str], frozenset[str]]]]:
        """Run a resume, recording each round's (attempted, re-measured) pair."""
        calls: list[tuple[frozenset[str], frozenset[str]]] = []
        original = subject._remeasured_cards

        def spy(check: Any, attempted: frozenset[str]) -> frozenset[str]:
            remeasured = original(check, attempted)
            calls.append((attempted, remeasured))
            return remeasured

        with (
            patch.object(subject, "_remeasured_cards", side_effect=spy),
            patch.object(subject, "validate_record_bytes", return_value=[]),
        ):
            machine, result = run()
        return machine, result, calls

    def test_committed_bare_ids_resume_with_the_card_results_selection(self) -> None:
        helper = self.helper()
        self.with_summary(
            helper,
            helper.impl,
            "- **Invocation mode:** initial/full\n"
            "- **Attempted card subset:** `IMPL-1`, `IMPL-2`",
        )
        guide = helper.guide
        guide_ref = identity(guide)
        _machine, result, calls = self.selections(
            lambda: subject.resume_machine(
                root=helper.root,
                guide=guide,
                verification=helper.verification,
                ledger=helper.ledger,
            )
        )
        self.assertEqual(
            [(frozenset({f"{guide_ref}#IMPL-1", f"{guide_ref}#IMPL-2"}), frozenset())],
            calls,
        )
        self.assertEqual([f"{guide_ref}#IMPL-1"], result["verified"])
        self.assertEqual([f"{guide_ref}#IMPL-2"], result["dirty"])
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "resume",
                "--root",
                str(helper.root),
                "--guide",
                guide,
                "--verification",
                helper.verification,
                "--ledger",
                str(helper.ledger),
            )
        self.assertEqual(0, code, err)
        self.assertEqual(result["verified"], json.loads(out)["verified"])

    def three_card_helper(self) -> RoundCloseResumeTests:
        """The setUp history with IMPL-3 beside IMPL-1 on OP-01, attempted and verified.

        A second card on an already-planned finding leaves every ledger open set
        as it was, so only the card inventory grows — which an ellipsis between
        two full refs needs to leave a card out.
        """
        helper = self.helper()
        guide, source = helper.guide, helper.fixture.SOURCE
        guide_ref = identity(guide)
        old = helper.impl.replace("1000", "0950")
        second = f"| `{guide_ref}#IMPL-2` | implemented | remaining product gap |"
        implementation_edits = (
            (second, f"{second}\n| `{guide_ref}#IMPL-3` | implemented | second card |"),
            (
                f"`{guide_ref}#IMPL-2`\n- State",
                f"`{guide_ref}#IMPL-2`, `{guide_ref}#IMPL-3`\n- State",
            ),
        )
        edits: dict[str, tuple[tuple[str, str], ...]] = {
            guide: (
                (
                    "\n## Handoff",
                    f"\n### IMPL-3: Also preserved\n\n**Source:** `{identity(source)}#OP-01`\n"
                    "\n## Handoff",
                ),
            ),
            helper.impl: implementation_edits,
            old: implementation_edits,
            helper.verification: (
                (
                    f"| `{guide_ref}#IMPL-2` | partial | independent remaining product gap |",
                    f"| `{guide_ref}#IMPL-2` | partial | independent remaining product gap |\n"
                    f"| `{guide_ref}#IMPL-3` | verified | independent second reading |",
                ),
                (
                    f"`{guide_ref}#IMPL-2`, IV-01",
                    f"`{guide_ref}#IMPL-2`, `{guide_ref}#IMPL-3`, IV-01",
                ),
            ),
        }
        for path, replacements in edits.items():
            artifact = helper.root / path
            text = artifact.read_text()
            for before, after in replacements:
                self.assertEqual(1, text.count(before), (path, before))
                text = text.replace(before, after)
            artifact.write_text(text)
        helper.commit()
        return helper

    def resume_selection(
        self, helper: RoundCloseResumeTests, summary: str
    ) -> tuple[dict[str, Any], list[tuple[frozenset[str], frozenset[str]]]]:
        self.with_summary(helper, helper.impl, summary)
        _machine, result, calls = self.selections(
            lambda: subject.resume_machine(
                root=helper.root,
                guide=helper.guide,
                verification=helper.verification,
                ledger=helper.ledger,
            )
        )
        return result, calls

    def test_a_committed_incomplete_exact_subset_resumes_with_card_results(
        self,
    ) -> None:
        """A non-empty declared set that omits a Card results row selects nothing less.

        `attempted_card_subset or results` survives every empty parse and fails
        here: the field names IMPL-1 of the two cards the report ran.
        """
        helper = self.helper()
        guide = helper.guide
        guide_ref = identity(guide)
        result, calls = self.resume_selection(
            helper,
            "- **Invocation mode:** initial/full\n"
            f"- **Attempted card subset:** `{guide_ref}#IMPL-1`",
        )
        self.assertEqual(
            [(frozenset({f"{guide_ref}#IMPL-1", f"{guide_ref}#IMPL-2"}), frozenset())],
            calls,
        )
        self.assertEqual([f"{guide_ref}#IMPL-1"], result["verified"])
        self.assertEqual([f"{guide_ref}#IMPL-2"], result["dirty"])

    def test_a_committed_full_ref_ellipsis_resumes_with_card_results(self) -> None:
        """Two full refs around U+2026 declare their endpoints, never the range."""
        helper = self.three_card_helper()
        guide = helper.guide
        guide_ref = identity(guide)
        result, calls = self.resume_selection(
            helper,
            "- **Invocation mode:** initial/full\n"
            f"- **Attempted card subset:** `{guide_ref}#IMPL-1` … `{guide_ref}#IMPL-3`",
        )
        self.assertEqual(
            [
                (
                    frozenset(f"{guide_ref}#IMPL-{n}" for n in (1, 2, 3)),
                    frozenset(),
                )
            ],
            calls,
        )
        self.assertEqual(
            [f"{guide_ref}#IMPL-1", f"{guide_ref}#IMPL-3"], result["verified"]
        )
        self.assertEqual([f"{guide_ref}#IMPL-2"], result["dirty"])

    def test_a_committed_repair_keeps_re_measured_cards_apart_from_attempted(
        self,
    ) -> None:
        summaries = {
            "absent field": "- **Invocation mode:** repair",
            # A scrape of this prose would select IMPL-1 too and lose it as a
            # re-measurement; the report attempted exactly its one Card results row.
            "bare id plus prose": "- **Invocation mode:** repair\n"
            "- **Attempted card subset:** `IMPL-2` only. `IMPL-1` is unchanged since\n"
            "  round 4 and was re-measured, not re-run.",
        }
        contract = subject._phase_contract()
        for name, summary in summaries.items():
            with self.subTest(shape=name):
                helper = self.helper()
                paths = build_replan_history(
                    helper, remeasured=True, with_replan_guide=False
                )
                self.with_summary(helper, paths["i5"], summary)
                g0 = paths["g0"]
                machine, result, calls = self.selections(
                    lambda h=helper, p=paths: subject.resume_machine(
                        root=h.root,
                        guide=p["g0"],
                        verification=p["v5"],
                        ledger=h.ledger,
                    )
                )
                self.assertEqual(
                    (
                        frozenset({f"{identity(g0)}#IMPL-2"}),
                        frozenset({f"{identity(g0)}#IMPL-1"}),
                    ),
                    calls[-1],
                )
                self.assertIs(
                    contract.CardOutcome.PARTIAL,
                    machine.latest_measured_outcomes[f"{identity(g0)}#IMPL-1"],
                )
                self.assertEqual(
                    [
                        f"{identity(paths['v4'])}#IV-01",
                        f"{identity(paths['v5'])}#IV-02",
                    ],
                    result["open_target_ivs"],
                )


class PreflightCommittedAttemptedHistoryTests(GitFixture):
    """`preflight` runs before every verifier launch, re-measurement passes included.

    A re-measurement reuses the committed implementation report, so the command
    meets committed bytes: a report active at HEAD is history read by its Card
    results, while the same bytes as a draft are held to the attempted contract.
    """

    GUIDE = "docs/impl-guides/guide.md"
    PATH = "docs/impl-guides/guide-impl-report-20260101-1200.md"

    def report(self) -> str:
        rows = "\n".join(
            f"| `{self.GUIDE}#IMPL-{n}` | implemented | abc123 |" for n in (1, 2)
        )
        return (
            f"# Implementation Report\n\n**Source:** `{self.GUIDE}`, `none`\n\n"
            "## Summary\n"
            f"- **Source guide:** `{self.GUIDE}`\n"
            "- **Goal doc:** `docs/impl-guides/goal.md`\n"
            "- **First guide:** `docs/impl-guides/first.md`\n"
            "- **Parent cycle:** `none — standalone goal`\n"
            "- **Severity floor:** medium\n"
            "- **Start profile:** default\n"
            "- **Previous verification-chain head:** `none`\n"
            "- **Invocation mode:** initial/full\n"
            "- **Attempted card subset:** `IMPL-1`, `IMPL-2`\n\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{rows}\n\n"
            "## Handoff\n"
            f"- Source: `{self.GUIDE}`\n"
            f"- Scope: `{self.GUIDE}#IMPL-1`, `{self.GUIDE}#IMPL-2`\n"
            "- State: implemented\n- Evidence: abc123\n"
            f"- Next: `/impl-verify {self.GUIDE} {self.PATH}`\n"
        )

    def preflight(self, draft: Path, artifact_path: str) -> tuple[int, dict[str, Any]]:
        code, out, err = drive(
            "preflight",
            "--root",
            str(self.root),
            "--draft",
            str(draft),
            "--artifact-path",
            artifact_path,
            "--role",
            "implementation",
        )
        self.assertEqual("", err)
        return code, json.loads(out)

    def test_a_committed_legacy_report_passes_and_the_same_draft_is_refused(
        self,
    ) -> None:
        committed = self.root / self.PATH
        committed.parent.mkdir(parents=True)
        (self.root / self.GUIDE).write_text(
            "**Goal doc:** `docs/impl-guides/goal.md`\n"
            "**First guide:** `docs/impl-guides/first.md`\n"
            "**Parent cycle:** `none — standalone goal`\n"
            "**Severity floor:** medium\n"
            "**Start profile:** default\n\n"
            "### IMPL-1: first\n\n### IMPL-2: second\n",
            encoding="utf-8",
        )
        committed.write_text(self.report(), encoding="utf-8")
        self.commit("a committed legacy-shaped implementation report")
        draft = self.directory / "draft.md"
        draft.write_text(self.report(), encoding="utf-8")
        uncommitted = self.PATH.replace("1200", "1300")

        history = self.preflight(committed, self.PATH)
        new = self.preflight(draft, uncommitted)

        self.assertEqual((0, []), (history[0], history[1]["errors"]))
        self.assertEqual(1, new[0])
        self.assertTrue(
            any(
                "implementation card-set equality failed" in error
                for error in new[1]["errors"]
            ),
            new[1]["errors"],
        )


class RoundCloseContractTests(unittest.TestCase):
    """IMPL-1 and IMPL-7: the runtime contract names the tool and the retention."""

    @classmethod
    def setUpClass(cls) -> None:
        text = RUNTIME_REFERENCE.read_text(encoding="utf-8")
        start = text.index("### Generated round inputs")
        cls.section = text[start : text.index("### Code-owned capability preflight")]

    def flat(self) -> str:
        return " ".join(self.section.split())

    def test_the_contract_lists_the_close_tool_s_subcommands_in_order(self) -> None:
        flat = self.flat()
        self.assertIn("tools/round_close.py", flat)
        positions = [
            flat.index(f"`{command}`")
            for command in (
                "integrate",
                "report",
                "stage-row",
                "observe",
                "retain",
                "replay",
            )
        ]
        self.assertEqual(
            sorted(positions),
            positions,
            "the contract must list the subcommands in the order the round runs them",
        )

    def test_the_contract_reads_every_exit_status_and_repeats_no_done_step(
        self,
    ) -> None:
        flat = self.flat()
        self.assertIn("its own subprocess whose exit status is read", flat)
        self.assertIn("first failing step stops the run and is named", flat)
        self.assertIn("reported done rather than repeated", flat)

    def test_the_contract_names_the_retention_directory_and_its_boundary(self) -> None:
        flat = self.flat()
        self.assertIn("docs/cycle-state/evidence/round-N/", flat)
        self.assertIn("256 KiB", flat)
        self.assertIn("outside the records directory", flat)
        self.assertIn("never a state store the guard derives from", flat)


PROGRESS_SOURCE_REF = identity("docs/audits/review.md")
PROGRESS_SOURCE_FINDING_REF = identity("docs/audits/review.md#OP-01")
PROGRESS_GUIDE_REF = identity("docs/impl-guides/fixture-impl-guide-20260101-0900.md")
PROGRESS_IMPLEMENTATION_REF = identity(
    "docs/impl-guides/fixture-impl-guide-20260101-0900-impl-report-20260101-1000.md"
)
PROGRESS_VERIFICATION_REF = identity(
    "docs/impl-guides/fixture-impl-guide-20260101-0900-verify-report-20260101-1100.md"
)

PROGRESS_GUIDE = f"""# Guide

**Goal doc:** none
**Parent cycle:** none

### IMPL-01: First

**Wave:** 1

**Source:** `{PROGRESS_SOURCE_FINDING_REF}`

### IMPL-02: Second

**Wave:** 2

**Source:** `{PROGRESS_SOURCE_FINDING_REF}`

## Handoff
- Source: `{PROGRESS_SOURCE_REF}`
- Scope: `{PROGRESS_SOURCE_FINDING_REF}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl {PROGRESS_GUIDE_REF}`
"""

PROGRESS_IMPLEMENTATION = f"""# Implementation Report — fixture

**Delivery round:** 1 of 5
**Source:** `{PROGRESS_GUIDE_REF}`, `none`

## Summary
- **Runtime and workspace mode:** Claude harness; isolated worktree
- **Reasoning tier applied:** Workstream A: high/default → `opus-5` at `xhigh`

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{PROGRESS_GUIDE_REF}#IMPL-01` | implemented | abc123 |

## Handoff
- Source: `{PROGRESS_GUIDE_REF}`
- Scope: `{PROGRESS_GUIDE_REF}#IMPL-01`
- State: `implemented`
- Evidence: `abc123`
- Next: `/impl-verify {PROGRESS_GUIDE_REF} {PROGRESS_IMPLEMENTATION_REF}`
"""

PROGRESS_VERIFICATION = f"""# Verification — fixture

**Delivery round:** 1 of 5
**Source:** `{PROGRESS_GUIDE_REF}`, `{PROGRESS_IMPLEMENTATION_REF}`, `none`
**Previous verification-chain head:** `none`

## Summary
- **Reasoning tier applied:** verification final/default → `opus-5` at `xhigh`

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{PROGRESS_GUIDE_REF}#IMPL-01` | verified | independent re-run |
| `{PROGRESS_GUIDE_REF}#IMPL-02` | not checked | not re-measured this pass |

## Handoff
- Source: `{PROGRESS_GUIDE_REF}`
- Scope: `{PROGRESS_GUIDE_REF}#{{IMPL-01,IMPL-02}}`
- State: `verified`
- Evidence: `independent re-run`
- Next: `none`
"""


class RoundCloseProgressTests(GitFixture):
    """OP-02 (round 29): the progress display is derived, never passed in."""

    GUIDE = "docs/impl-guides/fixture-impl-guide-20260101-0900.md"

    def setUp(self) -> None:
        super().setUp()
        (self.root / "docs/audits").mkdir(parents=True)
        (self.root / "docs/impl-guides").mkdir(parents=True)
        (self.root / "docs/audits" / "review.md").write_text(
            REPORT.format(name="review.md"), encoding="utf-8"
        )
        (self.root / self.GUIDE).write_text(PROGRESS_GUIDE, encoding="utf-8")
        (self.root / "version.txt").write_text("14.0.0\n", encoding="utf-8")
        self.commit("guide")

    def with_reports(self) -> None:
        stem = self.GUIDE.removesuffix(".md")
        (self.root / f"{stem}-impl-report-20260101-1000.md").write_text(
            PROGRESS_IMPLEMENTATION, encoding="utf-8"
        )
        (self.root / f"{stem}-verify-report-20260101-1100.md").write_text(
            PROGRESS_VERIFICATION, encoding="utf-8"
        )
        self.commit("reports")

    def rows(self, rendered: dict[str, Any]) -> dict[str, dict[str, Any]]:
        return {row["level"]: row for row in rendered["rows"]}

    @staticmethod
    def line(rendered: dict[str, Any], label: str) -> str:
        """The display's one line that starts with `label`."""
        (found,) = [
            line for line in rendered["display"].splitlines() if line.startswith(label)
        ]
        return found

    def test_progress_prints_the_toolkit_version_not_the_target_version(self) -> None:
        expected = (
            (subject.TOOLKIT_ROOT / "version.txt").read_text(encoding="utf-8").strip()
        )
        target_version = self.root / "version.txt"
        for value in ("14.0.0", None):
            with self.subTest(target_version=value):
                if value is None:
                    target_version.unlink(missing_ok=True)
                else:
                    target_version.write_text(value + "\n", encoding="utf-8")
                rendered = subject.render_progress(self.root, self.GUIDE)
                self.assertEqual(
                    f"**Toolkit version:** {expected}",
                    self.line(rendered, "**Toolkit version:**"),
                )

    def test_a_deviation_names_its_decision_in_either_root_spelling(self) -> None:
        # docs/audits/pragmatic-review-report-v158.md#CR-01: readiness keys an
        # unadmitted-writer deviation's decision by its identity, as resume does.
        recovered = _unadmitted_resume_history(self, recovered=True)
        root, implementation = recovered["root"], recovered["implementation"]
        text = (root / implementation).read_text(encoding="utf-8")
        decision = recovered["deviation"].split("`")[1]
        path, _, entry = decision.partition("#")
        for spelling in sorted(
            {identity(decision), f"{physical_path(root, path)}#{entry}"}
        ):
            with self.subTest(spelling=spelling):
                self.assertEqual(
                    [],
                    report_preflight.unadmitted_writer_errors(
                        text.replace(decision, spelling),
                        root=root,
                        artifact_path=implementation,
                    ),
                )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation(
        self,
    ) -> None:
        from tools import terminal_owner

        recovered = _unadmitted_resume_history(self, recovered=True)
        rendered = subject.render_progress(recovered["root"], recovered["guide"])
        self.assertIn(
            "**Unadmitted writer:** " + recovered["deviation"],
            rendered["display"],
        )
        self.assertEqual(
            [
                {
                    "card": "IMPL-1",
                    "report": recovered["implementation"],
                    "deviation": recovered["deviation"],
                }
            ],
            rendered["unadmitted_writer"],
        )
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            _machine, summary = subject.resume_machine(
                root=recovered["root"],
                guide=recovered["guide"],
                verification=recovered["verification"],
                ledger=recovered["ledger"],
            )
        self.assertEqual(
            [
                {
                    "card": "IMPL-1",
                    "report": recovered["implementation"],
                    "deviation": recovered["deviation"],
                }
            ],
            summary["unadmitted_writer"],
        )
        self.assertIn(
            "## Unadmitted writer\n\n- " + recovered["deviation"],
            terminal_owner._unadmitted_writer_section(summary),
        )
        report_text = (recovered["root"] / recovered["implementation"]).read_text(
            encoding="utf-8"
        )
        errors = report_preflight.implementation_readiness_errors(
            report_text.replace("- " + recovered["deviation"] + "\n", ""),
            root=recovered["root"],
            artifact_path=recovered["implementation"],
        )
        self.assertTrue(
            any(recovered["deviation"] in error for error in errors), errors
        )

        ordinary = _unadmitted_resume_history(self, recovered=False)
        ordinary_progress = subject.render_progress(ordinary["root"], ordinary["guide"])
        self.assertNotIn("**Unadmitted writer:**", ordinary_progress["display"])
        self.assertEqual([], ordinary_progress["unadmitted_writer"])
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            _machine, ordinary_summary = subject.resume_machine(
                root=ordinary["root"],
                guide=ordinary["guide"],
                verification=ordinary["verification"],
                ledger=ordinary["ledger"],
            )
        self.assertEqual([], ordinary_summary["unadmitted_writer"])

    def test_a_guide_with_no_report_renders_derived_zeros_and_named_unavailables(
        self,
    ) -> None:
        rendered = subject.render_progress(self.root, self.GUIDE)
        rows = self.rows(rendered)
        self.assertEqual(
            list(subject.PROGRESS_LEVELS), [r["level"] for r in rendered["rows"]]
        )
        self.assertEqual(
            ("0", "2", "0%"), tuple(rows["plan"][k] for k in ("done", "of", "%"))
        )
        self.assertEqual("1 of 2", rows["wave / stage"]["position"])
        self.assertEqual("0 of 5", rows["repair round"]["position"])
        self.assertIn("outside a Goal package", rows["outcome round"]["reason"])
        self.assertIn("outside a Review Cycle", rows["open — this cycle"]["reason"])
        self.assertEqual("1", rows["open — repository"]["done"])
        self.assertEqual(
            "0 done / 0 running / unavailable planned", rows["rounds"]["position"]
        )
        display = rendered["display"]
        self.assertTrue(
            display.startswith("# Progress — fixture-impl-guide-20260101-0900\n")
        )
        self.assertIn(
            "\n**ELI5:** wave 1 of 2, 0 of 2 cards independently verified; 0 attempted; no round is running\n",
            display,
        )
        self.assertIn(
            "**Delegated implementer:** unavailable — no implementation report yet",
            display,
        )
        self.assertIn(
            "Card outcomes: not attempted 2. Open IV: 0. Open EFF: 0.", display
        )
        self.assertIsNotNone(subject.PROGRESS_STATUS_LINE.fullmatch(rendered["eli5"]))

    GOAL = "docs/impl-guides/fixture-impl-guide-20260101-0900-goal.md"

    def join_goal_package(self, bound: int) -> None:
        """OP-32: the guide joins a Goal package recording its own Round bound."""
        package = (
            f"**Goal doc:** `{identity(self.GOAL)}`\n"
            f"**First guide:** `{identity(self.GUIDE)}`\n"
            "**Parent cycle:** `none — standalone goal`\n"
            "**Severity floor:** medium\n**Start profile:** default\n"
        )
        (self.root / self.GOAL).write_text(
            f"# Goal\n\n{package}**Source reports:** `{PROGRESS_SOURCE_REF}`\n"
            f"**Round bound:** {bound}\n",
            encoding="utf-8",
        )
        guide = self.root / self.GUIDE
        guide.write_text(
            guide.read_text(encoding="utf-8").replace(
                "**Goal doc:** none\n**Parent cycle:** none\n", package
            ),
            encoding="utf-8",
        )
        self.commit("the guide's Goal package", first=True)

    def test_a_goal_package_without_reports_counts_against_its_own_round_bound(
        self,
    ) -> None:
        outside = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual(
            ("0 of 5", 5),
            (self.rows(outside)["repair round"]["position"], outside["round_bound"]),
            "outside a Goal package the phase machine's default still applies",
        )
        self.join_goal_package(10)
        rendered = subject.render_progress(self.root, self.GUIDE)
        row = self.rows(rendered)["repair round"]
        self.assertEqual("0 of 10", row["position"])
        self.assertEqual(10, rendered["round_bound"])

    def test_a_report_without_a_delivery_round_field_counts_against_the_goal_bound(
        self,
    ) -> None:
        self.join_goal_package(10)
        stem = self.GUIDE.removesuffix(".md")
        (self.root / f"{stem}-impl-report-20260101-1000.md").write_text(
            PROGRESS_IMPLEMENTATION.replace("**Delivery round:** 1 of 5\n", ""),
            encoding="utf-8",
        )
        self.commit("a report written without a Delivery round field")
        rendered = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual("1 of 10", self.rows(rendered)["repair round"]["position"])
        self.assertEqual(
            (1, 10, 2),
            tuple(rendered[key] for key in self.ROUND_KEYS),
        )

    def test_reports_move_every_derived_row_and_the_eli5_line(self) -> None:
        self.with_reports()
        rendered = subject.render_progress(self.root, self.GUIDE)
        rows = self.rows(rendered)
        self.assertEqual(
            ("1", "2", "50%"), tuple(rows["plan"][k] for k in ("done", "of", "%"))
        )
        self.assertEqual("2 of 2", rows["wave / stage"]["position"])
        self.assertEqual("1 of 5", rows["repair round"]["position"])
        self.assertEqual(
            ("1", "1"), (rows["repair round"]["done"], rows["repair round"]["of"])
        )
        self.assertEqual(("1", "2"), (rows["cards"]["done"], rows["cards"]["of"]))
        self.assertEqual(
            ("1", "2"),
            (rows["taken this round"]["done"], rows["taken this round"]["of"]),
        )
        self.assertEqual(
            ("1", "2"),
            (rows["closed this cycle"]["done"], rows["closed this cycle"]["of"]),
        )
        self.assertEqual(
            "1 done / 0 running / unavailable planned", rows["rounds"]["position"]
        )
        display = rendered["display"]
        self.assertIn(
            "**ELI5:** wave 2 of 2, 1 of 2 cards independently verified; 1 attempted; no round is running",
            display,
        )
        self.assertIn(
            f"**Chain head:** `{physical_path(self.root, PROGRESS_VERIFICATION_REF)}`",
            display,
        )
        self.assertIn(
            "**Delegated implementer:** Claude harness; isolated worktree", display
        )
        self.assertIn("`opus-5` at `xhigh`", display)
        self.assertIn("verified 1", display)
        self.assertIn("Open IV: 0. Open EFF: 0.", display)

    def test_toolkit_root_aliases_and_same_attempt_report_successor(self) -> None:
        legacy_guide = identity("docs/impl-guides/fixture-impl-guide-20260101-0900.md")
        guide_file = self.root / physical_path(self.root, self.GUIDE)
        audit_file = self.root / physical_path(self.root, "docs/audits/review.md")
        for source, target in (
            (guide_file.parent, self.root / identity("docs/impl-guides")),
            (audit_file.parent, self.root / identity("docs/audits")),
        ):
            if source != target:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(source, target)
        self.GUIDE = legacy_guide
        self.with_reports()
        stem = self.GUIDE.removesuffix(".md")
        old = f"{stem}-impl-report-20260101-1000.md"
        successor = f"{stem}-impl-report-20260101-1030.md"
        (self.root / successor).write_text(
            PROGRESS_IMPLEMENTATION
            + f"\n## Superseded report\n\nThis report supersedes `{old}` "
            "for the same delivery round and the same attempted card subset.\n",
            encoding="utf-8",
        )
        verify = self.root / f"{stem}-verify-report-20260101-1100.md"
        verify.write_text(verify.read_text().replace(old, successor))
        (self.root / "docs/plumbrule").mkdir(exist_ok=True)
        for kind in ("impl-guides", "audits"):
            shutil.move(self.root / "docs" / kind, self.root / "docs/plumbrule" / kind)
        for path in (self.root / "docs/plumbrule").rglob("*.md"):
            path.write_text(
                path.read_text()
                .replace("docs/impl-guides/", "docs/plumbrule/impl-guides/")
                .replace("docs/audits/", "docs/plumbrule/audits/")
            )
        self.commit("physical lifecycle root and report correction", first=True)
        physical_guide = (
            "docs/plumbrule/impl-guides/fixture-impl-guide-20260101-0900.md"
        )
        rendered = subject.render_progress(self.root, physical_guide)
        rows = self.rows(rendered)
        self.assertEqual("1", rows["plan"]["done"])
        self.assertEqual("1", rows["cards"]["done"])
        self.assertEqual("1", rows["taken this round"]["done"])
        self.assertEqual("1", rows["repair round"]["of"])
        self.assertEqual(
            "1 done / 0 running / unavailable planned", rows["rounds"]["position"]
        )
        self.assertEqual(
            rendered["rows"], subject.render_progress(self.root, self.GUIDE)["rows"]
        )

    def test_a_committed_legacy_attempted_field_leaves_progress_derivable(
        self,
    ) -> None:
        """`progress` reads committed reports through `open`/`cards`, as history.

        A committed report's attempted-card field in a shape written before the
        contract existed is read by its Card results, so the display stays
        derivable instead of failing through the guard's error channel.
        """
        stem = self.GUIDE.removesuffix(".md")
        report = self.root / f"{stem}-impl-report-20260101-1000.md"
        (self.root / f"{stem}-verify-report-20260101-1100.md").write_text(
            PROGRESS_VERIFICATION, encoding="utf-8"
        )
        shapes = {
            "absent field": "- **Invocation mode:** initial/full\n",
            "bare ids": "- **Invocation mode:** initial/full\n"
            "- **Attempted card subset:** `IMPL-01`\n",
        }
        for name, fields in shapes.items():
            with self.subTest(shape=name):
                report.write_text(
                    PROGRESS_IMPLEMENTATION.replace(
                        "## Summary\n", f"## Summary\n{fields}", 1
                    ),
                    encoding="utf-8",
                )
                self.commit(f"legacy report: {name}", first=True)
                code, out, err = drive(
                    "progress", "--root", str(self.root), "--guide", self.GUIDE
                )
                self.assertEqual(0, code, err)
                self.assertIn("1 of 2 cards independently verified; 1 attempted", out)

    def test_progress_reads_partial_and_failed_outcomes_not_guard_aggregate(
        self,
    ) -> None:
        self.with_reports()
        report = (
            self.root
            / "docs/impl-guides/fixture-impl-guide-20260101-0900-verify-report-20260101-1100.md"
        )
        report.write_text(
            report.read_text()
            .replace("| verified |", "| partial |")
            .replace("| not checked |", "| failed |")
        )
        self.commit("independent dirty outcomes", first=True)
        rendered = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual({"partial": 1, "failed": 1}, rendered["outcomes"])
        self.assertEqual(
            "Card outcomes: failed 1, partial 1",
            rendered["display"].splitlines()[-1].partition(". Open IV:")[0],
        )

    REPLAN = "docs/impl-guides/fixture-iv-impl-guide-20260101-1200.md"
    OWN_HEAD = "docs/impl-guides/fixture-impl-guide-20260101-0900-verify-report-20260101-1100.md"
    ROUND_KEYS = ("spent_rounds", "round_bound", "next_attempt")

    def replan_chain(self, *, goal: str | None = None) -> dict[str, str]:
        """The Asystent round 18-20 shape: a target-IV replan whose verification
        reports are named `…-iv-verify-report-…`, not after the replan guide."""
        self.with_reports()
        package = f"**Goal doc:** `{goal}`\n" if goal else "**Goal doc:** none\n"
        (self.root / self.REPLAN).write_text(
            f"""# Replan guide

**Source:** `{self.OWN_HEAD}`
{package}**First guide:** `{self.GUIDE}`
**Parent cycle:** none

### IMPL-03: Replanned

**Wave:** 1

**Source:** `docs/audits/review.md#OP-01`

## Handoff
- Source: `{self.OWN_HEAD}`
- Scope: `docs/audits/review.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl {self.REPLAN}`
""",
            encoding="utf-8",
        )
        paths: dict[str, str] = {}
        previous = "none"
        declared = (
            f"- **First guide:** `{identity(self.GUIDE).replace('docs/', 'docs/plumbrule/', 1)}`\n"
            + (f"- **Goal doc:** `{goal}`\n" if goal else "")
        )
        for number, (impl_stamp, verify_stamp) in enumerate(
            (("20260101-1300", "20260101-1400"), ("20260101-1500", "20260101-1600")),
            2,
        ):
            impl = f"{self.REPLAN.removesuffix('.md')}-impl-report-{impl_stamp}.md"
            verify = f"docs/impl-guides/fixture-iv-verify-report-{verify_stamp}.md"
            (self.root / impl).write_text(
                f"""# Implementation Report — replan round {number}

**Delivery round:** {number} of 5
**Source:** `{self.REPLAN}`, `{previous}`
{declared}
## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{self.REPLAN}#IMPL-03` | implemented | round {number} |

## Handoff
- Source: `{self.REPLAN}`
- Scope: `{self.REPLAN}#IMPL-03`
- State: `implemented`
- Evidence: `round {number}`
- Next: `/impl-verify {self.REPLAN} {impl}`
""",
                encoding="utf-8",
            )
            outcome = "partial" if number == 2 else "verified"
            links = f"`{self.REPLAN}`, `{impl}`, `{previous}`"
            # Round 2's verification links only through its Handoff 3-tuple.
            bold = "" if number == 2 else f"**Source:** {links}\n"
            (self.root / verify).write_text(
                f"""# Verification — replan round {number}

**Delivery round:** {number} of 5
{bold}**Previous verification-chain head:** `{previous}`
{declared}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{self.REPLAN}#IMPL-03` | {outcome} | independent round {number} |

## Handoff
- Source: {links if number == 2 else f"`{self.REPLAN}`"}
- Scope: `{self.REPLAN}#IMPL-03`
- State: `{outcome}`
- Evidence: `independent round {number}`
- Next: `none`
""",
                encoding="utf-8",
            )
            paths[f"impl{number}"], paths[f"verify{number}"] = impl, verify
            previous = verify
        self.commit("replan chain with mixed report names")
        return paths

    def foreign_verification(
        self, path: str, *, guide: str, extra: str = "", card: str = "IMPL-03"
    ) -> None:
        (self.root / path).write_text(
            f"""# Verification — another chain

**Delivery round:** 4 of 5
**Source:** `{guide}`, `docs/impl-guides/other-impl-guide-20260101-0800-impl-report-20260102-0800.md`, `none`
**Previous verification-chain head:** `none`
{extra}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{guide}#{card}` | verified | another chain |

## Handoff
- Source: `{guide}`
- Scope: `{guide}#{card}`
- State: `verified`
- Evidence: `another chain`
- Next: `none`
""",
            encoding="utf-8",
        )

    def test_a_replan_reads_its_linked_reports_whatever_their_names(self) -> None:
        paths = self.replan_chain()
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )
        self.assertEqual("3 of 5", rows["repair round"]["position"])
        self.assertEqual(
            ("3", "3"), (rows["repair round"]["done"], rows["repair round"]["of"])
        )
        self.assertEqual(
            "3 done / 0 running / unavailable planned", rows["rounds"]["position"]
        )
        self.assertEqual(
            Path(paths["verify3"]).stem, rows["closed this cycle"]["position"]
        )
        self.assertEqual(
            Path(paths["impl3"]).stem, rows["taken this round"]["position"]
        )
        detail = rendered["display"].split("Rounds detail: ", 1)[1].splitlines()[0]
        self.assertEqual(
            [
                "round 1: done — fixture-impl-guide-20260101-0900-impl-report-20260101-1000",
                f"round 2: done — {Path(paths['impl2']).stem}",
                f"round 3: done — {Path(paths['impl3']).stem}",
            ],
            detail.split("; "),
        )
        self.assertEqual({"verified": 1}, rendered["outcomes"])
        self.assertIn("no round is running", rendered["eli5"])

    def test_a_newer_foreign_report_is_never_the_chain_head(self) -> None:
        paths = self.replan_chain()
        # Newer than every chain report; one even carries the replan's own stem.
        self.foreign_verification(
            f"{self.REPLAN.removesuffix('.md')}-verify-report-20260102-0900.md",
            guide="docs/impl-guides/other-impl-guide-20260101-0800.md",
        )
        self.foreign_verification(
            "docs/impl-guides/fixture-iv-verify-report-20260102-1000.md",
            guide="docs/impl-guides/other-impl-guide-20260101-0800.md",
        )
        self.commit("foreign newer verification reports")
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )
        self.assertEqual(
            ("3 of 5", "3", "3"),
            (
                rows["repair round"]["position"],
                rows["repair round"]["done"],
                rows["repair round"]["of"],
            ),
        )
        self.assertNotIn("2026-01-02", rendered["display"])
        self.assertNotIn("20260102", rendered["display"])

    def test_a_report_of_another_goal_package_makes_the_head_unavailable(self) -> None:
        goal = "docs/impl-guides/fixture-impl-guide-20260101-0900-goal.md"
        (self.root / goal).write_text(
            "# Goal\n\n**Source reports:** `docs/audits/review.md`\n",
            encoding="utf-8",
        )
        self.replan_chain(goal=goal)
        claimed = "docs/impl-guides/fixture-iv-verify-report-20260102-1000.md"
        self.foreign_verification(
            claimed,
            guide=self.REPLAN,
            extra="**Goal doc:** `docs/impl-guides/another-goal.md`\n",
        )
        self.commit("a report claiming the replan under another Goal package")
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertTrue(
            any(
                entry.startswith(f"{claimed}: ") and "another Goal package" in entry
                for entry in rendered["contradictions"]
            ),
            rendered["contradictions"],
        )
        self.assertEqual(
            ("—", "—", "—"),
            tuple(rows["outcome round"][k] for k in ("done", "of", "%")),
        )
        self.assertIn("another Goal package", rows["outcome round"]["reason"])
        self.assertEqual("—", rows["closed this cycle"]["position"])

    def test_every_guide_of_a_replan_chain_reads_the_same_head_and_rounds(
        self,
    ) -> None:
        paths = self.replan_chain()
        root_guide = subject.render_progress(self.root, self.GUIDE)
        replan = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(root_guide, "**Chain head:**"),
        )
        for key in ("completed_current_rounds", "spent_rounds", "next_attempt"):
            self.assertEqual(replan[key], root_guide[key], key)
        self.assertEqual(
            "3 done / 0 running / unavailable planned",
            self.rows(root_guide)["rounds"]["position"],
        )
        # Card rows stay the subject guide's own.
        self.assertEqual(
            ("1", "2"),
            (
                self.rows(root_guide)["plan"]["done"],
                self.rows(root_guide)["plan"]["of"],
            ),
        )

    def test_a_previous_head_written_in_prose_still_links_the_chain(self) -> None:
        paths = self.replan_chain()
        verify = self.root / paths["verify3"]
        verify.write_text(
            verify.read_text().replace(
                f"**Previous verification-chain head:** `{paths['verify2']}`",
                f"**Previous verification-chain head:** {paths['verify2']} — the report "
                "whose `IMPL-03` stayed partial",
            )
        )
        self.commit("legacy prose around the previous head", first=True)
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )

    def test_an_unresolvable_replan_source_is_unavailable_not_none(self) -> None:
        self.replan_chain()
        missing = "docs/impl-guides/fixture-impl-guide-20260101-0900-verify-report-20251231-2300.md"
        replan = self.root / self.REPLAN
        replan.write_text(
            replan.read_text().replace(
                f"**Source:** `{self.OWN_HEAD}`", f"**Source:** `{missing}`"
            )
        )
        for report in (self.root / "docs/impl-guides").glob("fixture-iv-*report-*.md"):
            report.unlink()
        self.commit("a replan whose source verification is not tracked", first=True)
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            [identity(self.REPLAN)],
            [
                identity(entry.partition(": ")[0])
                for entry in rendered["contradictions"]
            ],
        )
        self.assertEqual(
            ("—", "—"),
            (
                self.rows(rendered)["rounds"]["position"],
                self.rows(rendered)["rounds"]["done"],
            ),
        )
        self.assertIsNone(rendered["next_attempt"])

    def replan_guide(self, path: str, source: str) -> None:
        (self.root / path).write_text(
            f"""# Replan guide

**Source:** {source}
**Goal doc:** none
**First guide:** `{self.GUIDE}`
**Parent cycle:** none

### IMPL-04: Later

**Wave:** 1

**Source:** `docs/audits/review.md#OP-01`

## Handoff
- Source: {source}
- Scope: `docs/audits/review.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl {path}`
""",
            encoding="utf-8",
        )

    def test_a_fresh_replan_heads_at_its_source_from_every_guide(self) -> None:
        paths = self.replan_chain()
        fresh = "docs/impl-guides/fixture-iv2-impl-guide-20260101-1700.md"
        alias = physical_path(self.root, paths["verify3"])
        self.replan_guide(fresh, f"`{alias}#IV-01`")
        self.commit("a replan of the replan, admitted with no attempt yet")
        for guide in (self.GUIDE, self.REPLAN, fresh):
            with self.subTest(guide=guide):
                rendered = subject.render_progress(self.root, guide)
                self.assertEqual(
                    f"**Chain head:** `{paths['verify3']}`",
                    self.line(rendered, "**Chain head:**"),
                )
                self.assertEqual(
                    "3 done / 0 running / unavailable planned",
                    self.rows(rendered)["rounds"]["position"],
                )

    def test_only_an_exact_verification_source_continues_a_chain(self) -> None:
        paths = self.replan_chain()
        mixed = "docs/impl-guides/fixture-mixed-impl-guide-20260101-1700.md"
        self.replan_guide(mixed, f"`{paths['verify3']}`, `docs/audits/review.md`")
        effect = "docs/impl-guides/fixture-eff-impl-guide-20260101-1800.md"
        self.replan_guide(
            effect,
            "`docs/audits/outcome-review-fixture-iv-verify-report-20260101-1600-20260101-1750.md`",
        )
        self.commit("guides whose Source is not one verification report")
        for guide in (mixed, effect):
            with self.subTest(guide=guide):
                rendered = subject.render_progress(self.root, guide)
                self.assertEqual(
                    "**Chain head:** none", self.line(rendered, "**Chain head:**")
                )
                self.assertEqual(
                    "0 done / 0 running / unavailable planned",
                    self.rows(rendered)["rounds"]["position"],
                )
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(
                subject.render_progress(self.root, self.REPLAN), "**Chain head:**"
            ),
        )

    def test_a_verification_linked_only_by_its_handoff_is_no_fork(self) -> None:
        # impl-verify's pre-admission-blocked form: no bold Source or Previous
        # field, the link only as the Handoff's Source 3-tuple.
        paths = self.replan_chain()
        verify = self.root / paths["verify3"]
        links = f"`{self.REPLAN}`, `{paths['impl3']}`, `{paths['verify2']}`"
        verify.write_text(
            "\n".join(
                line
                for line in verify.read_text().splitlines()
                if not line.startswith(
                    ("**Source:**", "**Previous verification-chain head:**")
                )
            ).replace(f"- Source: `{self.REPLAN}`", f"- Source: {links}")
            + "\n"
        )
        self.commit("the head's links only in its Handoff", first=True)
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )
        self.assertEqual(
            "3 done / 0 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )

    def test_a_role_is_the_last_role_in_a_name(self) -> None:
        # A replan named from its source before the stem rule, and its report:
        # the report's name contains `-verify-report-` and is still a report of
        # the implementation role, never a second head.
        paths = self.replan_chain()
        nested = paths["verify3"].replace(".md", "-impl-guide-20260101-1700.md")
        self.replan_guide(nested, f"`{paths['verify3']}`")
        report = nested.replace(".md", "-impl-report-20260101-1800.md")
        (self.root / report).write_text(
            f"""# Implementation Report — nested name

**Delivery round:** 4 of 5
**Source:** `{nested}`, `none`

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{nested}#IMPL-04` | implemented | round 4 |

## Handoff
- Source: `{nested}`
- Scope: `{nested}#IMPL-04`
- State: `implemented`
- Evidence: `round 4`
- Next: `/impl-verify {nested} {report}`
""",
            encoding="utf-8",
        )
        self.commit("a nested-role replan and its running attempt")
        rendered = subject.render_progress(self.root, nested)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )
        self.assertEqual(
            "3 done / 1 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )

    def test_a_cyclic_verification_chain_is_unavailable(self) -> None:
        paths = self.replan_chain()
        verify = self.root / paths["verify2"]
        verify.write_text(
            verify.read_text().replace(
                "**Previous verification-chain head:** `none`",
                f"**Previous verification-chain head:** `{paths['verify3']}`",
            )
        )
        self.commit("a corrupted chain whose reports name each other", first=True)
        code, out, _ = drive(
            "progress", "--root", str(self.root), "--guide", self.REPLAN, "--json"
        )
        self.assertEqual((0, True), (code, bool(json.loads(out)["contradictions"])))
        self.assertEqual(
            "unavailable", self.line(json.loads(out), "**Chain head:**").split()[2]
        )

    def test_a_report_after_the_replan_source_is_not_the_replans(self) -> None:
        paths = self.replan_chain()
        later = "docs/impl-guides/fixture-impl-guide-20260101-0900-verify-report-20260101-1650.md"
        (self.root / later).write_text(
            PROGRESS_VERIFICATION.replace(
                "`none`\n**Previous", f"`{self.OWN_HEAD}`\n**Previous"
            ).replace(
                "**Previous verification-chain head:** `none`",
                f"**Previous verification-chain head:** `{self.OWN_HEAD}`",
            ),
            encoding="utf-8",
        )
        self.commit("a re-measurement of the original guide after its replan")
        # Two chain ends (R10): the later one of the old guide, and the replan's.
        (entry,) = subject.render_progress(self.root, self.REPLAN)["contradictions"]
        self.assertEqual(
            {later, paths["verify3"]}, set(re.findall(r"docs/[^ ,]+\.md", entry))
        )

    def test_a_report_named_after_the_chain_but_unlinked_is_unavailable(self) -> None:
        self.replan_chain()
        orphan = f"{self.REPLAN.removesuffix('.md')}-impl-report-20260101-1700.md"
        (self.root / orphan).write_text(
            "# Implementation Report — correction\n\nNo Source line.\n",
            encoding="utf-8",
        )
        self.commit("an unlinked report named after the replan")
        # Nobody can read it, and its path names a guide of the chain (R9).
        (entry,) = subject.render_progress(self.root, self.REPLAN)["contradictions"]
        self.assertTrue(entry.startswith(f"{orphan}: "), entry)

    def test_a_forked_verification_chain_is_unavailable_not_the_newest(self) -> None:
        paths = self.replan_chain()
        fork = "docs/impl-guides/fixture-iv-verify-report-20260101-1700.md"
        (self.root / fork).write_text(
            (self.root / paths["verify3"]).read_text(), encoding="utf-8"
        )
        self.commit("a second verification succeeding the same head")
        rendered = subject.render_progress(self.root, self.REPLAN)
        (entry,) = rendered["contradictions"]
        self.assertEqual(
            {paths["verify3"], fork}, set(re.findall(r"docs/[^ ,]+\.md", entry))
        )
        # No round figure is derived from the survivors of an unresolved chain.
        rows = self.rows(rendered)
        for level in ("repair round", "rounds"):
            self.assertEqual(
                ("—", "—", "—"), tuple(rows[level][k] for k in ("done", "of", "%"))
            )
            self.assertEqual(
                self.line(rendered, "**Chain head:**").removeprefix("**Chain head:** "),
                rows[level]["reason"],
            )
        self.assertEqual(
            self.line(rendered, "**Chain head:**").replace(
                "**Chain head:**", "Rounds detail:"
            ),
            self.line(rendered, "Rounds detail:"),
        )
        self.assertEqual(
            "**ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; "
            "round state unavailable",
            rendered["eli5"],
        )
        # The figures `resume` prints beside a contradiction stand here too.
        self.assertEqual(
            (None, 3, 5, None),
            tuple(
                rendered[key]
                for key in (
                    "completed_current_rounds",
                    "spent_rounds",
                    "round_bound",
                    "next_attempt",
                )
            ),
        )

    def test_two_replans_of_one_head_fork_the_chain(self) -> None:
        paths = self.replan_chain()
        for stamp in ("1700", "1710"):
            self.replan_guide(
                f"docs/impl-guides/fixture-iv{stamp}-impl-guide-20260101-{stamp}.md",
                f"`{paths['verify3']}`",
            )
        self.commit("two guides replanning one head")
        (entry,) = subject.render_progress(self.root, self.REPLAN)["contradictions"]
        self.assertEqual(2, len(re.findall(r"fixture-iv17[01]0-impl-guide", entry)))

    def test_a_guide_is_known_by_its_cards_not_its_name(self) -> None:
        # Names from before the stem rule: the replan's last role token reads
        # `verify-report`, its report has none. Their links and cards decide.
        paths = self.replan_chain()
        legacy = paths["verify3"].replace(".md", "-iv-guide-20260101-1700.md")
        self.replan_guide(legacy, f"`{paths['verify3']}`")
        report = legacy.replace(".md", "-report-20260101-1900.md")
        (self.root / report).write_text(
            f"""# Verification — legacy name

**Delivery round:** 4 of 5
**Source:** `{legacy}`, `none`, `none`
**Previous verification-chain head:** `none`

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{legacy}#IMPL-04` | verified | independent |

## Handoff
- Source: `{legacy}`
- Scope: `{legacy}#IMPL-04`
- State: `verified`
- Evidence: `independent`
- Next: `none`
""",
            encoding="utf-8",
        )
        self.commit("a legacy-named replan and its verification")
        self.assertEqual("verify-report", subject._role(legacy))
        for guide in (legacy, self.REPLAN):
            with self.subTest(guide=guide):
                self.assertEqual(
                    f"**Chain head:** `{report}`",
                    self.line(
                        subject.render_progress(self.root, guide), "**Chain head:**"
                    ),
                )

    def test_a_quoted_sample_and_an_unbackticked_handoff_keep_the_links(self) -> None:
        paths = self.replan_chain()
        verify = self.root / paths["verify3"]
        verify.write_text(
            verify.read_text().replace(
                "**Delivery round:** 3 of 5\n",
                "```markdown\n**Source:** `docs/impl-guides/other-impl-guide-20260101-0800.md`\n"
                "## Handoff\n- Source: `docs/impl-guides/other-impl-guide-20260101-0800.md`\n```\n\n"
                "**Delivery round:** 3 of 5\n",
                1,
            )
        )
        second = self.root / paths["verify2"]
        second.write_text(
            second.read_text().replace(
                f"- Source: `{self.REPLAN}`, `{paths['impl2']}`, `none`",
                f"- Source: {self.REPLAN}, {paths['impl2']}, none",
            )
        )
        self.commit(
            "a quoted sample header and an unbackticked Handoff Source", first=True
        )
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )
        self.assertEqual(
            "3 done / 0 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )

    def rename(self, old: str, new: str) -> None:
        """Give a report a name with no role or stamp, keeping every link to it."""
        (self.root / old).rename(self.root / new)
        for path in (self.root / "docs").rglob("*.md"):
            text = path.read_text()
            if old in text:
                path.write_text(text.replace(old, new))

    def pending(self, path: str, source: str, round_number: int) -> None:
        (self.root / path).write_text(
            f"""# Implementation Report — pending round {round_number}

**Delivery round:** {round_number} of 5
**Source:** {source}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{self.REPLAN}#IMPL-03` | implemented | round {round_number} |

## Handoff
- Source: `{self.REPLAN}`
- Scope: `{self.REPLAN}#IMPL-03`
- State: `implemented`
- Evidence: `round {round_number}`
- Next: `none`
""",
            encoding="utf-8",
        )

    def test_links_not_names_order_the_summary_of_undated_reports(self) -> None:
        # LCR-02: content-role reports joined the chain by their links but were
        # still sorted by the stamp in their names, so the linked newest
        # verification headed the chain while the summary read an older one.
        paths = self.replan_chain()
        implementation = "docs/impl-guides/latest-implementation.md"
        verification = "docs/impl-guides/latest-verification.md"
        self.rename(paths["impl3"], implementation)
        self.rename(paths["verify3"], verification)
        self.commit("the last round under historical names", first=True)
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertEqual(
            f"**Chain head:** `{verification}`", self.line(rendered, "**Chain head:**")
        )
        self.assertEqual(
            ("3 of 5", "3", "3", "3 done / 0 running / unavailable planned"),
            (
                rows["repair round"]["position"],
                rows["repair round"]["done"],
                rows["repair round"]["of"],
                rows["rounds"]["position"],
            ),
        )
        self.assertEqual({"verified": 1}, rendered["outcomes"])
        self.assertEqual(
            ("latest-verification", "latest-implementation"),
            (rows["cards"]["position"], rows["taken this round"]["position"]),
        )
        self.assertEqual(
            "Rounds detail: round 1: done — fixture-impl-guide-20260101-0900-impl-"
            f"report-20260101-1000; round 2: done — {Path(paths['impl2']).stem}; "
            "round 3: done — latest-implementation",
            self.line(rendered, "Rounds detail:"),
        )
        self.assertEqual((3, 5, 4), tuple(rendered[key] for key in self.ROUND_KEYS))

    def test_an_undated_pending_attempt_follows_the_head_that_fed_it(self) -> None:
        paths = self.replan_chain()
        pending = "docs/impl-guides/next-implementation.md"
        self.pending(pending, f"`{self.REPLAN}`, `{paths['verify3']}`", 4)
        self.commit("a running attempt under a historical name")
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertEqual(
            ("4 of 5", "3", "4", "3 done / 1 running / unavailable planned"),
            (
                rows["repair round"]["position"],
                rows["repair round"]["done"],
                rows["repair round"]["of"],
                rows["rounds"]["position"],
            ),
        )
        self.assertEqual(
            ("next-implementation", "next-implementation"),
            (rows["cards"]["position"], rows["taken this round"]["position"]),
        )
        self.assertTrue(rendered["eli5"].endswith("a verification is owed"))
        self.assertEqual((4, 5, 5), tuple(rendered[key] for key in self.ROUND_KEYS))

    def test_an_undated_replan_source_keeps_its_guides_attempts(self) -> None:
        # The replan source ends the earlier guide's reports; its missing stamp
        # dropped every dated attempt of that guide from the rounds.
        paths = self.replan_chain()
        self.rename(self.OWN_HEAD, "docs/impl-guides/original-verification.md")
        self.commit("the replan source under a historical name", first=True)
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )
        self.assertEqual(
            "3 done / 0 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )
        self.assertTrue(
            self.line(rendered, "Rounds detail:").startswith(
                "Rounds detail: round 1: done — fixture-impl-guide-20260101-0900-impl-"
                "report-20260101-1000; "
            )
        )

    def test_an_example_above_a_pending_feed_is_no_feed(self) -> None:
        # The feed is read as the post-stop scan reads a Source: an example in an
        # HTML block above it neither hides nor replaces the visible one.
        paths = self.replan_chain()
        pending = "docs/impl-guides/next-implementation.md"
        self.pending(pending, f"`{self.REPLAN}`, `{paths['verify3']}`", 4)
        report = self.root / pending
        report.write_text(
            report.read_text().replace(
                "**Source:**",
                f"\n<details>\n**Source:** `{self.REPLAN}`, `none`\n</details>\n\n"
                "**Source:**",
                1,
            )
        )
        self.commit("a running attempt with an archived example above its Source")
        rows = self.rows(subject.render_progress(self.root, self.REPLAN))
        self.assertEqual(
            ("4 of 5", "next-implementation"),
            (rows["repair round"]["position"], rows["taken this round"]["position"]),
        )

    def test_an_attempt_no_link_places_is_named_and_never_ordered_by_its_name(
        self,
    ) -> None:
        # R8, R10: a legacy attempt names no feedback head and no verification names
        # it, so its file-name stamp places it nowhere.
        self.replan_chain()
        stamped = f"{self.REPLAN.removesuffix('.md')}-impl-report-20260101-1700.md"
        self.pending(stamped, f"`{self.REPLAN}`", 4)
        self.commit("a legacy running attempt with a stamped name")
        code, out, _ = drive(
            "progress", "--root", str(self.root), "--guide", self.REPLAN, "--json"
        )
        rendered = json.loads(out)
        (entry,) = rendered["contradictions"]
        self.assertEqual((0, True), (code, entry.startswith(f"{stamped}: ")))
        self.assertEqual("—", self.rows(rendered)["rounds"]["position"])
        # The verifications still follow their own walk.
        self.assertEqual({"verified": 1}, rendered["outcomes"])

    def test_a_second_report_fed_by_the_same_head_is_the_same_attempt(self) -> None:
        # R13: rounds are the different (guide, feedback) pairs, never the reports.
        self.replan_chain()
        stamped = f"{self.REPLAN.removesuffix('.md')}-impl-report-20260101-1700.md"
        self.pending(stamped, f"`{self.REPLAN}`, `none`", 4)
        self.commit("a later report of the replan's first attempt")
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            ("3 of 5", "3 done / 0 running / unavailable planned"),
            (
                self.rows(rendered)["repair round"]["position"],
                self.rows(rendered)["rounds"]["position"],
            ),
        )

    def test_aliases_and_duplicates_do_not_change_open_set_digest(self) -> None:
        bare = identity("docs/audits/source.md#OP-01")
        physical = bare.replace("docs/", "docs/plumbrule/", 1)
        self.assertEqual(
            subject.open_set_digest([bare]), subject.open_set_digest([bare, physical])
        )

    def test_the_cli_prints_the_display_and_observe_render_writes_the_derived_line(
        self,
    ) -> None:
        self.with_reports()
        code, out, err = drive(
            "progress", "--root", str(self.root), "--guide", self.GUIDE
        )
        self.assertEqual(0, code, err)
        self.assertTrue(out.startswith("# Progress — "), out[:80])
        self.assertIn("| plan |", out)
        ledger = self.root / "ledger.md"
        ledger.write_text(LEDGER, encoding="utf-8")
        result = succeeds(
            self,
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(ledger),
            "--iter",
            "0",
            "--delivery-round",
            "1",
            "--phase",
            "implement",
            "--guide",
            self.GUIDE,
            "--target-subset",
            "docs/audits/review.md#OP-01",
            "--round-cost",
            "1",
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
        )
        self.assertIn("progress_display", result)
        self.assertEqual(
            "**ELI5:** wave 2 of 2, 1 of 2 cards independently verified; 1 attempted; no round is running",
            subject.read_progress_cell(ledger),
        )
        refused = refuses(
            self,
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(ledger),
            "--iter",
            "0",
            "--delivery-round",
            "1",
            "--phase",
            "implement",
            "--guide",
            self.GUIDE,
            "--round-cost",
            "1",
            "--gate",
            "none",
            "--terminator",
            "none",
        )
        self.assertIn("exactly one of --progress or --progress-render", refused)


class ReplanSourceCountTests(unittest.TestCase):
    """A Goal-package replan guide names exactly one `Source`, or resume says so."""

    def setUp(self) -> None:
        helper = RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    def resume(self, guide: str, verification: str) -> tuple[Any, dict[str, Any]]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return subject.resume_machine(
                root=self.root,
                guide=guide,
                verification=verification,
                ledger=self.helper.ledger,
            )

    def with_sources(self, guide: str, *sources: str) -> None:
        """Rewrite the replan guide's header `Source` to list exactly ``sources``."""
        path = self.root / guide
        lines = path.read_text().splitlines()
        cards = lines.index("## Cards")
        header = [line for line in lines[:cards] if not line.startswith("**Source:**")]
        if sources:
            header[2:2] = [f"**Source:** {', '.join(f'`{s}`' for s in sources)}"]
        path.write_text("\n".join([*header, *lines[cards:]]) + "\n")

    def refusal(self, listed: int, head: str) -> str:
        route = f"/impl-guide {head} medium"
        return (
            f"resume: replan guide {{guide}} lists {listed} Sources; a replan guide in a "
            "Goal package names exactly one Source, its predecessor verification or "
            f"closing outcome report; {next_step(route)}"
        )

    def test_two_sources_name_the_requirement_and_the_replan_route(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        g1, v5 = paths["g1"], identity(paths["v5"])
        self.assertEqual("implement", self.resume(g1, paths["v5"])[1]["phase"])
        self.with_sources(g1, identity(paths["g0"]), v5)
        self.helper.commit()
        with self.assertRaises(subject.RoundCloseError) as raised:
            self.resume(g1, paths["v5"])
        expected = self.refusal(2, v5).format(guide=identity(g1))
        self.assertEqual(expected, str(raised.exception))
        self.assertEqual(f"/impl-guide {v5} medium", untail(raised.exception)[1])

    def test_a_count_other_than_one_never_falls_back_to_the_generic_refusal(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        g1 = paths["g1"]
        placeholder = "<verification or closing outcome report>"
        for listed, sources in (
            (0, ()),
            (2, (identity(paths["v4"]), identity(paths["v5"]))),
            (2, (identity(paths["g0"]), identity(paths["i5"]))),
        ):
            with self.subTest(sources=sources):
                self.with_sources(g1, *sources)
                self.helper.commit()
                with self.assertRaises(subject.RoundCloseError) as raised:
                    self.resume(g1, paths["v5"])
                self.assertEqual(
                    self.refusal(listed, placeholder).format(guide=identity(g1)),
                    str(raised.exception),
                )

    def test_the_staged_guide_gate_reads_the_same_refusal(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        g1, v5 = paths["g1"], identity(paths["v5"])
        self.with_sources(g1, identity(paths["g0"]), v5)
        git(self.root, "add", "--", g1)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            staged = subject.prospective_replan_errors(
                self.root, g1, ledger=self.helper.ledger
            )
        self.assertEqual([self.refusal(2, v5).format(guide=identity(g1))], staged)

    def test_a_first_guide_with_two_sources_resumes_as_at_base(self) -> None:
        base = self.helper.resume()[1]
        path = self.root / self.helper.guide
        path.write_text(
            path.read_text().replace(
                "**Start profile:** default\n",
                "**Start profile:** default\n**Source:** `docs/audits/source.md`, `none`\n",
            )
        )
        self.helper.commit()
        again = self.helper.resume()[1]
        for key in ("phase", "spent_rounds", "next_attempt", "dirty", "verified"):
            self.assertEqual(base[key], again[key], key)


class PreVerifyStoppedProgressTests(GitFixture):
    """A round a later pre-verify resumption act names is stopped, by its canonical shape."""

    SOURCE = "docs/audits/review.md"
    GUIDE = "docs/impl-guides/x-impl-guide-20260101-0900.md"
    STEM = GUIDE.removesuffix(".md")
    FIRST = f"{STEM}-impl-report-20260101-1000.md"
    SECOND = f"{STEM}-impl-report-20260101-1100.md"
    THIRD = f"{STEM}-impl-report-20260101-1300.md"
    VERIFY = f"{STEM}-verify-report-20260101-1200.md"
    ACT = "docs/audits/operator-decisions-20260101-1030-x.md"
    CITE = f"**Global-gate resumption:** `{ACT}#RESUME-01`"

    @staticmethod
    def canonical(latest: str, blocked: str | None = "none — pre-verify stop") -> str:
        lines = [
            "# Decisions",
            "",
            "## RESUME-01",
            "",
            "**Kind:** global-gate-resumption-v1",
            f"**Latest implementation:** `{latest}`",
        ]
        if blocked is not None:
            lines.append(f"**Blocked verification:** {blocked}")
        return "\n".join([*lines, "**Failed global checks:** `quality gates`", ""])

    @staticmethod
    def bulleted(latest: str, blocked: str | None = "none — pre-verify stop") -> str:
        lines = [
            "# Decisions",
            "",
            "### RESUME-01 — pre-verify resumption",
            "",
            "- **Schema:** `global-gate-resumption-v1`",
            f"- **Latest implementation:** `{latest}`",
        ]
        if blocked is not None:
            lines.append(f"- **Blocked verification:** {blocked}")
        return "\n".join([*lines, "- **Failed global checks:** `quality gates`", ""])

    def implementation(self, round_number: int, evidence: str, cite: str = "") -> str:
        bar, guide = "|", self.GUIDE
        return "\n".join(
            [
                f"# Impl {round_number}",
                "",
                f"**Delivery round:** {round_number} of 5",
                f"**Source:** `{guide}`, `none`",
                *([cite] if cite else []),
                "",
                "## Card results",
                f"{bar} Card {bar} Outcome {bar} Evidence {bar}",
                f"{bar}---{bar}---{bar}---{bar}",
                f"{bar} `{guide}#IMPL-01` {bar} implemented {bar} {evidence} {bar}",
                "",
                "## Handoff",
                f"- Source: `{guide}`",
                f"- Scope: `{guide}#IMPL-01`",
                "- State: `implemented`",
                f"- Evidence: `{evidence}`",
                f"- Next: `/impl-verify {guide}`",
                "",
            ]
        )

    def verification(self, attempt: str, cite: str = "") -> str:
        bar, guide = "|", self.GUIDE
        return "\n".join(
            [
                "# Verify",
                "",
                f"**Delivery round:** {1 if attempt == self.FIRST else 2} of 5",
                f"**Source:** `{guide}`, `{attempt}`, `none`",
                "**Previous verification-chain head:** `none`",
                *([cite] if cite else []),
                "",
                "## Card verification",
                f"{bar} Card {bar} Status {bar} Notes {bar}",
                f"{bar}---{bar}---{bar}---{bar}",
                f"{bar} `{guide}#IMPL-01` {bar} verified {bar} ok {bar}",
                "",
                "## Handoff",
                f"- Source: `{guide}`, `{attempt}`",
                f"- Scope: `{guide}#IMPL-01`",
                "- State: `verified`",
                "- Evidence: `def`",
                "- Next: `done`",
                "",
            ]
        )

    def seed(
        self,
        *,
        act: str | None = None,
        second_cite: str | None = None,
        first_cite: str = "",
        verified: str | None = SECOND,
        verify_cite: str | None = None,
        third_cite: str | None = None,
    ) -> dict[str, Any]:
        """The source fixture: round 1 stopped before verification, round 2 resumed."""
        bar = "|"
        files = {
            self.SOURCE: "\n".join(
                [
                    "# Operator findings",
                    "",
                    "## Findings",
                    "",
                    f"{bar} ID {bar} Severity {bar} Area {bar} Finding {bar}",
                    f"{bar}---{bar}---{bar}---{bar}---{bar}",
                    f"{bar} OP-01 {bar} low {bar} x {bar} y {bar}",
                    "",
                    "## Handoff",
                    "- Source: `operator`",
                    "- Scope: `OP-01`",
                    "- State: `reviewed`",
                    "- Evidence: `abc`",
                    "- Next: `/impl-guide`",
                    "",
                ]
            ),
            self.GUIDE: "\n".join(
                [
                    "# Guide",
                    "",
                    "### IMPL-01: First",
                    "",
                    "**Wave:** 1",
                    f"**Source:** `{self.SOURCE}#OP-01`",
                    "",
                    "## Handoff",
                    f"- Source: `{self.SOURCE}`",
                    f"- Scope: `{self.SOURCE}#OP-01`",
                    "- State: `planned`",
                    "- Evidence: `abc`",
                    f"- Next: `/start-impl {self.GUIDE}`",
                    "",
                ]
            ),
            self.FIRST: self.implementation(1, "abc", first_cite),
            self.ACT: self.canonical(self.FIRST) if act is None else act,
            self.SECOND: self.implementation(
                2, "def", self.CITE if second_cite is None else second_cite
            ),
        }
        if third_cite is not None:
            files[self.THIRD] = self.implementation(3, "ghi", third_cite)
        if verified is not None:
            files[self.VERIFY] = self.verification(
                verified, self.CITE if verify_cite is None else verify_cite
            )
        for path, text in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text, encoding="utf-8")
        self.commit("seed", first=True)
        return subject.render_progress(self.root, self.GUIDE)

    @staticmethod
    def rows(rendered: dict[str, Any]) -> dict[str, dict[str, Any]]:
        return {row["level"]: row for row in rendered["rows"]}

    @staticmethod
    def detail(rendered: dict[str, Any]) -> str:
        (found,) = [
            line
            for line in rendered["display"].splitlines()
            if line.startswith("Rounds detail: ")
        ]
        return found

    def rounds(self, *states: str, reports: tuple[str, ...] = ()) -> str:
        names = reports or (self.FIRST, self.SECOND, self.THIRD)
        return "Rounds detail: " + "; ".join(
            f"round {number}: {state} — {Path(name).stem}"
            for number, (state, name) in enumerate(zip(states, names, strict=False), 1)
        )

    def assert_one_attempt(self, rendered: dict[str, Any]) -> None:
        """No act counts, so both reports fed by `none` are one attempt (R13)."""
        self.assertEqual(
            "1 done / 0 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )
        self.assertEqual(
            self.rounds("done", reports=(self.SECOND,)), self.detail(rendered)
        )

    def test_the_completed_resumed_cycle_runs_no_round(self) -> None:
        rendered = self.seed()
        rows = self.rows(rendered)
        self.assertEqual(
            "1 done / 0 running / unavailable planned", rows["rounds"]["position"]
        )
        self.assertEqual(
            "**ELI5:** wave 1 of 1, 1 of 1 cards independently verified; "
            "1 attempted; no round is running",
            rendered["eli5"],
        )
        self.assertEqual(self.rounds("stopped", "done"), self.detail(rendered))
        self.assertEqual(
            ("2 of 5", "1", "1"),
            (
                rows["repair round"]["position"],
                rows["repair round"]["done"],
                rows["repair round"]["of"],
            ),
        )
        self.assertEqual(
            (2, 3, 5, 1),
            (
                rendered["spent_rounds"],
                rendered["next_attempt"],
                rendered["round_bound"],
                rendered["completed_current_rounds"],
            ),
        )

    def test_the_bulleted_act_renders_as_without_the_act(self) -> None:
        rendered = self.seed(act=self.canonical(self.FIRST))
        self.assertEqual(self.rounds("stopped", "done"), self.detail(rendered))
        self.assert_one_attempt(self.seed(act=self.bulleted(self.FIRST)))

    def test_without_the_resumption_line_both_reports_are_one_attempt(self) -> None:
        rendered = self.seed(second_cite="", verify_cite="")
        self.assert_one_attempt(rendered)
        self.assertEqual((1, 2), (rendered["spent_rounds"], rendered["next_attempt"]))

    def test_before_round_two_is_verified_a_verification_is_owed(self) -> None:
        rendered = self.seed(verified=None)
        self.assertEqual(
            "0 done / 1 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )
        self.assertTrue(rendered["eli5"].endswith("; a verification is owed"))
        self.assertEqual(self.rounds("stopped", "running"), self.detail(rendered))
        self.assertEqual((2, 3), (rendered["spent_rounds"], rendered["next_attempt"]))

    def test_an_ordinary_unverified_newest_report_still_runs(self) -> None:
        rendered = self.seed(second_cite="", verified=None)
        self.assertEqual(
            "0 done / 1 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )
        self.assertTrue(rendered["eli5"].endswith("; a verification is owed"))
        self.assertEqual(
            self.rounds("running", reports=(self.SECOND,)), self.detail(rendered)
        )

    def test_supported_act_shapes_stop_the_named_round(self) -> None:
        first = self.FIRST
        cases = {
            "canonical, plain none": self.canonical(first),
            "canonical, backticked none": self.canonical(
                first, "`none — pre-verify stop`"
            ),
            "canonical, no blocked field": self.canonical(first, None),
        }
        for name, act in cases.items():
            with self.subTest(shape=name):
                rendered = self.seed(act=act)
                self.assertEqual(self.rounds("stopped", "done"), self.detail(rendered))

    def test_unsupported_act_shapes_stop_no_round(self) -> None:
        first, verify = self.FIRST, self.VERIFY
        good = self.canonical(first)
        bullet = self.bulleted(first)
        heading = "## RESUME-01\n"
        latest = f"**Latest implementation:** `{first}`"
        cases = {
            "bulleted, plain none": bullet,
            "bulleted, backticked none": self.bulleted(
                first, "`none — pre-verify stop`"
            ),
            "bulleted, no blocked field": self.bulleted(first, None),
            "canonical field in a bulleted section": bullet.replace(
                f"- {latest}", latest
            ),
            "level-one heading": good.replace(heading, "# RESUME-01\n"),
            "level-four heading": good.replace(heading, "#### RESUME-01\n"),
            "level-two titled heading": good.replace(heading, "## RESUME-01 — x\n"),
            "untitled level-three heading": good.replace(heading, "### RESUME-01\n"),
            "bulleted field in a canonical section": good.replace(
                latest, f"- {latest}"
            ),
            "unbackticked path": good.replace(f"`{first}`", first),
            "duplicated field": good.replace(latest, f"{latest}\n{latest}"),
            "duplicated field under a subheading": good.replace(
                "**Failed", f"### Notes\n{latest}\n**Failed"
            ),
            "missing section": good.replace("RESUME-01", "RESUME-02"),
            "second section": good + f"\n{heading}\n{latest}\n",
            "blocked verification names a report": self.canonical(first, f"`{verify}`"),
            "hidden by a comment": good.replace(latest, f"<!-- {latest} -->"),
            "hidden by strikethrough": good.replace(latest, f"~~{latest}~~"),
            "multi-line comment around the field": good.replace(
                latest, f"<!--\n{latest}\n-->"
            ),
            "strikethrough across the canonical field": good.replace(
                latest, f"~~struck\n{latest}\nstruck~~"
            ),
            "quoted path that trims to the report": good.replace(
                f"`{first}`", f"'{first}'"
            ),
        }
        for name, act in cases.items():
            with self.subTest(shape=name):
                self.assert_one_attempt(self.seed(act=act))

    def test_only_a_later_implementation_report_citation_stops_a_round(self) -> None:
        for name, kwargs in {
            "cited only by the verification": {"second_cite": ""},
            "cited by the stopped report itself": {
                "second_cite": "",
                "verify_cite": "",
                "first_cite": self.CITE,
            },
        }.items():
            with self.subTest(citation=name):
                self.assert_one_attempt(self.seed(**kwargs))

    def test_a_malformed_resumption_line_stops_no_round(self) -> None:
        for line in (
            "**Global-gate resumption:** not a reference",
            f"**Global-gate resumption:** `{self.ACT}#RESUME-01`, `{self.ACT}`",
            "**Global-gate resumption:** `docs/audits/absent.md#RESUME-01`",
            "**Global-gate resumption:** `../outside.md#RESUME-01`",
        ):
            with self.subTest(line=line):
                self.assert_one_attempt(self.seed(second_cite=line, verify_cite=""))

    def test_a_verified_stopped_report_is_done(self) -> None:
        rendered = self.seed(verified=self.FIRST, verify_cite="")
        self.assertEqual(
            "1 done / 1 running / unavailable planned",
            self.rows(rendered)["rounds"]["position"],
        )
        self.assertEqual(self.rounds("done", "running"), self.detail(rendered))

    def test_each_named_report_is_stopped_once(self) -> None:
        second_act = "docs/audits/operator-decisions-20260101-1230-y.md"
        (self.root / "docs/audits").mkdir(parents=True, exist_ok=True)
        (self.root / second_act).write_text(
            self.canonical(self.SECOND), encoding="utf-8"
        )
        two = self.seed(
            verified=None,
            third_cite=f"**Global-gate resumption:** `{second_act}#RESUME-01`",
        )
        self.assertEqual(self.rounds("stopped", "stopped", "running"), self.detail(two))
        self.assertEqual("1", self.rows(two)["repair round"]["of"])
        # Two reports that resume by one act are one attempt.
        once = self.seed(verified=None, third_cite=self.CITE)
        self.assertEqual(
            self.rounds("stopped", "running", reports=(self.FIRST, self.THIRD)),
            self.detail(once),
        )
        self.assertEqual("1", self.rows(once)["repair round"]["of"])


class MechanicalReportDraftTests(GitFixture):
    """Observed formatting failures stay local to editable report bytes."""

    REPORT_PATH = "docs/impl-guides/fixture-verify-report.md"
    GUIDE = "docs/impl-guides/guide.md"
    SOURCE = "docs/audits/current-eff.md"

    def facts(self) -> dict[str, Any]:
        return {
            "schema": "mechanical-report-v1",
            "role": "verification",
            "title": "Implementation Verification Report",
            "sources": [self.GUIDE, "docs/impl-guides/guide-impl-report.md", "none"],
            "source_reports": [self.SOURCE],
            "sections": {
                "Verification moment": {"fields": {"Commit": "`" + "a" * 40 + "`"}},
                "Global checks": {
                    "columns": ["Check", "Outcome", "Evidence"],
                    "rows": [
                        [
                            "full regression",
                            "PASS",
                            "`python3 -m unittest` exit 0; tests 4/4",
                        ],
                        ["quality gates", "PASS", "`./check.sh` exit 0; stages 3/3"],
                        [
                            "holistic audit",
                            "PASS",
                            "See `## Holistic audit`; completed independent walk",
                        ],
                    ],
                },
                "Holistic audit": "Independent walk found the recorded product gap.",
                "Card verification": {
                    "columns": ["Card", "Outcome", "Evidence"],
                    "rows": [
                        [f"`{self.GUIDE}#IMPL-1`", "partial", "independent reading"]
                    ],
                },
            },
            "handoff": {
                "State": "partial",
                "Evidence": "independent measurement",
                "Next": "repair",
            },
        }

    def current_facts(self) -> dict[str, Any]:
        """Facts whose full-gate PASS rows name a run at the report's own commit.

        Draft preflight with a root refuses a PASS no current run backs, so a
        publishing fixture needs a real verified commit rather than a placeholder.
        """
        (self.root / "src" / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
        head = self.commit("fixture base")
        facts = self.facts()
        facts["sections"]["Verification moment"]["fields"]["Commit"] = f"`{head}`"
        for row in facts["sections"]["Global checks"]["rows"][:2]:
            row[2] += f"; `{head}`"
        return facts

    def render(self, facts: dict[str, Any] | None = None) -> str:
        return report_preflight.render_draft(
            facts or self.facts(), artifact_path=self.REPORT_PATH
        )

    def test_global_check_outcomes_validate_before_publication_and_share_resume_reader(
        self,
    ) -> None:
        rendered = self.render()
        checks = subject._verification_global_checks(
            subject._phase_contract(), rendered
        )
        self.assertEqual((), checks.missing)
        facts = self.facts()
        facts["sections"]["Global checks"]["rows"][0][2] = (
            "`python3 -m unittest` exit 1; tests 3/4"
        )
        with self.assertRaisesRegex(
            report_preflight.DraftError, "non-passing result evidence"
        ):
            self.render(facts)
        facts["sections"]["Global checks"]["rows"][0][1] = "FAIL"
        failed = self.render(facts)
        self.assertEqual(
            ("full regression",),
            subject._verification_global_checks(
                subject._phase_contract(), failed
            ).missing,
        )
        del facts["sections"]["Global checks"]
        with self.assertRaisesRegex(
            report_preflight.DraftError, "new verification requires"
        ):
            self.render(facts)

    def test_source_tuple_and_authoritative_roots_are_bound_before_publication(
        self,
    ) -> None:
        facts = self.facts()
        facts["sections"]["Verification moment"]["fields"]["Source reports"] = (
            f"`{self.SOURCE}`, `docs/audits/historical-iv.md`"
        )
        with self.assertRaisesRegex(
            report_preflight.DraftError, "authoritative source-report tuple"
        ):
            self.render(facts)
        rendered = self.render()
        self.assertIn(f"- **Source reports:** `{self.SOURCE}`", rendered)
        self.assertIn(f"- Scope: `{identity(self.GUIDE)}#IMPL-1`", rendered)
        malformed = rendered.replace(
            "- Source: `" + self.GUIDE, "- Source: `docs/impl-guides/wrong.md"
        )
        self.assertIn(
            "Handoff Source differs",
            "; ".join(
                report_preflight.draft_errors(
                    malformed, artifact_path=self.REPORT_PATH, role="verification"
                )
            ),
        )

    def test_new_source_iv_and_eff_effect_rows_are_checked_while_editable(self) -> None:
        for finding in ("OP-01", "IV-01", "EFF-01"):
            with self.subTest(finding=finding):
                valid = REPORT.format(name="review.md").replace("OP-01", finding)
                kwargs = {"artifact_path": "docs/audits/review.md", "role": "source"}
                self.assertEqual([], report_preflight.draft_errors(valid, **kwargs))
                native_source = valid.replace(
                    "## Findings",
                    "**Source:** operator request and local evidence\n\n## Findings",
                )
                self.assertEqual(
                    [], report_preflight.draft_errors(native_source, **kwargs)
                )
                effects = valid[
                    valid.index("## Expected effects") : valid.index("## Handoff")
                ]
                cases = (
                    valid.replace(effects, ""),
                    valid.replace(effects, effects + effects),
                    valid.replace("| absent |", "| one | extra |"),
                    valid.replace("| absent |", "| |"),
                )
                for broken in cases:
                    self.assertTrue(report_preflight.draft_errors(broken, **kwargs))

    def test_rendering_preserves_readings_and_refuses_silent_bar_rewriting(
        self,
    ) -> None:
        facts = self.facts()
        command = '`python3 -c "print(2)"`'
        facts["sections"]["Readings"] = {"columns": ["Read how"], "rows": [[command]]}
        self.assertIn(command, self.render(facts))
        for reading in (r"`printf 'a\nb\n' | wc -l`", r"`a\|b`"):
            facts["sections"]["Readings"]["rows"] = [[reading]]
            with self.assertRaisesRegex(report_preflight.DraftError, "literal bar"):
                self.render(facts)

    def test_admission_section_prose_is_the_shared_early_failure(self) -> None:
        canonical = "## Protected independent admission\n\n```json\n{}\n```\n"
        self.assertEqual(("{}\n", []), report_preflight.admission_payload(canonical))
        for prose in ("explanation\n" + canonical, canonical + "explanation\n"):
            # Only the after-heading section prose is invalid; a report preamble
            # before the heading belongs to another section.
            malformed = prose.replace("\n\n```json", "\n\nexplanation\n```json")
            payload, errors = report_preflight.admission_payload(malformed)
            self.assertEqual("{}\n", payload)
            self.assertTrue(any("outside" in error for error in errors))
        malformed_json = canonical.replace("{}", '{"a":1,"a":2}')
        defects = report_preflight.draft_errors(
            self.render() + malformed_json,
            artifact_path=self.REPORT_PATH,
            role="verification",
        )
        self.assertTrue(any("repeats key" in error for error in defects))

    def test_cost_binds_the_complete_report_and_detects_a_later_format_edit(
        self,
    ) -> None:
        facts = self.facts()
        facts["cost"] = {
            "artifact_commit": "a" * 40,
            "events": [{"id": "measurement", "kind": "close"}],
            "local": {
                name: {"value": 1, "provenance": "runtime measurement"}
                for name in ("context_bytes", "prompt_bytes", "wall_clock_seconds")
            },
        }
        rendered = self.render(facts)
        self.assertEqual(
            [],
            report_preflight.draft_errors(
                rendered, artifact_path=self.REPORT_PATH, role="verification"
            ),
        )
        errors = report_preflight.draft_errors(
            rendered.replace("independent measurement", "corrected evidence"),
            artifact_path=self.REPORT_PATH,
            role="verification",
        )
        self.assertTrue(any("digest differs" in error for error in errors))
        facts["handoff"]["Evidence"] = "corrected evidence"
        self.assertNotEqual(rendered, self.render(facts))

    def test_decision_scope_cannot_claim_unrelated_findings(self) -> None:
        reference = identity("docs/audits/source.md#OP-01")
        facts = {
            "schema": "mechanical-report-v1",
            "role": "decision",
            "title": "Decision",
            "sources": ["docs/audits/source.md"],
            "sections": {
                "Finding decisions": {
                    "columns": [
                        "Finding",
                        "Decision",
                        "Confirmed by",
                        "Reason",
                        "Revisit when",
                    ],
                    "rows": [
                        [
                            f"`{reference}`",
                            "rejected",
                            "operator",
                            "measured tradeoff",
                            "input changes",
                        ]
                    ],
                }
            },
            "handoff": {
                "State": "reviewed",
                "Evidence": "operator instruction",
                "Next": "none",
            },
        }
        path = "docs/audits/decision.md"
        rendered = report_preflight.render_draft(facts, artifact_path=path)
        self.assertIn(f"- Scope: `{reference}`", rendered)
        broken = rendered.replace(
            f"- Scope: `{reference}`",
            f"- Scope: `{reference}`, `docs/audits/other.md#OP-02`",
        )
        self.assertIn(
            "decision Handoff Scope",
            "; ".join(
                report_preflight.draft_errors(
                    broken, artifact_path=path, role="decision"
                )
            ),
        )

    EARLIER_VERIFICATION = "docs/impl-guides/guide-verify-report-20260101-1100.md"

    def mixed_regression_facts(self) -> dict[str, Any]:
        """An earlier committed report verified IMPL-1; this draft re-measures it.

        IMPL-1 is `partial` with its IV row beside a still-`partial` IMPL-2, so
        the cumulative routing set is `{IMPL-2}` and contract admission is
        `{IMPL-1, IMPL-2}` — Asystent 1146's shape, reduced.
        """
        earlier = self.root / self.EARLIER_VERIFICATION
        earlier.parent.mkdir(parents=True, exist_ok=True)
        earlier.write_text(
            "# Verification\n\n## Card verification\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.GUIDE}#IMPL-1` | verified | earlier independent reading |\n"
            f"| `{self.GUIDE}#IMPL-2` | partial | earlier gap |\n\n"
            f"## Handoff\n- Source: `{self.GUIDE}`\n"
            f"- Scope: `{self.GUIDE}#IMPL-1`, `{self.GUIDE}#IMPL-2`\n"
            "- State: partial\n- Evidence: fixture\n- Next: `none`\n",
            encoding="utf-8",
        )
        facts = self.current_facts()
        sections = facts["sections"]
        sections["Card verification"]["rows"] = [
            [f"`{self.GUIDE}#IMPL-1`", "partial", "re-measured regression"],
            [f"`{self.GUIDE}#IMPL-2`", "partial", "independent reading"],
        ]
        sections["Findings"] = {
            "columns": ["ID", "Type", "Severity", "Source", "Location", "Problem"],
            "rows": [
                ["IV-01", "Regression", "medium", "IMPL-1", "`src/module.py`", "lost"]
            ],
        }
        sections["Expected effects"] = {
            "columns": ["Finding", "Observable", "Read how", "Value at emission"],
            "rows": [
                [
                    f"`{self.REPORT_PATH}#IV-01`",
                    "module value",
                    '`python3 -c "print(1)"`',
                    "off target",
                ]
            ],
        }
        return facts

    def repair_command(self, ids: str) -> str:
        return f"`/start-impl {self.GUIDE} {ids} {self.REPORT_PATH}`"

    def test_a_repair_recommendation_is_refused_unless_it_equals_admission(
        self,
    ) -> None:
        facts = self.mixed_regression_facts()
        facts["handoff"]["Next"] = self.repair_command("IMPL-2")
        refusal = (
            f"{self.REPORT_PATH}: `/start-impl` repair in Handoff Next names "
            "{IMPL-2}, but the admitted same-guide repair is exactly this report's "
            "partial/failed/blocked rows {IMPL-1, IMPL-2} (phase contract "
            "required_implementation_cards); missing IMPL-1"
        )
        with self.assertRaises(report_preflight.DraftError) as refused:
            report_preflight.render_draft(
                facts, artifact_path=self.REPORT_PATH, root=self.root
            )
        self.assertEqual(
            refusal + tail(report_preflight.DRAFT_COMMAND), str(refused.exception)
        )

        facts["handoff"]["Next"] = self.repair_command("IMPL-1,IMPL-2")
        rendered = report_preflight.render_draft(
            facts, artifact_path=self.REPORT_PATH, root=self.root
        )
        self.assertEqual(
            [],
            report_preflight.draft_errors(
                rendered,
                artifact_path=self.REPORT_PATH,
                role="verification",
                root=self.root,
            ),
        )
        # Without a root the committed verification cannot be read at all.
        self.assertEqual(
            ["`/start-impl` repair invocation validation requires the repository root"],
            report_preflight.draft_errors(
                rendered, artifact_path=self.REPORT_PATH, role="verification"
            ),
        )
        # The public preflight command reads the same rule from a draft file.
        draft = self.directory / "draft.md"
        draft.write_text(
            rendered.replace(
                self.repair_command("IMPL-1,IMPL-2"), self.repair_command("IMPL-2")
            ),
            encoding="utf-8",
        )
        code, out, _ = drive(
            "preflight",
            "--root",
            str(self.root),
            "--draft",
            str(draft),
            "--artifact-path",
            self.REPORT_PATH,
            "--role",
            "verification",
        )
        self.assertEqual(
            (1, [refusal, ADMISSION_REFUSAL]), (code, json.loads(out)["errors"])
        )

    def test_only_a_verification_head_holds_is_committed_evidence(self) -> None:
        # IMPL-1 is this draft's only repairable row. Were the earlier report's
        # `verified` IMPL-1 committed, no card would be dirty and only the IV
        # replan could follow; a report HEAD does not hold is not that evidence,
        # exactly as the guard leaves it in `changed`.
        facts = self.mixed_regression_facts()
        facts["sections"]["Card verification"]["rows"][1][1] = "verified"
        facts["handoff"]["Next"] = "`pending`"
        rendered = report_preflight.render_draft(
            facts, artifact_path=self.REPORT_PATH
        ).replace("- Next: `pending`", f"- Next: {self.repair_command('IMPL-1')}")
        git(self.root, "rm", "--cached", "--quiet", "--", self.EARLIER_VERIFICATION)
        git(self.root, "commit", "--quiet", "-m", "earlier report leaves HEAD")
        self.assertTrue((self.root / self.EARLIER_VERIFICATION).is_file())

        def errors() -> list[str]:
            return report_preflight.draft_errors(
                rendered,
                artifact_path=self.REPORT_PATH,
                role="verification",
                root=self.root,
            )

        self.assertEqual([], errors())
        git(self.root, "add", "--", self.EARLIER_VERIFICATION)
        git(self.root, "commit", "--quiet", "-m", "earlier report is history")
        self.assertEqual(
            [
                f"{self.REPORT_PATH}: `/start-impl` repair in Handoff Next names "
                "{IMPL-1}, but `/start-impl` is not admissible: every "
                "partial/failed/blocked row of this report {IMPL-1} is a card a "
                "committed report verified, so no card is dirty and the open "
                f"target IVs require `/impl-guide {self.REPORT_PATH} <floor>` first"
            ],
            errors(),
        )

    def test_a_committed_report_s_recommendation_is_history_not_a_refusal(
        self,
    ) -> None:
        facts = self.mixed_regression_facts()
        facts["handoff"]["Next"] = "`pending`"
        rendered = report_preflight.render_draft(
            facts, artifact_path=self.REPORT_PATH
        ).replace("- Next: `pending`", f"- Next: {self.repair_command('IMPL-2')}")
        (self.root / self.REPORT_PATH).write_text(rendered, encoding="utf-8")

        def errors() -> list[str]:
            return report_preflight.draft_errors(
                rendered,
                artifact_path=self.REPORT_PATH,
                role="verification",
                root=self.root,
            )

        # Written but uncommitted, the report is still editable and refused.
        self.assertEqual(
            [
                f"{self.REPORT_PATH}: `/start-impl` repair in Handoff Next names "
                "{IMPL-2}, but the admitted same-guide repair is exactly this "
                "report's partial/failed/blocked rows {IMPL-1, IMPL-2} (phase "
                "contract required_implementation_cards); missing IMPL-1"
            ],
            errors(),
        )
        self.commit("the wrong recommendation, committed")
        self.assertEqual([], errors())

    def test_dry_correction_runs_zero_publish_or_semantic_launch_steps(self) -> None:
        facts_file = self.directory / "facts.json"
        facts = self.current_facts()
        facts["sections"]["Verification moment"]["fields"]["Impl guide"] = "wrong"
        facts_file.write_text(json.dumps(facts), encoding="utf-8")
        arguments = [
            "draft",
            "--root",
            str(self.root),
            "--facts",
            str(facts_file),
            "--artifact-path",
            self.REPORT_PATH,
        ]
        with patch.object(subject, "run_step") as launched:
            self.assertEqual(1, drive(*arguments)[0])
            del facts["sections"]["Verification moment"]["fields"]["Impl guide"]
            facts_file.write_text(json.dumps(facts), encoding="utf-8")
            code, rendered, warning = drive(*arguments)
            self.assertEqual(0, code, warning)
            self.assertIn("| partial | independent reading |", rendered)
            self.assertIn("does not prove expected-effect admissibility", warning)
            launched.assert_not_called()
        self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_new_facts_publish_through_the_existing_report_dispatcher(self) -> None:
        facts_file = self.directory / "facts.json"
        facts_file.write_text(json.dumps(self.current_facts()), encoding="utf-8")
        message = self.directory / "message.txt"
        message.write_text("report\n", encoding="utf-8")
        output = self.root / self.REPORT_PATH
        output.parent.mkdir(parents=True)
        with _patched_gate(result_lines=["a" * 40]):
            result = subject.report(
                root=self.root,
                guide=None,
                facts_file=facts_file,
                output=output,
                message_file=message,
                capture_base="a" * 40,
                capture_output=self.directory / "capture.json",
                skill=ROOT / "start-impl/SKILL.md",
            )
        self.assertEqual("a" * 40, result["committed_head"])
        self.assertIn(
            self.REPORT_PATH, git(self.root, "diff", "--cached", "--name-only")
        )


class LedgerInitTests(GitFixture):
    """A new cycle's live ledger has one public creator, `round_close.py ledger-init`.

    Writer admission, replay, resume and the terminal owner all read the live
    ledger, and nothing created it: a plain `run` kept rows "in memory", every
    writer launch was then refused, and the session wrote briefs by hand around
    the refusal. Every case here starts from a committed package with no
    `docs/cycle-state/` at all, and drives the published CLIs.
    """

    SOURCE = "docs/audits/operator-findings-20260928-1700-fresh.md"
    GUIDE = "docs/impl-guides/operator-findings-20260928-1700-fresh-impl-guide-20260928-1710.md"
    PLAN = "docs/impl-guides/review-cycle-direct-change-20260928-1710.md"
    SOURCE_REF = identity("docs/audits/operator-findings-20260928-1700-fresh.md")
    GUIDE_REF = identity(
        "docs/impl-guides/operator-findings-20260928-1700-fresh-impl-guide-20260928-1710.md"
    )
    PLAN_REF = identity("docs/impl-guides/review-cycle-direct-change-20260928-1710.md")
    STAMP = "20260928-1710"
    LEDGER = "docs/cycle-state/review-cycle-direct-change-20260928-1710-ledger-20260928-1710.md"
    STAGES = "docs/cycle-state/review-cycle-direct-change-20260928-1710-stages-20260928-1710.md"
    SNAPSHOT = (
        "docs/cycle-state/evidence/round-0/review-cycle-direct-change-20260928-1710-"
        "ledger-20260928-1710-open-refs-0.json"
    )
    DISPATCH = "attempt1-wave1"

    def setUp(self) -> None:
        super().setUp()
        self.write_package(self.GUIDE, self.PLAN)
        self.commit("package: plan, guide, Goal and source, no ledger")
        self.facts = self.directory / "facts.json"
        self.save_facts(self.package_facts(self.GUIDE, self.PLAN))

    def write_package(
        self, guide: str, plan: str, goal_extra: str = "", bound: int = 2
    ) -> None:
        goal = guide[:-3] + "-goal.md"
        source_ref = identity(self.SOURCE)
        guide_ref = identity(guide)
        plan_ref = identity(plan)
        goal_ref = identity(goal)
        package_identity = (
            f"**Goal doc:** `{goal_ref}`\n**First guide:** `{guide_ref}`\n"
            f"**Parent cycle:** `{plan_ref}`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        documents = {
            self.SOURCE: "# Operator findings\n\n## Findings\n\n"
            "| ID | Severity | Description |\n|---|---|---|\n"
            "| OP-01 | medium | preserved requirement |\n\n## Handoff\n"
            "- Source: `operator request`\n- Scope: `OP-01`\n- State: `reviewed`\n"
            f"- Evidence: `fixture`\n- Next: `/impl-guide {source_ref}`\n",
            goal: f"# Goal\n\n{package_identity}**Source reports:** `{source_ref}`\n"
            f"**Round bound:** {bound}\n{goal_extra}\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n"
            "| BC-1 | preserved | read product |\n",
            guide: f"# Implementation guide\n\n{package_identity}\n## Cards\n\n"
            f"### IMPL-1: Product path\n\n**Source:** `{source_ref}#OP-01`\n\n"
            "#### Scope\n- Files: `src/path.py`\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n\n"
            "- **Agent 1 — Workstream A: Product** — IMPL-1 — files: "
            "`src/path.py` — complexity: M — reasoning: high\n\n"
            "### Guide execution wave 2 (sequential) — Integration\n\n## Handoff\n"
            f"- Source: `{source_ref}`\n- Scope: `{source_ref}#OP-01`\n"
            f"- State: `planned`\n- Evidence: `fixture`\n- Next: `/start-impl {guide_ref}`\n",
            plan: f"# Cycle plan — direct-change\n\n{package_identity}**Round bound:** {bound}\n"
            "**Execution mode:** run\n",
            "src/path.py": "x = 1\n",
        }
        for path, text in documents.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")

    def package_facts(self, guide: str, plan: str, bound: int = 2) -> dict[str, Any]:
        goal = guide[:-3] + "-goal.md"
        source_ref = identity(self.SOURCE)
        guide_ref = identity(guide)
        plan_ref = identity(plan)
        goal_ref = identity(goal)
        return {
            "pointers": {
                "root_sources": [source_ref],
                "work_source": source_ref,
                "closure_guide": guide_ref,
                "current_guide": guide,
                "severity_floor": "medium",
                "round_bound": bound,
                "target_open_refs": [f"{source_ref}#OP-01"],
                "global_open_set": [f"{source_ref}#OP-01"],
            },
            "terminal_context": {
                "goal_doc": goal_ref,
                "goal_sha256": hashlib.sha256(
                    (self.root / goal).read_bytes()
                ).hexdigest(),
                "first_guide": guide_ref,
                "parent_cycle": plan_ref,
                "entry_guide": guide,
                "severity_floor": "medium",
                "start_profile": "default",
                "business_criterion_ids": ["BC-1"],
            },
            "target_cards": [f"{guide_ref}#IMPL-1"],
            "target_findings": [f"{source_ref}#OP-01"],
            "attempted_cards": [f"{guide_ref}#IMPL-1"],
        }

    def save_facts(self, facts: dict[str, Any]) -> None:
        self.facts.write_text(json.dumps(facts), encoding="utf-8")

    def test_an_earlier_cycles_round_zero_snapshot_is_left_alone(self) -> None:
        # Snapshots are named for their ledger: the file an earlier cycle retained
        # under the shared round directory is neither reused nor rewritten.
        earlier = self.root / "docs/cycle-state/evidence/round-0/open-refs-0.json"
        earlier.parent.mkdir(parents=True)
        earlier.write_text(
            '{"refs":["docs/audits/earlier.md#OP-01"]}\n', encoding="utf-8"
        )
        self.commit("an earlier cycle retained its O(0)")
        before = earlier.read_bytes()
        code, out, err = self.init()
        self.assertEqual(0, code, err)
        self.assertEqual(
            ([self.LEDGER, self.STAGES, self.SNAPSHOT], before),
            (json.loads(out)["staged"], earlier.read_bytes()),
        )

    def test_ledger_init_opens_the_first_round_without_starting_the_machine(
        self,
    ) -> None:
        contract = subject._phase_contract()
        facts = subject._package_facts(self.facts)
        pointers, context = subject._package_bootstrap(contract, facts)
        machine = contract.DeliveryPhaseMachine(
            pointers=pointers,
            terminal_context=context,
            target_cards=frozenset(facts["target_cards"]),
            target_findings=frozenset(facts["target_findings"]),
        )
        self.assertIsNone(
            machine.begin_implementation_attempt(
                guide=pointers.current_guide,
                attempted_cards=frozenset(facts["attempted_cards"]),
            )
        )
        attempt = machine.pointers.pending_implementation_attempt
        assert attempt is not None
        with patch.object(contract, "DeliveryPhaseMachine", side_effect=AssertionError):
            code, out, err = self.init()
        self.assertEqual((0, ""), (code, err))
        result = json.loads(out)
        self.assertEqual(0, result["observation"]["delivery_round"])
        self.assertIsNone(attempt.verification_feedback)
        self.assertEqual(
            {
                "guide": attempt.guide,
                "delivery_round": attempt.delivery_round,
                "round_bound": attempt.round_bound,
                "attempted_cards": sorted(attempt.attempted_cards),
            },
            result["admission"],
        )

    def init(self, *extra: str, stamp: str = STAMP) -> tuple[int, str, str]:
        with patch.object(subject, "_minute_stamp", return_value=stamp):
            return drive(
                "ledger-init",
                "--root",
                str(self.root),
                "--facts",
                str(self.facts),
                *extra,
            )

    def prepare(
        self,
        run_id: str,
        dispatch: str | None = DISPATCH,
        *,
        guide: str = GUIDE,
        ledger: str = LEDGER,
    ) -> tuple[int, str, str]:
        """The public wave preparation: renders briefs, then declares and reserves."""

        from tools import wave_driver
        from tests.claude_model_fixture import write_cache

        argv = [
            "prepare",
            guide,
            "1",
            git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.directory / "records"),
            "--run-id",
            run_id,
            "--json",
            "--claude-catalogue",
            str(write_cache(self.directory / "claude-catalogue.json")),
        ]
        if dispatch is not None:
            request = self.directory / f"{run_id}-budget.json"
            request.write_text(
                json.dumps(
                    {
                        "record": ledger,
                        "feedback": "initial",
                        "kind": "planned",
                        "cycle": 0,
                        "dispatch": dispatch,
                    }
                ),
                encoding="utf-8",
            )
            argv += ["--execution-budget", str(request)]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = wave_driver.main(argv)
        return code, out.getvalue(), err.getvalue()

    def cycle_state(self) -> list[str]:
        directory = self.root / "docs" / "cycle-state"
        return sorted(
            path.relative_to(self.root).as_posix()
            for path in directory.rglob("*")
            if path.is_file()
        )

    def second_ledger_refusal(self, trees: str) -> str:
        return (
            f"round close blocked: ledger-init: Cycle plan {self.PLAN_REF} already has an "
            f"execution ledger: {identity(self.LEDGER)} ({trees}); retain its original record "
            f"identity, never initialize a second one{tail(subject.NEXT_RESUME)}\n"
        )

    def test_a_fresh_package_reaches_its_first_admitted_writer(self) -> None:
        self.assertFalse((self.root / "docs" / "cycle-state").exists())
        self.assertEqual(
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: launch needs exact execution_budget "
                "{record, feedback, kind, cycle, dispatch}; see "
                "references/execution-cost-controls.md ### Internal redispatch bound "
                "for the request (the ledger round_close.py ledger-init created; "
                "feedback initial on a wave's first attempt)"
                + tail(redispatch_routes.prepare_command())
                + "\n",
            ),
            self.prepare("no-budget", dispatch=None),
        )
        self.assertEqual(
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: use an existing committed ledger or "
                "mutable execution record"
                + tail(redispatch_routes.LEDGER_INIT_COMMAND)
                + "\n",
            ),
            self.prepare("no-ledger"),
        )

        code, out, err = self.init()
        self.assertEqual(0, code, err)
        opened = json.loads(out)
        self.assertEqual("round-close-ledger-init-v1", opened["schema"])
        self.assertEqual(self.PLAN_REF, opened["cycle_plan"])
        self.assertEqual([self.LEDGER, self.STAGES, self.SNAPSHOT], opened["staged"])
        self.assertEqual(
            {"iteration": 0, "delivery_round": 0, "cardinality": 1},
            {
                key: opened["observation"][key]
                for key in ("iteration", "delivery_round", "cardinality")
            },
        )
        self.assertEqual(
            subject.open_set_digest([f"{self.SOURCE_REF}#OP-01"]),
            opened["observation"]["digest"],
        )
        self.assertEqual(1, opened["admission"]["delivery_round"])
        self.assertIsNone(opened["cost_predecessor"])
        self.assertEqual(
            sorted(f"A  {path}" for path in opened["staged"]),
            sorted(git(self.root, "status", "--porcelain").splitlines()),
        )
        self.assertEqual(sorted(opened["staged"]), self.cycle_state())

        ledger = (self.root / self.LEDGER).read_text(encoding="utf-8")
        lines = ledger.splitlines()
        self.assertEqual(
            [f"**Cycle plan:** `{self.PLAN_REF}`"],
            [line for line in lines if line.startswith("**")],
        )
        template = (ROOT / "review-cycle" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(
            [line for line in template.splitlines() if line.startswith("| Iter |")],
            [line for line in lines if line.startswith("| Iter |")],
        )
        _, _, rows = subject._register_rows(lines, "| Iter |", step="test")
        self.assertEqual(
            [["0", "0", "package", "— (first observation)", "— (first observation)"]],
            [row[:3] + row[4:6] for _, row in rows],
        )
        self.assertEqual(
            [f"`{self.GUIDE}`", "**owed**", "**owed**", "**owed**", "none"],
            last_stage(self.root / self.STAGES),
        )

        self.commit("package: live ledger")
        preflight = succeeds(
            self,
            "package-preflight",
            "--root",
            str(self.root),
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.root / self.LEDGER),
            "--stages",
            str(self.root / self.STAGES),
        )
        replayed = succeeds(
            self,
            "replay",
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.root / self.LEDGER),
            "--stages",
            str(self.root / self.STAGES),
        )
        for result in (preflight, replayed):
            self.assertEqual(
                (1, 2, None),
                (
                    result["admission"]["delivery_round"],
                    result["admission"]["round_bound"],
                    result["blocked"],
                ),
            )

        code, out, err = self.prepare("wave-1")
        self.assertEqual(0, code, err)
        prepared = json.loads(out)
        self.assertEqual(
            (False, 0), (prepared["launched"], prepared["tier_resolution_exit"])
        )
        self.assertTrue(any(Path(prepared["run_dir"], "briefs").iterdir()))
        from tools import inner_redispatch

        reserved = inner_redispatch._rows(
            (self.root / self.LEDGER).read_text(encoding="utf-8")
        )
        self.assertEqual(
            [(self.GUIDE, "initial", "planned", "1", "Agent 1", self.DISPATCH)],
            [(row[0], row[1], row[4], row[5], row[6], row[7]) for row in reserved],
        )
        # The reservation is a commit, and the run starts from it.
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        launch = json.loads(Path(prepared["launch_input"]).read_text(encoding="utf-8"))
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), launch["base"])

    def observe_one(
        self,
        *amendments: str,
        terminator: str = "none",
        iteration: int = 1,
        delivery_round: int = 0,
        phase: str = "package",
    ) -> tuple[int, str, str]:
        previous = self.SNAPSHOT.replace("-open-refs-0", f"-open-refs-{iteration - 1}")
        return drive(
            "observe",
            *("--root", str(self.root), "--ledger", str(self.root / self.LEDGER)),
            *("--iter", str(iteration), "--delivery-round", str(delivery_round)),
            *("--phase", phase),
            *("--guide", self.GUIDE, "--round-cost", "0", "--progress", "p"),
            *("--gate", "none", "--terminator", terminator),
            *("--target-subset", f"{self.SOURCE_REF}#OP-01"),
            *("--previous", str(self.root / previous)),
            *(arg for path in amendments for arg in ("--budget-amendment", path)),
        )

    def test_a_row_before_the_first_verification_takes_its_round_from_the_state(
        self,
    ) -> None:
        """No attempt exists yet: round 0 and `implement`, whatever is typed."""
        self.assertEqual(0, self.init()[0])
        self.commit("the opened ledger")
        ledger = self.root / self.LEDGER
        for phase, number in (
            ("implement", 0),
            ("implement", 2),
            ("verify", 1),
            ("package", -1),
        ):
            with self.subTest(phase=phase, delivery_round=number):
                code, _, err = self.observe_one(phase=phase, delivery_round=number)
                lines = ledger.read_text(encoding="utf-8").splitlines()
                _, _, rows = subject._register_rows(lines, "| Iter |", step="t")
                notices = [
                    f"round close: {option} {typed} is not used; the row records {real}\n"
                    for option, typed, real in (
                        ("--delivery-round", number, 0),
                        ("--phase", phase, "implement"),
                    )
                    if typed != real
                ]
                self.assertEqual(
                    (0, "".join(notices), ["1", "0", "implement"]),
                    (code, err, rows[-1][1][:3]),
                )
                git(self.root, "checkout", "--quiet", "--", ".")
                git(self.root, "clean", "--quiet", "-fd", "--", str(ledger.parent))

    def amendment(self, name: str, bound: int) -> str:
        path = f"docs/cycle-state/{name}-decisions.md"
        goal = self.GUIDE[:-3] + "-goal.md"
        (self.root / path).write_text(
            "**Status:** approved\n"
            f"**Goal doc:** `{identity(goal)}`\n**First guide:** `{self.GUIDE_REF}`\n"
            f"**Cycle plan:** `{self.PLAN_REF}`\n**New round bound:** {bound}\n",
            encoding="utf-8",
        )
        return path

    def test_the_effective_round_bound_is_one_fixed_ledger_column(self) -> None:
        self.write_package(self.GUIDE, self.PLAN, bound=5)
        self.save_facts(self.package_facts(self.GUIDE, self.PLAN, bound=5))
        self.commit("package at bound 5")
        code, out, err = self.init()
        self.assertEqual(0, code, err)
        ledger = self.root / self.LEDGER
        columns = subject._table_columns(ledger, subject.LEDGER_HEADER, step="t")
        self.assertEqual(("Round bound", 13), (columns[-1], len(columns)))

        def bounds() -> list[list[str]]:
            lines = ledger.read_text(encoding="utf-8").splitlines()
            _, _, rows = subject._register_rows(lines, "| Iter |", step="t")
            return [[row[0], row[12]] for _, row in rows]

        self.assertEqual([["0", "5"]], bounds())
        first, second = self.amendment("a", 7), self.amendment("b", 9)
        self.commit("the opened ledger and two approvals")
        # An out-of-order chain refuses and writes nothing.
        before = ledger.read_bytes()
        code, _, err = self.observe_one(second, first)
        self.assertEqual((1, before), (code, ledger.read_bytes()), err)
        code, out, err = self.observe_one(first, second)
        self.assertEqual(0, code, err)
        self.assertEqual([["0", "5"], ["1", "9"]], bounds())
        row = json.loads(out)["ledger"]["row"]
        self.assertEqual(
            [("9", 1)], [(cell, row.count(f"| {cell} |")) for cell in ("9",)]
        )
        # The same observation reports its thirteen-cell row done.
        code, out, err = self.observe_one(first, second)
        self.assertEqual(0, code, err)
        self.assertEqual("done", json.loads(out)["ledger"]["state"])
        self.assertEqual([["0", "5"], ["1", "9"]], bounds())

    def test_a_twelve_column_ledger_keeps_observing_in_twelve_cells(self) -> None:
        code, out, err = self.init()
        self.assertEqual(0, code, err)
        ledger = self.root / self.LEDGER
        legacy = ledger.read_text(encoding="utf-8").replace(
            "| Terminator | Round bound |", "| Terminator |"
        )
        legacy = legacy.replace(
            "|---|" * 1 + "---|" * 12 + "\n", "|---|" + "---|" * 11 + "\n"
        )
        lines = [
            line.rsplit(" | ", 1)[0] + " |" if line.startswith("| 0 |") else line
            for line in legacy.splitlines()
        ]
        ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.commit("a legacy twelve-column ledger")
        code, out, err = self.observe_one()
        self.assertEqual(0, code, err)
        lines = ledger.read_text(encoding="utf-8").splitlines()
        _, _, rows = subject._register_rows(lines, "| Iter |", step="t")
        self.assertEqual([12, 12], [len(row) for _, row in rows])

    def stage_rows(self) -> list[list[str]]:
        lines = (self.root / self.STAGES).read_text(encoding="utf-8").splitlines()
        return [
            row for _, row in subject._register_rows(lines, "| Lifecycle", step="t")[2]
        ]

    def stage_cli(self, impl: str) -> tuple[int, str, str]:
        return drive(
            "stage-row",
            *("--stages", str(self.root / self.STAGES), "--guide", self.GUIDE),
            *(
                "--impl",
                impl,
                "--impl-verify",
                "**owed**",
                "--outcome-review",
                "**owed**",
            ),
        )

    def test_a_recorded_terminator_closes_the_stage_table_once(self) -> None:
        self.assertEqual(0, self.init()[0])
        self.commit("the opened ledger")
        guide = f"`{self.GUIDE}`"
        owed = ["**owed**"] * 3
        self.assertEqual([[guide, *owed, "none"]], self.stage_rows())
        # A running observation appends nothing.
        self.assertEqual(0, self.observe_one()[0])
        self.assertEqual([[guide, *owed, "none"]], self.stage_rows())
        code, out, err = self.observe_one(terminator="stall", iteration=2)
        self.assertEqual(0, code, err)
        closing = json.loads(out)["stage_row"]["stages"]
        self.assertEqual("appended", closing["state"])
        self.assertEqual(
            [[guide, *owed, "none"], [guide, *owed, "stall"]], self.stage_rows()
        )
        # The same observation again reports it done and writes nothing.
        code, out, err = self.observe_one(terminator="stall", iteration=2)
        self.assertEqual(0, code, err)
        self.assertEqual("done", json.loads(out)["stage_row"]["stages"]["state"])
        self.assertEqual(2, len(self.stage_rows()))
        # A lifted stop continues the one-way order: forward with `none`, never back.
        self.assertEqual(0, self.stage_cli("**in flight**")[0])
        self.assertEqual(
            [guide, "**in flight**", "**owed**", "**owed**", "none"],
            self.stage_rows()[-1],
        )
        self.assertEqual(3, len(self.stage_rows()))
        self.assertEqual(1, self.stage_cli("**owed**")[0])
        self.assertEqual(3, len(self.stage_rows()))
        # The opened ledger still replays over its five-column table.
        self.commit("closed and resumed")
        replayed = drive(
            "replay",
            *("--facts", str(self.facts)),
            *("--ledger", str(self.root / self.LEDGER)),
            *("--stages", str(self.root / self.STAGES)),
        )
        self.assertEqual(0, replayed[0], replayed[2])

    def test_a_terminator_leaves_a_four_column_or_absent_stage_table_alone(
        self,
    ) -> None:
        self.assertEqual(0, self.init()[0])
        stages = self.root / self.STAGES
        legacy = "\n".join(
            line.rsplit(" | ", 1)[0] + " |"
            if line.startswith(("| Lifecycle", "| `"))
            else line
            for line in stages.read_text(encoding="utf-8").splitlines()
        )
        legacy = legacy.replace("|---|---|---|---|---|", "|---|---|---|---|")
        stages.write_text(legacy + "\n", encoding="utf-8")
        self.commit("a four-column stage table")
        before = stages.read_bytes()
        code, out, err = self.observe_one(terminator="stall")
        self.assertEqual(0, code, err)
        self.assertEqual(
            (before, False), (stages.read_bytes(), "stage_row" in json.loads(out))
        )
        # A committed stage table that HEAD no longer holds is lost content (R11).
        ledger = (self.root / self.LEDGER).read_bytes()
        stages.unlink()
        self.commit("no stage table")
        code, _, err = self.observe_one(terminator="stall", iteration=2)
        self.assertEqual(
            (1, ledger, False),
            (
                code,
                (self.root / self.LEDGER).read_bytes(),
                (self.root / self.STAGES).exists(),
            ),
        )
        self.assertIn(identity(self.STAGES), err)

    def test_a_stage_table_of_another_plan_refuses_before_the_ledger_row(self) -> None:
        self.assertEqual(0, self.init()[0])
        stages = self.root / self.STAGES
        stages.write_text(
            stages.read_text(encoding="utf-8").replace(
                self.PLAN_REF, "docs/impl-guides/other.md"
            ),
            encoding="utf-8",
        )
        self.commit("a stage table of another cycle")
        ledger, before = self.root / self.LEDGER, stages.read_bytes()
        kept = ledger.read_bytes()
        code, _, err = self.observe_one(terminator="stall")
        self.assertEqual(
            (1, kept, before), (code, ledger.read_bytes(), stages.read_bytes())
        )
        self.assertEqual("observe/stages", err.split(": ")[1])

    def test_the_paired_table_helper_returns_the_table_or_the_reason_there_is_none(
        self,
    ) -> None:
        self.assertEqual(0, self.init()[0])
        self.commit("the opened ledger")
        ledger, stages = self.root / self.LEDGER, self.root / self.STAGES
        self.assertEqual(
            (stages, ("**owed**",) * 3),
            subject.stage_row_target(self.root, ledger, self.GUIDE),
        )
        self.assertEqual(
            "no stage table is paired with this ledger",
            subject.stage_row_target(self.root, self.root / self.PLAN, self.GUIDE),
        )
        original = stages.read_bytes()
        stages.write_bytes(original + b"\n")
        self.assertEqual(
            f"{stages} is not a clean committed table",
            subject.stage_row_target(self.root, ledger, self.GUIDE),
        )
        stages.write_bytes(
            original.replace(self.PLAN_REF.encode(), b"docs/impl-guides/other.md")
        )
        self.commit("a stage table of another cycle")
        reason = subject.stage_row_target(self.root, ledger, self.GUIDE)
        self.assertIsInstance(reason, str)
        self.assertIn("names Cycle plan", str(reason))
        self.assertNotIn("Next:", str(reason))

    def test_a_terminator_closes_a_guide_whose_latest_impl_is_a_wave_cell(self) -> None:
        self.assertEqual(0, self.init()[0])
        self.commit("the opened ledger")
        guide = f"`{self.GUIDE}`"
        cell = (
            "**in flight** — wave 1 of 2 collected · dispatch `attempt1-wave1` "
            "· run `records/run-1`"
        )
        self.assertEqual(0, self.observe_one()[0])
        self.assertEqual(0, self.stage_cli(cell)[0])
        self.commit("the wave collected")
        code, out, err = self.observe_one(terminator="stall", iteration=2)
        self.assertEqual(0, code, err)
        self.assertEqual("appended", json.loads(out)["stage_row"]["stages"]["state"])
        owed = ["**owed**"] * 2
        self.assertEqual([guide, cell, *owed, "stall"], self.stage_rows()[-1])

    def test_the_stage_row_unit_closes_a_row_of_identical_statuses_once(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            table = Path(directory) / "stages.md"
            table.write_text(subject.STAGE_TABLE + "\n", encoding="utf-8")

            def write(terminator: str = "none", impl: str = "**owed**") -> str:
                written = subject.stage_row(
                    stages=table,
                    guide="docs/impl-guides/g.md",
                    implementation=impl,
                    verification="**owed**",
                    outcome="**owed**",
                    terminator=terminator,
                )
                return str(written["stages"]["state"])

            self.assertEqual("appended", write())
            self.assertEqual("appended", write("stall"))
            self.assertEqual("done", write("stall"))
            self.assertEqual("appended", write(impl="**in flight**"))
            lines = table.read_text(encoding="utf-8").splitlines()
            rows = subject._register_rows(lines, subject.STAGE_HEADER, step="t")[2]
            self.assertEqual(["none", "stall", "none"], [row[4] for _, row in rows])

    def test_the_opened_ledger_commits_through_the_consumer_gate(self) -> None:
        # The fixture is a consumer, not this toolkit: a snapshot the dispatcher
        # read as `.json` configuration selected python integration, which in a
        # consumer is a named non-pass, so the admitted commit route exited 2.
        code, out, err = self.init()
        self.assertEqual(0, code, err)
        staged = json.loads(out)["staged"]
        dispatched = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(self.root),
                *(argument for path in staged for argument in ("--path", path)),
                "--execute",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, dispatched.returncode, dispatched.stderr)
        plan = json.loads(dispatched.stdout.splitlines()[0])
        self.assertEqual(
            {self.SNAPSHOT: "retained-evidence"},
            {
                item["path"]: item["role"]
                for item in plan["paths"]
                if item["path"] == self.SNAPSHOT
            },
        )
        self.assertNotIn("python-integration", plan["gates"])

    def test_a_second_init_is_refused_whether_the_first_is_staged_untracked_or_committed(
        self,
    ) -> None:
        code, _, err = self.init()
        self.assertEqual(0, code, err)
        created = [self.LEDGER, self.STAGES, self.SNAPSHOT]
        for name, trees in (
            ("staged", "index, worktree"),
            ("untracked", "worktree"),
            ("committed", "HEAD, index, worktree"),
        ):
            with self.subTest(state=name):
                if name == "untracked":
                    git(self.root, "rm", "--cached", "--quiet", "--", *created)
                if name == "committed":
                    git(self.root, "add", "--", *created)
                    self.commit("package: live ledger")
                status = git(self.root, "status", "--porcelain")
                ledger = (self.root / self.LEDGER).read_bytes()
                self.assertEqual(
                    (1, "", self.second_ledger_refusal(trees)),
                    self.init(stamp="20260928-1711"),
                )
                self.assertEqual(sorted(created), self.cycle_state())
                self.assertEqual(status, git(self.root, "status", "--porcelain"))
                self.assertEqual(ledger, (self.root / self.LEDGER).read_bytes())

    def test_init_is_refused_once_delivery_reports_exist(self) -> None:
        code, _, err = self.init()
        self.assertEqual(0, code, err)
        self.commit("package: live ledger")
        ledger = (self.root / self.LEDGER).read_bytes()
        report = self.GUIDE[:-3] + "-impl-report-20260928-1800.md"
        (self.root / report).write_text("# Implementation report\n", encoding="utf-8")
        refusal = (
            1,
            "",
            f"round close blocked: ledger-init: delivery reports already exist for "
            f"{self.GUIDE}: {report}; use resume --root --guide --verification "
            f"--ledger with the committed ledger{tail(subject.NEXT_RESUME)}\n",
        )
        for state in ("untracked", "committed"):
            with self.subTest(state=state):
                if state == "committed":
                    self.commit("the first delivery report")
                self.assertEqual(refusal, self.init(stamp="20260928-1800"))
                self.assertEqual(
                    sorted([self.LEDGER, self.STAGES, self.SNAPSHOT]),
                    self.cycle_state(),
                )
                self.assertEqual(ledger, (self.root / self.LEDGER).read_bytes())

    def test_a_standalone_goal_or_a_replan_guide_is_refused_and_writes_nothing(
        self,
    ) -> None:
        replan = identity(self.GUIDE.replace("20260928-1710.md", "20260928-1800.md"))
        cases = (
            (
                "standalone",
                ("terminal_context", "parent_cycle", "none — standalone goal"),
                "round close blocked: ledger-init: Parent cycle `none — standalone "
                "goal` is a standalone Goal; it keeps no cycle ledger and launches "
                "through the standalone mutable execution record "
                "(references/execution-cost-controls.md)"
                f"{tail(subject.NEXT_START_IMPL)}\n",
            ),
            (
                "replan",
                ("pointers", "current_guide", replan),
                f"round close blocked: ledger-init: current guide {replan} is not the "
                f"First guide {self.GUIDE_REF}; a replan continues the cycle's existing "
                f"ledger{tail(subject.NEXT_RESUME)}\n",
            ),
        )
        for name, (section, key, value), refusal in cases:
            with self.subTest(case=name):
                facts = self.package_facts(self.GUIDE, self.PLAN)
                facts[section][key] = value
                self.save_facts(facts)
                self.assertEqual((1, "", refusal), self.init())
                self.assertFalse((self.root / "docs" / "cycle-state").exists())
                self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_a_target_card_that_is_not_a_guide_card_is_refused_by_name(
        self,
    ) -> None:
        # v125 CR-03: like target findings, the refusal names both sides, so a
        # bare `IMPL-1` reads as what it is: not the exact `guide#IMPL-1` ref.
        facts = self.package_facts(self.GUIDE, self.PLAN)
        facts["target_cards"] = ["IMPL-1"]
        self.save_facts(facts)
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: package: target cards differ from current "
                "guide: only in facts ['IMPL-1'], only in guide "
                f"['{self.GUIDE_REF}#IMPL-1']{tail(subject.NEXT_PACKAGE)}\n",
            ),
            self.init(),
        )
        self.assertFalse((self.root / "docs" / "cycle-state").exists())

    def test_a_refused_package_check_removes_every_file_the_init_created(self) -> None:
        extra = f"{self.SOURCE_REF}#OP-02"
        cases = (
            (
                "open set",
                ("pointers", "global_open_set", [f"{self.SOURCE_REF}#OP-01", extra]),
                "round close blocked: ledger-init: observed O(0) differs from the "
                f"facts' global open set: only observed [], only in facts ['{extra}']"
                f"{tail(subject.NEXT_LEDGER_INIT)}\n",
            ),
            (
                "goal digest",
                ("terminal_context", "goal_sha256", "0" * 64),
                "round close blocked: package: Goal digest differs from its current "
                f"bytes{tail(subject.NEXT_PACKAGE)}\n",
            ),
        )
        for name, (section, key, value), refusal in cases:
            with self.subTest(case=name):
                facts = self.package_facts(self.GUIDE, self.PLAN)
                facts[section][key] = value
                self.save_facts(facts)
                self.assertEqual((1, "", refusal), self.init())
                self.assertFalse((self.root / "docs" / "cycle-state").exists())
                self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_an_uncarded_source_finding_in_target_findings_is_refused_by_name(
        self,
    ) -> None:
        # OP-31: a finding proposed for rejection has no card, so it belongs in the
        # global open set alone; listed in target_findings it is named.
        source = self.root / self.SOURCE
        source.write_text(
            source.read_text(encoding="utf-8")
            .replace(
                "| OP-01 | medium | preserved requirement |\n",
                "| OP-01 | medium | preserved requirement |\n"
                "| OP-02 | low | proposed for rejection |\n",
            )
            .replace("- Scope: `OP-01`", "- Scope: `OP-01`, `OP-02`"),
            encoding="utf-8",
        )
        self.commit("an uncarded source finding")
        uncarded = f"{self.SOURCE_REF}#OP-02"
        facts = self.package_facts(self.GUIDE, self.PLAN)
        facts["pointers"]["global_open_set"].append(uncarded)
        facts["target_findings"].append(uncarded)
        self.save_facts(facts)
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: package: target findings differ from final "
                f"card Source refs: only in facts ['{uncarded}'], only in cards []"
                f"{tail(subject.NEXT_PACKAGE)}\n",
            ),
            self.init(),
        )
        self.assertFalse((self.root / "docs" / "cycle-state").exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        facts["target_findings"].remove(uncarded)
        self.save_facts(facts)
        code, _, err = self.init()
        self.assertEqual(0, code, err)

    def test_a_goal_whose_source_reports_are_bare_paths_opens_its_ledger(
        self,
    ) -> None:
        # v125 CR-02: `references/goal-loop.md` copies the roots from the first
        # guide's bare `**Source:**`; every Goal reader takes both spellings.
        goal = self.root / (self.GUIDE[:-3] + "-goal.md")
        goal.write_text(
            goal.read_text(encoding="utf-8").replace(
                f"**Source reports:** `{self.SOURCE_REF}`",
                f"**Source reports:** {self.SOURCE_REF}",
            ),
            encoding="utf-8",
        )
        self.commit("a Goal in the template's bare form")
        self.save_facts(self.package_facts(self.GUIDE, self.PLAN))
        code, out, err = self.init()
        self.assertEqual(
            (0, [self.LEDGER, self.STAGES, self.SNAPSHOT]),
            (code, json.loads(out)["staged"] if code == 0 else err),
        )
        self.assertEqual(
            [(self.SOURCE_REF,), (self.SOURCE_REF, identity("docs/audits/b.md"))] * 2,
            [
                subject.source_entries(value)
                for value in (
                    self.SOURCE_REF,
                    f"{self.SOURCE_REF}, {identity('docs/audits/b.md')}",
                    f"`{self.SOURCE_REF}`",
                    f"`{self.SOURCE_REF}`, `{identity('docs/audits/b.md')}`",
                )
            ],
        )

    def test_an_ignored_output_is_refused_before_anything_is_written(self) -> None:
        (self.root / ".gitignore").write_text(
            "docs/cycle-state/evidence/\n", encoding="utf-8"
        )
        self.commit("the consumer ignores its evidence tree")
        self.assertEqual(
            (
                1,
                "",
                f"round close blocked: ledger-init: {self.SNAPSHOT} is ignored here; "
                "the live ledger, stage table and O(0) snapshot are committed "
                "records, so stop ignoring them first; Next: git -C <target> "
                "check-ignore --no-index -v -- "
                f"{self.LEDGER} {self.STAGES} {self.SNAPSHOT}, then "
                f"{subject.NEXT_LEDGER_INIT}\n",
            ),
            self.init(),
        )
        self.assertFalse((self.root / "docs" / "cycle-state").exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_a_failed_staging_unstages_and_removes_what_it_created(self) -> None:
        real = subject.git

        def partial(root: Path, step: str, *arguments: str) -> str:
            output = real(root, step, *arguments)
            if step == "ledger-init/stage":
                raise subject.RoundCloseError("ledger-init/stage: exit 1: interrupted")
            return output

        with patch.object(subject, "git", side_effect=partial):
            self.assertEqual(
                (
                    1,
                    "",
                    "round close blocked: ledger-init/stage: exit 1: interrupted\n",
                ),
                self.init(),
            )
        self.assertFalse((self.root / "docs" / "cycle-state").exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        code, _, err = self.init()
        self.assertEqual(0, code, err)

    def test_a_metadata_successor_keeps_its_predecessor_spent_rounds(self) -> None:
        code, _, err = self.init()
        self.assertEqual(0, code, err)
        ledger = self.root / self.LEDGER
        text = ledger.read_text(encoding="utf-8")
        first = next(line for line in text.splitlines() if line.startswith("| 0 |"))
        ledger.write_text(
            text.replace(
                first,
                first
                + "\n"
                + first.replace("| 0 | 0 | package |", "| 1 | 3 | spent |"),
            ),
            encoding="utf-8",
        )
        predecessor = self.commit("predecessor: three delivery rounds spent")
        guide = self.GUIDE.replace("20260928-1710.md", "20260928-1900.md")
        plan = self.PLAN.replace("20260928-1710.md", "20260928-1900.md")
        goal = self.GUIDE[:-3] + "-goal.md"
        self.write_package(
            guide,
            plan,
            goal_extra=(
                f"**Migration predecessor:** `{identity(goal)}`, "
                f"`{identity(self.GUIDE)}`, `{identity(self.PLAN)}`\n"
            ),
            bound=5,
        )
        self.commit("metadata successor package")
        self.save_facts(self.package_facts(guide, plan, bound=5))
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: ledger-init: the Goal names a Migration "
                "predecessor; pass --cost-predecessor <ledger>@<full sha> so its spent "
                f"rounds carry over{tail(subject.NEXT_COST_PREDECESSOR)}\n",
            ),
            self.init(stamp="20260928-1900"),
        )
        code, out, err = self.init(
            "--cost-predecessor", f"{self.LEDGER}@{predecessor}", stamp="20260928-1900"
        )
        self.assertEqual(0, code, err)
        opened = json.loads(out)
        successor = (
            "docs/cycle-state/review-cycle-direct-change-20260928-1900-ledger-"
            "20260928-1900.md"
        )
        self.assertEqual(
            (
                successor,
                3,
                4,
                "docs/cycle-state/evidence/round-3/review-cycle-direct-change-"
                "20260928-1900-ledger-20260928-1900-open-refs-0.json",
            ),
            (
                opened["ledger"],
                opened["observation"]["delivery_round"],
                opened["admission"]["delivery_round"],
                opened["snapshot"],
            ),
        )
        self.assertEqual(
            {
                "ledger_path": self.LEDGER,
                "ledger_commit": predecessor,
                "ledger_sha256": hashlib.sha256(ledger.read_bytes()).hexdigest(),
                "spent_rounds": 3,
            },
            opened["cost_predecessor"],
        )
        self.commit("successor: live ledger")
        replayed = succeeds(
            self,
            "replay",
            "--facts",
            str(self.facts),
            "--ledger",
            str(self.root / successor),
            "--stages",
            str(self.root / opened["stages"]),
        )
        self.assertEqual(
            (3, 4, predecessor),
            (
                replayed["committed_ledger_cost"]["spent_rounds"],
                replayed["admission"]["delivery_round"],
                replayed["metadata_correction_predecessor"]["ledger_commit"],
            ),
        )

        # The inherited three rounds are cost, not an attempt by this guide: the
        # successor's first writer is prepared, declared and reserved.
        from tools import inner_redispatch

        path = self.root / successor
        committed = path.read_bytes()
        code, out, err = self.prepare(
            "successor-wave-1", "successor-first", guide=guide, ledger=successor
        )
        self.assertEqual(0, code, err)
        prepared = json.loads(out)
        self.assertEqual(0, prepared["tier_resolution_exit"])
        self.assertTrue(Path(prepared["tier_resolution"]).is_file())
        self.assertEqual(
            [(guide, "initial", "planned", "1", "Agent 1", "successor-first")],
            [
                (row[0], row[1], row[4], row[5], row[6], row[7])
                for row in inner_redispatch._rows(path.read_text(encoding="utf-8"))
            ],
        )
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        refusal = "wave driver: INNER_REDISPATCH: {}\n"
        self.assertEqual(
            (
                2,
                "",
                refusal.format(
                    "dispatch already reserved; use its existing execution, do not "
                    "relaunch" + RESERVED_TAIL
                ),
            ),
            self.prepare(
                "successor-again", "successor-first", guide=guide, ledger=successor
            ),
        )

        # Negative controls start again from the committed successor ledger,
        # before the reservation commit the prepare above made.
        git(self.root, "reset", "-q", "--hard", "HEAD~1")
        opened_at = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(committed, path.read_bytes())
        text = committed.decode("utf-8")
        baseline = next(line for line in text.splitlines() if line.startswith("| 0 |"))
        cases = (
            (
                "reset",
                text.replace(baseline, baseline.replace("| 0 | 3 |", "| 0 | 0 |", 1)),
                True,
                "the ledger's O(0) records 0 delivery rounds, not the 3 its Cost "
                f"predecessor spent{tail()}",
            ),
            (
                "drop",
                text.replace(
                    baseline,
                    baseline
                    + "\n"
                    + baseline.replace("| 0 | 3 | package |", "| 1 | 2 | spent |"),
                ),
                True,
                "ledger drops the 3 delivery rounds its Cost predecessor spent; "
                f"successor cost cannot decrease{tail()}",
            ),
            (
                "spent",
                text.replace(
                    baseline,
                    baseline
                    + "\n"
                    + baseline.replace("| 0 | 3 | package |", "| 1 | 4 | spent |"),
                ),
                True,
                "ledger already spent this guide's initial attempt; supply its "
                "exact verification" + tail(redispatch_routes.REPLAN_COMMAND),
            ),
            (
                "digest",
                text.replace(
                    hashlib.sha256(ledger.read_bytes()).hexdigest(), "0" * 64, 1
                ),
                True,
                f"package: predecessor ledger digest differs{tail()}",
            ),
        )
        for name, changed, commit, detail in cases:
            with self.subTest(case=name):
                self.assertNotEqual(changed, text)
                path.write_text(changed, encoding="utf-8")
                git(self.root, "add", "--", successor)
                if commit:
                    self.commit(f"successor ledger: {name}")
                self.assertEqual(
                    (2, "", refusal.format(detail)),
                    self.prepare(
                        f"successor-{name}",
                        f"successor-{name}",
                        guide=guide,
                        ledger=successor,
                    ),
                )
                self.assertEqual(
                    [],
                    inner_redispatch._rows(path.read_text(encoding="utf-8")),
                )
                git(self.root, "reset", "-q", "--hard", opened_at)

    def test_a_reservation_survives_a_restored_ledger_and_a_relaunch(self) -> None:
        code, _, err = self.init()
        self.assertEqual(0, code, err)
        self.commit("package: live ledger")
        code, _, err = self.prepare("wave-1")
        self.assertEqual(0, code, err)
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assertEqual(
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: dispatch already reserved; use its "
                "existing execution, do not relaunch" + RESERVED_TAIL + "\n",
            ),
            self.prepare("wave-1-again"),
        )
        uncommitted = (
            2,
            "",
            "wave driver: INNER_REDISPATCH: the execution record has uncommitted "
            "bytes; a reservation is its own commit, so commit or restore them first"
            + tail(redispatch_routes.COMMIT_RECORD_COMMAND)
            + "\n",
        )
        # The record restored to its bytes before the reservation commit, in the
        # worktree alone and then in the index too, regains no budget.
        git(self.root, "restore", "--source=HEAD~1", "--worktree", "--", self.LEDGER)
        self.assertEqual(
            uncommitted,
            self.prepare("wave-1-restored", dispatch="attempt1-wave1-retry"),
        )
        git(
            self.root,
            "restore",
            "--source=HEAD~1",
            "--staged",
            "--worktree",
            "--",
            self.LEDGER,
        )
        self.assertEqual(
            uncommitted,
            self.prepare("wave-1-rewound", dispatch="attempt1-wave1-retry"),
        )


class NewLayoutPackageRefFormTests(GitFixture):
    """Package facts name a new-layout finding in either form, or both at once.

    `finding_guard open` prints the identity `docs/audits/…#OP-nn` for a file
    that sits under `docs/plumbrule/audits/`. `ledger-init` opened that identity
    as a path (`[Errno 2]`), and a facts file rewritten to the physical form then
    failed raw-string comparisons against the identity elsewhere in it.
    """

    SOURCE = "docs/plumbrule/audits/operator-findings-20261116-1000-fresh.md"
    GUIDE = (
        "docs/plumbrule/impl-guides/operator-findings-20261116-1000-fresh-"
        "impl-guide-20261116-1010.md"
    )
    PLAN = "docs/plumbrule/impl-guides/review-cycle-direct-change-20261116-1010.md"
    CANONICAL = identity("docs/audits/operator-findings-20261116-1000-fresh.md#OP-01")
    PHYSICAL = f"{SOURCE}#OP-01"
    write_package = LedgerInitTests.write_package
    package_facts = LedgerInitTests.package_facts
    save_facts = LedgerInitTests.save_facts
    init = LedgerInitTests.init

    def setUp(self) -> None:
        super().setUp()
        self.write_package(self.GUIDE, self.PLAN)
        self.commit("new-layout package, no ledger")
        self.facts = self.directory / "facts.json"

    def forms(self, target: str, open_: str, global_: str) -> dict[str, Any]:
        facts = self.package_facts(self.GUIDE, self.PLAN)
        facts["target_findings"] = [target]
        facts["pointers"]["target_open_refs"] = [open_]
        facts["pointers"]["global_open_set"] = [global_]
        return facts

    def initialised(self, target: str, open_: str, global_: str) -> list[str]:
        self.save_facts(self.forms(target, open_, global_))
        code, out, err = self.init()
        self.assertEqual(0, code, err)
        staged = json.loads(out)["staged"]
        snapshot = json.loads((self.root / staged[2]).read_text(encoding="utf-8"))
        self.assertEqual([self.CANONICAL], snapshot["refs"])
        return list(staged)

    def test_ledger_init_accepts_the_refs_finding_guard_prints(self) -> None:
        self.initialised(self.CANONICAL, self.CANONICAL, self.CANONICAL)

    def test_ledger_init_folds_mixed_ref_forms(self) -> None:
        self.initialised(self.PHYSICAL, self.PHYSICAL, self.CANONICAL)

    def test_ledger_init_still_accepts_physical_refs(self) -> None:
        self.initialised(self.PHYSICAL, self.PHYSICAL, self.PHYSICAL)

    def test_package_preflight_folds_every_form_and_still_refuses_unplanned(
        self,
    ) -> None:
        ledger, stages, _ = self.initialised(
            self.PHYSICAL, self.PHYSICAL, self.PHYSICAL
        )
        draft = (
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / ledger),
            "--stages",
            str(self.root / stages),
        )
        preflight = ("package-preflight", "--facts", str(self.facts))
        for form in (
            (self.CANONICAL, self.CANONICAL, self.CANONICAL),
            (self.PHYSICAL, self.CANONICAL, self.CANONICAL),
            (self.PHYSICAL, self.PHYSICAL, self.CANONICAL),
        ):
            with self.subTest(form=form):
                self.save_facts(self.forms(*form))
                self.assertEqual(
                    ("package-identity-preflight-v1", "package-preflight-v1"),
                    (
                        succeeds(self, *preflight)["schema"],
                        succeeds(self, *preflight, *draft)["schema"],
                    ),
                )
        # Negative control: folding is identity, not leniency.
        unplanned = self.CANONICAL.replace("OP-01", "OP-02")
        facts = self.forms(self.PHYSICAL, unplanned, self.CANONICAL)
        facts["pointers"]["global_open_set"].append(unplanned)
        self.save_facts(facts)
        self.assertEqual(
            "round close blocked: package: open target subset contains unplanned "
            f"findings{tail(subject.NEXT_PACKAGE)}\n",
            refuses(self, *preflight, *draft),
        )


class LedgerInitInstructionTests(unittest.TestCase):
    """The instructions name the ledger's creator; none keeps rows in memory."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_package_and_cost_instructions_name_ledger_init(self) -> None:
        def collapsed(relative: str) -> str:
            return " ".join((ROOT / relative).read_text(encoding="utf-8").split())

        cycle = collapsed("review-cycle/SKILL.md")
        self.assertNotIn("rows in memory", cycle)
        self.assertIn(
            "Rows go into the committed live ledger (`package-intake.md`)", cycle
        )
        self.assertIn(
            "`round_close.py ledger-init --root <repo> --facts <facts.json>`",
            collapsed("references/package-intake.md"),
        )
        self.assertIn(
            "With a real `Parent cycle` and no committed ledger, stop `BLOCKED` "
            "naming `round_close.py ledger-init`; never render briefs, author launch "
            "prompts or launch writers by hand around the refusal.",
            collapsed("references/execution-cost-controls.md"),
        )


class VirtualEnvironmentChildTests(unittest.TestCase):
    """A child the toolkit starts runs in the caller's virtual environment.

    A venv is chosen by the path its interpreter is started through, never by
    its real path: resolving `sys.executable` follows `bin/python3` to the base
    interpreter, which reads none of the venv's site-packages (v110 CR-01,
    CR-02). Each venv start appends its pid and `sys.prefix` to a probe log
    through a `.pth` line, so a base-interpreter child is seen even where the
    base interpreter could import every dependency itself.
    """

    def environment(self) -> tuple[Path, Path, Path, dict[str, str]]:
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        venv = directory / "venv"
        subprocess.run(
            [sys.executable, "-m", "venv", "--without-pip", str(venv)],
            check=True,
            capture_output=True,
        )
        python = venv / "bin" / "python3"
        purelib = subprocess.run(
            [
                str(python),
                "-c",
                "import sysconfig; print(sysconfig.get_path('purelib'))",
            ],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        dependencies = []
        for name in ("markdown_it", "mdurl", "yaml"):
            spec = importlib.util.find_spec(name)
            if spec is not None and spec.submodule_search_locations:
                dependencies.append(
                    str(Path(spec.submodule_search_locations[0]).parent)
                )
        probe = directory / "probe.log"
        (Path(purelib) / "plumbrule_venv_probe.pth").write_text(
            "\n".join(dict.fromkeys(dependencies))
            + "\nimport os, sys; p = os.environ.get('PLUMBRULE_VENV_PROBE'); "
            "p and open(p, 'a').write(f'{os.getpid()} {sys.prefix}' + chr(10))\n",
            encoding="utf-8",
        )
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in {"PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV"}
        }
        env["PLUMBRULE_VENV_PROBE"] = str(probe)
        return directory, python, probe, env

    def test_integrate_captures_through_the_venv_interpreter(self) -> None:
        directory, python, probe, env = self.environment()
        target = directory / "target"
        target.mkdir()
        for argv in (
            ["init", "--quiet"],
            ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
            + ["-c", "core.hooksPath=/dev/null", "commit", "--quiet", "--allow-empty"]
            + ["-m", "base"],
        ):
            subprocess.run(
                ["git", "-C", str(target), *argv], check=True, capture_output=True
            )
        head = subprocess.run(
            ["git", "-C", str(target), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        result = subprocess.run(
            [str(python), str(ROOT / "tools" / "round_close.py"), "integrate"]
            + ["--root", str(target), "--base", head]
            + ["--capture-output", str(directory / "capture.json")],
            cwd=directory,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        # round_close itself, then the round_evidence capture it starts.
        self.assertEqual(self.venv_starts(probe), (2, 1))

    def venv_starts(self, probe: Path) -> tuple[int, int]:
        """Distinct venv processes, and distinct venv prefixes, the probe saw."""
        starts = {
            tuple(line.split(" ", 1))
            for line in probe.read_text(encoding="utf-8").splitlines()
        }
        return len({pid for pid, _ in starts}), len({prefix for _, prefix in starts})

    def test_a_codex_wave_gate_runs_in_the_venv_interpreter(self) -> None:
        directory, python, probe, env = self.environment()
        result = subprocess.run(
            [
                str(python),
                "-c",
                "import sys; sys.path.insert(0, sys.argv[1]); "
                "from tools import codex_wave; "
                "sys.exit(codex_wave._run_tool('round_evidence.py', ('--help',)).returncode)",
                str(ROOT),
            ],
            cwd=directory,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        # the caller itself, then the round_evidence gate `_run_tool` starts.
        self.assertEqual(self.venv_starts(probe), (2, 1))


if __name__ == "__main__":
    unittest.main()
