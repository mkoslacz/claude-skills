"""Second shard of `tests.test_wave_driver`, split off by whole TestCase.

`docs/audits/pragmatic-review-report-v73.md#CR-04`: the module ran 766 s at `4becae3` and
1,327–1,786 s in the three throttled runs at `740408f`, against the 1,800 s module bound.
The four `StubToolkitFixture` classes below (268 s of the module's 548 s run class by
class) move here unchanged. They reach the fixture classes of `tests.test_wave_driver`
through the module (`base`), never by importing a TestCase by name, which would collect
it a second time here; `tests.test_wave_driver` re-exports them by attribute.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager, nullcontext, redirect_stderr
from io import StringIO
from itertools import pairwise
from pathlib import Path
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import (
    claude_models,
    concurrent_test_run,
    context_packet,
    evidence_retention,
    host_gate_lock,
    round_close,
    round_evidence,
    tier_honouring,
    version_comparison,
    wave_driver as subject,
    standing_model,
)
from typing import Any
from unittest.mock import patch

from tests import test_wave_driver as base
from tests.test_standing_model import chosen
from tests.test_wave_driver import (
    GUIDE,
    GUIDE_PATH,
    LAUNCHABLE_GUIDE,
    ROOT,
    STUB,
    drive,
    git,
    tailed,
)


#: One whole gate of a real close. It logs which other gates ran beside it; the suite
#: also starts a waiter from another session and goes on once that waiter has queued.
HOST_GATE = """
import os, pathlib, signal, subprocess, sys, time
name, state = sys.argv[1], pathlib.Path(os.environ["CLOSE_GATE_STATE"])
active = state / "active"
beside = sorted(path.name for path in active.iterdir())
with (state / "gates.log").open("a") as log:
    log.write(f"{name} beside {beside}\\n")
(active / name).touch()
if name == "suite":
    foreign = {k: v for k, v in os.environ.items() if k != "PLUMBRULE_HOST_GATE_HOLDER"}
    with (state / "waiter.err").open("w") as err:
        subprocess.Popen(
            [sys.executable, os.environ["CLOSE_GATE_LOCK_TOOL"], "run", "--lock-class",
             "light", "--", sys.executable, __file__, "waiter"],
            env=foreign, stdout=subprocess.DEVNULL, stderr=err, start_new_session=True,
        )
    deadline = time.monotonic() + 60
    while "waits up to" not in (state / "waiter.err").read_text():
        assert time.monotonic() < deadline, "the waiter never queued"
        time.sleep(0.05)
    if os.environ["CLOSE_GATE_ENDING"] == "stop":
        os.kill(int(os.environ["CLOSE_GATE_DRIVER"]), signal.SIGTERM)
        time.sleep(4)
(active / name).unlink()
raise SystemExit(name == "suite" and os.environ["CLOSE_GATE_ENDING"] == "fail")
"""


def outcome_launch_plan() -> tuple[str, ...]:
    """The protected closing-outcome launch's fixed ordered steps."""

    return subject.OUTCOME_LAUNCH_STEPS


#: `launch-verify`'s route for a declared integration repair without its path.
ADOPT_ROUTE = (
    f"{subject.LAUNCH_VERIFY_ROUTE} --integration-path P "
    "--integration-repair 'P=REASON naming the commit'"
)

#: `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04`: `close` and `close-round` took the
#: integration declarations `launch-verify` checks before any step and checked none.
CLASS_HISTORY_SEEDS = (
    {
        "commit": "3093d90651c9dd4c38d94e6e8028669c01b0b46f",
        "paths": ("tools/wave_driver.py",),
        "sites": ("tools/wave_driver.py:4614", "tools/wave_driver.py:7137"),
    },
)


def class_history_sites(root: Path) -> list[str]:
    """`OP-04`'s sweep: module functions reading `inputs.integration_paths` unchecked."""

    path = "tools/wave_driver.py"
    functions = [
        node
        for node in ast.parse((root / path).read_text(encoding="utf-8")).body
        if isinstance(node, ast.FunctionDef)
    ]

    def reads(function: ast.FunctionDef) -> bool:
        return any(
            isinstance(node, ast.Attribute)
            and node.attr == "integration_paths"
            and isinstance(node.value, ast.Name)
            and node.value.id == "inputs"
            for node in ast.walk(function)
        )

    def calls(function: ast.FunctionDef, names: set[str]) -> bool:
        return any(
            isinstance(node, ast.Call) and getattr(node.func, "id", "") in names
            for node in ast.walk(function)
        )

    checkers = {"parse_integration_repairs"}.union(
        function.name
        for function in functions
        if calls(function, {"parse_integration_repairs"}) and not reads(function)
    )
    return [
        f"{path}:{function.lineno}"
        for function in functions
        if reads(function) and not calls(function, checkers)
    ]


#: A target mirroring this toolkit's test-depth owner, for the non-final close's
#: reach and lint steps: `tests.test_beta` reaches `tools/alpha.py` by import.
MIRROR_FILES = {
    "pyproject.toml": '[tool.mypy]\nfiles = ["tools"]\n',
    "tools/__init__.py": "",
    "tools/gate_depth.py": "# The mirror's test-depth owner.\n",
    "tools/alpha.py": "VALUE = 1\n",
    "tests/__init__.py": "",
    "tests/test_beta.py": (
        "import unittest\n\nfrom tools import alpha\n\n\n"
        "class AlphaTests(unittest.TestCase):\n"
        "    def test_value_is_an_integer(self) -> None:\n"
        "        self.assertIsInstance(alpha.VALUE, int)\n"
    ),
}


class CloseRoundTests(base.StubToolkitFixture):
    """`OP-04`: one command retains, commits, closes and gates a wave, or names its failing step."""

    READING = (
        "\n#### Reading at guide time\n\n"
        "`docs/audits/fixture.md#OP-01` — From the repository root: `echo reading-{n}`\n\n"
        "Value at emission: nothing\n"
    )
    COMMIT_EXIT = "WAVE_DRIVER_STUB_EXIT_LIFECYCLE_GATE_DISPATCH"
    PREPARE_CARDS_BY_TEST = {
        "test_the_final_handover_of_a_repair_subset_hands_launch_verify_every_collect_input": (
            "IMPL-1",
        ),
        "test_the_final_handover_of_a_repair_round_hands_launch_verify_its_verification_inputs": (
            "IMPL-1",
        ),
        "test_the_final_readings_follow_the_round_s_declared_card_subset": ("IMPL-1",),
        "test_close_round_readings_accept_the_read_how_lead": ("IMPL-1",),
        "test_close_round_final_runs_shell_readings_from_the_final_clone": ("IMPL-1",),
        "test_close_round_final_refuses_empty_reading_output": ("IMPL-1",),
        "test_close_round_final_records_nonzero_reading_output": ("IMPL-1",),
        "test_close_round_final_records_reading_timeout": ("IMPL-1",),
        "test_close_round_readings_accept_three_leads": ("IMPL-1",),
        "test_close_round_final_records_empty_reading_and_continues": (
            "IMPL-1",
            "IMPL-2",
        ),
        "test_close_round_final_records_definition_readings": ("IMPL-1",),
        "test_close_round_final_skip_readings_records_reason": ("IMPL-1",),
        "test_close_round_refuses_a_selected_card_without_a_reading_by_name": (
            "IMPL-1",
        ),
        "test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings": (
            "IMPL-1",
            "IMPL-2",
        ),
        "test_final_handover_uses_the_latest_collection_head_for_integration_base": (
            "IMPL-1",
        ),
        "test_real_single_wave_collection_is_admitted_from_the_handover_base": (
            "IMPL-1",
        ),
        "test_a_final_handover_carries_only_started_waves": (
            "IMPL-1",
            "IMPL-2",
        ),
        "test_a_repair_round_s_final_handover_hands_each_wave_s_collection_in_wave_order": (
            "IMPL-1",
        ),
        "test_a_final_close_reads_every_wave_of_its_attempt": ("IMPL-1", "IMPL-2"),
        "test_a_same_wave_redispatch_s_final_close_reads_its_first_pass": ("IMPL-2",),
    }

    #: Tests whose target is a consumer: no implicit gate, maybe a declared one.
    DECLARED_GATE = "test_a_declared_gate_"
    #: A declared gate that prints the host gate class and slots it runs under.
    GATE_SCRIPT = (
        "import json, os, pathlib, time\n"
        "lock = pathlib.Path(os.environ['PLUMBRULE_HOST_GATE_LOCK'])\n"
        "held = [json.loads(t) for f in lock.parent.glob('*slot-*') if (t := f.read_text())]\n"
        "print(held[0]['class'] + str(held[0]['slots']), flush=True)\n"
    )

    def declare_gate(self, **declaration: Any) -> None:
        path = self.root / round_evidence.INTEGRATION_GATE
        path.parent.mkdir(exist_ok=True)
        path.write_text(
            json.dumps(
                {
                    "schema": round_evidence.INTEGRATION_GATE_SCHEMA,
                    "argv": ["python3", "gate.py"],
                    "reason": "one core",
                    "lock_class": "light",
                    **declaration,
                }
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--", round_evidence.INTEGRATION_GATE)

    #: Prints one private line per changed source file, as a real comparison may.
    COMPARE_SCRIPT = (
        "import pathlib, sys\n"
        "old, new = map(pathlib.Path, sys.argv[-2:])\n"
        "for path in sorted((new / 'src').glob('*.py')):\n"
        "    if path.read_text() != (old / 'src' / path.name).read_text():\n"
        "        print(f'PRIVATE {path.name}')\n"
    )

    def declare_comparison(self, failing: bool = False) -> None:
        script = "raise SystemExit(3)\n" if failing else self.COMPARE_SCRIPT
        (self.root / "compare.py").write_text(script, encoding="utf-8")
        declaration = self.root / version_comparison.DECLARATION
        declaration.write_text(
            json.dumps(
                {
                    "schema": version_comparison.SCHEMA,
                    "argv": ["python3", "compare.py"],
                    "reason": "old editions built by both versions",
                    "lock_class": "light",
                }
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--", "compare.py", version_comparison.DECLARATION)

    TWO_WAVE_GATE_TEST = "test_a_declared_gate_is_read_before_the_round_s_first_wave"
    SECOND_WAVE_TEST = "test_a_final_handover_carries_only_started_waves"
    #: Tests whose target mirrors this toolkit: it carries `tools/gate_depth.py`,
    #: and `tests.test_beta` reaches `tools/alpha.py` through its import.
    MIRROR_TESTS = frozenset(
        {
            "test_a_non_final_close_refuses_a_red_reached_module_and_admits_its_repair",
            "test_the_two_reach_halves_of_a_close_run_under_one_hold",
        }
    )
    CROSS_MODULE_TEST = (
        "test_a_cross_module_wave_runs_the_full_gate_at_a_non_final_close"
    )
    SECOND_WAVE_TESTS = frozenset(
        {
            SECOND_WAVE_TEST,
            "test_a_repair_round_s_final_handover_hands_each_wave_s_collection_in_wave_order",
            "test_a_final_close_reads_every_wave_of_its_attempt",
            TWO_WAVE_GATE_TEST,
        }
    )

    def prepare(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        guide = self.root / GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        if (
            self._testMethodName
            == "test_confirmed_read_recovery_preserves_a_real_cycle_repair"
        ):
            text = "**Parent cycle:** `cycle.md`\n" + text
            (self.root / "cycle.md").write_text("# Cycle\n")
            (self.root / "execution.md").write_text(
                "# Ledger\n\n**Cycle plan:** `cycle.md`\n"
            )
            git(self.root, "add", "--", "cycle.md")
        if self._testMethodName == "test_close_round_final_records_definition_readings":
            text = text.replace("### IMPL-1:", "## Cards\n\n### IMPL-1:", 1)
        if self._testMethodName in {
            "test_close_round_final_gate_overlay_supplies_ignored_environment",
            "test_close_round_final_gate_without_overlay_cannot_import_ignored_environment",
        }:
            (self.root / "check.sh").write_text(
                "#!/bin/sh\nPYTHONPATH=.venv python3 -c 'import overlay_only'\n",
                encoding="utf-8",
            )
            (self.root / "check.sh").chmod(0o755)
        if self._testMethodName.startswith("test_close_round_final_gitlink_") or (
            self._testMethodName
            in {
                "test_close_round_final_gate_uses_pinned_gitlink",
                "test_close_round_final_gate_refuses_dirty_gitlink",
                "test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings",
            }
        ):
            self.gitlink = "gitlink with spaces"
            self.gitlink_revision = base.stage_gate_gitlink(self.root, self.gitlink)
            if self._testMethodName.endswith("_parameters"):
                base.stage_gitlink_module(self.root, self.gitlink)
        reading = self.READING
        if (
            self._testMethodName
            == "test_close_round_deduplicates_readings_before_preflight"
        ):
            reading = (
                "\n#### Reading at guide time\n\n"
                "`docs/fixture.md#OP-01` — Read how: `echo shared`\n"
                "`docs/fixture.md#OP-02` — From the repository root: `echo shared`\n\n"
                "Value at emission: shared\n"
            )
        if self._testMethodName == "test_close_round_readings_accept_the_read_how_lead":
            reading = reading.replace("From the repository root:", "Read how:").replace(
                "\n\nValue at emission: nothing",
                "\n`docs/audits/fixture.md#OP-01` — Read how: inspect the result manually\n\nValue at emission: nothing",
            )
        if self._testMethodName == "test_close_round_readings_accept_three_leads":
            reading = ""
        if self._testMethodName in self.SECOND_WAVE_TESTS:
            # The closed cards become wave 2, so wave 1 is an earlier wave of the plan.
            text = (
                text.replace("**Wave:** 2", "**Wave:** 0")
                .replace("**Wave:** 1", "**Wave:** 2")
                .replace("**Wave:** 0", "**Wave:** 1")
                .replace(
                    "### Guide execution wave 2 (after wave 1)",
                    "### Guide execution wave 0",
                )
                .replace(
                    "### Guide execution wave 1 (parallel)",
                    "### Guide execution wave 2 (after wave 1)",
                )
                .replace("### Guide execution wave 0", "### Guide execution wave 1")
            )
            kwargs["wave"] = 2
        if self._testMethodName == "test_a_final_close_reads_every_wave_of_its_attempt":
            text = text.replace("**Wave:** 2", "**Wave:** 3").replace(
                "### Guide execution wave 2 (after wave 1)",
                "### Guide execution wave 2 (after wave 1)\n\n"
                "- **Agent 4 — Workstream D: Operator decision** — IMPL-4 — "
                "files: none — complexity: M — reasoning: standard\n\n"
                "### Guide execution wave 3 (after wave 1)",
                1,
            )
            kwargs["wave"] = 3
        if (
            self._testMethodName
            == "test_close_round_final_runs_shell_readings_from_the_final_clone"
        ):
            reading = reading.replace(
                "echo reading-{n}", "value=$(printf READ) && printf '%s_OK' \"$value\""
            )
        for number in ("1", "2", "3"):
            source = f"{'abc'[int(number) - 1]}.py"
            files = f"- Files: `src/{source}`\n- New files: none\n"
            card_reading = (
                ""
                if self._testMethodName
                == "test_close_round_refuses_a_selected_card_without_a_reading_by_name"
                and number == "1"
                else reading
            )
            if (
                self._testMethodName
                == "test_close_round_final_records_definition_readings"
                and number == "1"
            ):
                card_reading += (
                    "\n#### Definition of Done\n"
                    "- [ ] **Bullet.** reading: `echo bullet` reports it.\n"
                    "- [ ] **Duplicate.** reading: `echo reading-1` repeats it.\n"
                    "- [ ] judgment: the verifier reads this.\n"
                )
            if self._testMethodName == "test_close_round_readings_accept_three_leads":
                lead, command = {
                    "1": ("From the repository root:", "repo"),
                    "2": ("From the toolkit root:", "toolkit"),
                    "3": ("Read how:", "how"),
                }[number]
                card_reading = (
                    "\n#### Reading at guide time\n\n"
                    f"`docs/fixture.md#OP-0{number}` — {lead} `echo {command}`\n\n"
                    "Value at emission: one lead\n"
                )
            text = text.replace(files, files + card_reading.format(n=number), 1)
        if self._testMethodName.startswith(self.DECLARED_GATE):
            git(self.root, "rm", "--quiet", "--", "tools/skill_payload_budget.py")
            (self.root / "gate.py").write_text(self.GATE_SCRIPT, encoding="utf-8")
            git(self.root, "add", "--", "gate.py")
            if "_absent_at_base" not in self._testMethodName:
                overrides: dict[str, Any] = {}
                if "_malformed_at_base" in self._testMethodName:
                    overrides = {"argv": []}
                elif self._testMethodName == self.TWO_WAVE_GATE_TEST:
                    overrides = {"lock_class": "heavy"}
                self.declare_gate(**overrides)
            if "_comparison" in self._testMethodName:
                self.declare_comparison("fails" in self._testMethodName)
        if self._testMethodName in (
            self.CROSS_MODULE_TEST,
            "test_a_declared_gate_runs_at_a_cross_module_non_final_close",
        ):
            text = text.replace(
                "### Guide execution wave 1 (parallel)",
                "### Guide execution wave 1 (parallel; cross-module)",
            )
        guide.write_text(text, encoding="utf-8")
        if self._testMethodName in self.MIRROR_TESTS:
            for relative, content in MIRROR_FILES.items():
                path = self.root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                git(self.root, "add", "--", relative)
        if (self.root / "check.sh").exists():
            git(self.root, "add", "--", "check.sh")
        git(self.root, "commit", "--quiet", "--all", "--message", "readings")
        self.base = git(self.root, "rev-parse", "HEAD")
        if self._testMethodName == self.TWO_WAVE_GATE_TEST:
            self.round_base = self.base
            self.declare_gate(lock_class="light")
            git(self.root, "commit", "--quiet", "--message", "wave 1 changes the class")
            self.changed_base = git(self.root, "rev-parse", "HEAD")
            git(self.root, "commit", "--quiet", "--allow-empty", "--message", "wave 1")
            self.base = git(self.root, "rev-parse", "HEAD")
        if (
            self._testMethodName
            == "test_operator_acts_start_after_writer_only_collection"
        ):
            integration_head = self.base
            writer_heads = []
            for name in ("redelivery-1", "redelivery-2"):
                target = self.root / "src" / f"{name}.py"
                target.write_text(f"{name}\n", encoding="utf-8")
                git(self.root, "add", "--", str(target.relative_to(self.root)))
                git(self.root, "commit", "--quiet", "--message", name)
                writer_heads.append(git(self.root, "rev-parse", "HEAD"))
            integration_owner = "orchestrator:integration-w1"
            writer_owner = "writer-x"
            integration_collection = self.records_root / "wave-0" / "integration.json"
            writer_collection = self.records_root / "wave-0" / "writers.json"
            integration_collection.parent.mkdir(parents=True, exist_ok=True)
            integration_collection.write_text(
                json.dumps(
                    {
                        "writers": [
                            {"owner": integration_owner, "final_head": integration_head}
                        ],
                        "receipts": [
                            {"owner": integration_owner, "final_head": integration_head}
                        ],
                        "manifest": {
                            "workers": [
                                {"owner": integration_owner, "role": "integration"}
                            ]
                        },
                    }
                ),
                encoding="utf-8",
            )
            writer_collection.write_text(
                json.dumps(
                    {
                        "writers": [
                            {"owner": writer_owner, "final_head": writer_heads[-1]}
                        ],
                        "receipts": [
                            {
                                "owner": writer_owner,
                                "expected_base": integration_head,
                                "final_head": writer_heads[-1],
                            }
                        ],
                        "manifest": {
                            "workers": [{"owner": writer_owner, "role": "writer"}]
                        },
                    }
                ),
                encoding="utf-8",
            )
            self.writer_reach_collections = (integration_collection, writer_collection)
            self.base = writer_heads[-1]
        if (
            self._testMethodName
            == "test_close_round_captures_inter_wave_operator_commits_and_hands_off_collections"
        ):
            earlier_head = self.base
            snapshot = round_evidence.capture(
                self.root,
                earlier_head,
                integration_owner="orchestrator:integration-w0",
            )
            earlier = self.records_root / "wave-0" / "collect.json"
            earlier.parent.mkdir(parents=True)
            earlier.write_text(
                json.dumps(
                    round_evidence.generate_round(
                        self.root,
                        "## Execution plan\n",
                        1,
                        [snapshot],
                        earlier_head,
                        integration_only=True,
                    ),
                    indent=2,
                    sort_keys=True,
                )
                + "\n",
                encoding="utf-8",
            )
            self.earlier_collection = earlier
            for number in (1, 2):
                act = self.root / "docs" / "cycle-state" / f"operator-act-{number}.md"
                act.parent.mkdir(parents=True, exist_ok=True)
                act.write_text(f"operator act {number}\n", encoding="utf-8")
                git(self.root, "add", "--", str(act.relative_to(self.root)))
                git(
                    self.root,
                    "commit",
                    "--quiet",
                    "--message",
                    f"operator act {number}",
                )
            self.base = git(self.root, "rev-parse", "HEAD")
        return super().prepare(*args, **kwargs)

    def setUp(self) -> None:
        super().setUp()
        model_evidence = claude_models.capture(self.claude_catalogue)
        capture = patch.object(claude_models, "capture", return_value=model_evidence)
        capture.start()
        self.addCleanup(capture.stop)
        os.environ["WAVE_DRIVER_STUB_COMMIT_INDEX"] = "1"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_COMMIT_INDEX", None)
        self.addCleanup(os.environ.pop, self.COMMIT_EXIT, None)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_GATE_RUN_EXIT", None)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_DELETED_PATH", None)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_RENAME_PATH", None)
        self.run_dir = self.records_root / "run-1"
        for name, edited in (("A", "a"), ("B", "b")):
            worktree = self.run_dir / "worktrees" / name
            # A repair subset provisions only its own agents' worktrees.
            if worktree.is_dir():
                (worktree / "src" / f"{edited}.py").write_text(
                    f"# {edited} edited\n", encoding="utf-8"
                )

    def close_round(
        self, *extra: str, wave: str = "1"
    ) -> tuple[int, dict[str, Any], str]:
        code, out, err = drive(
            "close-round",
            wave,
            "run-1",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
            "--records",
            str(self.records),
            "--skip",
            "retain=the fixture launched no workflow",
            "--skip",
            "commit=fixture omits commit",
            *extra,
        )
        return code, dict(json.loads(out)) if out else {}, err

    def intercept_integration_child(self) -> tuple[list[tuple[Path, list[str]]], Any]:
        selected: list[tuple[Path, list[str]]] = []
        real_run = subprocess.run

        def run(argv: Any, *args: Any, **kwargs: Any) -> Any:
            cwd = Path(kwargs.get("cwd", self.root))
            if (
                isinstance(argv, (list, tuple))
                and len(argv) > 1
                and Path(str(argv[1])).is_absolute()
                and Path(str(argv[1])).resolve()
                == (cwd / "tools" / "concurrent_test_run.py").resolve()
            ):
                modules = [
                    str(argv[index + 1])
                    for index, argument in enumerate(argv[:-1])
                    if argument == "--module"
                ]
                selected.append((cwd, modules))
                return subprocess.CompletedProcess(
                    argv, 0, "selected integration report\n", ""
                )
            return real_run(argv, *args, **kwargs)

        return selected, patch.object(subject.subprocess, "run", side_effect=run)

    def test_close_round_forwards_both_shared_attribution_flags(self) -> None:
        code, result, err = self.close_round(
            "--workspace-mode",
            "shared",
            "--shared-serial",
            "--authoritative-attribution",
        )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        gate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "worker_terminal_record.py"
        )
        self.assertIn("--shared-serial", gate)
        self.assertIn("--authoritative-attribution", gate)
        self.assertEqual(0, self.called("worker_terminal_record.py"))

    def test_close_round_refuses_shared_attribution_flags_without_shared_mode(
        self,
    ) -> None:
        for flag in ("--shared-serial", "--authoritative-attribution"):
            with self.subTest(flag=flag):
                self.log.write_text("[]", encoding="utf-8")
                code, result, err = self.close_round(flag)
                self.assertEqual(1, code)
                self.assertEqual("failed", result["status"])
                self.assertIn(flag, result["steps"][-1]["detail"] + err)

    def test_operator_acts_start_after_writer_only_collection(self) -> None:
        code, result, err = self.close_round(
            "--collection",
            str(self.writer_reach_collections[0]),
            "--collection",
            str(self.writer_reach_collections[1]),
        )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        operator_acts = next(
            step for step in result["steps"] if step["step"] == "operator-acts"
        )
        # The acts start at the writer-only collection's head, so the one
        # inter-wave commit captured is this wave's own reservation commit.
        collection = self.run_dir / "operator-acts.json"
        self.assertEqual(
            f"captured inter-wave commits in {collection}", operator_acts["detail"]
        )
        collected = json.loads(collection.read_text())
        self.assertEqual(
            [["execution.md"]],
            [receipt["actual_changed_paths"] for receipt in collected["receipts"]],
        )

    def test_close_round_isolated_mode_carries_neither_shared_flag(self) -> None:
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        gate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "worker_terminal_record.py"
        )
        self.assertNotIn("--shared-serial", gate)
        self.assertNotIn("--authoritative-attribution", gate)

    def names(self, result: dict[str, Any]) -> list[str]:
        return [step["step"] for step in result["steps"]]

    def handover(self) -> tuple[dict[str, str], str, list[str]]:
        """The handover's `- Key: value` fields, its next-command note and its fenced command words.

        A final close hands the verifier's launch to `publish` as `verify-inputs.json`:
        its words are that launch, as `publish` starts it, before the report's own values.
        """

        text = (self.run_dir / "close-round" / "handover.md").read_text()
        fields = dict(
            line[2:].split(": ", 1)
            for line in text.splitlines()
            if line.startswith("- ") and ": " in line
        )
        note = text.split("## Next command\n\n", 1)[1].split("\n\n```", 1)[0]
        words = shlex.split(text.split("```\n", 1)[1].split("\n```", 1)[0])
        inputs = self.run_dir / "close-round" / "verify-inputs.json"
        if words[2:3] == ["report-kit"] and inputs.is_file():
            tool = str(Path(words[1]).with_name("wave_driver.py"))
            flags = json.loads(inputs.read_text())["launch_verify"]
            words = [words[0], tool, "launch-verify", *flags]
            words += ["--report", "<implementation report path>"]
            words += ["--head", "<report commit>", "--model", "<family alias>"]
            words += ["--effort", "<effort>", "--run-nonce", "<nonce>"]
            words += ["--out", str(self.run_dir / "launch-verify")]
        return fields, note, words

    def handed(self, result: Mapping[str, Any]) -> list[str]:
        """The next command's words, or a final close's verifier launch."""

        words = shlex.split(result["next_command"])
        return self.handover()[2] if words[2:3] == ["report-kit"] else words

    def called(self, tool: str) -> int:
        return self.tools_called().count(tool)

    def tools_called(self) -> list[str]:
        return [
            f"{call['tool']} {call['argv'][0]}" for call in self.calls() if call["argv"]
        ]

    def collect_argv(self) -> list[str]:
        """The argv the last `round_evidence.py collect` call received."""

        return [
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][:1] == ["collect"]
        ][-1]

    @staticmethod
    def integration_arguments(argv: list[str]) -> list[str]:
        """Each `--integration-path`/`--integration-repair` flag of an argv with its value, in order."""

        return [
            part
            for flag, value in pairwise(argv)
            if flag in {"--integration-path", "--integration-repair"}
            for part in (flag, value)
        ]

    @staticmethod
    def own(argv: list[str]) -> tuple[list[str], str, str]:
        """The argv less the head and the integration capture each collect supplies itself."""

        head = argv.index("--admitted-head") + 1
        capture = len(argv) - argv[::-1].index("--capture")
        kept = [part for index, part in enumerate(argv) if index not in {head, capture}]
        return kept, argv[head], argv[capture]

    def launch_verify_from_handover(self, command: str) -> list[str]:
        """Commit a report, fill in a final handover's command, run it on the stub toolkit; its collect argv."""

        report = "docs/impl-guides/fixture-impl-report-20260907-1500.md"
        command_words = shlex.split(command.split(" (add --collection", 1)[0])
        if "--verification" in command_words:
            verification = command_words[command_words.index("--verification") + 1]
            verification_path = self.root / verification
            if not verification_path.exists():
                verification_path.parent.mkdir(parents=True, exist_ok=True)
                verification_path.write_text("# Verification\n", encoding="utf-8")
                git(self.root, "add", "--", verification)
                git(
                    self.root,
                    "commit",
                    "--quiet",
                    "--message",
                    "verification fixture",
                )
        rows = "".join(
            f"| `{GUIDE_PATH}#{card}` | implemented | change made |\n"
            for card in ("IMPL-1", "IMPL-2")
        )
        (self.root / report).write_text(
            "# report\n\n## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n" + rows,
            encoding="utf-8",
        )
        git(self.root, "add", "--", report)
        git(self.root, "commit", "--quiet", "--message", "report")
        target = self.directory / "verify-target"
        target.mkdir()
        printed = command.split(" (add --collection", 1)[0]
        for placeholder, value in (
            ("<implementation report path>", report),
            ("<report commit>", git(self.root, "rev-parse", "HEAD")),
            ("<family alias>", "opus"),
            ("<effort>", "xhigh"),
            ("<nonce>", "nonce-1"),
            ("<clean checkout at the report commit>", str(target)),
        ):
            printed = printed.replace(placeholder, shlex.quote(value))
        words = shlex.split(printed)
        self.assertEqual(
            [
                "python3",
                str(self.toolkit / "tools" / "wave_driver.py"),
                "launch-verify",
            ],
            words[:3],
        )
        collect_out = self.directory / "collect-out.json"
        collect_out.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "Agent 1"}],
                    "receipts": [],
                    "manifest": {"workers": []},
                    "terminal_records": [],
                }
            )
        )
        os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(collect_out)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_COLLECT_OUT", None)
        self.log.unlink(missing_ok=True)
        # In process, --toolkit is the printed script's own toolkit, and the fixture's
        # model catalogue stands in for the session's live one.
        code, out, err = drive(
            *words[2:],
            "--toolkit",
            str(self.toolkit),
            "--claude-catalogue",
            str(self.claude_catalogue),
        )
        self.assertEqual(0, code, (out, err))
        return self.collect_argv()

    def test_close_round_runs_its_steps_in_order_and_stops_at_the_first_failure(
        self,
    ) -> None:
        agents = ("agent-1", "agent-2")
        expected = [
            "retain",
            *(
                f"{kind}-{agent}"
                for agent in agents
                for kind in ("precommit", "stage", "commit", "capture")
            ),
            "close",
        ]
        declared = json.loads((self.run_dir / "launch-input.json").read_text())
        # A consumer-shaped non-final close keeps its steps and reads its wave.
        wave_plan = [*expected, "clone", "readings"]
        self.assertEqual(wave_plan, subject.close_round_plan(declared, False))
        self.assertEqual(
            [*expected, *subject.CLOSE_ROUND_FINAL_STEPS],
            subject.close_round_plan(declared, True),
        )

        os.environ[self.COMMIT_EXIT] = "7"
        code, result, _ = self.close_round()
        self.assertEqual(1, code)
        self.assertEqual("failed", result["status"])
        self.assertEqual("commit-agent-1", result["failed_step"])
        # Nothing after the failing step ran: no second writer, no integration.
        self.assertEqual(
            ["retain", "precommit-agent-1", "stage-agent-1", "commit-agent-1"],
            self.names(result),
        )
        self.assertEqual(
            [7], [s["exit"] for s in result["steps"] if s["status"] == "failed"]
        )
        self.assertEqual(0, self.called("round_close.py integrate"))
        directory = self.run_dir / "close-round"
        self.assertTrue((directory / "04-commit-agent-1.err").is_file())
        self.assertEqual(4, len(json.loads((directory / "steps.json").read_text())))
        fields, _, words = self.handover()
        self.assertEqual("failed at commit-agent-1", fields["Status"])
        self.assertEqual(
            ["close-round", "1", "run-1"], words[words.index("close-round") :][:3]
        )
        self.assertEqual(self.handed(result), words)

        # Repaired, the same invocation resumes and closes the wave.
        del os.environ[self.COMMIT_EXIT]
        code, result, _ = self.close_round()
        self.assertEqual(0, code, result)
        self.assertEqual(wave_plan, self.names(result))
        self.assertEqual({"skipped", "ok"}, {s["status"] for s in result["steps"]})
        self.assertEqual(
            ["retain"], [s["step"] for s in result["steps"] if s["status"] == "skipped"]
        )
        head = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(head, result["integration_head"])
        for agent in ("A", "B"):
            writer = git(self.run_dir / "worktrees" / agent, "rev-parse", "HEAD")
            self.assertNotEqual(self.base, writer)
        integrate = next(
            c
            for c in self.calls()
            if c["tool"] == "round_close.py" and c["argv"][0] == "integrate"
        )
        self.assertEqual(2, integrate["argv"].count("--writer"))
        fields, _, words = self.handover()
        self.assertEqual(
            [GUIDE_PATH, self.base, head, "ok"],
            [
                fields["Guide"],
                fields["Base"],
                fields["Integrated head"],
                fields["Status"],
            ],
        )
        self.assertEqual(
            ["prepare", GUIDE_PATH, "2", head], words[words.index("prepare") :][:4]
        )

        # A non-final close reads its wave in a clone; the final close owns the full gate.
        self.assertEqual(["close", "clone", "readings"], self.names(result)[-3:])
        self.assertEqual(
            "readings", json.loads((directory / "steps.json").read_text())[-1]["step"]
        )
        self.assertFalse({"full-gate", "quality-gate"} & set(self.names(result)))
        self.assertEqual(0, self.called("round_evidence.py gate-run"))

    def test_close_round_captures_orchestrator_commits_made_before_integration(
        self,
    ) -> None:
        lifecycle_path = self.root / "docs/impl-guides" / "between-waves.md"
        lifecycle_path.parent.mkdir(parents=True, exist_ok=True)
        lifecycle_path.write_text(
            "# Lifecycle report\n\n## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/fixture-impl-guide-20260907-1400.md#IMPL-1` "
            "| implemented | lifecycle update |\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", "docs/impl-guides/between-waves.md")
        git(self.root, "commit", "--quiet", "--message", "lifecycle update")
        orchestrator_head = git(self.root, "rev-parse", "HEAD")

        code, result, err = self.close_round()

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        integration_capture_path = self.run_dir / "capture-integration.json"
        integration_capture = json.loads(
            integration_capture_path.read_text(encoding="utf-8")
        )
        self.assertEqual(self.base, integration_capture["expected_base"])
        self.assertEqual(
            result["integration_head"], integration_capture["observed_head"]
        )
        self.assertIn(
            orchestrator_head,
            git(
                self.root, "rev-list", f"{self.base}..{result['integration_head']}"
            ).split(),
        )
        self.assertEqual(
            ["docs/impl-guides/between-waves.md"],
            [
                entry
                for entry in integration_capture["produced_entries"]
                if entry == "docs/impl-guides/between-waves.md"
            ],
        )
        integrate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        self.assertEqual(
            ["--capture-base", self.base],
            integrate[
                integrate.index("--capture-base") : integrate.index("--capture-base")
                + 2
            ],
        )
        arguments = self.collect_argv()
        captures = [
            arguments[index + 1]
            for index, argument in enumerate(arguments[:-1])
            if argument == "--capture"
        ]
        self.assertIn(str(integration_capture_path), captures)

    def test_close_round_refuses_removed_next_option(self) -> None:
        self.assert_removed_option("close-round", "--next", "3")

    def test_close_round_without_a_workflow_dir_or_skip_names_retain(self) -> None:
        code, out, _ = drive(
            "close-round",
            "1",
            "run-1",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
        )
        result = json.loads(out)
        self.assertEqual(1, code)
        self.assertEqual("retain", result["failed_step"])
        self.assertIn("--skip retain=REASON", result["steps"][0]["detail"])
        self.assertEqual([], self.calls())

    def test_final_close_plan_keeps_clone_and_official_gates(self) -> None:
        self.assertEqual(
            [
                "retain",
                "close",
                "collect",
                "readiness",
                "clone",
                "full-gate",
                "quality-gate",
                "readings",
            ],
            subject.close_round_plan(
                {"agents": []},
                True,
            ),
        )

    def test_a_non_final_close_plans_its_wave_s_reach_lint_and_readings(
        self,
    ) -> None:
        mirror = self.directory / "mirror"
        for relative, content in MIRROR_FILES.items():
            (mirror / relative).parent.mkdir(parents=True, exist_ok=True)
            (mirror / relative).write_text(content, encoding="utf-8")

        def plan(*paths: str, **kwargs: Any) -> list[str]:
            return subject.close_round_plan(
                {"agents": []},
                False,
                root=mirror,
                wave_paths=paths,
                **kwargs,
            )

        self.assertEqual(
            [
                "retain",
                "close",
                "clone",
                "reach-default",
                "reach-new",
                "lint",
                "readings",
            ],
            plan("tools/alpha.py"),
        )
        # A wave diff that reaches no test module runs no reach step.
        self.assertEqual(
            ["retain", "close", "clone", "readings"], plan("docs/notes.md")
        )
        self.assertEqual(
            [
                "retain",
                "close",
                "clone",
                "reach-default",
                "reach-new",
                "lint",
                "full-gate",
                "readings",
            ],
            plan("tools/alpha.py", cross_module=True),
        )
        # A consumer-shaped target keeps today's steps plus the wave's readings.
        self.assertEqual(
            ["retain", "close", "clone", "readings"],
            subject.close_round_plan(
                {"agents": []},
                False,
                root=self.root,
                wave_paths=("src/a.py",),
            ),
        )
        # The final close's steps and their order are unchanged.
        self.assertEqual(
            ["retain", "close", *subject.CLOSE_ROUND_FINAL_STEPS],
            subject.close_round_plan(
                {"agents": []},
                True,
                root=mirror,
                wave_paths=("tools/alpha.py",),
                cross_module=True,
            ),
        )

    def test_only_a_wave_heading_carrying_cross_module_is_cross_module(self) -> None:
        guide = LAUNCHABLE_GUIDE.replace(
            "### Guide execution wave 2 (after wave 1)",
            "### Guide execution wave 2 (after wave 1; cross-module)",
        )
        self.assertEqual(
            (False, True, False),
            (
                subject.cross_module_wave(guide, 1),
                subject.cross_module_wave(guide, 2),
                subject.cross_module_wave(LAUNCHABLE_GUIDE, 2),
            ),
        )

    def test_a_non_final_close_refuses_a_red_reached_module_and_admits_its_repair(
        self,
    ) -> None:
        os.environ["WAVE_DRIVER_STUB_INTEGRATED_PATH"] = "tools/alpha.py"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_INTEGRATED_PATH", None)
        code, result, err = self.close_round()
        self.assertEqual(
            (1, "failed", "reach-default"),
            (code, result["status"], result["failed_step"]),
            (result, err),
        )
        self.assertEqual(
            "WAVE_DRIVER_REACH: tests.test_beta red in the default layout",
            result["steps"][-1]["detail"],
        )
        self.assertEqual(
            {
                "applicable": True,
                "paths": ["tools/alpha.py"],
                "default": ["tests.test_beta"],
                "new": ["tests.test_beta"],
            },
            result["wave_reach"],
        )
        # The handover's next step is the repair, never the next wave's prepare.
        _fields, note, command = self.handover()
        self.assertEqual(
            ("Repair reach-default", "close-round", False),
            (note[: len("Repair reach-default")], command[2], "prepare" in command),
        )

        (self.root / "tools" / "alpha.py").write_text("VALUE = 2\n", encoding="utf-8")
        git(self.root, "commit", "--quiet", "--all", "--message", "repair alpha")
        os.environ["WAVE_DRIVER_STUB_KEEP_HEAD"] = "1"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_KEEP_HEAD", None)
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(
            [
                ("clone", "ok"),
                ("reach-default", "ok"),
                ("reach-new", "ok"),
                ("lint", "ok"),
                ("readings", "ok"),
            ],
            [(step["step"], step["status"]) for step in result["steps"]][-5:],
        )

    def test_the_two_reach_halves_of_a_close_run_under_one_hold(self) -> None:
        """A half that released the host would queue again for the other one."""
        os.environ["WAVE_DRIVER_STUB_INTEGRATED_PATH"] = "tools/alpha.py"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_INTEGRATED_PATH", None)
        seen: list[tuple[str, int, str]] = []

        def reach(_clone: Path, half: str, _modules: Any) -> tuple[Any, str]:
            held = len(host_gate_lock.inherited_slots())
            token = os.environ.get(host_gate_lock.HOLDER_ENVIRONMENT, "")
            seen.append((half, held, token))
            return subject.StepResult(f"reach-{half}", "ok", 0), ""

        wide = {
            half: [f"tests.test_{n}" for n in range(9)] for half in ("default", "new")
        }
        with (
            patch.dict(
                os.environ,
                {
                    "PLUMBRULE_HOST_GATE_LOCK": str(self.directory / "reach.lock"),
                    "PLUMBRULE_HOST_GATE_SLOTS": "6",
                },
            ),
            patch.object(concurrent_test_run, "default_jobs", return_value=18),
            patch.object(subject.gate_depth, "test_reach", return_value=wide),
            patch.object(subject, "_run_wave_reach", side_effect=reach),
        ):
            os.environ.pop("PLUMBRULE_HOST_GATE_HOLDER", None)
            self.close_round()
            self.assertEqual([], host_gate_lock.inherited_slots())
        self.assertEqual(
            [("default", 2), ("new", 2)], [(half, held) for half, held, _ in seen]
        )
        self.assertEqual(1, len({token for _, _, token in seen}))

    def test_a_cross_module_wave_runs_the_full_gate_at_a_non_final_close(
        self,
    ) -> None:
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(
            ["close", "clone", "full-gate", "readings"], self.names(result)[-4:]
        )
        self.assertEqual(
            ["full regression"],
            [
                call["argv"][call["argv"].index("--gate") + 1]
                for call in self.calls()
                if call["tool"] == "round_evidence.py" and call["argv"][0] == "gate-run"
            ],
        )

    def test_a_consumer_shaped_non_final_close_reads_its_wave_and_says_reach_is_not_applicable(
        self,
    ) -> None:
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = self.run_dir / "close-round" / "required-readings.json"
        self.assertEqual(
            (
                ["close", "clone", "readings"],
                "reach not applicable: the target carries no tools/gate_depth.py; "
                f"2 reading(s) in {readings}",
                {
                    "applicable": False,
                    "reason": "the target carries no tools/gate_depth.py",
                },
            ),
            (
                self.names(result)[-3:],
                result["steps"][-1]["detail"],
                result["wave_reach"],
            ),
        )
        self.assertEqual(0, self.called("round_evidence.py gate-run"))
        message = "project gate not run (runs at --final)"
        self.assertEqual(message, result["project_gate"])
        self.assertIn(message, Path(result["handover"]).read_text())

    def test_close_round_final_runs_the_official_gates_in_a_clean_clone_and_writes_the_readings(
        self,
    ) -> None:
        self._use_real_round_close()
        with patch.object(subject, "_discard_clone"):
            code, result, err = self.close_round(
                "--final", "--gate-overlay", self.gitlink
            )
        self.assertEqual(0, code, (result, err))
        self.assertEqual(0, self.names(result).count("install"))
        self.assertEqual(
            list(subject.CLOSE_ROUND_FINAL_STEPS),
            self.names(result)[-len(subject.CLOSE_ROUND_FINAL_STEPS) :],
        )
        directory = self.run_dir / "close-round"
        gates = [
            c["argv"]
            for c in self.calls()
            if c["tool"] == "round_evidence.py" and c["argv"][0] == "gate-run"
        ]
        clone = str(directory / "final-clone")
        self.assertEqual(
            [["full regression", "quality gates"], [clone, clone]],
            [
                [argv[argv.index("--gate") + 1] for argv in gates],
                [argv[argv.index("--root") + 1] for argv in gates],
            ],
        )
        self.assertEqual(
            ["tools/concurrent_test_run.py"], gates[0][gates[0].index("--") + 2 :]
        )
        gate_gitlinks = [
            [
                arg.removeprefix("--check-gitlink=")
                for arg in argv[: argv.index("--")]
                if arg.startswith("--check-gitlink=")
            ]
            for argv in gates
        ]
        self.assertEqual([[self.gitlink], [self.gitlink]], gate_gitlinks)
        self.assertEqual("pinned", (Path(clone) / self.gitlink / "value").read_text())
        script = (directory / "quality-gates.sh").read_text()
        self.assertEqual(
            subject.QUALITY_GATE_COMMANDS,
            tuple(
                line.split(" ", 2)[2]
                for line in script.splitlines()
                if line.startswith("run ")
            ),
        )
        self.assertEqual(
            git(self.root, "rev-parse", "HEAD"), git(Path(clone), "rev-parse", "HEAD")
        )
        readings = json.loads((directory / "required-readings.json").read_text())
        self.assertEqual(
            [
                {
                    "card": f"{GUIDE_PATH}#IMPL-{n}",
                    "command": f"echo reading-{n}",
                    "result": f"reading-{n}",
                }
                for n in (1, 2)
            ],
            readings,
        )
        self.assertEqual("launch-verify", self.handover()[2][2])

        # A failing official gate stops the round at that gate, before the quality block.
        os.environ["WAVE_DRIVER_STUB_GATE_RUN_EXIT"] = "1"
        code, result, _ = self.close_round("--final")
        self.assertEqual(1, code)
        self.assertEqual("full-gate", result["failed_step"])
        self.assertEqual("full-gate", self.names(result)[-1])
        self.assertEqual("failed at full-gate", self.handover()[0]["Status"])

    def _close_beside_a_waiter(self, ending: str) -> tuple[Any, list[str]]:
        """A final close with real `gate-run`s; its result and the gates in start order."""

        state = self.directory / f"gate-state-{ending}"
        (state / "active").mkdir(parents=True)
        gate = state / "gate.py"
        gate.write_text(HOST_GATE, encoding="utf-8")
        runner = self.root / "tools" / "concurrent_test_run.py"
        runner.write_text(
            f"import runpy, sys\nsys.argv = [{str(gate)!r}, 'suite']\n"
            f"runpy.run_path({str(gate)!r}, run_name='__main__')\n",
            encoding="utf-8",
        )
        git(self.root, "commit", "--quiet", "--all", "--message", "a real suite")
        delegate = self.toolkit / "tools" / "round_evidence.py"
        delegate.write_text(
            STUB.replace(
                "import json, os, pathlib, subprocess, sys\n",
                "import json, os, pathlib, subprocess, sys\n"
                "if sys.argv[1:2] == ['gate-run']:\n"
                f"    real = {str(ROOT / 'tools' / 'round_evidence.py')!r}\n"
                "    os.execv(sys.executable, [sys.executable, real, *sys.argv[1:]])\n",
            ),
            encoding="utf-8",
        )
        environment = {
            "CLOSE_GATE_STATE": str(state),
            "CLOSE_GATE_ENDING": ending,
            "CLOSE_GATE_DRIVER": str(os.getpid()),
            "CLOSE_GATE_LOCK_TOOL": str(ROOT / "tools" / "host_gate_lock.py"),
            "PLUMBRULE_HOST_GATE_LOCK": str(state / "host-gate.lock"),
            "PLUMBRULE_HOST_GATE_SLOTS": "2",
        }
        quality = f"exec {shlex.quote(sys.executable)} {shlex.quote(str(gate))} quality"
        with (
            patch.dict(os.environ, environment),
            patch.object(subject, "quality_gate_script", return_value=quality),
            # The waiter the suite starts stands in the clone and outlives the close.
            patch.object(subject, "_discard_clone"),
        ):
            for name in ("PLUMBRULE_HOST_GATE_HOLDER", "PLUMBRULE_HOST_GATE_CLASS"):
                os.environ.pop(name, None)
            result: Any
            try:
                result = self.close_round("--final")[1]
            except SystemExit as stopped:
                result = stopped.code
        log = state / "gates.log"
        deadline = time.monotonic() + 60
        while "waiter" not in log.read_text() or any((state / "active").iterdir()):
            self.assertLess(time.monotonic(), deadline, log.read_text())
            time.sleep(0.05)
        return result, log.read_text().splitlines()

    def test_one_close_keeps_the_host_from_its_full_gate_to_its_quality_gate(
        self,
    ) -> None:
        result, gates = self._close_beside_a_waiter("pass")
        self.assertEqual("ok", result["status"], result)
        self.assertEqual(
            ["suite beside []", "quality beside []", "waiter beside []"], gates
        )

    def test_a_failed_full_gate_gives_the_host_to_the_waiter(self) -> None:
        result, gates = self._close_beside_a_waiter("fail")
        self.assertEqual("full-gate", result["failed_step"], result)
        self.assertEqual(["suite beside []", "waiter beside []"], gates)

    def test_a_stopped_close_ends_its_gate_before_the_waiter_starts(self) -> None:
        # Unheld, the close has no handler of its own: fail here, not the process.
        previous = signal.signal(
            signal.SIGTERM, lambda *_: self.fail("the close held no host")
        )
        self.addCleanup(signal.signal, signal.SIGTERM, previous)
        result, gates = self._close_beside_a_waiter("stop")
        self.assertEqual(128 + signal.SIGTERM, result)
        self.assertEqual(["suite beside []", "waiter beside []"], gates)

    def test_a_busy_host_leaves_both_gates_of_a_close_unrun(self) -> None:
        lock = self.directory / "busy" / "host-gate.lock"
        with patch.dict(
            os.environ,
            {
                "PLUMBRULE_HOST_GATE_LOCK": str(lock),
                "PLUMBRULE_HOST_GATE_WAIT_SECONDS": "0.3",
            },
        ):
            os.environ.pop("PLUMBRULE_HOST_GATE_HOLDER", None)
            tool = str(ROOT / "tools" / "host_gate_lock.py")
            holder = subprocess.Popen(
                [sys.executable, tool, "run", "--lock-class", "light", "--"]
                + [sys.executable, "-c", "print('held', flush=True); input()"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            )
            self.addCleanup(holder.communicate, "\n")
            assert holder.stdout is not None
            self.assertEqual("held\n", holder.stdout.readline())
            code, result, _ = self.close_round("--final")
        last = result["steps"][-1]
        self.assertEqual(
            (1, "full-gate", 75, "HOST_GATE_BUSY"),
            (code, last["step"], last["exit"], last["detail"].split(":")[0]),
        )
        self.assertEqual(0, self.called("round_evidence.py gate-run"))

    def test_target_gate_plan_and_close_use_the_target_argv_and_handoff_evidence(
        self,
    ) -> None:
        self.assertEqual(
            [
                "retain",
                "close",
                "collect",
                "readiness",
                "clone",
                "target-gate",
                "readings",
            ],
            subject.close_round_plan(
                {"agents": []},
                True,
                target_gate=("./check.sh",),
            ),
        )
        (self.root / "tools" / "concurrent_test_run.py").unlink()
        (self.root / "tools" / "skill_payload_budget.py").unlink()
        with patch.dict(
            os.environ,
            {
                "WAVE_DRIVER_STUB_GATE_ENVIRONMENT": "1",
                "WAVE_DRIVER_STUB_GATE_RECORD": "1",
            },
        ):
            code, result, err = self.close_round(
                "--final",
                "--gate-command",
                "sh -c 'echo target'",
                "--no-context-budget",
            )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(
            [
                "retain",
                *(
                    f"{kind}-agent-{number}"
                    for number in ("1", "2")
                    for kind in ("precommit", "stage", "commit", "capture")
                ),
                "close",
                "collect",
                "readiness",
                "clone",
                "target-gate",
                "readings",
            ],
            self.names(result),
        )
        gate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][:1] == ["gate-run"]
        )
        self.assertEqual(["sh", "-c", "echo target"], gate[gate.index("--") + 1 :])
        directory = self.run_dir / "close-round"
        self.assertEqual(
            0, json.loads((directory / "target-gate.record.json").read_text())["exit"]
        )
        self.assertTrue((directory / "target-gate.log.environment.json").is_file())
        words = self.handed(result)
        self.assertEqual(
            ["--gate-environment", str(directory / "target-gate.log.environment.json")],
            words[words.index("--gate-environment") :][:2],
        )
        self.assertEqual(1, words.count("--required-readings"))
        close_step = next(step for step in result["steps"] if step["step"] == "close")
        inner = json.loads(Path(close_step["log"] + ".out").read_text())
        inner_steps = {step["step"]: step for step in inner["steps"]}
        self.assertEqual(0, list(inner_steps).count("context"))
        self.assertEqual(0, list(inner_steps).count("install"))

    @contextmanager
    def real_target_gate(self) -> Iterator[None]:
        """Run the target-gate step with the real `gate-run` and its own host lock."""
        original = subject.StepLog.command

        def command(log, name, argv, **kwargs: Any):
            if name == "target-gate":
                real = subject.TOOLKIT_ROOT / "tools" / "round_evidence.py"
                argv = [argv[0], str(real), *argv[2:]]
            return original(log, name, argv, **kwargs)

        environment = {
            "PLUMBRULE_ALLOW_PROJECT_GATE": "1",
            "PLUMBRULE_HOST_GATE_LOCK": str(self.directory / "gate.lock"),
            "PLUMBRULE_HOST_GATE_SLOTS": "6",
            "PLUMBRULE_HOST_GATE_HOLDER": "",
        }
        with (
            patch.dict(os.environ, environment),
            patch.object(subject.StepLog, "command", new=command),
        ):
            yield

    def test_a_declared_gate_is_the_one_of_the_round_s_base(self) -> None:
        # Work of the round replaces the declaration; the close keeps the base's.
        self.declare_gate(argv=["python3", "other.py"], lock_class="heavy")
        git(self.root, "commit", "--quiet", "--message", "the round's own gate")
        with self.real_target_gate():
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        step = next(step for step in result["steps"] if step["step"] == "target-gate")
        argv = step["argv"]
        self.assertEqual(self.base, argv[argv.index("--declared-at") + 1])
        self.assertEqual(["python3", "gate.py"], argv[argv.index("--") + 1 :])
        directory = self.run_dir / "close-round"
        record = json.loads((directory / "target-gate.record.json").read_text())
        self.assertEqual((["python3", "gate.py"], 0), (record["argv"], record["exit"]))
        self.assertEqual("light1\n", (directory / "target-gate.log").read_text())

    def test_a_declared_gate_and_comparison_list_what_the_round_changed(self) -> None:
        wrote = {"WAVE_DRIVER_STUB_INTEGRATED_PATH": "src/a.py"}
        with self.real_target_gate(), patch.dict(os.environ, wrote):
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(
            ["target-gate", "version-comparison", "readings"], self.names(result)[-3:]
        )
        directory = self.run_dir / "close-round"
        words = self.handed(result)
        handed = Path(words[words.index("--comparison") + 1])
        record = json.loads(handed.read_text())
        self.assertEqual(
            (self.base, git(self.root, "rev-parse", "HEAD"), 1),
            (record["old"], record["new"], record["differences"]),
            record,
        )
        self.assertEqual("D1\tPRIVATE a.py\n", Path(record["list"]).read_text())
        # The compared data stays in the ignored run directory.
        for text in (json.dumps(result), Path(result["handover"]).read_text()):
            self.assertEqual(0, text.count("PRIVATE"))
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assertFalse((directory / "old-clone").exists())
        # Records kept inside the repository may be visible to Git; the list never is.
        self.assertEqual([], list(directory.rglob(f"{version_comparison.STEP}.[te]*")))
        self.assertTrue(Path(record["list"]).is_relative_to(self.root / ".git"))

    def test_a_declared_gate_and_a_comparison_that_fails_stop_nothing(self) -> None:
        with self.real_target_gate():
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        step = result["steps"][-2]
        self.assertEqual(
            ("version-comparison", "skipped"), (step["step"], step["status"])
        )
        words = self.handed(result)
        record = json.loads(Path(words[words.index("--comparison") + 1]).read_text())
        self.assertEqual(0, record["differences"])
        self.assertTrue(record["not_run"])
        self.assertEqual(1, self.handed(result).count("--comparison"))

    def test_a_declared_gate_typed_takes_the_class_of_the_round_s_base(self) -> None:
        self.declare_gate(lock_class="heavy")
        git(self.root, "commit", "--quiet", "--message", "the round's own class")
        with self.real_target_gate():
            code, result, err = self.close_round(
                "--final", "--gate-command", "python3 gate.py"
            )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        log = self.run_dir / "close-round" / "target-gate.log"
        self.assertEqual("light1\n", log.read_text())

    def test_a_declared_gate_is_read_before_the_round_s_first_wave(self) -> None:
        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        empty = {
            "writers": [],
            "receipts": [],
            "manifest": {"workers": []},
            "terminal_records": [],
        }

        def run(directory: Path, base: str, *, closed=True, **changed: Any) -> Path:
            directory.mkdir()
            (directory / "launch-input.json").write_text(
                json.dumps({**launch, "wave": 1, "base": base, **changed})
            )
            if closed:
                (directory / "collect.json").write_text(json.dumps(empty))
            return directory / "collect.json"

        # Another attempt and another guide started before the gate was declared.
        older = git(self.root, "rev-parse", f"{self.round_base}^")
        run(self.records_root / "attempt", older, verification="docs/other.md")
        run(self.records_root / "guide", older, guide="docs/other-guide.md")

        def close(*typed: str) -> None:
            shutil.rmtree(self.run_dir / "close-round", ignore_errors=True)
            with self.real_target_gate():
                code, result, err = self.close_round("--final", *typed, wave="2")
            self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
            step = next(s for s in result["steps"] if s["step"] == "target-gate")
            argv = step["argv"]
            self.assertEqual(self.round_base, argv[argv.index("--declared-at") + 1])
            log = self.run_dir / "close-round" / "target-gate.log"
            self.assertEqual("heavy6\n", log.read_text())

        # Wave 1 ran once, then twice: the redispatch started after the change.
        redispatch = ("redispatch", self.changed_base)
        for name, at in (("first", self.round_base), redispatch):
            run(self.records_root / name, at)
            with self.subTest(run=name):
                close()
                close("--gate-command", "python3 gate.py")
        # A start without a collection still dates the round.
        shutil.rmtree(self.records_root / "first")
        abandoned = run(self.records_root / "abandoned", self.round_base, closed=False)
        self.assertEqual(
            self.round_base,
            subject.round_base(
                self.root, self.records_root, {**launch, "base": self.base}
            ),
        )
        abandoned.write_text(json.dumps(empty))
        close()
        # So does the run beside a `--collection` kept elsewhere.
        outside = run(self.directory / "elsewhere", self.round_base)
        nowhere = self.directory / "no-records"
        declared = {**launch, "base": self.base}
        self.assertEqual(self.base, subject.round_base(self.root, nowhere, declared))
        self.assertEqual(
            self.round_base,
            subject.round_base(self.root, nowhere, declared, collections=[outside]),
        )

    def test_a_declared_gate_needs_the_opt_in_and_names_a_spelling_that_works(
        self,
    ) -> None:
        head = git(self.root, "rev-parse", "HEAD")
        with patch.dict(os.environ):
            os.environ.pop("PLUMBRULE_ALLOW_PROJECT_GATE", None)
            os.environ.pop("REFRESH_ALLOW_PACKAGE_SCRIPTS", None)
            code, result, error = self.close_round("--final")
            self.assertEqual((2, {}), (code, result))
            self.assertEqual("WAVE_DRIVER_GATE_NOT_OPTED_IN:", error.split()[2])
            self.assertEqual([], self.calls())
            self.assertFalse((self.run_dir / "close-round").exists())
            self.assertEqual(head, git(self.root, "rev-parse", "HEAD"))
            opt_in, _python, _driver, *argv = shlex.split(error.split("Next: ", 1)[1])
            os.environ.update([opt_in.split("=", 1)])
            code, out, error = drive(*argv)
        self.assertEqual((0, "ok"), (code, json.loads(out)["status"]), error)

    def test_a_declared_gate_runs_at_a_cross_module_non_final_close(self) -> None:
        with patch.dict(os.environ, {"PLUMBRULE_ALLOW_PROJECT_GATE": "1"}):
            code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        step = next(step for step in result["steps"] if step["step"] == "target-gate")
        self.assertEqual(
            ["python3", "gate.py"], step["argv"][step["argv"].index("--") + 1 :]
        )

    def test_a_declared_gate_absent_at_base_is_refused_once_the_run_is_read(
        self,
    ) -> None:
        self.declare_gate()
        git(self.root, "commit", "--quiet", "--message", "declared by the round")
        code, result, error = self.close_round("--final")
        self.assertEqual((2, {}), (code, result))
        self.assertEqual("WAVE_DRIVER_FOREIGN_GATE_COMMAND:", error.split()[2])
        self.assertIn(self.base, error)
        self.assertEqual([], self.calls())

    def test_a_declared_gate_malformed_at_base_is_refused_by_name(self) -> None:
        self.declare_gate()
        git(self.root, "commit", "--quiet", "--message", "repaired after the base")
        with patch.dict(os.environ, {"PLUMBRULE_ALLOW_PROJECT_GATE": "1"}):
            code, result, error = self.close_round("--final")
        self.assertEqual((2, {}), (code, result))
        self.assertEqual("WAVE_DRIVER_GATE_DECLARATION:", error.split()[2])
        self.assertIn(self.base, error)
        self.assertEqual([], self.calls())

    def test_a_declared_gate_argument_names_the_base_and_no_class(self) -> None:
        arguments = subject.target_gate_arguments(
            Path("/clone"), Path("/log"), ["./check.sh"], (), "a" * 40
        )
        self.assertEqual("a" * 40, arguments[arguments.index("--declared-at") + 1])
        self.assertNotIn("--lock-class", arguments)
        self.assertNotIn(
            "--declared-at",
            subject.target_gate_arguments(Path("/c"), Path("/l"), ["./check.sh"]),
        )

    def test_only_the_final_foreign_close_requires_a_gate(self) -> None:
        (self.root / "tools" / "skill_payload_budget.py").unlink()

        code, result, error = self.close_round("--final")
        self.assertEqual((2, {}), (code, result))
        self.assertIn("WAVE_DRIVER_FOREIGN_GATE_COMMAND", error)
        self.assertIn("--gate-command", error)
        self.assertIn(round_evidence.INTEGRATION_GATE, error)
        self.assertEqual([], self.calls())
        self.assertFalse((self.run_dir / "close-round" / "final-clone").exists())

        code, result, error = self.close_round()
        self.assertEqual((0, "ok"), (code, result.get("status")), error)
        self.assertNotIn("gate-run", [call["argv"][0] for call in self.calls()])

    def test_close_round_refuses_a_bare_operator_gate_before_anything_is_provisioned(
        self,
    ) -> None:
        head = git(self.root, "rev-parse", "HEAD")
        for command in (
            "node gen.js && npm test",
            "/usr/bin/env node gen.js && npm test",
            "bash > -c x",
            "make ; make",
            "a | b",
        ):
            with self.subTest(command=command):
                code, result, error = self.close_round(
                    "--final", "--gate-command", command
                )
                self.assertEqual((2, {}), (code, result))
                self.assertTrue(
                    error.startswith("wave driver: WAVE_DRIVER_GATE_COMMAND: ")
                )
                self.assertTrue(
                    error.rstrip().endswith(
                        "close-round <wave> <run-id> --gate-command \"sh -c '<command && command>'\""
                    )
                )
                self.assertEqual([], self.calls())
                self.assertFalse((self.run_dir / "close-round").exists())
                self.assertEqual(head, git(self.root, "rev-parse", "HEAD"))

    def test_a_refused_gate_creates_no_waves_root_and_names_its_token_and_program(
        self,
    ) -> None:
        empty = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, empty, True)
        code, out, error = drive(
            "close-round",
            "1",
            "r",
            "--root",
            str(empty),
            "--final",
            "--gate-command",
            "node gen.js && npm test",
        )
        self.assertEqual((2, ""), (code, out))
        self.assertIn("bare '&&' reaches 'node' as a literal argument", error)
        self.assertEqual([], list(empty.iterdir()))

    def test_close_round_refuses_a_bare_operator_gate_for_an_in_process_caller(
        self,
    ) -> None:
        with self.assertRaises(subject.WaveDriverError) as error:
            subject.close_round(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=subject.CloseInputs(final=True, target_gate=("a", "&&", "b")),
                workflow_dir=None,
            )
        self.assertTrue(str(error.exception).startswith("WAVE_DRIVER_GATE_COMMAND: "))
        self.assertEqual([], self.calls())

    def test_an_sh_wrapped_chain_reaches_the_target_gate_as_one_script_operand(
        self,
    ) -> None:
        chain = "echo first && echo second"
        with (
            patch.dict(
                os.environ,
                {
                    "WAVE_DRIVER_STUB_GATE_ENVIRONMENT": "1",
                    "WAVE_DRIVER_STUB_GATE_RECORD": "1",
                },
            ),
            self._run_target_gate_from_clone(),
        ):
            code, result, err = self.close_round(
                "--final", "--gate-command", f"sh -c '{chain}'"
            )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        step = next(step for step in result["steps"] if step["step"] == "target-gate")
        self.assertEqual(
            ["sh", "-c", chain], step["argv"][step["argv"].index("--") + 1 :]
        )
        self.assertEqual("first\nsecond", step["detail"])

    def test_close_round_refuses_an_early_bail_native_writer_until_it_reports(
        self,
    ) -> None:
        calls = json.loads(
            (self.run_dir / subject.CALLS_NAME).read_text(encoding="utf-8")
        )
        workflow = self.directory / "workflow-native"
        workflow.mkdir()
        recorder = object.__new__(base.NativeRecordRetentionTests)
        recorder.calls = calls
        recorder.workflow = workflow

        def writers_return(first_reply: str | None) -> None:
            events = []
            for index, call in enumerate(calls):
                recorder.transcript(
                    f"worker-{index}",
                    call["arguments"]["prompt"],
                    returned=first_reply if index == 0 else None,
                )
                events.append(recorder.result_event(f"worker-{index}"))
            (workflow / "journal.jsonl").write_text("\n".join(events) + "\n")

        def close(*skips: str) -> tuple[int, str, str]:
            return drive(
                "close-round",
                "1",
                "run-1",
                "--root",
                str(self.root),
                "--records-root",
                str(self.records_root),
                "--toolkit",
                str(self.toolkit),
                "--records",
                str(self.records),
                "--workflow-dir",
                str(workflow),
                *(a for step in skips for a in ("--skip", f"{step}=fixture omits it")),
            )

        head = git(self.root, "rev-parse", "HEAD")
        writers_return("The jobs are still running; the monitors will notify me.")
        code, out, error = close("commit")
        refused = json.loads(out)
        self.assertEqual(
            (1, "failed", "retain"), (code, refused["status"], refused["failed_step"])
        )
        detail = refused["steps"][0]["detail"]
        opening = "WaveDriverError: WAVE_DRIVER_WRITER_REPORT: Agent 1 returned"
        self.assertEqual(opening, detail[: len(opening)])
        self.assertEqual(
            "Next: " + subject.NEXT_REPAIR,
            detail[detail.index("Next: ") :],
        )
        self.assertEqual(head, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual([], self.calls())
        self.assertEqual(
            [], [call["record"] for call in calls if Path(call["record"]).exists()]
        )
        self.assertEqual(
            [], sorted(path.name for path in self.run_dir.glob("capture*"))
        )
        self.assertFalse((self.run_dir / "collect.json").exists())

        writers_return(None)
        code, out, error = close("commit")
        self.assertEqual((0, "ok"), (code, json.loads(out)["status"]), (out, error))

    def test_final_handover_uses_the_latest_collection_head_for_integration_base(
        self,
    ) -> None:
        code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))

        launch_input = json.loads((self.run_dir / "launch-input.json").read_text())
        words = self.handed(result)
        parsed, _unknown = subject._parser().parse_known_args(words[2:])
        self.assertEqual(result["integration_head"], parsed.integration_base)
        self.assertNotEqual(launch_input["base"], parsed.integration_base)
        self.assertEqual([self.run_dir / "collect.json"], parsed.collection)
        self.assertFalse((self.run_dir / "operator-acts.json").exists())

    def test_no_operator_acts_between_collections_writes_no_act_collection(
        self,
    ) -> None:
        earlier_root = self.directory / "earlier-wave"
        subprocess.run(
            ["git", "clone", "--shared", "--quiet", str(self.root), str(earlier_root)],
            check=True,
            capture_output=True,
        )
        parent = git(earlier_root, "rev-parse", f"{self.base}^")
        integration = round_evidence.capture(
            earlier_root,
            parent,
            integration_owner="orchestrator:integration-w0",
        )
        earlier = self.records_root / "wave-0" / "collect.json"
        earlier.parent.mkdir(parents=True)
        # The base is the wave's reservation commit; this fixture keeps its record
        # outside the lifecycle directories, so the earlier integration declares it.
        reserved = git(earlier_root, "diff", "--name-only", parent, self.base)
        self.assertEqual("execution.md", reserved)
        earlier.write_text(
            json.dumps(
                round_evidence.generate_round(
                    earlier_root,
                    "## Execution plan\n",
                    1,
                    [integration],
                    self.base,
                    declared=[reserved],
                    integration_repairs={reserved: "the wave's reservation commit"},
                    integration_only=True,
                ),
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )

        code, result, err = self.close_round("--final", "--collection", str(earlier))

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertFalse((self.run_dir / "operator-acts.json").exists())
        parsed, _unknown = subject._parser().parse_known_args(self.handed(result)[2:])
        self.assertEqual([earlier, self.run_dir / "collect.json"], parsed.collection)

    def test_real_single_wave_collection_is_admitted_from_the_handover_base(
        self,
    ) -> None:
        code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        words = self.handed(result)
        parsed, _unknown = subject._parser().parse_known_args(words[2:])
        printed_base = parsed.integration_base

        proof_root = self.directory / "single-wave-admission"
        subprocess.run(
            ["git", "clone", "--shared", "--quiet", str(self.root), str(proof_root)],
            check=True,
            capture_output=True,
        )
        git(proof_root, "config", "user.email", "wave@example.com")
        git(proof_root, "config", "user.name", "Wave")
        git(proof_root, "checkout", "--quiet", "--detach", printed_base)
        self.assertEqual(result["integration_head"], printed_base)

        writer = self.directory / "single-wave-writer"
        git(
            proof_root,
            "worktree",
            "add",
            "--quiet",
            "--detach",
            str(writer),
            printed_base,
        )
        (writer / "src" / "a.py").write_text(
            "# delivered writer change\n", encoding="utf-8"
        )
        git(writer, "add", "--", "src/a.py")
        git(writer, "commit", "--quiet", "--message", "writer output")
        writer_head = git(writer, "rev-parse", "HEAD")

        native = self.directory / "single-wave-writer.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "timestamp": "2026-10-15T10:00:00Z",
                    "payload": {"session_id": "worker:single-wave"},
                }
            )
            + "\n"
            + json.dumps({"type": "event_msg", "payload": {"type": "task_complete"}})
            + "\n",
            encoding="utf-8",
        )
        writer_capture = round_evidence.capture(
            writer,
            printed_base,
            agent="Agent 1",
            runtime="codex",
            record=native,
        )
        git(proof_root, "merge", "--quiet", "--ff-only", writer_head)

        ledger = proof_root / "docs" / "cycle-state" / "single-wave-ledger.md"
        report = proof_root / "docs/impl-guides" / "single-wave-report.md"
        ledger.parent.mkdir(parents=True, exist_ok=True)
        report.parent.mkdir(parents=True, exist_ok=True)
        ledger.write_text(
            "| Iter | O(n) |\n|---|---|\n| 0 | observed |\n", encoding="utf-8"
        )
        report.write_text("# Single wave implementation report\n", encoding="utf-8")
        git(
            proof_root,
            "add",
            "--",
            str(ledger.relative_to(proof_root)),
            str(report.relative_to(proof_root)),
        )
        git(proof_root, "commit", "--quiet", "--message", "integrate report and ledger")
        integration_head = git(proof_root, "rev-parse", "HEAD")
        integration_capture = round_evidence.capture(
            proof_root,
            writer_head,
            integration_owner="orchestrator:integration",
        )

        collected = round_evidence.generate_round(
            proof_root,
            LAUNCHABLE_GUIDE,
            1,
            [writer_capture, integration_capture],
            integration_head,
            cards=["IMPL-1"],
        )
        self.assertEqual(printed_base, collected["receipts"][0]["expected_base"])
        self.assertNotEqual(printed_base, integration_head)
        integration_paths = next(
            receipt["actual_changed_paths"]
            for receipt in collected["receipts"]
            if receipt["owner"] == "orchestrator:integration"
        )
        self.assertEqual(
            {
                "docs/cycle-state/single-wave-ledger.md",
                "docs/impl-guides/single-wave-report.md",
            },
            set(integration_paths),
        )
        admitted = round_evidence.admitted_probe(
            proof_root,
            collected,
            integration_head,
            required_cards=["IMPL-1"],
        )
        self.assertEqual(integration_head, admitted["expected_base"])

    def test_a_failing_target_gate_keeps_its_record_and_fails_the_close(self) -> None:
        with patch.dict(
            os.environ,
            {
                "WAVE_DRIVER_STUB_GATE_ENVIRONMENT": "1",
                "WAVE_DRIVER_STUB_GATE_RECORD": "1",
                "WAVE_DRIVER_STUB_GATE_RUN_EXIT": "7",
            },
        ):
            code, result, _ = self.close_round(
                "--final", "--gate-command", "./check.sh"
            )
        self.assertEqual((1, "target-gate"), (code, result["failed_step"]))
        record = json.loads(
            (self.run_dir / "close-round" / "target-gate.record.json").read_text()
        )
        self.assertEqual(7, record["exit"])
        self.assertTrue(
            (
                self.run_dir / "close-round" / "target-gate.log.environment.json"
            ).is_file()
        )
        handover = (self.run_dir / "close-round" / "handover.md").read_text()
        self.assertEqual(1, handover.splitlines().count("- Exit status: 7"))

    def _install_overlay_gate(self) -> None:
        virtualenv = self.root / ".venv"
        virtualenv.mkdir()
        (virtualenv / "overlay_only.py").write_text("value = True\n", encoding="utf-8")
        exclude = self.root / ".git" / "info" / "exclude"
        exclude.parent.mkdir(parents=True, exist_ok=True)
        prior = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        exclude.write_text(prior + ".venv/\n", encoding="utf-8")

    def _run_target_gate_from_clone(self, exit_code: int | None = None) -> Any:
        original = subject.StepLog.command

        def command(log, name, argv, *, cwd, artifact=None, parse=False):
            if name != "target-gate":
                return original(
                    log, name, argv, cwd=cwd, artifact=artifact, parse=parse
                )
            clone = Path(argv[argv.index("--root") + 1])
            gate = argv[argv.index("--") + 1 :]
            done = subprocess.run(gate, cwd=clone, capture_output=True, text=True)
            actual = done.returncode if exit_code is None else exit_code
            record = {
                "schema": "full-gate-run-v1",
                "gates": ["full regression"],
                "exit": actual,
            }
            step = log.keep(
                subject.StepResult(
                    name,
                    "ok" if actual == 0 else "failed",
                    actual,
                    (done.stderr or done.stdout).strip(),
                    tuple(argv),
                ),
                json.dumps(record),
                done.stderr,
            )
            return step, {}

        return patch.object(subject.StepLog, "command", new=command)

    def _use_real_round_close(self) -> None:
        delegate = self.toolkit / "tools" / "round_close.py"
        self.assertEqual(STUB, delegate.read_text())
        delegate.unlink()
        delegate.symlink_to(ROOT / "tools" / "round_close.py")

    def _exercise_final_gitlink_gate(
        self,
        *,
        dirty: bool = False,
        host: str = "clean",
        integrated: bool = False,
        unrelated: str = "",
        transport: str = "global",
    ) -> None:
        self._use_real_round_close()
        if integrated:
            for name in ("A", "B"):
                worktree = self.run_dir / "worktrees" / name
                git(worktree, "commit", "--quiet", "-am", f"writer {name}")
                git(self.root, "cherry-pick", git(worktree, "rev-parse", "HEAD"))
        previous_head = git(self.root, "rev-parse", "HEAD")
        nested = self.root / self.gitlink
        value = nested / "value"
        if host != "clean" or unrelated == "writer-pin":
            value.write_text("later", encoding="utf-8")
        if host == "advanced" or unrelated == "writer-pin":
            git(nested, "commit", "--quiet", "-am", "new nested revision")
        if unrelated == "staged":
            git(self.root, "add", "--", self.gitlink)
        elif unrelated == "untracked":
            (self.root / "unrelated.txt").write_text("leave this alone")
        elif unrelated == "writer-pin":
            worktree = self.run_dir / "worktrees" / "A"
            new_pin = git(nested, "rev-parse", "HEAD")
            if host == "clean":
                git(nested, "checkout", "--quiet", "--detach", self.gitlink_revision)
            git(worktree, "add", "src/a.py")
            git(
                worktree,
                "update-index",
                "--cacheinfo",
                f"160000,{new_pin},{self.gitlink}",
            )
            git(
                worktree, "commit", "--quiet", "-m", "writer attempts to change the pin"
            )
        original_pin = git(self.root, "ls-files", "-s", "--", self.gitlink)
        original_index = (self.root / ".git" / "index").read_bytes()
        nested_head = git(nested, "rev-parse", "HEAD")
        nested_status = git(nested, "status", "--porcelain")
        original = subject.StepLog.command

        def command(log, name, argv, *, cwd, artifact=None, parse=False):
            if name == "target-gate":
                argv = [
                    sys.executable,
                    str(ROOT / "tools" / "round_evidence.py"),
                    *argv[2:],
                ]
            return original(log, name, argv, cwd=cwd, artifact=artifact, parse=parse)

        script = base.pinned_gate_script(
            self.gitlink,
            self.gitlink_revision,
            dirty=dirty,
            hidden_write=dirty and transport != "global",
        )
        environment = base.gitlink_gate_config(
            self.root.parent / "gate.gitconfig", transport
        )
        with (
            patch.dict(os.environ, environment),
            patch.object(subject.StepLog, "command", new=command),
        ):
            code, result, err = self.close_round(
                "--final",
                "--gate-overlay",
                self.gitlink,
                "--gate-command",
                shlex.join([sys.executable, "-c", script]),
            )
        directory = self.run_dir / "close-round"
        if unrelated:
            self.assertEqual((1, "close:integrate"), (code, result["failed_step"]))
            detail = (
                "changed its recorded entry"
                if unrelated == "writer-pin"
                else "staged or unrelated checkout changes"
            )
            self.assertIn(detail, str(result["steps"]))
            self.assertFalse((directory / "target-gate.log").exists())
            self.assertFalse((self.run_dir / "capture-integration.json").exists())
            self.assertEqual(previous_head, git(self.root, "rev-parse", "HEAD"))
            self.assertEqual(
                original_index, (self.root / ".git" / "index").read_bytes()
            )
            self.assertEqual(
                original_pin, git(self.root, "ls-files", "-s", "--", self.gitlink)
            )
            self.assertEqual(nested_head, git(nested, "rev-parse", "HEAD"))
            self.assertEqual(nested_status, git(nested, "status", "--porcelain"))
            self.assertEqual(
                "pinned" if host == "clean" else "later", value.read_text()
            )
            return
        self.assertIn(
            "observed pinned overlay", (directory / "target-gate.log").read_text()
        )
        if dirty:
            self.assertEqual((1, "target-gate"), (code, result["failed_step"]))
            step = next(
                step for step in result["steps"] if step["step"] == "target-gate"
            )
            error = Path(f"{step['log']}.err").read_text()
            self.assertIn("the gate (exit 0) changed the checkout", error)
            self.assertFalse((directory / "target-gate.record.json").exists())
        else:
            self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
            self.assertEqual([self.gitlink], result["gate_overlays"])
        head = git(self.root, "rev-parse", "HEAD")
        if integrated:
            self.assertEqual(previous_head, head)
            self.assertEqual(
                original_index, (self.root / ".git" / "index").read_bytes()
            )
        else:
            self.assertEqual(
                "2", git(self.root, "rev-list", "--count", f"{previous_head}..{head}")
            )
        capture = json.loads((self.run_dir / "capture-integration.json").read_text())
        self.assertEqual(f"orchestrator:integration-w1-{head[:12]}", capture["owner"])
        self.assertEqual(head, capture["observed_head"])
        self.assertEqual(
            (True, "retained-clean"),
            (capture["committed"], capture["workspace_closeout"]),
        )
        self.assertEqual(["src/a.py", "src/b.py"], sorted(capture["produced_entries"]))
        self.assertNotIn(
            "gitlink-integration-", git(self.root, "worktree", "list", "--porcelain")
        )
        self.assertEqual(nested_head, git(nested, "rev-parse", "HEAD"))
        self.assertEqual(nested_status, git(nested, "status", "--porcelain"))
        self.assertEqual("pinned" if host == "clean" else "later", value.read_text())
        self.assertEqual(
            original_pin,
            git(self.root, "ls-files", "-s", "--", self.gitlink),
        )

    def test_close_round_final_gate_uses_pinned_gitlink(self) -> None:
        self._exercise_final_gitlink_gate(dirty=False)

    def test_close_round_final_gate_refuses_dirty_gitlink(self) -> None:
        self._exercise_final_gitlink_gate(dirty=True, host="advanced")

    def test_close_round_final_gitlink_accepts_clean_gate_with_inherited_count(
        self,
    ) -> None:
        self._exercise_final_gitlink_gate(
            host="advanced", integrated=True, transport="count"
        )

    def test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_count(
        self,
    ) -> None:
        self._exercise_final_gitlink_gate(
            dirty=True, host="advanced", integrated=True, transport="count"
        )

    def test_close_round_final_gitlink_accepts_clean_gate_with_inherited_parameters(
        self,
    ) -> None:
        self._exercise_final_gitlink_gate(
            host="advanced", integrated=True, transport="parameters"
        )

    def test_close_round_final_gitlink_refuses_dirty_gate_with_inherited_parameters(
        self,
    ) -> None:
        self._exercise_final_gitlink_gate(
            dirty=True, host="advanced", integrated=True, transport="parameters"
        )

    def test_close_round_final_gitlink_integrates_pending_writers_with_dirty_host(
        self,
    ) -> None:
        self._exercise_final_gitlink_gate(host="dirty")

    def test_close_round_final_gitlink_recaptures_integrated_writers_with_advanced_host(
        self,
    ) -> None:
        self._exercise_final_gitlink_gate(host="advanced", integrated=True)

    def test_close_round_final_gitlink_refuses_staged_pin(self) -> None:
        self._exercise_final_gitlink_gate(host="advanced", unrelated="staged")

    def test_close_round_final_gitlink_refuses_unrelated_dirt(self) -> None:
        self._exercise_final_gitlink_gate(host="dirty", unrelated="untracked")

    def test_close_round_final_gitlink_refuses_a_writer_changing_the_pin(self) -> None:
        self._exercise_final_gitlink_gate(host="advanced", unrelated="writer-pin")

    def test_close_round_final_gitlink_preserves_clean_host_on_writer_pin_change(
        self,
    ) -> None:
        self._exercise_final_gitlink_gate(unrelated="writer-pin")

    def test_close_round_final_gate_overlay_supplies_ignored_environment(self) -> None:
        self._install_overlay_gate()
        with (
            self._run_target_gate_from_clone(),
            patch.object(subject, "_discard_clone"),
        ):
            code, result, err = self.close_round(
                "--final", "--gate-overlay", ".venv", "--gate-command", "./check.sh"
            )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        clone = self.run_dir / "close-round" / "final-clone"
        self.assertTrue((clone / ".venv").is_symlink())
        self.assertEqual(".venv", Path(os.readlink(clone / ".venv")).name)
        exclude = (clone / ".git" / "info" / "exclude").read_text().splitlines()
        self.assertEqual(1, exclude.count("/.venv"))
        self.assertEqual([".venv"], result["gate_overlays"])

    def test_close_round_final_gate_without_overlay_cannot_import_ignored_environment(
        self,
    ) -> None:
        self._install_overlay_gate()
        with self._run_target_gate_from_clone():
            code, result, _ = self.close_round(
                "--final", "--gate-command", "./check.sh"
            )
        self.assertEqual((1, "failed"), (code, result["status"]))
        self.assertEqual("target-gate", result["failed_step"])

    def test_close_round_rejects_invalid_gate_overlays_before_any_step(self) -> None:
        for overlay in (
            str(self.root / "absolute-overlay"),
            "../outside",
            GUIDE_PATH,
            "missing-overlay",
        ):
            with self.subTest(overlay=overlay):
                code, out, err = drive(
                    "close-round",
                    "1",
                    "run-1",
                    "--root",
                    str(self.root),
                    "--records-root",
                    str(self.records_root),
                    "--toolkit",
                    str(self.toolkit),
                    "--final",
                    "--gate-overlay",
                    overlay,
                    "--gate-command",
                    "./check.sh",
                )
                self.assertNotEqual(0, code)
                self.assertFalse((self.run_dir / "close-round" / "steps.json").exists())
                self.assertEqual([], self.calls())

    def test_close_round_readings_accept_the_read_how_lead(self) -> None:
        code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        self.assertEqual(
            ["echo reading-1", "manual — inspect the result manually"],
            [row["command"] for row in readings],
        )
        self.assertEqual(
            [{"card", "command", "result"}, {"card", "command", "result"}],
            [set(row) for row in readings],
        )
        self.assertEqual("inspect the result manually", readings[1]["result"])

    def test_close_round_deduplicates_readings_before_preflight(self) -> None:
        code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        self.assertEqual(
            [(f"IMPL-{number}", "echo shared") for number in (1, 2)],
            [(row["card"].split("#")[-1], row["command"]) for row in readings],
        )

    def test_close_round_final_runs_shell_readings_from_the_final_clone(self) -> None:
        code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        self.assertEqual("READ_OK", readings[0]["result"])
        self.assertEqual(
            "value=$(printf READ) && printf '%s_OK' \"$value\"", readings[0]["command"]
        )
        clone = next(step for step in result["steps"] if step["step"] == "clone")
        self.assertEqual(
            str(self.run_dir / "close-round" / "final-clone"), clone["argv"][-1]
        )

    def test_close_round_final_records_empty_reading_and_continues(self) -> None:
        with patch.object(
            subject,
            "run_guide_reading",
            side_effect=(
                subprocess.CompletedProcess([], 1, "", "failed"),
                subprocess.CompletedProcess([], 0, "SECOND_READING", ""),
            ),
        ):
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        self.assertEqual(
            [{"card", "command", "result"}, {"card", "command", "result"}],
            [set(row) for row in readings],
        )
        self.assertEqual("no reading (no stdout; exit 1)", readings[0]["result"])
        self.assertEqual("SECOND_READING", readings[1]["result"])
        (detail,) = (
            step["detail"] for step in result["steps"] if step["step"] == "readings"
        )
        self.assertTrue(detail.startswith("1 reading(s) "), detail)

    def test_close_round_final_names_a_reading_that_could_not_start(self) -> None:
        with patch.object(
            subject,
            "run_guide_reading",
            side_effect=(
                OSError("fixture reading could not start"),
                subprocess.CompletedProcess([], 0, "SECOND_READING", ""),
            ),
        ):
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        self.assertEqual(
            ["no reading (fixture reading could not start)", "SECOND_READING"],
            [row["result"] for row in readings],
        )

    def test_close_round_final_records_nonzero_reading_output(self) -> None:
        with patch.object(
            subject,
            "run_guide_reading",
            return_value=subprocess.CompletedProcess([], 7, "READING_OUTPUT\n", "bad"),
        ):
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        self.assertEqual("READING_OUTPUT (exit 7)", readings[0]["result"])
        self.assertEqual({"card", "command", "result"}, set(readings[0]))
        reading_log = Path(result["steps"][-1]["log"] + ".out").read_text()
        self.assertEqual(
            1, len([line for line in reading_log.splitlines() if "exit 7" in line])
        )

    def test_close_round_final_skip_readings_records_reason(self) -> None:
        code, result, err = self.close_round(
            "--final", "--skip", "readings=operator recorded this omission"
        )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        reading = next(row for row in result["steps"] if row["step"] == "readings")
        self.assertEqual("skipped", reading["status"])
        self.assertEqual("operator recorded this omission", reading["skip_reason"])

    def test_close_round_readings_accept_three_leads(self) -> None:
        guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")
        self.assertEqual(
            ["echo repo", "echo toolkit", "echo how"],
            [command for _card, command in subject.guide_readings(guide_text)],
        )

    def test_guide_readings_adds_definition_readings_after_the_block_once(self) -> None:
        tick = chr(96)
        guide = (
            "## Cards\n\n### IMPL-1: one card\n\n"
            "#### Reading at guide time\n\n"
            f"Read how: {tick}echo block{tick}\n\n"
            "#### Definition of Done\n"
            f"- [ ] **One.** reading: {tick}echo bullet{tick} prints bullet.\n"
            "- [ ] judgment: the verifier reads it.\n"
            f"- [ ] **Repeat.** reading: {tick}echo block{tick} repeats it.\n"
        )
        self.assertEqual(
            [("IMPL-1", "echo block"), ("IMPL-1", "echo bullet")],
            subject.guide_readings(guide),
        )

    def test_close_round_final_records_definition_readings(self) -> None:
        guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")
        self.assertEqual(
            [("IMPL-1", "echo reading-1"), ("IMPL-1", "echo bullet")],
            [
                reading
                for reading in subject.guide_readings(guide_text)
                if reading[0] == "IMPL-1"
            ],
        )
        code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        self.assertEqual(
            ["echo reading-1", "echo bullet"],
            [row["command"] for row in readings],
        )
        self.assertEqual(["reading-1", "bullet"], [row["result"] for row in readings])

    def test_close_round_final_records_reading_timeout(self) -> None:
        with patch.object(
            subject,
            "run_guide_reading",
            side_effect=subprocess.TimeoutExpired("reading", 1800),
        ):
            code, result, _ = self.close_round("--final")
        self.assertEqual((1, "readings"), (code, result["failed_step"]))
        self.assertIn("TimeoutExpired", result["steps"][-1]["detail"])

    def test_close_round_readings_attempt_one_model_refresh_after_margin_refusal(
        self,
    ) -> None:
        with (
            patch.object(
                claude_models,
                "capture",
                side_effect=claude_models.ModelRefusal("cache too close"),
            ),
            patch.object(
                claude_models,
                "refresh",
                side_effect=claude_models.ModelRefusal("refresh unavailable"),
            ) as refresh,
        ):
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        refresh.assert_called_once_with()

    def test_close_round_antigravity_readings_skip_model_refresh(self) -> None:
        launch_path = self.run_dir / "launch-input.json"
        launch = json.loads(launch_path.read_text(encoding="utf-8"))
        launch["orchestrator_runtime"] = "antigravity"
        launch_path.write_text(json.dumps(launch), encoding="utf-8")

        with (
            patch.object(claude_models, "capture") as capture,
            patch.object(claude_models, "refresh") as refresh,
        ):
            code, result, err = self.close_round("--final")

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(0, capture.call_count)
        self.assertEqual(0, refresh.call_count)
        readings = next(row for row in result["steps"] if row["step"] == "readings")
        readings_file = (
            self.run_dir / subject.CLOSE_ROUND_DIRNAME / "required-readings.json"
        )
        reading_rows = json.loads(readings_file.read_text(encoding="utf-8"))
        self.assertEqual(2, len(reading_rows))
        self.assertEqual("ok", readings["status"])
        self.assertEqual(
            f"Claude model refresh skipped for runtime antigravity; {len(reading_rows)} reading(s) in {readings_file}",
            readings["detail"],
        )

    def test_close_round_unknown_runtime_readings_skip_model_refresh(self) -> None:
        launch_path = self.run_dir / "launch-input.json"
        launch = json.loads(launch_path.read_text(encoding="utf-8"))
        launch["orchestrator_runtime"] = "unknown-runtime"
        launch_path.write_text(json.dumps(launch), encoding="utf-8")

        with (
            patch.object(claude_models, "capture") as capture,
            patch.object(claude_models, "refresh") as refresh,
        ):
            code, result, err = self.close_round("--final")

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(0, capture.call_count)
        self.assertEqual(0, refresh.call_count)
        readings = next(row for row in result["steps"] if row["step"] == "readings")
        readings_file = (
            self.run_dir / subject.CLOSE_ROUND_DIRNAME / "required-readings.json"
        )
        reading_rows = json.loads(readings_file.read_text(encoding="utf-8"))
        self.assertEqual(2, len(reading_rows))
        self.assertEqual(
            f"Claude model refresh skipped for runtime unknown-runtime; {len(reading_rows)} reading(s) in {readings_file}",
            readings["detail"],
        )

    def test_close_round_delegated_claude_readings_keep_model_refresh(self) -> None:
        launch_path = self.run_dir / "launch-input.json"
        launch = json.loads(launch_path.read_text(encoding="utf-8"))
        launch.pop("orchestrator_runtime", None)
        launch["executor_context"] = {"orchestrator_runtime": subject.LAUNCH_RUNTIME}
        launch_path.write_text(json.dumps(launch), encoding="utf-8")

        with (
            patch.object(
                claude_models,
                "capture",
                side_effect=claude_models.ModelRefusal("cache too close"),
            ) as capture,
            patch.object(
                claude_models,
                "refresh",
                side_effect=claude_models.ModelRefusal("refresh unavailable"),
            ) as refresh,
        ):
            code, result, err = self.close_round("--final")

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(1, capture.call_count)
        self.assertEqual(1, refresh.call_count)

    def test_close_round_delegated_claude_runtime_name_keeps_model_refresh(
        self,
    ) -> None:
        launch_path = self.run_dir / "launch-input.json"
        launch = json.loads(launch_path.read_text(encoding="utf-8"))
        launch.pop("orchestrator_runtime", None)
        launch["executor_context"] = {"orchestrator_runtime": "claude"}
        launch_path.write_text(json.dumps(launch), encoding="utf-8")

        with (
            patch.object(
                round_evidence,
                "registered_runtime",
                wraps=round_evidence.registered_runtime,
            ) as runtime_lookup,
            patch.object(
                claude_models,
                "capture",
                side_effect=claude_models.ModelRefusal("cache too close"),
            ) as capture,
            patch.object(
                claude_models,
                "refresh",
                side_effect=claude_models.ModelRefusal("refresh unavailable"),
            ) as refresh,
        ):
            code, result, err = self.close_round("--final")

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(1, capture.call_count)
        self.assertEqual(1, refresh.call_count)
        self.assertEqual(
            ["claude"],
            [
                args.args[0]
                for args in runtime_lookup.call_args_list
                if args.args == ("claude",)
            ],
        )

    def test_close_round_captures_inter_wave_operator_commits_and_hands_off_collections(
        self,
    ) -> None:
        earlier = self.earlier_collection
        earlier_head = json.loads(earlier.read_text())["receipts"][0]["final_head"]
        commits = subject.operator_act_commits(
            self.root,
            earlier_head,
            self.base,
        )
        # The wave's own reservation commit is the last inter-wave commit.
        self.assertEqual(3, len(commits))
        self.assertEqual(
            [
                ["docs/cycle-state/operator-act-1.md"],
                ["docs/cycle-state/operator-act-2.md"],
                ["execution.md"],
            ],
            [row["paths"] for row in commits],
        )
        self.assertEqual(
            [row["expected_base"] for row in commits],
            [earlier_head, commits[0]["commit"], commits[1]["commit"]],
        )

        code, result, err = self.close_round("--final", "--collection", str(earlier))
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        operator_collection = self.run_dir / "operator-acts.json"
        self.assertTrue(operator_collection.is_file())
        collected = json.loads(operator_collection.read_text())
        self.assertEqual(
            [row["owner"] for row in commits],
            [receipt["owner"] for receipt in collected["receipts"]],
        )
        self.assertEqual(
            {path for row in commits for path in row["paths"]},
            {
                path
                for receipt in collected["receipts"]
                for path in receipt["actual_changed_paths"]
            },
        )
        self.assertEqual(
            3,
            len(round_evidence.collection_reaches(self.root, collected, self.base)),
        )

        parsed, _unknown = subject._parser().parse_known_args(self.handed(result)[2:])
        self.assertEqual(
            [earlier, operator_collection, self.run_dir / "collect.json"],
            parsed.collection,
        )
        self.assertEqual(result["integration_head"], parsed.integration_base)
        self.assertEqual(
            str(self.run_dir / "launch-verify"),
            self.handed(result)[-1],
        )

    def test_operator_act_commits_refuse_a_non_ancestor_and_merge(self) -> None:
        unrelated_tree = git(self.root, "rev-parse", f"{self.base}^{{tree}}")
        unrelated = git(
            self.root,
            "commit-tree",
            unrelated_tree,
            "-m",
            "unrelated history",
        )
        with self.assertRaisesRegex(
            subject.WaveDriverError, "previous head .* is not an ancestor"
        ):
            subject.operator_act_commits(self.root, unrelated, self.base)

        git(self.root, "checkout", "--quiet", "-b", "operator-side")
        side = self.root / "docs" / "cycle-state" / "side.md"
        side.parent.mkdir(parents=True, exist_ok=True)
        side.write_text("side\n", encoding="utf-8")
        git(self.root, "add", "--", str(side.relative_to(self.root)))
        git(self.root, "commit", "--quiet", "--message", "side act")
        git(self.root, "checkout", "--quiet", "main")
        main = self.root / "docs" / "cycle-state" / "main.md"
        main.parent.mkdir(parents=True, exist_ok=True)
        main.write_text("main\n", encoding="utf-8")
        git(self.root, "add", "--", str(main.relative_to(self.root)))
        git(self.root, "commit", "--quiet", "--message", "main act")
        git(
            self.root,
            "merge",
            "--no-ff",
            "--quiet",
            "operator-side",
            "--message",
            "merge acts",
        )
        merge_head = git(self.root, "rev-parse", "HEAD")
        with self.assertRaisesRegex(subject.WaveDriverError, "merge commit"):
            subject.operator_act_commits(self.root, self.base, merge_head)

    def test_close_round_handover_reports_partial_delegated_admission(self) -> None:
        (self.run_dir / "close.json").write_text(
            json.dumps({"partial_result": {"status": "complete"}}),
            encoding="utf-8",
        )
        partial = {
            "status": "partial",
            "failed_step": None,
            "integration_head": None,
            "steps": [],
            "delegated_admission": {
                "status": "partial",
                "admitted_workstreams": ["Agent 1"],
                "refusals": [
                    {
                        "workstream": "Agent 2",
                        "cards": ["IMPL-2"],
                        "reason": "fixture refusal",
                    }
                ],
            },
        }
        with patch.object(subject, "close", return_value=partial):
            code, result, err = self.close_round()
        self.assertEqual((1, "partial"), (code, result["status"]), (result, err))
        handover_lines = Path(result["handover"]).read_text().splitlines()
        self.assertEqual(
            ["- Agent 2 (IMPL-2): fixture refusal"],
            [line for line in handover_lines if line.endswith("fixture refusal")],
        )
        self.assertEqual(
            ["- Replaced prior complete admission: true"],
            [line for line in handover_lines if line.startswith("- Replaced prior")],
        )
        self.assertEqual(
            [
                "Delegated admission is partial; resolve the listed workstream "
                "refusals and rerun this invocation. This handover does not close "
                "the wave. Start it in a fresh orchestrator session from this file."
            ],
            [line for line in handover_lines if line.startswith("Delegated admission")],
        )
        self.assertEqual(
            ["Agent 2 (IMPL-2): fixture refusal"], result["handover_refusals"]
        )

    def test_close_round_final_partial_admission_runs_all_final_steps(self) -> None:
        (self.run_dir / "close.json").write_text(
            json.dumps({"partial_result": {"status": "complete"}}),
            encoding="utf-8",
        )
        partial = {
            "status": "partial",
            "failed_step": None,
            "integration_head": None,
            "steps": [],
            "delegated_admission": {
                "status": "partial",
                "admitted_workstreams": ["Agent 1"],
                "refusals": [
                    {
                        "workstream": "Agent 2",
                        "cards": ["IMPL-2"],
                        "reason": "fixture refusal",
                    }
                ],
            },
        }
        with (
            patch.object(subject, "close", return_value=partial),
            patch.object(subject, "final_readings", return_value=([], [])),
        ):
            code, result, err = self.close_round("--final")

        self.assertEqual((1, "partial"), (code, result["status"]), (result, err))
        final_steps = [
            name
            for name in self.names(result)
            if name in set(subject.CLOSE_ROUND_FINAL_STEPS)
        ]
        self.assertEqual([], final_steps)
        self.assertEqual(
            ["Agent 2 (IMPL-2): fixture refusal"], result["handover_refusals"]
        )
        handover = Path(result["handover"]).read_text(encoding="utf-8")
        self.assertEqual(
            ["- Replaced prior complete admission: true"],
            [
                line
                for line in handover.splitlines()
                if line.startswith("- Replaced prior complete admission")
            ],
        )

    def test_close_round_final_refused_admission_stops_at_close(self) -> None:
        refused = {
            "status": "refused",
            "failed_step": "close",
            "integration_head": None,
            "steps": [],
            "delegated_admission": {
                "status": "refused",
                "admitted_workstreams": [],
                "refusals": [
                    {
                        "workstream": "Agent 1",
                        "cards": ["IMPL-1"],
                        "reason": "no receipt",
                    }
                ],
            },
        }
        with patch.object(subject, "close", return_value=refused):
            code, result, err = self.close_round("--final")

        self.assertEqual((1, "refused"), (code, result["status"]), (result, err))
        self.assertEqual("close", self.names(result)[-1])
        self.assertFalse(
            {
                "collect",
                "readiness",
                "clone",
                "full-gate",
                "target-gate",
                "quality-gate",
                "readings",
            }
            & set(self.names(result))
        )

    def test_close_round_final_readiness_refusal_stops_before_full_gate(self) -> None:
        real_run = subprocess.run

        def fail_probe(argv: Any, *args: Any, **kwargs: Any) -> Any:
            if (
                isinstance(argv, list)
                and len(argv) >= 3
                and str(argv[1]).endswith("round_evidence.py")
                and argv[2] == "admitted-state"
            ):
                return subprocess.CompletedProcess(
                    argv, 1, "", "round evidence blocked: missing card receipt\n"
                )
            return real_run(argv, *args, **kwargs)

        with patch.object(subject.subprocess, "run", side_effect=fail_probe):
            code, result, err = self.close_round("--final")

        self.assertEqual((1, "failed"), (code, result["status"]), (result, err))
        self.assertEqual("readiness", result["failed_step"])
        self.assertEqual("readiness", self.names(result)[-1])
        self.assertFalse(
            {"clone", "full-gate", "quality-gate", "readings"} & set(self.names(result))
        )

    def test_close_round_dry_runs_remaining_wave_plan_admission(self) -> None:
        from tools import round_evidence

        # Default two-wave fixture: wave 1 close dry-runs wave 2 cleanly.
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(
            {
                "remaining_waves": [2],
                "results": [
                    {
                        "wave": 2,
                        "status": "ok",
                        "agents": ["Agent 3"],
                        "refusals": [],
                    }
                ],
                "refusals": [],
                "note": None,
            },
            result["remaining_wave_admissions"],
        )

        # No remaining wave after the final wave records an explicit note.
        guide_file = self.root / GUIDE_PATH
        guide_text = guide_file.read_text(encoding="utf-8")
        self.assertEqual(
            {
                "remaining_waves": [],
                "results": [],
                "refusals": [],
                "note": "no remaining waves after wave 2",
            },
            round_evidence.remaining_wave_admissions(guide_text, 2),
        )

        # A wave 2 card whose Scope names an unadmitted path is named before prepare reserves.
        updated = guide_text.replace(
            "- Files: `src/c.py`",
            "- Files: `src/c.py`, `src/unadmitted_d.py`",
            1,
        )
        self.assertNotEqual(updated, guide_text)
        guide_file.write_text(updated, encoding="utf-8")
        git(self.root, "add", "--", GUIDE_PATH)
        git(self.root, "commit", "-qm", "widen IMPL-3 scope past agent line")

        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        admissions = result["remaining_wave_admissions"]
        self.assertEqual([2], admissions["remaining_waves"])
        self.assertEqual("refused", admissions["results"][0]["status"])
        self.assertEqual(
            ["src/unadmitted_d.py"], admissions["refusals"][0]["unadmitted_paths"]
        )
        handover_lines = (
            Path(result["handover"]).read_text(encoding="utf-8").splitlines()
        )
        self.assertEqual(
            [
                "## Remaining wave admission warnings",
                "- Wave 2 (Agent 3): paths ['src/unadmitted_d.py']",
            ],
            [
                line.partition(" — ")[0]
                for line in handover_lines
                if line == "## Remaining wave admission warnings"
                or line.startswith("- Wave 2 (Agent 3):")
            ],
        )

    def worker_return(self, index: int, text: str) -> None:
        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        record = Path(launch["agents"][index]["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            json.dumps(
                {
                    "type": "event_msg",
                    "payload": {"type": "agent_message", "message": text},
                }
            )
            + "\n"
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_worker_eperm_and_a_logic_failure_have_separate_recovery_routes(
        self,
    ) -> None:
        self.worker_return(
            0,
            "IMPL-1: FAILED\nSANDBOX_READ_EPERM: src\nTerminal state: blocked",
        )
        self.worker_return(
            1, "IMPL-2: FAILED — AssertionError: expected 1\nTerminal state: complete"
        )
        code, result, err = self.close_round()
        self.assertEqual(
            (subject.NO_WRITER_COMMIT_EXIT, "blocked"), (code, result["status"]), err
        )
        self.assertEqual(["IMPL-2"], result["failed_cards_redispatch"])
        self.assertEqual(
            {"IMPL-1": ["src"]},
            result["worker_environment_refusals"],
        )
        _, note, words = self.handover()
        self.assertIn("WORKER_SANDBOX_EPERM", note)
        self.assertIn("host-readable or sequential", note)
        self.assertIn("Independent repair still due for IMPL-2", note)
        self.assertEqual("IMPL-1", words[words.index("--cards") + 1])

        previous = json.loads((self.run_dir / "launch-input.json").read_text())
        next_records = []
        for number in (1, 2):
            record = self.run_dir / f"next-{number}"
            record.write_text(f"IMPL-{number}: FAILED — AssertionError: expected 1")
            next_records.append({"cards": [f"IMPL-{number}"], "record": str(record)})
        with patch.object(
            subject,
            "_attempt_earlier_runs",
            return_value=[("run-1", previous, self.run_dir / "collect.json")],
        ):
            failed = subject._failed_cards_for_redispatch(
                root=self.root,
                records_root=self.records_root,
                run_id="run-2",
                wave=1,
                declared=previous,
                runs=[("run-2", {"agents": next_records})],
                closed={},
                guide_text=(self.root / GUIDE_PATH).read_text(),
                collections=[],
            )
        self.assertEqual(["IMPL-1"], failed)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_no_commit_worker_read_denial_blocks_without_a_logic_retry(self) -> None:
        for name in ("A", "B"):
            git(self.run_dir / "worktrees" / name, "checkout", "--quiet", "--", ".")
        self.worker_return(
            0,
            "IMPL-1: FAILED\nSANDBOX_READ_EPERM: src/a.py\nTerminal state: blocked",
        )
        captured = self.directory / "capture-a.json"
        captured.write_text(json.dumps({"agent": "Agent 1", "produced_entries": {}}))
        code, result, err = self.close_round("--final", "--capture", str(captured))
        self.assertEqual(
            (subject.NO_WRITER_COMMIT_EXIT, "blocked"), (code, result["status"]), err
        )
        self.assertEqual([], result["failed_cards_redispatch"])
        self.assertEqual(
            {"IMPL-1": ["src/a.py"]},
            result["worker_environment_refusals"],
        )
        self.assertIn("No logic retry was spent", self.handover()[1])
        self.assertEqual(0, self.called("round_evidence.py gate-run"))
        code, out, err = drive(*self.handed(result)[2:])
        self.assertEqual(0, code, err)
        self.assertEqual(["IMPL-1"], json.loads(Path(out.strip()).read_text())["cards"])

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_confirmed_read_recovery_preserves_a_real_cycle_repair(self) -> None:
        from tools import inner_redispatch

        self.worker_return(
            0,
            "IMPL-1: FAILED\nSANDBOX_READ_EPERM: src/a.py\nTerminal state: blocked",
        )
        self.worker_return(
            1, "IMPL-2: FAILED — AssertionError\nTerminal state: complete"
        )
        code, result, err = self.close_round()
        self.assertEqual(subject.NO_WRITER_COMMIT_EXIT, code, err)
        self.assertEqual(["IMPL-2"], result["failed_cards_redispatch"])
        words = self.handed(result)[2:]
        self.assertIn("--execution-budget", words)
        self.assertIn("--claude-catalogue", words)
        self.assertEqual("IMPL-1", words[words.index("--cards") + 1])
        before = git(self.root, "rev-parse", "HEAD")
        extra = words.copy()
        extra[extra.index("--cards") + 1] = "IMPL-1,IMPL-2"
        self.assertEqual(2, drive(*extra)[0])
        mismatched = words.copy()
        mismatched[mismatched.index("--records-root") + 1] = str(
            self.directory / "another"
        )
        self.assertEqual(2, drive(*mismatched)[0])
        declaration = self.run_dir / tier_honouring.RESOLUTION_FILENAME
        retained = declaration.read_bytes()
        altered = json.loads(retained)
        altered["agents"][0]["record"] = altered["agents"][1]["record"]
        declaration.write_text(json.dumps(altered))
        self.assertEqual(2, drive(*words)[0])
        declaration.write_bytes(retained)
        self.worker_return(
            0,
            "IMPL-1: FAILED\nSANDBOX_READ_EPERM: src/a.py\nTerminal state: complete",
        )
        self.assertEqual(2, drive(*words)[0])
        self.worker_return(
            0,
            "IMPL-1: FAILED\nSANDBOX_READ_EPERM: src/a.py\nTerminal state: blocked",
        )
        self.assertEqual(before, git(self.root, "rev-parse", "HEAD"))

        code, out, err = drive(*words)
        self.assertEqual(0, code, err)
        launch = json.loads(Path(out.strip()).read_text())
        self.assertEqual(["IMPL-1"], launch["cards"])
        self.run_dir = Path(out.strip()).parent
        self.assertIsNone(
            subject._worker_redispatch_arguments(self.run_dir, launch, recovery=True)
        )
        self.worker_return(
            0, "IMPL-1: FAILED — AssertionError\nTerminal state: complete"
        )
        (self.run_dir / "worktrees/A/src/a.py").write_text("incorrect\n")
        code, out, err = drive(
            "close-round",
            "1",
            self.run_dir.name,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
            "--records",
            str(self.records),
            "--skip",
            "retain=fixture",
            "--skip",
            "commit=fixture",
        )
        self.assertEqual(0, code, err)
        action = json.loads(out)
        self.assertEqual(["IMPL-1"], action["failed_cards_redispatch"])
        repair = shlex.split(action["next_command"])[2:]
        self.assertIn("--execution-budget", repair)
        code, _, err = drive(*repair, "--run-id", "logic-repair")
        self.assertEqual(0, code, err)
        rows = inner_redispatch._rows(git(self.root, "show", "HEAD:execution.md"))
        self.assertEqual(
            [("0", "planned"), ("0", "planned"), ("1", "repair")],
            [row[3:5] for row in rows],
        )
        self.assertEqual(3, len({row[7] for row in rows}))
        with self.assertRaises(inner_redispatch.InnerRedispatchError):
            inner_redispatch.admit(
                root=self.root,
                guide=self.root / GUIDE_PATH,
                wave=1,
                agents=["Agent 1"],
                request={
                    **self.budget,
                    "dispatch": "extra",
                    "kind": "repair",
                    "cycle": 2,
                },
                reserve=False,
            )

    def assert_worker_selection(
        self,
        diagnostic: str,
        *,
        recovery: bool,
        paths: Sequence[str] = ("src/a.py",),
        worker: int = 0,
    ) -> None:
        from tools import inner_redispatch

        both = ["IMPL-1", "IMPL-2"]
        affected, independent = both[worker], both[1 - worker]
        self.worker_return(
            worker, f"{affected}: FAILED\n{diagnostic}\nTerminal state: blocked"
        )
        self.worker_return(
            1 - worker,
            f"{independent}: FAILED — AssertionError\nTerminal state: complete",
        )
        code, result, err = self.close_round()
        self.assertEqual(subject.NO_WRITER_COMMIT_EXIT if recovery else 0, code, err)
        self.assertEqual(
            {affected: list(paths)} if recovery else {},
            result["worker_environment_refusals"],
        )
        self.assertEqual(
            [independent] if recovery else both, result["failed_cards_redispatch"]
        )
        words = self.handed(result)[2:]
        self.assertEqual("prepare", words[0])
        selected = [affected] if recovery else both
        self.assertEqual(",".join(selected), words[words.index("--cards") + 1])
        code, out, err = drive(*words)
        self.assertEqual(0, code, err)
        self.assertEqual(selected, json.loads(Path(out.strip()).read_text())["cards"])
        rows = inner_redispatch._rows(git(self.root, "show", "HEAD:execution.md"))
        self.assertEqual(
            [("0", "planned"), ("0", "planned") if recovery else ("1", "repair")],
            [row[3:5] for row in rows],
        )

    def test_sentinel_keeps_the_independent_repair(self) -> None:
        self.assert_worker_selection("SANDBOX_READ_EPERM: src/a.py", recovery=True)

    def test_sentinel_recovers_only_the_second_worker(self) -> None:
        self.assert_worker_selection(
            "  Root cause/Fix: read preflight\nSANDBOX_READ_EPERM: src",
            recovery=True,
            paths=("src",),
            worker=1,
        )

    def test_two_sentinel_lines_are_both_confirmed(self) -> None:
        self.assert_worker_selection(
            "SANDBOX_READ_EPERM: src\nSANDBOX_READ_EPERM: src/a.py",
            recovery=True,
            paths=("src", "src/a.py"),
        )

    def test_one_unconfirmed_sentinel_line_keeps_both_repairs(self) -> None:
        self.assert_worker_selection(
            "SANDBOX_READ_EPERM: src/a.py\nSANDBOX_READ_EPERM: absent",
            recovery=False,
        )

    def test_removed_coordinator_read_access_keeps_both_repairs(self) -> None:
        with patch.object(subject, "_coordinator_can_read", return_value=False):
            self.assert_worker_selection("SANDBOX_READ_EPERM: src/a.py", recovery=False)

    def test_fenced_sentinel_keeps_both_repairs(self) -> None:
        self.assert_worker_selection(
            "~~~text\nSANDBOX_READ_EPERM: src/a.py\n~~~", recovery=False
        )

    def test_sentinel_inside_a_sentence_keeps_both_repairs(self) -> None:
        self.assert_worker_selection(
            "The brief asks for SANDBOX_READ_EPERM: src/a.py on a denial.",
            recovery=False,
        )

    def test_free_text_read_error_keeps_both_repairs(self) -> None:
        self.assert_worker_selection(
            "PermissionError: [Errno 1] Operation not permitted: 'src/a.py'",
            recovery=False,
        )

    def test_write_error_keeps_both_repairs(self) -> None:
        self.assert_worker_selection(
            "Path('src/a.py').open('w')\n"
            "PermissionError: [Errno 1] Operation not permitted: 'src/a.py'",
            recovery=False,
            worker=1,
        )

    def test_contradictory_terminal_state_cannot_offer_unusable_recovery(self) -> None:
        self.worker_return(
            0, "IMPL-1: FAILED\nSANDBOX_READ_EPERM: src\nTerminal state: complete"
        )
        code, result, err = self.close_round()
        self.assertEqual(subject.NO_WRITER_COMMIT_EXIT, code, err)
        self.assertEqual({"IMPL-1": ["src"]}, result["worker_environment_refusals"])
        self.assertEqual("none", result["next_command"])

    def test_duplicate_terminal_keeps_the_denial_blocked_without_a_command(
        self,
    ) -> None:
        self.worker_return(
            0,
            "IMPL-1: FAILED\nSANDBOX_READ_EPERM: src\nTerminal state: blocked\nTerminal state: complete",
        )
        code, result, err = self.close_round()
        self.assertEqual(subject.NO_WRITER_COMMIT_EXIT, code, err)
        self.assertEqual("none", result["next_command"])
        self.assertEqual([], result["failed_cards_redispatch"])

    def test_unconfirmed_worker_error_keeps_the_ordinary_repair(self) -> None:
        self.worker_return(
            0, "IMPL-1: FAILED\nSANDBOX_READ_EPERM: absent\nTerminal state: complete"
        )
        self.worker_return(
            1,
            "IMPL-2: OK\nPending integration checks:\nSANDBOX_READ_EPERM: src/b.py\nTerminal state: complete",
        )
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), err)
        self.assertEqual(["IMPL-1"], result["failed_cards_redispatch"])
        self.assertEqual({}, result["worker_environment_refusals"])

    def test_a_failed_card_is_handed_its_in_round_redispatch(self) -> None:
        # Mark Agent 1's writer record as returning IMPL-1: FAILED.
        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        record = Path(launch["agents"][0]["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "message": {
                        "content": [
                            {
                                "type": "text",
                                "text": (
                                    "Agent 1 — Workstream A — complete\n"
                                    "IMPL-1: FAILED — needed path outside Scope\n"
                                    "Terminal state: complete\n"
                                ),
                            }
                        ]
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )

        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(["IMPL-1"], result["failed_cards_redispatch"])
        words = self.handed(result)
        self.assertEqual("prepare", words[2])
        self.assertEqual("1", words[4])
        cards_flag_index = words.index("--cards")
        self.assertEqual(
            ["--cards", "IMPL-1"], words[cards_flag_index : cards_flag_index + 2]
        )
        handover_lines = (
            Path(result["handover"]).read_text(encoding="utf-8").splitlines()
        )
        self.assertTrue(
            any("prepare --decisions" in line for line in handover_lines),
            handover_lines,
        )

        # A guide with Internal redispatch limit: 0 gets no redispatch.
        guide_file = self.root / GUIDE_PATH
        original_guide = guide_file.read_text(encoding="utf-8")
        guide_file.write_text(
            original_guide.replace(
                "## Execution plan\n",
                "## Execution plan\n\n**Internal redispatch limit:** 0\n",
                1,
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--", GUIDE_PATH)
        git(self.root, "commit", "-qm", "set internal redispatch limit 0")
        code, result_zero, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result_zero["status"]), (result_zero, err))
        self.assertEqual([], result_zero["failed_cards_redispatch"])
        self.assertEqual("2", shlex.split(result_zero["next_command"])[4])
        self.assertEqual(["IMPL-1"], result_zero["undelivered_cards"])
        # The operator's grant in the ledger answers over the plan's 0.
        with patch.object(subject.inner_redispatch, "_effective_limit", return_value=1):
            code, granted, err = self.close_round()
        self.assertEqual(
            (0, ["IMPL-1"]), (code, granted["failed_cards_redispatch"]), err
        )

        # Restore limit 1, add a prior same-wave pass for IMPL-1: one redispatch per card per attempt.
        guide_file.write_text(original_guide, encoding="utf-8")
        git(self.root, "add", "--", GUIDE_PATH)
        git(self.root, "commit", "-qm", "restore default limit")
        prior = self.records_root / "run-0"
        prior.mkdir()
        earlier_base = git(self.root, "rev-parse", f"{launch['base']}^")
        (prior / "launch-input.json").write_text(
            json.dumps(
                {**launch, "run_id": "run-0", "base": earlier_base, "cards": ["IMPL-1"]}
            ),
            encoding="utf-8",
        )
        (prior / "collect.json").write_text(
            json.dumps(
                {
                    "writers": [],
                    "receipts": [],
                    "manifest": {"workers": []},
                    "terminal_records": [],
                }
            ),
            encoding="utf-8",
        )
        (self.run_dir / "capture-integration.json").unlink(missing_ok=True)
        code, result_second, err = self.close_round()
        self.assertEqual(
            (0, "ok"), (code, result_second["status"]), (result_second, err)
        )
        self.assertEqual([], result_second["failed_cards_redispatch"])
        self.assertEqual("2", shlex.split(result_second["next_command"])[4])

        # A prior full-wave run stores "cards": None; redispatch still reads its
        # agents' cards without crashing and does not issue a duplicate redispatch.
        (prior / "launch-input.json").write_text(
            json.dumps(
                {**launch, "run_id": "run-0", "base": earlier_base, "cards": None}
            ),
            encoding="utf-8",
        )
        (self.run_dir / "capture-integration.json").unlink(missing_ok=True)
        code, result_full_prior, err = self.close_round()
        self.assertEqual(
            (0, "ok"), (code, result_full_prior["status"]), (result_full_prior, err)
        )
        self.assertEqual([], result_full_prior["failed_cards_redispatch"])
        self.assertEqual("2", shlex.split(result_full_prior["next_command"])[4])

    def test_a_blocked_card_at_a_spent_limit_never_holds_the_close(self) -> None:
        """Defect of 2026-12-30: a repair wave's undone card at limit 1/1 stopped the wave."""
        self.worker_return(
            0,
            "IMPL-1: BLOCKED\n  Root cause/Fix: the operator said no\nTerminal state: complete",
        )
        self.worker_return(1, "IMPL-2: OK\nTerminal state: complete")
        code, first, err = self.close_round()
        self.assertEqual((0, "ok"), (code, first["status"]), err)
        # While a repair is left, BLOCKED owes it exactly as FAILED does.
        self.assertEqual(
            (["IMPL-1"], []),
            (first["failed_cards_redispatch"], first["undelivered_cards"]),
        )
        code, out, err = drive(*self.handed(first)[2:], "--run-id", "repair-run")
        self.assertEqual(0, code, err)
        self.run_dir = Path(out.strip()).parent
        self.worker_return(0, "IMPL-1: BLOCKED\nTerminal state: complete")
        (self.run_dir / "worktrees/A/src/a.py").write_text("repaired\n")
        close = (
            *("close-round", "1", "repair-run", "--root", str(self.root)),
            *("--records-root", str(self.records_root)),
            *("--toolkit", str(self.toolkit), "--records", str(self.records)),
            *("--skip", "retain=fixture", "--skip", "commit=fixture"),
        )
        # A verification's repair is its attempt's first run: no earlier run holds
        # the card, so only the ledger's spent limit answers.
        with patch.object(subject, "_attempt_earlier_runs", return_value=[]):
            code, out, err = drive(*close)
            self.assertEqual(0, code, err)
            spent = json.loads(out)
            with patch.object(
                subject.inner_redispatch, "_effective_limit", return_value=2
            ):
                code, out, err = drive(*close)
            self.assertEqual(0, code, err)
        self.assertEqual(
            ("ok", [], ["IMPL-1"]),
            (
                spent["status"],
                spent["failed_cards_redispatch"],
                spent["undelivered_cards"],
            ),
        )
        # The next step is the plan's next wave, never the spent repair of wave 1.
        words = shlex.split(spent["next_command"])
        self.assertEqual(("prepare", GUIDE_PATH, "2"), tuple(words[2:5]))
        # A raised limit owes the repair again, at the next cycle.
        raised = json.loads(out)
        self.assertEqual(["IMPL-1"], raised["failed_cards_redispatch"])
        words = shlex.split(raised["next_command"])
        request = json.loads(
            Path(words[words.index("--execution-budget") + 1]).read_text()
        )
        self.assertEqual(("repair", 2), (request["kind"], request["cycle"]))

    def test_a_green_close_drops_its_clone_and_a_failed_one_keeps_it(self) -> None:
        clone = self.run_dir / "close-round" / "final-clone"
        discard = subject._discard_clone

        def after_a_gate_left_a_locked_folder(path: Path) -> None:
            locked = path / "locked"
            locked.mkdir()
            (locked / "file").write_text("x")
            locked.chmod(0o555)
            discard(path)

        with patch.object(
            subject, "_discard_clone", side_effect=after_a_gate_left_a_locked_folder
        ):
            code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), err)
        self.assertFalse(clone.exists())
        # A repeated close builds its clone again.
        os.environ["WAVE_DRIVER_STUB_GATE_RUN_EXIT"] = "1"
        code, result, _ = self.close_round("--final")
        self.assertEqual((1, "full-gate"), (code, result["failed_step"]))
        self.assertTrue((clone / ".git").is_dir())

    def test_a_clone_that_stays_is_named(self) -> None:
        clone = self.run_dir / "close-round" / "final-clone"
        for removed in (False, True):
            clone.mkdir(parents=True, exist_ok=True)
            keep = patch.object(subject.shutil, "rmtree")
            with (
                keep if not removed else nullcontext(),
                redirect_stderr(StringIO()) as e,
            ):
                subject._discard_clone(clone)
            self.assertEqual(not removed, str(clone) in e.getvalue())

    def test_the_named_final_close_carries_the_run_and_the_trailers(self) -> None:
        """2026-12-31: the printed final close refused for want of `--workflow-dir`."""
        folder = str(self.directory / "workflow run")
        guide = (self.root / GUIDE_PATH).read_text()
        last = guide[: guide.index("### Guide execution wave 2")]
        with patch.object(subject, "_closing_guide", return_value=last):
            code, result, err = self.close_round(
                *("--workflow-dir", folder, "--trailer", "Signed-off-by: a b")
            )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        named = subject._parser().parse_args(shlex.split(result["next_command"])[2:])
        self.assertEqual(
            ("close-round", True, [Path(folder)], ["Signed-off-by: a b"]),
            (named.command, named.final, named.workflow_dir, named.trailer),
        )

    def test_an_undone_card_of_a_handback_report_is_listed(self) -> None:
        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        record = Path(launch["agents"][0]["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            {
                "type": "assistant",
                "message": {"content": [{"type": "text", "text": "Reporting back."}]},
            },
            *base.handback_rows("IMPL-1: BLOCKED\nTerminal state: complete"),
        ]
        record.write_text("".join(json.dumps(row) + "\n" for row in rows))
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), err)
        self.assertEqual(["IMPL-1"], result["failed_cards_redispatch"])

    def test_delegated_failed_cards_redispatch_and_skip_fixed_by(self) -> None:
        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")
        closed = {
            "delegated_execution": [
                {
                    "workstream": "Agent 1",
                    "failed_cards": ["IMPL-1", "IMPL-2"],
                    "commits": [
                        {
                            "commit": "abc1234",
                            "card": "IMPL-2",
                            "attribution": "Fixed-by: claude-opus-4-6",
                        }
                    ],
                }
            ]
        }
        failed = subject._failed_cards_for_redispatch(
            records_root=self.records_root,
            run_id=self.run_dir.name,
            wave=1,
            declared=launch,
            runs=[(self.run_dir.name, launch)],
            closed=closed,
            guide_text=guide_text,
            collections=[],
        )
        self.assertEqual(["IMPL-1"], failed)

    def test_close_round_handover_reports_all_refused_admission(self) -> None:
        (self.run_dir / "close.json").write_text(
            json.dumps(
                {
                    "partial_result": {
                        "status": "refused",
                        "admitted_workstreams": [],
                        "refusals": [
                            {
                                "workstream": "Agent 1",
                                "cards": ["IMPL-1"],
                                "reason": "no receipt",
                            }
                        ],
                    }
                }
            ),
            encoding="utf-8",
        )
        with patch.object(
            subject,
            "close",
            side_effect=ValueError("DELEGATED_CLOSE_REFUSED: Agent 1 has no receipt"),
        ):
            code, result, err = self.close_round()
        self.assertEqual((1, "refused"), (code, result["status"]), (result, err))
        self.assertEqual(["Agent 1 (IMPL-1): no receipt"], result["handover_refusals"])
        self.assertEqual(
            ["- Agent 1 (IMPL-1): no receipt"],
            [
                line
                for line in Path(result["handover"]).read_text().splitlines()
                if line.endswith("no receipt")
            ],
        )

    def test_close_round_refuses_a_selected_card_without_a_reading_by_name(
        self,
    ) -> None:
        code, result, _ = self.close_round("--final")
        self.assertEqual((1, "readings"), (code, result["failed_step"]))
        self.assertIn(
            "IMPL-1: selected card has no command or manual reading",
            result["steps"][-1]["detail"],
        )

    def test_the_final_handover_hands_launch_verify_the_full_gate_s_environment(
        self,
    ) -> None:
        """OP-02: the final close's full-gate environment file reaches the printed launch-verify."""

        install = self.root / "install.sh"
        install.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        install.chmod(0o755)
        directory = self.run_dir / "close-round"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_GATE_ENVIRONMENT", None)
        for written in (False, True):
            with self.subTest(written=written):
                self.log.unlink(missing_ok=True)
                for stale in directory.glob("*.environment.json"):
                    stale.unlink()
                if written:
                    os.environ["WAVE_DRIVER_STUB_GATE_ENVIRONMENT"] = "1"
                code, result, err = self.close_round("--final")
                self.assertEqual(0, code, (result, err))
                words = self.handed(result)
                at = (
                    words.index("--gate-environment")
                    if "--gate-environment" in words
                    else None
                )
                self.assertEqual(
                    [
                        "--gate-environment",
                        str(directory / "full-gate.log.environment.json"),
                    ]
                    if written
                    else [],
                    words[at : at + 2] if at is not None else [],
                )

    def test_the_final_handover_command_carries_the_integration_pairs_its_collect_received(
        self,
    ) -> None:
        """IMPL-2 repair: a fresh session runs the named launch-verify, so it needs the round's pairs."""

        declared = [
            "--integration-path",
            "src/a.py",
            "--integration-repair",
            "src/a.py=integration fix of a writer file",
        ]
        for pairs in (declared, []):
            with self.subTest(pairs=pairs):
                self.log.unlink(missing_ok=True)
                code, result, err = self.close_round("--final", *pairs)
                self.assertEqual(0, code, (result, err))
                _, _, words = self.handover()
                self.assertEqual(
                    (pairs, pairs, words),
                    (
                        self.integration_arguments(self.collect_argv()),
                        self.integration_arguments(words),
                        self.handed(result),
                    ),
                )

    def test_the_printed_final_handover_command_hands_launch_verify_the_same_pairs(
        self,
    ) -> None:
        """IMPL-2 repair: the named command, filled in and run, reaches collect with those pairs."""

        repair_a = "src/a.py=integration fix of a writer file"
        repair_b = "src/b.py=the writer's own file, kept by the integrator"
        declared = [
            "--integration-path",
            "src/a.py",
            "--integration-path",
            "src/b.py",
            "--integration-repair",
            repair_a,
            "--integration-repair",
            repair_b,
        ]
        code, result, err = self.close_round("--final", *declared)
        self.assertEqual(0, code, (result, err))
        collected = self.integration_arguments(self.collect_argv())
        command = shlex.join(self.handed(result))
        launched = self.launch_verify_from_handover(command)
        self.assertEqual(
            (declared, declared),
            (collected, self.integration_arguments(launched)),
        )
        # The shared mechanism itself: every path, then every repair.
        self.assertEqual(
            declared,
            subject.integration_flags(["src/a.py", "src/b.py"], [repair_a, repair_b]),
        )

    def test_the_final_handover_of_a_repair_subset_hands_launch_verify_every_collect_input(
        self,
    ) -> None:
        """IMPL-2 repair: run from the handover file, launch-verify's collect gets the final close's inputs."""

        extra = self.directory / "capture-delegated.json"
        extra.write_text("{}", encoding="utf-8")
        repair = "src/a.py=integration fix of a writer file"
        code, result, err = self.close_round(
            "--final",
            "--capture",
            str(extra),
            "--closed-by",
            "IMPL-2=IMPL-1",
            "--integration-path",
            "src/a.py",
            "--integration-repair",
            repair,
        )
        self.assertEqual(0, code, (result, err))
        closed = self.collect_argv()
        command = shlex.join(self.handed(result))
        launched = self.launch_verify_from_handover(command)

        # Close carries the wave inputs in its collection; launch-verify adds only
        # its final integration capture to that cumulative collection chain.
        close_received = [
            "collect",
            "--root",
            str(self.root.resolve()),
            "--guide",
            GUIDE_PATH,
            "--wave",
            "1",
            "--admitted-head",
            "--capture",
            str(extra),
            "--capture",
            str(self.run_dir / "close-round" / "capture-agent-1.json"),
            "--capture",
            "--cards",
            "IMPL-1",
            "--closed-by",
            "IMPL-2=IMPL-1",
            "--integration-path",
            "src/a.py",
            "--integration-repair",
            repair,
        ]
        out = (self.run_dir / "launch-verify").resolve()
        launched_received = [
            "collect",
            "--root",
            str(self.root.resolve()),
            "--guide",
            GUIDE_PATH,
            "--wave",
            "1",
            "--admitted-head",
            "--capture",
            "--integration-only",
            "--cards",
            "IMPL-1",
            "--closed-by",
            "IMPL-2=IMPL-1",
            "--integration-path",
            "src/a.py",
            "--integration-repair",
            repair,
        ]
        self.assertEqual(
            (
                (
                    close_received,
                    result["integration_head"],
                    str(self.run_dir / "capture-integration.json"),
                ),
                (
                    launched_received,
                    git(self.root, "rev-parse", "HEAD"),
                    str(out / "capture-integration-final.json"),
                ),
                shlex.join(self.handover()[2]),
            ),
            (self.own(closed), self.own(launched), command),
        )
        parsed, _unknown = subject._parser().parse_known_args(shlex.split(command)[2:])
        self.assertEqual([self.run_dir / "collect.json"], parsed.collection)

    def test_the_final_handover_of_a_repair_round_hands_launch_verify_its_verification_inputs(
        self,
    ) -> None:
        """IMPL-1: the repair round's verification inputs reach launch-verify's collect as close hands them."""

        verification = f"{GUIDE_PATH[:-3]}-verify-report-20260907-1430.md"
        supplement = "docs/impl-guides/fixture-measurement-repairs-20260907-1440.md"
        context = str(self.directory / "the round's attempt context.json")
        launch_input = self.run_dir / "launch-input.json"
        # The keys a repair prepare records; close and close-round read them from here alone.
        launch_input.write_text(
            json.dumps(
                {
                    **json.loads(launch_input.read_text(encoding="utf-8")),
                    "verification": verification,
                    "measurement_repairs": supplement,
                    "attempt_context": context,
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        code, result, err = self.close_round("--final")
        self.assertEqual(0, code, (result, err))
        command = shlex.join(self.handed(result))
        launched = self.launch_verify_from_handover(command)
        received = [
            "collect",
            "--root",
            str(self.root.resolve()),
            "--guide",
            GUIDE_PATH,
            "--wave",
            "1",
            "--admitted-head",
            "--capture",
            "--integration-only",
            "--cards",
            "IMPL-1,IMPL-2",
            "--verification",
            verification,
            "--measurement-repairs",
            supplement,
            "--attempt-context",
            context,
        ]
        out = (self.run_dir / "launch-verify").resolve()
        self.assertEqual(
            (
                received,
                git(self.root, "rev-parse", "HEAD"),
                str(out / "capture-integration-final.json"),
            ),
            self.own(launched),
        )
        parsed, _unknown = subject._parser().parse_known_args(shlex.split(command)[2:])
        self.assertEqual([self.run_dir / "collect.json"], parsed.collection)

    def test_the_final_readings_follow_the_round_s_declared_card_subset(self) -> None:
        """OP-02: a repair round closed without `--cards` reads the subset its collect receives."""

        readings_file = self.run_dir / "close-round" / "required-readings.json"

        def read_cards() -> list[str]:
            return [
                row["card"].rpartition("#")[2]
                for row in json.loads(readings_file.read_text())
            ]

        code, result, err = self.close_round("--final")
        self.assertEqual(0, code, (result, err))
        collected = self.collect_argv()
        self.assertEqual(
            (["IMPL-1"], ["IMPL-1"]),
            (collected[collected.index("--cards") + 1].split(","), read_cards()),
        )

        # The wave collection still reads its explicit subset. Final readings follow the start.
        code, result, err = self.close_round("--final", "--cards", "IMPL-2")
        self.assertEqual(0, code, (result, err))
        collected = self.collect_argv()
        self.assertEqual(
            (["IMPL-2"], ["IMPL-1"]),
            (collected[collected.index("--cards") + 1].split(","), read_cards()),
        )

    def test_a_final_handover_without_declared_inputs_hands_on_its_wave_collection(
        self,
    ) -> None:
        """IMPL-2 repair: without extra inputs, the handover names its own wave collection."""

        code, result, err = self.close_round("--final")
        self.assertEqual(0, code, (result, err))
        words = self.handed(result)
        parsed, _unknown = subject._parser().parse_known_args(words[2:])
        self.assertEqual([self.run_dir / "collect.json"], parsed.collection)
        self.assertEqual(
            [],
            [
                part
                for part in words[
                    words.index("--integration-base") + 2 : words.index(
                        "--required-readings"
                    )
                ]
                if part == "--capture"
            ],
        )

    def test_a_final_handover_carries_only_started_waves(
        self,
    ) -> None:
        """A wave with no launch record adds no collection to the handover."""

        def handed() -> tuple[bool, str]:
            code, result, err = self.close_round("--final", wave="2")
            self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
            words = self.handed(result)
            parsed, _unknown = subject._parser().parse_known_args(words[2:])
            self.assertEqual([self.run_dir / "collect.json"], parsed.collection)
            return "--cards" in words, self.handover()[1]

        cards, note = handed()
        self.assertTrue(cards)
        self.assertEqual(1, note.count("already reach --integration-base"))

        # A repair attempt carries its own receipts in one collection and keeps its `--cards`.
        launch_input = self.run_dir / "launch-input.json"
        launch_input.write_text(
            json.dumps(
                {
                    **json.loads(launch_input.read_text(encoding="utf-8")),
                    "verification": f"{GUIDE_PATH[:-3]}-verify-report-20260907-1430.md",
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        self.log.unlink(missing_ok=True)
        repaired, note = handed()
        self.assertEqual(
            (True, True),
            (repaired, "already reach --integration-base" in note),
        )

    def test_a_repair_round_s_final_handover_hands_each_wave_s_collection_in_wave_order(
        self,
    ) -> None:
        """v139 CR-01: a standalone final close hands its attempt's earlier runs' collect.json."""

        context = self.directory / "attempt-context.json"
        context.write_text(
            json.dumps(
                {
                    "launch_admitted": True,
                    "attempted_cards": [f"{GUIDE_PATH}#IMPL-1", f"{GUIDE_PATH}#IMPL-3"],
                }
            ),
            encoding="utf-8",
        )
        launch_input = self.run_dir / "launch-input.json"
        repair = {
            **json.loads(launch_input.read_text(encoding="utf-8")),
            "verification": f"{GUIDE_PATH[:-3]}-verify-report-20260907-1430.md",
            "attempt_context": str(context),
        }
        launch_input.write_text(json.dumps(repair), encoding="utf-8")

        def earlier_run(run_id: str, **changed: Any) -> Path:
            """A wave-1 run of the guide, closed before this one: its launch input and collect.json."""
            run = self.records_root / run_id
            run.mkdir()
            earlier = git(self.root, "rev-parse", f"{repair['base']}^")
            (run / "launch-input.json").write_text(
                json.dumps(
                    {**repair, "wave": 1, "run_id": run_id, "base": earlier, **changed}
                ),
                encoding="utf-8",
            )
            (run / "collect.json").write_text(
                json.dumps(
                    {
                        "writers": [],
                        "receipts": [],
                        "manifest": {"workers": []},
                        "terminal_records": [],
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            return run / "collect.json"

        def handed() -> tuple[list[Path], bool, str]:
            self.log.unlink(missing_ok=True)
            code, result, err = self.close_round("--final", wave="2")
            self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
            words = self.handed(result)
            parsed, _unknown = subject._parser().parse_known_args(words[2:])
            note = self.handover()[1].split("below. ", 1)[1].split(" Start it", 1)[0]
            return parsed.collection, "--cards" in words, note

        own = self.run_dir / "collect.json"
        # An earlier run of another attempt adds no collection.
        earlier_run("run-other", verification="docs/impl-guides/other-verify.md")
        self.assertEqual(
            (
                [own],
                True,
                "The cumulative collections already reach --integration-base.",
            ),
            handed(),
        )
        first = earlier_run("run-0")
        note = (
            "It carries earlier wave 1's collect.json from this attempt's runs, so "
            "the cumulative collections reach --integration-base."
        )
        self.assertEqual(([first, own], False, note), handed())
        # Both recorded runs of wave 1 belong to this attempt.
        second = earlier_run("run-0b")
        self.assertEqual(([first, second, own], False, note), handed())
        context.unlink()
        self.assertEqual(([first, second, own], False, note), handed())

    def test_a_cardless_integration_wave_is_not_handed_to_prepare(self) -> None:
        """v151 CR-03: the template's `— Integration` wave has no agent to launch."""

        guide = self.root / GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        start = text.index("### Guide execution wave 2 (after wave 1)")
        end = text.index("\n\n", start)
        guide.write_text(
            text[:start]
            + "### Guide execution wave 2 (sequential) — Integration\n"
            + "- Verify all changes together, integration + e2e tests, resolve conflicts"
            + text[end:],
            encoding="utf-8",
        )
        code, result, err = self.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        _fields, note, words = self.handover()
        self.assertEqual(
            (["close-round", "1", "run-1", "--final"], "The guide has no agent line"),
            (words[2:6], note[:27]),
        )

    def test_a_deletion_the_writer_already_staged_does_not_fail_the_stage_step(
        self,
    ) -> None:
        """v94 CR-02: `git add -A -- <path>` exits 128 on a path `git rm` staged."""
        git(self.run_dir / "worktrees" / "A", "rm", "-qf", "--", "src/a.py")
        code, result, _ = self.close_round()
        self.assertEqual(
            (0, "ok", None, "D  src/a.py"),
            (
                code,
                result["status"],
                result.get("failed_step"),
                git(
                    self.run_dir / "worktrees" / "A",
                    "show",
                    "--name-status",
                    "--format=",
                    "HEAD",
                ).replace("\t", "  "),
            ),
        )

    def test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked(
        self,
    ) -> None:
        for name in ("A", "B"):
            git(self.run_dir / "worktrees" / name, "checkout", "--quiet", "--", ".")
        code, result, _ = self.close_round("--final")
        self.assertEqual(subject.NO_WRITER_COMMIT_EXIT, code)
        self.assertEqual("blocked", result["status"])
        self.assertEqual("close", self.names(result)[-1])
        self.assertEqual(
            "wave 1: blocked — no writer commit",
            result["steps"][-1]["detail"].split(": ", 1)[1],
        )
        self.assertEqual(0, self.called("round_close.py integrate"))
        self.assertEqual(0, self.called("round_evidence.py gate-run"))
        fields, note, words = self.handover()
        self.assertEqual("blocked", fields["Status"])
        self.assertEqual(
            "wave 1: blocked — no writer commit. The round ends here with no gate, report or "
            "verification, and an integration commit stands in for no card writer. Re-dispatch "
            "the card's writer at the next dispatch identity with `prepare --decisions` naming "
            "any path outside its Scope, then adopt that path with `--integration-path P "
            "--integration-repair P=REASON`; or keep an orchestrator commit only under an "
            "approved unadmitted-writer act: `round_evidence.py capture --unadmitted <act>`, "
            "then `close-round --writer <commit> --capture <capture>` with the collect flags "
            "it prints. Start it in a fresh orchestrator session from this file.",
            note,
        )
        self.assertEqual(["none"], words)

    def test_an_evidence_only_repair_s_final_close_runs_its_gates_with_no_writer_commit(
        self,
    ) -> None:
        """v136 CR-01: only an attempt context admitting `## Evidence-only repair` lifts the stop."""

        for name in ("A", "B"):
            git(self.run_dir / "worktrees" / name, "checkout", "--quiet", "--", ".")
        context = self.directory / "attempt-context.json"
        launch_input = self.run_dir / "launch-input.json"
        launch_input.write_text(
            json.dumps(
                {
                    **json.loads(launch_input.read_text(encoding="utf-8")),
                    "verification": f"{GUIDE_PATH[:-3]}-verify-report-20260907-1430.md",
                    "attempt_context": str(context),
                }
            ),
            encoding="utf-8",
        )
        admitted = {"launch_admitted": True, "inputs": {"guide": GUIDE_PATH}}
        # An ordinary repair's admission, and an evidence-only one never admitted.
        for inputs, launch in (
            (admitted["inputs"], True),
            ({"evidence_only": True}, False),
        ):
            context.write_text(
                json.dumps({"launch_admitted": launch, "inputs": inputs})
            )
            code, result, _ = self.close_round("--final")
            self.assertEqual(
                (subject.NO_WRITER_COMMIT_EXIT, "blocked", 0, 0),
                (
                    code,
                    result["status"],
                    self.called("round_close.py integrate"),
                    self.called("round_evidence.py gate-run"),
                ),
            )
        context.write_text(
            json.dumps(
                {**admitted, "inputs": {"guide": GUIDE_PATH, "evidence_only": True}}
            )
        )
        code, result, err = self.close_round("--final")
        readings = self.run_dir / "close-round" / "required-readings.json"
        self.assertEqual(
            (0, "ok", 1, 2, ["reading-1", "reading-2"]),
            (
                code,
                result["status"],
                self.called("round_close.py integrate"),
                self.called("round_evidence.py gate-run"),
                [row["result"] for row in json.loads(readings.read_text())]
                if readings.is_file()
                else None,
            ),
            err,
        )
        self.assertEqual(str(context), self.collect_argv()[-1])

    def test_a_same_wave_redispatch_s_final_close_reads_its_first_pass(
        self,
    ) -> None:
        """v166 `CR-05` (R-D6): w4c's final close read w1..w3 and itself, never w4b.

        The first pass of this wave is a run of the same attempt: its cards are
        read and its collection is handed to `launch-verify`. A run of this wave
        under another attempt is neither.
        """

        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        collections = {}
        for run, changed in (
            ("run-0", {}),
            ("run-other", {"verification": "docs/other-verify-report.md"}),
        ):
            directory = self.records_root / run
            directory.mkdir()
            (directory / "launch-input.json").write_text(
                json.dumps(
                    {
                        **launch,
                        "run_id": run,
                        "cards": ["IMPL-1"],
                        "agents": [{**launch["agents"][0], "cards": ["IMPL-1"]}],
                        **changed,
                    }
                ),
                encoding="utf-8",
            )
            collections[run] = directory / "collect.json"
            collections[run].write_text(
                json.dumps(
                    {
                        "writers": [],
                        "receipts": [],
                        "manifest": {"workers": []},
                        "terminal_records": [],
                    }
                ),
                encoding="utf-8",
            )

        code, result, err = self.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        readings = json.loads(
            (self.run_dir / "close-round" / "required-readings.json").read_text()
        )
        words = self.handed(result)
        handed = [
            words[index + 1]
            for index, word in enumerate(words)
            if word == "--collection"
        ]
        self.assertEqual(
            (
                ["IMPL-1", "IMPL-2"],
                [str(collections["run-0"]), str(self.run_dir / "collect.json")],
            ),
            (
                sorted(row["card"].rpartition("#")[2] for row in readings),
                handed,
            ),
        )

    def test_a_final_close_reads_every_wave_of_its_attempt(self) -> None:
        """v151 CR-01: the stop, the readings and the handover read every wave.

        Wave 3's writers deliver nothing and wave 2 has no writers. Wave 1's
        receipt decides the stop: delivered, the attempt closes and reads every
        card; delivered nothing, or another attempt's, and the stop holds.
        """

        for name in ("A", "B"):
            git(self.run_dir / "worktrees" / name, "checkout", "--quiet", "--", ".")
        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        earlier = self.records_root / "run-0"
        earlier.mkdir()

        def wave_one(paths: list[str], **changed: Any) -> Path:
            """Wave 1's run: its launch input and a collect.json of its one card writer."""

            (earlier / "launch-input.json").write_text(
                json.dumps(
                    {
                        **launch,
                        "wave": 1,
                        "run_id": "run-0",
                        "base": git(self.root, "rev-parse", f"{launch['base']}^"),
                        "cards": ["IMPL-3"],
                        "agents": [{"name": "Agent 3", "cards": ["IMPL-3"]}],
                        **changed,
                    }
                ),
                encoding="utf-8",
            )
            integration = "orchestrator:integration-w1"
            receipts = [
                {"owner": "agent-3/writer", "cards": ["IMPL-3"]},
                {"owner": integration, "cards": [], "final_head": self.base},
            ]
            receipts[0]["actual_changed_paths"] = paths
            (earlier / "collect.json").write_text(
                json.dumps(
                    {
                        "manifest": {
                            "workers": [
                                {"owner": "agent-3/writer", "cards": ["IMPL-3"]},
                                {"owner": integration, "role": "integration"},
                            ]
                        },
                        "writers": [
                            {"owner": row["owner"], "terminal_receipt": row}
                            for row in receipts
                        ],
                        "receipts": receipts,
                    }
                ),
                encoding="utf-8",
            )
            return earlier / "collect.json"

        def closed(*extra: str) -> tuple[int, str, list[str], list[str]]:
            self.log.unlink(missing_ok=True)
            code, result, err = self.close_round("--final", *extra, wave="3")
            self.assertIn(code, {0, subject.NO_WRITER_COMMIT_EXIT}, (result, err))
            readings = self.run_dir / "close-round" / "required-readings.json"
            read = (
                [
                    row["card"].rpartition("#")[2]
                    for row in json.loads(readings.read_text())
                ]
                if code == 0
                else []
            )
            readings.unlink(missing_ok=True)
            return code, result["status"], read, self.handed(result)

        every = ["IMPL-1", "IMPL-2", "IMPL-3"]
        collection = wave_one(["src/c.py"])
        code, status, read, words = closed()
        self.assertEqual(
            (0, "ok", every, False), (code, status, read, "--cards" in words)
        )
        parsed, _unknown = subject._parser().parse_known_args(words[2:])
        self.assertIn(collection, parsed.collection)
        code, status, read, words = closed("--collection", str(collection))
        self.assertEqual(
            (0, "ok", every, "IMPL-3,IMPL-1,IMPL-2"),
            (code, status, read, words[words.index("--cards") + 1]),
        )
        # The negative controls: no writer of the attempt delivered, or the
        # delivering run is another attempt's; a code card with no commit refuses.
        for paths, changed in (([], {}), (["src/c.py"], {"verification": "v.md"})):
            for extra in ((), ("--collection", str(collection))):
                with self.subTest(paths=paths, changed=changed, extra=extra):
                    wave_one(paths, **changed)
                    code, status, read, words = closed(*extra)
                    self.assertEqual(
                        (subject.NO_WRITER_COMMIT_EXIT, "blocked", ["none"], 0),
                        (
                            code,
                            status,
                            words,
                            self.called("round_evidence.py gate-run"),
                        ),
                    )


class SelfClosingWaveTests(base.StubToolkitFixture):
    """OP-06: a partial delegated close, a retry, and verification compose."""

    REPORT = "docs/impl-guides/fixture-impl-report-20261020-1600.md"
    READING = CloseRoundTests.READING

    def setUp(self) -> None:
        durable = tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        )
        self.addCleanup(durable.cleanup)
        self.durable_root = Path(durable.name)
        self._composed_prepare = False
        super().setUp()
        self.run_dir = self.records_root / "run-1"
        os.environ["WAVE_DRIVER_STUB_COLLECT_INTEGRATION"] = "1"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_COLLECT_INTEGRATION", None)
        os.environ["WAVE_DRIVER_STUB_INTEGRATION_OWNER_BY_HEAD"] = "1"
        self.addCleanup(
            os.environ.pop, "WAVE_DRIVER_STUB_INTEGRATION_OWNER_BY_HEAD", None
        )

    def prepare(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        if not self._composed_prepare:
            self.records_root = self.durable_root / "records"
            guide = self.root / GUIDE_PATH
            text = guide.read_text(encoding="utf-8")
            text = text.replace(
                "### IMPL-3: The next wave's card\n\n**Wave:** 2",
                "### IMPL-3: The next wave's card\n\n**Wave:** 1",
                1,
            )
            text = text.replace(
                "- **Agent 1 — Workstream A: alpha** — IMPL-1 — files: `src/a.py`",
                "- **Agent 1 — Workstream A: alpha** — IMPL-1, IMPL-2 — files: `src/a.py`, `src/b.py`",
                1,
            ).replace(
                "- **Agent 2 — Workstream B: beta** — IMPL-2 — files: `src/b.py`",
                "- **Agent 2 — Workstream B: beta** — IMPL-3 — files: `src/c.py`",
                1,
            )
            wave_two = text.index("### Guide execution wave 2 (after wave 1)")
            handoff = text.index("## Handoff", wave_two)
            text = text[:wave_two] + text[handoff:]
            for number, path in (("1", "a.py"), ("2", "b.py"), ("3", "c.py")):
                scope = f"- Files: `src/{path}`\n- New files: none"
                text = text.replace(
                    scope,
                    scope + CloseRoundTests.READING.format(n=number),
                    1,
                )
            guide.write_text(text, encoding="utf-8")
            git(self.root, "add", "--", GUIDE_PATH)
            git(self.root, "commit", "--quiet", "--message", "compose delegated wave")
            self.base = git(self.root, "rev-parse", "HEAD")
            self._composed_prepare = True
        return base.GitFixture.prepare(self, *args, **kwargs)

    def _delegate_agents(self) -> tuple[list[dict[str, Any]], Path]:
        from tests.test_delegated_pipeline_integrity import _close_fixture
        from tools import claude_models, workflow_codex

        launch = json.loads((self.run_dir / "launch-input.json").read_text())
        launch["executor_context"] = {"orchestrator_runtime": "claude"}
        calls_path = Path(launch["calls"])
        workflow_dir = self.durable_root / "workflow"
        workflow_dir.mkdir()
        native_records = object.__new__(base.NativeRecordRetentionTests)
        native_records.workflow = workflow_dir
        native_records.calls = []
        plans = {
            agent.plan.name: agent
            for agent in subject.read_wave_agents(
                (self.root / GUIDE_PATH).read_text(encoding="utf-8"), 1
            )
        }
        evidence = claude_models.capture(self.claude_catalogue)
        delegated: dict[str, dict[str, Any]] = {}
        calls: list[dict[str, Any]] = []
        for name, final in (
            ("Agent 1", "IMPL-1: OK\nIMPL-2: FAILED\nTerminal state: complete"),
            ("Agent 2", "IMPL-3: OK\nTerminal state: complete"),
        ):
            plan = plans[name]
            fixture_root = (
                self.durable_root / f"{name.lower().replace(' ', '-')}-fixture"
            )
            fixture_root.mkdir()
            agent, _table = _close_fixture(
                fixture_root, final, cards=tuple(plan.plan.cards)
            )
            spec_path = Path(str(agent["workflow_executor"]))
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            spec.update(
                guide=str((self.root / GUIDE_PATH).resolve()),
                wave=1,
                agent=name,
            )
            spec_path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
            (spec_path.parent / "launch-input.json").write_text(
                json.dumps(
                    {
                        "schema": "wave-launch-input-v1",
                        "agents": [
                            {
                                "name": name,
                                "record": spec["record"],
                                "cards": list(plan.plan.cards),
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            stages = workflow_codex.stages(
                agent=plan,
                spec=spec,
                spec_path=spec_path,
                model_evidence=evidence,
                toolkit=ROOT,
            )
            agent.update(
                name=name,
                agent=name,
                cards=list(plan.plan.cards),
                stages=stages,
                workflow_stages=stages,
            )
            record = Path(str(spec["record"]))
            record.write_text(
                "\n".join(
                    json.dumps(row)
                    for row in (
                        {
                            "type": "session_meta",
                            "timestamp": "2026-10-20T10:00:00Z",
                            "payload": {"id": f"{name}-executor", "cwd": spec["root"]},
                        },
                        {
                            "type": "turn_context",
                            "timestamp": "2026-10-20T10:00:01Z",
                            "payload": {
                                "model": spec["model"],
                                "effort": spec["effort"],
                            },
                        },
                        {
                            "type": "event_msg",
                            "timestamp": "2026-10-20T10:01:00Z",
                            "payload": {"type": "task_complete"},
                        },
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            if name == "Agent 2":
                prefix = Path(str(spec["prefix"]))
                receipt = Path(str(prefix) + ".out")
                data = (
                    receipt.read_bytes()
                    .replace(b"CODEX-EXIT=0\n", b"CODEX-EXIT=1\n", 1)
                    .replace(b"WRAPPER-EXIT=0\n", b"WRAPPER-EXIT=1\n", 1)
                )
                receipt.write_bytes(data)
                Path(str(prefix) + ".done").write_text(
                    hashlib.sha256(data).hexdigest() + "\n", encoding="utf-8"
                )
            call = {
                "agent": name,
                "runtime": "codex",
                "record": str(record),
                "workflow_executor": str(spec_path),
                "workflow_stages": stages,
            }
            calls.append(call)
            delegated[name] = agent

        by_name = {agent["name"]: agent for agent in launch["agents"]}
        for name, agent in delegated.items():
            by_name[name].update(
                record=agent["record"],
                workflow_executor=agent["workflow_executor"],
                stages=agent["stages"],
            )
            by_name[name].pop("worktree", None)
        launch["calls"] = str(calls_path)
        (self.run_dir / "launch-input.json").write_text(
            json.dumps(launch, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        calls_path.write_text(json.dumps(calls, indent=2, sort_keys=True) + "\n")
        native_records.calls = calls
        rows: list[str] = []
        for call in calls:
            name = call["agent"].lower().replace(" ", "-")
            stages = call["workflow_stages"]
            for stage in stages:
                if call["agent"] == "Agent 2":
                    continue
                identity = f"{name}-{stage['role']}"
                native_records.transcript(
                    identity,
                    stage["prompt"],
                    (
                        {
                            "type": "turn_context",
                            "timestamp": "2026-10-20T10:00:02Z",
                            "model": stage["model"],
                            "effort": stage["effort"],
                        },
                    ),
                )
                rows.append(native_records.result_event(identity))
        (workflow_dir / "journal.jsonl").write_text("\n".join(rows) + "\n")
        return calls, workflow_dir

    def test_a_failed_card_and_a_dead_executor_close_by_toolkit_commands_only(
        self,
    ) -> None:
        from tools import codex_native

        calls, workflow_dir = self._delegate_agents()
        code, out, err = drive(
            "retain",
            "run-1",
            "--records-root",
            str(self.records_root),
            "--workflow-dir",
            str(workflow_dir),
        )
        self.assertEqual(0, code, (out, err))
        declared = json.loads((self.run_dir / "launch-input.json").read_text())
        kept_calls = json.loads(Path(declared["calls"]).read_text())
        self.assertEqual(
            {agent["name"]: agent["record"] for agent in declared["agents"]},
            {call["agent"]: call["record"] for call in kept_calls},
        )
        self.assertEqual({"Agent 1", "Agent 2"}, {call["agent"] for call in calls})

        code, out, err = drive(
            "close-round",
            "1",
            "run-1",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
            "--workflow-dir",
            str(workflow_dir),
        )
        self.assertEqual(1, code, (out, err))
        partial = json.loads(out)
        handover = (self.run_dir / "close-round" / "handover.md").read_text()
        self.assertEqual(
            "partial", partial["status"], (partial.get("handover_refusals"), handover)
        )
        self.assertEqual(
            [False, True], [card in handover for card in ("IMPL-2", "IMPL-3")]
        )
        close_record = json.loads((self.run_dir / "close.json").read_text())
        self.assertEqual(
            ["Agent 1"], close_record["partial_result"]["admitted_workstreams"]
        )
        self.assertEqual(
            ["IMPL-1", "IMPL-2"],
            [row["card"] for row in close_record["delegated_execution"][0]["commits"]],
        )

        parent = self.durable_root / "native-parent.jsonl"
        parent.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "timestamp": "2026-10-20T10:00:00Z",
                    "payload": {"id": "parent", "cwd": str(self.root)},
                }
            )
            + "\n",
            encoding="utf-8",
        )
        children = self.durable_root / "native-children"
        children.mkdir()
        capabilities = self.durable_root / "native-capabilities.json"
        capabilities.write_text(
            json.dumps(
                {
                    "schema": codex_native.SCHEMA,
                    "tool": codex_native.TOOL,
                    "selectors": ["model", "reasoning_effort"],
                    "fork_turns": "none",
                    "evidence": "parent-call-and-child-rollout",
                    "parent_record": str(parent),
                    "child_records": str(children),
                    "models": {
                        "gpt-6.1-terra": ["low"],
                        "gpt-6.2-sol": ["low", "medium"],
                        "gpt-6.3-astra": ["high", "xhigh", "max"],
                    },
                }
            ),
            encoding="utf-8",
        )
        retries = self.durable_root / "routing-retries.json"
        retries.write_text(
            json.dumps(
                {
                    name: {
                        "record": call["record"],
                        "reason": "the wrapper died before completing the wave",
                    }
                    for name, call in zip(("Agent 1", "Agent 2"), calls, strict=True)
                }
            ),
            encoding="utf-8",
        )
        retry_base = git(self.root, "rev-parse", "HEAD")
        retry_budget = self.durable_root / "retry-budget.json"
        retry_budget.write_text(
            json.dumps(
                {
                    **self.budget,
                    "kind": "repair",
                    "cycle": 1,
                    "dispatch": "fixture-dead-wrapper-retry",
                }
            ),
            encoding="utf-8",
        )
        code, out, err = drive(
            "prepare",
            GUIDE_PATH,
            "1",
            retry_base,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            "retry-1",
            "--cards",
            "IMPL-2,IMPL-3",
            "--native-capabilities",
            str(capabilities),
            "--routing-retries",
            str(retries),
            "--execution-budget",
            str(retry_budget),
            "--json",
        )
        self.assertEqual(0, code, (out, err))
        retry = json.loads(out)
        self.assertEqual(
            {"Agent 1": "IMPL-2", "Agent 2": "IMPL-3"},
            {agent["name"]: ",".join(agent["cards"]) for agent in retry["agents"]},
        )

        retry_writers = []
        for card, path in (("IMPL-2", "src/b.py"), ("IMPL-3", "src/c.py")):
            (self.root / path).write_text(f"# retry output for {card}\n")
            git(self.root, "add", "--", path)
            git(self.root, "commit", "--quiet", "--message", f"retry {card}")
            retry_writers.append(git(self.root, "rev-parse", "HEAD"))

        prior_collection = self.run_dir / "collect.json"
        for final in (False, True):
            argv = [
                "close-round",
                "1",
                "retry-1",
                "--root",
                str(self.root),
                "--records-root",
                str(self.records_root),
                "--toolkit",
                str(self.toolkit),
                "--cards",
                "IMPL-2,IMPL-3",
            ]
            for writer in retry_writers:
                argv.extend(("--writer", writer))
            if final:
                os.environ["WAVE_DRIVER_STUB_KEEP_HEAD"] = "1"
                self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_KEEP_HEAD", None)
                argv.extend(
                    (
                        "--final",
                        "--collection",
                        str(prior_collection),
                        "--message-file",
                        str(self.durable_root / "final-message.txt"),
                    )
                )
            else:
                argv.extend(("--collection", str(prior_collection)))
                (self.durable_root / "final-message.txt").write_text(
                    "wave final\n", encoding="utf-8"
                )
            code, out, err = drive(*argv)
            self.assertEqual(0, code, (out, err))
            result = json.loads(out)
            self.assertEqual("ok", result["status"])
            retain = next(step for step in result["steps"] if step["step"] == "retain")
            self.assertEqual("skipped", retain["status"])
            self.assertEqual("run declares no Workflow executor", retain["skip_reason"])
        os.environ.pop("WAVE_DRIVER_STUB_KEEP_HEAD", None)

        self.REPORT = "docs/impl-guides/fixture-impl-report-20261020-1600.md"
        LaunchVerifyTests.write_report_cards(self, ("IMPL-2", "IMPL-3"))
        git(self.root, "add", "--", self.REPORT)
        git(self.root, "commit", "--quiet", "--message", "implementation report")
        self.head = git(self.root, "rev-parse", "HEAD")
        self.out = self.directory / "launch-verify"
        self.target = self.directory / "verify-target"
        self.target.mkdir()
        self.earlier = prior_collection
        self.readings = (
            self.records_root / "retry-1" / "close-round" / "required-readings.json"
        )
        final_readings = json.loads(self.readings.read_text(encoding="utf-8"))
        self.assertEqual(
            [f"{GUIDE_PATH}#IMPL-{number}" for number in (1, 2, 3)],
            [row["card"] for row in final_readings],
        )
        self.assertEqual(
            [{"card", "command", "result"} for _ in final_readings],
            [set(row) for row in final_readings],
        )
        (self.directory / "capture-1.json").write_text("{}")
        collect_output = self.durable_root / "collect-output.json"
        collect_output.write_text(
            json.dumps(
                {
                    "writers": [],
                    "receipts": [],
                    "manifest": {"workers": []},
                    "terminal_records": [],
                }
            ),
            encoding="utf-8",
        )
        os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(collect_output)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_COLLECT_OUT", None)
        code, result, err = LaunchVerifyTests.launch_verify(
            self,
            "--cards",
            "IMPL-2,IMPL-3",
            wave="1",
            integration_base=str(result["integration_head"]),
            collections=(
                prior_collection,
                self.records_root / "retry-1" / "collect.json",
            ),
        )
        self.assertEqual((0, "ok"), (code, result.get("status")), (result, err))

        written = {
            str(self.run_dir / "close-round" / f"capture-{name}.json")
            for name in ("agent-1", "agent-2")
        }
        written.update(
            str(path)
            for path in (
                self.run_dir / "capture-integration.json",
                self.run_dir / "collect.json",
                self.records_root / "retry-1" / "capture-integration.json",
                self.records_root / "retry-1" / "collect.json",
            )
        )
        for run_dir in (self.run_dir, self.records_root / "retry-1"):
            written.update(
                str(path)
                for path in run_dir.glob("capture-integration.superseded-*.json")
            )
            for path in run_dir.rglob("*.json"):
                if path.name == "collect.json" or path.name.startswith("capture-"):
                    self.assertIn(str(path), written, path)


class LaunchVerifyTests(base.StubToolkitFixture):
    """`OP-04`: the final verification's protected-launch inputs, written in order."""

    REPORT = "docs/impl-guides/fixture-impl-report-20260907-1500.md"

    def setUp(self) -> None:
        super().setUp()
        self.write_report_cards(("IMPL-1",))
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--message", "report")
        self.head = git(self.root, "rev-parse", "HEAD")
        self.out = self.directory / "launch-verify"
        self.target = self.directory / "verify-target"
        self.target.mkdir()
        collect = self.directory / "collect-out.json"
        collect.write_text(
            json.dumps(
                {
                    "writers": [
                        {"owner": "Agent 1"},
                        {
                            "owner": subject.integration_final_owner_for_commit(
                                self.head
                            )
                        },
                    ],
                    "receipts": [],
                    "manifest": {"workers": []},
                    "terminal_records": [],
                }
            )
        )
        earlier = self.directory / "earlier-collect.json"
        earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "orchestrator:integration-w1"}],
                    "receipts": [],
                    "manifest": {"workers": []},
                }
            )
        )
        self.earlier = earlier
        os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(collect)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_COLLECT_OUT", None)
        for variable in (
            "WAVE_DRIVER_STUB_EXIT_LAUNCH_PRECONDITIONS",
            "WAVE_DRIVER_STUB_PREFLIGHT_STATUS",
        ):
            self.addCleanup(os.environ.pop, variable, None)
        self.readings = self.directory / "readings.json"
        self.readings.write_text(
            json.dumps(
                [{"card": f"{GUIDE_PATH}#IMPL-1", "command": "echo 1", "result": "1"}]
            )
        )
        (self.directory / "capture-1.json").write_text("{}")

    def write_report_cards(self, cards: tuple[str, ...]) -> None:
        rows = "".join(
            f"| `{GUIDE_PATH}#{card}` | implemented | change made |\n" for card in cards
        )
        (self.root / self.REPORT).write_text(
            "# report\n\n## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n" + rows,
            encoding="utf-8",
        )

    def commit_report_cards(self, cards: tuple[str, ...]) -> None:
        self.write_report_cards(cards)
        git(self.root, "add", "--", self.REPORT)
        git(
            self.root,
            "commit",
            "--quiet",
            "--allow-empty",
            "--message",
            "update attempted cards",
        )
        self.head = git(self.root, "rev-parse", "HEAD")
        if (self.target / ".git").is_dir():
            git(self.target, "checkout", "--quiet", "--detach", self.head)

    def launch_verify(
        self,
        *extra: str,
        model: str = "opus",
        wave: str = "2",
        integration_base: str | None = None,
        collections: Sequence[Path] | None = None,
        guide: str = GUIDE_PATH,
        report: str | None = None,
    ) -> tuple[int, dict[str, Any], str]:
        selected_collections = collections or (self.earlier,)
        code, out, err = drive(
            "launch-verify",
            "--root",
            str(self.root),
            "--toolkit",
            str(self.toolkit),
            "--guide",
            guide,
            "--report",
            report or self.REPORT,
            "--head",
            self.head,
            "--wave",
            wave,
            "--integration-base",
            integration_base or self.base,
            "--capture",
            str(self.directory / "capture-1.json"),
            *(
                argument
                for path in selected_collections
                for argument in ("--collection", str(path))
            ),
            "--required-readings",
            str(self.readings),
            "--model",
            model,
            "--effort",
            "xhigh",
            "--run-nonce",
            "nonce-1",
            "--target",
            str(self.target),
            "--out",
            str(self.out),
            "--claude-catalogue",
            str(self.claude_catalogue),
            *extra,
        )
        return code, dict(json.loads(out)) if out else {}, err

    def test_launch_verify_reads_canonical_and_physical_paths_under_docs_plumbrule(
        self,
    ) -> None:
        canonical_guide = base.artifact_layout.identity(GUIDE_PATH)
        canonical_report = base.artifact_layout.identity(self.REPORT)
        legacy_root = base.artifact_layout.identity("docs/impl-guides/")
        physical_guide = canonical_guide.replace(
            legacy_root, "docs/plumbrule/impl-guides/"
        )
        physical_report = canonical_report.replace(
            legacy_root, "docs/plumbrule/impl-guides/"
        )
        base.move_fixture_roots_to_legacy(self.root, GUIDE_PATH, self.REPORT)
        base.move_fixture_roots_to_toolkit(self.root, GUIDE_PATH, self.REPORT)
        git(self.root, "add", "--all", "--")
        git(
            self.root,
            "commit",
            "--quiet",
            "--allow-empty",
            "--message",
            "physical artifact root",
        )
        self.head = git(self.root, "rev-parse", "HEAD")

        for index, (guide, report) in enumerate(
            (
                (canonical_guide, canonical_report),
                (physical_guide, physical_report),
            )
        ):
            self.out = self.directory / f"launch-verify-{index}"
            self.log.unlink(missing_ok=True)
            code, result, err = self.launch_verify(guide=guide, report=report)
            self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
            collect = next(
                call["argv"]
                for call in self.calls()
                if call["tool"] == "round_evidence.py"
                and call["argv"][:1] == ["collect"]
            )
            self.assertEqual(physical_guide, collect[collect.index("--guide") + 1])

    def test_launch_verify_names_committed_paths_under_docs_plumbrule(self) -> None:
        # The verifier opens every source_tuple path exactly at expected_base, so a
        # docs/plumbrule/ launch names the committed path, never its absent twin.
        legacy_root = base.artifact_layout.identity("docs/impl-guides/")
        guide, report = (
            path.replace(legacy_root, "docs/plumbrule/impl-guides/")
            for path in (
                base.artifact_layout.identity(GUIDE_PATH),
                base.artifact_layout.identity(self.REPORT),
            )
        )
        base.move_fixture_roots_to_legacy(self.root, GUIDE_PATH, self.REPORT)
        base.move_fixture_roots_to_toolkit(self.root, GUIDE_PATH, self.REPORT)
        git(
            self.root,
            "commit",
            "--quiet",
            "--allow-empty",
            "--message",
            "physical artifact root",
        )
        self.head = git(self.root, "rev-parse", "HEAD")
        code, result, err = self.launch_verify(guide=GUIDE_PATH, report=self.REPORT)
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        context = json.loads((self.out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]
        absent = [
            path
            for path in context["source_paths"]
            if subprocess.run(
                ["git", "-C", str(self.root), "cat-file", "-e", f"{self.head}:{path}"],
                check=False,
                capture_output=True,
            ).returncode
        ]
        self.assertEqual(
            (f"/impl-verify {guide} {report}", [guide, report], []),
            (context["instruction"], context["source_paths"][:2], absent),
        )

    def test_launch_verify_writes_every_launch_input_and_the_dispatch_call(
        self,
    ) -> None:
        code, result, err = self.launch_verify()
        self.assertEqual(0, code, (result, err))
        self.assertEqual(
            list(subject.LAUNCH_VERIFY_STEPS), [s["step"] for s in result["steps"]]
        )
        self.assertEqual({"ok"}, {s["status"] for s in result["steps"]})
        for name in (
            "capture-integration-final",
            "collect-final",
            "merged-collection",
            "readiness",
            "before-verifier",
            "launch-preconditions",
            "probe",
            "inventory",
            "preflight-launch",
            "launch-context",
            "binding",
            "dispatch-calls",
            "args",
        ):
            self.assertTrue((self.out / f"{name}.json").is_file(), name)
        self.assertTrue((self.out / "prompt.txt").is_file())
        self.assertEqual(
            [
                "round_evidence.py capture",
                "round_evidence.py collect",
                "round_close.py preflight",
                "launch_preconditions.py --root",
                "round_evidence.py admitted-state",
                "protected_runtime_record.py --preflight",
                "context_packet.py protected-payload",
            ],
            self.tools_called(),
        )
        capture = next(c["argv"] for c in self.calls() if c["argv"][0] == "capture")
        self.assertEqual(
            [
                "--integration-owner",
                subject.integration_final_owner_for_commit(self.head),
            ],
            capture[-2:],
        )
        readiness = json.loads((self.out / "readiness.json").read_text())
        self.assertEqual(
            {"admitted_head", "collection", "required_readings"}, set(readiness)
        )
        self.assertEqual(self.head, readiness["admitted_head"])
        self.assertEqual(
            [
                "Agent 1",
                subject.integration_final_owner_for_commit(self.head),
                "orchestrator:integration-w1",
            ],
            [w["owner"] for w in readiness["collection"]["writers"]],
        )
        context = json.loads((self.out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]
        self.assertEqual("claude-opus-5-6", context["envelope"]["resolved_model"])
        self.assertEqual("xhigh", context["envelope"]["resolved_effort"])
        self.assertEqual(
            f"/impl-verify {GUIDE_PATH} {self.REPORT}", context["instruction"]
        )
        calls = json.loads((self.out / "dispatch-calls.json").read_text())
        self.assertEqual(1, len(calls))
        self.assertEqual(
            ["arguments", "dispatch_payload_binding", "provenance", "runtime"],
            sorted(calls[0]),
        )
        self.assertEqual(
            context["envelope"]["resolved_model"], calls[0]["arguments"]["model"]
        )
        self.assertEqual("xhigh", calls[0]["arguments"]["effort"])
        self.assertEqual(
            json.loads((self.out / "binding.json").read_text()),
            calls[0]["dispatch_payload_binding"],
        )
        self.assertEqual({**calls[0]["arguments"]}, result["launch"]["arguments"])

    def test_launch_verify_writes_a_runnable_one_agent_workflow(self) -> None:
        code, result, err = self.launch_verify()
        self.assertEqual(0, code, (result, err))
        workflow = Path(result["launch"]["workflow"])
        self.assertEqual(
            (self.out / subject.VERIFY_SCRIPT_NAME).resolve(), workflow.resolve()
        )
        self.assertTrue(workflow.is_file())
        calls = json.loads((self.out / "dispatch-calls.json").read_text())
        self.assertEqual(
            ["arguments", "dispatch_payload_binding", "provenance", "runtime"],
            sorted(calls[0]),
        )
        arguments = calls[0]["arguments"]
        self.assertEqual(
            {"effort", "label", "model", "phase", "prompt"}, set(arguments)
        )
        if shutil.which("node"):
            ran = base.run_judgment_script(workflow, {"verdict": "ok"})
            options = {k: v for k, v in arguments.items() if k != "prompt"}
            self.assertEqual(
                (
                    [arguments["phase"]],
                    [[arguments["prompt"], options]],
                    {"verdict": "ok"},
                ),
                (ran["phases"], ran["calls"], ran["result"]),
            )

    def test_a_judgment_script_hands_a_hostile_prompt_over_byte_identical(
        self,
    ) -> None:
        prompt = 'say "hi" \\ back\nline two \u2028 zażółć 日本 `x` ${y}'
        arguments = {
            "label": "impl-verify x",
            "model": "opus",
            "phase": "Verify",
            "prompt": prompt,
        }
        script = self.directory / "hostile.workflow.js"
        script.write_text(
            subject.render_judgment_script(
                arguments, name="verify-launch", description="d"
            ),
            encoding="utf-8",
        )
        self.assertEqual(0, script.read_text(encoding="utf-8").count('"effort"'))
        if shutil.which("node"):
            ran = base.run_judgment_script(script, "done")
            self.assertEqual(
                [
                    [
                        prompt,
                        {"label": "impl-verify x", "phase": "Verify", "model": "opus"},
                    ]
                ],
                ran["calls"],
            )

    def test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor(
        self,
    ) -> None:
        cases = (
            (("IMPL-1", "IMPL-3"), "high", "high"),
            (("IMPL-1",), "standard", "standard"),
        )
        for cards, expected, _description in cases:
            with self.subTest(cards=cards):
                self.commit_report_cards(cards)
                self.log.unlink(missing_ok=True)
                code, result, err = self.launch_verify()
                self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
                execution = json.loads((self.out / "inventory.json").read_text())[
                    "execution_context"
                ]
                context = json.loads((self.out / "launch-context.json").read_text())[
                    "protected_dispatch"
                ]["envelope"]
                self.assertEqual(expected, execution["reasoning_tier"])
                self.assertEqual(expected, execution["required_reasoning_tier"])
                # Preflight reads the readiness input, never the report preflight's
                # result, and refuses unless it admits the dispatch's own head.
                readiness = json.loads(
                    Path(execution["before_verifier"]).read_text(encoding="utf-8")
                )
                self.assertEqual(
                    execution["protected_dispatch"]["expected_base"],
                    readiness["admitted_head"],
                )
                self.assertEqual(expected, context["reasoning_tier"])
                self.assertEqual(expected, context["required_reasoning_tier"])
                self.assertEqual("promoted", context["start_profile"])

        guide = self.root / GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        guide.write_text(
            text.replace("**Reasoning tier:** standard", "**Reasoning tier:** economy")
            .replace("**Reasoning tier:** high", "**Reasoning tier:** economy")
            .replace("reasoning: standard", "reasoning: economy")
            .replace("reasoning: high", "reasoning: economy"),
            encoding="utf-8",
        )
        git(self.root, "add", "--", GUIDE_PATH)
        git(self.root, "commit", "--quiet", "--message", "economy guide tiers")
        self.head = git(self.root, "rev-parse", "HEAD")
        self.commit_report_cards(("IMPL-1",))
        self.log.unlink(missing_ok=True)
        code, result, err = self.launch_verify()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        execution = json.loads((self.out / "inventory.json").read_text())[
            "execution_context"
        ]
        self.assertEqual("standard", execution["reasoning_tier"])
        self.assertEqual("promoted", execution["start_profile"])

    def test_launch_verify_refuses_a_missing_attempted_card_tier(self) -> None:
        guide = self.root / GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        guide.write_text(
            text.replace("reasoning: standard", "reasoning: unlisted", 1),
            encoding="utf-8",
        )
        git(self.root, "add", "--", GUIDE_PATH)
        git(self.root, "commit", "--quiet", "--message", "remove attempted tier")
        self.head = git(self.root, "rev-parse", "HEAD")
        code, _result, err = self.launch_verify()
        self.assertEqual(2, code)
        self.assertEqual(
            1,
            err.splitlines().count(
                "wave driver: "
                + tailed(
                    "WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier",
                    subject.REPLAN_ROUTE,
                )
            ),
        )

    def test_judgment_tier_fields_refuse_unknown_cards_and_invalid_tiers(self) -> None:
        guide = """**Start profile:** default

### IMPL-1: unassigned card

**Reasoning tier:** standard

### IMPL-2: card with an unlisted agent tier

**Reasoning tier:** standard

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: unlisted tier** — IMPL-2 — files: `src/a.py` — complexity: S — reasoning: unlisted
"""
        with self.assertRaisesRegex(subject.WaveDriverError, "unknown card IMPL-9"):
            subject.judgment_tier_fields(guide, ("IMPL-9",))
        for card in ("IMPL-2", "IMPL-1"):
            with (
                self.subTest(card=card),
                self.assertRaisesRegex(
                    subject.WaveDriverError,
                    f"{card} needs exactly one reasoning tier",
                ),
            ):
                subject.judgment_tier_fields(guide, (card,))
        guide_without_plan = guide.split("\n## Execution plan\n", 1)[0]
        for card in ("IMPL-2", "IMPL-1"):
            with (
                self.subTest(card=card, plan="missing"),
                self.assertRaisesRegex(
                    subject.WaveDriverError,
                    "WAVE_DRIVER_PLAN: guide carries no execution plan",
                ),
            ):
                subject.judgment_tier_fields(guide_without_plan, (card,))

    def test_judgment_tier_fields_read_the_execution_plan_agent_tier(self) -> None:
        guide = """**Start profile:** default

### IMPL-1: card with trailing rationale

**Reasoning tier:** high — triage names the architectural change

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: tier fixture** — IMPL-1 — files: `src/a.py` — complexity: S — reasoning: high
"""
        self.assertEqual(
            {"reasoning_tier": "high", "required_reasoning_tier": "high"},
            subject.judgment_tier_fields(guide, ("IMPL-1",)),
        )

    def test_judgment_tier_fields_read_the_anchored_plan_for_plain_and_code_span_tiers(
        self,
    ) -> None:
        self.assertEqual(
            "standard",
            subject.judgment_tier_fields(GUIDE, ("IMPL-1",))["reasoning_tier"],
        )
        code_span_card_tier = GUIDE.replace(
            "**Reasoning tier:** standard",
            "**Reasoning tier:** `standard`",
            1,
        )
        self.assertEqual(
            "standard",
            subject.judgment_tier_fields(code_span_card_tier, ("IMPL-1",))[
                "reasoning_tier"
            ],
        )

    def test_launch_verify_stops_at_the_first_failing_step_and_names_it(self) -> None:
        os.environ["WAVE_DRIVER_STUB_EXIT_LAUNCH_PRECONDITIONS"] = "1"
        code, result, _ = self.launch_verify()
        self.assertEqual(1, code)
        self.assertEqual("launch-preconditions", result["failed_step"])
        self.assertEqual("launch-preconditions", result["steps"][-1]["step"])
        self.assertFalse((self.out / "dispatch-calls.json").exists())
        self.assertFalse((self.out / subject.VERIFY_SCRIPT_NAME).exists())
        self.assertNotIn(
            "round_evidence.py admitted-state",
            [f"{c['tool']} {c['argv'][0]}" for c in self.calls()],
        )
        os.environ.pop("WAVE_DRIVER_STUB_EXIT_LAUNCH_PRECONDITIONS")

        os.environ["WAVE_DRIVER_STUB_PREFLIGHT_STATUS"] = "refused"
        code, result, _ = self.launch_verify()
        self.assertEqual(1, code)
        self.assertEqual("preflight", result["failed_step"])
        # A missing protected capability names its lawful check, never a lower model.
        record = self.toolkit / "tools" / "protected_runtime_record.py"
        self.assertEqual(
            "WAVE_DRIVER_PREFLIGHT: the launch preflight is not ready; Next: "
            f"python3 {record} --preflight {self.out.resolve() / 'inventory.json'}",
            result["steps"][-1]["detail"],
        )

    def test_a_dispatch_call_with_an_agent_key_an_inherited_effort_or_a_family_alias_is_refused(
        self,
    ) -> None:
        good = {
            "arguments": {
                "model": "claude-opus-5-6",
                "effort": "max",
                "phase": "Verify",
                "label": "x",
                "prompt": "p",
            },
            "dispatch_payload_binding": {"schema": "protected-payload-binding-v1"},
            "provenance": "verification",
            "runtime": "claude-code",
        }
        efforts = ["high", "max"]
        subject.validate_verify_call(good, "claude-opus-5-6", efforts)
        for label, change in (
            ("agent key", {"agent": "orchestrator"}),
            ("family alias", {"arguments": {**good["arguments"], "model": "opus"}}),
            (
                "older release",
                {"arguments": {**good["arguments"], "model": "claude-opus-5-5"}},
            ),
            ("inherited effort", {"arguments": {**good["arguments"], "effort": ""}}),
            (
                "unenumerated effort",
                {"arguments": {**good["arguments"], "effort": "ultra"}},
            ),
            (
                "other family",
                {"arguments": {**good["arguments"], "model": "claude-sonnet-5-5"}},
            ),
        ):
            with self.subTest(case=label), self.assertRaises(subject.WaveDriverError):
                subject.validate_verify_call(
                    {**good, **change}, "claude-opus-5-6", efforts
                )
        code, _, err = self.launch_verify(model="claude-opus-5-5")
        self.assertEqual(2, code)
        self.assertIn("family alias", err)
        self.assertEqual([], self.calls())

    def envelope(self) -> dict[str, Any]:
        context = json.loads((self.out / "launch-context.json").read_text())
        return dict(context["protected_dispatch"]["envelope"])

    def tool_argv(self, tool: str, command: str) -> list[str]:
        return next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == tool and call["argv"][:1] == [command]
        )

    def test_launch_verify_hands_declared_integration_repairs_to_collect(self) -> None:
        declared = {
            "tools/a.py": "wave 1 owns the file",
            "tests/test_a.py": "the regression test of that repair",
        }
        paths = [part for path in declared for part in ("--integration-path", path)]
        repairs = [
            part
            for path, reason in declared.items()
            for part in ("--integration-repair", f"{path}={reason}")
        ]
        code, result, err = self.launch_verify(*paths, *repairs)
        self.assertEqual(0, code, (result, err))
        collect = self.tool_argv("round_evidence.py", "collect")
        # Handed over unchanged, in the order `close` hands them.
        self.assertEqual(
            paths + repairs, collect[collect.index("--integration-path") :]
        )
        recorded = shlex.split(self.envelope()["collection_commands"][0])
        self.assertEqual(
            paths + repairs, recorded[recorded.index("--integration-path") :]
        )
        # A repair without its path, or a path without its repair, is refused before any step.
        for unmatched in (repairs[:2], paths[:2], [*paths, *repairs[:2]]):
            with self.subTest(unmatched=unmatched):
                self.log.unlink(missing_ok=True)
                self.assertEqual(
                    (
                        2,
                        {},
                        "wave driver: "
                        + tailed(
                            "WAVE_DRIVER_VERIFY: every --integration-repair needs its "
                            "matching --integration-path and every path its repair",
                            ADOPT_ROUTE,
                        )
                        + "\n",
                    ),
                    self.launch_verify(*unmatched),
                )
                self.assertEqual([], self.calls())

    def test_repair_inputs_without_a_verification_are_refused_before_any_step(
        self,
    ) -> None:
        """OP-03: a repair input needs the verification it repairs, refused before `capture` runs."""

        supplement = "docs/impl-guides/fixture-measurement-repairs-20260907-1440.md"
        context = str(self.directory / "attempt-context.json")
        for flag, value in (
            ("--measurement-repairs", supplement),
            ("--attempt-context", context),
        ):
            with self.subTest(flag=flag):
                self.log.unlink(missing_ok=True)
                self.assertEqual(
                    (
                        2,
                        {},
                        "wave driver: "
                        + tailed(
                            f"WAVE_DRIVER_VERIFY: {flag} needs --verification",
                            f"{subject.LAUNCH_VERIFY_ROUTE} --verification "
                            f"<verification report> {flag} <value>",
                        )
                        + "\n",
                    ),
                    self.launch_verify(flag, value),
                )
                self.assertEqual(([], False), (self.calls(), self.out.exists()))

        # `--verification` alone, or beside both repair inputs, launches as before.
        verification = f"{GUIDE_PATH[:-3]}-verify-report-20260907-1430.md"
        verification_path = self.root / verification
        verification_path.write_text("# Verification fixture\n", encoding="utf-8")
        git(self.root, "add", "--", verification)
        git(self.root, "commit", "--quiet", "--message", "verification fixture")
        self.head = git(self.root, "rev-parse", "HEAD")
        for extra in (
            ["--verification", verification],
            [
                "--verification",
                verification,
                "--measurement-repairs",
                supplement,
                "--attempt-context",
                context,
            ],
        ):
            with self.subTest(extra=extra):
                self.log.unlink(missing_ok=True)
                code, result, err = self.launch_verify(*extra)
                self.assertEqual(0, code, (result, err))
                collect = self.tool_argv("round_evidence.py", "collect")
                self.assertEqual(extra, collect[collect.index("--verification") :])

    def test_launch_verify_refuses_an_uncommitted_verification_before_any_step(
        self,
    ) -> None:
        verification = base.artifact_layout.identity(
            "docs/impl-guides/missing-verification.md"
        )
        code, result, err = self.launch_verify("--verification", verification)
        self.assertEqual(2, code, (result, err))
        self.assertIn(
            f"source has missing or ambiguous physical identity: {verification}", err
        )
        self.assertEqual(([], False), (self.calls(), self.out.exists()))

    def test_launch_verify_hands_closed_by_declarations_to_collect(self) -> None:
        closed_by = [
            part
            for value in ("IMPL-2=IMPL-1", "IMPL-3=IMPL-1")
            for part in ("--closed-by", value)
        ]
        pair = [
            "--integration-path",
            "tools/a.py",
            "--integration-repair",
            "tools/a.py=wave 1 owns the file",
        ]
        code, result, err = self.launch_verify("--cards", "IMPL-1", *closed_by, *pair)
        self.assertEqual(0, code, (result, err))
        collect = self.tool_argv("round_evidence.py", "collect")
        recorded = shlex.split(self.envelope()["collection_commands"][0])
        # After the repair subset and before the integration pairs, as `close` hands them.
        for name, argv in (("collect", collect), ("recorded", recorded)):
            with self.subTest(argv=name):
                self.assertEqual(
                    ["--cards", "IMPL-1", *closed_by, *pair],
                    argv[argv.index("--cards") :],
                )

    def test_an_integration_only_launch_hands_collect_its_repair_cards(self) -> None:
        """G-12: collections without a capture still name the repair subset to collect."""

        code, out, err = drive(
            "launch-verify",
            "--root",
            str(self.root),
            "--toolkit",
            str(self.toolkit),
            "--guide",
            GUIDE_PATH,
            "--report",
            self.REPORT,
            "--head",
            self.head,
            "--wave",
            "2",
            "--integration-base",
            self.base,
            "--collection",
            str(self.earlier),
            "--required-readings",
            str(self.readings),
            "--model",
            "opus",
            "--effort",
            "xhigh",
            "--run-nonce",
            "nonce-1",
            "--target",
            str(self.target),
            "--out",
            str(self.out),
            "--claude-catalogue",
            str(self.claude_catalogue),
            "--cards",
            "IMPL-1",
        )
        self.assertEqual(0, code, (out, err))
        collect = self.tool_argv("round_evidence.py", "collect")
        self.assertEqual(
            ["--integration-only", "--cards", "IMPL-1"],
            collect[collect.index("--integration-only") : collect.index("--cards") + 2],
        )

    def test_launch_verify_passes_each_collection_with_its_own_flag(self) -> None:
        second = self.directory / "second-collect.json"
        second.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "orchestrator:integration-w2"}],
                    "receipts": [],
                    "manifest": {"workers": []},
                }
            )
        )
        code, result, err = self.launch_verify("--collection", str(second))
        self.assertEqual(0, code, (result, err))
        final = self.out.resolve() / "collect-final.json"
        collected = [str(self.earlier), str(second), str(final)]
        flags = [part for path in collected for part in ("--collected", path)]
        admitted = self.tool_argv("round_evidence.py", "admitted-state")
        probe = shlex.split(self.envelope()["admitted_state_probe"]["command"])
        for argv in (admitted, probe):
            with self.subTest(argv=argv[:3]):
                self.assertEqual(
                    flags, argv[argv.index("--collected") : argv.index("--head")]
                )
        self.assertEqual(collected, self.envelope()["collections"])

    def test_launch_verify_default_cards_drop_failed_rows_without_receipts(
        self,
    ) -> None:
        self.write_report_cards(("IMPL-1", "IMPL-3"))
        report = self.root / self.REPORT
        report.write_text(
            report.read_text(encoding="utf-8").replace(
                f"| `{GUIDE_PATH}#IMPL-1` | implemented | change made |",
                f"| `{GUIDE_PATH}#IMPL-1` | failed | needs repair |",
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--", self.REPORT)
        git(self.root, "commit", "--quiet", "--message", "failed card result")
        self.head = git(self.root, "rev-parse", "HEAD")
        self.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "orchestrator:integration-w1"}],
                    "receipts": [{"cards": [f"{GUIDE_PATH}#IMPL-3"]}],
                    "manifest": {"workers": []},
                }
            ),
            encoding="utf-8",
        )

        code, result, err = self.launch_verify()

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        collect = self.tool_argv("round_evidence.py", "collect")
        self.assertEqual("IMPL-3", collect[collect.index("--cards") + 1])

    def test_launch_verify_default_cards_drop_a_zero_padded_skipped_row(
        self,
    ) -> None:
        self.write_report_cards(("IMPL-01", "IMPL-3"))
        report = self.root / self.REPORT
        report.write_text(
            report.read_text(encoding="utf-8").replace(
                f"| `{GUIDE_PATH}#IMPL-01` | implemented | change made |",
                f"| `{GUIDE_PATH}#IMPL-01` | skipped | no writer delivery |",
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--", self.REPORT)
        git(self.root, "commit", "--quiet", "--message", "padded skipped card")
        self.head = git(self.root, "rev-parse", "HEAD")
        self.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "orchestrator:integration-w1"}],
                    "receipts": [{"cards": [f"{GUIDE_PATH}#IMPL-3"]}],
                    "manifest": {"workers": []},
                }
            ),
            encoding="utf-8",
        )

        code, result, err = self.launch_verify()

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        collect = self.tool_argv("round_evidence.py", "collect")
        self.assertEqual("IMPL-3", collect[collect.index("--cards") + 1])

    def test_launch_verify_explicit_cards_drop_a_zero_padded_skipped_row(
        self,
    ) -> None:
        self.write_report_cards(("IMPL-01", "IMPL-3"))
        report = self.root / self.REPORT
        report.write_text(
            report.read_text(encoding="utf-8").replace(
                f"| `{GUIDE_PATH}#IMPL-01` | implemented | change made |",
                f"| `{GUIDE_PATH}#IMPL-01` | skipped | no writer delivery |",
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--", self.REPORT)
        git(self.root, "commit", "--quiet", "--message", "padded skipped card")
        self.head = git(self.root, "rev-parse", "HEAD")
        self.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "orchestrator:integration-w1"}],
                    "receipts": [{"cards": [f"{GUIDE_PATH}#IMPL-3"]}],
                    "manifest": {"workers": []},
                }
            ),
            encoding="utf-8",
        )

        code, result, err = self.launch_verify("--cards", "IMPL-01,IMPL-3")

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        collect = self.tool_argv("round_evidence.py", "collect")
        self.assertEqual("IMPL-3", collect[collect.index("--cards") + 1])

    def test_launch_verify_records_host_facts_invocation_mode_and_tier_declarations(
        self,
    ) -> None:
        facts = {"python": "python3 is 3.14", "foreground_bound": "10 minutes"}
        host = self.directory / "host-facts.json"
        host.write_text(json.dumps(facts))
        tiers = [self.directory / f"w{n}-tier-resolution.json" for n in (1, 2)]
        for path in tiers:
            path.write_text("{}")
        mode = "repair: attempted set IMPL-1; previous verification-chain head none"
        recorded = (
            "--host-facts",
            str(host),
            "--invocation-mode",
            mode,
            *(part for path in tiers for part in ("--tier-declaration", str(path))),
        )
        code, result, err = self.launch_verify(*recorded)
        self.assertEqual(0, code, (result, err))
        envelope = self.envelope()
        self.assertEqual(
            (facts, mode, [str(path) for path in tiers]),
            (
                envelope["host_facts"],
                envelope["invocation_mode"],
                envelope["tier_declarations"],
            ),
        )
        # Without the three flags the launch still writes its envelope, without them.
        code, result, err = self.launch_verify()
        self.assertEqual(0, code, (result, err))
        self.assertEqual(
            set(),
            {"host_facts", "invocation_mode", "tier_declarations"}
            & set(self.envelope()),
        )
        # Host facts that are no JSON object, and a missing declaration, refuse before any step.
        host.write_text("[1]")
        absent = self.directory / "absent.json"
        for flags, refusal, route in (
            (
                ("--host-facts", str(host)),
                "--host-facts holds no JSON object",
                "--host-facts <a JSON object file>",
            ),
            (
                ("--tier-declaration", str(absent)),
                f"--tier-declaration {absent} is no file",
                "--tier-declaration <a passed run's tier-resolution.json>",
            ),
        ):
            with self.subTest(refusal=refusal):
                self.log.unlink(missing_ok=True)
                self.assertEqual(
                    (
                        2,
                        {},
                        "wave driver: "
                        + tailed(
                            f"WAVE_DRIVER_VERIFY: {refusal}",
                            f"{subject.LAUNCH_VERIFY_ROUTE} {route}",
                        )
                        + "\n",
                    ),
                    self.launch_verify(*flags),
                )
                self.assertEqual([], self.calls())

    def commit_full_gate_run(self, measured: str) -> None:
        """Commit the report holding one full-gate-run-v1 record at *measured*; the launch's head moves to it."""

        from tools.round_evidence import FULL_GATE_ENVIRONMENT

        python = {"path": "/usr/bin/python3", "sha256": "b" * 64}
        record = {
            "schema": "full-gate-run-v1",
            "gates": ["full regression"],
            "argv": ["python3", "tools/concurrent_test_run.py"],
            "measured": measured,
            "exit": 0,
            "started_at": "2026-10-13T16:00:00Z",
            "ended_at": "2026-10-13T16:30:00Z",
            "log_sha256": "a" * 64,
            "log_bytes": 1,
            "last_line": "ok",
            "executables": {"python3": python},
            "pythons": {
                "python3": {
                    "path": python["path"],
                    "version": "3.14.5",
                    "distributions": 1,
                    "distributions_sha256": "c" * 64,
                }
            },
            "environment": dict.fromkeys(FULL_GATE_ENVIRONMENT),
        }
        self.write_report_cards(("IMPL-1",))
        with (self.root / self.REPORT).open("a", encoding="utf-8") as stream:
            stream.write(
                f"\n## Full-gate runs\n\n```json\n{json.dumps(record, indent=1)}\n```\n"
            )
        git(self.root, "commit", "--quiet", "--all", "--message", "full-gate run")
        self.head = git(self.root, "rev-parse", "HEAD")

    def test_launch_verify_records_the_gate_environment_in_the_envelope(self) -> None:
        measured = self.head
        self.commit_full_gate_run(measured)
        copy = self.out / "gate-environment.json"
        code, result, err = self.launch_verify()
        self.assertEqual(0, code, (result, err))
        without = self.envelope()
        self.assertEqual(
            (set(), False), ({"gate_environment"} & set(without), copy.exists())
        )
        environment = self.directory / "full-gate.log.environment.json"
        environment.write_text(
            json.dumps(
                {
                    "schema": "full-gate-environment-v1",
                    "measured": measured,
                    "environment": {"PATH": "/opt/gate/bin:/usr/bin", "LANG": None},
                }
            ),
            encoding="utf-8",
        )
        code, result, err = self.launch_verify("--gate-environment", str(environment))
        self.assertEqual(0, code, (result, err))
        envelope = self.envelope()
        recorded = envelope.pop("gate_environment")
        # The copy beside the launch outputs is what the envelope names; nothing else changes.
        self.assertEqual(
            (
                {
                    "path": str(self.out.resolve() / "gate-environment.json"),
                    "sha256": hashlib.sha256(environment.read_bytes()).hexdigest(),
                },
                environment.read_bytes(),
                without,
                {"ok"},
                True,
            ),
            (
                recorded,
                copy.read_bytes(),
                envelope,
                {step["status"] for step in result["steps"]},
                (self.out / "dispatch-calls.json").is_file(),
            ),
        )

    def round_began(self, base_commit: str) -> None:
        """The launch record `prepare` leaves beside the wave's collection."""
        launch = {"base": base_commit, "guide": GUIDE_PATH, "wave": 1}
        (self.earlier.parent / "launch-input.json").write_text(json.dumps(launch))

    def test_a_comparison_without_a_launch_record_did_not_run(self) -> None:
        # A -> B changes the product and D restores A: only A against D shows nothing.
        first, product = self.head, self.root / "src/a.py"
        before = product.read_text(encoding="utf-8")
        for text in ("changed\n", before):
            product.write_text(text, encoding="utf-8")
            git(self.root, "commit", "--quiet", "--all", "--message", "a round")
        self.head = git(self.root, "rev-parse", "HEAD")
        record = self.directory / version_comparison.RESULT_NAME
        record.write_text(
            json.dumps({"old": first, "new": self.head, "differences": 0, "list": "l"})
        )
        code, result, err = self.launch_verify("--comparison", str(record))
        self.assertEqual(0, code, (result, err))
        self.assertEqual(
            "no launch record says at which commit this round began",
            self.envelope()["version_comparison"].get("not_run"),
        )

    def test_a_comparison_of_another_round_is_said_to_be_missing(self) -> None:
        earlier = git(self.root, "rev-parse", "HEAD~1")
        (self.root / "src/a.py").write_text("changed after the comparison\n")
        git(self.root, "commit", "--quiet", "--all", "--message", "a product change")
        stale, self.head = self.head, git(self.root, "rev-parse", "HEAD")
        self.round_began(earlier)
        record = self.directory / version_comparison.RESULT_NAME
        for name, old, new in (
            ("another project", "a" * 40, "b" * 40),
            ("the product changed since", earlier, stale),
            ("the old version is no ancestor", "a" * 40, self.head),
            ("it began inside the round", stale, self.head),
        ):
            with self.subTest(name):
                record.write_text(
                    json.dumps({"old": old, "new": new, "differences": 0, "list": "l"})
                )
                code, result, err = self.launch_verify("--comparison", str(record))
                self.assertEqual(0, code, (result, err))
                asked = self.envelope()["version_comparison"]
                self.assertEqual(
                    (self.head, True), (asked["new"], bool(asked.get("not_run")))
                )

    def test_a_comparison_starts_where_the_launch_records_say_the_round_did(
        self,
    ) -> None:
        begun = git(self.root, "rev-parse", "HEAD~1")
        self.round_began(begun)
        record = self.directory / version_comparison.RESULT_NAME
        for old, missing in ((begun, False), (f"{begun}~1", True)):
            with self.subTest(missing=missing):
                old = git(self.root, "rev-parse", old)
                record.write_text(
                    json.dumps(
                        {"old": old, "new": self.head, "differences": 0, "list": "l"}
                    )
                )
                code, result, err = self.launch_verify("--comparison", str(record))
                self.assertEqual(0, code, (result, err))
                asked = self.envelope()["version_comparison"]
                self.assertEqual(missing, bool(asked.get("not_run")), asked)

    def test_a_standing_choice_takes_the_effort_the_cards_demand(self) -> None:
        guide = self.root / GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        guide.write_text(text.replace("reasoning: standard", "reasoning: high"))
        git(self.root, "commit", "--quiet", "--all", "--message", "a high card")
        self.head = git(self.root, "rev-parse", "HEAD")
        with chosen({"claude_model": "opus"}):
            code, result, err = self.launch_verify("--effort", "", model="")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual("xhigh", self.envelope()["resolved_effort"])

    def test_the_verifier_is_asked_about_every_difference_of_the_versions(self) -> None:
        self.assertEqual(0, self.launch_verify()[0])
        without = self.envelope()
        record = self.directory / version_comparison.RESULT_NAME
        old = git(self.root, "rev-parse", "HEAD~1")
        self.round_began(old)
        record.write_text(
            json.dumps({"old": old, "new": self.head, "differences": 2, "list": "l"})
        )
        code, result, err = self.launch_verify("--comparison", str(record))
        self.assertEqual(0, code, (result, err))
        envelope = self.envelope()
        asked = envelope.pop("version_comparison")
        self.assertEqual(without, envelope)
        self.assertEqual((2, self.head), (asked["differences"], asked["new"]))
        self.assertEqual(
            [
                f"- **{label} {self.head[:12]}"
                for label in ("Version comparison", "Lost behaviour")
            ],
            [answer.partition(":**")[0] for answer in asked["answer"]],
        )

    def test_a_gate_environment_of_another_measured_commit_is_refused_before_any_step(
        self,
    ) -> None:
        measured = self.head
        environment = self.directory / "full-gate.log.environment.json"
        valid = {
            "schema": "full-gate-environment-v1",
            "measured": measured,
            "environment": {"PATH": "/usr/bin"},
        }
        runs = (
            "not a commit the ## Full-gate runs records of "
            f"{base.artifact_layout.identity(self.REPORT)} name"
        )
        shape = (
            " holds no full-gate-environment-v1 object of exactly schema, measured "
            "and environment"
        )

        written = (
            "--gate-environment <the full-gate-environment-v1 file gate-run wrote>"
        )
        recorded = "--gate-environment <the file of a run the report records>"

        def refused(path: Path, refusal: str, route: str = written) -> None:
            self.log.unlink(missing_ok=True)
            self.assertEqual(
                (
                    2,
                    {},
                    "wave driver: "
                    + tailed(
                        f"WAVE_DRIVER_VERIFY: --gate-environment{refusal}",
                        f"{subject.LAUNCH_VERIFY_ROUTE} {route}",
                    )
                    + "\n",
                ),
                self.launch_verify("--gate-environment", str(path)),
            )
            self.assertEqual(([], False), (self.calls(), self.out.exists()))

        # A report that records no run names no commit the file could be measured at.
        environment.write_text(json.dumps(valid), encoding="utf-8")
        refused(environment, f" measured {measured}, {runs} (none)", recorded)
        self.commit_full_gate_run(measured)
        for label, content, refusal, route in (
            (
                "another measured commit",
                {**valid, "measured": self.base},
                f" measured {self.base}, {runs} ({measured})",
                recorded,
            ),
            ("an extra key", {**valid, "values": {}}, shape, written),
            (
                "a missing key",
                {"schema": valid["schema"], "measured": measured},
                shape,
                written,
            ),
            (
                "another schema",
                {**valid, "schema": "full-gate-environment-v2"},
                shape,
                written,
            ),
            ("a short commit", {**valid, "measured": measured[:7]}, shape, written),
            (
                "a value no string",
                {**valid, "environment": {"PATH": 1}},
                shape,
                written,
            ),
            ("no JSON object", [valid], shape, written),
        ):
            with self.subTest(case=label):
                environment.write_text(json.dumps(content), encoding="utf-8")
                refused(environment, refusal, route)
        absent = self.directory / "absent.environment.json"
        refused(absent, f": [Errno 2] No such file or directory: {str(absent)!r}")

    def test_launch_verify_refuses_an_integration_base_before_steps(self) -> None:
        owner = "orchestrator:integration-w1"
        self.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": self.head}],
                    "receipts": [{"owner": owner, "final_head": self.head}],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            )
        )
        code, result, err = self.launch_verify()
        self.assertEqual(
            (
                2,
                {},
                "wave driver: "
                + tailed(
                    f"WAVE_DRIVER_VERIFY: --integration-base {self.base} "
                    f"is not {self.head}, the head the last --collection reaches",
                    f"{subject.LAUNCH_VERIFY_ROUTE} --integration-base {self.head}",
                )
                + "\n",
            ),
            (code, result, err),
        )
        self.assertEqual([], self.calls())
        self.assertFalse(self.out.exists())

        code, result, err = self.launch_verify(integration_base=self.head)
        self.assertEqual(0, code, (result, err))
        self.assertEqual(
            list(subject.LAUNCH_VERIFY_STEPS), [row["step"] for row in result["steps"]]
        )

    def test_collection_reached_head_follows_a_writer_only_redelivery(self) -> None:
        integration_head = self.head
        writer_heads = []
        for name in ("w1", "w2"):
            target = self.root / "src" / f"{name}.py"
            target.write_text(f"{name}\n", encoding="utf-8")
            git(self.root, "add", "--", str(target.relative_to(self.root)))
            git(self.root, "commit", "--quiet", "--message", f"writer {name}")
            writer_heads.append(git(self.root, "rev-parse", "HEAD"))
        owner = "orchestrator:integration-w1"
        self.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": integration_head}],
                    "receipts": [
                        {
                            "owner": owner,
                            "expected_base": self.base,
                            "final_head": integration_head,
                        }
                    ],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            ),
            encoding="utf-8",
        )
        writer_owner = "writer-x"
        writer_collection = self.directory / "writer-only.json"
        writer_collection.write_text(
            json.dumps(
                {
                    "writers": [
                        {"owner": writer_owner, "final_head": writer_heads[-1]}
                    ],
                    "receipts": [
                        {
                            "owner": writer_owner,
                            "expected_base": integration_head,
                            "final_head": writer_heads[-1],
                        }
                    ],
                    "manifest": {
                        "workers": [{"owner": writer_owner, "role": "writer"}]
                    },
                }
            ),
            encoding="utf-8",
        )

        self.assertEqual(
            writer_heads[-1],
            subject._collection_reached_head(
                self.root,
                [self.earlier, writer_collection],
                error_prefix="WAVE_DRIVER_VERIFY",
            ),
        )
        self.assertEqual(
            integration_head,
            subject._collection_reached_head(
                self.root, [self.earlier], error_prefix="WAVE_DRIVER_VERIFY"
            ),
        )

    def test_collection_reached_head_refuses_a_forked_writer_only_collection(
        self,
    ) -> None:
        integration_head = self.head
        owner = "orchestrator:integration-w1"
        self.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": integration_head}],
                    "receipts": [{"owner": owner, "final_head": integration_head}],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            ),
            encoding="utf-8",
        )
        heads = []
        for name in ("left", "right"):
            checkout = self.directory / name
            git(
                self.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(checkout),
                integration_head,
            )
            target = checkout / "src" / f"{name}.py"
            target.write_text(name, encoding="utf-8")
            git(checkout, "add", "--", str(target.relative_to(checkout)))
            git(checkout, "commit", "--quiet", "--message", name)
            heads.append(git(checkout, "rev-parse", "HEAD"))
        writer_collection = self.directory / "forked-writers.json"
        writer_collection.write_text(
            json.dumps(
                {
                    "receipts": [
                        {"owner": name, "final_head": head}
                        for name, head in zip(("left", "right"), heads, strict=True)
                    ],
                    "manifest": {
                        "workers": [
                            {"owner": name, "role": "writer"}
                            for name in ("left", "right")
                        ]
                    },
                }
            ),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(subject.WaveDriverError, "one sequential reach"):
            subject._collection_reached_head(
                self.root,
                [self.earlier, writer_collection],
                error_prefix="WAVE_DRIVER_VERIFY",
            )

    def test_collection_bases_reads_terminal_records_then_receipt_fallback(
        self,
    ) -> None:
        terminal_path = self.directory / "terminal-bases.json"
        terminal_bases = ("a" * 40, "b" * 40)
        terminal_path.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": terminal_bases[1]},
                        {"expected_base": terminal_bases[0]},
                    ],
                    "receipts": [{"expected_base": "c" * 40}],
                }
            ),
            encoding="utf-8",
        )
        self.assertEqual(
            terminal_bases,
            round_evidence._gap_collection_bases(
                terminal_path, error_prefix="WAVE_DRIVER_VERIFY"
            ),
        )

        receipt_path = self.directory / "receipt-bases.json"
        receipt_bases = ("d" * 40, "e" * 40)
        receipt_path.write_text(
            json.dumps(
                {
                    "terminal_records": [],
                    "receipts": [
                        {"expected_base": receipt_bases[1]},
                        {"expected_base": receipt_bases[0]},
                    ],
                }
            ),
            encoding="utf-8",
        )
        self.assertEqual(
            receipt_bases,
            round_evidence._gap_collection_bases(
                receipt_path, error_prefix="WAVE_DRIVER_VERIFY"
            ),
        )

        empty_path = self.directory / "no-bases.json"
        empty_path.write_text(
            json.dumps({"terminal_records": [], "receipts": []}), encoding="utf-8"
        )
        self.assertEqual(
            (),
            round_evidence._gap_collection_bases(
                empty_path, error_prefix="WAVE_DRIVER_VERIFY"
            ),
        )
        self.assertIsNone(
            round_evidence._gap_collection_expected_base(
                self.root, empty_path, error_prefix="WAVE_DRIVER_VERIFY"
            )
        )

        invalid_path = self.directory / "invalid-base.json"
        invalid_path.write_text(
            json.dumps({"terminal_records": [{"expected_base": "not-a-commit"}]}),
            encoding="utf-8",
        )
        expected = (
            f"WAVE_DRIVER_VERIFY: --collection {invalid_path} has an invalid writer base; "
            f"{subject.next_step()}"
        )
        with self.assertRaises(round_evidence.RoundEvidenceError) as raised:
            round_evidence._gap_collection_bases(
                invalid_path, error_prefix="WAVE_DRIVER_VERIFY"
            )
        self.assertEqual(expected, str(raised.exception))

    def test_nonancestor_collection_bases_are_refused(self) -> None:
        heads = []
        for name in ("left", "right"):
            checkout = self.directory / name
            git(
                self.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(checkout),
                self.head,
            )
            (checkout / "src" / f"{name}.py").write_text(name, encoding="utf-8")
            git(checkout, "add", "--", f"src/{name}.py")
            git(checkout, "commit", "--quiet", "--message", name)
            heads.append(git(checkout, "rev-parse", "HEAD"))

        collection = self.directory / "forked-bases.json"
        expected = (
            f"WAVE_DRIVER_VERIFY: --collection {collection} has multiple writer bases; "
            f"{subject.next_step()}"
        )
        with self.assertRaises(round_evidence.RoundEvidenceError) as raised:
            round_evidence._gap_ordered_collection_bases(
                self.root, collection, heads, error_prefix="WAVE_DRIVER_VERIFY"
            )

        self.assertEqual(expected, str(raised.exception))

    def test_single_base_collection_keeps_its_no_gap_result(self) -> None:
        path = self.directory / "single-base.json"
        path.write_text(
            json.dumps({"terminal_records": [{"expected_base": self.head}]}),
            encoding="utf-8",
        )
        output = self.directory / "single-base-gaps"

        self.assertEqual(
            [path],
            subject._collect_between_collections(
                root=self.root,
                collections=(path,),
                guide=GUIDE_PATH,
                wave=1,
                admitted_head=self.head,
                output=output,
                toolkit=subject.TOOLKIT_ROOT,
            ),
        )
        self.assertFalse(output.exists())

    def test_collect_between_collections_captures_inner_lifecycle_gap(self) -> None:
        from tests import artifact_layout
        from tools import round_evidence

        start = self.head
        ledger_path = artifact_layout.identity(
            "docs/cycle-state/within-collection-gap.md"
        )
        ledger = self.root / ledger_path
        ledger.parent.mkdir(parents=True, exist_ok=True)
        ledger.write_text("reservation\n", encoding="utf-8")
        git(self.root, "add", "--", ledger_path)
        git(self.root, "commit", "--quiet", "--message", "sibling reservation")
        end = git(self.root, "rev-parse", "HEAD")

        collection = self.directory / "two-writer-bases.json"
        collection.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": start},
                        {"expected_base": end},
                    ]
                }
            ),
            encoding="utf-8",
        )
        output = self.directory / "verify-inner-gap"
        gap = output / f"collection-within-collection-0-{end[:12]}.json"

        ordered = subject._collect_between_collections(
            root=self.root,
            collections=(collection,),
            guide=GUIDE_PATH,
            wave=1,
            admitted_head=end,
            output=output,
            toolkit=subject.TOOLKIT_ROOT,
            attempt_base=start,
        )

        self.assertEqual(
            [gap.resolve(), collection.resolve()], [path.resolve() for path in ordered]
        )
        captured = json.loads(gap.read_text(encoding="utf-8"))
        self.assertEqual(
            [ledger_path], captured["terminal_records"][0]["actual_changed_paths"]
        )
        merged = round_evidence.merge_collections([captured])
        writers = round_evidence.collection_reaches(self.root, merged, end)
        self.assertEqual(
            ["orchestrator:launch-verify-gap-0"],
            [writer["owner"] for writer in writers],
        )

    def test_collect_between_collections_does_not_repeat_an_earlier_reach(self) -> None:
        from tests import artifact_layout

        commits = []
        paths = []
        for name in ("writer-base", "prior-reach", "inner-range", "last-base"):
            path = artifact_layout.identity(f"docs/cycle-state/{name}.md")
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(name, encoding="utf-8")
            git(self.root, "add", "--", path)
            git(self.root, "commit", "--quiet", "--message", name)
            commits.append(git(self.root, "rev-parse", "HEAD"))
            paths.append(path)
        writer_base, prior_reach, _middle, last_base = commits

        earlier = self.directory / "prior-reach.json"
        earlier.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": self.head, "final_head": prior_reach}
                    ],
                    "manifest": {
                        "workers": [{"owner": "integration", "role": "integration"}]
                    },
                    "receipts": [{"owner": "integration", "final_head": prior_reach}],
                }
            ),
            encoding="utf-8",
        )
        current = self.directory / "current-two-bases.json"
        current.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": writer_base, "final_head": last_base},
                        {"expected_base": prior_reach, "final_head": last_base},
                        {"expected_base": last_base, "final_head": last_base},
                    ],
                    "manifest": {
                        "workers": [
                            {"owner": "integration", "role": "integration"},
                            {"owner": "writer", "role": "writer"},
                        ]
                    },
                    "receipts": [
                        {"owner": "integration", "final_head": last_base},
                        {
                            "owner": "writer",
                            "expected_base": writer_base,
                            "final_head": writer_base,
                            "collector_status": "no-op",
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        output = self.directory / "verify-deduped-inner-range"
        gap = output / f"collection-within-collection-1-{last_base[:12]}.json"

        ordered = subject._collect_between_collections(
            root=self.root,
            collections=(earlier, current),
            guide=GUIDE_PATH,
            wave=1,
            admitted_head=last_base,
            output=output,
            toolkit=subject.TOOLKIT_ROOT,
            attempt_base=self.head,
        )

        self.assertEqual(
            [earlier.resolve(), gap.resolve(), current.resolve()],
            [path.resolve() for path in ordered],
        )
        captured = json.loads(gap.read_text(encoding="utf-8"))
        self.assertEqual(
            paths[2:], captured["terminal_records"][0]["actual_changed_paths"]
        )

    def test_collect_between_collections_refuses_unadmitted_inner_product_gap(
        self,
    ) -> None:
        start = self.head
        product = self.root / "src" / "unowned.py"
        product.write_text("VALUE = 1\n", encoding="utf-8")
        git(self.root, "add", "--", "src/unowned.py")
        git(self.root, "commit", "--quiet", "--message", "unadopted product")
        end = git(self.root, "rev-parse", "HEAD")
        collection = self.directory / "unadmitted-two-bases.json"
        collection.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": start},
                        {"expected_base": end},
                    ]
                }
            ),
            encoding="utf-8",
        )
        expected = tailed(
            f"WAVE_DRIVER_VERIFY: commits between collection writer bases {start} "
            f"and {end} change non-lifecycle paths no admission covers: src/unowned.py",
            ADOPT_ROUTE,
        )

        with self.assertRaises(subject.WaveDriverError) as raised:
            subject._collect_between_collections(
                root=self.root,
                collections=(collection,),
                guide=GUIDE_PATH,
                wave=1,
                admitted_head=end,
                output=self.directory / "unadmitted-inner-gap",
                toolkit=subject.TOOLKIT_ROOT,
                attempt_base=start,
            )

        self.assertEqual(expected, str(raised.exception))

    def test_an_inner_range_a_collection_receipt_spans_is_no_gap(self) -> None:
        # The approved unadmitted-writer recovery: the writer's receipt runs from
        # its base to the act's base, so the range between the two writer bases
        # is that receipt's own commit, not an unadmitted gap. A commit beyond
        # what any receipt reaches is still refused.
        start = self.head
        (self.root / "src" / "recovered.py").write_text("VALUE = 1\n", encoding="utf-8")
        git(self.root, "add", "--", "src/recovered.py")
        git(self.root, "commit", "--quiet", "--message", "card bytes IMPL-1")
        card_commit = git(self.root, "rev-parse", "HEAD")

        def collection(name: str, end: str) -> Path:
            path = self.directory / f"{name}.json"
            path.write_text(
                json.dumps(
                    {
                        "terminal_records": [
                            {"expected_base": start},
                            {"expected_base": end},
                        ],
                        "receipts": [
                            {
                                "owner": "unadmitted-writer:UW-01:Agent-1",
                                "expected_base": start,
                                "final_head": card_commit,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            return path

        covered = collection("receipt-spans-inner-range", card_commit)
        output = self.directory / "receipt-spanned-inner-range"
        self.assertEqual(
            [covered],
            subject._collect_between_collections(
                root=self.root,
                collections=(covered,),
                guide=GUIDE_PATH,
                wave=1,
                admitted_head=card_commit,
                output=output,
                toolkit=subject.TOOLKIT_ROOT,
                attempt_base=start,
            ),
        )
        self.assertEqual([], sorted(output.glob("collection-within-collection-*")))

        (self.root / "src" / "unowned.py").write_text("VALUE = 2\n", encoding="utf-8")
        git(self.root, "add", "--", "src/unowned.py")
        git(self.root, "commit", "--quiet", "--message", "unadopted product")
        end = git(self.root, "rev-parse", "HEAD")
        beyond = collection("receipt-stops-short", end)
        with self.assertRaises(subject.WaveDriverError) as raised:
            subject._collect_between_collections(
                root=self.root,
                collections=(beyond,),
                guide=GUIDE_PATH,
                wave=1,
                admitted_head=end,
                output=self.directory / "receipt-stops-short",
                toolkit=subject.TOOLKIT_ROOT,
                attempt_base=start,
            )
        self.assertEqual(
            f"WAVE_DRIVER_VERIFY: commits between collection writer bases {card_commit} "
            f"and {end} change non-lifecycle paths no admission covers: src/unowned.py",
            str(raised.exception).split("; ", 1)[0],
        )

    def test_launch_verify_uses_the_writer_only_collection_head(self) -> None:
        integration_head = self.head
        target = self.root / "src" / "writer.py"
        target.write_text("writer\n", encoding="utf-8")
        git(self.root, "add", "--", "src/writer.py")
        git(self.root, "commit", "--quiet", "--message", "writer re-delivery")
        writer_head = git(self.root, "rev-parse", "HEAD")
        owner = "orchestrator:integration-w1"
        self.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": integration_head}],
                    "receipts": [{"owner": owner, "final_head": integration_head}],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            ),
            encoding="utf-8",
        )
        writer_collection = self.directory / "writer-only.json"
        writer_owner = "writer-x"
        writer_collection.write_text(
            json.dumps(
                {
                    "writers": [{"owner": writer_owner, "final_head": writer_head}],
                    "receipts": [{"owner": writer_owner, "final_head": writer_head}],
                    "manifest": {
                        "workers": [{"owner": writer_owner, "role": "writer"}]
                    },
                }
            ),
            encoding="utf-8",
        )
        self.head = writer_head
        collections = (self.earlier, writer_collection)

        code, result, err = self.launch_verify(
            integration_base=integration_head, collections=collections
        )
        self.assertEqual(2, code)
        self.assertIn(
            f"is not {writer_head}, the head the last --collection reaches", err
        )
        self.assertEqual([], self.calls())

        code, result, err = self.launch_verify(
            integration_base=writer_head, collections=collections
        )
        self.assertNotIn("--integration-base", err, (result, err))

    def test_launch_verify_refuses_forked_collection_integration_heads(self) -> None:
        heads = []
        for name in ("left", "right"):
            path = self.directory / name
            git(
                self.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(path),
                self.base,
            )
            (path / "src" / f"{name}.py").write_text(name, encoding="utf-8")
            git(path, "add", "--all", "--")
            git(path, "commit", "--quiet", "--message", f"{name} fork")
            heads.append(git(path, "rev-parse", "HEAD"))
        owner = "orchestrator:integration"
        for path, head in zip(
            (self.earlier, self.directory / "second-collect.json"), heads, strict=True
        ):
            path.write_text(
                json.dumps(
                    {
                        "writers": [{"owner": owner, "final_head": head}],
                        "receipts": [{"owner": owner, "final_head": head}],
                        "manifest": {
                            "workers": [{"owner": owner, "role": "integration"}]
                        },
                    }
                )
            )
        code, result, err = self.launch_verify(
            "--collection", str(self.directory / "second-collect.json")
        )
        self.assertEqual(
            (
                2,
                {},
                "wave driver: "
                + tailed(
                    "WAVE_DRIVER_VERIFY: --collection integration receipts do not "
                    "form one ancestry chain"
                )
                + "\n",
            ),
            (code, result, err),
        )
        self.assertEqual([], self.calls())
        self.assertFalse(self.out.exists())

    def test_launch_verify_binds_all_guide_source_paths(self) -> None:
        source = "**Source:** docs/audits/a.md, docs/audits/b.md\n"
        guide = self.root / GUIDE_PATH
        guide.write_text(
            guide.read_text(encoding="utf-8").replace(
                "**Start profile:**", source + "\n**Start profile:**", 1
            ),
            encoding="utf-8",
        )
        (self.root / "docs/audits").mkdir(parents=True, exist_ok=True)
        for name in ("a.md", "b.md"):
            (self.root / "docs/audits" / name).write_text(
                "# source\n", encoding="utf-8"
            )
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--message", "guide sources")
        self.head = git(self.root, "rev-parse", "HEAD")

        code, result, err = self.launch_verify()

        self.assertEqual(0, code, (result, err))
        context = json.loads((self.out / "launch-context.json").read_text())
        self.assertEqual(
            [GUIDE_PATH, self.REPORT, "docs/audits/a.md", "docs/audits/b.md"],
            context["protected_dispatch"]["source_paths"],
        )

    def tools_called(self) -> list[str]:
        return [
            f"{call['tool']} {call['argv'][0]}" for call in self.calls() if call["argv"]
        ]


class GateCommandShapeTests(unittest.TestCase):
    """`validate_gate_command` names the first bare shell operator, or nothing."""

    OPERATORS = ["&&", "||", ";", "|", "|&", "&", ">", ">>", "<", "<<", "<<<"] + [
        "2>&1",
        "1>&2",
        "&>",
        "&>>",
    ]
    SHELLS = (
        ["sh"],
        ["bash"],
        ["zsh"],
        ["/bin/sh"],
        ["/bin/bash"],
        ["/bin/zsh"],
        ["/usr/bin/env", "sh"],
        ["/usr/bin/env", "bash"],
        ["/usr/bin/env", "zsh"],
    )
    CLUSTERS = (["-c"], ["-lc"], ["-ec"], ["-euo", "pipefail", "-c"])

    def test_close_round_cli_routes_paired_gate_argv_before_provisioning(self) -> None:
        close = ("close-round", "1", "run-1", "--final", "--gate-command")
        with (
            patch.object(subject, "_records_root", return_value=Path("waves")) as root,
            patch.object(subject, "close_round", return_value={"status": "ok"}) as run,
        ):
            for admitted, refused, token in base.gate_cli_pairs():
                with self.subTest(refused=refused):
                    root.reset_mock()
                    run.reset_mock()
                    code, out, error = drive(*close, shlex.join(refused))
                    self.assertEqual((2, ""), (code, out))
                    self.assertIn("WAVE_DRIVER_GATE_COMMAND:", error)
                    self.assertIn(f"bare {token!r} reaches {refused[0]!r}", error)
                    root.assert_not_called()
                    run.assert_not_called()
                with self.subTest(admitted=admitted):
                    code, out, error = drive(*close, shlex.join(admitted))
                    self.assertEqual(
                        (0, {"status": "ok"}, ""), (code, json.loads(out), error)
                    )
                    root.assert_called_once()
                    run.assert_called_once()
                    self.assertEqual(
                        tuple(admitted), run.call_args.kwargs["inputs"].target_gate
                    )

    def test_every_bare_operator_in_a_plain_argv_is_refused_beside_its_neighbour(
        self,
    ) -> None:
        self.assertEqual(15, len(self.OPERATORS))
        self.assertEqual(set(self.OPERATORS), set(subject.GATE_COMMAND_OPERATORS))
        for operator in self.OPERATORS:
            for argv in (
                ["node", "gen.js", operator, "npm", "test"],
                [operator, "node"],
                ["/usr/bin/env", "node", "gen.js", operator, "npm"],
                ["env", "NAME=value", "node", operator, "npm"],
            ):
                with self.subTest(argv=argv):
                    self.assertEqual(operator, subject.validate_gate_command(argv))
            for argv in (
                ["node", "gen.js", f"{operator}x", "npm"],
                ["node", "gen.js", f"x{operator}x"],
                ["grep", f"a '{operator}' b", "file"],
                ["node", "gen.js", "npm", "test"],
            ):
                with self.subTest(argv=argv):
                    self.assertIsNone(subject.validate_gate_command(argv))

    def test_an_explicit_shell_admits_its_script_and_refuses_an_operator_before_c(
        self,
    ) -> None:
        for shell in self.SHELLS:
            for cluster in self.CLUSTERS:
                for operator in self.OPERATORS:
                    script = [*shell, *cluster, f"node gen.js {operator} npm test"]
                    with self.subTest(argv=script):
                        self.assertIsNone(subject.validate_gate_command(script))
                    with self.subTest(argv=[*script, operator, "operand"]):
                        self.assertIsNone(
                            subject.validate_gate_command([*script, operator, "x"])
                        )
                    before = [*shell, operator, *cluster, "x"]
                    with self.subTest(argv=before):
                        self.assertEqual(
                            operator, subject.validate_gate_command(before)
                        )
        self.assertEqual(">", subject.validate_gate_command(["bash", ">", "-c", "x"]))

    def test_a_shell_with_no_script_operand_reads_the_whole_argv(self) -> None:
        for argv, expected in (
            (["sh", "script.sh", "&&", "x"], "&&"),
            (["sh", "-x", "script.sh", "|", "x"], "|"),
            (["sh", "-euo", "pipefail", "&&"], "&&"),
            (["sh", "-x"], None),
            (["sh", "--norc", "-c", "a && b", "&&", "x"], None),
            (["sh", "--norc", "&&"], "&&"),
        ):
            with self.subTest(argv=argv):
                self.assertEqual(expected, subject.validate_gate_command(argv))

    def test_out_of_scope_shapes_are_admitted_unchanged(self) -> None:
        for argv in (
            ["test;"],
            ["a&&b"],
            [">log"],
            ["env", "NAME=value", "sh", "-c", "a && b"],
            ["python3", "-c", "print(1) && print(2)"],
            ["node", "-e", "a && b"],
            ["./check.sh"],
            [],
        ):
            with self.subTest(argv=argv):
                self.assertIsNone(subject.validate_gate_command(argv))


class IntegrationInputCheckTests(unittest.TestCase):
    """`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04`: `close` and `close-round` check their integration inputs first."""

    PATH = "CLAUDE.md"
    REPAIR = f"{PATH}=fixture integration edit"
    PREFIXES = {"close-round": "WAVE_DRIVER_CLOSE_ROUND", "close": "WAVE_DRIVER_CLOSE"}

    def fixture(self) -> CloseRoundTests:
        # Borrow the close-round fixture without collecting its tests a second time.
        case = CloseRoundTests(
            "test_close_round_isolated_mode_carries_neither_shared_flag"
        )
        case.setUp()
        self.addCleanup(case.doCleanups)
        (case.root / self.PATH).write_text("integration edit", encoding="utf-8")
        return case

    def attempt(
        self, case: CloseRoundTests, command: str, *extra: str
    ) -> tuple[int, dict[str, Any], str]:
        if command == "close-round":
            return case.close_round("--final", *extra)
        code, out, err = drive(
            "close",
            "1",
            "run-1",
            "--root",
            str(case.root),
            "--records-root",
            str(case.records_root),
            "--toolkit",
            str(case.toolkit),
            "--writer",
            case.base,
            "--capture",
            str(case.directory / "capture.json"),
            "--records",
            str(case.records),
            *(
                part
                for step in case.DEFAULT_SKIP_STEPS
                for part in ("--skip", f"{step}=fixture intentionally omits {step}")
            ),
            "--final",
            *extra,
        )
        return code, dict(json.loads(out)) if out else {}, err

    def state(self, case: CloseRoundTests) -> tuple[str, str, bool]:
        """HEAD, the index's paths and whether the declared path is still uncommitted."""

        return (
            git(case.root, "rev-parse", "HEAD"),
            git(case.root, "diff", "--cached", "--name-only"),
            self.PATH in git(case.root, "status", "--porcelain"),
        )

    def message_file(self, case: CloseRoundTests) -> str:
        message = case.directory / "integration-message.txt"
        message.write_text("chore: integrate", encoding="utf-8")
        return str(message)

    def route_words(self, err: str) -> list[str]:
        return shlex.split(err.split("Next: ", 1)[1])

    def test_run_one_s_input_is_refused_before_any_step_and_the_route_runs(
        self,
    ) -> None:
        for command in self.PREFIXES:
            with self.subTest(command=command):
                case = self.fixture()
                head = git(case.root, "rev-parse", "HEAD")
                code, result, err = self.attempt(
                    case, command, "--integration-path", self.PATH
                )
                self.assertEqual(
                    (2, {}, [], (head, "", True)),
                    (code, result, case.calls(), self.state(case)),
                    err,
                )
                # The route names its own command and the two inputs run 1 lacked.
                route = self.route_words(err)
                driver = next(
                    i for i, word in enumerate(route) if word.endswith("wave_driver.py")
                )
                self.assertEqual(command, route[driver + 1])
                self.assertEqual(
                    {"--integration-repair", "--message-file"},
                    {"--integration-repair", "--message-file"} & set(route),
                )
                code, result, err = self.attempt(
                    case,
                    command,
                    "--integration-path",
                    self.PATH,
                    "--integration-repair",
                    self.REPAIR,
                    "--message-file",
                    self.message_file(case),
                )
                self.assertEqual(0, code, (result, err))
                self.assertTrue(result["steps"], result)
                self.assertNotEqual(head, git(case.root, "rev-parse", "HEAD"))

    def test_an_unpaired_declaration_is_refused_under_the_caller_s_prefix(self) -> None:
        for command, prefix in self.PREFIXES.items():
            for label, extra in (
                ("repair without its path", ("--integration-repair", self.REPAIR)),
                (
                    "path without its repair",
                    ("--integration-path", self.PATH, "--message-file", "m.txt"),
                ),
            ):
                with self.subTest(command=command, shape=label):
                    case = self.fixture()
                    head = git(case.root, "rev-parse", "HEAD")
                    code, result, err = self.attempt(case, command, *extra)
                    self.assertEqual((2, {}, []), (code, result, case.calls()), err)
                    self.assertRegex(err, rf"^wave driver: {prefix}: ")
                    self.assertEqual(head, git(case.root, "rev-parse", "HEAD"))

    def test_a_declared_path_whose_bytes_are_committed_needs_no_message_file(
        self,
    ) -> None:
        for command in self.PREFIXES:
            with self.subTest(command=command):
                case = self.fixture()
                git(case.root, "add", self.PATH)
                git(case.root, "commit", "--quiet", "--message", "integration edit")
                code, result, err = self.attempt(
                    case,
                    command,
                    "--integration-path",
                    self.PATH,
                    "--integration-repair",
                    self.REPAIR,
                )
                self.assertEqual(0, code, (result, err))
                self.assertTrue(result["steps"], result)

    def test_the_helper_asks_for_a_message_file_only_of_a_caller_that_takes_one(
        self,
    ) -> None:
        case = self.fixture()
        arguments = {
            "root": case.root,
            "prefix": "WAVE_DRIVER_TEST",
            "route": "route",
            "paths": (self.PATH,),
            "repairs": (self.REPAIR,),
        }
        subject.check_integration_inputs(**arguments)
        subject.check_integration_inputs(
            **arguments, takes_message_file=True, message_file=Path("m.txt")
        )
        with self.assertRaises(subject.WaveDriverError):
            subject.check_integration_inputs(**arguments, takes_message_file=True)

    def test_the_sweep_finds_no_function_reading_the_paths_unchecked(self) -> None:
        self.assertEqual([], class_history_sites(ROOT))


class LaunchOutcomeTests(base.StubToolkitFixture):
    SOURCE = "docs/audits/source.md"
    IMPLEMENTATION = "docs/impl-guides/fixture-impl-report-20260907-1450.md"
    VERIFICATION = "docs/impl-guides/fixture-verify-report-20260907-1500.md"

    def setUp(self) -> None:
        super().setUp()
        (self.root / "docs/audits").mkdir(parents=True, exist_ok=True)
        (self.root / self.SOURCE).write_text("# Source finding\n", encoding="utf-8")
        (self.root / self.IMPLEMENTATION).write_text(
            "# Implementation report\n", encoding="utf-8"
        )
        (self.root / self.VERIFICATION).write_text(
            f"# Verification report\n\n**Source:** `{GUIDE_PATH}`, `{self.IMPLEMENTATION}`, `none`\n\n"
            "## Verification moment\n\n"
            f"- **Impl guide:** `{GUIDE_PATH}`\n"
            f"- **Implementation report:** `{self.IMPLEMENTATION}`\n"
            "- **Previous verification-chain head:** `none`\n\n"
            "## Card verification\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{GUIDE_PATH}#IMPL-1` | verified | independently read |\n\n"
            "## Handoff\n\n"
            f"- Source: `{GUIDE_PATH}`, `{self.IMPLEMENTATION}`, `none`\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--message", "verified outcome fixture")
        self.head = git(self.root, "rev-parse", "HEAD")
        default_record = self.directory / "outcome-agent-1-native.jsonl"
        default_record.write_text(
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
        self.default_capture = self.directory / "outcome-agent-1-capture.json"
        snapshot = round_evidence.capture(
            self.root,
            self.head,
            agent="Agent 1",
            runtime="codex",
            record=default_record,
        )
        self.default_capture.write_text(json.dumps(snapshot), encoding="utf-8")
        self.out = self.directory / "launch-outcome"
        self.target = self.directory / "outcome-target"
        self.target.mkdir()
        collection = self.directory / "outcome-collect.json"
        collection.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "Agent 1"}],
                    "receipts": [],
                    "manifest": {"workers": []},
                    "terminal_records": [],
                }
            ),
            encoding="utf-8",
        )
        os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(collection)
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_COLLECT_OUT", None)
        self.ledger = self.root / "docs" / "cycle-state" / "outcome-ledger.md"

    def launch_outcome(
        self,
        *extra: str,
        model: str = "opus",
        effort: str = "high",
        include_default_capture: bool = True,
        include_target: bool = True,
        timeout: float | None = 7200,
        source: str | None = None,
        verification: str | None = None,
        guide: str = GUIDE_PATH,
    ) -> tuple[int, dict[str, Any], str]:
        capture_args = (
            ("--capture", str(self.default_capture))
            if include_default_capture and "--capture" not in extra
            else ()
        )
        runtime_args = extra
        if (
            "--runtime" in extra
            and extra[extra.index("--runtime") + 1] == "codex"
            and "--timeout" not in extra
            and timeout is not None
        ):
            runtime_args = (*extra, "--timeout", str(timeout))
        target_args = ("--target", str(self.target)) if include_target else ()
        code, out, err = drive(
            "launch-outcome",
            "--root",
            str(self.root),
            "--toolkit",
            str(self.toolkit),
            "--source",
            source or self.SOURCE,
            "--verification",
            verification or self.VERIFICATION,
            "--guide",
            guide,
            "--head",
            self.head,
            "--model",
            model,
            "--effort",
            effort,
            "--run-nonce",
            "outcome-1",
            *target_args,
            "--out",
            str(self.out),
            "--claude-catalogue",
            str(self.claude_catalogue),
            *capture_args,
            *runtime_args,
        )
        return code, json.loads(out) if out else {}, err

    def test_a_standing_choice_takes_the_effort_the_cards_demand(self) -> None:
        guide = self.root / GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        guide.write_text(text.replace("reasoning: standard", "reasoning: high"))
        git(self.root, "commit", "--quiet", "--all", "--message", "a high card")
        self.head = git(self.root, "rev-parse", "HEAD")
        with chosen({"claude_model": "opus"}):
            code, result, err = self.launch_outcome(model="", effort="")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        given = json.loads((self.out / "launch-inputs.json").read_text())
        self.assertEqual(("opus", "xhigh"), (given["model"], given["effort"]))
        # Without the setting both flags are asked for, as before.
        with self.assertRaises(SystemExit) as refused:
            self.launch_outcome(model="", effort="")
        self.assertEqual(2, refused.exception.code)

    def test_a_named_target_is_a_clean_checkout_of_head_or_refuses(self) -> None:
        """An absent or empty folder gets the code; the owner never starts without it."""
        folders = self.root.parent / "targets"
        for name in ("empty", "foreign", "behind", "dirty"):
            (folders / name).mkdir(parents=True)
        (folders / "foreign" / "note.txt").write_text("x\n", encoding="utf-8")
        for name in ("behind", "dirty"):
            git(folders, "clone", "--quiet", str(self.root), name)
        git(folders / "behind", "checkout", "--quiet", "--detach", "HEAD~1")
        (folders / "dirty" / "note.txt").write_text("x\n", encoding="utf-8")
        kept = self.out
        for name, refusal in (
            ("absent", None),
            ("empty", None),
            ("foreign", "is not a Git checkout"),
            ("behind", "--target is at"),
            ("dirty", "--target is not clean"),
        ):
            with self.subTest(target=name):
                self.target, self.out = folders / name, kept / name
                code, result, err = self.launch_outcome()
                if refusal is None:
                    self.assertEqual((0, "ok"), (code, result["status"]), err)
                    self.assertEqual(self.head, git(self.target, "rev-parse", "HEAD"))
                else:
                    self.assertNotEqual(0, code)
                    self.assertEqual(1, err.count(refusal), err)
                    self.assertFalse((self.out / "outcome.workflow.js").exists())

    def test_launch_outcome_reads_canonical_and_physical_paths_under_docs_plumbrule(
        self,
    ) -> None:
        legacy_root = base.artifact_layout.identity("docs/impl-guides/")
        physical_verification = base.artifact_layout.identity(
            self.VERIFICATION
        ).replace(legacy_root, "docs/plumbrule/impl-guides/")
        physical_guide = base.artifact_layout.identity(GUIDE_PATH).replace(
            legacy_root, "docs/plumbrule/impl-guides/"
        )
        base.move_fixture_roots_to_legacy(
            self.root, self.SOURCE, self.IMPLEMENTATION, self.VERIFICATION, GUIDE_PATH
        )
        base.move_fixture_roots_to_toolkit(
            self.root, self.IMPLEMENTATION, self.VERIFICATION, GUIDE_PATH
        )
        git(self.root, "add", "--all", "--")
        git(
            self.root,
            "commit",
            "--quiet",
            "--message",
            "physical artifact root",
        )
        self.head = git(self.root, "rev-parse", "HEAD")

        for index, (guide, verification) in enumerate(
            (
                (GUIDE_PATH, self.VERIFICATION),
                (physical_guide, physical_verification),
            )
        ):
            self.out = self.directory / f"launch-outcome-{index}"
            self.log.unlink(missing_ok=True)
            code, result, err = self.launch_outcome(
                guide=guide, verification=verification
            )
            self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
            collect = next(
                call["argv"]
                for call in self.calls()
                if call["tool"] == "round_evidence.py"
                and call["argv"][:1] == ["collect"]
            )
            self.assertEqual(physical_guide, collect[collect.index("--guide") + 1])

    def test_launch_outcome_names_committed_paths_under_docs_plumbrule(self) -> None:
        # The outcome owner opens every source_tuple path exactly at expected_base,
        # so a docs/plumbrule/ launch names the committed path, never its absent twin.
        canonical_source = base.artifact_layout.identity(self.SOURCE)
        canonical_verification = base.artifact_layout.identity(self.VERIFICATION)
        canonical_guide = base.artifact_layout.identity(GUIDE_PATH)
        base.move_fixture_roots_to_legacy(
            self.root, self.SOURCE, self.IMPLEMENTATION, self.VERIFICATION, GUIDE_PATH
        )
        source, verification, guide = (
            path.replace("docs/", "docs/plumbrule/", 1)
            for path in (canonical_source, canonical_verification, canonical_guide)
        )
        base.move_fixture_roots_to_toolkit(
            self.root, self.SOURCE, self.IMPLEMENTATION, self.VERIFICATION, GUIDE_PATH
        )
        git(
            self.root,
            "commit",
            "--quiet",
            "--allow-empty",
            "--message",
            "physical artifact root",
        )
        self.head = git(self.root, "rev-parse", "HEAD")
        code, result, err = self.launch_outcome()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        context = json.loads((self.out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]
        absent = [
            path
            for path in context["source_paths"]
            if subprocess.run(
                ["git", "-C", str(self.root), "cat-file", "-e", f"{self.head}:{path}"],
                check=False,
                capture_output=True,
            ).returncode
        ]
        self.assertEqual(
            (
                f"/outcome-review {source} {verification}",
                [source, verification, guide],
                [],
            ),
            (context["instruction"], context["source_paths"], absent),
        )

    def test_launch_outcome_binds_a_bare_impl_guide_field(self) -> None:
        verification = self.root / self.VERIFICATION
        backticked = verification.read_text(encoding="utf-8")
        bare = backticked.replace(
            f"**Impl guide:** `{GUIDE_PATH}`", "**Impl guide:** " + GUIDE_PATH
        )
        self.assertNotEqual(backticked, bare)
        verification.write_text(bare, encoding="utf-8")
        other_guide = GUIDE_PATH.replace("-impl-guide-", "-other-impl-guide-")
        (self.root / other_guide).write_text("# Other guide\n", encoding="utf-8")
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--message", "bare impl guide field")
        self.head = git(self.root, "rev-parse", "HEAD")

        code, result, err = self.launch_outcome()
        self.assertEqual((0, "ok"), (code, result.get("status")), (result, err))

        self.out = self.directory / "launch-outcome-other-guide"
        code, result, err = self.launch_outcome(guide=other_guide)
        self.assertEqual(
            (
                2,
                {},
                "wave driver: WAVE_DRIVER_OUTCOME: "
                "verification must bind exactly the supplied guide\n",
            ),
            (code, result, err),
        )

    def test_launch_outcome_refuses_collection_and_capture_before_every_step(
        self,
    ) -> None:
        code, result, err = self.launch_outcome(
            "--collection", str(self.directory / "outcome-collect.json")
        )

        self.assertEqual(1, code)
        self.assertEqual("failed", result["status"])
        self.assertIsNone(result["failed_step"])
        self.assertEqual([], result["steps"])
        self.assertIn("--collection", result["refusal"])
        self.assertIn("--capture", result["refusal"])
        self.assertIn("--collection", err)
        self.assertIn("--capture", err)
        self.assertEqual([], self.calls())

    def test_outcome_collections_capture_an_inner_lifecycle_gap(self) -> None:
        from tests import artifact_layout
        from tools import round_evidence

        start = self.head
        ledger_path = artifact_layout.identity(
            "docs/cycle-state/outcome-within-collection-gap.md"
        )
        ledger = self.root / ledger_path
        ledger.parent.mkdir(parents=True, exist_ok=True)
        ledger.write_text("reservation\n", encoding="utf-8")
        git(self.root, "add", "--", ledger_path)
        git(self.root, "commit", "--quiet", "--message", "outcome sibling reservation")
        end = git(self.root, "rev-parse", "HEAD")

        guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")
        snapshot = round_evidence.capture(
            self.root, end, integration_owner="orchestrator:outcome-current"
        )
        collection_data = round_evidence.generate_round(
            self.root,
            guide_text,
            1,
            [snapshot],
            end,
            integration_only=True,
        )
        collection_data["terminal_records"] = [
            {"expected_base": start},
            {"expected_base": end},
        ]
        collection = self.directory / "outcome-two-writer-bases.json"
        collection.write_text(json.dumps(collection_data), encoding="utf-8")
        output = self.directory / "outcome-inner-gap"
        gap = output / "collection-outcome-gap-3.json"

        ordered = subject._outcome_collections_with_gaps(
            self.root, (collection,), end, GUIDE_PATH, 1, output
        )

        self.assertEqual(
            [gap.resolve(), collection.resolve()], [path.resolve() for path in ordered]
        )
        captured = json.loads(gap.read_text(encoding="utf-8"))
        self.assertEqual(
            [ledger_path], captured["terminal_records"][0]["actual_changed_paths"]
        )
        merged = round_evidence.merge_collections([captured])
        writers = round_evidence.collection_reaches(self.root, merged, end)
        self.assertEqual(
            [f"orchestrator:outcome-gap-3-{end[:12]}"],
            [writer["owner"] for writer in writers],
        )

    def test_outcome_skips_an_inner_gap_already_inside_an_earlier_reach(self) -> None:
        from tests import artifact_layout

        start = self.head
        commits = []
        for name in ("earlier-base", "current-base", "earlier-reach"):
            path = artifact_layout.identity(f"docs/cycle-state/{name}.md")
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(name, encoding="utf-8")
            git(self.root, "add", "--", path)
            git(self.root, "commit", "--quiet", "--message", name)
            commits.append(git(self.root, "rev-parse", "HEAD"))
        earlier_base, current_base, earlier_reach = commits

        earlier = self.directory / "earlier-reach.json"
        earlier.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": start, "final_head": earlier_reach}
                    ],
                    "manifest": {
                        "workers": [{"owner": "integration", "role": "integration"}]
                    },
                    "receipts": [{"owner": "integration", "final_head": earlier_reach}],
                }
            ),
            encoding="utf-8",
        )
        current = self.directory / "current-inner-range.json"
        current.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": earlier_base, "final_head": current_base},
                        {"expected_base": current_base, "final_head": current_base},
                    ],
                    "manifest": {
                        "workers": [
                            {"owner": "integration", "role": "integration"},
                            {"owner": "writer", "role": "writer"},
                        ]
                    },
                    "receipts": [
                        {"owner": "integration", "final_head": current_base},
                        {
                            "owner": "writer",
                            "expected_base": earlier_base,
                            "final_head": earlier_base,
                            "collector_status": "no-op",
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        output = self.directory / "already-covered-gap"

        ordered = subject._outcome_collections_with_gaps(
            self.root, (earlier, current), earlier_reach, GUIDE_PATH, 1, output
        )

        self.assertEqual(
            [earlier.resolve(), current.resolve()], [path.resolve() for path in ordered]
        )
        self.assertEqual([], list(output.iterdir()))

    def test_outcome_clips_an_inner_gap_to_the_earlier_reach(self) -> None:
        from tests import artifact_layout

        commits = []
        paths = []
        for name in ("writer-base", "prior-reach", "inner-range", "last-base"):
            path = artifact_layout.identity(f"docs/cycle-state/{name}.md")
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(name, encoding="utf-8")
            git(self.root, "add", "--", path)
            git(self.root, "commit", "--quiet", "--message", name)
            commits.append(git(self.root, "rev-parse", "HEAD"))
            paths.append(path)
        writer_base, prior_reach, _middle, last_base = commits

        earlier = self.directory / "outcome-prior-reach.json"
        earlier.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": self.head, "final_head": prior_reach}
                    ],
                    "manifest": {
                        "workers": [{"owner": "integration", "role": "integration"}]
                    },
                    "receipts": [{"owner": "integration", "final_head": prior_reach}],
                }
            ),
            encoding="utf-8",
        )
        current = self.directory / "outcome-current-inner-range.json"
        current.write_text(
            json.dumps(
                {
                    "terminal_records": [
                        {"expected_base": writer_base, "final_head": last_base},
                        {"expected_base": prior_reach, "final_head": last_base},
                        {"expected_base": last_base, "final_head": last_base},
                    ],
                    "manifest": {
                        "workers": [
                            {"owner": "integration", "role": "integration"},
                            {"owner": "writer", "role": "writer"},
                        ]
                    },
                    "receipts": [
                        {"owner": "integration", "final_head": last_base},
                        {
                            "owner": "writer",
                            "expected_base": writer_base,
                            "final_head": writer_base,
                            "collector_status": "no-op",
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        output = self.directory / "outcome-clipped-inner-range"
        gap = output / "collection-outcome-gap-4.json"

        ordered = subject._outcome_collections_with_gaps(
            self.root, (earlier, current), last_base, GUIDE_PATH, 1, output
        )

        self.assertEqual(
            [earlier.resolve(), gap.resolve(), current.resolve()],
            [path.resolve() for path in ordered],
        )
        captured = json.loads(gap.read_text(encoding="utf-8"))
        self.assertEqual(
            paths[2:], captured["terminal_records"][0]["actual_changed_paths"]
        )

    def test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners(
        self,
    ) -> None:
        from tools import round_evidence

        guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")

        def commit_lifecycle(path: str, body: str, message: str) -> str:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")
            git(self.root, "add", "--", path)
            git(self.root, "commit", "--quiet", "--message", message)
            return git(self.root, "rev-parse", "HEAD")

        def collection(base: str, owner: str, label: str) -> Path:
            snapshot = round_evidence.capture(self.root, base, integration_owner=owner)
            value = round_evidence.generate_round(
                self.root,
                guide_text,
                1,
                [snapshot],
                snapshot["observed_head"],
                integration_only=True,
            )
            path = self.directory / f"{label}-collect.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            return path

        initial = self.head
        first_head = commit_lifecycle(
            "docs/impl-guides/round-one.md", "round one\n", "round one"
        )
        first = collection(initial, "orchestrator:integration-w1", "round-one")
        second_base = commit_lifecycle(
            "docs/cycle-state/inter-wave.md", "inter-wave lifecycle\n", "gap"
        )
        second_head = commit_lifecycle(
            "docs/cycle-state/round-two.md", "round two\n", "round two"
        )
        second = collection(second_base, "orchestrator:integration-w2", "round-two")
        final_head = commit_lifecycle(
            "docs/impl-guides/after-round-two.md", "closing lifecycle\n", "tail"
        )
        self.head = final_head
        out = self.directory / "derived-outcome"

        ordered = subject._outcome_collections_with_gaps(
            self.root, (second, first), final_head, GUIDE_PATH, 1, out
        )

        self.assertEqual(
            [
                first,
                (out / "collection-outcome-gap-1.json").resolve(),
                second,
                (out / "collection-outcome-gap-3.json").resolve(),
            ],
            ordered,
        )
        gaps = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in ordered
            if path not in {first, second}
        ]
        gap_owners = [row["owner"] for gap in gaps for row in gap["writers"]]
        self.assertEqual(
            [
                f"orchestrator:outcome-gap-1-{second_base[:12]}",
                f"orchestrator:outcome-gap-3-{final_head[:12]}",
            ],
            gap_owners,
        )
        self.assertEqual(
            4,
            len(
                round_evidence.merge_collections(
                    [json.loads(path.read_text(encoding="utf-8")) for path in ordered]
                )["writers"]
            ),
        )
        self.assertNotEqual(
            subject.integration_final_owner_for_commit(first_head),
            subject.integration_final_owner_for_commit(second_head),
        )
        self.assertEqual(
            [second],
            subject._outcome_collections_with_gaps(
                self.root,
                (second,),
                second_head,
                GUIDE_PATH,
                1,
                self.directory / "one-round-outcome",
            ),
        )

        code_head = commit_lifecycle("src/unowned.py", "code\n", "code in gap")
        with self.assertRaisesRegex(
            subject.WaveDriverError, "non-lifecycle paths: src/unowned.py"
        ):
            subject._outcome_collections_with_gaps(
                self.root,
                (first, second),
                code_head,
                GUIDE_PATH,
                1,
                self.directory / "code-gap-outcome",
            )

    def test_launch_outcome_derives_a_gap_over_an_adopted_integration_commit(
        self,
    ) -> None:
        # v157 CR-01: an orchestrator integration commit between two waves, which
        # the next close adopted with `--integration-path P --integration-repair
        # P=REASON` naming the commit, is admitted by both gap derivers; an
        # adoption that names no commit, or no adoption, is refused by both.
        from tools import round_evidence

        guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")
        first = round_evidence.capture(
            self.root, self.head, integration_owner="orchestrator:integration-w1"
        )
        first_path = self.directory / "adopted-first.json"
        first_path.write_text(
            json.dumps(
                round_evidence.generate_round(
                    self.root,
                    guide_text,
                    1,
                    [first],
                    self.head,
                    integration_only=True,
                )
            ),
            encoding="utf-8",
        )
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src" / "between.py").write_text("VALUE = 1\n", encoding="utf-8")
        git(self.root, "add", "--", "src/between.py")
        git(self.root, "commit", "--quiet", "--message", "integration between waves")
        between = git(self.root, "rev-parse", "HEAD")
        second = round_evidence.capture(
            self.root, between, integration_owner="orchestrator:integration-w2"
        )

        def adopting(reason: str | None, label: str) -> Path:
            value = round_evidence.generate_round(
                self.root,
                guide_text,
                2,
                [second],
                between,
                declared=["src/between.py"] if reason else [],
                integration_repairs={"src/between.py": reason} if reason else {},
                integration_only=True,
            )
            path = self.directory / f"adopted-{label}.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            return path

        bound = adopting(f"orchestrator integration commit {between[:8]}", "bound")
        self.assertEqual(
            [
                first_path,
                (
                    self.directory / "adopted-out" / "collection-outcome-gap-1.json"
                ).resolve(),
                bound,
            ],
            subject._outcome_collections_with_gaps(
                self.root,
                (first_path, bound),
                between,
                GUIDE_PATH,
                2,
                self.directory / "adopted-out",
            ),
        )
        self.assertEqual(
            3,
            len(
                subject._collect_between_collections(
                    root=self.root,
                    collections=(first_path, bound),
                    guide=GUIDE_PATH,
                    wave=2,
                    admitted_head=between,
                    output=self.directory / "adopted-verify",
                    toolkit=subject.TOOLKIT_ROOT,
                )
            ),
        )
        for label, reason in (
            ("unnamed", "an orchestrator repair between the waves"),
            ("undeclared", None),
        ):
            collection = adopting(reason, label)
            with self.subTest(control=label):
                with self.assertRaisesRegex(
                    subject.WaveDriverError,
                    "^"
                    + re.escape(
                        tailed(
                            "WAVE_DRIVER_OUTCOME: lifecycle gap contains "
                            "non-lifecycle paths: src/between.py",
                            subject._driver(
                                "close-round",
                                "<wave>",
                                "<run-id>",
                                "--integration-path P --integration-repair "
                                "'P=REASON naming the commit'",
                            ),
                        )
                    )
                    + "$",
                ):
                    subject._outcome_collections_with_gaps(
                        self.root,
                        (first_path, collection),
                        between,
                        GUIDE_PATH,
                        2,
                        self.directory / f"{label}-out",
                    )
                with self.assertRaisesRegex(
                    subject.WaveDriverError,
                    "change non-lifecycle paths no admission covers: src/between.py;",
                ):
                    subject._collect_between_collections(
                        root=self.root,
                        collections=(first_path, collection),
                        guide=GUIDE_PATH,
                        wave=2,
                        admitted_head=between,
                        output=self.directory / f"{label}-verify",
                        toolkit=subject.TOOLKIT_ROOT,
                    )

    def _landed_delivery_gap(
        self,
        label: str,
        finding: str,
        *,
        inline_repair: bool = False,
        handoff: bool = True,
        commit_decision: bool = True,
        mixed: bool = False,
    ) -> tuple[Path, Path, str, Path]:
        source_path = f"docs/audits/{label}-source.md"
        source_text = (
            f"# {label} source\n\n"
            "## Findings\n"
            "| ID | Severity | Problem |\n|---|---|---|\n"
            f"| {finding} | low | {label} fixture finding |\n\n"
            "## Handoff\n"
            "- Source: `operator request`\n"
            f"- Scope: `{finding}`\n"
            "- State: `reviewed`\n"
            "- Evidence: `fixture`\n"
            "- Next: `none`\n"
        )
        source = self.root / source_path
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(source_text, encoding="utf-8")
        git(self.root, "add", "--", source_path)
        git(self.root, "commit", "--quiet", "--message", f"{label} source")
        source_head = git(self.root, "rev-parse", "HEAD")

        def commit_lifecycle(path: str, body: str, message: str) -> str:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")
            git(self.root, "add", "--", path)
            git(self.root, "commit", "--quiet", "--message", message)
            return git(self.root, "rev-parse", "HEAD")

        def collection(base_head: str, owner: str, name: str) -> Path:
            guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")
            snapshot = round_evidence.capture(
                self.root, base_head, integration_owner=owner
            )
            value = round_evidence.generate_round(
                self.root,
                guide_text,
                1,
                [snapshot],
                snapshot["observed_head"],
                integration_only=True,
            )
            path = self.directory / f"{name}-collect.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            return path

        commit_lifecycle(
            f"docs/impl-guides/{label}-first.md", f"{label} first\n", label
        )
        first = collection(source_head, f"orchestrator:{label}-first", label + "-first")
        module = self.root / "pkg" / "mod.py"
        module.parent.mkdir(parents=True, exist_ok=True)
        value = int(finding.rsplit("-", 1)[1])
        module.write_text(
            f"VALUE = {value}\nEXTRA_A = {value}\n"
            f"EXTRA_B = {value + 1}\nEXTRA_C = {value + 2}\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", "pkg/mod.py")
        code_args = ["commit", "--quiet", "--message", f"{label} fix"]
        if inline_repair:
            code_args.extend(("--trailer", f"Inline-repair: {source_path}#{finding}"))
        git(self.root, *code_args)
        fix_commit = git(self.root, "rev-parse", "HEAD")
        if mixed:
            unowned = self.root / "src" / "unowned.py"
            unowned.parent.mkdir(parents=True, exist_ok=True)
            unowned.write_text(f"UNOWNED = {value}\n", encoding="utf-8")
            git(self.root, "add", "--", "src/unowned.py")
            git(self.root, "commit", "--quiet", "--message", f"{label} unowned")

        ref = f"{source_path}#{finding}"
        decision_path = f"docs/audits/{label}-decision.md"
        decision_text = (
            f"# {label} decision\n\n"
            "## Finding decisions\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | "
            "Delivery commit | Read how | Value at decision |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"| `{ref}` | landed | operator, fixture session | {label} fix landed | "
            f'the reading changes | `{fix_commit}` | `python3 -c "print({value})"` '
            f"| {value} |\n"
        )
        if handoff:
            decision_text += (
                "\n## Handoff\n"
                f"- Source: `{source_path}`\n"
                f"- Scope: `{ref}`\n"
                "- State: `decided`\n"
                f"- Evidence: `{fix_commit}`\n"
                "- Next: `none`\n"
            )
        decision = self.root / decision_path
        if commit_decision:
            decision.write_text(decision_text, encoding="utf-8")
            git(self.root, "add", "--", decision_path)
            git(self.root, "commit", "--quiet", "--message", f"{label} decision")

        second_base = commit_lifecycle(
            f"docs/cycle-state/{label}-between.md", f"{label} between\n", label
        )
        second_head = commit_lifecycle(
            f"docs/impl-guides/{label}-second.md", f"{label} second\n", label
        )
        second = collection(
            second_base, f"orchestrator:{label}-second", label + "-second"
        )
        if not commit_decision:
            decision.write_text(decision_text, encoding="utf-8")
        self.head = second_head
        return first, second, second_head, self.directory / f"{label}-outcome"

    def test_launch_outcome_derives_a_gap_over_a_landed_delivery_commit(
        self,
    ) -> None:
        first, second, head, out = self._landed_delivery_gap("landed", "CR-21")

        ordered = subject._outcome_collections_with_gaps(
            self.root, (second, first), head, GUIDE_PATH, 1, out
        )

        self.assertEqual(
            [first, (out / "collection-outcome-gap-1.json").resolve(), second],
            ordered,
        )

    def test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names(
        self,
    ) -> None:
        cases = (
            (
                "stripped",
                "CR-22",
                True,
                True,
                True,
                False,
                "WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: pkg/mod.py",
            ),
            (
                "handoffless",
                "CR-23",
                False,
                False,
                True,
                False,
                "WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: pkg/mod.py",
            ),
            (
                "mixed",
                "CR-24",
                False,
                True,
                True,
                True,
                "WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: pkg/mod.py, src/unowned.py",
            ),
            (
                "uncommitted",
                "CR-25",
                False,
                True,
                False,
                False,
                "WAVE_DRIVER_OUTCOME: launch-outcome: a landed gap commit is read only from a lifecycle corpus identical to HEAD; uncommitted: docs/audits/uncommitted-decision.md",
            ),
        )
        for (
            label,
            finding,
            inline_repair,
            handoff,
            commit_decision,
            mixed,
            refusal,
        ) in cases:
            with self.subTest(label=label):
                first, second, head, out = self._landed_delivery_gap(
                    label,
                    finding,
                    inline_repair=inline_repair,
                    handoff=handoff,
                    commit_decision=commit_decision,
                    mixed=mixed,
                )
                with self.assertRaisesRegex(
                    subject.WaveDriverError, re.escape(refusal)
                ):
                    subject._outcome_collections_with_gaps(
                        self.root, (second, first), head, GUIDE_PATH, 1, out
                    )

    def test_launch_outcome_derives_a_gap_over_inline_repair_commits(self) -> None:
        from tools import round_evidence

        findings = ("CR-02", "CR-03", "CR-04", "CR-05")
        source = self.root / self.SOURCE
        source.write_text(
            "# Inline repair source\n\n"
            "## Findings\n"
            "| ID | Severity | Problem |\n|---|---|---|\n"
            + "".join(
                f"| {finding} | low | `VALUE` in `pkg/mod.py` is wrong |\n"
                for finding in findings
            )
            + "\n## Expected effects\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            + "".join(
                f'| `{self.SOURCE}#{finding}` | `VALUE` | `python3 -c "print(1)"` | 1 |\n'
                for finding in findings
            )
            + "\n## Handoff\n"
            "- Source: `operator request`\n"
            f"- Scope: `{', '.join(findings)}`\n"
            "- State: `reviewed`\n"
            "- Evidence: `uncommitted`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )
        module = self.root / "pkg" / "mod.py"
        module.parent.mkdir(parents=True, exist_ok=True)
        module.write_text("VALUE = 1\n", encoding="utf-8")
        git(self.root, "add", "--all", "--")
        git(self.root, "commit", "--quiet", "--message", "inline repair fixture")
        self.head = git(self.root, "rev-parse", "HEAD")
        guide_text = (self.root / GUIDE_PATH).read_text(encoding="utf-8")

        def commit_lifecycle(path: str, body: str, message: str) -> str:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")
            git(self.root, "add", "--", path)
            git(self.root, "commit", "--quiet", "--message", message)
            return git(self.root, "rev-parse", "HEAD")

        def commit_code(
            path: str, body: str, message: str, trailers: tuple[str, ...] = ()
        ) -> str:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")
            git(self.root, "add", "--", path)
            arguments = ["commit", "--quiet", "--message", message]
            for ref in trailers:
                arguments.extend(("--trailer", f"Inline-repair: {ref}"))
            git(self.root, *arguments)
            return git(self.root, "rev-parse", "HEAD")

        def collection(base: str, owner: str, label: str) -> Path:
            snapshot = round_evidence.capture(self.root, base, integration_owner=owner)
            value = round_evidence.generate_round(
                self.root,
                guide_text,
                1,
                [snapshot],
                snapshot["observed_head"],
                integration_only=True,
            )
            path = self.directory / f"{label}-collect.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            return path

        def refuses_gap(
            label: str,
            path: str,
            body: str,
            expected_path: str,
            trailers: tuple[str, ...] = (),
        ) -> None:
            base = git(self.root, "rev-parse", "HEAD")
            first_head = commit_lifecycle(
                f"docs/impl-guides/{label}-first.md", f"{label} first\n", label
            )
            first = collection(base, f"orchestrator:{label}-first", label + "-first")
            commit_code(path, body, label, trailers)
            second_base = commit_lifecycle(
                f"docs/cycle-state/{label}-between.md", f"{label} between\n", label
            )
            second_head = commit_lifecycle(
                f"docs/impl-guides/{label}-second.md", f"{label} second\n", label
            )
            second = collection(
                second_base, f"orchestrator:{label}-second", label + "-second"
            )
            with self.assertRaisesRegex(
                subject.WaveDriverError,
                re.escape(f"non-lifecycle paths: {expected_path}"),
            ):
                subject._outcome_collections_with_gaps(
                    self.root,
                    (second, first),
                    second_head,
                    GUIDE_PATH,
                    1,
                    self.directory / f"{label}-outcome",
                )
            self.assertNotEqual(first_head, second_head)

        inline_ref = f"{self.SOURCE}#CR-02"
        first_base = self.head
        first_head = commit_lifecycle(
            "docs/impl-guides/inline-first.md", "first collection\n", "first"
        )
        first = collection(
            first_base, "orchestrator:integration-inline-first", "inline-first"
        )
        commit_code(
            "pkg/mod.py", "VALUE = 2\n", "in-bound inline repair", (inline_ref,)
        )
        second_base = commit_lifecycle(
            "docs/cycle-state/inline-between.md", "inter-wave lifecycle\n", "inline gap"
        )
        second_head = commit_lifecycle(
            "docs/impl-guides/inline-second.md", "second collection\n", "second"
        )
        second = collection(
            second_base, "orchestrator:integration-inline-second", "inline-second"
        )
        out = self.directory / "inline-outcome"
        ordered = subject._outcome_collections_with_gaps(
            self.root, (second, first), second_head, GUIDE_PATH, 1, out
        )
        gap_path = (out / "collection-outcome-gap-1.json").resolve()
        self.assertEqual([first, gap_path, second], ordered)
        gap = json.loads(gap_path.read_text(encoding="utf-8"))
        gap_owner = f"orchestrator:outcome-gap-1-{second_base[:12]}"
        self.assertEqual(gap_owner, gap["writers"][0]["owner"])
        merged = round_evidence.merge_collections(
            [json.loads(path.read_text(encoding="utf-8")) for path in ordered]
        )
        self.assertIn(gap_owner, [writer["owner"] for writer in merged["writers"]])
        self.assertNotEqual(first_head, second_head)

        refuses_gap(
            "untrailered",
            "src/unowned.py",
            "VALUE = 1\n",
            "src/unowned.py",
        )
        refuses_gap(
            "out-of-bound",
            "pkg/mod.py",
            "VALUE = 4\n" + "".join(f"EXTRA_{n} = {n}\n" for n in range(21)),
            "pkg/mod.py",
            (f"{self.SOURCE}#CR-03",),
        )
        refuses_gap(
            "multiple-refs",
            "pkg/mod.py",
            "VALUE = 5\n",
            "pkg/mod.py",
            (f"{self.SOURCE}#CR-04", f"{self.SOURCE}#CR-05"),
        )

    def test_launch_outcome_refuses_a_stale_model_cache_before_its_first_step(
        self,
    ) -> None:
        from tests.claude_model_fixture import write_cache

        self.claude_catalogue = write_cache(
            self.directory / "stale-model-cache.json",
            now=(time.time() - 10 * 60 * 60) * 1000,
        )
        code, result, err = self.launch_outcome()

        self.assertEqual(1, code)
        self.assertIsNone(result["failed_step"])
        self.assertEqual([], result["steps"])
        self.assertIn(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache", result["refusal"]
        )
        self.assertIn("CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache", err)
        self.assertEqual([], self.calls())

    def capture_wave_writer(
        self, *, agent: str, position: int, base: str, owned_path: str
    ) -> Path:
        worktree = self.directory / f"{agent.lower().replace(' ', '-')}-worktree"
        git(self.root, "worktree", "add", "--detach", str(worktree), base)
        (worktree / owned_path).write_text(f"# returned by {agent}\n", encoding="utf-8")
        git(worktree, "add", "--", owned_path)
        git(worktree, "commit", "--quiet", "-m", f"{agent} output")
        record = self.directory / f"{agent.lower().replace(' ', '-')}-native.jsonl"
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
            + json.dumps({"type": "event_msg", "payload": {"type": "task_complete"}})
            + "\n",
            encoding="utf-8",
        )
        snapshot = round_evidence.capture(
            worktree,
            base,
            agent=agent,
            runtime="codex",
            record=record,
        )
        captured = self.directory / f"{agent.lower().replace(' ', '-')}-capture.json"
        captured.write_text(json.dumps(snapshot), encoding="utf-8")
        producing = git(worktree, "rev-parse", "HEAD")
        git(self.root, "merge", "--ff-only", producing)
        return captured

    def test_shared_builder_assembles_both_protected_launches(self) -> None:
        verify = LaunchVerifyTests(
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call"
        )
        verify.setUp()
        roles: list[str] = []
        builder = subject.build_protected_launch_bundle

        def record_role(**kwargs: Any) -> dict[str, Any]:
            roles.append(kwargs["role"])
            return builder(**kwargs)

        try:
            with patch.object(
                subject, "build_protected_launch_bundle", side_effect=record_role
            ):
                verify_code, verify_result, verify_err = verify.launch_verify()
                os.environ["WAVE_DRIVER_STUB_LOG"] = str(self.log)
                collect = self.directory / "outcome-collect.json"
                os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(collect)
                outcome_code, outcome_result, outcome_err = self.launch_outcome()
            self.assertEqual(
                (0, "ok"), (verify_code, verify_result["status"]), verify_err
            )
            self.assertEqual(
                (0, "ok"), (outcome_code, outcome_result["status"]), outcome_err
            )
            artifacts = []
            for out in (verify.out, self.out):
                inventory = json.loads((out / "inventory.json").read_text())
                launch_context = json.loads((out / "launch-context.json").read_text())
                call = json.loads((out / "dispatch-calls.json").read_text())[0]
                artifacts.append((inventory, launch_context, call))
        finally:
            verify.doCleanups()
            os.environ["WAVE_DRIVER_STUB_LOG"] = str(self.log)
            os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(
                self.directory / "outcome-collect.json"
            )
        self.assertEqual(["verify", "outcome"], roles)
        for inventory, launch_context, call in artifacts:
            canonical = inventory["launch_calls"][0]["parameters"]["model"]
            envelope = launch_context["protected_dispatch"]["envelope"]
            self.assertEqual(canonical, envelope["resolved_model"])
            if "model" in envelope:
                self.assertEqual(canonical, envelope["model"])
            self.assertEqual(canonical, call["arguments"]["model"])

    def test_a_launch_names_only_the_standing_smaller_repairs_of_its_work(self) -> None:
        source, other = "docs/audits/review.md", "docs/audits/other.md"
        row = '| `{}` | narrowed | operator, 2026-12-31: "tak" | {} | {} |\n'
        handoff = (
            "\n## Handoff\n- Source: operator\n- Scope: none\n- State: approved\n"
            "- Evidence: operator\n- Next: none\n"
        )
        files = {
            "docs/audits/operator-decisions-20261231-1000.md": "# Decisions\n\n"
            "## Finding decisions\n\n| Finding | Decision | Confirmed by | Reason | "
            "Revisit when |\n|---|---|---|---|---|\n"
            + row.format(f"{source}#CR-01", "name it", "the setting")
            + row.format(f"{source}#CR-02", "one file", "the others")
            + row.format(f"{other}#CR-09", "a note", "the code"),
            "docs/audits/operator-decisions-20261231-1100.md": "# Restored\n\n"
            "## Triage notes\n\n| Finding | Basket |\n|---|---|\n"
            f"| `{source}#CR-02` | repair |\n",
            "docs/impl-guides/plan.md": "# Guide\n\n## Cards\n\n### IMPL-1: One\n\n"
            f"**Source:** `{source}#CR-01`, `#CR-02`\n\n### IMPL-2: Two\n\n"
            f"**Source:** `{other}#CR-08`\n",
        }
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw).resolve()
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text + handoff, encoding="utf-8")

            def named(**asked: str) -> list[tuple[str, str, str]]:
                field = subject._narrowed_field(root, **asked)
                return [
                    (row["finding"], row["agreed"], row["stays"])
                    for row in field.get("narrowed_scope", {"rows": []})["rows"]
                ]

            identity = base.artifact_layout.identity
            first = (identity(f"{source}#CR-01"), "name it", "the setting")
            self.assertEqual([first], named(guide="docs/impl-guides/plan.md"))
            self.assertEqual([first], named(source=source))
            self.assertEqual(
                [(identity(f"{other}#CR-09"), "a note", "the code")],
                named(source=other),
            )
            self.assertEqual(
                {}, subject._narrowed_field(root, source="docs/audits/x.md")
            )

    def test_both_claude_launches_dispatch_the_pair_their_envelope_admits(
        self,
    ) -> None:
        from tests.claude_model_fixture import write_cache
        from tools import protected_runtime_record

        newest = "claude-opus-5-6"
        extra: dict[str, list[str] | None] = {
            newest: ["low", "medium", "high", "xhigh", "max"]
        }
        verify = LaunchVerifyTests(
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call"
        )
        verify.setUp()
        agreed = patch.object(
            subject, "_narrowed_field", lambda _, **asked: {"narrowed_scope": asked}
        )
        agreed.start()
        self.addCleanup(agreed.stop)
        try:
            write_cache(verify.claude_catalogue, extra=extra)
            for root in (verify.root, self.root):
                limits = root / standing_model.LIMITS
                limits.parent.mkdir(exist_ok=True)
                limits.write_text("Start no app window.\n", encoding="utf-8")
            verify_code, verify_result, verify_err = verify.launch_verify()
            self.assertEqual(
                (0, "ok"), (verify_code, verify_result["status"]), verify_err
            )
            os.environ["WAVE_DRIVER_STUB_LOG"] = str(self.log)
            os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(
                self.directory / "outcome-collect.json"
            )
            write_cache(self.claude_catalogue, extra=extra)
            outcome_code, outcome_result, outcome_err = self.launch_outcome()
            self.assertEqual(
                (0, "ok"), (outcome_code, outcome_result["status"]), outcome_err
            )
            for out, asked in (
                (verify.out, {"guide": GUIDE_PATH}),
                (self.out, {"source": self.SOURCE}),
            ):
                context = json.loads((out / "launch-context.json").read_text())
                envelope = context["protected_dispatch"]["envelope"]
                arguments = json.loads((out / "dispatch-calls.json").read_text())[0][
                    "arguments"
                ]
                pair = (arguments["model"], arguments["effort"])
                self.assertEqual(subject.PROCESS_RULE, envelope["process_rule"])
                self.assertEqual(asked, envelope["narrowed_scope"])
                self.assertEqual(
                    f"{standing_model.LIMITS_RULE}\n\nStart no app window.",
                    envelope["operator_limits"],
                )
                self.assertEqual(
                    (envelope["resolved_model"], envelope["resolved_effort"]), pair
                )
                self.assertEqual(newest, pair[0])
                protected_runtime_record._require_judgment_floor(
                    "claude-code", *pair, context
                )
            # The loop ends on the outcome launch's context and pair.
            with self.assertRaises(protected_runtime_record.ProtectedAdmissionError):
                protected_runtime_record._require_judgment_floor(
                    "claude-code", "claude-opus-5-5", pair[1], context
                )
        finally:
            verify.doCleanups()
            os.environ["WAVE_DRIVER_STUB_LOG"] = str(self.log)
            os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(
                self.directory / "outcome-collect.json"
            )

    def test_both_protected_payloads_dry_run_their_publication_gate(self) -> None:
        # G-399 (v147 CR-01): each protected report owner's generated envelope —
        # the payload's dispatch section — names its publication instruction and
        # a scratch directory that exists, outside the target checkout.
        verify = LaunchVerifyTests(
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call"
        )
        verify.setUp()
        try:
            verify_code, verify_result, verify_err = verify.launch_verify()
            verify_envelope = verify.envelope()
        finally:
            verify.doCleanups()
            os.environ["WAVE_DRIVER_STUB_LOG"] = str(self.log)
            os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(
                self.directory / "outcome-collect.json"
            )
        outcome_code, outcome_result, outcome_err = self.launch_outcome()
        context = json.loads((self.out / "launch-context.json").read_text())
        outcome_envelope = context["protected_dispatch"]["envelope"]
        scratch = Path(outcome_envelope["outcome_scratch"]).resolve()
        self.assertEqual(
            (
                (verify_code, verify_result["status"]),
                (outcome_code, outcome_result["status"]),
                verify_envelope["publication"],
                outcome_envelope["publication"],
                scratch,
                scratch.is_dir(),
                scratch.is_relative_to(self.root.resolve()),
            ),
            (
                (0, "ok"),
                (0, "ok"),
                subject.VERIFY_PUBLICATION,
                subject.OUTCOME_PUBLICATION,
                (self.out / "outcome").resolve(),
                True,
                False,
            ),
            (verify_err, outcome_err),
        )

    def test_both_claude_protected_launches_read_on_demand_and_return_a_draft_path(
        self,
    ) -> None:
        # v156 CR-01: a Claude verifier or outcome owner is dispatched with the
        # on-demand original reads and its own read-source call, and returns the
        # draft it leaves in its scratch directory by path, never inline.
        verify = LaunchVerifyTests(
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call"
        )
        verify.setUp()
        try:
            verify_code, verify_result, verify_err = verify.launch_verify()
            verify_context = json.loads(
                (verify.out / "launch-context.json").read_text()
            )
            verify_out = verify.out
        finally:
            verify.doCleanups()
            os.environ["WAVE_DRIVER_STUB_LOG"] = str(self.log)
            os.environ["WAVE_DRIVER_STUB_COLLECT_OUT"] = str(
                self.directory / "outcome-collect.json"
            )
        outcome_code, outcome_result, outcome_err = self.launch_outcome()
        outcome_context = json.loads((self.out / "launch-context.json").read_text())
        readings = []
        for context, out, scratch, result in (
            (verify_context, verify_out, "verifier", verify_result),
            (outcome_context, self.out, "outcome", outcome_result),
        ):
            request = context["protected_dispatch"]
            argv = shlex.split(request["envelope"]["read_source_command"])
            real = os.path.realpath
            readings.append(
                (
                    request["schema"],
                    Path(argv[1]).parts[-2:],
                    [*argv[2:4], real(argv[4]), argv[5], real(argv[6])],
                    real(request["envelope"]["report_draft"]),
                    real(result["launch"]["report_draft"]),
                )
            )
            expected_draft = real(out / scratch / subject.REPORT_DRAFT_NAME)
            self.assertEqual(
                (
                    context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA,
                    ("tools", "context_packet.py"),
                    [
                        "read-source",
                        "--context",
                        real(out / "launch-context.json"),
                        "--payload-binding",
                        real(out / "binding.json"),
                    ],
                    expected_draft,
                    expected_draft,
                ),
                readings[-1],
                (verify_err, outcome_err),
            )
        self.assertEqual((0, 0), (verify_code, outcome_code))

    def test_a_codex_outcome_launch_keeps_the_full_read_request(self) -> None:
        # v156 CR-01: the Codex transport keeps v1, as the terminal owner's does.
        catalogue = self.directory / "codex-catalogue-v1.json"
        catalogue.write_text(
            json.dumps(
                {
                    "runtime": {"version": "codex-cli 0.157.1"},
                    "data": [
                        {
                            "model": "gpt-6.3-astra",
                            "supportedReasoningEfforts": [{"reasoningEffort": "high"}],
                        }
                    ],
                    "nextCursor": None,
                }
            ),
            encoding="utf-8",
        )
        code, result, err = self.launch_outcome(
            "--runtime",
            "codex",
            "--codex-catalogue",
            str(catalogue),
            model="gpt-6.3-astra",
            effort="high",
        )
        request = json.loads((self.out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]
        self.assertEqual(
            (0, "ok", context_packet.PROTECTED_REQUEST_SCHEMA, False),
            (
                code,
                result["status"],
                request["schema"],
                "read_source_command" in request["envelope"],
            ),
            err,
        )

    def test_launch_outcome_codex_assembles_protected_app_server_dispatch(self) -> None:
        catalogue = self.directory / "codex-catalogue.json"
        catalogue.write_text(
            json.dumps(
                {
                    "runtime": {"version": "codex-cli 0.157.1"},
                    "data": [
                        {
                            "model": "gpt-6.3-astra",
                            "supportedReasoningEfforts": [{"reasoningEffort": "high"}],
                        }
                    ],
                    "nextCursor": None,
                }
            ),
            encoding="utf-8",
        )
        code, result, err = self.launch_outcome(
            "--runtime",
            "codex",
            "--codex-catalogue",
            str(catalogue),
            model="gpt-6.3-astra",
            effort="high",
        )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        context = json.loads((self.out / "launch-context.json").read_text())
        self.assertEqual(
            ("verification", "codex", "codex"),
            (
                context["task_class"],
                context["orchestrator_runtime"],
                context["execution_runtime"],
            ),
        )
        envelope = context["protected_dispatch"]["envelope"]
        self.assertEqual(
            ("outcome measurement", "final"),
            (envelope["task_class"], envelope["authority"]),
        )
        calls = json.loads((self.out / "dispatch-calls.json").read_text())
        self.assertEqual(1, len(calls))
        call = calls[0]
        self.assertEqual(
            ("codex", "app-server", str(catalogue)),
            (call["runtime"], call["transport"], call["catalogue"]),
        )
        self.assertFalse((self.out / subject.OUTCOME_SCRIPT_NAME).exists())
        self.assertEqual(set(result["launch"]), set(result["launch"]) - {"workflow"})
        argv = call["argv"]
        self.assertTrue(any(path.endswith("tools/codex_thread.py") for path in argv))
        self.assertEqual("7200", argv[argv.index("--timeout") + 1])
        for flag, value in (
            ("--task-class", "verification"),
            ("--cd", str(self.target.resolve())),
            ("--launch-context", str((self.out / "launch-context.json").resolve())),
            ("--orchestrator-runtime", "codex"),
            ("--prompt-file", str((self.out / "prompt.txt").resolve())),
            ("--payload-binding", str((self.out / "binding.json").resolve())),
        ):
            self.assertEqual(value, argv[argv.index(flag) + 1])

    def test_launch_outcome_codex_requires_a_finite_positive_timeout(self) -> None:
        for timeout in (None, 0, -1, float("nan")):
            with self.subTest(timeout=timeout):
                code, _result, err = self.launch_outcome(
                    "--runtime",
                    "codex",
                    timeout=timeout,
                )
                self.assertNotEqual(0, code)
                self.assertIn("--timeout", err)

    def test_launch_outcome_codex_passes_the_real_protected_preflight(self) -> None:
        runtime_record = self.toolkit / "tools" / "protected_runtime_record.py"
        runtime_record.unlink()
        runtime_record.symlink_to(ROOT / "tools" / "protected_runtime_record.py")
        catalogue = self.directory / "codex-catalogue-real-preflight.json"
        catalogue.write_text(
            json.dumps(
                {
                    "runtime": {"version": "codex-cli 0.157.1"},
                    "data": [
                        {
                            "model": "gpt-6.3-astra",
                            "supportedReasoningEfforts": [{"reasoningEffort": "high"}],
                        }
                    ],
                    "nextCursor": None,
                }
            ),
            encoding="utf-8",
        )

        code, result, err = self.launch_outcome(
            "--runtime",
            "codex",
            "--codex-catalogue",
            str(catalogue),
            model="gpt-6.3-astra",
            effort="high",
        )

        preflight_result = (
            (self.out / "preflight-launch.json").read_text()
            if (self.out / "preflight-launch.json").is_file()
            else "preflight result file is missing"
        )
        inventory_result = (self.out / "inventory.json").read_text()
        self.assertEqual(
            (0, "ok"),
            (code, result["status"]),
            (result, err, preflight_result, inventory_result),
        )
        self.assertEqual(
            ["skipped", *("ok" for _ in result["steps"][1:])],
            [step["status"] for step in result["steps"]],
        )
        preflight = next(
            step for step in result["steps"] if step["step"] == "preflight"
        )
        self.assertEqual("ok", preflight["status"])
        self.assertEqual(
            "ready",
            json.loads(Path(preflight["log"] + ".out").read_text())["status"],
        )
        calls = json.loads((self.out / "dispatch-calls.json").read_text())
        self.assertEqual(1, len(calls))
        self.assertEqual(
            [
                "accepted_model",
                "accepted_effort",
                "no_history_run_id",
                "admitted_writer_owners",
                "writer_terminal_evidence",
            ],
            json.loads((self.out / "inventory.json").read_text())["launch_calls"][0][
                "proves"
            ],
        )
        self.assertEqual("codex", calls[0]["runtime"])
        self.assertEqual(
            ("verification", "outcome measurement"),
            (
                json.loads((self.out / "launch-context.json").read_text())[
                    "task_class"
                ],
                json.loads((self.out / "launch-context.json").read_text())[
                    "protected_dispatch"
                ]["envelope"]["task_class"],
            ),
        )

    def test_unavailable_codex_outcome_pair_refuses_before_artifacts(self) -> None:
        catalogue = self.directory / "codex-catalogue.json"
        catalogue.write_text(
            json.dumps(
                {
                    "runtime": {"version": "codex-cli 0.157.1"},
                    "data": [{"model": "gpt-6-sol", "supportedReasoningEfforts": []}],
                    "nextCursor": None,
                }
            ),
            encoding="utf-8",
        )
        code, result, err = self.launch_outcome(
            "--runtime",
            "codex",
            "--codex-catalogue",
            str(catalogue),
            model="gpt-6.3-astra",
            effort="high",
        )
        self.assertEqual(2, code)
        self.assertIn("WAVE_DRIVER_OUTCOME:", err)
        self.assertFalse(self.out.exists())

    def test_verified_wave_without_a_writer_capture_refuses_before_admitted_state(
        self,
    ) -> None:
        round_evidence_stub = self.toolkit / "tools" / "round_evidence.py"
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
        code, result, err = self.launch_outcome(
            "--records-root",
            str(self.records_root),
            include_default_capture=False,
        )
        self.assertNotEqual(0, code, (result, err))
        self.assertIsNone(result["failed_step"], result)
        self.assertEqual([], result["steps"])
        self.assertIn("--collection", result["refusal"])

    def write_ledger(
        self, target_subset: str = "none", *, iterations: tuple[int, ...] = (0,)
    ) -> None:
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        rows = "".join(
            f"| {iteration} | {target_subset if iteration == iterations[-1] else 'none'} | `{'a' * 64}` · 0 |\n"
            for iteration in iterations
        )
        self.ledger.write_text(
            "| Iter | exact target subset | O(n) digest + cardinality |\n"
            "|---|---|---|\n" + rows,
            encoding="utf-8",
        )
        git(self.root, "add", "--", str(self.ledger.relative_to(self.root)))
        git(self.root, "commit", "--quiet", "--message", "record outcome observation")
        self.head = git(self.root, "rev-parse", "HEAD")

    def test_launch_outcome_inventory_passes_the_real_protected_preflight(self) -> None:
        code, result, err = self.launch_outcome()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))

        preflight = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/protected_runtime_record.py"),
                "--preflight",
                str(self.out / "inventory.json"),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, preflight.returncode, preflight.stderr)
        self.assertEqual("ready", json.loads(preflight.stdout)["status"])

    def test_outcome_plan_and_standalone_launch_write_the_protected_closing_context(
        self,
    ) -> None:
        self.assertEqual(
            (
                "observation",
                "capture",
                "collect",
                "merge",
                "launch-preconditions",
                "admitted-state",
                "preflight",
                "launch-context",
                "payload",
                "dispatch-calls",
            ),
            outcome_launch_plan(),
        )
        code, result, err = self.launch_outcome()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(
            ["collect"],
            [step["step"] for step in result["steps"] if step["step"] == "collect"],
        )
        self.assertEqual(
            list(outcome_launch_plan()),
            [step["step"] for step in result["steps"]],
        )
        self.assertEqual("skipped", result["steps"][0]["status"])
        self.assertEqual("standalone guide", result["steps"][0]["skip_reason"])
        inventory = json.loads((self.out / "inventory.json").read_text())
        context = inventory["execution_context"]
        self.assertEqual("outcome measurement", context["task_class"])
        self.assertEqual("closing", context["invocation_mode"])
        self.assertEqual("Outcome", context["phase"])
        self.assertEqual("verification", context["provenance"])
        self.assertEqual("standard", context["reasoning_tier"])
        launch_context = json.loads((self.out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]
        self.assertEqual(
            f"/outcome-review {self.SOURCE} {self.VERIFICATION}",
            launch_context["instruction"],
        )
        self.assertEqual(
            [self.SOURCE, self.VERIFICATION, GUIDE_PATH], launch_context["source_paths"]
        )
        self.assertEqual("Outcome", launch_context["envelope"]["phase"])
        call = json.loads((self.out / "dispatch-calls.json").read_text())[0]
        self.assertEqual("Outcome", call["arguments"]["phase"])
        self.assertEqual("verification", call["provenance"])

    def test_launch_outcome_collects_each_verified_wave_with_real_collect(self) -> None:
        wave_one_base = self.head
        first = self.capture_wave_writer(
            agent="Agent 1",
            position=1,
            base=wave_one_base,
            owned_path="src/a.py",
        )
        wave_two_base = git(self.root, "rev-parse", "HEAD")
        second = self.capture_wave_writer(
            agent="Agent 3",
            position=3,
            base=wave_two_base,
            owned_path="src/c.py",
        )
        verification = self.root / self.VERIFICATION
        text = verification.read_text(encoding="utf-8")
        first_row = f"| `{GUIDE_PATH}#IMPL-1` | verified | independently read |\n"
        self.assertEqual(1, text.count(first_row))
        verification.write_text(
            text.replace(
                first_row,
                first_row
                + f"| `{GUIDE_PATH}#IMPL-3` | verified | independently read |\n",
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--", self.VERIFICATION)
        git(self.root, "commit", "--quiet", "--message", "verify two waves")
        self.head = git(self.root, "rev-parse", "HEAD")

        round_evidence_stub = self.toolkit / "tools" / "round_evidence.py"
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
        code, result, err = self.launch_outcome(
            "--capture",
            str(first),
            "--capture",
            str(second),
        )

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        collects = [step for step in result["steps"] if step["step"] == "collect"]
        self.assertEqual(2, len(collects))
        self.assertTrue(all(step["status"] == "ok" for step in collects))
        collect_calls = [step["argv"] for step in collects]
        arguments = collect_calls
        self.assertEqual(
            [("1", "IMPL-1"), ("2", "IMPL-3")],
            [
                (
                    argv[argv.index("--wave") + 1],
                    argv[argv.index("--cards") + 1],
                )
                for argv in arguments
            ],
        )
        self.assertEqual(
            "ok",
            next(step["status"] for step in result["steps"] if step["step"] == "merge"),
        )
        context = json.loads((self.out / "launch-context.json").read_text())
        self.assertEqual(
            "final", context["protected_dispatch"]["envelope"]["authority"]
        )

    def test_observation_requires_continuous_rows_and_an_empty_latest_target_subset_before_output(
        self,
    ) -> None:
        self.write_ledger(f"`{self.SOURCE}#OP-01`")
        code, result, err = self.launch_outcome("--ledger", str(self.ledger))
        self.assertEqual(2, code)
        self.assertIn("latest O(0) has a non-empty exact target subset", err)
        self.assertFalse(self.out.exists())

        self.ledger.unlink()
        self.write_ledger(iterations=(0, 2))
        code, result, err = self.launch_outcome("--ledger", str(self.ledger))
        self.assertEqual(2, code)
        self.assertIn("continuous O(0)..O(n)", err)
        self.assertFalse(self.out.exists())

        self.ledger.write_text(
            "| Iter | exact target subset | O(n) digest + cardinality |\n"
            "|---|---|---|\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", str(self.ledger.relative_to(self.root)))
        git(self.root, "commit", "--quiet", "--message", "empty outcome ledger")
        self.head = git(self.root, "rev-parse", "HEAD")
        code, _result, err = self.launch_outcome("--ledger", str(self.ledger))
        self.assertEqual(2, code)
        self.assertIn("continuous O(0)..O(n)", err)
        self.assertFalse(self.out.exists())

        uncommitted_ledger = self.root / "uncommitted-outcome-ledger.md"
        uncommitted_ledger.write_text(
            "| Iter | exact target subset | O(n) digest + cardinality |\n"
            "|---|---|---|\n| 0 | none | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` · 0 |\n",
            encoding="utf-8",
        )
        code, _result, err = self.launch_outcome("--ledger", str(uncommitted_ledger))
        self.assertEqual(2, code)
        self.assertIn("has no committed history", err)
        self.assertFalse(self.out.exists())

    def test_a_committed_empty_observation_is_admitted(self) -> None:
        self.write_ledger()
        code, result, err = self.launch_outcome("--ledger", str(self.ledger))
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual("ok", result["steps"][0]["status"])
        observation = json.loads((self.out / "01-observation.out").read_text())
        self.assertEqual(0, observation["iteration"])

    def test_budget_approvals_reach_every_reading_of_a_closing_launch(self) -> None:
        self.write_ledger()
        accounting = self.directory / "accounting.json"
        accounting.write_text(
            json.dumps({"schema": "outcome-entering-ref-accounting-v1", "rows": []}),
            encoding="utf-8",
        )
        approvals = [
            "docs/audits/operator-decisions-b.md",
            "docs/cycle-state/a-decisions.md",
        ]
        for given in (approvals, []):
            flags = [part for path in given for part in ("--budget-amendment", path)]
            with (
                self.subTest(given=given),
                patch.object(
                    subject,
                    "_validate_outcome_observation",
                    wraps=subject._validate_outcome_observation,
                ) as reading,
            ):
                shutil.rmtree(self.out, ignore_errors=True)
                code, result, err = self.launch_outcome(
                    "--ledger",
                    str(self.ledger),
                    "--outcome-accounting",
                    str(accounting),
                    *flags,
                )
                self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
                self.assertTrue(reading.call_args_list)
                for call in reading.call_args_list:
                    self.assertEqual(given, list(call.kwargs["budget_amendments"]))


class LaunchOutcomeDefaultTargetTests(unittest.TestCase):
    def fixture(self) -> LaunchOutcomeTests:
        case = LaunchOutcomeTests("test_a_committed_empty_observation_is_admitted")
        case.setUp()
        self.addCleanup(case.doCleanups)
        return case

    def default_target(self, case: LaunchOutcomeTests) -> Path:
        return subject.default_outcome_target(case.root, case.out)

    def clone_target(self, case: LaunchOutcomeTests, target: Path) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        git(
            case.root, "clone", "--shared", "--no-checkout", str(case.root), str(target)
        )
        git(target, "checkout", "--quiet", "--detach", case.head)

    def test_an_omitted_target_is_provisioned_and_binds_the_envelope_cwd(
        self,
    ) -> None:
        case = self.fixture()
        target = self.default_target(case)

        code, result, err = case.launch_outcome(include_target=False)

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertTrue(target.is_dir())
        self.assertEqual(case.head, git(target, "rev-parse", "HEAD"))
        self.assertEqual("", git(target, "status", "--porcelain"))
        context = json.loads((case.out / "launch-context.json").read_text())
        self.assertEqual(
            str(target),
            context["protected_dispatch"]["envelope"]["canonical_cwd"],
        )

    def test_a_named_target_that_does_not_exist_is_provisioned(self) -> None:
        case = self.fixture()
        case.target.rmdir()

        code, result, err = case.launch_outcome()

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(case.head, git(case.target, "rev-parse", "HEAD"))
        self.assertEqual("", git(case.target, "status", "--porcelain"))

    def test_an_existing_clean_target_at_head_is_reused(self) -> None:
        case = self.fixture()
        target = self.default_target(case)
        self.clone_target(case, target)
        inode = target.stat().st_ino

        code, result, err = case.launch_outcome(include_target=False)

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(inode, target.stat().st_ino)
        self.assertEqual(case.head, git(target, "rev-parse", "HEAD"))

    def test_an_empty_default_target_is_filled(self) -> None:
        case = self.fixture()
        target = self.default_target(case)
        target.mkdir(parents=True)

        code, result, err = case.launch_outcome(include_target=False)

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(case.head, git(target, "rev-parse", "HEAD"))
        self.assertEqual("", git(target, "status", "--porcelain"))

    def test_dirty_and_foreign_default_targets_refuse_with_a_next_step(self) -> None:
        for kind in ("dirty", "foreign"):
            with self.subTest(kind=kind):
                case = self.fixture()
                target = self.default_target(case)
                if kind == "dirty":
                    self.clone_target(case, target)
                    (target / "dirty.txt").write_text("dirty\n", encoding="utf-8")
                else:
                    target.mkdir(parents=True)
                    (target / "foreign.txt").write_text("foreign\n", encoding="utf-8")

                code, _result, err = case.launch_outcome(include_target=False)

                self.assertNotEqual(0, code)
                self.assertIn("--target", err)
                self.assertIn("Next: ", err)

    def test_codex_uses_the_default_target_for_cd_and_request_root(self) -> None:
        case = self.fixture()
        catalogue = case.directory / "codex-catalogue.json"
        catalogue.write_text(
            json.dumps(
                {
                    "runtime": {"version": "codex-cli 0.157.1"},
                    "data": [
                        {
                            "model": "gpt-6.3-astra",
                            "supportedReasoningEfforts": [{"reasoningEffort": "high"}],
                        }
                    ],
                    "nextCursor": None,
                }
            ),
            encoding="utf-8",
        )
        target = self.default_target(case)
        with patch.object(
            subject,
            "build_protected_launch_bundle",
            wraps=subject.build_protected_launch_bundle,
        ) as build_bundle:
            code, result, err = case.launch_outcome(
                "--runtime",
                "codex",
                "--codex-catalogue",
                str(catalogue),
                model="gpt-6.3-astra",
                effort="high",
                include_target=False,
            )

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        argv = json.loads((case.out / "dispatch-calls.json").read_text())[0]["argv"]
        self.assertEqual(str(target), argv[argv.index("--cd") + 1])
        self.assertEqual(target, build_bundle.call_args.kwargs["root"])

    def test_an_explicit_target_is_passed_through_without_provisioning(self) -> None:
        case = self.fixture()
        case.target.rmdir()
        self.clone_target(case, case.target)
        git_dir_inode = (case.target / ".git").stat().st_ino

        code, result, err = case.launch_outcome()

        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assertEqual(git_dir_inode, (case.target / ".git").stat().st_ino)
        self.assertEqual(case.head, git(case.target, "rev-parse", "HEAD"))
        self.assertEqual("", git(case.target, "status", "--porcelain"))
        context = json.loads((case.out / "launch-context.json").read_text())
        self.assertEqual(
            str(case.target.resolve()),
            context["protected_dispatch"]["envelope"]["canonical_cwd"],
        )


class DelegatedAndSiblingCloseTests(base.StubToolkitFixture):
    def setUp(self) -> None:
        super().setUp()
        self.run_dir = self.records_root / "run-1"

    def load_launch(self, run_id: str = "run-1") -> dict[str, Any]:
        path = self.records_root / run_id / "launch-input.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def save_launch(self, run_id: str, launch: dict[str, Any]) -> None:
        path = self.records_root / run_id / "launch-input.json"
        path.write_text(json.dumps(launch, indent=2) + "\n", encoding="utf-8")

    def delegated_receipts(
        self,
        commits: dict[str, list[str]],
        refusals: tuple[dict[str, Any], ...] = (),
    ) -> Any:
        from tools.workflow_codex import CloseReceipts

        result = CloseReceipts()
        result.extend(
            {
                "workstream": agent,
                "commits": [{"commit": commit, "card": "IMPL-1"} for commit in heads],
            }
            for agent, heads in commits.items()
        )
        result.refusals.extend(refusals)
        return result

    def admissions(self, by_run: dict[str, Any]) -> Any:
        from tools.workflow_codex import CloseReceipts

        def admitted(launch: dict[str, Any]) -> Any:
            delegated = [
                agent
                for agent in launch.get("agents", [])
                if agent.get("workflow_executor")
            ]
            if not delegated:
                return CloseReceipts()
            run_id = Path(delegated[0]["record"]).parents[1].name
            return by_run[run_id]

        return patch("tools.workflow_codex.close_receipts", side_effect=admitted)

    def commit_in_worktree(
        self, worktree: Path, path: str, contents: str, message: str
    ) -> str:
        target = worktree / path
        target.write_text(contents, encoding="utf-8")
        git(worktree, "add", "--", path)
        git(worktree, "commit", "--quiet", "--message", message)
        return git(worktree, "rev-parse", "HEAD")

    def delegate_agent(
        self, launch: dict[str, Any], agent_name: str, run_id: str = "run-1"
    ) -> dict[str, Any]:
        agent = next(row for row in launch["agents"] if row["name"] == agent_name)
        run_dir = self.records_root / run_id
        agent["workflow_executor"] = str(run_dir / f"codex-{agent_name}.launch.json")
        agent["record"] = str(run_dir / "records" / f"{agent_name}.jsonl")
        Path(agent["workflow_executor"]).write_text(
            json.dumps({"worktree": agent["worktree"]}), encoding="utf-8"
        )
        return agent

    def close_inputs(self, **changes: Any) -> Any:
        skip = tuple(
            f"{name}=fixture omits {name}"
            for name in subject.CLOSE_STEPS
            if name != "integrate"
        )
        return subject.CloseInputs(skip_declarations=skip, **changes)

    def add_sibling_run(
        self,
        run_id: str,
        *,
        agent_name: str,
        card: str,
        worktree_name: str,
        commits: tuple[tuple[str, str], ...] = (),
    ) -> tuple[dict[str, Any], list[str]]:
        run_dir = self.records_root / run_id
        (run_dir / "records").mkdir(parents=True)
        reservation = f"docs/cycle-state/{run_id}-reservation.md"
        reservation_path = self.root / reservation
        reservation_path.parent.mkdir(parents=True, exist_ok=True)
        reservation_path.write_text(f"# {run_id} reservation\n", encoding="utf-8")
        git(self.root, "add", "--", reservation)
        git(self.root, "commit", "--quiet", "--message", f"{run_id} reservation")
        sibling_base = git(self.root, "rev-parse", "HEAD")
        worktree = run_dir / "worktrees" / worktree_name
        worktree.parent.mkdir(parents=True)
        git(
            self.root,
            "worktree",
            "add",
            "--quiet",
            "--detach",
            str(worktree),
            sibling_base,
        )
        heads = [
            self.commit_in_worktree(
                worktree, path, contents, f"{card} delegated {index}"
            )
            for index, (path, contents) in enumerate(commits, start=1)
        ]
        spec = run_dir / f"codex-{worktree_name}.launch.json"
        spec.write_text(json.dumps({"worktree": str(worktree)}), encoding="utf-8")
        record = run_dir / "records" / f"{worktree_name}.jsonl"
        tier_resolution = run_dir / "tier-resolution.json"
        tier_resolution.write_text("{}\n", encoding="utf-8")
        calls = run_dir / "calls.json"
        agent = {
            "name": agent_name,
            "agent": agent_name,
            "cards": [card],
            "worktree": str(worktree),
            "workflow_executor": str(spec),
            "record": str(record),
        }
        calls.write_text(json.dumps([agent]), encoding="utf-8")
        launch = {
            "guide": GUIDE_PATH,
            "wave": 1,
            "base": sibling_base,
            "cards": [card],
            "agents": [agent],
            "calls": str(calls),
            "tier_resolution": str(tier_resolution),
        }
        self.save_launch(run_id, launch)
        return launch, heads

    def test_close_integrates_delegated_head_once_after_declared_writers(self) -> None:
        launch = self.load_launch()
        agent = self.delegate_agent(launch, "Agent 1")
        delegated = Path(agent["worktree"])
        first = self.commit_in_worktree(
            delegated, "src/a.py", "first\n", "first delegated"
        )
        last = self.commit_in_worktree(
            delegated, "src/c.py", "last\n", "last delegated"
        )
        self.save_launch("run-1", launch)
        native = self.commit_in_worktree(
            self.run_dir / "worktrees" / "B", "src/b.py", "native\n", "native writer"
        )
        receipts = self.delegated_receipts({"Agent 1": [first, last]})

        with self.admissions({"run-1": receipts}):
            result = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=self.close_inputs(writers=(native, last)),
                toolkit=self.toolkit,
            )

        self.assertEqual("ok", result["status"], result)
        integrate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        parsed = round_close._parser().parse_args(integrate)
        self.assertEqual([native, first, last], parsed.writers)
        self.assertEqual(len(parsed.writers), len(set(parsed.writers)))

    def test_close_without_a_writer_integrates_every_admitted_commit(self) -> None:
        launch = self.load_launch()
        agent = self.delegate_agent(launch, "Agent 1")
        worktree = Path(agent["worktree"])
        first = self.commit_in_worktree(worktree, "src/a.py", "first\n", "first")
        last = self.commit_in_worktree(worktree, "src/c.py", "last\n", "last")
        self.save_launch("run-1", launch)

        with self.admissions(
            {"run-1": self.delegated_receipts({"Agent 1": [first, last]})}
        ):
            result = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=self.close_inputs(),
                toolkit=self.toolkit,
            )

        self.assertEqual("ok", result["status"], result)
        integrate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        parsed = round_close._parser().parse_args(integrate)
        self.assertEqual([first, last], parsed.writers)

    def test_close_persists_partial_admission_and_integrates_only_accepted_receipts(
        self,
    ) -> None:
        launch = self.load_launch()
        accepted = self.delegate_agent(launch, "Agent 1")
        self.delegate_agent(launch, "Agent 2")
        first = self.commit_in_worktree(
            Path(accepted["worktree"]), "src/a.py", "accepted\n", "accepted"
        )
        self.save_launch("run-1", launch)
        receipts = self.delegated_receipts(
            {"Agent 1": [first]},
            (
                {
                    "workstream": "Agent 2",
                    "cards": ["IMPL-2"],
                    "reason": "fixture refusal",
                },
            ),
        )

        with self.admissions({"run-1": receipts}):
            result = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=self.close_inputs(),
                toolkit=self.toolkit,
            )

        self.assertEqual("partial", result["status"], result)
        self.assertEqual(
            {
                "status": "partial",
                "admitted_workstreams": ["Agent 1"],
                "refusals": [
                    {
                        "workstream": "Agent 2",
                        "cards": ["IMPL-2"],
                        "reason": "fixture refusal",
                    }
                ],
            },
            result["delegated_admission"],
        )
        saved = json.loads((self.run_dir / "close.json").read_text(encoding="utf-8"))
        self.assertEqual("partial", saved["partial_result"]["status"])
        self.assertEqual(
            "fixture refusal", saved["partial_result"]["refusals"][0]["reason"]
        )
        integrate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        self.assertEqual([first], round_close._parser().parse_args(integrate).writers)

    def test_wholly_refused_workstream_is_not_selected_for_collect(self) -> None:
        guide_path = self.root / GUIDE_PATH
        guide_text = guide_path.read_text(encoding="utf-8")
        guide_text = guide_text.replace(
            "— IMPL-1 — files: `src/a.py` — complexity: S",
            "— IMPL-1, IMPL-2 — files: `src/a.py`, `src/b.py` — complexity: S",
        )
        guide_text = guide_text.replace(
            "— IMPL-2 — files: `src/b.py` — complexity: S",
            "— IMPL-3 — files: `src/c.py` — complexity: S",
        )
        guide_text = guide_text.replace(
            "### IMPL-3: The next wave's card", "### IMPL-3: The second agent's card"
        ).replace("**Wave:** 2", "**Wave:** 1")
        guide_path.write_text(guide_text, encoding="utf-8")
        git(self.root, "add", "--", GUIDE_PATH)
        git(self.root, "commit", "--quiet", "--message", "refused workstream fixture")
        self.base = git(self.root, "rev-parse", "HEAD")

        launch = self.load_launch()
        launch["base"] = self.base
        worktrees = {}
        for name, cards, directory in (
            ("Agent 1", ["IMPL-1", "IMPL-2"], "refused-A"),
            ("Agent 2", ["IMPL-3"], "admitted-B"),
        ):
            agent = next(row for row in launch["agents"] if row["name"] == name)
            worktree = self.run_dir / "worktrees" / directory
            git(
                self.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(worktree),
                self.base,
            )
            agent["cards"] = cards
            agent["worktree"] = str(worktree)
            worktrees[name] = worktree

        self.commit_in_worktree(
            worktrees["Agent 1"], "src/a.py", "refused A\n", "refused IMPL-1"
        )
        self.commit_in_worktree(
            worktrees["Agent 1"], "src/b.py", "refused B\n", "refused IMPL-2"
        )
        admitted = self.commit_in_worktree(
            worktrees["Agent 2"], "src/c.py", "admitted\n", "admitted IMPL-3"
        )
        for name in ("Agent 1", "Agent 2"):
            self.delegate_agent(launch, name)
        self.save_launch("run-1", launch)

        captures = []
        for name, worktree in worktrees.items():
            position = name.rsplit(" ", 1)[1]
            record = self.directory / f"{name.replace(' ', '-')}-refused.jsonl"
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
            capture = round_evidence.capture(
                worktree,
                self.base,
                agent=name,
                runtime="codex",
                record=record,
            )
            path = self.directory / f"{name.replace(' ', '-')}-refused-capture.json"
            path.write_text(json.dumps(capture), encoding="utf-8")
            captures.append(path)

        receipts = self.delegated_receipts(
            {"Agent 2": [admitted]},
            (
                {
                    "workstream": "Agent 1",
                    "cards": ["IMPL-1", "IMPL-2"],
                    "reason": "DELEGATED_REMEASUREMENT_REQUIRED: corpus sweep failed at the final commit",
                },
            ),
        )
        next(row for row in receipts if row["workstream"] == "Agent 2")["commits"][0][
            "card"
        ] = "IMPL-3"
        inputs = subject.CloseInputs(
            captures=tuple(captures),
            skip_declarations=tuple(
                f"{name}=fixture omits {name}"
                for name in subject.CLOSE_STEPS
                if name not in {"integrate", "collect"}
            ),
        )

        with self.admissions({"run-1": receipts}):
            result = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=inputs,
                toolkit=ROOT,
            )

        self.assertEqual("partial", result["status"], result)
        self.assertEqual(
            ["IMPL-1", "IMPL-2"], result["delegated_admission"]["refusals"][0]["cards"]
        )
        collect = next(step for step in result["steps"] if step["step"] == "collect")
        self.assertEqual("ok", collect["status"], collect)
        capture_args = [
            collect["argv"][index + 1]
            for index, value in enumerate(collect["argv"][:-1])
            if value == "--capture"
        ]
        self.assertNotIn(str(captures[0]), capture_args)
        self.assertIn(str(captures[1]), capture_args)
        collection = json.loads((self.run_dir / "collect.json").read_text())
        manifest_cards = {
            worker["agent"]: set(worker["cards"])
            for worker in collection["manifest"]["workers"]
            if worker.get("agent")
        }
        self.assertIsNone(manifest_cards.get("Agent 1"), collection)
        self.assertEqual({"IMPL-3"}, manifest_cards.get("Agent 2"), collection)
        self.assertEqual([], list(self.run_dir.rglob("*.admitted.json")))

        operator_code = self.root / "src" / "orchestrator.py"
        operator_code.write_text("VALUE = 'integrator'\n", encoding="utf-8")
        git(self.root, "add", "--", "src/orchestrator.py")
        git(self.root, "commit", "--quiet", "--message", "orchestrator code")
        with self.admissions({"run-1": receipts}):
            unowned = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=inputs,
                toolkit=ROOT,
            )
        self.assertEqual("failed", unowned["status"], unowned)
        unowned_collect = next(
            step for step in unowned["steps"] if step["step"] == "collect"
        )
        self.assertEqual("failed", unowned_collect["status"], unowned_collect)
        detail = unowned_collect["detail"]
        tail = tailed("", round_evidence.ROUTE_COLLECT_INTEGRATION)
        self.assertEqual(tail, detail[-len(tail) :])
        prefix, owner, middle, path, close = detail[: -len(tail)].split("'")
        self.assertEqual(
            (
                "round evidence blocked: writer ",
                "orchestrator:integration-w1-",
                " changed outside guide ownership: [",
                "src/orchestrator.py",
                "]",
            ),
            (prefix, owner[: len("orchestrator:integration-w1-")], middle, path, close),
        )

        lifecycle = self.root / "docs/impl-guides" / "between-waves.md"
        lifecycle.parent.mkdir(parents=True, exist_ok=True)
        lifecycle.write_text(
            "# Lifecycle report\n\n## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/fixture-impl-guide-20260907-1400.md#IMPL-1` "
            "| implemented | lifecycle update |\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", "docs/impl-guides/between-waves.md")
        git(self.root, "commit", "--quiet", "--message", "lifecycle update")
        repaired_inputs = subject.CloseInputs(
            captures=tuple(captures),
            integration_paths=("src/orchestrator.py",),
            integration_repairs=("src/orchestrator.py=approved fixture repair",),
            skip_declarations=inputs.skip_declarations,
        )
        with self.admissions({"run-1": receipts}):
            rerun = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=repaired_inputs,
                toolkit=ROOT,
            )

        self.assertEqual("partial", rerun["status"], rerun)
        rerun_collect = next(
            step for step in rerun["steps"] if step["step"] == "collect"
        )
        self.assertEqual("ok", rerun_collect["status"], rerun_collect)
        integration_capture = self.run_dir / "capture-integration.json"
        capture = json.loads(integration_capture.read_text(encoding="utf-8"))
        self.assertEqual(self.base, capture["expected_base"])
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), capture["observed_head"])
        owners = [
            worker["owner"]
            for worker in json.loads(
                (self.run_dir / "collect.json").read_text(encoding="utf-8")
            )["manifest"]["workers"]
            if worker.get("role") == "integration"
        ]
        self.assertEqual(1, len(owners))
        self.assertEqual(1, len(set(owners)))
        collection = json.loads((self.run_dir / "collect.json").read_text())
        manifest_cards = {
            worker["agent"]: set(worker["cards"])
            for worker in collection["manifest"]["workers"]
            if worker.get("agent")
        }
        self.assertIsNone(manifest_cards.get("Agent 1"), collection)
        self.assertEqual({"IMPL-3"}, manifest_cards.get("Agent 2"), collection)

    def test_all_refused_delegated_workstreams_stop_before_integration(self) -> None:
        launch = self.load_launch()
        self.delegate_agent(launch, "Agent 1")
        self.save_launch("run-1", launch)
        refusals = self.delegated_receipts(
            {}, ({"workstream": "Agent 1", "cards": ["IMPL-1"], "reason": "refused"},)
        )

        with (
            self.admissions({"run-1": refusals}),
            self.assertRaisesRegex(ValueError, "DELEGATED_CLOSE_REFUSED"),
        ):
            subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=self.close_inputs(),
                toolkit=self.toolkit,
            )

        self.assertEqual([], self.calls())

    def test_close_round_admission_reports_all_refused_workstreams(self) -> None:
        receipts = self.delegated_receipts(
            {},
            (
                {
                    "workstream": "Agent 1",
                    "cards": ["IMPL-1"],
                    "reason": "no receipt",
                },
            ),
        )
        summary = subject.close_round_admission(
            {"status": "refused"}, receipts, {"partial_result": {"status": "complete"}}
        )
        self.assertEqual(
            {
                "status": "refused",
                "handover_refusals": ["Agent 1 (IMPL-1): no receipt"],
                "replaced_prior_complete": False,
            },
            summary,
        )

    def test_close_reuses_an_admitted_receipt_after_its_worktree_is_reclaimed(
        self,
    ) -> None:
        launch = self.load_launch()
        agent = self.delegate_agent(launch, "Agent 1")
        worktree = Path(agent["worktree"])
        commit = self.commit_in_worktree(
            worktree, "src/a.py", "delegated\n", "delegated"
        )
        agent.pop("worktree")
        self.save_launch("run-1", launch)
        admitted = self.delegated_receipts({"Agent 1": [commit]})
        refused = self.delegated_receipts(
            {},
            (
                {
                    "workstream": "Agent 1",
                    "cards": ["IMPL-1"],
                    "reason": "worktree reclaimed",
                },
            ),
        )

        with patch(
            "tools.workflow_codex.close_receipts", side_effect=[admitted, refused]
        ):
            first = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=self.close_inputs(),
                toolkit=self.toolkit,
            )
            saved = json.loads((self.run_dir / "close.json").read_text())
            git(self.root, "worktree", "remove", str(worktree))
            second = subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=self.close_inputs(),
                toolkit=self.toolkit,
            )

        self.assertEqual(("ok", "ok"), (first["status"], second["status"]))
        current = json.loads((self.run_dir / "close.json").read_text())
        self.assertEqual("complete", current["partial_result"]["status"])
        self.assertEqual(saved["delegated_execution"], current["delegated_execution"])
        integrations = [
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        ]
        self.assertEqual(2, len(integrations))
        self.assertEqual(
            [[commit], [commit]],
            [round_close._parser().parse_args(argv).writers for argv in integrations],
        )

    def test_unadmitted_missing_delegated_worktree_refuses_without_prior_close(
        self,
    ) -> None:
        launch = self.load_launch()
        agent = self.delegate_agent(launch, "Agent 1")
        agent["worktree"] = str(self.run_dir / "worktrees" / "missing")
        Path(agent["workflow_executor"]).write_text(
            json.dumps({"worktree": agent["worktree"]}), encoding="utf-8"
        )
        self.save_launch("run-1", launch)
        refused = self.delegated_receipts(
            {},
            (
                {
                    "workstream": "Agent 1",
                    "cards": ["IMPL-1"],
                    "reason": "missing worktree",
                },
            ),
        )

        with (
            self.admissions({"run-1": refused}),
            self.assertRaisesRegex(ValueError, "DELEGATED_CLOSE_REFUSED"),
        ):
            subject.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=self.close_inputs(),
                toolkit=self.toolkit,
            )

        saved = json.loads((self.run_dir / "close.json").read_text())
        self.assertEqual("refused", saved["partial_result"]["status"])
        self.assertEqual([], self.calls())

    def test_delegated_close_round_captures_codex_record_and_rejects_dirty_worktree(
        self,
    ) -> None:
        launch = self.load_launch()
        launch["agents"] = [
            next(row for row in launch["agents"] if row["name"] == "Agent 2")
        ]
        launch["cards"] = ["IMPL-2"]
        agent = self.delegate_agent(launch, "Agent 2")
        worktree = Path(agent["worktree"])
        committed = self.commit_in_worktree(
            worktree, "src/b.py", "delegated\n", "delegated"
        )
        agent.pop("worktree")
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        calls = [call for call in calls if call["agent"] == "Agent 2"]
        calls[0].update(
            workflow_executor=agent["workflow_executor"],
            worktree=str(worktree),
            record=agent["record"],
        )
        Path(launch["calls"]).write_text(json.dumps(calls), encoding="utf-8")
        self.save_launch("run-1", launch)
        agent_receipt = self.delegated_receipts({"Agent 2": [committed]})
        install = self.root / "install.sh"
        install.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        install.chmod(0o755)

        with (
            self.admissions({"run-1": agent_receipt}),
            patch.object(subject, "CLOSE_ROUND_FINAL_STEPS", ()),
        ):
            result = subject.close_round(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=subject.CloseInputs(
                    final=True,
                    skip_declarations=(
                        "retain=fixture has no Workflow",
                        "commit=fixture has no final message file",
                    ),
                ),
                workflow_dir=None,
                toolkit=self.toolkit,
            )

        self.assertEqual(
            ["retain", "capture-agent-2", "close", "clone", "readings"],
            subject.close_round_plan(launch, False),
        )
        self.assertEqual("ok", result["status"], result)
        capture = self.run_dir / "close-round" / "capture-agent-2.json"
        capture_argv = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][0] == "capture"
        )
        self.assertEqual("codex", capture_argv[capture_argv.index("--runtime") + 1])
        self.assertEqual(
            agent["record"], capture_argv[capture_argv.index("--record") + 1]
        )
        collect = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][0] == "collect"
        )
        self.assertIn(str(capture), collect)
        # The handover carries the wave's collection, which already holds the capture.
        words = shlex.split(result["next_command"])
        self.assertEqual(
            str(self.run_dir / "collect.json"), words[words.index("--collection") + 1]
        )

        dirty = self.run_dir / "worktrees" / "C"
        git(self.root, "worktree", "add", "--quiet", "--detach", str(dirty), self.base)
        launch["agents"] = [agent]
        agent["worktree"] = str(dirty)
        agent["workflow_executor"] = str(self.run_dir / "codex-dirty.launch.json")
        agent["record"] = str(self.run_dir / "records" / "dirty.jsonl")
        dirty_file = dirty / "src" / "b.py"
        dirty_file.write_text("dirty\n", encoding="utf-8")
        self.save_launch("run-1", launch)
        Path(agent["workflow_executor"]).write_text(
            json.dumps({"worktree": str(dirty)}), encoding="utf-8"
        )
        calls[0].update(
            workflow_executor=agent["workflow_executor"],
            worktree=agent["worktree"],
            record=agent["record"],
        )
        Path(launch["calls"]).write_text(json.dumps(calls), encoding="utf-8")
        self.log.unlink(missing_ok=True)

        refused = subject.close_round(
            root=self.root,
            records_root=self.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                skip_declarations=("retain=fixture has no Workflow",),
            ),
            workflow_dir=None,
            toolkit=self.toolkit,
        )
        self.assertEqual(
            ("failed", "capture-agent-2"), (refused["status"], refused["failed_step"])
        )
        self.assertEqual(
            "WAVE_DRIVER_COMMIT: Agent 2 produced uncommitted paths; "
            "close-round never commits delegated bytes: in "
            f"{dirty}, commit them through the writer, remove them, or ignore them "
            "in the target repository (capture never counts an ignored path)",
            refused["steps"][-1]["detail"],
        )

    def test_an_uncommitted_delegated_path_names_its_workspace_and_the_ignore_route(
        self,
    ) -> None:
        launch = self.load_launch()
        launch["agents"] = [
            next(row for row in launch["agents"] if row["name"] == "Agent 2")
        ]
        launch["cards"] = ["IMPL-2"]
        agent = self.delegate_agent(launch, "Agent 2")
        worktree = Path(agent["worktree"])
        committed = self.commit_in_worktree(
            worktree, "src/b.py", "delegated\n", "delegated"
        )
        agent.pop("worktree")
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        calls = [call for call in calls if call["agent"] == "Agent 2"]
        calls[0].update(
            workflow_executor=agent["workflow_executor"],
            worktree=str(worktree),
            record=agent["record"],
        )
        Path(launch["calls"]).write_text(json.dumps(calls), encoding="utf-8")
        self.save_launch("run-1", launch)
        agent_receipt = self.delegated_receipts({"Agent 2": [committed]})
        dirty_file = worktree / "src" / "untracked.txt"
        dirty_file.write_text("untracked\n", encoding="utf-8")
        self.assertEqual(
            "?? src/untracked.txt",
            git(worktree, "status", "--porcelain=v1", "--untracked-files=all"),
        )

        inputs = subject.CloseInputs(
            final=True,
            skip_declarations=(
                "retain=fixture has no Workflow",
                "commit=fixture has no final message file",
            ),
        )

        def close_round() -> dict[str, Any]:
            return subject.close_round(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=inputs,
                workflow_dir=None,
                toolkit=self.toolkit,
            )

        with (
            self.admissions({"run-1": agent_receipt}),
            patch.object(subject, "CLOSE_ROUND_FINAL_STEPS", ()),
        ):
            refused = close_round()
            self.assertEqual(
                ("failed", "capture-agent-2"),
                (refused["status"], refused["failed_step"]),
                refused,
            )
            self.assertEqual(
                "WAVE_DRIVER_COMMIT: Agent 2 produced uncommitted paths; "
                f"close-round never commits delegated bytes: in {worktree}, "
                "commit them through the writer, remove them, or ignore them in the "
                "target repository (capture never counts an ignored path)",
                refused["steps"][-1]["detail"],
            )

            exclude = Path(git(worktree, "rev-parse", "--git-path", "info/exclude"))
            prior_excludes = (
                exclude.read_text(encoding="utf-8") if exclude.exists() else ""
            )
            exclude.parent.mkdir(parents=True, exist_ok=True)
            exclude.write_text(
                prior_excludes + "/src/untracked.txt\n", encoding="utf-8"
            )
            self.log.unlink(missing_ok=True)

            passed = close_round()

        self.assertEqual("ok", passed["status"], passed)
        capture_status = next(
            step["status"]
            for step in passed["steps"]
            if step["step"] == "capture-agent-2"
        )
        self.assertEqual("ok", capture_status)

    def test_reclaimed_delegated_worktree_without_capture_fails_by_step_name(
        self,
    ) -> None:
        launch = self.load_launch()
        launch["agents"] = [
            next(row for row in launch["agents"] if row["name"] == "Agent 2")
        ]
        agent = launch["agents"][0]
        self.delegate_agent(launch, "Agent 2")
        self.save_launch("run-1", launch)
        worktree = Path(agent["worktree"])
        git(self.root, "worktree", "remove", str(worktree))

        result = subject.close_round(
            root=self.root,
            records_root=self.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                skip_declarations=("retain=fixture has no Workflow",),
            ),
            workflow_dir=None,
            toolkit=self.toolkit,
        )

        self.assertEqual(
            ("failed", "capture-agent-2"), (result["status"], result["failed_step"])
        )
        self.assertEqual(
            f"WAVE_DRIVER_CAPTURE: reclaimed worktree {worktree.resolve()} "
            "has no retained capture",
            result["steps"][-1]["detail"],
        )

    def test_native_reclaimed_capture_replays_its_writer_head(self) -> None:
        launch = self.load_launch()
        agent = next(row for row in launch["agents"] if row["name"] == "Agent 1")
        launch["agents"] = [agent]
        launch["cards"] = ["IMPL-1"]
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        Path(launch["calls"]).write_text(
            json.dumps([row for row in calls if row["agent"] == "Agent 1"]),
            encoding="utf-8",
        )
        self.save_launch("run-1", launch)
        worktree = Path(agent["worktree"])
        head = self.commit_in_worktree(
            worktree, "src/a.py", "retained writer\n", "writer"
        )
        git(self.root, "worktree", "remove", str(worktree))
        directory = self.run_dir / "close-round"
        directory.mkdir(exist_ok=True)
        capture = directory / "capture-agent-1.json"
        capture.write_text(
            json.dumps(
                {
                    "agent": "Agent 1",
                    "expected_base": self.base,
                    "observed_head": head,
                    "committed": True,
                    "produced_entries": {"src/a.py": "100644 blob " + "a" * 40},
                }
            ),
            encoding="utf-8",
        )

        result = subject.close_round(
            root=self.root,
            records_root=self.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                skip_declarations=("retain=fixture has no Workflow",),
            ),
            workflow_dir=None,
            toolkit=self.toolkit,
        )

        self.assertEqual("ok", result["status"], result)
        self.assertEqual(
            [f"done: {worktree.resolve()} was reclaimed after integration"] * 4,
            [step["detail"] for step in result["steps"][1:5]],
        )
        integrate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        self.assertEqual([head], round_close._parser().parse_args(integrate).writers)

    def test_close_refreshes_integration_capture_and_keeps_prior_on_failure(
        self,
    ) -> None:
        writer = self.commit_in_worktree(
            self.run_dir / "worktrees" / "A", "src/a.py", "writer\n", "writer"
        )
        capture = self.run_dir / "capture-integration.json"
        original = json.dumps({"expected_base": self.base, "marker": "first"}) + "\n"
        capture.write_text(original, encoding="utf-8")

        first = subject.close(
            root=self.root,
            records_root=self.records_root,
            run_id="run-1",
            wave=1,
            inputs=self.close_inputs(writers=(writer,)),
            toolkit=self.toolkit,
        )

        self.assertEqual("ok", first["status"], first)
        first_argv = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        parsed = round_close._parser().parse_args(first_argv)
        self.assertEqual(self.base, parsed.capture_base)
        self.assertEqual(
            self.run_dir / "capture-integration.next.json", parsed.capture_output
        )
        archived = list(self.run_dir.glob("capture-integration.superseded-*.json"))
        self.assertEqual(1, len(archived))
        self.assertEqual(original, archived[0].read_text(encoding="utf-8"))

        previous = capture.read_bytes()
        lifecycle = self.root / "docs/impl-guides" / "between-waves.md"
        lifecycle.parent.mkdir(parents=True, exist_ok=True)
        lifecycle.write_text(
            "# Lifecycle report\n\n## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/fixture-impl-guide-20260907-1400.md#IMPL-1` "
            "| implemented | lifecycle update |\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", "docs/impl-guides/between-waves.md")
        git(self.root, "commit", "--quiet", "--message", "lifecycle update")
        second = subject.close(
            root=self.root,
            records_root=self.records_root,
            run_id="run-1",
            wave=1,
            inputs=self.close_inputs(writers=(writer,)),
            toolkit=self.toolkit,
        )
        self.assertEqual("ok", second["status"], second)
        second_argv = [
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        ][-1]
        self.assertEqual(1, second_argv.count("--capture-base"))
        self.assertEqual(
            self.base, second_argv[second_argv.index("--capture-base") + 1]
        )
        recaptured = json.loads(capture.read_text(encoding="utf-8"))
        self.assertEqual(self.base, recaptured["expected_base"])
        self.assertEqual(
            git(self.root, "rev-parse", "HEAD"), recaptured["observed_head"]
        )
        second_archive = [
            path
            for path in self.run_dir.glob("capture-integration.superseded-*.json")
            if path.read_bytes() == previous
        ]
        self.assertEqual(1, len(second_archive))

        current = capture.read_bytes()
        os.environ["WAVE_DRIVER_STUB_EXIT_ROUND_CLOSE"] = "1"
        self.addCleanup(os.environ.pop, "WAVE_DRIVER_STUB_EXIT_ROUND_CLOSE", None)
        failed = subject.close(
            root=self.root,
            records_root=self.records_root,
            run_id="run-1",
            wave=1,
            inputs=self.close_inputs(writers=(writer,)),
            toolkit=self.toolkit,
        )
        self.assertEqual("failed", failed["status"])
        self.assertEqual(current, capture.read_bytes())
        self.assertEqual(
            2, len(list(self.run_dir.glob("capture-integration.superseded-*.json")))
        )

    def test_close_with_sibling_runs_unions_cards_honours_and_reclaims_both_runs(
        self,
    ) -> None:
        main = self.load_launch()
        main_agent = next(row for row in main["agents"] if row["name"] == "Agent 1")
        main["agents"] = [main_agent]
        main["cards"] = ["IMPL-1"]
        self.save_launch("run-1", main)
        main_calls = json.loads(Path(main["calls"]).read_text(encoding="utf-8"))
        Path(main["calls"]).write_text(
            json.dumps([row for row in main_calls if row["agent"] == "Agent 1"]),
            encoding="utf-8",
        )
        main_worktree = Path(main_agent["worktree"])
        (main_worktree / "src" / "a.py").write_text(
            "native sibling test\n", encoding="utf-8"
        )
        sibling, delegated = self.add_sibling_run(
            "run-2",
            agent_name="Agent 2",
            card="IMPL-2",
            worktree_name="B",
            commits=(("src/b.py", "delegated sibling\n"),),
        )
        receipt = self.delegated_receipts({"Agent 2": delegated})
        tool = self.toolkit / "tools" / "round_close.py"
        tool.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, subprocess, sys\n"
            "log = pathlib.Path(os.environ['WAVE_DRIVER_STUB_LOG'])\n"
            "rows = json.loads(log.read_text()) if log.exists() else []\n"
            "argv = sys.argv[1:]\n"
            "rows.append({'tool': pathlib.Path(__file__).name, 'argv': argv})\n"
            "log.write_text(json.dumps(rows))\n"
            "root = pathlib.Path(argv[argv.index('--root') + 1])\n"
            "base = argv[argv.index('--base') + 1]\n"
            "writers = [argv[i + 1] for i, item in enumerate(argv[:-1]) if item == '--writer']\n"
            "status = subprocess.run(['git', '-C', str(root), 'status', '--porcelain'], capture_output=True, text=True).stdout\n"
            "if status:\n"
            " print('DIRTY ROOT ' + repr(status), file=sys.stderr)\n"
            " raise SystemExit(9)\n"
            "for writer in writers:\n"
            " done = subprocess.run(['git', '-C', str(root), 'cherry-pick', writer], capture_output=True, text=True)\n"
            " if done.returncode:\n"
            "  print(repr((done.stdout, done.stderr)), file=sys.stderr)\n"
            "  raise SystemExit(done.returncode)\n"
            "head = subprocess.run(['git', '-C', str(root), 'rev-parse', 'HEAD'], check=True, capture_output=True, text=True).stdout.strip()\n"
            "capture = pathlib.Path(argv[argv.index('--capture-output') + 1])\n"
            "capture.write_text(json.dumps({'expected_base': base, 'observed_head': head, 'committed': True}))\n"
            "print(json.dumps({'head': head, 'writers': writers}))\n",
            encoding="utf-8",
        )
        native_head = self.commit_in_worktree(
            main_worktree, "src/a.py", "native sibling test\n", "native"
        )
        # `prepare` committed its reservation into the run's base: nothing is staged.
        self.assertEqual("", git(self.root, "diff", "--cached", "--name-only"))

        with self.admissions({"run-1": self.delegated_receipts({}), "run-2": receipt}):
            result = subject.close_round(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=subject.CloseInputs(
                    sibling_runs=("run-2",),
                    skip_declarations=("retain=fixture has no Workflow",),
                ),
                workflow_dir=None,
                toolkit=self.toolkit,
            )

        self.assertEqual("ok", result["status"], result)
        planned = subject.close_round_plan(
            main, False, [("run-2", sibling)], run_id="run-1"
        )
        self.assertEqual(
            [
                "retain",
                "precommit-agent-1",
                "stage-agent-1",
                "commit-agent-1",
                "capture-agent-1",
                "capture-run-2-agent-2",
                "close",
                "clone",
                "readings",
            ],
            list(planned),
        )
        integrate = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        self.assertEqual(
            [native_head, *delegated],
            round_close._parser().parse_args(integrate).writers,
        )
        capture = self.run_dir / "close-round" / "capture-run-2-agent-2.json"
        capture_argv = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_evidence.py"
            and call["argv"][0] == "capture"
            and call["argv"][call["argv"].index("--agent") + 1] == "Agent 2"
        )
        self.assertEqual("codex", capture_argv[capture_argv.index("--runtime") + 1])
        self.assertEqual(
            sibling["agents"][0]["record"],
            capture_argv[capture_argv.index("--record") + 1],
        )
        collect = next(
            call["argv"]
            for call in self.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][0] == "collect"
        )
        self.assertEqual("IMPL-1,IMPL-2", collect[collect.index("--cards") + 1])
        self.assertEqual(
            [
                str(self.run_dir / "close-round" / "capture-agent-1.json"),
                str(capture),
                str(self.run_dir / "capture-integration.json"),
            ],
            [
                value
                for flag, value in zip(collect, collect[1:], strict=False)
                if flag == "--capture"
            ],
        )
        self.assertTrue((self.run_dir / "collect.json").is_file())
        self.assertFalse((self.records_root / "run-2" / "collect.json").exists())
        self.assertTrue((self.records_root / "run-2" / "close.json").is_file())
        honourings = [
            tier_honouring._parser().parse_args(call["argv"])
            for call in self.calls()
            if call["tool"] == "tier_honouring.py"
        ]
        self.assertEqual(2, len(honourings))
        self.assertEqual(
            [
                (Path(main["tier_resolution"]), self.run_dir / "records", ["IMPL-1"]),
                (
                    Path(sibling["tier_resolution"]),
                    self.records_root / "run-2" / "records",
                    ["IMPL-2"],
                ),
            ],
            [
                (
                    row.resolution,
                    row.records,
                    row.cards.split(",") if row.cards else [],
                )
                for row in honourings
            ],
        )
        self.assertFalse(main_worktree.exists())
        self.assertFalse(Path(sibling["agents"][0]["worktree"]).exists())
        handover = (self.run_dir / "close-round" / "handover.md").read_text(
            encoding="utf-8"
        )
        self.assertEqual(0, handover.count("## Sibling Workflow records"))

    def test_close_round_retains_each_sibling_run_from_its_workflow_dir(self) -> None:
        main = self.load_launch()
        main_agent = next(row for row in main["agents"] if row["name"] == "Agent 1")
        main["agents"] = [main_agent]
        main["cards"] = ["IMPL-1"]
        self.save_launch("run-1", main)
        main_calls = json.loads(Path(main["calls"]).read_text(encoding="utf-8"))
        main_calls = [row for row in main_calls if row["agent"] == "Agent 1"]
        Path(main["calls"]).write_text(json.dumps(main_calls), encoding="utf-8")
        main_worktree = Path(main_agent["worktree"])
        self.commit_in_worktree(
            main_worktree, "src/a.py", "main workflow writer\n", "main writer"
        )
        sibling, delegated = self.add_sibling_run(
            "run-2",
            agent_name="Agent 2",
            card="IMPL-2",
            worktree_name="B",
            commits=(("src/b.py", "sibling workflow writer\n"),),
        )
        sibling_agent = sibling["agents"][0]
        sibling_agent.pop("workflow_executor")
        sibling_agent["runtime"] = "codex"
        sibling_prompt = subject.brief_instruction("sibling-brief.md", "a" * 64)
        sibling_agent["arguments"] = {"prompt": sibling_prompt}
        Path(sibling["calls"]).write_text(json.dumps([sibling_agent]), encoding="utf-8")
        self.save_launch("run-2", sibling)
        sibling_record = Path(sibling_agent["record"])
        shutil.rmtree(sibling_record.parent)
        self.assertFalse(sibling_record.parent.exists())

        main_workflow = self.directory / "workflow-main"
        sibling_workflow = self.directory / "workflow-sibling"
        main_workflow.mkdir()
        sibling_workflow.mkdir()
        recorder = object.__new__(base.NativeRecordRetentionTests)
        recorder.calls = main_calls
        recorder.workflow = main_workflow
        recorder.transcript(
            "main", main_calls[0]["arguments"]["prompt"], workflow_dir=main_workflow
        )
        (main_workflow / "journal.jsonl").write_text(
            recorder.result_event("main") + "\n", encoding="utf-8"
        )
        recorder.calls = [sibling_agent]
        recorder.transcript("sibling", sibling_prompt, workflow_dir=sibling_workflow)
        (sibling_workflow / "journal.jsonl").write_text(
            recorder.result_event("sibling") + "\n", encoding="utf-8"
        )

        receipt = self.delegated_receipts({"Agent 2": delegated})
        with self.admissions({"run-1": self.delegated_receipts({}), "run-2": receipt}):
            result = subject.close_round(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=subject.CloseInputs(sibling_runs=("run-2",)),
                workflow_dir=(main_workflow, sibling_workflow),
                toolkit=self.toolkit,
            )

        self.assertEqual("ok", result["status"], result)
        sibling_precommit = next(
            row for row in result["steps"] if row["step"] == "precommit-run-2-agent-2"
        )
        self.assertEqual("ok", sibling_precommit["status"])
        self.assertTrue(sibling_record.is_file())
        self.assertTrue(sibling_record.with_suffix(".meta.json").is_file())
        handover = (self.run_dir / "close-round" / "handover.md").read_text(
            encoding="utf-8"
        )
        self.assertEqual(0, handover.count("## Sibling Workflow records"))

    def test_sibling_base_and_agent_conflicts_refuse_before_any_step(self) -> None:
        self.add_sibling_run(
            "run-2", agent_name="Agent 3", card="IMPL-2", worktree_name="C"
        )
        sibling_path = self.records_root / "run-2" / "launch-input.json"
        sibling = json.loads(sibling_path.read_text(encoding="utf-8"))
        source_base = self.root / "src" / "sibling-base-change.py"
        source_base.write_text("# source byte\n", encoding="utf-8")
        git(self.root, "add", "--", "src/sibling-base-change.py")
        git(self.root, "commit", "--quiet", "--message", "non-lifecycle base change")
        source_commit = git(self.root, "rev-parse", "HEAD")
        sibling_base = sibling["base"]
        for mismatch, expected in (
            ("base", "WAVE_DRIVER_SIBLING_RUN"),
            ("base-source-change", "WAVE_DRIVER_SIBLING_RUN"),
            ("agent", "WAVE_DRIVER_SIBLING_RUN"),
        ):
            with self.subTest(mismatch=mismatch):
                if mismatch == "base":
                    sibling["base"] = "0" * 40
                elif mismatch == "base-source-change":
                    sibling["base"] = source_commit
                else:
                    sibling["base"] = sibling_base
                    sibling["agents"][0]["name"] = "Agent 1"
                sibling_path.write_text(json.dumps(sibling), encoding="utf-8")
                code, out, err = drive(
                    "close-round",
                    "1",
                    "run-1",
                    "--root",
                    str(self.root),
                    "--records-root",
                    str(self.records_root),
                    "--toolkit",
                    str(self.toolkit),
                    "--with-run",
                    "run-2",
                )
                self.assertEqual((2, ""), (code, out))
                self.assertIn(expected, err)
                self.assertEqual([], self.calls())
                self.assertFalse((self.run_dir / "close-round" / "steps.json").exists())


class SiblingRetainRouteTests(base.StubToolkitFixture):
    """`OP-07`: a sibling's retain refusal routes back to `close-round`, never to `retain`."""

    load_launch = DelegatedAndSiblingCloseTests.load_launch
    save_launch = DelegatedAndSiblingCloseTests.save_launch
    commit_in_worktree = DelegatedAndSiblingCloseTests.commit_in_worktree
    add_sibling_run = DelegatedAndSiblingCloseTests.add_sibling_run

    def setUp(self) -> None:
        super().setUp()
        self.main_workflow = self.directory / "workflow-main"
        self.sibling_workflow = self.directory / "workflow-sibling"
        self.main_workflow.mkdir()
        self.sibling_workflow.mkdir()

    def record_transcripts(self, *, main: bool) -> None:
        """Retainable transcripts for the sibling and, with *main*, for the main run."""

        launch = self.load_launch()
        agent = next(row for row in launch["agents"] if row["name"] == "Agent 1")
        launch["agents"], launch["cards"] = [agent], ["IMPL-1"]
        self.save_launch("run-1", launch)
        calls = [
            row
            for row in json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
            if row["agent"] == "Agent 1"
        ]
        Path(launch["calls"]).write_text(json.dumps(calls), encoding="utf-8")
        sibling, _heads = self.add_sibling_run(
            "run-2", agent_name="Agent 2", card="IMPL-2", worktree_name="B"
        )
        row = sibling["agents"][0]
        row.pop("workflow_executor")
        row["runtime"] = "codex"
        prompt = subject.brief_instruction("sibling-brief.md", "a" * 64)
        row["arguments"] = {"prompt": prompt}
        Path(sibling["calls"]).write_text(json.dumps([row]), encoding="utf-8")
        self.save_launch("run-2", sibling)
        shutil.rmtree(Path(row["record"]).parent)
        recorder = object.__new__(base.NativeRecordRetentionTests)
        for name, rows, directory, text, written in (
            ("main", calls, self.main_workflow, calls[0]["arguments"]["prompt"], main),
            ("sibling", [row], self.sibling_workflow, prompt, True),
        ):
            recorder.calls, recorder.workflow = rows, directory
            if written:
                recorder.transcript(name, text, workflow_dir=directory)
                (directory / "journal.jsonl").write_text(
                    recorder.result_event(name) + "\n", encoding="utf-8"
                )

    def close_with(self, *sibling_runs: str) -> dict[str, Any]:
        return subject.close_round(
            root=self.root,
            records_root=self.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(sibling_runs=sibling_runs),
            workflow_dir=(self.main_workflow,),
            toolkit=self.toolkit,
        )

    def retain_failure(self, result: dict[str, Any]) -> str:
        self.assertEqual("failed", result["status"], result)
        step = next(row for row in result["steps"] if row["step"] == "retain")
        self.assertEqual("failed", step["status"])
        return str(step["detail"]).removeprefix("WaveDriverError: ")

    def test_a_sibling_whose_transcripts_live_elsewhere_names_close_round(self) -> None:
        self.record_transcripts(main=True)
        detail, route = subject.untail(self.retain_failure(self.close_with("run-2")))
        self.assertTrue(detail.startswith("WAVE_DRIVER_RETAIN: Agent 2/"), detail)
        self.assertEqual(
            subject._driver(
                "close-round",
                1,
                "run-1",
                "--workflow-dir <main Workflow directory>",
                "--workflow-dir <sibling Workflow directory>",
                "--with-run run-2",
            ),
            route,
        )

    def test_the_main_runs_own_refusal_keeps_its_route(self) -> None:
        self.record_transcripts(main=False)
        with self.assertRaises(subject.WaveDriverError) as direct:
            subject.retain_workflow_records(
                self.records_root / "run-1", (self.main_workflow,)
            )
        self.assertEqual(
            str(direct.exception), self.retain_failure(self.close_with("run-2"))
        )
        self.assertEqual(
            subject._driver(
                "retain", "<run-id>", "--workflow-dir <the run's Workflow directory>"
            ),
            subject.untail(direct.exception)[1],
        )

    def test_a_close_without_a_sibling_keeps_the_retain_refusal_text(self) -> None:
        self.record_transcripts(main=False)
        with self.assertRaises(subject.WaveDriverError) as direct:
            subject.retain_workflow_records(
                self.records_root / "run-1", (self.main_workflow,)
            )
        self.assertEqual(str(direct.exception), self.retain_failure(self.close_with()))


class PostCloseSequenceTests(unittest.TestCase):
    """`OP-03`: a final close hands over every command between it and the verifier."""

    def fixture(self) -> CloseRoundTests:
        # Borrow the close-round fixture without collecting its tests a second time.
        case = CloseRoundTests(
            "test_close_round_isolated_mode_carries_neither_shared_flag"
        )
        case.setUp()
        self.addCleanup(case.doCleanups)
        return case

    def sections(self, case: CloseRoundTests) -> tuple[str, list[list[str]]]:
        """The handover text and the post-close section's fenced commands, as words."""

        text = (case.run_dir / "close-round" / "handover.md").read_text()
        headings = [line for line in text.splitlines() if line.startswith("## ")]
        self.assertEqual(
            ["## Next command", "## Post-close sequence"],
            [h for h in headings if h in {"## Next command", "## Post-close sequence"}],
        )
        section = text.split("## Post-close sequence\n", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(
            ["1", "2", "3"],
            re.findall(r"(?m)^(\d+)\. ", section),
        )
        steps = re.split(r"(?m)^\d+\. ", section)[1:]
        self.assertEqual(
            [1, 1, 0],
            [len(re.findall(r"(?m)^   ```$", step)) // 2 for step in steps],
        )
        # Step 2 names the generated launch script and its launch instant.
        launch = re.findall(r"(?m)^2\. (.*)$", section)[0]
        self.assertEqual(
            ["signer-run/signer.workflow.js", '"launchedAt"'],
            re.findall(r"signer-run/signer\.workflow\.js|\"launchedAt\"", launch),
        )
        commands = re.findall(r"(?m)^   ```\n   (.*)\n   ```$", section)
        return text, [shlex.split(command) for command in commands]

    @staticmethod
    def values(words: list[str], flag: str) -> list[str]:
        return [value for name, value in pairwise(words) if name == flag]

    def assert_flags(self, words: list[str], *flags: str) -> None:
        self.assertEqual([], [flag for flag in flags if flag not in words], words)

    def assert_sequence(self, case: CloseRoundTests, head: str) -> None:
        _text, (kit, publish) = self.sections(case)
        fenced = _text.split("```\n", 1)[1].split("\n```", 1)[0]
        next_words = shlex.split(fenced)
        tools = str(case.toolkit / "tools")
        # The first command is `## Next command`'s own, word for word.
        self.assertEqual(next_words, kit)
        self.assertEqual([f"{tools}/round_close.py", "report-kit"], kit[1:3], kit)
        self.assert_flags(kit, "--root", "--guide", "--runtime")
        self.assertEqual([str(case.run_dir)], self.values(kit, "--run-dir"))
        out = self.values(kit, "--output-dir")
        self.assertEqual([str(case.run_dir / "report-kit")], out)
        self.assertEqual(
            [str(Path(subject.__file__).resolve()), "publish", *out], publish[1:4]
        )
        self.assert_flags(publish, "--native", "--model", "--effort", "--trailer")
        # What `publish` passes to the verifier's launch comes from this close.
        close = case.run_dir / "close-round"
        verify = json.loads((close / "verify-inputs.json").read_text())["launch_verify"]
        for flag in ("--root", "--guide", "--collection"):
            self.assertEqual(self.values(kit, flag), self.values(verify, flag))
        self.assertEqual([head], self.values(verify, "--integration-base"))
        self.assertEqual(
            [str(close / "required-readings.json")],
            self.values(verify, "--required-readings"),
        )
        # The launch provisions its own checkout.
        self.assertNotIn("--target", verify)

    def test_a_final_close_hands_over_the_report_and_its_publication(self) -> None:
        case = self.fixture()
        code, result, err = case.close_round("--final")
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        self.assert_sequence(case, result["integration_head"])

    def test_a_final_close_that_failed_before_collect_still_hands_it_over(
        self,
    ) -> None:
        case = self.fixture()
        with patch.dict(os.environ, {"WAVE_DRIVER_STUB_EXIT_ROUND_CLOSE": "3"}):
            code, result, err = case.close_round("--final")
        self.assertEqual(
            ("failed", "close:integrate"),
            (result["status"], result["failed_step"]),
            err,
        )
        self.assertNotEqual(0, code)
        _text, commands = self.sections(case)
        self.assertEqual(
            [
                ("round_close.py", "report-kit"),
                ("wave_driver.py", "publish"),
            ],
            [(os.path.basename(words[1]), words[2]) for words in commands],
        )
        # Without an integrated head there is nothing a verifier could be given.
        self.assertFalse((case.run_dir / "close-round" / "verify-inputs.json").exists())

    def test_a_non_final_close_hands_over_no_post_close_sequence(self) -> None:
        case = self.fixture()
        code, result, err = case.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        text = (case.run_dir / "close-round" / "handover.md").read_text()
        self.assertEqual(0, text.splitlines().count("## Post-close sequence"))


class AttemptContextIdentityTests(unittest.TestCase):
    """`pragmatic-review-report-v163.md#CR-01`: an attempt context is its content."""

    def test_an_earlier_wave_survives_a_change_to_rendered_resume_instructions(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            records = Path(temporary)
            declared = self.attempt_waves(records)
            value = {
                "inputs": {"guide": "g.md", "verification": "v.md", "ledger": "l.md"},
                "base": "a" * 40,
                "delivery_round": 3,
                "reservation": "launch:one",
                "attempted_cards": ["g.md#IMPL-1"],
            }
            for name, changes in (
                ("wave1", {"state": {"repair_invocation": "earlier wording"}}),
                ("wave2", {"state": {"repair_invocation": "later wording"}}),
                ("wave2-other", {"base": "b" * 40, "reservation": "launch:two"}),
                ("wave3", {}),
            ):
                (records / name / "repair-preflight.json").write_text(
                    json.dumps({**value, **changes})
                )
            runs = subject._attempt_earlier_runs(records, "wave3", declared, ())
            self.assertEqual(
                ["wave1", "wave2", "wave2-other"], [run for run, _launch, _path in runs]
            )

    def test_the_final_close_reads_an_earlier_wave_whose_context_is_a_copy(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            records = Path(temporary)
            body = round_evidence.canonical_json({"attempted_cards": ["g.md#IMPL-1"]})
            contexts = {
                name: records / f"{name}.json" for name in ("rp", "rp3", "other")
            }
            for name, path in contexts.items():
                path.write_text(
                    body if name != "other" else body.replace("1", "2"),
                    encoding="utf-8",
                )
            declared = {
                "guide": "g.md",
                "verification": "v.md",
                "measurement_repairs": None,
                "attempt_context": str(contexts["rp3"]),
            }
            collections = []
            for run, context in (("wave1", "rp"), ("wave1-other", "other")):
                (records / run).mkdir()
                (records / run / subject.LAUNCH_INPUT_NAME).write_text(
                    json.dumps(
                        {
                            **declared,
                            "wave": 1,
                            "attempt_context": str(contexts[context]),
                        }
                    ),
                    encoding="utf-8",
                )
                collections.append(records / run / "collect.json")
                collections[-1].write_text("{}", encoding="utf-8")
            runs = subject._attempt_earlier_runs(
                records, "wave3", declared, collections
            )
        self.assertEqual(["wave1"], [run for run, _launch, _path in runs])

    def test_a_same_wave_redispatch_reads_its_first_pass_and_no_other_attempt(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            records = Path(temporary)
            declared: dict[str, Any] = {
                "guide": "g.md",
                "verification": None,
                "measurement_repairs": None,
                "attempt_context": None,
            }
            for run, wave, changed in (
                ("w1", 1, {}),
                ("w2", 2, {}),
                ("w3b", 3, {"cards": ["IMPL-3", "IMPL-4"]}),
                ("w3-other", 3, {"verification": "v.md"}),
                ("w3c", 3, {"cards": ["IMPL-4"]}),
            ):
                (records / run).mkdir()
                (records / run / subject.LAUNCH_INPUT_NAME).write_text(
                    json.dumps({**declared, "wave": wave, **changed}),
                    encoding="utf-8",
                )
                (records / run / "collect.json").write_text("{}", encoding="utf-8")
            runs = subject._attempt_earlier_runs(
                records, "w3c", {**declared, "wave": 3}, ()
            )
        self.assertEqual(["w1", "w2", "w3b"], sorted(run for run, _l, _p in runs))

    def test_only_an_unclosed_other_wave_of_the_attempt_is_open(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            records = Path(temporary)
            declared = self.attempt_waves(records)
            for run, card in (("wave1", 1), ("wave2", 2), ("wave3", 3)):
                path = records / run / subject.LAUNCH_INPUT_NAME
                launch = json.loads(path.read_text(encoding="utf-8"))
                launch["agents"] = [{"cards": [f"IMPL-{card}"]}]
                path.write_text(json.dumps(launch), encoding="utf-8")
            (records / "wave3" / subject.LAUNCH_INPUT_NAME).unlink()
            self.assertIsNone(subject._open_wave(records, declared, 3))
            (records / "wave1" / "collect.json").unlink()
            self.assertEqual((1, "wave1"), subject._open_wave(records, declared, 3))
            # Two waves left open by an older version do not wait for each other.
            (records / "wave2" / "collect.json").rename(records / "kept.json")
            self.assertEqual(
                "wave1", (subject._open_wave(records, declared, 3) or "")[1]
            )
            for wave in (1, 2):
                self.assertIsNone(subject._open_wave(records, declared, wave))
            # Receipts of another close end the open wave too.
            (records / "wave2" / "collect.json").write_text(
                json.dumps({"receipts": [{"cards": ["IMPL-1", "IMPL-2"]}]}),
                encoding="utf-8",
            )
            self.assertIsNone(subject._open_wave(records, declared, 3))

    def attempt_waves(self, records: Path) -> dict[str, Any]:
        """Waves 1 and 2 of one attempt, each naming one context at its own path.

        A third run of wave 2 names a context of other content, so only an
        identity read from the content keeps it out of the attempt.
        """
        body = round_evidence.canonical_json({"attempted_cards": ["g.md#IMPL-1"]})
        declared: dict[str, Any] = {
            "guide": "g.md",
            "verification": None,
            "measurement_repairs": None,
        }
        for run, wave, content in (
            ("wave1", 1, body),
            ("wave2", 2, body),
            ("wave2-other", 2, body.replace("1", "2")),
            ("wave3", 3, body),
        ):
            (records / run).mkdir()
            context = records / run / "repair-preflight.json"
            context.write_text(content, encoding="utf-8")
            launch = {**declared, "wave": wave, "attempt_context": str(context)}
            (records / run / subject.LAUNCH_INPUT_NAME).write_text(
                json.dumps(launch), encoding="utf-8"
            )
            if run != "wave3":
                (records / run / "collect.json").write_text("{}", encoding="utf-8")
        return {
            **declared,
            "attempt_context": str(records / "wave3" / "repair-preflight.json"),
        }

    def test_the_attempt_s_earlier_waves_are_the_owner_s_verdict(self) -> None:
        with (
            tempfile.TemporaryDirectory() as temporary,
            patch.object(
                subject.attempt_identity, "same_dispatch", return_value=False
            ) as owner,
        ):
            records = Path(temporary)
            declared = self.attempt_waves(records)
            runs = subject._attempt_earlier_runs(records, "wave3", declared, ())
        self.assertEqual([], runs)
        self.assertEqual(3, owner.call_count)
        with (
            tempfile.TemporaryDirectory() as temporary,
            patch.object(subject.attempt_identity, "same_dispatch", return_value=False),
        ):
            records = Path(temporary)
            declared = self.attempt_waves(records)
            named = subject._attempt_earlier_runs(
                records,
                "wave3",
                declared,
                [
                    records / "wave1" / "collect.json",
                    records / "wave2" / "collect.json",
                ],
            )
        self.assertEqual([], named)


def _base_combined_round_cards(
    requested: Sequence[str], runs: Sequence[tuple[str, Any]]
) -> tuple[str, ...]:
    """`_combined_round_cards` at the planning base, verbatim, for the differential."""
    if requested:
        return tuple(requested)
    if any(not declared.get("cards") for _run_id, declared in runs):
        return ()
    return tuple(
        dict.fromkeys(
            card for _run_id, declared in runs for card in declared.get("cards") or ()
        )
    )


def _base_dispatch_holders(records_root: Path, dispatch: object) -> list[Path]:
    """`_unspent_reservation`'s holder loop at the planning base, verbatim."""
    holders = []
    for calls_path in sorted(records_root.glob(f"*/{subject.CALLS_NAME}")):
        try:
            calls = json.loads(calls_path.read_text(encoding="utf-8"))
            dispatches = {
                (call.get("execution_budget") or {}).get("dispatch") for call in calls
            }
        except (OSError, ValueError, AttributeError, TypeError):
            dispatches = {dispatch}
        if dispatch not in dispatches:
            continue
        holders.append(calls_path)
    return holders


class AttemptOwnerRoutingTests(unittest.TestCase):
    """OP-01 IMPL-3: the attempted-card union and the dispatch holder read the owner."""

    RUNS: tuple[tuple[tuple[str, ...], tuple[tuple[str, dict[str, Any]], ...]], ...] = (
        ((), ()),
        ((), (("r1", {"cards": ["IMPL-2", "IMPL-1"]}),)),
        (
            (),
            (
                ("r1", {"cards": ["IMPL-2", "IMPL-1"]}),
                ("r2", {"cards": ["IMPL-1", "IMPL-3"]}),
            ),
        ),
        ((), (("r1", {"cards": ["IMPL-1"]}), ("r2", {}))),
        ((), (("r1", {"cards": ["IMPL-1"]}), ("r2", {"cards": []}))),
        (("IMPL-9",), (("r1", {}),)),
        (("IMPL-3", "IMPL-1"), (("r1", {"cards": ["IMPL-1"]}),)),
    )

    def test_the_round_cards_are_the_owners_union_and_the_base_value(self) -> None:
        for requested, runs in self.RUNS:
            with self.subTest(requested=requested, runs=runs):
                owner = subject.attempt_identity.combined_cards(
                    [declared.get("cards") for _run_id, declared in runs]
                )
                self.assertEqual(
                    subject._combined_round_cards(requested, runs),
                    _base_combined_round_cards(requested, runs),
                )
                self.assertEqual(
                    subject._combined_round_cards(requested, runs),
                    tuple(requested) or owner,
                )

    def test_the_round_cards_keep_first_declared_order(self) -> None:
        self.assertEqual(
            subject._combined_round_cards(
                (),
                (
                    ("r1", {"cards": ["IMPL-2", "IMPL-1"]}),
                    ("r2", {"cards": ["IMPL-1", "IMPL-3"]}),
                ),
            ),
            ("IMPL-2", "IMPL-1", "IMPL-3"),
        )

    def test_the_dispatch_holders_equal_the_base_loop(self) -> None:
        bodies = {
            "a-holds": json.dumps(
                [{"execution_budget": {"dispatch": "d1"}}, {"execution_budget": None}]
            ),
            "b-other": json.dumps([{"execution_budget": {"dispatch": "d2"}}]),
            "c-unparsable": "{not json",
            "d-null": "null",
            "e-mapping": json.dumps({"execution_budget": {"dispatch": "d2"}}),
            "f-strings": json.dumps(["d1"]),
            "g-budget-text": json.dumps([{"execution_budget": "d1"}]),
            "h-empty": "[]",
            "i-unlabelled": json.dumps([{"execution_budget": {}}]),
        }
        with tempfile.TemporaryDirectory() as temporary:
            records = Path(temporary)
            for run, body in bodies.items():
                (records / run).mkdir()
                (records / run / subject.CALLS_NAME).write_text(body, encoding="utf-8")
            (records / "j-unreadable").mkdir()
            (records / "j-unreadable" / subject.CALLS_NAME).mkdir()
            observed = {}
            for dispatch in ("d1", "d2", None):
                runs = []
                for path in sorted(records.glob(f"*/{subject.CALLS_NAME}")):
                    try:
                        calls = json.loads(path.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        calls = None
                    runs.append((path, calls))
                observed[dispatch] = (
                    [
                        path.parent.name
                        for path in subject.attempt_identity.dispatch_holders(
                            runs, dispatch
                        )
                    ],
                    [
                        path.parent.name
                        for path in _base_dispatch_holders(records, dispatch)
                    ],
                )
        malformed = [
            "c-unparsable",
            "d-null",
            "e-mapping",
            "f-strings",
            "g-budget-text",
        ]
        self.assertEqual(
            observed,
            {
                "d1": (["a-holds", *malformed, "j-unreadable"],) * 2,
                "d2": (["b-other", *malformed, "j-unreadable"],) * 2,
                None: (["a-holds", *malformed, "i-unlabelled", "j-unreadable"],) * 2,
            },
        )

    def test_the_holders_are_read_one_run_at_a_time(self) -> None:
        def runs() -> Any:
            yield Path("r1/calls.json"), [{"execution_budget": {"dispatch": "d1"}}]
            raise AssertionError("the second run was read before the first holder")

        holders = subject.attempt_identity.dispatch_holders(runs(), "d1")
        self.assertEqual(next(holders), Path("r1/calls.json"))


class CycleScopedReservationTests(base.GitFixture):
    """`OP-07`: another cycle's run under the records root never holds this cycle's dispatch."""

    def start_cycle(self, record: str) -> None:
        """Commit *record* and make it the ledger the next prepare reserves in."""

        (self.root / record).write_text(
            f"# Execution\n\nSource guide: `{GUIDE_PATH}`\n", encoding="utf-8"
        )
        git(self.root, "add", "--", record)
        git(self.root, "commit", "--quiet", "--message", f"{record} ledger")
        self.base = git(self.root, "rev-parse", "HEAD")
        (self.directory / "execution-budget.json").write_text(
            json.dumps({**self.budget, "record": record}), encoding="utf-8"
        )

    def prepare_again(self, run_id: str) -> tuple[int, str]:
        code, _out, err = drive(
            "prepare",
            GUIDE_PATH,
            "1",
            git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            run_id,
        )
        return code, err

    def reserve_then_retry(self) -> None:
        """An older cycle's run, then a new cycle's prepare refused after its reservation."""

        self.prepare(run_id="run-old")
        self.start_cycle("execution-new.md")
        with patch.object(subject, "_run", return_value=(1, "fixture refusal")):
            self.assertEqual(2, self.prepare_again("run-new")[0])
        self.assertEqual(self.base, git(self.root, "rev-parse", "HEAD~1"))

    def test_an_older_cycles_run_does_not_refuse_a_new_cycles_retry(self) -> None:
        self.reserve_then_retry()
        self.assertEqual((0, ""), self.prepare_again("run-new"))
        calls = json.loads(
            (self.records_root / "run-new" / "calls.json").read_text("utf-8")
        )
        self.assertEqual(
            {"execution-new.md"}, {call["execution_budget"]["record"] for call in calls}
        )

    def test_a_second_prepare_of_the_same_cycles_dispatch_still_refuses(self) -> None:
        self.reserve_then_retry()
        self.assertEqual((0, ""), self.prepare_again("run-new"))
        code, err = self.prepare_again("run-again")
        self.assertEqual(
            (
                2,
                "wave driver: "
                + tailed(
                    "INNER_REDISPATCH: dispatch already reserved; use its existing "
                    "execution, do not relaunch",
                    base.RESERVED_DISPATCH_ROUTE,
                )
                + "\n",
            ),
            (code, err),
        )


class PublicationArtifactPathTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.root = self.directory / "target"
        self.root.mkdir()
        self.out = self.directory / "launch"
        self.out.mkdir()

    def test_recorded_path_is_preflighted_and_returned_by_collect(self) -> None:
        draft = self.out / "report.md"
        report = self.out / subject.AGY_BOUND_REPORT_NAME
        record = report.with_name("artifact-path.txt")
        record.write_text("docs/audits/outcome.md\n", encoding="utf-8")
        (self.out / "launch-context.json").write_text(
            json.dumps(
                {"protected_dispatch": {"envelope": {"canonical_cwd": str(self.root)}}}
            ),
            encoding="utf-8",
        )
        expected = {
            "command": "collect",
            "status": "ok",
            "member": "verifier",
            "collection": str(self.out / "collection.json"),
            "draft": str(draft),
            "report": str(report),
            "bytes": 12,
            "sha256": "a" * 64,
        }
        with (
            patch.object(subject, "collect_judgment", return_value=expected),
            patch(
                "tools.protected_runtime_record.agy_member_return",
                return_value={"text": "artifact_path: docs/audits/outcome.md"},
            ),
            patch.object(
                subject.subprocess,
                "run",
                return_value=subprocess.CompletedProcess([], 0, "", ""),
            ) as preflight,
        ):
            result = subject._collect_judgment_for_cli(self.out)

        argv = preflight.call_args.args[0]
        self.assertEqual("docs/audits/outcome.md", result["artifact_path"])
        self.assertEqual(
            (
                argv[argv.index("--draft") + 1],
                argv[argv.index("--artifact-path") + 1],
                argv[argv.index("--role") + 1],
                argv[-1],
                preflight.call_args.kwargs["cwd"],
            ),
            (
                str(report),
                "docs/audits/outcome.md",
                "verification",
                "--staged-gate",
                self.root,
            ),
        )

    def test_returned_path_mismatch_refuses_before_preflight(self) -> None:
        draft = self.out / "report.md"
        report = self.out / subject.AGY_BOUND_REPORT_NAME
        report.with_name("artifact-path.txt").write_text(
            "docs/audits/recorded.md\n", encoding="utf-8"
        )
        (self.out / "launch-context.json").write_text(
            json.dumps(
                {"protected_dispatch": {"envelope": {"canonical_cwd": str(self.root)}}}
            ),
            encoding="utf-8",
        )
        result = {
            "command": "collect",
            "status": "ok",
            "member": "verifier",
            "collection": str(self.out / "collection.json"),
            "draft": str(draft),
            "report": str(report),
        }
        with (
            patch.object(subject, "collect_judgment", return_value=result),
            patch(
                "tools.protected_runtime_record.agy_member_return",
                return_value={"text": "artifact_path: docs/audits/returned.md"},
            ),
            patch.object(subject.subprocess, "run") as preflight,
            self.assertRaises(subject.WaveDriverError) as raised,
        ):
            subject._collect_judgment_for_cli(self.out)

        message = str(raised.exception)
        self.assertIn(str(report), message)
        self.assertIn("docs/audits/returned.md", message)
        self.assertIn("docs/audits/recorded.md", message)
        self.assertEqual(1, message.count("Next:"))
        preflight.assert_not_called()

    def test_missing_path_refuses_by_draft_name(self) -> None:
        draft = self.out / "report.md"
        record = draft.with_name("artifact-path.txt")
        with self.assertRaises(subject.WaveDriverError) as raised:
            subject.read_publication_artifact_path(
                draft,
                root=self.root,
                role="outcome",
                returned_artifact_path="docs/audits/outcome.md",
            )

        message = str(raised.exception)
        self.assertIn(str(draft), message)
        self.assertIn("has no recorded artifact path", message)
        self.assertIn(str(record), message)
        self.assertEqual(1, message.count("Next:"))

    def test_path_outside_lifecycle_roots_refuses_by_name_before_preflight(
        self,
    ) -> None:
        draft = self.out / "report.md"
        draft.with_name("artifact-path.txt").write_text(
            "notes/outcome.md\n", encoding="utf-8"
        )
        with (
            patch.object(subject.subprocess, "run") as preflight,
            self.assertRaises(subject.WaveDriverError) as raised,
        ):
            subject.read_publication_artifact_path(
                draft,
                root=self.root,
                role="outcome",
                returned_artifact_path="notes/outcome.md",
            )

        message = str(raised.exception)
        self.assertIn(str(draft), message)
        self.assertIn("notes/outcome.md", message)
        self.assertEqual(1, message.count("Next:"))
        preflight.assert_not_called()

    def test_draft_that_fails_preflight_refuses_by_draft_and_artifact_path(
        self,
    ) -> None:
        draft = self.out / "report.md"
        draft.with_name("artifact-path.txt").write_text(
            "docs/impl-guides/outcome.md\n", encoding="utf-8"
        )
        with (
            patch.object(
                subject.subprocess,
                "run",
                return_value=subprocess.CompletedProcess([], 1, "refused", ""),
            ),
            self.assertRaises(subject.WaveDriverError) as raised,
        ):
            subject.read_publication_artifact_path(
                draft,
                root=self.root,
                role="outcome",
                returned_artifact_path="docs/impl-guides/outcome.md",
            )

        message = str(raised.exception)
        self.assertIn(str(draft), message)
        self.assertIn("docs/impl-guides/outcome.md", message)
        self.assertEqual(1, message.count("Next:"))

    def test_publication_instructions_record_and_return_the_preflighted_path(
        self,
    ) -> None:
        for publication in (
            subject.VERIFY_PUBLICATION,
            subject.OUTCOME_PUBLICATION,
            subject._agy_publication("outcome", "outcome_scratch"),
        ):
            with self.subTest(publication=publication[:32]):
                self.assertIn("--artifact-path", publication)
                self.assertIn("artifact-path.txt", publication)
                self.assertIn("bytes:", publication)
                self.assertIn("byte count", publication)
                self.assertIn("SHA-256", publication)
                self.assertIn("never the report text", publication)


def _delegated_receipt(
    terminal_state: str = "complete",
    remeasurement: str | None = "PASS",
    rows: list[dict[str, Any]] | None = None,
    **extra: Any,
) -> dict[str, Any]:
    """One close receipt whose executor declared `IMPL-5: FAILED`."""
    return {
        "failed_cards": ["IMPL-5"],
        "terminal_state": terminal_state,
        "commits": [],
        "remeasurement": remeasurement,
        "integration_rows": [{"card": "IMPL-5", "kind": "test", "exit": 0}]
        if rows is None
        else rows,
        **extra,
    }


class ClearedDelegatedFailureTests(unittest.TestCase):
    """B-8 OP-01: a card failed only by its sandbox is cleared by a passing re-measurement."""

    def unfixed(self, *receipts: dict[str, Any]) -> list[str]:
        return subject._delegated_unfixed_failed_cards(
            {"delegated_execution": list(receipts)}
        )

    def test_the_op_01_reading_clears_only_the_passing_non_blocked_receipt(
        self,
    ) -> None:
        self.assertEqual(
            (
                self.unfixed(_delegated_receipt()),
                self.unfixed(_delegated_receipt("blocked")),
                self.unfixed(
                    _delegated_receipt(
                        remeasurement="FAIL",
                        rows=[{"card": "IMPL-5", "kind": "test", "exit": 1}],
                    )
                ),
            ),
            ([], ["IMPL-5"], ["IMPL-5"]),
        )

    def test_a_pass_without_a_clean_test_row_keeps_the_card(self) -> None:
        for name, receipt in (
            ("no test row", _delegated_receipt(rows=[])),
            (
                "only a no-test-owed row",
                _delegated_receipt(
                    rows=[{"card": "IMPL-5", "kind": "no-test-owed", "exit": None}]
                ),
            ),
            (
                "a row at exit 1",
                _delegated_receipt(
                    rows=[
                        {"card": "IMPL-5", "kind": "test", "exit": 0},
                        {"card": "IMPL-5", "kind": "test", "exit": 1},
                    ]
                ),
            ),
            (
                "a non-integer test exit",
                _delegated_receipt(
                    rows=[{"card": "IMPL-5", "kind": "test", "exit": None}]
                ),
            ),
            (
                "no integration rows",
                _delegated_receipt(rows=None, integration_rows=None),
            ),
        ):
            with self.subTest(name):
                self.assertEqual(self.unfixed(receipt), ["IMPL-5"])

    def test_a_receipt_written_before_the_new_keys_keeps_today_s_answer(self) -> None:
        legacy = {"failed_cards": ["IMPL-5"], "commits": []}
        fixed = {
            **legacy,
            "commits": [
                {
                    "commit": "abc1234",
                    "card": "IMPL-5",
                    "attribution": "Fixed-by: claude-opus-4-6 high (delegated fix stage)",
                }
            ],
        }
        self.assertEqual((self.unfixed(legacy), self.unfixed(fixed)), (["IMPL-5"], []))

    def test_a_close_hands_no_redispatch_to_a_cleared_card(self) -> None:
        case = CloseRoundTests(
            "test_delegated_failed_cards_redispatch_and_skip_fixed_by"
        )
        case.setUp()
        self.addCleanup(case.doCleanups)
        real_close = subject.close
        receipts = [
            {
                **_delegated_receipt(),
                "failed_cards": ["IMPL-1"],
                "integration_rows": [{"card": "IMPL-1", "kind": "test", "exit": 0}],
            },
            {
                **_delegated_receipt(
                    remeasurement="FAIL",
                    rows=[{"card": "IMPL-2", "kind": "test", "exit": 1}],
                ),
                "failed_cards": ["IMPL-2"],
            },
        ]

        def close_with_delegated_receipts(**kwargs: Any) -> dict[str, Any]:
            return {**real_close(**kwargs), "delegated_execution": receipts}

        with patch.object(subject, "close", side_effect=close_with_delegated_receipts):
            code, result, err = case.close_round()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        words = shlex.split(result["next_command"])
        self.assertEqual(
            (result["failed_cards_redispatch"], words[words.index("--cards") + 1]),
            (["IMPL-2"], "IMPL-2"),
        )
