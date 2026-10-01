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
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable, Mapping
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import round_close as subject
from tools import context_packet, report_preflight
from tools.protected_runtime_record import canonical_json
from tools.worker_terminal_record import collect_receipts


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_REFERENCE = ROOT / "references" / "runtime-execution.md"
EVIDENCE_README = ROOT / "docs" / "cycle-state" / "evidence" / "README.md"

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

STAGES = """# Stage table — fixture

| Lifecycle (guide) | impl | impl-verify | outcome-review |
|---|---|---|---|
| `docs/impl-guides/older.md` | done | done | done |

## A prose section the appended row must never reach
"""


def git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *arguments],
        capture_output=True,
        text=True,
        check=True,
    )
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


def refuses(case: unittest.TestCase, *argv: str) -> str:
    code, _, err = drive(*argv)
    case.assertEqual(1, code, err)
    return err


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

    def commit(self, message: str) -> str:
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--message", message)
        return git(self.root, "rev-parse", "HEAD")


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
        self.assertEqual(
            "orchestrator:integration", json.loads(capture.read_text())["owner"]
        )

    def test_reserved_cost_rows_survive_real_writer_cherry_picks(self) -> None:
        from tools import inner_redispatch

        guide = self.root / "guide.md"
        guide.write_text(
            "**Start profile:** default\n\n## Execution plan\n\n"
            "**Internal redispatch limit:** 1\n\n### Guide execution wave 1\n"
            "- **Agent 1 — Workstream A: writer** — IMPL-1 — files: `src/a.py` — complexity: M — reasoning: high\n"
        )
        ledger = self.root / "execution.md"
        ledger.write_text("# Execution for `guide.md`\n")
        self.base = self.commit("existing execution record")
        self.writers = (self.produce("cost-writer", "a.py", "# paid writer\n"),)
        inner_redispatch.admit(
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
        )
        reserved = ledger.read_bytes()
        result = succeeds(self, *self.arguments())
        self.assertEqual(result["steps"][0]["state"], "picked")
        self.assertEqual((self.root / "src/a.py").read_text(), "# paid writer\n")
        self.assertEqual(ledger.read_bytes(), reserved)
        self.assertEqual(
            git(self.root, "diff", "--cached", "--name-only"), "execution.md"
        )
        self.assertEqual(inner_redispatch.pending_records(self.root), ("execution.md",))
        self.commit("integrator retains cost evidence")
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

    def test_a_commit_that_landed_between_cutting_and_integrating_refuses(self) -> None:
        (self.root / "src" / "d.py").write_text("# intruder\n", encoding="utf-8")
        self.commit("an intruder that is not a writer")
        error = refuses(self, *self.arguments())
        self.assertIn("integrate/base", error)
        self.assertIn("nothing may land on the primary checkout", error)
        self.assertEqual(
            [],
            git(self.root, "log", "--format=%s", "--grep", "produced").splitlines(),
            "the refusal must precede every pick",
        )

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


