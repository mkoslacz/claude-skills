"""Generated round inputs must account for real delivered bytes and write time."""

from __future__ import annotations

import ast
import copy
import hashlib
import inspect
import contextlib
import fnmatch
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path, PurePosixPath
from typing import Any, ClassVar
from unittest.mock import patch

from tests import ARTIFACT_LAYOUT
from tests.artifact_layout import identity
from references import finding_guard
from tools import round_evidence as evidence
from tools import report_preflight
from tests.claude_model_fixture import evidence as model_evidence
from tools import tier_honouring as tier
from tools.launch_preconditions import ownership_errors, resolve_codex_pair
from tools.refusal_route import STRAY_FILE, next_step
from tools.protected_runtime_record import (
    ProtectedAdmissionError,
    _cli as protected_cli,
    produce_record,
)
from tools.worker_terminal_record import (
    WorkerReceiptError,
    collect_receipts,
    validate_writer_provenance,
)
from tools import worker_terminal_record as worker_record
from tests.test_launch_preconditions import model_catalogue_fixture


ROOT = Path(__file__).resolve().parents[1]


def guide(*agents: tuple[str, str, str]) -> str:
    return (
        "**Start profile:** default\n\n## Execution plan\n\n### Guide execution wave 1 (parallel)\n"
        + "".join(
            f"- **{name} — Workstream X: fixture** — {card} — files: `{path}` — complexity: M — reasoning: high\n"
            for name, card, path in agents
        )
    )


def _agent_files_cell(guide: str) -> str:
    """The exact files cell of a guide's single Agent 1 line."""
    (line,) = [
        row for row in guide.splitlines() if "Agent 1" in row and "files: " in row
    ]
    return line.split("files: ", 1)[1].split(" — ", 1)[0]


def routed(message: str, route: str | None) -> str:
    """``message`` ending with the `Next:` tail naming ``route``."""
    return f"{message}; {next_step(route)}"


class WriterBudgetScopeTests(unittest.TestCase):
    def test_a_verification_feedback_without_its_verification_names_the_flag(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            guide = root / "guide.md"
            feedback = "docs/impl-guides/guide-verify-report-20261111-1335.md"
            request = {"feedback": feedback, "kind": "planned"}

            with self.assertRaises(evidence.RoundEvidenceError) as refused:
                evidence.writer_budget_scope(root, guide, "", request, None)
            self.assertEqual(
                routed(
                    "INNER_REDISPATCH: feedback differs from the admitted attempt; "
                    f"a verification feedback launches with --verification {feedback}",
                    evidence.ROUTE_DECLARE_REPAIR,
                ),
                str(refused.exception),
            )

            with self.assertRaises(evidence.RoundEvidenceError) as unnamed:
                evidence.writer_budget_scope(root, guide, "", {"kind": "planned"}, None)
            self.assertEqual(
                routed(
                    "INNER_REDISPATCH: feedback differs from the admitted attempt",
                    evidence.ROUTE_DECLARE_REPAIR,
                ),
                str(unnamed.exception),
            )
            self.assertIsNone(
                evidence.writer_budget_scope(root, guide, "", request, feedback)
            )


class IntegrationBoundaryEnvironmentTests(unittest.TestCase):
    def test_the_boundary_leaves_the_callers_environment_alone(self) -> None:
        environment = os.environ.copy()
        environment["PATH"] = os.pathsep.join(
            entry
            for entry in environment.get("PATH", "").split(os.pathsep)
            if "plumbrule-suite-git-" not in entry
        )
        environment.pop("PLUMBRULE_HOST_GATE_LOCK", None)
        code = """
import json
import os
import sys

before = os.environ.copy()
from tools import round_evidence
round_evidence.integration_boundary({})
tests = sorted(
    name for name in sys.modules if name == "tests" or name.startswith("tests.")
)
changed = sorted(
    name
    for name in before.keys() | os.environ.keys()
    if before.get(name) != os.environ.get(name)
)
print(json.dumps({"tests": tests, "changed": changed}))
"""
        completed = subprocess.run(
            [sys.executable, "-c", code],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual({"tests": [], "changed": []}, json.loads(completed.stdout))


class RepairWavePlanTests(unittest.TestCase):
    def test_repair_readers_do_not_duplicate_owned_paths(self) -> None:
        from tools.wave_driver import read_wave_agents

        reader = "tests/a.py"
        correction = {
            "card": "IMPL-1",
            "execution_owner": "Agent 1",
            "reader_scope": f"`{reader}::read_how`",
        }
        for planned, corrections, expected in (
            (reader, 1, (reader,)),
            (reader + "/", 1, (reader + "/",)),
            ("tests/b.py", 2, ("tests/b.py", reader)),
            (reader + ".txt", 1, (reader + ".txt", reader)),
            (f"{reader}`, `{reader}", 1, (reader, reader)),
        ):
            with self.subTest(planned=planned, corrections=corrections):
                projected = evidence.effective_repair_guide(
                    guide(("Agent 1", "IMPL-1", planned)), [correction] * corrections
                )
                (owner,) = read_wave_agents(projected, 1)
                self.assertEqual(expected, owner.files)
                self.assertEqual(
                    ["duplicate owned path for 'agent-0': 'tests/a.py'"]
                    if expected == (reader, reader)
                    else [],
                    ownership_errors(
                        {"agent-0": [path.rstrip("/") for path in owner.files]}
                    ),
                )

    def test_shared_files_and_dependencies_keep_agents_together_in_plan_order(
        self,
    ) -> None:
        from tools.wave_driver import read_wave_agents

        guide = """# Guide
**Start profile:** default

### IMPL-1: First card

### IMPL-2: Bundled card

### IMPL-3: Later card

#### Dependencies
- Blocked by: IMPL-2

## Execution plan

### Guide execution wave 1
- **Agent 1 — A** — IMPL-1, IMPL-2 — files: `src/a.py` — complexity: S — reasoning: economy

### Guide execution wave 2
- **Agent 2 — B** — IMPL-3 — files: `src/b.py` — complexity: M — reasoning: high
"""
        shared = guide.replace("- Blocked by: IMPL-2", "- Blocked by: none").replace(
            "`src/b.py`", "`src/a.py`"
        )
        for original, files in (
            (guide, ("src/a.py", "src/b.py")),
            (shared, ("src/a.py",)),
        ):
            with self.subTest(files=files):
                cards = ["IMPL-3", "IMPL-1", "IMPL-2"]
                projected = evidence.repair_wave_plan(original, 7, cards, "feedback.md")
                (owner,) = read_wave_agents(projected, 7, cards)
                self.assertEqual(
                    (("IMPL-1", "IMPL-2", "IMPL-3"), "high", files),
                    (owner.plan.cards, owner.plan.assigned_tier, owner.files),
                )
                self.assertEqual([], evidence.plan_admission(projected, 7)["refusals"])

    def test_an_unselected_card_still_orders_the_cards_around_it(self) -> None:
        from tools.wave_driver import read_wave_agents

        def owners(second: str, third: str) -> list[tuple[str, ...]]:
            guide = "# Guide\n**Start profile:** default\n\n"
            for number, field in enumerate(("Blocked by: none", second, third), 1):
                guide += f"### IMPL-{number}: Card\n\n#### Dependencies\n- {field}\n\n"
            guide += "## Execution plan\n"
            for number in (1, 2, 3):
                guide += (
                    f"\n### Guide execution wave {number}\n- **Agent {number} — "
                    f"Workstream {number}: Part** — IMPL-{number} — files: "
                    f"`src/{number}.py` — complexity: S — reasoning: high\n"
                )
            cards = ["IMPL-1", "IMPL-3"]
            projected = evidence.repair_wave_plan(guide, 1, cards, "feedback.md")
            return [a.plan.cards for a in read_wave_agents(projected, 1, cards)]

        together, apart = [("IMPL-1", "IMPL-3")], [("IMPL-1",), ("IMPL-3",)]
        self.assertEqual(together, owners("Blocked by: IMPL-1", "Blocked by: IMPL-2"))
        self.assertEqual(together, owners("Blocked by: IMPL-1", "Blocked by: IMPL-02"))
        # Two cards that only wait for, or only precede, the same third one are free.
        self.assertEqual(apart, owners("Blocks: IMPL-1, IMPL-3", "Blocked by: none"))
        self.assertEqual(
            apart, owners("Blocked by: IMPL-1, IMPL-3", "Blocked by: none")
        )

    def test_one_workstream_letter_in_two_waves_keeps_both_writers(self) -> None:
        from tools.wave_driver import read_wave_agents

        guide = """# Guide
**Start profile:** default

### IMPL-1: First card

### IMPL-2: Later card

## Execution plan

### Guide execution wave 1
- **Agent 1 — Workstream A: Parser** — IMPL-1 — files: `src/a.py` — complexity: S — reasoning: economy

### Guide execution wave 2
- **Agent 2 — Workstream A: Printer** — IMPL-2 — files: `src/b.py` — complexity: M — reasoning: high
"""
        cards = ["IMPL-1", "IMPL-2"]
        projected = evidence.repair_wave_plan(guide, 2, cards, "feedback.md")
        self.assertIn("- **Agent 2 — Workstream A2: Printer** — IMPL-2", projected)
        self.assertEqual(
            [("Agent 1", ("IMPL-1",)), ("Agent 2", ("IMPL-2",))],
            [
                (agent.plan.name, agent.plan.cards)
                for agent in read_wave_agents(projected, 2, cards)
            ],
        )
        self.assertEqual([], evidence.plan_admission(projected, 2)["refusals"])


class RoundEvidenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "fixture")
        self.git("config", "core.filemode", "true")
        (self.root / "base").write_text("base\n")
        (self.root / "alpha.txt").write_text("alpha base\n")
        (self.root / "beta.txt").write_text("beta base\n")
        self.base = self.commit("base")

    def git(self, *args: str) -> str:
        return evidence.git(self.root, *args).decode().strip()

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def _patch_id(self, parent: str, commit: str) -> str | None:
        patch = subprocess.run(
            [
                "git",
                "-C",
                str(self.root),
                "diff",
                "--binary",
                "--no-color",
                "--no-ext-diff",
                "--no-renames",
                "--unified=0",
                parent,
                commit,
            ],
            check=True,
            capture_output=True,
        ).stdout
        output = (
            subprocess.run(
                ["git", "patch-id", "--stable"],
                input=patch,
                check=True,
                capture_output=True,
            )
            .stdout.decode()
            .splitlines()
        )
        return output[0].split()[0] if output else None

    def _writer_history(
        self, name: str, *, empty_between: bool = False
    ) -> tuple[str, str, str]:
        self.git("checkout", "-b", f"writer-{name}", self.base)
        (self.root / "alpha.txt").write_text(
            "alpha base\nalpha from writer\n", encoding="utf-8"
        )
        first = self.commit("writer one")
        if empty_between:
            self.git("commit", "--allow-empty", "-qm", "empty source commit")
        (self.root / "beta.txt").write_text(
            "beta base\nbeta from writer\n", encoding="utf-8"
        )
        second = self.commit("writer two")
        return first, second, second

    def _writer_precedes_fixture(self, *, order: str = "forward") -> tuple[dict, dict]:
        start = self.base
        self.git("checkout", "-b", "writer", start)
        (self.root / "first.py").write_text("first = 1\n", encoding="utf-8")
        first = self.commit("writer first")
        (self.root / "second.py").write_text("second = 1\n", encoding="utf-8")
        second = self.commit("writer second")

        self.git("checkout", "-b", "landing", start)
        (self.root / "other.py").write_text("other = 1\n", encoding="utf-8")
        self.commit("other writer")
        if order == "forward":
            self.git("cherry-pick", first)
            self.git("cherry-pick", second)
        else:
            self.git("cherry-pick", second)
            self.git("cherry-pick", first)
        later_base = self.git("rev-parse", "HEAD")
        return (
            {"expected_base": start, "final_head": second},
            {"expected_base": later_base},
        )

    def test_writer_precedes_accepts_each_verbatim_commit_in_order(self) -> None:
        first, second, source_head = self._writer_history("ordered", empty_between=True)
        self.git("checkout", "-b", "landing-ordered", self.base)
        self.git("cherry-pick", first)
        self.git("commit", "--allow-empty", "-qm", "empty landing commit")
        self.git("cherry-pick", second)
        later_base = self.git("rev-parse", "HEAD")

        self.assertTrue(
            evidence._writer_precedes(
                self.root,
                {"expected_base": self.base, "final_head": source_head},
                {"expected_base": later_base},
            )
        )

    def test_writer_precedes_keeps_the_single_squash_proof(self) -> None:
        self.git("checkout", "-b", "writer-squash", self.base)
        (self.root / "first.py").write_text("first = 1\n", encoding="utf-8")
        self.commit("writer first")
        (self.root / "second.py").write_text("second = 1\n", encoding="utf-8")
        writer_head = self.commit("writer second")

        self.git("checkout", "-b", "landing-squash", self.base)
        self.git("merge", "--squash", "writer-squash")
        self.git("commit", "-qm", "single squash delivery")
        later_base = self.git("rev-parse", "HEAD")

        self.assertTrue(
            evidence._writer_precedes(
                self.root,
                {"expected_base": self.base, "final_head": writer_head},
                {"expected_base": later_base},
            )
        )

    def test_writer_precedes_refuses_empty_writer_and_landing_commits(self) -> None:
        self.git("checkout", "-b", "writer-empty", self.base)
        self.git("commit", "--allow-empty", "-qm", "empty writer")
        writer_head = self.git("rev-parse", "HEAD")
        self.git("checkout", "-b", "landing-empty", self.base)
        self.git("commit", "--allow-empty", "-qm", "empty landing")
        later_base = self.git("rev-parse", "HEAD")

        self.assertFalse(
            evidence._writer_precedes(
                self.root,
                {"expected_base": self.base, "final_head": writer_head},
                {"expected_base": later_base},
            )
        )

    def test_writer_precedes_refuses_a_merge_commit_on_the_writer_side(self) -> None:
        self.git("checkout", "-b", "writer-merge", self.base)
        (self.root / "writer.py").write_text("writer = 1\n", encoding="utf-8")
        self.commit("writer side")
        self.git("checkout", "-b", "writer-merge-side", self.base)
        (self.root / "merged.py").write_text("merged = 1\n", encoding="utf-8")
        self.commit("merge side")
        self.git("checkout", "writer-merge")
        self.git("merge", "--no-ff", "-m", "merge writer side", "writer-merge-side")
        writer_head = self.git("rev-parse", "HEAD")

        self.git("checkout", "-b", "landing-merge", self.base)
        (self.root / "landing.py").write_text("landing = 1\n", encoding="utf-8")
        later_base = self.commit("landing writer")

        self.assertFalse(
            evidence._writer_precedes(
                self.root,
                {"expected_base": self.base, "final_head": writer_head},
                {"expected_base": later_base},
            )
        )

    def test_writer_precedes_refuses_whitespace_and_mode_edited_picks(self) -> None:
        first, second, source_head = self._writer_history("whitespace")
        self.git("checkout", "-b", "landing-whitespace", self.base)
        self.git("cherry-pick", first)
        second_parent = self.git("rev-parse", "HEAD")
        self.git("cherry-pick", "--no-commit", second)
        (self.root / "beta.txt").write_text(
            "beta base\nbeta from writer \n", encoding="utf-8"
        )
        edited = self.commit("whitespace edited writer two")
        self.assertEqual(
            self._patch_id(first, second), self._patch_id(second_parent, edited)
        )
        self.assertFalse(
            evidence._writer_precedes(
                self.root,
                {"expected_base": self.base, "final_head": source_head},
                {"expected_base": edited},
            )
        )

        first, second, source_head = self._writer_history("mode")
        self.git("checkout", "-b", "landing-mode", self.base)
        (self.root / "alpha.txt").chmod(0o755)
        mode_commit = self.commit("unrelated alpha mode change")
        self.git("cherry-pick", first)
        copied_first = self.git("rev-parse", "HEAD")
        self.assertEqual(
            self._patch_id(self.base, first),
            self._patch_id(mode_commit, copied_first),
        )
        self.git("cherry-pick", second)
        later_base = self.git("rev-parse", "HEAD")
        self.assertFalse(
            evidence._writer_precedes(
                self.root,
                {"expected_base": self.base, "final_head": source_head},
                {"expected_base": later_base},
            )
        )

    def test_writer_precedes_accepts_picks_reordered_by_per_card_admission(
        self,
    ) -> None:
        # Close admits per card, so a writer's later card can land before an
        # earlier one: each pick then has a new pre-image, never the writer's.
        middle = "".join(f"line {index}\n" for index in range(40))
        (self.root / "shared.py").write_text(
            "top = 0\n" + middle + "bottom = 0\n", encoding="utf-8"
        )
        start = self.commit("shared base")
        self.git("checkout", "-b", "writer-reordered", start)
        (self.root / "shared.py").write_text(
            "top = 1\n" + middle + "bottom = 0\n", encoding="utf-8"
        )
        first = self.commit("writer first card")
        (self.root / "shared.py").write_text(
            "top = 1\n" + middle + "bottom = 1\n", encoding="utf-8"
        )
        second = self.commit("writer second card")
        self.git("checkout", "-b", "landing-reordered", start)
        self.git("cherry-pick", second)
        partial = self.git("rev-parse", "HEAD")
        self.git("cherry-pick", first)
        later_base = self.git("rev-parse", "HEAD")
        writer = {"expected_base": start, "final_head": second}

        self.assertTrue(
            evidence._writer_precedes(self.root, writer, {"expected_base": later_base})
        )
        self.assertFalse(
            evidence._writer_precedes(self.root, writer, {"expected_base": partial})
        )
        self.assertFalse(
            evidence._writer_precedes(self.root, writer, {"expected_base": start})
        )

    def test_writer_precedes_refuses_bytes_never_held_together(self) -> None:
        first, second, source_head = self._writer_history("interleaved")
        self.git("checkout", "-b", "landing-interleaved", self.base)
        self.git("cherry-pick", first)
        (self.root / "alpha.txt").write_text(
            "alpha base\nalpha from integration\n", encoding="utf-8"
        )
        self.commit("integration edit")
        self.git("cherry-pick", second)
        later_base = self.git("rev-parse", "HEAD")

        self.assertFalse(
            evidence._writer_precedes(
                self.root,
                {"expected_base": self.base, "final_head": source_head},
                {"expected_base": later_base},
            )
        )

    def test_declare_and_collect_admit_a_card_subset_of_a_wave(self) -> None:
        # A dirty repair launches one agent of a wave; the same card ids the phase
        # machine admitted it with select exactly that agent here.
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(
            guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py"))
        )
        call = {
            "agent": "Agent 2",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "agent-2.jsonl",
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
        }
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "do not cover the guide wave exactly"
        ):
            evidence.declare(plan, 1, [call], Path(self.directory.name) / "d0.json")
        declared = evidence.declare(
            plan, 1, [call], Path(self.directory.name) / "d1.json", ["IMPL-2"]
        )
        self.assertEqual([entry["agent"] for entry in declared["agents"]], ["Agent 2"])
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, r"outside wave 1: \['IMPL-9'\]"
        ):
            evidence.declare(
                plan, 1, [call], Path(self.directory.name) / "d2.json", ["IMPL-9"]
            )
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = self.capture(agent="Agent 2", owner="worker:B")
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "cover every wave agent exactly once"
        ):
            evidence.generate_round(self.root, plan.read_text(), 1, [snapshot], head)
        result = evidence.generate_round(
            self.root, plan.read_text(), 1, [snapshot], head, ["IMPL-2"]
        )
        self.assertEqual(
            [worker["cards"] for worker in result["manifest"]["workers"]], [["IMPL-2"]]
        )
        self.assertEqual([r["cards"] for r in result["receipts"]], [["IMPL-2"]])
        evidence.admitted_probe(self.root, result, head, required_cards=["IMPL-2"])
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "missing card receipts: IMPL-1"
        ):
            evidence.admitted_probe(
                self.root, result, head, required_cards=["IMPL-1", "IMPL-2"]
            )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "cover the card subset exactly once"
        ):
            evidence.generate_round(
                self.root, plan.read_text(), 1, [snapshot], head, ["IMPL-1"]
            )
        snapshot_path = Path(self.directory.name) / "b.json"
        snapshot_path.write_text(json.dumps(snapshot))
        output = io.StringIO()
        with redirect_stdout(output):
            status = evidence.main(
                [
                    "collect",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--cards",
                    "IMPL-2",
                    "--capture",
                    str(snapshot_path),
                    "--admitted-head",
                    head,
                ]
            )
        self.assertEqual(status, 0)
        collected = json.loads(output.getvalue())
        self.assertEqual(
            [worker["owner"] for worker in collected["manifest"]["workers"]],
            ["worker:B"],
        )

    def test_a_padded_guide_selects_declares_and_collects_one_card_per_id(
        self,
    ) -> None:
        # DIX's guide spells its cards `IMPL-01`; an admission may name `IMPL-2`.
        # Zero padding is not identity: every public boundary reads one card.
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(
            guide(("Agent 1", "IMPL-01", "a.py"), ("Agent 2", "IMPL-02", "b.py"))
        )
        call = {
            "agent": "Agent 2",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "agent-2.jsonl",
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
        }
        declared = [
            evidence.declare(
                plan, 1, [call], Path(self.directory.name) / f"{cards}.json", [cards]
            )["agents"]
            for cards in ("IMPL-02", "IMPL-2")
        ]
        self.assertEqual(
            [["Agent 2"], ["Agent 2"]],
            [[entry["agent"] for entry in agents] for agents in declared],
        )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, r"outside wave 1: \['IMPL-9'\]"
        ):
            evidence.declare(
                plan, 1, [call], Path(self.directory.name) / "d.json", ["IMPL-09"]
            )
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = self.capture(agent="Agent 2", owner="worker:B")
        rounds = [
            evidence.generate_round(
                self.root, plan.read_text(), 1, [snapshot], head, [cards]
            )
            for cards in ("IMPL-02", "IMPL-2")
        ]
        self.assertEqual(
            [
                (sorted(result), [w["cards"] for w in result["manifest"]["workers"]])
                for result in rounds
            ],
            [(["manifest", "receipts", "terminal_records", "writers"], [["IMPL-2"]])]
            * 2,
        )
        for required in (["IMPL-02"], ["IMPL-2"]):
            evidence.admitted_probe(self.root, rounds[0], head, required_cards=required)
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "missing card receipts: IMPL-1"
        ):
            evidence.admitted_probe(
                self.root, rounds[0], head, required_cards=["IMPL-01", "IMPL-02"]
            )
        snapshot_path = Path(self.directory.name) / "b.json"
        snapshot_path.write_text(json.dumps(snapshot))
        collected = []
        for cards in ("IMPL-02", "IMPL-2"):
            output = io.StringIO()
            with redirect_stdout(output):
                status = evidence.main(
                    [
                        "collect",
                        "--root",
                        str(self.root),
                        "--guide",
                        str(plan),
                        "--wave",
                        "1",
                        "--cards",
                        cards,
                        "--capture",
                        str(snapshot_path),
                        "--admitted-head",
                        head,
                    ]
                )
            self.assertEqual(0, status)
            collected.append(json.loads(output.getvalue()))
        self.assertEqual(
            [["worker:B"], ["worker:B"]],
            [
                [w["owner"] for w in result["manifest"]["workers"]]
                for result in collected
            ],
        )
        self.assertEqual(sorted(collected[0]), sorted(collected[1]))

    def test_incomplete_launch_refusal_names_cards_repair(self) -> None:
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(
            guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py"))
        )
        call = {
            "agent": "Agent 2",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "agent-2.jsonl",
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
        }
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError,
            r"do not cover the guide wave exactly.*--cards",
        ):
            evidence.declare(plan, 1, [call], Path(self.directory.name) / "d0.json")

    def test_incomplete_capture_refusal_names_cards_repair(self) -> None:
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(
            guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py"))
        )
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = self.capture(agent="Agent 2", owner="worker:B")
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError,
            r"do not cover every wave agent exactly once.*--cards",
        ):
            evidence.generate_round(self.root, plan.read_text(), 1, [snapshot], head)

    def native(self, owner: str = "worker:A", *, terminal: bool = True) -> Path:
        path = Path(self.directory.name) / f"{owner.replace(':', '-')}.jsonl"
        records = [
            {
                "type": "session_meta",
                "timestamp": "2026-09-05T10:00:00Z",
                "payload": {"session_id": owner},
            }
        ]
        if terminal:
            records.append({"type": "event_msg", "payload": {"type": "task_complete"}})
        path.write_text("\n".join(json.dumps(row) for row in records))
        return path

    def capture(
        self, agent: str = "Agent 1", owner: str = "worker:A", base: str | None = None
    ) -> dict:
        return evidence.capture(
            self.root,
            base or self.base,
            agent=agent,
            runtime="codex",
            record=self.native(owner),
        )

    def test_uncommitted_capture_resolves_the_orchestrators_produced_commit(
        self,
    ) -> None:
        (self.root / "code.py").write_text("output\n")
        snapshot = self.capture()
        self.assertFalse(snapshot["committed"])
        self.assertEqual(snapshot["observed_head"], self.base)
        produced = self.commit("integrate returned output")
        result = evidence.generate_round(
            self.root, guide(("Agent 1", "IMPL-1", "code.py")), 1, [snapshot], produced
        )
        self.assertEqual(result["receipts"][0]["final_head"], produced)

    def test_committed_capture_keeps_the_workers_own_commit(self) -> None:
        (self.root / "code.py").write_text("output\n")
        produced = self.commit("worker commit")
        snapshot = self.capture()
        self.assertTrue(snapshot["committed"])
        # An empty integration commit changes the admitted SHA, not writer identity.
        self.git("commit", "--allow-empty", "-qm", "integration")
        result = evidence.generate_round(
            self.root,
            guide(("Agent 1", "IMPL-1", "code.py")),
            1,
            [snapshot],
            self.git("rev-parse", "HEAD"),
        )
        self.assertEqual(result["receipts"][0]["final_head"], produced)

    def test_two_writers_and_a_noop_each_receive_a_receipt(self) -> None:
        (self.root / "a.py").write_text("A")
        first_head = self.commit("A")
        first = self.capture()
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        second = self.capture("Agent 2", "worker:B", first_head)
        noop = self.capture("Agent 3", "worker:C", head)
        result = evidence.generate_round(
            self.root,
            guide(
                ("Agent 1", "IMPL-1", "a.py"),
                ("Agent 2", "IMPL-2", "b.py"),
                ("Agent 3", "IMPL-3", "unused.py"),
            ),
            1,
            [first, second, noop],
            head,
        )
        self.assertEqual(len(result["receipts"]), 3)
        self.assertEqual(result["receipts"][2]["collector_status"], "no-op")
        self.assertEqual(result["receipts"][2]["actual_changed_paths"], [])
        evidence.collection_reaches(
            self.root, result, head, required_cards=["IMPL-1", "IMPL-2", "IMPL-3"]
        )

    def test_capture_retains_deletion_rename_binary_mode_and_new_paths(self) -> None:
        (self.root / "old").write_bytes(b"\x00old")
        base = self.commit("old file")
        (self.root / "old").rename(self.root / "new name")
        (self.root / "new name").chmod(0o755)
        snapshot = self.capture(base=base)
        self.assertEqual(set(snapshot["produced_entries"]), {"old", "new name"})
        self.assertIsNone(snapshot["produced_entries"]["old"])
        self.assertTrue(
            snapshot["produced_entries"]["new name"].startswith("100755 blob ")
        )
        head = self.commit("rename")
        self.assertEqual(
            evidence.resolve_produced_commit(self.root, snapshot, head), head
        )

    def test_capture_matches_git_diff_when_tracked_directory_becomes_alias(
        self,
    ) -> None:
        original = self.root / ".agents/skills/dix-cli"
        original.mkdir(parents=True)
        (original / "SKILL.md").write_text("old skill\n")
        (original / "nested.md").write_text("old nested file\n")
        base = self.commit("tracked skill directory")

        renamed = self.root / ".agents/skills/discweave-cli"
        original.rename(renamed)
        original.symlink_to("discweave-cli", target_is_directory=True)
        snapshot = self.capture(base=base)
        head = self.commit("replace old directory with alias")

        before, after = evidence.tree(self.root, base), evidence.tree(self.root, head)
        expected = {
            path: after.get(path)
            for path in before.keys() | after.keys()
            if before.get(path) != after.get(path)
        }
        self.assertEqual(snapshot["produced_entries"], expected)
        self.assertEqual(
            evidence.resolve_produced_commit(self.root, snapshot, head), head
        )
        self.assertIsNone(expected[".agents/skills/dix-cli/SKILL.md"])
        self.assertIsNone(expected[".agents/skills/dix-cli/nested.md"])
        self.assertTrue(expected[".agents/skills/dix-cli"].startswith("120000 blob "))
        link_oid = expected[".agents/skills/dix-cli"].split()[-1]
        self.assertEqual(self.git("cat-file", "blob", link_oid), "discweave-cli")
        self.assertTrue(
            expected[".agents/skills/discweave-cli/SKILL.md"].startswith("100644 blob ")
        )

    def test_capture_never_reads_files_through_external_symlink_ancestors(self) -> None:
        original = self.root / ".agents/skills/dix-cli"
        original.mkdir(parents=True)
        (original / "SKILL.md").write_text("tracked old file\n")
        base = self.commit("tracked skill directory")

        external = Path(self.directory.name) / "external/discweave-cli"
        external.mkdir(parents=True)
        target_file = external / "SKILL.md"
        target_file.write_text("external bytes must not be captured\n")
        shutil.rmtree(original)
        original.symlink_to(external, target_is_directory=True)

        read_bytes = Path.read_bytes

        def refuse_external_read(path: Path) -> bytes:
            if path.resolve() == target_file.resolve():
                raise AssertionError("capture read bytes through a symlink ancestor")
            return read_bytes(path)

        with patch.object(Path, "read_bytes", refuse_external_read):
            snapshot = self.capture(base=base)
        head = self.commit("replace old directory with external alias")

        before, after = evidence.tree(self.root, base), evidence.tree(self.root, head)
        expected = {
            path: after.get(path)
            for path in before.keys() | after.keys()
            if before.get(path) != after.get(path)
        }
        self.assertEqual(snapshot["produced_entries"], expected)
        self.assertEqual(
            evidence.resolve_produced_commit(self.root, snapshot, head), head
        )
        self.assertIsNone(expected[".agents/skills/dix-cli/SKILL.md"])
        self.assertTrue(expected[".agents/skills/dix-cli"].startswith("120000 blob "))

    def test_two_uncommitted_linked_writers_resolve_their_separate_produced_commits(
        self,
    ) -> None:
        snapshots, produced = [], []
        for number, filename in ((1, "a.py"), (2, "b.py")):
            workspace = Path(self.directory.name) / str(number)
            self.git("worktree", "add", "--detach", str(workspace), self.base)
            (workspace / filename).write_text(filename)
            snapshots.append(
                evidence.capture(
                    workspace,
                    self.base,
                    agent=f"Agent {number}",
                    runtime="codex",
                    record=self.native(f"worker:{number}"),
                )
            )
            evidence.git(workspace, "add", "--", filename)
            evidence.git(
                workspace, "commit", "-qm", "orchestrator commits returned bytes"
            )
            produced.append(
                evidence.git(workspace, "rev-parse", "HEAD").decode().strip()
            )
        for commit in produced:
            self.git("cherry-pick", commit)
        result = evidence.generate_round(
            self.root,
            guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py")),
            1,
            snapshots,
            self.git("rev-parse", "HEAD"),
        )
        self.assertEqual([row["final_head"] for row in result["receipts"]], produced)

    def test_uncommitted_or_different_bytes_cannot_claim_clean_closeout(self) -> None:
        (self.root / "a.py").write_text("A")
        snapshot = self.capture()
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "no commit matching"):
            evidence.resolve_produced_commit(self.root, snapshot, self.base)
        head = self.commit("A")
        (self.root / "a.py").write_text("B")
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "closeout is not clean"
        ):
            evidence.generate_round(
                self.root, guide(("Agent 1", "IMPL-1", "a.py")), 1, [snapshot], head
            )

    def test_missing_duplicate_and_outside_owner_captures_refuse(self) -> None:
        (self.root / "a.py").write_text("A")
        self.commit("A")
        snapshot = self.capture()
        text = guide(("Agent 1", "IMPL-1", "a.py"))
        head = self.git("rev-parse", "HEAD")
        for snapshots, refusal in (
            ([], "every wave agent"),
            ([snapshot, snapshot], "duplicate terminal writer"),
        ):
            with (
                self.subTest(snapshots=len(snapshots)),
                self.assertRaisesRegex(evidence.RoundEvidenceError, refusal),
            ):
                evidence.generate_round(self.root, text, 1, snapshots, head)
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "outside guide ownership"
        ):
            evidence.generate_round(
                self.root, guide(("Agent 1", "IMPL-1", "b.py")), 1, [snapshot], head
            )

    def test_a_minute_stamped_capture_is_owned_by_its_directory_boundary(
        self,
    ) -> None:
        # OP-01/F-27: the round-7 guide declared the `YYYYMMDD-HHMM` placeholder no
        # reader can match; a `docs/audits/` trailing-slash boundary admits the
        # writer's actual stamped path, and the placeholder form still refuses it.
        (self.root / "docs/audits").mkdir(parents=True)
        (self.root / "docs/audits" / "open-threads-20260906-0451.md").write_text(
            "open threads\n"
        )
        head = self.commit("stamped capture")
        snapshot = self.capture()
        result = evidence.generate_round(
            self.root, guide(("Agent 1", "IMPL-1", "docs/audits/")), 1, [snapshot], head
        )
        self.assertEqual(
            [row["actual_changed_paths"] for row in result["receipts"]],
            [["docs/audits/open-threads-20260906-0451.md"]],
        )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "outside guide ownership"
        ):
            evidence.generate_round(
                self.root,
                guide(
                    ("Agent 1", "IMPL-1", "docs/audits/open-threads-YYYYMMDD-HHMM.md")
                ),
                1,
                [snapshot],
                head,
            )

    def test_a_live_native_record_is_not_a_terminal_capture(self) -> None:
        with self.assertRaisesRegex(ValueError, "writer_terminal_evidence"):
            evidence.capture(
                self.root,
                self.base,
                agent="Agent 1",
                runtime="codex",
                record=self.native(terminal=False),
            )

    def test_integration_capture_derives_its_own_committed_paths(self) -> None:
        (self.root / "report.md").write_text("report")
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "clean committed"):
            evidence.capture(
                self.root, self.base, integration_owner="orchestrator:integration"
            )
        head = self.commit("report")
        snapshot = evidence.capture(
            self.root, self.base, integration_owner="orchestrator:integration"
        )
        self.assertEqual(snapshot["observed_head"], head)
        self.assertEqual(set(snapshot["produced_entries"]), {"report.md"})

    def test_declaration_write_time_orders_both_sides_of_a_launch(self) -> None:
        path = Path(self.directory.name) / "guide.md"
        path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        output = Path(self.directory.name) / "tier-resolution.json"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "argv": [
                    "codex",
                    "exec",
                    "--cd",
                    ".",
                    "--model",
                    "gpt-6.3-astra",
                    "-c",
                    "model_reasoning_effort=high",
                    "--sandbox",
                    "workspace-write",
                ],
            }
        ]
        catalogue = Path(self.directory.name) / "models.json"
        catalogue.write_text(json.dumps(model_catalogue_fixture()))
        calls[0]["catalogue"] = str(catalogue)
        before = datetime.now(UTC)
        with patch.object(
            evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
        ):
            evidence.declare(path, 1, calls, output)
        after = datetime.now(UTC)
        self.assertEqual(
            json.loads(output.read_text())["agents"][0]["resolution_reason"],
            "resolved: gpt-6.3-astra/high from high/default",
        )
        declaration = tier.read_declaration(output)
        self.assertLessEqual(before, declaration.declared_at)
        self.assertLessEqual(declaration.declared_at, after)
        self.assertAlmostEqual(
            output.stat().st_mtime, declaration.declared_at.timestamp(), places=5
        )
        for offset, expected in ((-1, tier.EXIT_REFUSED), (1, tier.EXIT_OK)):
            record = tier.LaunchRecord(
                Path("native.jsonl"),
                "codex",
                ("IMPL-1",),
                None,
                "gpt-6.3-astra",
                "high",
                (declaration.declared_at + timedelta(seconds=offset)).isoformat(),
            )
            self.assertEqual(
                tier.compare(
                    tier.read_plan(path.read_text()), [record], declaration
                ).exit_code,
                expected,
            )
        with (
            self.assertRaises(FileExistsError),
            patch.object(
                evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
            ),
        ):
            evidence.declare(path, 1, calls, output)
        output.unlink()
        with (
            self.assertRaisesRegex(ValueError, "DELEGATED_MODEL_UNREACHABLE"),
            patch.object(
                evidence, "installed_codex_version", return_value="codex-cli 0.151.0"
            ),
        ):
            evidence.declare(path, 1, calls, output)
        self.assertFalse(
            output.exists(), "preflight refusal must precede declaration and dispatch"
        )

    def test_a_silent_difference_from_the_resolved_pair_is_refused(self) -> None:
        directory = Path(self.directory.name)
        path = directory / "guide.md"
        path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        catalogue = directory / "models.json"
        catalogue.write_text(json.dumps(model_catalogue_fixture()))
        output = directory / "tier-resolution.json"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "catalogue": str(catalogue),
                "argv": [
                    "codex",
                    "exec",
                    "--model",
                    "gpt-6-astra",
                    "-c",
                    "model_reasoning_effort=xhigh",
                ],
            }
        ]
        with (
            patch.object(
                evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
            ),
            patch.object(evidence, "codex_preflight") as preflight,
            self.assertRaisesRegex(ValueError, "DELEGATED_PAIR_DISAGREES"),
        ):
            evidence.declare(path, 1, calls, output)
        preflight.assert_called_once_with(
            "codex-cli 0.153.3", model_catalogue_fixture(), "gpt-6.3-astra", "high"
        )
        self.assertFalse(output.exists())

    def test_codex_degradation_requires_a_structured_override(self) -> None:
        directory = Path(self.directory.name)
        path = directory / "guide.md"
        path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        catalogue = directory / "models.json"
        catalogue.write_text(json.dumps(model_catalogue_fixture()))
        output = directory / "tier-resolution.json"
        reason = "grant absent for sol"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "catalogue": str(catalogue),
                "degradation_reason": reason,
                "argv": [
                    "codex",
                    "exec",
                    "--model",
                    "gpt-6-astra",
                    "-c",
                    "model_reasoning_effort=xhigh",
                    "--degradation-reason",
                    reason,
                ],
            }
        ]
        with patch.object(
            evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
        ):
            with self.assertRaisesRegex(ValueError, "ROUTING_OVERRIDE_REQUIRED"):
                evidence.declare(path, 1, calls, output)
            self.assertFalse(output.exists())
            register = directory / "docs" / "cycle-state" / "decisions.md"
            register.parent.mkdir(parents=True)
            register.write_text(
                "| Decision | Guide | Cards | Roles | Model | Effort | Reason | Operator | Status |\n"
                "|---|---|---|---|---|---|---|---|---|\n"
                "| D-01 | guide.md | IMPL-1 | implementation | gpt-6-astra | xhigh | grant absent for sol | Mateusz | approved |\n"
            )
            calls[0]["routing_override"] = "docs/cycle-state/decisions.md#D-01"
            result = evidence.declare(path, 1, calls, output)
        (directory / "calls.json").write_text(json.dumps(calls))
        declared = result["agents"][0]
        self.assertEqual(
            (declared["declared_model"], declared["declared_effort"]),
            ("gpt-6-astra", "xhigh"),
        )
        self.assertEqual(declared["resolution_reason"], f"degraded: {reason}")
        declaration = tier.read_declaration(output)
        comparison = tier.compare(
            tier.read_plan(path.read_text()),
            [
                tier.LaunchRecord(
                    Path("native.jsonl"),
                    "codex",
                    ("IMPL-1",),
                    None,
                    "gpt-6-astra",
                    "xhigh",
                    (declaration.declared_at + timedelta(seconds=1)).isoformat(),
                )
            ],
            declaration,
            guide=path,
        )
        self.assertEqual(comparison.exit_code, tier.EXIT_OK)
        self.assertEqual(comparison.rows[0].verdict, tier.AGREE)

    def test_a_failed_luna_card_retries_once_on_sol_61(self) -> None:
        directory = Path(self.directory.name)
        path = directory / "guide.md"
        path.write_text(
            guide(("Agent 1", "IMPL-1", "a.py")).replace(
                "reasoning: high", "reasoning: standard"
            )
        )
        catalogue = directory / "models.json"
        catalogue.write_text(json.dumps(model_catalogue_fixture()))

        def failed(model: str, effort: str) -> str:
            """The card's own launch record at *model*/*effort*, which failed."""
            record = directory / f"failed-{model}-{effort}.jsonl"
            record.write_text(
                "\n".join(
                    json.dumps(row)
                    for row in (
                        {
                            "type": "session_meta",
                            "timestamp": "2026-10-08T10:00:00Z",
                            "payload": {"id": f"thread-{model}"},
                        },
                        {
                            "type": "turn_context",
                            "timestamp": "2026-10-08T10:00:01Z",
                            "payload": {
                                "turn_id": "t",
                                "model": model,
                                "effort": effort,
                            },
                        },
                        {"type": "event_msg", "payload": {"type": "task_complete"}},
                    )
                )
            )
            record.with_suffix(".meta.json").write_text(
                json.dumps({"description": "IMPL-1"})
            )
            return str(record)

        def call(model: str, effort: str, retry: object, name: str) -> dict:
            launch = {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": f"{name}.jsonl",
                "catalogue": str(catalogue),
                "argv": [
                    "codex",
                    "exec",
                    "--model",
                    model,
                    "-c",
                    f"model_reasoning_effort={effort}",
                ],
            }
            if retry is not None:
                launch["routing_retry"] = retry
            return launch

        def declare(launch: dict, name: str) -> dict:
            with patch.object(
                evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
            ):
                return evidence.declare(path, 1, [launch], directory / f"{name}.json")

        retry = {
            "record": failed("gpt-6.2-sol", "low"),
            "reason": "targeted test failed",
        }
        launch = call("gpt-6.2-sol", "medium", retry, "retry")
        entry = declare(launch, "retry")["agents"][0]
        self.assertEqual(
            (
                entry["declared_model"],
                entry["declared_effort"],
                entry["routing_retry"],
                entry["resolution_reason"],
                (entry["calibration"]["tier"], entry["calibration"]["profile"]),
            ),
            (
                "gpt-6.2-sol",
                "medium",
                retry,
                "retry: gpt-6.2-sol/medium from standard/promoted after a failed "
                "standard/default launch",
                ("standard", "promoted"),
            ),
        )
        # The tier check re-reads the recorded retry from the launch input.
        declaration = tier.read_declaration(directory / "retry.json")

        def verdict(retried: dict) -> str:
            (directory / "calls.json").write_text(json.dumps([retried]))
            launched = tier.LaunchRecord(
                Path("retry.jsonl"),
                "codex",
                ("IMPL-1",),
                None,
                "gpt-6.2-sol",
                "medium",
                (declaration.declared_at + timedelta(seconds=1)).isoformat(),
            )
            return (
                tier.compare(
                    tier.read_plan(path.read_text()),
                    [launched],
                    declaration,
                    guide=path,
                )
                .rows[0]
                .verdict
            )

        sol = failed("gpt-6.2-sol", "medium")
        self.assertEqual(verdict(launch), tier.AGREE)
        self.assertEqual(
            verdict({**launch, "routing_retry": {**retry, "record": sol}}), tier.REFUSED
        )
        for name, refused, refusal in (
            (
                "skipped",
                call("gpt-6.3-astra", "high", retry, "skipped"),
                "ROUTING_RUNG_MISMATCH: a failed standard/default launch retries once "
                "on gpt-6.2-sol/medium, not gpt-6.3-astra/high",
            ),
            (
                "second",
                call(
                    "gpt-6.3-astra",
                    "high",
                    {"record": sol, "reason": "again"},
                    "second",
                ),
                "ROUTING_RETRY_INVALID: prior launch is not this card's starting rung",
            ),
            (
                "unrecorded",
                call("gpt-6.2-sol", "medium", {"reason": "no evidence"}, "unrecorded"),
                "ROUTING_RETRY_INVALID: failed record and reason required",
            ),
            (
                "unretried",
                call("gpt-6.2-sol", "medium", None, "unretried"),
                "DELEGATED_PAIR_DISAGREES: executed gpt-6.2-sol/medium differs from "
                "resolved gpt-6.2-sol/low for standard/default",
            ),
        ):
            with (
                self.subTest(name),
                self.assertRaises(evidence.RoundEvidenceError) as raised,
            ):
                declare(refused, name)
            self.assertEqual(
                (str(raised.exception), (directory / f"{name}.json").exists()),
                (routed(refusal, evidence.ROUTE_DECLARE), False),
            )

    def test_a_retry_from_the_top_codex_rung_stays_failed(self) -> None:
        from tests.test_launch_preconditions import (
            retained_calibration,
            retained_catalogue,
        )

        retained_calibration(self)
        from tools.delegated_routing import RoutingRefusal, codex_retry

        directory = Path(self.directory.name)
        record = directory / "failed-astra.jsonl"
        record.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": "2026-10-08T10:00:00Z",
                        "payload": {"id": "thread-astra"},
                    },
                    {
                        "type": "turn_context",
                        "timestamp": "2026-10-08T10:00:01Z",
                        "payload": {
                            "turn_id": "t",
                            "model": "gpt-6-astra",
                            "effort": "ultra",
                        },
                    },
                )
            )
        )
        record.with_suffix(".meta.json").write_text(
            json.dumps({"description": "IMPL-1"})
        )
        retry = {"record": str(record), "reason": "targeted test failed"}
        with self.assertRaises(RoutingRefusal) as raised:
            codex_retry(
                tier="high",
                profile="promoted",
                cards=["IMPL-1"],
                retry=retry,
                catalogue=retained_catalogue(),
            )
        self.assertEqual(
            str(raised.exception),
            "ROUTING_RETRY_INVALID: high/promoted is the top Codex rung; its failure "
            "stays failed",
        )
        # Every lower rung retries on the next pair that differs from its own.
        expected = {
            ("economy", "default"): ("standard", "default", "gpt-6-luna", "max"),
            ("standard", "default"): ("standard", "promoted", "gpt-6.1-sol", "ultra"),
            ("standard", "promoted"): ("high", "promoted", "gpt-6-astra", "ultra"),
            ("high", "default"): ("high", "promoted", "gpt-6-astra", "ultra"),
        }
        for (tier_word, profile), following in expected.items():
            start = resolve_codex_pair(tier_word, profile, retained_catalogue())
            rows = json.loads(record.read_text().splitlines()[1])
            rows["payload"].update(model=start[0], effort=start[1])
            record.write_text(
                record.read_text().splitlines()[0] + "\n" + json.dumps(rows)
            )
            with self.subTest(rung=f"{tier_word}/{profile}"):
                self.assertEqual(
                    codex_retry(
                        tier=tier_word,
                        profile=profile,
                        cards=["IMPL-1"],
                        retry=retry,
                        catalogue=retained_catalogue(),
                    ),
                    following,
                )

    def test_high_promoted_retry_uses_the_retry_only_max_pair(self) -> None:
        from tools.delegated_routing import RoutingRefusal, codex_retry

        directory = Path(self.directory.name)
        record = directory / "failed-astra.jsonl"
        record.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": "2026-10-08T10:00:00Z",
                        "payload": {"id": "thread-astra"},
                    },
                    {
                        "type": "turn_context",
                        "timestamp": "2026-10-08T10:00:01Z",
                        "payload": {
                            "turn_id": "t",
                            "model": "gpt-6.3-astra",
                            "effort": "xhigh",
                        },
                    },
                )
            )
        )
        record.with_suffix(".meta.json").write_text(
            json.dumps({"description": "IMPL-1"})
        )
        retry = {"record": str(record), "reason": "targeted test failed"}
        catalogue = model_catalogue_fixture()
        with self.assertRaisesRegex(
            RoutingRefusal, "failed predecessor cards required"
        ):
            codex_retry(
                tier="high",
                profile="promoted",
                cards=["IMPL-1"],
                retry=retry,
                catalogue=catalogue,
            )
        with record.open("a") as out:
            out.write(
                "\n"
                + json.dumps(
                    {
                        "type": "event_msg",
                        "payload": {
                            "type": "task_complete",
                            "last_agent_message": "IMPL-1: FAILED\nTerminal state: blocked",
                        },
                    }
                )
            )
        self.assertEqual(
            codex_retry(
                tier="high",
                profile="promoted",
                cards=["IMPL-1"],
                retry=retry,
                catalogue=catalogue,
            ),
            ("high", "promoted", "gpt-6.3-astra", "max"),
        )
        without_max = json.loads(json.dumps(catalogue))
        astra = next(
            row for row in without_max["data"] if row["model"] == "gpt-6.3-astra"
        )
        astra["supportedReasoningEfforts"] = [
            item
            for item in astra["supportedReasoningEfforts"]
            if item["reasoningEffort"] != "max"
        ]
        with self.assertRaisesRegex(RoutingRefusal, "retry-only pair.*not offered"):
            codex_retry(
                tier="high",
                profile="promoted",
                cards=["IMPL-1"],
                retry=retry,
                catalogue=without_max,
            )
        rows = [json.loads(line) for line in record.read_text().splitlines()]
        rows[1]["payload"].update(model="gpt-6.3-astra", effort="max")
        record.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
        with self.assertRaisesRegex(RoutingRefusal, "not this card's starting rung"):
            codex_retry(
                tier="high",
                profile="promoted",
                cards=["IMPL-1"],
                retry=retry,
                catalogue=catalogue,
            )
        # Other starts keep their calibrated next-rung behavior.
        expected = {
            ("economy", "default"): ("standard", "default", "gpt-6.2-sol", "low"),
            ("standard", "default"): ("standard", "promoted", "gpt-6.2-sol", "medium"),
            ("standard", "promoted"): ("high", "default", "gpt-6.3-astra", "high"),
            ("high", "default"): ("high", "promoted", "gpt-6.3-astra", "xhigh"),
        }
        for (tier_word, profile), following in expected.items():
            start = resolve_codex_pair(tier_word, profile, model_catalogue_fixture())
            rows = json.loads(record.read_text().splitlines()[1])
            rows["payload"].update(model=start[0], effort=start[1])
            record.write_text(
                record.read_text().splitlines()[0] + "\n" + json.dumps(rows)
            )
            with self.subTest(rung=f"{tier_word}/{profile}"):
                self.assertEqual(
                    codex_retry(
                        tier=tier_word,
                        profile=profile,
                        cards=["IMPL-1"],
                        retry=retry,
                        catalogue=model_catalogue_fixture(),
                    ),
                    following,
                )

    def test_launch_pair_requires_explicit_coordinates_and_supports_native_calls(
        self,
    ) -> None:
        # A non-Codex model must be the canonical transcript id (IMPL-2); a
        # synthetic fixture name like "model-a" is exactly the harness-alias
        # shape the declare step now refuses.
        self.assertEqual(
            evidence.launch_pair(
                {
                    "runtime": "claude",
                    "model_evidence": model_evidence(),
                    "arguments": {"model": "claude-opus-5", "effort": "effort-1"},
                }
            ),
            ("claude-opus-5", "effort-1"),
        )
        for call in (
            {"runtime": "codex", "argv": ["codex", "exec"]},
            {
                "runtime": "claude",
                "model_evidence": model_evidence(),
                "arguments": {"model": "claude-opus-5"},
            },
        ):
            with (
                self.subTest(call=call),
                self.assertRaises(evidence.RoundEvidenceError),
            ):
                evidence.launch_pair(call)

    def test_declare_refuses_a_harness_alias_and_names_the_canonical_form(
        self,
    ) -> None:
        # OP-02/F-28: wave 1's declaration carried the harness alias `opus`, the
        # Claude adapter compares the canonical id the transcript records, and
        # every pair read `mismatch` although each was the declared rung.
        with self.assertRaises(evidence.RoundEvidenceError) as caught:
            evidence.launch_pair(
                {
                    "runtime": "claude",
                    "model_evidence": model_evidence(),
                    "arguments": {"model": "opus", "effort": "xhigh"},
                }
            )
        message = str(caught.exception)
        self.assertIn("DECLARED_MODEL_IS_AN_ALIAS", message)
        self.assertIn("opus", message)
        self.assertIn("claude-opus-5", message)

    def test_declare_records_the_canonical_claude_id_untranslated(self) -> None:
        for model in (
            "claude-opus-5-6",
            "claude-opus-5",
            "claude-sonnet-5",
            "claude-fable-5-1",
        ):
            with self.subTest(model=model):
                self.assertEqual(
                    evidence.launch_pair(
                        {
                            "runtime": "claude",
                            "model_evidence": model_evidence(),
                            "arguments": {"model": model, "effort": "xhigh"},
                        }
                    ),
                    (model, "xhigh"),
                )

    def test_declare_alias_refusal_is_scoped_to_the_non_codex_branch(self) -> None:
        # Edge case: a Codex call is read from argv as before; the canonical-id
        # grammar applies to the non-Codex branch only.
        self.assertEqual(
            evidence.launch_pair(
                {
                    "runtime": "codex",
                    "argv": [
                        "codex",
                        "exec",
                        "--model",
                        "opus",
                        "-c",
                        "model_reasoning_effort=xhigh",
                    ],
                }
            ),
            ("opus", "xhigh"),
        )

    def test_cli_capture_and_collect_generate_the_same_consumer_shapes(self) -> None:
        (self.root / "a.py").write_text("A")
        head = self.commit("A")
        output = io.StringIO()
        with redirect_stdout(output):
            status = evidence.main(
                [
                    "capture",
                    "--root",
                    str(self.root),
                    "--expected-base",
                    self.base,
                    "--agent",
                    "Agent 1",
                    "--runtime",
                    "codex",
                    "--record",
                    str(self.native()),
                ]
            )
        self.assertEqual(status, 0)
        snapshot = Path(self.directory.name) / "capture.json"
        snapshot.write_text(output.getvalue())
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        output = io.StringIO()
        with redirect_stdout(output):
            status = evidence.main(
                [
                    "collect",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--capture",
                    str(snapshot),
                    "--admitted-head",
                    head,
                ]
            )
        self.assertEqual(status, 0)
        result = json.loads(output.getvalue())
        self.assertEqual(
            set(result), {"manifest", "terminal_records", "receipts", "writers"}
        )
        validate_writer_provenance(self.root, result["receipts"], head)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(
                evidence.main(
                    [
                        "collect",
                        "--root",
                        str(self.root),
                        "--guide",
                        str(plan),
                        "--wave",
                        "2",
                        "--capture",
                        str(snapshot),
                        "--admitted-head",
                        head,
                    ]
                ),
                1,
            )

    def test_cli_collect_admits_a_repair_restoring_a_net_zero_path(self) -> None:
        plan_text = guide(("Agent 1", "IMPL-1", "alpha.txt"))
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(plan_text)

        self.git("checkout", "-b", "writer-planned", self.base)
        (self.root / "alpha.txt").write_text("planned output\n")
        planned_head = self.commit("planned writer")
        planned_capture = self.capture()

        self.git("checkout", "-b", "landing", self.base)
        self.git("cherry-pick", planned_head)
        landed_head = self.git("rev-parse", "HEAD")
        self.git("checkout", "-b", "writer-repair", landed_head)
        (self.root / "alpha.txt").write_text("alpha base\n")
        repair_head = self.commit("repair restores path")
        repair_capture = self.capture(owner="worker:repair", base=landed_head)

        self.git("checkout", "landing")
        self.git("cherry-pick", repair_head)
        admitted = self.git("rev-parse", "HEAD")
        self.assertEqual(
            evidence.tree(self.root, self.base), evidence.tree(self.root, admitted)
        )

        argv = [
            "collect",
            "--root",
            str(self.root),
            "--guide",
            str(plan),
            "--wave",
            "1",
            "--admitted-head",
            admitted,
        ]
        for index, snapshot in enumerate((planned_capture, repair_capture)):
            capture = Path(self.directory.name) / f"net-zero-capture-{index}.json"
            capture.write_text(json.dumps(snapshot))
            argv += ["--capture", str(capture)]

        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = evidence.main(argv)

        self.assertEqual((status, stderr.getvalue()), (0, ""))
        collected = json.loads(stdout.getvalue())
        self.assertEqual(
            [row["owner"] for row in collected["receipts"]],
            ["worker:A", "worker:repair"],
        )
        self.assertEqual(
            {
                path
                for row in collected["receipts"]
                for path in row["actual_changed_paths"]
            },
            {"alpha.txt"},
        )

    def test_gap_cli_refusal_leaves_nothing_its_rerun_trips_on(self) -> None:
        """`docs/audits/pragmatic-review-report-v132.md#CR-02`: no capture residue."""
        (self.root / "docs/impl-guides").mkdir(parents=True)
        (self.root / "docs/impl-guides/guide.md").write_text("# Guide\n")
        (self.root / "alpha.txt").write_text("alpha integrated\n", encoding="utf-8")
        head = self.commit("integrated alpha")
        output_path = Path(self.directory.name) / "gaps" / "collection-gap.json"
        output_path.parent.mkdir()
        argv = (
            "gap",
            "--root",
            str(self.root),
            "--guide",
            "docs/impl-guides/guide.md",
            "--wave",
            "0",
            "--base",
            self.base,
            "--head",
            head,
            "--owner",
            "orchestrator:fixture-gap",
            "--output",
            str(output_path),
        )
        with patch.object(
            evidence,
            "generate_round",
            side_effect=evidence.RoundEvidenceError("fixture: refused range"),
        ):
            refused = self.cli(*argv)
        left = sorted(path.name for path in output_path.parent.iterdir())
        status, _stdout, stderr = self.cli(*argv)
        self.assertEqual(
            (
                (1, "", "round evidence blocked: fixture: refused range\n"),
                [],
                (0, ""),
            ),
            (refused, left, (status, stderr)),
        )

    def test_gap_cli_captures_and_collects_one_integration_only_range(self) -> None:
        guide = self.root / "docs/impl-guides/guide.md"
        guide.parent.mkdir(parents=True)
        guide.write_text(
            "# Guide\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: first** — IMPL-1 — files: `alpha.txt` — "
            "complexity: S — reasoning: standard\n\n"
            "### IMPL-1: First\n\n#### Scope\n- Files: `alpha.txt`\n",
            encoding="utf-8",
        )
        guide_base = self.commit("guide")
        (self.root / "alpha.txt").write_text("alpha integrated\n", encoding="utf-8")
        head = self.commit("integrated alpha")
        output_path = Path(self.directory.name) / "collection-gap.json"
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            status = evidence.main(
                [
                    "gap",
                    "--root",
                    str(self.root),
                    "--guide",
                    "docs/impl-guides/guide.md",
                    "--wave",
                    "1",
                    "--base",
                    guide_base,
                    "--head",
                    head,
                    "--owner",
                    "orchestrator:fixture-gap",
                    "--output",
                    str(output_path),
                ]
            )
        self.assertEqual(0, status)
        self.assertEqual(
            str(output_path.resolve()), json.loads(stdout.getvalue())["collection"]
        )
        capture_path = output_path.with_name("capture-gap.json")
        self.assertTrue(capture_path.is_file())
        collection = json.loads(output_path.read_text(encoding="utf-8"))
        capture = json.loads(capture_path.read_text(encoding="utf-8"))
        self.assertEqual("orchestrator:fixture-gap", collection["writers"][0]["owner"])
        self.assertEqual("orchestrator:fixture-gap", capture["owner"])
        self.assertEqual("integration", collection["manifest"]["workers"][0]["role"])
        self.assertEqual(head, collection["writers"][0]["final_head"])
        collection_bytes = output_path.read_bytes()
        capture_bytes = capture_path.read_bytes()
        refusal = io.StringIO()
        with redirect_stderr(refusal):
            status = evidence.main(
                [
                    "gap",
                    "--root",
                    str(self.root),
                    "--guide",
                    "docs/impl-guides/guide.md",
                    "--wave",
                    "1",
                    "--base",
                    guide_base,
                    "--head",
                    head,
                    "--owner",
                    "orchestrator:fixture-gap",
                    "--output",
                    str(output_path),
                ]
            )
        self.assertEqual(1, status)
        self.assertEqual(
            1,
            refusal.getvalue().count(
                "refusing to replace existing gap collection artifact"
            ),
        )
        self.assertEqual(collection_bytes, output_path.read_bytes())
        self.assertEqual(capture_bytes, capture_path.read_bytes())

    def test_a_gap_collection_naming_no_guide_reads_no_plan(self) -> None:
        """`docs/audits/pragmatic-review-report-v132.md#CR-01`: the terminal's gaps."""
        (self.root / "alpha.txt").write_text("alpha integrated\n", encoding="utf-8")
        head = self.commit("integrated alpha")
        output_path = Path(self.directory.name) / "collection-gap.json"
        with patch.object(evidence, "git", wraps=evidence.git) as calls:
            evidence.gap_collection(
                self.root, "", 0, self.base, head, "orchestrator:gap", output_path
            )
        collection = json.loads(output_path.read_text(encoding="utf-8"))
        self.assertEqual(
            ([], [head], [["alpha.txt"]]),
            (
                [call.args for call in calls.call_args_list if "show" in call.args],
                [row["final_head"] for row in collection["receipts"]],
                [row["actual_changed_paths"] for row in collection["receipts"]],
            ),
        )

    def test_gap_cli_accepts_an_output_without_an_extension(self) -> None:
        (self.root / "alpha.txt").write_text("alpha integrated\n")
        head = self.commit("integrated alpha")
        output = Path(self.directory.name) / "report-gap"
        argv = (
            "gap",
            "--root",
            str(self.root),
            "--guide",
            "",
            "--wave",
            "0",
            "--base",
            self.base,
            "--head",
            head,
            "--owner",
            "orchestrator:gap",
            "--output",
            str(output),
        )
        status, _, error = self.cli(*argv)
        self.assertEqual(0, status, error)
        collection = json.loads(output.read_text())
        self.assertEqual(head, collection["receipts"][0]["final_head"])
        self.assertFalse(output.with_name("report-gap-checkout").exists())

        output.unlink()
        output.with_name("capture-report-gap.json").unlink()
        checkout = output.with_name("report-gap-checkout")
        checkout.write_text("existing checkout path\n")
        status, _, error = self.cli(*argv)
        self.assertEqual(1, status)
        self.assertEqual(
            "round evidence blocked: refusing to replace existing gap collection "
            f"artifact at {output.resolve()}; {next_step(evidence.ROUTE_GAP)}\n",
            error,
        )
        self.assertEqual("existing checkout path\n", checkout.read_text())

    def cli(self, *arguments: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = evidence.main(list(arguments))
        return status, out.getvalue(), err.getvalue()

    def _unadmitted_fixture(
        self,
        *,
        name: str = "valid",
        changed_paths: Sequence[str] = ("src/a.py",),
        cards: str = "IMPL-1",
        adopted_paths: str = "",
        bridge_before_writer: bool = False,
        status: str = "approved",
        register_path: str = "docs/audits/operator-decisions-fixture.md",
        act_guide: str = "docs/impl-guides/guide.md",
        commits_cell: str | None = None,
        duplicate_rows: int = 1,
        commit_register: bool = True,
        include_register: bool = True,
    ) -> dict[str, Any]:
        temporary = tempfile.TemporaryDirectory(prefix=f"unadmitted-{name}-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()

        def git(*arguments: str) -> str:
            return evidence.git(root, *arguments).decode().strip()

        def commit(message: str) -> str:
            git("add", "-A")
            git("commit", "-qm", message)
            return git("rev-parse", "HEAD")

        git("init", "-q")
        git("config", "user.email", "fixture@example.invalid")
        git("config", "user.name", "fixture")
        (root / "base").write_text("base\n", encoding="utf-8")
        commit("base")
        guide_path = "docs/impl-guides/guide.md"
        guide_text = (
            "# Guide\n\n**Start profile:** default\n\n"
            "### IMPL-1: one\n\n#### Scope\n"
            "- Files: `src/a.py`\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: fixture** — IMPL-1 — files: `src/a.py` — complexity: M — reasoning: standard\n\n"
            "### Guide execution wave 2 (sequential) — Integration\n"
        )
        guide_file = root / guide_path
        guide_file.parent.mkdir(parents=True, exist_ok=True)
        guide_file.write_text(guide_text, encoding="utf-8")
        round_base = commit("guide")
        bridge_commit = None
        if bridge_before_writer:
            (root / "between-round-and-writer").write_text(
                "intervening commit\n", encoding="utf-8"
            )
            bridge_commit = commit("intervening commit")
        for index, path in enumerate(changed_paths):
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"writer output {index}\n", encoding="utf-8")
        writer_commit = commit("card bytes [IMPL-1]")
        register = root / register_path
        if include_register:
            register.parent.mkdir(parents=True, exist_ok=True)
            commit_cell = commits_cell if commits_cell is not None else writer_commit
            row = (
                f"| D-1 | `{act_guide}` | {cards} | `{commit_cell}` | "
                f"fixture reason | operator | {status} | {adopted_paths} |"
            )
            rows = "\n".join(row for _ in range(duplicate_rows))
            register.write_text(
                "# Operator decisions\n\n"
                "| Decision | Guide | Cards | Commits | Reason | Operator | Status | Adopted paths |\n"
                "|---|---|---|---|---|---|---|---|\n"
                f"{rows}\n",
                encoding="utf-8",
            )
            if commit_register:
                commit("decision act")
        return {
            "root": root,
            "guide": guide_file,
            "guide_path": guide_path,
            "guide_text": guide_text,
            "round_base": round_base,
            "bridge_commit": bridge_commit,
            "writer_commit": writer_commit,
            "head": git("rev-parse", "HEAD"),
            "register": register,
            "decision": f"{register_path}#D-1",
        }

    @staticmethod
    def _unadmitted_capture_args(fixture: Mapping[str, Any]) -> tuple[str, ...]:
        return (
            "capture",
            "--root",
            str(fixture["root"]),
            "--expected-base",
            str(fixture["round_base"]),
            "--agent",
            "Agent 1",
            "--runtime",
            "codex",
            "--unadmitted",
            str(fixture["decision"]),
        )

    def test_unadmitted_writer_deviation_parser_reads_only_complete_lines(self) -> None:
        commit = "a" * 40
        digest = "b" * 64
        line = (
            "unadmitted-writer: IMPL-1 — launch not admitted; decision "
            "`docs/audits/operator-decisions-fixture.md#D-1`; commits "
            f"`{commit}`; native record none; tier unknown; model unknown; "
            "effort unknown; cost unknown"
        )
        digest_line = (
            "unadmitted-writer: IMPL-2 — launch not admitted; decision "
            "`docs/plumbrule/audits/operator-decisions-fixture.md#D-2`; commits "
            f"`{commit}`, `{commit}`; native record `{digest}`; tier unknown; "
            "model unknown; effort unknown; cost unknown"
        )
        self.assertEqual(
            [
                {
                    "card": "IMPL-1",
                    "decision": "docs/audits/operator-decisions-fixture.md#D-1",
                    "commits": [commit],
                    "native_record": "none",
                    "line": line,
                },
                {
                    "card": "IMPL-1",
                    "decision": "docs/audits/operator-decisions-fixture.md#D-1",
                    "commits": [commit],
                    "native_record": "none",
                    "line": line,
                },
                {
                    "card": "IMPL-2",
                    "decision": "docs/plumbrule/audits/operator-decisions-fixture.md#D-2",
                    "commits": [commit, commit],
                    "native_record": digest,
                    "line": digest_line,
                },
            ],
            evidence.unadmitted_writer_deviations(
                line
                + "\n- "
                + line
                + "\n"
                + digest_line
                + "\nA sentence mentions unadmitted-writer in passing.\n"
            ),
        )

    def test_unadmitted_capture_reads_committed_trees_without_writing_objects(
        self,
    ) -> None:
        for with_record in (False, True):
            fixture = self._unadmitted_fixture(name=f"fields-{with_record}")
            root = fixture["root"]
            record = None
            arguments = self._unadmitted_capture_args(fixture)
            if with_record:
                record = Path(self.directory.name) / f"native-{with_record}.txt"
                record.write_text("not JSON\n", encoding="utf-8")
                arguments += ("--record", str(record))
            before_status = evidence.git(root, "status", "--porcelain").decode()
            before_objects = evidence.git(root, "count-objects", "-v").decode()
            status, out, err = self.cli(*arguments)
            after_status = evidence.git(root, "status", "--porcelain").decode()
            after_objects = evidence.git(root, "count-objects", "-v").decode()
            self.assertEqual((0, ""), (status, err))
            snapshot = json.loads(out)
            block = snapshot["unadmitted_writer"]
            base_tree = evidence.tree(root, fixture["round_base"])
            writer_tree = evidence.tree(root, fixture["writer_commit"])
            self.assertEqual(
                (
                    snapshot["agent"],
                    snapshot["owner"],
                    snapshot["terminal_state"],
                    snapshot["expected_base"],
                    snapshot["observed_head"],
                    snapshot["committed"],
                    snapshot["produced_entries"],
                ),
                (
                    "Agent 1",
                    "unadmitted-writer:D-1:Agent-1",
                    "complete",
                    fixture["round_base"],
                    fixture["writer_commit"],
                    True,
                    {
                        path: writer_tree.get(path)
                        for path in base_tree.keys() | writer_tree.keys()
                        if base_tree.get(path) != writer_tree.get(path)
                    },
                ),
            )
            self.assertEqual(
                (
                    block["decision"],
                    block["commits"],
                    block["native_record"],
                    block["native_record_sha256"],
                ),
                (
                    fixture["decision"],
                    [fixture["writer_commit"]],
                    str(record.resolve()) if record is not None else "none",
                    hashlib.sha256(record.read_bytes()).hexdigest()
                    if record is not None
                    else "none",
                ),
            )
            self.assertEqual(
                (before_status, before_objects), (after_status, after_objects)
            )
            capture_file = Path(self.directory.name) / f"capture-{with_record}.json"
            capture_file.write_text(out, encoding="utf-8")
            with self.assertRaises(ProtectedAdmissionError):
                evidence.admitted_state(
                    root, [], "codex", capture_file, "exec", "verdict", "codex"
                )

    def test_collect_counts_an_unadmitted_capture_as_its_agents_receipt(self) -> None:
        fixture = self._unadmitted_fixture(name="collect")
        status, out, err = self.cli(*self._unadmitted_capture_args(fixture))
        self.assertEqual((0, ""), (status, err))
        capture = Path(self.directory.name) / "unadmitted-collect.json"
        capture.write_text(out, encoding="utf-8")
        integration = evidence.capture(
            fixture["root"],
            fixture["writer_commit"],
            integration_owner="orchestrator:integration",
        )
        integration_path = Path(self.directory.name) / "integration-collect.json"
        integration_path.write_text(
            evidence.canonical_json(integration), encoding="utf-8"
        )
        status, collected_text, err = self.cli(
            "collect",
            "--root",
            str(fixture["root"]),
            "--guide",
            str(fixture["guide"]),
            "--wave",
            "1",
            "--capture",
            str(capture),
            "--capture",
            str(integration_path),
            "--admitted-head",
            fixture["head"],
        )
        self.assertEqual((0, ""), (status, err))
        collected = json.loads(collected_text)
        writer = next(
            row
            for row in collected["receipts"]
            if row["owner"] == "unadmitted-writer:D-1:Agent-1"
        )
        self.assertEqual(writer["cards"], ["IMPL-1"])
        self.assertEqual(
            collected["unadmitted_writer"], [json.loads(out)["unadmitted_writer"]]
        )

    def test_collect_accepts_interleaved_unadmitted_writer_runs(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="interleaved-unadmitted-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name) / "repo"
        root.mkdir()
        evidence.git(root, "init", "-q")
        evidence.git(root, "config", "user.email", "fixture@example.invalid")
        evidence.git(root, "config", "user.name", "fixture")

        def commit(message: str) -> str:
            evidence.git(root, "add", "-A")
            evidence.git(root, "commit", "-qm", message)
            return evidence.git(root, "rev-parse", "HEAD").decode().strip()

        def write(path: str, value: str) -> None:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(value, encoding="utf-8")

        guide_path = "docs/impl-guides/guide.md"
        guide_file = root / guide_path
        guide_text = (
            "# Guide\n\n**Start profile:** default\n\n"
            "### IMPL-1: first card\n\n#### Scope\n- Files: `src/a/`\n\n"
            "### IMPL-2: second card\n\n#### Scope\n- Files: `src/b/`\n\n"
            "## Execution plan\n\n### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: fixture** — IMPL-1 — files: `src/a/` — "
            "complexity: M — reasoning: standard\n"
            "- **Agent 2 — Workstream B: fixture** — IMPL-2 — files: `src/b/` — "
            "complexity: M — reasoning: standard\n"
        )
        write(guide_path, guide_text)
        round_base = commit("add guide")
        captures: list[Path] = []

        def integration_capture(base: str, owner: str, name: str) -> str:
            snapshot = evidence.capture(root, base, integration_owner=owner)
            capture_path = Path(temporary.name) / f"{name}.json"
            capture_path.write_text(evidence.canonical_json(snapshot), encoding="utf-8")
            captures.append(capture_path)
            return snapshot["observed_head"]

        write("src/a/unrelated-1.py", "one\n")
        commit("unrelated change one")
        write("src/a/unrelated-2.py", "two\n")
        unrelated_prefix = commit("unrelated change two")
        integration_capture(round_base, "orchestrator:integration-prefix", "prefix")

        write("src/a/card.py", "card a\n")
        card_a_commit = commit("card A [IMPL-1]")
        register_a_path = "docs/audits/operator-decisions-a.md"
        register_a = root / register_a_path
        register_a.parent.mkdir(parents=True, exist_ok=True)
        register_a.write_text(
            "# Operator decisions\n\n"
            "| Decision | Guide | Cards | Commits | Reason | Operator | Status | Adopted paths |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"| D-A | `{guide_path}` | IMPL-1 | `{card_a_commit}` | fixture | "
            "operator | approved | |\n",
            encoding="utf-8",
        )
        register_a_commit = commit("approve act A")
        status, capture_a, err = self.cli(
            "capture",
            "--root",
            str(root),
            "--expected-base",
            round_base,
            "--agent",
            "Agent 1",
            "--runtime",
            "codex",
            "--unadmitted",
            f"{register_a_path}#D-A",
        )
        self.assertEqual((0, ""), (status, err))
        snapshot_a = json.loads(capture_a)
        self.assertEqual(snapshot_a["expected_base"], unrelated_prefix)
        capture_a_path = Path(temporary.name) / "card-a.json"
        capture_a_path.write_text(capture_a, encoding="utf-8")
        captures.append(capture_a_path)
        integration_capture(
            card_a_commit,
            "orchestrator:integration-act-a-register",
            "act-a-register",
        )

        write("src/b/unrelated.py", "middle\n")
        unrelated_middle = commit("unrelated change between acts")
        integration_capture(
            register_a_commit,
            "orchestrator:integration-middle",
            "middle",
        )

        write("src/b/card.py", "card b first\n")
        card_b_first_commit = commit("card B first commit [IMPL-2]")
        write("src/b/card.py", "card b final\n")
        card_b_commit = commit("card B second commit [IMPL-2]")
        register_b_path = "docs/audits/operator-decisions-b.md"
        (root / register_b_path).parent.mkdir(parents=True, exist_ok=True)
        (root / register_b_path).write_text(
            "# Operator decisions\n\n"
            "| Decision | Guide | Cards | Commits | Reason | Operator | Status | Adopted paths |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"| D-B | `{guide_path}` | IMPL-2 | `{card_b_first_commit}`, "
            f"`{card_b_commit}` | fixture | "
            "operator | approved | |\n",
            encoding="utf-8",
        )
        final_head = commit("approve act B")
        status, capture_b, err = self.cli(
            "capture",
            "--root",
            str(root),
            "--expected-base",
            round_base,
            "--agent",
            "Agent 2",
            "--runtime",
            "codex",
            "--unadmitted",
            f"{register_b_path}#D-B",
        )
        self.assertEqual((0, ""), (status, err))
        snapshot_b = json.loads(capture_b)
        self.assertEqual(snapshot_b["expected_base"], unrelated_middle)
        capture_b_path = Path(temporary.name) / "card-b.json"
        capture_b_path.write_text(capture_b, encoding="utf-8")
        captures.append(capture_b_path)
        integration_capture(
            card_b_commit,
            "orchestrator:integration-act-b-register",
            "act-b-register",
        )

        arguments = [
            "collect",
            "--root",
            str(root),
            "--guide",
            str(guide_file),
            "--wave",
            "1",
        ]
        for capture_path in captures:
            arguments.extend(("--capture", str(capture_path)))
        arguments.extend(("--admitted-head", final_head))
        status, collected_text, err = self.cli(*arguments)
        self.assertEqual((0, ""), (status, err))
        collected = json.loads(collected_text)
        receipts = {row["owner"]: row for row in collected["receipts"]}
        self.assertEqual(receipts["unadmitted-writer:D-A:Agent-1"]["cards"], ["IMPL-1"])
        self.assertEqual(receipts["unadmitted-writer:D-B:Agent-2"]["cards"], ["IMPL-2"])

    def test_an_unadmitted_base_refusal_names_the_derived_round_base(self) -> None:
        # v93 (NOP Flutter parity, act UW-02): the refusal named neither value, so
        # the caller re-derived the round base from the verification chain by hand.
        fixture = self._unadmitted_fixture(name="named-round-base")
        arguments = list(self._unadmitted_capture_args(fixture))
        arguments[arguments.index("--expected-base") + 1] = fixture["writer_commit"]
        self.assertEqual(
            (
                1,
                "",
                "round evidence blocked: "
                + routed(
                    "UNADMITTED_WRITER_RANGE: --expected-base "
                    f"{fixture['writer_commit']} differs from the derived round base "
                    f"{fixture['round_base']}",
                    evidence.ROUTE_CAPTURE_UNADMITTED,
                )
                + "\n",
            ),
            self.cli(*arguments),
        )

    def test_the_unadmitted_fixture_repository_repack_is_explicitly_enabled(
        self,
    ) -> None:
        # v143 CR-01: a release gate read 22 loose objects before a refusal and 0
        # after, because a commit's detached repack was pruning them meanwhile.
        fixture = self._unadmitted_fixture(name="explicit-repack")
        root = fixture["root"]
        planted = [
            evidence.git(root, "hash-object", "-w", "--stdin", data=seed).decode()
            for seed in (b"seed 40\n", b"seed 78\n")
        ]
        self.assertEqual(["17", "17"], [object_id[:2] for object_id in planted])
        evidence.git(
            root,
            "-c",
            "maintenance.auto=true",
            "-c",
            "maintenance.autoDetach=false",
            # Git's own strategy and threshold differ between versions.
            "-c",
            "maintenance.strategy=gc",
            "-c",
            "gc.auto=1",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "a commit that would start a repack",
        )
        counts = dict(
            line.split(": ", 1)
            for line in evidence.git(root, "count-objects", "-v").decode().splitlines()
        )
        expected_in_pack = {"legacy": "18", "new": "20"}[ARTIFACT_LAYOUT]
        self.assertEqual(("1", expected_in_pack), (counts["packs"], counts["in-pack"]))

    def test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role(
        self,
    ) -> None:
        def commit(root: Path, message: str) -> str:
            evidence.git(root, "add", "-A")
            evidence.git(root, "commit", "-qm", message)
            return evidence.git(root, "rev-parse", "HEAD").decode().strip()

        def args_with_base(fixture: Mapping[str, Any], base: str) -> list[str]:
            arguments = list(self._unadmitted_capture_args(fixture))
            arguments[arguments.index("--expected-base") + 1] = base
            return arguments

        def assert_refusal(
            fixture: Mapping[str, Any], tag: str, arguments: Sequence[str] | None = None
        ) -> None:
            root = fixture["root"]
            before_status = evidence.git(root, "status", "--porcelain").decode()
            before_objects = evidence.git(root, "count-objects", "-v").decode()
            status, out, err = self.cli(
                *(arguments or self._unadmitted_capture_args(fixture))
            )
            after_status = evidence.git(root, "status", "--porcelain").decode()
            after_objects = evidence.git(root, "count-objects", "-v").decode()
            self.assertEqual((1, ""), (status, out))
            self.assertTrue(err.startswith(f"round evidence blocked: {tag}: "), err)
            self.assertEqual(
                (before_status, before_objects), (after_status, after_objects)
            )

        invalid_acts = (
            ("missing committed act", {"include_register": False}),
            ("non decision register", {"register_path": "docs/audits/decisions.md"}),
            ("missing row", {"duplicate_rows": 0}),
            ("duplicate row", {"duplicate_rows": 2}),
            ("unapproved", {"status": "pending"}),
            ("malformed commit", {"commits_cell": "not-a-sha"}),
            ("unresolvable commit", {"commits_cell": "b" * 40}),
            ("missing committed guide", {"act_guide": "docs/impl-guides/missing.md"}),
            ("untracked register", {"commit_register": False}),
        )
        for name, options in invalid_acts:
            with self.subTest(case=name):
                fixture = self._unadmitted_fixture(name=name, **options)
                assert_refusal(fixture, "UNADMITTED_WRITER_ACT")

        edited = self._unadmitted_fixture(name="edited-register")
        edited["register"].write_text(
            edited["register"]
            .read_text(encoding="utf-8")
            .replace("approved", "approved edited"),
            encoding="utf-8",
        )
        with self.subTest(case="edited register"):
            assert_refusal(edited, "UNADMITTED_WRITER_ACT")

        staged = self._unadmitted_fixture(name="staged-register")
        staged["register"].write_text(
            staged["register"]
            .read_text(encoding="utf-8")
            .replace("approved", "pending"),
            encoding="utf-8",
        )
        evidence.git(
            staged["root"],
            "add",
            "--",
            staged["register"].relative_to(staged["root"]).as_posix(),
        )
        with self.subTest(case="staged register"):
            assert_refusal(staged, "UNADMITTED_WRITER_ACT")

        cards = self._unadmitted_fixture(name="different-cards", cards="IMPL-2")
        with self.subTest(case="cards differ"):
            assert_refusal(cards, "UNADMITTED_WRITER_CARDS")

        nonancestor = self._unadmitted_fixture(name="nonancestor")
        root = nonancestor["root"]
        main_branch = evidence.git(root, "branch", "--show-current").decode().strip()
        evidence.git(root, "checkout", "-qb", "side", nonancestor["round_base"])
        (root / "src/a.py").parent.mkdir(parents=True, exist_ok=True)
        (root / "src/a.py").write_text("side writer\n", encoding="utf-8")
        side_commit = commit(root, "side writer")
        evidence.git(root, "checkout", "-q", main_branch)
        text = nonancestor["register"].read_text(encoding="utf-8")
        nonancestor["register"].write_text(
            text.replace(nonancestor["writer_commit"], side_commit), encoding="utf-8"
        )
        commit(root, "point act at the other branch")
        with self.subTest(case="commit is not an ancestor"):
            assert_refusal(nonancestor, "UNADMITTED_WRITER_RANGE")

        not_above = self._unadmitted_fixture(name="not-above-base")
        not_above["register"].write_text(
            not_above["register"]
            .read_text(encoding="utf-8")
            .replace(not_above["writer_commit"], not_above["round_base"]),
            encoding="utf-8",
        )
        commit(not_above["root"], "act names the guide base")
        parent = (
            evidence.git(not_above["root"], "rev-parse", f"{not_above['round_base']}^")
            .decode()
            .strip()
        )
        with self.subTest(case="commit is not above the round base"):
            assert_refusal(
                not_above,
                "UNADMITTED_WRITER_RANGE",
                args_with_base(not_above, parent),
            )

        wrong_base = self._unadmitted_fixture(name="wrong-expected-base")
        with self.subTest(case="expected base differs from the interval base"):
            assert_refusal(
                wrong_base,
                "UNADMITTED_WRITER_RANGE",
                args_with_base(wrong_base, wrong_base["writer_commit"]),
            )

        wrong_round_base = self._unadmitted_fixture(
            name="wrong-round-base", bridge_before_writer=True
        )
        with self.subTest(case="writer run follows an unrelated commit"):
            status, out, err = self.cli(
                *self._unadmitted_capture_args(wrong_round_base)
            )
            self.assertEqual((0, ""), (status, err))
            snapshot = json.loads(out)
            before = evidence.tree(
                wrong_round_base["root"], wrong_round_base["bridge_commit"]
            )
            after = evidence.tree(
                wrong_round_base["root"], wrong_round_base["writer_commit"]
            )
            self.assertEqual(
                snapshot["expected_base"], wrong_round_base["bridge_commit"]
            )
            self.assertEqual(
                snapshot["produced_entries"],
                {
                    path: after.get(path)
                    for path in before.keys() | after.keys()
                    if before.get(path) != after.get(path)
                },
            )

        nonconsecutive = self._unadmitted_fixture(name="nonconsecutive")
        root = nonconsecutive["root"]
        (root / "src/a.py").write_text("intermediate\n", encoding="utf-8")
        commit(root, "intermediate writer commit")
        (root / "src/a.py").write_text("last\n", encoding="utf-8")
        last = commit(root, "last writer commit")
        contents = nonconsecutive["register"].read_text(encoding="utf-8")
        nonconsecutive["register"].write_text(
            contents.replace(
                nonconsecutive["writer_commit"],
                f"{nonconsecutive['writer_commit']}, {last}",
            ),
            encoding="utf-8",
        )
        commit(root, "act names a nonconsecutive run")
        with self.subTest(case="commits are not consecutive"):
            assert_refusal(nonconsecutive, "UNADMITTED_WRITER_RANGE")

        merge_fixture = self._unadmitted_fixture(name="merge-commit")
        root = merge_fixture["root"]
        main_branch = evidence.git(root, "branch", "--show-current").decode().strip()
        evidence.git(root, "checkout", "-qb", "side", merge_fixture["writer_commit"])
        with (root / "src/a.py").open("a", encoding="utf-8") as stream:
            stream.write("side addition\n")
        commit(root, "side change")
        evidence.git(root, "checkout", "-q", main_branch)
        evidence.git(root, "merge", "--no-ff", "side", "-m", "merge writer run")
        merge_commit = evidence.git(root, "rev-parse", "HEAD").decode().strip()
        contents = merge_fixture["register"].read_text(encoding="utf-8")
        merge_fixture["register"].write_text(
            contents.replace(merge_fixture["writer_commit"], merge_commit),
            encoding="utf-8",
        )
        commit(root, "act names merge run")
        with self.subTest(case="merge commit"):
            assert_refusal(
                merge_fixture,
                "UNADMITTED_WRITER_RANGE",
                args_with_base(merge_fixture, merge_fixture["head"]),
            )

        outside = self._unadmitted_fixture(
            name="outside-scope", changed_paths=("src/a.py", "src/extra.py")
        )
        with self.subTest(case="unadopted path outside scope"):
            assert_refusal(outside, "UNADMITTED_WRITER_SCOPE")

        adopted = self._unadmitted_fixture(
            name="adopted-path",
            changed_paths=("src/a.py", "src/extra.py"),
            adopted_paths="`src/extra.py=unit test requested by the card`",
        )
        with self.subTest(case="adopted path"):
            status, out, err = self.cli(*self._unadmitted_capture_args(adopted))
            self.assertEqual(0, status, err)
            block = json.loads(out)["unadmitted_writer"]
            self.assertEqual(
                block["adopted_paths"],
                [{"path": "src/extra.py", "reason": "unit test requested by the card"}],
            )
            self.assertEqual(
                err,
                "collect flags: "
                + shlex.join(
                    [
                        "--integration-path",
                        "src/extra.py",
                        "--integration-repair",
                        "src/extra.py=unit test requested by the card",
                    ]
                )
                + "\n",
            )

        def report_text(fixture: Mapping[str, Any]) -> str:
            commit_id = fixture["writer_commit"]
            line = (
                "unadmitted-writer: IMPL-1 — launch not admitted; decision `"
                + fixture["decision"]
                + f"`; commits `{commit_id}`; native record none; tier unknown; "
                "model unknown; effort unknown; cost unknown"
            )
            return (
                "# Implementation report\n\n"
                f"**Source:** `{fixture['guide_path']}`, `none`\n\n"
                "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
                f"| `{fixture['guide_path']}#IMPL-1` | implemented | fixture |\n\n"
                "## Deviations from plan\n\n- " + line + "\n\n"
                f"## Handoff\n- Source: `{fixture['guide_path']}`\n"
                f"- Scope: `{fixture['guide_path']}#IMPL-1`\n"
                "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
            )

        repeated = self._unadmitted_fixture(name="repeat")
        report = (
            repeated["root"] / "docs/impl-guides/guide-impl-report-20261103-1200.md"
        )
        report.write_text(report_text(repeated), encoding="utf-8")
        commit(repeated["root"], "report the recovered writer")
        with self.subTest(case="repeat in this guide"):
            assert_refusal(repeated, "UNADMITTED_WRITER_REPEAT")

        other_guide = self._unadmitted_fixture(name="other-guide")
        root = other_guide["root"]
        other_path = root / "docs/impl-guides/other.md"
        other_path.write_text(
            "# Other guide\n\n### IMPL-1: same card id\n", encoding="utf-8"
        )
        commit(root, "second guide")
        other_report = root / "docs/impl-guides/other-impl-report-20261103-1200.md"
        other_report.write_text(
            report_text(other_guide).replace(
                other_guide["guide_path"], "docs/impl-guides/other.md"
            ),
            encoding="utf-8",
        )
        commit(root, "other guide report")
        with self.subTest(case="other guide report does not repeat"):
            status, out, err = self.cli(*self._unadmitted_capture_args(other_guide))
            self.assertEqual(0, status, err)
            self.assertEqual(json.loads(out)["owner"], "unadmitted-writer:D-1:Agent-1")

        for name, path in (
            (
                "verification report",
                "docs/impl-guides/foreign-verify-report-20261103-1200.md",
            ),
            ("outcome report", "docs/audits/outcome-review-20261103-1200.md"),
            (
                "terminal ledger",
                "docs/cycle-state/fixture-terminal-ledger-20261103-1200.md",
            ),
        ):
            with self.subTest(case=f"protected {name}"):
                fixture = self._unadmitted_fixture(
                    name=f"protected-{name.replace(' ', '-')}", changed_paths=(path,)
                )
                assert_refusal(fixture, "UNADMITTED_WRITER_ROLE")

        for name, extra in (
            ("lost combination", ("--lost", "host stopped")),
            (
                "integration combination",
                ("--integration-owner", "orchestrator:integration"),
            ),
        ):
            with self.subTest(case=name):
                fixture = self._unadmitted_fixture(name=name.replace(" ", "-"))
                assert_refusal(
                    fixture,
                    "UNADMITTED_WRITER_ROLE",
                    list(self._unadmitted_capture_args(fixture)) + list(extra),
                )

        unknown_agent = self._unadmitted_fixture(name="protected-agent")
        unknown_args = list(self._unadmitted_capture_args(unknown_agent))
        unknown_args[unknown_args.index("--agent") + 1] = "Verifier"
        with self.subTest(case="agent is not a writer"):
            assert_refusal(unknown_agent, "UNADMITTED_WRITER_ROLE", unknown_args)

        valid = self._unadmitted_fixture(name="positive-control")
        with self.subTest(case="positive control"):
            status, out, err = self.cli(*self._unadmitted_capture_args(valid))
            self.assertEqual((0, ""), (status, err))
            capture = Path(self.directory.name) / "positive-control-capture.json"
            capture.write_text(out, encoding="utf-8")
            with self.assertRaises(ProtectedAdmissionError):
                evidence.admitted_state(
                    valid["root"], [], "codex", capture, "exec", "verdict", "codex"
                )

    def test_missing_card_receipts_names_the_ordinary_routes_before_the_recovery(
        self,
    ) -> None:
        collected = {
            "manifest": {
                "workers": [
                    {
                        "owner": "orchestrator:integration",
                        "cards": [],
                        "owned_paths": [],
                        "role": "integration",
                    }
                ]
            },
            "receipts": [
                {
                    "owner": "orchestrator:integration",
                    "cards": [],
                    "actual_changed_paths": [],
                }
            ],
        }
        with self.assertRaises(evidence.RoundEvidenceError) as caught:
            evidence.collection_card_coverage(collected, ["IMPL-1"])
        expected_tail = (
            "; capture each writer with round_evidence.py capture, declare a host-killed "
            "writer with capture --lost, or repair the card; only as a last resort, after "
            "a committed operator decision row naming the cards and commits, recover "
            "committed bytes with capture --unadmitted <decision path#row>"
        )
        message = str(caught.exception)
        self.assertTrue(message.startswith("missing card receipts: IMPL-1"))
        self.assertEqual(
            routed(
                "missing card receipts: IMPL-1" + expected_tail, evidence.ROUTE_CAPTURE
            ),
            message,
        )
        recovery_index = message.index("--unadmitted")
        for ordinary_route in ("capture", "--lost", "repair"):
            with self.subTest(route=ordinary_route):
                self.assertLess(message.index(ordinary_route), recovery_index)
        self.assertLess(message.index("last resort"), recovery_index)
        self.assertLess(message.index("operator decision"), recovery_index)

        report = (
            "# Implementation report\n\n"
            "**Source:** `docs/impl-guides/guide.md`, `none`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-2` | implemented | fixture |\n"
        )
        readiness_error = "missing card receipts: IMPL-2" + expected_tail
        readiness = {
            "admitted_head": evidence.git(self.root, "rev-parse", "HEAD")
            .decode()
            .strip(),
            "collection": {"receipts": []},
            "required_readings": [],
        }
        with (
            patch(
                "tools.report_preflight.implementation_readiness_errors",
                return_value=[],
            ),
            patch.object(
                evidence,
                "collection_reaches",
                side_effect=evidence.RoundEvidenceError(readiness_error),
            ),
        ):
            errors = report_preflight.verifier_readiness_errors(
                report,
                root=self.root,
                artifact_path="docs/impl-guides/fixture-impl-report.md",
                readiness=readiness,
            )
        self.assertEqual(
            errors,
            ["before-verifier writer provenance: " + readiness_error],
        )

    def test_a_delegating_codex_writer_is_one_terminal_writer_with_child_provenance(
        self,
    ) -> None:
        # cpto_playbook 2026-11-22: three completed writers with 0, 3 and 2 bound
        # subAgent children; the 3- and 2-child captures were refused.
        from tests.test_protected_runtime_record import ProtectedRuntimeRecordTests

        fixture = ProtectedRuntimeRecordTests()
        directory = Path(self.directory.name)
        (self.root / "alpha.txt").write_text("alpha delegated\n")
        for count in (0, 3, 2):
            with self.subTest(children=count):
                ids = [f"child-{count}-{n}" for n in range(count)]
                root_records = fixture.codex_native_records()
                if ids:
                    root_records.insert(-1, fixture.codex_spawn_event(*ids))
                children = [
                    (
                        child,
                        fixture.write(
                            directory,
                            child,
                            fixture.codex_child_records(
                                child, model="child-model", effort="medium"
                            ),
                        ),
                    )
                    for child in ids
                ]
                manifest = fixture.write(
                    directory,
                    f"result-{count}",
                    fixture.codex_child_manifest(
                        fixture.write(directory, f"root-{count}", root_records),
                        children,
                    ),
                )
                snapshot = evidence.capture(
                    self.root,
                    self.base,
                    agent="Agent 1",
                    runtime="codex",
                    record=manifest,
                )
                self.assertEqual(
                    (fixture.CODEX_SESSION_ID, "complete"),
                    (snapshot["owner"], snapshot["terminal_state"]),
                )

    def test_a_killed_codex_writer_is_captured_as_a_declared_loss(self) -> None:
        # Killed by ENOSPC (Litoralul #10): its rollout opened and never ended.
        rollout = self.native("codex:H", terminal=False)
        with self.assertRaisesRegex(ValueError, "writer_terminal_evidence"):
            evidence.capture(
                self.root, self.base, agent="Agent 1", runtime="codex", record=rollout
            )
        declared = (
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            self.base,
            "--agent",
            "Agent 1",
            "--runtime",
            "codex",
            "--lost",
            "ENOSPC: the host disk filled",
            "--record",
            str(rollout),
        )
        status, out, err = self.cli(*declared)
        self.assertEqual(status, 0, err)
        snapshot = json.loads(out)
        self.assertEqual(
            {
                key: snapshot[key]
                for key in (
                    "agent",
                    "owner",
                    "terminal_state",
                    "produced_entries",
                    "committed",
                    "observed_head",
                    "workspace_closeout",
                    "declared_loss",
                )
            },
            {
                "agent": "Agent 1",
                "owner": "declared-loss:Agent-1",
                "terminal_state": "blocked",
                "produced_entries": {},
                "committed": True,
                "observed_head": self.base,
                "workspace_closeout": "retained-clean",
                "declared_loss": {
                    "reason": "ENOSPC: the host disk filled",
                    "partial_record": str(rollout.resolve()),
                    "partial_record_sha256": hashlib.sha256(
                        rollout.read_bytes()
                    ).hexdigest(),
                },
            },
        )
        # The capture is no native record, so it never admits a protected verifier.
        capture = Path(self.directory.name) / "declared-loss.json"
        capture.write_text(out)
        with self.assertRaisesRegex(ProtectedAdmissionError, "missing accepted_model"):
            evidence.admitted_state(
                self.root, [], "codex", capture, "exec", "verdict", "codex"
            )
        for arguments, refusal in (
            (declared[:5] + declared[7:], "DECLARED_LOSS: "),
            (declared + ("--integration-owner", "integration"), "DECLARED_LOSS: "),
            (declared[:10] + (" ",), "DECLARED_LOSS: "),
        ):
            with self.subTest(refusal=refusal, arguments=arguments[5:]):
                self.assertIn(refusal, self.cli(*arguments)[2])
        # Partial edits are archived and discarded first; a dirty workspace, or
        # one holding commits beyond its base, is refused by name.
        (self.root / "partial.py").write_text("half a change\n")
        self.assertIn("DECLARED_LOSS_DIRTY", self.cli(*declared)[2])
        self.commit("the writer's own commit")
        self.assertIn("DECLARED_LOSS_NOT_AT_BASE", self.cli(*declared)[2])

    def test_a_declared_loss_capture_covers_its_cards_with_a_bounded_shutdown_receipt(
        self,
    ) -> None:
        directory = Path(self.directory.name)
        plan = directory / "guide.md"
        plan.write_text(
            guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py"))
        )
        killed = directory / "killed-worktree"
        self.git("worktree", "add", "--detach", str(killed), self.base)
        (self.root / "a.py").write_text("A\n")
        head = self.commit("Agent 1")
        captures = {
            "delivered": self.capture(),
            "lost": evidence.capture(
                killed,
                self.base,
                agent="Agent 2",
                runtime="codex",
                lost="usage limit reached",
            ),
            "normal": evidence.capture(
                killed,
                self.base,
                agent="Agent 2",
                runtime="codex",
                record=self.native("codex:B"),
            ),
        }
        for name, snapshot in captures.items():
            (directory / f"{name}.json").write_text(json.dumps(snapshot))

        def collect(*names: str) -> tuple[int, str, str]:
            return self.cli(
                "collect",
                "--root",
                str(self.root),
                "--guide",
                str(plan),
                "--wave",
                "1",
                *(
                    part
                    for name in names
                    for part in ("--capture", str(directory / f"{name}.json"))
                ),
                "--admitted-head",
                head,
            )

        status, out, err = collect("delivered", "lost")
        self.assertEqual(status, 0, err)
        result = json.loads(out)
        receipt = next(
            row for row in result["receipts"] if row["owner"] == "declared-loss:Agent-2"
        )
        self.assertEqual(
            (
                receipt["cards"],
                receipt["terminal_state"],
                receipt["collector_status"],
                receipt["actual_changed_paths"],
                receipt["final_head"],
            ),
            (["IMPL-2"], "blocked", "bounded-shutdown", [], self.base),
        )
        evidence.collection_reaches(
            self.root, result, head, required_cards=["IMPL-1", "IMPL-2"]
        )
        status, _, err = collect("delivered", "lost", "normal")
        self.assertEqual(status, 1)
        self.assertIn(
            "DECLARED_LOSS_CONFLICT: a declared-loss capture and another capture "
            "name the same agent: Agent 2",
            err,
        )

    def test_a_parking_refusal_names_the_register_column_it_read(self) -> None:
        plan = "docs/impl-guides/guide.md"
        (self.root / plan).parent.mkdir(parents=True)
        (self.root / plan).write_text("# Guide\n\n### IMPL-2: two\n")
        register = "docs/cycle-state/cycle-decisions-20261009-1138.md"
        (self.root / register).parent.mkdir(parents=True)
        (self.root / register).write_text(
            "| # | Gate or card ref | The exact question | Re-test command |\n"
            "|---|---|---|---|\n"
            f"| D-01 | decision-needed card `{plan}#IMPL-2` | Admit its scope? | "
            "`python3 -c 'print(1)'` |\n"
        )
        self.commit("guide and its decision register")

        self.assertEqual(
            evidence.parked_decision_entries(self.root, plan, [f"{register}#D-01"]),
            (
                [],
                [
                    f"{register}#D-01 parks nothing: no single card of {plan} "
                    "in `Gate / card ref`"
                ],
            ),
        )

    def test_repair_preflight_admits_an_attempt_omitting_exactly_its_parked_cards(
        self,
    ) -> None:
        from tests import test_cycle_fold as fold
        from tools import round_close

        cycle = fold.Package(self)
        root, plan = cycle.root, fold.GUIDE
        card_root = identity(plan)
        contract = round_close._phase_contract()
        cycle.verify("partial", "partial")
        cycle.row(fold.OP_1, fold.OP_2)
        verification = str(cycle.head)
        register = "docs/cycle-state/cycle-decisions-20261009-1138.md"

        def entry(
            number: int,
            card: str,
            retest: str = "`python3 -c 'print(1)'`",
            question: str = "Admit its scope?",
        ) -> str:
            return (
                f"| D-0{number} | decision-needed card `{card}` | {question} "
                f"| parked | {retest} | open |\n"
            )

        rows = (
            "| # | Gate / card ref | The exact question | Conservative default "
            "held while unanswered | Re-test command | Status |\n"
            "|---|---|---|---|---|---|\n"
            + entry(2, f"{plan}#IMPL-2")
            + entry(3, "docs/impl-guides/other.md#IMPL-2")
            + entry(4, f"{plan}#IMPL-2", retest="none yet")
            + entry(6, f"{plan}#IMPL-2", question=" ")
            + entry(7, f"{plan}#IMPL-9")
        )
        cycle.put(register, rows)

        def preflight(*parked: str, cards: tuple[str, ...] = ("IMPL-1",)) -> Any:
            return evidence.repair_preflight(
                root, plan, verification, cycle.ledger, None, cards, parked=parked
            )

        admitted = preflight(f"{register}#D-02")
        self.assertEqual(
            (
                admitted["launch_admitted"],
                admitted["attempted_cards"],
                admitted["parked_cards"],
                admitted["inputs"]["parked"],
            ),
            (
                True,
                [f"{card_root}#IMPL-1"],
                [f"{card_root}#IMPL-2"],
                [f"{register}#D-02"],
            ),
        )
        # A dispatch replays the admitted attempt with its parked entries.
        context = Path(self.directory.name) / "attempt-context.json"
        context.write_text(evidence.canonical_json(admitted))
        self.assertEqual(
            evidence.repair_dispatch_context(
                root, plan, verification, None, ["IMPL-1"], context
            ),
            (),
        )
        context.write_text(
            evidence.canonical_json(
                {**admitted, "inputs": {**admitted["inputs"], "parked": "D-02"}}
            )
        )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "attempt context has invalid parked entries"
        ):
            evidence.repair_dispatch_context(
                root, plan, verification, None, ["IMPL-1"], context
            )
        # Without a parking entry the selection's own refusal stands unchanged,
        # and a parked card is no longer part of the attempt.
        with self.assertRaisesRegex(
            contract.ScopeViolation, "^implementation attempt must equal"
        ):
            preflight()
        with self.assertRaises(evidence.RoundEvidenceError) as refused:
            preflight(f"{register}#D-02", cards=("IMPL-1", "IMPL-2"))
        self.assertEqual(
            str(refused.exception),
            routed(
                "implementation attempt must equal the repair selection; "
                f"expected {[f'{card_root}#IMPL-1']}, "
                f"got {[f'{card_root}#IMPL-1', f'{card_root}#IMPL-2']}",
                evidence.ROUTE_REPAIR_PREFLIGHT_PARKED,
            ),
        )
        # Uncommitted, naming another card or carrying no question or re-test
        # command, an entry parks nothing; the refusal names the omitted card.
        (root / register).write_text(rows + entry(5, f"{plan}#IMPL-2"))
        for reference, reason in (
            (
                f"{register}#D-05",
                "no single entry D-05 is committed in a decision register at HEAD",
            ),
            (
                "docs/cycle-state/later-decisions.md#D-01",
                "no single entry D-01 is committed in a decision register at HEAD",
            ),
            (
                "CLAUDE.md#D-02",
                "no single entry D-02 is committed in a decision register at HEAD",
            ),
            (
                f"{register}#D-03",
                f"no single card of {plan} in `Gate / card ref`",
            ),
            (f"{register}#D-04", "no `Re-test command` code span"),
            (f"{register}#D-06", "no `The exact question` text"),
            (f"{register}#D-07", f"{plan} has no IMPL-9"),
        ):
            with (
                self.subTest(reference=reference),
                self.assertRaises(evidence.RoundEvidenceError) as refused,
            ):
                preflight(reference)
            self.assertEqual(
                str(refused.exception),
                routed(
                    "implementation attempt must equal the repair selection; "
                    f"expected {[f'{card_root}#IMPL-1', f'{card_root}#IMPL-2']}, "
                    f"got {[f'{card_root}#IMPL-1']}; omitted and not parked: "
                    f"{card_root}#IMPL-2; "
                    f"{reference} parks nothing: {reason}",
                    evidence.ROUTE_REPAIR_PREFLIGHT_PARKED,
                ),
            )

    def test_repair_dispatch_rederives_the_act_named_by_its_context(self) -> None:
        guide = "docs/impl-guides/guide.md"
        verification = "docs/impl-guides/guide-verify-report-20261009-1201.md"
        act = "docs/cycle-state/acts.md#RESUME-01"
        context_path = Path(self.directory.name) / "attempt-context.json"

        def context(resumption: str | None) -> dict[str, Any]:
            inputs: dict[str, Any] = {
                "guide": guide,
                "verification": verification,
                "ledger": "ledger.md",
                "supplement": None,
            }
            if resumption is not None:
                inputs["global_gate_resumption"] = resumption
            return {
                "launch_admitted": True,
                "attempted_cards": [f"{identity(guide)}#IMPL-1"],
                "inputs": inputs,
            }

        for name, resumption, admitted in (
            ("named act", act, True),
            ("missing act", None, False),
            ("other act", "docs/cycle-state/acts.md#RESUME-02", False),
        ):
            with self.subTest(name=name):
                value = context(resumption)
                context_path.write_text(evidence.canonical_json(value))

                def rederive(
                    *args: Any,
                    _resumption: str | None = resumption,
                    _value: dict[str, Any] = value,
                    **kwargs: Any,
                ) -> dict[str, Any]:
                    self.assertEqual(_resumption, kwargs["global_gate_resumption"])
                    if _resumption != act:
                        raise evidence.RoundEvidenceError("global gate act refused")
                    return _value

                with (
                    patch.object(evidence, "repair_preflight", side_effect=rederive),
                    patch.object(evidence, "repair_feasibility", return_value=()),
                ):
                    if admitted:
                        self.assertEqual(
                            (),
                            evidence.repair_dispatch_context(
                                self.root,
                                guide,
                                verification,
                                None,
                                ["IMPL-1"],
                                context_path,
                            ),
                        )
                    else:
                        with self.assertRaisesRegex(
                            evidence.RoundEvidenceError, "global gate act refused"
                        ):
                            evidence.repair_dispatch_context(
                                self.root,
                                guide,
                                verification,
                                None,
                                ["IMPL-1"],
                                context_path,
                            )

    def test_repair_dispatch_rederives_the_approvals_named_by_its_context(self) -> None:
        guide = "docs/impl-guides/guide.md"
        verification = "docs/impl-guides/guide-verify-report-20261009-1201.md"
        context_path = Path(self.directory.name) / "attempt-context.json"
        approvals = ["docs/audits/operator-decisions-budget.md"]
        inputs: dict[str, Any] = {
            "guide": guide,
            "verification": verification,
            "ledger": "ledger.md",
            "supplement": None,
            "budget_amendments": approvals,
        }
        value = {
            "launch_admitted": True,
            "attempted_cards": [f"{identity(guide)}#IMPL-1"],
            "inputs": inputs,
        }
        dispatch = (self.root, guide, verification, None, ["IMPL-1"], context_path)
        with (
            patch.object(evidence, "repair_preflight", return_value=value) as fresh,
            patch.object(evidence, "repair_feasibility", return_value=()),
        ):
            context_path.write_text(evidence.canonical_json(value))
            self.assertEqual((), evidence.repair_dispatch_context(*dispatch))
            self.assertEqual(approvals, fresh.call_args.kwargs["budget_amendments"])
            inputs["budget_amendments"] = [""]
            context_path.write_text(evidence.canonical_json(value))
            with self.assertRaisesRegex(
                evidence.RoundEvidenceError, "invalid budget amendments"
            ):
                evidence.repair_dispatch_context(*dispatch)

    def test_repair_keeps_the_same_context_at_a_later_head(self) -> None:
        from tests import test_cycle_fold as fold

        cycle = fold.Package(self)
        cycle.verify("partial", "partial")
        cycle.row(fold.OP_1, fold.OP_2)

        def preflight(*cards: str) -> dict[str, Any]:
            return evidence.repair_preflight(
                cycle.root, fold.GUIDE, str(cycle.head), cycle.ledger, None, cards
            )

        first = preflight("IMPL-1", "IMPL-2")
        context = Path(self.directory.name) / "attempt-context.json"
        context.write_text(evidence.canonical_json(first))
        cycle.put("later.txt", "a later wave's commit")
        later = preflight("IMPL-2", "IMPL-1")
        self.assertTrue(first["launch_admitted"])
        self.assertFalse({"base", "reservation"} & first.keys())
        self.assertEqual(evidence._comparable(first), evidence._comparable(later))
        self.assertEqual(
            (),
            evidence.repair_dispatch_context(
                cycle.root, fold.GUIDE, str(cycle.head), None, ["IMPL-2"], context
            ),
        )

    def test_repair_dispatch_context_compares_its_attempt_through_the_owner(
        self,
    ) -> None:
        guide = "docs/impl-guides/guide.md"
        verification = "docs/impl-guides/guide-verify-report-20261009-1201.md"
        context_path = Path(self.directory.name) / "attempt-context.json"
        inputs = {
            "guide": guide,
            "verification": verification,
            "ledger": "ledger.md",
            "supplement": None,
        }
        admitted = {
            "launch_admitted": True,
            "attempted_cards": [f"{identity(guide)}#IMPL-1"],
            "inputs": inputs,
        }

        def dispatch(
            value: dict[str, Any], *, same: bool = True
        ) -> tuple[dict[str, str], ...] | str:
            context_path.write_text(evidence.canonical_json(value))
            with (
                patch.object(evidence, "repair_preflight", return_value=value),
                patch.object(evidence, "repair_feasibility", return_value=()),
                patch.object(
                    evidence.attempt_identity,
                    "same_dispatch",
                    wraps=evidence.attempt_identity.same_dispatch,
                    **({} if same else {"return_value": False}),
                ) as owner,
            ):
                try:
                    result = evidence.repair_dispatch_context(
                        self.root, guide, verification, None, ["IMPL-1"], context_path
                    )
                except evidence.RoundEvidenceError as error:
                    result = str(error)
            self.assertEqual(1, owner.call_count)
            return result

        differs = routed(
            "invalid attempt context: attempt context differs from dispatch",
            evidence.ROUTE_REPAIR_PREFLIGHT,
        )
        for name, value, same, expected in (
            ("the dispatch's attempt", admitted, True, ()),
            (
                "another supplement",
                {**admitted, "inputs": {**inputs, "supplement": "other.md"}},
                True,
                differs,
            ),
            (
                "another guide",
                {**admitted, "inputs": {**inputs, "guide": "docs/other.md"}},
                True,
                differs,
            ),
            (
                "an unknown input",
                {**admitted, "inputs": {**inputs, "extra": 1}},
                True,
                differs,
            ),
            (
                "no supplement key",
                {
                    **admitted,
                    "inputs": {k: v for k, v in inputs.items() if k != "supplement"},
                },
                True,
                differs,
            ),
            ("the owner refusing", admitted, False, differs),
        ):
            with self.subTest(name=name):
                self.assertEqual(expected, dispatch(value, same=same))
        # A context with no ledger fails reading it, before any comparison.
        context_path.write_text(
            evidence.canonical_json(
                {
                    **admitted,
                    "inputs": {k: v for k, v in inputs.items() if k != "ledger"},
                }
            )
        )
        with self.assertRaises(evidence.RoundEvidenceError) as refused:
            evidence.repair_dispatch_context(
                self.root, guide, verification, None, ["IMPL-1"], context_path
            )
        self.assertEqual(
            routed(
                "invalid attempt context: 'ledger'", evidence.ROUTE_REPAIR_PREFLIGHT
            ),
            str(refused.exception),
        )

    def test_repair_dispatch_context_threads_the_pending_report_identity(self) -> None:
        guide = "docs/impl-guides/guide.md"
        verification = "docs/impl-guides/guide-verify-report-20261009-1201.md"
        context_path = Path(self.directory.name) / "attempt-context.json"
        context = {
            "launch_admitted": True,
            "attempted_cards": [f"{identity(guide)}#IMPL-1"],
            "inputs": {
                "guide": guide,
                "verification": verification,
                "ledger": "ledger.md",
                "supplement": None,
            },
        }
        context_path.write_text(evidence.canonical_json(context))
        with (
            patch.object(evidence, "repair_preflight", return_value=context) as replay,
            patch.object(evidence, "repair_feasibility", return_value=()),
        ):
            result = evidence.repair_dispatch_context(
                self.root, guide, verification, None, ["IMPL-1"], context_path
            )

        self.assertEqual((), result)
        self.assertEqual(
            evidence.attempt_identity.report_identity(
                (identity(guide), identity(verification)),
                None,
                [f"{identity(guide)}#IMPL-1"],
            ),
            replay.call_args.kwargs["pending_attempt"],
        )

    def test_global_gate_resumption_is_a_repair_preflight_option_only(self) -> None:
        commands = (
            [
                "declare",
                "--guide",
                "guide.md",
                "--wave",
                "1",
                "--calls",
                "calls.json",
                "--output",
                "declaration.json",
                "--global-gate-resumption",
                "X",
            ],
            [
                "collect",
                "--root",
                str(self.root),
                "--guide",
                "guide.md",
                "--wave",
                "1",
                "--capture",
                "capture.json",
                "--admitted-head",
                "a" * 40,
                "--global-gate-resumption",
                "X",
            ],
            [
                "plan-admission",
                "--guide",
                "guide.md",
                "--wave",
                "1",
                "--global-gate-resumption",
                "X",
            ],
        )
        for argv in commands:
            with redirect_stderr(io.StringIO()) as err:
                with (
                    self.subTest(command=argv[0]),
                    self.assertRaises(SystemExit) as raised,
                ):
                    evidence.main(argv)
                self.assertEqual(2, raised.exception.code)
                self.assertIn(
                    "unrecognized arguments: --global-gate-resumption X", err.getvalue()
                )

        with (
            redirect_stdout(io.StringIO()) as out,
            self.assertRaises(SystemExit) as raised,
        ):
            evidence.main(["repair-preflight", "--help"])
        self.assertEqual(0, raised.exception.code)
        self.assertIn("--global-gate-resumption", out.getvalue())

    def two_commit_fixture(self) -> tuple[str, list[dict], str, str]:
        workspace = Path(self.directory.name) / "writer"
        self.git("worktree", "add", "--detach", str(workspace), self.base)
        (workspace / "code").mkdir()
        (workspace / "code/a.py").write_text("writer A\n")
        (workspace / "code/b.py").write_text("writer B\n")
        writer = evidence.capture(
            workspace, self.base, agent="Agent 1", runtime="codex", record=self.native()
        )
        evidence.git(workspace, "add", "--", "code")
        evidence.git(workspace, "commit", "-qm", "verbatim writer output")
        produced = evidence.git(workspace, "rev-parse", "HEAD").decode().strip()
        self.git("merge", "--ff-only", produced)
        (self.root / "code/a.py").write_text("integrator repair\n")
        # The round's own record, where the integration boundary admits it: a
        # root-level `report.md` is a path no agent line and no record directory
        # grants, and the collection now refuses it like any other.
        (self.root / "docs/audits").mkdir(parents=True)
        (self.root / "docs/audits/report.md").write_text("delivery evidence\n")
        admitted = self.commit("integration repair and documents")
        integration = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )
        return (
            guide(("Agent 1", "IMPL-1", "code/")),
            [writer, integration],
            produced,
            admitted,
        )

    def test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy(
        self,
    ) -> None:
        # IMPL-5 (…-0421) / OP-05 / F-22. `collect` refused a single-writer round
        # because the producing commit had never been made in the writer's own
        # worktree — and the refusal named the state, not the step, so the
        # orchestrator had to derive the remedy from the contract. It says it now.
        workspace = Path(self.directory.name) / "writer"
        self.git("worktree", "add", "--detach", str(workspace), self.base)
        (workspace / "code").mkdir()
        (workspace / "code/a.py").write_text("writer A\n")
        writer = evidence.capture(
            workspace, self.base, agent="Agent 1", runtime="codex", record=self.native()
        )
        self.assertEqual(writer["workspace_closeout"], "dirty")
        # The orchestrator integrates the returned bytes without the writer ever
        # having made its own producing commit — exactly the round F-22 recorded.
        (self.root / "code").mkdir()
        (self.root / "code/a.py").write_text("writer A\n")
        produced = self.commit("verbatim bytes, committed by the orchestrator")
        (self.root / "report.md").write_text("delivery evidence\n")
        admitted = self.commit("round reports")
        integration = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )
        with self.assertRaises(evidence.RoundEvidenceError) as raised:
            evidence.generate_round(
                self.root,
                guide(("Agent 1", "IMPL-1", "code/")),
                1,
                [writer, integration],
                admitted,
            )
        self.assertEqual(
            str(raised.exception),
            routed(
                "writer 'worker:A' workspace closeout is not clean — make the producing "
                "commit in the writer's workspace from the captured bytes, then re-capture",
                evidence.ROUTE_CAPTURE,
            ),
        )

    def test_declare_records_a_promoted_high_launch_as_it_records_default(
        self,
    ) -> None:
        # IMPL-2 (…-0421) / OP-02. `('high', 'promoted')` refused
        # `DELEGATED_PAIR_UNRESOLVED` while the Codex `high` row named one rung; with
        # the ordered promoted rung in place the declaration records the promoted
        # resolution in exactly the place it records the default one.
        path = Path(self.directory.name) / "guide.md"
        path.write_text(
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream X: fixture** — IMPL-1 — files: `a.py` — "
            "complexity: M — reasoning: high — starting profile: promoted\n"
        )
        catalogue = Path(self.directory.name) / "models.json"
        catalogue.write_text(json.dumps(model_catalogue_fixture()))
        output = Path(self.directory.name) / "tier-resolution.json"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "catalogue": str(catalogue),
                "argv": [
                    "codex",
                    "exec",
                    "--cd",
                    ".",
                    "--model",
                    "gpt-6.3-astra",
                    "-c",
                    "model_reasoning_effort=xhigh",
                    "--sandbox",
                    "workspace-write",
                ],
            }
        ]
        with patch.object(
            evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
        ):
            declared = evidence.declare(path, 1, calls, output)
        agent = declared["agents"][0]
        self.assertEqual(agent["start_profile"], "promoted")
        self.assertEqual(agent["declared_model"], "gpt-6.3-astra")
        self.assertEqual(
            agent["resolution_reason"],
            "resolved: gpt-6.3-astra/xhigh from high/promoted",
        )

    def test_two_commit_round_keeps_verbatim_writer_and_named_amendment(self) -> None:
        plan, snapshots, produced, admitted = self.two_commit_fixture()
        result = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        self.assertEqual(
            [row["final_head"] for row in result["receipts"]], [produced, admitted]
        )
        self.assertEqual(result["manifest"]["workers"][1]["role"], "integration")
        self.assertNotIn("role", result["manifest"]["workers"][0])
        validate_writer_provenance(
            self.root, result["receipts"], admitted_head=admitted
        )
        # The ordinary wave collector consumes the same role marker and retains
        # each producer's own base, even where their exact path sets overlap.
        receipts = collect_receipts(
            result["manifest"],
            self.base,
            "isolated",
            result["terminal_records"],
            ["code/a.py", "code/b.py", "docs/audits/report.md"],
            root=self.root,
        )
        validate_writer_provenance(self.root, receipts, admitted_head=admitted)
        by_owner = {row["owner"]: row for row in result["writers"]}
        for snapshot, receipt in zip(snapshots, result["receipts"], strict=True):
            self.assertEqual(
                by_owner[snapshot["owner"]],
                {
                    "owner": snapshot["owner"],
                    "final_head": receipt["final_head"],
                    "workspace_closeout": "clean",
                    "joined_at": snapshot["captured_at"],
                    "terminal_receipt": receipt,
                },
            )

    def test_omitting_the_integration_capture_refuses_the_admitted_union(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        with self.assertRaisesRegex(
            WorkerReceiptError,
            "admitted tree changed paths differ from terminal writer union",
        ):
            evidence.generate_round(self.root, plan, 1, snapshots[:1], admitted)

    def test_subset_collect_refuses_a_codex_sibling_missing_from_the_declared_capture_set(
        self,
    ) -> None:
        plan = guide(
            ("Agent 1", "IMPL-1", "src/a.py"),
            ("Agent 2", "IMPL-2", "src/b.py"),
        )
        agent_a = Path(self.directory.name) / "codex-agent-a"
        self.git("worktree", "add", "--detach", str(agent_a), self.base)
        (agent_a / "src").mkdir()
        (agent_a / "src/a.py").write_text("agent A\n", encoding="utf-8")
        evidence.git(agent_a, "add", "--", "src/a.py")
        evidence.git(agent_a, "commit", "-qm", "Codex writer A")
        writer_a_head = evidence.git(agent_a, "rev-parse", "HEAD").decode().strip()
        capture_a = evidence.capture(
            agent_a,
            self.base,
            agent="Agent 1",
            runtime="codex",
            record=self.native("worker:A"),
        )
        self.git("merge", "--ff-only", writer_a_head)

        (self.root / "docs/cycle-state").mkdir(parents=True)
        reservation = self.root / "docs/cycle-state/reservation.md"
        reservation.write_text(
            "# Cycle reservation\n\n| Dispatch | Status |\n|---|---|\n| wave-1-agent-2 | reserved |\n",
            encoding="utf-8",
        )
        reservation_head = self.commit("reserve sibling Codex run")
        integration = evidence.capture(
            self.root,
            writer_a_head,
            integration_owner="orchestrator:integration",
        )

        agent_b = Path(self.directory.name) / "codex-agent-b"
        self.git("worktree", "add", "--detach", str(agent_b), reservation_head)
        (agent_b / "src").mkdir(exist_ok=True)
        (agent_b / "src/b.py").write_text("agent B\n", encoding="utf-8")
        evidence.git(agent_b, "add", "--", "src/b.py")
        evidence.git(agent_b, "commit", "-qm", "Codex writer B")
        writer_b_head = evidence.git(agent_b, "rev-parse", "HEAD").decode().strip()
        # The sibling's capture exists, but a collect that did not declare that
        # sibling hands over only Agent 1 and the reservation integration copy.
        evidence.capture(
            agent_b,
            reservation_head,
            agent="Agent 2",
            runtime="codex",
            record=self.native("worker:B"),
        )
        self.git("cherry-pick", writer_b_head)
        admitted = self.git("rev-parse", "HEAD")

        with self.assertRaisesRegex(
            WorkerReceiptError,
            "admitted tree changed paths differ from terminal writer union",
        ):
            evidence.generate_round(
                self.root,
                plan,
                1,
                [capture_a, integration],
                admitted,
                cards=["IMPL-1"],
            )

    def test_an_integration_capture_carrying_an_ungranted_path_refuses_by_name(
        self,
    ) -> None:
        # IMPL-5 (…-0007) / OP-04 / F-67. The ownership check sat inside `if
        # name:`, so the unnamed writer carried any path at all into the admitted
        # diff: identical bytes refused under an agent's name and admitted under
        # `orchestrator:integration`.
        plan, snapshots, produced, _ = self.two_commit_fixture()
        (self.root / "README.md").write_text("integrator prose\n")
        admitted = self.commit("integration writer carries an ungranted path")
        snapshots[1] = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )
        with self.assertRaises(evidence.OwnershipRefusal) as raised:
            evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        self.assertEqual(
            str(raised.exception),
            routed(
                "writer 'orchestrator:integration' changed outside guide ownership:"
                " ['README.md']",
                evidence.ROUTE_COLLECT_INTEGRATION,
            ),
        )
        diagnosis = raised.exception.diagnosis
        self.assertEqual(diagnosis["unadmitted_paths"], ["README.md"])
        self.assertEqual(
            diagnosis["repairs"][0]["minimal_edit"],
            "pass --integration-path README.md and --integration-repair "
            "README.md=<reason> to close or close-round; the guide stays unchanged",
        )

    def test_a_named_agent_keeps_the_guide_edit_diagnosis(self) -> None:
        plan = guide(("Agent 1", "IMPL-1", "code/"))
        diagnosis = evidence.ownership_diagnosis(
            plan, 1, "worker:Agent 1", "Agent 1", ["README.md"]
        )

        self.assertEqual(
            diagnosis["repairs"][0]["minimal_edit"],
            "add `README.md` to Agent 1's files cell in the execution plan and to "
            "the `#### Scope` of the card whose instruction requires it; a committed "
            "guide instead: pass --integration-path README.md and --integration-repair "
            "README.md=<reason> to close or close-round",
        )

    def test_an_integration_repair_requires_and_records_a_nonempty_reason(
        self,
    ) -> None:
        plan, snapshots, produced, _ = self.two_commit_fixture()
        path = "README.md"
        reason = "repair the pin moved by IMPL-11 after its writer returned"
        (self.root / path).write_text("integrator repair\n")
        admitted = self.commit("integration owner repairs an unowned path")
        snapshots[1] = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )
        try:
            evidence.generate_round(
                self.root, plan, 1, snapshots, admitted, declared=[path]
            )
        except evidence.OwnershipRefusal as error:
            refusal = str(error)
        else:
            refusal = None
        collected = evidence.generate_round(
            self.root,
            plan,
            1,
            snapshots,
            admitted,
            declared=[path],
            integration_repairs={path: reason},
        )
        self.assertEqual(
            (
                refusal,
                collected["integration_repair"],
                collected["receipts"][1]["actual_changed_paths"],
            ),
            (
                routed(
                    "writer 'orchestrator:integration' changed outside guide ownership:"
                    " ['README.md']",
                    evidence.ROUTE_COLLECT_INTEGRATION,
                ),
                [{"path": path, "reason": reason}],
                ["README.md", "code/a.py", "docs/audits/report.md"],
            ),
        )

    def test_an_integration_repair_adopts_a_named_writer_s_path_and_names_it(
        self,
    ) -> None:
        # D9-A (16.3.0): a delegated fix stage repaired fixtures in a file no agent
        # owned. A named writer's boundary is never widened, by a declaration or by
        # an owner label; the integration owner adopts only a path it declared with a
        # reason, and the collection names the writer and agent that produced it.
        (self.root / "b.py").write_text("writer output\n")
        head = self.commit("writer changes an unowned path")
        snapshot = self.capture(owner="orchestrator:integration")
        plan = guide(("Agent 1", "IMPL-1", "a.py"))
        with self.assertRaises(evidence.OwnershipRefusal) as raised:
            evidence.generate_round(self.root, plan, 1, [snapshot], head)
        self.assertEqual(
            str(raised.exception),
            routed(
                "writer 'orchestrator:integration' changed outside guide ownership:"
                " ['b.py']",
                evidence.ROUTE_COLLECT_INTEGRATION,
            ),
        )
        reason = "repair after integration"
        collected = evidence.generate_round(
            self.root,
            plan,
            1,
            [snapshot],
            head,
            declared=["b.py"],
            integration_repairs={"b.py": reason},
        )
        self.assertEqual(
            collected["integration_adoption"],
            [
                {
                    "writer": "orchestrator:integration",
                    "agent": "Agent 1",
                    "path": "b.py",
                    "reason": reason,
                }
            ],
        )
        # The label grants no part of the integration owner's own boundary.
        (self.root / "docs/audits").mkdir(parents=True)
        (self.root / "docs/audits" / "relabel.md").write_text("lifecycle\n")
        head = self.commit("writer changes a lifecycle path")
        with self.assertRaises(evidence.OwnershipRefusal) as raised:
            evidence.generate_round(
                self.root,
                plan,
                1,
                [self.capture(owner="orchestrator:integration")],
                head,
                declared=["b.py"],
                integration_repairs={"b.py": reason},
            )
        self.assertEqual(
            str(raised.exception),
            routed(
                "writer 'orchestrator:integration' changed outside guide ownership:"
                " ['docs/audits/relabel.md']",
                evidence.ROUTE_COLLECT_INTEGRATION,
            ),
        )

    def test_a_dirty_card_s_path_outside_its_agent_line_is_adopted_not_scoped(
        self,
    ) -> None:
        # v141 CR-01: a dirty card's remaining change sat in a file its Scope never
        # named and in one a sibling card had moved out of its Scope directory.
        # Plan admission cannot see either; collection refuses both, and its
        # diagnosis names the adoption a committed guide still allows.
        moved, stay = "app/ui/screen.dart", "app/l10n/stay_text.dart"
        (self.root / "app" / "screens").mkdir(parents=True)
        (self.root / "app" / "ui").mkdir()
        (self.root / "app" / "l10n").mkdir()
        (self.root / "app" / "screens" / "screen.dart").write_text("v0\n")
        (self.root / stay).write_text("v0\n")
        self.commit("product")
        self.git("mv", "app/screens/screen.dart", moved)
        base = self.commit("a sibling card moves the screen")
        text = self.carded_guide(("Agent 2", "IMPL-2", "app/screens/", "app/screens/"))
        (self.root / moved).write_text("v1\n")
        (self.root / stay).write_text("v1\n")
        head = self.commit("IMPL-2 repair")
        snapshot = self.capture(agent="Agent 2", owner="worker:B", base=base)

        def collect(declared: Sequence[str]) -> dict[str, Any] | str:
            try:
                return evidence.generate_round(
                    self.root,
                    text,
                    1,
                    [snapshot],
                    head,
                    ["IMPL-2"],
                    declared=declared,
                    integration_repairs=dict.fromkeys(declared, "D-1: IMPL-2 repair"),
                )
            except evidence.OwnershipRefusal as error:
                return " | ".join(
                    [str(error)]
                    + [row["minimal_edit"] for row in error.diagnosis["repairs"]]
                )

        self.assertEqual(
            (
                evidence.plan_admission(text, 1, ["IMPL-2"])["refusals"],
                collect([]),
                collect([stay]),
                collect([moved, stay])["integration_adoption"],  # type: ignore[index]
            ),
            (
                [],
                routed(
                    "writer 'worker:B' changed outside guide ownership:"
                    f" ['{stay}', '{moved}']",
                    evidence.ROUTE_COLLECT_INTEGRATION,
                )
                + " | "
                + " | ".join(
                    f"add `{path}` to Agent 2's files cell in the execution plan and "
                    "to the `#### Scope` of the card whose instruction requires it; a "
                    f"committed guide instead: pass --integration-path {path} and "
                    f"--integration-repair {path}=<reason> to close or close-round"
                    for path in (stay, moved)
                ),
                routed(
                    f"writer 'worker:B' changed outside guide ownership: ['{moved}']",
                    evidence.ROUTE_COLLECT_INTEGRATION,
                )
                + " | "
                f"add `{moved}` to Agent 2's files cell in the execution plan and "
                "to the `#### Scope` of the card whose instruction requires it; a "
                f"committed guide instead: pass --integration-path {moved} and "
                f"--integration-repair {moved}=<reason> to close or close-round",
                [
                    {
                        "writer": "worker:B",
                        "agent": "Agent 2",
                        "path": path,
                        "reason": "D-1: IMPL-2 repair",
                    }
                    for path in (stay, moved)
                ],
            ),
        )

    def test_the_supplement_names_the_route_for_other_missing_paths(self) -> None:
        # v141 CR-01: "the ordinary explicit scope repair" named no route. The
        # sentence must name a flag `collect` parses, and the reference that
        # defines the adoption must exist under the heading it is found by.
        text = (ROOT / "references" / "measurement-corrections.md").read_text(
            encoding="utf-8"
        )
        start = text.index("Other missing product paths need")
        sentence = " ".join(text[start : text.index(";", start)].split())
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit):
            evidence.main(["collect", "--help"])
        named = re.findall(r"`(--[a-z-]+)`", sentence)
        authorship = (
            ROOT / "references" / "implementation-report-authorship.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(
            (
                named,
                [flag for flag in named if flag in out.getvalue().split()],
                [
                    line
                    for line in authorship.splitlines()
                    if line == "### A product path outside the agent line"
                ],
            ),
            (
                ["--integration-repair"],
                ["--integration-repair"],
                ["### A product path outside the agent line"],
            ),
        )

    def test_an_integration_repair_reason_cannot_be_silent(self) -> None:
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError,
            "integration repair for 'README.md' requires a nonempty reason",
        ):
            evidence.parse_integration_repairs(["README.md="])

    def test_an_integration_capture_inside_the_admitted_union_still_passes(
        self,
    ) -> None:
        # The mirror of the refusal above: the boundary is the wave's own plan
        # plus the round's record, so an integrator amendment to a writer's file
        # and the report it commits both stay admitted.
        plan, snapshots, _, admitted = self.two_commit_fixture()
        result = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        self.assertEqual(
            result["receipts"][1]["actual_changed_paths"],
            ["code/a.py", "docs/audits/report.md"],
        )
        self.assertEqual(
            identity("docs/audits/identity.md"),
            finding_guard._canonical_artifact_path("docs/audits/identity.md"),
        )
        # An explicit declaration can widen the wave's plan and lifecycle directories.
        self.assertEqual(
            evidence.integration_boundary(evidence.plan_ownership(plan, 1)),
            sorted(
                {
                    "code/",
                    identity("docs/audits/"),
                    identity("docs/cycle-state/"),
                    identity("docs/impl-guides/"),
                    "docs/plumbrule/audits/",
                    "docs/plumbrule/cycle-state/",
                    "docs/plumbrule/impl-guides/",
                }
            ),
        )
        self.assertLessEqual(
            set(finding_guard.ARTIFACT_ROOTS), set(evidence.INTEGRATION_BOUNDARY)
        )
        self.assertNotIn("docs/plumbrule/", evidence.INTEGRATION_BOUNDARY)
        self.assertEqual(
            evidence.outside_ownership(
                evidence.INTEGRATION_BOUNDARY,
                [
                    "docs/plumbrule/impl-guides/r.md",
                    "docs/plumbrule/audits/d.md",
                    "docs/plumbrule/cycle-state/d.md",
                    "docs/plumbrule/README.md",
                    "docs/plumbrule/specs/s.md",
                    "docs/README.md",
                    "docs/impl-guides/r.md",
                ],
            ),
            [
                "docs/plumbrule/README.md",
                "docs/plumbrule/specs/s.md",
                "docs/README.md",
            ],
        )
        self.assertIn(
            "tests/test_codex_wave.py",
            evidence.integration_boundary(
                evidence.plan_ownership(plan, 1), ["tests/test_codex_wave.py"]
            ),
        )

    def test_plumbrule_lifecycle_outputs_are_admitted_without_declaration(self) -> None:
        plan, snapshots, produced, _ = self.two_commit_fixture()
        paths = (
            "docs/plumbrule/audits/operator-decisions-20261014-1917.md",
            "docs/plumbrule/impl-guides/consumer-impl-report-20261014-1917.md",
        )
        for relative in paths:
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("integration output\n")
        admitted = self.commit("write plumbrule lifecycle outputs")
        snapshots[1] = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )

        result = evidence.generate_round(self.root, plan, 1, snapshots, admitted)

        self.assertEqual(
            result["receipts"][1]["actual_changed_paths"],
            sorted(["code/a.py", "docs/audits/report.md", *paths]),
        )
        self.assertNotIn("integration_declaration", result)

    def test_plumbrule_readme_stays_outside_integration_boundary(self) -> None:
        plan, snapshots, produced, _ = self.two_commit_fixture()
        paths = (
            "docs/plumbrule/audits/operator-decisions-20261014-1917.md",
            "docs/plumbrule/impl-guides/consumer-impl-report-20261014-1917.md",
            "docs/plumbrule/README.md",
        )
        for relative in paths:
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("integration output\n")
        admitted = self.commit("write plumbrule outputs and readme")
        snapshots[1] = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )

        with self.assertRaises(evidence.OwnershipRefusal) as raised:
            evidence.generate_round(self.root, plan, 1, snapshots, admitted)

        self.assertEqual(
            str(raised.exception),
            routed(
                "writer 'orchestrator:integration' changed outside guide ownership: "
                "['docs/plumbrule/README.md']",
                evidence.ROUTE_COLLECT_INTEGRATION,
            ),
        )

    DECLARED_ONLY = "ops/declared-only.txt"

    def test_a_declaration_reaches_the_collection_it_widens(self) -> None:
        # OP-05 (round-17 package): the fourth boundary source came from argv and was
        # written into no artifact, so the same fixture round produced byte-identical
        # canonical JSON with and without a load-bearing declaration. The differential
        # this test runs is the finding's own reading: the two collections must differ,
        # and the declared path must be readable back under `integration_declaration`.
        plan, snapshots, _, admitted = self.two_commit_fixture()
        reason = "repair a path whose pin moved during integration"
        wide = evidence.generate_round(
            self.root,
            plan,
            1,
            snapshots,
            admitted,
            declared=[self.DECLARED_ONLY],
            integration_repairs={self.DECLARED_ONLY: reason},
        )
        plain = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        self.assertNotEqual(
            evidence.canonical_json(wide), evidence.canonical_json(plain)
        )
        self.assertEqual(wide["integration_declaration"], [self.DECLARED_ONLY])
        # The declaration is recorded as passed, whether or not a writer produced it:
        # an unused declaration is the one a reviewer most needs to see.
        self.assertNotIn(
            self.DECLARED_ONLY,
            [path for row in wide["receipts"] for path in row["actual_changed_paths"]],
        )
        self.assertIn(
            self.DECLARED_ONLY,
            evidence.integration_boundary(
                evidence.plan_ownership(plan, 1), [self.DECLARED_ONLY]
            ),
        )

    def test_no_declaration_leaves_the_collection_key_absent(self) -> None:
        # The mirror, and what keeps the four-key `collect` assertion above exact: a
        # round declaring nothing carries no `integration_declaration` at all.
        plan, snapshots, _, admitted = self.two_commit_fixture()
        plain = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        self.assertNotIn("integration_declaration", plain)
        self.assertEqual(
            set(plain), {"manifest", "terminal_records", "receipts", "writers"}
        )

    def test_the_reference_names_every_source_the_boundary_unions(self) -> None:
        # IMPL-5 (…-0007), the repair round. That card's step 3 put the widening
        # in `references/review-lifecycle.md` so it would be reviewable text; the
        # same round's integration correction then added two more sources to
        # `integration_boundary` and left the reference saying there were two —
        # the very defect a named constant exists to prevent, reopened. Every
        # name below is derived from the shipped function and the module's own
        # CLI flags rather than typed here, so a fifth source reddens this test
        # until the reference names that one too.
        reference = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        function = ast.parse(inspect.getsource(evidence.integration_boundary))
        union = next(
            node
            for node in ast.walk(function)
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr)
        )
        operands: list[ast.expr] = []

        def flatten(node: ast.expr) -> None:
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
                flatten(node.left)
                flatten(node.right)
            else:
                operands.append(node)

        flatten(union)
        parameters = {
            argument.arg
            for definition in ast.walk(function)
            if isinstance(definition, ast.FunctionDef)
            for argument in definition.args.args
        }
        # Every operand must name something a reader can look up: a module-level
        # global or one of the function's own parameters. An inline literal
        # source would widen the boundary under no name at all.
        for operand in operands:
            self.assertTrue(
                {node.id for node in ast.walk(operand) if isinstance(node, ast.Name)}
                & (set(vars(evidence)) | parameters),
                f"a widening source at line {operand.lineno} of"
                " `integration_boundary` carries no global or parameter name,"
                " so `references/review-lifecycle.md` cannot name it",
            )
        named = sorted(
            {
                node.id
                for operand in operands
                for node in ast.walk(operand)
                if isinstance(node, ast.Name) and node.id in vars(evidence)
            }
        )
        # A source reaching the function as a parameter has no global to name,
        # so its reviewable identity is the CLI flag that fills it. That flag is
        # followed — never chosen by how a flag happens to be spelled, since
        # `--integration-owner` names the capture's writer and widens nothing:
        # from the `integration_boundary(...)` call inside `generate_round`, to
        # the position that argument holds in `generate_round`'s own signature,
        # to the `args.<dest>` the CLI passes there.
        module = ast.parse(Path(evidence.__file__).read_text(encoding="utf-8"))
        functions = {
            node.name: node
            for node in ast.walk(module)
            if isinstance(node, ast.FunctionDef)
        }
        supplier = functions["generate_round"]
        positions = [argument.arg for argument in supplier.args.args]
        widening = next(
            node
            for node in ast.walk(supplier)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "integration_boundary"
        )
        passed = [
            node.id
            for node in widening.args
            if isinstance(node, ast.Name) and node.id in positions
        ]
        invocation = next(
            node
            for node in ast.walk(module)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "generate_round"
            # The CLI call is the one that fills the signature from `args.<dest>`;
            # `gap_collection` also calls it, with plain local names.
            and any(isinstance(argument, ast.Attribute) for argument in node.args)
        )
        flags = sorted(
            {
                "--" + node.attr.replace("_", "-")
                for name in passed
                for node in [invocation.args[positions.index(name)]]
                if isinstance(node, ast.Attribute)
            }
        )
        declared_flags = {
            argument.value
            for node in ast.walk(module)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "add_argument"
            for argument in node.args
            if isinstance(argument, ast.Constant) and isinstance(argument.value, str)
        }
        self.assertTrue(named)
        self.assertTrue(flags)
        self.assertLessEqual(set(flags), declared_flags)
        for source in named + flags:
            self.assertIn(
                source,
                reference,
                f"`integration_boundary` widens by {source!r} and"
                " `references/review-lifecycle.md` never names it",
            )

    def test_rewriting_the_writer_capture_to_integrator_bytes_is_not_laundered(
        self,
    ) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        snapshots[0]["produced_entries"]["code/a.py"] = evidence.tree(
            self.root, admitted
        )["code/a.py"]
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "has no commit matching its captured output"
        ):
            evidence.generate_round(self.root, plan, 1, snapshots, admitted)

    def test_two_plan_agents_claiming_the_same_output_still_refuse(self) -> None:
        (self.root / "a.py").write_text("output")
        head = self.commit("writer output")
        snapshots = [self.capture(), self.capture("Agent 2", "worker:B")]
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError,
            "ownership overlap: 'a.py' is claimed by more than one worker: worker:A, worker:B",
        ):
            evidence.generate_round(
                self.root,
                guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "a.py")),
                1,
                snapshots,
                head,
            )

    def test_the_resolver_keeps_its_byte_exact_equality(self) -> None:
        self.assertIn(
            "        if changed == entries:\n", Path(evidence.__file__).read_text()
        )

    def test_capture_persists_every_blob_and_records_its_own_instant_and_closeout(
        self,
    ) -> None:
        (self.root / "a.py").write_bytes(b"new output\x00")
        (self.root / "link").symlink_to("a.py")
        before = datetime.now(UTC)
        snapshot = self.capture()
        after = datetime.now(UTC)
        for entry in snapshot["produced_entries"].values():
            self.assertEqual(self.git("cat-file", "-t", entry.split()[-1]), "blob")
        self.assertLessEqual(before, datetime.fromisoformat(snapshot["captured_at"]))
        self.assertLessEqual(datetime.fromisoformat(snapshot["captured_at"]), after)
        self.assertEqual(snapshot["workspace_closeout"], "dirty")
        self.assertEqual(
            snapshot["worktree_list"],
            evidence.git(self.root, "worktree", "list", "--porcelain").decode(),
        )
        self.commit("writer")
        self.assertEqual(self.capture()["workspace_closeout"], "retained-clean")

    def test_removed_workspace_needs_a_recorded_clean_capture(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        workspace = Path(snapshots[0]["workspace"])
        clean = evidence.capture(
            workspace, self.base, agent="Agent 1", runtime="codex", record=self.native()
        )
        self.git("worktree", "remove", str(workspace))
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "workspace closeout is not clean"
        ):
            evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        snapshots[0] = clean
        evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        for field in ("workspace_closeout", "worktree_list", "captured_at"):
            with self.subTest(field=field):
                altered = {key: value for key, value in clean.items() if key != field}
                with self.assertRaises(evidence.RoundEvidenceError):
                    evidence.generate_round(
                        self.root, plan, 1, [altered, snapshots[1]], admitted
                    )

    def test_integration_native_record_supplies_identity_and_terminal_state(
        self,
    ) -> None:
        native = Path(self.directory.name) / "integration.jsonl"
        native.write_text(
            json.dumps(
                {
                    "owner": "integrator",
                    "terminal_state": "blocked",
                    "timestamp": "2026-09-05T10:00:00Z",
                }
            )
        )
        snapshot = evidence.capture(
            self.root,
            self.base,
            integration_owner="integrator",
            runtime="claude",
            record=native,
        )
        self.assertEqual(
            (snapshot["owner"], snapshot["terminal_state"]), ("integrator", "blocked")
        )
        for options in (
            {"runtime": "claude"},
            {"record": native},
            {"runtime": "codex", "record": self.native()},
        ):
            with (
                self.subTest(options=options),
                self.assertRaises(evidence.RoundEvidenceError),
            ):
                evidence.capture(
                    self.root, self.base, integration_owner="integrator", **options
                )
        (self.root / "dirty").write_text("dirty")
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "clean committed"):
            evidence.capture(
                self.root,
                self.base,
                integration_owner="integrator",
                runtime="claude",
                record=native,
            )

    def test_claude_code_capture_reads_final_reply_before_prompt_snapshot(self) -> None:
        owner = {"agentId": "a1", "sessionId": "s1"}
        user = {
            **owner,
            "type": "user",
            "timestamp": "2026-10-14T10:00:00.000Z",
            "message": {"content": "task"},
        }
        reply = {
            **owner,
            "type": "assistant",
            "timestamp": "2026-10-14T10:00:05.000Z",
            "message": {
                "stop_reason": "end_turn",
                "content": [{"type": "text", "text": "done"}],
            },
        }
        snapshot_row = {
            **owner,
            "type": "attachment",
            "timestamp": "2026-10-14T10:00:05.024Z",
            "attachment": {"type": "prompt_snapshot"},
        }
        native = Path(self.directory.name) / "claude-writer.jsonl"
        native.write_text(
            "".join(json.dumps(row) + "\n" for row in (user, reply, snapshot_row))
        )

        snapshot = evidence.capture(
            self.root,
            self.base,
            agent="Agent 1",
            runtime="claude-code",
            record=native,
        )

        self.assertEqual(
            (snapshot["owner"], snapshot["terminal_state"]), ("a1", "complete")
        )

    def test_ancestry_refusal_names_both_commits(self) -> None:
        (self.root / "a.py").write_text("output")
        head = self.commit("later")
        with self.assertRaises(evidence.RoundEvidenceError) as raised:
            evidence.git(self.root, "merge-base", "--is-ancestor", head, self.base)
        self.assertIn(head, str(raised.exception))
        self.assertIn(self.base, str(raised.exception))

    def test_two_writers_and_their_integrator_amendments_keep_all_receipts(
        self,
    ) -> None:
        (self.root / "a.py").write_text("A")
        first_head = self.commit("A")
        first = self.capture()
        (self.root / "b.py").write_text("B")
        second_head = self.commit("B")
        second = self.capture("Agent 2", "worker:B", first_head)
        noop = self.capture("Agent 3", "worker:C", second_head)
        for path in ("a.py", "b.py"):
            (self.root / path).write_text("repair")
        head = self.commit("integrator repairs")
        integration = evidence.capture(
            self.root, second_head, integration_owner="integration"
        )
        result = evidence.generate_round(
            self.root,
            guide(
                ("Agent 1", "IMPL-1", "a.py"),
                ("Agent 2", "IMPL-2", "b.py"),
                ("Agent 3", "IMPL-3", "unused"),
            ),
            1,
            [first, second, noop, integration],
            head,
        )
        self.assertEqual(
            [row["final_head"] for row in result["receipts"]],
            [first_head, second_head, second_head, head],
        )
        self.assertEqual(result["receipts"][2]["collector_status"], "no-op")

    def test_admitted_state_cli_projects_both_files_without_hand_edited_fields(
        self,
    ) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        directory = Path(self.directory.name)
        guide_path = directory / "guide.md"
        guide_path.write_text(plan)
        collection = directory / "collected.json"
        collection.write_text(json.dumps(collected))
        verifier = directory / "verifier.jsonl"
        started = datetime.now(UTC).isoformat()
        verifier.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "agentId": "verifier",
                    "timestamp": started,
                    "effort": "high",
                    "message": {"model": "verifier-model"},
                }
            )
        )
        output = directory / "state.json"
        with redirect_stdout(io.StringIO()):
            status = evidence.main(
                [
                    "admitted-state",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(guide_path),
                    "--collected",
                    str(collection),
                    "--runtime",
                    "claude",
                    "--orchestrator-runtime",
                    "claude-code",
                    "--native",
                    str(verifier),
                    "--execution-owner",
                    "verifier-exec",
                    "--verdict-owner",
                    "verifier-verdict",
                    "--output",
                    str(output),
                ]
            )
        self.assertEqual(status, 0)
        state = json.loads(output.read_text())
        self.assertEqual(state["writers"], collected["writers"])
        self.assertEqual(state["admission_started_at"], started)
        self.assertEqual(state["execution_runtime"], "claude")
        self.assertEqual(state["orchestrator_runtime"], "claude-code")
        result = json.loads(produce_record("claude", verifier, state))
        self.assertEqual(
            [row["owner"] for row in result["admitted_writer_rows"]],
            ["orchestrator:integration", "worker:A"],
        )
        stdout = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
            self.assertEqual(
                protected_cli(
                    [
                        "--runtime",
                        "claude",
                        "--native",
                        str(verifier),
                        "--state",
                        str(output),
                    ]
                ),
                0,
            )
        self.assertEqual(json.loads(stdout.getvalue()), result)

    def test_codex_host_admits_its_own_fresh_codex_verifier(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        directory = Path(self.directory.name)
        guide_path = directory / "guide.md"
        guide_path.write_text(plan)
        collection = directory / "codex-collected.json"
        collection.write_text(json.dumps(collected))
        verifier = directory / "codex-verifier.jsonl"
        started = datetime.now(UTC).isoformat()
        verifier.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": started,
                        "payload": {"id": "codex-verifier"},
                    },
                    {
                        "type": "turn_context",
                        "timestamp": started,
                        "payload": {"model": "gpt-6.1-sol", "effort": "ultra"},
                    },
                    {"type": "event_msg", "payload": {"type": "task_complete"}},
                )
            )
            + "\n"
        )
        output = directory / "codex-state.json"
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            status = evidence.main(
                [
                    "admitted-state",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(guide_path),
                    "--collected",
                    str(collection),
                    "--runtime",
                    "codex",
                    "--orchestrator-runtime",
                    "codex",
                    "--native",
                    str(verifier),
                    "--execution-owner",
                    "verifier-exec",
                    "--verdict-owner",
                    "verifier-verdict",
                    "--output",
                    str(output),
                ]
            )
        self.assertEqual(status, 0)
        state = json.loads(output.read_text())
        self.assertEqual(state["execution_runtime"], "codex")
        self.assertEqual(state["orchestrator_runtime"], "codex")
        self.assertEqual(state["no_history_run_id"], "codex-verifier")
        self.assertEqual(state["writers"], collected["writers"])
        self.assertEqual(
            json.loads(produce_record("codex", verifier, state))[
                "verifier_resolved_model"
            ],
            "gpt-6.1-sol",
        )

    def test_admitted_state_refuses_a_changed_receipt_projection(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        collected["writers"] = []
        verifier = Path(self.directory.name) / "verifier.jsonl"
        verifier.write_text(
            json.dumps(
                {
                    "model": "model",
                    "effort": "high",
                    "runId": "verifier",
                    "timestamp": datetime.now(UTC).isoformat(),
                }
            )
        )
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "projection differs"):
            evidence.admitted_state(
                self.root, collected, "claude", verifier, "exec", "verdict"
            )

    def test_round12_collection_cannot_cover_six_cards_with_one_card_writer(
        self,
    ) -> None:
        # Reduced from asystent-2 round-12/readiness3.json and verifier 0506:
        # a valid late-wave writer union starts after the five missing workers.
        # Integration receipts reach HEAD but do not establish their card work.
        plan, snapshots, _, head = self.two_commit_fixture()
        plan = plan.replace("IMPL-1", "IMPL-113")
        collected = evidence.generate_round(self.root, plan, 1, snapshots, head)
        self.assertEqual(
            len(evidence.collection_reaches(self.root, collected, head)), 2
        )
        cards = [
            f"docs/impl-guides/recovery.md#IMPL-{number}" for number in range(108, 114)
        ]
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError,
            r"missing card receipts: IMPL-108, IMPL-109, IMPL-110, IMPL-111, IMPL-112",
        ):
            evidence.collection_reaches(
                self.root, collected, head, required_cards=cards
            )

    def test_integrator_cannot_impersonate_a_missing_card_writer(self) -> None:
        plan, snapshots, _, head = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, head)
        integration = next(row for row in collected["receipts"] if not row["cards"])
        integration["cards"] = ["IMPL-2"]
        for entry in collected["manifest"]["workers"]:
            if entry.get("role") == "integration":
                entry["cards"] = ["IMPL-2"]
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError,
            "integration writer .* cannot supply card receipts",
        ):
            evidence.collection_reaches(
                self.root, collected, head, required_cards=["IMPL-1", "IMPL-2"]
            )

    def test_receipt_cannot_reassign_its_cards_or_paths_from_the_manifest(self) -> None:
        plan, snapshots, _, head = self.two_commit_fixture()
        original = evidence.generate_round(self.root, plan, 1, snapshots, head)
        for field, value in (("cards", ["IMPL-2"]), ("owned_paths", [])):
            with self.subTest(field=field):
                collected = copy.deepcopy(original)
                collected["manifest"]["workers"][0][field] = value
                with self.assertRaisesRegex(
                    evidence.RoundEvidenceError, "attribution differs"
                ):
                    evidence.collection_reaches(
                        self.root, collected, head, required_cards=["IMPL-1"]
                    )

    def test_cross_wave_admission_keeps_reused_and_noop_card_receipts(self) -> None:
        first_plan = guide(("Agent 1", "IMPL-1", "a.py"))
        (self.root / "a.py").write_text("first wave\n")
        first_head = self.commit("first wave")
        first = evidence.generate_round(
            self.root, first_plan, 1, [self.capture()], first_head
        )
        noop = self.capture("Agent 2", "worker:B", first_head)
        (self.root / "docs/audits").mkdir(parents=True)
        (self.root / "docs/audits/report.md").write_text("round evidence\n")
        head = self.commit("report")
        integration = evidence.capture(
            self.root, first_head, integration_owner="orchestrator:report"
        )
        second_plan = guide(("Agent 2", "IMPL-2", "b.py")).replace("wave 1", "wave 2")
        second = evidence.generate_round(
            self.root, second_plan, 2, [noop, integration], head
        )
        merged = evidence.merge_collections([first, second])
        self.assertEqual(len(merged["manifest"]["workers"]), 3)
        evidence.admitted_probe(
            self.root, [first, second], head, required_cards=["IMPL-1", "IMPL-2"]
        )
        self.assertEqual(first["receipts"][0]["final_head"], first_head)
        self.assertEqual(second["receipts"][0]["collector_status"], "no-op")

    def same_card_repair(self, delivery: str) -> tuple[list[dict], str]:
        plan = guide(("Agent 1", "IMPL-1", "a.py"))
        (self.root / "a.py").write_text("original writer output\n")
        first_head = self.commit("first writer")
        first_capture = self.capture()
        first = evidence.generate_round(self.root, plan, 1, [first_capture], first_head)
        if delivery != "ancestor":
            self.git("reset", "--hard", self.base)
            if delivery == "cherry-pick":
                self.git("cherry-pick", first_head)
                self.git("commit", "--amend", "-qm", "verbatim landing")
            else:
                (self.root / "a.py").write_text("different producer's bytes\n")
                self.commit("unattributed starting bytes")
        repair_base = self.git("rev-parse", "HEAD")
        (self.root / "a.py").write_text("repaired output\n")
        final = self.commit("repair writer")
        second_capture = self.capture(owner="worker:repair", base=repair_base)
        second = evidence.generate_round(
            self.root,
            plan,
            1,
            [second_capture],
            final,
        )
        self.repair_snapshots = [first_capture, second_capture]
        return [first, second], final

    def test_public_collect_composes_sequential_same_agent_and_integration_captures(
        self,
    ) -> None:
        _, repair = self.same_card_repair("cherry-pick")
        (self.root / "a.py").write_text("integration correction\n")
        final = self.commit("integration correction")
        integration = evidence.capture(
            self.root, repair, integration_owner="orchestrator:integration"
        )
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        argv = [
            "collect",
            "--root",
            str(self.root),
            "--guide",
            str(plan),
            "--wave",
            "1",
            "--admitted-head",
            final,
        ]
        for index, snapshot in enumerate([*self.repair_snapshots, integration]):
            capture = Path(self.directory.name) / f"capture-{index}.json"
            capture.write_text(json.dumps(snapshot))
            argv += ["--capture", str(capture)]
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = evidence.main(argv)
        self.assertEqual((status, stderr.getvalue()), (0, ""))
        collected = json.loads(stdout.getvalue())
        self.assertEqual(len(collected["receipts"]), 3)
        self.assertEqual(
            [row["cards"] for row in collected["receipts"]],
            [["IMPL-1"], ["IMPL-1"], []],
        )
        evidence.admitted_probe(self.root, collected, final, required_cards=["IMPL-1"])

    def test_same_card_repair_keeps_both_writers_after_verbatim_delivery(self) -> None:
        collections, final = self.same_card_repair("cherry-pick")
        original = copy.deepcopy(collections)
        state = evidence.admitted_probe(
            self.root, collections, final, required_cards=["IMPL-1"]
        )
        self.assertEqual(
            {row["owner"] for row in state["writers"]}, {"worker:A", "worker:repair"}
        )
        self.assertEqual(collections, original)

    def test_same_card_repair_accepts_an_ancestor_writer_head(self) -> None:
        collections, final = self.same_card_repair("ancestor")
        state = evidence.admitted_probe(
            self.root, collections, final, required_cards=["IMPL-1"]
        )
        self.assertEqual(len(state["writers"]), 2)

    def test_predecessor_and_failed_card_subset_retry_keep_all_card_delivery(
        self,
    ) -> None:
        cards = ["IMPL-56", "IMPL-57", "IMPL-58"]
        plan = guide(("Agent 1", ", ".join(cards), "src/"))
        (self.root / "guide.md").write_text(plan, encoding="utf-8")
        (self.root / "src").mkdir()
        for card in cards:
            (self.root / "src" / f"{card}.py").write_text(
                f"# {card}\n", encoding="utf-8"
            )
        base = self.commit("guide and card sources")

        (self.root / "src" / "IMPL-56.py").write_text("IMPL-56 = 1\n")
        (self.root / "src" / "IMPL-57.py").write_text("IMPL-57 = 1\n")
        (self.root / "src" / "IMPL-58.py").write_text("IMPL-58 = 0\n")
        predecessor_head = self.commit("predecessor delivers three cards")
        predecessor_capture = self.capture(owner="worker:predecessor", base=base)
        predecessor = evidence.generate_round(
            self.root, plan, 1, [predecessor_capture], predecessor_head
        )

        retry_base = predecessor_head
        (self.root / "src" / "IMPL-58.py").write_text("IMPL-58 = 1\n")
        retry_head = self.commit("retry only failed card")
        retry_capture = self.capture(owner="worker:retry", base=retry_base)
        retry = evidence.generate_round(
            self.root, plan, 1, [retry_capture], retry_head, cards=["IMPL-58"]
        )

        writers = evidence.collection_reaches(
            self.root,
            evidence.merge_collections([predecessor, retry]),
            retry_head,
            required_cards=cards,
        )
        self.assertEqual(
            [(row["owner"], row["terminal_receipt"]["cards"]) for row in writers],
            [
                ("worker:predecessor", cards),
                ("worker:retry", ["IMPL-58"]),
            ],
        )

    def test_collection_card_coverage_accepts_commit_by_commit_delivery(self) -> None:
        plan = guide(("Agent 1", "IMPL-1", "src/"))
        self.git("checkout", "-b", "writer-history", self.base)
        (self.root / "src").mkdir()
        (self.root / "src/first.py").write_text("first = 1\n", encoding="utf-8")
        first = self.commit("writer first commit")
        (self.root / "src/second.py").write_text("second = 1\n", encoding="utf-8")
        writer_head = self.commit("writer second commit")
        first_capture = evidence.capture(
            self.root,
            self.base,
            agent="Agent 1",
            runtime="codex",
            record=self.native("worker:A"),
        )
        first_collection = evidence.generate_round(
            self.root, plan, 1, [first_capture], writer_head
        )

        self.git("checkout", "-b", "landing-history", self.base)
        (self.root / "other.py").write_text("other = 1\n", encoding="utf-8")
        self.commit("another writer between picks")
        self.git("cherry-pick", first)
        self.git("cherry-pick", writer_head)
        later_base = self.git("rev-parse", "HEAD")
        (self.root / "src/repair.py").write_text("repair = 1\n", encoding="utf-8")
        final = self.commit("later same-card writer")
        repair_capture = evidence.capture(
            self.root,
            later_base,
            agent="Agent 1",
            runtime="codex",
            record=self.native("worker:repair"),
        )
        repair_collection = evidence.generate_round(
            self.root, plan, 1, [repair_capture], final
        )

        evidence.collection_card_coverage(
            evidence.merge_collections([first_collection, repair_collection]),
            ["IMPL-1"],
            root=self.root,
        )

    def test_integration_only_collection_and_inter_wave_union_need_every_collection(
        self,
    ) -> None:
        guide_text = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1\n"
            "- **Agent 1 — Workstream A: first** — IMPL-1 — files: `src/a.py` — "
            "complexity: M — reasoning: standard\n\n"
            "### Guide execution wave 2\n"
            "- **Agent 2 — Workstream B: second** — IMPL-2 — files: `src/b.py` — "
            "complexity: M — reasoning: standard\n"
        )
        (self.root / "src").mkdir()
        (self.root / "src/a.py").write_text("a = 0\n", encoding="utf-8")
        (self.root / "src/b.py").write_text("b = 0\n", encoding="utf-8")
        (self.root / "guide.md").write_text(guide_text, encoding="utf-8")
        base = self.commit("guide and card files")

        (self.root / "src/a.py").write_text("a = 1\n", encoding="utf-8")
        first_head = self.commit("wave one writer")
        first_writer = evidence.capture(
            self.root,
            base,
            agent="Agent 1",
            runtime="codex",
            record=self.native("worker:A"),
        )
        first_integration = evidence.capture(
            self.root,
            first_head,
            integration_owner="orchestrator:integration-w1",
        )
        first_collection = evidence.generate_round(
            self.root,
            guide_text,
            1,
            [first_writer, first_integration],
            first_head,
            cards=["IMPL-1"],
        )

        act_captures = []
        act_paths = []
        previous = first_head
        for number in (1, 2):
            path = f"docs/cycle-state/operator-act-{number}.md"
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"act {number}\n", encoding="utf-8")
            act_head = self.commit(f"operator act {number}")
            act_captures.append(
                evidence.capture(
                    self.root,
                    previous,
                    integration_owner=f"orchestrator:operator-act-{act_head}",
                )
            )
            act_paths.append(path)
            previous = act_head
        act_collection = evidence.generate_round(
            self.root,
            guide_text,
            1,
            act_captures,
            previous,
            declared=act_paths,
            integration_repairs=dict.fromkeys(
                act_paths, "Captured from an operator commit between admitted waves."
            ),
            integration_only=True,
        )

        (self.root / "src/b.py").write_text("b = 1\n", encoding="utf-8")
        second_head = self.commit("wave two writer")
        second_writer = evidence.capture(
            self.root,
            previous,
            agent="Agent 2",
            runtime="codex",
            record=self.native("worker:B"),
        )
        second_integration = evidence.capture(
            self.root,
            second_head,
            integration_owner="orchestrator:integration-w2",
        )
        second_collection = evidence.generate_round(
            self.root,
            guide_text,
            2,
            [second_writer, second_integration],
            second_head,
            cards=["IMPL-2"],
        )

        collections = [first_collection, act_collection, second_collection]
        merged = evidence.merge_collections(collections)
        writers = evidence.collection_reaches(
            self.root,
            merged,
            second_head,
            required_cards=["IMPL-1", "IMPL-2"],
        )
        self.assertEqual(6, len(writers))
        self.assertEqual(
            {
                f"orchestrator:operator-act-{row['final_head']}"
                for row in act_collection["receipts"]
            },
            {row["owner"] for row in act_collection["receipts"]},
        )
        with self.assertRaisesRegex(
            evidence.WorkerReceiptError, "admitted tree changed paths differ"
        ):
            evidence.collection_reaches(
                self.root,
                evidence.merge_collections([first_collection, second_collection]),
                second_head,
                required_cards=["IMPL-1", "IMPL-2"],
            )

    def test_native_declaration_rederives_the_retry_pair(self) -> None:
        from tests.test_codex_native_flow import NativeFlowTests

        fixture = NativeFlowTests(
            "test_native_retry_prepares_declares_and_binds_the_calibrated_pair"
        )
        try:
            fixture.setUp()
            fixture.setup_guide(["standard", "standard"], grouped=True)
            fixture.prepare()
            predecessor = fixture.calls[0]
            failed_child = fixture.fake_spawn(
                predecessor,
                final_message=(
                    "CODEX-FINAL-BEGIN\nIMPL-1: FAILED\nIMPL-2: OK\n"
                    "Terminal state: complete\nCODEX-FINAL-END\n"
                ),
            )
            fixture.bind(predecessor, failed_child)
            retry = {
                "record": predecessor["record"],
                "reason": "targeted native failure",
            }
            retries = fixture.directory / "retry.json"
            retries.write_text(json.dumps({"Agent 1": retry}), encoding="utf-8")
            fixture.prepare(
                run="retry",
                extra=(
                    "--cards",
                    "IMPL-1",
                    "--verification",
                    "feedback.md",
                    "--routing-retries",
                    str(retries),
                ),
            )

            declared = json.loads(fixture.declaration.read_text(encoding="utf-8"))
            entry = declared["agents"][0]
            self.assertEqual(
                ("gpt-6.2-sol", "medium", retry),
                (
                    entry["declared_model"],
                    entry["declared_effort"],
                    entry["routing_retry"],
                ),
            )
        finally:
            fixture.doCleanups()

    def test_later_repair_cannot_hide_an_original_writer_that_never_landed(
        self,
    ) -> None:
        collections, final = self.same_card_repair("missing")
        # The old Git union alone passes: the final blob belongs to the repair.
        merged = evidence.merge_collections(collections)
        self.assertEqual(len(evidence.collection_reaches(self.root, merged, final)), 2)
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "sequential delivery.*unproven"
        ):
            evidence.admitted_probe(
                self.root, collections, final, required_cards=["IMPL-1"]
            )

    def test_coverage_refuses_missing_manifest_and_duplicate_card_attribution(
        self,
    ) -> None:
        plan, snapshots, _, head = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, head)
        without_manifest = {
            key: value for key, value in collected.items() if key != "manifest"
        }
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "ownership manifest"):
            evidence.collection_reaches(
                self.root, without_manifest, head, required_cards=["IMPL-1"]
            )
        duplicate = copy.deepcopy(collected["receipts"][0])
        duplicate["owner"] = "other:writer"
        collected["receipts"].append(duplicate)
        collected["manifest"]["workers"].append(
            {
                "owner": duplicate["owner"],
                "cards": duplicate["cards"],
                "owned_paths": duplicate["actual_changed_paths"],
            }
        )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "attributed to more than one writer"
        ):
            evidence.collection_card_coverage(collected, ["IMPL-1"])
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "sequential delivery.*unproven"
        ):
            evidence.collection_card_coverage(collected, ["IMPL-1"], root=self.root)

    def test_admission_scope_comes_from_guide_or_exact_selective_repair(self) -> None:
        plan = guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py"))
        self.assertEqual(evidence.admission_cards(plan), ["IMPL-1", "IMPL-2"])
        self.assertEqual(evidence.admission_cards(plan, ["IMPL-2"]), ["IMPL-2"])
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "outside the guide plan: IMPL-3"
        ):
            evidence.admission_cards(plan, ["IMPL-3"])
        for cards in ([], ["OP-1"], [None]):
            with (
                self.subTest(cards=cards),
                self.assertRaises(evidence.RoundEvidenceError),
            ):
                evidence.required_card_ids(cards)
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "different guide identities"
        ):
            evidence.required_card_ids(["first.md#IMPL-1", "foreign.md#IMPL-1"])

    # IMPL-6 (…-0421) / OP-06 / E-11. The rule both skills publish says admission
    # must pass before a verifier is launched, but the full form reads that
    # verifier's own native record — which does not exist yet. The one round that
    # obeyed the rule borrowed round 4's transcript and read `writer joins at or
    # after admission start` off the borrowed coordinates. The probe form asks the
    # collection half alone and needs no runtime, no native record and no owners.
    def probe_cli(self, *arguments: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        guide_path = Path(self.directory.name) / "probe-guide.md"
        guide_path.write_text(guide(("Agent 1", "IMPL-1", "code/")))
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = evidence.main(
                ["admitted-state", "--probe", "--guide", str(guide_path), *arguments]
            )
        return status, stdout.getvalue(), stderr.getvalue()

    def test_probe_admits_the_collection_without_any_verifier_record(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        collection = Path(self.directory.name) / "collected.json"
        collection.write_text(json.dumps(collected))
        output = Path(self.directory.name) / "probe-state.json"
        status, stdout, _ = self.probe_cli(
            "--root",
            str(self.root),
            "--collected",
            str(collection),
            "--head",
            admitted,
            "--output",
            str(output),
        )
        self.assertEqual(status, 0)
        state = json.loads(stdout)
        self.assertEqual(state, json.loads(output.read_text()))
        self.assertEqual(state["admission_kind"], "probe")
        self.assertEqual(state["execution_owner"], "probe")
        self.assertEqual(state["verdict_owner"], "probe")
        self.assertEqual(state["expected_base"], admitted)
        self.assertEqual(state["writers"], collected["writers"])
        # No verifier coordinate is recorded, because none was read.
        self.assertEqual(
            [
                key
                for key in (
                    "admission_started_at",
                    "no_history_run_id",
                    "verifier_resolved_model",
                    "verifier_resolved_effort",
                )
                if key in state
            ],
            [],
        )

    def test_a_probe_state_can_never_stand_in_for_a_verifiers_admission(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        state = evidence.admitted_probe(self.root, collected, admitted)
        verifier = Path(self.directory.name) / "verifier.jsonl"
        verifier.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "agentId": "verifier",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "effort": "high",
                    "message": {"model": "verifier-model"},
                }
            )
        )
        with self.assertRaisesRegex(
            ProtectedAdmissionError, "missing admission_started_at"
        ):
            produce_record("claude", verifier, state)

    def test_a_stale_collection_or_a_head_that_is_not_the_checkouts_refuses(
        self,
    ) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        collection = Path(self.directory.name) / "collected.json"
        collection.write_text(json.dumps(collected))
        # The collection is now stale: HEAD carries a path no admitted writer produced.
        (self.root / "later.md").write_text("work after the collection\n")
        moved = self.commit("a commit the collection never saw")
        status, _, stderr = self.probe_cli(
            "--root", str(self.root), "--collected", str(collection), "--head", moved
        )
        self.assertEqual(status, 1)
        self.assertIn(
            "admitted tree changed paths differ from terminal writer union", stderr
        )
        # And the other direction: the stale head the collection *does* reach is
        # refused, so a probe cannot be made to pass by naming yesterday's commit.
        status, _, stderr = self.probe_cli(
            "--root", str(self.root), "--collected", str(collection), "--head", admitted
        )
        self.assertEqual(status, 1)
        self.assertIn(f"admitted head {admitted} is not the checkout's HEAD", stderr)

    def carded_guide(self, *cards: tuple[str, str, str, str]) -> str:
        """A guide carrying both halves an admission reads: agent lines and cards.

        Each entry is `(agent, card, owned path, the card's own `#### Scope`
        path)`. The two are separate on purpose: the whole defect this repair is
        about is a card whose instruction requires a path its agent line does not
        admit.
        """
        plan = guide(*[(agent, card, owned) for agent, card, owned, _ in cards])
        bodies = "".join(
            f"\n\n### {card}: fixture card\n\n#### Scope\n"
            f"- Files: `{scope}`\n- New files: none\n- Dependencies: none\n"
            for _, card, _, scope in cards
        )
        return plan + bodies

    def ownership_refusal(self) -> evidence.OwnershipRefusal:
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = self.capture()
        text = self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py"))
        with self.assertRaises(evidence.OwnershipRefusal) as raised:
            evidence.generate_round(self.root, text, 1, [snapshot], head)
        return raised.exception

    def failure_register(self) -> Path:
        register = Path(self.directory.name) / "run-failures-20260907-1712.md"
        register.write_text(
            "# Failure register — fixture\n\n"
            "| # | Guard | Property it was meant to hold | "
            "The reading that showed it silent | Observed against |\n"
            "|---|---|---|---|---|\n"
            "| F-01 | an earlier guard | an earlier property | an earlier reading | "
            "an earlier commit |\n"
        )
        return register

    def test_an_ownership_refusal_carries_the_repair_that_would_admit_the_bytes(
        self,
    ) -> None:
        # OP-02 (round 15): the refusal was a one-line symptom that arrived after
        # the guide was immutable and named no route onward. It still refuses; what
        # it now carries is the writer, the unadmitted paths, the cards whose own
        # instructions name them, and the one edit that would admit them.
        error = self.ownership_refusal()
        self.assertIn("outside guide ownership", str(error))
        diagnosis = error.diagnosis
        self.assertEqual(diagnosis["schema"], "collect-ownership-diagnosis-v1")
        self.assertEqual(diagnosis["writer"], "worker:A")
        self.assertEqual(diagnosis["agent"], "Agent 1")
        self.assertEqual(diagnosis["unadmitted_paths"], ["b.py"])
        self.assertEqual(
            diagnosis["repairs"],
            [
                {
                    "path": "b.py",
                    "cards_naming_it": ["IMPL-1"],
                    "minimal_edit": (
                        "add `b.py` to Agent 1's files cell in the execution plan "
                        "and to IMPL-1's `#### Scope`; a committed guide instead: "
                        "pass --integration-path b.py and --integration-repair "
                        "b.py=<reason> to close or close-round"
                    ),
                }
            ],
        )

    def test_a_path_no_card_names_still_gets_an_edit_naming_the_agent_line(
        self,
    ) -> None:
        # The writer produced a path neither the agent line nor any of its cards
        # names. The repair is still exactly locatable — the agent line — and the
        # `#### Scope` half names the obligation rather than inventing a card.
        (self.root / "c.py").write_text("C")
        head = self.commit("C")
        snapshot = self.capture()
        text = self.carded_guide(("Agent 1", "IMPL-1", "a.py", "a.py"))
        with self.assertRaises(evidence.OwnershipRefusal) as raised:
            evidence.generate_round(self.root, text, 1, [snapshot], head)
        repair = raised.exception.diagnosis["repairs"][0]
        self.assertEqual(repair["cards_naming_it"], [])
        self.assertEqual(
            repair["minimal_edit"],
            "add `c.py` to Agent 1's files cell in the execution plan and to "
            "the `#### Scope` of the card whose instruction requires it; a committed "
            "guide instead: pass --integration-path c.py and --integration-repair "
            "c.py=<reason> to close or close-round",
        )

    def test_diagnose_emits_the_record_and_never_admits_the_refused_bytes(
        self,
    ) -> None:
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = Path(self.directory.name) / "capture.json"
        snapshot.write_text(json.dumps(self.capture()))
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        command = [
            "collect",
            "--root",
            str(self.root),
            "--guide",
            str(plan),
            "--wave",
            "1",
            "--capture",
            str(snapshot),
            "--admitted-head",
            head,
        ]
        for diagnose in (False, True):
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                status = evidence.main(command + (["--diagnose"] if diagnose else []))
            with self.subTest(diagnose=diagnose):
                # The refusal is identical either way: diagnosing is not admitting.
                self.assertEqual(status, 1)
                self.assertIn("outside guide ownership", err.getvalue())
                if not diagnose:
                    self.assertEqual(out.getvalue(), "")
                    continue
                emitted = json.loads(out.getvalue())
                self.assertEqual(emitted["unadmitted_paths"], ["b.py"])
                self.assertIn("minimal_edit", emitted["repairs"][0])

    def test_the_guide_time_dry_run_refuses_the_guide_before_a_writer_exists(
        self,
    ) -> None:
        # (b): the cause is knowable while the guide is still editable. The dry run
        # reads the plan alone — no captures, no writers, no repository at all.
        refused = evidence.plan_admission(
            self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")), 1
        )
        self.assertEqual(refused["schema"], "guide-plan-admission-v1")
        self.assertEqual(refused["agents"], ["Agent 1"])
        self.assertEqual(len(refused["refusals"]), 1)
        self.assertEqual(refused["refusals"][0]["writer"], None)
        self.assertEqual(refused["refusals"][0]["unadmitted_paths"], ["b.py"])
        admitted = evidence.plan_admission(
            self.carded_guide(("Agent 1", "IMPL-1", "a.py", "a.py")), 1
        )
        self.assertEqual(admitted["refusals"], [])

    def test_the_dry_run_refuses_two_agents_of_one_wave_claiming_one_path(
        self,
    ) -> None:
        reading = (
            "wave 1: Agent 1 and Agent 2 both claim ['l10n/app_cs.arb']. "
            "One wave's agents need disjoint owned paths: put those cards in one "
            "agent or in ordered waves while the guide is editable; a committed "
            "guide runs each agent as its own --cards run"
        )
        text = self.carded_guide(
            ("Agent 1", "IMPL-1", "l10n/app_cs.arb", "l10n/app_cs.arb"),
            ("Agent 2", "IMPL-2", "l10n/", "l10n/"),
            ("Agent 3", "IMPL-3", "other.py", "other.py"),
        )
        result = evidence.plan_admission(text, 1)
        self.assertEqual(
            [
                (refusal["agents"], refusal["shared_paths"])
                for refusal in result["refusals"]
            ],
            [(["Agent 1", "Agent 2"], ["l10n/app_cs.arb"])],
        )
        self.assertEqual(
            result["refusals"][0]["schema"], "guide-plan-ownership-overlap-v1"
        )
        self.assertEqual(result["refusals"][0]["reading"], reading)

        exact = self.carded_guide(
            ("Agent 1", "IMPL-1", "a.py", "a.py"),
            ("Agent 2", "IMPL-2", "a.py", "a.py"),
        )
        exact_refusal = evidence.plan_admission(exact, 1)["refusals"][0]
        self.assertEqual(exact_refusal["shared_paths"], ["a.py"])
        self.assertEqual(evidence.plan_admission(text, 1, ["IMPL-1"])["refusals"], [])

        disjoint = self.carded_guide(
            ("Agent 1", "IMPL-1", "l10n/app_cs.arb", "l10n/app_cs.arb"),
            ("Agent 2", "IMPL-2", "l10n/app_en.arb", "l10n/app_en.arb"),
            ("Agent 3", "IMPL-3", "app/", "app/"),
            ("Agent 4", "IMPL-4", "application.py", "application.py"),
        )
        self.assertEqual(evidence.plan_admission(disjoint, 1)["refusals"], [])

    def test_the_dry_run_refuses_an_agent_line_prepare_cannot_read(self) -> None:
        from tools import wave_driver

        # Measured on a consumer guide (spa-24, 2026-11-13): `IMPL-4, IMPL-5
        # (in this order) —` read no cards through `tier.read_plan`, plan-admission
        # returned no refusal, and the committed guide's prepare refused the wave.
        readable = self.carded_guide(
            ("Agent 1", "IMPL-1", "a.py", "a.py"),
            ("Agent 2", "IMPL-2", "b.py", "b.py"),
        )
        self.assertEqual(evidence.plan_admission(readable, 1)["refusals"], [])
        noted = readable.replace("— IMPL-2 —", "— IMPL-2 (in this order) —")
        ranged = readable.replace(
            "reasoning: high\n- **Agent 2", "reasoning: standard or high\n- **Agent 2"
        )
        for text, agent, cards, tier_read in (
            (noted, "Agent 2", [], "'high'"),
            (ranged, "Agent 1", ["IMPL-1"], "None"),
        ):
            with self.subTest(agent=agent):
                with self.assertRaises(evidence.RoundEvidenceError) as refused:
                    evidence.plan_admission(text, 1)
                self.assertTrue(
                    str(refused.exception).startswith(
                        f"wave 1: {agent}'s plan line reads cards {cards} and tier {tier_read}, which prepare and declare refuse;"
                    ),
                    str(refused.exception),
                )
                with self.assertRaises(wave_driver.WaveDriverError):
                    wave_driver.read_wave_agents(text, 1)
        plan = Path(self.directory.name) / "noted-guide.md"
        plan.write_text(noted)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = evidence.main(
                ["plan-admission", "--guide", str(plan), "--wave", "1"]
            )
        self.assertEqual(status, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertTrue(
            err.getvalue().startswith(
                "round evidence blocked: wave 1: Agent 2's plan line"
            )
        )

    def test_the_cli_and_declare_refuse_an_overlapping_wave_before_launch(
        self,
    ) -> None:
        reading = (
            "wave 1: Agent 1 and Agent 2 both claim ['a.py']. One wave's agents "
            "need disjoint owned paths: put those cards in one agent or in ordered "
            "waves while the guide is editable; a committed guide runs each agent "
            "as its own --cards run"
        )
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(
            self.carded_guide(
                ("Agent 1", "IMPL-1", "a.py", "a.py"),
                ("Agent 2", "IMPL-2", "a.py", "a.py"),
            )
        )
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = evidence.main(
                ["plan-admission", "--guide", str(plan), "--wave", "1"]
            )
        self.assertEqual(status, 1)
        self.assertEqual(
            err.getvalue(),
            f"round evidence blocked: {routed(reading, evidence.ROUTE_PLAN_ADMISSION)}\n",
        )
        self.assertEqual(
            json.loads(out.getvalue())["refusals"][0]["schema"],
            "guide-plan-ownership-overlap-v1",
        )

        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = evidence.main(
                [
                    "plan-admission",
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--cards",
                    "IMPL-2",
                ]
            )
        self.assertEqual(status, 0)
        self.assertEqual(err.getvalue(), "")
        self.assertEqual(json.loads(out.getvalue())["refusals"], [])

        # A relative guide that the current directory lacks is read under --root.
        out = io.StringIO()
        with redirect_stdout(out):
            status = evidence.main(
                ["plan-admission", "--root", str(plan.parent), "--guide", plan.name]
                + ["--wave", "1", "--cards", "IMPL-2"]
            )
        self.assertEqual((status, json.loads(out.getvalue())["refusals"]), (0, []))

        calls = [
            {
                "agent": agent,
                "runtime": "claude",
                "model_evidence": model_evidence(),
                "record": f"{agent.lower().replace(' ', '-')}.jsonl",
                "arguments": {"model": "claude-opus-5-6", "effort": "high"},
            }
            for agent in ("Agent 1", "Agent 2")
        ]
        output = Path(self.directory.name) / "overlap-declaration.json"
        with (
            patch.object(evidence, "launch_pair") as launch,
            self.assertRaises(evidence.OwnershipRefusal) as raised,
        ):
            evidence.declare(plan, 1, calls, output)
        self.assertEqual(
            str(raised.exception), routed(reading, evidence.ROUTE_DECLARE_CARDS)
        )
        self.assertEqual(launch.call_count, 0)
        self.assertEqual(output.exists(), False)

        subset_output = Path(self.directory.name) / "subset-declaration.json"
        declared = evidence.declare(plan, 1, [calls[0]], subset_output, ["IMPL-1"])
        self.assertEqual([agent["agent"] for agent in declared["agents"]], ["Agent 1"])

    def test_the_dry_run_admits_a_directory_boundary_and_reads_new_files(self) -> None:
        text = self.carded_guide(("Agent 1", "IMPL-1", "docs/audits/", "docs/audits/"))
        text = text.replace(
            "- New files: none", "- New files: `docs/audits/report-20260907-1712.md`"
        )
        self.assertEqual(evidence.plan_admission(text, 1)["refusals"], [])
        self.assertEqual(
            evidence.card_scope_paths(evidence.card_sections(text)["IMPL-1"]),
            ["docs/audits/", "docs/audits/report-20260907-1712.md"],
        )
        # A card with no `#### Scope` requires nothing of its agent line.
        self.assertEqual(evidence.card_scope_paths("no scope here"), [])

    def test_a_scope_naming_a_test_module_also_owns_its_shard(self) -> None:
        scope = "#### Scope\n- Files: `tests/test_x.py`\n- New files: none\n"
        self.assertEqual(
            ["tests/test_x.py", "tests/test_x_2.py"],
            evidence.card_scope_paths(scope),
        )
        self.assertEqual(
            ["tests/test_x_2.py"],
            evidence.card_scope_paths("#### Scope\n- Files: `tests/test_x_2.py`\n"),
        )

    def test_a_test_module_and_its_shard_cannot_be_separate_wave_owners(self) -> None:
        text = self.carded_guide(
            ("Agent 1", "IMPL-1", "tests/test_x.py", "tests/test_x.py"),
            ("Agent 2", "IMPL-2", "tests/test_x_2.py", "tests/test_x_2.py"),
        )
        text = text.replace(
            "files: `tests/test_x.py`",
            "files: `tests/test_x.py`, `tests/test_x_2.py`",
            1,
        )
        result = evidence.plan_admission(text, 1)
        self.assertEqual(
            [(["Agent 1", "Agent 2"], ["tests/test_x_2.py"])],
            [
                (refusal["agents"], refusal["shared_paths"])
                for refusal in result["refusals"]
            ],
        )

    def test_an_agent_line_owning_a_test_module_admits_its_cards_shard(self) -> None:
        # v165 wave 4: `card_scope_paths` owned the `_2` shard and `plan_admission`
        # required it, while the agent line owned only what it named, so every
        # plan whose Scope named `tests/<m>.py` refused. The shard is owned on both
        # sides and required on neither.
        text = self.carded_guide(("Agent 1", "IMPL-1", "tests/x.py", "tests/x.py"))
        self.assertEqual([], evidence.plan_admission(text, 1)["refusals"])
        self.assertEqual(
            {"Agent 1": ["tests/x.py", "tests/x_2.py"]},
            evidence.plan_ownership(text, 1),
        )
        body = evidence.card_sections(text)["IMPL-1"]
        self.assertEqual(["tests/x.py"], evidence.card_declared_paths(body))
        self.assertEqual(
            ["tests/x.py", "tests/x_2.py"], evidence.card_scope_paths(body)
        )
        # A module the agent line does not own still refuses, by its own name.
        unowned = self.carded_guide(("Agent 1", "IMPL-1", "src/a.py", "tests/x.py"))
        self.assertEqual(
            [["tests/x.py"]],
            [
                refusal["unadmitted_paths"]
                for refusal in evidence.plan_admission(unowned, 1)["refusals"]
            ],
        )

    def test_an_agent_owning_a_module_overlaps_one_naming_only_its_shard(self) -> None:
        text = self.carded_guide(
            ("Agent 1", "IMPL-1", "tests/test_x.py", "tests/test_x.py"),
            ("Agent 2", "IMPL-2", "tests/test_x_2.py", "tests/test_x_2.py"),
        )
        self.assertEqual(
            [(["Agent 1", "Agent 2"], ["tests/test_x_2.py"])],
            [
                (refusal["agents"], refusal["shared_paths"])
                for refusal in evidence.plan_admission(text, 1)["refusals"]
            ],
        )

    def test_review_added_product_callsite_requires_recomposed_agent_ownership(
        self,
    ) -> None:
        # asystent-2 IMPL-89: drain existed, but connecting the product required
        # cli/control.py, which the immutable agent line did not own. Reproduce
        # that change during editable card review, before any product is run.
        runner = "src/asystent/extraction/runner.py"
        control = "src/asystent/cli/control.py"
        text = self.carded_guide(("Agent 1", "IMPL-89", runner, runner))
        self.assertEqual(evidence.plan_admission(text, 1)["refusals"], [])
        final_cards = text.replace(
            f"- Files: `{runner}`", f"- Files: `{runner}`, `{control}`"
        )
        refusal = evidence.plan_admission(final_cards, 1)["refusals"][0]
        self.assertEqual(refusal["unadmitted_paths"], [control])
        self.assertEqual(refusal["repairs"][0]["cards_naming_it"], ["IMPL-89"])

        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(final_cards)
        output = Path(self.directory.name) / "declaration.json"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "claude",
                "model_evidence": model_evidence(),
                "record": "agent-1.jsonl",
                "arguments": {"model": "claude-opus-5-6", "effort": "high"},
            }
        ]
        with (
            patch.object(evidence, "launch_pair") as resolve_launch,
            self.assertRaisesRegex(evidence.OwnershipRefusal, "final cards require"),
        ):
            evidence.declare(plan, 1, calls, output)
        resolve_launch.assert_not_called()
        self.assertFalse(output.exists())

        # Recompose only the stale agent line; the reviewed card remains intact.
        recomposed = final_cards.replace(
            f"— files: `{runner}`", f"— files: `{runner}`, `{control}`"
        )
        self.assertEqual(
            evidence.card_sections(recomposed), evidence.card_sections(final_cards)
        )
        self.assertEqual(evidence.plan_admission(recomposed, 1)["refusals"], [])
        plan.write_text(recomposed)
        declared = evidence.declare(plan, 1, calls, output)
        self.assertEqual([agent["agent"] for agent in declared["agents"]], ["Agent 1"])
        self.assertTrue(output.is_file())

    def test_the_dry_run_cli_exits_on_the_guide_rather_than_on_the_round(self) -> None:
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = evidence.main(
                ["plan-admission", "--guide", str(plan), "--wave", "1"]
            )
        self.assertEqual(status, 1)
        self.assertIn("does not admit every path its cards require", err.getvalue())
        self.assertEqual(json.loads(out.getvalue())["refusals"][0]["agent"], "Agent 1")
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "a.py")))
        out = io.StringIO()
        with redirect_stdout(out):
            status = evidence.main(
                ["plan-admission", "--guide", str(plan), "--wave", "1"]
            )
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out.getvalue())["refusals"], [])

    def test_the_dry_run_cli_refusal_ends_with_its_re_run(self) -> None:
        # OP-03 (IMPL-15): an agent line omitting its card's scoped path refuses
        # while the guide is editable, and the line ends with the lawful next step.
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = evidence.main(
                ["plan-admission", "--guide", str(plan), "--wave", "1"]
            )
        self.assertEqual(
            (status, err.getvalue()),
            (
                1,
                "round evidence blocked: the guide's own plan does not admit every "
                "path its cards require; Next: python3 "
                "<resolved-toolkit>/tools/round_evidence.py "
                "plan-admission --guide <guide> --wave <N>\n",
            ),
        )

    def test_declare_names_a_successor_guide_for_a_committed_plan_omission(
        self,
    ) -> None:
        # OP-03 (IMPL-15): declare reads a committed guide, so the plan omission
        # plan-admission names as an edit is corrected by a successor guide.
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        output = Path(self.directory.name) / "omission-declaration.json"
        with self.assertRaises(evidence.OwnershipRefusal) as raised:
            evidence.declare(plan, 1, [{"agent": "Agent 1"}], output)
        self.assertEqual(
            (str(raised.exception).rpartition("; ")[2], output.exists()),
            ("Next: /impl-guide <source report>", False),
        )

    def test_an_admission_refusal_appends_one_complete_failure_row(self) -> None:
        # (c): the loop's own correction is recorded rather than remembered, by the
        # same append a human writes into the run's failure register.
        register = self.failure_register()
        before = register.read_text()
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = Path(self.directory.name) / "capture.json"
        snapshot.write_text(json.dumps(self.capture()))
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            status = evidence.main(
                [
                    "collect",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--capture",
                    str(snapshot),
                    "--admitted-head",
                    head,
                    "--failure-register",
                    str(register),
                    "--observed-against",
                    f"commit {head}",
                ]
            )
        self.assertEqual(status, 1)
        text = register.read_text()
        self.assertTrue(text.startswith(before), "the register is append-only")
        appended = text[len(before) :].splitlines()
        self.assertEqual(len(appended), 1)
        cells = [cell.strip() for cell in appended[0].strip().strip("|").split("|")]
        self.assertEqual(cells[0], "F-02")
        self.assertIn("round_evidence.py", cells[1])
        self.assertIn("an agent line admits", cells[2])
        self.assertIn("add `b.py` to Agent 1's files cell", cells[3])
        self.assertEqual(cells[4], f"commit {head}")

    def test_the_dry_run_records_its_own_refusal_in_the_same_register(self) -> None:
        register = self.failure_register()
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            status = evidence.main(
                [
                    "plan-admission",
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--failure-register",
                    str(register),
                    "--observed-against",
                    "the guide, before any writer launched",
                ]
            )
        self.assertEqual(status, 1)
        self.assertIn(
            "| F-02 | tools/round_evidence.py, the guide-ownership check for Agent 1 |",
            register.read_text(),
        )

    def test_a_failure_entry_that_cannot_name_all_its_fields_is_not_written(
        self,
    ) -> None:
        register = self.failure_register()
        before = register.read_text()
        diagnosis = self.ownership_refusal().diagnosis
        for entry, missing in (
            ({**diagnosis, "reading": "  "}, "reading"),
            (diagnosis, "observed against"),
        ):
            against = "" if missing == "observed against" else "a commit"
            with (
                self.subTest(missing=missing),
                self.assertRaisesRegex(
                    evidence.RoundEvidenceError, f"names no {missing}"
                ),
            ):
                evidence.append_failure_row(register, entry, against)
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "carries a table delimiter"
        ):
            evidence.append_failure_row(
                register, {**diagnosis, "guard": "a | b"}, "a commit"
            )
        empty = Path(self.directory.name) / "no-table.md"
        empty.write_text("# Failure register — fixture\n")
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "carries no failure-register table"
        ):
            evidence.append_failure_row(empty, diagnosis, "a commit")
        self.assertEqual(register.read_text(), before)

    def test_the_register_flag_needs_the_field_it_cannot_derive(self) -> None:
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        register = self.failure_register()
        before = register.read_text()
        with redirect_stderr(io.StringIO()) as captured, self.assertRaises(SystemExit):
            evidence.main(
                [
                    "plan-admission",
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--failure-register",
                    str(register),
                ]
            )
        self.assertIn(
            "--failure-register needs --observed-against", captured.getvalue()
        )
        self.assertEqual(register.read_text(), before)

    def test_an_unwritable_failure_entry_never_masks_the_refusal_itself(self) -> None:
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = Path(self.directory.name) / "capture.json"
        snapshot.write_text(json.dumps(self.capture()))
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(self.carded_guide(("Agent 1", "IMPL-1", "a.py", "b.py")))
        missing = Path(self.directory.name) / "absent-failures.md"
        with redirect_stderr(io.StringIO()) as captured, redirect_stdout(io.StringIO()):
            status = evidence.main(
                [
                    "collect",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--capture",
                    str(snapshot),
                    "--admitted-head",
                    head,
                    "--failure-register",
                    str(missing),
                    "--observed-against",
                    "a commit",
                ]
            )
        self.assertEqual(status, 1)
        stderr = captured.getvalue()
        self.assertIn("outside guide ownership", stderr)
        self.assertIn("failure entry not written", stderr)

    def test_the_reference_states_all_three_arms_of_the_refusal_contract(self) -> None:
        section = (ROOT / "references/runtime-execution.md").read_text()
        heading = "## Admission refusal diagnosis"
        self.assertIn(heading, section)
        body = section[section.index(heading) :]
        body = body[: body.find("\n## ", 1) if "\n## " in body[1:] else len(body)]
        for phrase in (
            "--diagnose",
            "plan-admission",
            "--failure-register",
            "--observed-against",
            "minimal edit",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)

    def test_each_form_requires_only_its_own_arguments(self) -> None:
        collection = Path(self.directory.name) / "collected.json"
        collection.write_text("{}")
        common = ["--root", str(self.root), "--collected", str(collection)]
        with redirect_stderr(io.StringIO()) as captured, self.assertRaises(SystemExit):
            evidence.main(["admitted-state", "--probe", *common])
        self.assertIn("admitted-state needs --head", captured.getvalue())
        with redirect_stderr(io.StringIO()) as captured, self.assertRaises(SystemExit):
            evidence.main(["admitted-state", *common])
        self.assertIn(
            "--runtime, --orchestrator-runtime, --native", captured.getvalue()
        )

    def _count_git_processes(
        self, action: Callable[[], Any]
    ) -> tuple[list[list[str]], Any]:
        commands: list[list[str]] = []
        original = subprocess.Popen

        class CountingPopen(original):  # type: ignore[misc, valid-type]
            def __init__(self, args: Any, *values: Any, **options: Any) -> None:
                if isinstance(args, (list, tuple)) and args and args[0] == "git":
                    commands.append(list(args))
                super().__init__(args, *values, **options)

        with patch("subprocess.Popen", CountingPopen):
            result = action()
        return commands, result

    def _op26_collection(self, *, delivered: bool = True) -> dict[str, Any]:
        self.git("checkout", "-b", "op26-source", self.base)
        writer_heads = []
        paths = [f"f{index}.txt" for index in range(1, 5)]
        for index, path in enumerate(paths, start=1):
            (self.root / path).write_text(f"{index}\n")
            writer_heads.append(self.commit(f"writer {index}"))
        writer_head = writer_heads[-1]
        self.git("checkout", "-b", "op26-landing", self.base)
        (self.root / "unrelated.txt").write_text("landing\n")
        self.commit("unrelated landing")
        if delivered:
            for commit in writer_heads:
                self.git("cherry-pick", commit)
        later_base = self.git("rev-parse", "HEAD")
        (self.root / "f1.txt").write_text("later writer\n")
        later_head = self.commit("later writer")
        return {
            "manifest": {
                "workers": [
                    {
                        "owner": "writer-a",
                        "cards": ["IMPL-1"],
                        "owned_paths": paths,
                    },
                    {
                        "owner": "writer-b",
                        "cards": ["IMPL-1"],
                        "owned_paths": ["f1.txt"],
                    },
                ]
            },
            "receipts": [
                {
                    "owner": "writer-a",
                    "cards": ["IMPL-1"],
                    "actual_changed_paths": paths,
                    "expected_base": self.base,
                    "final_head": writer_head,
                },
                {
                    "owner": "writer-b",
                    "cards": ["IMPL-1"],
                    "actual_changed_paths": ["f1.txt"],
                    "expected_base": later_base,
                    "final_head": later_head,
                },
            ],
        }

    def test_writer_precedes_uses_at_most_ten_tree_reads_for_op26(self) -> None:
        collection = self._op26_collection()
        evidence.clear_derivation_cache()

        def coverage() -> None:
            evidence.collection_card_coverage(collection, ["IMPL-1"], root=self.root)

        commands, _ = self._count_git_processes(coverage)
        tree_reads = sum(
            bool({"ls-tree", "diff-tree", "cat-file"} & set(command))
            for command in commands
        )
        self.assertLessEqual(tree_reads, 10)
        evidence.clear_derivation_cache()
        first, _ = self._count_git_processes(
            lambda: evidence._writer_precedes(
                self.root,
                collection["receipts"][0],
                collection["receipts"][1],
            )
        )
        second, _ = self._count_git_processes(
            lambda: evidence._writer_precedes(
                self.root,
                collection["receipts"][0],
                collection["receipts"][1],
            )
        )
        self.assertGreater(sum("diff-tree" in command for command in first), 0)
        self.assertEqual(sum("diff-tree" in command for command in second), 0)

    def test_writer_precedes_refuses_a_second_writer_without_sequential_delivery(
        self,
    ) -> None:
        collection = self._op26_collection(delivered=False)
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "sequential delivery.*unproven"
        ):
            evidence.collection_card_coverage(collection, ["IMPL-1"], root=self.root)

    def test_commit_delta_preserves_gitlink_and_deletion_shapes(self) -> None:
        (self.root / "gone.txt").write_text("remove me\n")
        before = self.commit("add deletion target")
        self.assertEqual(
            evidence._commit_delta(str(self.root.resolve()), before, before), ()
        )
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "full lowercase SHA"):
            evidence._commit_delta(str(self.root.resolve()), "not-a-sha", before)
        self.git(
            "update-index",
            "--add",
            "--cacheinfo",
            f"160000,{self.base},submodule",
        )
        self.git("commit", "-qm", "add gitlink")
        with_gitlink = self.git("rev-parse", "HEAD")
        gitlink_delta = dict(
            evidence._commit_delta(str(self.root.resolve()), before, with_gitlink)
        )
        self.assertEqual(
            gitlink_delta["submodule"],
            (None, f"160000 commit {self.base}"),
        )
        self.git("rm", "-q", "gone.txt")
        after_delete = self.commit("delete tracked path")
        deletion_delta = dict(
            evidence._commit_delta(str(self.root.resolve()), before, after_delete)
        )
        self.assertEqual(deletion_delta["gone.txt"][1], None)
        self.assertTrue(deletion_delta["gone.txt"][0].startswith("100644 blob "))

    def test_collection_derivations_are_memoized_and_clearable(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        evidence.clear_derivation_cache()

        def reaches(value: Mapping[str, Any] = collected) -> Any:
            return evidence.collection_reaches(
                self.root, value, admitted, required_cards=["IMPL-1"]
            )

        first, _ = self._count_git_processes(reaches)
        second, _ = self._count_git_processes(reaches)
        self.assertGreater(len(first), 0)
        self.assertEqual(len(second), 0)
        evidence.clear_derivation_cache()
        after_clear, _ = self._count_git_processes(reaches)
        self.assertEqual(len(after_clear), len(first))

        changed_manifest = copy.deepcopy(collected)
        changed_manifest["manifest"]["memo-key"] = "x"
        evidence.clear_derivation_cache()
        digest_miss, _ = self._count_git_processes(
            lambda: evidence.collection_reaches(
                self.root,
                changed_manifest,
                admitted,
                required_cards=["IMPL-1"],
            )
        )
        self.assertGreater(len(digest_miss), 0)

        changed_receipt = copy.deepcopy(collected)
        changed_receipt["receipts"][0]["extra"] = "x"
        matching_writer = next(
            writer
            for writer in changed_receipt["writers"]
            if writer["owner"] == changed_receipt["receipts"][0]["owner"]
        )
        matching_writer["terminal_receipt"] = copy.deepcopy(
            changed_receipt["receipts"][0]
        )
        evidence.clear_derivation_cache()
        receipt_digest_seed, _ = self._count_git_processes(
            lambda: evidence.collection_reaches(
                self.root,
                changed_receipt,
                admitted,
                required_cards=["IMPL-1"],
            )
        )
        self.assertGreater(len(receipt_digest_seed), 0)
        one_byte_changed = copy.deepcopy(changed_receipt)
        one_byte_changed["receipts"][0]["extra"] = "y"
        matching_writer = next(
            writer
            for writer in one_byte_changed["writers"]
            if writer["owner"] == one_byte_changed["receipts"][0]["owner"]
        )
        matching_writer["terminal_receipt"] = copy.deepcopy(
            one_byte_changed["receipts"][0]
        )
        receipt_digest_miss, _ = self._count_git_processes(
            lambda: evidence.collection_reaches(
                self.root,
                one_byte_changed,
                admitted,
                required_cards=["IMPL-1"],
            )
        )
        self.assertGreater(len(receipt_digest_miss), 0)

        invalid_receipts = copy.deepcopy(collected["receipts"])
        invalid_receipts[0]["expected_base"] = "0" * 40

        def refused_provenance() -> WorkerReceiptError:
            try:
                validate_writer_provenance(
                    self.root, invalid_receipts, manifest=collected["manifest"]
                )
            except WorkerReceiptError as error:
                return error
            raise AssertionError("invalid provenance unexpectedly passed")

        evidence.clear_derivation_cache()
        first_refusal, _ = self._count_git_processes(refused_provenance)
        second_refusal, _ = self._count_git_processes(refused_provenance)
        self.assertGreater(len(first_refusal), 0)
        self.assertGreater(len(second_refusal), 0)

    def test_admitted_state_derives_provenance_once_per_launch(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        guide_path = Path(self.directory.name) / "guide.md"
        guide_path.write_text(plan)
        collection_path = Path(self.directory.name) / "collected.json"
        collection_path.write_text(json.dumps(collected))
        output_path = Path(self.directory.name) / "admitted.json"
        evidence.clear_derivation_cache()
        with (
            patch.object(
                worker_record,
                "_writer_provenance",
                wraps=worker_record._writer_provenance,
            ) as provenance,
            redirect_stdout(io.StringIO()),
            redirect_stderr(io.StringIO()),
        ):
            status = evidence.main(
                [
                    "admitted-state",
                    "--probe",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(guide_path),
                    "--collected",
                    str(collection_path),
                    "--head",
                    admitted,
                    "--output",
                    str(output_path),
                ]
            )
        self.assertEqual(status, 0)
        self.assertEqual(provenance.call_count, 1)

    def test_collect_and_wave_gate_admit_proven_sequential_same_agent_delivery(
        self,
    ) -> None:
        _, final = self.same_card_repair("cherry-pick")
        plan_path = Path(self.directory.name) / "sequential-guide.md"
        plan_path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        argv = [
            "collect",
            "--root",
            str(self.root),
            "--guide",
            str(plan_path),
            "--wave",
            "1",
            "--admitted-head",
            final,
        ]
        for index, snapshot in enumerate(self.repair_snapshots):
            capture_path = Path(self.directory.name) / f"sequential-{index}.json"
            capture_path.write_text(json.dumps(snapshot))
            argv.extend(["--capture", str(capture_path)])
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = evidence.main(argv)
        self.assertEqual((status, stderr.getvalue()), (0, ""))
        collected = json.loads(stdout.getvalue())
        self.assertEqual(
            [row["agent"] for row in collected["manifest"]["workers"]],
            ["Agent 1", "Agent 1"],
        )
        gated = collect_receipts(
            collected["manifest"],
            self.base,
            "isolated",
            collected["terminal_records"],
            sorted(
                {
                    path
                    for receipt in collected["receipts"]
                    for path in receipt["actual_changed_paths"]
                }
            ),
            root=self.root,
        )
        self.assertEqual(tuple(collected["receipts"]), gated)

    def test_collect_and_wave_gate_refuse_unproven_same_agent_redelivery(self) -> None:
        collections, final = self.same_card_repair("missing")
        self.assertEqual(len(collections), 2)
        plan_path = Path(self.directory.name) / "unproven-guide.md"
        plan_path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))

        def collect(snapshots, admitted_head, name):
            argv = [
                "collect",
                "--root",
                str(self.root),
                "--guide",
                str(plan_path),
                "--wave",
                "1",
                "--admitted-head",
                admitted_head,
            ]
            for index, snapshot in enumerate(snapshots):
                capture_path = Path(self.directory.name) / f"{name}-{index}.json"
                capture_path.write_text(json.dumps(snapshot))
                argv.extend(["--capture", str(capture_path)])
            stdout, stderr = io.StringIO(), io.StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                status = evidence.main(argv)
            return status, stdout.getvalue(), stderr.getvalue()

        status, _, error = collect(self.repair_snapshots, final, "unproven")
        self.assertEqual(1, status)
        self.assertIn("ownership overlap", error)

        self.git("reset", "--hard", self.base)
        _, delivered_head = self.same_card_repair("cherry-pick")
        status, stdout, error = collect(
            self.repair_snapshots, delivered_head, "delivered"
        )
        self.assertEqual((0, ""), (status, error))
        collected = json.loads(stdout)
        gated = collect_receipts(
            collected["manifest"],
            self.base,
            "isolated",
            collected["terminal_records"],
            sorted(
                {
                    path
                    for receipt in collected["receipts"]
                    for path in receipt["actual_changed_paths"]
                }
            ),
            root=self.root,
        )
        self.assertEqual(tuple(collected["receipts"]), gated)

    def test_wave_gate_accepts_three_sequential_writers_and_legacy_agent_rows(
        self,
    ) -> None:
        manifest_entries = []
        terminal_records = []
        changed = []
        writer_base = self.base
        for index in range(1, 4):
            (self.root / "a.py").write_text(f"writer {index}\n")
            writer_head = self.commit(f"writer {index}")
            owner = f"worker:{index}"
            manifest_entries.append(
                {
                    "owner": owner,
                    "agent": "Agent 1",
                    "cards": ["IMPL-1"],
                    "owned_paths": ["a.py"],
                }
            )
            terminal_records.append(
                {
                    "owner": owner,
                    "expected_base": writer_base,
                    "final_head": writer_head,
                    "actual_changed_paths": ["a.py"],
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "collector_status": "normal",
                }
            )
            writer_base = writer_head
            changed.append("a.py")
        manifest = {"workers": manifest_entries}
        accepted = collect_receipts(
            manifest,
            self.base,
            "isolated",
            terminal_records,
            changed,
            root=self.root,
        )
        self.assertEqual(len(accepted), 3)
        legacy = copy.deepcopy(manifest)
        for row in legacy["workers"]:
            row.pop("agent")
        self.assertEqual(
            collect_receipts(
                legacy,
                self.base,
                "isolated",
                terminal_records,
                changed,
                root=self.root,
            ),
            accepted,
        )
        distinct = copy.deepcopy(manifest)
        distinct["workers"][2]["agent"] = "Agent 2"
        self.assertEqual(
            len(
                collect_receipts(
                    distinct,
                    self.base,
                    "isolated",
                    terminal_records,
                    changed,
                    root=self.root,
                )
            ),
            3,
        )

    def test_normalize_ownership_does_not_adjudicate_same_path_claims(self) -> None:
        manifest = {
            "workers": [
                {
                    "owner": f"worker:{index}",
                    "agent": "Agent 1",
                    "cards": ["IMPL-1"],
                    "owned_paths": ["a.py"],
                }
                for index in range(1, 4)
            ]
        }
        ownership, errors = worker_record.normalize_ownership(manifest)
        self.assertEqual((len(ownership), errors), (3, []))
        self.assertEqual(
            [row["owned_paths"] for row in ownership.values()],
            [["a.py"], ["a.py"], ["a.py"]],
        )

    def test_wave_gate_keeps_the_single_integration_amendment_allowance(self) -> None:
        (self.root / "a.py").write_text("writer bytes\n")
        writer_head = self.commit("writer output")
        (self.root / "a.py").write_text("integration bytes\n")
        integration_head = self.commit("integration amendment")
        manifest = {
            "workers": [
                {
                    "owner": "worker:A",
                    "agent": "Agent 1",
                    "cards": ["IMPL-1"],
                    "owned_paths": ["a.py"],
                },
                {
                    "owner": "orchestrator:integration",
                    "role": "integration",
                    "cards": [],
                    "owned_paths": ["a.py"],
                },
            ]
        }
        records = [
            {
                "owner": "worker:A",
                "expected_base": self.base,
                "final_head": writer_head,
                "actual_changed_paths": ["a.py"],
                "terminal_state": "complete",
                "workspace_closeout": "clean",
                "collector_status": "normal",
            },
            {
                "owner": "orchestrator:integration",
                "expected_base": writer_head,
                "final_head": integration_head,
                "actual_changed_paths": ["a.py"],
                "terminal_state": "complete",
                "workspace_closeout": "clean",
                "collector_status": "normal",
            },
        ]
        receipts = collect_receipts(
            manifest,
            self.base,
            "isolated",
            records,
            ["a.py"],
            root=self.root,
        )
        self.assertEqual(
            [row["owner"] for row in receipts],
            [
                "orchestrator:integration",
                "worker:A",
            ],
        )

    def test_template_integration_wave_and_record_only_files_cell(self) -> None:
        template = (ROOT / "impl-guide/SKILL.md").read_text()
        match = re.search(r"```markdown\n(## Execution plan\n.*?)\n```", template, re.S)
        self.assertIsNotNone(match)
        plan = "**Start profile:** default\n\n" + match.group(1)
        self.assertEqual(evidence.plan_ownership(plan, 4), {})
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "no declared wave 9"):
            evidence.plan_ownership(plan, 9)
        empty_wave = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
        )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "wave 1 declares no agent line"
        ):
            evidence.plan_ownership(empty_wave, 1)

        (self.root / "docs/impl-guides").mkdir(parents=True)
        (self.root / "docs/impl-guides/integration.md").write_text("integration\n")
        integration_head = self.commit("integration wave output")
        integration = evidence.capture(
            self.root, self.base, integration_owner="orchestrator:integration"
        )
        plan_path = Path(self.directory.name) / "integration-guide.md"
        plan_path.write_text(plan)
        capture_path = Path(self.directory.name) / "integration-capture.json"
        capture_path.write_text(json.dumps(integration))
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = evidence.main(
                [
                    "collect",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(plan_path),
                    "--wave",
                    "4",
                    "--capture",
                    str(capture_path),
                    "--admitted-head",
                    integration_head,
                ]
            )
        self.assertEqual((status, stderr.getvalue()), (0, ""))
        result = json.loads(stdout.getvalue())
        self.assertEqual(
            [row["role"] for row in result["manifest"]["workers"]], ["integration"]
        )
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "integration wave 4"):
            evidence.generate_round(
                self.root,
                plan,
                4,
                [{**integration, "agent": "Agent 1"}],
                integration_head,
            )
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "integration wave 4"):
            evidence.generate_round(
                self.root, plan, 4, [integration], integration_head, ["IMPL-1"]
            )

        agent_and_integration = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1\n"
            "- **Agent 1 — Workstream A: fixture** — IMPL-1 — files: `src/a.py` — complexity: S — reasoning: standard\n\n"
            "### Guide execution wave 2 (sequential) — Integration\n"
        )
        (self.root / "src").mkdir()
        (self.root / "src/a.py").write_text("agent-owned path\n")
        within_agent_boundary = self.commit("integration adopts agent path")
        covered = evidence.capture(
            self.root,
            self.base,
            integration_owner="orchestrator:integration",
        )
        evidence.generate_round(
            self.root,
            agent_and_integration,
            2,
            [covered],
            within_agent_boundary,
        )
        (self.root / "outside.txt").write_text("outside all boundaries\n")
        outside_head = self.commit("integration outside boundary")
        outside = evidence.capture(
            self.root,
            self.base,
            integration_owner="orchestrator:integration",
        )
        with self.assertRaisesRegex(evidence.OwnershipRefusal, "outside.txt"):
            evidence.generate_round(
                self.root,
                agent_and_integration,
                2,
                [outside],
                outside_head,
            )
        for cell, scope, refusals in (
            ("none", "none", 0),
            ("none", "`src/a.py`", 1),
            ("`src/a.py`", "`src/a.py`", 0),
        ):
            synthetic = (
                "**Start profile:** default\n\n## Execution plan\n\n"
                "### Guide execution wave 1\n"
                f"- **Agent 1 — Workstream A: record** — IMPL-1 — files: {cell} — complexity: S — reasoning: standard\n\n"
                "### IMPL-1: Record-only card\n\n#### Context\nRecord-only.\n\n"
                "#### Scope\n- Files: " + scope + "\n- New files: none\n"
            )
            admission = evidence.plan_admission(synthetic, 1)
            self.assertEqual(len(admission["refusals"]), refusals)

        with_reader = evidence.effective_repair_guide(
            synthetic.replace("files: `src/a.py`", "files: none"),
            [
                {
                    "card": "IMPL-1",
                    "execution_owner": "Agent 1",
                    "reader_scope": "`probes/source_reader.py::read_how`",
                }
            ],
        )
        self.assertEqual(_agent_files_cell(with_reader), "`probes/source_reader.py`")
        with_appended_reader = evidence.effective_repair_guide(
            synthetic,
            [
                {
                    "card": "IMPL-1",
                    "execution_owner": "Agent 1",
                    "reader_scope": "`probes/source_reader.py::read_how`",
                }
            ],
        )
        self.assertEqual(
            _agent_files_cell(with_appended_reader),
            "`src/a.py`, `probes/source_reader.py`",
        )
        # `docs/audits/pragmatic-review-report-v161.md#CR-01`: a reader inside a
        # lifecycle artifact is immutable and joins no writer's files cell.
        in_artifact = [
            {
                "card": "IMPL-1",
                "execution_owner": "Agent 1",
                "reader_scope": "`docs/audits/source.md::Read how`",
            }
        ]
        self.assertEqual(
            [
                _agent_files_cell(evidence.effective_repair_guide(text, in_artifact))
                for text in (
                    synthetic.replace("files: `src/a.py`", "files: none"),
                    synthetic,
                )
            ],
            ["none", "`src/a.py`"],
        )

    def test_record_only_writer_is_noop_and_cannot_change_bytes(self) -> None:
        plan = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1\n"
            "- **Agent 1 — Workstream A: record** — IMPL-1 — files: none — complexity: S — reasoning: standard\n\n"
            "### IMPL-1: Record-only card\n\n#### Context\nRecord-only.\n\n"
            "#### Scope\n- Files: none\n- New files: none\n"
        )
        no_op = evidence.capture(
            self.root, self.base, agent="Agent 1", runtime="codex", record=self.native()
        )
        result = evidence.generate_round(self.root, plan, 1, [no_op], self.base)
        self.assertEqual(result["receipts"][0]["collector_status"], "no-op")

        (self.root / "rogue.py").write_text("unexpected\n")
        changed_head = self.commit("record-only violation")
        changed = evidence.capture(
            self.root,
            self.base,
            agent="Agent 1",
            runtime="codex",
            record=self.native("worker:changed"),
        )
        with self.assertRaisesRegex(
            evidence.OwnershipRefusal, "outside guide ownership"
        ):
            evidence.generate_round(self.root, plan, 1, [changed], changed_head)


BOUNDARY = ".plumbrule/full-gate-boundary.json"
STALE_GATE = "grep -qx bound=18 docs/cycle-state/budget.md\n"
RECEIPTED_REPORT = "docs/impl-guides/x-impl-report-20261013-1200.md"
# One committed blob per lifecycle staged role, each one the planner classifies to that
# role: a receipt's recorded role must hold for the blob it names.
ROLE_BLOBS = {
    "source": (
        "docs/audits/review-20261013-1200.md",
        "# Review\n\n## Findings\n| ID | Severity | Problem |\n|---|---|---|\n"
        "| CR-01 | medium | fixture |\n",
    ),
    "guide-goal-plan": (
        "docs/impl-guides/x-impl-guide-20261013-1200.md",
        "# Guide\n\n### IMPL-01: First\n**Source:** `docs/audits/review.md#CR-01`\n",
    ),
    "implementation": (
        RECEIPTED_REPORT,
        "# Implementation\n\n## Card results\n| Card | Outcome | Evidence |\n"
        "|---|---|---|\n| `docs/impl-guides/guide.md#IMPL-01` | implemented | abc123 |\n",
    ),
    "verification": (
        "docs/impl-guides/x-impl-guide-20261013-1200-verify-report-20261013-1300.md",
        "# Verification\n\n## Card verification\n| Card | Outcome | Evidence |\n"
        "|---|---|---|\n| `docs/impl-guides/guide.md#IMPL-01` | verified | test |\n",
    ),
    "outcome-decision-merge": (
        "docs/audits/operator-decisions-20261013-1200.md",
        "# Decision\n\n## Finding decisions\n"
        "| Finding | Decision | Confirmed by | Reason | Revisit when |\n"
        "|---|---|---|---|---|\n"
        "| `docs/audits/review.md#CR-01` | rejected | operator | no | trigger |\n",
    ),
}
REPORT_TEXT = ROLE_BLOBS["implementation"][1]


def boundary(*unread: str, reason: str = "check.sh never reads them") -> str:
    """A well-formed committed full-gate boundary naming ``unread``."""
    return json.dumps(
        {
            "schema": "plumbrule-full-gate-boundary-v1",
            "unread": list(unread),
            "reason": reason,
        }
    )


def boundary_v2(
    *unread: str,
    receipt_roles: Sequence[str] = (),
    reason: str = "check.sh never reads them",
) -> str:
    """A well-formed v2 boundary: ``unread`` prefixes and the roles whose receipts it admits."""
    declaration: dict[str, Any] = {
        "schema": "plumbrule-full-gate-boundary-v2",
        "reason": reason,
    }
    if unread:
        declaration["unread"] = list(unread)
    if receipt_roles:
        declaration["receipt_roles"] = list(receipt_roles)
    return json.dumps(declaration)


def raw(declaration: object) -> bytes:
    """A declaration's committed bytes: JSON for a mapping, as given otherwise."""
    if isinstance(declaration, bytes):
        return declaration
    if isinstance(declaration, str):
        return declaration.encode()
    return json.dumps(declaration).encode()


class FullGateReuseTests(unittest.TestCase):
    """T3B: the orchestrator's whole-tree run is reused only when no gate input
    differs between the two committed trees. Every changed tracked path is a gate
    input; a lifecycle document is exempt only under a declaration the target
    gate's owner committed, unchanged since the run."""

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "fixture")
        self.measured = self.commit({"src/app.py": "x = 1\n", "check.sh": "true\n"})

    def git(self, *args: str) -> str:
        return evidence.git(self.root, *args).decode().strip()

    def commit(self, files: dict[str, str]) -> str:
        for path, text in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "step")
        return self.git("rev-parse", "HEAD")

    def restart(self) -> None:
        """Return to the first commit, so one failed case never feeds the next."""
        self.git("reset", "-q", "--hard", self.measured)
        self.git("clean", "-qfdx")

    def declare_receipt_roles(self, *roles: str) -> None:
        """The gate's owner commits a v2 boundary admitting ``roles``; the run is measured on it."""
        self.measured = self.commit({BOUNDARY: boundary_v2(receipt_roles=roles)})

    def receipted_commit(
        self,
        files: dict[str, str],
        *,
        gates: tuple[str, ...] | None = None,
        role: str = "implementation",
        rows_edit: Callable[[list[tuple[str, str, str, str]]], Any] = list,
        receipt_edit: Callable[[dict[str, Any]], Any] = dict,
    ) -> str:
        """A commit shaped like ``lifecycle_gate_dispatch.py --then-commit``'s.

        The staged files, then the trailer ``evidence.staged_gate_receipt`` builds from
        the index's own (path, change, blob, role) rows; the two hooks forge it.
        """
        for path, text in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        self.git("add", "-A")
        rows = []
        for line in self.git(
            "diff", "--cached", "--no-renames", "--no-abbrev", "--raw"
        ).splitlines():
            meta, path = line.split("\t")
            change = meta.split()[-1]
            rows.append((path, change, "" if change == "D" else meta.split()[3], role))
        if gates is None:
            gates = self.full_gates(RECEIPTED_REPORT, "implementation")
        receipt = receipt_edit(
            json.loads(evidence.staged_gate_receipt(gates, rows_edit(rows)))
        )
        trailer = f"{evidence.STAGED_GATE_RECEIPT_TRAILER}: {json.dumps(receipt, separators=(',', ':'))}"
        self.git("commit", "-qm", "step", "--trailer", trailer)
        return self.git("rev-parse", "HEAD")

    def run_cli(self, *args: str) -> tuple[int, dict]:
        with redirect_stdout(io.StringIO()) as output:
            status = evidence.main(["gate-reuse", "--root", str(self.root), *args])
        return status, json.loads(output.getvalue())

    def gate_exit(self, commit: str) -> int:
        """The target gate's own exit status, run over ``commit``'s committed tree.

        Independent of the reuse reader: the tree is archived from Git, extracted
        into a fresh directory and `sh check.sh` runs there.
        """
        archive = subprocess.run(
            ["git", "-C", str(self.root), "archive", "--format=tar", commit],
            capture_output=True,
            check=True,
        ).stdout
        with tempfile.TemporaryDirectory() as checkout:
            with tarfile.open(fileobj=io.BytesIO(archive)) as bundle:
                bundle.extractall(checkout, filter="data")
            return subprocess.run(
                ["sh", "check.sh"], cwd=checkout, capture_output=True, check=False
            ).returncode

    def stale_pass(self) -> tuple[str, str]:
        """R passes a gate reading a lifecycle document; head changes only it."""
        measured = self.commit(
            {"check.sh": STALE_GATE, "docs/cycle-state/budget.md": "bound=18\n"}
        )
        head = self.commit({"docs/cycle-state/budget.md": "bound=19\n"})
        return measured, head

    def assert_refused_for(self, result: dict, path: str) -> None:
        self.assertFalse(result["reusable"])
        self.assertIn(path, result["changed_gate_inputs"])
        self.assertTrue(
            any(path in reason for reason in result["reasons"]), result["reasons"]
        )

    def test_a_stale_pass_over_a_read_lifecycle_document_is_never_reused(
        self,
    ) -> None:
        measured, head = self.stale_pass()
        # The actual gate, read apart from the reader under test, changed verdict.
        self.assertEqual((0, 1), (self.gate_exit(measured), self.gate_exit(head)))
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(1, status)
        self.assertEqual("full-gate-reuse-v2", result["schema"])
        self.assert_refused_for(result, "docs/cycle-state/budget.md")
        self.assertEqual(
            [
                "gate input changed: docs/cycle-state/budget.md (no committed "
                f"boundary {BOUNDARY} declares it unread)"
            ],
            result["reasons"],
        )
        self.assertEqual([], result["changed_declared_unread"])
        self.assertEqual(
            {
                "path": BOUNDARY,
                "declared": False,
                "unread": [],
                "receipt_roles": [],
                "error": None,
            },
            result["boundary"],
        )
        self.assertEqual("committed trees", result["compares"])
        self.assertEqual(
            ["command", "runtime", "tool versions", "environment"],
            result["not_checked"],
        )
        # The public script, as a real subprocess, reaches the same refusal.
        process = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "round_evidence.py"),
                "gate-reuse",
                "--root",
                str(self.root),
                "--measured",
                measured,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(1, process.returncode, process.stderr)
        self.assertEqual(result, json.loads(process.stdout))

    def test_a_justified_harmless_document_keeps_the_run_current(self) -> None:
        measured = self.commit({BOUNDARY: boundary("docs/impl-guides/")})
        report = "docs/impl-guides/report.md"
        head = self.commit({report: "# report\n"})
        self.assertEqual((0, 0), (self.gate_exit(measured), self.gate_exit(head)))
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(0, status)
        self.assertTrue(result["reusable"])
        self.assertEqual([], result["changed_gate_inputs"])
        self.assertEqual([report], result["changed_declared_unread"])
        self.assertEqual(
            {
                "path": BOUNDARY,
                "declared": True,
                "unread": ["docs/impl-guides/"],
                "receipt_roles": [],
                "error": None,
            },
            result["boundary"],
        )
        self.assertEqual([], result["reasons"])

    def test_an_undeclared_lifecycle_document_is_an_unknown_dependency(
        self,
    ) -> None:
        for path in (
            "docs/audits/a.md",
            "docs/impl-guides/report.md",
            "docs/plumbrule/x.md",
            "docs/cycle-state/budget.md",
        ):
            with self.subTest(path=path):
                self.restart()
                self.commit({path: f"changed {path}\n"})
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(1, status)
                self.assertEqual([path], result["changed_gate_inputs"])
                self.assertEqual([], result["changed_declared_unread"])
                self.assertEqual(
                    [
                        f"gate input changed: {path} (no committed boundary "
                        f"{BOUNDARY} declares it unread)"
                    ],
                    result["reasons"],
                )

    def test_tree_only_reuse_cannot_see_what_the_gate_reads(
        self,
    ) -> None:
        measured = self.commit(
            {
                "check.sh": STALE_GATE,
                "docs/cycle-state/budget.md": "bound=18\n",
                BOUNDARY: boundary("docs/cycle-state/"),
            }
        )
        head = self.commit({"docs/cycle-state/budget.md": "bound=19\n"})
        self.assertEqual((0, 1), (self.gate_exit(measured), self.gate_exit(head)))
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(0, status)
        self.assertEqual(
            ["docs/cycle-state/budget.md"], result["changed_declared_unread"]
        )

    def test_an_untracked_declaration_is_never_read(self) -> None:
        # The boundary is the committed blob at head; a well-formed file that
        # exists only on disk would otherwise admit the stale PASS it names.
        measured, head = self.stale_pass()
        (self.root / BOUNDARY).parent.mkdir(parents=True, exist_ok=True)
        (self.root / BOUNDARY).write_text(boundary("docs/cycle-state/"))
        self.assertEqual(
            f"?? {BOUNDARY.split('/')[0]}/", self.git("status", "--porcelain")
        )
        status, result = self.run_cli("--measured", measured, "--head", head)
        self.assertEqual(1, status)
        self.assertFalse(result["reusable"])
        self.assertEqual(
            {
                "path": BOUNDARY,
                "declared": False,
                "unread": [],
                "receipt_roles": [],
                "error": None,
            },
            result["boundary"],
        )
        self.assert_refused_for(result, "docs/cycle-state/budget.md")
        self.assertEqual([], result["changed_declared_unread"])

    def test_the_boundary_is_read_at_the_compared_head_not_at_checkout_head(
        self,
    ) -> None:
        # Preflight compares against the report's verified commit, often an
        # ancestor of HEAD. A declaration committed only after that commit is not
        # the boundary the compared tree carried, so it exempts nothing there.
        measured, head = self.stale_pass()
        later = self.commit({BOUNDARY: boundary("docs/cycle-state/")})
        self.assertNotEqual(head, later)
        self.assertEqual((0, 1), (self.gate_exit(measured), self.gate_exit(head)))
        status, result = self.run_cli("--measured", measured, "--head", head)
        self.assertEqual(1, status)
        self.assertFalse(result["reusable"])
        self.assertFalse(result["boundary"]["declared"])
        self.assert_refused_for(result, "docs/cycle-state/budget.md")

    def test_only_the_committed_declaration_is_read(self) -> None:
        # A harmless committed boundary, widened on disk (and in the index) but
        # never committed: only the committed content exempts anything.
        measured = self.commit(
            {
                "check.sh": STALE_GATE,
                "docs/cycle-state/budget.md": "bound=18\n",
                BOUNDARY: boundary("docs/impl-guides/"),
            }
        )
        head = self.commit({"docs/cycle-state/budget.md": "bound=19\n"})
        widened = boundary("docs/impl-guides/", "docs/cycle-state/")
        for stage in (False, True):
            with self.subTest(staged=stage):
                (self.root / BOUNDARY).write_text(widened)
                if stage:
                    self.git("add", BOUNDARY)
                self.assertIn(BOUNDARY, self.git("status", "--porcelain"))
                status, result = self.run_cli("--measured", measured, "--head", head)
                self.assertEqual(1, status)
                self.assertEqual(
                    {
                        "path": BOUNDARY,
                        "declared": True,
                        "unread": ["docs/impl-guides/"],
                        "receipt_roles": [],
                        "error": None,
                    },
                    result["boundary"],
                )
                self.assertEqual(
                    ["docs/cycle-state/budget.md"], result["changed_gate_inputs"]
                )
                self.assertEqual([], result["changed_declared_unread"])
                self.git("reset", "-q", "--hard", head)

    def test_a_changed_declaration_is_itself_a_gate_input(self) -> None:
        report = "docs/impl-guides/report.md"
        declared = boundary("docs/impl-guides/")
        cases = {
            "added": ({}, {BOUNDARY: declared, report: "r\n"}),
            "changed": (
                {BOUNDARY: declared},
                {BOUNDARY: boundary("docs/impl-guides/", reason="reworded")},
            ),
            "removed": ({BOUNDARY: declared}, {report: "r\n"}),
        }
        for case, (before, after) in cases.items():
            with self.subTest(case=case):
                self.restart()
                measured = self.commit(before) if before else self.measured
                if case == "removed":
                    (self.root / BOUNDARY).unlink()
                head = self.commit(after)
                status, result = self.run_cli("--measured", measured, "--head", head)
                self.assertEqual(1, status)
                self.assert_refused_for(result, BOUNDARY)
                self.assertIn(
                    f"gate input changed: {BOUNDARY} (the committed full-gate "
                    "boundary is always a gate input)",
                    result["reasons"],
                )

    def test_a_malformed_declaration_exempts_nothing_and_is_named(self) -> None:
        valid = json.loads(boundary("docs/impl-guides/"))
        malformed = {
            "bad JSON": "{not json",
            "not an object": "[]",
            "wrong schema": {**valid, "schema": "plumbrule-full-gate-boundary-v3"},
            "v1 with receipt_roles": {**valid, "receipt_roles": ["source"]},
            "extra key": {**valid, "paths": []},
            "missing key": {"schema": valid["schema"], "unread": valid["unread"]},
            "empty unread": {**valid, "unread": []},
            "unread not a list": {**valid, "unread": "docs/impl-guides/"},
            "outside the lifecycle roots": {**valid, "unread": ["docs/reference/"]},
            "its own directory": {**valid, "unread": [".plumbrule/"]},
            "dot-dot": {**valid, "unread": ["docs/impl-guides/../../src/"]},
            "absolute": {**valid, "unread": ["/docs/impl-guides/"]},
            # In-root, so only the guard each case names can reject it. A
            # one-character last component would also fail the empty-component
            # check once the trailing "/" is dropped, so this one has several.
            "backslash": {**valid, "unread": ["docs/impl-guides/a\\b/"]},
            "no trailing slash": {**valid, "unread": ["docs/impl-guides/report"]},
            "empty component": {**valid, "unread": ["docs/impl-guides//x/"]},
            "empty reason": {**valid, "reason": " "},
            "reason not a string": {**valid, "reason": ["x"]},
            "duplicate prefix": {**valid, "unread": ["docs/impl-guides/"] * 2},
            "duplicate key": boundary("docs/impl-guides/")[:-1]
            + ', "reason": "again"}',
            "not UTF-8": b"\xff",
        }
        report = "docs/impl-guides/report.md"
        for case, declaration in malformed.items():
            with self.subTest(case=case):
                self.restart()
                path = self.root / BOUNDARY
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw(declaration))
                measured = self.commit({})
                self.commit({report: "r\n"})
                status, result = self.run_cli("--measured", measured)
                self.assertEqual(1, status)
                self.assertEqual([report], result["changed_gate_inputs"])
                self.assertEqual([], result["changed_declared_unread"])
                self.assertFalse(result["boundary"]["declared"])
                self.assertEqual([], result["boundary"]["unread"])
                self.assertIsInstance(result["boundary"]["error"], str)
                self.assertIn(
                    f"boundary {BOUNDARY} is malformed and exempts nothing: "
                    f"{result['boundary']['error']}",
                    result["reasons"],
                )

    def test_a_malformed_v2_declaration_exempts_nothing_and_is_named(self) -> None:
        valid = json.loads(
            boundary_v2("docs/impl-guides/", receipt_roles=["implementation"])
        )
        malformed = {
            "declares neither list": {"schema": valid["schema"], "reason": "r"},
            "both lists empty": {**valid, "unread": [], "receipt_roles": []},
            "missing reason": {k: v for k, v in valid.items() if k != "reason"},
            "extra key": {**valid, "paths": []},
            "unread not a list": {**valid, "unread": "docs/impl-guides/"},
            "unread outside the lifecycle roots": {**valid, "unread": ["src/"]},
            "duplicate prefix": {**valid, "unread": ["docs/impl-guides/"] * 2},
            "receipt_roles not a list": {**valid, "receipt_roles": "implementation"},
            "role not a string": {**valid, "receipt_roles": [1]},
            "unknown role": {**valid, "receipt_roles": ["bogus"]},
            "duplicate role": {
                **valid,
                "receipt_roles": ["implementation", "implementation"],
            },
            "empty reason": {**valid, "reason": " "},
        }
        # A non-lifecycle role names a path no lifecycle reader owns: never listable.
        for role in ("documentation", "retained-evidence", "executable", "unknown"):
            malformed[f"non-lifecycle role {role}"] = {**valid, "receipt_roles": [role]}
        for case, declaration in malformed.items():
            with self.subTest(case=case):
                self.restart()
                measured = self.commit({BOUNDARY: json.dumps(declaration)})
                self.receipted_commit({RECEIPTED_REPORT: REPORT_TEXT})
                status, result = self.run_cli("--measured", measured)
                self.assertEqual(1, status)
                self.assertEqual([RECEIPTED_REPORT], result["changed_gate_inputs"])
                self.assertEqual([], result["changed_receipted"])
                self.assertEqual(
                    {
                        "path": BOUNDARY,
                        "declared": False,
                        "unread": [],
                        "receipt_roles": [],
                        "error": result["boundary"]["error"],
                    },
                    result["boundary"],
                )
                self.assertIsInstance(result["boundary"]["error"], str)

    def test_a_declaration_not_committed_as_a_regular_file_exempts_nothing(
        self,
    ) -> None:
        # A symbolic link's blob is its target text; read as the declaration it
        # would admit a boundary no regular file in the tree ever stated.
        (self.root / BOUNDARY).parent.mkdir(parents=True)
        os.symlink(boundary("docs/impl-guides/"), self.root / BOUNDARY)
        measured = self.commit({})
        self.commit({"docs/impl-guides/report.md": "r\n"})
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(1, status)
        self.assertIn("regular file", result["boundary"]["error"])

    def test_a_malformed_declaration_is_silent_when_no_lifecycle_path_changed(
        self,
    ) -> None:
        measured = self.commit({BOUNDARY: "{not json"})
        self.commit({"src/app.py": "x = 2\n"})
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(1, status)
        self.assertEqual(["gate input changed: src/app.py"], result["reasons"])
        self.assertIsInstance(result["boundary"]["error"], str)

    def test_the_toolkit_s_own_repository_reruns_after_lifecycle_publication(
        self,
    ) -> None:
        # Its whole-tree gate reads its lifecycle corpus, so its boundary declares no
        # `unread` prefix: only a receipted report leaves the inputs (OP-01), and a
        # publication without a receipt reruns like every undeclared repository.
        measured = self.commit(
            {BOUNDARY: boundary_v2(receipt_roles=CENSUS_REPORT_ROLES)}
        )
        self.commit({"docs/impl-guides/x-impl-report-20260924-1200.md": REPORT_TEXT})
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(1, status)
        self.assertNotIn("lifecycle_exempt", result)
        self.assertEqual(
            ["docs/impl-guides/x-impl-report-20260924-1200.md"],
            result["changed_gate_inputs"],
        )

    def test_a_staged_role_gate_commit_keeps_its_lifecycle_paths_out_of_the_gate_inputs(
        self,
    ) -> None:
        self.declare_receipt_roles("implementation")
        head = self.receipted_commit({RECEIPTED_REPORT: REPORT_TEXT})
        self.assertEqual((0, 0), (self.gate_exit(self.measured), self.gate_exit(head)))
        status, result = self.run_cli("--measured", self.measured)
        self.assertEqual(0, status)
        self.assertTrue(result["reusable"])
        self.assertEqual([], result["changed_gate_inputs"])
        self.assertEqual([RECEIPTED_REPORT], result["changed_receipted"])
        self.assertEqual([], result["changed_declared_unread"])
        self.assertEqual([], result["reasons"])
        # The path leaves the inputs by the owner's declaration, not by `unread`.
        self.assertEqual(["implementation"], result["boundary"]["receipt_roles"])
        self.assertEqual([], result["boundary"]["unread"])

    def test_a_lifecycle_commit_without_a_staged_role_gate_receipt_stays_a_gate_input(
        self,
    ) -> None:
        self.commit({RECEIPTED_REPORT: "# report\n"})
        status, result = self.run_cli("--measured", self.measured)
        self.assertEqual(1, status)
        self.assertEqual([RECEIPTED_REPORT], result["changed_gate_inputs"])
        self.assertEqual([], result["changed_receipted"])
        self.assertEqual(
            [
                f"gate input changed: {RECEIPTED_REPORT} (no committed boundary "
                f"{BOUNDARY} declares it unread)"
            ],
            result["reasons"],
        )

    def full_gates(self, path: str, role: str) -> tuple[str, ...]:
        """Every gate the planner selects for ``role``: a receipt that covers the role."""
        planner = evidence._staged_gate_planner()
        return tuple(
            gate.value
            for gate in planner._gates_for_path_role(path, planner.StagedRole(role))
        )

    def test_a_valid_receipt_with_no_declared_boundary_stays_a_gate_input(
        self,
    ) -> None:
        """A staged gate vouches only for the readers it ran, not for the target's gate.

        The target's own gate reads the document and changes verdict, as the verifier's
        counterexample did: the receipt re-derives from the commit and covers its role,
        and only the gate's owner can say the whole-tree gate never reads that path.
        """
        path = "docs/cycle-state/budget.md"
        measured = self.commit({"check.sh": STALE_GATE, path: "bound=18\n"})
        head = self.receipted_commit({path: "bound=19\n"})
        self.assertEqual((0, 1), (self.gate_exit(measured), self.gate_exit(head)))
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(1, status)
        self.assert_refused_for(result, path)
        self.assertEqual([path], result["changed_gate_inputs"])
        self.assertEqual([], result["changed_receipted"])
        self.assertEqual(
            [
                f"gate input changed: {path} (no committed boundary "
                f"{BOUNDARY} declares it unread)"
            ],
            result["reasons"],
        )

    def test_a_boundary_that_omits_the_path_s_role_keeps_it_a_gate_input(self) -> None:
        """IV-01: each case commits a blob of its own receipt role, so the boundary's
        role list is what refuses it, and the test fails when that list is ignored."""
        guide, text = ROLE_BLOBS["guide-goal-plan"]
        readme = "docs/cycle-state/evidence/README.md"
        every_lifecycle_role = boundary_v2(
            receipt_roles=evidence.LIFECYCLE_STAGED_ROLES
        )
        cases = {
            "another lifecycle role": (
                boundary_v2(receipt_roles=["source"]),
                guide,
                text,
                "guide-goal-plan",
            ),
            "a v1 boundary, which declares no receipt roles": (
                boundary("docs/audits/"),
                guide,
                text,
                "guide-goal-plan",
            ),
            "a v2 boundary with unread prefixes only": (
                boundary_v2("docs/audits/"),
                guide,
                text,
                "guide-goal-plan",
            ),
            # The verifier's second defect case: no boundary can list this role.
            "documentation under every lifecycle role": (
                every_lifecycle_role,
                readme,
                "# Evidence\n\nWhat this directory retains.\n",
                "documentation",
            ),
        }
        planner = evidence._staged_gate_planner()
        for label, (declaration, path, blob, role) in cases.items():
            with self.subTest(case=label):
                self.restart()
                measured = self.commit({BOUNDARY: declaration})
                (self.root / path).parent.mkdir(parents=True, exist_ok=True)
                (self.root / path).write_text(blob)
                self.git("add", "-A")
                planned = planner.derive_staged_gate_plan(self.root).evidence
                self.assertEqual([role], [row.role.value for row in planned])
                self.receipted_commit(
                    {path: blob}, gates=self.full_gates(path, role), role=role
                )
                status, result = self.run_cli("--measured", measured)
                self.assertEqual(1, status)
                self.assert_refused_for(result, path)
                self.assertEqual([path], result["changed_gate_inputs"])
                self.assertEqual([], result["changed_receipted"])
                self.assertTrue(result["boundary"]["declared"])

    def test_a_boundary_changed_since_the_run_admits_nothing(self) -> None:
        declared = boundary_v2(receipt_roles=["implementation"])
        cases: dict[str, tuple[str | None, str | None]] = {
            "added": (None, declared),
            "widened": (boundary_v2(receipt_roles=["verification"]), declared),
            "removed": (declared, None),
        }
        for case, (before, after) in cases.items():
            with self.subTest(case=case):
                self.restart()
                measured = self.commit({BOUNDARY: before}) if before else self.measured
                if after is None:
                    self.git("rm", "-q", BOUNDARY)
                    self.git("commit", "-qm", "step")
                else:
                    self.commit({BOUNDARY: after})
                self.receipted_commit({RECEIPTED_REPORT: REPORT_TEXT})
                status, result = self.run_cli("--measured", measured)
                self.assertEqual(1, status)
                self.assertFalse(result["reusable"])
                self.assertIn(BOUNDARY, result["changed_gate_inputs"])
                self.assertIn(
                    f"gate input changed: {BOUNDARY} (the committed full-gate "
                    "boundary is always a gate input)",
                    result["reasons"],
                )

    def test_a_v2_boundary_lists_unread_prefixes_and_receipt_roles_independently(
        self,
    ) -> None:
        unread, receipted = "docs/audits/a.md", RECEIPTED_REPORT
        cases = {
            "both": (
                boundary_v2("docs/audits/", receipt_roles=["implementation"]),
                ([], [unread], [receipted]),
            ),
            "receipt roles alone": (
                boundary_v2(receipt_roles=["implementation"]),
                ([unread], [], [receipted]),
            ),
            "unread alone": (
                boundary_v2("docs/audits/"),
                ([receipted], [unread], []),
            ),
        }
        for label, (declaration, expected) in cases.items():
            with self.subTest(case=label):
                self.restart()
                measured = self.commit({BOUNDARY: declaration})
                self.commit({unread: "# a\n"})
                self.receipted_commit({receipted: REPORT_TEXT})
                status, result = self.run_cli("--measured", measured)
                self.assertEqual(0 if not expected[0] else 1, status)
                self.assertEqual(
                    expected,
                    (
                        result["changed_gate_inputs"],
                        result["changed_declared_unread"],
                        result["changed_receipted"],
                    ),
                )

    def test_a_receipt_without_a_gate_its_role_selects_leaves_the_path_a_gate_input(
        self,
    ) -> None:
        """IV-01: a receipt vouches only for the readers it carries.

        A 234-byte implementation-report basename was `reusable: true` under a receipt
        that never ran the lightweight reader, whose corpus sweep is the one that rejects
        it. Each lifecycle role is checked with the reader dropped and with the role's
        full set, so the refusal is not a receipt that fails everything.
        """
        roles = evidence.LIFECYCLE_STAGED_ROLES
        self.assertEqual(set(roles), set(ROLE_BLOBS))
        self.declare_receipt_roles(*roles)
        for role in roles:
            path, text = ROLE_BLOBS[role]
            full = self.full_gates(path, role)
            self.assertIn("markdown-lightweight-reader", full, role)
            without = tuple(g for g in full if g != "markdown-lightweight-reader")
            with self.subTest(role=role, receipt="without the lightweight reader"):
                self.restart()
                self.receipted_commit({path: text}, gates=without, role=role)
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(1, status)
                self.assertFalse(result["reusable"])
                self.assertEqual([path], result["changed_gate_inputs"])
                self.assertEqual([], result["changed_receipted"])
            with self.subTest(role=role, receipt="with the role's full set"):
                self.restart()
                self.receipted_commit({path: text}, gates=full, role=role)
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(0, status)
                self.assertTrue(result["reusable"])
                self.assertEqual([], result["changed_gate_inputs"])
                self.assertEqual([path], result["changed_receipted"])

    def test_the_receipt_digest_is_stable_and_binds_every_path_blob_and_gate(
        self,
    ) -> None:
        gates = ("lossless", "markdown-report-reader")
        rows = [("docs/audits/a.md", "A", "1" * 40, "source")]
        digest = evidence.staged_gate_receipt_digest(gates, rows)
        self.assertEqual(digest, evidence.staged_gate_receipt_digest(gates, rows))
        two = [*rows, ("docs/audits/b.md", "A", "2" * 40, "source")]
        self.assertEqual(
            evidence.staged_gate_receipt_digest(gates, two),
            evidence.staged_gate_receipt_digest(gates, two[::-1]),
        )
        for label, changed in {
            "path": (gates, [("docs/audits/b.md", "A", "1" * 40, "source")]),
            "blob": (gates, [("docs/audits/a.md", "A", "2" * 40, "source")]),
            "change": (gates, [("docs/audits/a.md", "M", "1" * 40, "source")]),
            "role": (gates, [("docs/audits/a.md", "A", "1" * 40, "guide-goal-plan")]),
            "gate": (gates[:1], rows),
            "gate order": (gates[::-1], rows),
            "extra row": (
                gates,
                [*rows, ("docs/audits/b.md", "A", "2" * 40, "source")],
            ),
        }.items():
            with self.subTest(changed=label):
                self.assertNotEqual(
                    digest, evidence.staged_gate_receipt_digest(*changed)
                )

    def test_a_receipt_that_does_not_re_derive_from_its_commit_admits_nothing(
        self,
    ) -> None:
        second = (
            "docs/impl-guides/x-impl-guide-20261013-1200-impl-report-20261013-1300.md"
        )

        def digest_differs(receipt: dict[str, Any]) -> dict[str, Any]:
            return {**receipt, "digest": "0" * 64}

        def schema_differs(receipt: dict[str, Any]) -> dict[str, Any]:
            return {**receipt, "schema": "staged-gate-receipt-v0"}

        def extra_key(receipt: dict[str, Any]) -> dict[str, Any]:
            return {**receipt, "note": "x"}

        def empty_gates(receipt: dict[str, Any]) -> dict[str, Any]:
            return {**receipt, "gates": []}

        cases: dict[str, dict[str, Any]] = {
            "a digest the diff does not give": {"receipt_edit": digest_differs},
            "another schema": {"receipt_edit": schema_differs},
            "an extra key": {"receipt_edit": extra_key},
            "no gate": {"receipt_edit": empty_gates},
            "gates short of the role": {"gates": ("lossless",)},
            "a role the planner does not know": {"role": "not-a-role"},
            "fewer paths than the commit": {"rows_edit": lambda rows: rows[:1]},
            "other paths than the commit": {
                "rows_edit": lambda rows: [
                    ("docs/audits/elsewhere.md", *row[1:]) for row in rows
                ]
            },
        }
        self.declare_receipt_roles("implementation")
        for label, forged in cases.items():
            with self.subTest(forged=label):
                self.restart()
                self.receipted_commit(
                    {RECEIPTED_REPORT: REPORT_TEXT, second: REPORT_TEXT}, **forged
                )
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(1, status)
                self.assertEqual(
                    sorted([RECEIPTED_REPORT, second]), result["changed_gate_inputs"]
                )
                self.assertEqual([], result["changed_receipted"])

    def test_a_malformed_or_repeated_receipt_admits_nothing(self) -> None:
        self.declare_receipt_roles("implementation")
        for label, trailers in {
            "not JSON": ["Gate-Receipt: nope"],
            "a non-JSON constant": ["Gate-Receipt: NaN"],
            "a list": ["Gate-Receipt: []"],
            "none": [],
        }.items():
            with self.subTest(receipt=label):
                self.restart()
                self.commit({RECEIPTED_REPORT: REPORT_TEXT})
                self.git("commit", "--amend", "-qm", "\n".join(["step", "", *trailers]))
                self.assertEqual(
                    [RECEIPTED_REPORT],
                    self.run_cli("--measured", self.measured)[1]["changed_gate_inputs"],
                )
        self.restart()
        self.receipted_commit({RECEIPTED_REPORT: REPORT_TEXT})
        message = self.git("log", "-1", "--format=%B")
        self.git("commit", "--amend", "-qm", f"{message}\n{message.splitlines()[-1]}")
        self.assertEqual(
            [RECEIPTED_REPORT],
            self.run_cli("--measured", self.measured)[1]["changed_gate_inputs"],
        )

    def test_a_receipted_commit_that_also_changes_code_admits_nothing(self) -> None:
        self.declare_receipt_roles("implementation")
        self.receipted_commit({RECEIPTED_REPORT: REPORT_TEXT, "src/app.py": "x = 2\n"})
        status, result = self.run_cli("--measured", self.measured)
        self.assertEqual(1, status)
        self.assertEqual(
            sorted([RECEIPTED_REPORT, "src/app.py"]), result["changed_gate_inputs"]
        )
        self.assertEqual([], result["changed_receipted"])

    def test_a_later_unreceipted_commit_on_a_receipted_path_makes_it_a_gate_input(
        self,
    ) -> None:
        self.declare_receipt_roles("implementation")
        self.receipted_commit({RECEIPTED_REPORT: REPORT_TEXT})
        self.commit({RECEIPTED_REPORT: f"{REPORT_TEXT}\nhand edit\n"})
        status, result = self.run_cli("--measured", self.measured)
        self.assertEqual(1, status)
        self.assertEqual([RECEIPTED_REPORT], result["changed_gate_inputs"])
        self.assertEqual([], result["changed_receipted"])

    def test_a_merge_or_a_parentless_commit_in_the_range_admits_nothing(self) -> None:
        self.declare_receipt_roles("implementation")
        base = self.git("branch", "--show-current")
        self.git("checkout", "-q", "-b", "side")
        self.receipted_commit({RECEIPTED_REPORT: REPORT_TEXT})
        self.git("checkout", "-q", base)
        self.git("merge", "-q", "--no-ff", "-m", "merge", "side")
        status, result = self.run_cli("--measured", self.measured)
        self.assertEqual(1, status)
        self.assertEqual([RECEIPTED_REPORT], result["changed_gate_inputs"])
        self.restart()
        self.git("checkout", "-q", "--orphan", "other")
        self.git("rm", "-rfq", ".")
        self.receipted_commit({"docs/impl-guides/other.md": REPORT_TEXT})
        self.git("checkout", "-q", base)
        self.git(
            "merge", "-q", "--allow-unrelated-histories", "--no-ff", "-m", "m", "other"
        )
        self.assertEqual(
            ["docs/impl-guides/other.md"],
            self.run_cli("--measured", self.measured)[1]["changed_gate_inputs"],
        )

    def test_a_deletion_admits_nothing_under_any_receipt(self) -> None:
        """A deleted lifecycle path leaves no blob to classify, so no role it is
        receipted under can be shown to hold — the planner's own `unknown` included."""
        self.declare_receipt_roles(*evidence.LIFECYCLE_STAGED_ROLES)
        measured = self.commit({RECEIPTED_REPORT: REPORT_TEXT})
        markdown_readers = self.full_gates(RECEIPTED_REPORT, "documentation")
        for role in ("implementation", "documentation", "unknown"):
            with self.subTest(receipted_role=role):
                self.git("reset", "-q", "--hard", measured)
                self.git("rm", "-q", RECEIPTED_REPORT)
                self.receipted_commit({}, gates=markdown_readers, role=role)
                status, result = self.run_cli("--measured", measured)
                self.assertEqual(
                    (1, [RECEIPTED_REPORT], []),
                    (
                        status,
                        result["changed_gate_inputs"],
                        result["changed_receipted"],
                    ),
                )
        self.git("reset", "-q", "--hard", measured)
        self.git("rm", "-q", RECEIPTED_REPORT)
        self.git("commit", "-qm", "step")
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(
            (1, [RECEIPTED_REPORT]), (status, result["changed_gate_inputs"])
        )

    def test_a_receipt_that_relabels_its_blob_admits_nothing(self) -> None:
        """Every role the receipt records is read back from the committed blob, so a
        guide or a verification receipted as an implementation report stays a gate
        input, while a real implementation report under the same receipt leaves."""
        self.declare_receipt_roles("implementation")
        gates = self.full_gates(RECEIPTED_REPORT, "implementation")
        for label, (text, admitted) in {
            "a guide": (ROLE_BLOBS["guide-goal-plan"][1], False),
            "a verification report": (ROLE_BLOBS["verification"][1], False),
            "a source report": (ROLE_BLOBS["source"][1], False),
            "text no reader classifies": ("# report\n", False),
            "an implementation report": (REPORT_TEXT, True),
        }.items():
            with self.subTest(blob=label):
                self.restart()
                self.receipted_commit({RECEIPTED_REPORT: text}, gates=gates)
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(
                    (0, [RECEIPTED_REPORT]) if admitted else (1, []),
                    (status, result["changed_receipted"]),
                )

    def test_this_repository_s_boundary_admits_report_receipts_and_no_other_role(
        self,
    ) -> None:
        """OP-01 step 8: under the boundary this repository commits, a receipted report
        leaves the gate inputs and a guide, source, decision, documentation or
        evidence path stays one, whatever receipt it carries."""
        declaration = (ROOT / BOUNDARY).read_text(encoding="utf-8")
        documentation = ("docs/cycle-state/evidence/README.md", "# Evidence\n")
        evidence_path = ("docs/cycle-state/evidence/round-1/reading.json", "{}\n")
        cases = {
            **{
                role: (*ROLE_BLOBS[role], role in CENSUS_REPORT_ROLES)
                for role in ROLE_BLOBS
            },
            "documentation": (*documentation, False),
            "retained-evidence": (*evidence_path, False),
        }
        for role, (path, text, admitted) in cases.items():
            with self.subTest(role=role):
                self.restart()
                measured = self.commit({BOUNDARY: declaration})
                self.receipted_commit(
                    {path: text}, gates=self.full_gates(path, role), role=role
                )
                status, result = self.run_cli("--measured", measured)
                self.assertEqual(
                    (0, [path], []) if admitted else (1, [], [path]),
                    (
                        status,
                        result["changed_receipted"],
                        result["changed_gate_inputs"],
                    ),
                )

    def test_a_report_receipt_made_before_the_goal_reader_joined_admits_nothing(
        self,
    ) -> None:
        """A receipt written while the report roles still omitted the goal reader
        covers no gate set either role now selects."""
        self.declare_receipt_roles(*CENSUS_REPORT_ROLES)
        for role in CENSUS_REPORT_ROLES:
            path, text = ROLE_BLOBS[role]
            full = self.full_gates(path, role)
            self.assertIn("markdown-goal-reader", full)
            with self.subTest(role=role):
                self.restart()
                self.receipted_commit(
                    {path: text},
                    gates=tuple(g for g in full if g != "markdown-goal-reader"),
                    role=role,
                )
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual((1, [path]), (status, result["changed_gate_inputs"]))

    def test_the_measured_commit_itself_is_reusable(self) -> None:
        status, result = self.run_cli("--measured", self.measured[:7])
        self.assertEqual(0, status)
        self.assertEqual("full-gate-reuse-v2", result["schema"])
        self.assertTrue(result["reusable"])
        self.assertEqual(
            (self.measured, self.measured), (result["measured"], result["head"])
        )

    def test_lifecycle_only_publication_keeps_the_run_current(self) -> None:
        measured = self.commit(
            {BOUNDARY: boundary("docs/impl-guides/", "docs/cycle-state/evidence/")}
        )
        report = "docs/impl-guides/x-impl-report-20260924-1200.md"
        log = "docs/cycle-state/evidence/round-1/log.txt"
        head = self.commit({report: "# report\n", log: "ok\n"})
        status, result = self.run_cli("--measured", measured, "--head", head)
        self.assertEqual(0, status)
        self.assertEqual([], result["changed_gate_inputs"])
        self.assertEqual(sorted([log, report]), result["changed_declared_unread"])
        # A lifecycle path outside every declared prefix is still a gate input.
        ledger = "docs/cycle-state/ledger.md"
        self.commit({ledger: "iter 1\n"})
        status, result = self.run_cli("--measured", measured)
        self.assertEqual(1, status)
        self.assertEqual([ledger], result["changed_gate_inputs"])

    def test_a_declared_directory_never_exempts_its_sibling_prefix(self) -> None:
        measured = self.commit({BOUNDARY: boundary("docs/cycle-state/evidence/")})
        sibling = "docs/cycle-state/evidence-budget.md"
        head = self.commit({sibling: "bound=19\n"})
        status, result = self.run_cli("--measured", measured, "--head", head)
        self.assertEqual(1, status)
        self.assertTrue(result["boundary"]["declared"])
        self.assertEqual([sibling], result["changed_gate_inputs"])
        self.assertEqual([], result["changed_declared_unread"])
        self.assertEqual(
            [
                f"gate input changed: {sibling} (no committed boundary "
                f"{BOUNDARY} declares it unread)"
            ],
            result["reasons"],
        )

    def test_every_other_tracked_path_is_a_gate_input(self) -> None:
        for path in (
            "src/app.py",
            "tests/test_app.py",
            "check.sh",
            "pyproject.toml",
            "requirements-dev.lock",
            "acceptance/probe.py",
            "docs/reference/design/spec.md",
            "README.md",
            "docs/diagnostics/x.md",
        ):
            with self.subTest(path=path):
                self.commit({path: f"changed {path}\n"})
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(1, status)
                self.assertFalse(result["reusable"])
                self.assertEqual([path], result["changed_gate_inputs"])
                self.assertEqual([f"gate input changed: {path}"], result["reasons"])
                self.git("reset", "-q", "--hard", self.measured)

    def test_an_unread_prefix_never_exempts_code_symlinks_or_executable_documents(
        self,
    ) -> None:
        self.measured = self.commit({BOUNDARY: boundary("docs/plumbrule/")})
        for path, mode in (
            ("docs/plumbrule/conftest.py", "code"),
            ("docs/plumbrule/linked.md", "symlink"),
            ("docs/plumbrule/script.md", "executable"),
        ):
            with self.subTest(mode=mode):
                self.restart()
                file = self.root / path
                file.parent.mkdir(parents=True, exist_ok=True)
                if mode == "symlink":
                    file.symlink_to("../../src/app.py")
                else:
                    file.write_text("x = 2\n")
                    if mode == "executable":
                        file.chmod(0o755)
                added = self.commit({})
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(1, status)
                self.assert_refused_for(result, path)
                file.unlink()
                self.commit({path: "# Ordinary document\n"})
                status, result = self.run_cli("--measured", added)
                self.assertEqual(1, status)
                self.assert_refused_for(result, path)
                if mode != "code":
                    self.git("reset", "-q", "--hard", added)
                    self.git("rm", "-q", path)
                    self.commit({})
                    status, result = self.run_cli("--measured", added)
                    self.assertEqual(1, status)
                    self.assert_refused_for(result, path)

    def test_a_receipt_cannot_exempt_code_shaped_like_a_report_or_executable_markdown(
        self,
    ) -> None:
        self.declare_receipt_roles("implementation")
        for path, executable in (
            ("docs/plumbrule/conftest.py", False),
            (RECEIPTED_REPORT, True),
        ):
            with self.subTest(path=path):
                self.restart()
                file = self.root / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(REPORT_TEXT)
                if executable:
                    file.chmod(0o755)
                self.receipted_commit({})
                status, result = self.run_cli("--measured", self.measured)
                self.assertEqual(1, status)
                self.assert_refused_for(result, path)

    @unittest.skipUnless(
        sys.platform == "darwin", "APFS alone moves an atime by itself"
    )
    def test_a_read_does_not_invalidate_an_independently_receipted_report(self) -> None:
        document = "docs/impl-guides/budget.md"
        measured = self.commit(
            {
                BOUNDARY: boundary_v2(
                    "docs/impl-guides/", receipt_roles=["implementation"]
                ),
                document: "bound=18\n",
                "check.sh": f"grep -qx bound=18 '{document}'\n",
            }
        )
        with tempfile.TemporaryDirectory() as outside:
            record = evidence.full_gate_run(
                self.root,
                ["full regression"],
                ["sh", "check.sh"],
                log=Path(outside) / "run.log",
            )
        self.assertEqual([document], record["unread_reads"])
        self.receipted_commit(
            {RECEIPTED_REPORT: f"{REPORT_TEXT}\n{full_gate_section(record)}"}
        )
        status, result = self.run_cli(
            "--measured",
            measured,
            "--implementation-report",
            RECEIPTED_REPORT,
            "--gate",
            "full regression",
            "--command",
            "sh check.sh",
        )
        self.assertEqual(0, status, result["reasons"])

    def test_a_measured_commit_off_the_head_line_is_never_reusable(self) -> None:
        self.git("checkout", "-q", "-b", "side")
        side = self.commit({"docs/impl-guides/r.md": "side\n"})
        self.git("checkout", "-q", "-")
        self.commit({"docs/audits/a.md": "main\n"})
        status, result = self.run_cli("--measured", side)
        self.assertEqual(1, status)
        self.assertIn("is not an ancestor of head", result["reasons"][0])

    def test_an_unknown_commit_is_never_reusable(self) -> None:
        status, result = self.run_cli("--measured", "0" * 40)
        self.assertEqual(1, status)
        self.assertFalse(result["reusable"])
        self.assertEqual(
            [f"measured {'0' * 40!r} does not resolve to a commit"], result["reasons"]
        )


# --- OP-01: the receipt-role census ---------------------------------------------------
#
# `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-01`: this
# repository's boundary lists the report roles in `receipt_roles`, so a receipted
# implementation or verification report commit leaves the full gate's inputs. That is
# sound only while every whole-tree test that can read a report path either runs in a
# staged gate both report roles select, under a scope whose narrowed verdict is its
# whole-tree one, or cannot change its verdict for a new path.
#
# The census reads every module `tools/concurrent_test_run.py` discovers by AST, never
# importing it, and follows each test into the helpers it calls with their arguments
# bound: test helpers anywhere under `tests/`, toolkit code only where the test hands
# it a live path. A live read of report paths takes one of the four shapes OP-01 names:
# a direct read of a fixed path, a glob or tracked-path pattern reaching a report name
# under a lifecycle root, a report-corpus helper performing either, or a lifecycle
# reader handed the live repository root (toolkit code entered that way, or a toolkit
# script started with it). A path is live when it starts at this checkout
# (`Path(__file__).resolve().parents[1]`, `Path.cwd()`, a relative `Path("docs/…")`);
# a fixture root is unknown, and unknown is never live.
#
# Each reader is classified: staged in a gate both report roles select, a fixed
# committed path, or one of `RECEIPT_ROLE_EXEMPTIONS` with its named reason. Anything
# else is unclassified and reddens the pin by name. The reading is static, a
# vocabulary rather than a proof, so the planted-reader test plants one reader of each
# shape as its negative control.
CENSUS_REPORT_ROLES = ("implementation", "verification")
CENSUS_SAMPLE_REPORTS = tuple(
    f"{root}sample-impl-guide-20990101-0000-{kind}-report-20990101-0001.md"
    for root in (identity("docs/impl-guides/"), "docs/plumbrule/impl-guides/")
    for kind in ("impl", "verify")
)
CENSUS_LIFECYCLE_DIRECTORIES = tuple(
    root.rstrip("/") for root in evidence.LIFECYCLE_ROOTS
)
CENSUS_GIT_LISTINGS = frozenset(
    {"ls-files", "ls-tree", "log", "diff", "diff-tree", "grep", "whatchanged"}
)
CENSUS_PINNED_REVISION = re.compile(r"^[0-9a-f]{7,40}$")
CENSUS_SCOPES = {
    "STAGED_ARTIFACT_SCOPE": "staged-artifact",
    "WHOLE_TREE_SCOPE": "whole-tree",
    "CORPUS_SWEEP_SCOPE": "corpus-sweep",
}
# Helpers whose own result names no report path, so the census does not enter them.
CENSUS_REPORTLESS_HELPERS = {
    "tests.test_runtime_execution_contract.tracked_guide_additions": (
        "keeps only `GUIDE_BASENAME` names, so its listing of `docs/impl-guides` "
        "returns guides and never a report"
    ),
    "tests.test_runtime_execution_contract.tracked_repository_paths": (
        "a membership oracle: a reader asks whether a path a card names is tracked, "
        "and no card names a report that does not exist yet"
    ),
}
RECEIPT_ROLE_EXEMPTIONS = {
    "tests/test_goal_loop_contract.py::GoalConditionLengthContractTests"
    ".test_filled_delivery_condition_reads_resume_before_dispatch": (
        "It fills the Goal condition template of this tree; no report is its subject."
    ),
    "tests/test_report_preflight.py::ProbeBatchReferenceTests": (
        "renders a synthetic draft at the fixture `MechanicalReportDraftTests.REPORT_PATH`, "
        "whose guide no tracked report names, so no committed report reaches its assertions"
    ),
    "tests/test_report_content_contract_2.py::PreAdmissionBlockedVerificationReportsTests": (
        "substitutes a synthetic post- and pre-boundary corpus for the reader, so no "
        "tracked report reaches its assertions"
    ),
    "tests/test_gate_reader_scope_contract.py::LiveSweepTests."
    "test_the_post_rule_subject_is_clean": (
        "reads only the newest name `GUIDE_BASENAME` matches, a guide and never a "
        "report; the staged guide is `StagedGuideAdmissionTests`' subject"
    ),
    "tests/test_review_cycle_change_brief_contract.py::ReviewCycleChangeBriefContractTests."
    "test_the_source_report_template_has_exactly_one_non_docs_owner": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
    "tests/test_wave_driver.py::RenderedGuideHeadingsTests."
    "test_the_newest_stamped_guide_carries_distinct_card_headings": (
        "selects the newest name `GUIDE_STAMP` matches, a guide and never a report"
    ),
    "tests/test_report_kit.py::CollectionCoverageTests": (
        "generates its kit in a temporary repository, so the only verification or "
        "report it can quote is the fixture's"
    ),
    "tests/test_probe_runner.py::CommandLineTests": (
        "the probe runner started with the live root reads its spec's target file, "
        "never a lifecycle path"
    ),
    "tests/test_round_evidence.py::RuntimeRegistryTests."
    "test_an_admission_refuses_a_verifier_record_from_a_delegated_runtime": (
        "refused for its capability before any tree is read"
    ),
    "tests/test_round_evidence.py::ReceiptRoleCensusTests."
    "test_this_repository_s_boundary_declares_exactly_the_report_roles": (
        "reads the committed boundary file at HEAD and nothing else"
    ),
    # B-2 OP-02 moved these synthetic reader self-tests to the whole-tree gate. Each
    # feeds report text it builds itself, with no record or a fixture record no
    # tracked report carries, so the live `git log` walk only looks that record up.
    "tests/test_report_content_contract.py::CardResultReadingTests": (
        "reads a synthetic report whose card names the untracked guide `g.md`, so no "
        "committed report reaches its assertions"
    ),
    "tests/test_report_content_contract.py::RegisterClaimTests": (
        "reads a synthetic report with no record, so no committed report reaches its "
        "assertions"
    ),
    "tests/test_report_content_contract.py::ToolkitVersionDisplayTests": (
        "reads a synthetic report with no record against `version.txt`, so no "
        "committed report reaches its assertions"
    ),
    "tests/test_report_content_contract_2.py::CanonicalProbePayloadEvidenceTests": (
        "reads synthetic reports through an injected or fixture blob reader, so no "
        "committed report reaches its assertions"
    ),
    "tests/test_report_content_contract_2.py::ReportCellReaderIntegrationTests": (
        "reads synthetic reports with no record, so no committed report reaches its "
        "assertions"
    ),
    "tests/test_report_content_contract_2.py::LandedDecisionContractTests": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
    "tests/test_report_content_contract_3.py::CardResultPlaceholderTests": (
        "reads a synthetic report with no record, so no committed report reaches its "
        "assertions"
    ),
    # B-3 OP-01 moved these readers to the whole-tree gate. Each reads this
    # repository's own files, a fixture repository or a synthetic corpus; a reason
    # states why no committed report's claims reach its assertions.
    "tests/test_falsifiable_card_contract.py::CoverageFloorLimitTests": (
        "`gate_documents` reads `active_instruction_markdown`, which drops every "
        "`docs/` path before the count"
    ),
    "tests/test_goal_loop_contract.py::GoalConditionLengthContractTests.test_the_filled_condition_template_stays_under_the_bound": (
        "reads the newest goal document and `references/` templates, a goal document "
        "and never an implementation or verification report"
    ),
    "tests/test_goal_loop_contract.py::GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
    "tests/test_lightweight_contract.py::LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
    "tests/test_lightweight_contract.py::RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
    "tests/test_lightweight_contract.py::RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
    "tests/test_report_content_contract_2.py::DirectProtectedAdmissionInVerificationReportsTests.test_a_staged_subject_switch_returns_the_second_subjects_answer": (
        "replaces `tracked_report_corpus` with a synthetic corpus built from two "
        "planted subject paths, so no committed report reaches its assertions"
    ),
    "tests/test_report_content_contract_2.py::IndexBackedReportCorpusTests.test_tree_and_unreachable_commit_objects_are_rejected": (
        "refuses a tree object and an unreachable commit by name, over this "
        "repository's `README.md` and a fixture repository's synthetic report, so no "
        "committed report reaches its assertions"
    ),
    "tests/test_runtime_execution_contract.py::ExecutionPlanTierTests": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
    "tests/test_runtime_execution_contract.py::ManagedProbeWorkspaceContractTests": (
        "`active_instruction_markdown` drops every `docs/` path before the count"
    ),
}


def _census_dotted(node: ast.AST) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    return ".".join([node.id, *reversed(parts)]) if isinstance(node, ast.Name) else ""


def _census_file_path(node: ast.AST) -> bool:
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "resolve"
    ):
        node = node.func.value
    return (
        isinstance(node, ast.Call)
        and _census_dotted(node.func) in {"Path", "pathlib.Path"}
        and len(node.args) == 1
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == "__file__"
    )


def _census_live_root(node: ast.AST) -> bool:
    """`Path(__file__).resolve().parents[1]` and its `.parent.parent` spelling."""
    if isinstance(node, ast.Subscript):
        return (
            isinstance(node.slice, ast.Constant)
            and node.slice.value == 1
            and isinstance(node.value, ast.Attribute)
            and node.value.attr == "parents"
            and _census_file_path(node.value.value)
        )
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "parent"
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "parent"
        and _census_file_path(node.value.value)
    )


def _census_report_name(name: str) -> bool:
    """Whether a file name's last role marker is a report's rather than a guide's."""
    report = max(name.rfind("-impl-report"), name.rfind("-verify-report"))
    guide = max(name.rfind("-impl-guide-"), name.rfind("-iv-guide-"))
    return name.endswith(".md") and report > guide


def _census_relation(segments: tuple[str | None, ...]) -> bool | None:
    """True at or under a lifecycle root; None above one or unknown; else False."""
    known: list[str] = []
    for segment in segments:
        if segment is None:
            break
        known.append(segment)
    joined = "/".join(known)
    roots = CENSUS_LIFECYCLE_DIRECTORIES
    if any(joined == root or joined.startswith(f"{root}/") for root in roots):
        return True
    if not joined or any(root.startswith(f"{joined}/") for root in roots):
        return None
    return False


def _census_glob_matches(pattern: Sequence[str], path: Sequence[str]) -> bool:
    """`pathlib` glob semantics over path parts: `*` stays in a part, `**` spans parts."""
    if not pattern:
        return not path
    if pattern[0] == "**":
        return any(
            _census_glob_matches(pattern[1:], path[index:])
            for index in range(len(path) + 1)
        )
    return (
        bool(path)
        and fnmatch.fnmatchcase(path[0], pattern[0])
        and _census_glob_matches(pattern[1:], path[1:])
    )


def _census_listing_reaches_a_report(
    segments: tuple[str | None, ...], pattern: str | None
) -> bool:
    if _census_relation(segments) is False:
        return False
    if pattern is not None:
        last = pattern.rsplit("/", 1)[-1]
        names = (PurePosixPath(sample).name for sample in CENSUS_SAMPLE_REPORTS)
        if last != "**" and not any(fnmatch.fnmatchcase(name, last) for name in names):
            return False
    if None in segments or pattern is None:
        return True
    parts = [*(segment for segment in segments if segment), *pattern.split("/")]
    return any(
        _census_glob_matches(parts, sample.split("/"))
        for sample in CENSUS_SAMPLE_REPORTS
    )


def _census_pathspec_reaches_a_report(spec: str) -> bool:
    for magic in (":(glob)", ":(top)", ":/"):
        spec = spec.removeprefix(magic)
    stripped = spec.rstrip("/")
    if spec.startswith(":") or stripped in {"", "."}:
        return True
    if not any(character in spec for character in "*?["):
        return any(
            sample == stripped or sample.startswith(f"{stripped}/")
            for sample in CENSUS_SAMPLE_REPORTS
        )
    return any(fnmatch.fnmatchcase(sample, spec) for sample in CENSUS_SAMPLE_REPORTS)


def _census_options(value: Any) -> tuple[Any, ...]:
    """The values a loop target may hold, or the one value it is."""
    return value[1] if value is not None and value[0] == "alts" else (value,)


def _census_relevant(value: Any) -> Any:
    """A binding as far as a path read depends on it: text holding a newline, or
    longer than any path, is document content and never a pathspec."""
    if value is None or value[0] in {"live", "none"}:
        return value
    if value[0] == "str":
        return value if "\n" not in value[1] and len(value[1]) <= 240 else None
    return (value[0], tuple(_census_relevant(item) for item in value[1]))


def _census_declared_scopes(
    node: ast.ClassDef | ast.FunctionDef,
) -> tuple[str, ...] | None:
    for decorator in node.decorator_list:
        if isinstance(decorator, ast.Call) and _census_dotted(decorator.func).endswith(
            "gate_scope"
        ):
            return tuple(
                str(argument.value)
                if isinstance(argument, ast.Constant)
                else CENSUS_SCOPES.get(_census_dotted(argument).rsplit(".", 1)[-1], "")
                for argument in decorator.args
            )
    return None


class _CensusModule:
    """What one module's top level binds: roots, constants, functions, imports."""

    def __init__(self, name: str, source: str) -> None:
        self.name = name
        self.toolkit = not name.startswith("tests.")
        self.live_roots: set[str] = set()
        self.constants: dict[str, ast.expr] = {}
        self.functions: dict[str, ast.FunctionDef] = {}
        self.classes: dict[str, ast.ClassDef] = {}
        self.members: dict[str, tuple[str, str]] = {}
        self.modules: dict[str, str] = {}
        tree = ast.parse(source)
        for node in tree.body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = (
                    node.targets if isinstance(node, ast.Assign) else [node.target]
                )
                if len(targets) != 1 or not isinstance(targets[0], ast.Name):
                    continue
                if node.value is None:
                    continue
                self.constants[targets[0].id] = node.value
                if _census_live_root(node.value):
                    self.live_roots.add(targets[0].id)
                elif isinstance(node.value, ast.Call) and _census_dotted(
                    node.value.func
                ) in {"load_guard", "_load_guard"}:
                    self.modules[targets[0].id] = "references.finding_guard"
            elif isinstance(node, ast.FunctionDef):
                self.functions[node.name] = node
            elif isinstance(node, ast.ClassDef):
                self.classes[node.name] = node
            elif isinstance(node, ast.ImportFrom):
                self.bind_import(node)
        # A function-local import, the way a module breaks an import cycle, binds too;
        # a top-level binding of the same name keeps precedence.
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node not in tree.body:
                self.bind_import(node, shadowed=True)

    def bind_import(self, node: ast.ImportFrom, *, shadowed: bool = False) -> None:
        if (
            not node.module
            or node.level
            or node.module.split(".")[0] not in {"tests", "tools", "references"}
        ):
            return
        for alias in node.names:
            name = alias.asname or alias.name
            if shadowed and any(
                name in bound
                for bound in (
                    self.constants,
                    self.functions,
                    self.classes,
                    self.members,
                    self.modules,
                )
            ):
                continue
            nested = f"{node.module}.{alias.name}"
            if (ROOT / f"{nested.replace('.', '/')}.py").is_file():
                self.modules[name] = nested
            else:
                self.members[name] = (node.module, alias.name)


class ReportReadCensus:
    """The live reads of report paths each test reaches, read by abstract interpretation.

    A value is `("live", segments)` for a path under this checkout (a segment is None
    where it is not a constant), `("str", text)`, `("tuple", values)`, `("alts",
    values)` for a loop target, `("none",)` for `None`, and None when unknown. Unknown is
    never live, which keeps every fixture root out. Reads are `(shape, detail)` pairs.
    """

    def __init__(self, sources: Mapping[str, str] | None = None) -> None:
        self.sources = dict(sources or {})
        self.loaded: dict[str, _CensusModule | None] = {}
        self.plans: dict[
            int, tuple[dict[str, ast.expr], list[ast.Call], list[ast.expr]]
        ] = {}
        self.memo: dict[tuple[Any, ...], frozenset[tuple[str, str]]] = {}
        self.active: set[tuple[Any, ...]] = set()

    def module(self, name: str) -> _CensusModule | None:
        if name not in self.loaded:
            source = self.sources.get(name)
            path = ROOT / f"{name.replace('.', '/')}.py"
            if source is None and path.is_file():
                source = path.read_text(encoding="utf-8")
            self.loaded[name] = None if source is None else _CensusModule(name, source)
        return self.loaded[name]

    def value(
        self,
        node: ast.AST | None,
        module: _CensusModule,
        bindings: Mapping[str, Any],
        local: Mapping[str, ast.expr],
        klass: ast.ClassDef | None,
        depth: int = 0,
    ) -> Any:
        if node is None or depth > 12:
            return None

        def recur(child: ast.AST) -> Any:
            return self.value(child, module, bindings, local, klass, depth + 1)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                return ("str", node.value)
            return ("none",) if node.value is None else None
        if isinstance(node, ast.Name):
            return self.name_value(node.id, module, bindings, local, klass, depth)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            owner = (
                klass
                if node.value.id in {"self", "cls"}
                else module.classes.get(node.value.id)
            )
            found = None if owner is None else self.attribute(module, owner, node.attr)
            if found is None:
                return None
            return self.value(found[2], found[0], {}, {}, found[1], depth + 1)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
            for operand in node.values:
                answer = recur(operand)
                if answer not in {("none",), ("str", "")}:
                    return answer
            return None
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            left = recur(node.left)
            if left is None or left[0] != "live":
                return None
            right = recur(node.right)
            if right is not None and right[0] == "str":
                return ("live", left[1] + tuple(p for p in right[1].split("/") if p))
            return ("live", (*left[1], None))
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            left, right = recur(node.left), recur(node.right)
            if left is not None and right is not None and left[0] == right[0] == "str":
                return ("str", left[1] + right[1])
            return None
        if isinstance(node, ast.JoinedStr):
            pieces = [piece for piece in node.values if isinstance(piece, ast.Constant)]
            if len(pieces) == len(node.values):
                return ("str", "".join(str(piece.value) for piece in pieces))
            return None
        if isinstance(node, (ast.Tuple, ast.List)):
            return ("tuple", tuple(recur(element) for element in node.elts))
        if (
            isinstance(node, (ast.GeneratorExp, ast.ListComp, ast.SetComp))
            and len(node.generators) == 1
            and isinstance(node.generators[0].target, ast.Name)
        ):
            element = {
                **local,
                node.generators[0].target.id: ast.Starred(
                    value=node.generators[0].iter
                ),
            }
            return (
                "tuple",
                (self.value(node.elt, module, bindings, element, klass, depth + 1),),
            )
        if isinstance(node, ast.Starred):
            items = recur(node.value)
            return (
                ("alts", items[1])
                if items is not None and items[0] == "tuple"
                else None
            )
        if isinstance(node, ast.Call):
            return self.call_value(node, recur)
        return None

    def name_value(
        self,
        name: str,
        module: _CensusModule,
        bindings: Mapping[str, Any],
        local: Mapping[str, ast.expr],
        klass: ast.ClassDef | None,
        depth: int,
    ) -> Any:
        if name in bindings:
            return bindings[name]
        if name in local:
            return self.value(local[name], module, bindings, {}, klass, depth + 1)
        if name in module.live_roots:
            return ("live", ())
        if name in module.constants:
            return self.value(module.constants[name], module, {}, {}, None, depth + 1)
        if name in module.members:
            other_name, attribute = module.members[name]
            other = self.module(other_name)
            if other is not None and attribute in other.live_roots:
                return ("live", ())
            if other is not None and attribute in other.constants:
                return self.value(
                    other.constants[attribute], other, {}, {}, None, depth + 1
                )
        return None

    @staticmethod
    def call_value(node: ast.Call, recur: Callable[[ast.AST], Any]) -> Any:
        callee = _census_dotted(node.func)
        if callee in {"str", "os.fspath"} and node.args:
            return recur(node.args[0])
        if callee in {"Path.cwd", "pathlib.Path.cwd", "os.getcwd"} and not node.args:
            return ("live", ())
        if callee in {"Path", "pathlib.Path"} and len(node.args) == 1:
            inner = recur(node.args[0])
            if inner is not None and inner[0] == "str" and not inner[1].startswith("/"):
                parts = inner[1].split("/")
                return ("live", tuple(p for p in parts if p not in {"", "."}))
            return inner
        if isinstance(node.func, ast.Attribute) and node.func.attr in {
            "resolve",
            "absolute",
        }:
            return recur(node.func.value)
        return None

    def lineage(
        self, module: _CensusModule, klass: ast.ClassDef
    ) -> Iterator[tuple[_CensusModule, ast.ClassDef]]:
        seen: set[tuple[str, str]] = set()
        pending = [(module, klass)]
        while pending:
            owner, current = pending.pop(0)
            if (owner.name, current.name) in seen:
                continue
            seen.add((owner.name, current.name))
            yield owner, current
            for base in current.bases:
                name = _census_dotted(base)
                if name in owner.classes:
                    pending.append((owner, owner.classes[name]))
                elif name in owner.members:
                    other = self.module(owner.members[name][0])
                    if other is not None and owner.members[name][1] in other.classes:
                        pending.append((other, other.classes[owner.members[name][1]]))

    def attribute(
        self, module: _CensusModule, klass: ast.ClassDef, name: str
    ) -> tuple[_CensusModule, ast.ClassDef, ast.expr] | None:
        for owner, current in self.lineage(module, klass):
            for member in current.body:
                if isinstance(member, ast.Assign) and any(
                    isinstance(target, ast.Name) and target.id == name
                    for target in member.targets
                ):
                    return owner, current, member.value
        return None

    def method(
        self, module: _CensusModule, klass: ast.ClassDef, name: str
    ) -> tuple[_CensusModule, ast.FunctionDef, ast.ClassDef | None] | None:
        for owner, current in self.lineage(module, klass):
            for member in current.body:
                if isinstance(member, ast.FunctionDef) and member.name == name:
                    return owner, member, current
        return None

    def resolve(
        self,
        func: ast.expr,
        module: _CensusModule,
        klass: ast.ClassDef | None,
        mocked: frozenset[str],
    ) -> tuple[_CensusModule, ast.FunctionDef, ast.ClassDef | None] | None:
        if isinstance(func, ast.Name) and func.id not in mocked:
            if func.id in module.functions:
                return module, module.functions[func.id], None
            if func.id in module.members:
                other = self.module(module.members[func.id][0])
                attribute = module.members[func.id][1]
                if other is not None and attribute in other.functions:
                    return other, other.functions[attribute], None
        elif (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Name)
            and func.attr not in mocked
        ):
            head = func.value.id
            if head in {"self", "cls"} and klass is not None:
                return self.method(module, klass, func.attr)
            if head in module.classes:
                return self.method(module, module.classes[head], func.attr)
            if head in module.modules:
                other = self.module(module.modules[head])
                if other is not None and func.attr in other.functions:
                    return other, other.functions[func.attr], None
        return None

    def bind(
        self,
        function: ast.FunctionDef,
        call: ast.Call,
        caller: tuple[
            _CensusModule,
            Mapping[str, Any],
            Mapping[str, ast.expr],
            ast.ClassDef | None,
        ],
        target: _CensusModule,
    ) -> dict[str, Any]:
        arguments = function.args
        positional = [
            argument.arg for argument in (*arguments.posonlyargs, *arguments.args)
        ]
        if positional and positional[0] in {"self", "cls"}:
            positional = positional[1:]
        values = [
            self.value(argument, *caller)
            for argument in call.args
            if not isinstance(argument, ast.Starred)
        ]
        bound: dict[str, Any] = dict(zip(positional, values, strict=False))
        if arguments.vararg is not None:
            bound[arguments.vararg.arg] = ("tuple", tuple(values[len(positional) :]))
        for keyword in call.keywords:
            if keyword.arg is not None:
                bound[keyword.arg] = self.value(keyword.value, *caller)
        defaults = dict(
            zip(
                positional[len(positional) - len(arguments.defaults) :],
                arguments.defaults,
                strict=True,
            )
        )
        defaults.update(
            (keyword.arg, default)
            for keyword, default in zip(
                arguments.kwonlyargs, arguments.kw_defaults, strict=True
            )
            if default is not None
        )
        for name, default in defaults.items():
            bound.setdefault(name, self.value(default, target, {}, {}, None))
        for name in (*positional, *(argument.arg for argument in arguments.kwonlyargs)):
            bound.setdefault(name, None)
        return {name: _census_relevant(value) for name, value in bound.items()}

    def plan(
        self, function: ast.FunctionDef, toolkit: bool
    ) -> tuple[dict[str, ast.expr], list[ast.Call], list[ast.expr]]:
        cached = self.plans.get(id(function))
        if cached is None:
            local: dict[str, ast.expr] = {}
            calls: list[ast.Call] = []
            paths: list[ast.expr] = []
            for node in ast.walk(function):
                if (
                    isinstance(node, ast.Assign)
                    and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name)
                ):
                    local[node.targets[0].id] = node.value
                elif isinstance(node, (ast.For, ast.comprehension)) and isinstance(
                    node.target, ast.Name
                ):
                    local[node.target.id] = ast.Starred(value=node.iter)
                elif isinstance(node, ast.Call):
                    calls.append(node)
                elif not toolkit and isinstance(node, (ast.BinOp, ast.Attribute)):
                    paths.append(node)
            cached = self.plans[id(function)] = (local, calls, paths)
        return cached

    def reads(
        self,
        module: _CensusModule,
        function: ast.FunctionDef,
        klass: ast.ClassDef | None,
        bindings: Mapping[str, Any],
        mocked: frozenset[str],
    ) -> frozenset[tuple[str, str]]:
        key = (module.name, function.lineno, tuple(sorted(bindings.items())), mocked)
        if key in self.memo or key in self.active:
            return self.memo.get(key, frozenset())
        self.active.add(key)
        planned, calls, paths = self.plan(function, module.toolkit)
        local = {name: value for name, value in planned.items() if name not in bindings}
        caller = (module, bindings, local, klass)
        found: set[tuple[str, str]] = set()
        for call in calls:
            found.update(self.call_reads(call, caller, mocked))
        for node in paths:
            path = self.value(node, *caller)
            if (
                path is not None
                and path[0] == "live"
                and path[1]
                and None not in path[1]
                and _census_report_name(path[1][-1])
                and _census_relation(path[1]) is True
            ):
                found.add(("direct", "/".join(path[1])))
        self.active.discard(key)
        self.memo[key] = frozenset(found)
        return self.memo[key]

    def call_reads(
        self,
        node: ast.Call,
        caller: tuple[
            _CensusModule,
            Mapping[str, Any],
            Mapping[str, ast.expr],
            ast.ClassDef | None,
        ],
        mocked: frozenset[str],
    ) -> set[tuple[str, str]]:
        module = caller[0]
        found: set[tuple[str, str]] = set()
        if node.args and isinstance(node.args[0], (ast.List, ast.Tuple)):
            argv: list[Any] = []
            for element in node.args[0].elts:
                if isinstance(element, ast.Starred):
                    items = self.value(element.value, *caller)
                    argv.extend(
                        items[1]
                        if items is not None and items[0] == "tuple"
                        else [None]
                    )
                else:
                    argv.append(self.value(element, *caller))
            keywords = {
                keyword.arg: self.value(keyword.value, *caller)
                for keyword in node.keywords
                if keyword.arg is not None
            }
            found.update(_census_git_listing(argv, keywords))
            found.update(_census_toolkit_script(argv))
        callee = _census_dotted(node.func)
        if isinstance(node.func, ast.Attribute) and node.func.attr in {
            "glob",
            "rglob",
            "iterdir",
        }:
            receiver = self.value(node.func.value, *caller)
            pattern = self.value(node.args[0], *caller) if node.args else ("str", "*")
            texts = [
                option[1] if option is not None and option[0] == "str" else None
                for option in _census_options(pattern)
            ]
            if node.func.attr == "rglob":
                texts = [None if text is None else f"**/{text}" for text in texts]
            if any(
                directory is not None
                and directory[0] == "live"
                and _census_listing_reaches_a_report(directory[1], text)
                for directory in _census_options(receiver)
                for text in texts
            ):
                found.add(("pattern", ast.unparse(node)))
        elif (
            callee in {"os.listdir", "os.scandir", "os.walk", "glob.glob"} and node.args
        ):
            directory = self.value(node.args[0], *caller)
            if (
                directory is not None
                and directory[0] == "live"
                and _census_listing_reaches_a_report(directory[1], "*")
            ):
                found.add(("pattern", ast.unparse(node)))
        resolved = self.resolve(node.func, module, caller[3], mocked)
        if resolved is None:
            return found
        target, function, klass = resolved
        if f"{target.name}.{function.name}" in CENSUS_REPORTLESS_HELPERS:
            return found
        handed = [*node.args, *(keyword.value for keyword in node.keywords)]
        if (
            target.toolkit
            and not module.toolkit
            and not any(
                (argument := self.value(child, *caller)) is not None
                and argument[0] == "live"
                for child in handed
            )
        ):
            return found
        inner = self.reads(
            target, function, klass, self.bind(function, node, caller, target), mocked
        )
        if target.toolkit and not module.toolkit:
            found.update(
                ("live-root-reader", f"{callee}: {detail}") for _shape, detail in inner
            )
        else:
            found.update(inner)
        return found

    def tests(
        self, module_name: str
    ) -> Iterator[tuple[str, ast.ClassDef, ast.FunctionDef]]:
        module = self.module(module_name)
        if module is None:
            return
        for klass in module.classes.values():
            for member in klass.body:
                if isinstance(member, ast.FunctionDef) and member.name.startswith(
                    "test"
                ):
                    path = module_name.replace(".", "/")
                    yield f"{path}.py::{klass.name}.{member.name}", klass, member

    def test_reads(
        self, module_name: str, klass: ast.ClassDef, method: ast.FunctionDef
    ) -> frozenset[tuple[str, str]]:
        module = self.module(module_name)
        assert module is not None
        _local, calls, _paths = self.plan(method, False)
        return self.reads(module, method, klass, {}, _census_mocked(calls))


def _census_mocked(calls: list[ast.Call]) -> frozenset[str]:
    """Names a test patches: a read through them is the fixture's, never live."""
    names: set[str] = set()
    for call in calls:
        callee = _census_dotted(call.func)
        if callee in {"patch", "mock.patch", "unittest.mock.patch"} and call.args:
            target = call.args[0]
            if isinstance(target, ast.BinOp):
                target = target.right
            if isinstance(target, ast.Constant) and isinstance(target.value, str):
                names.add(target.value.rsplit(".", 1)[-1])
        elif callee in {"patch.object", "mock.patch.object"} and len(call.args) > 1:
            attribute = call.args[1]
            if isinstance(attribute, ast.Constant) and isinstance(attribute.value, str):
                names.add(attribute.value)
    return frozenset(names)


def _census_git_listing(
    argv: list[Any], keywords: Mapping[str, Any]
) -> set[tuple[str, str]]:
    if not argv or argv[0] != ("str", "git"):
        return set()
    words = [
        item[1] if item is not None and item[0] == "str" else None for item in argv
    ]
    if "-C" in words:
        index = words.index("-C")
        target = argv[index + 1] if index + 1 < len(argv) else None
        live = target == ("live", ())
    else:
        live = "cwd" not in keywords or keywords["cwd"] == ("live", ())
    command = next((word for word in words[1:] if word in CENSUS_GIT_LISTINGS), None)
    if not live or command is None:
        return set()
    if command in {"ls-tree", "diff", "diff-tree"} and any(
        word and CENSUS_PINNED_REVISION.fullmatch(word) for word in words
    ):
        return set()
    if "--" in words:
        specs = argv[words.index("--") + 1 :]
    elif command == "ls-files":
        specs = [
            item
            for item in argv[words.index("ls-files") + 1 :]
            if not (item is not None and item[0] == "str" and item[1].startswith("-"))
        ]
    else:
        specs = []
    flat = [option for spec in specs for option in _census_options(spec)]
    if flat and all(
        spec is not None
        and spec[0] == "str"
        and not _census_pathspec_reaches_a_report(spec[1])
        for spec in flat
    ):
        return set()
    shown = " ".join(
        spec[1] if spec is not None and spec[0] == "str" else "?" for spec in flat
    )
    return {("pattern", f"git {command} -- {shown or '<whole tree>'}")}


def _census_toolkit_script(argv: list[Any]) -> set[tuple[str, str]]:
    scripts = [
        "/".join(item[1])
        for item in argv
        if item is not None
        and item[0] == "live"
        and item[1]
        and None not in item[1]
        and item[1][0] in {"tools", "references"}
        and item[1][-1].endswith(".py")
    ]
    if scripts and ("live", ()) in argv:
        return {("live-root-reader", f"{scripts[0]} started with the live root")}
    return set()


def report_role_gate_modules() -> dict[str, str]:
    """`tests.<module>` → gate, for every reader both report roles' staged gates run.

    Keyed by gate value: the dispatcher loads the guard a second time, so its `GateId`
    members are not the planner's.
    """
    from tools import lifecycle_gate_dispatch as dispatch

    planner = evidence._staged_gate_planner()
    selected = set.intersection(
        *(
            {gate.value for gate in planner._ROLE_GATES[planner.StagedRole(role)]}
            for role in CENSUS_REPORT_ROLES
        )
    )
    return {
        part: gate.value
        for gate, command in dispatch.GATE_COMMANDS.items()
        if gate.value in selected
        for part in command.argv
        if part.startswith("tests.")
    }


def receipt_role_census(
    census: ReportReadCensus,
    modules: Sequence[str],
    gate_modules: Mapping[str, str],
) -> dict[str, tuple[str, frozenset[tuple[str, str]]]]:
    """`test id` → (classification, reads) for every test reading report paths."""
    classified: dict[str, tuple[str, frozenset[tuple[str, str]]]] = {}
    for name in modules:
        for test, klass, method in census.tests(name):
            reads = census.test_reads(name, klass, method)
            if not reads:
                continue
            scopes = _census_declared_scopes(method)
            if scopes is None:
                scopes = _census_declared_scopes(klass)
            staged = scopes is None or bool(
                {"staged-artifact", "corpus-sweep"} & set(scopes)
            )
            reason = RECEIPT_ROLE_EXEMPTIONS.get(
                test, RECEIPT_ROLE_EXEMPTIONS.get(test.rsplit(".", 1)[0])
            )
            if name in gate_modules and staged:
                verdict = f"staged in {gate_modules[name]}"
            elif all(shape == "direct" for shape, _detail in reads):
                verdict = "fixed committed path"
            elif reason is not None:
                verdict = f"exempt: {reason}"
            else:
                verdict = "unclassified"
            classified[test] = (verdict, reads)
    return classified


class ReceiptRoleCensusTests(unittest.TestCase):
    """OP-01: the census over every discovered module, its pin and its negative control.

    The census itself runs once for the class; each test reads its classification.
    """

    census: ClassVar[ReportReadCensus]
    modules: ClassVar[list[str]]
    gate_modules: ClassVar[dict[str, str]]
    classified: ClassVar[dict[str, tuple[str, frozenset[tuple[str, str]]]]]

    PLANTED = (
        "import subprocess\n"
        "import unittest\n"
        "from tests.contract_support import ROOT, tracked_records\n"
        "from tests.support import load_guard\n"
        "from tests.test_report_content_contract import tracked_report_corpus\n"
        "GUARD = load_guard('planted')\n"
        "\n"
        "\n"
        "def local_corpus():\n"
        "    from tests.test_report_content_contract import tracked_report_corpus as c\n"
        "    return c('a3cf542')\n"
        "\n"
        "\n"
        "class PlantedTests(unittest.TestCase):\n"
        "    {scope}\n"
        "    def test_planted(self) -> None:\n"
        "        self.assertFalse({reader})\n"
    )
    PLANTED_READERS = {
        "a glob over a lifecycle root": (
            "sorted((ROOT / 'docs' / 'impl-guides').glob('*-impl-report-*.md'))"
        ),
        "a tracked-path pattern": "tracked_records('docs/impl-guides/*.md')",
        "a report-corpus helper": "tracked_report_corpus('a3cf542')",
        "a report-corpus helper imported inside a function": "local_corpus()",
        "a lifecycle reader handed the live root": "GUARD.analyze(ROOT)",
        "a git listing of a lifecycle root": (
            "subprocess.run(['git', '-C', str(ROOT), 'ls-files', '--', "
            "'docs/impl-guides'], check=False)"
        ),
    }

    @classmethod
    def setUpClass(cls) -> None:
        from tools.concurrent_test_run import discover_modules

        cls.modules = discover_modules(ROOT)
        cls.gate_modules = report_role_gate_modules()
        cls.census = ReportReadCensus()
        cls.classified = receipt_role_census(cls.census, cls.modules, cls.gate_modules)

    def planted(self, index: int, reader: str, *, scope: str, gate: str | None) -> str:
        """One planted module's classification, through the census the pin reads."""
        name = f"tests.test_planted_report_reader_{index}"
        self.census.sources[name] = self.PLANTED.format(scope=scope, reader=reader)
        gates = {**self.gate_modules, **({name: gate} if gate else {})}
        found = receipt_role_census(self.census, [name], gates)
        test = f"tests/test_planted_report_reader_{index}.py::PlantedTests.test_planted"
        self.assertEqual({test}, set(found), found)
        return found[test][0]

    def test_every_live_report_reader_runs_staged_or_names_why_it_cannot_move(
        self,
    ) -> None:
        self.assertGreaterEqual(len(self.modules), 100)
        self.assertEqual(
            [],
            sorted(
                test
                for test, (verdict, _reads) in self.classified.items()
                if verdict == "unclassified"
            ),
        )
        exempted = [
            test
            for test, (verdict, _reads) in self.classified.items()
            if verdict.startswith("exempt: ")
        ]
        # A recorded exemption no reader still needs is stale, never silently kept.
        self.assertEqual(
            [],
            sorted(
                key
                for key in RECEIPT_ROLE_EXEMPTIONS
                if not any(
                    test == key or test.startswith(f"{key}.") for test in exempted
                )
            ),
        )
        # A staged sweep a reason names exists and runs in a report-role gate.
        staged = {
            test.rsplit(".", 1)[-1]
            for test, (verdict, _reads) in self.classified.items()
            if verdict.startswith("staged in ")
        }
        self.assertEqual(
            [],
            sorted(
                name
                for reason in RECEIPT_ROLE_EXEMPTIONS.values()
                for name in re.findall(r"`(?:[\w.]+\.)?(test_\w+)`", reason)
                if name not in staged
            ),
        )

    def test_a_reportless_helper_returns_no_report_name(self) -> None:
        """The premise the census skips `tracked_guide_additions` on, read by Git."""
        from tests.test_runtime_execution_contract import tracked_guide_additions

        guide = "docs/impl-guides/x-impl-guide-20261013-1200.md"
        report = (
            "docs/impl-guides/x-impl-guide-20261013-1200-impl-report-20261013-1300.md"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for argv in (
                ["init", "-q"],
                ["config", "user.email", "fixture@example.invalid"],
                ["config", "user.name", "fixture"],
            ):
                evidence.git(root, *argv)
            for path in (guide, report):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text("# fixture\n")
            evidence.git(root, "add", "-A")
            evidence.git(root, "commit", "-qm", "both")
            additions = tracked_guide_additions(root)
        self.assertEqual({guide}, set(additions or {}))

    def test_the_census_classifies_each_known_reader_and_exemption_by_name(
        self,
    ) -> None:
        staged = "staged in markdown-"
        expected = {
            "tests/test_report_content_contract_2.py::LiveWaveGateFieldTests."
            "test_the_live_post_rule_reports_fit_their_per_report_ceiling": f"{staged}report-reader",
            "tests/test_goal_loop_contract.py::GoalConditionLengthContractTests."
            "test_tracked_goal_condition_artifacts_stay_under_the_bound": f"{staged}goal-reader",
            "tests/test_falsifiable_card_contract.py::ExecutableReadHowTests."
            "test_every_committed_command_shaped_reading_parses": f"{staged}falsifiability-reader",
            "tests/test_finding_guard.py::FindingGuardTests."
            "test_both_parsers_read_every_tracked_document_identically": f"{staged}finding-reader",
            "tests/test_report_content_contract.py::ChainHeadInImplementationReportsTests."
            "test_no_post_rule_report_violates_the_chain_head_rule": f"{staged}report-reader",
            "tests/test_report_content_contract_2.py::PreAdmissionBlockedVerificationReportsTests."
            "test_coordinate_boundary_is_derived_and_legacy_report_remains_valid": "exempt: "
            + RECEIPT_ROLE_EXEMPTIONS[
                "tests/test_report_content_contract_2.py::PreAdmissionBlockedVerificationReportsTests"
            ],
            "tests/test_wave_driver.py::RenderedGuideHeadingsTests."
            "test_the_newest_stamped_guide_carries_distinct_card_headings": "exempt: "
            + RECEIPT_ROLE_EXEMPTIONS[
                "tests/test_wave_driver.py::RenderedGuideHeadingsTests."
                "test_the_newest_stamped_guide_carries_distinct_card_headings"
            ],
        }
        for test, verdict in expected.items():
            with self.subTest(test=test):
                self.assertEqual(verdict, self.classified[test][0][: len(verdict)])
        # The readers OP-01 moved or narrowed read no report path from where they were.
        for test in (
            "tests/test_worker_terminal_record.py::LiveWaveGateFieldTests."
            "test_the_live_post_rule_reports_fit_their_per_report_ceiling",
            "tests/test_falsifiable_card_contract.py::ControlKeyScopeTests."
            "test_every_post_rule_guide_is_swept_and_clean",
            "tests/test_falsifiable_card_contract.py::PinnedLiteralKeyTests."
            "test_every_post_rule_guide_is_swept_and_clean",
            "tests/test_worker_terminal_record.py::LiveWaveGateFieldTests."
            "test_a_staged_new_report_without_the_field_is_refused",
        ):
            with self.subTest(test=test):
                self.assertNotIn(test, self.classified)

    def test_a_planted_whole_tree_report_reader_outside_the_report_gates_reddens_the_pin(
        self,
    ) -> None:
        whole = "@gate_scope(WHOLE_TREE_SCOPE)"
        for index, (shape, reader) in enumerate(self.PLANTED_READERS.items()):
            with self.subTest(shape=shape, where="a module no gate runs"):
                self.assertEqual(
                    "unclassified", self.planted(index, reader, scope="", gate=None)
                )
        reader = self.PLANTED_READERS["a report-corpus helper"]
        gate = "markdown-report-reader"
        # Inside a report-role gate, declared `whole-tree`, it still reddens; declared a
        # corpus-sweep, it runs staged — the control that the pin can also pass.
        self.assertEqual(
            "unclassified", self.planted(90, reader, scope=whole, gate=gate)
        )
        self.assertEqual(
            f"staged in {gate}",
            self.planted(
                91, reader, scope="@gate_scope(CORPUS_SWEEP_SCOPE)", gate=gate
            ),
        )
        # A guide-only pathspec and a fixture root read no report.
        quiet = {
            "a guide-name pathspec": (
                "tracked_records('docs/impl-guides/*-impl-guide-"
                "[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9].md')"
            ),
            "a fixture root": (
                "sorted((self.root / 'docs' / 'impl-guides').glob('*.md'))"
            ),
        }
        for offset, (shape, quiet_reader) in enumerate(quiet.items(), start=92):
            with self.subTest(shape=shape):
                name = f"tests.test_planted_report_reader_{offset}"
                self.census.sources[name] = self.PLANTED.format(
                    scope="", reader=quiet_reader
                )
                self.assertEqual(
                    {}, receipt_role_census(self.census, [name], self.gate_modules)
                )

    def test_this_repository_s_boundary_declares_exactly_the_report_roles(self) -> None:
        head = evidence.git(ROOT, "rev-parse", "HEAD").decode().strip()
        declared = evidence.full_gate_boundary(ROOT, evidence.tree(ROOT, head))
        self.assertEqual((True, None), (declared["declared"], declared["error"]))
        self.assertEqual(list(CENSUS_REPORT_ROLES), declared["receipt_roles"])
        self.assertEqual([], declared["unread"])

    def test_the_receipt_roles_equal_finding_guard_s_lifecycle_roles(self) -> None:
        """OP-04: a role added to one side alone would silently admit no receipt.

        The planner's other roles name a non-lifecycle path, or no single role.
        """
        planner = evidence._staged_gate_planner()
        not_lifecycle = {
            "documentation",
            "retained-evidence",
            "executable",
            "unknown",
            "ambiguous",
        }
        self.assertEqual(
            tuple(
                role.value
                for role in planner.StagedRole
                if role.value not in not_lifecycle
            ),
            evidence.LIFECYCLE_STAGED_ROLES,
        )


FULL_GATE_REPORT = "docs/impl-guides/x-impl-report-20260925-1200.md"
FIXTURE_PYTHON_ANSWER = {
    "version": "3.99.0 (fixture interpreter)",
    "distributions": ["alpha==1.0", "beta==2.0"],
}


def full_gate_section(*records: object, prose: str = "The integrated run.") -> str:
    """An implementation report whose ``## Full-gate runs`` holds ``records``."""
    fences = "".join(
        "```json\n"
        + (item if isinstance(item, str) else evidence.canonical_json(item)).rstrip(
            "\n"
        )
        + "\n```\n\n"
        for item in records
    )
    return f"# Implementation report\n\n{evidence.FULL_GATE_RUNS_HEADING}\n\n{prose}\n\n{fences}"


class GateRunFixture:
    """A small repository whose gate and fake Python count their own runs.

    Both counters live outside the repository, so an invocation is a real
    reading and never dirties the measured tree. The fake Python answers the
    identity snippet from a JSON file a test rewrites to simulate drift; the
    fixture tool is an executable outside the tree whose bytes a test rewrites.
    Not a TestCase, so importing it never re-runs these tests elsewhere.
    """

    root: Path
    measured: str

    def build_gate_fixture(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        base = Path(os.path.realpath(directory.name))
        self.root = base / "repo"
        self.outside = base / "outside"
        self.bin = base / "bin"
        for path in (self.root, self.outside, self.bin):
            path.mkdir()
        self.counter = self.outside / "gate-runs"
        self.python_counter = self.outside / "python-runs"
        self.answer = self.outside / "python-answer.json"
        self.answer.write_text(json.dumps(FIXTURE_PYTHON_ANSWER))
        self.python = self.bin / "python3.99"
        self.python.write_text(
            "#!/bin/sh\n"
            f"printf '%s\\n' \"$0\" >> '{self.python_counter}'\n"
            f"cat '{self.answer}'\n"
        )
        self.tool = self.bin / "fixture-tool"
        self.tool.write_text("#!/bin/sh\nexit 0\n")
        for script in (self.python, self.tool):
            script.chmod(0o755)
        environment = patch.dict(
            os.environ,
            {"PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '')}"},
        )
        environment.start()
        self.addCleanup(environment.stop)
        # The drift tests set selectors themselves; the host's are never read.
        os.environ.pop("TZ", None)
        self.logs = 0
        self.fixture_git("init", "-q")
        self.fixture_git("config", "user.email", "test@example.invalid")
        self.fixture_git("config", "user.name", "fixture")
        count = f"printf 'run\\n' >> '{self.counter}'\n"
        self.measured = self.fixture_commit(
            {
                "check.sh": count + "echo 'Ran 3 tests'\necho OK\n",
                "fail.sh": count + "echo FAILED\nexit 1\n",
                "dirty.sh": count + "touch left-behind.txt\n",
                "src/app.py": "x = 1\n",
                "docs/impl-guides/standing.md": "# A document the gate leaves alone\n",
                BOUNDARY: boundary("docs/impl-guides/"),
            }
        )

    def fixture_git(self, *args: str) -> str:
        return evidence.git(self.root, *args).decode().strip()

    def fixture_commit(self, files: dict[str, str]) -> str:
        for path, text in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        self.fixture_git("add", "-A")
        self.fixture_git("commit", "-qm", "step")
        return self.fixture_git("rev-parse", "HEAD")

    @staticmethod
    def runs(counter: Path) -> int:
        return len(counter.read_text().splitlines()) if counter.exists() else 0

    def gate_runs(self) -> int:
        return self.runs(self.counter)

    def next_log(self) -> Path:
        self.logs += 1
        return self.outside / f"gate-{self.logs}.log"

    def run_gate(
        self,
        *extra: str,
        argv: tuple[str, ...] = ("sh", "check.sh"),
        log: Path | None = None,
    ) -> tuple[int, str, str]:
        arguments = [
            "gate-run",
            "--root",
            str(self.root),
            "--gate",
            "full regression",
            "--executable",
            "fixture-tool",
            "--python",
            "python3.99",
            *extra,
            "--log",
            str(log if log is not None else self.next_log()),
            "--",
            *argv,
        ]
        with (
            redirect_stdout(io.StringIO()) as output,
            redirect_stderr(io.StringIO()) as error,
        ):
            status = evidence.main(arguments)
        return status, output.getvalue(), error.getvalue()

    def recorded_run(self) -> dict:
        status, output, error = self.run_gate()
        assert status == 0, error
        return json.loads(output)

    def publish(self, text: str, path: str = FULL_GATE_REPORT) -> str:
        return self.fixture_commit({path: text})

    def reuse_cli(self, *args: str) -> tuple[int, str, str]:
        with (
            redirect_stdout(io.StringIO()) as output,
            redirect_stderr(io.StringIO()) as error,
        ):
            status = evidence.main(["gate-reuse", "--root", str(self.root), *args])
        return status, output.getvalue(), error.getvalue()


class FullGateRunTests(GateRunFixture, unittest.TestCase):
    """The producer records the identity of the real completed run."""

    def setUp(self) -> None:
        self.build_gate_fixture()

    def reuse_recorded_gate(self, record: dict) -> tuple[int, dict]:
        self.publish(full_gate_section(record))
        status, output, error = self.reuse_cli(
            "--measured",
            record["measured"],
            "--implementation-report",
            FULL_GATE_REPORT,
            "--gate",
            "full regression",
            "--command",
            "sh check.sh",
        )
        self.assertEqual("", error)
        return status, json.loads(output)

    @unittest.skipUnless(
        sys.platform == "darwin", "APFS alone moves an atime by itself"
    )
    def test_a_fresh_clone_measures_no_document_reads_during_git_status(self) -> None:
        existing = "docs/impl-guides/existing.md"
        self.fixture_commit(
            {
                existing: "# Existing document\n",
                BOUNDARY: boundary_v2("docs/impl-guides/", "docs/cycle-state/"),
                "check.sh": (
                    f"printf 'run\\n' >> '{self.counter}'\n"
                    # A real suite sets these itself, so nothing may be handed to it here.
                    "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=maintenance.auto\n"
                    "export GIT_CONFIG_VALUE_0=false\n"
                    'status=$(git status --porcelain) && test -z "$status" || exit 1\n'
                    f"test -f {existing} && echo OK\n"
                ),
            }
        )
        clone = self.root.with_name("clone")
        self.fixture_git("clone", "-q", str(self.root), str(clone))
        self.root = clone
        self.fixture_git("config", "user.email", "test@example.invalid")
        self.fixture_git("config", "user.name", "fixture")
        mtime = (clone / existing).stat().st_mtime_ns
        record = self.recorded_run()
        self.assertEqual(mtime, (clone / existing).stat().st_mtime_ns)
        self.assertEqual([], record["unread_reads"])
        ledger = "docs/cycle-state/ledger.md"
        reading = "docs/cycle-state/evidence/round-1/reading.json"
        self.publish("# Ledger\n", ledger)
        self.publish("{}\n", reading)
        status, result = self.reuse_recorded_gate(record)
        self.assertEqual(0, status, result)
        self.assertEqual(
            sorted([ledger, reading, FULL_GATE_REPORT]),
            result["changed_declared_unread"],
        )
        self.assertEqual(1, self.gate_runs())

    @unittest.skipUnless(
        sys.platform == "darwin", "APFS alone moves an atime by itself"
    )
    def test_a_record_refuses_reuse_after_a_direct_or_symlinked_document_read(
        self,
    ) -> None:
        document = "docs/impl-guides/budget.md"
        link = self.root / "tests/budget.md"
        link.parent.mkdir()
        link.symlink_to(f"../{document}")
        for source in (document, "tests/budget.md"):
            with self.subTest(source=source):
                self.fixture_commit(
                    {
                        document: "bound=18\n",
                        "check.sh": f"grep -qx bound=18 '{source}'\n",
                    }
                )
                record = self.recorded_run()
                if source != document:
                    self.publish("bound=19\n", document)
                status, result = self.reuse_recorded_gate(record)
                self.assertEqual(1, status, result["reasons"])
                self.assertEqual([document], record["unread_reads"])
                self.assertIn(document, "\n".join(result["reasons"]))

    def declare(self, **fields: object) -> str:
        """Commit a declaration of this fixture's gate, `sh check.sh`."""
        return self.fixture_commit(
            {
                evidence.INTEGRATION_GATE: json.dumps(
                    {
                        "schema": evidence.INTEGRATION_GATE_SCHEMA,
                        "argv": ["sh", "check.sh"],
                        "reason": "the fixture's gate",
                        **fields,
                    }
                )
            }
        )

    def held(self, *extra: str) -> tuple[str, dict]:
        """The class one green gate-run held its gate to, and its record."""
        lock = evidence.host_gate_lock
        with patch.object(lock, "hold", wraps=lock.hold) as hold:
            status, output, error = self.run_gate(*extra)
        self.assertEqual(0, status, error)
        return hold.call_args.kwargs["lock_class"], json.loads(output)

    def test_the_declaration_reader_returns_the_gate_or_names_the_bad_field(
        self,
    ) -> None:
        argv = ("sh", "check.sh")
        self.assertIsNone(evidence.integration_gate(self.root))
        self.declare()
        self.assertEqual((argv, "medium"), evidence.integration_gate(self.root))
        suite = ["sh", "-c", "python3 tools/concurrent_test_run.py && ruff check ."]
        self.declare(argv=suite)
        self.assertEqual("heavy", evidence.integration_gate(self.root).lock_class)
        self.declare(argv=suite, lock_class="light")
        self.assertEqual("light", evidence.integration_gate(self.root).lock_class)
        lock_class = "lock_class must be one of light, medium, heavy"
        for fields, detail in (
            ({"lock_class": "huge"}, lock_class),
            ({"lock_class": None}, lock_class),
            ({"limit_seconds": 60}, "unknown declaration keys: limit_seconds"),
            ({"timeout": 60}, "unknown declaration keys: timeout"),
        ):
            with self.subTest(fields=fields):
                self.declare(**fields)
                with self.assertRaises(ValueError) as refused:
                    evidence.integration_gate(self.root)
                self.assertEqual(detail, str(refused.exception))
        status, output, error = self.run_gate()
        self.assertEqual((1, "", 0), (status, output, self.gate_runs()))
        self.assertIn(
            f"{evidence.INTEGRATION_GATE} at HEAD: unknown declaration "
            "keys: timeout; Next: ",
            error,
        )

    def test_only_a_commit_declares_and_declared_at_selects_an_ancestor(
        self,
    ) -> None:
        undeclared = self.held()[1]
        older = self.declare(lock_class="light")
        self.declare(lock_class="medium")
        (self.root / evidence.INTEGRATION_GATE).write_text("{}")
        self.assertEqual("medium", evidence.integration_gate(self.root).lock_class)
        self.fixture_git("add", "-A")
        self.assertEqual("medium", evidence.integration_gate(self.root).lock_class)
        self.fixture_git("checkout", "HEAD", "--", evidence.INTEGRATION_GATE)

        lane, record = self.held()
        self.assertEqual("medium", lane)
        self.assertEqual("light", self.held("--declared-at", older)[0])
        # The class never enters the record, so reuse reads old and new alike.
        self.assertEqual(set(undeclared), set(record))

        runs = self.gate_runs()
        stranger = self.fixture_git("commit-tree", "HEAD^{tree}", "-m", "elsewhere")
        for commit in (stranger, "no-such-commit"):
            with self.subTest(commit=commit):
                status, output, error = self.run_gate("--declared-at", commit)
                self.assertEqual((1, "", runs), (status, output, self.gate_runs()))
                self.assertIn(f"--declared-at {commit!r} is not a commit", error)

    def test_a_clean_run_records_its_real_identity(self) -> None:
        log = self.next_log()
        with patch.dict(
            os.environ, {"TZ": "Mars/Olympus-clear", "FIXTURE_SELECTOR": "clear-xyz"}
        ):
            status, output, error = self.run_gate("--env", "FIXTURE_SELECTOR", log=log)
        self.assertEqual((0, ""), (status, error))
        record = json.loads(output)
        self.assertEqual(evidence.canonical_json(record), output)
        self.assertEqual(
            {*evidence.FULL_GATE_RUN_KEYS, evidence.FULL_GATE_UNREAD_READS}, set(record)
        )
        self.assertEqual(1, self.gate_runs())
        self.assertEqual(self.fixture_git("rev-parse", "HEAD"), record["measured"])
        self.assertEqual(self.measured, record["measured"])
        self.assertEqual(["full regression"], record["gates"])
        self.assertEqual(["sh", "check.sh"], record["argv"])
        self.assertEqual(0, record["exit"])
        data = log.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), record["log_sha256"])
        self.assertEqual(len(data), record["log_bytes"])
        self.assertEqual("OK", record["last_line"])
        self.assertLessEqual(record["started_at"], record["ended_at"])
        tools = {
            name
            for name in evidence.FULL_GATE_TOOLS
            if shutil.which(name, path=os.environ["PATH"])
        }
        self.assertEqual({"sh", "fixture-tool", *tools}, set(record["executables"]))
        self.assertEqual(
            {
                "path": str(self.tool),
                "sha256": hashlib.sha256(self.tool.read_bytes()).hexdigest(),
            },
            record["executables"]["fixture-tool"],
        )
        rows = "\n".join(FIXTURE_PYTHON_ANSWER["distributions"])
        self.assertEqual(
            {
                "python3.99": {
                    "path": str(self.python),
                    "version": FIXTURE_PYTHON_ANSWER["version"],
                    "distributions": 2,
                    "distributions_sha256": hashlib.sha256(rows.encode()).hexdigest(),
                }
            },
            record["pythons"],
        )
        self.assertEqual(1, self.runs(self.python_counter))
        self.assertEqual(
            sorted({*evidence.FULL_GATE_ENVIRONMENT, "FIXTURE_SELECTOR"}),
            sorted(record["environment"]),
        )
        self.assertEqual(
            "sha256:" + hashlib.sha256(b"clear-xyz").hexdigest(),
            record["environment"]["FIXTURE_SELECTOR"],
        )
        for value in ("Mars/Olympus-clear", "clear-xyz"):
            self.assertNotIn(value, output)
        # The record is exactly what the parser admits back.
        self.assertEqual(
            ([record], []), evidence.full_gate_records(full_gate_section(record))
        )
        # The public script, as a real subprocess, produces the same shape.
        process = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "round_evidence.py"),
                "gate-run",
                "--root",
                str(self.root),
                "--gate",
                "quality gates",
                "--gate",
                "full regression",
                "--log",
                str(self.next_log()),
                "--",
                "sh",
                "check.sh",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, process.returncode, process.stderr)
        self.assertEqual(
            ["full regression", "quality gates"], json.loads(process.stdout)["gates"]
        )
        self.assertEqual(2, self.gate_runs())

    def test_a_failing_gate_is_recorded_and_exits_1(self) -> None:
        status, output, error = self.run_gate(argv=("sh", "fail.sh"))
        self.assertEqual((1, ""), (status, error))
        record = json.loads(output)
        self.assertEqual(1, record["exit"])
        self.assertEqual("FAILED", record["last_line"])
        self.assertEqual(1, self.gate_runs())

    def test_an_unclean_checkout_never_runs_the_gate(self) -> None:
        (self.root / "stray.txt").write_text("untracked\n")
        status, output, error = self.run_gate()
        self.assertEqual((1, ""), (status, output))
        self.assertIn(
            "round evidence blocked: the checkout is not clean, so a gate run would "
            "not measure a commit: stray.txt",
            error,
        )
        self.assertIn(f"stray.txt; Next: {STRAY_FILE}, ", error)
        self.assertEqual(0, self.gate_runs())

    def test_a_gate_that_dirties_the_checkout_is_refused_after_the_run(self) -> None:
        status, output, error = self.run_gate(argv=("sh", "dirty.sh"))
        self.assertEqual((1, ""), (status, output))
        self.assertIn(
            "the gate (exit 0) changed the checkout; its run does not measure "
            f"{self.measured}",
            error,
        )
        self.assertIn("left-behind.txt", error)
        self.assertEqual(1, self.gate_runs())

    def test_a_gate_that_moves_head_is_refused_after_the_run(self) -> None:
        self.fixture_commit(
            {
                "move.sh": f"printf 'run\\n' >> '{self.counter}'\ngit commit -q --allow-empty -m moved\n"
            }
        )
        status, output, error = self.run_gate(argv=("sh", "move.sh"))
        self.assertEqual((1, ""), (status, output))
        self.assertIn("HEAD is now", error)
        self.assertEqual(1, self.gate_runs())

    def test_every_argument_refusal_runs_nothing(self) -> None:
        inside = self.root / "gate.log"
        existing = self.outside / "existing.log"
        existing.write_text("old\n")
        cases = {
            "secret-looking env": (("--env", "GITHUB_TOKEN"), {}, "looks secret"),
            "session env": (("--env", "MY_SESSION_ID"), {}, "looks secret"),
            "not a variable": (("--env", "1BAD"), {}, "is not a variable name"),
            "log inside root": ((), {"log": inside}, "lies inside the repository"),
            "log exists": ((), {"log": existing}, "already exists"),
            "log directory missing": (
                (),
                {"log": self.outside / "missing" / "x.log"},
                "does not exist",
            ),
            "python not named like an interpreter": (
                ("--python", str(self.tool)),
                {},
                "is not named like a Python interpreter",
            ),
            "unknown gate": (("--gate", "smoke"), {}, "is not one of"),
            "repeated gate": (("--gate", "full regression"), {}, "repeats a --gate"),
            "no argv": ((), {"argv": ()}, "needs the gate argv after --"),
            "missing executable": (
                ("--executable", "no-such-tool-anywhere"),
                {},
                "does not resolve on PATH",
            ),
            "escaping executable": (
                ("--executable", "src/../../bin/fixture-tool"),
                {},
                "is not a bare name, an absolute path or a contained "
                "repository-relative path",
            ),
            "directory executable": (
                ("--executable", "src/"),
                {},
                "does not resolve to an existing regular file",
            ),
            "absolute executable missing": (
                ("--executable", "/no/such/file"),
                {},
                "does not resolve to an existing regular file",
            ),
            "python traversal": (
                ("--python", "../bin/python3.99"),
                {},
                "is not a bare name, an absolute path or a contained "
                "repository-relative path",
            ),
        }
        for case, (extra, options, message) in cases.items():
            with self.subTest(case=case):
                status, output, error = self.run_gate(*extra, **options)
                self.assertEqual((1, ""), (status, output))
                self.assertIn(message, error)
                self.assertEqual(0, self.gate_runs())
        self.assertFalse(inside.exists())

    def test_a_virtual_environment_interpreter_is_probed_through_its_own_path(
        self,
    ) -> None:
        # A repository-relative venv interpreter is a symlink whose real path
        # leaves the repository. It is admitted, started through the symlink (the
        # path that selects the environment, as the gate starts it) and recorded
        # by its real path; `..` in the name stays refused above.
        venv = self.root / ".venv" / "bin"
        venv.mkdir(parents=True)
        os.symlink(self.python, venv / "python")
        self.fixture_commit({".gitignore": ".venv/\n"})
        status, output, error = self.run_gate("--python", ".venv/bin/python")
        self.assertEqual(0, status, error)
        record = json.loads(output)
        self.assertEqual(
            str(self.python), record["pythons"][".venv/bin/python"]["path"]
        )
        self.assertEqual(
            str(venv / "python"), self.python_counter.read_text().splitlines()[-1]
        )

    def test_a_python_that_does_not_answer_the_probe_is_refused(self) -> None:
        answers = {
            "not JSON": ("#!/bin/sh\necho nope\n", "Expecting value"),
            "wrong shape": ("#!/bin/sh\necho '{\"version\": 3}'\n", "answered no"),
            "non-zero exit": ("#!/bin/sh\nexit 3\n", "exited 3"),
        }
        for case, (script, message) in answers.items():
            with self.subTest(case=case):
                self.python.write_text(script)
                status, output, error = self.run_gate()
                self.assertEqual((1, ""), (status, output))
                self.assertIn("python 'python3.99' did not answer", error)
                self.assertIn(message, error)
                self.assertEqual(0, self.gate_runs())
        self.python.write_text("#!/bin/sh\nexec sleep 5\n")
        with patch.object(evidence, "FULL_GATE_PYTHON_TIMEOUT", 0.2):
            status, _output, error = self.run_gate()
        self.assertEqual(1, status)
        self.assertIn("timed out", error)

    def test_the_real_identity_snippet_answers_for_a_real_interpreter(self) -> None:
        name = Path(sys.executable).name
        with patch.dict(
            os.environ,
            {"PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"},
        ):
            identity = evidence.full_gate_identity(self.root, [], [name], [])
        entry = identity["pythons"][name]
        self.assertEqual(sys.version, entry["version"])
        self.assertGreater(entry["distributions"], 0)
        self.assertEqual(os.path.realpath(sys.executable), entry["path"])

    def test_a_relative_path_entry_resolves_as_the_gate_s_child_does(self) -> None:
        # A relative PATH entry is relative to the gate's cwd, the root, never to
        # the producer's own cwd; the recorded tool is the one that actually ran.
        tool = self.root / "tbin" / "tool"
        tool.parent.mkdir()
        tool.write_text(
            f"#!/bin/sh\nprintf 'run\\n' >> '{self.counter}'\necho REPO-TOOL\n"
        )
        tool.chmod(0o755)
        self.fixture_commit({})
        with patch.dict(os.environ, {"PATH": f"tbin{os.pathsep}{os.environ['PATH']}"}):
            status, output, error = self.run_gate(argv=("tool",))
        self.assertEqual(0, status, error)
        record = json.loads(output)
        self.assertEqual("REPO-TOOL", record["last_line"])
        self.assertEqual(
            {
                "path": "tbin/tool",
                "sha256": hashlib.sha256(tool.read_bytes()).hexdigest(),
            },
            record["executables"]["tool"],
        )

    def test_an_interpreter_that_starts_the_gate_is_recorded_as_a_python(
        self,
    ) -> None:
        # Its base binary's hash alone would admit a changed virtual environment.
        record = evidence.full_gate_run(
            self.root,
            ["full regression"],
            ["python3.99", "-c", "pass"],
            log=self.next_log(),
        )
        self.assertEqual(0, record["exit"])
        self.assertIn("python3.99", record["pythons"])
        self.assertIn("python3.99", record["executables"])
        self.assertEqual(
            ([record], []), evidence.full_gate_records(full_gate_section(record))
        )

    def test_gate_run_without_python_records_the_running_interpreter(self) -> None:
        # OP-06: a record with no interpreter is bound, then refused at reuse.
        record = evidence.full_gate_run(
            self.root, ["full regression"], ["sh", "check.sh"], log=self.next_log()
        )
        self.assertEqual([sys.executable], list(record["pythons"]))
        self.assertEqual(
            ([record], []), evidence.full_gate_records(full_gate_section(record))
        )

    def test_an_explicit_python_is_recorded_as_given_beside_no_other(self) -> None:
        record = evidence.full_gate_run(
            self.root,
            ["full regression"],
            ["sh", "check.sh"],
            pythons=["python3.99"],
            log=self.next_log(),
        )
        self.assertEqual(["python3.99"], list(record["pythons"]))

    def test_the_tools_the_gates_start_are_recorded_whenever_they_resolve(
        self,
    ) -> None:
        # OP-01: each of `git`, `node` and `shellcheck` that resolves on the run's
        # PATH is recorded beside argv[0] and re-probed at reuse; a name that
        # resolves nowhere is skipped, never a refusal.
        self.assertEqual(("git", "node", "shellcheck"), evidence.FULL_GATE_TOOLS)
        for name in ("node", "shellcheck"):
            (self.bin / name).write_text(f"#!/bin/sh\necho {name}\n")
            (self.bin / name).chmod(0o755)
        tools = (*evidence.FULL_GATE_TOOLS, "no-such-tool-anywhere")
        with patch.object(evidence, "FULL_GATE_TOOLS", tools):
            status, output, error = self.run_gate()
        self.assertEqual((0, ""), (status, error))
        recorded = json.loads(output)["executables"]
        for name in ("node", "shellcheck"):
            self.assertEqual(
                {
                    "path": str(self.bin / name),
                    "sha256": hashlib.sha256(
                        (self.bin / name).read_bytes()
                    ).hexdigest(),
                },
                recorded[name],
            )
        git = shutil.which("git")
        assert git is not None
        self.assertEqual(os.path.realpath(git), recorded["git"]["path"])
        self.assertNotIn("no-such-tool-anywhere", recorded)
        head = self.publish(full_gate_section(json.loads(output)))

        def reuse() -> dict:
            return evidence.full_gate_reuse(
                self.root,
                self.measured,
                head,
                implementation_report=FULL_GATE_REPORT,
                gate="full regression",
                command="sh check.sh",
            )

        self.assertEqual([], reuse()["reasons"])
        (self.bin / "node").write_text("#!/bin/sh\necho drifted\n")
        self.assertIn(
            f"executable node: sha256 {recorded['node']['sha256']} recorded, "
            f"{hashlib.sha256((self.bin / 'node').read_bytes()).hexdigest()} now",
            reuse()["reasons"],
        )

    def test_the_identity_probe_never_imports_from_the_repository(self) -> None:
        # A repository module named like the snippet's imports never runs, and
        # never breaks the probe, because the probe starts from an empty directory.
        marker = self.outside / "shadow-ran"
        self.fixture_commit({"json.py": f"open({str(marker)!r}, 'w').write('ran')\n"})
        name = Path(sys.executable).name
        with patch.dict(
            os.environ,
            {"PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"},
        ):
            identity = evidence.full_gate_identity(self.root, [], [name], [])
        self.assertEqual(sys.version, identity["pythons"][name]["version"])
        self.assertFalse(marker.exists())

    def test_modern_python_identity_uses_read_only_root_with_missing_tmpdir(
        self,
    ) -> None:
        probe = self.outside / "python-probe"
        missing_tmpdir = self.outside / "missing-tmpdir"
        self.python.write_text(
            "#!/bin/sh\n"
            f'printf \'%s\\t%s\\t%s\\t%s\\n\' "$PWD" "$1" "$2" "$3" > \'{probe}\'\n'
            f"/bin/cat '{self.answer}'\n"
        )
        self.python.chmod(0o755)

        identity = evidence._python_identity(
            self.root,
            "python3.99",
            {"PATH": str(self.bin), "TMPDIR": str(missing_tmpdir)},
        )

        self.assertEqual(FIXTURE_PYTHON_ANSWER["version"], identity["version"])
        self.assertEqual(
            "/\t-B\t-P\t-c",
            probe.read_text().rstrip("\n"),
        )
        self.assertFalse(missing_tmpdir.exists())

    def test_python_identity_falls_back_only_for_an_explicit_unsupported_p(
        self,
    ) -> None:
        probe = self.outside / "python-probe"
        self.python.write_text(
            "#!/bin/sh\n"
            f'if [ "$2" = \'-P\' ]; then printf \'%s\\t%s\\t%s\\t%s\\n\' "$PWD" "$1" "$2" "$3" >> \'{probe}\'; '
            f'else printf \'%s\\t%s\\t%s\\n\' "$PWD" "$1" "$2" >> \'{probe}\'; fi\n'
            "if [ \"$2\" = '-P' ]; then echo 'Unknown option: -P' >&2; exit 2; fi\n"
            f"/bin/cat '{self.answer}'\n"
        )
        self.python.chmod(0o755)

        with patch.object(evidence.tempfile, "tempdir", str(self.outside)):
            identity = evidence._python_identity(
                self.root, "python3.99", {"PATH": str(self.bin)}
            )

        rows = probe.read_text().splitlines()
        self.assertEqual(2, len(rows))
        self.assertEqual("/\t-B\t-P\t-c", rows[0])
        fallback_cwd, *fallback_args = rows[1].split("\t")
        self.assertTrue(
            fallback_cwd.startswith(str(self.outside / "plumbrule-python-identity-"))
        )
        self.assertEqual(["-B", "-c"], fallback_args)
        self.assertEqual(FIXTURE_PYTHON_ANSWER["version"], identity["version"])

    def test_python_identity_does_not_fallback_for_other_child_errors(self) -> None:
        probe = self.outside / "python-probe"
        self.python.write_text(
            "#!/bin/sh\n"
            f'printf \'%s\\t%s\\t%s\\t%s\\n\' "$PWD" "$1" "$2" "$3" >> \'{probe}\'\n'
            "echo 'Unknown option: -Z' >&2\nexit 2\n"
        )
        self.python.chmod(0o755)

        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "python 'python3.99' did not answer.*exited 2"
        ):
            evidence._python_identity(self.root, "python3.99", {"PATH": str(self.bin)})

        rows = probe.read_text().splitlines()
        self.assertEqual(1, len(rows))
        self.assertEqual("/\t-B\t-P\t-c", rows[0])

    def test_a_long_last_line_is_truncated_to_a_record_its_reader_accepts(
        self,
    ) -> None:
        line = "a" * (evidence.FULL_GATE_LAST_LINE - 1) + " tail"
        self.fixture_commit({"long.sh": f"echo '{line}'\n"})
        status, output, error = self.run_gate(argv=("sh", "long.sh"))
        self.assertEqual(0, status, error)
        record = json.loads(output)
        self.assertEqual("a" * (evidence.FULL_GATE_LAST_LINE - 1), record["last_line"])
        self.assertEqual(
            ([record], []), evidence.full_gate_records(full_gate_section(record))
        )

    def test_a_relative_root_locates_the_same_repository_files(self) -> None:
        venv = self.root / ".venv" / "bin"
        venv.mkdir(parents=True)
        os.symlink(self.python, venv / "python")
        self.fixture_commit({".gitignore": ".venv/\n"})
        with contextlib.chdir(self.root.parent):
            identity = evidence.full_gate_identity(
                Path(self.root.name), ["./check.sh"], [".venv/bin/python"], []
            )
        self.assertEqual("check.sh", identity["executables"]["./check.sh"]["path"])
        self.assertEqual(
            str(self.python), identity["pythons"][".venv/bin/python"]["path"]
        )

    def test_a_log_inside_the_repository_is_refused_whatever_its_spelling(
        self,
    ) -> None:
        # By file identity: on a case-insensitive volume the re-cased directory
        # is the repository itself; elsewhere it does not exist. Either refuses.
        recased = self.root.parent / self.root.name.upper() / "gate.log"
        status, output, error = self.run_gate(log=recased)
        self.assertEqual((1, ""), (status, output))
        self.assertRegex(error, "lies inside the repository|does not exist")
        self.assertEqual(0, self.gate_runs())

    def test_a_gate_that_cannot_start_is_refused_and_leaves_no_log(self) -> None:
        log = self.next_log()
        status, output, error = self.run_gate(argv=("src/app.py",), log=log)
        self.assertEqual((1, ""), (status, output))
        self.assertIn("gate 'src/app.py' did not start", error)
        self.assertFalse(log.exists())
        self.assertEqual(0, self.gate_runs())

    def test_the_public_functions_refuse_by_name_without_the_cli(self) -> None:
        cases = {
            "empty executable name": (
                lambda: evidence.full_gate_identity(self.root, [""], [], []),
                "executable name must be a non-empty string",
            ),
            "python not named like an interpreter": (
                lambda: evidence.full_gate_identity(
                    self.root, [], [str(self.tool)], []
                ),
                "is not named like a Python interpreter",
            ),
            "secret selector": (
                lambda: evidence.full_gate_identity(
                    self.root, [], [], ["DEPLOY_PASSWORD"]
                ),
                "environment selector DEPLOY_PASSWORD looks secret",
            ),
            "no gate": (
                lambda: evidence.full_gate_run(
                    self.root, (), ["sh", "check.sh"], log=self.next_log()
                ),
                "gate-run needs at least one --gate",
            ),
        }
        for case, (call, message) in cases.items():
            with (
                self.subTest(case=case),
                self.assertRaisesRegex(evidence.RoundEvidenceError, message),
            ):
                call()
        self.assertEqual(0, self.gate_runs())
        self.assertEqual(0, self.runs(self.python_counter))


def full_gate_record(**changes: object) -> dict:
    """A well-formed synthetic record, for the parser alone."""
    record = {
        "schema": "full-gate-run-v1",
        "gates": ["full regression"],
        "argv": ["sh", "check.sh"],
        "measured": "a" * 40,
        "exit": 0,
        "started_at": "2026-09-25T10:00:00Z",
        "ended_at": "2026-09-25T10:05:00Z",
        "log_sha256": "b" * 64,
        "log_bytes": 10,
        "last_line": "OK",
        "executables": {"sh": {"path": "/bin/sh", "sha256": "c" * 64}},
        "pythons": {
            "python3": {
                "path": "/usr/bin/python3",
                "version": "3.14.0",
                "distributions": 2,
                "distributions_sha256": "d" * 64,
            }
        },
        "environment": dict.fromkeys(evidence.FULL_GATE_ENVIRONMENT),
    }
    record.update(changes)
    return record


class FullGateRecordTests(unittest.TestCase):
    """The parser admits only exact full-gate-run-v1 records, each by name."""

    def test_a_valid_record_among_prose_is_admitted(self) -> None:
        record = full_gate_record()
        text = (
            full_gate_section(record, prose="Recorded by gate-run.")
            + "```text\n## not a heading\n```\n\n## Next section\n\n"
            + "```json\n{}\n```\n"
        )
        self.assertEqual(([record], []), evidence.full_gate_records(text))

    def test_an_absent_section_or_a_reasoned_none_adds_nothing(self) -> None:
        self.assertEqual(([], []), evidence.full_gate_records("# report\n"))
        self.assertEqual(
            ([], []),
            evidence.full_gate_records(
                f"{evidence.FULL_GATE_RUNS_HEADING}\n\nnone — the gate was not run\n"
            ),
        )

    def test_each_malformed_record_is_one_named_error(self) -> None:
        valid = evidence.canonical_json(full_gate_record()).strip()
        environment = dict.fromkeys(evidence.FULL_GATE_ENVIRONMENT)
        cases = {
            "extra key": (full_gate_record(extra=1), "unexpected extra"),
            "invalid atime observation": (
                full_gate_record(unread_reads=[1]),
                "unread_reads",
            ),
            "missing key": (
                {k: v for k, v in full_gate_record().items() if k != "exit"},
                "missing exit",
            ),
            "duplicate key": (valid[:-1] + ',"exit":1}', "repeats a key"),
            "NaN": (valid.replace('"exit":0', '"exit":NaN'), "non-JSON constant NaN"),
            "not JSON": ("{", "Expecting property name"),
            "not an object": ("[]", "is not a JSON object"),
            "wrong schema": (full_gate_record(schema="full-gate-run-v2"), "schema"),
            "short measured": (full_gate_record(measured="a" * 39), "measured"),
            "unsorted gates": (
                full_gate_record(gates=["quality gates", "full regression"]),
                "gates",
            ),
            "unknown gate": (full_gate_record(gates=["smoke"]), "gates"),
            "empty argv": (full_gate_record(argv=[]), "argv"),
            "empty argv member": (full_gate_record(argv=["sh", ""]), "argv"),
            "boolean exit": (full_gate_record(exit=True), "exit"),
            "local instant": (
                full_gate_record(started_at="2026-09-25 10:00:00"),
                "started_at",
            ),
            "impossible instant": (
                full_gate_record(ended_at="2026-02-30T10:00:00Z"),
                "ended_at",
            ),
            "ended first": (
                full_gate_record(ended_at="2026-09-25T09:00:00Z"),
                "precedes",
            ),
            "short log digest": (full_gate_record(log_sha256="b" * 63), "log_sha256"),
            "negative log bytes": (full_gate_record(log_bytes=-1), "log_bytes"),
            "long last line": (full_gate_record(last_line="x" * 241), "last_line"),
            "unstripped last line": (full_gate_record(last_line=" x"), "last_line"),
            "argv[0] unrecorded": (full_gate_record(executables={}), "argv[0]"),
            "escaping executable path": (
                full_gate_record(
                    executables={"sh": {"path": "../bin/sh", "sha256": "c" * 64}}
                ),
                "recorded path",
            ),
            "python not named like an interpreter": (
                full_gate_record(
                    pythons={"/usr/bin/sh": full_gate_record()["pythons"]["python3"]}
                ),
                "interpreter's bare, absolute or repository-relative name",
            ),
            "interpreter gate without its python": (
                full_gate_record(
                    argv=["python3", "-m", "pytest"],
                    executables={"python3": {"path": "/x", "sha256": "c" * 64}},
                    pythons={},
                ),
                "an interpreter that starts the gate must be one of pythons",
            ),
            "python missing distributions": (
                full_gate_record(pythons={"python3": {"path": "/x", "version": "3"}}),
                "distributions_sha256",
            ),
            "pythons not an object": (full_gate_record(pythons=[]), "pythons"),
            "environment not an object": (
                full_gate_record(environment=[]),
                "environment must be an object",
            ),
            "missing selector": (
                full_gate_record(
                    environment={k: v for k, v in environment.items() if k != "PATH"}
                ),
                "omits the code-owned selectors PATH",
            ),
            "value in clear": (
                full_gate_record(environment={**environment, "TZ": "UTC"}),
                "never a value",
            ),
            "secret selector": (
                full_gate_record(environment={**environment, "API_KEY": None}),
                "looks secret",
            ),
        }
        for case, (record, message) in cases.items():
            with self.subTest(case=case):
                records, errors = evidence.full_gate_records(full_gate_section(record))
                self.assertEqual([], records)
                self.assertEqual(1, len(errors), errors)
                self.assertTrue(
                    errors[0].startswith(
                        f"{evidence.FULL_GATE_RUNS_HEADING} record 1: "
                    ),
                    errors,
                )
                self.assertIn(message, errors[0])

    def test_structural_defects_are_named(self) -> None:
        valid = full_gate_record()
        records, errors = evidence.full_gate_records(
            full_gate_section(valid, full_gate_record(exit="0"))
        )
        self.assertEqual([valid], records)
        self.assertEqual(
            [f"{evidence.FULL_GATE_RUNS_HEADING} record 2: exit must be an integer"],
            errors,
        )
        # CommonMark runs an unclosed fence to the end of the document, so its
        # body is read as the record a reader sees, and refused by name.
        unclosed = f"{evidence.FULL_GATE_RUNS_HEADING}\n\n```json\n{{}}\n"
        records, errors = evidence.full_gate_records(unclosed)
        self.assertEqual([], records)
        self.assertEqual(1, len(errors), errors)
        self.assertIn(
            "record 1: must hold exactly the full-gate-run-v1 keys", errors[0]
        )
        twice = full_gate_section(valid) + full_gate_section(valid)
        self.assertEqual(
            ([], [f"{evidence.FULL_GATE_RUNS_HEADING} appears 2 times"]),
            evidence.full_gate_records(twice),
        )

    def test_only_what_a_reader_sees_is_a_record(self) -> None:
        fence = "```json\n" + json.dumps(full_gate_record()) + "\n```"
        heading = evidence.FULL_GATE_RUNS_HEADING
        hidden = {
            "inside an HTML comment": f"{heading}\n\n<!--\n{fence}\n-->\n",
            "quoted in a longer fence": f"{heading}\n\n````text\n{fence}\n````\n",
            "indented code block": f"{heading}\n\n"
            + "\n".join("    " + line for line in fence.splitlines())
            + "\n",
            "inside a quote": f"{heading}\n\n"
            + "\n".join("> " + line for line in fence.splitlines())
            + "\n",
            "under a later section": f"{heading}\n\nnone\n\n## Next\n\n{fence}\n",
        }
        for case, text in hidden.items():
            with self.subTest(case=case):
                self.assertEqual(([], []), evidence.full_gate_records(text))
        tilde = fence.replace("```json", "~~~json").replace("\n```", "\n~~~")
        visible = {
            "closing hashes on the heading": f"{heading} ##\n\n{fence}\n",
            "tilde fence": f"{heading}\n\n{tilde}\n",
            "a heading line inside another fence": (
                f"{heading}\n\n```text\n## not a section\n```\n\n{fence}\n"
            ),
        }
        for case, text in visible.items():
            with self.subTest(case=case):
                self.assertEqual(
                    ([full_gate_record()], []), evidence.full_gate_records(text)
                )


class FullGateIdentityReuseTests(GateRunFixture, unittest.TestCase):
    """The consumer compares the recorded identity; it never reruns the gate
    and never runs the recorded argv."""

    def setUp(self) -> None:
        self.build_gate_fixture()
        self.record = self.recorded_run()
        self.head = self.publish(full_gate_section(self.record))
        self.assertEqual(1, self.gate_runs())

    def reuse(self, **changes: str) -> dict:
        options = {
            "implementation_report": FULL_GATE_REPORT,
            "gate": "full regression",
            "command": "sh check.sh",
        }
        options.update(changes)
        head = options.pop("head", self.head)
        return evidence.full_gate_reuse(self.root, self.measured, head, **options)

    def assert_refused(self, result: dict, message: str) -> None:
        self.assertFalse(result["reusable"])
        self.assertTrue(
            any(message in reason for reason in result["reasons"]), result["reasons"]
        )
        self.assertEqual(1, self.gate_runs())

    def test_the_recorded_run_is_reused_without_running_anything(self) -> None:
        status, output, error = self.reuse_cli(
            "--measured",
            self.measured[:7],
            "--head",
            self.head,
            "--implementation-report",
            FULL_GATE_REPORT,
            "--gate",
            "full regression",
            "--command",
            "sh check.sh",
        )
        self.assertEqual((0, ""), (status, error))
        result = json.loads(output)
        self.assertEqual("full-gate-reuse-v3", result["schema"])
        self.assertTrue(result["reusable"])
        self.assertEqual([], result["not_checked"])
        self.assertEqual(
            "committed trees and the recorded run identity", result["compares"]
        )
        self.assertEqual([FULL_GATE_REPORT], result["changed_declared_unread"])
        self.assertEqual(
            {
                "report": FULL_GATE_REPORT,
                "gate": "full regression",
                "argv": ["sh", "check.sh"],
                "record": self.record,
                "mismatches": [],
            },
            result["identity"],
        )
        self.assertEqual(1, self.gate_runs())
        # Without the identity flags the v2 output is unchanged.
        status, output, _ = self.reuse_cli("--measured", self.measured)
        self.assertEqual(0, status)
        self.assertEqual("full-gate-reuse-v2", json.loads(output)["schema"])
        self.assertEqual(1, self.gate_runs())

    def test_a_changed_gate_input_refuses_before_identity_is_read(self) -> None:
        changed = self.fixture_commit({"src/app.py": "x = 2\n"})
        tree = evidence.full_gate_reuse(self.root, self.measured, changed)
        result = self.reuse(head=changed)
        self.assertEqual(tree, result)
        self.assertEqual(["gate input changed: src/app.py"], result["reasons"])
        self.assertNotIn("identity", result)
        self.assert_refused(result, "src/app.py")

    def test_a_different_command_is_refused(self) -> None:
        self.assert_refused(
            self.reuse(command="sh check.sh --fast"),
            "command `sh check.sh --fast` differs from the recorded argv `sh check.sh`",
        )
        self.assert_refused(
            self.reuse(command="sh 'unterminated"), "does not split into an argv"
        )
        self.assert_refused(self.reuse(command="  "), "does not split into an argv")

    def test_environment_selector_drift_is_named_without_its_value(self) -> None:
        with patch.dict(os.environ, {"TZ": "Pacific/Drift-value"}):
            result = self.reuse()
        self.assert_refused(
            result,
            "environment selector TZ differs from the recorded run "
            "(recorded unset, now set)",
        )
        self.assertNotIn("Pacific/Drift-value", json.dumps(result))

    def test_executable_byte_drift_is_refused(self) -> None:
        # The same bytes resolved from another directory are another executable.
        elsewhere = self.outside / "other-bin"
        elsewhere.mkdir()
        shutil.copy2(self.tool, elsewhere / "fixture-tool")
        with patch.dict(
            os.environ, {"PATH": f"{elsewhere}{os.pathsep}{os.environ['PATH']}"}
        ):
            result = self.reuse()
        self.assert_refused(
            result,
            f"executable fixture-tool: path {self.tool} recorded, "
            f"{elsewhere / 'fixture-tool'} now",
        )
        self.assertFalse(
            any("fixture-tool: sha256" in reason for reason in result["reasons"])
        )
        self.tool.write_text("#!/bin/sh\nexit 1\n")
        self.assert_refused(self.reuse(), "executable fixture-tool: sha256")
        self.tool.unlink()
        self.assert_refused(
            self.reuse(), "executable fixture-tool: executable 'fixture-tool'"
        )

    def test_python_distribution_drift_is_refused(self) -> None:
        self.answer.write_text(
            json.dumps({**FIXTURE_PYTHON_ANSWER, "distributions": ["alpha==1.1"]})
        )
        result = self.reuse()
        self.assert_refused(result, "python python3.99: distributions 2 recorded")
        self.assert_refused(result, "python python3.99: distributions_sha256")
        self.python.write_text("#!/bin/sh\nexit 9\n")
        self.assert_refused(self.reuse(), "python python3.99: python")

    def test_python_version_and_path_drift_are_refused(self) -> None:
        with self.subTest(drift="version"):
            self.answer.write_text(
                json.dumps({**FIXTURE_PYTHON_ANSWER, "version": "3.99.1 (drift)"})
            )
            self.assert_refused(self.reuse(), "python python3.99: version")
            self.answer.write_text(json.dumps(FIXTURE_PYTHON_ANSWER))
        with self.subTest(drift="path"):
            # Identical bytes and answers, started from another directory.
            elsewhere = self.outside / "other-python"
            elsewhere.mkdir()
            shutil.copy2(self.python, elsewhere / "python3.99")
            with patch.dict(
                os.environ, {"PATH": f"{elsewhere}{os.pathsep}{os.environ['PATH']}"}
            ):
                self.assert_refused(self.reuse(), "python python3.99: path")

    def test_an_unreadable_executable_is_a_named_mismatch(self) -> None:
        unreadable = self.outside / "locked-tool"
        unreadable.write_text("#!/bin/sh\n")
        record = {
            **self.record,
            "executables": {
                **self.record["executables"],
                str(unreadable): {"path": str(unreadable), "sha256": "d" * 64},
            },
        }
        head = self.publish(full_gate_section(record))
        unreadable.chmod(0)
        self.addCleanup(unreadable.chmod, 0o644)
        self.assert_refused(self.reuse(head=head), "cannot be read")

    def test_a_file_outside_the_repository_the_argv_runs_is_bound_by_its_bytes(
        self,
    ) -> None:
        # IV-02: a recorded `sh <script>` binds the script's bytes, so an edit after
        # the run refuses reuse; an argument inside the repository stays the
        # committed-tree comparison's and is not digested twice.
        script = self.outside / "gates.sh"
        script.write_text("echo OK\n")
        argv = ("sh", str(script), "check.sh")
        status, output, error = self.run_gate(argv=argv)
        self.assertEqual((0, ""), (status, error))
        record = json.loads(output)
        self.assertEqual(
            {
                "path": str(script),
                "sha256": hashlib.sha256(script.read_bytes()).hexdigest(),
            },
            record["executables"][str(script)],
        )
        self.assertEqual(
            set(),
            {"check.sh", str(self.root / "check.sh")} & set(record["executables"]),
        )
        self.measured = record["measured"]
        head = self.publish(full_gate_section(record))
        command = shlex.join(argv)
        self.assertEqual([], self.reuse(head=head, command=command)["reasons"])
        script.write_text("exit 1\n")
        self.assert_refused(
            self.reuse(head=head, command=command), f"executable {script}: sha256"
        )
        # A record that never bound the script, as every earlier one, is refused.
        unbound = {
            **record,
            "executables": {
                name: entry
                for name, entry in record["executables"].items()
                if name != str(script)
            },
        }
        head = self.publish(full_gate_section(unbound))
        self.assert_refused(
            self.reuse(head=head, command=command),
            f"recorded argv names {script}, a file outside the repository the "
            "record does not bind",
        )

    def test_a_verifier_on_another_path_reruns_by_design(self) -> None:
        # PATH is a recorded selector: an equivalent but different PATH refuses,
        # so reuse needs the producer's shell environment, never a guess.
        with patch.dict(
            os.environ, {"PATH": f"{os.environ['PATH']}{os.pathsep}/no-such-dir"}
        ):
            self.assert_refused(self.reuse(), "environment selector PATH differs")

    def test_a_recorded_failure_is_never_reused(self) -> None:
        head = self.publish(full_gate_section({**self.record, "exit": 1}))
        self.assert_refused(
            self.reuse(head=head),
            f"the recorded `full regression` run at {self.measured} exited 1",
        )

    def test_a_report_without_the_record_is_refused(self) -> None:
        head = self.publish("# Implementation report\n\nNo run recorded.\n")
        self.assert_refused(
            self.reuse(head=head),
            f"implementation report {FULL_GATE_REPORT} records no `full regression` "
            f"run at {self.measured}",
        )
        self.assert_refused(
            self.reuse(gate="quality gates", command="sh lint.sh"),
            "records no `quality gates` run",
        )
        self.assert_refused(self.reuse(gate="smoke"), "gate 'smoke' is not one of")

    def test_one_command_that_is_both_gates_is_reused_for_both(self) -> None:
        # A live round recorded its one command as `full regression` only, and its
        # verifier ran the same 371 s suite again for `quality gates`.
        from tools import report_preflight

        self.assertEqual(["full regression"], self.record["gates"])
        result = self.reuse(gate="quality gates")
        self.assertTrue(result["reusable"], result["reasons"])
        self.assertEqual(self.record, result["identity"]["record"])
        self.assertIsNone(
            report_preflight.full_gate_currency_error(
                self.root,
                self.head,
                "`sh check.sh` exit 0; stages 1/1; reused from "
                f"`{self.measured[:7]}` per gate-reuse",
                name="quality gates",
                implementation_report=FULL_GATE_REPORT,
            )
        )
        self.assertEqual(1, self.gate_runs())

    def test_a_run_never_answers_for_a_gate_with_its_own_command(self) -> None:
        lint = {**self.record, "argv": ["sh", "lint.sh"], "gates": ["quality gates"]}
        head = self.publish(full_gate_section(self.record, lint))
        self.assert_refused(
            self.reuse(head=head, gate="quality gates"),
            "command `sh check.sh` differs from the recorded argv `sh lint.sh`",
        )
        self.assert_refused(
            self.reuse(head=head, command="sh lint.sh"),
            "command `sh lint.sh` differs from the recorded argv `sh check.sh`",
        )

    def test_a_run_reused_under_another_name_keeps_every_other_check(self) -> None:
        cases = {
            "red": ({**self.record, "exit": 1}, "exited 1"),
            "other commit": (
                {**self.record, "measured": "0" * 40},
                "records no `quality gates` run",
            ),
        }
        for case, (record, message) in cases.items():
            with self.subTest(case=case):
                head = self.publish(full_gate_section(record))
                self.assert_refused(
                    self.reuse(head=head, gate="quality gates"), message
                )
        head = self.publish(full_gate_section(self.record, self.record))
        self.assert_refused(
            self.reuse(head=head, gate="quality gates"),
            "the reused run is ambiguous",
        )

    def test_two_matching_records_are_ambiguous(self) -> None:
        head = self.publish(full_gate_section(self.record, self.record))
        self.assert_refused(self.reuse(head=head), "the reused run is ambiguous")

    def test_a_report_not_committed_at_head_is_refused(self) -> None:
        other = "docs/impl-guides/y-impl-report-20260925-1300.md"
        (self.root / other).write_text(full_gate_section(self.record))
        self.assert_refused(
            self.reuse(implementation_report=other),
            f"implementation report {other} is not committed at {self.head}",
        )
        for path in ("/abs/report.md", "../report.md", "docs\\r.md", "report.txt"):
            with self.subTest(path=path):
                self.assert_refused(
                    self.reuse(implementation_report=path),
                    "is not a repository-relative Markdown path",
                )

    def test_a_malformed_record_is_refused_by_name(self) -> None:
        head = self.publish(full_gate_section({**self.record, "extra": True}))
        result = self.reuse(head=head)
        self.assert_refused(
            result,
            f"implementation report {FULL_GATE_REPORT}: "
            f"{evidence.FULL_GATE_RUNS_HEADING} record 1: must hold exactly",
        )
        self.assert_refused(result, "records no `full regression` run")

    def test_partial_identity_flags_are_refused(self) -> None:
        status, output, error = self.reuse_cli(
            "--measured",
            self.measured,
            "--implementation-report",
            FULL_GATE_REPORT,
            "--gate",
            "full regression",
        )
        self.assertEqual((1, ""), (status, output))
        self.assertIn(
            "round evidence blocked: gate-reuse identity mode needs "
            "--implementation-report, --gate and --command; missing --command",
            error,
        )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "missing implementation_report, command"
        ):
            evidence.full_gate_reuse(self.root, self.measured, gate="full regression")
        self.assertEqual(1, self.gate_runs())


class GateEnvironmentHandoverTests(GateRunFixture, unittest.TestCase):
    """OP-02: the run's selector values travel beside its log, and reuse adopts them.

    The record keeps each selector only as a digest, so a verifier whose own PATH
    differs could never match it; `gate-run` therefore writes the values, and
    `gate-reuse --environment` re-probes under them once each re-derives its digest.
    """

    def setUp(self) -> None:
        self.build_gate_fixture()
        self.log = self.next_log()
        self.values = self.log.with_name(self.log.name + ".environment.json")
        with patch.dict(os.environ, {"FIXTURE_SELECTOR": "clear-xyz"}):
            status, output, error = self.run_gate(
                "--env", "FIXTURE_SELECTOR", log=self.log
            )
        self.assertEqual((0, ""), (status, error))
        self.record = json.loads(output)
        self.head = self.publish(full_gate_section(self.record))

    def reuse(self, *extra: str) -> tuple[int, dict, str]:
        status, output, error = self.reuse_cli(
            "--measured",
            self.measured,
            "--head",
            self.head,
            "--implementation-report",
            FULL_GATE_REPORT,
            "--gate",
            "full regression",
            "--command",
            "sh check.sh",
            *extra,
        )
        return status, json.loads(output) if output else {}, error

    def test_gate_run_writes_every_recorded_selector_value_beside_its_log(
        self,
    ) -> None:
        self.assertEqual(
            {*evidence.FULL_GATE_RUN_KEYS, evidence.FULL_GATE_UNREAD_READS},
            set(self.record),
        )
        data = json.loads(self.values.read_text(encoding="ascii"))
        self.assertEqual({"schema", "measured", "environment"}, set(data))
        self.assertEqual("full-gate-environment-v1", data["schema"])
        self.assertEqual(self.record["measured"], data["measured"])
        self.assertEqual(set(self.record["environment"]), set(data["environment"]))
        self.assertEqual("clear-xyz", data["environment"]["FIXTURE_SELECTOR"])
        self.assertIsNone(data["environment"]["TZ"])
        for name, value in data["environment"].items():
            with self.subTest(selector=name):
                digest = (
                    None
                    if value is None
                    else "sha256:"
                    + hashlib.sha256(
                        value.encode("utf-8", "surrogateescape")
                    ).hexdigest()
                )
                self.assertEqual(self.record["environment"][name], digest)
        self.assertFalse(self.values.resolve().is_relative_to(self.root.resolve()))

    def test_gate_reuse_under_the_recorded_environment_admits_a_run_from_a_process_with_another_path(
        self,
    ) -> None:
        with patch.dict(os.environ, {"PATH": "/usr/bin:/bin"}):
            refused = self.reuse()
            status, result, error = self.reuse("--environment", str(self.values))
        self.assertEqual(1, refused[0])
        self.assertIn(
            "environment selector PATH differs from the recorded run "
            "(recorded set, now set)",
            refused[1]["reasons"],
        )
        self.assertEqual((0, ""), (status, error))
        self.assertTrue(result["reusable"])
        self.assertEqual("full-gate-reuse-v3", result["schema"])
        self.assertEqual(str(self.values), result["identity"]["environment"])
        self.assertEqual([], result["identity"]["mismatches"])
        self.assertEqual(1, self.gate_runs())

    def test_a_changed_executable_under_the_recorded_values_still_refuses(
        self,
    ) -> None:
        self.tool.write_text("#!/bin/sh\nexit 1\n")
        status, result, _ = self.reuse("--environment", str(self.values))
        self.assertEqual(1, status)
        self.assertFalse(result["reusable"])
        self.assertTrue(
            any(
                reason.startswith("executable fixture-tool: sha256")
                for reason in result["reasons"]
            ),
            result["reasons"],
        )

    def test_a_selector_unset_in_the_run_stays_unset_in_the_re_probe(self) -> None:
        with patch.dict(os.environ, {"TZ": "Pacific/Drift-value"}):
            refused = self.reuse()
            status, result, _ = self.reuse("--environment", str(self.values))
        self.assertIn(
            "environment selector TZ differs from the recorded run "
            "(recorded unset, now set)",
            refused[1]["reasons"],
        )
        self.assertEqual(0, status, result.get("reasons"))
        self.assertNotIn("Pacific/Drift-value", json.dumps(result))

    def test_the_file_is_checked_against_the_record_before_any_re_probe(
        self,
    ) -> None:
        good = json.loads(self.values.read_text(encoding="ascii"))
        selectors = good["environment"]
        cases: dict[str, tuple[object, str]] = {
            "another schema": (
                {**good, "schema": "full-gate-environment-v2"},
                "schema must be full-gate-environment-v1",
            ),
            "another measured commit": (
                {**good, "measured": "f" * 40},
                f"measures {'f' * 40!r}, not the reused run's {self.measured}",
            ),
            "an extra selector": (
                {**good, "environment": {**selectors, "EXTRA_SELECTOR": "x"}},
                "names EXTRA_SELECTOR, a selector the run did not record",
            ),
            "a missing selector": (
                {
                    **good,
                    "environment": {
                        name: value
                        for name, value in selectors.items()
                        if name != "FIXTURE_SELECTOR"
                    },
                },
                "omits FIXTURE_SELECTOR, a selector the run recorded",
            ),
            "a value that is not the recorded one": (
                {**good, "environment": {**selectors, "FIXTURE_SELECTOR": "other"}},
                "FIXTURE_SELECTOR does not re-derive the recorded digest",
            ),
            "a set value for an unset selector": (
                {**good, "environment": {**selectors, "TZ": "UTC"}},
                "TZ does not re-derive the recorded digest",
            ),
            "a value that is not a string": (
                {**good, "environment": {**selectors, "FIXTURE_SELECTOR": 7}},
                "FIXTURE_SELECTOR must be a string or null",
            ),
            "an extra key": (
                {**good, "values": {}},
                "must be an object of exactly schema, measured and environment",
            ),
            "not JSON": ("{not json", "cannot be read"),
        }
        probes = self.runs(self.python_counter)
        for index, (label, (content, message)) in enumerate(cases.items()):
            with self.subTest(case=label):
                path = self.outside / f"case-{index}.environment.json"
                path.write_text(
                    content if isinstance(content, str) else json.dumps(content)
                )
                status, result, _ = self.reuse("--environment", str(path))
                self.assertEqual(1, status)
                self.assertFalse(result["reusable"])
                self.assertTrue(
                    any(message in reason for reason in result["reasons"]),
                    result["reasons"],
                )
                self.assertEqual([], result["identity"]["mismatches"])
        missing = self.outside / "missing.environment.json"
        status, result, _ = self.reuse("--environment", str(missing))
        self.assertEqual(1, status)
        self.assertTrue(any("cannot be read" in reason for reason in result["reasons"]))
        # No interpreter answered an identity probe for any refused file.
        self.assertEqual(probes, self.runs(self.python_counter))

    def test_the_environment_needs_the_identity_flags(self) -> None:
        status, output, error = self.reuse_cli(
            "--measured", self.measured, "--environment", str(self.values)
        )
        self.assertEqual((1, ""), (status, output))
        self.assertIn(
            "round evidence blocked: gate-reuse --environment needs "
            "--implementation-report, --gate and --command",
            error,
        )

    def test_an_existing_environment_file_refuses_before_the_gate_runs(
        self,
    ) -> None:
        log = self.next_log()
        values = log.with_name(log.name + ".environment.json")
        values.write_text("{}\n")
        status, output, error = self.run_gate(log=log)
        self.assertEqual((1, ""), (status, output))
        self.assertIn(f"environment file {values} already exists", error)
        self.assertEqual(1, self.gate_runs())
        self.assertFalse(log.exists())
        secret = self.next_log()
        status, _, error = self.run_gate("--env", "GITHUB_TOKEN", log=secret)
        self.assertEqual(1, status)
        self.assertIn("looks secret", error)
        self.assertFalse(secret.with_name(secret.name + ".environment.json").exists())


class FullGateBlockSweepTests(GateRunFixture, unittest.TestCase):
    """One block that runs the tests, the quality stages and the acceptance sweep.

    `references/full-measurements.md` had the block recorded under its own gate
    names only, then asked for `gate-reuse --gate "acceptance sweep"`, which
    looks the label up in the record's `gates`: a correct run was reused for the
    two gates and refused for the sweep it contained, so the verifier reran the
    sweep. The block's one record now names all three labels, and every reuse
    of them names the block's own command.
    """

    BLOCK = ("sh", "block.sh")
    LABELS = ("--gate", "quality gates", "--gate", "acceptance sweep")

    def setUp(self) -> None:
        self.build_gate_fixture()
        self.sweep_counter = self.outside / "sweep-alone-runs"
        count = f"printf 'run\\n' >> '{self.counter}'\n"
        self.measured = self.fixture_commit(
            {
                "block.sh": count
                + "echo 'Ran 3 tests'\necho 'stages 4/4'\n"
                + "echo 'acceptance 2 of 2 at target'\n",
                "sweep.sh": f"printf 'run\\n' >> '{self.sweep_counter}'\n"
                + "echo 'acceptance 2 of 2 at target'\n",
            }
        )

    def block_record(self, *labels: str) -> dict:
        status, output, error = self.run_gate(*labels, argv=self.BLOCK)
        self.assertEqual((0, ""), (status, error))
        return json.loads(output)

    def reuse_block(self, head: str, gate: str, command: str = "sh block.sh") -> dict:
        return evidence.full_gate_reuse(
            self.root,
            self.measured,
            head,
            implementation_report=FULL_GATE_REPORT,
            gate=gate,
            command=command,
        )

    def test_every_gate_the_block_measured_is_reused_from_its_one_run(self) -> None:
        from tools import report_preflight

        record = self.block_record(*self.LABELS)
        self.assertEqual(
            ["acceptance sweep", "full regression", "quality gates"], record["gates"]
        )
        self.assertEqual(["sh", "block.sh"], record["argv"])
        head = self.publish(full_gate_section(record))
        for gate in evidence.FULL_GATE_NAMES:
            with self.subTest(gate=gate):
                result = self.reuse_block(head, gate)
                self.assertTrue(result["reusable"], result["reasons"])
                self.assertEqual(record, result["identity"]["record"])
        # The public CLI reads every label the same way.
        for gate in evidence.FULL_GATE_NAMES:
            with self.subTest(cli=gate):
                status, output, error = self.reuse_cli(
                    "--measured",
                    self.measured,
                    "--head",
                    head,
                    "--implementation-report",
                    FULL_GATE_REPORT,
                    "--gate",
                    gate,
                    "--command",
                    "sh block.sh",
                )
                self.assertEqual((0, ""), (status, error))
                self.assertTrue(json.loads(output)["reusable"])
        # Draft preflight admits both Global checks rows from the same record.
        for name, count in (
            ("full regression", "tests 3/3"),
            ("quality gates", "stages 4/4"),
        ):
            with self.subTest(preflight=name):
                self.assertIsNone(
                    report_preflight.full_gate_currency_error(
                        self.root,
                        head,
                        f"`sh block.sh` exit 0; {count}; reused from "
                        f"`{self.measured[:7]}` per gate-reuse",
                        name=name,
                        implementation_report=FULL_GATE_REPORT,
                    )
                )
        self.assertEqual(1, self.gate_runs())
        self.assertEqual(0, self.runs(self.sweep_counter))

    def test_a_block_record_without_the_sweep_label_is_refused_for_the_sweep(
        self,
    ) -> None:
        # The label is never inferred from the block's command or its output.
        record = self.block_record("--gate", "quality gates")
        head = self.publish(full_gate_section(record))
        for gate in ("full regression", "quality gates"):
            with self.subTest(gate=gate):
                self.assertTrue(self.reuse_block(head, gate)["reusable"])
        refused = self.reuse_block(head, "acceptance sweep")
        self.assertFalse(refused["reusable"])
        self.assertIn(
            f"implementation report {FULL_GATE_REPORT} records no `acceptance sweep` "
            f"run at {self.measured}",
            refused["reasons"],
        )
        self.assertEqual(1, self.gate_runs())

    def test_a_command_that_runs_the_sweep_alone_is_refused(self) -> None:
        # The reused command is the block that ran, never a narrower one.
        head = self.publish(full_gate_section(self.block_record(*self.LABELS)))
        for gate in evidence.FULL_GATE_NAMES:
            with self.subTest(gate=gate):
                refused = self.reuse_block(head, gate, command="sh sweep.sh")
                self.assertFalse(refused["reusable"])
                self.assertIn(
                    "command `sh sweep.sh` differs from the recorded argv "
                    "`sh block.sh`",
                    refused["reasons"],
                )
        self.assertEqual(1, self.gate_runs())
        self.assertEqual(0, self.runs(self.sweep_counter))


class RoundGapCallerPrefixTests(unittest.TestCase):
    """The one gap owner speaks with the prefix of the launch that called it."""

    PREFIXES = ("WAVE_DRIVER_VERIFY", "WAVE_DRIVER_OUTCOME")

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.root = self.directory / "repository"
        self.root.mkdir()
        for arguments in (
            ("init", "--quiet", "--initial-branch", "main"),
            ("config", "user.email", "gap@example.com"),
            ("config", "user.name", "Gap"),
        ):
            self.git(*arguments)
        self.base = self.commit("src/base.py")

    def git(self, *arguments: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), *arguments],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    def commit(self, path: str) -> str:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(path + "\n", encoding="utf-8")
        self.git("add", "--", path)
        self.git("commit", "--quiet", "--message", path)
        return self.git("rev-parse", "HEAD")

    def fork(self) -> tuple[str, str]:
        """Two commits on the base, neither an ancestor of the other."""

        left = self.commit("src/left.py")
        self.git("checkout", "--quiet", "--detach", self.base)
        right = self.commit("src/right.py")
        return left, right

    def collection(self, name: str, base: str, head: str, **extra: Any) -> Path:
        path = self.directory / f"{name}.json"
        document: dict[str, Any] = {
            "terminal_records": [{"expected_base": base}],
            "manifest": {"workers": [{"owner": "integration", "role": "integration"}]},
            "receipts": [
                {"owner": "integration", "expected_base": base, "final_head": head}
            ],
        }
        document.update(extra)
        path.write_text(json.dumps(document), encoding="utf-8")
        return path

    def refusal(self, call: Callable[..., object], *args: Any, **kwargs: Any) -> str:
        with self.assertRaises(evidence.RoundEvidenceError) as raised:
            call(*args, **kwargs)
        return str(raised.exception)

    def assert_each_prefix(self, call: Callable[[str], object], *, text: str) -> None:
        for prefix in self.PREFIXES:
            with self.subTest(prefix=prefix, text=text):
                message = self.refusal(call, prefix)
                self.assertTrue(message.startswith(f"{prefix}: "), message)
                self.assertIn(text, message)

    def test_each_raising_helper_starts_with_its_callers_prefix(self) -> None:
        left, right = self.fork()
        missing = self.directory / "missing.json"
        invalid = self.directory / "invalid-base.json"
        invalid.write_text(
            json.dumps({"terminal_records": [{"expected_base": "not-a-commit"}]}),
            encoding="utf-8",
        )
        no_receipt = self.collection("no-receipt", self.base, left, receipts=[])
        left_head = self.collection("left-head", self.base, left)
        right_head = self.collection("right-head", self.base, right)
        writers = {"manifest": {"workers": [{"owner": "w", "role": "writer"}]}}
        no_writer_receipt = self.collection("no-writer-receipt", left, left, **writers)
        bad_writer_head = self.collection(
            "bad-writer-head",
            left,
            left,
            receipts=[{"owner": "w", "final_head": "bad"}],
            **writers,
        )
        diverged_writer = self.collection(
            "diverged-writer",
            left,
            left,
            receipts=[{"owner": "w", "final_head": right}],
            **writers,
        )
        reached = evidence._gap_collection_reached_head
        for text, call in (
            (
                "--collection",
                lambda p: evidence._gap_collection_bases(missing, error_prefix=p),
            ),
            (
                "invalid writer base",
                lambda p: evidence._gap_collection_bases(invalid, error_prefix=p),
            ),
            (
                "multiple writer bases",
                lambda p: evidence._gap_ordered_collection_bases(
                    self.root, missing, [left, right], error_prefix=p
                ),
            ),
            (
                "invalid writer base",
                lambda p: evidence._gap_collection_expected_base(
                    self.root, invalid, error_prefix=p
                ),
            ),
            (
                "--collection",
                lambda p: evidence._gap_integration_receipt_heads(
                    self.root, [missing], error_prefix=p
                ),
            ),
            (
                "no integration receipt",
                lambda p: evidence._gap_integration_receipt_heads(
                    self.root, [no_receipt], error_prefix=p
                ),
            ),
            (
                "one ancestry chain",
                lambda p: evidence._gap_integration_receipt_heads(
                    self.root, [left_head, right_head], error_prefix=p
                ),
            ),
            (
                "missing writer receipts",
                lambda p: reached(
                    self.root, [left_head, no_writer_receipt], error_prefix=p
                ),
            ),
            (
                "invalid writer head",
                lambda p: reached(
                    self.root, [left_head, bad_writer_head], error_prefix=p
                ),
            ),
            (
                "does not descend from",
                lambda p: reached(
                    self.root, [left_head, diverged_writer], error_prefix=p
                ),
            ),
        ):
            self.assert_each_prefix(call, text=text)

    def test_round_gaps_refusals_follow_the_caller_prefix(self) -> None:
        left, right = self.fork()
        # A second collection forked from the first's reach, then one that starts
        # before it while reaching past it.
        forked = (
            self.collection("first", self.base, left),
            self.collection("forked", right, right),
        )
        self.git("checkout", "--quiet", "--detach", left)
        after = self.commit("src/after.py")
        early = (
            self.collection("early-first", self.base, left),
            self.collection("early-second", self.base, after),
        )
        for collections, head, trailing, text in (
            (forked, right, False, "collections have no sequential base"),
            (early, after, True, "starts before the previous"),
        ):
            for prefix in self.PREFIXES:
                with self.subTest(prefix=prefix, text=text):
                    message = self.refusal(
                        evidence.round_gaps,
                        self.root,
                        collections,
                        head,
                        collections,
                        guide="g.md",
                        wave=1,
                        output=self.directory / f"out-{trailing}-{prefix}",
                        error_prefix=prefix,
                        include_trailing_gap=trailing,
                    )
                    self.assertTrue(message.startswith(f"{prefix}: "), message)
                    self.assertIn(text, message)

    def test_the_verify_gap_names_launch_verify_and_the_outcome_gap_keeps_close_round(
        self,
    ) -> None:
        product = self.commit("src/unowned.py")
        first = self.collection("first", self.base, self.base)
        second = self.collection("second", product, product)
        verify = self.refusal(
            lambda: evidence.round_gaps(
                self.root,
                (first, second),
                product,
                (first, second),
                guide="g.md",
                wave=1,
                output=self.directory / "verify-gaps",
                error_prefix="WAVE_DRIVER_VERIFY",
                include_trailing_gap=False,
            )
        )
        for word in ("launch-verify", "--integration-path", "--integration-repair"):
            self.assertIn(word, verify)
        # The route token, not the bare word: a toolkit checked out under a
        # directory named close-round (the final clone) carries it in its path.
        self.assertNotIn("wave_driver.py close-round", verify)
        outcome = self.refusal(
            lambda: evidence.round_gaps(
                self.root,
                (first,),
                product,
                (first,),
                guide="g.md",
                wave=1,
                output=self.directory / "outcome-gaps",
                error_prefix="WAVE_DRIVER_OUTCOME",
                include_trailing_gap=True,
            )
        )
        self.assertTrue(outcome.startswith("WAVE_DRIVER_OUTCOME: "), outcome)
        self.assertIn("wave_driver.py close-round", outcome)


class RefusalRouteTests(unittest.TestCase):
    """OP-03 (IMPL-15): every refusal of this file names its lawful next step."""

    def test_every_site_is_tailed_or_classified_and_the_table_is_complete(
        self,
    ) -> None:
        from tests import refusal_routes_round_evidence as table
        from tests.test_refusal_route_census import refusal_route_census

        unswept = [
            site
            for site in refusal_route_census(ROOT)
            if site.startswith("tools/round_evidence.py:")
        ]
        self.assertEqual((unswept, table.COMPLETE), ([], True))

    def test_each_consumer_hit_ends_with_an_exact_command(self) -> None:
        from tests.test_refusal_route_census import CONSUMER_HITS, raise_sites

        sites = raise_sites(ROOT)["tools/round_evidence.py"]
        routes = [
            (
                hit.function,
                site.tailed,
                re.findall(r"next_step\((ROUTE_\w+)\)", site.message),
            )
            for hit in CONSUMER_HITS["tools/round_evidence.py"]
            for site in sites
            if site.function == hit.function and site.message.startswith(hit.message)
        ]
        self.assertEqual(
            routes,
            [
                ("generate_round", True, ["ROUTE_COLLECT_CARDS"]),
                ("declare", True, ["ROUTE_SUCCESSOR_GUIDE"]),
                (
                    "repair_feasibility.exact_selection",
                    True,
                    ["ROUTE_REPAIR_PREFLIGHT"],
                ),
                ("round_gaps", True, []),
                ("round_gaps", True, []),
            ],
        )

    def test_every_toolkit_route_names_the_resolved_toolkit(self) -> None:
        # v164 CR-01 (IMPL-15 repair): a consumer runs the route from its own
        # repository, where a target-relative `python3 tools/...` does not exist.
        routes = {
            name: value
            for name, value in vars(evidence).items()
            if name.startswith("ROUTE_") and isinstance(value, str)
        }
        target_relative = sorted(
            name
            for name, value in routes.items()
            if value.startswith("python3 ")
            and not value.startswith("python3 <resolved-toolkit>/tools/")
        )
        self.assertEqual(
            (target_relative, routes["ROUTE_PLAN_ADMISSION"]),
            (
                [],
                "python3 <resolved-toolkit>/tools/round_evidence.py "
                "plan-admission --guide <guide> --wave <N>",
            ),
        )

    def test_a_host_gate_refusal_keeps_its_label_and_status_and_ends_with_the_lock(
        self,
    ) -> None:
        from tools import host_gate_lock

        refusals = []
        for raised in (
            host_gate_lock.HostGateInterrupted("interrupted"),
            host_gate_lock.HostGateBusy("held"),
            host_gate_lock.HostGateUnavailable("unavailable"),
        ):

            @contextlib.contextmanager
            def refusing(
                purpose: str, *, lock_class: str, error: Exception = raised
            ) -> Iterator[None]:
                raise error
                yield

            with (
                patch.object(host_gate_lock, "hold", refusing),
                self.assertRaises(evidence.HostGateRefusal) as caught,
                evidence._host_gate("fixture gate", "medium"),
            ):
                pass
            refusals.append(
                (caught.exception.label, caught.exception.status, str(caught.exception))
            )
        tail = (
            "gate-run recorded nothing; Next: python3 "
            "<resolved-toolkit>/tools/host_gate_lock.py status"
        )
        self.assertEqual(
            refusals,
            [
                ("HOST_GATE_INTERRUPTED", 130, f"interrupted; {tail}"),
                ("HOST_GATE_BUSY", 75, f"held; {tail}"),
                ("HOST_GATE_UNAVAILABLE", 78, f"unavailable; {tail}"),
            ],
        )


class RuntimeRegistryTests(unittest.TestCase):
    """IMPL-3: the delegation route reads a registry, not a two-valued literal."""

    def test_an_unregistered_runtime_is_refused_by_name_not_routed(self) -> None:
        # The whole point of the registry: `!= "codex"` sent an unregistered
        # third runtime down the branch that means the orchestrator's own
        # harness. Every route that used to make that comparison now refuses.
        for call in (
            {"runtime": "gemini", "arguments": {"model": "claude-opus-5", "e": "x"}},
            {"runtime": "", "arguments": {"model": "claude-opus-5"}},
            {"arguments": {"model": "claude-opus-5", "effort": "xhigh"}},
        ):
            for reader in (evidence.launch_pair, evidence.launch_degradation_reason):
                with (
                    self.subTest(call=call, reader=reader.__name__),
                    self.assertRaisesRegex(
                        evidence.RoundEvidenceError, "UNREGISTERED_RUNTIME"
                    ),
                ):
                    reader(call)
        with self.assertRaises(evidence.RoundEvidenceError) as caught:
            evidence.registered_runtime("gemini")
        message = str(caught.exception)
        self.assertIn("'gemini'", message)
        for name in evidence.RUNTIME_REGISTRY:
            self.assertIn(name, message)

    def test_a_one_entry_registry_still_refuses_an_unregistered_name(self) -> None:
        # Edge case: refusal is not "no alternative branch exists" — it is the
        # absence of an entry, which holds when exactly one entry is registered.
        only = {"codex": evidence.RUNTIME_REGISTRY["codex"]}
        with patch.object(evidence, "RUNTIME_REGISTRY", only):
            self.assertIs(evidence.registered_runtime("codex"), only["codex"])
            with self.assertRaisesRegex(
                evidence.RoundEvidenceError, "UNREGISTERED_RUNTIME: 'claude'"
            ):
                evidence.registered_runtime("claude")

    def test_every_entry_declares_the_properties_a_launch_reads(self) -> None:
        contract = (ROOT / "references/runtime-execution.md").read_text()
        for name, entry in evidence.RUNTIME_REGISTRY.items():
            with self.subTest(runtime=name):
                self.assertEqual(entry.name, name)
                self.assertIn(entry.runtime_family, {"antigravity", "claude", "codex"})
                self.assertIn(entry.advisory_section, contract)
                self.assertIn(entry.pair_source, ("arguments", "argv", "swarm"))
                self.assertTrue(entry.capabilities <= set(evidence.CAPABILITIES))
                self.assertTrue(entry.capabilities)
                self.assertTrue(hasattr(entry.adapter, "read_writers"))
                for sandbox in entry.sandboxes:
                    self.assertIn(sandbox, ("read-only", "workspace-write"))

    def test_an_antigravity_writer_call_is_refused_before_the_family_branches(
        self,
    ) -> None:
        # `declare` admits implementation on agy, then reads the pair: the swarm
        # refusal lands before the `runtime_family == "claude"` and
        # `catalogue_probe is not None` branches, neither of which is agy's.
        with tempfile.TemporaryDirectory() as directory:
            plan = Path(directory) / "guide.md"
            plan.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
            call = {
                "agent": "Agent 1",
                "runtime": "antigravity",
                "arguments": {"model": "gemini-4-neon-high"},
            }
            with self.assertRaises(evidence.RoundEvidenceError) as caught:
                evidence.declare(plan, 1, [call], Path(directory) / "d.json")
        self.assertEqual(str(caught.exception).split(":", 1)[0], "SWARM_PAIR_SOURCE")

    def test_resolve_delegated_pair_refuses_an_unregistered_runtime(self) -> None:
        catalogue = model_catalogue_fixture()
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "UNREGISTERED_RUNTIME: 'gemini'"
        ):
            evidence.resolve_delegated_pair("gemini", "high", "default", catalogue)
        # It never falls back to the orchestrator's own pair, and the runtime
        # that resolves from the launch call rather than a catalogue says so.
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "UNRESOLVED_DELEGATED_PAIR"
        ):
            evidence.resolve_delegated_pair("claude", "high", "default", catalogue)
        self.assertEqual(
            evidence.resolve_delegated_pair("codex", "high", "default", catalogue),
            resolve_codex_pair("high", "default", catalogue),
        )

    def test_the_capability_floor_refuses_verification_and_admits_implementation(
        self,
    ) -> None:
        # The floor's own edge case: one registered non-orchestrator runtime,
        # refused for verification and admitted for implementation.
        for capability in evidence.DELEGABLE_CAPABILITIES:
            with self.subTest(capability=capability):
                self.assertIs(
                    evidence.admit_capability("codex", capability),
                    evidence.RUNTIME_REGISTRY["codex"],
                )
        for capability in evidence.ORCHESTRATOR_ONLY_CAPABILITIES:
            with self.subTest(capability=capability):
                with self.assertRaisesRegex(
                    evidence.RoundEvidenceError, "CAPABILITY_NOT_DELEGABLE"
                ):
                    evidence.admit_capability("codex", capability)
                self.assertIs(
                    evidence.admit_capability("claude", capability),
                    evidence.RUNTIME_REGISTRY["claude"],
                )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "UNKNOWN_CAPABILITY: 'deployment'"
        ):
            evidence.admit_capability("claude", "deployment")

    def test_protected_capabilities_require_the_declared_same_host_family(self) -> None:
        for capability in evidence.ORCHESTRATOR_ONLY_CAPABILITIES:
            with self.subTest(capability=capability, family="codex"):
                self.assertIs(
                    evidence.admit_capability(
                        "codex", capability, orchestrator_runtime="codex"
                    ),
                    evidence.RUNTIME_REGISTRY["codex"],
                )
            for execution, host in (
                ("claude", "claude-code"),
                ("claude-code", "claude"),
            ):
                with self.subTest(
                    capability=capability, execution=execution, host=host
                ):
                    self.assertIs(
                        evidence.admit_capability(
                            execution,
                            capability,
                            orchestrator_runtime=host,
                        ),
                        evidence.RUNTIME_REGISTRY[execution],
                    )
            for execution, host in (("codex", "claude"), ("claude-code", "codex")):
                with (
                    self.subTest(capability=capability, execution=execution, host=host),
                    self.assertRaisesRegex(
                        evidence.RoundEvidenceError, "CAPABILITY_NOT_DELEGABLE"
                    ),
                ):
                    evidence.admit_capability(
                        execution,
                        capability,
                        orchestrator_runtime=host,
                    )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "UNREGISTERED_RUNTIME: 'gemini'"
        ):
            evidence.admit_capability(
                "codex", "verification", orchestrator_runtime="gemini"
            )

    def test_an_admission_refuses_a_verifier_record_from_a_delegated_runtime(
        self,
    ) -> None:
        # The floor live rather than only unit-tested: `admitted_state` reads a
        # *verifier's* own native record, so a delegated one is refused there.
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        verifier = Path(directory.name) / "verifier.jsonl"
        verifier.write_text(json.dumps({"model": "m", "effort": "high"}))
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "CAPABILITY_NOT_DELEGABLE: 'verification'"
        ):
            evidence.admitted_state(ROOT, {}, "codex", verifier, "exec", "verdict")


# IMPL-3: the capability floor is declared text in the runtime contract, and each
# of its five clauses is read on its own so hollowing out any one of them reddens
# by name. `tests/test_codex_wave.py` reads the three orchestrator-only clauses
# through this same reader; the two delegable clauses are read below.
CAPABILITY_FLOOR_HEADING = "### Delegated capability floor"
CAPABILITY_FLOOR_CLAUSES = {
    "implementation delegation": (
        "**Implementation may be delegated to any registered runtime.**"
    ),
    "probe delegation": "**Probes may be delegated to any registered runtime.**",
    "guide-authoring floor": (
        "**Guide authoring never leaves the orchestrator's own runtime.**"
    ),
    "verification floor": (
        "**Verification never leaves the orchestrator's own runtime.**"
    ),
    "review floor": "**Review never leaves the orchestrator's own runtime.**",
}


def capability_floor_defect(text: str, clause: str) -> str | None:
    """Read one named capability-floor clause out of the contract's own section."""

    if clause not in CAPABILITY_FLOOR_CLAUSES:
        raise KeyError(clause)
    heading = "\n" + CAPABILITY_FLOOR_HEADING + "\n"
    if heading not in text:
        return f"the {CAPABILITY_FLOOR_HEADING!r} section is missing"
    body = text.split(heading, 1)[1]
    body = body.split("\n## ", 1)[0]
    if " ".join(CAPABILITY_FLOOR_CLAUSES[clause].split()) not in " ".join(body.split()):
        return f"the capability floor omits the {clause}"
    return None


def runtime_contract_text() -> str:
    return (ROOT / "references/runtime-execution.md").read_text(encoding="utf-8")


class CapabilityFloorTextTests(unittest.TestCase):
    """One reader per delegable clause; the floor's other three live next door."""

    def assert_clause_is_load_bearing(self, clause: str) -> None:
        text = runtime_contract_text()
        self.assertIsNone(capability_floor_defect(text, clause))
        hollowed = text.replace(
            CAPABILITY_FLOOR_CLAUSES[clause], "delegation is decided per turn"
        )
        self.assertNotEqual(hollowed, text)
        self.assertEqual(
            capability_floor_defect(hollowed, clause),
            f"the capability floor omits the {clause}",
        )

    def test_implementation_may_be_delegated_to_any_registered_runtime(self) -> None:
        self.assert_clause_is_load_bearing("implementation delegation")

    def test_probes_may_be_delegated_to_any_registered_runtime(self) -> None:
        self.assert_clause_is_load_bearing("probe delegation")

    def test_a_missing_floor_section_is_named_rather_than_passed(self) -> None:
        self.assertEqual(
            capability_floor_defect("no floor here", "probe delegation"),
            f"the {CAPABILITY_FLOOR_HEADING!r} section is missing",
        )


class BudgetApprovalThreadingTests(unittest.TestCase):
    """Each entry that replays a chain hands it exactly the approvals its input names."""

    APPROVALS = (
        "docs/audits/operator-decisions-b.md",
        "docs/cycle-state/a-decisions.md",
    )

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        (self.root / "guide.md").write_text("guide text", encoding="utf-8")

    def test_a_context_free_dispatch_replays_under_its_approvals(self) -> None:
        for approvals, expected in ((self.APPROVALS, list(self.APPROVALS)), ((), [])):
            with (
                self.subTest(approvals=approvals),
                patch.object(evidence, "physical_path", return_value="guide.md"),
                patch.object(evidence, "read_artifact", return_value="guide text"),
                patch.object(evidence, "_oracle_ledger", return_value=Path("l.md")),
                patch.object(evidence, "_oracle_dispatch_reading") as reading,
                patch.object(evidence, "repair_feasibility", return_value=()),
            ):
                if approvals:
                    evidence.repair_dispatch_context(
                        self.root,
                        "guide.md",
                        "v.md",
                        None,
                        ["IMPL-1"],
                        None,
                        budget_amendments=approvals,
                    )
                else:
                    evidence.repair_dispatch_context(
                        self.root, "guide.md", "v.md", None, ["IMPL-1"], None
                    )
                self.assertEqual(
                    expected, list(reading.call_args.args[5]), reading.call_args
                )

    def test_a_recorded_context_keeps_its_own_approvals(self) -> None:
        guide, verification = "docs/impl-guides/guide.md", "v.md"
        context = {
            "launch_admitted": True,
            "attempted_cards": [f"{identity(guide)}#IMPL-1"],
            "inputs": {
                "guide": guide,
                "verification": verification,
                "ledger": "ledger.md",
                "supplement": None,
                "budget_amendments": ["docs/audits/operator-decisions-recorded.md"],
            },
        }
        path = self.root / "context.json"
        path.write_text(evidence.canonical_json(context), encoding="utf-8")
        with (
            patch.object(evidence, "repair_preflight", return_value=context) as replay,
            patch.object(evidence, "_oracle_dispatch_reading") as reading,
            patch.object(evidence, "repair_feasibility", return_value=()),
        ):
            evidence.repair_dispatch_context(
                self.root,
                guide,
                verification,
                None,
                ["IMPL-1"],
                path,
                budget_amendments=self.APPROVALS,
            )
        self.assertEqual(
            ["docs/audits/operator-decisions-recorded.md"],
            replay.call_args.kwargs["budget_amendments"],
        )
        reading.assert_not_called()

    def test_the_dispatch_reading_asks_the_attempt_check_for_a_wave(self) -> None:
        for approvals, expected in ((self.APPROVALS, list(self.APPROVALS)), ((), [])):
            with (
                self.subTest(approvals=approvals),
                patch.object(
                    evidence, "repair_preflight", return_value={"reason": None}
                ) as check,
            ):
                evidence._oracle_dispatch_reading(
                    self.root, "guide.md", "v.md", Path("l.md"), [], approvals
                )
                self.assertEqual(
                    expected, list(check.call_args.kwargs["budget_amendments"])
                )
                self.assertTrue(check.call_args.kwargs["wave"])

    def test_the_final_close_admission_replays_under_its_approvals(self) -> None:
        for approvals, expected in ((self.APPROVALS, list(self.APPROVALS)), ((), [])):
            with (
                self.subTest(approvals=approvals),
                patch.object(evidence, "physical_path", return_value="guide.md"),
                patch.object(evidence, "read_artifact", return_value="guide text"),
                patch.object(evidence, "_oracle_ledger", return_value=Path("l.md")),
                patch.object(
                    evidence, "repair_preflight", return_value={"launch_admitted": True}
                ) as replay,
            ):
                if approvals:
                    errors = evidence.oracle_attempt_errors(
                        self.root, "guide.md", "v.md", None, ["IMPL-1"], approvals
                    )
                else:
                    errors = evidence.oracle_attempt_errors(
                        self.root, "guide.md", "v.md", None, ["IMPL-1"]
                    )
                self.assertEqual([], errors)
                self.assertEqual(
                    expected, list(replay.call_args.kwargs["budget_amendments"])
                )

    def test_declare_hands_its_approvals_to_the_dispatch_context(self) -> None:
        class Stop(Exception):
            pass

        for approvals, expected in ((self.APPROVALS, list(self.APPROVALS)), ((), [])):
            with (
                self.subTest(approvals=approvals),
                patch.object(evidence, "git", return_value=f"{self.root}\n".encode()),
                patch.object(evidence, "repair_guide_text", return_value="guide text"),
                patch.object(
                    evidence, "repair_dispatch_context", side_effect=Stop
                ) as context,
                self.assertRaises(Stop),
            ):
                if approvals:
                    evidence.declare(
                        self.root / "guide.md",
                        1,
                        [],
                        self.root / "out.json",
                        None,
                        verification="v.md",
                        budget_amendments=approvals,
                    )
                else:
                    evidence.declare(
                        self.root / "guide.md",
                        1,
                        [],
                        self.root / "out.json",
                        None,
                        verification="v.md",
                    )
            self.assertEqual(
                expected, list(context.call_args.kwargs["budget_amendments"])
            )

    def test_the_declare_and_plan_admission_clis_pass_two_paths_in_order(self) -> None:
        flags = [
            part for path in self.APPROVALS for part in ("--budget-amendment", path)
        ]
        commands = {
            "declare": ["--guide", str(self.root / "guide.md"), "--wave", "1"]
            + ["--calls", "calls.json", "--output", "out.json"],
            "plan-admission": ["--guide", str(self.root / "guide.md")]
            + ["--root", str(self.root), "--wave", "1"],
        }
        for command, arguments in commands.items():
            for given, expected in ((flags, list(self.APPROVALS)), ([], [])):
                with (
                    self.subTest(command=command, given=given),
                    patch.object(evidence, "read_calls", return_value=[]),
                    patch.object(evidence, "declare", return_value={}) as declared,
                    patch.object(
                        evidence, "repair_guide_text", return_value="guide text"
                    ),
                    patch.object(evidence, "repair_dispatch_context") as context,
                    patch.object(
                        evidence, "plan_admission", return_value={"refusals": []}
                    ),
                    redirect_stdout(io.StringIO()),
                ):
                    code = evidence.main(
                        [command, *arguments, "--verification", "v.md", *given]
                    )
                    self.assertEqual(0, code)
                    received = (
                        declared.call_args.kwargs
                        if command == "declare"
                        else context.call_args.kwargs
                    )
                    self.assertEqual(expected, list(received["budget_amendments"]))


if __name__ == "__main__":
    unittest.main()
