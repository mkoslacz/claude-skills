"""Targeted launch-outcome regressions for cycle reservations."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from tools import wave_driver


class LaunchOutcomeRouteTests(unittest.TestCase):
    def launch_fixture(self):
        from tests.test_wave_driver import GUIDE_PATH, LaunchOutcomeTests

        fixture = LaunchOutcomeTests("test_a_committed_empty_observation_is_admitted")
        fixture.setUp()
        fixture.guide_path = GUIDE_PATH
        self.addCleanup(fixture.doCleanups)
        return fixture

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
        from tests.test_wave_driver import git, round_evidence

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
        fixture = self.launch_fixture()
        fixture.write_ledger()
        code, result, err = fixture.launch_outcome(
            "--ledger", str(fixture.ledger), include_default_capture=False
        )

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        collect = next(call for call in fixture.calls() if call["argv"][0] == "collect")
        self.assertIn("--integration-only", collect["argv"])

    def test_integration_capture_starts_at_the_supplied_collection_head(self):
        fixture = self.launch_fixture()
        collection_head = fixture.head
        fixture.write_ledger()
        fixture.head = wave_driver._git(fixture.root, "rev-parse", "HEAD")
        supplied = fixture.directory / "supplied-collection.json"
        supplied.write_text(
            json.dumps({"writers": [], "receipts": [], "manifest": {"workers": []}}),
            encoding="utf-8",
        )

        with patch.object(
            wave_driver, "_collection_reached_head", return_value=collection_head
        ) as reached:
            code, result, err = fixture.launch_outcome(
                "--ledger",
                str(fixture.ledger),
                "--collection",
                str(supplied),
                include_default_capture=False,
            )

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        reached.assert_called_once_with(fixture.root.resolve(), (supplied,))
        capture = next(call for call in fixture.calls() if call["argv"][0] == "capture")
        expected_base = capture["argv"].index("--expected-base") + 1
        self.assertEqual(collection_head, capture["argv"][expected_base])
        collect = next(call for call in fixture.calls() if call["argv"][0] == "collect")
        self.assertIn("--integration-only", collect["argv"])