class RoundCloseObserveTests(GitFixture):
    """IMPL-1: the ledger row's digest and its left and entered lists are computed."""

    def setUp(self) -> None:
        super().setUp()
        (self.root / "docs" / "audits").mkdir(parents=True)
        self.write_report("first-report.md")
        self.commit("one open finding")
        self.ledger = self.root / "ledger.md"
        self.ledger.write_text(LEDGER, encoding="utf-8")
        # These arithmetic/register fixtures intentionally have no delivery guide.
        # Public target-lineage admission is exercised with committed histories in
        # test_observation_targets and test_observation_zero.
        lineage = patch.object(subject, "_validate_observation_targets")
        lineage.start()
        self.addCleanup(lineage.stop)

    def write_report(self, name: str) -> None:
        (self.root / "docs" / "audits" / name).write_text(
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
            "continue",
            *extra,
        )

    def test_a_predecessor_this_ledger_never_recorded_is_refused(self) -> None:
        # Another cycle's snapshot, or any set this ledger did not observe at
        # O(n-1), would turn the next left/entered into a reading of that set.
        first = self.observe(0)
        foreign = self.directory / "another-cycle-open-refs-0.json"
        foreign.write_text(
            json.dumps({"refs": ["docs/audits/elsewhere.md#OP-09"]}), encoding="utf-8"
        )
        self.write_report("second-report.md")
        self.commit("one finding enters")
        held = subject.open_set_digest(frozenset({"docs/audits/elsewhere.md#OP-09"}))
        self.assertEqual(
            "round close blocked: observe/previous: "
            f"`{foreign}` holds `{held}` · 1, but this ledger's O(0) is "
            f"`{first['digest']}` · 1; pass the snapshot that observation retained\n",
            refuses(self, *self.observe_argv(1, "--previous", str(foreign))),
        )
        second = self.observe(1, "--previous", first["snapshot"])
        self.assertEqual(["docs/audits/second-report.md#OP-01"], second["entered"])

    def test_a_ledger_that_cannot_answer_for_its_predecessor_is_refused(self) -> None:
        first = self.observe(0)
        text = self.ledger.read_text(encoding="utf-8")
        row = next(line for line in text.splitlines() if line.startswith("| 0 |"))
        cases = (
            (
                text.replace("| O(n) digest + cardinality |", "| O(n) |", 1),
                "has no single `O(n) digest + cardinality` column, so no "
                "predecessor can be checked against it",
            ),
            (
                text.replace(row, "| 0 | 0 | verify |", 1),
                f"line {text.splitlines().index(row) + 1} has 3 cells for 12 columns",
            ),
        )
        for damaged, detail in cases:
            with self.subTest(detail=detail):
                self.ledger.write_text(damaged, encoding="utf-8")
                self.assertEqual(
                    f"round close blocked: observe/previous: {self.ledger} {detail}\n",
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
            f"(`{first['digest']}`); an observation never rewrites one\n",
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
        self.assertEqual(["docs/audits/first-report.md#OP-01"], first["refs"])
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
        (self.root / "docs" / "audits" / "first-report.md").unlink()
        self.commit("one finding leaves, another enters")

        second = self.observe(1, "--previous", str(previous))
        self.assertEqual(["docs/audits/first-report.md#OP-01"], second["left"])
        self.assertEqual(["docs/audits/second-report.md#OP-01"], second["entered"])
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
        self.assertIn("`docs/audits/first-report.md#OP-01`", rows[1])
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
            "continue",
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
                "refs": ["docs/audits/first-report.md#OP-01"],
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
        self.assertEqual(["docs/audits/second-report.md#OP-01"], second["entered"])
        self.assertEqual(1, second["previous_cardinality"])

    def test_a_guard_that_prints_no_open_row_refuses_rather_than_writing_an_empty_set(
        self,
    ) -> None:
        (self.root / "docs" / "audits" / "first-report.md").unlink()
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
        bare = "docs/audits/source.md#OP-01"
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
                "docs/audits/b.md#OP-02",
                "docs/audits/a.md#OP-01",
                "docs/impl-guides/g-verify-report-1.md#IV-01",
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
            "done — `docs/impl-guides/example-impl-report.md`",
            "--impl-verify",
            "**owed**",
            "--outcome-review",
            "**owed**",
        )

    def test_the_row_lands_in_the_table_and_a_second_pass_reports_it_done(self) -> None:
        first = self.append("docs/impl-guides/current.md")
        self.assertEqual("appended", first["stages"]["state"])
        text = self.stages.read_text(encoding="utf-8")
        self.assertLess(
            text.index("docs/impl-guides/current.md"),
            text.index("## A prose section"),
        )
        self.assertGreater(
            text.index("docs/impl-guides/current.md"),
            text.index("docs/impl-guides/older.md"),
            "the row appends after the table's existing rows",
        )
        row = next(
            line
            for line in text.splitlines()
            if line.startswith("| `docs/impl-guides/current.md`")
        )
        self.assertEqual(4, len(row.strip().strip("|").split("|")))
        second = self.append("docs/impl-guides/current.md")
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
        self.append("docs/impl-guides/reordered.md")
        row = next(
            line
            for line in self.stages.read_text(encoding="utf-8").splitlines()
            if line.startswith("| `docs/impl-guides/reordered.md`")
        )
        self.assertEqual(
            [
                "`docs/impl-guides/reordered.md`",
                "**owed**",
                "**owed**",
                "done — `docs/impl-guides/example-impl-report.md`",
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
            "docs/impl-guides/current.md",
            "--impl",
            "done — `docs/impl-guides/example-impl-report.md`",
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
            "done — `docs/impl-guides/example-impl-report.md`",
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
                "docs/impl-guides/current.md",
                "--impl",
                "done — `docs/impl-guides/example-impl-report.md`",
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
            "docs/impl-guides/current.md",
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
        result = self.append("docs/impl-guides/current.md")
        self.assertIn(
            "done — `docs/impl-guides/example-impl-report.md`",
            self.stages.read_text(encoding="utf-8"),
        )
        self.assertEqual("appended", result["stages"]["state"])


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
            "source": "`docs/impl-guides/guide.md`, `none`",
            "summary": dict.fromkeys(self.labels, "recorded"),
            "cards": [
                {
                    "card": f"docs/impl-guides/guide.md#{card}",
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
        self.assertIn("| `docs/impl-guides/guide.md#IMPL-1` | implemented |", rendered)
        self.assertTrue(self.labels and self.sections, "the template must publish both")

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
                "card": "docs/impl-guides/guide.md#IMPL-1",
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
                "card": "docs/impl-guides/guide.md#IMPL-1",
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
                "card": "docs/impl-guides/guide.md#IMPL-1",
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
                "card": "docs/impl-guides/guide.md#IMPL-1",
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
                "card": "docs/impl-guides/guide.md#IMPL-1",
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
            "**Source:** `docs/impl-guides/guide.md`, `none`",
            "",
            "## Summary",
            "- **Total cards:** N | ok N | bad N | pending N",
            "",
            "## Card results",
            "",
            "| Card | Outcome | Evidence |",
            "|------|---------|----------|",
            "| `docs/impl-guides/guide.md#IMPL-1` | implemented | a commit |",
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
            handoff_body="- Source: `docs/impl-guides/guide.md`",
        )
        subject.validate_facts_shapes(self.template, rendered)  # must not raise

    def test_an_ascii_to_in_the_card_walk_header_refuses(self) -> None:
        bad_card_walk = self.good_card_walk.replace("old → new", "old to new")
        rendered = self.rendered(
            card_walk_body=bad_card_walk,
            handoff_body="- Source: `docs/impl-guides/guide.md`",
        )
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.validate_facts_shapes(self.template, rendered)
        self.assertIn("Card walk", str(raised.exception))

    def test_a_handoff_source_copying_the_whole_standalone_line_refuses(
        self,
    ) -> None:
        rendered = self.rendered(
            card_walk_body=self.good_card_walk,
            handoff_body="- Source: `docs/impl-guides/guide.md`, `none`",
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
        (self.root / "docs" / "impl-guides").mkdir(parents=True)
        self.guide = self.root / "docs" / "impl-guides" / "guide.md"
        self.guide.write_text(
            "### IMPL-1: first\n\ntext\n\n#### Scope\n"
            "- Files: `a.py`\n- New files: none\n- Dependencies: none\n",
            encoding="utf-8",
        )
        self.base = self.commit("guide")
        self.template = subject.report_template(ROOT / "start-impl" / "SKILL.md")
        self.labels, self.sections = subject.template_shape(self.template)
        self.message = self.directory / "message.txt"
        self.message.write_text("chore: report\n", encoding="utf-8")
        self.output = self.root / "docs" / "impl-guides" / "guide-impl-report.md"
        self.capture_output = self.directory / "capture.json"

    def facts(self, **overrides: Any) -> dict[str, Any]:
        base: dict[str, Any] = {
            "title": "fixture",
            "delivery_round": "1 of 50",
            "source": "`docs/impl-guides/guide.md`, `none`",
            "summary": dict.fromkeys(self.labels, "recorded"),
            "cards": [
                {
                    "card": "docs/impl-guides/guide.md#IMPL-1",
                    "outcome": "implemented",
                    "evidence": "a commit",
                }
            ],
            "sections": dict.fromkeys(self.sections, "none"),
        }
        base["summary"].update(
            {
                "Source guide": "`docs/impl-guides/guide.md`",
                "Previous verification-chain head": "`none`",
                "Attempted card subset": "`docs/impl-guides/guide.md#IMPL-1`",
            }
        )
        base["sections"]["Handoff"] = (
            "- Source: `docs/impl-guides/guide.md`\n"
            "- Scope: `docs/impl-guides/guide.md#IMPL-1`\n"
            "- State: implemented\n- Evidence: a commit\n- Next: verify"
        )
        base.update(overrides)
        return base

    def write_facts(self, facts: dict[str, Any]) -> Path:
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
        other = "docs/impl-guides/other-verify-report-20260101-1000.md"
        (self.root / other).write_text(
            "**Source:** `docs/impl-guides/other.md`, "
            "`docs/impl-guides/other-impl-report-20260101-0900.md`, `none`\n",
            encoding="utf-8",
        )
        self.base = self.commit("replan source")
        facts = self.facts(source=f"`docs/impl-guides/guide.md`, `{other}`")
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
            "feedback",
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


class RoundCloseReplayTests(unittest.TestCase):
    """IMPL-1: the phase machine is replayed over the registers, not narrated."""

    GUIDE = "docs/impl-guides/first-guide.md"
    SOURCE = "docs/audits/source.md"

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
                + self.GUIDE
                + "` | 0 | baseline | none fired | none |",
            ),
            encoding="utf-8",
        )
        self.stages = self.directory / "stages.md"
        self.stages.write_text(
            STAGES.replace("`docs/impl-guides/older.md`", f"`{self.GUIDE}`"),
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
        package = (
            f"**Goal doc:** `{goal}`\n**First guide:** `{self.GUIDE}`\n"
            f"**Parent cycle:** `{parent}`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        docs = {
            goal: f"# Goal\n\n{package}**Source reports:** `{self.SOURCE}`\n"
            f"**Round bound:** {bound}\n\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n| BC-1 | preserved | read product |\n",
            self.GUIDE: f"# Implementation guide\n\n{package}\n## Cards\n\n"
            f"### IMPL-1: Product path\n\n**Source:** `{self.SOURCE}#OP-01`\n"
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
                "root_sources": [self.SOURCE],
                "work_source": self.SOURCE,
                "closure_guide": self.GUIDE,
                "current_guide": self.GUIDE,
                "severity_floor": "medium",
                "round_bound": 50,
                "target_open_refs": [f"{self.SOURCE}#OP-01"],
                "global_open_set": [f"{self.SOURCE}#OP-01"],
            },
            "terminal_context": {
                "goal_doc": str(
                    Path(self.GUIDE).with_name(Path(self.GUIDE).stem + "-goal.md")
                ),
                "goal_sha256": hashlib.sha256(
                    (
                        self.directory
                        / Path(self.GUIDE).with_name(Path(self.GUIDE).stem + "-goal.md")
                    ).read_bytes()
                ).hexdigest(),
                "first_guide": self.GUIDE,
                "parent_cycle": "none — standalone goal",
                "entry_guide": self.GUIDE,
                "severity_floor": "medium",
                "start_profile": "default",
                "business_criterion_ids": ["BC-1"],
            },
            "target_cards": [f"{self.GUIDE}#IMPL-1"],
            "target_findings": [f"{self.SOURCE}#OP-01"],
            "attempted_cards": [f"{self.GUIDE}#IMPL-1"],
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
                "attempted_cards": [f"{self.GUIDE}#IMPL-1"],
            },
            result["admission"],
        )
        self.assertEqual("0", result["previous_observation"][0])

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
        self.assertIn("docs/impl-guides/older.md", error)

    def test_a_card_outside_the_target_selection_is_refused_by_the_machine(
        self,
    ) -> None:
        facts = self.package()
        facts["attempted_cards"] = [f"{self.GUIDE}#IMPL-2"]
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
            f"**empty** | `{self.SOURCE}#OP-01` | `{self.GUIDE}` | measured | "
            "**ELI5:** retained | gate | none |"
        )
        self.ledger.write_text(
            LEDGER.replace(
                "# Iteration ledger — fixture\n",
                f"# Iteration ledger — fixture\n\n**Cycle plan:** `{parent}`\n",
            ).replace(
                "|---|---|---|---|---|---|---|---|---|---|---|---|\n",
                "|---|---|---|---|---|---|---|---|---|---|---|---|\n" + row + "\n",
            ),
            encoding="utf-8",
        )
        facts = self.package()
        facts["pointers"]["round_bound"] = bound
        facts["terminal_context"].update(
            goal_doc=goal,
            goal_sha256=hashlib.sha256(
                (self.directory / goal).read_bytes()
            ).hexdigest(),
            parent_cycle=parent,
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

    def test_stale_or_contradictory_committed_ledger_refuses(self) -> None:
        self.prepare_committed_resume()
        self.ledger.write_text(
            self.ledger.read_text(encoding="utf-8") + "\nchanged\n",
            encoding="utf-8",
        )
        self.assertEqual(
            self.refusal(),
            "round close blocked: replay/ledger: committed ledger path has staged "
            "or working-tree changes\n",
        )

    def test_spent_bound_prevents_a_resumed_launch(self) -> None:
        self.prepare_committed_resume(spent=50, bound=50)
        result = self.replay()
        self.assertIsNone(result["admission"])
        self.assertIn("delivery round bound reached", result["blocked"])
        self.assertEqual(result["prior_verdict"], "unavailable")
        self.assertIn(
            "no executable next attempt",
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
                path = self.directory / self.package()["terminal_context"][field]
                original = path.read_text()
                path.write_text(original.replace(before, after))
                try:
                    self.assert_refused(message)
                finally:
                    path.write_text(original)
        facts = self.package()
        goal = self.directory / facts["terminal_context"]["goal_doc"]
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
        goal = self.directory / facts["terminal_context"]["goal_doc"]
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
            path = self.directory / name
            path.write_text(path.read_text().replace(old_goal, malformed_goal))
        (self.directory / old_goal).rename(self.directory / malformed_goal)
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
        parent = "docs/impl-guides/recovery-cycle.md"
        self.write_package_artifacts(bound=14, parent=parent)
        goal = self.directory / "docs/impl-guides/recovery-guide-goal.md"
        goal.write_text(
            goal.read_text().replace(
                "## Business acceptance criteria",
                (
                    f"**Migration predecessor:** `{malformed_goal}`, `{old_guide}`, `{old_parent}`\n\n"
                    "## Business acceptance criteria"
                ),
            )
        )
        self.ledger = self.directory / "successor-ledger.md"
        self.ledger.write_text(
            old_ledger.read_text()
            .replace(old_parent, parent)
            .replace(old_guide, self.GUIDE)
            + f"\n**Cost predecessor:** `ledger.md` at `{predecessor_commit}`\n"
            + f"**Predecessor SHA-256:** `{predecessor_hash}`\n"
        )
        self.stages.write_text(
            STAGES.replace("`docs/impl-guides/older.md`", f"`{self.GUIDE}`")
        )
        facts = self.package()
        facts["pointers"]["round_bound"] = 14
        facts["terminal_context"]["parent_cycle"] = parent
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
            [f"{self.SOURCE}#OP-01"],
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
        goal = self.directory / self.package()["terminal_context"]["goal_doc"]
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
                f"`{self.SOURCE}#OP-01`", f"`{self.SOURCE}#OP-01`, `{verify}#IV-01`"
            )
        )
        facts = self.package()
        facts["pointers"]["work_source"] = verify
        facts["target_findings"].append(f"{verify}#IV-01")
        facts["pointers"]["target_open_refs"] = [f"{verify}#IV-01"]
        facts["pointers"]["global_open_set"] = [f"{verify}#IV-01"]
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
                        subject._last_row(
                            self.register, subject.LEDGER_HEADER, step="replay"
                        )[0],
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
            lambda path: subject._last_row(path, subject.LEDGER_HEADER, step="replay"),
        ):
            with (
                self.subTest(reader=reader),
                self.assertRaisesRegex(
                    subject.RoundCloseError, "does not match its header"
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
            subject._last_row(self.register, subject.STAGE_HEADER, step="replay")[0],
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
        guide = self.root / self.guide
        guide.write_text(
            guide.read_text()
            + f"\n### IMPL-2: Still dirty\n\n**Source:** `{fixture.SOURCE}#OP-02`\n"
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
**Source:** `{self.guide}`, `none`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{self.guide}#IMPL-1` | implemented | changed behavior |
| `{self.guide}#IMPL-2` | implemented | remaining product gap |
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
**Source:** `{self.guide}`, `{self.impl}`, `none`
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
| `{self.guide}#IMPL-1` | verified | independent observed behavior |
| `{self.guide}#IMPL-2` | partial | independent remaining product gap |

## Findings
| ID | Card | Severity | Problem |
|---|---|---|---|
| IV-01 | IMPL-2 | medium | rejected measurement |
"""
        (self.root / self.verification).write_text(verify)
        card_refs = f"`{self.guide}#IMPL-1`, `{self.guide}#IMPL-2`"
        for path, source, scope, state in (
            (fixture.SOURCE, "operator", "OP-01, OP-02", "open"),
            (
                self.guide,
                fixture.SOURCE,
                f"`{fixture.SOURCE}#OP-01`, `{fixture.SOURCE}#OP-02`",
                "planned",
            ),
            (self.impl, self.guide, card_refs, "implemented"),
            (old, self.guide, card_refs, "implemented"),
            (self.verification, self.guide, card_refs + ", IV-01", "partial"),
        ):
            artifact = self.root / path
            artifact.write_text(
                artifact.read_text()
                + f"\n## Handoff\n- Source: `{source}`\n- Scope: {scope}\n- State: `{state}`\n- Evidence: `fixture`\n- Next: `none`\n"
            )
        original = f"{fixture.SOURCE}#OP-01"
        remaining = f"{fixture.SOURCE}#OP-02"
        entered = f"{self.verification}#IV-01"
        first = f"| 0 | 3 | intake | `{subject.open_set_digest([original, remaining])}` · 2 | none | none | `{original}`, `{remaining}` | `{self.guide}` | 3 | baseline | none | none |"
        last = f"| 1 | 4 | verify-complete | `{subject.open_set_digest([remaining, entered])}` · 2 | `{original}` | `{entered}` | `{remaining}`, `{entered}` | `{self.guide}` | 1 | verified | none | none |"
        text = "**Cycle plan:** `none — standalone goal`\n\n" + LEDGER.replace(
            "\n## A prose section",
            "\n" + first + "\n" + last + "\n\n## A prose section",
        )
        self.ledger.write_text(text)
        self.commit()

    def commit(self) -> None:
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
        ref = f"{self.verification}#IV-01"
        self.assertEqual(machine.open_target_ivs, {ref: frozenset()})
        self.assertEqual(result["open_target_ivs"], [ref])
        self.assertEqual(result["dirty"], [f"{self.guide}#IMPL-2"])
        self.assertEqual(result["verified"], [f"{self.guide}#IMPL-1"])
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
                    (True, [f"{self.guide}#IMPL-02"]),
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
        self.assertEqual([f"{self.guide}#IMPL-1"], result["verified"])
        self.assertEqual([f"{self.guide}#IMPL-2"], result["dirty"])
        self.assertEqual([f"{self.verification}#IV-01"], result["open_target_ivs"])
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
            frozenset({f"{self.verification}#IV-01", f"{self.fixture.SOURCE}#OP-02"}),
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
                guide=self.guide, attempted_cards=frozenset(result["repair_selection"])
            )
        )
        self.assertEqual(
            5, machine.pointers.pending_implementation_attempt.delivery_round
        )
        self.assertEqual(
            self.verification,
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
        first, second = f"{self.guide}#IMPL-1", f"{self.guide}#IMPL-2"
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
            [f"{paths['v4']}#IV-01", f"{paths['v5']}#IV-02"],
            result["open_target_ivs"],
        )
        with self.assertRaises(Exception) as refused:
            machine.begin_implementation_attempt(
                guide=self.guide, attempted_cards=frozenset(result["dirty"])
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
                guide=self.guide, attempted_cards=frozenset(result["repair_selection"])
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
        goal.write_text(goal.read_text() + "\n**Budget state:** pending\n")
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

    def test_resume_refuses_a_ledger_pointing_at_another_current_guide(self) -> None:
        text = self.ledger.read_text()
        lines = [
            line.replace(f"`{self.guide}`", "`docs/impl-guides/successor.md`")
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

    def test_supersession_needs_evidence_for_the_same_attempt(self) -> None:
        old = "docs/impl-guides/g-impl-report-20260101-1000.md"
        new = "docs/impl-guides/g-impl-report-20260101-1010.md"
        body = f"**Source:** `{self.guide}`, `none`\n\n| `{self.guide}#IMPL-1` | implemented | recorded |\n"
        successor = f"\n## Superseded report\n\nThis report supersedes `{old}` for the same delivery round and attempted cards.\n"
        with self.assertRaisesRegex(subject.RoundCloseError, "delivery round"):
            subject._implementation_attempt_reports(
                [old, new], {old: body, new: body + successor}
            )
        for commit in ("a" * 40, "b" * 40):
            verified = "**Result commit:** `" + commit + "`\n" + body
            self.assertEqual(
                [new],
                subject._implementation_attempt_reports(
                    [old, new], {old: verified, new: verified + successor}
                ),
            )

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
            frozenset({f"{self.verification}#IV-01"}),
            subject._measurement_corrections_checked(valid),
        )
        for text in (
            valid.replace("| checked |", "| assumed |"),
            valid.replace("independent conjunction retained", ""),
            valid + valid.splitlines()[-1] + "\n",
        ):
            with self.subTest(text=text), self.assertRaises(subject.RoundCloseError):
                subject._measurement_corrections_checked(text)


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
    decision: bool = True,
    historical_card: bool = False,
    remeasured: bool = False,
    with_replan_guide: bool = True,
    through_round_six: bool = True,
    holistic: bool = False,
    first_pass_head: str | None = None,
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
    Asystent `0608` defect names the replan source `v5`.
    """
    decision = decision and not historical_card
    root, g0, source = helper.root, helper.guide, helper.fixture.SOURCE
    v4 = helper.verification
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

**Source:** `{source}#OP-03`

#### Scope
- Files: `src/earlier.py`

## Handoff
- Source: `{source}`
- Scope: `{source}#OP-03`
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
| `{original}#IMPL-0` | verified | earlier independent reading |

## Handoff
- Source: `{original}`
- Scope: `{original}#IMPL-0`
- State: `verified`
- Evidence: `fixture`
- Next: `none`
"""
    )
    helper.commit()
    closure_sha = hashlib.sha256((root / closure).read_bytes()).hexdigest()
    adjudication = "docs/audits/historical-reader-adjudication-fixture-20260101-1130.md"
    (root / adjudication).write_text(
        f"""# Historical Reader Adjudication — fixture

**Source:** `{g0}`, `{source}#OP-03`, `{original}#IMPL-0`, `{closure}`

## Verification moment
- **Impl guide:** `{original}`
- **Original card:** `{original}#IMPL-0`
- **Historical closure:** `{closure}`
- **Goal doc:** `docs/impl-guides/first-guide-goal.md`
- **Source reports:** `{source}`

## Findings (sorted by severity)

| ID | Type | Severity | Card | Location | Problem | Recommendation |
|----|------|----------|------|----------|---------|----------------|
| IV-01 | Probe defect | medium | IMPL-0 | `acceptance/probe.py::read` | reader polls too briefly | poll the whole window |

## Reader adjudications

| Finding | Source | Card | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `{adjudication}#IV-01` | `{source}#OP-03` | `{original}#IMPL-0` | `acceptance/probe.py::read` | source requirement; at_target; all other acceptance conjuncts |

## Historical closure attestation

| Source | Original card | Closure | Closure SHA256 | Reader scope | Preserved acceptance | Evidence |
|---|---|---|---|---|---|---|
| `{source}#OP-03` | `{original}#IMPL-0` | `{closure}` | `{closure_sha}` | `acceptance/probe.py::read` | source requirement; at_target; all other acceptance conjuncts | fixture readings |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{adjudication}#IV-01` | probe verdict | `python3 -c "print(1)"` | off target |

## Handoff
- Source: `{g0}`, `{source}`, `{original}`, `{closure}`
- Scope: IV-01
- State: `reviewed`
- Evidence: `fixture`
- Next: `none`
"""
    )
    op2, iv1 = f"{source}#OP-02", f"{v4}#IV-01"
    adj = f"{adjudication}#IV-01"
    ledger_text = helper.ledger.read_text()
    rows = [
        _ledger_row(
            2, 4, "historical-reader-adjudication", {op2, iv1, adj}, set(), {adj}, g0
        )
    ]
    helper.ledger.write_text(
        ledger_text.replace(
            "\n\n## A prose section", "\n" + rows[0] + "\n\n## A prose section"
        )
    )
    helper.commit()
    i5 = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
    # The legacy shape abstains on a regressed card and carries it by an IV only;
    # the re-measured shape records the regression's real outcome beside its IV.
    impl_one_row = (
        f"| `{g0}#IMPL-1` | partial | re-measured: its declared scope changed and the observable regressed |"
        if remeasured
        else f"| `{g0}#IMPL-1` | not checked | outside the repair attempt |"
    )
    remeasured_set = f"`{g0}#IMPL-2`, `{g0}#IMPL-1`" if remeasured else f"`{g0}#IMPL-2`"
    v5 = "docs/impl-guides/first-guide-verify-report-20260101-1300.md"
    (root / i5).write_text(
        f"""# Implementation report
**Delivery round:** 5 of {bound}
**Source:** `{g0}`, `{v4}`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{g0}#IMPL-2` | implemented | remaining gap repaired |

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
**Delivery round:** 5 of {bound}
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
Independent walk found a regression of IMPL-1's observable, recorded below.

{ADMISSION_BLOCK}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
{impl_one_row}
| `{g0}#IMPL-2` | verified | independent observed repair |

## Verification chain

- Attempted set: `{g0}#IMPL-2`
- Re-measured set: {remeasured_set}

## Carried target IVs

| Finding | Card |
|---|---|
| `{iv1}` | {"holistic" if holistic else f"`{g0}#IMPL-2`"} |

## Findings
{typed}| IV-02 | Regression | medium | IMPL-1 | `src/path.py` | regressed observable | restore it |

## Handoff
- Source: `{g0}`
- Scope: `{g0}#IMPL-1`, `{g0}#IMPL-2`, IV-02, `{iv1}`
- State: `partial`
- Evidence: `fixture`
- Next: `none`
"""
    )
    iv2 = f"{v5}#IV-02"
    rows.append(
        _ledger_row(
            3,
            5,
            "verify-complete — IV replan required",
            {iv1, adj, iv2},
            {op2},
            {iv2},
            g0,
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
        (root / "docs/audits/operator-decisions-20260101-1330.md").write_text(
            f"""# Operator decision — landed

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `{adj}` | landed | operator, fixture session | the reader correction landed as a direct commit | the reader reads off target | `{commit}` | `python3 -c "print(1)"` | at target |

## Handoff
- Source: `{adjudication}`
- Scope: `{adj}`
- State: `decided`
- Evidence: `{commit}`
- Next: `none`
"""
        )
        rows.append(
            _ledger_row(
                4, 5, "operator decision — landed", {iv1, iv2}, {adj}, set(), g0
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
    g1 = "docs/impl-guides/replan-impl-guide-20260101-1400.md"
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

**Source:** `{v5}`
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
- Source: `{v5}`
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
    i6 = "docs/impl-guides/replan-impl-guide-20260101-1400-impl-report-20260101-1500.md"
    historical_result = (
        f"\n| `{g1}#IMPL-5` | implemented | record-only: correction already checked |"
        if historical_card
        else ""
    )
    historical_verified = (
        f"\n| `{g1}#IMPL-5` | verified | fresh positive reading at target; negative control off target |"
        if historical_card
        else ""
    )
    historical_card_scope = f", `{g1}#IMPL-5`" if historical_card else ""
    v6 = "docs/impl-guides/replan-impl-guide-20260101-1400-verify-report-20260101-1600.md"
    head6 = paths.get(first_pass_head or "", "none")
    (root / i6).write_text(
        f"""# Implementation report
**Delivery round:** 6 of {bound}
**Source:** `{g1}`, `{head6}`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{g1}#IMPL-3` | implemented | observable restored |
| `{g1}#IMPL-4` | implemented | gap narrowed |{historical_result}

## Handoff
- Source: `{g1}`
- Scope: `{g1}#IMPL-3`, `{g1}#IMPL-4`{historical_card_scope}
- State: `implemented`
- Evidence: `fixture`
- Next: `none`
"""
    )
    (root / v6).write_text(
        f"""# Verification
**Delivery round:** 6 of {bound}
**Source:** `{g1}`, `{i6}`, `none`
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
| `{g1}#IMPL-3` | verified | independent restored observable |
| `{g1}#IMPL-4` | partial | gap remains |{historical_verified}

## Handoff
- Source: `{g1}`
- Scope: `{g1}#IMPL-3`, `{g1}#IMPL-4`{historical_card_scope}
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
            g1,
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


class LandedTargetIVResumeTests(unittest.TestCase):
    """A committed decision closing a carried target IV before the terminal.

    Measured on asystent-2 at `972aaaa`: the operator's `landed` row for
    verification 1142's `IV-01` and O(3) recording it leaving were committed, the
    canonical reader agreed, and public resume still refused every ledger row.
    Here the same shape is built on the reduced round-12 history and driven
    through the public `observe` and `resume` commands.
    """

    DECISION = "docs/audits/operator-decisions-20260101-1200.md"

    def setUp(self) -> None:
        helper = RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root
        admission = patch.object(subject, "validate_record_bytes", return_value=[])
        admission.start()
        self.addCleanup(admission.stop)
        self.iv = f"{helper.verification}#IV-01"
        self.op = f"{helper.fixture.SOURCE}#OP-02"
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.previous = Path(scratch.name) / "open-refs-1.json"
        self.previous.write_text(json.dumps({"refs": sorted({self.op, self.iv})}))

    def decide(self, ref: str, *, path: str | None = None, **kwargs: str) -> str:
        path = path or self.DECISION
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        commit = git(self.root, "rev-parse", "HEAD")
        target.write_text(decision_report(ref, commit, **kwargs))
        return path

    def observe(self, *, target: str | None = None) -> dict[str, Any]:
        return succeeds(
            self,
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.helper.ledger),
            "--iter",
            "2",
            "--delivery-round",
            "4",
            "--phase",
            "operator decision: IV-01 closed; IMPL-2 still dirty",
            "--guide",
            self.helper.guide,
            "--target-subset",
            target or self.op,
            "--round-cost",
            "no attempt: an operator decision row",
            "--progress",
            "fixture",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(self.previous),
        )

    def append_row(self, open_set: set[str], left: set[str], target: set[str]) -> None:
        """O(2) by hand, its target subset free to differ from its O(n)."""
        row = _ledger_row(
            2, 4, "hand-written", open_set, left, set(), self.helper.guide
        )
        cells = row.split(" | ")
        cells[6] = ", ".join(f"`{ref}`" for ref in sorted(target))
        ledger = self.helper.ledger
        ledger.write_text(
            ledger.read_text().replace(
                "\n\n## A prose section",
                "\n" + " | ".join(cells) + "\n\n## A prose section",
            )
        )

    def omission_refusal(self, where: str, commit: str) -> str:
        return (
            f"round close blocked: resume: {where} omits held target IV {self.iv}, "
            f"but its decision ({self.DECISION}) was not committed by {commit}, the "
            "commit that first wrote it\n"
        )

    def public(self) -> tuple[int, str, str]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                self.helper.guide,
                "--verification",
                self.helper.verification,
                "--ledger",
                str(self.helper.ledger),
            )

    def resumed(self) -> dict[str, Any]:
        code, out, err = self.public()
        self.assertEqual((0, ""), (code, err))
        return dict(json.loads(out))

    def refused(self) -> str:
        code, out, err = self.public()
        self.assertEqual((1, ""), (code, out))
        return err

    def test_public_observe_and_resume_apply_the_decision_at_its_observation(
        self,
    ) -> None:
        self.decide(self.iv)
        self.helper.commit()
        # A decision nobody observed yet leaves the ledger behind the reader.
        self.assertEqual(
            "round close blocked: resume: O(1) cardinality/digest does not bind "
            "the reconstructed canonical set\n",
            self.refused(),
        )
        observed = self.observe()
        self.assertEqual(([self.iv], []), (observed["left"], observed["entered"]))
        self.helper.commit()
        row_commit = git(self.root, "rev-parse", "HEAD")
        result = self.resumed()
        self.assertEqual(
            (
                2,
                1,
                [],
                [f"{self.helper.guide}#IMPL-2"],
                [f"{self.helper.guide}#IMPL-1"],
            ),
            (
                result["ledger_iteration"],
                result["open_set_cardinality"],
                result["open_target_ivs"],
                result["dirty"],
                result["verified"],
            ),
        )
        # Routing: the dirty card is still repaired; nothing was refunded.
        self.assertEqual(
            (4, 50, 5, [f"{self.helper.guide}#IMPL-2"]),
            (
                result["spent_rounds"],
                result["round_bound"],
                result["next_attempt"],
                result["repair_selection"],
            ),
        )
        self.assertEqual(result["next_action"][:22], "same-guide selective r")
        from tools import round_evidence

        with patch.object(subject, "validate_record_bytes", return_value=[]):
            machine, _ = subject.resume_machine(
                root=self.root,
                guide=self.helper.guide,
                verification=self.helper.verification,
                ledger=self.helper.ledger,
            )
            repaired = round_evidence.repair_preflight(
                self.root.resolve(),
                self.helper.guide,
                self.helper.verification,
                self.helper.ledger,
                None,
                ["IMPL-2"],
            )
        self.assertEqual(machine.pointers.target_open_refs, frozenset({self.op}))
        self.assertEqual(
            {
                ref: (row.decision_report, row.decision, row.omitting_commit)
                for ref, row in machine._decision_closures.items()
            },
            {self.iv: (self.DECISION, "landed", row_commit)},
        )
        self.assertIn(self.DECISION, machine.terminal_report_inventory)
        self.assertIn(self.iv, machine.terminal_target_lineage)
        self.assertEqual(
            (True, []),
            (repaired["launch_admitted"], repaired["state"]["open_target_ivs"]),
        )

    def test_physical_root_aliases_close_the_canonical_iv(self) -> None:
        alias = self.iv.replace("docs/", "docs/plumbrule/", 1)
        path = self.decide(
            alias, path="docs/plumbrule/audits/operator-decisions-20260101-1200.md"
        )
        self.helper.commit()
        self.observe()
        self.helper.commit()
        result = self.resumed()
        self.assertEqual([], result["open_target_ivs"])
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            machine, _ = subject.resume_machine(
                root=self.root,
                guide=self.helper.guide,
                verification=self.helper.verification,
                ledger=self.helper.ledger,
            )
        self.assertEqual(
            [subject.canonical_ref(path)],
            [row.decision_report for row in machine._decision_closures.values()],
        )

    def test_an_omission_without_a_decision_still_refuses(self) -> None:
        # Dropped from O(n) too: the canonical reader still lists IV-01.
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.assertEqual(
            "round close blocked: resume: O(2) cardinality/digest does not bind "
            "the reconstructed canonical set\n",
            self.refused(),
        )
        git(self.root, "reset", "--quiet", "--hard", "HEAD~1")
        # Kept in O(n), dropped only from the target subset.
        self.append_row({self.op, self.iv}, set(), {self.op})
        self.helper.commit()
        self.assertEqual(
            "round close blocked: ledger target subset must retain every still-open "
            f"target ref; required {sorted([self.op, self.iv])!r}\n",
            self.refused(),
        )

    def test_a_decision_on_another_ref_leaves_the_target_iv_open(self) -> None:
        # OP-02's only card ran and stopped short, so its decision is admitted.
        self.decide(self.op, word="rejected")
        self.helper.commit()
        self.previous.write_text(json.dumps({"refs": sorted({self.op, self.iv})}))
        self.observe(target=self.iv)
        self.helper.commit()
        result = self.resumed()
        self.assertEqual(
            ([self.iv], 1), (result["open_target_ivs"], result["open_set_cardinality"])
        )

    def test_an_uncommitted_decision_closes_nothing(self) -> None:
        self.decide(self.iv)
        self.append_row({self.op}, {self.iv}, {self.op})
        git(self.root, "add", "--", str(self.helper.ledger))
        git(self.root, "commit", "--quiet", "--message", "row without its decision")
        self.assertEqual(
            "round close blocked: resume: a decision closure is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: "
            f"{self.DECISION}\n",
            self.refused(),
        )

    def test_any_uncommitted_lifecycle_report_refuses_the_closure(self) -> None:
        # An uncommitted report can widen what the reader admits (an abandoned
        # card, a discharge), so the closure never reads past HEAD.
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        draft = self.root / "docs/audits/draft notes.md"
        draft.write_text("# Draft\n")
        self.assertEqual(
            "round close blocked: resume: a decision closure is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: docs/audits/draft "
            "notes.md\n",
            self.refused(),
        )
        draft.unlink()
        self.assertEqual([], self.resumed()["open_target_ivs"])

    def test_a_decision_committed_after_its_row_rewrites_no_history(self) -> None:
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        row_commit = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        refusal = (
            f"round close blocked: resume: O(2) omits held target IV {self.iv}, but "
            f"its decision ({self.DECISION}) was not committed by {row_commit}, the "
            "commit that first wrote it\n"
        )
        self.assertEqual(refusal, self.refused())
        # Editing another cell of the row, moving its line with a separator git
        # does not count, or configuring blame moves none of that history.
        ledger = self.helper.ledger
        ledger.write_text(
            ledger.read_text()
            .replace(
                "# Iteration ledger — fixture", "# Iteration ledger — fixture\u2028"
            )
            .replace("| 1 | fixture |", "| 1 | fixture, edited |")
        )
        git(self.root, "config", "blame.ignoreRevsFile", ".missing-ignore-revs")
        self.helper.commit()
        self.assertEqual(refusal, self.refused())

    def test_an_invalid_decision_closes_nothing(self) -> None:
        target = self.root / self.decide(self.iv)
        target.write_text(
            target.read_text().replace(
                f"`{git(self.root, 'rev-parse', 'HEAD')}` | `python3",
                "`defaced` | `python3",
            )
        )
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        error = self.refused()
        self.assertEqual(
            (error[:35], "defaced" in error),
            ("round close blocked: observe/open: ", True),
        )

    def test_a_decision_outside_a_decision_root_closes_nothing(self) -> None:
        self.decide(
            self.iv, path="docs/impl-guides/operator-decisions-20260101-1200.md"
        )
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        error = self.refused()
        self.assertEqual(
            (error[:48], "so this section closes nothing" in error),
            ("round close blocked: observe/open: exit 1: ERROR", True),
        )

    V5 = "docs/impl-guides/first-guide-verify-report-20260101-1300.md"

    def verify_round_five(self, *, decided: bool, decide_after: bool = False) -> None:
        """Round 5 repairs IMPL-2; its verifier carries only still-open IVs."""
        helper, root, guide = self.helper, self.root, self.helper.guide
        if decided and not decide_after:
            self.decide(self.iv)
            helper.commit()
        package = "\n".join(
            line
            for line in (root / guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        impl = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
        (root / impl).write_text(
            f"""# Implementation report
**Delivery round:** 5 of 50
**Source:** `{guide}`, `{helper.verification}`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{guide}#IMPL-2` | implemented | remaining gap repaired |

## Handoff
- Source: `{guide}`
- Scope: `{guide}#IMPL-2`
- State: `implemented`
- Evidence: `fixture`
- Next: `none`
"""
        )
        (root / self.V5).write_text(
            f"""# Verification
**Delivery round:** 5 of 50
**Source:** `{guide}`, `{impl}`, `{helper.verification}`
{package}
- **Previous verification-chain head:** `{helper.verification}`

## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 5/5 |
| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |
| holistic audit | PASS | See `## Holistic audit`; completed independent walk |

## Holistic audit
Independent walk: IMPL-2 still has a gap.

{ADMISSION_BLOCK}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{guide}#IMPL-1` | not checked | outside the repair attempt |
| `{guide}#IMPL-2` | partial | gap remains |

## Verification chain

- Attempted set: `{guide}#IMPL-2`
- Re-measured set: none

## Handoff
- Source: `{guide}`
- Scope: `{guide}#IMPL-1`, `{guide}#IMPL-2`
- State: `partial`
- Evidence: `fixture`
- Next: `none`
"""
        )
        helper.commit()
        if decided and decide_after:
            self.decide(self.iv)
            helper.commit()
        row = _ledger_row(
            2, 5, "verify-complete", {self.op}, {self.iv}, set(), helper.guide
        )
        helper.ledger.write_text(
            helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        helper.commit()

    def resume_round_five(self) -> tuple[int, str, str]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                self.helper.guide,
                "--verification",
                self.V5,
                "--ledger",
                str(self.helper.ledger),
            )

    def test_a_verification_written_after_the_decision_omits_the_iv(self) -> None:
        # The operator lands IV-01 after O(1) listed it; the next repair's
        # verifier no longer carries it, and O(2) then records it leaving.
        self.verify_round_five(decided=True)
        code, out, err = self.resume_round_five()
        self.assertEqual((0, ""), (code, err))
        result = json.loads(out)
        self.assertEqual(
            (2, [], [f"{self.helper.guide}#IMPL-2"], 5),
            (
                result["ledger_iteration"],
                result["open_target_ivs"],
                result["dirty"],
                result["spent_rounds"],
            ),
        )

    def test_a_verification_omitting_an_undecided_iv_still_refuses(self) -> None:
        for decide_after, error in (
            (
                None,
                "round close blocked: resume: O(2) cardinality/digest does not bind "
                "the reconstructed canonical set\n",
            ),
            (
                True,
                f"round close blocked: resume: verification {self.V5} omits held "
                f"target IV {self.iv}, but its decision ({self.DECISION}) was not "
                "committed by {commit}, the commit that first wrote it\n",
            ),
        ):
            with self.subTest(decide_after=decide_after):
                self.setUp()
                self.verify_round_five(
                    decided=decide_after is not None, decide_after=bool(decide_after)
                )
                code, out, err = self.resume_round_five()
                added = git(
                    self.root, "log", "--format=%H", "--diff-filter=A", "--", self.V5
                )
                self.assertEqual((1, "", error.format(commit=added)), (code, out, err))

    def test_a_decision_in_an_ignored_directory_closes_nothing(self) -> None:
        (self.root / ".gitignore").write_text("docs/audits/private/\n")
        self.helper.commit()
        self.decide(self.iv, path="docs/audits/private/operator-decisions-1200.md")
        # Retain the legacy bad row as a fixture: public observe now refuses it
        # before writing, while resume must still reject old committed history.
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.assertEqual(
            "round close blocked: resume: a decision closure is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: docs/audits/private/\n",
            self.refused(),
        )

    def machine(self, verification: str | None = None, guide: str | None = None):
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return subject.resume_machine(
                root=self.root,
                guide=guide or self.helper.guide,
                verification=verification or self.helper.verification,
                ledger=self.helper.ledger,
            )[0]

    # R07: a working decision report git status cannot see is not HEAD's.
    def test_a_skip_worktree_edit_of_the_decision_closes_nothing(self) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        # `git status` cannot see either kind of hidden entry.
        for flag in ("--skip-worktree", "--assume-unchanged"):
            with self.subTest(flag=flag):
                git(self.root, "update-index", flag, self.DECISION)
                target = self.root / self.DECISION
                target.write_text(target.read_text() + "\n")
                self.assertEqual(
                    "round close blocked: resume: a decision closure is read only "
                    "from a lifecycle corpus identical to HEAD; uncommitted: "
                    f"{self.DECISION}\n",
                    self.refused(),
                )
                git(
                    self.root,
                    "update-index",
                    flag.replace("--", "--no-", 1),
                    self.DECISION,
                )
                git(self.root, "checkout", "--", self.DECISION)

    # R09: the decision must hold the same bytes at the anchor, not merely exist.
    def test_a_decision_rewritten_after_its_row_closes_nothing(self) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        row = git(self.root, "rev-parse", "HEAD")
        target = self.root / self.DECISION
        target.write_text(
            target.read_text().replace("landed as a direct commit", "landed later")
        )
        self.helper.commit()
        self.assertEqual(self.omission_refusal("O(2)", row), self.refused())

    # R26: every lifecycle root is part of the corpus, not only docs/audits.
    def test_an_uncommitted_report_under_any_lifecycle_root_refuses(self) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        for draft in (
            "docs/impl-guides/draft notes.md",
            "docs/plumbrule/audits/draft notes.md",
        ):
            with self.subTest(draft=draft):
                path = self.root / draft
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("# Draft\n")
                self.assertIn(f"uncommitted: {draft}", self.refused())
                path.unlink()

    # R20: the closure carries the admitted row's own word.
    def test_a_rejected_row_closes_with_its_own_word(self) -> None:
        self.decide(self.iv, word="rejected")
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual(
            "rejected", self.machine()._decision_closures[self.iv].decision
        )

    # R12: a renamed ledger keeps the first write of its row.
    def test_a_renamed_ledger_keeps_its_row_s_first_write(self) -> None:
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        row_commit = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        moved = self.helper.ledger.with_name("ledger-moved.md")
        git(self.root, "mv", self.helper.ledger.name, moved.name)
        self.helper.commit()
        self.helper.ledger = moved
        self.assertEqual(self.omission_refusal("O(2)", row_commit), self.refused())

    # R15 R16: a replan written after the decision leaves its IV uncarded.
    def replan_after(self, *, decide_first: bool) -> dict[str, str]:
        paths = build_replan_history(self.helper, with_replan_guide=False)
        root, g0, v5 = self.root, self.helper.guide, paths["v5"]
        iv1, iv2 = f"{paths['v4']}#IV-01", f"{v5}#IV-02"
        decision = "docs/audits/operator-decisions-20260101-1350.md"

        def decide() -> None:
            (root / decision).write_text(
                decision_report(iv1, git(root, "rev-parse", "HEAD"))
            )
            self.helper.commit()

        if decide_first:
            decide()
        package = "\n".join(
            line
            for line in (root / g0).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        g1 = "docs/impl-guides/replan-impl-guide-20260101-1400.md"
        (root / g1).write_text(
            f"""# Implementation guide — target-IV replan

**Source:** `{v5}`
{package}

## Cards

### IMPL-3: Restore the regressed observable

**Source:** `{iv2}`

#### Scope
- Files: `src/path.py`

## Execution plan

### Guide execution wave 1

- **Agent 1 — Workstream A: Product** — IMPL-3 — files: `src/path.py` — complexity: M — reasoning: high

## Handoff
- Source: `{v5}`
- Scope: `{iv2}`
- State: `planned`
- Evidence: `fixture`
- Next: `none`
"""
        )
        self.helper.commit()
        added = git(root, "rev-parse", "HEAD")
        if not decide_first:
            decide()
        row = _ledger_row(5, 5, "replan — IV-01 decided", {iv2}, {iv1}, set(), g1)
        self.helper.ledger.write_text(
            self.helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        self.helper.commit()
        return {"g1": g1, "v5": v5, "iv1": iv1, "added": added, "decision": decision}

    def test_a_replan_written_after_the_decision_resumes(self) -> None:
        paths = self.replan_after(decide_first=True)
        machine = self.machine(paths["v5"], paths["g1"])
        row = machine._decision_closures[paths["iv1"]]
        self.assertEqual(
            (row.decision_report, row.omitting_commit),
            (paths["decision"], paths["added"]),
        )

    def test_a_replan_written_before_the_decision_refuses(self) -> None:
        paths = self.replan_after(decide_first=False)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            f"target-IV replan {paths['g1']} omits held target IV .*not committed "
            f"by {paths['added']}",
        ):
            self.machine(paths["v5"], paths["g1"])

    # R31: an edit of the verification after the decision does not move its write.
    def test_an_edit_after_the_decision_keeps_the_verification_s_first_write(self):
        self.verify_round_five(decided=True, decide_after=True)
        added = git(self.root, "log", "--format=%H", "--diff-filter=A", "--", self.V5)
        target = self.root / self.V5
        target.write_text(target.read_text() + "\n")
        self.helper.commit()
        code, out, err = self.resume_round_five()
        self.assertEqual(1, code, out)
        self.assertEqual(self.omission_refusal(f"verification {self.V5}", added), err)

    # R28: a stale carry is not a closure at the verification; the row is.
    def test_a_verification_still_carrying_a_decided_iv_closes_it_at_its_row(self):
        v4 = self.root / self.helper.verification
        v4.write_text(
            v4.read_text().replace(
                "| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
                "| IV-01 | IMPL-2 | medium | rejected measurement |",
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                "| IV-01 | DoD gap | medium | IMPL-2 | `src/path.py` | rejected measurement | repair it |",
            )
        )
        self.helper.commit()
        self.verify_round_five(decided=True)
        git(self.root, "reset", "--quiet", "HEAD~2")
        guide = self.helper.guide
        target = self.root / self.V5
        target.write_text(
            target.read_text()
            .replace(
                "## Handoff",
                f"## Carried target IVs\n\n| Finding | Card |\n|---|---|\n"
                f"| `{self.iv}` | `{guide}#IMPL-2` |\n\n## Handoff",
                1,
            )
            .replace(
                f"- Scope: `{guide}#IMPL-1`, `{guide}#IMPL-2`\n",
                f"- Scope: `{guide}#IMPL-1`, `{guide}#IMPL-2`, `{self.iv}`\n",
            )
        )
        git(self.root, "add", "docs")
        git(self.root, "commit", "--quiet", "-m", "verification")
        self.helper.commit()
        code, out, err = self.resume_round_five()
        self.assertEqual((0, ""), (code, err))

    # R10: a row rewritten to omit the IV keeps its first write as its anchor.
    def test_a_row_rewritten_after_the_decision_keeps_its_first_write(self) -> None:
        self.append_row({self.op, self.iv}, set(), {self.op, self.iv})
        self.helper.commit()
        first = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        ledger = self.helper.ledger
        lines = ledger.read_text().splitlines(keepends=True)
        ledger.write_text(
            "".join(line for line in lines if not line.startswith("| 2 |"))
        )
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.assertEqual(self.omission_refusal("O(2)", first), self.refused())

    def test_a_ledger_copied_from_another_keeps_its_own_rows(self) -> None:
        old = self.helper.ledger
        copied = old.with_name("cycle-ledger.md")
        copied.write_text(old.read_text())
        git(self.root, "add", copied.name)
        git(self.root, "commit", "--quiet", "-m", "successor ledger")
        self.helper.ledger = copied
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual([], self.resumed()["open_target_ivs"])

    def test_a_verification_a_merge_brings_in_has_its_first_write(self) -> None:
        # The merge itself adds the report (resolved into it), so only the
        # merge's own diff against its first parent shows where it was written.
        self.verify_round_five(decided=True)
        impl = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
        written = {path: (self.root / path).read_text() for path in (impl, self.V5)}
        git(self.root, "reset", "--quiet", "--hard", "HEAD~2")
        git(self.root, "checkout", "--quiet", "-b", "side")
        (self.root / "side.txt").write_text("side\n")
        self.helper.commit()
        git(self.root, "checkout", "--quiet", "-")
        git(self.root, "merge", "--quiet", "--no-ff", "--no-commit", "side")
        for path, text in written.items():
            (self.root / path).write_text(text)
        git(self.root, "add", "--all")
        git(self.root, "commit", "--quiet", "-m", "merge the round-5 verification")
        row = _ledger_row(
            2, 5, "verify-complete", {self.op}, {self.iv}, set(), self.helper.guide
        )
        self.helper.ledger.write_text(
            self.helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        self.helper.commit()
        code, out, err = self.resume_round_five()
        self.assertEqual((0, ""), (code, err))
        self.assertEqual([], json.loads(out)["open_target_ivs"])

    def test_a_shallow_clone_admits_no_closure(self) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        # Deep enough to hold the decision's delivery commit, still shallow.
        shallow = Path(tempfile.mkdtemp(dir=self.root.parent)) / "shallow"
        self.addCleanup(shutil.rmtree, shallow.parent)
        git(
            self.root.parent,
            "clone",
            "--quiet",
            "--depth",
            "3",
            f"file://{self.root}",
            str(shallow),
        )
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "resume",
                "--root",
                str(shallow),
                "--guide",
                self.helper.guide,
                "--verification",
                self.helper.verification,
                "--ledger",
                str(shallow / self.helper.ledger.name),
            )
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: resume: a decision closure reads first "
                "writes from the whole history; this clone is shallow\n",
            ),
            (code, out, err),
        )

    def test_a_ledger_moved_with_an_edit_admits_no_closure(self) -> None:
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.decide(self.iv)
        self.helper.commit()
        ledger = self.helper.ledger
        moved = ledger.with_name("ledger-moved.md")
        git(self.root, "mv", ledger.name, moved.name)
        moved.write_text(moved.read_text() + "\nA note added with the move.\n")
        self.helper.commit()
        move = git(self.root, "rev-parse", "HEAD")
        self.helper.ledger = moved
        self.assertEqual(
            f"round close blocked: resume: {moved.name} was moved from {ledger.name} "
            f"with an edit in {move}; its first write cannot be read, so no "
            "decision closure is admitted\n",
            self.refused(),
        )

    def test_a_row_first_written_in_an_unreadable_ledger_keeps_that_write(self) -> None:
        ledger = self.helper.ledger
        text = ledger.read_text()
        ledger.write_text(text.replace("| Iter |", "| Iteration |", 1))
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        first = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        ledger.write_text(ledger.read_text().replace("| Iteration |", "| Iter |", 1))
        self.helper.commit()
        self.assertEqual(self.omission_refusal("O(2)", first), self.refused())

    def test_a_non_ascii_ledger_path_keeps_its_history(self) -> None:
        ledger = self.helper.ledger
        moved = ledger.with_name("ledger-żółw.md")
        git(self.root, "mv", ledger.name, moved.name)
        self.helper.commit()
        self.helper.ledger = moved
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual([], self.resumed()["open_target_ivs"])

    def test_the_history_before_the_decision_keeps_its_open_iv(self) -> None:
        before = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual([], self.resumed()["open_target_ivs"])
        git(self.root, "checkout", "--quiet", before)
        historical = self.resumed()
        self.assertEqual(
            (1, [self.iv]),
            (historical["ledger_iteration"], historical["open_target_ivs"]),
        )


class PrunedWriterResumeTests(unittest.TestCase):
    """Resume reads a committed chain whose writer commits no clone carries.

    ``RoundCloseResumeTests`` publishes its verification report in one commit.
    Here that report carries a real admission of two writers integrated by
    cherry-pick, whose own commits are then pruned from this fixture repository
    only: the state of every fresh clone of the chain.
    """

    PLACEHOLDER = (
        b'{"fixture": "independence validation is isolated in these chain tests"}'
    )
    WRITERS = (("writer-a", "src/a.py"), ("writer-b", "src/b.py"))

    def setUp(self) -> None:
        helper = RoundCloseResumeTests()
        publish = helper.commit

        def admit_then_publish() -> None:
            helper.commit = publish  # type: ignore[method-assign]
            self.admit(helper.root, helper.root / helper.verification)
            publish()

        helper.commit = admit_then_publish  # type: ignore[method-assign]
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    @staticmethod
    def receipt(
        root: Path, owner: str, paths: list[str], base: str, head: str, status: str
    ) -> dict[str, object]:
        return collect_receipts(
            [{"owner": owner, "cards": [], "owned_paths": paths}],
            base,
            "isolated",
            [
                {
                    "owner": owner,
                    "final_head": head,
                    "actual_changed_paths": paths,
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "collector_status": status,
                }
            ],
            paths,
            root=root,
        )[0]

    def admit(self, root: Path, verification: Path) -> None:
        """Two isolated writers, their cherry-picks, and the report's admission."""
        base = git(root, "rev-parse", "HEAD")
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.writers: dict[str, tuple[str, Path]] = {}
        receipts = []
        for owner, path in self.WRITERS:
            worktree = Path(scratch.name) / owner
            git(
                root,
                "worktree",
                "add",
                "-q",
                "-b",
                f"throwaway/{owner}",
                str(worktree),
                base,
            )
            (worktree / path).parent.mkdir(parents=True, exist_ok=True)
            (worktree / path).write_text(f"{owner.replace('-', '_')} = 1\n")
            git(worktree, "add", path)
            git(worktree, "commit", "-qm", owner)
            head = git(worktree, "rev-parse", "HEAD")
            self.writers[owner] = (head, worktree)
            receipts.append(self.receipt(root, owner, [path], base, head, "normal"))
        for head, _ in self.writers.values():
            # A distinct committer keeps the integrated commit distinct from the
            # writer's, even when both land in the same second on the same parent.
            git(root, "-c", "user.name=Integrator", "cherry-pick", head)
        admitted = git(root, "rev-parse", "HEAD")
        owner = "orchestrator:integration"
        receipts.append(self.receipt(root, owner, [], admitted, admitted, "no-op"))
        rows = sorted(receipts, key=lambda receipt: str(receipt["owner"]))
        record = {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": "2026-01-01T02:00:00Z",
            "verifier_resolved_model": "fixture",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture",
                "accepted_effort": "high",
                "admitted_writer_owners": [str(row["owner"]) for row in rows],
                "execution_owner": "prior-independent",
                "verdict_owner": "prior-independent",
                "expected_base": admitted,
                "issued_at": "2026-01-01T02:00:00Z",
                "no_history_run_id": "prior-independent",
            },
            "admitted_writer_rows": [
                {
                    "owner": row["owner"],
                    "final_head": row["final_head"],
                    "joined_at": "2026-01-01T01:00:00Z",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "terminal_receipt": row,
                }
                for row in rows
            ],
        }
        self.payload = canonical_json(record) + "\n"
        verification.write_bytes(
            verification.read_bytes().replace(
                self.PLACEHOLDER, canonical_json(record).encode("utf-8")
            )
        )

    def present(self, commit: str) -> bool:
        return (
            subprocess.run(
                ["git", "-C", str(self.root), "cat-file", "-e", f"{commit}^{{commit}}"],
                capture_output=True,
                check=False,
            ).returncode
            == 0
        )

    def prune(self) -> None:
        """Drop the writers' worktrees, branches and reflogs, then collect them."""
        for owner, (_, worktree) in self.writers.items():
            git(self.root, "worktree", "remove", "--force", str(worktree))
            git(self.root, "branch", "-D", f"throwaway/{owner}")
        git(self.root, "reflog", "expire", "--expire=now", "--all")
        git(self.root, "gc", "-q", "--prune=now")
        self.assertEqual(
            [self.present(head) for head, _ in self.writers.values()], [False, False]
        )

    def resume(self) -> tuple[Any, dict[str, Any]]:
        return subject.resume_machine(
            root=self.root,
            guide=self.helper.guide,
            verification=self.helper.verification,
            ledger=self.helper.ledger,
        )

    def test_resume_reads_a_committed_admission_whose_writers_are_pruned(
        self,
    ) -> None:
        _, before = self.resume()
        self.prune()
        self.assertEqual(
            subject.validate_record_bytes(self.payload, root=self.root),
            ["writer 'writer-a' provenance commit is unreadable"],
        )
        _, after = self.resume()
        self.assertEqual(after, before)
        self.assertEqual(after["dirty"], [f"{self.helper.guide}#IMPL-2"])

    def test_a_link_rewritten_at_its_own_path_is_read_strictly(self) -> None:
        self.prune()
        report = self.root / self.helper.verification
        report.write_bytes(report.read_bytes() + b"\n")
        self.helper.commit()
        with self.assertRaises(subject.RoundCloseError) as caught:
            self.resume()
        self.assertEqual(
            str(caught.exception),
            "resume: writer 'writer-a' provenance commit is unreadable; "
            "committed-report context not established: "
            f"{self.helper.verification} changed after the commit that added it",
        )


class RoundCloseReplanResumeTests(unittest.TestCase):
    """Public resume across an authorized target-IV replan (Asystent rounds 17 → 18)."""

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

    def public(self, guide: str, verification: str) -> tuple[int, str, str]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                guide,
                "--verification",
                verification,
                "--ledger",
                str(self.helper.ledger),
            )

    def test_holistic_original_ref_survives_repair_carry_and_public_replan(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, holistic=True)
        code, out, err = self.public(paths["g1"], paths["v6"])
        self.assertEqual(code, 0, err)
        result = json.loads(out)
        original = f"{paths['v4']}#IV-01"
        self.assertEqual(result["spent_rounds"], 6)
        self.assertEqual(result["round_bound"], 6)
        self.assertEqual(result["budget_state"], "exhausted")
        self.assertEqual(result["dirty"], [f"{paths['g1']}#IMPL-4"])
        self.assertEqual(result["open_set_cardinality"], 1)
        self.assertEqual(result["open_set_digest"], subject.open_set_digest([original]))
        self.assertIsNone(result["next_attempt"])

    def test_public_resume_follows_the_replan_and_keeps_cost_and_bound(self) -> None:
        paths = build_replan_history(self.helper)
        code, out, err = self.public(paths["g1"], paths["v6"])
        self.assertEqual(0, code, err)
        result = json.loads(out)
        self.assertEqual(
            (3, 3, 6, 6, None, "exhausted"),
            tuple(
                result[key]
                for key in (
                    "historical_rounds",
                    "completed_current_rounds",
                    "spent_rounds",
                    "round_bound",
                    "next_attempt",
                    "budget_state",
                )
            ),
        )
        self.assertEqual(
            "BOUND: no further attempt without an operator-approved budget",
            result["next_action"],
        )
        self.assertEqual([f"{paths['g1']}#IMPL-4"], result["dirty"])
        # A spent bound keeps the admitted selection as data but publishes no
        # command beside `next_attempt: null`: admission would refuse it (BOUND).
        self.assertEqual(
            ([f"{paths['g1']}#IMPL-4"], None),
            (result["repair_selection"], result["repair_invocation"]),
        )
        self.assertEqual([f"{paths['g1']}#IMPL-3"], result["verified"])
        self.assertEqual(paths["v6"], result["verification_head"])
        self.assertEqual(
            [
                {
                    "guide": paths["g0"],
                    "source_verification": None,
                    "head": paths["v5"],
                    "rounds": [4, 5],
                },
                {
                    "guide": paths["g1"],
                    "source_verification": paths["v5"],
                    "head": paths["v6"],
                    "rounds": [6],
                },
            ],
            result["guide_chain"],
        )
        self.assertEqual(5, result["ledger_iteration"])
        self.assertEqual({"OP": 0, "IV": 1, "EFF": 0}, result["open_counts"])
        self.assertEqual(
            subject.open_set_digest([f"{paths['v4']}#IV-01"]), result["open_set_digest"]
        )
        self.assertFalse(result["launch_admitted"])
        # Replaying the same committed bytes changes nothing: no cost or effect twice.
        self.assertEqual((0, out, err), self.public(paths["g1"], paths["v6"]))

    def test_the_bound_stop_is_reachable_and_admits_no_further_attempt(self) -> None:
        paths = build_replan_history(self.helper)
        machine, result = self.resume(paths["g1"], paths["v6"])
        contract = subject._phase_contract()
        self.assertEqual(paths["g1"], machine.pointers.current_guide)
        self.assertEqual(paths["g0"], machine.terminal_package_context.entry_guide)
        blocked = machine.begin_implementation_attempt(
            guide=paths["g1"], attempted_cards=frozenset(result["dirty"])
        )
        self.assertIsNotNone(blocked)
        self.assertIs(contract.Phase.BLOCKED, machine.phase)
        self.assertIs(contract.StopReason.BOUND, blocked.stop_reason)
        self.assertEqual(
            frozenset({f"{paths['v4']}#IV-01"}), blocked.unresolved_target_refs
        )

    def test_admission_only_resume_publicly_admits_the_replan_s_first_attempt(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        machine, result = self.resume(paths["g1"], paths["v5"])
        self.assertEqual(
            ("implement", 5, 6, 6),
            (
                result["phase"],
                result["spent_rounds"],
                result["round_bound"],
                result["next_attempt"],
            ),
        )
        self.assertEqual([], result["guide_chain"][-1]["rounds"])
        self.assertIsNone(result["verification_head"])
        with self.assertRaisesRegex(Exception, "repair selection"):
            machine.begin_implementation_attempt(
                guide=paths["g1"], attempted_cards=frozenset({f"{paths['g1']}#IMPL-3"})
            )
        self.assertIsNone(
            machine.begin_implementation_attempt(
                guide=paths["g1"],
                attempted_cards=frozenset(
                    {f"{paths['g1']}#IMPL-3", f"{paths['g1']}#IMPL-4"}
                ),
            )
        )
        self.assertEqual(
            6, machine.pointers.pending_implementation_attempt.delivery_round
        )

    def test_admission_only_resume_refuses_once_the_replan_has_an_attempt(self) -> None:
        paths = build_replan_history(self.helper)
        with self.assertRaisesRegex(
            subject.RoundCloseError, "first attempt .* is committed"
        ):
            self.resume(paths["g1"], paths["v5"])

    def test_the_predecessor_head_alone_is_stale_once_the_ledger_moved_on(self) -> None:
        paths = build_replan_history(self.helper)
        with self.assertRaisesRegex(
            subject.RoundCloseError, "already starts the replan guide"
        ):
            self.resume(paths["g0"], paths["v5"])

    def test_without_the_operator_decision_the_mixed_replan_is_refused(self) -> None:
        paths = build_replan_history(self.helper, decision=False)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "target-IV replan .*card exactly the open historical adjudication IVs",
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_a_replan_guide_that_drops_a_carried_iv_is_refused(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        guide = self.root / paths["g1"]
        text = guide.read_text()
        dropped = (
            text[: text.index("### IMPL-4")] + text[text.index("## Execution plan") :]
        )
        guide.write_text(
            dropped.replace(
                f"- Scope: `{paths['v5']}#IV-02`, `{paths['v4']}#IV-01`",
                f"- Scope: `{paths['v5']}#IV-02`",
            ).replace("IMPL-3, IMPL-4", "IMPL-3")
        )
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, "resume: target-IV replan .*cover every"
        ):
            self.resume(paths["g1"], paths["v5"])

    def test_contradictory_ledger_guide_runs_are_refused(self) -> None:
        paths = build_replan_history(self.helper)
        text = self.helper.ledger.read_text()
        lines = [
            line.replace(f"`{paths['g0']}`", "`docs/impl-guides/elsewhere.md`")
            if line.startswith("| 3 |")
            else line
            for line in text.splitlines()
        ]
        self.helper.ledger.write_text("\n".join(lines) + "\n")
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, r"O\(3\) Current guide contradicts"
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_a_second_guide_from_the_same_head_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        rival = "docs/impl-guides/rival-impl-guide-20260101-1401.md"
        (self.root / rival).write_text((self.root / paths["g1"]).read_text())
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, "starts more than one guide"
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_a_later_attempt_on_the_replaced_guide_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        later = "docs/impl-guides/first-guide-impl-report-20260101-1700.md"
        (self.root / later).write_text(
            (self.root / paths["i5"])
            .read_text()
            .replace(
                f"**Source:** `{paths['g0']}`, `{paths['v4']}`",
                f"**Source:** `{paths['g0']}`, `{paths['v5']}`",
            )
        )
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, "later attempt on its own guide"
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_history_from_another_cycle_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        v5 = self.root / paths["v5"]
        v5.write_text(
            v5.read_text().replace(
                "**Start profile:** default", "**Start profile:** promoted"
            )
        )
        self.helper.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "another Goal package"):
            self.resume(paths["g1"], paths["v6"])

    def test_an_incomplete_round_sequence_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        text = self.helper.ledger.read_text()
        self.helper.ledger.write_text(text.replace("| 5 | 6 |", "| 5 | 7 |"))
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(
            goal.read_text().replace("**Round bound:** 6", "**Round bound:** 7")
        )
        self.helper.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "do not cover ledger"):
            self.resume(paths["g1"], paths["v6"])

    def test_a_historical_iv_is_carded_by_the_replan_and_closed_without_a_decision(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, historical_card=True)
        historical = (
            paths["adjudication"],
            paths["original"],
            paths["closure"],
            self.helper.fixture.SOURCE,
        )
        committed = {
            path: git(self.root, "log", "--format=%H", "--", path).splitlines()
            for path in historical
        }
        code, out, err = self.public(paths["g1"], paths["v6"])
        self.assertEqual(0, code, err)
        result = json.loads(out)
        self.assertEqual(
            (6, 6, None),
            (result["spent_rounds"], result["round_bound"], result["next_attempt"]),
        )
        self.assertEqual(
            [f"{paths['g1']}#IMPL-3", f"{paths['g1']}#IMPL-5"], result["verified"]
        )
        self.assertEqual([f"{paths['g1']}#IMPL-4"], result["dirty"])
        # The adjudication IV closed through its own card's verification, beside the
        # other current IVs, and every other obligation is still open.
        self.assertEqual(
            subject.open_set_digest([f"{paths['v4']}#IV-01"]), result["open_set_digest"]
        )
        closing = {
            cells[3].strip("`"): cells[4]
            for line in subject._guard_output(self.root, "closed").splitlines()
            if line.startswith("| ")
            and len(cells := [cell.strip() for cell in line.strip("|").split("|")]) == 5
        }
        self.assertEqual(paths["v6"], closing[f"{paths['adjudication']}#IV-01"])
        # The original requirement keeps its own earlier closure.
        self.assertEqual(
            paths["closure"], closing[f"{self.helper.fixture.SOURCE}#OP-03"]
        )
        self.assertEqual(
            [], list((self.root / "docs/audits").glob("operator-decisions-*.md"))
        )
        for path in historical:
            # Original requirement, earlier closure and adjudication are never rewritten.
            self.assertEqual(
                committed[path],
                git(self.root, "log", "--format=%H", "--", path).splitlines(),
            )
            self.assertEqual(
                1 if path != self.helper.fixture.SOURCE else len(committed[path]),
                len(committed[path]),
            )

    def test_a_historical_card_that_also_sources_another_iv_is_refused(self) -> None:
        paths = build_replan_history(
            self.helper, historical_card=True, through_round_six=False
        )
        guide = self.root / paths["g1"]
        guide.write_text(
            guide.read_text().replace(
                f"**Source:** `{paths['adjudication']}#IV-01`",
                f"**Source:** `{paths['adjudication']}#IV-01`, `{paths['v4']}#IV-01`",
            )
        )
        self.helper.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "must name only that IV"):
            self.resume(paths["g1"], paths["v5"])

    def test_a_measured_regression_keeps_its_real_outcome_and_its_iv(self) -> None:
        paths = build_replan_history(
            self.helper, remeasured=True, with_replan_guide=False
        )
        machine, result = self.resume(paths["g0"], paths["v5"])
        contract = subject._phase_contract()
        self.assertIs(
            contract.CardOutcome.PARTIAL,
            machine.latest_measured_outcomes[f"{paths['g0']}#IMPL-1"],
        )
        self.assertEqual(
            [f"{paths['g0']}#IMPL-1", f"{paths['g0']}#IMPL-2"], result["verified"]
        )
        self.assertEqual(
            [f"{paths['v4']}#IV-01", f"{paths['v5']}#IV-02"], result["open_target_ivs"]
        )
        self.assertEqual(
            "target-IV replan required: admit a new guide sourcing this verification head",
            result["next_action"],
        )

    def test_an_undeclared_re_measurement_is_refused_before_publication(
        self,
    ) -> None:
        paths = build_replan_history(
            self.helper, remeasured=True, with_replan_guide=False
        )
        text = (self.root / paths["v5"]).read_text()
        undeclared = text.replace(
            f"- Re-measured set: `{paths['g0']}#IMPL-2`, `{paths['g0']}#IMPL-1`",
            f"- Re-measured set: `{paths['g0']}#IMPL-2`",
        )
        errors = report_preflight.draft_errors(
            undeclared, artifact_path=paths["v5"], role="verification"
        )
        self.assertEqual(
            [
                "a card measured outside the attempted set must be listed by exact "
                f"ref in `Re-measured set`: {paths['g0']}#IMPL-1"
            ],
            [error for error in errors if "Re-measured set" in error],
        )
        declared = report_preflight.draft_errors(
            text, artifact_path=paths["v5"], role="verification"
        )
        self.assertEqual(
            [],
            [error for error in declared if "Re-measured set" in error],
        )

    def test_a_replan_after_a_replayed_stall_is_refused(self) -> None:
        # Round 5 ends with two observations that leave nothing: the stall ends
        # the cycle before the target-IV replan that follows it in the history.
        paths = build_replan_history(self.helper)
        v4, v5 = paths["v4"], paths["v5"]
        still_open = {f"{v4}#IV-01", f"{v5}#IV-02"}
        ledger = self.helper.ledger
        text = ledger.read_text().replace(
            "| 5 | 6 | verify-complete — BOUND", "| 7 | 6 | verify-complete — BOUND"
        )
        head, marker, rest = text.partition("\n| 4 | 5 | operator decision")
        row, newline, tail = rest.partition("\n")
        quiet = "\n".join(
            _ledger_row(number, 5, "quiet", still_open, set(), set(), paths["g0"])
            for number in (5, 6)
        )
        ledger.write_text(head + marker + row + "\n" + quiet + newline + tail)
        self.helper.commit()
        code, out, err = self.public(paths["g1"], paths["v6"])
        self.assertEqual((1, ""), (code, out))
        self.assertEqual(
            f"round close blocked: resume: target-IV replan {paths['g1']} follows the "
            "terminal stall stop; history after a stop is contradictory\n",
            err,
        )

    def test_a_delivery_round_after_a_replayed_stall_is_refused(self) -> None:
        # O(2) and a new O(3) of round 4 leave nothing: the stall ends the cycle
        # there, so the committed round 5 is contradictory history, not a repair.
        paths = build_replan_history(self.helper, with_replan_guide=False)
        g0, v4 = paths["g0"], paths["v4"]
        source = self.helper.fixture.SOURCE
        still_open = {
            f"{source}#OP-02",
            f"{v4}#IV-01",
            f"{paths['adjudication']}#IV-01",
        }
        ledger = self.helper.ledger
        text = (
            ledger.read_text()
            .replace("| 4 | 5 | operator decision", "| 5 | 5 | operator decision")
            .replace("| 3 | 5 | verify-complete", "| 4 | 5 | verify-complete")
        )
        head, marker, rest = text.partition(
            "\n| 2 | 4 | historical-reader-adjudication"
        )
        row, newline, tail = rest.partition("\n")
        stall = _ledger_row(3, 4, "verify-complete", still_open, set(), set(), g0)
        ledger.write_text(head + marker + row + "\n" + stall + newline + tail)
        self.helper.commit()
        code, out, err = self.public(g0, paths["v5"])
        self.assertEqual((1, ""), (code, out))
        self.assertEqual(
            "round close blocked: resume: delivery round 5 follows the terminal stall "
            "stop; history after a stop is contradictory\n",
            err,
        )

    def test_a_legacy_declared_but_abstained_card_still_resumes(self) -> None:
        # The old template listed scope-changed cards whose rows stayed
        # `not checked`; declaration without a measured row re-measures nothing.
        paths = build_replan_history(self.helper, with_replan_guide=False)
        v5 = self.root / paths["v5"]
        v5.write_text(
            v5.read_text().replace(
                f"- Re-measured set: `{paths['g0']}#IMPL-2`",
                f"- Re-measured set: `{paths['g0']}#IMPL-2`, `{paths['g0']}#IMPL-1`",
            )
        )
        self.helper.commit()
        _, result = self.resume(paths["g0"], paths["v5"])
        self.assertEqual((5, 6), (result["spent_rounds"], result["next_attempt"]))

    def test_the_replaced_head_is_refused_and_names_its_replan_guide(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            f"already starts the replan guide {paths['g1']}; resume from that guide",
        ):
            self.resume(paths["g0"], paths["v5"])

    def test_an_open_historical_iv_is_shown_and_routes_to_a_replan(self) -> None:
        paths = build_replan_history(
            self.helper, decision=False, with_replan_guide=False
        )
        _, result = self.resume(paths["g0"], paths["v5"])
        self.assertEqual(
            [f"{paths['adjudication']}#IV-01"], result["open_historical_ivs"]
        )
        self.assertEqual(
            "target-IV replan required: admit a new guide sourcing this verification head",
            result["next_action"],
        )

    def test_the_same_guide_history_still_resumes_unchanged(self) -> None:
        machine, result = self.resume(self.helper.guide, self.helper.verification)
        self.assertEqual(
            [
                {
                    "guide": self.helper.guide,
                    "source_verification": None,
                    "head": self.helper.verification,
                    "rounds": [4],
                }
            ],
            result["guide_chain"],
        )
        self.assertEqual((4, 5), (result["spent_rounds"], result["next_attempt"]))


