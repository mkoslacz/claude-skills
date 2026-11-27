"""The documents that mint chained lifecycle names must state the write ceiling.

`tests/test_lightweight_contract.py` owns the ceiling itself
(`NAME_MAX_BYTES - EDITOR_SIBLING_BYTES`), and its
`test_no_tracked_path_component_exceeds_the_write_path_ceiling` reads the staged
subject, or every tracked product path plus the newest `docs/` artifact.  That guard
is post-hoc by construction: a name whose own
`open()` fails with `ENAMETOOLONG` is never staged and never reaches it.  The
only place the limit can act before the failure is the text an agent reads
while choosing the next name, so this module asserts the four naming documents
carry the number — derived here from the same two constants, never typed, so
moving either constant reddens every document still printing the old figure.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

CEILING_SOURCE = ROOT / "tests" / "test_lightweight_contract.py"

# The four documents an agent reads before minting a chained name, each mapped
# to the byte cost of the suffix it appends.  `review-lifecycle.md` owns the
# contract rather than one hop, so it carries no single suffix of its own.
NAMING_DOCUMENTS = {
    ROOT / "references" / "review-lifecycle.md": None,
    ROOT / "impl-guide" / "SKILL.md": 25,
    ROOT / "start-impl" / "SKILL.md": 26,
    ROOT / "impl-verify" / "SKILL.md": 28,
}

POST_HOC_GUARD = "test_no_tracked_path_component_exceeds_the_write_path_ceiling"

# IV-30: a bare `assertIn(str(n), text)` is satisfied by any second occurrence of
# the digits anywhere in the document — `review-lifecycle.md` states the ceiling
# again inside `(229 - 209) // 25`, and `25` matches inside `255` — so the claim
# each document exists to carry could be deleted without reddening anything.  Each
# reading below is anchored on the claim's own phrasing instead of the numeral.
CEILING_CLAIM = r"\*\*{n} (?:bytes|B)\*\*"
NAME_MAX_CLAIM = r"`NAME_MAX`\s+{n}(?!\d)"
SIBLING_CLAIM = r"\b{n}-(?:byte|B)\b"
HOP_CLAIM = r"suffix costs {n}(?!\d)"


def _constant(name: str) -> int:
    """Read one integer constant out of the module that owns the ceiling."""
    text = CEILING_SOURCE.read_text(encoding="utf-8")
    match = re.search(rf"^{name} = ([0-9]+)$", text, re.MULTILINE)
    if match is None:  # pragma: no cover - a moved constant is a hard failure
        raise AssertionError(f"{name} is no longer defined in {CEILING_SOURCE}")
    return int(match.group(1))


class NamingCeilingDocumentationTests(unittest.TestCase):
    """Every document that mints a chained name states the derived ceiling."""

    def setUp(self) -> None:
        self.name_max = _constant("NAME_MAX_BYTES")
        self.sibling = _constant("EDITOR_SIBLING_BYTES")
        self.ceiling = self.name_max - self.sibling

    def test_every_naming_document_states_the_derived_write_ceiling(self) -> None:
        for path in NAMING_DOCUMENTS:
            with self.subTest(document=str(path.relative_to(ROOT))):
                text = path.read_text(encoding="utf-8")
                self.assertRegex(
                    text,
                    CEILING_CLAIM.format(n=self.ceiling),
                    f"{path.relative_to(ROOT)} does not state the "
                    f"{self.ceiling}-byte write ceiling "
                    f"({self.name_max} NAME_MAX minus the {self.sibling}-byte "
                    "editor sibling) as its own claim; the digits appearing "
                    "elsewhere in the document do not state it",
                )

    def test_every_naming_document_states_the_derivation(self) -> None:
        """`255` alone is the filesystem's limit, not the one a write gets."""
        for path in NAMING_DOCUMENTS:
            with self.subTest(document=str(path.relative_to(ROOT))):
                text = path.read_text(encoding="utf-8")
                self.assertRegex(text, NAME_MAX_CLAIM.format(n=self.name_max))
                self.assertRegex(text, SIBLING_CLAIM.format(n=self.sibling))

    def test_each_minting_skill_states_its_own_hop_cost(self) -> None:
        for path, hop in NAMING_DOCUMENTS.items():
            if hop is None:
                continue
            with self.subTest(document=str(path.relative_to(ROOT))):
                text = path.read_text(encoding="utf-8")
                self.assertRegex(
                    text,
                    HOP_CLAIM.format(n=hop),
                    f"{path.relative_to(ROOT)} does not state the {hop}-byte "
                    "suffix it appends, so the hop arithmetic is unavailable "
                    "where the name is minted",
                )

    def test_the_post_hoc_tracked_path_guard_is_still_in_place(self) -> None:
        """The card that added this module may not weaken or relocate it."""
        text = CEILING_SOURCE.read_text(encoding="utf-8")
        self.assertIn(f"def {POST_HOC_GUARD}(", text)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
