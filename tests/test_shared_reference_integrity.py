"""Absence tests for the shared-reference mechanism: citations and symlinks.

Both `references/untrusted-content.md` and `references/version-display.md`
were once verified by hand, and nothing in the suite asserted either since — a
skill added tomorrow without the citation, or a version-display line that
re-drifts into a second variant, would leave a clean `git status` and a
passing build. That is the exact five-variant decay 1.22.0 undid, this time
with no test standing guard afterward.

This file is the absence test for both, in the shape
`tests/test_lineage_v4_artifact_names.py` already uses for the naming rule:
discover the subject set from the filesystem, assert containment rather than
a hard-coded count (`tests/test_lineage_v4_planning_window.py` is the
existing example of why this repository asserts containment and not
equality), and name the offending file when an assertion fails.

The inner `{skill}/references` symlink is the third mechanism covered here,
and it has its own trap, documented in `CLAUDE.md` under Gotchas: a
`core.symlinks=false` checkout — which is exactly what Claude Code's
`isolation: "worktree"` produces — materializes every one of those symlinks
as a 13-byte regular file containing `../references`, while the git index
still records mode 120000 and `git status` reports the tree clean. That
checkout state is not a defect in the repository, so `SymlinkIntegrityTests`
detects it and skips with a stated reason instead of reporting every discovered
skill as broken. **This check is main-tree only** — do not "repair" the symlinks
from inside a worktree where this test skips; verify the real state from a
normal, non-worktree checkout.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

UNTRUSTED_CONTENT_CITATION = "references/untrusted-content.md"
VERSION_DISPLAY_CITATION_MARKER = "references/version-display.md"
TERMINAL_CONTINUATION_REFERENCE = (
    REPOSITORY_ROOT / "references" / "terminal-continuation.md"
)
AGENTS_DOCUMENT = REPOSITORY_ROOT / "AGENTS.md"
TERMINAL_CONTINUATION_MARKER_START = "<!-- terminal-continuation:v2 -->"
TERMINAL_CONTINUATION_MARKER_END = "\n\nThe marker is repository instruction."
TERMINAL_PROCEDURE_HEADING = "## Invocation procedure"
# The two names that *are* the procedure. After the prose diet the marker is a
# pointer, so these belong to the reference alone: a `SKILL.md` that holds
# either one has grown a second copy of the algorithm, which is the drift this
# file exists to catch.
TERMINAL_PROCEDURE_SYMBOLS = (
    "prepare_terminal_continuation",
    "record-terminal-continuation.py",
)
LINEAGE_REFERENCE = REPOSITORY_ROOT / "references" / "lineage-v4.md"
TERMINAL_GRAPH_FRESHNESS_HEADING = "## TERMINAL GRAPH FRESHNESS"
TERMINAL_GRAPH_FRESHNESS_SENTENCE = (
    "Use the `refresh_proof` and confirmation boundary in"
)
TERMINAL_FACTS_HEADING = "## NEXT STEP FACTS AND CONSTRAINTS"
TERMINAL_ACTION_COMMAND = re.compile(
    r"`/(?:impl-guide|start-impl|impl-verify|extended-code-review|"
    r"redo-code-review|product-review|ux-review|conversion-review|"
    r"legal-review|vault-review|merge-reviews|open-threads|session-wrap-up)\b"
)
TERMINAL_FULL_PAYLOAD_PHRASE = (
    "complete returned prepared payload (not its `record` field)"
)
TERMINAL_REQUEST_ARGUMENT = (
    "`--request /absolute/path/to/prepared-terminal-continuation.json`"
)
LEGACY_V3_ONLY_POINTER_CLAIM = "the vault keeps only a V3 pointer receipt"
OUTPUT_ROUTER_HEADING = re.compile(
    r"(?im)^#{2,6}\s+(?:next(?:\s+(?:step|steps|handoffs?))?|follow-?up)\s*$"
)
OUTPUT_TEMPLATE_DIRECT_RUN = re.compile(
    r"(?im)^.*\bRun\s+`/"
    r"(?:impl-guide|start-impl|impl-verify|extended-code-review|"
    r"redo-code-review|product-review|ux-review|conversion-review|"
    r"legal-review|vault-review|merge-reviews|open-threads|session-wrap-up)\b"
)
SUMMARY_DIRECT_RECOMMENDATION = re.compile(
    r"(?im)^[-*]\s+Recommendation:\s+`/"
    r"(?:impl-guide|start-impl|impl-verify|extended-code-review|"
    r"redo-code-review|product-review|ux-review|conversion-review|"
    r"legal-review|vault-review|merge-reviews|open-threads|session-wrap-up)\b"
)

# kickstart is the one skill that reads nothing it did not author: Phase 0
# refuses to run against a non-empty repository, so its only inputs are the
# operator's own memory and a brief typed in the same conversation — there is
# no README, code, report or live product to treat as untrusted content. A
# second exclusion is added here, with its own reason, never by editing a
# count elsewhere.
UNTRUSTED_CONTENT_EXCLUSIONS = frozenset({"kickstart"})


def discover_skill_dirs(root: Path = REPOSITORY_ROOT) -> list[Path]:
    """Every directory holding a `SKILL.md`, read from the filesystem.

    Never hard-code the skill count or list here: this repository has already
    recorded that a fix which names its sites, instead of deriving them from
    the thing itself, is exactly the fix that goes stale (`CLAUDE.md` >
    Gotchas, "A fix that names its sites will be incomplete").
    """

    return sorted(p.parent for p in root.glob("*/SKILL.md"))


def read_skill_md(skill_dir: Path) -> str:
    return skill_dir.joinpath("SKILL.md").read_text(encoding="utf-8")


def terminal_continuation_marker() -> str:
    """Return the one literal marker that the shared contract owns.

    The marker is intentionally extracted from the reference rather than copied
    into a test constant. A contract edit therefore makes every adopted skill
    fail until it receives the same complete text, instead of creating a second
    authoritative prose variant in this test.
    """

    raw = TERMINAL_CONTINUATION_REFERENCE.read_text(encoding="utf-8")
    start = raw.index(TERMINAL_CONTINUATION_MARKER_START)
    end = raw.index(TERMINAL_CONTINUATION_MARKER_END, start)
    return raw[start:end].strip()


def terminal_continuation_procedure() -> str:
    """Return the reference's procedure section, scoped between two anchors.

    The invocation algorithm moved here when the marker became a pointer. The
    slice is bounded by its own heading and the next `##` heading, so a rule
    that drifts out of the section fails instead of being satisfied by a
    mention somewhere else in the file.
    """

    raw = TERMINAL_CONTINUATION_REFERENCE.read_text(encoding="utf-8")
    # Anchored at line start: the marker quotes this heading inline, so an
    # unanchored search would slice the pointer and pass on the pointer's text.
    heading = re.search(rf"(?m)^{re.escape(TERMINAL_PROCEDURE_HEADING)}$", raw)
    if heading is None:
        raise AssertionError("the terminal reference lost its procedure section")
    match = re.search(r"(?m)^## ", raw[heading.end() :])
    end = heading.end() + match.start() if match else len(raw)
    return raw[heading.start() : end]


def terminal_marker_violations(root: Path) -> dict[str, int]:
    """Every discovered skill must carry precisely the reference-owned marker."""

    marker = terminal_continuation_marker()
    return {
        skill_dir.name: read_skill_md(skill_dir).count(marker)
        for skill_dir in discover_skill_dirs(root)
        if read_skill_md(skill_dir).count(marker) != 1
    }


def terminal_facts_section(text: str) -> str | None:
    """Return the per-skill facts boundary before the shared terminal marker."""

    start = text.find(TERMINAL_FACTS_HEADING)
    if start < 0:
        return None
    end = text.find(TERMINAL_CONTINUATION_MARKER_START, start)
    if end < 0:
        return None
    return text[start:end]


def markdown_template_blocks(text: str) -> list[str]:
    """Return Markdown report/handoff templates that become user-facing output."""

    return re.findall(r"(?ms)^\`\`\`markdown\n(.*?)^\`\`\`$", text)


def graph_touching_skill_names() -> set[str]:
    """Read the authoritative graph-side inventory, rather than duplicate it."""

    raw = LINEAGE_REFERENCE.read_text(encoding="utf-8")
    start = raw.index("Eleven skills touch the graph, and each invokes")
    end = raw.index("`session-wrap-up` is the narrowest", start)
    return set(re.findall(r"`([a-z-]+)`", raw[start:end]))


class UntrustedContentCitationTests(unittest.TestCase):
    """Absence test for `references/untrusted-content.md` (source finding 6)."""

    def test_every_skill_but_the_stated_exclusion_cites_the_rule(self) -> None:
        skill_dirs = discover_skill_dirs()
        all_skills = {p.name for p in skill_dirs}
        citing_skills = {
            p.name for p in skill_dirs if UNTRUSTED_CONTENT_CITATION in read_skill_md(p)
        }

        required = all_skills - UNTRUSTED_CONTENT_EXCLUSIONS
        missing = sorted(required - citing_skills)

        # Containment, never equality against a hard-coded count: `required`
        # is derived from the filesystem glob above, so a skill added
        # tomorrow is automatically in scope for this assertion.
        self.assertLessEqual(
            required,
            citing_skills,
            f"these skill directories do not cite {UNTRUSTED_CONTENT_CITATION}: {missing}",
        )

    def test_the_exclusion_set_names_only_skills_that_still_exist(self) -> None:
        # A stale exclusion (a removed or renamed skill) would silently widen
        # this test's blind spot instead of erroring — guard that directly.
        all_skills = {p.name for p in discover_skill_dirs()}
        self.assertLessEqual(
            UNTRUSTED_CONTENT_EXCLUSIONS,
            all_skills,
            f"UNTRUSTED_CONTENT_EXCLUSIONS names a skill that no longer exists: "
            f"{sorted(UNTRUSTED_CONTENT_EXCLUSIONS - all_skills)}",
        )


class VersionDisplayCitationTests(unittest.TestCase):
    """Absence test for `references/version-display.md` (source finding 6).

    Every skill must cite it, and the citation *line* must be byte-identical
    everywhere — the five-variant decay 1.22.0 undid. The per-skill
    `**Display target:**` clause sits on its own line directly beneath the
    citation and is deliberately different in every skill; since it never
    contains the marker string below, it can never be folded into this check.
    """

    def citation_lines_by_skill(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for skill_dir in discover_skill_dirs():
            text = read_skill_md(skill_dir)
            result[skill_dir.name] = [
                line
                for line in text.splitlines()
                if VERSION_DISPLAY_CITATION_MARKER in line
            ]
        return result

    def test_every_skill_cites_version_display(self) -> None:
        by_skill = self.citation_lines_by_skill()
        missing = sorted(name for name, lines in by_skill.items() if not lines)
        self.assertEqual(
            [],
            missing,
            f"these skill directories do not cite {VERSION_DISPLAY_CITATION_MARKER}: {missing}",
        )

    def test_the_citation_line_has_exactly_one_variant(self) -> None:
        by_skill = self.citation_lines_by_skill()

        # Count distinct files per variant, not raw hits: a citation that
        # happened to appear twice in one file with identical text must not
        # look like two variants.
        variant_to_skills: dict[str, list[str]] = {}
        for name, lines in by_skill.items():
            for line in {line.strip() for line in lines}:
                variant_to_skills.setdefault(line, []).append(name)

        detail = "; ".join(
            f"{variant!r} -> {sorted(names)}"
            for variant, names in sorted(variant_to_skills.items())
        )
        self.assertEqual(
            1,
            len(variant_to_skills),
            f"version-display citation line has {len(variant_to_skills)} distinct variants, expected 1: {detail}",
        )


class TerminalContinuationMarkerTests(unittest.TestCase):
    """The terminal handoff is one shared invocation contract, not copied logic."""

    def test_every_discovered_skill_has_the_exact_marker_once(self) -> None:
        skill_dirs = discover_skill_dirs()
        self.assertTrue(
            skill_dirs,
            "the filesystem-derived skill set must not be empty before checking markers",
        )
        self.assertEqual(
            {},
            terminal_marker_violations(REPOSITORY_ROOT),
            "every discovered SKILL.md must contain the reference-owned terminal marker exactly once",
        )

    def test_no_skill_restates_the_shared_procedure(self) -> None:
        """A second terminal algorithm would drift even if its marker survived.

        Absence, not "exactly once": the marker is a pointer now, so the two
        procedure names belong to the reference alone. Asserted in both
        directions — nowhere in any skill, exactly once inside the reference's
        procedure section — so a procedure that quietly reappears in a skill
        body fails here rather than surviving as a second authoritative copy,
        and an empty subject set cannot make the absence half vacuous.
        """

        procedure = terminal_continuation_procedure()
        for symbol in TERMINAL_PROCEDURE_SYMBOLS:
            with self.subTest(symbol=symbol, where="procedure"):
                self.assertEqual(1, procedure.count(symbol))
        self.assertTrue(discover_skill_dirs())
        for skill_dir in discover_skill_dirs():
            text = read_skill_md(skill_dir)
            for symbol in TERMINAL_PROCEDURE_SYMBOLS:
                with self.subTest(skill=skill_dir.name, symbol=symbol):
                    self.assertEqual(
                        0,
                        text.count(symbol),
                        f"{skill_dir.name}/SKILL.md restates the shared terminal procedure",
                    )

    def test_every_skill_marker_resolves_to_the_shared_reference(self) -> None:
        """A pointer that names no target is not a pointer."""

        marker = terminal_continuation_marker()
        self.assertIn(TERMINAL_PROCEDURE_HEADING, marker)
        self.assertIn(
            "[`references/terminal-continuation.md`]"
            "(references/terminal-continuation.md)",
            marker,
        )
        self.assertIn("changes no graph state", marker)

    def test_procedure_serializes_the_full_prepared_payload_for_writer(self) -> None:
        """The writer validates router output; its nested record is insufficient."""

        procedure = terminal_continuation_procedure()
        marker = terminal_continuation_marker()
        self.assertIn(TERMINAL_FULL_PAYLOAD_PHRASE, procedure)
        self.assertIn(TERMINAL_REQUEST_ARGUMENT, procedure)
        for field in (
            "`handoff`",
            "`continuation_id`",
            "`handoff_digest`",
            "`memory_write`",
            "`handoff_delivery`",
        ):
            with self.subTest(field=field):
                self.assertIn(field, procedure)
        self.assertIn("never `shown`", procedure)
        self.assertIn("only a host-owned renderer may attest `shown`", procedure)

        # The pointer must not be able to satisfy any of the above: assert the
        # procedure's own substance is absent from the marker slice, the shape
        # `MergeReviewsMatchColumnContractTests` uses.
        self.assertNotIn(TERMINAL_FULL_PAYLOAD_PHRASE, marker)
        self.assertNotIn(TERMINAL_REQUEST_ARGUMENT, marker)
        for symbol in TERMINAL_PROCEDURE_SYMBOLS:
            with self.subTest(symbol=symbol):
                self.assertNotIn(symbol, marker)

    def test_missing_and_duplicate_fixture_skills_are_both_rejected(self) -> None:
        """A future skill cannot evade the check by being absent from a fixed list."""

        marker = terminal_continuation_marker()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing = root / "future-skill-without-terminal-contract"
            duplicate = root / "future-skill-with-duplicate-terminal-contract"
            missing.mkdir()
            duplicate.mkdir()
            missing.joinpath("SKILL.md").write_text("# future\n", encoding="utf-8")
            duplicate.joinpath("SKILL.md").write_text(
                f"# future\n\n{marker}\n\n{marker}\n", encoding="utf-8"
            )

            self.assertEqual(
                {
                    "future-skill-with-duplicate-terminal-contract": 2,
                    "future-skill-without-terminal-contract": 0,
                },
                terminal_marker_violations(root),
            )

    def test_only_graph_touching_skills_carry_the_refresh_adapter(self) -> None:
        """Graphless skills must not invent a frontier or a confirmation path."""

        graph_skills = graph_touching_skill_names()
        discovered = {skill_dir.name for skill_dir in discover_skill_dirs()}
        self.assertTrue(graph_skills)
        self.assertLessEqual(graph_skills, discovered)
        for skill_dir in discover_skill_dirs():
            text = read_skill_md(skill_dir)
            has_adapter = (
                TERMINAL_GRAPH_FRESHNESS_HEADING in text
                and TERMINAL_GRAPH_FRESHNESS_SENTENCE in text
            )
            with self.subTest(skill=skill_dir.name):
                self.assertEqual(skill_dir.name in graph_skills, has_adapter)

    def test_terminal_facts_do_not_reimplement_the_router(self) -> None:
        """Every skill gives facts to the shared contract, never a second route."""

        for skill_dir in discover_skill_dirs():
            text = read_skill_md(skill_dir)
            section = terminal_facts_section(text)
            with self.subTest(skill=skill_dir.name):
                self.assertNotIn("\n## NEXT STEP\n", text)
                self.assertIsNotNone(
                    section,
                    "missing terminal facts boundary before the shared marker",
                )
                self.assertNotRegex(section or "", TERMINAL_ACTION_COMMAND)

    def test_output_templates_do_not_keep_a_competing_terminal_router(self) -> None:
        """A printed report may expose facts, but it may not select the next tool."""

        for skill_dir in discover_skill_dirs():
            text = read_skill_md(skill_dir)
            with self.subTest(skill=skill_dir.name):
                self.assertNotRegex(text, OUTPUT_ROUTER_HEADING)
                self.assertNotRegex(text, SUMMARY_DIRECT_RECOMMENDATION)
                for template in markdown_template_blocks(text):
                    self.assertNotRegex(template, OUTPUT_TEMPLATE_DIRECT_RUN)

    def test_project_context_separates_v3_from_advisory_continuations(self) -> None:
        """The project entry point cannot revive the superseded one-pointer model."""

        context = AGENTS_DOCUMENT.read_text(encoding="utf-8")
        self.assertNotIn(LEGACY_V3_ONLY_POINTER_CLAIM, context)
        self.assertIn("qualifying V3 session receipt", context)
        self.assertIn("independent advisory continuation pointer", context)
        self.assertIn("neither has graph authority", context)


def core_symlinks_disabled_reason() -> str | None:
    """Detect a `core.symlinks=false` checkout, main-tree check only.

    Compares each discovered skill's `references` entry against its own git
    index mode via `git ls-files -s`. A healthy checkout has the on-disk
    entry type match the tracked mode (`120000` = symlink). Claude Code's
    `isolation: "worktree"` — and any other `core.symlinks=false` checkout —
    reproduces every one of those paths as a plain regular file while the
    index still says `120000`, and `git status` reports the tree clean
    throughout. That is a property of the checkout, not of the repository:
    a non-empty return here means "skip", never "repair the symlinks".
    """

    skill_dirs = discover_skill_dirs()
    if not skill_dirs:
        return None

    reference_paths = [
        str((p / "references").relative_to(REPOSITORY_ROOT)) for p in skill_dirs
    ]

    try:
        completed = subprocess.run(
            ["git", "ls-files", "-s", "--", *reference_paths],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        # No git available, or this is not a git checkout at all — nothing to
        # compare against, so fall through to the real filesystem check
        # rather than guessing at a skip.
        return None

    mismatched: list[str] = []
    for line in completed.stdout.splitlines():
        # `git ls-files -s` format: "<mode> <sha> <stage>\t<path>"
        mode_and_rest, _, tracked_path = line.partition("\t")
        mode = mode_and_rest.split()[0] if mode_and_rest else ""
        if mode == "120000" and not (REPOSITORY_ROOT / tracked_path).is_symlink():
            mismatched.append(tracked_path)

    if not mismatched:
        return None

    return (
        f"{len(mismatched)} skill(s) are tracked as symlinks (git mode 120000) but are "
        "regular files on disk: this is a core.symlinks=false checkout (e.g. a Claude Code "
        '`isolation: "worktree"` checkout), not a broken repository. This check is main-tree '
        "only — do not 're-link' these paths from inside such a checkout; verify the real "
        "state from the main tree instead."
    )


class SymlinkIntegrityTests(unittest.TestCase):
    """Every skill's inner `references` symlink resolves (source finding 12).

    Main-tree only. See `core_symlinks_disabled_reason` above — inside a
    `core.symlinks=false` checkout (a Claude Code `isolation: "worktree"`
    checkout included) this test skips instead of reporting every discovered
    skill as broken, because that checkout state does not mean the repository itself
    is unhealthy. A skill directory that genuinely has no `references`
    symlink at all (freshly added, never linked) is a different state and
    still fails below, because `core_symlinks_disabled_reason` only fires
    when the index disagrees with the disk — a never-committed symlink
    produces no such disagreement.
    """

    def test_every_skill_has_a_resolving_references_symlink(self) -> None:
        reason = core_symlinks_disabled_reason()
        if reason:
            self.skipTest(reason)

        for skill_dir in discover_skill_dirs():
            references = skill_dir / "references"
            with self.subTest(skill=skill_dir.name):
                self.assertTrue(
                    references.is_symlink(),
                    f"{skill_dir.name}/references is not a symlink",
                )
                self.assertTrue(
                    references.resolve().is_dir(),
                    f"{skill_dir.name}/references does not resolve to an existing directory",
                )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
