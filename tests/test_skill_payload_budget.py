"""Focused contract tests for the dynamic skill dispatch payload gate."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path

from tools.skill_payload_budget import (
    ACTIVE_ROOT_CAUSE_CASE,
    START_IMPL_KERNEL_CAP_BYTES,
    START_IMPL_KERNEL_PATH,
    analyse,
    render_json,
    render_markdown,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CHECKER = REPOSITORY_ROOT / "tools" / "skill_payload_budget.py"
POLICY_PATH = REPOSITORY_ROOT / "references" / "skill-byte-budget-exceptions.json"
START_IMPL_CONTRACT = REPOSITORY_ROOT / "start-impl" / "tools" / "execution_contract.py"
START_IMPL_BRIEF_FIXTURE = (
    REPOSITORY_ROOT / "references" / "start-impl-worker-brief-fixture.json"
)
REVIEW_AREAS = REPOSITORY_ROOT / "references" / "review-areas.md"
EXTENDED_REVIEW = REPOSITORY_ROOT / "extended-code-review" / "SKILL.md"
REDO_REVIEW = REPOSITORY_ROOT / "redo-code-review" / "SKILL.md"
FIXTURE_TODAY = date(2026, 7, 30)


class SkillPayloadBudgetTests(unittest.TestCase):
    """The checker derives present skills and refuses unsafe transition records."""

    def make_repository(
        self,
        directory: Path,
        *,
        skills: dict[str, str],
        references: dict[str, str] | None = None,
        policy: dict[str, object] | None = None,
    ) -> Path:
        """Create a minimal isolated repository fixture without named inventory."""

        root = directory / "repo"
        root.mkdir()
        references_dir = root / "references"
        references_dir.mkdir()
        for relative_path, content in (references or {}).items():
            destination = references_dir / relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8")
        docs = root / "docs"
        docs.mkdir()
        docs.joinpath("remedy.md").write_text("# Remediation\n", encoding="utf-8")
        for name, content in skills.items():
            skill_dir = root / name
            skill_dir.mkdir()
            skill_dir.joinpath("SKILL.md").write_text(content, encoding="utf-8")
        effective_policy = policy or {
            "schema_version": 1,
            "hard_cap_bytes": 88_000,
            "exceptions": [],
        }
        references_dir.joinpath("skill-byte-budget-exceptions.json").write_text(
            json.dumps(effective_policy), encoding="utf-8"
        )
        return root

    def make_start_impl_repository(
        self,
        directory: Path,
        *,
        skill_content: str,
        policy: dict[str, object] | None = None,
    ) -> Path:
        """Create a start-impl fixture with its real worker-brief compiler."""

        root = self.make_repository(
            directory,
            skills={"start-impl": skill_content},
            policy=policy,
        )
        contract_destination = root / "start-impl" / "tools" / "execution_contract.py"
        contract_destination.parent.mkdir()
        shutil.copyfile(START_IMPL_CONTRACT, contract_destination)
        shutil.copyfile(
            START_IMPL_BRIEF_FIXTURE,
            root / "references" / "start-impl-worker-brief-fixture.json",
        )
        return root

    def test_discovers_new_skills_and_profiles_direct_references_stably(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_repository(
                Path(temporary),
                skills={
                    "zeta": "Read references/shared.md.\n",
                    "alpha": "Read references/shared.md and references/other.md.\n",
                },
                references={"shared.md": "shared", "other.md": "other"},
            )

            report = analyse(root, today=FIXTURE_TODAY)

        self.assertTrue(report.passes)
        self.assertEqual(
            [profile.path for profile in report.profiles],
            ["alpha/SKILL.md", "zeta/SKILL.md"],
        )
        alpha, zeta = report.profiles
        self.assertEqual(
            alpha.reference_paths, ("references/other.md", "references/shared.md")
        )
        self.assertEqual(zeta.reference_paths, ("references/shared.md",))
        self.assertEqual(
            alpha.compiled_bytes, alpha.raw_bytes + len("other") + len("shared")
        )
        self.assertEqual(
            report.shared_payloads,
            {"references/shared.md": ("alpha/SKILL.md", "zeta/SKILL.md")},
        )

    def test_valid_transition_still_fails_the_hard_cap(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            policy = {
                "schema_version": 1,
                "hard_cap_bytes": 4,
                "exceptions": [
                    {
                        "skill": "alpha",
                        "owner": "kernel-owner",
                        "maximum_bytes": 16,
                        "expires_on": "2026-08-15",
                        "remediation": "docs/remedy.md#split",
                    }
                ],
            }
            root = self.make_repository(
                Path(temporary), skills={"alpha": "too long\n"}, policy=policy
            )

            report = analyse(root, today=FIXTURE_TODAY)

        self.assertFalse(report.passes)
        self.assertIn("alpha", report.exceptions)
        self.assertTrue(
            any("hard-cap breach: alpha/SKILL.md" in item for item in report.violations)
        )
        self.assertTrue(any("not waived" in item for item in report.violations))

    def test_transition_schema_rejects_missing_expired_and_stale_records(self) -> None:
        cases = {
            "missing-owner": {
                "skill": "alpha",
                "maximum_bytes": 16,
                "expires_on": "2026-08-15",
                "remediation": "docs/remedy.md",
            },
            "missing-expiry": {
                "skill": "alpha",
                "owner": "kernel-owner",
                "maximum_bytes": 16,
                "remediation": "docs/remedy.md",
            },
            "missing-remediation": {
                "skill": "alpha",
                "owner": "kernel-owner",
                "maximum_bytes": 16,
                "expires_on": "2026-08-15",
            },
            "expired": {
                "skill": "alpha",
                "owner": "kernel-owner",
                "maximum_bytes": 16,
                "expires_on": "2026-07-30",
                "remediation": "docs/remedy.md",
            },
            "stale-maximum": {
                "skill": "alpha",
                "owner": "kernel-owner",
                "maximum_bytes": 5,
                "expires_on": "2026-08-15",
                "remediation": "docs/remedy.md",
            },
            "permanent-transition": {
                "skill": "alpha",
                "owner": "kernel-owner",
                "maximum_bytes": 16,
                "expires_on": "2027-01-01",
                "remediation": "docs/remedy.md",
            },
        }
        expected = {
            "missing-owner": "missing required field(s): owner",
            "missing-expiry": "missing required field(s): expires_on",
            "missing-remediation": "missing required field(s): remediation",
            "expired": "expires_on is expired",
            "stale-maximum": "maximum_bytes is stale",
            "permanent-transition": "transition limit",
        }
        for name, exception in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                root = self.make_repository(
                    Path(temporary),
                    skills={"alpha": "too long\n"},
                    policy={
                        "schema_version": 1,
                        "hard_cap_bytes": 4,
                        "exceptions": [exception],
                    },
                )
                report = analyse(root, today=FIXTURE_TODAY)
                self.assertTrue(
                    any(expected[name] in item for item in report.violations),
                    report.violations,
                )

    def test_duplicate_direct_payload_fixture_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_repository(
                Path(temporary),
                skills={
                    "alpha": "Read references/first.md and references/second.md.\n"
                },
                references={"first.md": "same bytes", "second.md": "same bytes"},
            )

            report = analyse(root, today=FIXTURE_TODAY)

        self.assertFalse(report.passes)
        self.assertEqual(
            report.duplicate_payloads,
            {"alpha/SKILL.md": ("references/first.md", "references/second.md")},
        )
        self.assertTrue(
            any("duplicate compiled payloads" in item for item in report.violations)
        )

    def test_start_impl_kernel_cap_fails_after_measuring_its_real_brief(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_start_impl_repository(
                Path(temporary),
                skill_content="x" * (START_IMPL_KERNEL_CAP_BYTES + 1),
            )

            report = analyse(root, today=FIXTURE_TODAY)
            profile = next(
                item
                for item in report.profiles
                if item.path == START_IMPL_KERNEL_PATH.as_posix()
            )
            rendered_json = json.loads(render_json(report))
            rendered_markdown = render_markdown(report)

        self.assertFalse(report.passes)
        self.assertEqual(88_000, report.hard_cap_bytes)
        self.assertEqual(START_IMPL_KERNEL_CAP_BYTES + 1, profile.raw_bytes)
        self.assertLess(profile.raw_bytes, report.hard_cap_bytes)
        self.assertIsNotNone(profile.compiled_brief_bytes)
        self.assertTrue(
            any("start-impl kernel-cap breach" in item for item in report.violations),
            report.violations,
        )
        self.assertEqual(
            START_IMPL_KERNEL_CAP_BYTES,
            rendered_json["start_impl_kernel_cap_bytes"],
        )
        self.assertEqual(
            START_IMPL_KERNEL_PATH.as_posix(),
            rendered_json["start_impl_kernel_path"],
        )
        self.assertIn("**Start-impl kernel cap:**", rendered_markdown)
        self.assertIn(str(START_IMPL_KERNEL_CAP_BYTES), rendered_markdown)

    def test_start_impl_policy_exception_is_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_start_impl_repository(
                Path(temporary),
                skill_content="compact kernel\n",
                policy={
                    "schema_version": 1,
                    "hard_cap_bytes": 88_000,
                    "exceptions": [
                        {
                            "skill": "start-impl",
                            "owner": "kernel-owner",
                            "maximum_bytes": 90_000,
                            "expires_on": "2026-08-15",
                            "remediation": "docs/remedy.md#split",
                        }
                    ],
                },
            )

            report = analyse(root, today=FIXTURE_TODAY)

        self.assertFalse(report.passes)
        self.assertNotIn("start-impl", report.exceptions)
        self.assertTrue(
            any(
                "exception start-impl: overflow exceptions are forbidden" in item
                for item in report.violations
            ),
            report.violations,
        )

    def test_repository_kernel_and_compiled_brief_pass_the_ci_entry_point(self) -> None:
        result = subprocess.run(
            [
                "python3",
                str(CHECKER),
                "--root",
                str(REPOSITORY_ROOT),
                "--format",
                "markdown",
                "--today",
                FIXTURE_TODAY.isoformat(),
            ],
            text=True,
            capture_output=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("**Gate status:** PASS", result.stdout)
        self.assertIn("start-impl/SKILL.md", result.stdout)
        self.assertIn("**Start-impl kernel cap:**", result.stdout)
        self.assertIn("Compiled brief bytes", result.stdout)
        self.assertIn(ACTIVE_ROOT_CAUSE_CASE, result.stdout)


class PromptReviewIntegrationTests(unittest.TestCase):
    """Both review paths must carry the live gate rather than a prose summary."""

    def test_policy_is_machine_readable_without_a_start_impl_exception(self) -> None:
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        self.assertEqual(policy["schema_version"], 1)
        self.assertEqual([], policy["exceptions"])

    def test_full_and_delta_reviews_name_the_live_checker_and_source_case(self) -> None:
        for path in (EXTENDED_REVIEW, REDO_REVIEW):
            with self.subTest(path=path):
                content = path.read_text(encoding="utf-8")
                self.assertIn(
                    "python3 tools/skill_payload_budget.py --root . --format markdown",
                    content,
                )
                self.assertIn(ACTIVE_ROOT_CAUSE_CASE, content)
                self.assertIn("never waives", content)

    def test_all_relevant_review_areas_make_the_measurement_actionable(self) -> None:
        content = REVIEW_AREAS.read_text(encoding="utf-8")
        for area in (
            "### 16. File Size & Bloat",
            "### 18. Prompt Quality",
            "### 19. Context Management",
            "### 22. LLM Costs & Efficiency",
        ):
            start = content.index(area)
            next_heading = content.find("\n### ", start + len(area))
            section = content[start : None if next_heading < 0 else next_heading]
            self.assertIn("tools/skill_payload_budget.py", section)
