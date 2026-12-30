from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from tools import skill_payload_budget as budget, wave_driver
from tools.skill_payload_budget import (
    HARD_CAP_BYTES,
    HEADROOM_FLOOR_BYTES,
    TARGET_BYTES,
    TARGET_EXEMPTIONS,
    Measurement,
    derived_target,
    discover,
    headroom_shortfall,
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


class FamilyHeadroomTests(unittest.TestCase):
    def test_text_output_warns_only_below_ten_percent_without_failing(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            skill = root / "example" / "SKILL.md"
            skill.parent.mkdir()
            prose = "Read `references/shared.md`.\n"
            skill.write_text(prose, encoding="utf-8")
            reference = root / "references" / "shared.md"
            reference.parent.mkdir()
            fixtures = root / "tests" / "fixtures" / "skill-behaviour"
            fixtures.mkdir(parents=True)
            (fixtures / "families.json").write_text(
                json.dumps(
                    {
                        "families": {
                            "review": {"ceiling_bytes": 100, "skills": ["example"]}
                        }
                    }
                ),
                encoding="utf-8",
            )
            for usage, expected in (
                (90, []),
                (91, ["context: review leaves 9 B of its 100 B limit"]),
                (101, ["context: review leaves -1 B of its 100 B limit"]),
            ):
                with self.subTest(usage=usage):
                    reference.write_bytes(b"x" * (usage - len(prose.encode())))
                    out, err = io.StringIO(), io.StringIO()
                    with (
                        mock.patch(
                            "sys.argv", ["skill_payload_budget.py", "--root", str(root)]
                        ),
                        redirect_stdout(out),
                        redirect_stderr(err),
                    ):
                        self.assertEqual(main(), 0, err.getvalue())
                    self.assertEqual(
                        expected,
                        [
                            line
                            for line in out.getvalue().splitlines()
                            if line.startswith("context:")
                        ],
                    )

    def test_family_membership_from_before_limits_keeps_the_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            skill = root / "example" / "SKILL.md"
            skill.parent.mkdir()
            skill.write_text("# Example\n", encoding="utf-8")
            fixture = root / "tests/fixtures/skill-behaviour/families.json"
            fixture.parent.mkdir(parents=True)
            fixture.write_text(
                json.dumps({"families": {"review": {"skills": ["example"]}}}),
                encoding="utf-8",
            )
            with (
                mock.patch(
                    "sys.argv", ["skill_payload_budget.py", "--root", str(root)]
                ),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(main(), 0)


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

    def test_a_repository_that_is_one_skill_is_measured_and_an_empty_one_named(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()

            def lines() -> list[str]:
                printed = subprocess.check_output(
                    [sys.executable, str(ROOT / "tools" / "skill_payload_budget.py")]
                    + ["--root", str(root)],
                    text=True,
                )
                return printed.splitlines()

            self.assertEqual(
                "no SKILL.md in this folder or directly under it: nothing measured",
                lines()[0],
            )
            (root / "SKILL.md").write_text("x" * 46_058)
            self.assertEqual([root / "SKILL.md"], discover(root))
            self.assertEqual("total: 46058 B", lines()[1])

    def test_measurement_uses_raw_utf8_bytes(self) -> None:
        path = ROOT / "start-impl" / "SKILL.md"
        self.assertEqual(len(path.read_bytes()), measure(path).bytes)


# `stale_exemptions` is per entry, never all-or-nothing, and proving that needs two
# entries at once. `TARGET_EXEMPTIONS` is empty on the live tree (OP-04: design-prototype's
# entry left with its skill's extraction), so both entries here are synthetic and injected
# with `mock.patch.dict(..., clear=True)` instead of borrowed from whichever real skill
# happens to be exempt today. IV-15 is why a real skill was avoided even before it went
# empty: these assertions used `vault-review` as their second subject, so splitting its
# 20-area checklist into `references/vault-review-areas-*.md` — a change about that
# skill's payload, not about this tool — turned four of them red. A synthetic entry cannot
# go stale for a reason outside this module.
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
# The pairing's second fixture entry, needed because proving "per entry, not
# all-or-nothing" takes two entries injected together.
SYNTHETIC_EXEMPT_SKILL_2 = "synthetic-exempt-skill-two"
SYNTHETIC_EXEMPT_REASON_2 = (
    f"{TARGET_BYTES + 2_000:,} B measured 2026-08-19: the pairing's second fixture "
    "entry, never a real waiver — nothing on disk is named this either"
)


class TargetExemptionTests(unittest.TestCase):
    """OP-03/OP-04: the target has one reviewed waiver mechanism, currently unused.

    An exemption entry names its skill and carries the measurement that
    justified it; it lifts only the target, never the hard cap, and
    `stale_exemptions` turns a no-longer-justified entry into a failure so a
    dead waiver cannot linger. The entry list is pinned the way the npm-audit
    policy pins its exception list: growing it is a reviewed edit here, never
    a silent one in the tool.
    """

    def synthetic_pair(self) -> object:
        """Patch two synthetic entries in for the per-entry assertions below.

        `clear=True` because the live dict is empty (OP-04): the pairing no longer
        merges a synthetic entry alongside a real one, it replaces the empty dict
        with exactly these two.
        """
        return mock.patch.dict(
            TARGET_EXEMPTIONS,
            {
                SYNTHETIC_EXEMPT_SKILL: SYNTHETIC_EXEMPT_REASON,
                SYNTHETIC_EXEMPT_SKILL_2: SYNTHETIC_EXEMPT_REASON_2,
            },
            clear=True,
        )

    def probe(self, scratch: str, name: str, size: int) -> Path:
        skill_dir = Path(scratch) / name
        skill_dir.mkdir(exist_ok=True)
        path = skill_dir / "SKILL.md"
        path.write_bytes(b"x" * size)
        return path

    def test_the_exemption_list_holds_only_reviewed_entries(self) -> None:
        """OP-04: the list is empty. `design-prototype` was its one entry, carrying

        the measurement that justified it, until its skill left this repository in
        the round that also re-derived the target around its departure (see the
        raise comment above `TARGET_BYTES` in `tools/skill_payload_budget.py`). A
        future entry is added only by a reviewed edit here, mirroring how the
        npm-audit policy pins its own exception list — this loop still checks
        every remaining entry's shape, so it is not vacuous the day one is added.
        """
        self.assertEqual([], sorted(TARGET_EXEMPTIONS))
        for skill, reason in TARGET_EXEMPTIONS.items():
            with self.subTest(skill=skill):
                self.assertTrue(
                    reason.strip(), f"{skill}: an exemption needs its reason"
                )
                self.assertIn(
                    "B", reason, f"{skill}: an exemption names its measurement"
                )

    def test_no_discovered_skill_currently_needs_the_waiver(self) -> None:
        """OP-04: with the list empty, `stale_exemptions` is trivially satisfied —

        the live check that matters is that no discovered skill's own status still
        claims the now-nonexistent waiver.
        """
        measurements = [measure(path) for path in discover(ROOT)]
        self.assertEqual([], stale_exemptions(measurements))
        self.assertEqual(
            [],
            [
                item.skill
                for item in measurements
                if item.status == "exempt-over-target"
            ],
        )

    def test_an_exemption_lifts_the_target_and_never_the_cap(self) -> None:
        with (
            mock.patch.dict(
                TARGET_EXEMPTIONS,
                {SYNTHETIC_EXEMPT_SKILL: SYNTHETIC_EXEMPT_REASON},
                clear=True,
            ),
            tempfile.TemporaryDirectory() as scratch,
        ):
            exempt = self.probe(scratch, SYNTHETIC_EXEMPT_SKILL, TARGET_BYTES + 1)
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
            first_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL])
            second_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL_2])
            shrunk = Measurement(SYNTHETIC_EXEMPT_SKILL, TARGET_BYTES, "ok")
            justified = Measurement(
                SYNTHETIC_EXEMPT_SKILL_2, second_bytes, "exempt-over-target"
            )
            # Per entry, not all-or-nothing: one shrunk entry goes stale while a still
            # justified sibling does not. Without this pair the assertion would pass on
            # a `stale_exemptions` that simply returned every key it was given. The
            # "justified" sizes are each entry's own recorded figure, not an arbitrary
            # over-target value — the drift check below would otherwise flag them too.
            exempt_first = Measurement(
                SYNTHETIC_EXEMPT_SKILL, first_bytes, "exempt-over-target"
            )
            shrunk_second = Measurement(SYNTHETIC_EXEMPT_SKILL_2, TARGET_BYTES, "ok")
            self.assertEqual(
                [SYNTHETIC_EXEMPT_SKILL], stale_exemptions([shrunk, justified])
            )
            self.assertEqual(
                [SYNTHETIC_EXEMPT_SKILL_2],
                stale_exemptions([exempt_first, shrunk_second]),
            )
            self.assertEqual(
                sorted([SYNTHETIC_EXEMPT_SKILL, SYNTHETIC_EXEMPT_SKILL_2]),
                stale_exemptions([]),
            )

    def test_a_drifted_figure_is_stale_even_while_still_over_target(self) -> None:
        """The drift half of IV-06: over target is necessary but no longer sufficient.

        Before this card, `stale_exemptions` only asked "is it still over target?" —
        a recorded figure could drift by any amount above that and never be caught.
        """
        with self.synthetic_pair():
            first_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL])
            second_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL_2])
            drifted = Measurement(
                SYNTHETIC_EXEMPT_SKILL, first_bytes + 1, "exempt-over-target"
            )
            matching = Measurement(
                SYNTHETIC_EXEMPT_SKILL_2, second_bytes, "exempt-over-target"
            )
            self.assertEqual(
                [SYNTHETIC_EXEMPT_SKILL], stale_exemptions([drifted, matching])
            )

    def test_a_figure_matching_the_live_measurement_is_not_stale(self) -> None:
        with self.synthetic_pair():
            first_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL])
            second_bytes = recorded_bytes(TARGET_EXEMPTIONS[SYNTHETIC_EXEMPT_SKILL_2])
            matching = [
                Measurement(SYNTHETIC_EXEMPT_SKILL, first_bytes, "exempt-over-target"),
                Measurement(
                    SYNTHETIC_EXEMPT_SKILL_2, second_bytes, "exempt-over-target"
                ),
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
            TARGET_EXEMPTIONS,
            {SYNTHETIC_EXEMPT_SKILL: "not a parseable figure"},
            clear=True,
        ):
            measurements = [
                Measurement(
                    SYNTHETIC_EXEMPT_SKILL, TARGET_BYTES + 1, "exempt-over-target"
                )
            ]
            with self.assertRaises(ValueError):
                stale_exemptions(measurements)

    def test_main_reports_no_exemption_when_the_list_is_empty(self) -> None:
        """OP-04: the live list is empty, so `main` publishes no exemption line."""
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch("sys.argv", ["skill_payload_budget.py", "--root", str(ROOT)]),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            exit_code = main()
        self.assertEqual(0, exit_code)
        self.assertNotIn("exempt over target:", out.getvalue())
        self.assertEqual("", err.getvalue())
        # OP-04: the headroom re-derivation reports on stdout, on the live tree,
        # without moving the exit status. Asserted here rather than only on a
        # scratch root, so the branch that actually runs is the one under test.
        #
        # The line is emitted only while there is a shortfall, so pinning its
        # presence unconditionally pinned the defect state: round 19's IMPL-3
        # lifted headroom above the floor and this assertion broke *because the
        # repair worked* — the F-80 shape in a test rather than in a reading.
        # Assert the relation instead, which holds on both sides of the floor.
        #
        # Round 19's own F-91 repair (this same guard) was wrong as well as
        # unreachable: `main` never prints `{shortfall:,} B` at all — it prints
        # `TARGET_BYTES - binding.bytes` next to "under the {TARGET_BYTES} B
        # target", the same figure the sibling
        # `HeadroomRuleTests.test_main_prints_one_headroom_line_when_the_floor_is_breached`
        # asserts. Assert that figure here too, so the branch can actually pass
        # once the tree crosses the floor rather than failing on every reachable
        # shortfall.
        headroom = [
            line for line in out.getvalue().splitlines() if line.startswith("headroom:")
        ]
        measurements = [budget.measure(path) for path in budget.discover(ROOT)]
        binding = budget.binding_measurement(measurements)
        shortfall = budget.headroom_shortfall(measurements)
        self.assertEqual(1 if shortfall else 0, len(headroom), out.getvalue())
        if binding is not None and shortfall:
            self.assertIn(
                f"{budget.TARGET_BYTES - binding.bytes} B under the "
                f"{budget.TARGET_BYTES} B target",
                headroom[0],
            )

    def test_main_reports_a_synthetic_exemption_and_fails_on_a_stale_entry(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            self.probe(scratch, SYNTHETIC_EXEMPT_SKILL, TARGET_BYTES)
            out, err = io.StringIO(), io.StringIO()
            with (
                mock.patch.dict(
                    TARGET_EXEMPTIONS,
                    {SYNTHETIC_EXEMPT_SKILL: SYNTHETIC_EXEMPT_REASON},
                    clear=True,
                ),
                mock.patch(
                    "sys.argv",
                    ["skill_payload_budget.py", "--root", scratch, "--json"],
                ),
                redirect_stdout(out),
                redirect_stderr(err),
            ):
                exit_code = main()
            self.assertEqual(1, exit_code)
            self.assertIn(f"stale exemption: {SYNTHETIC_EXEMPT_SKILL}", err.getvalue())
            self.assertIn('"status": "ok"', out.getvalue())


class HeadroomRuleTests(unittest.TestCase):
    """OP-04: the rule that produced `TARGET_BYTES` is re-derived, not recited.

    Four raises above `TARGET_BYTES` state one arithmetic in prose — largest
    surviving non-exempt skill x 1.10, rounded up to the next 1,000 B — and no
    run ever performed it, so every figure justifying the target was a comment.
    `derived_target` performs it, `headroom_shortfall` measures the live tree
    against D-42's own 500 B trigger, and `main` reports both without touching
    the exit status: D-42 reserves a non-zero exit for "overdue", not "due".
    """

    def skill(self, scratch: str, name: str, size: int) -> Path:
        skill_dir = Path(scratch) / name
        skill_dir.mkdir(exist_ok=True)
        path = skill_dir / "SKILL.md"
        path.write_bytes(b"x" * size)
        return path

    def run_main(self, root: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch("sys.argv", ["skill_payload_budget.py", "--root", root]),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            exit_code = main()
        return exit_code, out.getvalue(), err.getvalue()

    def test_derived_target_rounds_the_rule_up_to_the_next_thousand(self) -> None:
        for size, expected in ((100, 1_000), (30_000, 33_000), (47_981, 53_000)):
            with self.subTest(size=size):
                self.assertEqual(
                    expected, derived_target([Measurement("solo-skill", size, "ok")])
                )

    def test_derived_target_excludes_an_exempt_skill_from_the_maximum(self) -> None:
        """An exemption lifts the target for its skill, so it cannot set it."""
        measurements = [
            Measurement(SYNTHETIC_EXEMPT_SKILL, 90_000, "exempt-over-target"),
            Measurement("bound-skill", 30_000, "ok"),
        ]
        with mock.patch.dict(
            TARGET_EXEMPTIONS,
            {SYNTHETIC_EXEMPT_SKILL: SYNTHETIC_EXEMPT_REASON},
            clear=True,
        ):
            self.assertEqual(33_000, derived_target(measurements))
        # The control: the same 90,000 B skill drives the rule once it is not exempt.
        with mock.patch.dict(TARGET_EXEMPTIONS, {}, clear=True):
            self.assertEqual(99_000, derived_target(measurements))

    def test_derived_target_returns_zero_for_an_empty_list(self) -> None:
        self.assertEqual(0, derived_target([]))

    def test_headroom_shortfall_is_zero_at_or_above_the_floor(self) -> None:
        at_floor = TARGET_BYTES - HEADROOM_FLOOR_BYTES
        self.assertEqual(0, headroom_shortfall([Measurement("s", at_floor, "ok")]))
        self.assertEqual(0, headroom_shortfall([Measurement("s", 100, "ok")]))
        self.assertEqual(0, headroom_shortfall([]))

    def test_headroom_shortfall_is_the_exact_distance_below_the_floor(self) -> None:
        one_under = TARGET_BYTES - HEADROOM_FLOOR_BYTES + 1
        self.assertEqual(1, headroom_shortfall([Measurement("s", one_under, "ok")]))
        self.assertEqual(
            HEADROOM_FLOOR_BYTES - 19,
            headroom_shortfall([Measurement("s", TARGET_BYTES - 19, "ok")]),
        )

    def test_main_prints_no_headroom_line_when_the_floor_is_clear(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            self.skill(scratch, "small-skill", 100)
            exit_code, out, err = self.run_main(scratch)
        self.assertEqual(0, exit_code, err)
        self.assertNotIn("headroom:", out)
        self.assertEqual("", err)

    def test_main_prints_one_headroom_line_when_the_floor_is_breached(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            self.skill(scratch, "saturated-skill", TARGET_BYTES - 1)
            exit_code, out, err = self.run_main(scratch)
        self.assertEqual(0, exit_code, err)
        self.assertEqual("", err)
        lines = [line for line in out.splitlines() if line.startswith("headroom:")]
        self.assertEqual(1, len(lines), out)
        self.assertIn("saturated-skill", lines[0])
        self.assertIn(f"1 B under the {TARGET_BYTES} B target", lines[0])
        self.assertIn(f"{HEADROOM_FLOOR_BYTES} B floor", lines[0])
        self.assertIn("53000 B", lines[0])
        self.assertIn(f"{HARD_CAP_BYTES} B hard cap", lines[0])

    def test_forcing_the_live_binding_below_the_floor_exercises_the_relation(
        self,
    ) -> None:
        """F-91: exercises the warning side on demand, on the live tree, rather
        than waiting for it to actually breach the floor. Patches
        `binding_measurement` so the real binding it returns is saturated to
        `TARGET_BYTES - 1`, then checks the same relation
        `TargetExemptionTests.test_main_reports_no_exemption_when_the_list_is_empty`
        now asserts once a shortfall exists: one headroom line, carrying the
        exact figure `main` prints — not the guard's own condition name.
        """
        orig = budget.binding_measurement

        def saturated(measurements: list[Measurement]) -> Measurement | None:
            live = orig(measurements)
            if live is None:
                return None
            return Measurement(live.skill, TARGET_BYTES - 1, live.status)

        with mock.patch.object(budget, "binding_measurement", saturated):
            exit_code, out, err = self.run_main(str(ROOT))
        self.assertEqual(0, exit_code, err)
        self.assertEqual("", err)
        lines = [line for line in out.splitlines() if line.startswith("headroom:")]
        self.assertEqual(1, len(lines), out)
        self.assertIn(f"1 B under the {TARGET_BYTES} B target", lines[0])

    def test_the_json_rendering_carries_no_headroom_line(self) -> None:
        """A stray line here breaks two committed tests by parse error."""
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
        self.assertNotIn("headroom:", out.getvalue())
        json.loads(out.getvalue())

    def test_the_live_tree_cannot_re_derive_the_target_under_the_hard_cap(self) -> None:
        """The fact that makes a fifth raise unavailable, measured not asserted."""
        live = [measure(path) for path in discover(ROOT)]
        self.assertGreater(derived_target(live), HARD_CAP_BYTES)

    def test_orchestration_code_cap_measures_and_enforces_zero_net_growth(self) -> None:
        live_bytes = budget.measure_orchestration_code(ROOT)
        self.assertGreater(live_bytes, 100_000)
        self.assertLessEqual(live_bytes, budget.ORCHESTRATION_CODE_CAP_BYTES)
        with mock.patch.object(budget, "ORCHESTRATION_CODE_CAP_BYTES", live_bytes - 1):
            exit_code, _out, err = self.run_main(str(ROOT))
        self.assertEqual(1, exit_code)
        self.assertIn("orchestration cap breach:", err)

    def test_orchestration_cli_accepts_the_cap_and_rejects_one_more_byte(self) -> None:
        self.assertEqual(4_420_000, budget.ORCHESTRATION_CODE_CAP_BYTES)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code = root / "tools" / "nested" / "fixture.py"
            code.parent.mkdir(parents=True)
            skill = root / "fixture-skill" / "SKILL.md"
            skill.parent.mkdir()
            skill.write_text("# Fixture\n", encoding="utf-8")
            code.write_bytes(b" " * budget.ORCHESTRATION_CODE_CAP_BYTES)
            exit_code, out, err = self.run_main(directory)
            self.assertEqual((0, ""), (exit_code, err))
            self.assertIn("orchestration code: 4420000 B | cap: 4420000 B", out)

            with code.open("ab") as stream:
                stream.write(b"\n")
            exit_code, _out, err = self.run_main(directory)
            self.assertEqual(1, exit_code)
            self.assertIn("4420001 B, over the 4420000 B cap", err)


class RefusalRenderingTests(unittest.TestCase):
    """IMPL-5: the byte-saving merges and route constants render the strings they replaced."""

    def test_a_merged_refusal_and_every_route_constant_render_the_base_strings(
        self,
    ) -> None:
        driver = wave_driver.DRIVER
        prepare = f"{driver} prepare <guide> <wave> <base> --run-id <new run id>"
        self.assertEqual(prepare, wave_driver.NEXT_PREPARE)
        self.assertEqual(
            f"{driver} prepare <guide> <wave> <base> --orchestrator-runtime "
            "antigravity --agy-models <saved agy models listing>",
            wave_driver.NEXT_PREPARE_AGY,
        )
        self.assertEqual(
            f"{driver} close-round <wave> <run-id> --final --skip readings=REASON",
            wave_driver.NEXT_CLOSE_SKIP_READINGS,
        )
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "run-1"
            run.mkdir()
            (run / wave_driver.LAUNCH_INPUT_NAME).write_text("[]", encoding="utf-8")
            with self.assertRaises(wave_driver.WaveDriverError) as malformed:
                wave_driver.retain_workflow_records(run, run)
            self.assertEqual(
                f"WAVE_DRIVER_RETAIN: malformed launch artifacts; Next: {prepare}",
                str(malformed.exception),
            )


if __name__ == "__main__":
    unittest.main()
