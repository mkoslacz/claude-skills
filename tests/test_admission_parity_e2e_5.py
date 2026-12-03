"""Admission parity cells for a repair round's writer, roots, chain head and dispatch.

`docs/audits/pragmatic-review-report-v162.md#CR-01`. Each cell drives one point that
decides a repair-round object and the point that decides it later, on one input:

- a card writer returned blocked and the coordinator committed its patch: the final
  close's stop names the two routes that do close such a round, and the re-dispatch
  route closes it (abdiag, 16.12.57);
- `ledger-init` refuses one-root facts against a two-root Goal by naming both lists
  and the side `resume` reads (abdiag, 16.12.57);
- a parallel second verification of one attempt is refused where it is published,
  and `resume` refuses a committed fork with `observe`'s own reading (v159 Q3);
- a `planned | 0` dispatch of a wave/owner a `repair | 1` already dispatched is
  refused as the repair it is (v161 open question 2).

The fixture is reached through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests import test_admission_parity_e2e as cells
from tests import test_delivery_flow_e2e as base
from tools.refusal_route import next_step


class BlockedWriterCell(cells.AdmissionParityFixture):
    """The only writer of a repair wave returned blocked; its fix lies outside Scope."""

    OUT_OF_SCOPE = "scripts/report_html.py"

    def close(self, run_id: str, *extra: str) -> tuple[int, dict]:
        completed = self.tool(
            "wave_driver.py",
            "close-round",
            "1",
            run_id,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(base.ROOT),
            "--skip",
            "retain=fixture writer did not launch a Workflow",
            "--final",
            "--gate-command",
            "python3 -c 'print(\"fixture gate\")'",
            "--no-context-budget",
            *extra,
        )
        return completed.returncode, json.loads(completed.stdout)

    def exercise_blocked_writer(self, path: str) -> None:
        _implementation, verification, _collections, _observed, _resumed = (
            self.first_chain_round(
                path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"}
            )
        )
        repair = ("--cards", "IMPL-1", "--verification", verification)
        blocked_run = f"{path}-repair-run"
        first = self.dispatch(
            blocked_run,
            self.guide,
            {"feedback": verification, "kind": "planned", "cycle": 0},
            *repair,
        )
        self.assertEqual(0, first.returncode, first.stderr)
        launch = json.loads(
            (self.records / blocked_run / "launch-input.json").read_text()
        )
        agent = launch["agents"][0]
        record = Path(agent["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "agentId": "agent-1/writer",
                    "timestamp": "2026-11-30T12:00:00+00:00",
                    "model": agent["model"],
                    "effort": agent["effort"],
                    "message": {
                        "content": [{"type": "text", "text": "BLOCKED: out of Scope"}],
                        "stop_reason": "end_turn",
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )
        # The writer commits nothing; the coordinator commits its measured patch.
        target = self.root / self.OUT_OF_SCOPE
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("VALUE = 'measured patch'\n", encoding="utf-8")
        base.git(self.root, "add", "--", self.OUT_OF_SCOPE)
        base.git(self.root, "commit", "--quiet", "--message", "integration patch")
        integration = base.git(self.root, "rev-parse", "HEAD")
        code, blocked = self.close(
            blocked_run,
            "--integration-path",
            self.OUT_OF_SCOPE,
            "--integration-repair",
            f"{self.OUT_OF_SCOPE}=integration {integration[:12]} applies the patch",
        )
        handover = (
            self.records / blocked_run / "close-round" / "handover.md"
        ).read_text(encoding="utf-8")
        note = handover.split("## Next command\n\n", 1)[1].split("\n\n```", 1)[0]
        # Route (i), the note's first: re-dispatch at the next identity and adopt.
        base.git(self.root, "revert", "--no-edit", "--quiet", integration)
        decisions = self.directory / "decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "IMPL-1": [
                        f"The remaining fix lies in {self.OUT_OF_SCOPE}, outside this "
                        "card's Scope: change it there."
                    ]
                }
            ),
            encoding="utf-8",
        )
        redispatch = f"{path}-repair-run-2"
        second = self.dispatch(
            redispatch,
            self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 1},
            *repair,
            "--decisions",
            str(decisions),
        )
        self.assertEqual(0, second.returncode, second.stderr)
        self.writer_commits(redispatch, suffix="-repair")
        launch = json.loads(
            (self.records / redispatch / "launch-input.json").read_text()
        )
        worktree = Path(launch["agents"][0]["worktree"])
        (worktree / self.OUT_OF_SCOPE).parent.mkdir(parents=True, exist_ok=True)
        (worktree / self.OUT_OF_SCOPE).write_text(
            "VALUE = 'writer'\n", encoding="utf-8"
        )
        base.git(worktree, "add", "--", self.OUT_OF_SCOPE)
        base.git(worktree, "commit", "--quiet", "--message", "writer: decided path")
        adopted_code, adopted = self.close(
            redispatch,
            "--integration-path",
            self.OUT_OF_SCOPE,
            "--integration-repair",
            f"{self.OUT_OF_SCOPE}=named to the writer by prepare --decisions",
        )
        self.assertEqual(
            (
                3,
                "blocked",
                "wave 1: blocked — no writer commit. The round ends here with no gate, "
                "report or verification, and an integration commit stands in for no "
                "card writer. Re-dispatch the card's writer at the next dispatch "
                "identity with `prepare --decisions` naming any path outside its Scope, "
                "then adopt that path with `--integration-path P --integration-repair "
                "P=REASON`; or keep an orchestrator commit only under an approved "
                "unadmitted-writer act: `round_evidence.py capture --unadmitted <act>`, "
                "then `close-round --writer <commit> --capture <capture>` with the "
                "collect flags it prints. Start it in a fresh orchestrator session from "
                "this file.",
                0,
                "ok",
            ),
            (code, blocked["status"], note, adopted_code, adopted["status"]),
        )


class RootsCell(base.DeliveryFlowFixture):
    """`ledger-init` over a two-root Goal and the coordinator's one-root facts."""

    def exercise_roots(self) -> None:
        cards = base.TWO_CARD_PACKAGE
        root = Path(tempfile.mkdtemp(dir=self.directory)) / "repository"
        base._fixture_package(root, self.artifact_root, cards)
        first = base.package_source(self.artifact_root, cards)
        second = base.rooted(
            self.artifact_root, "docs/audits/fixture-e2e-second-findings.md"
        )
        guide = base.rooted(self.artifact_root, base.GUIDE)
        goal = base.rooted(self.artifact_root, base.GOAL)
        effect = f"| `{first}#OP-02` | second fixture output | `python3 -c \"print('fixture')\"` | absent |\n"
        single = (
            (root / first)
            .read_text(encoding="utf-8")
            .replace(
                "| OP-02 | medium | Deliver the second fixture product change. |\n", ""
            )
            .replace(effect, "")
            .replace("- Scope: `OP-01`, `OP-02`", "- Scope: `OP-01`")
        )
        (root / first).write_text(single, encoding="utf-8")
        (root / second).write_text(single.replace(first, second), encoding="utf-8")
        (root / guide).write_text(
            (root / guide)
            .read_text(encoding="utf-8")
            .replace(f"`{first}#OP-02`", f"`{second}#OP-01`"),
            encoding="utf-8",
        )
        both = f"**Source reports:** `{first}`, `{second}`"
        (root / goal).write_text(
            (root / goal)
            .read_text(encoding="utf-8")
            .replace(f"**Source reports:** `{first}`", both),
            encoding="utf-8",
        )
        base.git(root, "init", "--quiet", "--initial-branch", "main")
        base.git(root, "config", "user.email", "fixture@example.com")
        base.git(root, "config", "user.name", "Fixture")
        base.git(root, "add", "--all", "--")
        base.git(root, "commit", "--quiet", "--message", "two-root package")
        facts = base._package_facts(root, self.artifact_root, cards)
        findings = [
            f"{base.alias(self.artifact_root, report)}#OP-01"
            for report in (first, second)
        ]
        facts["pointers"].update(
            root_sources=[first], target_open_refs=findings, global_open_set=findings
        )
        facts["target_findings"] = findings
        facts["terminal_context"]["goal_sha256"] = hashlib.sha256(
            (root / goal).read_bytes()
        ).hexdigest()
        readings = []
        for roots in ([first], [first, second]):
            facts["pointers"]["root_sources"] = roots
            facts_file = root.parent / "facts.json"
            facts_file.write_text(json.dumps(facts), encoding="utf-8")
            completed = subprocess.run(
                [
                    sys.executable,
                    str(base.ROOT / "tools" / "round_close.py"),
                    "ledger-init",
                    "--root",
                    str(root),
                    "--facts",
                    str(facts_file),
                ],
                cwd=root,
                env=base.child_environment(None),
                capture_output=True,
                text=True,
                check=False,
            )
            lines = completed.stderr.strip().splitlines()
            readings.append(
                (completed.returncode, lines[-1] if completed.returncode else "")
            )
        self.assertEqual(
            [
                (
                    1,
                    "round close blocked: package: ordered source roots differ from "
                    f"Goal: facts root_sources {[first]}, Goal Source reports "
                    f"{[first, second]}; resume reads root_sources and outcome_pending "
                    "from the Goal, so write its list into the facts' root_sources: a "
                    "root removed from the Goal is never measured by a closing outcome; "
                    + next_step(base.round_close.NEXT_PACKAGE),
                ),
                (0, ""),
            ],
            readings,
        )


