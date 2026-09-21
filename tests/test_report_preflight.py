"""Report-only repairs retain authorship before an independent verifier launches."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools import report_preflight as subject
from tools import round_evidence as evidence


class SourceIdentityTests(unittest.TestCase):
    def test_aliases_preserve_order_and_reject_other_sources(self):
        text = (
            "**Source:** `docs/plumbrule/impl-guides/g.md`, `none`\n\n"
            "## Summary\n"
            "- **Source guide:** docs/impl-guides/g.md\n"
            "- **Previous verification-chain head:** none\n\n"
            "## Handoff\n- Source: `docs/impl-guides/g.md`\n"
        )
        self.assertEqual([], subject.source_errors(text, "implementation"))
        self.assertIn(
            "Handoff Source differs",
            "; ".join(
                subject.source_errors(
                    text.replace(
                        "- Source: `docs/impl-guides/g.md`",
                        "- Source: `docs/impl-guides/other.md`",
                    ),
                    "implementation",
                )
            ),
        )


class VerifierReadinessTests(unittest.TestCase):
    CARD = "docs/impl-guides/guide.md#IMPL-88"
    COMMAND = "python3 acceptance/run.py --op OP-01 --no-cache"
    RESULT = '{"value":"gitindex=unchanged","at_target":true}'

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "fixture")
        (self.root / "product.py").write_text("# working product\n")
        (self.root / "old-report.md").write_text("historical report missing readings\n")
        self.base = self.commit()
        self.text = (
            "# Implementation Report\n\n## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.CARD}` | implemented | recording corrected; no product edit |\n\n"
            f"### IMPL-88 — Required readings\n\n`{self.COMMAND}`\n\n"
            f"```json\n{self.RESULT}\n```\n"
        )
        (self.root / "new-report.md").write_text(self.text)
        self.head = self.commit()
        native = self.native = Path(self.directory.name) / "writer.jsonl"
        native.write_text(
            "\n".join(
                json.dumps(row)
                for row in [
                    {
                        "type": "session_meta",
                        "timestamp": "2026-09-20T10:00:00Z",
                        "payload": {"session_id": "writer:report"},
                    },
                    {"type": "event_msg", "payload": {"type": "task_complete"}},
                ]
            )
        )
        capture = evidence.capture(
            self.root, self.base, agent="Agent 1", runtime="codex", record=native
        )
        guide = self.guide = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: record** — IMPL-88 — files: `new-report.md` — complexity: M — reasoning: high\n"
        )
        collection = evidence.generate_round(self.root, guide, 1, [capture], self.head)
        self.ready = {
            "admitted_head": self.head,
            "collection": collection,
            "required_readings": [
                {"card": self.CARD, "command": self.COMMAND, "result": self.RESULT}
            ],
        }

    def git(self, *args):
        return evidence.git(self.root, *args).decode().strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def errors(self, text=None, ready=None):
        return subject.verifier_readiness_errors(
            text or self.text,
            root=self.root,
            artifact_path="new-report.md",
            readiness=ready or self.ready,
        )

    def rewrite_report(self, text):
        self.text = text
        (self.root / "new-report.md").write_text(text)
        self.head = self.commit()
        capture = evidence.capture(
            self.root, self.base, agent="Agent 1", runtime="codex", record=self.native
        )
        self.ready["admitted_head"] = self.head
        self.ready["collection"] = evidence.generate_round(
            self.root, self.guide, 1, [capture], self.head
        )

    def test_record_only_repair_is_ready_without_product_change_or_closure(self):
        self.assertEqual([], self.errors())
        self.assertEqual(
            "new-report.md", self.git("diff", "--name-only", self.base, self.head)
        )
        self.assertEqual(
            "historical report missing readings", self.git("show", "HEAD:old-report.md")
        )
        self.assertNotIn("verified", self.text)

    def test_one_of_six_card_receipts_refuses_even_without_reading_obligations(self):
        rows = "\n".join(
            f"| `{self.CARD.replace('IMPL-88', f'IMPL-{number}')}` | failed | needs repair |"
            for number in range(89, 94)
        )
        self.rewrite_report(
            self.text.replace("\n\n### IMPL-88", f"\n{rows}\n\n### IMPL-88")
        )
        self.ready["required_readings"] = []
        self.assertIn(
            "missing card receipts: IMPL-89, IMPL-90, IMPL-91, IMPL-92, IMPL-93",
            "; ".join(self.errors()),
        )

    def test_foreign_guide_cannot_borrow_a_same_id_card_receipt(self):
        source = "**Source:** `docs/plumbrule/impl-guides/guide.md`, `none`\n\n"
        self.rewrite_report(source + self.text)
        self.assertEqual([], self.errors())
        self.rewrite_report(
            self.text.replace(
                f"`{self.CARD}`", f"`{self.CARD.replace('guide.md', 'foreign.md')}`"
            )
        )
        self.ready["required_readings"] = []
        self.assertIn(
            "Card results name a different source guide", "; ".join(self.errors())
        )

    def test_same_guide_report_repair_uses_noop_worker_and_real_report_writer(self):
        # The original guide owns product.py, not the later implementation
        # report. The worker measures without product edits; the integrator
        # writes the fresh report through the existing record boundary.
        product_guide = self.guide.replace("new-report.md", "product.py")
        worker = evidence.capture(
            self.root, self.head, agent="Agent 1", runtime="codex", record=self.native
        )
        report_path = "docs/impl-guides/repair-impl-report-20260920-1730.md"
        report = self.root / report_path
        report.parent.mkdir(parents=True)
        report.write_text(self.text)
        repair_head = self.commit()
        integrator = evidence.capture(
            self.root, self.head, integration_owner="orchestrator:repair-report"
        )
        collection = evidence.generate_round(
            self.root, product_guide, 1, [worker, integrator], repair_head
        )
        self.assertEqual(
            [],
            subject.verifier_readiness_errors(
                self.text,
                root=self.root,
                artifact_path=report_path,
                readiness={
                    **self.ready,
                    "admitted_head": repair_head,
                    "collection": collection,
                },
            ),
        )
        self.assertEqual(
            report_path, self.git("diff", "--name-only", self.head, repair_head)
        )
        self.assertEqual(
            [],
            next(row for row in collection["receipts"] if row["cards"])[
                "actual_changed_paths"
            ],
        )
        parsed, _ = subject._guard()._artifact_from_text(
            report_path, report.read_text()
        )
        self.assertEqual({}, parsed.verifications)

    def test_missing_reading_is_caught_before_verification(self):
        self.assertIn(
            "missing required recording",
            "; ".join(self.errors(self.text.replace(self.RESULT, "not recorded"))),
        )
        # An unrelated card's complete reading is not this card's receipt.
        self.assertIn(
            "missing required recording",
            "; ".join(self.errors(self.text.replace("### IMPL-88", "### IMPL-89"))),
        )

    def test_missing_or_stale_writer_collection_refuses(self):
        ready = copy.deepcopy(self.ready)
        ready["collection"] = {"receipts": [], "writers": []}
        self.assertIn("no terminal receipts", "; ".join(self.errors(ready=ready)))
        (self.root / "another-report.md").write_text("uncaptured writing\n")
        new_head = self.commit()
        self.assertIn("not the current HEAD", "; ".join(self.errors()))
        ready = copy.deepcopy(self.ready)
        ready["admitted_head"] = new_head
        self.assertIn("writer union", "; ".join(self.errors(ready=ready)))

    def test_admitted_report_bytes_and_its_own_receipt_are_required(self):
        (self.root / "new-report.md").write_text("uncaptured report edit\n")
        self.assertIn("bytes differ from admitted HEAD", "; ".join(self.errors()))
        (self.root / "new-report.md").write_text(self.text)
        self.assertIn(
            "bytes differ from admitted HEAD",
            "; ".join(self.errors(self.text + "\nan uncommitted detail\n")),
        )

        # A later valid collection cannot stand in for the report's own author.
        report_head = self.head
        (self.root / "another-report.md").write_text("later report\n")
        later_head = self.commit()
        capture = evidence.capture(
            self.root, report_head, agent="Agent 1", runtime="codex", record=self.native
        )
        collection = evidence.generate_round(
            self.root,
            self.guide.replace("new-report.md", "another-report.md"),
            1,
            [capture],
            later_head,
        )
        ready = {**self.ready, "admitted_head": later_head, "collection": collection}
        self.assertIn(
            "no collected writer receipt", "; ".join(self.errors(ready=ready))
        )

    def test_unrelated_tables_or_hidden_text_do_not_fill_a_required_reading(self):
        cases = [
            self.text.replace("### IMPL-88", "### IMPL-89")
            + f"\n## Unrelated table\n\n| Reference | Historical example |\n|---|---|\n"
            f"| `{self.CARD}` | {self.COMMAND} {self.RESULT} |\n",
            self.text.replace(self.RESULT, "not recorded")
            + f"\n<!-- {self.RESULT} -->\n",
            self.text.replace(self.RESULT, "not recorded") + f"\n~~{self.RESULT}~~\n",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.rewrite_report(text)
                self.assertIn("missing required recording", "; ".join(self.errors()))

    def test_card_results_evidence_cell_remains_an_admitted_recording(self):
        self.rewrite_report(
            self.text.split("### IMPL-88", 1)[0].replace(
                "recording corrected; no product edit",
                f"`{self.COMMAND}` → `{self.RESULT}`",
            )
        )
        self.assertEqual([], self.errors())

    def test_physical_card_path_and_alias_have_one_recording_identity(self):
        physical = self.CARD.replace("docs/impl-guides/", "docs/plumbrule/impl-guides/")
        self.rewrite_report(
            self.text.split("### IMPL-88", 1)[0]
            .replace(self.CARD, physical)
            .replace(
                "recording corrected; no product edit",
                f"`{self.COMMAND}` → `{self.RESULT}`",
            )
        )
        self.ready["required_readings"][0]["card"] = physical
        self.assertEqual([], self.errors())
        self.ready["required_readings"][0]["card"] = self.CARD
        self.assertEqual([], self.errors())

    def test_alias_cannot_duplicate_or_borrow_another_cards_reading(self):
        physical = self.CARD.replace("docs/impl-guides/", "docs/plumbrule/impl-guides/")
        self.ready["required_readings"].append(
            {"card": physical, "command": self.COMMAND, "result": self.RESULT}
        )
        self.assertIn("duplicate required reading", "; ".join(self.errors()))
        self.ready["required_readings"] = [
            {
                "card": physical.replace("guide.md", "other.md"),
                "command": self.COMMAND,
                "result": self.RESULT,
            }
        ]
        self.assertIn("outside Card results", "; ".join(self.errors()))

    def test_malformed_or_unrelated_recordings_fail_closed(self):
        cases = [
            None,
            {},
            {**self.ready, "admitted_head": "HEAD"},
            {**self.ready, "required_readings": None},
            {**self.ready, "required_readings": [{}]},
            {
                **self.ready,
                "required_readings": [
                    {"card": "other#IMPL-1", "command": "read", "result": "ok"}
                ],
            },
            {
                **self.ready,
                "required_readings": [
                    {"card": self.CARD, "command": "", "result": "ok"}
                ],
            },
            {**self.ready, "required_readings": self.ready["required_readings"] * 2},
        ]
        for ready in cases:
            with self.subTest(ready=ready):
                self.assertTrue(
                    subject.verifier_readiness_errors(
                        self.text,
                        root=self.root,
                        artifact_path="new-report.md",
                        readiness=ready,
                    )
                )
