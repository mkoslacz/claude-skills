from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from tools import skill_payload_budget as budget
from tools.skill_payload_budget import (
    HARD_CAP_BYTES,
    TARGET_BYTES,
    TARGET_EXEMPTIONS,
    Measurement,
    discover,
    main,
    measure,
    recorded_bytes,
    stale_exemptions,
)


ROOT = Path(__file__).resolve().parents[1]

# `discover` excludes exactly these directory names; the directory-side set below is
# derived with the same exclusions so an installed dependency shipping a SKILL.md
# cannot redden the run from one side only.
EXCLUDED_DIRECTORY_NAMES = {"node_modules", ".git"}


def directory_skill_names(root: Path) -> set[str]:
    """Names of the directories at `root` that hold a SKILL.md.

    Derived from `iterdir`, independently of `discover`'s glob, so the equality
    below compares two separately produced sets rather than a set with itself.
    """
    return {
        child.name
        for child in root.iterdir()
        if child.is_dir()
        and child.name not in EXCLUDED_DIRECTORY_NAMES
        and (child / "SKILL.md").is_file()
    }


class SkillDiscoveryCompletenessTests(unittest.TestCase):
    """EFF-01/IMPL-46: discovery must be provably complete, not merely non-empty.

    `OP-01`'s published reading proved only that a skill existed, because its
    discovery half ended in `head -1` and returned the first payload-budget row
    whatever discovery did. Both halves are readable without truncation, but
    nothing asserted that the discovery pass was complete: a `discover` that
    silently omitted a directory would ship green and every reading built on it
    would keep truncating unnoticed. These assertions are an equality between two
    independently derived sets — an omission and a phantom are both failures, and
    each failure names the difference.
    """

    def assert_discovery_matches_directories(self, root: Path) -> None:
        measured = {measure(path).skill for path in budget.discover(root)}
        on_disk = directory_skill_names(root)
        self.assertEqual(
            set(),
            on_disk - measured,
            f"discovery omitted: {sorted(on_disk - measured)}",
        )
        self.assertEqual(
            set(),
            measured - on_disk,
            f"discovery invented: {sorted(measured - on_disk)}",
        )

    def test_measured_skills_equal_the_directories_holding_a_skill_md(self) -> None:
        self.assert_discovery_matches_directories(ROOT)

    def test_an_omitted_skill_directory_fails_and_is_named(self) -> None:
        live = budget.discover(ROOT)
        kept = [path for path in live if path.parent.name != "session-learnings"]
        self.assertEqual(len(live) - 1, len(kept), "session-learnings must be live")
        with (
            mock.patch.object(budget, "discover", lambda root: kept),
            self.assertRaises(self.failureException) as caught,
        ):
            self.assert_discovery_matches_directories(ROOT)
        self.assertIn("session-learnings", str(caught.exception))

    def test_a_phantom_measured_skill_fails_and_is_named(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            phantom_dir = Path(scratch) / "phantom-skill"
            phantom_dir.mkdir()
            phantom = phantom_dir / "SKILL.md"
            phantom.write_bytes(b"x")
            inflated = [*budget.discover(ROOT), phantom]
            with (
                mock.patch.object(budget, "discover", lambda root: inflated),
                self.assertRaises(self.failureException) as caught,
            ):
                self.assert_discovery_matches_directories(ROOT)
        self.assertIn("phantom-skill", str(caught.exception))

    def test_a_directory_without_a_skill_md_is_in_neither_set(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "empty-skill").mkdir()
            real = root / "real-skill"
            real.mkdir()
            (real / "SKILL.md").write_bytes(b"x")
            self.assertEqual({"real-skill"}, directory_skill_names(root))
            self.assert_discovery_matches_directories(root)

    def json_records(self) -> list[dict[str, object]]:
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch(
                "sys.argv",
                ["skill_payload_budget.py", "--root", str(ROOT), "--json"],
            ),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            exit_code = main()
        self.assertEqual(0, exit_code, err.getvalue())
        records: list[dict[str, object]] = json.loads(out.getvalue())
        return records

    def test_the_json_rendering_emits_one_record_per_discovered_skill(self) -> None:
        """The machine-readable half cannot drop rows the printed half shows."""
        records = self.json_records()
        self.assertEqual(len(budget.discover(ROOT)), len(records))
        names = [record["skill"] for record in records]
        self.assertEqual(len(names), len(set(names)), f"duplicate records: {names}")
        self.assertEqual(directory_skill_names(ROOT), set(names))

    def test_session_learnings_is_discovered_exactly_once(self) -> None:
        """The corrected reading's discovery half, with no pipe to truncate it.

        The existence half is a separate command (`ls -d session-learnings`);
        asserted here as the directory check below, because two halves sharing one
        pipeline is exactly the defect this card exists to remove.
        """
        records = self.json_records()
        self.assertEqual(
            1, len([r for r in records if r["skill"] == "session-learnings"])
        )
        self.assertTrue((ROOT / "session-learnings" / "SKILL.md").is_file())


class SkillPayloadBudgetTests(unittest.TestCase):
    def test_every_discovered_skill_is_within_the_hard_cap(self) -> None:
        paths = discover(ROOT)
        self.assertGreater(len(paths), 10)
        breaches = [item for item in map(measure, paths) if item.bytes > HARD_CAP_BYTES]
        self.assertEqual([], breaches)

    def test_measurement_uses_raw_utf8_bytes(self) -> None:
        path = ROOT / "start-impl" / "SKILL.md"
        self.assertEqual(len(path.read_bytes()), measure(path).bytes)


# `stale_exemptions` is per entry, never all-or-nothing, and proving that needs two
# entries at once. The live dict holds one, so the second is synthetic and injected with
# `mock.patch.dict` instead of borrowed from whichever real skill happens to be exempt
# today. IV-15 is why: these assertions used `vault-review` as their second subject, so
# splitting its 20-area checklist into `references/vault-review-areas-*.md` — a change
# about that skill's payload, not about this tool — turned four of them red. A synthetic
# entry cannot go stale for a reason outside this module.
SYNTHETIC_EXEMPT_SKILL = "synthetic-exempt-skill"
# The figure is derived from `TARGET_BYTES`, never spelled: a synthetic entry that
# sits over yesterday's target and under today's reads as a *shrunk* exemption, and
# `IMPL-28` raising the target 30,000 -> 33,000 turned exactly that into three red
# tests about a skill that does not exist. Deriving it keeps this module's own rule
# true — "a synthetic entry cannot go stale for a reason outside this module".
SYNTHETIC_EXEMPT_REASON = (
    f"{TARGET_BYTES + 1_000:,} B measured 2026-08-19: a fixture entry for the "
    "per-entry pairing below, never a real waiver — nothing on disk is named this"
)


class TargetExemptionTests(unittest.TestCase):
    """OP-03: the 30,000 B target has exactly one reviewed waiver mechanism.

    An exemption entry names its skill and carries the measurement that
    justified it; it lifts only the target, never the hard cap, and
    `stale_exemptions` turns a no-longer-justified entry into a failure so a
    dead waiver cannot linger. The entry list is pinned the way the npm-audit
    policy pins its exception list: growing it is a reviewed edit here, never
    a silent one in the tool.
    """

    def synthetic_pair(self) -> object:
        """Patch a second, synthetic entry in for the per-entry assertions below."""
        return mock.patch.dict(
            TARGET_EXEMPTIONS, {SYNTHETIC_EXEMPT_SKILL: SYNTHETIC_EXEMPT_REASON}
        )

    def probe(self, scratch: str, name: str, size: int) -> Path:
        skill_dir = Path(scratch) / name
        skill_dir.mkdir(exist_ok=True)
        path = skill_dir / "SKILL.md"
        path.write_bytes(b"x" * size)
        return path

    def test_the_exemption_list_holds_only_reviewed_entries(self) -> None:
        """One entry, carrying the measurement that justified it.

        `design-prototype` is the toolkit's one build skill: two contract-test suites
        slice and pin named phase sections of its SKILL.md, so that material cannot
        move to an on-demand reference. `vault-review` was the second entry from
        2026-08-05 until IV-15 measured what its own reason denied — 12,023 B of
        inline 20-area checklist that four other multi-area review skills had already
        moved to `references/{skill}-areas-{NN}-{NN}.md` — and the split put it back
        under the target with no waiver. This test failing is the pin working: the
        list changes only by a reviewed edit here.
        """
        self.assertEqual(["design-prototype"], sorted(TARGET_EXEMPTIONS))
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

    def test_main_fails_when_an_unlisted_skill_exceeds_the_target(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            self.probe(scratch, "unlisted-skill", TARGET_BYTES + 1)
            out, err = io.StringIO(), io.StringIO()
            with (
                mock.patch.dict(TARGET_EXEMPTIONS, {}, clear=True),
                mock.patch(
                    "sys.argv",
                    ["skill_payload_budget.py", "--root", scratch, "--json"],
                ),
                redirect_stdout(out),
                redirect_stderr(err),
            ):
                exit_code = main()
            self.assertEqual(1, exit_code)
            self.assertIn("target breach: unlisted-skill", err.getvalue())

    def test_a_shrunk_or_absent_exempted_skill_is_stale(self) -> None:
        with self.synthetic_pair():
            design_bytes = recorded_bytes(TARGET_EXEMPTIONS["design-prototype"])
            other_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL])
            shrunk = Measurement("design-prototype", TARGET_BYTES, "ok")
            justified = Measurement(
                SYNTHETIC_EXEMPT_SKILL, other_bytes, "exempt-over-target"
            )
            # Per entry, not all-or-nothing: one shrunk entry goes stale while a still
            # justified sibling does not. Without this pair the assertion would pass on
            # a `stale_exemptions` that simply returned every key it was given. The
            # "justified" sizes are each entry's own recorded figure, not an arbitrary
            # over-target value — the drift check below would otherwise flag them too.
            exempt_design = Measurement(
                "design-prototype", design_bytes, "exempt-over-target"
            )
            shrunk_other = Measurement(SYNTHETIC_EXEMPT_SKILL, TARGET_BYTES, "ok")
            self.assertEqual(
                ["design-prototype"], stale_exemptions([shrunk, justified])
            )
            self.assertEqual(
                [SYNTHETIC_EXEMPT_SKILL],
                stale_exemptions([exempt_design, shrunk_other]),
            )
            self.assertEqual(
                sorted(["design-prototype", SYNTHETIC_EXEMPT_SKILL]),
                stale_exemptions([]),
            )

    def test_a_drifted_figure_is_stale_even_while_still_over_target(self) -> None:
        """The drift half of IV-06: over target is necessary but no longer sufficient.

        Before this card, `stale_exemptions` only asked "is it still over target?" —
        a recorded figure could drift by any amount above that and never be caught.
        """
        with self.synthetic_pair():
            design_bytes = recorded_bytes(TARGET_EXEMPTIONS["design-prototype"])
            other_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL])
            drifted = Measurement(
                "design-prototype", design_bytes + 1, "exempt-over-target"
            )
            matching = Measurement(
                SYNTHETIC_EXEMPT_SKILL, other_bytes, "exempt-over-target"
            )
            self.assertEqual(
                ["design-prototype"], stale_exemptions([drifted, matching])
            )

    def test_a_figure_matching_the_live_measurement_is_not_stale(self) -> None:
        with self.synthetic_pair():
            design_bytes = recorded_bytes(TARGET_EXEMPTIONS["design-prototype"])
            other_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL])
            matching = [
                Measurement("design-prototype", design_bytes, "exempt-over-target"),
                Measurement(SYNTHETIC_EXEMPT_SKILL, other_bytes, "exempt-over-target"),
            ]
            self.assertEqual([], stale_exemptions(matching))

    def test_recorded_bytes_parses_the_thousands_separated_figure(self) -> None:
        self.assertEqual(39_579, recorded_bytes("39,579 B measured 2026-08-03: reason"))
        self.assertEqual(999, recorded_bytes("999 B measured 2026-08-03: reason"))

    def test_recorded_bytes_fails_loudly_on_an_unparseable_reason(self) -> None:
        """An entry with no figure is a defect of the entry, not a silent no-op.

        Returning a sentinel here (0, None, ...) would let `stale_exemptions`
        either treat every such entry as maximally stale or, worse, quietly skip
        it — either way the drift check would stop meaning anything for it.
        """
        with self.assertRaises(ValueError):
            recorded_bytes("no figure recorded here")

    def test_stale_exemptions_propagates_an_unparseable_reason(self) -> None:
        with mock.patch.dict(
            TARGET_EXEMPTIONS, {"design-prototype": "not a parseable figure"}
        ):
            measurements = [
                Measurement("design-prototype", TARGET_BYTES + 1, "exempt-over-target")
            ]
            with self.assertRaises(ValueError):
                stale_exemptions(measurements)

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
