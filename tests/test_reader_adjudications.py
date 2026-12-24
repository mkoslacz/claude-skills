"""Reader adjudications bind exact readers without rewriting the independent evidence.

The package these tests read is synthetic and a few lines per document: one source
report, one guide, and two verification reports of that guide. The earlier report
emits a red reader for `IMPL-4`; the later one re-emits it as an explicit historical
copy beside four new reader IVs and one product defect, and names one reader
dependency in its legacy Operator-side facts sentence.
"""

from __future__ import annotations

import re
import unittest

from tools.reader_adjudications import (
    HEADER,
    HEADING,
    PRESERVED,
    ReaderAdjudicationError,
    read_reader_adjudications,
    reader_adjudication_errors,
)
from tools.report_preflight import _guard, draft_errors


SOURCE = "docs/audits/operator-findings-20260101-0800-alpha.md"
GUIDE = "docs/impl-guides/alpha-impl-guide-20260101-0900.md"
EARLIER = GUIDE[:-3] + "-verify-report-20260102-0900.md"
REPORT = GUIDE[:-3] + "-verify-report-20260103-0900.md"
CARD_SOURCES = {
    "IMPL-1": ("OP-17",),
    "IMPL-2": ("OP-05",),
    "IMPL-3": ("OP-27", "OP-31", "OP-28"),
    "IMPL-4": ("OP-33",),
}
CARDS = tuple(f"{GUIDE}#{card}" for card in CARD_SOURCES)
# identifier, card, source finding, reader file, emission value
READERS = {
    "IV-01": ("IMPL-3", "OP-27", "acceptance/probes/op_27_edit_surface.py", "true"),
    "IV-02": ("IMPL-3", "OP-31", "acceptance/probes/op_31_reserved_actions.py", "true"),
    "IV-03": ("IMPL-4", "OP-33", "acceptance/probes/op_33_view_membership.py", "false"),
    "IV-04": ("IMPL-2", "OP-05", "acceptance/probes/op_05_record_revision.py", "true"),
    "IV-05": (
        "IMPL-3",
        "OP-28",
        "acceptance/probes/op_28_conflict_preserved.py",
        "true",
    ),
}
DEPENDENCY_SENTENCE = (
    "OP-17's product repair trades OP-05 and OP-28 again unless the reader "
    "corrections IV-04/IV-05 are admitted first."
)
HANDOFF = "## Handoff\n- Source: none\n- Scope: {scope}\n- State: {state}\n- Evidence: fixture\n- Next: none\n"


def source_text() -> str:
    ids = sorted({op for ops in CARD_SOURCES.values() for op in ops})
    rows = "".join(
        f"| {op} | high | `src/` | Off target. | Repair it. |\n" for op in ids
    )
    return (
        "# Operator findings — alpha\n\n## Findings\n\n"
        "| ID | Sev | Area | Problem | Recommendation |\n|---|---|---|---|---|\n"
        + rows
        + "\n"
        + HANDOFF.format(scope=", ".join(ids), state="reviewed")
    )


def guide_text() -> str:
    cards = "".join(
        f"### {card}: Workstream {number}\n\n"
        f"**Source:** {', '.join(f'`{SOURCE}#{op}`' for op in ops)}\n"
        f"**Wave:** {number}\n\n"
        for number, (card, ops) in enumerate(CARD_SOURCES.items(), start=1)
    )
    waves = "".join(
        f"### Guide execution wave {number}\n\n"
        f"- **Agent {number} — Workstream {number}** — {card} — files: "
        f"`src/workstream_{number}/` — complexity: M — reasoning: standard\n\n"
        for number, card in enumerate(CARD_SOURCES, start=1)
    )
    return (
        "# Implementation Guide — alpha\n\n**Start profile:** default\n\n"
        + cards
        + "## Execution plan\n\n"
        + waves
        + HANDOFF.format(
            scope=", ".join(
                f"`{SOURCE}#{op}`" for ops in CARD_SOURCES.values() for op in ops
            ),
            state="planned",
        )
    )


def _finding(identifier: str, path: str, *, carried_from: str | None) -> str:
    card, op, reader, _ = READERS[identifier]
    problem = (
        f"Carried from `{carried_from}#{identifier}`, still open."
        if carried_from
        else f"The {op} reader waits on the wrong revision."
    )
    return (
        f"| {identifier} | Probe defect | high | {card} | `{reader}::measure` and its "
        f"one shared deadline | {problem} | Wait for the {op} write's effect; keep "
        "at_target and every other conjunct. |\n"
    )


def _effect(identifier: str, path: str) -> str:
    _, op, _, value = READERS[identifier]
    return (
        f"| `{path}#{identifier}` | {op}'s reading and its `at_target` verdict | "
        f"`python3 acceptance/run.py --jsonl --op {op} --no-cache` | "
        f"`at_target: {value}` |\n"
    )