class ParallelVerificationCell(cells.AdmissionParityFixture):
    """A second verification of one attempt naming the same previous head."""

    def exercise_parallel_verification(self, path: str) -> None:
        implementation, verification, _collections, observed, _resumed = (
            self.first_chain_round(
                path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"}
            )
        )
        assert observed is not None
        parallel = base.rooted(
            self.artifact_root,
            "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0300.md",
        )
        published = True
        try:
            self._verification_report(
                implementation,
                card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
                path=parallel,
                log_path=f"{path}-parallel",
            )
        except AssertionError:
            published = False
        # A fork committed outside the route: resume reads observe's own tip.
        (self.root / parallel).write_text(
            (self.root / verification).read_text(encoding="utf-8"), encoding="utf-8"
        )
        base.git(self.root, "add", "--", parallel)
        base.git(self.root, "commit", "--quiet", "--message", "a parallel verification")
        readings = []
        for head in (parallel, verification):
            resumed = self.tool(
                "round_close.py",
                "resume",
                "--root",
                str(self.root),
                "--guide",
                self.guide,
                "--verification",
                head,
                "--ledger",
                str(self.root / self.ledger),
            )
            lines = resumed.stderr.strip().splitlines()
            readings.append((resumed.returncode, lines[-1] if lines else ""))
        fork = (
            f"round close blocked: resume: {self.guide} has no unique committed "
            f"verification-chain head: `{verification}`, `{parallel}`; a later "
            "verification of one attempt names the earlier one as its Previous "
            f"verification-chain head; {next_step()}"
        )
        self.assertEqual((False, [(1, fork), (1, fork)]), (published, readings))


