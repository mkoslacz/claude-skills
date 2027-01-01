"""The report kit carries guide identities and resolved Workflow routes."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar
from unittest.mock import patch

from tests.artifact_layout import identity
from tests.claude_model_fixture import write_cache
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import (
    claude_models,
    report_facts,
    report_kit,
    round_close,
    round_evidence,
    standing_model,
)


ROOT = Path(__file__).resolve().parents[1]
CLASS_HISTORY_SEEDS = (
    {
        "commit": "3093d90651c9dd4c38d94e6e8028669c01b0b46f",
        "paths": ("tools/report_kit.py",),
        "sites": (
            "tools/report_kit.py:122",
            "tools/report_kit.py:129",
            "tools/report_kit.py:157",
        ),
    },
)


def _keeps_text(value: object) -> bool:
    """A literal that still answers something once `<...>`, pipes and backticks go."""
    if not isinstance(value, str):
        return False
    return bool(re.sub(r"<[^>]*>", "", value).replace("|", "").replace("`", "").strip())


def class_history_sites(root: Path) -> list[str]:
    """CR-01 sweep: signer-owned literals `_facts_template` pre-fills."""
    path = "tools/report_kit.py"
    tree = ast.parse((root / path).read_text(encoding="utf-8"))
    function = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "_facts_template"
    )
    lines: set[int] = set()
    for node in ast.walk(function):
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.targets[0], ast.Subscript)
            and ast.unparse(node.targets[0].value) == "summary_fields"
            and isinstance(node.value, ast.Constant)
            and _keeps_text(node.value.value)
        ):
            lines.add(node.lineno)
        elif isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values, strict=True):
                if (
                    isinstance(key, ast.Constant)
                    and key.value == "sources"
                    and isinstance(value, ast.List)
                ):
                    lines.update(
                        item.lineno
                        for item in value.elts
                        if isinstance(item, ast.Constant) and _keeps_text(item.value)
                    )
        elif isinstance(node, ast.JoinedStr) and "|" in ast.unparse(node):
            literal = "".join(
                part.value for part in node.values if isinstance(part, ast.Constant)
            )
            if _keeps_text(literal):
                lines.add(node.lineno)
    return [f"{path}:{line}" for line in sorted(lines)]


#: A drafted implementation report recording one card with *outcome*.
DRAFT = """# Implementation report
**Source:** `docs/impl-guides/fixture.md`, `none`

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/fixture.md#IMPL-2` | {outcome} | fixture |

