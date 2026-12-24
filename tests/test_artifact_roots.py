"""Writer resolution and legacy-reader coverage for lifecycle artifact roots."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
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
LEGACY_DIRECTORY_LITERAL = re.compile(
    r"docs/(?:audits|impl-guides)(?=/|[\s`'\"),;:\]}]|\.(?=\s|$)|$)"
)
FENCE_MARKER = re.compile(r"^\s*(`{3,}|~{3,})")
WRITER_OUTPUTS = {
    "conversion-review/SKILL.md": (
        "{audit-directory}/conversion-review-report-v{N}.md",
    ),
    "extended-code-review/SKILL.md": ("{audit-directory}/code-review-report-v{N}.md",),
    "impl-guide/SKILL.md": (
        "{audit-directory}/operator-findings-YYYYMMDD-HHMM.md",
        "{audit-directory}/operator-decisions-YYYYMMDD-HHMM.md",
        "Create the resolved implementation-guide directory",
        "substitute every legacy-form save template below",
    ),
    "impl-verify/SKILL.md": (
        "{implementation-guide-directory}/{scope-stem}-verify-report-YYYYMMDD-HHMM.md",
    ),
    "ingest-learnings/SKILL.md": (
        "{audit-directory}/operator-findings-YYYYMMDD-HHMM-{short-scope}.md",
    ),
    "latest-changes-review/SKILL.md": (
        "{audit-directory}/latest-changes-review-YYYYMMDD-HHMM.md",
    ),
    "legal-review/SKILL.md": ("{audit-directory}/legal-review-report-v{N}.md",),
    "merge-reviews/SKILL.md": ("{audit-directory}/merged-review-v{N}.md",),
    "open-threads/SKILL.md": ("{audit-directory}/open-threads-YYYYMMDD-HHMM.md",),
    "operator-brief/SKILL.md": (
        "{audit-directory}/operator-findings-YYYYMMDD-HHMM-{short-scope}.md",
        "must be replaced with the resolved directory before saving",
    ),
    "outcome-review/SKILL.md": (
        "{audit-directory}/outcome-review-{source-report-name}-YYYYMMDD-HHMM.md",
    ),
    "pragmatic-review/SKILL.md": ("{audit-directory}/pragmatic-review-report-v{N}.md",),
    "product-review/SKILL.md": ("{audit-directory}/product-review-report-v{N}.md",),
    "redo-code-review/SKILL.md": ("{audit-directory}/code-review-report-v{N+1}.md",),
    "review-cycle/SKILL.md": (
        "{audit-directory}/operator-findings-YYYYMMDD-HHMM-{short-scope}.md",
        "{implementation-guide-directory}/review-cycle-{pipeline}-YYYYMMDD-HHMM.md",
        "{implementation-guide-directory}/{this plan's own filename stem}-ledger-YYYYMMDD-HHMM.md",
    ),
    "start-impl/SKILL.md": (
        "{implementation-guide-directory}/{scope-stem}-impl-report-YYYYMMDD-HHMM.md",
    ),
    "tests-review/SKILL.md": ("{audit-directory}/tests-review-report-v{N}.md",),
    "ux-review/SKILL.md": ("{audit-directory}/ux-review-report-v{N}.md",),
    "vault-review/SKILL.md": (
        "{bot-workspace}/{audit-directory}/vault-review-report-v{N}.md",
    ),
}
NON_WRITER_SKILLS = {
    "add-to-cycle/SKILL.md",
    "brain-memory/SKILL.md",
    "guide-me/SKILL.md",
    "handover/SKILL.md",
    "kickstart/SKILL.md",
    "learn-project/SKILL.md",
    "memory-curate/SKILL.md",
    "progress-status/SKILL.md",
    "pr-export/SKILL.md",
    "session-learnings/SKILL.md",
    "session-wrap-up/SKILL.md",
    "toolkit-help/SKILL.md",
    "toolkit-repair/SKILL.md",
}
# Exact fingerprints of the reviewed examples, schemas, compatibility templates, and
# dated history that intentionally retain legacy-form paths. Count plus digest makes
# every retained line part of the contract without duplicating long templates here.
EXPECTED_LEGACY_EXAMPLE_FINGERPRINTS = {
    "conversion-review/SKILL.md": (
        2,
        "aadd05b5619cf7748db4ae2d81fba6e6a7f00a72b1cb6991e9899bd8bedf5bdb",
    ),
    "extended-code-review/SKILL.md": (
        4,
        "92172ddae6b669badf514a092d84cef46bca00695878c5bc42654052548e34af",
    ),
    "impl-guide/SKILL.md": (
        5,
        "d2d66de4447b784be4e5a3a0aa7e3078ba8f69922e7164c9f14b043bfd2e1a08",
    ),
    "impl-verify/SKILL.md": (
        5,
        "c40df53f7f427cbbd3f28264c01d0126444ecc18080d74ce42361b6cf511f4d9",
    ),
    "ingest-learnings/SKILL.md": (
        5,
        "4ee08749cf83c0e2e2cc49bd296a9e8edc594e4d33713a8038f6cfa523312ce7",
    ),
    "latest-changes-review/SKILL.md": (
        4,
        "89235bcf1b713ed72ac4e1728cc5a8635e6f5afeba1920713bcaf5b0316091c3",
    ),
    "legal-review/SKILL.md": (
        2,
        "dbb9d2b5bc49d5aaba078a2105c3f7ef68241de0f2d786b16de406610aed185b",
    ),
    "merge-reviews/SKILL.md": (
        3,
        "42438b909fa132cff804b0e0c17f4d85b03532e93bea23d500d6972304d53bfa",
    ),
    "open-threads/SKILL.md": (
        2,
        "ea833951bff855dcd59ab60559d940ec5048c0987428947ef7df94b575fd6292",
    ),
    "operator-brief/SKILL.md": (
        3,
        "2f39d392fda192dd8639b31728c42b20c708bf18ccb032e671012d285e7e644b",
    ),
    "outcome-review/SKILL.md": (
        18,
        "c138ab4c0b1e71f760e2ce7cc459a7f92cecc2efee8864f5a9bd55c7dbbc7107",
    ),
    "pragmatic-review/SKILL.md": (
        5,
        "96cb6b2170e69fadd233a7bbf3af7f72c8491a226539a541f3360cf0734a4e3c",
    ),
    "product-review/SKILL.md": (
        3,
        "ecca4b7f3dee22e3f90713c6f7e84568ac8efdece300ea1481956f25f7788a73",
    ),
    "redo-code-review/SKILL.md": (
        2,
        "52eb31390e7eda2b9817b3884803f7f9b75b5692bd32ea09cf3410d06afc659c",
    ),
    "review-cycle/SKILL.md": (
        6,
        "6e357f70bc3c8aec91794cb2f07a2f35a203862b77febf88e9f7dcb04958ac56",
    ),
    "session-wrap-up/SKILL.md": (
        2,
        "0198ef8d8eb98012b1cbe767de3c533aeb8b16d03c0fa9f94fc3b2f5d611c3b4",
    ),
    "start-impl/SKILL.md": (
        7,
        "047ef8ca4eac0891d5765af53b8ec47609480942e0521546691e8d66bbfe1944",
    ),
    "tests-review/SKILL.md": (
        4,
        "c452461b25c27325e425e46f417f0bf7797b4d95613526461b7c1fea9c509cd3",
    ),
    "toolkit-repair/SKILL.md": (
        8,
        "3b7a893039cb83cf898de85b80d688936988cafdd0bd7b014b7a9189aee6bc3f",
    ),
    "ux-review/SKILL.md": (
        2,
        "844b6d77d63f632c346b20b5da3fdb2d7bb7c2a657e6776f9c85d63f836e0ff7",
    ),
    "vault-review/SKILL.md": (
        4,
        "f613e7df5a86b2f165830fab23685c2448cb135b30390fad401a964ef12430c7",
    ),
}


def legacy_literal_records(text: str) -> tuple[str, ...]:
    """Bind every legacy literal to its raw Markdown and immediate context."""

    lines = text.splitlines()
    records: list[str] = []
    fence_character: str | None = None
    fence_length = 0

    def neighbouring_nonblank(index: int, direction: int) -> str:
        index += direction
        while 0 <= index < len(lines):
            if lines[index].strip():
                return lines[index]
            index += direction
        return ""

    for index, line in enumerate(lines):
        marker_match = FENCE_MARKER.match(line)
        if marker_match:
            marker = marker_match.group(1)
            if fence_character is None:
                fence_character = marker[0]
                fence_length = len(marker)
            elif marker[0] == fence_character and len(marker) >= fence_length:
                fence_character = None
                fence_length = 0
            continue
        if not LEGACY_DIRECTORY_LITERAL.search(line):
            continue
        records.append(
            "\0".join(
                (
                    "fenced" if fence_character is not None else "prose",
                    neighbouring_nonblank(index, -1),
                    line,
                    neighbouring_nonblank(index, 1),
                )
            )
        )
    return tuple(records)


REPORT_TEMPLATE = """# Review

