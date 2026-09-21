"""Retained Asystent reports bind readers without rewriting the independent evidence."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from tools.reader_adjudications import (
    HEADER,
    HEADING,
    PRESERVED,
    ReaderAdjudicationError,
    read_reader_adjudications,
    reader_adjudication_errors,
)
from tools.report_preflight import _guard, draft_errors


class ReaderAdjudicationTests(unittest.TestCase):
    FIXTURES = Path(__file__).parent / "fixtures/asystent-round14"
    PREFIX = "docs/plumbrule/impl-guides/"
    GUIDE = PREFIX + "i1-alpha-recovery-impl-guide-20260920-1531.md"
    SOURCE = "docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.artifacts = {}
        for path in (cls.GUIDE, cls.SOURCE):
            artifact, _ = _guard()._artifact_from_text(
                path, (cls.FIXTURES / Path(path).name).read_text()
            )
            cls.artifacts[artifact.ref_path] = artifact

    def report(self, stamp: str = "1759") -> tuple[str, str]:
        path = self.GUIDE.replace(".md", f"-verify-report-20260921-{stamp}.md")
        return path, (self.FIXTURES / Path(path).name).read_text()

    def read(self, text: str, path: str) -> dict[str, dict[str, str]]:
        return read_reader_adjudications(
            text,
            artifact_path=path,
            loader=self.artifacts.__getitem__,
            allow_legacy=True,
        )

    def explicit(self, text: str, path: str) -> str:
        rows = self.read(text, path)
        return (
            text
            + "\n"
            + HEADING
            + "\n\n| "
            + " | ".join(HEADER)
            + " |\n|---|---|---|---|---|\n"
            + "\n".join(
                f"| `{row['adjudication']}` | `{row['source']}` | `{row['card']}` | {row['reader_scope']} | {PRESERVED} |"
                for row in rows.values()
            )
            + "\n"
        )

    def test_six_refused_round13_readers_bind_on_the_preserved_report(self) -> None:
        path, text = self.report()
        bindings = self.read(text, path)
        expected = {
            "07": ("27", "110"),
            "08": ("31", "110"),
            "09": ("33", "111"),
            "10": ("35", "111"),
            "11": ("76", "111"),
            "12": ("50", "112"),
        }
        for iv, (op, card) in expected.items():
            with self.subTest(iv=iv):
                row = bindings[f"IV-{iv}"]
                self.assertTrue(row["source"].endswith(f"#OP-{op}"))
                self.assertTrue(row["card"].endswith(f"#IMPL-{card}"))
                self.assertEqual(row["preserved_acceptance"], PRESERVED)
        recommendations = {
            cells[0]: cells[6]
            for line in text.splitlines()
            if len(cells := _guard()._cells(line)) == 7
        }
        self.assertEqual(
            {iv: row["adopted_reading"] for iv, row in bindings.items()},
            {iv: recommendations[iv] for iv in bindings},
        )

    def test_all_three_real_reports_ignore_problem_word_order(self) -> None:
        for stamp in ("0506", "1759", "2258"):
            path, text = self.report(stamp)
            original = self.read(text, path)
            changed = []
            for line in text.splitlines():
                cells = _guard()._cells(line)
                if len(cells) == 7 and cells[1] == "Probe defect":
                    cells[5] = (
                        "OP-99 precedes OP-17 and OP-05, with no authorization in this prose."
                    )
                    line = "| " + " | ".join(cells) + " |"
                changed.append(line)
            self.assertEqual(self.read("\n".join(changed), path), original)
        newest = self.read(*reversed(self.report("2258")))
        self.assertTrue(newest["IV-15"]["source"].endswith("#OP-05"))
        self.assertTrue(newest["IV-16"]["source"].endswith("#OP-28"))

    def test_legacy_effect_needs_both_matching_independent_source_selectors(
        self,
    ) -> None:
        path, text = self.report()
        for before, after in (
            ("OP-27's reading and its `at_target` verdict", "OP-27 and OP-31 readings"),
            ("--op OP-27 --no-cache", "--op OP-31 --no-cache"),
            ("--op OP-27 --no-cache", "--unknown OP-27 --no-cache"),
        ):
            with (
                self.subTest(after=after),
                self.assertRaisesRegex(ReaderAdjudicationError, "ambiguous or unbound"),
            ):
                self.read(text.replace(before, after), path)
        missing = "\n".join(
            line
            for line in text.splitlines()
            if not line.startswith(f"| `{path}#IV-07`")
        )
        with self.assertRaisesRegex(
            ReaderAdjudicationError, "one exact expected effect"
        ):
            self.read(missing, path)

    def test_same_source_number_in_two_declared_reports_is_ambiguous(self) -> None:
        path, text = self.report()
        foreign = "docs/audits/foreign.md"
        source = self.artifacts[_guard()._canonical_artifact_path(self.SOURCE)]
        artifacts = {**self.artifacts, foreign: source}
        text = text.replace(
            f"**Source reports:** `{self.SOURCE}`",
            f"**Source reports:** `{self.SOURCE}`, `{foreign}`",
        )
        with self.assertRaisesRegex(ReaderAdjudicationError, "ambiguous or foreign"):
            read_reader_adjudications(
                text,
                artifact_path=path,
                loader=artifacts.__getitem__,
                allow_legacy=True,
            )

    def test_reader_scope_is_one_file_never_a_wildcard_or_parent_path(self) -> None:
        path, text = self.report()
        for scope in (
            "acceptance/probes/*.py",
            "../outside.py",
            "/tmp/outside.py",
            "acceptance/probes/",
        ):
            with (
                self.subTest(scope=scope),
                self.assertRaisesRegex(
                    ReaderAdjudicationError, "one exact repository-relative file"
                ),
            ):
                self.read(
                    text.replace("acceptance/probes/op_27_edit_surface.py", scope), path
                )

    def test_new_reports_require_explicit_contract_before_publication(self) -> None:
        path, text = self.report()
        self.assertTrue(reader_adjudication_errors(text, artifact_path=path))
        self.assertEqual(
            draft_errors(text, artifact_path=path, role="verification").count(
                "Probe defect findings require explicit Reader adjudications before publication"
            ),
            1,
        )
        explicit = self.explicit(text, path)
        self.assertEqual(reader_adjudication_errors(explicit, artifact_path=path), [])
        self.assertEqual(self.read(explicit, path), self.read(text, path))

    def test_explicit_contract_rejects_foreign_or_weakened_bindings(self) -> None:
        path, text = self.report()
        explicit = self.explicit(text, path)
        prefix, table = explicit.split(HEADING)
        for altered in (
            table.replace("#OP-27`", "#OP-67`"),
            table.replace("#IMPL-110`", "#IMPL-109`"),
            table.replace(
                "`acceptance/probes/op_27_edit_surface.py::measure`",
                "`foreign.py::measure`",
            ),
            table.replace(PRESERVED, "weaken acceptance"),
            table.replace(
                "docs/audits/operator-findings-20260916-2205-i1-alpha.md",
                "docs/audits/foreign.md",
            ),
            re.sub(r"^\| .*#IV-07`.*\n", "", table, flags=re.M),
            table + table.splitlines()[-1] + "\n",
        ):
            with (
                self.subTest(altered=altered[-60:]),
                self.assertRaises(ReaderAdjudicationError),
            ):
                self.read(prefix + HEADING + altered, path)


if __name__ == "__main__":
    unittest.main()
