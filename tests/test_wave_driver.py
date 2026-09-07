"""The wave boundary is one tool, driven by a fixture two-agent wave.

`IMPL-14` and `IMPL-20` of the round-13 package
(`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08`,
`#OP-17`). The boundary was 298 lines of session scratch rewritten every round
since round 5, so the subject here is what that scratch kept getting wrong: which
`## Execution plan` a slice reads, whether a brief exists per plan agent, whether
`prepare` launches anything, whether a failing step stops the chain and is named,
and whether a finished wave's worktrees are reclaimed only where all four proofs
hold.

Every delegated step runs as a real subprocess against a stub toolkit, so the
tool's own ordering and exit-status reading are what is measured — never a mocked
call whose argv nobody checks. Two of the four composed argvs are handed back to
the real tool's own `argparse` parser, so a flag this driver invents rather than
delegates reddens here.
"""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any

from tools import round_close, tier_honouring
from tools import wave_driver as subject

ROOT = Path(__file__).resolve().parents[1]

#: A guide whose *card body* quotes the plan heading at a line start, before the
#: real plan. An unanchored search and a first-occurrence anchored search both
#: return the card; only the last line-anchored occurrence is the plan.
GUIDE = """*fixture*

# Implementation guide — the wave driver's fixture

**Start profile:** default

### IMPL-1: The card that quotes the plan heading

**Wave:** 1
**Reasoning tier:** standard

#### What to do

Slice the guide at its own plan heading, which reads:

## Execution plan

- **Agent 9 — Workstream Z: the decoy** — IMPL-9 — files: `src/decoy.py` — \
complexity: S — reasoning: economy

#### Scope
- Files: `src/a.py`
- New files: none

### IMPL-2: The second card

**Wave:** 1
**Reasoning tier:** standard

#### What to do

Write the second file.

#### Scope
- Files: `src/b.py`
- New files: none

### IMPL-3: The next wave's card

**Wave:** 2
**Reasoning tier:** high

#### Scope
- Files: `src/c.py`
- New files: none

### Hazards for the writers

1. **Targeted tests only.** Run the modules the card names.

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: alpha** — IMPL-1 — files: `src/a.py` — complexity: S \
— reasoning: standard
- **Agent 2 — Workstream B: beta** — IMPL-2 — files: `src/b.py` — complexity: S \
— reasoning: standard

### Guide execution wave 2 (after wave 1)
- **Agent 3 — Workstream C: gamma** — IMPL-3 — files: `src/c.py` — complexity: S \
— reasoning: high

## Handoff
- Next: `none`
"""

GUIDE_PATH = "docs/impl-guides/fixture-impl-guide-20260907-1400.md"

STUB = """#!/usr/bin/env python3
import json, os, pathlib, sys
log = pathlib.Path(os.environ["WAVE_DRIVER_STUB_LOG"])
records = json.loads(log.read_text()) if log.exists() else []
records.append({"tool": pathlib.Path(__file__).name, "argv": sys.argv[1:]})
log.write_text(json.dumps(records))
raise SystemExit(int(os.environ.get("WAVE_DRIVER_STUB_EXIT_" + \
pathlib.Path(__file__).stem.upper(), "0")))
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


class PlanSectionAnchoringTests(unittest.TestCase):
    """`OP-12`: the plan slice anchors at a line start and takes the last one."""

    def test_the_last_line_anchored_occurrence_is_the_plan(self) -> None:
        section = subject.plan_section(GUIDE)
        self.assertIn("Agent 1 — Workstream A: alpha", section)
        self.assertNotIn("the decoy", section)

    def test_the_fixture_discriminates_because_a_card_quotes_the_heading(self) -> None:
        """The negative case: a first-occurrence slice reads the card's body."""

        first = GUIDE.index(subject.PLAN_HEADING)
        last = GUIDE.rindex("\n" + subject.PLAN_HEADING) + 1
        self.assertLess(first, last, "the fixture no longer quotes the heading twice")
        self.assertIn("the decoy", GUIDE[first:last])

    def test_the_section_stops_at_the_next_top_level_heading(self) -> None:
        self.assertNotIn("## Handoff", subject.plan_section(GUIDE))

    def test_a_guide_without_a_plan_is_refused(self) -> None:
        with self.assertRaises(subject.WaveDriverError):
            subject.plan_section("# no plan here\n")


