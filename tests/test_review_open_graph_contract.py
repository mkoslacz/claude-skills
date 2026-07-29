"""Scoped contract pins for the reviews' current open-graph readout."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
OPEN_GRAPH_HEADING = "\n## Open on the graph\n"
TEMPLATE_POINTER = "`## Open on the graph` section"


def open_graph_section(raw: str, *, next_heading: str) -> str:
    """Return only a report format's open-graph section.

    Both skills point to this section from their procedure.  The assertions
    below deliberately exclude that pointer: otherwise an unscoped assertion
    would still pass after the report-format requirement itself was deleted.
    """

    start = raw.index(OPEN_GRAPH_HEADING)
    end = raw.index(next_heading, start)
    return raw[start:end]


class OpenGraphReportFormatContractTests(unittest.TestCase):
    """Review formats must read the current graph without becoming writers."""

    FORMATS = {
        "extended-code-review/SKILL.md": "\n## Details per Area\n",
        "redo-code-review/SKILL.md": "\n## Verified resolved since v{N-1}\n",
    }

    REQUIRED_FRAGMENTS = (
        "**Derived at report time, never carried forward.**",
        "project-cases --root .",
        "inactive outcomes",
        "Do not summarize or silently truncate that set.",
        "Kind: unavailable — project-cases does not expose it",
        "attempt count",
        "evidence state",
        "earliest\nobservation",
        "it admits nothing, triages nothing, and closes nothing",
        "`/open-threads`",
        "`/impl-guide`",
        "`ambiguous`",
        "`unavailable`",
        "keep the section rather than\nomitting it.",
    )

    def read_skill(self, relative_path: str) -> str:
        return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")

    def test_each_report_format_pins_the_current_graph_readout(self) -> None:
        for relative_path, next_heading in self.FORMATS.items():
            with self.subTest(skill=relative_path):
                raw = self.read_skill(relative_path)
                self.assertEqual(1, raw.count(OPEN_GRAPH_HEADING))
                section = open_graph_section(raw, next_heading=next_heading)
                for fragment in self.REQUIRED_FRAGMENTS:
                    with self.subTest(fragment=fragment):
                        self.assertIn(fragment, section)

    def test_procedure_pointer_is_outside_the_scoped_report_sections(self) -> None:
        for relative_path, next_heading in self.FORMATS.items():
            with self.subTest(skill=relative_path):
                raw = self.read_skill(relative_path)
                section = open_graph_section(raw, next_heading=next_heading)
                self.assertIn(TEMPLATE_POINTER, raw)
                self.assertNotIn(TEMPLATE_POINTER, section)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