def report_text(path: str = REPORT) -> str:
    earlier = path == EARLIER
    readers = ("IV-03",) if earlier else ("IV-01", "IV-02", "IV-03", "IV-04", "IV-05")
    previous = (
        "" if earlier else f"- **Previous verification-chain head:** `{EARLIER}`\n"
    )
    findings = "".join(
        _finding(
            identifier,
            path,
            carried_from=None if earlier or identifier != "IV-03" else EARLIER,
        )
        for identifier in readers
    )
    if not earlier:
        findings += (
            "| IV-06 | Product defect | high | IMPL-1 | `src/workstream_1/a.py` | "
            "OP-17 is off target. | Repair the product. |\n"
        )
    facts = "" if earlier else f"\n**Operator-side facts:** {DEPENDENCY_SENTENCE}\n"
    ids = [*readers, *(() if earlier else ("IV-06",))]
    return (
        "# Implementation Verification Report\n\n## Verification moment\n"
        f"- **Impl guide:** `{GUIDE}`\n"
        f"- **Source reports:** `{SOURCE}`\n"
        + previous
        + "\n## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
        + "".join(f"| `{card}` | partial | fixture |\n" for card in CARDS)
        + "\n## Findings\n"
        "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
        "|---|---|---|---|---|---|---|\n" + findings + "\n## Expected effects\n"
        "| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
        + "".join(_effect(identifier, path) for identifier in readers)
        + (
            ""
            if earlier
            else f"| `{path}#IV-06` | OP-17's product reading | "
            "`python3 acceptance/run.py --jsonl --op OP-17 --no-cache` | "
            "`at_target: false` |\n"
        )
        + "\n## Recommendation\n"
        + facts
        + "\n"
        + HANDOFF.format(
            scope=", ".join([*(f"`{card}`" for card in CARDS), *ids]), state="partial"
        )
    )


def package_texts() -> dict[str, str]:
    return {
        SOURCE: source_text(),
        GUIDE: guide_text(),
        EARLIER: report_text(EARLIER),
        REPORT: report_text(REPORT),
    }


def package_artifact(path: str):
    return _guard()._artifact_from_text(path, package_texts()[path])[0]


class ReaderAdjudicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.artifacts = {}
        for path in (GUIDE, SOURCE):
            artifact = package_artifact(path)
            cls.artifacts[artifact.ref_path] = artifact

    def report(self, path: str = REPORT) -> tuple[str, str]:
        return path, report_text(path)

    def read(self, text: str, path: str) -> dict[str, dict[str, str]]:
        return read_reader_adjudications(
            text,
            artifact_path=path,
            root=None,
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

    def test_every_probe_defect_binds_its_expected_effect_source_and_card(self) -> None:
        path, text = self.report()
        bindings = self.read(text, path)
        self.assertEqual(set(bindings), set(READERS))
        for iv, (card, op, reader, _) in READERS.items():
            with self.subTest(iv=iv):
                row = bindings[iv]
                self.assertEqual(row["source"], f"{SOURCE}#{op}")
                self.assertEqual(row["card"], f"{GUIDE}#{card}")
                self.assertTrue(row["reader_scope"].startswith(f"`{reader}::measure`"))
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

    def test_both_reports_ignore_problem_word_order(self) -> None:
        for report in (EARLIER, REPORT):
            path, text = self.report(report)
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
            with self.subTest(report=report):
                self.assertTrue(original)
                self.assertEqual(self.read("\n".join(changed), path), original)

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
            if not line.startswith(f"| `{path}#IV-01`")
        )
        with self.assertRaisesRegex(
            ReaderAdjudicationError, "one exact expected effect"
        ):
            self.read(missing, path)

    def test_same_source_number_in_two_declared_reports_is_ambiguous(self) -> None:
        path, text = self.report()
        foreign = "docs/audits/foreign.md"
        source = self.artifacts[_guard()._canonical_artifact_path(SOURCE)]
        artifacts = {**self.artifacts, foreign: source}
        text = text.replace(
            f"**Source reports:** `{SOURCE}`",
            f"**Source reports:** `{SOURCE}`, `{foreign}`",
        )
        with self.assertRaisesRegex(ReaderAdjudicationError, "ambiguous or foreign"):
            read_reader_adjudications(
                text,
                artifact_path=path,
                root=None,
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
            table.replace("#IMPL-3`", "#IMPL-2`"),
            table.replace(
                "`acceptance/probes/op_27_edit_surface.py::measure`",
                "`foreign.py::measure`",
            ),
            table.replace(PRESERVED, "weaken acceptance"),
            table.replace(SOURCE, "docs/audits/foreign.md"),
            re.sub(r"^\| .*#IV-01`.*\n", "", table, flags=re.M),
            table + table.splitlines()[-1] + "\n",
        ):
            with (
                self.subTest(altered=altered[-60:]),
                self.assertRaises(ReaderAdjudicationError),
            ):
                self.read(prefix + HEADING + altered, path)


if __name__ == "__main__":
    unittest.main()