class PlannedAfterRepairCell(cells.AdmissionParityFixture):
    """A wave/owner already dispatched as `repair | 1` asks for a free `planned | 0`."""

    def exercise_planned_after_repair(self, path: str) -> None:
        _implementation, verification, _collections, _observed, _resumed = (
            self.first_chain_round(
                path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"}
            )
        )
        readings = []
        for run_id, kind, cycle in (
            ("repair-1", "repair", 1),
            ("planned", "planned", 0),
        ):
            ledger = (self.root / self.ledger).read_bytes()
            prepared = self.dispatch(
                f"{path}-{run_id}",
                self.guide,
                {"feedback": verification, "kind": kind, "cycle": cycle},
                "--cards",
                "IMPL-1",
                "--verification",
                verification,
            )
            readings.append(
                (
                    prepared.returncode,
                    prepared.stderr.strip().splitlines()[-1]
                    if prepared.returncode
                    else "",
                    (self.root / self.ledger).read_bytes() == ledger,
                )
            )
        self.assertEqual(
            [
                (0, "", False),
                (
                    2,
                    "wave driver: INNER_REDISPATCH: repeated planned work must be an "
                    f"explicit repair cycle: {path}-repair-1 already dispatched wave 1 "
                    "as repair | 1; the next is repair | 2; "
                    + next_step(
                        "python3 <resolved-toolkit>/tools/wave_driver.py prepare "
                        "<guide> <wave> <base> "
                        "--execution-budget <request with kind repair and cycle 2>"
                    ),
                    True,
                ),
            ],
            readings,
        )


class LegacyBlockedWriterTests(BlockedWriterCell):
    def test_a_blocked_writers_stop_names_the_routes_that_close_it(self) -> None:
        self.exercise_blocked_writer("legacy_blocked_writer")


class NewBlockedWriterTests(BlockedWriterCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_blocked_writers_stop_names_the_routes_that_close_it(self) -> None:
        self.exercise_blocked_writer("new_blocked_writer")


class LegacyRootsTests(RootsCell):
    def test_ledger_init_names_both_root_lists_and_the_side_resume_reads(self) -> None:
        self.exercise_roots()


class NewRootsTests(RootsCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_ledger_init_names_both_root_lists_and_the_side_resume_reads(self) -> None:
        self.exercise_roots()


class LegacyParallelVerificationTests(ParallelVerificationCell):
    def test_a_parallel_verification_is_refused_where_resume_and_observe_agree(
        self,
    ) -> None:
        self.exercise_parallel_verification("legacy_parallel_verification")


class NewParallelVerificationTests(ParallelVerificationCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_parallel_verification_is_refused_where_resume_and_observe_agree(
        self,
    ) -> None:
        self.exercise_parallel_verification("new_parallel_verification")


class LegacyPlannedAfterRepairTests(PlannedAfterRepairCell):
    def test_a_planned_dispatch_after_its_repair_is_refused_as_a_repair(self) -> None:
        self.exercise_planned_after_repair("legacy_planned_after_repair")


class NewPlannedAfterRepairTests(PlannedAfterRepairCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_planned_dispatch_after_its_repair_is_refused_as_a_repair(self) -> None:
        self.exercise_planned_after_repair("new_planned_after_repair")


if __name__ == "__main__":
    unittest.main()
