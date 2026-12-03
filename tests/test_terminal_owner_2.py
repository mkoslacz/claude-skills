"""The public terminal over a target-IV replan history, split off `tests.test_terminal_owner`.

`IMPL-9` of the merged-review v8 package: `tests.test_terminal_owner` ran 53
tests in one process, so one module's wall clock carried every class. The two
replan classes below are independent of the rest and move here unchanged; their
shared helpers stay on `tests.test_terminal_owner.TerminalOwnerTests`, reached
through the module (`base`), never by importing the class itself — a TestCase
imported by name would be collected, and run, a second time in this module.
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests import test_round_close as round_tests
from tests import test_terminal_owner as base
from tests.test_launch_preconditions import launch_fixture
from tests.test_round_close import git
from tests.test_terminal_owner import BOUND_NEXT, PRODUCT_GAP_NEXT
from tools import round_close, round_evidence, terminal_owner as subject
from tools.worker_terminal_record import collect_receipts
from tools.refusal_route import next_step


class TerminalOwnerReplanTests(unittest.TestCase):
    """The public terminal over the Asystent 17 → 18 shape: a target-IV replan history."""

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    dispatch = base.TerminalOwnerTests.dispatch
    codex_fixture = base.TerminalOwnerTests.codex_fixture
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    assert_projected = base.TerminalOwnerTests.assert_projected

    def setUp(self) -> None:
        helper = round_tests.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.fixture, self.root = helper, helper.root
        self.paths = round_tests.build_replan_history(helper)
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.records = Path(scratch.name)
        self.binary, self.context = launch_fixture(self.records)
        self.base = git(self.root, "rev-parse", "HEAD")
        self.bind_context(
            helper,
            self.admission_record(),
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            reports=(self.paths["v4"], self.paths["v5"], self.paths["v6"]),
            output="docs/impl-guides/first-guide-ledger-20260101-1700.md",
            evidence=self.paths["v6"] + "#IMPL-4 partial",
        )

    def resumed(self) -> dict:
        return round_close.resume(
            root=self.root,
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            ledger=self.fixture.ledger,
        )

    def assert_bound_terminal(self, result: dict) -> None:
        self.assertFalse(result["product_success"])
        self.assertEqual((6, 6), (result["spent_rounds"], result["round_bound"]))
        self.assertEqual(
            ["review-cycle-terminal-goal-handoff/v1", "blocked"],
            result["goal_handoff"].split(":")[:2],
        )
        self.assertTrue(self.output.exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        calls = json.loads((self.records / "calls.json").read_text())
        self.assertEqual(1, len(calls), "one independent owner launch, never two")
        self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )
        sources = json.loads(self.context.read_text())["protected_dispatch"][
            "source_paths"
        ]
        for path in (self.paths["g0"], self.paths["g1"], self.paths["v5"]):
            self.assertIn(path, sources)
        after = self.resumed()
        self.assertEqual(
            (6, 6, None, False, [self.paths["g1"] + "#IMPL-4"]),
            (
                after["spent_rounds"],
                after["round_bound"],
                after["next_attempt"],
                after["launch_admitted"],
                after["dirty"],
            ),
        )

    def test_public_codex_terminal_attests_bound_and_hands_off_after_a_replan(self):
        head = git(self.root, "rev-parse", "HEAD")
        result, _ = self.dispatch()
        self.assert_bound_terminal(result)
        committed = git(self.root, "rev-parse", "HEAD")
        self.assertNotEqual(head, committed)
        # A repeated collect re-derives the same verdict: no second commit, launch or cost.
        self.assertEqual(result, subject.collect(self.context))
        output = io.StringIO()
        with redirect_stdout(output):
            status = round_close.main(
                ["terminal", "--collect", "--context", str(self.context)]
            )
        lines = output.getvalue().splitlines()
        self.assertEqual(0, status)
        self.assertEqual(result, json.loads(lines[0]))
        self.assertEqual([result["goal_handoff"]], lines[1:])
        self.assertEqual(committed, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(1, len(json.loads((self.records / "calls.json").read_text())))

    def test_real_staged_role_gate_accepts_the_replan_terminal_ledger(self):
        with patch.object(round_close, "run_step", side_effect=self.codex_fixture()):
            result = subject.launch(self.context, timeout=30)
        self.assert_bound_terminal(result)
        self.assertEqual(result, subject.collect(self.context))

    def test_public_claude_cli_terminal_attests_bound_after_a_replan(self):
        self.claude_fixture()
        self.real_step = round_close.run_step
        output = io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            redirect_stdout(output),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        self.assertEqual(0, status)
        lines = output.getvalue().splitlines()
        result = json.loads(lines[0])
        self.assertEqual(result["goal_handoff"], lines[1])
        self.assert_bound_terminal(result)
        self.assertEqual(result, subject.collect(self.context))


class ReplanChainTerminalGapTests(unittest.TestCase):
    """`docs/audits/pragmatic-review-report-v132.md#CR-01`: gaps over a two-guide chain.

    The terminal is bound to the target-IV replan guide, as the consumer's was, and
    a lifecycle-only range between collections ends before that guide exists.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context

    def setUp(self) -> None:
        TerminalOwnerReplanTests.setUp(self)

    def test_a_range_before_the_replan_guide_exists_is_derived(self) -> None:
        start, first, before, *_ = git(
            self.root, "log", "--reverse", "--format=%H"
        ).split()
        head = git(self.root, "rev-parse", "HEAD")
        listed = git(self.root, "ls-tree", "-r", "--name-only", before).split()
        collected = []
        for name, (start_at, end_at) in {
            "round-of-first-guide": (start, first),
            "rounds-of-replan-guide": (before, head),
        }.items():
            changed = git(
                self.root, "diff", "--name-only", "--no-renames", start_at, end_at
            ).split()
            path = self.records / f"{name}.json"
            workers = [
                (f"orchestrator:{name}", "integration", start_at, end_at, changed)
            ]
            path.write_text(json.dumps(_collection(self.root, workers)))
            collected.append(str(path))
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"].update(expected_base=head, collected=collected)
        self.context.write_text(json.dumps(metadata))
        gap_dir = self.context.with_name(f"{self.context.stem}.gap-collections")
        derived: list[str] = []

        def admitted(*_args: object, **_kwargs: object) -> None:
            derived.extend(sorted(path.name for path in gap_dir.glob("collection-*")))
            raise ValueError(COLLECTION_ADMITTED)

        with (
            patch.object(round_evidence, "admit_capability", side_effect=admitted),
            self.assertRaises(ValueError) as caught,
        ):
            subject.launch(self.context)
        self.assertEqual(
            (
                (self.paths["g1"], False),
                COLLECTION_ADMITTED,
                ["collection-outcome-gap-1.json"],
            ),
            (
                (metadata["terminal_owner"]["guide"], self.paths["g1"] in listed),
                str(caught.exception),
                derived,
            ),
        )


