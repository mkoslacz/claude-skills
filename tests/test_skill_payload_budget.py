from __future__ import annotations

import unittest
from pathlib import Path

from tools.skill_payload_budget import HARD_CAP_BYTES, discover, measure


ROOT = Path(__file__).resolve().parents[1]


class SkillPayloadBudgetTests(unittest.TestCase):
    def test_every_discovered_skill_is_within_the_hard_cap(self) -> None:
        paths = discover(ROOT)
        self.assertGreater(len(paths), 10)
        breaches = [item for item in map(measure, paths) if item.bytes > HARD_CAP_BYTES]
        self.assertEqual([], breaches)

    def test_measurement_uses_raw_utf8_bytes(self) -> None:
        path = ROOT / "start-impl" / "SKILL.md"
        self.assertEqual(len(path.read_bytes()), measure(path).bytes)


if __name__ == "__main__":
    unittest.main()