class GitFixture(unittest.TestCase):
    """One repository per test, with git available or the case skipped."""

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the wave driver drives real git")

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.root = self.directory / "repository"
        (self.root / "src").mkdir(parents=True)
        (self.root / "docs" / "impl-guides").mkdir(parents=True)
        git(self.root, "init", "--quiet", "--initial-branch", "main")
        git(self.root, "config", "user.email", "wave@example.com")
        git(self.root, "config", "user.name", "Wave")
        (self.root / GUIDE_PATH).write_text(GUIDE, encoding="utf-8")
        for name in ("a.py", "b.py", "c.py"):
            (self.root / "src" / name).write_text(f"# {name}\n", encoding="utf-8")
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--message", "fixture base")
        self.base = git(self.root, "rev-parse", "HEAD")
        self.records_root = self.directory / "runs"

    def prepare(self, wave: int = 1, run_id: str = "run-1") -> dict[str, Any]:
        code, out, err = drive(
            "prepare",
            GUIDE_PATH,
            str(wave),
            self.base,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            run_id,
            "--json",
        )
        self.assertEqual(0, code, err)
        return dict(json.loads(out))


class PrepareRendersOneBriefPerAgentTests(GitFixture):
    """`OP-08`: a brief per plan agent, the launch input, and no launch."""

    def test_a_two_agent_wave_renders_two_briefs_and_prints_the_launch_input(
        self,
    ) -> None:
        code, out, err = drive(
            "prepare",
            GUIDE_PATH,
            "1",
            self.base,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            "run-1",
        )
        self.assertEqual(0, code, err)
        printed = out.strip()
        self.assertEqual(
            printed, str(self.records_root / "run-1" / "launch-input.json")
        )
        declared = json.loads(Path(printed).read_text(encoding="utf-8"))
        self.assertEqual(declared["wave"], 1)
        self.assertEqual(declared["base"], self.base)
        self.assertEqual(
            [agent["cards"] for agent in declared["agents"]],
            [["IMPL-1"], ["IMPL-2"]],
        )
        briefs = sorted(
            path.name for path in (self.records_root / "run-1" / "briefs").iterdir()
        )
        self.assertEqual(
            briefs,
            ["agent1-workstream-A.brief.txt", "agent2-workstream-B.brief.txt"],
        )

    def test_each_brief_carries_the_prefix_the_base_and_its_own_cards(self) -> None:
        record = self.prepare()
        first = Path(record["agents"][0]["brief"]).read_text(encoding="utf-8")
        second = Path(record["agents"][1]["brief"]).read_text(encoding="utf-8")
        self.assertIn("Worker protocol SHA256: sha256:", first)
        self.assertIn(self.base, first)
        self.assertIn("references/untrusted-content.md", first)
        self.assertIn("### IMPL-1: The card that quotes the plan heading", first)
        self.assertNotIn("### IMPL-2: The second card", first)
        self.assertIn("### IMPL-2: The second card", second)
        self.assertIn("### Hazards for the writers", first)
        self.assertIn("Agent 1 — Workstream A: alpha", first)

    def test_a_brief_owns_only_its_own_agent_line_files(self) -> None:
        record = self.prepare()
        self.assertEqual(record["agents"][0]["files"], ["src/a.py"])
        self.assertEqual(record["agents"][1]["files"], ["src/b.py"])
        self.assertIn(
            "create or modify NOTHING else",
            Path(record["agents"][0]["brief"]).read_text(encoding="utf-8"),
        )

    def test_prepare_launches_nothing(self) -> None:
        """The call belongs to the host harness: no worktree, no agent, no commit."""

        before = git(self.root, "worktree", "list", "--porcelain")
        record = self.prepare()
        self.assertFalse(record["launched"])
        self.assertEqual(before, git(self.root, "worktree", "list", "--porcelain"))
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assertEqual(self.base, git(self.root, "rev-parse", "HEAD"))

    def test_a_short_base_is_refused_before_anything_is_written(self) -> None:
        code, _, err = drive(
            "prepare",
            GUIDE_PATH,
            "1",
            self.base[:7],
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            "run-1",
        )
        self.assertEqual(2, code)
        self.assertIn("WAVE_DRIVER_BASE", err)
        self.assertFalse(self.records_root.exists())

    def test_a_wave_the_plan_does_not_carry_is_refused(self) -> None:
        code, _, err = drive(
            "prepare",
            GUIDE_PATH,
            "7",
            self.base,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            "run-7",
        )
        self.assertEqual(2, code)
        self.assertIn("guide has no wave 7", err)

    def test_a_card_the_plan_names_but_the_guide_lacks_is_refused(self) -> None:
        broken = GUIDE.replace(
            "### IMPL-2: The second card", "### IMPL-8: The renamed card", 1
        )
        (self.root / GUIDE_PATH).write_text(broken, encoding="utf-8")
        code, _, err = drive(
            "prepare",
            GUIDE_PATH,
            "1",
            self.base,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            "run-1",
        )
        self.assertEqual(2, code)
        self.assertIn("names cards absent from the guide: IMPL-2", err)