class InitialContinuationTests(GitFixture):
    """Real Git grant/reservation history keeps one unverified delivery attempt."""

    GUIDE = "docs/impl-guides/initial-impl-guide-20261001-0800.md"
    OLD = "docs/impl-guides/initial-impl-report-20261001-0900.md"
    NEW = "docs/impl-guides/initial-impl-report-20261001-1000.md"
    CHECK = "docs/impl-guides/initial-verify-report-20261001-1100.md"

    def setUp(self) -> None:
        super().setUp()
        self.root = self.root.resolve()
        from tools import inner_redispatch

        self.budget = inner_redispatch
        (self.root / "docs/impl-guides").mkdir(parents=True)
        (self.root / "docs/audits").mkdir(parents=True)
        self.package = (
            "**Goal doc:** `docs/impl-guides/goal.md`\n"
            f"**First guide:** `{self.GUIDE}`\n"
            "**Parent cycle:** `docs/impl-guides/cycle.md`\n"
            "**Severity floor:** medium\n**Start profile:** default\n"
        )
        (self.root / "docs/audits/review.md").write_text(
            REPORT.format(name="review.md")
        )
        (self.root / self.GUIDE).write_text(
            "# Guide\n**Source:** `docs/audits/review.md`\n"
            + self.package
            + "\n### IMPL-1: Repair\n**Source:** `docs/audits/review.md#OP-01`\n"
            "**Wave:** 1\n\n## Execution plan\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: repair** — IMPL-1 — files: `src/a.py` — complexity: M — reasoning: high\n"
            "\n## Handoff\n- Source: `docs/audits/review.md`\n"
            "- Scope: `docs/audits/review.md#OP-01`\n- State: `planned`\n"
            "- Evidence: `fixture`\n- Next: `none`\n"
        )
        for name in ("goal", "cycle"):
            (self.root / f"docs/impl-guides/{name}.md").write_text(
                f"# {name}\n"
                + self.package
                + "**Source reports:** `docs/audits/review.md`\n**Round bound:** 5\n"
            )
        self.ledger = self.root / "ledger.md"
        self.ledger.write_text(
            "# Iteration ledger\n**Cycle plan:** `docs/impl-guides/cycle.md`\n"
        )
        self.commit("package")
        self.reserve(0)
        self.reserve(1)
        self.ledger.write_text(
            self.ledger.read_text().replace(
                self.budget.HEADING,
                "| Iter | Delivery round | Phase | Current guide |\n"
                f"|---|---|---|---|\n| 1 | 1 | implementation | `{self.GUIDE}` |\n\n"
                + self.budget.HEADING,
            )
        )
        self.old_result = self.commit("failed implementation")
        (self.root / self.OLD).write_text(self.report(self.old_result, failed=True))
        self.old_commit = self.commit("failed report")

    def reserve(self, cycle: int) -> None:
        self.budget.admit(
            root=self.root,
            guide=self.root / self.GUIDE,
            wave=1,
            agents=("Agent 1",),
            reserve=True,
            request={
                "record": "ledger.md",
                "feedback": "initial",
                "kind": "planned" if cycle == 0 else "repair",
                "cycle": cycle,
                "dispatch": f"dispatch-{cycle}",
            },
        )

    def report(self, result: str, *, failed: bool = False) -> str:
        outcome = "failed" if failed else "implemented"
        text = (
            f"# Implementation\n**Delivery round:** 1 of 5\n"
            f"**Source:** `{self.GUIDE}`, `none`\n"
            + self.package
            + f"\n## Summary\n- **Source guide:** `{self.GUIDE}`\n"
            "- **Previous verification-chain head:** none\n"
            f"- **Attempted card subset:** `{self.GUIDE}#IMPL-1`\n"
            f"- **Result commit:** `{result}`\n\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.GUIDE}#IMPL-1` | {outcome} | actual result `{result}` |\n"
            f"\n## Handoff\n- Source: `{self.GUIDE}`\n"
            f"- Scope: `{self.GUIDE}#IMPL-1`\n- State: `{outcome}`\n"
            f"- Evidence: `{result}`\n- Next: `none`\n"
        )
        if not failed:
            text += f"\n## Superseded report\n\nThis report supersedes `{self.OLD}` for the same delivery round and attempted card subset.\n"
        return text

    def grant(self, *, commit: bool = True, reserve: bool = True) -> str:
        native = self.directory / "native.jsonl"
        native.write_text(
            json.dumps({"type": "session_meta", "payload": {"id": "fixture-parent"}})
            + "\n"
            + json.dumps(
                {
                    "type": "response_item",
                    "payload": {
                        "id": "user-grant",
                        "type": "message",
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": "Add two internal repair cycles and continue.",
                            }
                        ],
                    },
                }
            )
            + "\n"
        )
        self.budget.amend(
            root=self.root,
            guide=self.root / self.GUIDE,
            request={
                "record": "ledger.md",
                "feedback": "initial",
                "additional": 2,
                "report": f"{self.OLD}@{self.old_commit}",
                "native": str(native),
                "message": "user-grant",
            },
        )
        if commit:
            self.commit("operator amendment")
            if reserve:
                self.reserve(2)
                self.commit("reserve continuation before writing")
        return git(self.root, "rev-parse", "HEAD")

    def continued(self) -> str:
        self.grant()
        (self.root / "src/a.py").write_text("repaired\n")
        self.result = self.commit("continued implementation")
        return self.report(self.result)

    def errors(self, text: str) -> list[str]:
        return report_preflight.chain_head_errors(
            text, root=self.root, artifact_path=self.NEW
        )

    def verify(self) -> None:
        (self.root / self.CHECK).write_text(
            f"# Verification\n**Delivery round:** 1 of 5\n"
            f"**Source:** `{self.GUIDE}`, `{self.NEW}`, `none`\n"
            + self.package
            + "**Previous verification-chain head:** none\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.GUIDE}#IMPL-1` | verified | independent reading |\n"
            f"\n## Handoff\n- Source: `{self.GUIDE}`, `{self.NEW}`, `none`\n"
            f"- Scope: `{self.GUIDE}#IMPL-1`\n- State: `verified`\n"
            "- Evidence: `fixture`\n- Next: `none`\n"
        )
        self.commit("independent verification")

    def test_public_preflight_progress_and_resume_reader_keep_one_attempt(self) -> None:
        text = self.continued()
        draft = self.directory / "draft.md"
        draft.write_text(text)
        code, out, err = drive(
            "preflight",
            "--root",
            str(self.root),
            "--draft",
            str(draft),
            "--artifact-path",
            self.NEW,
            "--role",
            "implementation",
        )
        self.assertEqual(code, 0, out + err)
        (self.root / self.NEW).write_text(text)
        self.commit("continued report")
        before = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual(
            next(row for row in before["rows"] if row["level"] == "repair round")["of"],
            "1",
        )
        self.verify()
        self.assertEqual(self.errors(text), [])
        self.assertEqual(
            subject._attempt_report(
                self.root, self.NEW, guide_id=self.GUIDE, previous=None
            ),
            (self.NEW, text),
        )
        after = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual(after["completed_current_rounds"], 1)
        self.assertIn("1 done / 0 running", after["display"])
        self.assertEqual((after["spent_rounds"], after["round_bound"]), (1, 5))

    def test_no_grant_or_only_staged_grant_cannot_change_result(self) -> None:
        (self.root / "src/a.py").write_text("without grant\n")
        result = self.commit("unapproved result")
        self.assertTrue(self.errors(self.report(result)))
        self.grant(commit=False)
        self.assertTrue(self.errors(self.report(result)))

    def test_grant_without_reservation_and_unrelated_result_refuse(self) -> None:
        result = self.grant(reserve=False)
        self.assertIn(
            "bounded dispatch reservation", self.errors(self.report(result))[0]
        )
        self.reserve(2)
        self.commit("reservation")
        self.assertTrue(self.errors(self.report(self.old_commit)))
        unrelated = git(
            self.root,
            "commit-tree",
            f"{self.old_result}^{{tree}}",
            "-m",
            "unrelated result",
        )
        self.assertIn("continuation-ancestry", self.errors(self.report(unrelated))[0])
        self.assertTrue(self.errors(self.report("f" * 40)))

    def test_identity_changes_and_equal_result_disguised_by_format_refuse(self) -> None:
        text = self.continued()
        for changed in (
            text.replace("1 of 5", "2 of 5"),
            text.replace("1 of 5", "1 of 6"),
            text.replace("#IMPL-1", "#IMPL-2"),
            text.replace(
                "`none`", "`docs/impl-guides/prior-verify-report-20261001-0800.md`"
            ),
            text.replace("**Start profile:** default", "**Start profile:** deep"),
            text.replace(
                "**Goal doc:** `docs/impl-guides/goal.md`",
                "**Goal doc:** `docs/impl-guides/other.md`",
            ),
            text.replace(f"`{self.result}`", self.old_result),
        ):
            with self.subTest(changed=changed.splitlines()[:9]):
                self.assertTrue(self.errors(changed))

    def test_verification_before_successor_blocks_but_future_one_does_not(self) -> None:
        text = self.continued()
        self.verify()
        self.assertIn("existing guide verification", self.errors(text)[0])

    def test_changed_cost_prefix_refuses(self) -> None:
        text = self.continued()
        original = self.ledger.read_text()
        self.ledger.write_text(original.replace("dispatch-0", "erased-dispatch"))
        self.commit("corrupted cost prefix")
        self.assertTrue(self.errors(text))

    def test_self_consistent_cost_row_cannot_exceed_the_finite_grant(self) -> None:
        self.continued()
        row = list(self.budget._rows(self.ledger.read_bytes().decode())[-1][:-1])
        row[3], row[7] = "4", "unauthorized-cycle-4"
        event = (
            "launch:"
            + hashlib.sha256(
                json.dumps(row, separators=(",", ":")).encode()
            ).hexdigest()
        )
        self.ledger.write_text(
            self.ledger.read_bytes().decode()
            + "| "
            + " | ".join([*row, event])
            + " |\n"
        )
        result = self.commit("self-consistent but unapproved reservation")
        self.assertIn(
            "bounded dispatch reservation", self.errors(self.report(result))[0]
        )

    def test_second_successor_and_unproven_resume_lineage_refuse(self) -> None:
        text = self.continued()
        (self.root / self.NEW).write_text(text)
        self.commit("successor")
        other = self.NEW.replace("1000", "1030")
        self.assertIn(
            "already superseded",
            report_preflight.chain_head_errors(
                text, root=self.root, artifact_path=other
            )[0],
        )
        wrong = text.replace(f"`{self.result}`", f"`{self.old_commit}`")
        (self.root / self.NEW).write_text(wrong)
        self.commit("invalid successor rewrite")
        with self.assertRaises(subject.RoundCloseError):
            subject._attempt_report(
                self.root, self.NEW, guide_id=self.GUIDE, previous=None
            )