## Findings
| ID | Severity | Problem |
|---|---|---|
| {finding_id} | medium | {problem} |

## Handoff
- Source: `operator request`
- Scope: `{finding_id}`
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
    def test_all_lifecycle_writers_resolve_before_allocating_new_paths(self) -> None:
        defects: list[str] = []
        all_skills = {
            path.relative_to(ROOT).as_posix() for path in ROOT.glob("*/SKILL.md")
        }
        classified_skills = set(WRITER_OUTPUTS) | NON_WRITER_SKILLS
        if classified_skills != all_skills:
            defects.append(
                "writer/non-writer inventory differs from installed skills: "
                f"classified={sorted(classified_skills)!r}, installed={sorted(all_skills)!r}"
            )
        overlap = set(WRITER_OUTPUTS) & NON_WRITER_SKILLS
        if overlap:
            defects.append(
                f"skills classified as both writer and non-writer: {sorted(overlap)!r}"
            )
        resolving_skills = {
            path.relative_to(ROOT).as_posix()
            for path in ROOT.glob("*/SKILL.md")
            if "references/artifact-roots.md" in path.read_text(encoding="utf-8")
        }
        if resolving_skills != set(WRITER_OUTPUTS):
            defects.append(
                "writer inventory differs from root resolvers: "
                f"{sorted(resolving_skills)!r}"
            )
        for relative, required_outputs in WRITER_OUTPUTS.items():
            path = ROOT / relative
            text = path.read_text(encoding="utf-8")
            reference_at = text.find("references/artifact-roots.md")
            if text.count("references/artifact-roots.md") != 1:
                defects.append(
                    f"{relative} does not cite the writer authority exactly once"
                )
            first_output_at = min(
                (
                    text.find(token)
                    for token in required_outputs
                    if text.find(token) >= 0
                ),
                default=-1,
            )
            if (
                reference_at < 0
                or first_output_at < 0
                or reference_at > first_output_at
            ):
                defects.append(f"{relative} does not resolve roots before allocation")
            resolution = " ".join(
                text[reference_at : reference_at + 750].lower().split()
            )
            defects.extend(
                f"{relative} omits {token!r} from root resolution"
                for token in ("resolve", "once", "preserve existing source")
                if token not in resolution
            )
            defects.extend(
                f"{relative} omits resolved output {token!r}"
                for token in required_outputs
                if token not in text
            )
            if relative not in {"impl-guide/SKILL.md", "operator-brief/SKILL.md"}:
                substitution_rules = (
                    "legacy-form paths inside fenced templates are compatibility "
                    "examples; replace their new-output occurrences with that resolved "
                    "directory before saving.",
                    "legacy-form paths inside fenced templates are compatibility "
                    "examples; replace their new-output occurrences with those resolved "
                    "directories before saving.",
                )
                if not any(rule in resolution for rule in substitution_rules):
                    defects.append(
                        f"{relative} omits an affirmative compatibility substitution rule"
                    )

        for relative in sorted(all_skills):
            text = (ROOT / relative).read_text(encoding="utf-8")
            legacy_records = legacy_literal_records(text)
            observed_fingerprint = (
                (
                    len(legacy_records),
                    sha256("\x1e".join(legacy_records).encode()).hexdigest(),
                )
                if legacy_records
                else None
            )
            expected_fingerprint = EXPECTED_LEGACY_EXAMPLE_FINGERPRINTS.get(relative)
            if observed_fingerprint != expected_fingerprint:
                defects.append(
                    f"{relative} legacy examples differ: "
                    f"{observed_fingerprint!r} != {expected_fingerprint!r}"
                )

        self.assertEqual(defects, [])

    @test_level(E2E_LEVEL)
    def test_lossless_check_accepts_all_repository_shapes_without_moving_artifacts(
        self,
    ) -> None:
        shapes = {
            "legacy only": (("docs/audits/legacy.md", "CR-01"),),
            "new only": (("docs/plumbrule/audits/new.md", "CR-02"),),
            "both roots": (
                ("docs/audits/legacy.md", "CR-01"),
                ("docs/plumbrule/audits/new.md", "CR-02"),
            ),
        }
        defects: list[str] = []
        for shape, artifacts in shapes.items():
            with self.subTest(shape=shape), tempfile.TemporaryDirectory() as directory:
                repository = Path(directory)
                for relative, finding_id in artifacts:
                    report = repository / relative
                    report.parent.mkdir(parents=True, exist_ok=True)
                    report.write_text(
                        REPORT_TEMPLATE.format(
                            finding_id=finding_id,
                            problem=f"{shape} artifact remains readable",
                        ),
                        encoding="utf-8",
                    )
                for command in (
                    ("git", "init", "-q"),
                    ("git", "config", "user.email", "artifact-roots@example.invalid"),
                    ("git", "config", "user.name", "Artifact Roots Test"),
                    ("git", "add", "docs"),
                    ("git", "commit", "-qm", f"{shape} artifacts"),
                ):
                    subprocess.run(
                        command,
                        cwd=repository,
                        check=True,
                        capture_output=True,
                        text=True,
                    )
                before = {
                    path.relative_to(repository).as_posix(): path.read_bytes()
                    for path in (repository / "docs").rglob("*.md")
                }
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
                after = {
                    path.relative_to(repository).as_posix(): path.read_bytes()
                    for path in (repository / "docs").rglob("*.md")
                }
                count = len(artifacts)
                expected_stdout = (
                    f"finding guard: ok ({count} findings, 0 cards, {count} open); "
                    f"{count} artifacts in scope, {count} Git-visible, "
                    "0 changed since the base\n"
                )
                observed = (checked.returncode, checked.stdout, checked.stderr, after)
                expected = (0, expected_stdout, "", before)
                if observed != expected:
                    defects.append(f"{shape}: {observed!r} != {expected!r}")

        self.assertEqual(defects, [])


if __name__ == "__main__":
    unittest.main()
