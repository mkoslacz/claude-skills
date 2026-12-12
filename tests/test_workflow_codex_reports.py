from __future__ import annotations

import hashlib
import importlib
import io
import json
import re
import shutil
import sys
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests import test_delegated_pipeline_integrity as integrity
from tools import evidence_retention, workflow_codex


ROOT = Path(__file__).resolve().parents[1]


def _main_output(arguments: list[str]) -> tuple[int, str]:
    stdout = io.StringIO()
    old_argv = sys.argv
    try:
        sys.argv = ["workflow_codex.py", *arguments]
        with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
            code = workflow_codex.main()
    finally:
        sys.argv = old_argv
    return code, stdout.getvalue()


def _close_fixture(
    root: Path,
    final: str,
    *,
    cards: tuple[str, ...] = ("IMPL-8", "IMPL-9"),
    shared_executor_commit: bool = False,
    shared_fix_commit: bool = False,
    base_control: bool = False,
):
    from tests import test_delegated_pipeline_integrity as integrity

    build = integrity._close_fixture
    original_git = integrity._git

    def git_with_card_subjects(worktree: Path, *arguments: str) -> str:
        rewritten = [
            re.sub(r"^deliver (IMPL-\d+)", r"deliver \1 [\1]", argument)
            .replace("deliver cards", f"deliver cards [{', '.join(cards)}]")
            .replace("fix shared cards", f"fix shared cards [{', '.join(cards)}]")
            for argument in arguments
        ]
        return original_git(worktree, *rewritten)

    with patch.object(integrity, "_git", side_effect=git_with_card_subjects):
        return build(
            root,
            final,
            cards=cards,
            shared_executor_commit=shared_executor_commit,
            shared_fix_commit=shared_fix_commit,
            base_control=base_control,
        )


def _write_table(prefix: str, rows: list[str]) -> None:
    table = (
        "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
        "|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
    )
    Path(prefix + ".integration.md").write_text(table, encoding="utf-8")


def _row_line(cells) -> str:
    """Render parsed cells back to a table line, re-escaping the pipes the reader unescaped."""
    return (
        "| "
        + " | ".join(cell.replace("\\", "\\\\").replace("|", "\\|") for cell in cells)
        + " |"
    )


def _no_delivery_fixture(
    root: Path,
    final: str,
    *,
    cards: tuple[str, ...] = ("IMPL-8",),
    measure_only: tuple[str, ...] = (),
) -> tuple[dict[str, object], str]:
    agent, original_table = _close_fixture(root, final, cards=cards)
    spec_path = Path(agent["workflow_executor"])
    spec = workflow_codex.read_spec(spec_path)
    original_rows = workflow_codex._table_rows(original_table)
    base = original_rows[-1][5]
    spec["base"] = base
    spec_path.write_text(json.dumps(spec), encoding="utf-8")

    prefix = spec["prefix"]
    output_path = Path(prefix + ".out")
    output_lines = [
        "CODEX-DELIVERY=[]" if line.startswith("CODEX-DELIVERY=") else line
        for line in output_path.read_text(encoding="utf-8").splitlines()
    ]
    output_path.write_text("\n".join(output_lines) + "\n", encoding="utf-8")
    digest = hashlib.sha256(output_path.read_bytes()).hexdigest()
    Path(prefix + ".done").write_text(digest + "\n", encoding="utf-8")
    Path(prefix + ".launcher-return.txt").unlink()

    rows = []
    for card in cards:
        rows.extend(
            [
                f"| {card} | test | focused test | 0 | PASS | none | {base} |",
                f"| {card} | reading | focused reading | 0 | PASS | none | {base} |",
            ]
        )
        if card in measure_only:
            rows.append(
                f"| {card} | measure-only | no delivered paths | 0 | unchanged | none | {base} |"
            )
    _write_table(prefix, rows)
    return agent, base


def _launcher_return(final: str) -> str:
    return (
        f"CODEX-OUT-SHA256={'0' * 64}\n"
        "CODEX-EXIT=0\nWRAPPER-EXIT=0\nCODEX-DELIVERY=[]\n"
        f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\n"
    )


def _workflow_script(cards: tuple[str, ...]) -> str:
    stages = [
        {
            "role": role,
            "label": f"{role}:test",
            "model": "gpt-6-luna",
            "effort": "max",
            "model_evidence": {},
            "prompt": role,
        }
        for role in workflow_codex.STAGE_ROLES
    ]
    with (
        patch("tools.claude_models.require_pair"),
        patch("tools.claude_models.expires_at", return_value=3_000_000_000_000),
    ):
        return workflow_codex.render_workflow(
            guide=Path("guide.md"),
            wave=2,
            agents=[{"cards": list(cards), "stages": stages}],
        )


def _node_workflow_result(script: str, responses: list[str]) -> dict[str, object]:
    harness = (
        "const args = {launchedAt: 1000000000000};\n"
        "const phase = () => {};\n"
        "const parallel = (tasks) => Promise.all(tasks.map((task) => task()));\n"
        f"const responses = {json.dumps(responses)}; let index = 0; const seen = [];\n"
        "const agent = async (prompt, options) => { seen.push(options); return responses[index++]; };\n"
        "(async () => {\n"
        + script.replace("export const meta =", "const meta =")
        + "\n})().then((value) => console.log(JSON.stringify({value, seen})))"
        ".catch((error) => { console.error(error); process.exitCode = 1; });\n"
    )
    result = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(result.stderr + result.stdout)
    return json.loads(result.stdout)


