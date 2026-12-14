"""Contract tests for the root install.sh / uninstall.sh symlink guards.

Each test builds a throwaway fake repository (SKILL.md dirs plus the
`references -> ../references` contract) with symlinks to the real install.sh
and uninstall.sh, and runs them with $HOME pointed at a throwaway fixture
home — the operator's real home and skill links are never touched.

What the install fixtures pin down: a rerun after the repository moved
repairs the now dangling links (the documented remedy must actually recover),
a dangling link is replaceable even when its dead target lies inside the
current repository (a deleted skill), and a foreign symlink that still
resolves stays untouched — as does a real directory occupying a skill's slot.

What the uninstall fixtures pin down (OP-01): a rerun after the repository
moved actually removes the now-stale links instead of silently reporting
"0 skill(s) unlinked" while they linger, a foreign symlink that still
resolves is never touched (the same guarantee install.sh gives, mirrored),
and a dangling symlink whose dead target's name never matched this skill is
named and left alone rather than guessed at — the one judgment uninstall has
that install never had to make, because uninstall has no replacement link to
write back.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "install.sh"
UNINSTALL = ROOT / "uninstall.sh"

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
        (repo / "uninstall.sh").symlink_to(UNINSTALL)
        return repo

    def make_guardian_repo(self, name: str) -> tuple[Path, dict[str, str]]:
        repo = self.make_repo(name)
        tools = repo / "tools"
        tools.mkdir()
        for tool in (
            "guardian_register.py",
            "guardian_host.py",
            "codex",
            "__init__.py",
            "launch_preconditions.py",
        ):
            source = ROOT / "tools" / tool
            target = tools / tool
            shutil.copyfile(source, target)
            target.chmod(source.stat().st_mode & 0o777)
        (repo / "version.txt").write_text("1.0.0\n", encoding="utf-8")
        (repo / "references" / "finding_guard.py").write_text(
            "VALUE = 1\n", encoding="utf-8"
        )

        claude_file = self.home / ".claude.json"
        claude_file.write_text('{"projects": {}}\n', encoding="utf-8")
        codex_home = self.base / "codex-home"
        codex_home.mkdir()
        (codex_home / "config.toml").write_text("", encoding="utf-8")
        xdg_config = self.base / "xdg-config"
        config_dir = xdg_config / "plumbrule"
        config_dir.mkdir(parents=True)
        (config_dir / "config.json").write_text(
            json.dumps({"skills_root": str(repo)}), encoding="utf-8"
        )
        xdg_data = self.base / "xdg-data"
        xdg_data.mkdir()
        return repo.resolve(), {
            "XDG_CONFIG_HOME": str(xdg_config),
            "XDG_DATA_HOME": str(xdg_data),
            "CODEX_HOME": str(codex_home),
            "PLUMBRULE_PYTHON": sys.executable,
            "SKIP_CODEX": "",
        }

    def _run(
        self, script: Path, extra_env: dict[str, str] | None = None
    ) -> subprocess.CompletedProcess[str]:
        env = {
            key: value
            for key, value in os.environ.items()
            # The fixture HOME owns ~/.claude.json; the suite-wide CLAUDE_CONFIG_DIR (v137) would hide it.
            if key
            not in {
                "SKIP_CLAUDE",
                "SKIP_CODEX",
                "SKIP_ANTIGRAVITY",
                "TMUX",
                "TMUX_PANE",
                "CODEX_THREAD_ID",
                "CLAUDE_CODE_SESSION_ID",
                "CLAUDE_CONFIG_DIR",
            }
        }
        env["HOME"] = str(self.home)
        env["SKIP_CODEX"] = "1"
        # An `agy` on the host's PATH would otherwise add the Antigravity target.
        env["SKIP_ANTIGRAVITY"] = "1"
        env.update(extra_env or {})
        return subprocess.run(
            ["bash", str(script)],
            capture_output=True,
            text=True,
            check=False,
            env=env,
        )

    def python_shim(self, repo: Path, exit_code: int) -> str:
        """A PATH whose `python3` answers the import question as we choose.

        The host's own interpreter cannot decide this test: it has the
        dependency on CI and may not have it on a developer's machine, so
        reading it either way would make one of the two directions vacuous.
        """
        shim_dir = repo / f"shim-{exit_code}"
        shim_dir.mkdir()
        shim = shim_dir / "python3"
        shim.write_text(f"#!/bin/sh\nexit {exit_code}\n", encoding="utf-8")
        shim.chmod(0o755)
        return f"{shim_dir}:{os.environ.get('PATH', '')}"

    def run_install(self, repo: Path) -> subprocess.CompletedProcess[str]:
        return self._run(repo / "install.sh")

    def run_guardian_install(
        self, repo: Path, environment: dict[str, str]
    ) -> subprocess.CompletedProcess[str]:
        return self._run(repo / "install.sh", environment)

    def run_uninstall(self, repo: Path) -> subprocess.CompletedProcess[str]:
        return self._run(repo / "uninstall.sh")

    def assert_ok(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(
            result.returncode,
            0,
            f"command should succeed; stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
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

    def assert_fully_unlinked(self) -> None:
        for skill in SKILLS:
            link = self.skills_dir / skill
            self.assertFalse(
                link.is_symlink() or link.exists(),
                f"{link} should have been removed by uninstall.sh",
            )

    # --- baseline ------------------------------------------------------------

    def test_fresh_install_links_every_skill(self) -> None:
        repo = self.make_repo("repo")
        result = self.run_install(repo)
        self.assert_ok(result)
        self.assert_links_into(repo)
        self.assertIn(f"{len(SKILLS)} skill(s) linked", result.stdout)

    def test_a_python3_without_the_parser_is_warned_about_and_still_links(self) -> None:
        """Linking a skill is not the same as being able to run it.

        `finding_guard.py` gained a runtime dependency, so the documented
        install path — clone, run this script — can now leave an operator with
        skills that link cleanly and a lossless check that exits on its first
        line. The warning is the only place that gap is visible at install
        time, and it must not become a failure: writing the links is this
        script's job and it did it.
        """
        repo = self.make_repo("repo")
        result = self._run(
            repo / "install.sh", {"PATH": self.python_shim(repo, exit_code=1)}
        )
        self.assert_ok(result)
        self.assert_links_into(repo)
        self.assertIn("markdown-it-py", result.stdout)
        self.assertIn("pip install markdown-it-py", result.stdout)

    def test_a_python3_carrying_the_parser_is_not_warned_at_all(self) -> None:
        """The other direction, without which the warning could be unconditional."""
        repo = self.make_repo("repo")
        result = self._run(
            repo / "install.sh", {"PATH": self.python_shim(repo, exit_code=0)}
        )
        self.assert_ok(result)
        self.assertNotIn("markdown-it-py", result.stdout)
        self.assertNotIn("WARNING", result.stdout)

    def test_install_registers_both_roots_and_repeat_is_unchanged(self) -> None:
        repo, environment = self.make_guardian_repo("guardian-repo")

        first = self.run_guardian_install(repo, environment)

        self.assert_ok(first)
        self.assert_links_into(repo)
        claude = json.loads((self.home / ".claude.json").read_text(encoding="utf-8"))
        codex_file = Path(environment["CODEX_HOME"]) / "config.toml"
        codex = tomllib.loads(codex_file.read_text(encoding="utf-8"))
        self.assertEqual(claude["projects"][str(repo)]["hasTrustDialogAccepted"], True)
        self.assertEqual(codex["projects"][str(repo)]["trust_level"], "trusted")
        installed = Path(environment["XDG_DATA_HOME"]) / "plumbrule" / "bin"
        for name in ("guardian_host.py", "codex"):
            self.assertEqual(
                (installed / name).read_bytes(), (repo / "tools" / name).read_bytes()
            )
            self.assertEqual(stat.S_IMODE((installed / name).stat().st_mode), 0o555)

        second = self.run_guardian_install(repo, environment)

        self.assert_ok(second)
        self.assert_links_into(repo)
        lines = second.stdout.splitlines()
        self.assertEqual(lines.count(f"claude trust {repo}: unchanged"), 1)
        self.assertEqual(lines.count(f"codex trust {repo}: unchanged"), 1)

    def test_guardian_install_preserves_runtime_selection_and_only_grants_copy(
        self,
    ) -> None:
        repo, env = self.make_guardian_repo("shared-guardian")
        config = Path(env["XDG_CONFIG_HOME"]) / "plumbrule/config.json"
        preference = json.dumps(
            {"skills_root": str(repo), "guardian": {"runtime": "claude"}}
        )
        config.write_text(preference, encoding="utf-8")
        self.assert_ok(self.run_guardian_install(repo, env))
        self.assertEqual(config.read_text(encoding="utf-8"), preference)
        wrapper = Path(env["XDG_DATA_HOME"]) / "plumbrule/bin/guardian_host.py"
        rules = list(
            (Path(env["CODEX_HOME"]) / "rules").glob("plumbrule-guardian-*.rules")
        )
        self.assertEqual(len(rules), 1)
        self.assertEqual(
            rules[0].read_text().splitlines()[1:],
            [
                f'prefix_rule(pattern={json.dumps([str(wrapper), "--root", str(repo)])}, decision="allow")'
            ],
        )

    def test_skip_codex_installs_only_the_shared_bridge_for_claude(self) -> None:
        repo, environment = self.make_guardian_repo("guardian-skip-codex")
        codex_file = Path(environment["CODEX_HOME"]) / "config.toml"
        original = codex_file.read_bytes()

        result = self.run_guardian_install(repo, {**environment, "SKIP_CODEX": "1"})

        self.assert_ok(result)
        self.assert_links_into(repo)
        self.assertEqual(codex_file.read_bytes(), original)
        installed = Path(environment["XDG_DATA_HOME"]) / "plumbrule"
        wrapper = installed / "bin/guardian_host.py"
        self.assertEqual(list(wrapper.parent.iterdir()), [wrapper])
        self.assertEqual(
            wrapper.read_bytes(), (repo / "tools/guardian_host.py").read_bytes()
        )
        self.assertFalse((installed / "tools").exists())
        self.assertFalse((codex_file.parent / "rules").exists())
        before = wrapper.stat().st_mtime_ns
        self.assert_ok(
            self.run_guardian_install(repo, {**environment, "SKIP_CODEX": "1"})
        )
        self.assertEqual(wrapper.stat().st_mtime_ns, before)
        self.assertEqual(codex_file.read_bytes(), original)

    def test_failing_guardian_routine_keeps_links_and_install_exit_zero(self) -> None:
        repo, environment = self.make_guardian_repo("guardian-bad-config")
        claude_file = self.home / ".claude.json"
        claude_file.write_text("{malformed\n", encoding="utf-8")

        result = self.run_guardian_install(repo, environment)

        self.assert_ok(result)
        self.assert_links_into(repo)
        self.assertIn(f"claude trust {repo}: refused", result.stdout)
        self.assertIn(
            "Guardian registration failed; install.sh continues", result.stdout
        )

    def test_install_refreshes_stale_copy_and_preserves_unchanged_mtimes(self) -> None:
        repo, environment = self.make_guardian_repo("guardian-refresh")
        self.assert_ok(self.run_guardian_install(repo, environment))
        installed_base = Path(environment["XDG_DATA_HOME"]) / "plumbrule"
        bin_dir = installed_base / "bin"
        tools_dir = installed_base / "tools"
        wrapper = bin_dir / "guardian_host.py"
        launcher = bin_dir / "codex"
        module = tools_dir / "__init__.py"
        symlink_target = self.base / "symlink-target.py"
        symlink_target.write_bytes(b"target stays untouched\n")
        wrapper.unlink()
        wrapper.symlink_to(symlink_target)
        launcher.chmod(0o755)
        launcher.write_bytes(b"truncated launcher\n")
        module.unlink()

        repaired = self.run_guardian_install(repo, environment)

        self.assert_ok(repaired)
        expected = (
            (repo / "tools" / "guardian_host.py", wrapper),
            (repo / "tools" / "codex", launcher),
            (repo / "tools" / "__init__.py", module),
            (
                repo / "tools" / "launch_preconditions.py",
                tools_dir / "launch_preconditions.py",
            ),
        )
        for source, target in expected:
            self.assertTrue(target.is_file())
            self.assertFalse(target.is_symlink())
            self.assertEqual(target.read_bytes(), source.read_bytes())
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o555)
        self.assertEqual(symlink_target.read_bytes(), b"target stays untouched\n")
        all_installed = [
            wrapper,
            launcher,
            module,
            tools_dir / "launch_preconditions.py",
        ]
        mtimes = [path.stat().st_mtime_ns for path in all_installed]

        unchanged = self.run_guardian_install(repo, environment)

        self.assert_ok(unchanged)
        self.assertIn(f"codex wrapper {repo}: unchanged: {bin_dir}", unchanged.stdout)
        self.assertEqual([path.stat().st_mtime_ns for path in all_installed], mtimes)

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

    # --- uninstall: baseline --------------------------------------------------

    def test_fresh_uninstall_removes_every_skill(self) -> None:
        repo = self.make_repo("repo")
        self.assert_ok(self.run_install(repo))
        self.assert_links_into(repo)

        result = self.run_uninstall(repo)

        self.assert_ok(result)
        self.assert_fully_unlinked()
        self.assertIn(f"{len(SKILLS)} skill(s) unlinked", result.stdout)

    # --- uninstall: moved repository (OP-01) ----------------------------------

    def test_moved_repo_uninstall_removes_the_stale_links(self) -> None:
        old_repo = self.make_repo("repo-old-location")
        self.assert_ok(self.run_install(old_repo))
        new_repo = self.base / "repo-new-location"
        old_repo.rename(new_repo)

        result = self.run_uninstall(new_repo)

        self.assert_ok(result)
        self.assert_fully_unlinked()
        # The historical bug: every stale link fell through a prefix check
        # against the *current* $REPO_DIR and none matched, so nothing was
        # ever removed even though 18 dangling links remained in practice.
        self.assertNotIn("0 skill(s) unlinked", result.stdout)
        self.assertIn(f"{len(SKILLS)} skill(s) unlinked", result.stdout)
        # The message says what was removed and why, echoing install's own
        # wording for the same situation.
        self.assertIn("dangling", result.stdout)
        self.assertIn(str(old_repo), result.stdout)

    # --- uninstall: foreign / ambiguous content stays untouched ---------------

    def test_uninstall_leaves_foreign_resolving_symlink_untouched(self) -> None:
        repo = self.make_repo("repo")
        foreign_skill = self.base / "another-toolkit" / SKILLS[0]
        foreign_skill.mkdir(parents=True)
        (foreign_skill / "SKILL.md").write_text("# not ours\n", encoding="utf-8")
        link = self.skills_dir / SKILLS[0]
        link.symlink_to(foreign_skill)
        # install.sh itself refuses to overwrite a resolving foreign link (see
        # test_foreign_valid_symlink_stays_untouched), so this reproduces the
        # state a real operator would have: SKILLS[0] never became ours,
        # SKILLS[1] did.
        self.assert_ok(self.run_install(repo))

        result = self.run_uninstall(repo)

        self.assert_ok(result)
        self.assertTrue(link.is_symlink())
        self.assertEqual(
            Path(os.readlink(link)).resolve(),
            foreign_skill.resolve(),
            "a resolving foreign symlink must never be removed",
        )
        other = self.skills_dir / SKILLS[1]
        self.assertFalse(
            other.is_symlink() or other.exists(), f"{other} should be removed"
        )
        self.assertIn("1 skill(s) unlinked", result.stdout)

    def test_uninstall_leaves_mismatched_dangling_symlink_untouched(self) -> None:
        """The one judgment install never had to make (OP-01).

        A dangling link whose dead target's basename never matched this
        skill cannot be tied to this repo's install position the way a
        matching basename can (`ln -s "$skill" "$target"` always keeps the
        two basenames equal) — so it is named and left alone rather than
        removed on a guess.
        """
        repo = self.make_repo("repo")
        self.assert_ok(self.run_install(repo))
        dead_target = self.base / "another-toolkit" / "unrelated-name"
        link = self.skills_dir / SKILLS[0]
        link.unlink()
        link.symlink_to(dead_target)  # never created -> dangling, name mismatch

        result = self.run_uninstall(repo)

        self.assert_ok(result)
        self.assertTrue(link.is_symlink(), f"{link} should be left in place")
        self.assertFalse(link.exists(), "its dead target was never recreated")
        self.assertEqual(Path(os.readlink(link)).resolve(), dead_target.resolve())
        # Deliberately not asserting on the "skip: ..." message text here: the
        # pre-fix script reached the same untouched end state through plain
        # silence (nothing matched the old prefix-only check either), so this
        # test pins the invariant itself rather than the new wording, keeping
        # the revert check narrowed to the one test that exercises genuinely
        # new behaviour (test_moved_repo_uninstall_removes_the_stale_links).
        other = self.skills_dir / SKILLS[1]
        self.assertFalse(
            other.is_symlink() or other.exists(), f"{other} should be removed"
        )
        self.assertIn("1 skill(s) unlinked", result.stdout)


class AntigravityInstallTests(unittest.TestCase):
    """The Antigravity target: `~/.gemini/config/skills`, only when agy is installed.

    Every run uses the fixture HOME, so the real `~/.gemini` is never touched,
    and a PATH with no `agy` on it unless a test plants a fake one. The fixture
    helpers are the parent class's own functions, borrowed rather than
    inherited so its tests are not collected a second time.
    """

    setUpClass = InstallContractTests.setUpClass
    setUp = InstallContractTests.setUp
    make_repo = InstallContractTests.make_repo
    _run = InstallContractTests._run
    assert_ok = InstallContractTests.assert_ok

    def agy_path(self, *, with_agy: bool) -> str:
        """The host PATH minus every directory carrying an `agy`, plus a fake one."""

        kept = [
            entry
            for entry in os.environ.get("PATH", "").split(os.pathsep)
            if entry and not (Path(entry) / "agy").exists()
        ]
        if with_agy:
            fake = self.base / "agy-bin"
            fake.mkdir(exist_ok=True)
            agy = fake / "agy"
            agy.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            agy.chmod(0o755)
            kept.insert(0, str(fake))
        return os.pathsep.join(kept)

    def run_agy(
        self, script: Path, *, with_agy: bool
    ) -> subprocess.CompletedProcess[str]:
        return self._run(
            script,
            {
                "SKIP_ANTIGRAVITY": "",
                "SKIP_CLAUDE": "1",
                "PATH": self.agy_path(with_agy=with_agy),
            },
        )

    @property
    def agy_skills(self) -> Path:
        return self.home / ".gemini" / "config" / "skills"

    def assert_agy_links_into(self, repo: Path) -> None:
        for skill in SKILLS:
            link = self.agy_skills / skill
            self.assertTrue(link.is_symlink(), f"{link} should be a symlink")
            self.assertEqual(
                Path(os.readlink(link)).resolve(), (repo / skill).resolve()
            )
            self.assertEqual(
                (link / "references" / "shared.md").read_bytes(),
                b"shared reference\n",
            )

    def test_an_existing_gemini_config_links_every_skill_idempotently(self) -> None:
        repo = self.make_repo("repo")
        (self.home / ".gemini" / "config").mkdir(parents=True)

        first = self.run_agy(repo / "install.sh", with_agy=False)
        second = self.run_agy(repo / "install.sh", with_agy=False)

        self.assert_ok(first)
        self.assert_ok(second)
        self.assert_agy_links_into(repo)
        self.assertIn(f"→ {self.agy_skills}", first.stdout)
        self.assertIn(f"{len(SKILLS)} skill(s) linked", second.stdout)
        self.assertNotIn("skip:", second.stdout)

    def test_agy_on_path_creates_the_target(self) -> None:
        repo = self.make_repo("repo")

        result = self.run_agy(repo / "install.sh", with_agy=True)

        self.assert_ok(result)
        self.assert_agy_links_into(repo)

    def test_no_agy_and_no_gemini_config_leaves_gemini_absent(self) -> None:
        repo = self.make_repo("repo")

        result = self.run_agy(repo / "install.sh", with_agy=False)

        self.assert_ok(result)
        self.assertFalse((self.home / ".gemini").exists())
        self.assertIn("Done. 0 link(s) across 0 agent(s).", result.stdout)

    def test_a_non_symlink_in_a_skill_slot_is_refused_not_overwritten(self) -> None:
        repo = self.make_repo("repo")
        self.agy_skills.mkdir(parents=True)
        occupied_file = self.agy_skills / SKILLS[0]
        occupied_file.write_text("operator's own file\n", encoding="utf-8")
        occupied_dir = self.agy_skills / SKILLS[1]
        occupied_dir.mkdir()

        result = self.run_agy(repo / "install.sh", with_agy=False)

        self.assert_ok(result)
        self.assertEqual(occupied_file.read_bytes(), b"operator's own file\n")
        self.assertFalse(occupied_dir.is_symlink())
        self.assertIn(f"skip: {SKILLS[0]} (non-symlink file exists", result.stdout)
        self.assertIn(f"skip: {SKILLS[1]} (non-symlink directory exists", result.stdout)

    def test_uninstall_removes_the_agy_links(self) -> None:
        repo = self.make_repo("repo")
        self.assert_ok(self.run_agy(repo / "install.sh", with_agy=True))

        result = self.run_agy(repo / "uninstall.sh", with_agy=False)

        self.assert_ok(result)
        for skill in SKILLS:
            self.assertFalse((self.agy_skills / skill).is_symlink())
        self.assertIn(f"{len(SKILLS)} skill(s) unlinked", result.stdout)


if __name__ == "__main__":
    unittest.main()
