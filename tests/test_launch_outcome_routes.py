"""Targeted launch-outcome regressions for cycle reservations and EFF subsets."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools import round_close, wave_driver


class LaunchOutcomeRouteTests(unittest.TestCase):
    def launch_fixture(self):
        from tests.test_wave_driver import GUIDE_PATH, LaunchOutcomeTests

        fixture = LaunchOutcomeTests("test_a_committed_empty_observation_is_admitted")
        fixture.setUp()
        fixture.guide_path = GUIDE_PATH
        self.addCleanup(fixture.doCleanups)
        return fixture

    def test_effect_pending_refs_and_resume_summary_share_the_replayed_queue(self):
        from tests.test_round_close_outcome_resume import OutcomeResumeFixture

        with tempfile.TemporaryDirectory() as directory:
            fixture = OutcomeResumeFixture(Path(directory), scoped="not-read")
            machine, summary = fixture.resume()
            refs = round_close.effect_pending_refs(machine)
            self.assertEqual(
                {fixture.scoped_effect, fixture.effect},
                refs,
            )
            self.assertEqual(
                refs,
                {ref for item in summary["effect_pending"] for ref in item["refs"]},
            )
            replay_args = {
                "root": fixture.root,
                "guide": fixture.guide,
                "verification": fixture.verification,
                "ledger": fixture.ledger,
                "outcomes": [fixture.scoped_outcome, fixture.outcome],
                "outcome_accounting": fixture.accounting,
            }
            with patch.object(round_close, "_open_refs_or_empty", return_value=()):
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

    def test_launch_outcome_derives_multirun_wave_captures_after_replayed_writers(self):
        from tests.test_wave_driver import GUIDE_PATH, ROOT, STUB, git, round_evidence

        fixture = self.launch_fixture()
        verification = fixture.root / fixture.VERIFICATION
        content = verification.read_text(encoding="utf-8")
        original = f"| `{GUIDE_PATH}#IMPL-1` | verified | independently read |\n"
        self.assertIn(original, content)
        verification.write_text(
            content.replace(
                original,
                original
                + f"| `{GUIDE_PATH}#IMPL-2` | verified | independently read |\n"
                + f"| `{GUIDE_PATH}#IMPL-3` | verified | independently read |\n",
                1,
            ),
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", fixture.VERIFICATION)
        git(fixture.root, "commit", "--quiet", "--message", "verify all fixture cards")
        base = git(fixture.root, "rev-parse", "HEAD")
        fixture.head = base
        guide_text = (fixture.root / GUIDE_PATH).read_text(encoding="utf-8")

        def writer_capture(
            agent: str,
            position: int,
            expected_base: str,
            path: str,
            *,
            run_label: str = "replayed",
            content: str | None = None,
        ):
            name = agent.lower().replace(" ", "-")
            worktree = fixture.directory / f"{name}-{run_label}-worktree"
            git(
                fixture.root,
                "worktree",
                "add",
                "--detach",
                str(worktree),
                expected_base,
            )
            (worktree / path).write_text(
                content if content is not None else f"# from {agent}\n",
                encoding="utf-8",
            )
            git(worktree, "add", "--", path)
            git(worktree, "commit", "--quiet", "-m", f"{agent} original writer")
            writer_head = git(worktree, "rev-parse", "HEAD")
            record = fixture.directory / f"{name}-{run_label}-native.jsonl"
            record.write_text(
                json.dumps(
                    {
                        "type": "session_meta",
                        "timestamp": "2026-10-15T00:00:00+00:00",
                        "payload": {
                            "id": f"worker:agent-{position}",
                            "model": "gpt-6.1-sol",
                            "effort": "ultra",
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {"type": "event_msg", "payload": {"type": "task_complete"}}
                )
                + "\n",
                encoding="utf-8",
            )
            snapshot = round_evidence.capture(
                worktree,
                expected_base,
                agent=agent,
                runtime="codex",
                record=record,
            )
            capture = fixture.directory / f"{name}-{run_label}-capture.json"
            capture.write_text(json.dumps(snapshot), encoding="utf-8")
            return capture, writer_head

        capture_a, writer_a = writer_capture("Agent 1", 1, base, "src/a.py")
        capture_b_stale, _writer_b_stale = writer_capture(
            "Agent 2",
            2,
            base,
            "src/b.py",
            run_label="stale",
            content="# stale Agent 2 output\n",
        )
        capture_b, writer_b = writer_capture("Agent 2", 2, base, "src/b.py")
        reservation_one = fixture.root / "docs/cycle-state/round-one.md"
        reservation_one.parent.mkdir(parents=True, exist_ok=True)
        reservation_one.write_text("# first reservation\n", encoding="utf-8")
        git(fixture.root, "add", "--", str(reservation_one.relative_to(fixture.root)))
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--message",
            "first lifecycle reservation",
        )
        git(fixture.root, "cherry-pick", writer_a)
        first_close_head = git(fixture.root, "rev-parse", "HEAD")

        reservation_two = fixture.root / "docs/cycle-state/round-two.md"
        reservation_two.write_text("# second reservation\n", encoding="utf-8")
        git(fixture.root, "add", "--", str(reservation_two.relative_to(fixture.root)))
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--message",
            "second lifecycle reservation",
        )
        wave_two_base = git(fixture.root, "rev-parse", "HEAD")
        capture_c, writer_c = writer_capture("Agent 3", 3, wave_two_base, "src/c.py")
        git(fixture.root, "cherry-pick", writer_c)
        second_wave_head = git(fixture.root, "rev-parse", "HEAD")
        git(fixture.root, "cherry-pick", writer_b)
        final_head = git(fixture.root, "rev-parse", "HEAD")
        fixture.head = final_head

        def write_run(run_id: str, wave: int, integration_head: str, captures=()):
            run_dir = fixture.records_root / run_id
            close_dir = run_dir / "close-round"
            close_dir.mkdir(parents=True, exist_ok=True)
            (run_dir / "launch-input.json").write_text(
                json.dumps({"guide": GUIDE_PATH, "wave": wave}), encoding="utf-8"
            )
            for agent, capture in captures:
                slug = agent.lower().replace(" ", "-")
                (close_dir / f"capture-{slug}.json").write_bytes(capture.read_bytes())
                # close-round's snapshot before its own commit names the same agent
                # (pragmatic-review v15 CR-01); it is never a close input.
                (close_dir / f"capture-{slug}-precommit.json").write_bytes(
                    capture.read_bytes()
                )
            (run_dir / f"close-round-{wave}-run-1.json").write_text(
                json.dumps(
                    {
                        "run_id": run_id,
                        "wave": wave,
                        "integration_head": integration_head,
                    }
                ),
                encoding="utf-8",
            )

        write_run(
            "run-1",
            1,
            first_close_head,
            (("Agent 1", capture_a), ("Agent 2", capture_b_stale)),
        )
        write_run(
            "run-2",
            1,
            final_head,
            (("Agent 1", capture_a), ("Agent 2", capture_b)),
        )
        write_run("run-3", 2, second_wave_head, (("Agent 3", capture_c),))
        wave_one_captures = wave_driver._recorded_outcome_wave_captures(
            fixture.records_root,
            GUIDE_PATH,
            guide_text,
            final_head,
            1,
            ["IMPL-1", "IMPL-2"],
            fixture.root,
        )
        self.assertEqual(
            {"capture-agent-1.json", "capture-agent-2.json"},
            {path.name for path in wave_one_captures},
        )
        self.assertEqual(
            json.loads(capture_b.read_text(encoding="utf-8"))["produced_entries"],
            next(
                json.loads(path.read_text(encoding="utf-8"))["produced_entries"]
                for path in wave_one_captures
                if path.name == "capture-agent-2.json"
            ),
        )
        self.assertEqual(
            ["capture-agent-3.json"],
            [
                path.name
                for path in wave_driver._recorded_outcome_wave_captures(
                    fixture.records_root,
                    GUIDE_PATH,
                    guide_text,
                    final_head,
                    2,
                    ["IMPL-3"],
                    fixture.root,
                )
            ],
        )
        capture_c_snapshot = json.loads(capture_c.read_text(encoding="utf-8"))
        captures, wave_one_head = wave_driver._outcome_wave_captures(
            fixture.root,
            guide_text,
            final_head,
            1,
            ["IMPL-1", "IMPL-2"],
            [capture_a, capture_b],
            capture_c_snapshot["produced_entries"],
        )
        self.assertEqual([capture_a, capture_b], captures)
        self.assertEqual(final_head, wave_one_head)

        unowned_worktree = fixture.directory / "unowned-replay-worktree"
        git(
            fixture.root,
            "worktree",
            "add",
            "--detach",
            str(unowned_worktree),
            second_wave_head,
        )
        (unowned_worktree / "src/x.py").write_text("# unowned\n", encoding="utf-8")
        git(unowned_worktree, "add", "--", "src/x.py")
        git(unowned_worktree, "commit", "--quiet", "-m", "unowned replay change")
        git(unowned_worktree, "cherry-pick", writer_b)
        unowned_head = git(unowned_worktree, "rev-parse", "HEAD")
        with self.assertRaisesRegex(
            wave_driver.WaveDriverError,
            "wave 1 has no producing head matching its captures",
        ):
            wave_driver._outcome_wave_captures(
                unowned_worktree,
                guide_text,
                unowned_head,
                1,
                ["IMPL-1", "IMPL-2"],
                [capture_a, capture_b],
                capture_c_snapshot["produced_entries"],
            )

        round_evidence_stub = fixture.toolkit / "tools" / "round_evidence.py"
        round_evidence_stub.write_text(
            "#!/usr/bin/env python3\n"
            "import sys\n"
            f'if sys.argv[1:2] in (["capture"], ["collect"]):\n'
            f"    sys.path.insert(0, {str(ROOT)!r})\n"
            "    from tools.round_evidence import main\n"
            "    raise SystemExit(main())\n"
            + STUB.removeprefix("#!/usr/bin/env python3\n"),
            encoding="utf-8",
        )

        no_capture_code, no_capture_result, no_capture_err = fixture.launch_outcome(
            "--records-root",
            str(fixture.records_root),
            include_default_capture=False,
        )
        self.assertEqual(
            (0, "ok", None),
            (
                no_capture_code,
                no_capture_result["status"],
                no_capture_result["failed_step"],
            ),
            (no_capture_result, no_capture_err),
        )

        fixture.out = fixture.directory / "launch-outcome-with-captures"
        with_capture_code, with_capture_result, with_capture_err = (
            fixture.launch_outcome(
                "--capture",
                str(capture_a),
                "--capture",
                str(capture_b),
                "--capture",
                str(capture_c),
                include_default_capture=False,
            )
        )
        self.assertEqual(
            (0, "ok", None),
            (
                with_capture_code,
                with_capture_result["status"],
                with_capture_result["failed_step"],
            ),
            (with_capture_result, with_capture_err),
        )

        def step_outcomes(result):
            return [
                (step["step"], step["status"], step.get("exit"))
                for step in result["steps"]
            ]

        self.assertEqual(
            step_outcomes(no_capture_result), step_outcomes(with_capture_result)
        )

        # A Review Cycle's closing outcome passes --ledger and derives the same
        # captures (pragmatic-review v15 CR-01).
        fixture.ledger = fixture.root / "docs/cycle-state/outcome-ledger.md"
        fixture.write_ledger()
        fixture.out = fixture.directory / "launch-outcome-with-ledger"
        ledger_code, ledger_result, ledger_err = fixture.launch_outcome(
            "--records-root",
            str(fixture.records_root),
            "--ledger",
            str(fixture.ledger),
            include_default_capture=False,
        )
        self.assertEqual(
            [
                ("1", "IMPL-1", 1, False),
                ("1", "IMPL-2", 1, False),
                ("2", "IMPL-3", 2, False),
            ],
            [
                (
                    step["argv"][step["argv"].index("--wave") + 1],
                    step["argv"][step["argv"].index("--cards") + 1],
                    step["argv"].count("--capture"),
                    "--integration-only" in step["argv"],
                )
                for step in ledger_result["steps"]
                if step["step"] == "collect"
            ],
        )
        self.assertEqual(
            (0, "ok", None),
            (ledger_code, ledger_result["status"], ledger_result["failed_step"]),
            (ledger_result, ledger_err),
        )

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
        supplied.write_text(
            json.dumps({"writers": [], "receipts": [], "manifest": {"workers": []}}),
            encoding="utf-8",
        )
        with patch.object(
            wave_driver, "_collection_reached_head", return_value=collection_head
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
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))

    def test_latest_subset_accepts_only_resume_effect_pending_refs(self):
        fixture = self.launch_fixture()
        effect_ref = "docs/audits/outcome-review-source-20260101-1200.md#EFF-01"
        fixture.write_ledger(f"`{effect_ref}`")
        outcome_path = (
            fixture.root / "docs/audits/outcome-review-source-20260101-1200.md"
        )
        outcome_path.write_text(
            "# Scoped outcome\n\n"
            f"**Source report:** `{fixture.SOURCE}`\n"
            "**Mode:** scoped\n",
            encoding="utf-8",
        )
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            "docs/audits/outcome-review-source-20260101-1200.md",
        )
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "record scoped outcome"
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
        self.assertEqual(
            ["docs/audits/outcome-review-source-20260101-1200.md"],
            replay.call_args.kwargs["outcomes"],
        )
        self.assertEqual(accounting, replay.call_args.kwargs["outcome_accounting"])

    def test_latest_effect_pending_subset_without_accounting_keeps_the_refusal(self):
        fixture = self.launch_fixture()
        effect_ref = "docs/audits/outcome-review-source-20260101-1200.md#EFF-01"
        fixture.write_ledger(f"`{effect_ref}`")
        outcome_path = (
            fixture.root / "docs/audits/outcome-review-source-20260101-1200.md"
        )
        outcome_path.write_text(
            "# Scoped outcome\n\n"
            f"**Source report:** `{fixture.SOURCE}`\n"
            "**Mode:** scoped\n",
            encoding="utf-8",
        )
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            "docs/audits/outcome-review-source-20260101-1200.md",
        )
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "record scoped outcome"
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
            "# Scoped outcome\n\n"
            f"**Source report:** `{fixture.SOURCE}`\n"
            "**Mode:** scoped\n",
            encoding="utf-8",
        )
        wave_driver._git(
            fixture.root,
            "add",
            "--",
            "docs/audits/outcome-review-source-20260101-1200.md",
        )
        wave_driver._git(
            fixture.root, "commit", "--quiet", "--message", "record scoped outcome"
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
