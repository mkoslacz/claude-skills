"""Writer resolution and legacy-reader coverage for lifecycle artifact roots."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.gate_scope import (
    E2E_LEVEL,
    PROSE_CONTRACT_SUBJECT,
    UNIT_LEVEL,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
    gate_scope_load_tests,
    test_level,
)

load_tests = gate_scope_load_tests()

ROOT = Path(__file__).resolve().parents[1]
ROOTS_REFERENCE = ROOT / "references" / "artifact-roots.md"
SKILL_PATHS = (ROOT / "impl-guide" / "SKILL.md", ROOT / "operator-brief" / "SKILL.md")
LEGACY_REPORT = """# Review

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | medium | legacy artifact remains readable |

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `committed`
- Next: `none`
"""


def declared_directories() -> dict[str, tuple[str, str, str]]:
    """Read the writer table rather than restating its destination values."""
    rows = re.findall(
        r"^\| (new|legacy) \| `([^`]+)` \| `([^`]+)` \| `([^`]+)` \|$",
        ROOTS_REFERENCE.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    return {layout: (root, audits, guides) for layout, root, audits, guides in rows}


def declared_policy() -> dict[str, str]:
    """Read each repository-state decision from the writer authority."""
    rows = re.findall(
        r"^\| (none|new root only|legacy root only|both roots) \| `(new|legacy)` \|$",
        ROOTS_REFERENCE.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    return dict(rows)


@gate_scope(WHOLE_TREE_SCOPE)
class ArtifactRootWriterContractTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(UNIT_LEVEL)
    def test_declared_resolution_covers_new_legacy_and_mixed_repositories(self) -> None:
        self.assertEqual(
            (declared_directories(), declared_policy()),
            (
                {
                    "new": (
                        "docs/plumbrule/",
                        "docs/plumbrule/audits/",
                        "docs/plumbrule/impl-guides/",
                    ),
                    "legacy": ("docs/", "docs/audits/", "docs/impl-guides/"),
                },
                {
                    "none": "new",
                    "new root only": "new",
                    "legacy root only": "legacy",
                    "both roots": "legacy",
                },
            ),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(UNIT_LEVEL)
    def test_both_initial_writers_resolve_before_allocating_new_paths(self) -> None:
        required_outputs = {
            "impl-guide/SKILL.md": (
                "{audit-directory}/operator-findings-YYYYMMDD-HHMM.md",
                "{audit-directory}/operator-decisions-YYYYMMDD-HHMM.md",
                "Create the resolved implementation-guide directory",
                "substitute every legacy-form save template below",
            ),
            "operator-brief/SKILL.md": (
                "{audit-directory}/operator-findings-YYYYMMDD-HHMM-{short-scope}.md",
                "must be replaced with the resolved directory before saving",
            ),
        }
        allowed_legacy_example_lines = {
            "impl-guide/SKILL.md": (
                "docs/audits/code-review-report-v3.md. Optional execution hint `--runtime-profile",
                "- `docs/audits/code-review-report-v3.md`",
                "- `docs/audits/product-review-report-v1.md`",
                "with a trailing slash (`docs/audits/`), never a `YYYYMMDD-HHMM` or `NN-NN` placeholder run no writer",
                "that same trailing slash directory boundary (`docs/audits/`), never the `YYYYMMDD-HHMM` placeholder",
            ),
            "operator-brief/SKILL.md": (
                "competitor's document and an existing artifact in `docs/audits/` are all content you did not",
                "| `docs/audits/operator-findings-YYYYMMDD-HHMM-{short-scope}.md#OP-01` | {observable} | `{executable command}` | {baseline value} |",
                "- Next: `/impl-guide docs/audits/operator-findings-YYYYMMDD-HHMM-{short-scope}.md {floor}{PROFILE} --goal`",
            ),
        }
        defects: list[str] = []
        for path in SKILL_PATHS:
            relative = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            reference_at = text.find("references/artifact-roots.md")
            allocation_at = min(
                position
                for token in ("before allocating", "Before allocating", "Promote only")
                if (position := text.find(token)) >= 0
            )
            if reference_at < 0 or reference_at > allocation_at:
                defects.append(f"{relative} does not resolve roots before allocation")
            resolution = text[reference_at : reference_at + 600].lower()
            defects.extend(
                f"{relative} omits {token!r} from root resolution"
                for token in ("resolve", "once", "preserve existing source")
                if token not in resolution
            )
            defects.extend(
                f"{relative} omits resolved output {token!r}"
                for token in required_outputs[relative]
                if token not in text
            )
            legacy_lines = tuple(
                line.strip() for line in text.splitlines() if "docs/audits/" in line
            )
            if legacy_lines != allowed_legacy_example_lines[relative]:
                defects.append(
                    f"{relative} carries a legacy save instruction or changed "
                    f"compatibility examples: {legacy_lines!r}"
                )

        self.assertEqual(defects, [])

    @test_level(E2E_LEVEL)
    def test_lossless_check_accepts_a_committed_legacy_root_tree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            report = repository / "docs" / "audits" / "review.md"
            report.parent.mkdir(parents=True)
            report.write_text(LEGACY_REPORT, encoding="utf-8")
            for command in (
                ("git", "init", "-q"),
                ("git", "config", "user.email", "artifact-roots@example.invalid"),
                ("git", "config", "user.name", "Artifact Roots Test"),
                ("git", "add", "docs/audits/review.md"),
                ("git", "commit", "-qm", "legacy artifact"),
            ):
                subprocess.run(
                    command, cwd=repository, check=True, capture_output=True, text=True
                )
            checked = subprocess.run(
                (
                    sys.executable,
                    str(ROOT / "references" / "finding_guard.py"),
                    "check",
                    "--root",
                    str(repository),
                    "--base",
                    "HEAD",
                ),
                cwd=repository,
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(
            (checked.returncode, checked.stdout, checked.stderr),
            (
                0,
                "finding guard: ok (1 findings, 0 cards, 1 open); "
                "1 artifacts in scope, 1 Git-visible, 0 changed since the base\n",
                "",
            ),
        )


if __name__ == "__main__":
    unittest.main()
