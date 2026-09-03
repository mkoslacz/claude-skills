"""Contract for vault-review's scope resolution, which must precede area loading.

`docs/audits/vault-review-report-v1.md#VAULT-07`: the skill selected its procedure
(bot hunt, all-20 area default, five semantic agents) before it knew what it was
asked about. These assertions read the live `SKILL.md` and, for every rule, also
read a mutated copy in which the rule is removed — a checker that cannot fail is
not a checker.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "vault-review" / "SKILL.md"
SKILL = SKILL_PATH.read_text(encoding="utf-8")

SCOPE_HEADING = "## SCOPE RESOLUTION"
AREA_HEADING = "## REVIEW AREAS"
PROFILES = ("shared-agent-memory", "openclaw/full-vault", "explicit-folder")
UNTRUSTED = "references/untrusted-content.md"


def section(text: str, heading: str) -> str:
    start = text.find(heading)
    if start < 0:
        return ""
    nxt = text.find("\n## ", start + len(heading))
    return text[start : nxt if nxt >= 0 else len(text)]


def scope_precedes_area_loading(text: str) -> bool:
    """True only when scope resolution is stated ahead of area/reference loading."""
    scope = text.find(SCOPE_HEADING)
    areas = text.find(AREA_HEADING)
    reference_load = text.find("references/vault-review-areas-01-06.md")
    if scope < 0 or areas < 0 or reference_load < 0:
        return False
    return scope < areas and scope < reference_load


def declared_profiles(text: str) -> set[str]:
    body = section(text, SCOPE_HEADING)
    return {name for name in PROFILES if f"`{name}`" in body}


def bot_location_is_conditional(text: str) -> bool:
    """The bot hunt must be stated as conditional, and conditional on dependency."""
    match = re.search(r"^3\. \*\*Locate the bot(.*?)^4\. ", text, re.S | re.M)
    if match is None:
        return False
    step = match.group(0)
    if "conditional" not in step.casefold():
        return False
    return "depends on one" in step and "not profile name" in step


def defaults_are_profile_scoped(text: str) -> bool:
    areas = section(text, AREA_HEADING)
    return "default set is profile-scoped, not vault-total-scoped" in areas


def agentize_is_lane_scoped(text: str) -> bool:
    strategy = section(text, "## EXECUTION STRATEGY")
    return "in the resolved lane" in strategy and "never the vault total" in strategy


def untrusted_content_first_for_every_profile(text: str) -> bool:
    scope = section(text, SCOPE_HEADING)
    return (
        UNTRUSTED in scope
        and "first read of the run for every profile" in scope
        and UNTRUSTED in section(text, "## PREPARATION")
    )


def refuses_to_default(text: str) -> bool:
    scope = section(text, SCOPE_HEADING)
    return "asks the operator once" in scope and "never falls\nback" in scope


class VaultReviewScopeResolutionTests(unittest.TestCase):
    def test_scope_resolution_precedes_area_and_reference_loading(self) -> None:
        self.assertTrue(scope_precedes_area_loading(SKILL))

    def test_moving_scope_resolution_after_area_loading_fails(self) -> None:
        block = section(SKILL, SCOPE_HEADING)
        self.assertTrue(block)
        moved = SKILL.replace(block, "", 1) + "\n" + block
        self.assertFalse(scope_precedes_area_loading(moved))

    def test_all_three_profiles_are_named(self) -> None:
        self.assertEqual(declared_profiles(SKILL), set(PROFILES))

    def test_removing_any_profile_name_fails(self) -> None:
        for name in PROFILES:
            with self.subTest(profile=name):
                stripped = SKILL.replace(f"`{name}`", "`some-profile`")
                self.assertNotEqual(declared_profiles(stripped), set(PROFILES))

    def test_bot_location_is_profile_conditional(self) -> None:
        self.assertTrue(bot_location_is_conditional(SKILL))

    def test_unconditional_bot_location_fails(self) -> None:
        unconditional = re.sub(
            r"^3\. \*\*Locate the bot.*?^4\. ",
            "3. **Locate the bot** — follow vault pointers and known locations.\n4. ",
            SKILL,
            count=1,
            flags=re.S | re.M,
        )
        self.assertNotEqual(unconditional, SKILL)
        self.assertFalse(bot_location_is_conditional(unconditional))

    def test_area_default_set_is_profile_scoped(self) -> None:
        self.assertTrue(defaults_are_profile_scoped(SKILL))
        self.assertFalse(
            defaults_are_profile_scoped(
                SKILL.replace(
                    "default set is profile-scoped, not vault-total-scoped", ""
                )
            )
        )

    def test_agentize_threshold_is_lane_scoped(self) -> None:
        self.assertTrue(agentize_is_lane_scoped(SKILL))
        self.assertFalse(
            agentize_is_lane_scoped(
                SKILL.replace("in the resolved lane", "in the vault")
            )
        )

    def test_untrusted_content_is_first_read_for_every_profile(self) -> None:
        self.assertTrue(untrusted_content_first_for_every_profile(SKILL))
        self.assertFalse(
            untrusted_content_first_for_every_profile(
                SKILL.replace("first read of the run for every profile", "optional")
            )
        )

    def test_unresolvable_scope_stops_instead_of_defaulting(self) -> None:
        self.assertTrue(refuses_to_default(SKILL))
        self.assertFalse(
            refuses_to_default(
                SKILL.replace("asks the operator once", "assumes a full vault")
            )
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
