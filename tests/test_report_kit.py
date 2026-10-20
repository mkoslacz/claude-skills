"""The report kit carries guide identities and resolved Workflow routes."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import report_kit, round_close


ROOT = Path(__file__).resolve().parents[1]


class ReportKitTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.guide = self.root / "docs" / "impl-guides" / "fixture.md"
        self.guide.parent.mkdir(parents=True)
        self.guide.write_text(
            "".join(
                f"### IMPL-{number}: card {number}\n\n"
                "#### Definition of Done\n- [ ] Complete.\n\n"
                for number in range(1, 4)
            ),
            encoding="utf-8",
        )
        self.run_dir = self.root / "runs" / "wave-1"
        self.run_dir.mkdir(parents=True)
        self.collection = self.root / "collections" / "wave-1.json"
        self.collection.parent.mkdir(parents=True)
        self.collection.write_text(
            json.dumps({"manifest": {"workers": []}, "receipts": []}),
            encoding="utf-8",
        )
        from tests.test_launch_preconditions import model_catalogue_fixture

        self.catalogue = self.root / "codex-preflight.json"
        self.catalogue.write_text(
            json.dumps(
                {
                    "status": "ready",
                    "version": "codex-cli 0.157.1",
                    "catalogue": model_catalogue_fixture(),
                }
            ),
            encoding="utf-8",
        )
        self.output = self.root / "report"

    def _arguments(self, output: Path | None = None) -> list[str]:
        return [
            "--root",
            str(self.root),
            "--guide",
            str(self.guide.relative_to(self.root)),
            "--run-dir",
            str(self.run_dir.relative_to(self.root)),
            "--collection",
            str(self.collection.relative_to(self.root)),
            "--output-dir",
            str((output or self.output).relative_to(self.root)),
            "--runtime",
            "codex",
            "--catalogue",
            str(self.catalogue.relative_to(self.root)),
        ]

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_report_kit_cli_writes_both_briefs_hashes_and_route_scripts(self) -> None:
        environment = os.environ.copy()
        search_paths = [
            value
            for value in environment.get("PYTHONPATH", "").split(os.pathsep)
            if value and Path(value).resolve() != ROOT
        ]
        if search_paths:
            environment["PYTHONPATH"] = os.pathsep.join(search_paths)
        else:
            environment.pop("PYTHONPATH", None)
        completed = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "round_close.py"),
                "report-kit",
                *self._arguments(),
            ],
            cwd=self.root,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        result = json.loads(completed.stdout)
        template = round_close.report_template(ROOT / "start-impl" / "SKILL.md")
        template_lines = template.splitlines()
        for role in ("drafter", "signer"):
            brief_path = self.output / f"{role}-brief.md"
            digest_path = self.output / f"{role}-brief.sha256"
            script_path = self.output / f"{role}-run" / f"{role}.workflow.js"
            brief = brief_path.read_text(encoding="utf-8")
            script = script_path.read_text(encoding="utf-8")
            digest = hashlib.sha256(brief_path.read_bytes()).hexdigest()
            self.assertEqual(digest + "\n", digest_path.read_text(encoding="utf-8"))
            self.assertIn(digest, script)
            self.assertNotRegex(brief, r"\{[A-Z][A-Z0-9_]*\}")
            self.assertIn(str(self.run_dir.relative_to(self.root)), brief)
            self.assertIn(str(self.collection.relative_to(self.root)), brief)
            for number in range(1, 4):
                self.assertIn(
                    f"{self.guide.relative_to(self.root)}#IMPL-{number}", brief
                )
            for heading in ("## Card walk", "## Probe results"):
                table = round_close._table_header_rows(
                    round_close._section_body_lines(template_lines, heading)
                )[0]
                self.assertIn(heading, brief)
                self.assertIn(table[0], brief)
                self.assertIn(table[1], brief)
            route = round_close.implementation_authorship.resolve_route(
                role, "codex", catalogue=self.catalogue
            )
            self.assertEqual(route["resolved"]["model"], result["roles"][role]["model"])
            self.assertEqual(
                route["resolved"]["effort"], result["roles"][role]["effort"]
            )
            self.assertIn(json.dumps(route["resolved"]["model"]), script)
            self.assertIn(json.dumps(route["resolved"]["effort"]), script)

    def test_existing_brief_is_refused_without_overwrite(self) -> None:
        self.output.mkdir()
        existing = self.output / "drafter-brief.md"
        existing.write_text("keep this\n", encoding="utf-8")
        with self.assertRaisesRegex(round_close.RoundCloseError, "already contains"):
            report_kit.generate(
                root=self.root,
                guide=self.guide.relative_to(self.root),
                run_dirs=[self.run_dir.relative_to(self.root)],
                collections=[self.collection.relative_to(self.root)],
                output_dir=self.output,
                runtime="codex",
            )
        self.assertEqual("keep this\n", existing.read_text(encoding="utf-8"))

    def test_route_refusal_writes_no_kit_files(self) -> None:
        with (
            patch.object(
                report_kit.round_close,
                "run_step",
                side_effect=round_close.RoundCloseError("report-route refused"),
            ),
            self.assertRaisesRegex(round_close.RoundCloseError, "report-route refused"),
        ):
            report_kit.generate(
                root=self.root,
                guide=self.guide.relative_to(self.root),
                run_dirs=[self.run_dir.relative_to(self.root)],
                collections=[self.collection.relative_to(self.root)],
                output_dir=self.output,
                runtime="codex",
            )
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
