"""The Antigravity (`agy`) model mapping and the protected-step routes.

The mapping is the operator's decision (OP-01 of the antigravity-runtime source
report); these tests pin it row by row, check it against the live `agy models`
listing recorded on 2026-12-02, and prove that every protected delivery entry
point reaches its agy route with the `antigravity` runtime value: the writer
wave, report signing, the verifier, the outcome owner and the terminal owner.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools import agy_models as subject
from tools import (
    codex_wave,
    protected_runtime_record,
    round_close,
    terminal_owner,
    wave_driver,
)

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "agy_models.py"

#: `agy models` on mac-mini-bot, agy 1.5.22, 2026-12-02 (data rows only).
LIVE_LISTING = """Fetching available models...
gemini-4-neon-high\tGemini 4 Neon (High)
gemini-4-neon-xhigh\tGemini 4 Neon (XHigh)
gemini-4-neon-medium\tGemini 4 Neon (Medium)
gemini-4-neon-low\tGemini 4 Neon (Low)
gemini-4-carbon-medium\tGemini 4 Carbon (Medium)
gemini-4-carbon-high\tGemini 4 Carbon (High)
gemini-4-carbon-low\tGemini 4 Carbon (Low)
gemini-4-hydrogen-high\tGemini 4 Hydrogen (High)
gemini-4-hydrogen-xhigh\tGemini 4 Hydrogen (XHigh)
gemini-4-hydrogen-medium\tGemini 4 Hydrogen (Medium)
gemini-4-hydrogen-low\tGemini 4 Hydrogen (Low)
gemini-pro-orchestrator-neon\tOrchestrator (Neon)
gemini-pro-orchestrator\tOrchestrator (Carbon)
gemini-pro-orchestrator-argon\tOrchestrator (Argon)
claude-opus-5-5-low\tClaude Opus 5.5 (Low)
claude-opus-5-5-medium\tClaude Opus 5.5 (Medium)
claude-opus-5-5-high\tClaude Opus 5.5 (High)
claude-sonnet-5-5-low\tClaude Sonnet 5.5 (Low)
claude-sonnet-5-5-medium\tClaude Sonnet 5.5 (Medium)
claude-sonnet-5-5-high\tClaude Sonnet 5.5 (High)
"""

#: The operator mapping, amended 2026-12-02: Sonnet one Neon level below Opus.
EXPECTED_TABLE = [
    ("opus", "low", "gemini-4-neon-low"),
    ("opus", "medium", "gemini-4-neon-medium"),
    ("opus", "high", "gemini-4-neon-high"),
    ("opus", "xhigh", "gemini-4-neon-xhigh"),
    ("opus", "max", "gemini-4-neon-xhigh"),
    ("sonnet", "low", "gemini-4-neon-low"),
    ("sonnet", "medium", "gemini-4-neon-low"),
    ("sonnet", "high", "gemini-4-neon-medium"),
    ("sonnet", "xhigh", "gemini-4-neon-high"),
    ("sonnet", "max", "gemini-4-neon-high"),
    ("fable", "low", "gemini-4-carbon-low"),
    ("fable", "medium", "gemini-4-carbon-medium"),
    ("fable", "high", "gemini-4-carbon-high"),
    ("fable", "xhigh", "gemini-4-carbon-high"),
    ("fable", "max", "gemini-4-carbon-high"),
    ("haiku", "low", "gemini-4-hydrogen-low"),
    ("haiku", "medium", "gemini-4-hydrogen-medium"),
    ("haiku", "high", "gemini-4-hydrogen-high"),
    ("haiku", "xhigh", "gemini-4-hydrogen-xhigh"),
    ("haiku", "max", "gemini-4-hydrogen-xhigh"),
]


def run_quietly(call: object, *args: object) -> tuple[int, str]:
    stderr = io.StringIO()
    with redirect_stdout(io.StringIO()), redirect_stderr(stderr):
        code = call(*args)  # type: ignore[operator]
    return code, stderr.getvalue()


class MappingTests(unittest.TestCase):
    def test_the_table_is_the_operator_mapping(self) -> None:
        self.assertEqual(subject.table(), EXPECTED_TABLE)

    def test_every_row_resolves_against_the_live_listing(self) -> None:
        for family, effort, agy_id in EXPECTED_TABLE:
            with self.subTest(family=family, effort=effort):
                self.assertEqual(subject.resolve(family, effort, LIVE_LISTING), agy_id)

    def test_only_google_models_are_resolved(self) -> None:
        listed_claude = {
            agy_id
            for agy_id in subject.live_ids(LIVE_LISTING)
            if agy_id.startswith("claude-")
        }
        self.assertEqual(len(listed_claude), 6)
        resolved = {agy_id for _, _, agy_id in subject.table()}
        self.assertTrue(all(agy_id.startswith("gemini-") for agy_id in resolved))
        self.assertFalse(resolved & listed_claude)

    def test_a_claude_model_id_resolves_through_its_family(self) -> None:
        self.assertEqual(
            subject.resolve("claude-opus-5-5", "high"), "gemini-4-neon-high"
        )
        self.assertEqual(
            subject.resolve("claude-sonnet-5-5", "high"), "gemini-4-neon-medium"
        )
        self.assertEqual(
            subject.resolve("claude-fable-5-1", "xhigh"), "gemini-4-carbon-high"
        )
        self.assertEqual(
            subject.resolve("claude-haiku-5-5-20261001", "low"),
            "gemini-4-hydrogen-low",
        )

    def test_an_absent_id_is_refused_by_line_and_effort(self) -> None:
        listing = LIVE_LISTING.replace("gemini-4-carbon-high\t", "retired\t")
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            subject.resolve("fable", "max", listing)
        self.assertEqual(
            str(raised.exception),
            "AGY_MODEL_ABSENT: line 'carbon' at effort 'high' (gemini-4-carbon-high) "
            "is not in the live `agy models` listing",
        )

    def test_an_unmapped_family_and_an_unknown_effort_are_refused(self) -> None:
        with self.assertRaisesRegex(subject.AgyModelRefusal, "AGY_FAMILY_UNMAPPED"):
            subject.resolve("gpt-6-astra", "high")
        with self.assertRaisesRegex(subject.AgyModelRefusal, "AGY_EFFORT_UNKNOWN"):
            subject.resolve("opus", "ultra")

    def test_script_mode_resolves_without_repository_pythonpath(self) -> None:
        environment = os.environ.copy()
        root = ROOT.resolve()
        pythonpath = [
            value
            for value in environment.get("PYTHONPATH", "").split(os.pathsep)
            if value and Path(value).resolve() != root
        ]
        if pythonpath:
            environment["PYTHONPATH"] = os.pathsep.join(pythonpath)
        else:
            environment.pop("PYTHONPATH", None)
        with tempfile.TemporaryDirectory() as working_directory:
            listing = Path(working_directory) / "agy-models.txt"
            listing.write_text(LIVE_LISTING, encoding="utf-8")
            resolved = subprocess.run(
                [
                    sys.executable,
                    str(TOOL),
                    "resolve",
                    "--model",
                    "claude-sonnet-5-5",
                    "--effort",
                    "max",
                    "--models-file",
                    str(listing),
                ],
                cwd=working_directory,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            rows = subprocess.run(
                [sys.executable, str(TOOL), "table"],
                cwd=working_directory,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(resolved.returncode, 0, resolved.stderr)
        self.assertEqual(resolved.stdout, "gemini-4-neon-high\n")
        self.assertEqual(rows.returncode, 0, rows.stderr)
        self.assertEqual(
            rows.stdout.splitlines(),
            ["family\teffort\tagy model"] + ["\t".join(row) for row in EXPECTED_TABLE],
        )


class ProtectedStepRouteTests(unittest.TestCase):
    """Each protected entry point reaches its agy route with `antigravity` (OP-04)."""

    def test_writer_wave_prepare(self) -> None:
        # OP-04: the writer wave left the boundary; prepare is reached with the
        # agy route's runtime and listing, and nothing refuses it by step.
        with (
            tempfile.TemporaryDirectory() as records,
            patch.object(
                wave_driver, "prepare", return_value={"launch_input": "launch.json"}
            ) as prepared,
        ):
            code, stderr = run_quietly(
                wave_driver.main,
                ["prepare", "guide.md", "1", "HEAD", "--records-root", records]
                + ["--orchestrator-runtime", "antigravity"]
                + ["--agy-models", "agy-models.txt"],
            )
        self.assertEqual(
            (0, "", "antigravity", Path("agy-models.txt")),
            (
                code,
                stderr,
                prepared.call_args.kwargs["orchestrator_runtime"],
                prepared.call_args.kwargs["agy_listing"],
            ),
        )

    def test_codex_writer_wave(self) -> None:
        # The Codex writer route refuses agy by its own name and names the agy route.
        with patch.object(codex_wave, "execute_wave", side_effect=AssertionError):
            code, stderr = run_quietly(
                codex_wave.main,
                [
                    "--guide",
                    "guide.md",
                    "--wave",
                    "1",
                    "--base",
                    "HEAD",
                    "--prompt-file",
                    "brief.md",
                    "--orchestrator-runtime",
                    "antigravity",
                ],
            )
        self.assertEqual(
            (
                1,
                "codex wave blocked: CODEX_WAVE_AGY_ROUTE: this is the Codex writer "
                "route; under Antigravity the writer wave runs through "
                "`wave_driver.py prepare --orchestrator-runtime antigravity`\n",
            ),
            (code, stderr),
        )

    def test_launch_verify(self) -> None:
        with patch.object(
            wave_driver, "launch_verify", return_value={"status": "ok"}
        ) as launched:
            code, stderr = run_quietly(
                wave_driver.main,
                [
                    "launch-verify",
                    "--guide",
                    "g.md",
                    "--report",
                    "r.md",
                    "--head",
                    "HEAD",
                    "--wave",
                    "1",
                    "--required-readings",
                    "readings.json",
                    "--model",
                    "opus",
                    "--effort",
                    "high",
                    "--run-nonce",
                    "n",
                    "--out",
                    "out",
                    "--orchestrator-runtime",
                    "antigravity",
                    "--agy-models",
                    "agy-models.txt",
                ],
            )
        inputs = launched.call_args.kwargs["inputs"]
        self.assertEqual(
            (0, "", "antigravity", Path("agy-models.txt")),
            (code, stderr, inputs.orchestrator_runtime, inputs.agy_listing),
        )

    def test_launch_outcome(self) -> None:
        with patch.object(
            wave_driver, "launch_outcome", return_value={"status": "ok"}
        ) as launched:
            code, stderr = run_quietly(
                wave_driver.main,
                [
                    "launch-outcome",
                    "--source",
                    "s.md",
                    "--verification",
                    "v.md",
                    "--guide",
                    "g.md",
                    "--head",
                    "HEAD",
                    "--runtime",
                    "antigravity",
                    "--agy-models",
                    "agy-models.txt",
                    "--model",
                    "opus",
                    "--effort",
                    "high",
                    "--run-nonce",
                    "n",
                    "--target",
                    "t",
                    "--out",
                    "out",
                ],
            )
        inputs = launched.call_args.kwargs["inputs"]
        self.assertEqual(
            (0, "", "antigravity", Path("agy-models.txt")),
            (code, stderr, inputs.runtime, inputs.agy_listing),
        )

    def test_report_kit_and_report_route(self) -> None:
        # Report signing left the boundary: both commands reach their resolver
        # with the antigravity runtime and the listing's own text.
        with tempfile.TemporaryDirectory() as directory:
            listing = Path(directory) / "agy-models.txt"
            listing.write_text(LIVE_LISTING, encoding="utf-8")
            kit = [
                "report-kit",
                "--guide",
                "g.md",
                "--run-dir",
                "run",
                "--collection",
                "c.json",
                "--output-dir",
                "out",
                "--runtime",
                "antigravity",
                "--agy-models",
                str(listing),
            ]
            route = ["report-route", "--role", "signer", "--runtime", "antigravity"]
            route += ["--agy-models", str(listing)]
            from tools import report_kit

            with (
                patch.object(
                    report_kit, "generate", return_value={"kit": "ok"}
                ) as generated,
                patch.object(
                    round_close.implementation_authorship,
                    "resolve_route",
                    return_value={"route": "ok"},
                ) as resolved,
            ):
                kit_code, kit_stderr = run_quietly(round_close.main, kit)
                route_code, route_stderr = run_quietly(round_close.main, route)
        self.assertEqual(
            (0, "", "antigravity", listing, 0, "", "antigravity", LIVE_LISTING),
            (
                kit_code,
                kit_stderr,
                generated.call_args.kwargs["runtime"],
                generated.call_args.kwargs["agy_models_file"],
                route_code,
                route_stderr,
                resolved.call_args.args[1],
                resolved.call_args.kwargs["listing"],
            ),
        )

    def test_protected_verifier_admission(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "state.json"
            state.write_text("{}", encoding="utf-8")
            with patch.object(
                protected_runtime_record, "produce_record", return_value="record\n"
            ) as produced:
                code, stderr = run_quietly(
                    protected_runtime_record._cli,
                    [
                        "--runtime",
                        "antigravity",
                        "--native",
                        "collection.json",
                        "--state",
                        str(state),
                    ],
                )
        self.assertEqual(
            (0, "", ("antigravity", Path("collection.json"), {}), {}),
            (
                code,
                stderr,
                produced.call_args.args,
                produced.call_args.kwargs["judgment_context"],
            ),
        )

    def test_protected_verifier_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            listing = Path(directory) / "agy-models.txt"
            listing.write_text(LIVE_LISTING, encoding="utf-8")
            result = protected_runtime_record.preflight_launch(
                {
                    "launch_calls": [
                        wave_driver.agy_judgment_launch_call(
                            "gemini-4-neon-xhigh", "xhigh", listing
                        )
                    ]
                }
            )
        self.assertEqual(
            {
                "status": "ready",
                "route": {
                    "call_id": "swarm-add",
                    "receipt_producing_launch_call": subject.LAUNCH_COMMAND,
                    "required_coordinates": list(
                        protected_runtime_record.REQUIRED_COORDINATES
                    ),
                },
            },
            result,
        )

    def test_terminal_owner(self) -> None:
        launched = {"schema": terminal_owner.AGY_LAUNCH_SCHEMA, "state": "launched"}
        with patch.object(terminal_owner, "launch", return_value=launched) as launching:
            stdout = io.StringIO()
            with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
                code = round_close.main(["terminal", "--context", "terminal.json"])
        self.assertEqual(
            (0, round_close.canonical_json(launched), (Path("terminal.json"),)),
            (code, stdout.getvalue(), launching.call_args.args),
        )


if __name__ == "__main__":
    unittest.main()