class StubToolkitFixture(GitFixture):
    """A toolkit whose four delegates are real subprocesses recording their argv."""

    TOOLS = (
        "round_close.py",
        "round_evidence.py",
        "worker_terminal_record.py",
        "tier_honouring.py",
        "context_budget_rerecord.py",
        "wave_driver.py",
    )

    def setUp(self) -> None:
        super().setUp()
        self.toolkit = self.directory / "stub-toolkit"
        (self.toolkit / "tools").mkdir(parents=True)
        for name in self.TOOLS:
            (self.toolkit / "tools" / name).write_text(STUB, encoding="utf-8")
        self.log = self.directory / "stub-log.json"
        os.environ["WAVE_DRIVER_STUB_LOG"] = str(self.log)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_LOG", None)
        self.records = self.directory / "launch-records"
        self.records.mkdir()
        for name in ("manifest.json", "terminal-records.json", "inventory.bin"):
            (self.directory / name).write_bytes(b"{}")
        self.prepare()

    def calls(self) -> list[dict[str, Any]]:
        return list(json.loads(self.log.read_text())) if self.log.exists() else []

    def close(self, *extra: str) -> tuple[int, dict[str, Any]]:
        code, out, err = drive(
            "close",
            "1",
            "run-1",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
            "--writer",
            self.base,
            "--capture",
            str(self.directory / "capture.json"),
            "--admitted-head",
            self.base,
            "--manifest",
            str(self.directory / "manifest.json"),
            "--terminal-records",
            str(self.directory / "terminal-records.json"),
            "--changed-inventory",
            str(self.directory / "inventory.bin"),
            "--records",
            str(self.records),
            *extra,
        )
        self.assertNotEqual(2, code, err)
        return code, dict(json.loads(out))