## Handoff
- Source: `docs/impl-guides/fixture.md`
- Scope: `docs/impl-guides/fixture.md#IMPL-2`
- State: `implemented`
- Evidence: `fixture`
- Next: `none`
"""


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

    def _write_receipt(
        self, cards: list[str], *, collection: Path | None = None
    ) -> None:
        target = self.collection if collection is None else collection
        target.write_text(
            json.dumps(
                {
                    "manifest": {"workers": []},
                    "receipts": [
                        {"cards": cards, "terminal_state": "complete", "owner": "w"}
                    ],
                }
            ),
            encoding="utf-8",
        )

    def generate_kit(self, output: Path | None = None) -> Path:
        destination = output or self.output
        report_kit.generate(
            root=self.root,
            guide=self.guide,
            run_dirs=[self.run_dir],
            collections=[self.collection],
            output_dir=destination,
            runtime="codex",
            catalogue=self.catalogue,
        )
        return destination

    def writer_evidence(self, agents: list[Any], **launch: Any) -> str:
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"agents": agents, **launch})
        )
        return (self.generate_kit() / "round-evidence.md").read_text()

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_codex_excerpt_requires_completed_wrapper_and_includes_integration(
        self,
    ) -> None:
        for defect in ("digest", "codex exit", "wrapper exit", "none"):
            with self.subTest(defect=defect):
                self._check_codex_excerpt(defect)

    def _check_codex_excerpt(self, defect: str) -> None:
        from tests.test_delegated_pipeline_integrity import _close_fixture

        case = self.root / defect
        case.mkdir()
        agent, table = _close_fixture(
            case, "IMPL-1: OK\nTerminal state: complete", cards=("IMPL-1",)
        )
        self._write_receipt(["IMPL-1"])
        self.output = case / "kit"
        spec = json.loads(Path(str(agent["workflow_executor"])).read_text())
        out = Path(spec["prefix"] + ".out")
        done = out.with_suffix(".done")
        data = out.read_text()
        if defect == "digest":
            done.write_text(
                hashlib.sha256(data.replace("OK", "FAILED").encode()).hexdigest()
            )
        if defect in {"codex exit", "wrapper exit"}:
            code = "CODEX-EXIT" if defect == "codex exit" else "WRAPPER-EXIT"
            out.write_text(data.replace(f"{code}=0", f"{code}=7"))
            done.write_text(hashlib.sha256(out.read_bytes()).hexdigest())
        evidence = self.writer_evidence([agent])
        if defect == "none":
            self.assertIn("IMPL-1: OK", evidence)
            self.assertIn(table, evidence)
        else:
            self.assertNotIn("IMPL-1: OK", evidence)
            self.assertIn(out.name, evidence)
            self.assertIn(
                "digest differs" if defect == "digest" else f"{code}=7", evidence
            )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_unfinished_claude_reply_after_a_tool_error_is_not_a_report(self) -> None:
        self._write_receipt(["IMPL-1"])
        record = self.run_dir / "tool-error.jsonl"
        record.write_text(
            "\n".join(
                map(
                    json.dumps,
                    [
                        {
                            "type": "assistant",
                            "message": {
                                "content": [{"type": "text", "text": "IMPL-1: OK"}],
                                "stop_reason": "tool_use",
                            },
                        },
                        {
                            "type": "user",
                            "message": {
                                "content": [
                                    {
                                        "type": "tool_result",
                                        "is_error": True,
                                        "content": "test FAILED",
                                    }
                                ]
                            },
                        },
                    ],
                )
            )
        )
        evidence = self.writer_evidence([{"cards": ["IMPL-1"], "record": str(record)}])
        self.assertNotIn("IMPL-1: OK", evidence)
        self.assertIn("no completed reply", evidence)
        self.assertIn(record.name, evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_agy_blocked_status_wins_over_the_text_of_the_post(self) -> None:
        from tests.test_agy_native_records import AgyFixture, edit_step

        fixture = AgyFixture()
        self.addCleanup(fixture.doCleanups)
        post = "@coordinator [blocked] IMPL-1: OK"

        def board(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            for row in rows:
                if row["agent"] == "alpha":
                    row["text"] = post
            return rows

        def transcript(step: dict[str, Any]) -> None:
            step["tool_calls"][0]["args"]["text"] = post

        source = fixture.stage(
            "alpha", edits={"transcript": edit_step(6, transcript), "board": board}
        )
        shutil.copytree(source.parent, self.run_dir / "alpha")
        self._write_receipt(["IMPL-1"])
        evidence = self.writer_evidence(
            [{"cards": ["IMPL-1"], "agy_member": "alpha"}],
            agy={"records_dir": str(self.run_dir)},
        )
        self.assertIn("blocked", evidence)
        self.assertNotIn("IMPL-1: OK", evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_collection_only_writer_still_has_a_named_state_and_source(self) -> None:
        self.collection.write_text(
            json.dumps(
                {
                    "receipts": [
                        {
                            "cards": ["IMPL-1"],
                            "owner": "first",
                            "terminal_state": "complete",
                        },
                        {
                            "cards": ["IMPL-2"],
                            "owner": "second",
                            "terminal_state": "failed",
                        },
                    ]
                }
            )
        )
        evidence = self.writer_evidence([{"cards": ["IMPL-1"], "name": "first"}])
        self.assertIn("second (IMPL-2)", evidence)
        self.assertIn("failed", evidence)
        self.assertIn(str(self.collection.relative_to(self.root)), evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_unrecognized_writer_metadata_leaves_the_kit_readable(self) -> None:
        self._write_receipt(["IMPL-1"])
        evidence = self.writer_evidence(
            [None, {"cards": ["IMPL-1"], "agy_member": "alpha"}],
            agy={"plan": "missing"},
        )
        self.assertIn("records_dir", evidence)
        self.assertIn("launch-input.json", evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_round_evidence_copies_every_attempted_card_and_names_missing_report(
        self,
    ) -> None:
        cards = ["IMPL-1", "IMPL-2", "IMPL-3"]
        self._write_receipt(cards)
        guide_text = self.guide.read_text()
        self.guide.write_text(
            f"## Cards\n\n{guide_text}## Execution plan\n\nUnrelated launch prose.\n"
        )
        record = self.run_dir / "records" / "agent-1.jsonl"
        record.parent.mkdir()
        returned = "IMPL-1: OK\nIMPL-2: OK\n\nTerminal state: complete"
        record.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "message": {
                        "content": [{"type": "text", "text": returned}],
                        "stop_reason": "end_turn",
                    },
                }
            )
            + "\n"
        )
        missing = record.with_name("agent-2.jsonl")
        (self.run_dir / "launch-input.json").write_text(
            json.dumps(
                {
                    "agents": [
                        {"name": "Agent 1", "cards": cards[:2], "record": str(record)},
                        {"name": "Agent 2", "cards": cards[2:], "record": str(missing)},
                    ]
                }
            )
        )
        evidence = (self.generate_kit() / "round-evidence.md").read_text()
        for card in round_close.CARD_BLOCK.finditer(guide_text):
            self.assertIn(card[0].rstrip(), evidence)
        self.assertNotIn("Unrelated launch prose.", evidence)
        self.assertIn(str(record.relative_to(self.root)), evidence)
        self.assertIn(returned, evidence)
        self.assertIn(str(missing.relative_to(self.root)), evidence)
        self.assertIn("report unavailable", evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_repair_evidence_copies_the_selected_row_section_and_open_iv(self) -> None:
        self._write_receipt(["IMPL-2"])
        guide = self.guide.relative_to(self.root).as_posix()
        feedback = self.guide.with_name("fixture-verify-report-20261207-1300.md")
        prior = "docs/impl-guides/fixture-impl-report-20261207-1200.md"
        row = f"| `{guide}#IMPL-2` | partial | The reading said **old value**. |"
        iv = "| IV-02 | Probe defect | IMPL-2 | Re-run the exact command. |"
        detail = (
            "### IMPL-2 — Retry\n\nThe verifier recorded `value = 0`.\n\n"
            "```text\n## Output from the command\nvalue = 0\n```"
        )
        feedback.write_text(
            f"**Source:** `{guide}`, `{prior}`, `none`\n\n"
            "## Card verification\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide}#IMPL-1` | verified | Other card. |\n{row}\n\n"
            "## Per-card verification\n\n### IMPL-1 — Other card\n\nOther prose.\n\n"
            f"{detail}\n\n"
            "## Findings\n\n| ID | Type | Location | Recommendation |\n"
            "|---|---|---|---|\n"
            f"| IV-01 | Probe defect | IMPL-2 | Already closed. |\n{iv}\n"
        )
        context = self.root / "attempt.json"
        feedback_ref = feedback.relative_to(self.root).as_posix()
        context.write_text(
            json.dumps(
                {
                    "attempted_cards": [f"{guide}#IMPL-2"],
                    "state": {"open_target_ivs": [f"{feedback_ref}#IV-02"]},
                }
            )
        )
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"verification": feedback_ref, "attempt_context": str(context)})
        )
        evidence = (self.generate_kit() / "round-evidence.md").read_text()
        for present in ("### IMPL-2: card 2", row, detail, iv, feedback_ref, prior):
            self.assertIn(present, evidence)
        for absent in ("IMPL-1", "IMPL-3", "Other prose.", "IV-01"):
            self.assertNotIn(absent, evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_brief_gives_open_values_the_published_template_shapes(self) -> None:
        self._write_receipt(["IMPL-1"])
        brief = (self.generate_kit() / "signer-brief.md").read_text()
        template = round_close.report_template(ROOT / "start-impl" / "SKILL.md")
        self.assertNotIn("start-impl/SKILL.md", brief)
        self.assertIn("round-evidence.md", brief)
        self.assertIn("`Card results` is generated from the card answers", brief)
        self.assertNotIn("\n`Card results`\n", brief)
        for sample in (
            "- **Branch coverage (changed files):** {X%} (or N/A if no quality scripts)",
            "  to — both named; requested coordinates and any decision ref under Delegated routing authority;",
            "[cards that differed from the guide, and why]",
            "- State: `implemented | partial | blocked`",
        ):
            with self.subTest(sample=sample):
                self.assertIn(sample, template)
                self.assertIn(sample, brief)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_card_source_selects_each_earlier_iv_on_a_replan(self) -> None:
        self._write_receipt(["IMPL-1"])
        refs = []
        for minute, item in (("1200", "IV-01"), ("1300", "IV-02")):
            feedback = self.guide.with_name(
                f"fixture-verify-report-20261207-{minute}.md"
            )
            feedback.write_text(
                "**Source:** `docs/impl-guides/previous.md`\n\n"
                "## Findings\n\n| ID | Type | Location | Recommendation |\n"
                f"|---|---|---|---|\n| {item} | Reader defect | IMPL-9 | Measure {minute}. |\n"
            )
            refs.append(f"`{feedback.relative_to(self.root)}#{item}`")
        self.guide.write_text(
            self.guide.read_text().replace(
                "### IMPL-1: card 1\n\n",
                f"### IMPL-1: card 1\n\n**Source:** {', '.join(refs)}\n\n",
            )
        )
        evidence = self.writer_evidence(
            [], verification=refs[-1].strip("`").partition("#")[0]
        )
        for item, minute in (("IV-01", "1200"), ("IV-02", "1300")):
            self.assertIn(
                f"| {item} | Reader defect | IMPL-9 | Measure {minute}. |", evidence
            )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_conflicting_verification_paths_are_named_without_a_verdict(self) -> None:
        self._write_receipt(["IMPL-2"])
        guide = self.guide.relative_to(self.root)
        paths = [
            self.guide.with_name(f"fixture-verify-report-20261207-{minute}.md")
            for minute in ("1200", "1300")
        ]
        for path, state in zip(paths, ("verified", "partial"), strict=True):
            path.write_text(
                f"**Source:** `{guide}`\n\n## Card verification\n\n"
                f"| Card | Outcome | Evidence |\n|---|---|---|\n| `{guide}#IMPL-2` | {state} | verdict |\n"
            )
        context = self.root / "attempt.json"
        context.write_text(
            json.dumps(
                {
                    "attempted_cards": [f"{guide}#IMPL-2"],
                    "inputs": {"verification": str(paths[1].relative_to(self.root))},
                }
            )
        )
        evidence = self.writer_evidence(
            [],
            verification=str(paths[0].relative_to(self.root)),
            attempt_context=str(context),
        )
        self.assertIn("conflict", evidence)
        for path in paths:
            self.assertIn(str(path.relative_to(self.root)), evidence)
        self.assertNotIn("| verified | verdict |", evidence)

    def test_the_verification_keeps_the_path_its_repository_has(self) -> None:
        written = "docs/plumbrule/impl-guides/fixture-verify-report-20261207-1300.md"
        old = "docs/impl-guides/fixture-verify-report-20261207-1300.md"
        self.assertEqual(
            [written],
            report_kit._verification_heads([None, "none", written, old, written]),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_legacy_iv_defect_does_not_refuse_to_build_the_kit(self) -> None:
        self._write_receipt(["IMPL-1"])
        guide = self.guide.relative_to(self.root)
        feedback = self.guide.with_name("fixture-verify-report-20261207-1300.md")
        row = f"| `{guide}#IMPL-1` | partial | Read the prior result. |"
        feedback.write_text(
            f"**Source:** `{guide}`\n\n## Card verification\n\n"
            f"| Card | Outcome | Evidence |\n|---|---|---|\n{row}\n\n"
            "## Findings\n\n| ID | Type | Severity | Source | Location | Problem | Recommendation |\n|---|---|---|---|---|---|---|\n"
            "| IV-04 | Legacy binding | medium | IMPL-2, IMPL-3, holistic | contract | Old finding. | Re-read. |\n"
        )
        evidence = self.writer_evidence(
            [], verification=str(feedback.relative_to(self.root))
        )
        self.assertIn(row, evidence)
        self.assertIn("names no target card", evidence)

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(self.root), *args], text=True
        ).strip()

    def prepare_prefilled_kit(self) -> tuple[Path, Path, str]:
        self.git("init", "--quiet")
        self.git("config", "user.name", "Report Kit")
        self.git("config", "user.email", "kit@example.test")
        source = self.root / "fixture.py"
        source.write_text("# Retain the import order.\nanswer = 0\n")
        self.git("add", source.name)
        self.git("commit", "--quiet", "-m", "Record the base")
        base = self.git("rev-parse", "HEAD")
        self._write_receipt(["IMPL-1"])
        collection = json.loads(self.collection.read_text())
        collection["receipts"][0].update(
            actual_changed_paths=[source.name],
            expected_base=base,
            workspace_closeout="ok",
        )
        self.collection.write_text(json.dumps(collection))
        guide_text = self.guide.read_text()
        self.guide.write_text(
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1\n\n"
            "- **Agent 1** — IMPL-1 — reasoning: standard\n\n"
            f"## Cards\n\n{guide_text}"
        )
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"base": base, "wave": 1})
        )
        close = self.run_dir / "close-round"
        close.mkdir()
        (close / "handover.md").write_text(
            "## Steps\n\n| # | Step | Status | Exit | Detail |\n"
            "|---|---|---|---|---|\n| 2 | close | ok | 0 | done |\n"
        )
        (close / "02-close.out").write_text(
            json.dumps(
                {
                    "command": "close",
                    "steps": [{"step": "gate", "exit": 0, "detail": "ą" * 363}],
                }
            )
        )
        return source, close, base

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_prefilled_facts_hold_the_supplement_and_open_the_class_sweeps(
        self,
    ) -> None:
        """2026-12-30: `sign` asked for both and the kit had a place for neither."""
        self.prepare_prefilled_kit()
        source = "docs/audits/code-review-report-v1.md"
        (self.root / source).parent.mkdir(parents=True, exist_ok=True)
        (self.root / source).write_text(
            "## Findings\n\n| ID | Location | Problem |\n|---|---|---|\n"
            + "".join(
                f"| CR-0{n} | `a.py` | Class: strings are built by hand; sweep: "
                f"`git grep -n sweep{n}`; instances: 3 |\n"
                for n in (1, 2)
            )
        )
        text = self.guide.read_text()
        for n in (1, 2):
            heading = f"### IMPL-{n}: card {n}\n"
            self.assertEqual(1, text.count(heading))
            text = text.replace(heading, f"{heading}\n**Source:** `{source}#CR-0{n}`\n")
        # The guide's own Source line leaves the cards' report out.
        self.guide.write_text(f"**Source:** `docs/audits/other.md`\n\n{text}")
        launch_path = self.run_dir / "launch-input.json"
        launch = json.loads(launch_path.read_text())
        launch["agents"] = [{"name": "w", "cards": ["IMPL-1"]}, None]
        launch["measurement_repairs"] = "docs/impl-guides/reader.md"
        launch_path.write_text(json.dumps(launch))
        kit = self.generate_kit()
        sections = json.loads((kit / "facts-draft.json").read_text())["sections"]
        self.assertEqual(
            "`docs/impl-guides/reader.md`",
            sections["Summary"]["fields"]["Measurement repair supplement"],
        )
        guide = self.guide.relative_to(self.root).as_posix()
        # Only the attempted card's finding, with the two answers left open.
        row = (
            f"| `{guide}#IMPL-1` | `{source}#CR-01` | `git grep -n sweep1` | "
            "<value> | <value> |"
        )
        self.assertEqual([row], sections["Class sweeps"].splitlines()[2:])
        self.assertIn(row, (kit / "signer-brief.md").read_text())

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_report_with_done_and_undone_cards_is_quoted_and_marked(self) -> None:
        self._write_receipt(["IMPL-1", "IMPL-2"])
        for statuses, quoted in (("OK FAILED", True), ("FAILED FAILED", False)):
            with self.subTest(statuses=statuses):
                first, second = statuses.split()
                returned = (
                    f"IMPL-1: {first}\nIMPL-2: {second}\nTerminal state: complete"
                )
                record = self.run_dir / "record.jsonl"
                record.write_text(
                    json.dumps(
                        {
                            "type": "assistant",
                            "message": {
                                "content": [{"type": "text", "text": returned}],
                                "stop_reason": "end_turn",
                            },
                        }
                    )
                    + "\n"
                )
                self.output = self.root / f"kit-{first}"
                evidence = self.writer_evidence(
                    [{"cards": ["IMPL-1", "IMPL-2"], "record": str(record)}]
                )
                self.assertEqual(quoted, returned in evidence)
                self.assertEqual(quoted, "; not done: IMPL-2: FAILED" in evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_author_gets_the_operator_s_limits(self) -> None:
        self.prepare_prefilled_kit()
        limits = self.root / standing_model.LIMITS
        for number, said in enumerate(("", "Start no app window.")):
            limits.parent.mkdir(exist_ok=True)
            limits.write_text(said, encoding="utf-8")
            kit = self.generate_kit(self.root / f"limits-{number}")
            brief = (kit / "signer-brief.md").read_text()
            section = f"## Operator limits\n\n{standing_model.LIMITS_RULE}\n\n{said}\n"
            self.assertEqual(number, brief.count(section))
            self.assertEqual(number, brief.count("## Operator limits"))

    def test_prefilled_brief_asks_only_about_changed_comments(self) -> None:
        source, _, _ = self.prepare_prefilled_kit()
        header = "# Retain the import order.\n"
        for label, change, expected in (
            ("code", "answer = 1\n", []),
            ("comment", "answer = 2\n# Keep zero out of the public result.\n", [3]),
        ):
            with self.subTest(label=label):
                source.write_text(header + change)
                self.git("add", source.name)
                self.git("commit", "--quiet", "-m", f"Change {label}")
                kit = self.generate_kit(self.root / label)
                diff = json.loads((kit / "diff.json").read_text())
                self.assertEqual(
                    {"start": 1, "end": 1, "lines": 1},
                    diff["changed_source"][0]["metrics"]["longest_comment_block"],
                )
                self.assertEqual(
                    [(source.name, line, 1) for line in expected],
                    report_kit._comment_blocks(diff),
                )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_prefilled_wave_gate_reads_the_handover_step_and_keeps_repeats(
        self,
    ) -> None:
        _, close, _ = self.prepare_prefilled_kit()
        green = (close / "02-close.out").read_text()
        failure = json.loads(green)
        failure["steps"][0]["exit"] = 7
        (close / "02-close.out").write_text(json.dumps(failure))
        handover = close / "handover.md"
        handover.write_text(
            handover.read_text().replace(
                "ok | 0 | done", "failed | 1 | close:gate refused"
            )
        )
        (close / "99-close.out").write_text(green)
        repeat = self.run_dir.with_name("repeat")
        shutil.copytree(self.run_dir, repeat)
        (repeat / "close-round" / "02-close.out").write_text(green)
        (repeat / "close-round" / "handover.md").write_text(
            handover.read_text().replace(
                "failed | 1 | close:gate refused", "ok | 0 | done"
            )
        )
        for runs in ([self.run_dir], [self.run_dir, repeat]):
            with self.subTest(runs=len(runs)):
                output = self.root / f"kit-{len(runs)}"
                report_kit.generate(
                    root=self.root,
                    guide=self.guide,
                    run_dirs=runs,
                    collections=[self.collection],
                    output_dir=output,
                    runtime="codex",
                    catalogue=self.catalogue,
                )
                facts = json.loads((output / "facts-draft.json").read_text())
                value = facts["sections"]["Summary"]["fields"]["Wave gate exit status"]
                brief = (output / "signer-brief.md").read_text()
                self.assertIn("wave 1: 7", value)
                self.assertIn(value, brief)
                self.assertEqual(value.count("wave 1:"), 1)
                if len(runs) == 2:
                    self.assertIn("runs/repeat", value)
                    self.assertIn("runs/repeat` exit 0", value)
                    self.assertIn("runs/wave-1` exit 7", value)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_round_diff_and_comment_are_literal_or_have_a_full_diff_command(
        self,
    ) -> None:
        source, _, base = self.prepare_prefilled_kit()
        for name, value in (("short", "2"), ("long", repr("x" * 100_000))):
            with self.subTest(diff=name):
                source.write_text(f"# Keep the input literal.\nanswer = {value}\n")
                self.git("add", source.name)
                self.git("commit", "--quiet", "-m", f"Record the {name} diff")
                destination = self.generate_kit(self.root / name)
                facts = json.loads((destination / "facts-draft.json").read_text())
                brief = (destination / "signer-brief.md").read_text()
                gate = facts["sections"]["Summary"]["fields"]["Wave gate exit status"]
                self.assertEqual("wave 1: 0 (marker present, log 726B)", gate)
                self.assertIn(gate, brief)
                self.assertNotIn("gate exit 0, log unavailable", brief)
                evidence = (destination / "round-evidence.md").read_text()
                self.assertIn("# Keep the input literal.\n", evidence)
                head = self.git("rev-parse", "HEAD")
                if name == "short":
                    self.assertIn(self.git("diff", base, head), evidence)
                else:
                    self.assertIn(f"{base} {head}", evidence)
                    self.assertIn(f"M\t{source.name}\n", evidence)
                    self.assertIn("full diff", evidence)
                    self.assertNotIn("x" * 10_000, evidence)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_report_kit_cli_writes_the_single_authors_brief_hash_and_route_script(
        self,
    ) -> None:
        self._write_receipt(["IMPL-1", "IMPL-2", "IMPL-3"])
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
        self.assertEqual({"signer"}, set(result["roles"]))
        self.assertEqual(
            {
                "signer-brief.md",
                "signer-brief.sha256",
                "signer-run/signer.workflow.js",
                "signer-run/signer-route.json",
                "facts-draft.json",
                "required-readings.json",
                "diff.json",
                "round-evidence.md",
                "artifact-path.txt",
                "launch-inputs.json",
            },
            {
                path.relative_to(self.output).as_posix()
                for path in self.output.rglob("*")
                if path.is_file()
            },
        )
        role = "signer"
        brief_path = self.output / f"{role}-brief.md"
        digest_path = self.output / f"{role}-brief.sha256"
        script_path = self.output / f"{role}-run" / f"{role}.workflow.js"
        brief = brief_path.read_text(encoding="utf-8")
        script = script_path.read_text(encoding="utf-8")
        digest = hashlib.sha256(brief_path.read_bytes()).hexdigest()
        self.assertEqual(digest + "\n", digest_path.read_text(encoding="utf-8"))
        self.assertIn(digest, script)
        self.assertIn(report_kit.NO_REMEASUREMENT_RULE, brief)
        self.assertIn(f"tools/report_kit.py sign {self.output.resolve()}", brief)
        # The signer never has to find the toolkit that wrote its brief.
        self.assertNotIn("<resolved-toolkit>", brief)
        self.assertNotRegex(
            brief.partition("The published examples follow.")[0],
            r"\{[A-Z][A-Z0-9_]*\}",
        )
        self.assertIn(str(self.run_dir.relative_to(self.root)), brief)
        self.assertIn(str(self.collection.relative_to(self.root)), brief)
        for number in range(1, 4):
            self.assertIn(f"{self.guide.relative_to(self.root)}#IMPL-{number}", brief)
        facts = json.loads((self.output / "facts-draft.json").read_text())
        sections = facts["sections"]
        for heading in ("## Card walk", "## Probe results"):
            table = round_close._table_header_rows(
                round_close._section_body_lines(template_lines, heading)
            )[0]
            self.assertEqual(
                "\n".join(table[:2]), sections[heading.removeprefix("## ")]
            )
        basis = json.loads(
            Path(result["roles"][role]["route"]).read_text(encoding="utf-8")
        )["basis"]["outcomes"]
        route = round_close.implementation_authorship.resolve_route(
            role, "codex", catalogue=self.catalogue, outcomes=basis
        )
        self.assertEqual(route["resolved"]["model"], result["roles"][role]["model"])
        self.assertEqual(route["resolved"]["effort"], result["roles"][role]["effort"])
        self.assertIn(json.dumps(route["resolved"]["model"]), script)
        self.assertIn(json.dumps(route["resolved"]["effort"]), script)

    def test_the_brief_carries_close_rounds_readings_verbatim(self) -> None:
        readings = [
            {
                "card": f"{self.guide.relative_to(self.root)}#IMPL-1",
                "command": "true",
                "result": "(no stdout; exit 0)",
            },
            {
                "card": f"{self.guide.relative_to(self.root)}#IMPL-2",
                "command": "cat x",
                "result": '{"ok": true,\n "count": 2}',
            },
            {
                "card": f"{self.guide.relative_to(self.root)}#IMPL-3",
                "command": "echo '{STEP}'",
                "result": "{STEP} (exit 1)",
            },
        ]
        readings_path = self.run_dir / "close-round" / "required-readings.json"
        readings_path.parent.mkdir()
        readings_path.write_text(json.dumps(readings), encoding="utf-8")
        self._write_receipt(["IMPL-1", "IMPL-2", "IMPL-3"])

        report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[self.run_dir.relative_to(self.root)],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.output,
            runtime="codex",
            catalogue=self.catalogue,
        )

        facts = json.loads((self.output / "facts-draft.json").read_text())
        results = facts["sections"]["Card results"]
        self.assertEqual(
            [
                (
                    reading["card"].rpartition("#")[2],
                    reading["command"],
                    reading["result"],
                )
                for reading in readings
            ],
            re.findall(
                r"### (IMPL-\d)\n.*?Command:\n\n```text\n(.*?)\n```\n\n"
                r"Result:\n\n```text\n(.*?)\n```",
                results,
                re.DOTALL,
            ),
        )
        self.assertEqual(
            readings, json.loads((self.output / "required-readings.json").read_text())
        )

    def test_the_signer_brief_keeps_the_drafter_record(self) -> None:
        draft = report_kit.implementation_authorship.embed(
            DRAFT.format(outcome="implemented"),
            {
                "schema": report_kit.implementation_authorship.SCHEMA,
                "drafter": {"resolution": {}, "launch_receipt": {}},
            },
        )
        result, _ = self.claude_kit(report=draft, output="with-draft")
        brief = Path(result["roles"]["signer"]["brief"]).read_text(encoding="utf-8")
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(
            [identity("docs/impl-guides/fixture.md#IMPL-2")],
            [
                identity(card)
                for card in re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
            ],
        )
        lines = brief.splitlines()
        guide_line = next(
            index
            for index, line in enumerate(lines)
            if line.startswith("- Guide: `")
            and identity(line.removeprefix("- Guide: `").removesuffix("`"))
            == identity("docs/impl-guides/fixture.md")
        )
        self.assertEqual(
            "- Earlier draft, to read only: `draft-report.md`", lines[guide_line + 1]
        )
        self.assertEqual("- Run directories:", lines[guide_line + 2])

        without_draft, _ = self.claude_kit(output="without-draft")
        no_draft_brief = Path(without_draft["roles"]["signer"]["brief"]).read_text(
            encoding="utf-8"
        )
        no_draft_lines = no_draft_brief.replace(
            "/without-draft", "/with-draft"
        ).splitlines()
        no_draft_guide = next(
            index
            for index, line in enumerate(no_draft_lines)
            if line.startswith("- Guide: `")
            and identity(line.removeprefix("- Guide: `").removesuffix("`"))
            == identity("docs/impl-guides/fixture.md")
        )
        self.assertEqual(
            (lines[:guide_line], lines[guide_line + 2 :]),
            (no_draft_lines[:no_draft_guide], no_draft_lines[no_draft_guide + 1 :]),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_brief_pins_the_facts_schema_that_renders_a_successor_section(
        self,
    ) -> None:
        report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[self.run_dir.relative_to(self.root)],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.output,
            runtime="codex",
            catalogue=self.catalogue,
        )

        filled = json.loads((self.output / "facts-draft.json").read_text())
        self.assertEqual(
            (round_close.report_preflight.SCHEMA, "implementation"),
            (filled["schema"], filled["role"]),
        )

        sentence = (
            "This report supersedes `docs/impl-guides/previous.md` for the same "
            "delivery round and attempted card subset."
        )
        rendered = round_close.report_preflight.render_draft(
            {
                "schema": round_close.report_preflight.SCHEMA,
                "role": "implementation",
                "title": "Implementation report",
                "sources": ["docs/impl-guides/fixture.md", "none"],
                "sections": {
                    "Summary": {"fields": {}},
                    "Superseded report": sentence,
                },
                "handoff": {
                    "State": "implemented",
                    "Evidence": "fixture",
                    "Next": "none",
                },
            },
            artifact_path="docs/impl-guides/fixture-impl-report.md",
        )
        self.assertIn(f"## Superseded report\n\n{sentence}", rendered)

    def test_existing_brief_is_refused_without_overwrite(self) -> None:
        self.output.mkdir()
        existing = self.output / "signer-brief.md"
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

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_attempt_context_selects_its_cards_in_both_briefs(self) -> None:
        self._write_receipt(["IMPL-1", "IMPL-2", "IMPL-3"])
        context_path = self.root / "attempt-context.json"
        context_path.write_text(
            json.dumps(
                {
                    "attempted_cards": [
                        "docs/plumbrule/impl-guides/fixture.md#IMPL-1",
                        "docs/plumbrule/impl-guides/fixture.md#IMPL-3",
                    ]
                }
            ),
            encoding="utf-8",
        )
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(context_path)}), encoding="utf-8"
        )
        second_run = self.root / "runs" / "wave-2"
        second_run.mkdir()
        (second_run / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(context_path)}), encoding="utf-8"
        )

        report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[
                self.run_dir.relative_to(self.root),
                second_run.relative_to(self.root),
            ],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.root / "attempt-report",
            runtime="codex",
            catalogue=self.catalogue,
        )

        brief = (self.root / "attempt-report" / "signer-brief.md").read_text(
            encoding="utf-8"
        )
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(
            [
                identity("docs/impl-guides/fixture.md#IMPL-1"),
                identity("docs/impl-guides/fixture.md#IMPL-3"),
            ],
            [
                identity(card)
                for card in re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
            ],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_attempt_context_without_guide_cards_is_refused(self) -> None:
        context_path = self.root / "attempt-context.json"
        context_path.write_text(
            json.dumps({"attempted_cards": ["IMPL-99"]}), encoding="utf-8"
        )
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(context_path)}), encoding="utf-8"
        )

        with self.assertRaisesRegex(
            round_close.RoundCloseError, "attempt context names no card from"
        ):
            report_kit.generate(
                root=self.root,
                guide=self.guide.relative_to(self.root),
                run_dirs=[self.run_dir.relative_to(self.root)],
                collections=[self.collection.relative_to(self.root)],
                output_dir=self.root / "invalid-attempt-report",
                runtime="codex",
                catalogue=self.catalogue,
            )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_repair_collection_lists_only_its_attempted_cards_in_the_brief(
        self,
    ) -> None:
        self._write_receipt(["IMPL-2"])
        (self.run_dir / "launch-input.json").write_text(
            json.dumps(
                {
                    "attempt_context": None,
                    "cards": ["IMPL-2"],
                    "verification": "docs/impl-guides/fixture-verify-report.md",
                }
            ),
            encoding="utf-8",
        )

        result = report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[self.run_dir.relative_to(self.root)],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.root / "repair-report",
            runtime="codex",
            catalogue=self.catalogue,
        )

        brief = (self.root / "repair-report" / "signer-brief.md").read_text(
            encoding="utf-8"
        )
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        basis = json.loads(
            Path(result["roles"]["signer"]["route"]).read_text(encoding="utf-8")
        )["basis"]["outcomes"]
        basis_cards = [identity(card) for card in basis]
        brief_cards = [
            identity(card)
            for card in re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
        ]
        self.assertEqual(
            [identity("docs/impl-guides/fixture.md#IMPL-2")],
            basis_cards,
        )
        self.assertEqual(basis_cards, brief_cards)

    def test_with_run_sibling_receipts_match_the_bound_basis_in_the_brief(self) -> None:
        self.guide.write_text(
            "".join(
                f"### IMPL-{number}: card {number}\n\n"
                "#### Definition of Done\n- [ ] Complete.\n\n"
                for number in range(1, 5)
            ),
            encoding="utf-8",
        )
        self._write_receipt(["IMPL-1", "IMPL-2"])
        sibling_collection = self.root / "collections" / "sibling.json"
        self._write_receipt(["IMPL-3", "IMPL-4"], collection=sibling_collection)
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"cards": ["IMPL-1", "IMPL-2"]}), encoding="utf-8"
        )

        result = report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[self.run_dir.relative_to(self.root)],
            collections=[
                self.collection.relative_to(self.root),
                sibling_collection.relative_to(self.root),
            ],
            output_dir=self.root / "with-run-report",
            runtime="codex",
            catalogue=self.catalogue,
        )

        brief = (self.root / "with-run-report" / "signer-brief.md").read_text(
            encoding="utf-8"
        )
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        brief_cards = [
            identity(card)
            for card in re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
        ]
        basis = json.loads(
            Path(result["roles"]["signer"]["route"]).read_text(encoding="utf-8")
        )["basis"]["outcomes"]
        basis_cards = [identity(card) for card in basis]
        expected = [
            identity(f"docs/impl-guides/fixture.md#IMPL-{number}")
            for number in range(1, 5)
        ]
        self.assertEqual(expected, basis_cards)
        self.assertEqual(basis_cards, brief_cards)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_attempt_context_selects_canonical_cards_for_plumbrule_guide(self) -> None:
        self._write_receipt(["IMPL-1", "IMPL-2", "IMPL-3"])
        guide = self.root / "docs" / "plumbrule" / "impl-guides" / "fixture.md"
        guide.parent.mkdir(parents=True)
        guide.write_text(
            "".join(
                f"### IMPL-{number}: card {number}\n\n"
                "#### Definition of Done\n- [ ] Complete.\n\n"
                for number in range(1, 4)
            ),
            encoding="utf-8",
        )
        context_path = self.root / "attempt-context-plumbrule.json"
        context_path.write_text(
            json.dumps(
                {
                    "attempted_cards": [
                        "docs/impl-guides/fixture.md#IMPL-1",
                        "docs/impl-guides/fixture.md#IMPL-3",
                    ]
                }
            ),
            encoding="utf-8",
        )
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(context_path)}), encoding="utf-8"
        )
        second_run = self.root / "runs" / "wave-2"
        second_run.mkdir()
        (second_run / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(context_path)}), encoding="utf-8"
        )

        report_kit.generate(
            root=self.root,
            guide=guide.relative_to(self.root),
            run_dirs=[
                self.run_dir.relative_to(self.root),
                second_run.relative_to(self.root),
            ],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.root / "attempt-report-plumbrule",
            runtime="codex",
            catalogue=self.catalogue,
        )

        brief = (self.root / "attempt-report-plumbrule" / "signer-brief.md").read_text(
            encoding="utf-8"
        )
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(
            [
                identity("docs/plumbrule/impl-guides/fixture.md#IMPL-1"),
                identity("docs/plumbrule/impl-guides/fixture.md#IMPL-3"),
            ],
            [
                identity(card)
                for card in re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
            ],
        )

    def test_one_attempt_context_at_two_paths_is_one_context(self) -> None:
        self._write_receipt(["IMPL-1", "IMPL-2", "IMPL-3"])
        # `pragmatic-review-report-v163.md#CR-01`: a fresh repair-preflight result
        # beside the first, byte-identical, is the same attempt context.
        body = round_evidence.canonical_json(
            {
                "attempted_cards": [
                    "docs/impl-guides/fixture.md#IMPL-1",
                    "docs/impl-guides/fixture.md#IMPL-3",
                ]
            }
        )
        first = self.root / "rp.json"
        second = self.root / "rp3.json"
        first.write_text(body, encoding="utf-8")
        second.write_text(body, encoding="utf-8")
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(first)}), encoding="utf-8"
        )
        second_run = self.root / "runs" / "wave-3"
        second_run.mkdir()
        (second_run / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(second)}), encoding="utf-8"
        )

        report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[self.run_dir.relative_to(self.root), second_run],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.root / "two-path-report",
            runtime="codex",
            catalogue=self.catalogue,
        )

        brief = (self.root / "two-path-report" / "signer-brief.md").read_text(
            encoding="utf-8"
        )
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(
            [
                identity("docs/impl-guides/fixture.md#IMPL-1"),
                identity("docs/impl-guides/fixture.md#IMPL-3"),
            ],
            [
                identity(card)
                for card in re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
            ],
        )

    def test_one_attempt_context_formatted_twice_is_one_attempt(self) -> None:
        self._write_receipt(["IMPL-1", "IMPL-2", "IMPL-3"])
        # OP-01: report-kit selects an attempt by the owner's context digest, the
        # binding's canonical form; different paths, formatting and instructions
        # can describe the same attempt.
        value = {
            "attempted_cards": [
                "docs/impl-guides/fixture.md#IMPL-3",
                "docs/impl-guides/fixture.md#IMPL-1",
            ],
            "launch_admitted": True,
            "inputs": {
                "guide": "docs/impl-guides/fixture.md",
                "verification": "docs/impl-guides/fixture-verify-report.md",
            },
        }
        first = self.root / "contexts" / "wave-1.json"
        second = self.root / "contexts" / "wave-2.json"
        first.parent.mkdir()
        first.write_text(json.dumps(value), encoding="utf-8")
        second.write_text(
            json.dumps(
                {
                    "state": {"repair_invocation": "earlier wording"},
                    **dict(reversed(list(value.items()))),
                },
                indent=4,
            ),
            encoding="utf-8",
        )
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(first)}), encoding="utf-8"
        )
        second_run = self.root / "runs" / "wave-2"
        second_run.mkdir()
        (second_run / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(second.relative_to(self.root))}),
            encoding="utf-8",
        )

        with patch.object(
            report_kit.attempt_identity,
            "attempt_context_digest",
            wraps=report_kit.attempt_identity.attempt_context_digest,
        ) as owner:
            report_kit.generate(
                root=self.root,
                guide=self.guide.relative_to(self.root),
                run_dirs=[self.run_dir.relative_to(self.root), second_run],
                collections=[self.collection.relative_to(self.root)],
                output_dir=self.root / "formatted-report",
                runtime="codex",
                catalogue=self.catalogue,
            )

        brief = (self.root / "formatted-report" / "signer-brief.md").read_text(
            encoding="utf-8"
        )
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(
            (
                2,
                [
                    identity("docs/impl-guides/fixture.md#IMPL-1"),
                    identity("docs/impl-guides/fixture.md#IMPL-3"),
                ],
            ),
            (
                owner.call_count,
                [
                    identity(card)
                    for card in re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
                ],
            ),
        )

    def test_different_attempt_contexts_refuse_and_name_both_paths(self) -> None:
        first = self.root / "first-context.json"
        second = self.root / "second-context.json"
        first.write_text(json.dumps({"attempted_cards": ["IMPL-1"]}), encoding="utf-8")
        second.write_text(json.dumps({"attempted_cards": ["IMPL-2"]}), encoding="utf-8")
        (self.run_dir / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(first)}), encoding="utf-8"
        )
        second_run = self.root / "runs" / "wave-2"
        second_run.mkdir()
        (second_run / "launch-input.json").write_text(
            json.dumps({"attempt_context": str(second)}), encoding="utf-8"
        )

        with self.assertRaises(round_close.RoundCloseError) as refused:
            report_kit.generate(
                root=self.root,
                guide=self.guide.relative_to(self.root),
                run_dirs=[self.run_dir.relative_to(self.root), second_run],
                collections=[self.collection.relative_to(self.root)],
                output_dir=self.root / "mismatched-report",
                runtime="codex",
                catalogue=self.catalogue,
            )
        self.assertEqual(
            "report-kit: run directories name attempt contexts with different "
            "content; prepare every wave of one attempt from one repair-preflight "
            "result: "
            + ", ".join(
                sorted(
                    f"{path.resolve()} (sha256 "
                    f"{round_evidence.attempt_context_digest(path)})"
                    for path in (first, second)
                )
            )
            + "; Next: python3 <resolved-toolkit>/tools/round_evidence.py repair-preflight --root <root> "
            "--guide <guide> --verification <verification report> --ledger <ledger> "
            "--cards <cards>",
            str(refused.exception),
        )

    def test_route_refusal_writes_no_kit_files(self) -> None:
        with (
            patch.object(
                report_kit.implementation_authorship,
                "resolve_route",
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

    def claude_kit(
        self,
        cards: tuple[str, ...] = ("IMPL-2",),
        *,
        report: str | None = None,
        output: str = "kit",
    ) -> tuple[dict, Path]:
        """A Claude kit whose one collection admitted *cards*, optionally a draft."""
        cache = write_cache(self.root / "claude-catalogue.json")
        receipt = {"cards": list(cards), "terminal_state": "complete", "owner": "w"}
        self.collection.write_text(
            json.dumps({"manifest": {"workers": []}, "receipts": [receipt]}),
            encoding="utf-8",
        )
        draft = None
        if report is not None:
            draft = self.root / "draft-report.md"
            draft.write_text(report, encoding="utf-8")
        result = report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[self.run_dir.relative_to(self.root)],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.root / output,
            runtime="claude-code",
            catalogue=cache.relative_to(self.root),
            report=draft,
        )
        return result, cache

    def signer_route(self, cache: Path, **map_or_report: object) -> dict:
        resolve = round_close.implementation_authorship.resolve_route
        return resolve("signer", "claude-code", catalogue=cache, **map_or_report)[
            "resolved"
        ]

    def test_a_single_author_kit_uses_its_admitted_outcome_map(self) -> None:
        result, cache = self.claude_kit()
        signer = result["roles"]["signer"]
        pinned = {"model": signer["model"], "effort": signer["effort"]}
        one_card = self.signer_route(cache, report=DRAFT.format(outcome="implemented"))
        self.assertEqual(one_card, pinned)
        self.assertNotEqual(self.signer_route(cache), pinned)
        script = Path(signer["script"]).read_text(encoding="utf-8")
        self.assertEqual(
            [(pinned["model"], pinned["effort"])],
            re.findall(r'model: "([^"]+)", effort: "([^"]+)"', script),
        )
        routes = sorted((self.root / "kit").rglob("*-route.json"))
        self.assertEqual(["signer-route.json"], [path.name for path in routes])
        written = json.loads(routes[0].read_text(encoding="utf-8"))
        basis_cards = {
            identity(card): outcome
            for card, outcome in written["basis"]["outcomes"].items()
        }
        self.assertEqual(
            (
                pinned,
                {identity("docs/impl-guides/fixture.md#IMPL-2"): "implemented"},
            ),
            (written["route"]["resolved"], basis_cards),
        )
        self.assertEqual("collections", written["basis"]["source"])

    def test_the_signer_route_reads_a_card_outcome_map(self) -> None:
        cache = write_cache(self.root / "claude-catalogue.json")
        floor = self.signer_route(cache)
        single = self.signer_route(cache, outcomes={"g.md#IMPL-2": "implemented"})
        self.assertNotEqual(floor, single)
        self.assertEqual(
            single, self.signer_route(cache, outcomes={"g.md#IMPL-2": "failed"})
        )
        three, _ = self.claude_kit(("IMPL-1", "IMPL-2", "IMPL-3"), output="three")
        failed, _ = self.claude_kit(
            report=DRAFT.format(outcome="failed"), output="failed"
        )
        for kit in (three, failed):
            signer = kit["roles"]["signer"]
            self.assertNotEqual(
                floor, {"model": signer["model"], "effort": signer["effort"]}
            )
        route = json.loads(Path(failed["roles"]["signer"]["route"]).read_text())
        self.assertEqual(
            ("report", "draft-report.md"),
            (route["basis"]["source"], route["basis"]["report"]),
        )
        parsed = round_close._parser().parse_args(
            ["report-kit", *self._arguments(), "--report", "draft-report.md"]
        )
        self.assertEqual(Path("draft-report.md"), parsed.report)

    def test_a_kit_script_launched_after_its_evidence_expires_throws_before_agent(
        self,
    ) -> None:
        node = shutil.which("node")
        if node is None:
            self.skipTest("the Workflow script needs Node")
        result, _ = self.claude_kit()
        for role, paths in result["roles"].items():
            route = json.loads(Path(paths["route"]).read_text(encoding="utf-8"))
            expires = claude_models.expires_at(route["route"]["model_evidence"])
            script = Path(paths["script"]).read_text(encoding="utf-8")
            for at, expected in (
                (expires - 1, {"model": paths["model"], "effort": paths["effort"]}),
                (
                    expires,
                    "CLAUDE_MODEL_EVIDENCE_STALE: run report-kit again before launch",
                ),
            ):
                program = (
                    f"const args = {{launchedAt: {at}}}; const calls = []; "
                    "const phase = () => {}; const agent = (prompt, options) => "
                    "{ calls.push({model: options.model, effort: options.effort}); }; "
                    "try { await (async () => {"
                    + script.replace("export const meta", "const meta")
                    + "})(); console.log(JSON.stringify(calls[0])); } catch (e) "
                    "{ console.log(JSON.stringify(e.message)); if (calls.length) process.exit(2); }"
                )
                done = subprocess.run(
                    [node, "--input-type=module"],
                    input=program,
                    text=True,
                    capture_output=True,
                    check=True,
                )
                with self.subTest(role=role, at=at):
                    self.assertEqual(expected, json.loads(done.stdout))

    def test_signer_brief_embeds_renderable_mechanical_facts_template(self) -> None:
        from tools import report_preflight

        self._write_receipt(["IMPL-1", "IMPL-2"])
        report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[self.run_dir.relative_to(self.root)],
            collections=[self.collection.relative_to(self.root)],
            output_dir=self.output.relative_to(self.root),
            runtime="codex",
            catalogue=self.catalogue.relative_to(self.root),
        )
        facts = json.loads((self.output / "facts-draft.json").read_text())
        facts.pop("cost")
        path = "docs/impl-guides/fixture-impl-report-20261207-1400.md"
        with self.assertRaises(report_preflight.DraftError):
            report_preflight.render_draft(facts, artifact_path=path, root=None)
        facts["sources"][1] = "none"
        facts["sections"]["Summary"]["fields"]["Previous verification-chain head"] = (
            "`none`"
        )
        facts["sections"]["Card results"] = facts["sections"]["Card results"].replace(
            "<outcome>", "implemented"
        )
        rendered = report_preflight.render_draft(facts, artifact_path=path, root=None)
        artifact, _shape = report_preflight._guard()._artifact_from_text(
            "docs/impl-guides/fixture-impl-report-20261207-1400.md",
            rendered,
        )
        self.assertEqual(artifact.errors, [])
        self.assertEqual(
            sorted(artifact.results),
            [
                identity("docs/impl-guides/fixture.md#IMPL-1"),
                identity("docs/impl-guides/fixture.md#IMPL-2"),
            ],
        )

    def test_the_filled_wave_gate_status_passes_the_published_reader(self) -> None:
        from tools import report_preflight

        close = self.run_dir / "close-round" / "06-close.out"
        close.parent.mkdir()
        handover = (
            "## Steps\n\n| # | Step | Status | Exit | Detail |\n"
            "|---|---|---|---|---|\n| 6 | close | ok | 0 | done |\n"
        )
        gate = {"step": "gate", "exit": 0, "detail": "zażółć"}
        close.write_text(
            json.dumps({"command": "close", "steps": [gate], "padding": "x" * 500})
        )
        captured, _ = report_kit._wave_gate_evidence(
            self.run_dir, handover, prefill=True
        )
        runs = {self.run_dir: captured}
        first = report_facts._gate_status(runs, [2], 2, repair=False)
        self.assertEqual(report_facts.OPEN, first.split("; ")[0])
        repaired = report_facts._gate_status(runs, [2], 2, repair=True).split("; ")
        self.assertEqual("wave 1: not attempted", repaired[0])
        skill = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        field = report_preflight.published_wave_gate_field(skill)
        combined = report_facts._gate_status(runs, [{1, 3}], 3, repair=True)
        self.assertEqual(
            [
                "wave 1: 0 (marker present, log 10B)",
                "wave 2: not attempted",
                "wave 3: 0 (marker present, log 10B)",
            ],
            combined.split("; "),
        )
        filled = report_facts._gate_status(runs, [1], 1, repair=False)
        self.assertEqual("wave 1: 0 (marker present, log 10B)", filled)
        self.assertEqual(
            [],
            report_preflight.wave_gate_record_defects(
                f"- **{field}:** {filled}", 1, field
            ),
        )
        close.write_text(
            json.dumps({"command": "close", "steps": [{**gate, "detail": ""}]})
        )
        silent, _ = report_kit._wave_gate_evidence(self.run_dir, handover, prefill=True)
        self.assertEqual(
            "wave 1: blocked",
            report_facts._gate_status(
                {self.run_dir: silent}, [1], 1, repair=False
            ).partition(" — ")[0],
        )
        close.write_text(json.dumps({"steps": []}))
        unread, _ = report_kit._wave_gate_evidence(self.run_dir, handover, prefill=True)
        for repair in (False, True):
            self.assertEqual(
                f"wave 1: blocked — gate exit or log unavailable; `{self.run_dir}` exit unavailable, close exit 0, gate unavailable in `06-close.out`",
                report_facts._gate_status(
                    {self.run_dir: unread}, [1], 1, repair=repair
                ),
            )

    def test_final_tests_are_filled_only_from_one_stated_count(self) -> None:
        close = self.run_dir / "close-round"
        close.mkdir()
        record = {"gates": ["full regression"], "exit": 0, "measured": "a" * 40}
        record["argv"] = ["python3", "-c", "print('two words')"]
        (close / "target-gate.record.json").write_text(json.dumps(record))
        for log, count in (
            ("Ran 3 tests in 1s\n\nOK\n", "3, `python3 -c 'print("),
            ("Ran 1 test in 1s\nRan 2 tests in 1s\n", report_facts.OPEN),
            ("all fine\n", report_facts.OPEN),
        ):
            with self.subTest(log=log):
                (close / "target-gate.log").write_text(log)
                final, _records = report_facts._final_tests(self.run_dir)
                self.assertEqual(count, final[: len(count)])

    def test_a_kit_never_overwrites_a_file_of_an_earlier_one(self) -> None:
        self._write_receipt(["IMPL-1", "IMPL-2", "IMPL-3"])
        for name in (*report_kit.KIT_FILES, "report-draft.md", "decisions.json"):
            with self.subTest(file=name):
                output = self.root / f"kit-{name}"
                output.mkdir()
                (output / name).write_text("kept\n")
                with self.assertRaisesRegex(ValueError, "already contains"):
                    report_kit.generate(
                        root=self.root,
                        guide=self.guide.relative_to(self.root),
                        run_dirs=[self.run_dir.relative_to(self.root)],
                        collections=[self.collection.relative_to(self.root)],
                        output_dir=output,
                        runtime="codex",
                        catalogue=self.catalogue,
                    )
                self.assertEqual("kept\n", (output / name).read_text())

    def test_signer_owned_values_are_not_prefilled_in_the_skeleton(self) -> None:
        self.assertEqual(class_history_sites(ROOT), [])


class CollectionCoverageTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.guide = self.root / "docs" / "impl-guides" / "fixture.md"
        self.guide.parent.mkdir(parents=True)
        self.guide.write_text(
            "### IMPL-1: first\n\n**Wave:** 1\n\n#### Definition of Done\n- [ ] Complete.\n\n"
            "### IMPL-2: second\n\n**Wave:** 2\n\n#### Definition of Done\n- [ ] Complete.\n",
            encoding="utf-8",
        )
        self.run_paths = [self.root / "runs" / f"wave-{number}" for number in (1, 2)]
        for path in self.run_paths:
            path.mkdir(parents=True)
        self.collection_paths = [
            self.root / "runs" / f"wave-{number}" / "collect.json" for number in (1, 2)
        ]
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

    def write_launch(
        self, run_path: Path, cards: list[str], *, attempt_context: str | None = None
    ) -> None:
        launch = {"agents": [{"cards": cards}]}
        if attempt_context is not None:
            launch["attempt_context"] = attempt_context
        (run_path / "launch-input.json").write_text(
            json.dumps(launch), encoding="utf-8"
        )

    def write_collection(
        self, collection_path: Path, cards: list[str], *, state: str = "complete"
    ) -> None:
        collection_path.write_text(
            json.dumps({"receipts": [{"cards": cards, "terminal_state": state}]}),
            encoding="utf-8",
        )

    def generate(
        self,
        run_paths: list[Path],
        collection_paths: list[Path],
        output_name: str,
    ) -> dict:
        return report_kit.generate(
            root=self.root,
            guide=self.guide.relative_to(self.root),
            run_dirs=[path.relative_to(self.root) for path in run_paths],
            collections=[path.relative_to(self.root) for path in collection_paths],
            output_dir=Path(output_name),
            runtime="codex",
            catalogue=self.catalogue.relative_to(self.root),
        )

    def test_omitted_wave_collection_refuses_and_writes_no_kit(self) -> None:
        self.write_launch(self.run_paths[0], ["IMPL-1"])
        self.write_launch(self.run_paths[1], ["IMPL-2"])
        self.write_collection(self.collection_paths[1], ["IMPL-2"])

        with self.assertRaises(round_close.RoundCloseError) as refused:
            self.generate(self.run_paths, [self.collection_paths[1]], "omitted-wave")

        self.assertEqual(["IMPL-1"], re.findall(r"IMPL-\d+", str(refused.exception)))
        self.assertFalse((self.root / "omitted-wave").exists())

    def test_corrupt_launch_cannot_hide_a_missing_receipt(self) -> None:
        guide_ref = self.guide.relative_to(self.root).as_posix()
        cards = [f"{guide_ref}#IMPL-{wave}" for wave in (1, 2)]
        context = self.root / "attempt.json"
        context.write_text(json.dumps({"attempted_cards": cards}), encoding="utf-8")
        for wave, (run, collection, card) in enumerate(
            zip(self.run_paths, self.collection_paths, cards, strict=True), 1
        ):
            self.write_launch(run, [card], attempt_context=context.name)
            self.write_collection(collection, [card])
            close = run / "close-round"
            close.mkdir()
            (close / "handover.md").write_text(
                f"- Wave: {wave} (run {run.name})\n\n## Steps\n\n"
                "| # | Step | Status | Exit | Detail |\n"
                "|---|---|---|---|---|\n"
                "| 6 | gate | ok | 0 | done |\n",
                encoding="utf-8",
            )
            (close / "06-gate.log").write_bytes(b"passed")

        self.generate(self.run_paths, self.collection_paths, "complete")
        brief = (self.root / "complete" / "signer-brief.md").read_text(encoding="utf-8")
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual([f"- `{card}`" for card in cards], card_section.splitlines())

        self.collection_paths[0].write_text('{"receipts": []}', encoding="utf-8")
        with self.assertRaisesRegex(
            round_close.RoundCloseError, "collections do not cover cards IMPL-1"
        ):
            self.generate(self.run_paths, self.collection_paths, "missing-receipt")
        self.assertFalse((self.root / "missing-receipt").exists())

        launch = self.run_paths[0] / "launch-input.json"
        for output, unreadable in (("bad-json", b"{"), ("bad-utf8", b"\xff")):
            with self.subTest(output=output):
                launch.write_bytes(unreadable)
                with self.assertRaisesRegex(
                    round_close.RoundCloseError,
                    r"launch input is not readable JSON: .*wave-1/launch-input\.json",
                ):
                    self.generate(self.run_paths, self.collection_paths, output)
                self.assertFalse((self.root / output).exists())

    def test_every_waves_collection_covers_its_cards(self) -> None:
        self.write_launch(self.run_paths[0], ["IMPL-1"])
        self.write_launch(self.run_paths[1], ["IMPL-2"])
        self.write_collection(self.collection_paths[0], ["IMPL-1"], state="failed")
        self.write_collection(self.collection_paths[1], ["IMPL-2"])

        self.generate(self.run_paths, self.collection_paths, "all-waves")

        brief = (self.root / "all-waves" / "signer-brief.md").read_text(
            encoding="utf-8"
        )
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        cards = re.findall(r"^- `([^`]+)`$", card_section, re.MULTILINE)
        self.assertEqual(
            [
                identity("docs/impl-guides/fixture.md#IMPL-1"),
                identity("docs/impl-guides/fixture.md#IMPL-2"),
            ],
            [identity(card) for card in cards],
        )

    def test_inferred_runs_contribute_ordered_gate_evidence(self) -> None:
        first, second = self.run_paths
        for wave, (run, collection) in enumerate(
            zip(self.run_paths, self.collection_paths, strict=True), 1
        ):
            card = f"IMPL-{wave}"
            (run / "launch-input.json").write_text(
                json.dumps({"wave": wave, "agents": [{"cards": [card]}]}),
                encoding="utf-8",
            )
            self.write_collection(collection, [card])
        close = first / "close-round"
        close.mkdir()
        (close / "handover.md").write_text(
            "## Steps\n\n| # | Step | Status | Exit | Detail |\n"
            "|---|---|---|---|---|\n"
            "| 6 | gate | failed | 7 | failed |\n"
            "| 7 | target-gate | ok | 0 | done |\n"
            "| 8 | full-gate | ok | 0 | done |\n"
            "| 9 | readings | ok | 0 | done |\n",
            encoding="utf-8",
        )
        (close / "06-gate.log").write_bytes("ą".encode() * 3)
        (close / "target-gate.log").touch()
        (close / "full-gate.log").write_bytes(b"full")
        alias = self.root / "alias"
        alias.symlink_to(second, target_is_directory=True)
        for destination in ("gate-evidence", "gate-evidence-repeat"):
            self.generate([second, alias], self.collection_paths[::-1], destination)
            brief = (self.root / destination / "signer-brief.md").read_text(
                encoding="utf-8"
            )
            run_rows = (
                brief.split("- Run directories:\n", 1)[1]
                .split("- Collections:", 1)[0]
                .splitlines()
            )
            self.assertEqual(["  - `runs/wave-1`", "  - `runs/wave-2`"], run_rows)
            section = brief.split("## Wave gate evidence\n\n")[1].split("\n\n")[0]
            facts = json.loads(
                (self.root / destination / "facts-draft.json").read_text()
            )
            self.assertEqual(
                facts["sections"]["Summary"]["fields"]["Wave gate exit status"],
                section.splitlines()[0],
            )
            self.assertEqual(
                "- `runs/wave-1` — gate exit 7, log 6 B; "
                "target-gate exit 0, log 0 B; full-gate exit 0, log 4 B\n"
                "- `runs/wave-2` — exit unavailable, log unavailable",
                "\n".join(section.splitlines()[1:]),
            )

    def test_receipt_cards_order_close_only_runs_without_readable_handover(
        self,
    ) -> None:
        first, second = self.run_paths
        guide_ref = self.guide.relative_to(self.root).as_posix()
        for wave, collection in enumerate(self.collection_paths, 1):
            self.write_collection(collection, [f"{guide_ref}#IMPL-{wave}"])
        (second / "launch-input.json").write_text('{"wave": 2}', encoding="utf-8")
        close = first / "close-round"
        close.mkdir()
        (close / "06-gate.log").write_bytes(b"unbound")
        for metadata in ("missing", "unreadable"):
            with self.subTest(metadata=metadata):
                if metadata == "unreadable":
                    (close / "handover.md").write_bytes(b"\xff")
                self.generate([second], self.collection_paths[::-1], metadata)
                brief = (self.root / metadata / "signer-brief.md").read_text(
                    encoding="utf-8"
                )
                self.assertEqual(
                    ["  - `runs/wave-1`", "  - `runs/wave-2`"],
                    brief.split("- Run directories:\n", 1)[1]
                    .split("- Collections:", 1)[0]
                    .splitlines(),
                )
                self.assertEqual(
                    "- `runs/wave-1` — exit unavailable, log unavailable\n"
                    "- `runs/wave-2` — exit unavailable, log unavailable",
                    brief.split("## Wave gate evidence\n\n")[1].split("\n\n")[0],
                )

    def test_gate_evidence_requires_a_unique_steps_row_with_a_numeric_exit(
        self,
    ) -> None:
        run = self.run_paths[0]
        close = run / "close-round"
        close.mkdir()
        (close / "06-gate.log").touch()
        (close / "full-gate.log").write_bytes(b"unbound")
        table = (
            "| # | Step | Status | Exit | Detail |\n"
            "|---|---|---|---|---|\n"
            "| 6 | gate | skipped | | no exit |\n"
            "| 7 | target-gate | ok | 0 | no log |\n"
            "| 8 | full-gate | ok | 0 | ambiguous |\n"
            "| 9 | full-gate | failed | 2 | ambiguous |\n"
        )
        self.assertEqual(
            "gate exit unavailable, log 0 B; target-gate exit 0, log unavailable; "
            "full-gate exit unavailable, log unavailable",
            report_kit._wave_gate_evidence(run, f"## Steps\n\n{table}")[1],
        )
        self.assertEqual(
            "exit unavailable, log unavailable",
            report_kit._wave_gate_evidence(run, f"## Other\n\n{table}")[1],
        )

    def test_wave_gate_evidence_reads_the_captured_close_substep(self) -> None:
        run = self.run_paths[0]
        close = run / "close-round"
        close.mkdir()
        (close / "02-close.out").write_text(
            json.dumps(
                {
                    "command": "close",
                    "steps": [
                        {"step": "collect", "exit": 0},
                        {"step": "gate", "exit": 7},
                    ],
                }
            ),
            encoding="utf-8",
        )
        handover = (
            "## Steps\n\n| # | Step | Status | Exit | Detail |\n"
            "|---|---|---|---|---|\n"
            "| 2 | close | failed | 1 | close:gate refused |\n"
        )
        self.assertEqual(
            "gate exit 7, log unavailable, close exit 1 in `02-close.out`",
            report_kit._wave_gate_evidence(run, handover)[1],
        )
        (close / "02-close.out").unlink()
        self.assertEqual(
            "close exit 1, gate unavailable in `02-close.out`",
            report_kit._wave_gate_evidence(run, handover)[1],
        )

    def test_padded_and_unpadded_receipts_use_the_exact_guide_spelling(self) -> None:
        for heading, receipt in (("IMPL-01", "IMPL-1"), ("IMPL-1", "IMPL-01")):
            with self.subTest(heading=heading, receipt=receipt):
                self.guide.write_text(
                    f"### {heading}: sample\n\n#### Definition of Done\n- [ ] Complete.\n",
                    encoding="utf-8",
                )
                self.write_launch(self.run_paths[0], [heading])
                self.write_collection(self.collection_paths[0], [receipt])

                self.generate(
                    [self.run_paths[0]],
                    [self.collection_paths[0]],
                    f"spelling-{heading}",
                )

                route = json.loads(
                    (
                        self.root
                        / f"spelling-{heading}"
                        / "signer-run"
                        / "signer-route.json"
                    ).read_text(encoding="utf-8")
                )
                self.assertEqual(
                    {
                        f"{self.guide.relative_to(self.root).as_posix()}#{heading}": "implemented"
                    },
                    route["basis"]["outcomes"],
                )

    def test_ambiguous_normalized_headings_refuse_deterministically(self) -> None:
        self.guide.write_text(
            "### IMPL-1: plain\n### IMPL-01: padded\n", encoding="utf-8"
        )
        with self.assertRaises(round_close.RoundCloseError) as first:
            report_kit.verify_collections_cover_runs(
                self.root,
                self.guide,
                self.run_paths[:1],
                self.collection_paths[:1],
                None,
            )
        with self.assertRaises(round_close.RoundCloseError) as second:
            report_kit.verify_collections_cover_runs(
                self.root,
                self.guide,
                self.run_paths[:1],
                self.collection_paths[:1],
                None,
            )
        self.assertEqual(str(first.exception), str(second.exception))
        self.assertIn("IMPL-1 and IMPL-01", str(first.exception))

    def test_unrelated_receipt_does_not_cover_an_attempted_card(self) -> None:
        self.write_launch(self.run_paths[0], ["IMPL-1"])
        self.write_collection(self.collection_paths[0], ["IMPL-3"])

        with self.assertRaises(round_close.RoundCloseError) as refused:
            self.generate([self.run_paths[0]], [self.collection_paths[0]], "unrelated")

        self.assertIn("IMPL-1", str(refused.exception))

    def test_uncovered_required_reading_refuses(self) -> None:
        self.write_collection(self.collection_paths[0], ["IMPL-1"])
        readings_path = self.run_paths[0] / "close-round" / "required-readings.json"
        readings_path.parent.mkdir()
        readings_path.write_text(
            json.dumps(
                [
                    {
                        "card": "docs/impl-guides/fixture.md#IMPL-2",
                        "command": "true",
                        "result": "(no stdout; exit 0)",
                    }
                ]
            ),
            encoding="utf-8",
        )

        with self.assertRaises(round_close.RoundCloseError) as refused:
            self.generate([self.run_paths[0]], [self.collection_paths[0]], "unread")

        self.assertEqual(["IMPL-2"], re.findall(r"IMPL-\d+", str(refused.exception)))

    def test_attempt_context_keeps_a_card_launched_after_preflight(self) -> None:
        context_path = self.root / "attempt-context.json"
        context_path.write_text(
            json.dumps({"attempted_cards": ["docs/impl-guides/fixture.md#IMPL-2"]}),
            encoding="utf-8",
        )
        self.write_launch(
            self.run_paths[0],
            ["IMPL-1"],
            attempt_context=str(context_path.relative_to(self.root)),
        )
        self.write_collection(self.collection_paths[0], ["IMPL-2"])

        with self.assertRaisesRegex(
            round_close.RoundCloseError, "collections do not cover cards IMPL-1"
        ):
            self.generate(
                [self.run_paths[0]], [self.collection_paths[0]], "missing-join"
            )

        self.write_collection(self.collection_paths[0], ["IMPL-1", "IMPL-2"])
        kit = self.generate(
            [self.run_paths[0]], [self.collection_paths[0]], "attempt-scope"
        )
        brief = Path(kit["roles"]["signer"]["brief"]).read_text(encoding="utf-8")
        self.assertEqual(
            ["IMPL-1", "IMPL-2"],
            re.findall(
                r"IMPL-\d+", brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
            ),
        )

    def test_missing_launch_input_and_launch_without_agents_add_no_expected_cards(
        self,
    ) -> None:
        self.write_collection(self.collection_paths[0], [])
        (self.run_paths[1] / "launch-input.json").write_text("{}", encoding="utf-8")

        for run_path, output_name in zip(
            self.run_paths, ("missing-input", "no-agents"), strict=True
        ):
            with self.subTest(output=output_name):
                self.generate([run_path], [self.collection_paths[0]], output_name)
                self.assertTrue((self.root / output_name / "signer-brief.md").is_file())


class AuthorJudgmentTests(unittest.TestCase):
    """`report_facts.judged`: the author's answers join the filled facts, or refuse."""

    def facts(self) -> dict[str, Any]:
        return {
            "sections": {
                "Summary": {"fields": {"Result commit": "`abc`", "Warnings": "x"}},
                "Card results": "| `g.md#IMPL-1` | <outcome> | <evidence> |",
                "Deviations from plan": "<section body>",
            },
            "handoff": {"State": "<state>"},
        }

    ANSWERS: ClassVar[dict[str, Any]] = {
        "IMPL-1": {"outcome": "failed", "evidence": r"\1 refused `x | y`"},
        "State": "partial",
        "Deviations from plan": "none",
    }

    def test_the_answers_fill_exactly_the_open_values(self) -> None:
        joined = report_facts.judged(self.facts(), self.ANSWERS)
        self.assertEqual(
            r"| `g.md#IMPL-1` | failed | \1 refused `x | y` |",
            joined["sections"]["Card results"],
        )
        self.assertEqual("partial", joined["handoff"]["State"])
        self.assertEqual([], report_facts.open_values(joined))

    def test_an_unanswered_or_unknown_name_refuses_naming_it(self) -> None:
        for name in self.ANSWERS:
            answers = {key: self.ANSWERS[key] for key in self.ANSWERS if key != name}
            place = "Card results" if name == "IMPL-1" else name
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(ValueError, f"nobody answered .*{place}"),
            ):
                report_facts.judged(self.facts(), answers)
        for empty in (
            *(None, "", {"outcome": "implemented", "evidence": None}),
            {"outcome": "implemented", "evidence": " "},
        ):
            name = "IMPL-1" if isinstance(empty, dict) else "State"
            with self.assertRaisesRegex(ValueError, "nobody answered"):
                report_facts.judged(self.facts(), {**self.ANSWERS, name: empty})
        for extra in (
            *({"Surprise": "x"}, {"IMPL-9": {"outcome": "implemented"}}),
            {"Card results": "| `g.md#IMPL-1` | implemented | |"},
        ):
            with self.assertRaisesRegex(
                ValueError, f"no place for {next(iter(extra))}"
            ):
                report_facts.judged(self.facts(), {**self.ANSWERS, **extra})
        for no_object in (None, []):
            with self.assertRaisesRegex(ValueError, "no object"):
                report_facts.judged(self.facts(), no_object)

    def test_a_recorded_value_is_replaced_only_with_a_stated_deviation(self) -> None:
        replaced = {**self.ANSWERS, "Result commit": "`def`"}
        for none in ("none", "`none`", "None.", "—"):
            with self.assertRaisesRegex(ValueError, "Result commit replaces"):
                report_facts.judged(
                    self.facts(), {**replaced, "Deviations from plan": none}
                )
        stated = {**replaced, "Deviations from plan": "the record named a stale commit"}
        fields = report_facts.judged(self.facts(), stated)["sections"]["Summary"]
        self.assertEqual("`def`", fields["fields"]["Result commit"])
        # Rows under a table's header extend it.
        extended = {**self.ANSWERS, "Warnings": "before\nx\nmore"}
        report_facts.judged(self.facts(), extended)


