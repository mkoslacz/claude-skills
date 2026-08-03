"""Contract tests for the root install.sh symlink guards.

Each test builds a throwaway fake repository (SKILL.md dirs plus the
`references -> ../references` contract) with a symlink to the real install.sh,
and runs it with $HOME pointed at a throwaway fixture home — the operator's
real home and skill links are never touched.

What the fixtures pin down: a rerun after the repository moved repairs the now
dangling links (the documented remedy must actually recover), a dangling link
is replaceable even when its dead target lies inside the current repository (a
deleted skill), and a foreign symlink that still resolves stays untouched — as
does a real directory occupying a skill's slot.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "install.sh"

SKILLS = ("alpha-skill", "beta-skill")


class InstallContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("bash") is None:
            raise unittest.SkipTest("install.sh needs bash")

    def setUp(self) -> None:
        base = tempfile.TemporaryDirectory()
        self.addCleanup(base.cleanup)
        self.base = Path(base.name)
        self.home = self.base / "home"
        self.skills_dir = self.home / ".claude" / "skills"
        self.skills_dir.mkdir(parents=True)

    def make_repo(self, name: str) -> Path:
        """A minimal repository install.sh accepts: skills + references links."""
        repo = self.base / name
        repo.mkdir()
        shared = repo / "references"
        shared.mkdir()
        (shared / "shared.md").write_text("shared reference\n", encoding="utf-8")
        for skill in SKILLS:
            skill_dir = repo / skill
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(f"# {skill}\n", encoding="utf-8")
            (skill_dir / "references").symlink_to(Path("..") / "references")
        # A symlink, not a copy: the fake repo always runs the real script.
        (repo / "install.sh").symlink_to(INSTALL)
        return repo

    def run_install(self, repo: Path) -> subprocess.CompletedProcess[str]:
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in {"SKIP_CLAUDE", "SKIP_CODEX"}
        }
        env["HOME"] = str(self.home)
        env["SKIP_CODEX"] = "1"
        return subprocess.run(
            ["bash", str(repo / "install.sh")],
            capture_output=True,
            text=True,
            check=False,
            env=env,
        )

    def assert_ok(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(
            result.returncode,
            0,
            f"install should succeed; stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )

    def assert_links_into(self, repo: Path) -> None:
        for skill in SKILLS:
            link = self.skills_dir / skill
            self.assertTrue(link.is_symlink(), f"{link} should be a symlink")
            self.assertEqual(
                Path(os.readlink(link)).resolve(),
                (repo / skill).resolve(),
                f"{skill} should resolve into {repo}",
            )

    # --- baseline ------------------------------------------------------------

    def test_fresh_install_links_every_skill(self) -> None:
        repo = self.make_repo("repo")
        result = self.run_install(repo)
        self.assert_ok(result)
        self.assert_links_into(repo)
        self.assertIn(f"{len(SKILLS)} skill(s) linked", result.stdout)

    def test_rerun_relinks_own_symlinks(self) -> None:
        repo = self.make_repo("repo")
        self.assert_ok(self.run_install(repo))
        result = self.run_install(repo)
        self.assert_ok(result)
        self.assertIn("re-linking own symlink", result.stdout)
        self.assert_links_into(repo)

    # --- moved repository (CR-21) --------------------------------------------

    def test_moved_repo_rerun_repairs_the_dangling_links(self) -> None:
        old_repo = self.make_repo("repo-old-location")
        self.assert_ok(self.run_install(old_repo))
        new_repo = self.base / "repo-new-location"
        old_repo.rename(new_repo)

        result = self.run_install(new_repo)

        self.assert_ok(result)
        self.assert_links_into(new_repo)
        # The message says what was replaced and why.
        self.assertIn("dangling", result.stdout)
        self.assertIn(str(old_repo), result.stdout)

    def test_dangling_link_into_the_current_repo_is_replaced(self) -> None:
        repo = self.make_repo("repo")
        # A leftover of a since-deleted skill: dead target inside the repo.
        (self.skills_dir / SKILLS[0]).symlink_to(repo / "removed-skill")

        result = self.run_install(repo)

        self.assert_ok(result)
        self.assert_links_into(repo)
        self.assertIn("dangling", result.stdout)

    # --- foreign content stays untouched ---------------------------------------

    def test_foreign_valid_symlink_stays_untouched(self) -> None:
        repo = self.make_repo("repo")
        foreign_skill = self.base / "another-toolkit" / SKILLS[0]
        foreign_skill.mkdir(parents=True)
        (foreign_skill / "SKILL.md").write_text("# not ours\n", encoding="utf-8")
        link = self.skills_dir / SKILLS[0]
        link.symlink_to(foreign_skill)

        result = self.run_install(repo)

        self.assert_ok(result)
        self.assertIn("belongs to another location", result.stdout)
        self.assertEqual(
            Path(os.readlink(link)).resolve(),
            foreign_skill.resolve(),
            "a resolving foreign symlink must never be replaced",
        )
        # The other skill still installs normally.
        other = self.skills_dir / SKILLS[1]
        self.assertEqual(
            Path(os.readlink(other)).resolve(), (repo / SKILLS[1]).resolve()
        )

    def test_existing_real_directory_is_left_alone(self) -> None:
        repo = self.make_repo("repo")
        occupied = self.skills_dir / SKILLS[0]
        occupied.mkdir()
        marker = occupied / "user-file.txt"
        marker.write_text("mine\n", encoding="utf-8")

        result = self.run_install(repo)

        self.assert_ok(result)
        self.assertIn("non-symlink directory exists", result.stdout)
        self.assertFalse(occupied.is_symlink())
        self.assertEqual(marker.read_text(encoding="utf-8"), "mine\n")


if __name__ == "__main__":
    unittest.main()