class ChainHeadCorrectionTests(unittest.TestCase):
    """F-01: a replan's first-pass report named its execution feedback as its head.

    Asystent's `…-0533-impl-report-20260930-0608.md` named the replan source
    verification where its own guide's head, `none`, belongs. Preflight and
    publication let it through, a paid verifier ran, and resume then refused the
    chain. The draft is now refused before it is written or verified, and a
    committed one is corrected by a same-attempt successor that changes only
    that head: one attempt, no new round, no outcome changed.
    """

    def setUp(self) -> None:
        helper = RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    def resume(self, paths: Mapping[str, str]) -> tuple[int, Any]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                paths["g1"],
                "--verification",
                paths["v6"],
                "--ledger",
                str(self.helper.ledger),
            )
        return code, json.loads(out) if code == 0 else err.strip()

    def progress(self, paths: Mapping[str, str]) -> tuple[int, Any]:
        code, out, err = drive(
            "progress", "--root", str(self.root), "--guide", paths["g1"], "--json"
        )
        return code, json.loads(out) if code == 0 else err.strip()

    def draft(self, guide: str, head: str, *, feedback: str | None = None) -> str:
        """A later draft of ``guide`` naming ``head``, shaped like round 6's report."""
        package = "\n".join(
            line
            for line in (self.root / guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        feed = f"\n- **Verification feedback:** `{feedback}`" if feedback else ""
        return (
            f"# Implementation report\n**Delivery round:** 7 of 7\n"
            f"**Source:** `{guide}`, `{head}`\n{package}\n\n## Summary\n"
            f"- **Source guide:** `{guide}`\n"
            f"- **Previous verification-chain head:** `{head}`{feed}\n\n"
            f"## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide}#IMPL-4` | implemented | gap closed |\n\n## Handoff\n"
            f"- Source: `{guide}`\n- Scope: `{guide}#IMPL-4`\n"
            "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )

    def head_errors(self, guide: str, head: str, **kwargs: str) -> list[str]:
        artifact = guide.removesuffix(".md") + "-impl-report-20260101-1700.md"
        return [
            error
            for error in report_preflight.draft_errors(
                self.draft(guide, head, **kwargs),
                artifact_path=artifact,
                role="implementation",
                root=self.root,
            )
            if error.startswith("Source names ")
        ]

    def correct(self, paths: Mapping[str, str], stamp: str = "1510") -> str:
        successor = paths["i6"].replace("-1500.md", f"-{stamp}.md")
        result = subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        self.assertEqual(
            (result["supersedes"], result["report"], result["previous_head"]),
            (paths["i6"], successor, None),
        )
        self.helper.commit()
        return successor

    def test_a_replan_first_pass_naming_its_feedback_is_refused_before_any_write(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        g1, v5 = paths["g1"], paths["v5"]
        self.assertEqual(
            self.head_errors(g1, v5),
            [
                f"Source names `{v5}` as the previous verification-chain head, but "
                "its guide's own chain had no verification before this attempt: "
                "record `none`; a replan source or other execution feedback is "
                "Verification feedback"
            ],
        )
        # The execution feedback itself stays valid where it belongs.
        self.assertEqual(self.head_errors(g1, "none", feedback=v5), [])

    def test_an_ordinary_retry_names_its_own_guides_current_head(self) -> None:
        paths = build_replan_history(self.helper)
        g0, g1, v4, v5, v6 = (paths[key] for key in ("g0", "g1", "v4", "v5", "v6"))
        self.assertEqual((self.head_errors(g0, v5), self.head_errors(g1, v6)), ([], []))
        self.assertEqual(
            (self.head_errors(g0, v4), self.head_errors(g1, v5)),
            (
                [
                    f"Source names `{v4}` as the previous verification-chain head, "
                    f"but its guide's own chain head is `{v5}`; a replan source or "
                    "other execution feedback is Verification feedback"
                ],
                [
                    f"Source names `{v5}` as the previous verification-chain head, "
                    f"but its guide's own chain head is `{v6}`; a replan source or "
                    "other execution feedback is Verification feedback"
                ],
            ),
        )

    def test_a_verifier_never_starts_on_a_report_resume_would_refuse(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")

        def readiness(report: str) -> list[str]:
            errors = report_preflight.verifier_readiness_errors(
                (self.root / report).read_text(),
                root=self.root,
                artifact_path=report,
                readiness={
                    "admitted_head": "0" * 40,
                    "collection": {},
                    "required_readings": [],
                },
            )
            return [error for error in errors if error.startswith("Source names ")]

        refusal = (
            f"Source names `{paths['v5']}` as the previous verification-chain head, "
            "but its guide's own chain had no verification before this attempt: "
            "record `none`; a replan source or other execution feedback is "
            "Verification feedback"
        )
        self.assertEqual(readiness(paths["i6"]), [refusal])
        successor = self.correct(paths)
        self.assertEqual(readiness(successor), [])
        # The committed original still refuses, and now names what to verify.
        self.assertEqual(
            readiness(paths["i6"]),
            [
                f"{refusal}; committed `{successor}` supersedes this report: verify that one"
            ],
        )

    def test_resume_keeps_the_chain_head_apart_from_the_replan_source(self) -> None:
        # Before the replan's first pass, resume admits it from the source head,
        # yet the new guide's own chain head is none: two roles, two fields.
        paths = build_replan_history(self.helper, through_round_six=False)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            state = succeeds(
                self,
                "resume",
                "--root",
                str(self.root),
                "--guide",
                paths["g1"],
                "--verification",
                paths["v5"],
                "--ledger",
                str(self.helper.ledger),
            )
        self.assertEqual(
            (
                state["verification_head"],
                state["guide_chain"][-1]["source_verification"],
            ),
            (None, paths["v5"]),
        )

    def test_a_committed_report_is_read_as_the_verification_that_names_it(
        self,
    ) -> None:
        # Preflight of history reads the head its own verification recorded,
        # never the guide's current tip: round 6's `none` stays valid.
        paths = build_replan_history(self.helper)
        errors = report_preflight.draft_errors(
            (self.root / paths["i6"]).read_text(),
            artifact_path=paths["i6"],
            role="implementation",
            root=self.root,
        )
        self.assertEqual([e for e in errors if e.startswith("Source names ")], [])

    def test_a_committed_malformed_head_is_corrected_without_a_new_round(
        self,
    ) -> None:
        canonical = build_replan_history(self.helper)
        expected_resume = self.resume(canonical)
        expected_progress = self.progress(canonical)
        self.assertEqual((expected_resume[0], expected_progress[0]), (0, 0))

        helper = RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root
        paths = build_replan_history(self.helper, first_pass_head="v5")
        self.assertEqual(
            self.resume(paths),
            (
                1,
                "round close blocked: resume: implementation guide or feedback "
                "differs from verification",
            ),
        )
        ledger = self.helper.ledger.read_text()
        successor = self.correct(paths)
        code, corrected = self.resume(paths)
        self.assertEqual(code, 0, corrected)
        # The same state as the history that was never wrong: rounds, spent and
        # bound, dirty and verified cards, open set, next attempt.
        self.assertEqual(corrected, expected_resume[1])
        self.assertEqual(
            self.progress(paths)[1]["completed_current_rounds"],
            expected_progress[1]["completed_current_rounds"],
        )
        self.assertEqual(self.helper.ledger.read_text(), ledger)
        self.assertEqual(
            git(self.root, "show", "--name-status", "--format=", "HEAD").split(),
            ["A", successor],
        )

    def test_a_correction_that_changes_anything_else_still_refuses(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        successor = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        changed = (
            (self.root / successor).read_text().replace("gap narrowed", "gap closed")
        )
        (self.root / successor).write_text(changed)
        self.helper.commit()
        self.assertEqual(
            self.resume(paths),
            (
                1,
                f"round close blocked: resume: {successor} changes more of "
                f"{paths['i6']} than its previous verification-chain head",
            ),
        )
        self.assertEqual(
            self.progress(paths),
            (
                1,
                f"round close blocked: progress/supersession: {successor} changes "
                "the attempted cards, result commit or delivery round",
            ),
        )

    def test_a_correction_carrying_more_in_its_supersession_section_refuses(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        successor = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        with (self.root / successor).open("a") as stream:
            stream.write(f"| `{paths['g1']}#IMPL-4` | implemented | gap closed |\n")
        self.helper.commit()
        self.assertEqual(
            self.resume(paths),
            (
                1,
                f"round close blocked: resume: {successor} changes more of "
                f"{paths['i6']} than its previous verification-chain head",
            ),
        )

    def test_two_corrections_of_one_report_refuse(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        first = self.correct(paths, "1510")
        second = paths["i6"].replace("-1500.md", "-1520.md")
        (self.root / second).write_text((self.root / first).read_text())
        self.helper.commit()
        self.assertEqual(
            self.resume(paths),
            (
                1,
                f"round close blocked: resume: {paths['i6']} has more than one "
                "superseding report",
            ),
        )
        self.assertEqual(
            self.progress(paths),
            (
                1,
                f"round close blocked: progress/supersession: {paths['i6']} has "
                "more than one superseding report",
            ),
        )

    def test_a_correction_to_another_wrong_head_or_uncommitted_refuses(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        successor = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        # Written but not committed: resume reads committed history only.
        self.assertEqual(self.resume(paths)[0], 1)
        wrong = (
            (self.root / successor)
            .read_text()
            .replace(
                f"**Source:** `{paths['g1']}`, `none`",
                f"**Source:** `{paths['g1']}`, `{paths['v4']}`",
            )
        )
        (self.root / successor).write_text(wrong)
        self.helper.commit()
        self.assertEqual(
            self.resume(paths),
            (
                1,
                "round close blocked: resume: implementation guide or feedback "
                "differs from verification",
            ),
        )

    def test_a_correction_stamped_before_its_report_refuses(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        later = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / later
        )
        earlier = paths["i6"].replace("-1500.md", "-1450.md")
        (self.root / later).rename(self.root / earlier)
        self.helper.commit()
        self.assertEqual(
            self.resume(paths),
            (
                1,
                f"round close blocked: resume: {earlier} changes more of "
                f"{paths['i6']} than its previous verification-chain head",
            ),
        )

    def test_correct_head_refuses_what_is_not_a_head_correction(self) -> None:
        paths = build_replan_history(self.helper)
        later = paths["i6"].replace("-1500.md", "-1510.md")
        earlier = paths["i6"].replace("-1500.md", "-1450.md")
        other = paths["i6"].replace("replan-impl-guide", "other-impl-guide")
        cases = (
            (later, f"correct-head: {paths['i6']} already names its previous head"),
            (
                earlier,
                "correct-head: the successor is the same guide's report with a later stamp",
            ),
            (
                other,
                "correct-head: the successor is the same guide's report with a later stamp",
            ),
        )
        for output, message in cases:
            with self.subTest(output=output):
                with self.assertRaises(subject.RoundCloseError) as raised:
                    subject.correct_head(
                        root=self.root, report=paths["i6"], output=self.root / output
                    )
                self.assertEqual(str(raised.exception), message)
                self.assertFalse((self.root / output).exists())

    def chain_errors(self, report: str, text: str | None = None) -> list[str]:
        """The chain-head check of ``report``: its committed text, or ``text``."""
        return report_preflight.chain_head_errors(
            (self.root / report).read_text() if text is None else text,
            root=self.root,
            artifact_path=report,
        )

    def later_report(self, paths: Mapping[str, str], stamp: str, head: str) -> str:
        """A committed later pass of g1 naming ``head``, at ``stamp``."""
        report = paths["g1"].removesuffix(".md") + f"-impl-report-20260101-{stamp}.md"
        (self.root / report).write_text(self.draft(paths["g1"], head))
        return report

    def verification(
        self, paths: Mapping[str, str], stamp: str, report: str, previous: str
    ) -> str:
        """A committed verification of g1 naming ``report`` after ``previous``."""
        path = paths["g1"].removesuffix(".md") + f"-verify-report-20260101-{stamp}.md"
        (self.root / path).write_text(
            (self.root / paths["v6"])
            .read_text()
            .replace(paths["i6"], report)
            .replace(f"`{report}`, `none`\n**Goal", f"`{report}`, `{previous}`\n**Goal")
            .replace(
                "**Previous verification-chain head:** none",
                f"**Previous verification-chain head:** `{previous}`",
            )
        )
        return path

    def test_a_repair_after_a_pre_admission_block_names_the_blocked_head(
        self,
    ) -> None:
        # A pre-admission-blocked verification carries its lineage only in its
        # Handoff; start-impl and the phase contract make it the repair's head.
        paths = build_replan_history(self.helper)
        g1, v6 = paths["g1"], paths["v6"]
        i7 = self.later_report(paths, "1620", v6)
        blocked = g1.removesuffix(".md") + "-verify-report-20260101-1650.md"
        (self.root / blocked).write_text(
            "# Verification — pre-admission blocked\n\n## Handoff\n"
            f"- Source: `{g1}`, `{i7}`, `{v6}`\n- Scope: `{g1}#IMPL-4`\n"
            "- State: `blocked`\n- Evidence: `pre-admission-blocked-v1`\n"
            "- Next: `none`\n"
        )
        self.helper.commit()
        self.assertEqual(self.chain_errors(i7), [])
        self.assertEqual(self.head_errors(g1, blocked), [])
        self.assertEqual(
            self.head_errors(g1, v6),
            [
                f"Source names `{v6}` as the previous verification-chain head, but "
                f"its guide's own chain head is `{blocked}`; a replan source or "
                "other execution feedback is Verification feedback"
            ],
        )

    def test_a_supersession_claim_counts_only_once_proven(self) -> None:
        # A draft naming the stale head `none` cannot adopt i6's head by
        # declaring it replaces i6: it is another attempt.
        paths = build_replan_history(self.helper)
        g1, i6 = paths["g1"], paths["i6"]
        report = g1.removesuffix(".md") + "-impl-report-20260101-1700.md"
        claim = (
            "\n## Superseded report\n\nThis report supersedes `{}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        unproven = self.draft(g1, "none") + claim.format(i6)
        self.assertEqual(
            self.chain_errors(report, unproven),
            [
                f"progress/supersession: {report} changes the attempted cards, "
                "result commit or delivery round"
            ],
        )
        earlier = g1.removesuffix(".md") + "-impl-report-20260101-1450.md"
        self.assertEqual(
            self.chain_errors(earlier, self.draft(g1, "none") + claim.format(i6)),
            [
                f"progress/supersession: {earlier} names an unavailable or "
                "non-earlier report"
            ],
        )
        missing = paths["g1"].removesuffix(".md") + "-impl-report-20260101-1450.md"
        self.assertEqual(
            self.chain_errors(report, self.draft(g1, "none") + claim.format(missing)),
            [
                f"supersession: {report} supersedes `{missing}`, which is no "
                "committed implementation report"
            ],
        )

    def test_a_staged_verification_is_not_history(self) -> None:
        paths = build_replan_history(self.helper)
        g1, v6 = paths["g1"], paths["v6"]
        staged = [
            self.verification(paths, "1650", paths["i6"], v6),
            "docs/impl-guides/other-impl-guide-20260101-0900-verify-report-20260101-1250.md",
        ]
        (self.root / staged[1]).write_text((self.root / v6).read_text())
        git(self.root, "add", "--", *staged)
        report = g1.removesuffix(".md") + "-impl-report-20260101-1700.md"
        self.assertEqual(self.chain_errors(report, self.draft(g1, v6)), [])

    def test_a_re_measured_report_keeps_its_first_verifications_head(self) -> None:
        # A second verification of i6 re-measures it after v6: i6's own head is
        # still the one v6 recorded, and a further verifier may launch on it.
        paths = build_replan_history(self.helper)
        remeasured = self.verification(paths, "1650", paths["i6"], paths["v6"])
        self.helper.commit()
        self.assertEqual(self.chain_errors(paths["i6"]), [])
        self.assertEqual(self.head_errors(paths["g1"], remeasured), [])

    def test_an_original_already_corrected_is_not_corrected_again(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        first = self.correct(paths, "1510")
        second = paths["i6"].replace("-1500.md", "-1520.md")
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.correct_head(
                root=self.root, report=paths["i6"], output=self.root / second
            )
        self.assertEqual(
            str(raised.exception),
            f"correct-head: {first} already supersedes {paths['i6']}",
        )
        self.assertFalse((self.root / second).exists())
        # A copy written by hand is refused before it can be committed.
        self.assertEqual(
            self.chain_errors(second, (self.root / first).read_text()),
            [f"supersession: {paths['i6']} is already superseded by {first}"],
        )

    def test_a_revision_of_a_correction_keeps_the_attempts_head(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        first = self.correct(paths, "1510")
        revision = paths["i6"].replace("-1500.md", "-1520.md")
        text = (
            (self.root / first)
            .read_text()
            .replace("| implemented | gap narrowed |", "| failed | gap narrowed |")
        )
        text = text[: text.index("## Superseded report")] + (
            f"## Superseded report\n\nThis report supersedes `{first}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        self.assertEqual(self.chain_errors(revision, text), [])
        wrong = text.replace(
            f"**Source:** `{paths['g1']}`, `none`",
            f"**Source:** `{paths['g1']}`, `{paths['v6']}`",
        )
        self.assertEqual(
            self.chain_errors(revision, wrong),
            [
                f"progress/supersession: {revision} changes the attempted cards, "
                "result commit or delivery round"
            ],
        )

    def test_no_verifier_payload_is_built_on_a_report_naming_another_head(
        self,
    ) -> None:
        # Every protected route, the Claude one included, builds this payload.
        paths = build_replan_history(self.helper, first_pass_head="v5")

        def payload(report: str) -> bytes:
            return context_packet.protected_payload(
                {
                    "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                    "root": str(self.root),
                    "toolkit_root": str(ROOT),
                    "expected_base": git(self.root, "rev-parse", "HEAD"),
                    "instruction": f"/impl-verify {paths['g1']} {report}",
                    "source_paths": [paths["g1"], report],
                    "envelope": {"fixture": "chain head"},
                }
            )[0]

        with self.assertRaises(context_packet.PacketRefused) as raised:
            payload(paths["i6"])
        self.assertEqual(
            str(raised.exception),
            f"PROTECTED_CHAIN_HEAD_INVALID: Source names `{paths['v5']}` as the "
            "previous verification-chain head, but its guide's own chain had no "
            "verification before this attempt: record `none`; a replan source or "
            "other execution feedback is Verification feedback",
        )
        self.assertTrue(raised.exception.blocking)
        successor = self.correct(paths)
        self.assertEqual(
            payload(successor).rsplit(b"\n", 2)[1],
            f"/impl-verify {paths['g1']} {successor}".encode(),
        )

    def test_a_head_is_compared_by_identity_never_by_spelling(self) -> None:
        # Asystent keeps its lifecycle under docs/plumbrule/; a head is read
        # and named there, never as its folded docs/impl-guides/ alias.
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        stem = "docs/plumbrule/impl-guides/p-impl-guide-20260101-1000"
        guide = f"{stem}.md"
        first, second = (
            f"{stem}-impl-report-20260101-{t}.md" for t in ("1100", "1210")
        )
        head, tip = (f"{stem}-verify-report-20260101-{t}.md" for t in ("1200", "1220"))
        (root / guide).parent.mkdir(parents=True)
        (root / guide).write_text("# Guide\n")
        for path, source in (
            (first, f"`{guide}`, `none`"),
            (head, f"`{guide}`, `{first}`, `none`"),
            (second, f"`{guide}`, `none`"),
            (tip, f"`{guide}`, `{second}`, `{head}`"),
        ):
            (root / path).write_text(f"# Report\n**Source:** {source}\n")
        git(root, "init", "--quiet")
        git(root, "add", "--all")
        git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "f")

        def errors(report: str, named: str) -> list[str]:
            return report_preflight.chain_head_errors(
                f"# Report\n**Source:** `{guide}`, `{named}`\n",
                root=root,
                artifact_path=report,
            )

        def refusal(named: str, expected: str) -> list[str]:
            return [
                f"Source names `{named}` as the previous verification-chain head, but "
                f"its guide's own chain head is `{expected}`; a replan source or "
                "other execution feedback is Verification feedback"
            ]

        later = f"{stem}-impl-report-20260101-1300.md"
        self.assertEqual(errors(later, tip), [])
        self.assertEqual(errors(later, "none"), refusal("none", tip))
        # The head a verification recorded comes back as its repository names it.
        self.assertEqual(errors(second, "none"), refusal("none", head))

    def test_an_attempt_the_chain_moved_past_is_never_given_its_later_head(
        self,
    ) -> None:
        # i7 predates v6 and no verification names it: v6 is not the head it
        # was admitted from, so neither the check nor correct-head adopts it.
        paths = build_replan_history(self.helper)
        stale = self.later_report(paths, "1550", paths["v5"])
        self.helper.commit()
        refusal = (
            f"preflight: no verification names {stale}, and its guide's chain head "
            f"{paths['v6']} is not older than it: the chain moved past this attempt"
        )
        self.assertEqual(self.chain_errors(stale), [refusal])
        output = stale.replace("-1550.md", "-1555.md")
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.correct_head(
                root=self.root, report=stale, output=self.root / output
            )
        self.assertEqual(str(raised.exception), refusal)
        self.assertFalse((self.root / output).exists())
        # A successor written by hand is the same attempt, as old as its original.
        successor = stale.replace("-1550.md", "-1700.md")
        text = (self.root / stale).read_text().replace(
            f"`{paths['v5']}`", f"`{paths['v6']}`"
        ) + (
            f"\n## Superseded report\n\nThis report supersedes `{stale}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        self.assertEqual(
            self.chain_errors(successor, text),
            [
                f"progress/supersession: {successor} corrects the head of {stale}: "
                + refusal
            ],
        )
        # An ordinary revision is as old as the attempt it revises.
        revision = (self.root / stale).read_text().replace(
            "| implemented | gap closed |", "| failed | gap closed |"
        ) + (
            f"\n## Superseded report\n\nThis report supersedes `{stale}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        self.assertEqual(
            self.chain_errors(successor, revision),
            [refusal.replace(f"names {stale}", f"names {successor}")],
        )

    def test_a_successor_not_yet_committed_already_blocks_a_second(self) -> None:
        for staged in (False, True):
            with self.subTest(staged=staged):
                helper = RoundCloseResumeTests()
                helper.setUp()
                self.addCleanup(helper.doCleanups)
                self.helper, self.root = helper, helper.root
                paths = build_replan_history(helper, first_pass_head="v5")
                first = paths["i6"].replace("-1500.md", "-1510.md")
                subject.correct_head(
                    root=self.root, report=paths["i6"], output=self.root / first
                )
                if staged:
                    git(self.root, "add", "--", first)
                second = paths["i6"].replace("-1500.md", "-1520.md")
                with self.assertRaises(subject.RoundCloseError) as raised:
                    subject.correct_head(
                        root=self.root, report=paths["i6"], output=self.root / second
                    )
                self.assertEqual(
                    str(raised.exception),
                    f"correct-head: {first} already supersedes {paths['i6']}",
                )
                self.assertFalse((self.root / second).exists())
                self.assertEqual(
                    self.chain_errors(second, (self.root / first).read_text()),
                    [f"supersession: {paths['i6']} is already superseded by {first}"],
                )

    def test_a_correction_that_makes_a_right_head_wrong_refuses_in_progress(
        self,
    ) -> None:
        # i6 names `none`, the head v6 recorded; a successor naming the replan
        # source instead is no correction, and progress must not read it.
        paths = build_replan_history(self.helper)
        wrong = paths["i6"].replace("-1500.md", "-1510.md")
        text = (self.root / paths["i6"]).read_text().replace(
            f"**Source:** `{paths['g1']}`, `none`",
            f"**Source:** `{paths['g1']}`, `{paths['v5']}`",
        ) + (
            f"\n## Superseded report\n\nThis report supersedes `{paths['i6']}` for "
            "the same delivery round and the same attempted card subset.\n"
        )
        self.assertTrue(
            subject.head_correction((self.root / paths["i6"]).read_text(), text)
        )
        (self.root / wrong).write_text(text)
        self.helper.commit()
        self.assertEqual(
            self.progress(paths),
            (
                1,
                f"round close blocked: progress/supersession: {wrong} corrects the "
                f"previous head of {paths['i6']} to another than its guide's own, "
                "`none`",
            ),
        )
        self.assertEqual(self.resume(paths)[0], 0)

    def test_an_unborn_repository_has_no_chain_head_yet(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        git(root, "init", "--quiet")
        guide = "docs/impl-guides/u-impl-guide-20260101-1000.md"
        report = (
            "docs/impl-guides/u-impl-guide-20260101-1000-impl-report-20260101-1100.md"
        )
        self.assertEqual(
            report_preflight.chain_head_errors(
                f"# Report\n**Source:** `{guide}`, `none`\n",
                root=root,
                artifact_path=report,
            ),
            [],
        )

    def test_a_legacy_verification_is_read_as_progress_reads_it(self) -> None:
        # A two-member bold Source beside a `Previous verification-chain head`
        # field: progress reads it as the guide's head, and so does the check.
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        folder = "docs/impl-guides"
        guide = f"{folder}/l-impl-guide-20260101-1000.md"
        first = f"{folder}/l-impl-guide-20260101-1000-impl-report-20260101-1100.md"
        # Named as no verification, it is one by its `## Card verification`.
        head = f"{folder}/l-impl-guide-20260101-1000-review-20260101-1200.md"
        (root / folder).mkdir(parents=True)
        (root / guide).write_text("# Guide\n\n### IMPL-1: One card\n")
        (root / first).write_text(f"# Report\n**Source:** `{guide}`, `none`\n")
        (root / head).write_text(
            f"# Verification\n**Source:** `{guide}`, `{first}`\n\n## Verification "
            "moment\n- **Previous verification-chain head:** none\n\n## Card "
            f"verification\n| Card | Outcome | Evidence |\n|---|---|---|\n| `{guide}"
            "#IMPL-1` | partial | gap |\n"
        )
        git(root, "init", "--quiet")
        git(root, "add", "--all")
        git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "f")
        report = f"{folder}/l-impl-guide-20260101-1000-impl-report-20260101-1300.md"

        def errors(named: str) -> list[str]:
            return report_preflight.chain_head_errors(
                f"# Report\n**Source:** `{guide}`, `{named}`\n",
                root=root,
                artifact_path=report,
            )

        self.assertEqual(errors(head), [])
        self.assertEqual(
            errors("none"),
            [
                "Source names `none` as the previous verification-chain head, but its "
                f"guide's own chain head is `{head}`; a replan source or other "
                "execution feedback is Verification feedback"
            ],
        )

    def test_a_forked_chain_refuses_even_where_a_verification_names_the_report(
        self,
    ) -> None:
        paths = build_replan_history(self.helper)
        i7 = self.later_report(paths, "1620", paths["v6"])
        fork = self.verification(paths, "1650", i7, "none")
        self.helper.commit()
        refusal = (
            f"preflight: {paths['g1']} has more than one verification-chain head: "
            f"{paths['v6']}, {fork}"
        )
        self.assertEqual(self.chain_errors(i7), [refusal])
        output = i7.replace("-1620.md", "-1630.md")
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.correct_head(root=self.root, report=i7, output=self.root / output)
        self.assertEqual(str(raised.exception), refusal)
        self.assertFalse((self.root / output).exists())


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
        _machine, result, calls = self.selections(
            lambda: subject.resume_machine(
                root=helper.root,
                guide=guide,
                verification=helper.verification,
                ledger=helper.ledger,
            )
        )
        self.assertEqual(
            [(frozenset({f"{guide}#IMPL-1", f"{guide}#IMPL-2"}), frozenset())], calls
        )
        self.assertEqual([f"{guide}#IMPL-1"], result["verified"])
        self.assertEqual([f"{guide}#IMPL-2"], result["dirty"])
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
        old = helper.impl.replace("1000", "0950")
        second = f"| `{guide}#IMPL-2` | implemented | remaining product gap |"
        implementation_edits = (
            (second, f"{second}\n| `{guide}#IMPL-3` | implemented | second card |"),
            (
                f"`{guide}#IMPL-2`\n- State",
                f"`{guide}#IMPL-2`, `{guide}#IMPL-3`\n- State",
            ),
        )
        edits: dict[str, tuple[tuple[str, str], ...]] = {
            guide: (
                (
                    "\n## Handoff",
                    f"\n### IMPL-3: Also preserved\n\n**Source:** `{source}#OP-01`\n"
                    "\n## Handoff",
                ),
            ),
            helper.impl: implementation_edits,
            old: implementation_edits,
            helper.verification: (
                (
                    f"| `{guide}#IMPL-2` | partial | independent remaining product gap |",
                    f"| `{guide}#IMPL-2` | partial | independent remaining product gap |\n"
                    f"| `{guide}#IMPL-3` | verified | independent second reading |",
                ),
                (
                    f"`{guide}#IMPL-2`, IV-01",
                    f"`{guide}#IMPL-2`, `{guide}#IMPL-3`, IV-01",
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
        result, calls = self.resume_selection(
            helper,
            "- **Invocation mode:** initial/full\n"
            f"- **Attempted card subset:** `{guide}#IMPL-1`",
        )
        self.assertEqual(
            [(frozenset({f"{guide}#IMPL-1", f"{guide}#IMPL-2"}), frozenset())], calls
        )
        self.assertEqual([f"{guide}#IMPL-1"], result["verified"])
        self.assertEqual([f"{guide}#IMPL-2"], result["dirty"])

    def test_a_committed_full_ref_ellipsis_resumes_with_card_results(self) -> None:
        """Two full refs around U+2026 declare their endpoints, never the range."""
        helper = self.three_card_helper()
        guide = helper.guide
        result, calls = self.resume_selection(
            helper,
            "- **Invocation mode:** initial/full\n"
            f"- **Attempted card subset:** `{guide}#IMPL-1` … `{guide}#IMPL-3`",
        )
        self.assertEqual(
            [
                (
                    frozenset(f"{guide}#IMPL-{n}" for n in (1, 2, 3)),
                    frozenset(),
                )
            ],
            calls,
        )
        self.assertEqual([f"{guide}#IMPL-1", f"{guide}#IMPL-3"], result["verified"])
        self.assertEqual([f"{guide}#IMPL-2"], result["dirty"])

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
                    (frozenset({f"{g0}#IMPL-2"}), frozenset({f"{g0}#IMPL-1"})),
                    calls[-1],
                )
                self.assertIs(
                    contract.CardOutcome.PARTIAL,
                    machine.latest_measured_outcomes[f"{g0}#IMPL-1"],
                )
                self.assertEqual(
                    [f"{paths['v4']}#IV-01", f"{paths['v5']}#IV-02"],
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

    def test_the_evidence_readme_states_the_layout_and_the_same_boundary(self) -> None:
        lines = [
            line
            for line in EVIDENCE_README.read_text(encoding="utf-8").splitlines()
            if line.startswith("- ")
        ]
        self.assertEqual(5, len(lines), "the layout is stated in five lines")
        readme = " ".join(EVIDENCE_README.read_text(encoding="utf-8").split())
        self.assertIn("round-N/", readme)
        self.assertIn("tools/round_close.py retain", readme)
        self.assertIn("never a state store", readme)


PROGRESS_GUIDE = """# Guide

**Goal doc:** none
**Parent cycle:** none

### IMPL-01: First

**Wave:** 1

**Source:** `docs/audits/review.md#OP-01`

### IMPL-02: Second

**Wave:** 2

**Source:** `docs/audits/review.md#OP-01`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/fixture-impl-guide-20260101-0900.md`
"""

PROGRESS_IMPLEMENTATION = """# Implementation Report — fixture

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/fixture-impl-guide-20260101-0900.md`, `none`

## Summary
- **Runtime and workspace mode:** Claude harness; isolated worktree
- **Reasoning tier applied:** Workstream A: high/default → `opus-5` at `xhigh`

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/fixture-impl-guide-20260101-0900.md#IMPL-01` | implemented | abc123 |

## Handoff
- Source: `docs/impl-guides/fixture-impl-guide-20260101-0900.md`
- Scope: `docs/impl-guides/fixture-impl-guide-20260101-0900.md#IMPL-01`
- State: `implemented`
- Evidence: `abc123`
- Next: `/impl-verify docs/impl-guides/fixture-impl-guide-20260101-0900.md docs/impl-guides/fixture-impl-guide-20260101-0900-impl-report-20260101-1000.md`
"""

PROGRESS_VERIFICATION = """# Verification — fixture

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/fixture-impl-guide-20260101-0900.md`, `docs/impl-guides/fixture-impl-guide-20260101-0900-impl-report-20260101-1000.md`, `none`
**Previous verification-chain head:** `none`

## Summary
- **Reasoning tier applied:** verification final/default → `opus-5` at `xhigh`

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/fixture-impl-guide-20260101-0900.md#IMPL-01` | verified | independent re-run |
| `docs/impl-guides/fixture-impl-guide-20260101-0900.md#IMPL-02` | not checked | not re-measured this pass |

## Handoff
- Source: `docs/impl-guides/fixture-impl-guide-20260101-0900.md`
- Scope: `docs/impl-guides/fixture-impl-guide-20260101-0900.md#{IMPL-01,IMPL-02}`
- State: `verified`
- Evidence: `independent re-run`
- Next: `none`
"""


class RoundCloseProgressTests(GitFixture):
    """OP-02 (round 29): the progress display is derived, never passed in."""

    GUIDE = "docs/impl-guides/fixture-impl-guide-20260101-0900.md"

    def setUp(self) -> None:
        super().setUp()
        (self.root / "docs" / "audits").mkdir(parents=True)
        (self.root / "docs" / "impl-guides").mkdir(parents=True)
        (self.root / "docs" / "audits" / "review.md").write_text(
            REPORT.format(name="review.md"), encoding="utf-8"
        )
        (self.root / self.GUIDE).write_text(PROGRESS_GUIDE, encoding="utf-8")
        (self.root / "version.txt").write_text("14.0.0\n", encoding="utf-8")
        self.commit("guide")

    def with_reports(self) -> None:
        stem = "docs/impl-guides/fixture-impl-guide-20260101-0900"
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
        self.assertEqual("0 of 5 (counted)", rows["repair round"]["position"])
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
            "**Chain head:** `docs/impl-guides/fixture-impl-guide-20260101-0900-verify-report-20260101-1100.md`",
            display,
        )
        self.assertIn(
            "**Delegated implementer:** Claude harness; isolated worktree", display
        )
        self.assertIn("`opus-5` at `xhigh`", display)
        self.assertIn("verified 1", display)
        self.assertIn("Open IV: 0. Open EFF: 0.", display)

    def test_toolkit_root_aliases_and_same_attempt_report_successor(self) -> None:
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
        (self.root / "docs/plumbrule").mkdir()
        for kind in ("impl-guides", "audits"):
            shutil.move(self.root / "docs" / kind, self.root / "docs/plumbrule" / kind)
        for path in (self.root / "docs/plumbrule").rglob("*.md"):
            path.write_text(
                path.read_text()
                .replace("docs/impl-guides/", "docs/plumbrule/impl-guides/")
                .replace("docs/audits/", "docs/plumbrule/audits/")
            )
        self.commit("physical lifecycle root and report correction")
        rendered = subject.render_progress(
            self.root, self.GUIDE.replace("docs/", "docs/plumbrule/", 1)
        )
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
                self.commit(f"legacy report: {name}")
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
        self.commit("independent dirty outcomes")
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
            f"- **First guide:** `{self.GUIDE.replace('docs/', 'docs/plumbrule/', 1)}`\n"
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

    def foreign_verification(self, path: str, *, guide: str, extra: str = "") -> None:
        (self.root / path).write_text(
            f"""# Verification — another chain

**Delivery round:** 4 of 5
**Source:** `{guide}`, `docs/impl-guides/other-impl-guide-20260101-0800-impl-report-20260102-0800.md`, `none`
**Previous verification-chain head:** `none`
{extra}
## Handoff
- Source: `{guide}`
- Scope: none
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
        self.assertEqual(
            f"**Chain head:** unavailable — `{claimed}` names a guide of this chain "
            "under another Goal package",
            self.line(rendered, "**Chain head:**"),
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
        self.commit("legacy prose around the previous head")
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
        self.commit("a replan whose source verification is not tracked")
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            f"**Chain head:** unavailable — replan source `{missing}` of "
            f"`{self.REPLAN}` is not a tracked verification report",
            self.line(rendered, "**Chain head:**"),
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
        alias = paths["verify3"].replace("docs/", "docs/plumbrule/", 1)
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
        self.commit("the head's links only in its Handoff")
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
        self.commit("a corrupted chain whose reports name each other")
        self.assertEqual(
            "**Chain head:** unavailable — no verification report of this guide ends "
            "its chain",
            self.line(
                subject.render_progress(self.root, self.REPLAN), "**Chain head:**"
            ),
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
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertIn(
            f"does not end at the replan source `{self.OWN_HEAD}`", rendered["display"]
        )
        rows = self.rows(rendered)
        self.assertEqual(
            Path(paths["impl3"]).stem, rows["taken this round"]["position"]
        )
        self.assertEqual(Path(paths["verify3"]).stem, rows["cards"]["position"])
        self.assertNotIn(Path(later).stem, rendered["display"])

    def test_a_report_named_after_the_chain_but_unlinked_is_unavailable(self) -> None:
        self.replan_chain()
        orphan = f"{self.REPLAN.removesuffix('.md')}-impl-report-20260101-1700.md"
        (self.root / orphan).write_text(
            "# Implementation Report — correction\n\nNo Source line.\n",
            encoding="utf-8",
        )
        self.commit("an unlinked report named after the replan")
        self.assertIn(
            f"`{orphan}` is named after a guide of this chain but links to no guide",
            subject.render_progress(self.root, self.REPLAN)["display"],
        )

    def test_a_forked_verification_chain_is_unavailable_not_the_newest(self) -> None:
        paths = self.replan_chain()
        fork = "docs/impl-guides/fixture-iv-verify-report-20260101-1700.md"
        (self.root / fork).write_text(
            (self.root / paths["verify3"]).read_text(), encoding="utf-8"
        )
        self.commit("a second verification succeeding the same head")
        rendered = subject.render_progress(self.root, self.REPLAN)
        self.assertEqual(
            f"**Chain head:** unavailable — the verification chain forks: "
            f"`{paths['verify3']}`, `{fork}`",
            self.line(rendered, "**Chain head:**"),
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
        self.assertEqual(
            (None, None, None, None),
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
        self.assertIn(
            "unavailable — the chain forks into replan guides outside it",
            subject.render_progress(self.root, self.REPLAN)["display"],
        )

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
        self.commit("a quoted sample header and an unbackticked Handoff Source")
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
        self.commit("the last round under historical names, its links intact")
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
        self.commit("the replan source under a historical name")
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

    def test_verifications_follow_their_walk_when_an_attempt_has_no_feed(
        self,
    ) -> None:
        # One legacy attempt no link places keeps the stamp order for the
        # attempts, but the verifications still follow their previous-head walk:
        # the undated head's outcome is the newest, not the stamped one before it.
        paths = self.replan_chain()
        self.rename(paths["impl3"], "docs/impl-guides/latest-implementation.md")
        self.rename(paths["verify3"], "docs/impl-guides/latest-verification.md")
        stamped = f"{self.REPLAN.removesuffix('.md')}-impl-report-20260101-1700.md"
        self.pending(stamped, f"`{self.REPLAN}`", 4)
        self.commit("historical names beside a legacy running attempt")
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertEqual({"verified": 1}, rendered["outcomes"])
        self.assertEqual(
            ("4 of 5", Path(stamped).stem),
            (rows["repair round"]["position"], rows["taken this round"]["position"]),
        )

    def test_links_that_contradict_two_stamps_keep_the_stamp_order(self) -> None:
        # A running attempt that says it was fed by nothing after three verified
        # rounds: its link would place it first, its stamp places it last, and
        # the order is left to the stamps as before those links were read.
        self.replan_chain()
        stamped = f"{self.REPLAN.removesuffix('.md')}-impl-report-20260101-1700.md"
        self.pending(stamped, f"`{self.REPLAN}`, `none`", 4)
        self.commit("a running attempt whose feed contradicts its stamp")
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertEqual(
            ("4 of 5", Path(stamped).stem, "3 done / 1 running / unavailable planned"),
            (
                rows["repair round"]["position"],
                rows["taken this round"]["position"],
                rows["rounds"]["position"],
            ),
        )
        self.assertTrue(
            self.line(rendered, "Rounds detail:").endswith(
                f"round 4: running — {Path(stamped).stem}"
            )
        )

    def test_a_report_no_link_places_keeps_the_stamp_order(self) -> None:
        # A legacy attempt names no feedback head and no verification names it:
        # links cannot place it, so the chain keeps its names' stamp order.
        paths = self.replan_chain()
        stamped = f"{self.REPLAN.removesuffix('.md')}-impl-report-20260101-1700.md"
        self.pending(stamped, f"`{self.REPLAN}`", 4)
        self.commit("a legacy running attempt with a stamped name")
        rendered = subject.render_progress(self.root, self.REPLAN)
        rows = self.rows(rendered)
        self.assertEqual(
            f"**Chain head:** `{paths['verify3']}`",
            self.line(rendered, "**Chain head:**"),
        )
        self.assertEqual(
            ("4 of 5", Path(stamped).stem, "3 done / 1 running / unavailable planned"),
            (
                rows["repair round"]["position"],
                rows["taken this round"]["position"],
                rows["rounds"]["position"],
            ),
        )

    def test_aliases_and_duplicates_do_not_change_open_set_digest(self) -> None:
        bare = "docs/audits/source.md#OP-01"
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
        self.assertIn(f"- Scope: `{self.GUIDE}#IMPL-1`", rendered)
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
        reference = "docs/audits/source.md#OP-01"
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
        self.assertEqual(refusal, str(refused.exception))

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
        self.assertEqual((1, [refusal]), (code, json.loads(out)["errors"]))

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
        identity = (
            f"**Goal doc:** `{goal}`\n**First guide:** `{guide}`\n"
            f"**Parent cycle:** `{plan}`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        documents = {
            self.SOURCE: "# Operator findings\n\n## Findings\n\n"
            "| ID | Severity | Description |\n|---|---|---|\n"
            "| OP-01 | medium | preserved requirement |\n\n## Handoff\n"
            "- Source: `operator request`\n- Scope: `OP-01`\n- State: `reviewed`\n"
            f"- Evidence: `fixture`\n- Next: `/impl-guide {self.SOURCE}`\n",
            goal: f"# Goal\n\n{identity}**Source reports:** `{self.SOURCE}`\n"
            f"**Round bound:** {bound}\n{goal_extra}\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n"
            "| BC-1 | preserved | read product |\n",
            guide: f"# Implementation guide\n\n{identity}\n## Cards\n\n"
            f"### IMPL-1: Product path\n\n**Source:** `{self.SOURCE}#OP-01`\n\n"
            "#### Scope\n- Files: `src/path.py`\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n\n"
            "- **Agent 1 — Workstream A: Product** — IMPL-1 — files: "
            "`src/path.py` — complexity: M — reasoning: high\n\n"
            "### Guide execution wave 2 (sequential) — Integration\n\n## Handoff\n"
            f"- Source: `{self.SOURCE}`\n- Scope: `{self.SOURCE}#OP-01`\n"
            f"- State: `planned`\n- Evidence: `fixture`\n- Next: `/start-impl {guide}`\n",
            plan: f"# Cycle plan — direct-change\n\n{identity}**Round bound:** {bound}\n"
            "**Execution mode:** run\n",
            "src/path.py": "x = 1\n",
        }
        for path, text in documents.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")

    def package_facts(self, guide: str, plan: str, bound: int = 2) -> dict[str, Any]:
        goal = guide[:-3] + "-goal.md"
        return {
            "pointers": {
                "root_sources": [self.SOURCE],
                "work_source": self.SOURCE,
                "closure_guide": guide,
                "current_guide": guide,
                "severity_floor": "medium",
                "round_bound": bound,
                "target_open_refs": [f"{self.SOURCE}#OP-01"],
                "global_open_set": [f"{self.SOURCE}#OP-01"],
            },
            "terminal_context": {
                "goal_doc": goal,
                "goal_sha256": hashlib.sha256(
                    (self.root / goal).read_bytes()
                ).hexdigest(),
                "first_guide": guide,
                "parent_cycle": plan,
                "entry_guide": guide,
                "severity_floor": "medium",
                "start_profile": "default",
                "business_criterion_ids": ["BC-1"],
            },
            "target_cards": [f"{guide}#IMPL-1"],
            "target_findings": [f"{self.SOURCE}#OP-01"],
            "attempted_cards": [f"{guide}#IMPL-1"],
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
            f"round close blocked: ledger-init: Cycle plan {self.PLAN} already has an "
            f"execution ledger: {self.LEDGER} ({trees}); retain its original record "
            "identity, never initialize a second one\n"
        )

    def test_a_fresh_package_reaches_its_first_admitted_writer(self) -> None:
        self.assertFalse((self.root / "docs" / "cycle-state").exists())
        self.assertEqual(
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: launch needs exact execution_budget "
                "{record, feedback, kind, cycle, dispatch}\n",
            ),
            self.prepare("no-budget", dispatch=None),
        )
        self.assertEqual(
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: use an existing committed ledger or "
                "mutable execution record\n",
            ),
            self.prepare("no-ledger"),
        )

        code, out, err = self.init()
        self.assertEqual(0, code, err)
        opened = json.loads(out)
        self.assertEqual("round-close-ledger-init-v1", opened["schema"])
        self.assertEqual(self.PLAN, opened["cycle_plan"])
        self.assertEqual([self.LEDGER, self.STAGES, self.SNAPSHOT], opened["staged"])
        self.assertEqual(
            {"iteration": 0, "delivery_round": 0, "cardinality": 1},
            {
                key: opened["observation"][key]
                for key in ("iteration", "delivery_round", "cardinality")
            },
        )
        self.assertEqual(
            subject.open_set_digest([f"{self.SOURCE}#OP-01"]),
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
            [f"**Cycle plan:** `{self.PLAN}`"],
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
            [f"`{self.GUIDE}`", "**owed**", "**owed**", "**owed**"],
            subject._last_row(self.root / self.STAGES, subject.STAGE_HEADER, step="t"),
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
        self.assertEqual(f"M  {self.LEDGER}", git(self.root, "status", "--porcelain"))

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
            "--ledger with the committed ledger\n",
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
        replan = self.GUIDE.replace("20260928-1710.md", "20260928-1800.md")
        cases = (
            (
                "standalone",
                ("terminal_context", "parent_cycle", "none — standalone goal"),
                "round close blocked: ledger-init: Parent cycle `none — standalone "
                "goal` is a standalone Goal; it keeps no cycle ledger and launches "
                "through the standalone mutable execution record "
                "(references/execution-cost-controls.md)\n",
            ),
            (
                "replan",
                ("pointers", "current_guide", replan),
                f"round close blocked: ledger-init: current guide {replan} is not the "
                f"First guide {self.GUIDE}; a replan continues the cycle's existing "
                "ledger\n",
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

    def test_a_refused_package_check_removes_every_file_the_init_created(self) -> None:
        extra = f"{self.SOURCE}#OP-02"
        cases = (
            (
                "open set",
                ("pointers", "global_open_set", [f"{self.SOURCE}#OP-01", extra]),
                "round close blocked: ledger-init: observed O(0) differs from the "
                f"facts' global open set: only observed [], only in facts ['{extra}']\n",
            ),
            (
                "goal digest",
                ("terminal_context", "goal_sha256", "0" * 64),
                "round close blocked: package: Goal digest differs from its current "
                "bytes\n",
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
                "records, so stop ignoring them first\n",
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
            goal_extra=f"**Migration predecessor:** `{goal}`, `{self.GUIDE}`, `{self.PLAN}`\n",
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
                "rounds carry over\n",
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
        self.assertEqual(f"M  {successor}", git(self.root, "status", "--porcelain"))
        refusal = "wave driver: INNER_REDISPATCH: {}\n"
        self.assertEqual(
            (
                2,
                "",
                refusal.format(
                    "dispatch already reserved; use its existing execution, do not "
                    "relaunch"
                ),
            ),
            self.prepare(
                "successor-again", "successor-first", guide=guide, ledger=successor
            ),
        )

        # Negative controls start again from the committed successor ledger.
        opened_at = git(self.root, "rev-parse", "HEAD")
        git(self.root, "checkout", "HEAD", "--", successor)
        self.assertEqual(committed, path.read_bytes())
        text = committed.decode("utf-8")
        baseline = next(line for line in text.splitlines() if line.startswith("| 0 |"))
        cases = (
            (
                "reset",
                text.replace(baseline, baseline.replace("| 0 | 3 |", "| 0 | 0 |", 1)),
                False,
                "the ledger's O(0) records 0 delivery rounds, not the 3 its Cost "
                "predecessor spent",
            ),
            (
                "drop",
                text.replace(
                    baseline,
                    baseline
                    + "\n"
                    + baseline.replace("| 0 | 3 | package |", "| 1 | 2 | spent |"),
                ),
                False,
                "ledger drops the 3 delivery rounds its Cost predecessor spent; "
                "successor cost cannot decrease",
            ),
            (
                "spent",
                text.replace(
                    baseline,
                    baseline
                    + "\n"
                    + baseline.replace("| 0 | 3 | package |", "| 1 | 4 | spent |"),
                ),
                False,
                "ledger already spent this guide's initial attempt; supply its "
                "exact verification",
            ),
            (
                "digest",
                text.replace(
                    hashlib.sha256(ledger.read_bytes()).hexdigest(), "0" * 64, 1
                ),
                True,
                "package: predecessor ledger digest differs",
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
        self.assertEqual(
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: dispatch already reserved; use its "
                "existing execution, do not relaunch\n",
            ),
            self.prepare("wave-1-again"),
        )
        git(self.root, "restore", "--source=HEAD", "--worktree", "--", self.LEDGER)
        self.assertEqual(
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: indexed cost reservation was removed "
                "or changed\n",
            ),
            self.prepare("wave-1-restored", dispatch="attempt1-wave1-retry"),
        )
        git(self.root, "restore", "--", self.LEDGER)
        self.commit("checkpoint: the reservation")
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
            (
                2,
                "",
                "wave driver: INNER_REDISPATCH: committed cost history was removed "
                "or changed\n",
            ),
            self.prepare("wave-1-rewound", dispatch="attempt1-wave1-retry"),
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


if __name__ == "__main__":
    unittest.main()