class CloseRunsTheOrderedStepsTests(StubToolkitFixture):
    """`OP-08`: one ordered pass, every exit status read, first failure named."""

    def test_the_whole_wave_closes_in_the_documented_order(self) -> None:
        code, result = self.close()
        self.assertEqual(0, code)
        self.assertEqual("ok", result["status"])
        self.assertIsNone(result["failed_step"])
        self.assertEqual(
            [step["step"] for step in result["steps"]],
            [
                "re-test",
                "integrate",
                "reclaim",
                "context",
                "install",
                "commit",
                "collect",
                "gate",
                "honouring",
                "prepare-next",
            ],
        )
        self.assertEqual(
            [step["step"] for step in result["steps"] if step["status"] == "ok"],
            ["integrate", "reclaim", "collect", "gate", "honouring"],
        )

    def test_a_step_with_no_declared_input_is_skipped_with_its_reason(self) -> None:
        _, result = self.close()
        skipped = {
            step["step"]: step["detail"]
            for step in result["steps"]
            if step["status"] == "skipped"
        }
        self.assertEqual(
            sorted(skipped), ["commit", "context", "install", "prepare-next", "re-test"]
        )
        self.assertIn("--retest", skipped["re-test"])
        self.assertIn("--final", skipped["install"])
        self.assertIn("--next", skipped["prepare-next"])

    def test_each_delegate_is_the_real_tool_with_arguments_it_accepts(self) -> None:
        self.close()
        by_tool = {call["tool"]: call["argv"] for call in self.calls()}
        self.assertEqual(
            sorted(by_tool),
            [
                "round_close.py",
                "round_evidence.py",
                "tier_honouring.py",
                "worker_terminal_record.py",
            ],
        )
        integrate = round_close._parser().parse_args(by_tool["round_close.py"])
        self.assertEqual(integrate.command, "integrate")
        self.assertEqual(integrate.base, self.base)
        self.assertEqual(integrate.writers, [self.base])
        honouring = tier_honouring._parser().parse_args(by_tool["tier_honouring.py"])
        self.assertEqual(honouring.mode, "check")
        self.assertEqual(honouring.wave, 1)
        self.assertEqual(
            by_tool["round_evidence.py"][:1] + by_tool["round_evidence.py"][-2:],
            ["collect", "--capture", str(self.directory / "capture.json")],
        )
        self.assertIn("--expected-base", by_tool["worker_terminal_record.py"])

    def test_the_first_failing_step_stops_the_chain_and_is_named(self) -> None:
        os.environ["WAVE_DRIVER_STUB_EXIT_ROUND_CLOSE"] = "3"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_EXIT_ROUND_CLOSE", None)
        code, result = self.close()
        self.assertEqual(1, code)
        self.assertEqual("failed", result["status"])
        self.assertEqual("integrate", result["failed_step"])
        self.assertEqual(
            [step["step"] for step in result["steps"]], ["re-test", "integrate"]
        )
        self.assertEqual(3, result["steps"][-1]["exit"])
        self.assertEqual([call["tool"] for call in self.calls()], ["round_close.py"])

    def test_reclamation_is_skipped_when_integration_never_ran(self) -> None:
        """No integration commit means nothing is proven, so nothing is removed."""

        os.environ["WAVE_DRIVER_STUB_EXIT_ROUND_CLOSE"] = "0"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_EXIT_ROUND_CLOSE", None)
        code, out, err = drive(
            "close",
            "1",
            "run-1",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
        )
        self.assertEqual(0, code, err)
        result = json.loads(out)
        reclaim = next(step for step in result["steps"] if step["step"] == "reclaim")
        self.assertEqual("skipped", reclaim["status"])
        self.assertIn("integration did not run", reclaim["detail"])
        self.assertIsNone(result["reclamation"])

    def test_the_final_wave_re_records_the_context_and_installs(self) -> None:
        (self.root / "install.sh").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (self.root / "install.sh").chmod(0o755)
        _, result = self.close("--final")
        statuses = {step["step"]: step["status"] for step in result["steps"]}
        self.assertEqual("ok", statuses["context"])
        self.assertEqual("ok", statuses["install"])
        self.assertIn(
            "context_budget_rerecord.py",
            " ".join(
                str(part)
                for step in result["steps"]
                if step["step"] == "context"
                for part in step["argv"]
            ),
        )

    def test_prepare_next_renders_the_following_wave_and_never_launches(self) -> None:
        _, result = self.close("--next", "2")
        step = next(step for step in result["steps"] if step["step"] == "prepare-next")
        self.assertEqual("ok", step["status"])
        self.assertEqual("prepare", step["argv"][2])
        self.assertEqual("2", step["argv"][4])

    def test_a_run_id_declaring_another_wave_is_refused(self) -> None:
        code, _, err = drive(
            "close",
            "2",
            "run-1",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
        )
        self.assertEqual(2, code)
        self.assertIn("declares wave 1, not 2", err)


