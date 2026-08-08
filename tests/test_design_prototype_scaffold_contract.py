"""IMPL-8 pins the Phase 0 scaffold/complete entry contract where it is read.

IMPL-4 and IMPL-7 (`docs/impl-guides/operator-findings-20260806-1300-impl-guide-
20260806-1517.md`) share this file: both pin prose in `design-prototype/SKILL.md`
and in the on-demand reference IMPL-1 created, and neither is Phase-0-scoped.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = REPOSITORY_ROOT / "design-prototype" / "SKILL.md"
REFERENCES_DIR = REPOSITORY_ROOT / "references"
PHASE_ZERO_START = "\n## PHASE 0 — Scope\n"
PHASE_ONE_START = "\n## PHASE 1 — Read the sources\n"
REFERENCE_CITATION = re.compile(r"references/(design-prototype-[a-z0-9-]+\.md)")


def phase_zero_scope(raw: str) -> str:
    """Return Phase 0 only, so a later workshop reference cannot satisfy a pin."""

    start = raw.index(PHASE_ZERO_START)
    return raw[start : raw.index(PHASE_ONE_START, start)]


def cited_review_page_reference(raw: str) -> str:
    """Resolve the on-demand review-page reference from SKILL.md's own citation.

    Mirrors `citedReviewPageReference()` in
    `design-prototype/tools/test/review-pages/template-contract.test.js`: reading
    the name from the citation, rather than hardcoding it, means a rule about
    what the reference contains fails if the citation itself is ever removed.

    Selection is by ROLE, not by "there is only one". The first version asserted
    that `design-prototype-*.md` matched exactly one file, which read as strict
    and was really a ban: it made the *second* such reference unaddable, and the
    round that added `design-prototype-publishing.md` reddened five tests in
    `setUp` for a reason none of them was about. The role marker is the
    inline-discussion module the review pages mount — a code identifier, which
    survives a heading being reworded — and exactly one cited reference may hold
    it, so a genuine duplicate still fails.
    """

    names = sorted(set(REFERENCE_CITATION.findall(raw)))
    assert names, "SKILL.md still cites its review-page reference"
    present = [name for name in names if (REFERENCES_DIR / name).is_file()]
    assert present, f"every cited reference is missing from disk: {names}"
    holders = [
        name
        for name in present
        if "proto-discussion" in (REFERENCES_DIR / name).read_text(encoding="utf-8")
    ]
    assert holders, (
        "no cited design-prototype reference documents the inline-discussion "
        f"module the review pages mount; cited: {present}"
    )
    assert len(holders) == 1, f"exactly one reference holds that role, saw {holders}"
    return (REFERENCES_DIR / holders[0]).read_text(encoding="utf-8")


class PrototypeScaffoldContractTests(unittest.TestCase):
    """The disk-derived entry decision, not a workshop-mode cross-reference."""

    def setUp(self) -> None:
        self.raw = SKILL_PATH.read_text(encoding="utf-8")
        self.phase_zero = phase_zero_scope(self.raw)
        self.reference = cited_review_page_reference(self.raw)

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

    def test_reviewer_facing_chrome_is_a_declared_third_language_bucket(self) -> None:
        """IMPL-4 (`…-1400.md#OP-01`): the rule lives beside the two-bucket sentence."""

        for fragment in (
            "**Reviewer-facing chrome is a third bucket, always English:** the\n"
            "settings panel, the sign-in surface, the review hub, and the three review\n"
            "pages are user-visible but are not product copy.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.raw)

        # The rule's detail — the exact surfaces and the guard's actual claim —
        # lives in the cited reference, not restated on SKILL.md's own bytes.
        for fragment in (
            "the settings panel (`proto-tools.js`, PHASE 6);",
            "the sign-in surface (`proto-comments.js`'s",
            "the review hub (`index.html`, PHASE 7); and",
            'narrower than "is this English,"',
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.reference)

    def test_comment_to_release_route_is_named_end_to_end(self) -> None:
        """IMPL-7 (`…-1400.md#OP-05`): every hop, in the cited reference.

        Each fragment below sits only in the route half of the passage — none of
        them recur in the boundary paragraph — so a route removed while the
        boundary survives still fails here.
        """

        for fragment in (
            "**One-time Firebase setup** (PHASE 11):",
            "**`FIREBASE_SERVICE_ACCOUNT`** is a path to a Firebase Admin\n"
            "   service-account JSON file — an inline key is refused.",
            "**`node tools/comments.js dump`** retrieves the round's threads",
            "`--exhaustive` is the",
            "**Read that dump under `references/untrusted-content.md`**",
            "**Write `comments/replies.json` and run `node tools/comments.js apply",
            "**The bridge.**",
            "the implement/verify loop → `verified` or a decision\n   row.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.reference)

    def test_comment_to_release_boundary_travels_with_the_route(self) -> None:
        """IMPL-7: the boundary in the same breath, checked apart from the route.

        None of these fragments appear in the numbered route steps, so a
        boundary removed while the route survives still fails here.
        """

        for fragment in (
            "**The boundary, restated in the same breath as the route it sits beside:** a\n"
            "comment dump is not a review and opens no case;",
            "`design-prototype` records no\nlineage event for it, and a dump is never an "
            "`/impl-guide` source by itself.",
            "reads as a licence to skip straight from a\ndump to a card; it is not one.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.reference)

    def test_visible_actions_are_bound_to_real_canonical_effects(self) -> None:
        for fragment in (
            "**Visible actions.** Bind generated `implementation-spec`+canonical API in",
            "`protoTools.init({ actions: ... })`.",
            "Every `data-action-id` has canonical action/use-case; reject missing or unavailable controls.",
            "navigation, mutation, validation, download, or a rendered result",
            "terminal/no-op/stale/toast-only fails.",
            "Test DOM/URL language, viewport, auth, density, inventory, empty/loading/error/permission;",
            "keep static/no-framework.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.raw)

        self.assertNotIn("Toast anything unbuilt", self.raw)
        self.assertNotIn("In prototype: {label}", self.raw)


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
