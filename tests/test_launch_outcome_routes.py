"""Targeted launch-outcome regressions for cycle reservations and EFF subsets."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools import round_close, round_evidence, wave_driver
from tools.refusal_route import next_step


class LaunchOutcomeRouteTests(unittest.TestCase):
    def test_target_can_be_omitted_from_the_launch_outcome_parser(self):
        args = wave_driver._parser().parse_args(
            [
                "launch-outcome",
                "--source",
                "s",
                "--verification",
                "v",
                "--guide",
                "g",
                "--head",
                "h",
                "--model",
                "m",
                "--effort",
                "e",
                "--run-nonce",
                "n",
                "--out",
                "o",
            ]
        )

        self.assertIsNone(args.target)

    def launch_fixture(self):
        from tests.test_wave_driver import GUIDE_PATH
        from tests.test_wave_driver_2 import LaunchOutcomeTests

        fixture = LaunchOutcomeTests("test_a_committed_empty_observation_is_admitted")
        fixture.setUp()
        fixture.guide_path = GUIDE_PATH
        self.addCleanup(fixture.doCleanups)
        return fixture

    def decided_source(self, fixture):
        (fixture.root / fixture.SOURCE).write_text(
            "# Source finding\n\n"
            "## Findings\n\n"
            "| ID | Severity | Problem |\n|---|---|---|\n"
            "| OP-01 | medium | the marker is absent |\n\n"
            "## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            f"| `{fixture.SOURCE}#OP-01` | marker | independent fixture read | absent |\n\n"
            "## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when |\n"
            "|---|---|---|---|---|\n"
            f"| `{fixture.SOURCE}#OP-01` | rejected | operator | Not selected this cycle. | the operator resubmits it |\n\n"
            "## Handoff\n\n"
            "- Source: `operator request`\n"
            "- Scope: `OP-01`\n"
            "- State: `reviewed`\n"
            "- Evidence: `fixture`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )

    def later_observation(self, fixture, *, row=True, base=None):
        ledger = fixture.ledger.read_text(encoding="utf-8")
        head = fixture.head
        if base is not None:
            wave_driver._git(fixture.root, "checkout", "--quiet", "--detach", base)
        fixture.ledger.parent.mkdir(parents=True, exist_ok=True)
        later_row = f"| 1 | none | `{'b' * 64}` · 0 |\n" if row else "\n"
        fixture.ledger.write_text(
            ledger.rstrip("\n") + "\n" + later_row, encoding="utf-8"
        )
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            fixture.ledger.relative_to(fixture.root).as_posix(),
        )
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "record later observation"
        )
        observation = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        wave_driver._git(fixture.root, "checkout", "--quiet", "--detach", head)
        return observation

    def test_effect_pending_refs_and_resume_summary_share_the_replayed_queue(self):
        from tests.test_round_close_outcome_resume import OutcomeResumeFixture

        with tempfile.TemporaryDirectory() as directory:
            fixture = OutcomeResumeFixture(Path(directory))
            machine, summary = fixture.resume()
            refs = round_close.effect_pending_refs(machine)
            self.assertEqual({fixture.effect}, refs)
            self.assertEqual(
                refs,
                {ref for item in summary["effect_pending"] for ref in item["refs"]},
            )
            replay_args = {
                "root": fixture.root,
                "guide": fixture.guide,
                "verification": fixture.verification,
                "ledger": fixture.ledger,
                "outcomes": [fixture.outcome],
                "outcome_accounting": fixture.accounting,
            }
            with patch.object(round_close, "open_refs", return_value=()):
                with self.assertRaisesRegex(
                    round_close.RoundCloseError,
                    "replay does not reconcile the current canonical open set",
                ):
                    round_close.resume_machine(**replay_args)
                effect_only, _ = round_close.resume_machine(
                    **replay_args, _effect_pending_only=True
                )
            self.assertEqual(refs, round_close.effect_pending_refs(effect_only))

    def test_writer_head_survives_a_reservation_committed_after_its_base(self):
        fixture = self.launch_fixture()
        base = fixture.head
        capture = fixture.capture_wave_writer(
            agent="Agent 1", position=1, base=base, owned_path="src/a.py"
        )
        writer_head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        # The ledger reservation is committed between the writer's base and the
        # head that carries the writer's commit, so the producing head is a merge
        # whose diff against the writer base also holds the reservation path.
        wave_driver._git(fixture.root, "reset", "--quiet", "--hard", base)
        reservation = fixture.root / "docs/cycle-state/reservation.md"
        reservation.parent.mkdir(parents=True, exist_ok=True)
        reservation.write_text("# Reservation\n", encoding="utf-8")
        wave_driver._git(fixture.root, "add", "--", "docs/cycle-state/reservation.md")
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "reserve ledger"
        )
        wave_driver._git(
            fixture.root,
            "merge",
            "--quiet",
            "--no-ff",
            "--no-edit",
            writer_head,
        )
        final_head = wave_driver._git(fixture.root, "rev-parse", "HEAD")

        captures, producing_head = wave_driver._outcome_wave_captures(
            fixture.root,
            (fixture.root / fixture.guide_path).read_text(encoding="utf-8"),
            final_head,
            1,
            ["IMPL-1"],
            [capture],
        )

        self.assertEqual([capture], captures)
        self.assertEqual(final_head, producing_head)

    def test_launch_outcome_requires_explicit_collections_or_capture(self):
        fixture = self.launch_fixture()
        code, result, error = fixture.launch_outcome(include_default_capture=False)
        self.assertEqual(1, code)
        self.assertEqual([], result["steps"])
        self.assertIsNone(result["failed_step"])
        self.assertIn("--collection", result["refusal"])
        self.assertIn("collect.json", result["refusal"])
        self.assertEqual([], fixture.calls())
        self.assertIn("--collection", error)

    def test_wave_without_reservation_keeps_its_original_producing_head(self):
        fixture = self.launch_fixture()
        base = fixture.head
        capture = fixture.capture_wave_writer(
            agent="Agent 1", position=1, base=base, owned_path="src/a.py"
        )
        writer_head = wave_driver._git(fixture.root, "rev-parse", "HEAD")

        _captures, producing_head = wave_driver._outcome_wave_captures(
            fixture.root,
            (fixture.root / fixture.guide_path).read_text(encoding="utf-8"),
            writer_head,
            1,
            ["IMPL-1"],
            [capture],
        )

        self.assertEqual(writer_head, producing_head)

    def test_unproduced_source_change_still_refuses_the_capture(self):
        fixture = self.launch_fixture()
        base = fixture.head
        from tests.test_wave_driver import git
        from tools import round_evidence

        worktree = fixture.directory / "unproduced-worktree"
        git(fixture.root, "worktree", "add", "--detach", str(worktree), base)
        (worktree / "src/a.py").write_text("# returned by Agent 1\n", encoding="utf-8")
        git(worktree, "add", "--", "src/a.py")
        git(worktree, "commit", "--quiet", "-m", "Agent 1 output")
        producing = git(worktree, "rev-parse", "HEAD")
        record = fixture.directory / "agent-1-native.jsonl"
        record.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "timestamp": "2026-10-15T00:00:00+00:00",
                    "payload": {
                        "id": "worker:agent-1",
                        "model": "gpt-6.1-sol",
                        "effort": "ultra",
                    },
                }
            )
            + "\n"
            + json.dumps({"type": "event_msg", "payload": {"type": "task_complete"}})
            + "\n",
            encoding="utf-8",
        )
        snapshot = round_evidence.capture(
            worktree,
            base,
            agent="Agent 1",
            runtime="codex",
            record=record,
        )
        capture = fixture.directory / "agent-1-capture.json"
        capture.write_text(json.dumps(snapshot), encoding="utf-8")
        (fixture.root / "docs/cycle-state").mkdir(parents=True, exist_ok=True)
        (fixture.root / "docs/cycle-state/reservation.md").write_text(
            "# Reservation\n", encoding="utf-8"
        )
        (fixture.root / "src/x.py").write_text("# unproduced\n", encoding="utf-8")
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            "docs/cycle-state/reservation.md",
            "src/x.py",
        )
        wave_driver._git(
            fixture.root,
            "commit",
            "--quiet",
            "--message",
            "reservation and source",
        )
        wave_driver._git(
            fixture.root,
            "merge",
            "--quiet",
            "--no-ff",
            "--no-edit",
            producing,
        )
        final_head = wave_driver._git(fixture.root, "rev-parse", "HEAD")

        with self.assertRaisesRegex(
            wave_driver.WaveDriverError,
            "wave 1 has no producing head matching its captures",
        ):
            wave_driver._outcome_wave_captures(
                fixture.root,
                (fixture.root / fixture.guide_path).read_text(encoding="utf-8"),
                final_head,
                1,
                ["IMPL-1"],
                [capture],
            )

    def test_capture_selection_keeps_existing_refusal_messages(self):
        fixture = self.launch_fixture()
        from tests.test_wave_driver import git

        guide = (fixture.root / fixture.guide_path).read_text(encoding="utf-8")
        head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        outside_worktree = fixture.directory / "outside-history-worktree"
        git(fixture.root, "worktree", "add", "--detach", str(outside_worktree), head)
        (outside_worktree / "src/a.py").write_text(
            "# outside history\n", encoding="utf-8"
        )
        git(outside_worktree, "add", "--", "src/a.py")
        git(outside_worktree, "commit", "--quiet", "-m", "outside history")
        outside_head = git(outside_worktree, "rev-parse", "HEAD")

        def capture(name, agent, expected_base, produced_entries):
            path = fixture.directory / f"{name}.json"
            path.write_text(
                json.dumps(
                    {
                        "agent": agent,
                        "expected_base": expected_base,
                        "produced_entries": produced_entries,
                    }
                ),
                encoding="utf-8",
            )
            return path

        cases = (
            (
                "duplicate",
                [
                    capture("duplicate-1", "Agent 1", head, {}),
                    capture("duplicate-2", "Agent 1", head, {}),
                ],
                "WAVE_DRIVER_OUTCOME: wave 1 has duplicate captures for Agent 1",
            ),
            (
                "overlap",
                [
                    capture("overlap-1", "Agent 1", head, {"src/a.py": "a"}),
                    capture("overlap-2", "Agent 2", head, {"src/a.py": "b"}),
                ],
                "WAVE_DRIVER_OUTCOME: wave 1 captures overlap on ['src/a.py']",
            ),
            (
                "different-bases",
                [
                    capture("base-1", "Agent 1", head, {}),
                    capture("base-2", "Agent 2", "b" * 40, {}),
                ],
                "WAVE_DRIVER_OUTCOME: wave 1 captures do not share one expected base",
            ),
            (
                "non-full-base",
                [
                    capture("short-1", "Agent 1", "short", {}),
                    capture("short-2", "Agent 2", "short", {}),
                ],
                "WAVE_DRIVER_OUTCOME: wave 1 capture has no full expected base",
            ),
            (
                "base-outside-history",
                [
                    capture("outside-1", "Agent 1", outside_head, {}),
                    capture("outside-2", "Agent 2", outside_head, {}),
                ],
                "WAVE_DRIVER_OUTCOME: wave 1 base is not in the outcome head's history:",
            ),
        )
        for name, captures, message in cases:
            with (
                self.subTest(name=name),
                self.assertRaises(wave_driver.WaveDriverError) as raised,
            ):
                wave_driver._outcome_wave_captures(
                    fixture.root, guide, head, 1, ["IMPL-1", "IMPL-2"], captures
                )
            self.assertTrue(str(raised.exception).startswith(message))

    def test_incomplete_writer_capture_collects_integration_only(self):
        from tests.test_wave_driver import GUIDE_PATH, git

        fixture = self.launch_fixture()
        verification = fixture.root / fixture.VERIFICATION
        original = f"| `{GUIDE_PATH}#IMPL-1` | verified | independently read |\n"
        verification.write_text(
            verification.read_text(encoding="utf-8").replace(
                original,
                original
                + f"| `{GUIDE_PATH}#IMPL-2` | verified | independently read |\n",
                1,
            ),
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", fixture.VERIFICATION)
        git(fixture.root, "commit", "--quiet", "--message", "verify both wave-1 cards")
        fixture.write_ledger()
        # Agent 1's capture alone: with no capture at all the wave's captures are
        # derived from its close-round records (pragmatic-review v15 CR-01).
        code, result, err = fixture.launch_outcome("--ledger", str(fixture.ledger))

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        collect = next(call for call in fixture.calls() if call["argv"][0] == "collect")
        self.assertEqual(
            ["--integration-only"],
            [
                argument
                for argument in collect["argv"]
                if argument == "--integration-only"
            ],
        )

    def test_integration_capture_starts_after_the_derived_lifecycle_gap(self):
        fixture = self.launch_fixture()
        collection_head = fixture.head
        fixture.write_ledger()
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        supplied = fixture.directory / "supplied-collection.json"
        owner = "orchestrator:integration-w1"
        supplied.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": collection_head}],
                    "receipts": [
                        {
                            "owner": owner,
                            "expected_base": fixture.base,
                            "final_head": collection_head,
                        }
                    ],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            ),
            encoding="utf-8",
        )

        # v166 IMPL-13: the one gap deriver reads reached heads through its owner.
        original_reached = round_evidence._gap_collection_reached_head

        def reached_head(root, collections, **kwargs):
            if tuple(collections) == (supplied,):
                return collection_head
            return original_reached(root, collections, **kwargs)

        with patch.object(
            round_evidence, "_gap_collection_reached_head", side_effect=reached_head
        ) as reached:
            code, result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--collection",
                str(supplied),
                include_default_capture=False,
            )

        self.assertEqual((0, "ok"), (code, result.get("status")), (result, err))
        reached.assert_any_call(
            fixture.root.resolve(), (supplied,), error_prefix="WAVE_DRIVER_OUTCOME"
        )
        gaps = list(fixture.out.glob("collection-outcome-gap-*.json"))
        self.assertEqual(1, len(gaps), gaps)
        capture = next(call for call in fixture.calls() if call["argv"][0] == "capture")
        expected_base = capture["argv"].index("--expected-base") + 1
        self.assertEqual(fixture.head, capture["argv"][expected_base])
        collect = next(call for call in fixture.calls() if call["argv"][0] == "collect")
        self.assertIn("--integration-only", collect["argv"])

    def test_a_stop_in_force_ends_the_outcome_launch(self):
        from tests.test_cycle_fold import GUIDE, SOURCE, Package, git

        def answer(cycle):
            try:
                wave_driver._validate_outcome_observation(
                    cycle.root,
                    git(cycle.root, "rev-parse", "HEAD"),
                    cycle.ledger,
                    source=SOURCE,
                    guide=GUIDE,
                    verification=str(cycle.head),
                )
            except wave_driver.WaveDriverError:
                return "refused"
            return "admitted"

        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        answers = [answer(cycle)]
        for stop in ("stall", "operator gate", "none"):
            cycle.row(terminator=stop)
            answers.append(answer(cycle))
        # A later live row lifts a stop.
        self.assertEqual(["admitted", "refused", "refused", "admitted"], answers)

    def test_an_outcome_launch_needs_a_ledger_every_row_of_which_is_read(self):
        from tests.test_cycle_fold import finished

        for space in ("", " "):
            with self.subTest(space=space):
                cycle = finished(self)
                cycle.row()
                asked = partial(self.observed, cycle)
                if space:
                    row = cycle.rows[-1]
                    cycle.rework("ledger.md", row, space + row)
                    with self.assertRaisesRegex(
                        wave_driver.WaveDriverError, "is no row of its table"
                    ):
                        asked()
                else:
                    self.assertEqual(2, asked()["iteration"])

    def test_the_window_a_replay_reads_decides_the_stall_of_an_outcome_launch(self):
        from tests.test_cycle_fold import OP_1, OP_2, Package

        # Two quiet rows with a target: a stall in a window of two, none in one of
        # three, which only the replay behind an accounting file knows.
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        effect = f"{cycle.measure(OP_2, effect=OP_1)}#EFF-01"
        for _ in range(2):
            cycle.row(effect)
        for window in (2, 3):
            with (
                self.subTest(window=window),
                patch.object(
                    round_close,
                    "resume_machine",
                    return_value=(None, {"stall_window": window}),
                ),
                patch.object(
                    round_close,
                    "effect_pending_refs",
                    return_value=round_close._ledger_refs(effect),
                ),
            ):
                asked = partial(
                    self.observed,
                    cycle,
                    outcome_accounting={"rows": []},
                    outcome_accounting_supplied=True,
                )
                if window == 2:
                    with self.assertRaisesRegex(
                        wave_driver.WaveDriverError, "`stall` is in force"
                    ):
                        asked()
                else:
                    self.assertEqual(3, asked()["iteration"])

    def observed(self, cycle, **options):
        """What the outcome launch reads of one cycle's newest row, or its refusal."""
        from tests.test_cycle_fold import GUIDE, SOURCE, git

        return wave_driver._validate_outcome_observation(
            cycle.root,
            git(cycle.root, "rev-parse", "HEAD"),
            cycle.ledger,
            source=SOURCE,
            guide=GUIDE,
            verification=str(cycle.head),
            **options,
        )

    def test_a_decision_closed_target_ref_needs_its_later_observation(self):
        fixture = self.launch_fixture()
        self.decided_source(fixture)
        wave_driver._git(fixture.root, "add", "--", fixture.SOURCE)
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "decide source finding"
        )
        decision_commit = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        fixture.head = decision_commit
        fixture.write_ledger(f"`{fixture.SOURCE}#OP-01`")
        head = fixture.head
        unobserved = self.later_observation(fixture, row=False)
        observed = self.later_observation(fixture)
        forked = self.later_observation(
            fixture, base=wave_driver._git(fixture.root, "rev-parse", f"{head}^")
        )
        # One tail (OP-03): the --observation route replaces resume's own.
        observation_route = next_step(
            f"{wave_driver.LAUNCH_OUTCOME_ROUTE} --observation "
            "<the commit that wrote O(n)>"
        )
        cases = (
            (
                "absent",
                None,
                "wave driver: WAVE_DRIVER_OUTCOME: O(0) still holds docs/audits/source.md#OP-01, "
                "which a committed decision closed; resume admits no closing outcome before an "
                "observation omits it: commit O(1) with round_close.py observe, then pass that "
                "commit as --observation; "
                + next_step(
                    f"{wave_driver.ROUND_CLOSE_CLI} observe --ledger "
                    "docs/cycle-state/outcome-ledger.md --iter 1 --delivery-round <round> "
                    "--phase <phase> --guide <guide> --round-cost <cost>"
                ),
            ),
            (
                "unobserved",
                unobserved,
                "wave driver: WAVE_DRIVER_OUTCOME: --observation: resume: O(1) has no committed "
                "first write in docs/cycle-state/outcome-ledger.md; "
                + observation_route,
            ),
            (
                "abbreviated",
                observed[:12],
                "wave driver: WAVE_DRIVER_OUTCOME: --observation must be a full commit SHA; "
                + next_step(
                    f"{wave_driver.LAUNCH_OUTCOME_ROUTE} --observation <full commit SHA>"
                ),
            ),
            (
                "forked",
                forked,
                "wave driver: WAVE_DRIVER_OUTCOME: --observation: resume: --head and "
                "--observation contradicts committed history order; "
                + observation_route,
            ),
        )
        for name, observation, expected in cases:
            with self.subTest(name=name):
                shutil.rmtree(fixture.out, ignore_errors=True)
                arguments = ["--ledger", str(fixture.ledger)]
                if observation is not None:
                    arguments.extend(("--observation", observation))
                code, _result, err = fixture.launch_outcome(*arguments)
                self.assertEqual(
                    (2, [expected]), (code, [err.strip().splitlines()[-1]])
                )
                self.assertFalse(fixture.out.exists())

    def test_a_wave_the_supplied_collections_hold_runs_no_collect(self):
        # pragmatic-review v15 CR-01: `round_evidence.py collect` requires
        # `--capture`, so a per-wave collect with none exits 2 at argparse.
        from tests.test_wave_driver import GUIDE_PATH, git

        fixture = self.launch_fixture()
        verification = fixture.root / fixture.VERIFICATION
        original = f"| `{GUIDE_PATH}#IMPL-1` | verified | independently read |\n"
        verification.write_text(
            verification.read_text(encoding="utf-8").replace(
                original,
                original
                + f"| `{GUIDE_PATH}#IMPL-3` | verified | independently read |\n",
                1,
            ),
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", fixture.VERIFICATION)
        git(fixture.root, "commit", "--quiet", "--message", "verify both waves")
        collection_head = git(fixture.root, "rev-parse", "HEAD")
        fixture.write_ledger()
        supplied = fixture.directory / "supplied-collection.json"
        owner = "orchestrator:integration-w1"
        supplied.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": collection_head}],
                    "receipts": [
                        {
                            "owner": owner,
                            "expected_base": fixture.base,
                            "final_head": collection_head,
                        }
                    ],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            ),
            encoding="utf-8",
        )
        original_reached = wave_driver._collection_reached_head

        def reached_head(root, collections, **kwargs):
            if tuple(collections) == (supplied,):
                return collection_head
            return original_reached(root, collections, **kwargs)

        with patch.object(
            wave_driver, "_collection_reached_head", side_effect=reached_head
        ):
            code, result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--collection",
                str(supplied),
                include_default_capture=False,
            )
        collects = [
            call["argv"] for call in fixture.calls() if call["argv"][:1] == ["collect"]
        ]
        self.assertEqual(
            [("2", True)],
            [
                (argv[argv.index("--wave") + 1], "--capture" in argv)
                for argv in collects
            ],
        )
        self.assertEqual((0, "ok"), (code, result.get("status")), (result, err))

    def test_latest_subset_accepts_only_resume_effect_pending_refs(self):
        fixture = self.launch_fixture()
        effect_ref = "docs/audits/outcome-review-source-20260101-1200.md#EFF-01"
        fixture.write_ledger(f"`{effect_ref}`")
        outcome_path = (
            fixture.root / "docs/audits/outcome-review-source-20260101-1200.md"
        )
        outcome_path.write_text(
            "# Closing outcome\n\n"
            f"**Source report:** `{fixture.SOURCE}`\n"
            f"**Closing report:** `{fixture.VERIFICATION}`\n"
            "**Mode:** closing\n",
            encoding="utf-8",
        )
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            "docs/audits/outcome-review-source-20260101-1200.md",
        )
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "record closing outcome"
        )
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        machine = SimpleNamespace(
            outcomes=SimpleNamespace(
                effect_pending=[SimpleNamespace(refs=(effect_ref,))]
            )
        )
        accounting = {"schema": "outcome-entering-ref-accounting-v1", "rows": []}
        accounting_path = fixture.directory / "outcome-accounting.json"
        accounting_path.write_text(json.dumps(accounting), encoding="utf-8")
        with patch.object(
            round_close, "resume_machine", return_value=(machine, {})
        ) as replay:
            code, result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--outcome-accounting",
                str(accounting_path),
            )

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        replay.assert_called_once()
        self.assertEqual(fixture.root.resolve(), replay.call_args.kwargs["root"])
        self.assertEqual(fixture.guide_path, replay.call_args.kwargs["guide"])
        self.assertEqual(fixture.VERIFICATION, replay.call_args.kwargs["verification"])
        self.assertEqual(fixture.ledger, replay.call_args.kwargs["ledger"])
        self.assertTrue(replay.call_args.kwargs["_effect_pending_only"])
        self.assertEqual(accounting, replay.call_args.kwargs["outcome_accounting"])

    def test_latest_effect_pending_subset_without_accounting_keeps_the_refusal(self):
        fixture = self.launch_fixture()
        effect_ref = "docs/audits/outcome-review-source-20260101-1200.md#EFF-01"
        fixture.write_ledger(f"`{effect_ref}`")
        outcome_path = (
            fixture.root / "docs/audits/outcome-review-source-20260101-1200.md"
        )
        outcome_path.write_text(
            "# Closing outcome\n\n"
            f"**Source report:** `{fixture.SOURCE}`\n"
            f"**Closing report:** `{fixture.VERIFICATION}`\n"
            "**Mode:** closing\n",
            encoding="utf-8",
        )
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            "docs/audits/outcome-review-source-20260101-1200.md",
        )
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "record closing outcome"
        )
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")

        with patch.object(round_close, "resume_machine") as replay:
            code, _result, err = fixture.launch_outcome("--ledger", str(fixture.ledger))

        self.assertEqual(2, code)
        self.assertIn(
            "latest O(0) has a non-empty exact target subset",
            err,
        )
        replay.assert_not_called()
        self.assertFalse(fixture.out.exists())

    def test_malformed_outcome_accounting_uses_resume_validation_text(self):
        fixture = self.launch_fixture()
        effect_ref = "docs/audits/outcome-review-source-20260101-1200.md#EFF-01"
        fixture.write_ledger(f"`{effect_ref}`")
        outcome_path = (
            fixture.root / "docs/audits/outcome-review-source-20260101-1200.md"
        )
        outcome_path.write_text(
            "# Closing outcome\n\n"
            f"**Source report:** `{fixture.SOURCE}`\n"
            f"**Closing report:** `{fixture.VERIFICATION}`\n"
            "**Mode:** closing\n",
            encoding="utf-8",
        )
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            "docs/audits/outcome-review-source-20260101-1200.md",
        )
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "record closing outcome"
        )
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        accounting_path = fixture.directory / "malformed-outcome-accounting.json"
        accounting_path.write_text(json.dumps({"schema": "wrong", "rows": []}))

        def replay(**kwargs):
            round_close._outcome_accounting(
                kwargs["root"], kwargs["outcome_accounting"], current_cycle_cost=None
            )

        with patch.object(round_close, "resume_machine", side_effect=replay):
            code, _result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--outcome-accounting",
                str(accounting_path),
            )

        self.assertEqual(2, code)
        self.assertIn(
            "round close blocked: resume/outcome: unsupported entering-ref accounting",
            err,
        )
        self.assertFalse(fixture.out.exists())

    def test_latest_subset_with_any_non_effect_ref_keeps_the_existing_refusal(self):
        fixture = self.launch_fixture()
        effect_ref = "docs/audits/outcome-review-source-20260101-1200.md#EFF-01"
        fixture.write_ledger(f"`{effect_ref}`, `{fixture.SOURCE}#OP-01`")
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        accounting_path = fixture.directory / "outcome-accounting.json"
        accounting_path.write_text(
            json.dumps({"schema": "outcome-entering-ref-accounting-v1", "rows": []}),
            encoding="utf-8",
        )
        machine = SimpleNamespace(
            outcomes=SimpleNamespace(
                effect_pending=[SimpleNamespace(refs=(effect_ref,))]
            )
        )
        with patch.object(round_close, "resume_machine", return_value=(machine, {})):
            code, _result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--outcome-accounting",
                str(accounting_path),
            )

        self.assertEqual(2, code)
        self.assertIn(
            "latest O(0) has a non-empty exact target subset",
            err,
        )
        self.assertFalse(fixture.out.exists())

    def test_effect_ref_already_closed_by_resume_keeps_the_existing_refusal(self):
        fixture = self.launch_fixture()
        fixture.write_ledger(
            "`docs/audits/outcome-review-source-20260101-1200.md#EFF-01`"
        )
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        accounting_path = fixture.directory / "outcome-accounting.json"
        accounting_path.write_text(
            json.dumps({"schema": "outcome-entering-ref-accounting-v1", "rows": []}),
            encoding="utf-8",
        )
        machine = SimpleNamespace(
            outcomes=SimpleNamespace(
                effect_pending=[
                    SimpleNamespace(
                        refs=(
                            "docs/audits/outcome-review-source-20260101-1300.md#EFF-01",
                        )
                    )
                ]
            )
        )
        with patch.object(round_close, "resume_machine", return_value=(machine, {})):
            code, _result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--outcome-accounting",
                str(accounting_path),
            )

        self.assertEqual(2, code)
        self.assertIn(
            "latest O(0) has a non-empty exact target subset",
            err,
        )
        self.assertFalse(fixture.out.exists())

    def test_a_target_ref_a_committed_decision_closes_admits_the_launch(self):
        fixture = self.launch_fixture()
        self.decided_source(fixture)
        wave_driver._git(fixture.root, "add", "--", fixture.SOURCE)
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "decide source finding"
        )
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        fixture.write_ledger(f"`{fixture.SOURCE}#OP-01`")
        observation = self.later_observation(fixture)

        code, result, err = fixture.launch_outcome(
            "--ledger", str(fixture.ledger), "--observation", observation
        )

        self.assertEqual((0, "ok"), (code, result.get("status")), (result, err))

    def test_a_claude_code_outcome_launch_writes_a_runnable_one_agent_workflow(self):
        from tests.test_wave_driver import run_judgment_script

        fixture = self.launch_fixture()
        fixture.write_ledger()

        code, result, err = fixture.launch_outcome("--ledger", str(fixture.ledger))

        self.assertEqual((0, "ok"), (code, result.get("status")), (result, err))
        workflow = Path(result["launch"]["workflow"])
        self.assertEqual(
            (fixture.out / wave_driver.OUTCOME_SCRIPT_NAME).resolve(),
            workflow.resolve(),
        )
        self.assertTrue(workflow.is_file())
        calls = json.loads((fixture.out / "dispatch-calls.json").read_text())
        self.assertEqual(
            ["arguments", "dispatch_payload_binding", "provenance", "runtime"],
            sorted(calls[0]),
        )
        arguments = calls[0]["arguments"]
        self.assertEqual(
            {"effort", "label", "model", "phase", "prompt"}, set(arguments)
        )
        if shutil.which("node"):
            ran = run_judgment_script(workflow, ["report"])
            options = {k: v for k, v in arguments.items() if k != "prompt"}
            self.assertEqual(
                ([arguments["phase"]], [[arguments["prompt"], options]], ["report"]),
                (ran["phases"], ran["calls"], ran["result"]),
            )

    def test_an_uncommitted_decision_does_not_close_a_target_ref(self):
        fixture = self.launch_fixture()
        fixture.write_ledger(f"`{fixture.SOURCE}#OP-01`")
        self.decided_source(fixture)

        code, _result, err = fixture.launch_outcome("--ledger", str(fixture.ledger))

        self.assertEqual(2, code)
        self.assertEqual(
            "wave driver: WAVE_DRIVER_OUTCOME: launch-outcome: a decision-closed target ref is read only from a lifecycle corpus identical to HEAD; uncommitted: docs/audits/source.md"
            f"; {next_step(wave_driver.COMMIT_ROUTE)}",
            err.strip().splitlines()[-1],
        )
        self.assertFalse(fixture.out.exists())

    def test_a_decision_closed_ref_leaves_the_effect_pending_subset_to_its_check(self):
        fixture = self.launch_fixture()
        self.decided_source(fixture)
        wave_driver._git(fixture.root, "add", "--", fixture.SOURCE)
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "decide source finding"
        )
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        effect_ref = "docs/audits/outcome-review-source-20260101-1200.md#EFF-01"
        fixture.write_ledger(f"`{effect_ref}`, `{fixture.SOURCE}#OP-01`")
        observation = self.later_observation(fixture)
        accounting_path = fixture.directory / "outcome-accounting.json"
        accounting_path.write_text(
            json.dumps({"schema": "outcome-entering-ref-accounting-v1", "rows": []}),
            encoding="utf-8",
        )
        machine = SimpleNamespace(
            outcomes=SimpleNamespace(
                effect_pending=[SimpleNamespace(refs=(effect_ref,))]
            )
        )
        with patch.object(round_close, "resume_machine", return_value=(machine, {})):
            code, result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--observation",
                observation,
                "--outcome-accounting",
                str(accounting_path),
            )

        self.assertEqual((0, "ok"), (code, result.get("status")), (result, err))