class ReclaimWorktreesTests(GitFixture):
    """`OP-17`: the wave's own worktrees go back, and only with all four proofs."""

    def setUp(self) -> None:
        super().setUp()
        self.worktrees = self.root / ".claude" / "worktrees"
        self.outside = self.directory / "elsewhere"

    def cut(self, path: Path, commit: str | None = None) -> Path:
        git(self.root, "worktree", "add", "--detach", str(path), commit or self.base)
        return path.resolve()

    def reclaim(self, integration_head: str | None = None) -> dict[str, Any]:
        return subject.reclaim_worktrees(
            root=self.root,
            worktrees=self.worktrees,
            integration_head=integration_head or self.base,
        )

    def test_a_clean_integrated_worktree_is_removed_with_its_bytes(self) -> None:
        path = self.cut(self.worktrees / "wf_clean")
        result = self.reclaim()
        self.assertEqual(1, result["reclaimed_count"])
        self.assertGreater(result["reclaimed_bytes"], 0)
        self.assertEqual([str(path)], [row["worktree"] for row in result["removed"]])
        self.assertFalse(path.exists())

    def test_a_dirty_worktree_is_kept_and_the_reason_names_it(self) -> None:
        path = self.cut(self.worktrees / "wf_dirty")
        (path / "src" / "a.py").write_text("# edited\n", encoding="utf-8")
        result = self.reclaim()
        self.assertEqual(0, result["reclaimed_count"])
        self.assertEqual(
            [{"worktree": str(path), "reason": "worktree is dirty"}], result["kept"]
        )
        self.assertTrue(path.exists())

    def test_an_untracked_file_alone_keeps_the_worktree(self) -> None:
        path = self.cut(self.worktrees / "wf_untracked")
        (path / "scratch.txt").write_text("kept\n", encoding="utf-8")
        result = self.reclaim()
        self.assertEqual([str(path)], [row["worktree"] for row in result["kept"]])

    def test_a_locked_worktree_is_never_removed(self) -> None:
        path = self.cut(self.worktrees / "wf_locked")
        git(self.root, "worktree", "lock", str(path))
        result = self.reclaim()
        self.assertEqual(
            [{"worktree": str(path), "reason": "worktree is locked"}], result["kept"]
        )
        self.assertTrue(path.exists())

    def test_a_worktree_whose_bytes_are_not_integrated_is_kept(self) -> None:
        path = self.cut(self.worktrees / "wf_ahead")
        (path / "src" / "a.py").write_text("# produced\n", encoding="utf-8")
        git(path, "add", "--all", "--")
        git(path, "commit", "--quiet", "--message", "feat: not yet integrated")
        result = self.reclaim()
        self.assertEqual(0, result["reclaimed_count"])
        self.assertEqual(1, len(result["kept"]))
        self.assertIn("is not in", result["kept"][0]["reason"])

    def test_a_cherry_picked_writer_is_removed_by_patch_equivalence(self) -> None:
        path = self.cut(self.worktrees / "wf_cherry_picked")
        (path / "src" / "a.py").write_text("# produced\n", encoding="utf-8")
        git(path, "add", "--all", "--")
        git(path, "commit", "--quiet", "--message", "feat: integrated elsewhere")
        writer = git(path, "rev-parse", "HEAD")
        git(self.root, "cherry-pick", writer)
        integration_head = git(self.root, "rev-parse", "HEAD")

        result = self.reclaim(integration_head)

        self.assertEqual(1, result["reclaimed_count"])
        self.assertEqual([str(path)], [row["worktree"] for row in result["removed"]])
        self.assertFalse(path.exists())

    def test_a_worktree_outside_the_declared_root_is_never_touched(self) -> None:
        path = self.cut(self.outside / "wf_foreign")
        result = self.reclaim()
        self.assertEqual([], result["removed"])
        self.assertEqual([], result["kept"])
        self.assertTrue(path.exists())

    def test_the_primary_checkout_is_never_a_candidate(self) -> None:
        self.cut(self.worktrees / "wf_clean")
        result = self.reclaim()
        self.assertNotIn(str(self.root), [row["worktree"] for row in result["removed"]])
        self.assertTrue((self.root / "src" / "a.py").exists())


if __name__ == "__main__":  # pragma: no cover - direct invocation
    unittest.main()