class ExecutorReportTests(unittest.TestCase):
    def test_executor_report_reads_trailing_and_repeated_headers(self):
        body = "**IMPL-1 — OK.** Did it.\n**IMPL-2 — OK.** Did that.\n"
        for report in (
            "**Agent 1 — Workstream A: complete.** The six-file change is ready for integration\n"
            + body,
            "Agent 1 — Workstream A: complete\n"
            + body
            + "\nSummary\nAgent 1 — Workstream A: complete\n",
        ):
            with self.subTest(report=report):
                statuses, state = workflow_codex._executor_report_lines(
                    report, ["IMPL-1", "IMPL-2"]
                )
                self.assertEqual(statuses, {"IMPL-1": "OK", "IMPL-2": "OK"})
                self.assertEqual(state, "complete")

    def test_executor_report_preserves_conflict_refusals(self):
        cases = (
            (
                "IMPL-1: OK\nIMPL-1: FAILED\nTerminal state: complete",
                "DELEGATED_EXECUTOR_STATUS: duplicate card status IMPL-1",
            ),
            (
                "Agent 1 — Workstream A: complete\n"
                "Agent 1 — Workstream A: blocked\n"
                "IMPL-1: OK",
                "DELEGATED_EXECUTOR_STATUS: duplicate terminal state",
            ),
            (
                "IMPL-1: OK\nTerminal state: complete\nTerminal state: blocked",
                "DELEGATED_EXECUTOR_STATUS: duplicate terminal state",
            ),
        )
        for report, expected in cases:
            with (
                self.subTest(report=report),
                self.assertRaisesRegex(ValueError, expected),
            ):
                workflow_codex._executor_report_lines(report, ["IMPL-1"])

    def test_all_measure_only_reads_each_card_status_position_once(self):
        for final, expected in (
            # A summary repeating the status, or a reading the card leads, adds nothing.
            (
                "IMPL-8: OK — measure-only\nTerminal state: complete\n"
                "### Summary\n- IMPL-8: OK — measure-only",
                True,
            ),
            (
                "IMPL-8: OK — measure-only\n- IMPL-8: `reading ran`\n"
                "Terminal state: complete",
                True,
            ),
            # Nor does a later line declare measure-only for a plain status.
            (
                "IMPL-8: OK\n### Summary\n- IMPL-8: OK — measure-only\n"
                "Terminal state: complete",
                False,
            ),
        ):
            with self.subTest(final=final):
                self.assertEqual(
                    workflow_codex._all_measure_only(
                        f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\n", ["IMPL-8"]
                    ),
                    expected,
                )

    def test_final_block_lines_reads_a_relayed_out_header(self):
        final = (
            "**Agent 1 — Workstream A: complete.** The change is ready for integration\n"
            "IMPL-1: OK\nIMPL-2: OK\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "codex-A.out"
            output.write_text(
                "launcher output\nCODEX-FINAL-BEGIN\n"
                + final
                + "CODEX-FINAL-END\nlauncher footer\n",
                encoding="utf-8",
            )
            result = workflow_codex.final_block_lines(
                output.read_text(encoding="utf-8"),
                ["IMPL-1", "IMPL-2"],
                require_complete=True,
            )
        self.assertEqual(result, ({"IMPL-1": "OK", "IMPL-2": "OK"}, "complete"))


class HeadingMarkedFinalBlockTests(unittest.TestCase):
    """The generated pipeline's line reader and `_report_line` read a decorated status alike."""

    @classmethod
    def pipeline_lines(cls) -> tuple[str, str]:
        script = workflow_codex.render_workflow(
            guide=Path("g.md"), wave=1, agents=[]
        ).splitlines()
        normaliser = next(
            line
            for line in script
            if "lines" in line.split() and "finalBlock" in line.split()
        )
        requirement = next(
            line
            for line in script
            if "executorRequiresFix" in line.split() and "terminalState" in line.split()
        )
        return normaliser, requirement

    def owes_fix(self, final_block: str) -> bool:
        normaliser, requirement = self.pipeline_lines()
        probe = (
            f"const finalBlock = {json.dumps(final_block)}; "
            "const terminalState = 'complete'; let executorRequiresFix = false;\n"
            f"{normaliser}\n{requirement}\nconsole.log(executorRequiresFix);\n"
        )
        result = subprocess.run(
            ["node", "-e", probe], capture_output=True, text=True, check=True
        )
        return result.stdout.strip() == "true"

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated pipeline")
    def test_the_fix_stage_is_owed_exactly_when_the_python_reader_reads_failed(self):
        for line, failed in (
            ("### IMPL-13: FAILED", True),
            ("## IMPL-2 \u2014 FAILED", True),
            ("- **IMPL-3**: FAILED", True),
            ("IMPL-4: OK", False),
            ("### IMPL-1: OK", False),
            ("#IMPL-13: FAILED", False),
        ):
            with self.subTest(line=line):
                statuses, _state = workflow_codex._executor_report_lines(
                    line + "\nTerminal state: complete", [], require_complete=False
                )
                self.assertEqual(
                    failed, "FAILED" in statuses.values(), "the Python reader"
                )
                self.assertEqual(failed, self.owes_fix(line), "the generated reader")


class DelegatedCardAdmissionTests(unittest.TestCase):
    def test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card(
        self,
    ):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, original_table = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK — measure-only\nTerminal state: complete",
                cards=("IMPL-8", "IMPL-9"),
            )
            spec = workflow_codex.read_spec(Path(agent["workflow_executor"]))
            (Path(spec["worktree"]) / "tests").mkdir()
            (Path(spec["worktree"]) / "tests/test_lightweight_contract.py").write_text(
                "class Fixture: pass\n", encoding="utf-8"
            )
            original_rows = workflow_codex._table_rows(original_table)
            final_commit = next(
                row[5]
                for row in original_rows
                if row[0] == "IMPL-9" and row[1] == "test"
            )
            base = spec["base"]
            sweep_row = (
                "IMPL-8",
                "test",
                workflow_codex.CORPUS_CHECK,
                "0",
                "PASS",
                final_commit,
                final_commit,
            )
            measure_only_row = (
                "IMPL-9",
                "measure-only",
                "no delivered paths",
                "0",
                "unchanged",
                "none",
                base,
            )
            original_collect = workflow_codex.collect

            def collect_test_delivery(spec_path):
                receipt = original_collect(spec_path)
                receipt["delivery_paths"] = ["tests/changed.py"]
                receipt["no_delivery"] = False
                return receipt

            def write_rows(include_sweep):
                _write_table(
                    spec["prefix"],
                    [
                        *([_row_line(sweep_row)] if include_sweep else []),
                        *(_row_line(row) for row in original_rows),
                        _row_line(measure_only_row),
                    ],
                )

            integrity.record_corpus_check(spec, commit=final_commit)

            with patch.object(
                workflow_codex, "collect", side_effect=collect_test_delivery
            ):
                write_rows(True)
                admitted = workflow_codex.close_receipts({"agents": [agent]})
                self.assertEqual((len(admitted), admitted.refusals), (1, []))
                self.assertEqual(
                    [row["card"] for row in admitted[0]["commits"] if row.get("card")],
                    ["IMPL-8", "IMPL-9"],
                )

                write_rows(False)
                without_table_row = workflow_codex.close_receipts({"agents": [agent]})
                self.assertEqual(
                    (len(without_table_row), without_table_row.refusals), (1, [])
                )

                integrity.corpus_ledger_path(spec).unlink()
                write_rows(True)
                table_only = workflow_codex.close_receipts({"agents": [agent]})

        self.assertEqual(len(table_only), 0)
        self.assertEqual(table_only.refusals[0]["cards"], ["IMPL-8", "IMPL-9"])
        self.assertEqual(
            table_only.refusals[0]["reason"],
            f"DELEGATED_REMEASUREMENT_REQUIRED: {workflow_codex.CORPUS_CHECK} must have a successful test row at workstream final commit {final_commit} in the tools/writer_checks.py ledger",
        )

    def test_timeout_wrapped_corpus_ledger_record_is_admitted(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, original_table = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
                cards=("IMPL-8", "IMPL-9"),
            )
            spec = workflow_codex.read_spec(Path(agent["workflow_executor"]))
            test_module = Path(spec["worktree"]) / "tests/test_lightweight_contract.py"
            test_module.parent.mkdir()
            test_module.write_text("class Fixture: pass\n", encoding="utf-8")
            original_rows = workflow_codex._table_rows(original_table)
            final_commit = subprocess.check_output(
                ["git", "-C", spec["worktree"], "rev-parse", "HEAD"], text=True
            ).strip()
            original_collect = workflow_codex.collect

            def collect_test_delivery(spec_path):
                receipt = original_collect(spec_path)
                receipt["delivery_paths"] = ["tests/changed.py"]
                receipt["no_delivery"] = False
                return receipt

            outcomes = []
            with patch.object(
                workflow_codex, "collect", side_effect=collect_test_delivery
            ):
                for command in (
                    ["timeout", "1800", *workflow_codex.CORPUS_CHECK.split()],
                    [
                        "env",
                        "TMPDIR=/private/tmp",
                        *workflow_codex.CORPUS_CHECK.split(),
                    ],
                    [
                        "/other/python3",
                        "-m",
                        "unittest",
                        "tests.test_lightweight_contract",
                    ],
                ):
                    integrity.record_corpus_check(
                        spec, command=command, commit=final_commit
                    )
                    _write_table(
                        spec["prefix"],
                        [
                            *(_row_line(line) for line in original_rows),
                            _row_line(
                                (
                                    "IMPL-9",
                                    "test",
                                    " ".join(command),
                                    "0",
                                    "PASS",
                                    final_commit,
                                    final_commit,
                                )
                            ),
                        ],
                    )
                    closed = workflow_codex.close_receipts({"agents": [agent]})
                    outcomes.append((len(closed), len(closed.refusals)))

        self.assertEqual(outcomes, [(1, 0), (1, 0), (0, 1)])

    def test_final_corpus_sweep_rejects_failure_and_earlier_measurement(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, original_table = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
                cards=("IMPL-8", "IMPL-9"),
            )
            spec = workflow_codex.read_spec(Path(agent["workflow_executor"]))
            test_module = Path(spec["worktree"]) / "tests/test_lightweight_contract.py"
            test_module.parent.mkdir()
            test_module.write_text("class Fixture: pass\n", encoding="utf-8")
            original_rows = workflow_codex._table_rows(original_table)
            first_commit = next(row[5] for row in original_rows if row[1] == "test")
            worktree = Path(spec["worktree"])
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(worktree),
                    "commit",
                    "--allow-empty",
                    "-qm",
                    "later fix [IMPL-8]\n\n"
                    "Executed-by: codex gpt-6-luna max (delegated)",
                ],
                check=True,
            )
            final_commit = subprocess.check_output(
                ["git", "-C", str(worktree), "rev-parse", "HEAD"], text=True
            ).strip()
            original_collect = workflow_codex.collect

            def collect_test_delivery(spec_path):
                receipt = original_collect(spec_path)
                receipt["delivery_paths"] = ["tests/changed.py"]
                receipt["no_delivery"] = False
                return receipt

            def write_sweep(exit_code, measured_at):
                integrity.record_corpus_check(
                    spec,
                    command=workflow_codex.CORPUS_CHECK.split(),
                    commit=measured_at,
                    exit_code=exit_code,
                )
                _write_table(
                    spec["prefix"],
                    [
                        _row_line(
                            (
                                "IMPL-8",
                                "test",
                                workflow_codex.CORPUS_CHECK,
                                str(exit_code),
                                "PASS" if exit_code == 0 else "FAIL",
                                measured_at,
                                measured_at,
                            )
                        ),
                        *(_row_line(row) for row in original_rows),
                    ],
                )

            with patch.object(
                workflow_codex, "collect", side_effect=collect_test_delivery
            ):
                for exit_code, measured_at in ((1, final_commit), (0, first_commit)):
                    with self.subTest(exit_code=exit_code, measured_at=measured_at):
                        write_sweep(exit_code, measured_at)
                        refused = workflow_codex.close_receipts({"agents": [agent]})
                        self.assertEqual((len(refused), len(refused.refusals)), (0, 1))
                        self.assertEqual(
                            refused.refusals[0]["cards"], ["IMPL-8", "IMPL-9"]
                        )
                        self.assertIn(
                            workflow_codex.CORPUS_CHECK, refused.refusals[0]["reason"]
                        )
                        self.assertIn(final_commit, refused.refusals[0]["reason"])

    def test_malformed_table_off_base_row_and_shared_executor_commit_are_admitted(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
                cards=("IMPL-8", "IMPL-9"),
                shared_executor_commit=True,
            )
            spec = workflow_codex.read_spec(Path(agent["workflow_executor"]))
            test_module = Path(spec["worktree"]) / "tests/test_lightweight_contract.py"
            test_module.parent.mkdir()
            test_module.write_text("class Fixture: pass\n", encoding="utf-8")
            commit = subprocess.check_output(
                ["git", "-C", spec["worktree"], "rev-parse", "HEAD"], text=True
            ).strip()
            original_collect = workflow_codex.collect

            def collect_test_delivery(spec_path):
                receipt = original_collect(spec_path)
                receipt["delivery_paths"] = ["tests/changed.py"]
                receipt["no_delivery"] = False
                return receipt

            _write_table(
                spec["prefix"],
                [
                    "| malformed | row |",
                    _row_line(
                        (
                            "IMPL-8",
                            "test",
                            "focused test outside the workstream",
                            "0",
                            "PASS",
                            "f" * 40,
                            "f" * 40,
                        )
                    ),
                    _row_line(
                        (
                            "IMPL-8",
                            "test",
                            workflow_codex.CORPUS_CHECK,
                            "0",
                            "PASS",
                            commit,
                            commit,
                        )
                    ),
                ],
            )
            integrity.record_corpus_check(spec, commit=commit)
            with patch.object(
                workflow_codex, "collect", side_effect=collect_test_delivery
            ):
                closed = workflow_codex.close_receipts({"agents": [agent]})

        self.assertEqual((len(closed), closed.refusals), (1, []))
        self.assertEqual(closed[0]["commits"][0]["card"], None)
        self.assertEqual(closed[0]["commits"][0]["cards"], ["IMPL-8", "IMPL-9"])

    def test_executor_failed_card_without_fixed_by_commit_is_admitted(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: FAILED\nTerminal state: complete",
                cards=("IMPL-8",),
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})

        self.assertEqual((len(closed), closed.refusals), (1, []))
        self.assertEqual(
            [row["card"] for row in closed[0]["commits"] if row.get("card")],
            ["IMPL-8"],
        )

    def test_no_delivery_all_measure_only_is_admitted_and_recorded(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, base = _no_delivery_fixture(
                Path(directory),
                "IMPL-8: OK — measure-only\nTerminal state: complete",
                measure_only=("IMPL-8",),
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
            close_path = workflow_codex.write_close_record(
                Path(agent["workflow_executor"]).parent, closed
            )
            record = json.loads(close_path.read_text(encoding="utf-8"))

        self.assertEqual((len(closed), closed.refusals), (1, []))
        receipt = closed[0]
        self.assertEqual(receipt["delivery_paths"], [])
        self.assertEqual(receipt["commits"], [])
        rows = [
            row
            for row in workflow_codex._table_rows(receipt["remeasurement_table"])
            if row[0] == "IMPL-8"
        ]
        self.assertEqual(
            [row[1] for row in rows],
            ["test", "reading", "measure-only"],
        )
        self.assertEqual([row[6] for row in rows], [base, base, base])
        self.assertTrue(receipt["out_sha256"])
        self.assertEqual(record["partial_result"]["status"], "complete")
        self.assertEqual(
            record["partial_result"]["admitted_workstreams"],
            ["Agent 2 — Workstream B"],
        )
        self.assertEqual(
            [
                row
                for row in workflow_codex._table_rows(
                    record["delegated_execution"][0]["remeasurement_table"]
                )
                if row[0] == "IMPL-8" and row[1] == "measure-only"
            ],
            [
                (
                    "IMPL-8",
                    "measure-only",
                    "no delivered paths",
                    "0",
                    "unchanged",
                    "none",
                    base,
                )
            ],
        )

    def test_no_delivery_refusals_keep_mixed_and_failed_rules(self):
        cases = (
            (
                "mixed cards",
                "IMPL-8: OK — measure-only\nIMPL-9: OK\nTerminal state: complete",
                ("IMPL-8", "IMPL-9"),
                ("IMPL-8",),
                "DELEGATED_NO_DELIVERY: executor delivered no changed or untracked paths",
            ),
            (
                "failed executor",
                "IMPL-8: FAILED\nTerminal state: complete",
                ("IMPL-8",),
                ("IMPL-8",),
                "DELEGATED_NO_DELIVERY: executor delivered no changed or untracked paths",
            ),
        )
        for name, final, cards, measure_only, expected in cases:
            with (
                self.subTest(case=name),
                tempfile.TemporaryDirectory(
                    dir=evidence_retention.provision_kind(ROOT, "scratch")
                ) as directory,
            ):
                agent, _ = _no_delivery_fixture(
                    Path(directory),
                    final,
                    cards=cards,
                    measure_only=measure_only,
                )
                closed = workflow_codex.close_receipts({"agents": [agent]})

            self.assertEqual(len(closed), 0)
            self.assertEqual(closed.refusals[0]["reason"], expected)

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_generated_workflow_continues_only_for_all_measure_only_cards(self):
        cases = (
            (
                ("IMPL-8", "IMPL-9"),
                "IMPL-8: OK — measure-only\n"
                "IMPL-9: OK — measure-only\n"
                "Terminal state: complete",
                ["launcher:test", "integrator:test"],
            ),
            (
                ("IMPL-8", "IMPL-9"),
                "IMPL-8: OK — measure-only\nIMPL-9: OK\nTerminal state: complete",
                ["launcher:test"],
            ),
        )
        for cards, final, expected_stages in cases:
            with self.subTest(final=final):
                output = _node_workflow_result(
                    _workflow_script(cards),
                    [_launcher_return(final), "integrated\nREMEASUREMENT=PASS"],
                )
                seen = [stage["label"] for stage in output["seen"]]
                self.assertEqual(seen, expected_stages)
                if len(expected_stages) == 1:
                    self.assertEqual(
                        output["value"][0]["status"], "DELEGATED_NO_DELIVERY"
                    )
                else:
                    self.assertEqual(len(output["value"][0]), 2)

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_generated_workflow_counts_a_repeated_measure_only_status_once(self):
        final = (
            "IMPL-8: OK — measure-only\nIMPL-9: OK — measure-only\n"
            "Terminal state: complete\n### Summary\n"
            "- IMPL-8: OK — measure-only\n- IMPL-9: OK — measure-only"
        )
        output = _node_workflow_result(
            _workflow_script(("IMPL-8", "IMPL-9")),
            [_launcher_return(final), "integrated\nREMEASUREMENT=PASS"],
        )
        self.assertEqual(
            [stage["label"] for stage in output["seen"]],
            ["launcher:test", "integrator:test"],
        )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_a_relay_that_drops_the_final_end_marker_reaches_the_integrator(self):
        # Run c30-gu-r2-w1: the launcher relayed `.out` without its last line,
        # CODEX-FINAL-END, so no final block parsed and a measure-only workstream
        # returned DELEGATED_NO_DELIVERY before the integrator could run collect.
        relayed = _launcher_return(
            "IMPL-8: OK — measure-only\nIMPL-9: OK — measure-only\n"
            "Terminal state: complete"
        ).replace("CODEX-FINAL-END\n", "")
        output = _node_workflow_result(
            _workflow_script(("IMPL-8", "IMPL-9")),
            [relayed, "integrated\nREMEASUREMENT=PASS", "fixed"],
        )
        self.assertEqual(
            [stage["label"] for stage in output["seen"]],
            ["launcher:test", "integrator:test", "fix:test"],
        )

    def test_no_delivery_measure_only_resume_reaches_the_integrator(self):
        from tools import wave_driver

        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _no_delivery_fixture(
                Path(directory),
                "IMPL-8: OK — measure-only\nTerminal state: complete",
                measure_only=("IMPL-8",),
            )
            spec_path = Path(agent["workflow_executor"])
            spec = workflow_codex.read_spec(spec_path)
            spec.update(
                {
                    "guide": str(spec_path.parent / "guide.md"),
                    "wave": 2,
                    "agent": "Agent 2 — Workstream B",
                }
            )
            Path(spec["guide"]).write_text("guide fixture\n", encoding="utf-8")
            spec_path.write_text(json.dumps(spec), encoding="utf-8")

            routes = []
            for role in workflow_codex.STAGE_ROLES:
                brief = spec_path.parent / f"{role}.md"
                brief.write_text(role, encoding="utf-8")
                routes.append(
                    {
                        "role": role,
                        "label": f"{role}:test",
                        "model": "gpt-6-luna",
                        "effort": "max",
                        "model_evidence": {},
                        "brief": str(brief),
                        "brief_sha256": hashlib.sha256(brief.read_bytes()).hexdigest(),
                        "prompt": role,
                    }
                )
            (spec_path.parent / wave_driver.CALLS_NAME).write_text(
                json.dumps(
                    [
                        {
                            "workflow_executor": str(spec_path),
                            "workflow_stages": routes,
                        }
                    ]
                ),
                encoding="utf-8",
            )
            fake_agent = SimpleNamespace(plan=SimpleNamespace(name=spec["agent"]))
            with (
                patch("tools.claude_models.capture", return_value={}),
                patch("tools.claude_models.require_pair"),
                patch("tools.claude_models.expires_at", return_value=3_000_000_000_000),
                patch("tools.wave_driver.read_wave_agents", return_value=(fake_agent,)),
                patch.object(workflow_codex, "stages", return_value=routes),
            ):
                resumed = workflow_codex.resume_workflow(
                    spec_path, from_role="integrator", catalogue=Path("unused")
                )

            script = resumed.read_text(encoding="utf-8")
            pipeline = json.loads(
                re.search(
                    r"const PIPELINES = (\[.*?\]);\nconst INITIAL_RETURNS",
                    script,
                    re.DOTALL,
                ).group(1)
            )
            returns = json.loads(
                re.search(
                    r"^const INITIAL_RETURNS = (.*);$", script, re.MULTILINE
                ).group(1)
            )
            self.assertEqual(
                [stage["role"] for stage in pipeline[0]], ["integrator", "fix"]
            )
            final = (
                returns[0]
                .split("CODEX-FINAL-BEGIN\n", 1)[1]
                .split("\nCODEX-FINAL-END\n", 1)[0]
            )
            self.assertEqual(
                final,
                "IMPL-8: OK — measure-only\nTerminal state: complete",
            )

    def test_no_test_owed_admits_documentation_card_and_requires_reason_and_reading(
        self,
    ):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, original_table = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
            )
            original_rows = workflow_codex._table_rows(original_table)
            commits = {
                row[0]: (row[5], row[6]) for row in original_rows if row[1] == "test"
            }
            rows = [
                "| IMPL-8 | no-test-owed | Documentation card DoD names no test | 0 | no test owed | "
                f"{commits['IMPL-8'][0]} | {commits['IMPL-8'][1]} |",
                "| IMPL-8 | reading | documentation effect | 0 | PASS | "
                f"{commits['IMPL-8'][0]} | {commits['IMPL-8'][1]} |",
                "| IMPL-9 | test | focused test | 0 | PASS | "
                f"{commits['IMPL-9'][0]} | {commits['IMPL-9'][1]} |",
                "| IMPL-9 | reading | focused reading | 0 | PASS | "
                f"{commits['IMPL-9'][0]} | {commits['IMPL-9'][1]} |",
            ]
            prefix = workflow_codex.read_spec(Path(agent["workflow_executor"]))[
                "prefix"
            ]
            _write_table(prefix, rows)
            closed = workflow_codex.close_receipts({"agents": [agent]})
            self.assertEqual(
                [receipt["workstream"] for receipt in closed],
                ["Agent 2 — Workstream B"],
            )
            self.assertEqual(closed.refusals, [])

    def test_test_and_no_test_owed_rows_admit_card_and_later_card(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, original_table = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
            )
            commits = {
                row[0]: (row[5], row[6])
                for row in workflow_codex._table_rows(original_table)
                if row[1] == "test"
            }
            rows = []
            for card in ("IMPL-8", "IMPL-9"):
                commit, measured_at = commits[card]
                rows.extend(
                    (
                        f"| {card} | test | focused test | 0 | PASS | {commit} | {measured_at} |",
                        f"| {card} | reading | focused reading | 0 | PASS | {commit} | {measured_at} |",
                    )
                )
            commit, measured_at = commits["IMPL-8"]
            rows.append(
                "| IMPL-8 | no-test-owed | DoD edge case not testable | 0 | "
                f"no test owed | {commit} | {measured_at} |"
            )
            prefix = workflow_codex.read_spec(Path(agent["workflow_executor"]))[
                "prefix"
            ]
            _write_table(prefix, rows)
            closed = workflow_codex.close_receipts({"agents": [agent]})

        self.assertEqual(closed.refusals, [])
        self.assertEqual(len(closed), 1)
        self.assertEqual(
            {row["card"] for row in closed[0]["commits"] if row.get("card")},
            {"IMPL-8", "IMPL-9"},
        )

    def test_card_subjects_control_failed_card_fix_attribution_not_table_cells(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, original_table = _close_fixture(
                Path(directory),
                "IMPL-8: FAILED\nTerminal state: complete",
                cards=("IMPL-8",),
                shared_fix_commit=True,
            )
            spec = workflow_codex.read_spec(Path(agent["workflow_executor"]))
            commits = subprocess.check_output(
                ["git", "rev-list", "--reverse", f"{spec['base']}..HEAD"],
                cwd=spec["worktree"],
                text=True,
            ).splitlines()
            executor_commit, fix_commit = commits
            base_rows = workflow_codex._table_rows(original_table)
            for commit in (fix_commit, executor_commit):
                rows = [_row_line((*row[:5], commit, row[6])) for row in base_rows]
                _write_table(spec["prefix"], rows)
                admitted = workflow_codex.close_receipts({"agents": [agent]})
                self.assertEqual(len(admitted), 1)
                self.assertEqual(admitted[0]["commits"][0]["card"], "IMPL-8")
                self.assertEqual(admitted.refusals, [])

            _write_table(spec["prefix"], [_row_line(row) for row in base_rows])
            split = workflow_codex.close_receipts({"agents": [agent]})
            self.assertEqual(len(split), 1)
            self.assertEqual(
                [item["card"] for item in split[0]["commits"]],
                ["IMPL-8", "IMPL-8"],
            )
            self.assertEqual(split.refusals, [])

    def test_lightweight_corpus_row_is_required_for_test_path_delivery(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, original_table = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nTerminal state: complete",
                cards=("IMPL-8",),
            )
            spec = workflow_codex.read_spec(Path(agent["workflow_executor"]))
            test_module = Path(spec["worktree"]) / "tests/test_lightweight_contract.py"
            test_module.parent.mkdir()
            test_module.write_text("class Fixture: pass\n", encoding="utf-8")
            original_rows = [
                item
                for item in workflow_codex._table_rows(original_table)
                if item[0].startswith("IMPL-")
            ]
            row = original_rows[0]
            final_commit = row[6]
            reading_row = next(item for item in original_rows if item[1] == "reading")
            original_collect = workflow_codex.collect

            def collect_test_delivery(spec_path):
                receipt = original_collect(spec_path)
                receipt["delivery_paths"] = ["tests/changed.py"]
                receipt["no_delivery"] = False
                return receipt

            def write_rows(extra_rows):
                _write_table(
                    spec["prefix"],
                    [
                        *extra_rows,
                        *(_row_line(item) for item in original_rows),
                    ],
                )

            successful_row = (
                f"| IMPL-8 | test | {workflow_codex.CORPUS_CHECK} | 0 | PASS | "
                f"{row[5]} | {row[6]} |"
            )
            no_test_owed_row = (
                f"| IMPL-8 | no-test-owed | Corpus sweep required by delivery | 0 | "
                f"no additional test owed | {row[5]} | {row[6]} |"
            )
            failed_row = _row_line(
                (
                    "IMPL-8",
                    "test",
                    workflow_codex.CORPUS_CHECK,
                    "1",
                    "FAIL",
                    final_commit,
                    final_commit,
                )
            )
            integrity.record_corpus_check(spec, commit=final_commit)
            with patch.object(
                workflow_codex, "collect", side_effect=collect_test_delivery
            ):
                write_rows([successful_row])
                passed = workflow_codex.close_receipts({"agents": [agent]})
                self.assertEqual((len(passed), passed.refusals), (1, []))

                _write_table(
                    spec["prefix"],
                    [successful_row, no_test_owed_row, _row_line(reading_row)],
                )
                passed_with_no_test_owed = workflow_codex.close_receipts(
                    {"agents": [agent]}
                )
                self.assertEqual(
                    (len(passed_with_no_test_owed), passed_with_no_test_owed.refusals),
                    (1, []),
                )

                integrity.record_corpus_check(spec, commit=final_commit, exit_code=1)
                write_rows([failed_row])
                failed = workflow_codex.close_receipts({"agents": [agent]})
                self.assertEqual(len(failed), 0)
                self.assertEqual(
                    failed.refusals[0]["reason"],
                    f"DELEGATED_REMEASUREMENT_REQUIRED: {workflow_codex.CORPUS_CHECK} must have a successful test row at workstream final commit {final_commit} in the tools/writer_checks.py ledger",
                )

                integrity.record_corpus_check(spec, commit=spec["base"], exit_code=0)
                earlier = workflow_codex.close_receipts({"agents": [agent]})
                self.assertEqual(len(earlier), 0)
                self.assertEqual(
                    earlier.refusals[0]["reason"],
                    f"DELEGATED_REMEASUREMENT_REQUIRED: {workflow_codex.CORPUS_CHECK} must have a successful test row at workstream final commit {final_commit} in the tools/writer_checks.py ledger",
                )

                integrity.corpus_ledger_path(spec).unlink()
                write_rows([successful_row])
                table_only = workflow_codex.close_receipts({"agents": [agent]})
                self.assertEqual(len(table_only), 0)

    def test_close_writes_complete_for_all_executor_statuses(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
            complete_path = workflow_codex.write_close_record(
                Path(agent["workflow_executor"]).parent, closed
            )
            complete = json.loads(complete_path.read_text(encoding="utf-8"))
        self.assertEqual(complete["partial_result"]["status"], "complete")
        self.assertEqual(
            {row["card"] for row in complete["delegated_execution"][0]["commits"]},
            {"IMPL-8", "IMPL-9"},
        )

        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: FAILED\nIMPL-9: FAILED\nTerminal state: complete",
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
            complete_path = workflow_codex.write_close_record(
                Path(agent["workflow_executor"]).parent, closed
            )
            failed_status = json.loads(complete_path.read_text(encoding="utf-8"))
        self.assertEqual((len(closed), closed.refusals), (1, []))
        self.assertEqual(failed_status["partial_result"]["status"], "complete")


class ThreadListingTests(unittest.TestCase):
    def test_threads_lists_both_event_names_and_pending_workers(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            spec = run_dir / "codex-A.launch.json"
            (run_dir / "codex-A.events.jsonl").write_text(
                "{partial event\n"
                + json.dumps({"type": "thread.started", "thread_id": "TID-A"})
                + "\n"
                + json.dumps({"type": "thread.started", "thread_id": "later"})
                + "\n",
                encoding="utf-8",
            )
            (run_dir / "codex-B.events.jsonl").write_text(
                json.dumps({"type": "turn.started"}) + "\n", encoding="utf-8"
            )
            (run_dir / "agent-1-events.jsonl").write_text(
                json.dumps({"type": "thread.started", "thread_id": "TID-NATIVE"})
                + "\n",
                encoding="utf-8",
            )
            before = sorted(path.name for path in run_dir.iterdir())
            code, output = _main_output(["threads", "--spec", str(spec)])
            after = sorted(path.name for path in run_dir.iterdir())

        self.assertEqual(code, 0)
        self.assertEqual(
            output,
            "agent-1: codex://threads/TID-NATIVE\n"
            "codex-A: codex://threads/TID-A\n"
            "codex-B: pending\n",
        )
        self.assertEqual(before, after)

    def test_launch_threads_and_wait_keep_the_digest_bound_receipt(self):
        fixture_type = importlib.import_module(
            "tests.test_workflow_codex"
        ).WorkflowCodexTests
        fixture = fixture_type(
            "test_bounded_wait_requires_done_then_returns_stdout_verbatim"
        )
        fixture.setUp()
        try:
            prepared = fixture.prepare()
            spec_path = Path(prepared["agents"][0]["workflow_executor"])
            spec = workflow_codex.read_spec(spec_path)
            shutil.copyfile(spec["brief_source"], spec["stdin"])
            launch_code, launch_output = _main_output(
                ["launch", "--spec", str(spec_path)]
            )
            wait_code, wait_output = _main_output(
                ["wait", "--spec", str(spec_path), "--seconds", "30"]
            )
            threads_code, threads_output = _main_output(
                ["threads", "--spec", str(spec_path)]
            )
            spec = workflow_codex.read_spec(spec_path)
            output = Path(spec["prefix"] + ".out").read_bytes()
        finally:
            fixture.doCleanups()

        digest = hashlib.sha256(output).hexdigest()
        self.assertEqual((launch_code, launch_output), (0, "wrapper started\n"))
        self.assertEqual(wait_code, 0)
        self.assertEqual(
            wait_output, f"CODEX-OUT-SHA256={digest}\n{output.decode(errors='replace')}"
        )
        self.assertEqual(threads_code, 0)
        self.assertEqual(threads_output.count("codex://threads/"), 1)
        self.assertIn("codex://threads/fixture-thread", threads_output)


class DirectRunnerCloseTests(unittest.TestCase):
    """A direct-runner agent closes from the wrapper's disk receipt, with no relay."""

    FINAL = "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete"
    DIRECT_STAGES = [
        {"role": "integrator", "model": "gpt-6-luna", "effort": "max"},
        {"role": "fix", "model": "gpt-6-luna", "effort": "max"},
    ]

    def direct_fixture(self, root: Path):
        agent, table = _close_fixture(root, self.FINAL)
        spec = workflow_codex.read_spec(Path(agent["workflow_executor"]))
        Path(spec["prefix"] + ".launcher-return.txt").unlink()
        agent["stages"] = [dict(stage) for stage in self.DIRECT_STAGES]
        return agent, spec

    def test_a_direct_agent_closes_as_direct_runner_with_no_relay(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, spec = self.direct_fixture(Path(directory))
            closed = workflow_codex.close_receipts({"agents": [agent]})
            digest = hashlib.sha256(
                Path(spec["prefix"] + ".out").read_bytes()
            ).hexdigest()
            relay_exists = Path(spec["prefix"] + ".launcher-return.txt").exists()
        self.assertEqual((len(closed), closed.refusals, relay_exists), (1, [], False))
        self.assertEqual(
            {
                key: closed[0][key]
                for key in ("launcher_model", "executor_model", "out_sha256")
            },
            {
                "launcher_model": "direct-runner",
                "executor_model": "gpt-6.2-sol",
                "out_sha256": digest,
            },
        )

    def test_a_tampered_done_refuses_a_direct_close(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, spec = self.direct_fixture(Path(directory))
            Path(spec["prefix"] + ".done").write_text("0" * 64 + "\n", encoding="utf-8")
            closed = workflow_codex.close_receipts({"agents": [agent]})
        self.assertEqual(len(closed), 0)
        self.assertEqual(
            [row["reason"] for row in closed.refusals],
            ["DELEGATED_RETURN_INCOMPLETE: completion digest differs"],
        )

    def test_a_direct_no_delivery_run_with_an_unmeasured_card_refuses(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            agent, _ = _no_delivery_fixture(
                Path(directory), "IMPL-8: OK\nTerminal state: complete"
            )
            agent["stages"] = [dict(stage) for stage in self.DIRECT_STAGES]
            closed = workflow_codex.close_receipts({"agents": [agent]})
        self.assertEqual(
            [row["reason"] for row in closed.refusals],
            ["DELEGATED_NO_DELIVERY: executor delivered no changed or untracked paths"],
        )

    def test_a_historical_agent_keeps_the_relay_requirement_beside_a_direct_one(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(ROOT, "scratch")
        ) as directory:
            root = Path(directory)
            (root / "direct").mkdir()
            (root / "historical").mkdir()
            direct, _ = self.direct_fixture(root / "direct")
            direct["name"] = "Agent 1 — Workstream A"
            historical, _ = _close_fixture(root / "historical", self.FINAL)
            historical_spec = workflow_codex.read_spec(
                Path(historical["workflow_executor"])
            )
            relay = Path(historical_spec["prefix"] + ".launcher-return.txt")
            kept = relay.read_text()
            relay.unlink()
            both = workflow_codex.close_receipts({"agents": [direct, historical]})
            relay.write_text(kept, encoding="utf-8")
            restored = workflow_codex.close_receipts({"agents": [historical]})
        self.assertEqual(
            [(row["workstream"], row["launcher_model"]) for row in both],
            [("Agent 1 — Workstream A", "direct-runner")],
        )
        self.assertEqual(
            [(row["workstream"], row["reason"]) for row in both.refusals],
            [
                (
                    "Agent 2 — Workstream B",
                    "DELEGATED_RETURN_INCOMPLETE: no verbatim launcher return",
                )
            ],
        )
        self.assertEqual(
            [(row["launcher_model"], len(restored.refusals)) for row in restored],
            [("claude-haiku-5-5", 0)],
        )


if __name__ == "__main__":
    unittest.main()