class TerminalOwnerHeadCorrectionTests(unittest.TestCase):
    """F-01 on the public terminal: a replan's first-pass report corrected in place.

    Round 6's report named its replan source (`v5`) as its previous head, as
    Asystent's `0608` did; a same-attempt successor corrects only that head. The
    terminal attests the same BOUND as the never-wrong history, with no round
    added, and lists the successor as the attempt's report.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    dispatch = base.TerminalOwnerTests.dispatch
    codex_fixture = base.TerminalOwnerTests.codex_fixture
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    assert_projected = base.TerminalOwnerTests.assert_projected
    resumed = TerminalOwnerReplanTests.resumed
    assert_bound_terminal = TerminalOwnerReplanTests.assert_bound_terminal

    def setUp(self) -> None:
        helper = round_tests.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.fixture, self.root = helper, helper.root
        self.paths = round_tests.build_replan_history(helper, first_pass_head="v5")
        self.successor = self.paths["i6"].replace("-1500.md", "-1510.md")
        round_close.correct_head(
            root=self.root,
            report=self.paths["i6"],
            output=self.root / self.successor,
        )
        helper.commit()
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.records = Path(scratch.name)
        self.binary, self.context = launch_fixture(self.records)
        self.base = git(self.root, "rev-parse", "HEAD")
        self.bind_context(
            helper,
            self.admission_record(),
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            reports=(self.paths["v4"], self.paths["v5"], self.paths["v6"]),
            output="docs/impl-guides/first-guide-ledger-20260101-1700.md",
            evidence=self.paths["v6"] + "#IMPL-4 partial",
        )

    def test_public_terminal_attests_bound_over_the_corrected_report(self) -> None:
        result, _ = self.dispatch()
        self.assert_bound_terminal(result)
        section = self.output.read_text().partition("## Report inventory")[2]
        reports = {
            line.split("`")[1]
            for line in section.partition("\n## ")[0].splitlines()
            if line.startswith("| `")
        }
        self.assertEqual(
            (self.successor in reports, self.paths["i6"] in reports), (True, False)
        )


COLLECTION_ADMITTED = "fixture: collection admission passed"


def _collection(
    root: Path, workers: list[tuple[str, str, str, str, list[str]]]
) -> dict:
    """One collect-shaped union; each worker is (owner, role, base, head, paths)."""
    manifest, records, receipts = [], [], []
    for owner, role, worker_base, head, paths in workers:
        worker = {
            "owner": owner,
            "cards": ["IMPL-1"] if role == "writer" else [],
            "owned_paths": paths,
            "role": role,
        }
        record = {
            "owner": owner,
            "expected_base": worker_base,
            "final_head": head,
            "actual_changed_paths": paths,
            "terminal_state": "complete",
            "workspace_closeout": "clean",
            "collector_status": "normal" if paths else "no-op",
        }
        receipts.extend(
            collect_receipts(
                [worker], worker_base, "isolated", [record], paths, root=root
            )
        )
        manifest.append(worker)
        records.append(record)
    return {
        "manifest": {"workers": manifest},
        "terminal_records": records,
        "receipts": receipts,
        "writers": sorted(
            (
                {
                    "owner": receipt["owner"],
                    "final_head": receipt["final_head"],
                    "joined_at": "2026-01-01T03:00:00Z",
                    "workspace_closeout": "clean",
                    "terminal_receipt": receipt,
                }
                for receipt in receipts
            ),
            key=lambda row: row["owner"],
        ),
    }


class MultiRoundTerminalCollectionTests(unittest.TestCase):
    """`docs/audits/pragmatic-review-report-v127.md#CR-01`: a two-round stopped cycle.

    Each round hands the terminal its wave collection (close-round's ``collect.json``)
    and its launch-verify ``collect-final.json``. The round's verification report
    lies between the two rounds, outside both.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context

    def setUp(self) -> None:
        base.TerminalOwnerTests.setUp(self)

    def commit(self, path: str, message: str) -> str:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"{message}\n", encoding="utf-8")
        git(self.root, "add", "--", path)
        git(self.root, "commit", "-qm", message)
        return git(self.root, "rev-parse", "HEAD")

    def two_rounds(
        self,
        *,
        integration_between: bool,
        hand_gap: bool = False,
        writer_only_first: bool = False,
    ) -> None:
        start = git(self.root, "rev-parse", "HEAD")
        w1 = self.commit("app/r1_writer.txt", "round 1 writer")
        r1 = self.commit("docs/impl-guides/r1-impl-note.md", "round 1 report")
        base2 = self.commit("docs/impl-guides/r1-verify-note.md", "round 1 verify")
        if integration_between:
            base2 = self.commit("app/r1_integration.txt", "orchestrator integration")
        w2 = self.commit("app/r2_writer.txt", "round 2 writer")
        r2 = self.commit("docs/impl-guides/r2-impl-note.md", "round 2 report")
        head = self.commit("docs/impl-guides/stop-note.md", "after the stop")
        rounds = {
            "w1": [
                ("r1-agent-1/writer", "writer", start, w1, ["app/r1_writer.txt"]),
                (f"orchestrator:integration-w1-{w1[:12]}", "integration", w1, w1, []),
            ],
            "final1": [
                (
                    f"orchestrator:integration-final-{r1[:12]}",
                    "integration",
                    w1,
                    r1,
                    ["docs/impl-guides/r1-impl-note.md"],
                )
            ],
            "w2": [
                ("r2-agent-1/writer", "writer", base2, w2, ["app/r2_writer.txt"]),
                (f"orchestrator:integration-w1-{w2[:12]}", "integration", w2, w2, []),
            ],
            "final2": [
                (
                    f"orchestrator:integration-final-{r2[:12]}",
                    "integration",
                    w2,
                    r2,
                    ["docs/impl-guides/r2-impl-note.md"],
                )
            ],
        }
        if writer_only_first:  # a cross-wave repair's collect has no integration
            rounds["w1"] = rounds["w1"][:1]
        collected = []
        for name, workers in rounds.items():
            path = self.records / f"{name}.json"
            path.write_text(json.dumps(_collection(self.root, workers)))
            collected.append(str(path))
        if hand_gap:
            collected.append(
                str(
                    round_evidence.gap_collection(
                        self.root,
                        self.fixture.guide,
                        0,
                        r1,
                        base2,
                        "orchestrator:hand-gap",
                        self.records / "hand" / "collection-hand-gap.json",
                    )
                )
            )
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"]["expected_base"] = head
        metadata["terminal_owner"]["collected"] = collected
        self.context.write_text(json.dumps(metadata))

    def launch_to_capability(self) -> str:
        """Launch to the sentinel, keeping the gaps derived when admission passed."""
        self.admitted_gaps: list[str] | None = None

        def admitted(*_args: object, **_kwargs: object) -> None:
            self.admitted_gaps = self.gaps()
            raise ValueError(COLLECTION_ADMITTED)

        with (
            patch.object(round_evidence, "admit_capability", side_effect=admitted),
            self.assertRaises(ValueError) as caught,
        ):
            subject.launch(self.context)
        return str(caught.exception)

    def gaps(self) -> list[str]:
        directory = self.context.with_name(f"{self.context.stem}.gap-collections")
        return sorted(path.name for path in directory.glob("collection-*.json"))

    def residue(self) -> list[str] | None:
        """`docs/audits/pragmatic-review-report-v132.md#CR-02`: the gap directory."""
        directory = self.context.with_name(f"{self.context.stem}.gap-collections")
        if not directory.exists():
            return None
        return sorted(path.name for path in directory.iterdir())

    def test_the_lifecycle_range_between_rounds_is_derived(self) -> None:
        self.two_rounds(integration_between=False)
        self.assertEqual(
            (
                COLLECTION_ADMITTED,
                ["collection-outcome-gap-2.json", "collection-outcome-gap-5.json"],
                None,
            ),
            (self.launch_to_capability(), self.admitted_gaps, self.residue()),
        )

    def test_a_product_range_between_rounds_is_refused_by_its_paths(self) -> None:
        self.two_rounds(integration_between=True)
        self.assertEqual(
            (
                "WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: "
                f"app/r1_integration.txt; {PRODUCT_GAP_NEXT}",
                None,
            ),
            (self.launch_to_capability(), self.residue()),
        )

    def test_a_capture_of_that_range_admits_the_cycle(self) -> None:
        self.two_rounds(integration_between=True, hand_gap=True)
        self.assertEqual(
            (COLLECTION_ADMITTED, ["collection-outcome-gap-6.json"]),
            (self.launch_to_capability(), self.admitted_gaps),
        )

    def test_a_collection_without_an_integration_receipt_still_counts(self) -> None:
        self.two_rounds(integration_between=False, writer_only_first=True)
        self.assertEqual(
            (
                COLLECTION_ADMITTED,
                ["collection-outcome-gap-1.json", "collection-outcome-gap-4.json"],
            ),
            (self.launch_to_capability(), self.admitted_gaps),
        )

    def test_a_refused_launch_leaves_no_residue_a_rerun_trips_on(self) -> None:
        self.two_rounds(integration_between=False)
        first = self.launch_to_capability()
        self.assertEqual(
            (COLLECTION_ADMITTED, first),
            (self.launch_to_capability(), self.launch_to_capability()),
        )

    def test_a_gap_refused_after_its_capture_leaves_no_residue(self) -> None:
        # The consumer's 16.12.38 run 2 left `capture-outcome-gap-2.json` behind.
        self.two_rounds(integration_between=False)
        with patch.object(
            round_evidence,
            "generate_round",
            side_effect=round_evidence.RoundEvidenceError("fixture: refused range"),
        ):
            refusal = self.launch_to_capability()
        self.assertEqual(
            (f"WAVE_DRIVER_OUTCOME: fixture: refused range; {next_step()}", None),
            (refusal, self.residue()),
        )


if __name__ == "__main__":
    unittest.main()
