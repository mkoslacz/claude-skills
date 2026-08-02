"""Repository-wide integrity checks for explicit Markdown heading citations.

The checked forms are owned by ``references/documentation-integrity.md``:
`` `### Exact heading` in [`path.md`](path.md) `` and its target-first
equivalent.  The parser deliberately ignores fenced examples and ordinary code
spans, then resolves level and visible heading text exactly.
"""

from __future__ import annotations

import ast
import re
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FENCED_BLOCK = re.compile(r"(^|\n)(?:```|~~~).*?(?:\n(?:```|~~~))(?=\n|$)", re.DOTALL)
HEADING_CITATION = re.compile(r"`(?P<heading>#{1,6} [^`\n]+)`")
MARKDOWN_TARGET = re.compile(
    r"(?:\[[^\]]*\]\((?P<link>[^)#]+\.md)(?:#[^)]+)?\)"
    r"|`(?P<code>(?:\.\.?/)?(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.md)`"
    r")"
)
HEADING_LINE = re.compile(r"^(#{1,6} .+)$", re.MULTILINE)
GLUE = re.compile(
    r"[\s,;:()\[\]—-]*(?:(?:in|at|from|of|see)\s+)?[\s,;:()\[\]—-]*",
    re.IGNORECASE,
)
SELF_CITATION = re.compile(
    r"`(?P<heading>#{1,6} [^`\n]+)`\s+(?:below|above)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Citation:
    source: Path
    heading: str
    target: str | None
    line: int


def repository_documents(root: Path) -> tuple[Path, ...]:
    return tuple(
        sorted([*root.joinpath("references").glob("*.md"), *root.glob("*/SKILL.md")])
    )


def without_fenced_blocks(markdown: str) -> str:
    """Keep line offsets while excluding code examples from citation parsing."""

    return FENCED_BLOCK.sub(lambda match: "\n" * match.group(0).count("\n"), markdown)


def target_text(match: re.Match[str]) -> str:
    return next(
        value
        for value in (match.group("link"), match.group("code"))
        if value is not None
    )


def citations_in_document(source: Path) -> tuple[Citation, ...]:
    """Parse only the two documented cross-file shapes and local below/above refs."""

    raw = source.read_text(encoding="utf-8")
    markdown = without_fenced_blocks(raw)
    citations: list[Citation] = []
    for paragraph_match in re.finditer(
        r"[^\n](?:.*?)(?=\n\s*\n|\Z)", markdown, re.DOTALL
    ):
        paragraph = paragraph_match.group(0)
        targets = list(MARKDOWN_TARGET.finditer(paragraph))
        for heading_match in HEADING_CITATION.finditer(paragraph):
            candidates: list[tuple[int, str]] = []
            for target_match in targets:
                if target_match.start() >= heading_match.end():
                    between = paragraph[heading_match.end() : target_match.start()]
                    distance = target_match.start() - heading_match.end()
                else:
                    between = paragraph[target_match.end() : heading_match.start()]
                    distance = heading_match.start() - target_match.end()
                if distance <= 160 and GLUE.fullmatch(between):
                    candidates.append((distance, target_text(target_match)))
            if not candidates:
                continue
            _, target = min(candidates)
            line = (
                markdown.count("\n", 0, paragraph_match.start() + heading_match.start())
                + 1
            )
            citations.append(
                Citation(source, heading_match.group("heading"), target, line)
            )

    for match in SELF_CITATION.finditer(markdown):
        line = markdown.count("\n", 0, match.start()) + 1
        citations.append(Citation(source, match.group("heading"), None, line))
    return tuple(dict.fromkeys(citations))


def resolve_target(source: Path, target: str, root: Path) -> Path | None:
    for candidate in (
        source.parent / target,
        root / target,
        root / "references" / target,
    ):
        resolved = candidate.resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            continue
        if resolved.is_file():
            return resolved
    return None


def heading_matches(path: Path, heading: str) -> int:
    return sum(
        1
        for candidate in HEADING_LINE.findall(path.read_text(encoding="utf-8"))
        if candidate == heading
    )


def citation_failures(citations: tuple[Citation, ...], root: Path) -> list[str]:
    resolved_root = root.resolve()
    failures: list[str] = []
    for citation in citations:
        target = (
            citation.source.resolve()
            if citation.target is None
            else resolve_target(citation.source, citation.target, resolved_root)
        )
        origin = (
            citation.source.resolve().relative_to(resolved_root).as_posix()
            + f":{citation.line}"
        )
        if target is None:
            failures.append(f"{origin}: target missing: {citation.target}")
            continue
        count = heading_matches(target, citation.heading)
        if count == 0:
            failures.append(
                f"{origin}: heading missing at {target.relative_to(resolved_root)}: {citation.heading}"
            )
        elif count > 1:
            failures.append(
                f"{origin}: heading ambiguous at {target.relative_to(resolved_root)}: {citation.heading}"
            )
    return failures


class MarkdownHeadingCitationIntegrityTests(unittest.TestCase):
    def test_every_explicit_heading_citation_resolves_exactly(self) -> None:
        citations = tuple(
            citation
            for document in repository_documents(REPOSITORY_ROOT)
            for citation in citations_in_document(document)
        )
        self.assertGreater(
            len(citations), 20, "citation parser discovered no live surface"
        )
        self.assertEqual([], citation_failures(citations, REPOSITORY_ROOT))

    def test_parser_ignores_code_examples_and_ordinary_backticks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text(
                "```markdown\n`## Missing` in [`target.md`](target.md)\n```\n"
                "ordinary `value` and `## not a citation` text\n",
                encoding="utf-8",
            )
            self.assertEqual((), citations_in_document(source))

    def test_valid_wrong_level_truncated_missing_and_ambiguous_targets_are_distinct(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.md"
            target.write_text(
                "## Exact\n\n## Full heading\n\n## Duplicate\n\n## Duplicate\n",
                encoding="utf-8",
            )
            source = root / "source.md"
            source.write_text(
                "`## Exact` in [`target.md`](target.md)\n\n"
                "`### Exact` in [`target.md`](target.md)\n\n"
                "`## Full` in [`target.md`](target.md)\n\n"
                "`## Missing` in [`missing.md`](missing.md)\n\n"
                "[`target.md`](target.md) (`## Duplicate`)\n",
                encoding="utf-8",
            )
            failures = citation_failures(citations_in_document(source), root)
            self.assertEqual(4, len(failures))
            self.assertIn("heading missing", failures[0])
            self.assertIn("### Exact", failures[0])
            self.assertIn("heading missing", failures[1])
            self.assertIn("## Full", failures[1])
            self.assertIn("target missing", failures[2])
            self.assertIn("heading ambiguous", failures[3])

    def test_heading_level_mutation_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.md"
            target.write_text("## Stable heading\n", encoding="utf-8")
            source = root / "source.md"
            source.write_text(
                "`## Stable heading` in [`target.md`](target.md)\n",
                encoding="utf-8",
            )
            citations = citations_in_document(source)
            self.assertEqual([], citation_failures(citations, root))
            target.write_text("### Stable heading\n", encoding="utf-8")
            self.assertIn("heading missing", citation_failures(citations, root)[0])


class PipelineNotesCurationTests(unittest.TestCase):
    """A moved gotcha keeps its executable example beside its rule."""

    PIPELINE_NOTES = REPOSITORY_ROOT / "docs/pipeline-notes.md"

    @staticmethod
    def bullet(text: str, opening: str) -> str:
        start = text.index(opening)
        end = text.find("\n\n- **", start + len(opening))
        return text[start : end if end != -1 else len(text)]

    def assert_test_pointer(
        self, bullet: str, relative_path: str, class_name: str, method_name: str
    ) -> None:
        pointer = f"{relative_path}::{class_name}.{method_name}"
        self.assertIn(pointer, bullet, f"missing stable pointer: {pointer}")
        tree = ast.parse((REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8"))
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        matching = [node for node in classes if node.name == class_name]
        self.assertEqual(
            1, len(matching), f"missing class: {relative_path}::{class_name}"
        )
        methods = [
            node.name for node in matching[0].body if isinstance(node, ast.FunctionDef)
        ]
        self.assertIn(
            method_name,
            methods,
            f"missing test: {relative_path}::{class_name}.{method_name}",
        )

    def test_relocated_rules_keep_their_stable_exemplars(self) -> None:
        notes = self.PIPELINE_NOTES.read_text(encoding="utf-8")
        artifact_bullet = self.bullet(
            notes,
            '- **The first three instances of "a fix that names its sites will be incomplete".**',
        )
        self.assertIn("IMPL-4 fixed the guide-name composition", artifact_bullet)
        self.assert_test_pointer(
            artifact_bullet,
            "tests/test_lineage_v4_artifact_names.py",
            "NoSkillComposesFromASourceFilenameTests",
            "test_no_skill_composes_a_name_out_of_a_source_filename",
        )

        boundary_bullet = self.bullet(
            notes, "- **A list of observed sites is not a defect boundary.**"
        )
        self.assertIn("containment direction rather than equality", boundary_bullet)
        self.assert_test_pointer(
            boundary_bullet,
            "tests/test_lineage_lean_invariants.py",
            "PlanningSourceContainmentTests",
            "test_every_case_opening_type_is_a_planning_source",
        )
        self.assert_test_pointer(
            boundary_bullet,
            "tests/test_lineage_v4_validation.py",
            "SilentRequestDefaultInventoryTests",
            "test_the_fail_open_scalar_defaults_are_covered_too",
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