class ReportKitRefusalRouteTests(unittest.TestCase):
    """OP-03 (IMPL-17): a report-kit refusal ends with its lawful next step."""

    def test_every_toolkit_route_names_the_resolved_toolkit(self) -> None:
        # v164 CR-01: a consumer cannot run a target-relative `python3 tools/…`.
        routes = {
            name: value
            for name, value in vars(report_kit).items()
            if name.endswith("_COMMAND") and isinstance(value, str)
        }
        self.assertEqual(
            sorted(routes),
            ["KIT_AGY_COMMAND", "KIT_COMMAND", "REPAIR_PREFLIGHT_COMMAND"],
        )
        self.assertEqual(
            [
                name
                for name, value in sorted(routes.items())
                if not value.startswith("python3 <resolved-toolkit>/tools/")
            ],
            [],
        )

    def test_a_missing_run_directory_names_the_report_kit_command(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            with self.assertRaises(round_close.RoundCloseError) as caught:
                report_kit._input_path(root, Path("absent"), directory=True)
        self.assertEqual(
            str(caught.exception),
            f"report-kit: run directory is missing: {root / 'absent'}; Next: "
            "python3 <resolved-toolkit>/tools/round_close.py report-kit --guide <guide> --run-dir "
            "<run-dir> --collection <collection> --output-dir <output-dir> "
            "--runtime <runtime>",
        )
