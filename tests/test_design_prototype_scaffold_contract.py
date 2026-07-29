"""IMPL-8 pins the Phase 0 scaffold/complete entry contract where it is read."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = REPOSITORY_ROOT / "design-prototype" / "SKILL.md"
PHASE_ZERO_START = "\n## PHASE 0 — Scope\n"
PHASE_ONE_START = "\n## PHASE 1 — Read the sources\n"


def phase_zero_scope(raw: str) -> str:
    """Return Phase 0 only, so a later workshop reference cannot satisfy a pin."""

    start = raw.index(PHASE_ZERO_START)
    return raw[start : raw.index(PHASE_ONE_START, start)]


class PrototypeScaffoldContractTests(unittest.TestCase):
    """The disk-derived entry decision, not a workshop-mode cross-reference."""

    def setUp(self) -> None:
        self.raw = SKILL_PATH.read_text(encoding="utf-8")
        self.phase_zero = phase_zero_scope(self.raw)

    def test_phase_zero_has_all_three_disk_classifications(self) -> None:
        self.assertEqual(1, self.raw.count(PHASE_ZERO_START))
        self.assertEqual(1, self.raw.count(PHASE_ONE_START))
        for fragment in (
            "Classify from what is on disk, never from what the invocation calls the job.",
            "| **build** | A new or empty prototype repository:",
            "| **scaffold** | An existing project is present,",
            "| **complete** | One or more prototype contract pieces are present,",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.phase_zero)

    def test_scaffold_and_complete_keep_the_existing_artifact_boundary(self) -> None:
        for fragment in (
            "Read the existing project's directory layout, build tooling, and asset paths\n"
            "before writing anything.",
            "Write only inside the chosen prototype directory; modify nothing outside it.",
            "Make a contract-gap inventory before writing: check every scaffold piece above",
            "Add\nexactly the missing pieces, then report both the additions and the pieces\n"
            "already present and left alone.",
            "**Never regenerate an existing artifact because a phase would have produced\none.**",
            "Workshop mode changes what exists at the operator's direction; scaffold and\n"
            "complete add only missing contract pieces.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.phase_zero)


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
