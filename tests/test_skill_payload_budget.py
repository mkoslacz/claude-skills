from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from tools.skill_payload_budget import (
    HARD_CAP_BYTES,
    TARGET_BYTES,
    TARGET_EXEMPTIONS,
    Measurement,
    discover,
    main,
    measure,
    stale_exemptions,
)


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


class TargetExemptionTests(unittest.TestCase):
    """OP-03: the 30,000 B target has exactly one reviewed waiver mechanism.

    An exemption entry names its skill and carries the measurement that
    justified it; it lifts only the target, never the hard cap, and
    `stale_exemptions` turns a no-longer-justified entry into a failure so a
    dead waiver cannot linger. The entry list is pinned the way the npm-audit
    policy pins its exception list: growing it is a reviewed edit here, never
    a silent one in the tool.
    """

    def probe(self, scratch: str, name: str, size: int) -> Path:
        skill_dir = Path(scratch) / name
        skill_dir.mkdir(exist_ok=True)
        path = skill_dir / "SKILL.md"
        path.write_bytes(b"x" * size)
        return path

    def test_the_exemption_list_holds_only_reviewed_entries(self) -> None:
        """Two entries, each carrying the measurement that justified it.

        `vault-review` was added on 2026-08-05 for `code-review-report-v12.md#CR-05`:
        its documented report template was missing the five-field `## Handoff`, which
        made a report written verbatim from it an inactive artifact whose findings
        never entered the graph. A report template cannot move to an on-demand
        reference — the skill emits the template it documents — which is the same
        constraint `design-prototype`'s entry records. This test failing is the pin
        working: the list grows only by a reviewed edit here.
        """
        self.assertEqual(
            ["design-prototype", "vault-review"], sorted(TARGET_EXEMPTIONS)
        )
        for skill, reason in TARGET_EXEMPTIONS.items():
            with self.subTest(skill=skill):
                self.assertTrue(
                    reason.strip(), f"{skill}: an exemption needs its reason"
                )
                self.assertIn(
                    "B", reason, f"{skill}: an exemption names its measurement"
                )

    def test_the_live_exemption_is_still_justified_by_measurement(self) -> None:
        measurements = [measure(path) for path in discover(ROOT)]
        self.assertEqual([], stale_exemptions(measurements))
        by_skill = {item.skill: item for item in measurements}
        self.assertEqual("exempt-over-target", by_skill["design-prototype"].status)

    def test_an_exemption_lifts_the_target_and_never_the_cap(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            exempt = self.probe(scratch, "design-prototype", TARGET_BYTES + 1)
            self.assertEqual("exempt-over-target", measure(exempt).status)
            exempt.write_bytes(b"x" * (HARD_CAP_BYTES + 1))
            self.assertEqual("over-cap", measure(exempt).status)

    def test_an_unlisted_skill_still_reports_over_target(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            plain = self.probe(scratch, "unlisted-skill", TARGET_BYTES + 1)
            self.assertEqual("over-target", measure(plain).status)

    def test_a_shrunk_or_absent_exempted_skill_is_stale(self) -> None:
        shrunk = Measurement("design-prototype", TARGET_BYTES, "ok")
        justified = Measurement("vault-review", TARGET_BYTES + 1, "exempt-over-target")
        # Per entry, not all-or-nothing: one shrunk entry goes stale while a still
        # justified sibling does not. Without this pair the assertion would pass on a
        # `stale_exemptions` that simply returned every key it was given.
        exempt_design = Measurement(
            "design-prototype", TARGET_BYTES + 1, "exempt-over-target"
        )
        shrunk_vault = Measurement("vault-review", TARGET_BYTES, "ok")
        self.assertEqual(["design-prototype"], stale_exemptions([shrunk, justified]))
        self.assertEqual(
            ["vault-review"], stale_exemptions([exempt_design, shrunk_vault])
        )
        self.assertEqual(["design-prototype", "vault-review"], stale_exemptions([]))

    def test_main_reports_the_exemption_and_fails_on_a_stale_entry(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch("sys.argv", ["skill_payload_budget.py", "--root", str(ROOT)]),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            exit_code = main()
        self.assertEqual(0, exit_code)
        self.assertIn("exempt over target: design-prototype", out.getvalue())
        self.assertIn("exempt-over-target", out.getvalue())
        self.assertEqual("", err.getvalue())

        with tempfile.TemporaryDirectory() as scratch:
            self.probe(scratch, "design-prototype", TARGET_BYTES)
            out, err = io.StringIO(), io.StringIO()
            with (
                mock.patch(
                    "sys.argv",
                    ["skill_payload_budget.py", "--root", scratch, "--json"],
                ),
                redirect_stdout(out),
                redirect_stderr(err),
            ):
                exit_code = main()
            self.assertEqual(1, exit_code)
            self.assertIn("stale exemption: design-prototype", err.getvalue())
            self.assertIn('"status": "ok"', out.getvalue())


if __name__ == "__main__":
    unittest.main()
