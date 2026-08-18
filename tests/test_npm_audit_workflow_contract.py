"""Pin the dependency-audit evidence gate into the executable CI workflow."""

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path, PurePosixPath

import yaml


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = REPOSITORY_ROOT / ".github" / "workflows" / "tests.yml"
DEPENDABOT = REPOSITORY_ROOT / ".github" / "dependabot.yml"

# CR-23: one `- package-ecosystem:` list item, greedily through to the next one (or
# end of file) — used to sweep "drop any one entry" rather than a single hardcoded one.
DEPENDABOT_UPDATE_ENTRY = re.compile(
    r"^  - package-ecosystem:.*?(?=^  - package-ecosystem:|\Z)",
    re.MULTILINE | re.DOTALL,
)


def tracked_repository_paths() -> list[str]:
    """Every Git-tracked path, NUL-safe (CLAUDE.md's documented reason: line-splitting
    mangles a path with a space or a non-ASCII character), or `[]` outside a work tree.
    """
    listed = subprocess.run(
        ["git", "-C", str(REPOSITORY_ROOT), "ls-files", "-z"],
        check=False,
        capture_output=True,
        text=True,
    )
    if listed.returncode:
        return []
    return [record for record in listed.stdout.split("\0") if record]


def manifest_directory(path: str) -> str:
    parent = PurePosixPath(path).parent
    return "/" if str(parent) == "." else f"/{parent}"


def derive_dependency_ecosystems(paths: list[str]) -> set[tuple[str, str]]:
    """{(ecosystem, directory)} Dependabot must cover, derived from the tracked tree —
    not a hand-written list (CR-23): `npm` for each directory holding a tracked
    `package.json`, `pip` for each directory holding a tracked `pyproject.toml`, and
    `github-actions` for the repository root every `.github/workflows` tree carries.
    """
    ecosystems = {
        ("npm", manifest_directory(path))
        for path in paths
        if path.endswith("package.json")
    }
    ecosystems |= {
        ("pip", manifest_directory(path))
        for path in paths
        if path.endswith("pyproject.toml")
    }
    ecosystems.add(("github-actions", "/"))
    return ecosystems


class NpmAuditWorkflowContractTests(unittest.TestCase):
    """Keep policy decision, evidence retention, and upload ordering coupled."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def step(self, workflow: str, name: str, following_name: str) -> str:
        start = workflow.index(f"      - name: {name}")
        end = workflow.index(f"      - name: {following_name}", start)
        return workflow[start:end]

    def assert_capture_contract(self, workflow: str) -> None:
        self.assertNotIn("|| true", workflow)
        self.assertNotIn("continue-on-error", workflow)
        capture_step = self.step(
            workflow, "Capture npm audit JSON evidence", "Enforce npm audit policy"
        )
        self.assertIn("working-directory: design-prototype/tools", capture_step)
        self.assertIn(
            "NPM_AUDIT_RAW: ${{ runner.temp }}/design-prototype-npm-audit.raw.json",
            capture_step,
        )
        self.assertIn(
            "NPM_AUDIT_STDERR: ${{ runner.temp }}/design-prototype-npm-audit.stderr.log",
            capture_step,
        )
        self.assertIn(
            "NPM_AUDIT_STATUS: ${{ runner.temp }}/design-prototype-npm-audit.status",
            capture_step,
        )
        for command in (
            "          set +e",
            '          npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"',
            "          npm_audit_status=$?",
            "          set -e",
            '          printf \'%d\\n\' "$npm_audit_status" > "$NPM_AUDIT_STATUS"',
        ):
            self.assertIn(command, capture_step)
        disable_errexit = capture_step.index("          set +e")
        audit = capture_step.index(
            '          npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"'
        )
        retain_status = capture_step.index("          npm_audit_status=$?")
        enable_errexit = capture_step.index("          set -e")
        canonical_status = capture_step.index(
            '          printf \'%d\\n\' "$npm_audit_status" > "$NPM_AUDIT_STATUS"'
        )
        self.assertLess(disable_errexit, audit)
        self.assertLess(audit, retain_status)
        self.assertLess(retain_status, enable_errexit)
        self.assertLess(enable_errexit, canonical_status)

    def assert_policy_contract(self, workflow: str) -> None:
        policy_step = self.step(
            workflow, "Enforce npm audit policy", "Upload npm audit evidence"
        )
        self.assertIn("working-directory: design-prototype/tools", policy_step)
        for capture in (
            "NPM_AUDIT_RAW: ${{ runner.temp }}/design-prototype-npm-audit.raw.json",
            "NPM_AUDIT_STDERR: ${{ runner.temp }}/design-prototype-npm-audit.stderr.log",
            "NPM_AUDIT_STATUS: ${{ runner.temp }}/design-prototype-npm-audit.status",
            "NPM_AUDIT_NORMALIZED: ${{ runner.temp }}/design-prototype-npm-audit.normalized.json",
        ):
            self.assertIn(capture, policy_step)
        self.assertIn(
            'node quality/check-npm-audit.js "$NPM_AUDIT_RAW" \\\n'
            '            --stderr "$NPM_AUDIT_STDERR" \\\n'
            '            --exit-status "$NPM_AUDIT_STATUS" \\\n'
            '            --normalized-output "$NPM_AUDIT_NORMALIZED"',
            policy_step,
        )
        self.assertNotIn("|| true", policy_step)
        self.assertNotIn("continue-on-error", policy_step)

    def assert_upload_contract(self, workflow: str) -> None:
        upload_step = self.step(
            workflow, "Upload npm audit evidence", "Node behavior tests"
        )
        self.assertIn("if: ${{ always() }}", upload_step)
        self.assertIn("uses: actions/upload-artifact@v4", upload_step)
        for capture in (
            "${{ runner.temp }}/design-prototype-npm-audit.raw.json",
            "${{ runner.temp }}/design-prototype-npm-audit.stderr.log",
            "${{ runner.temp }}/design-prototype-npm-audit.status",
            "${{ runner.temp }}/design-prototype-npm-audit.normalized.json",
        ):
            self.assertIn(capture, upload_step)

    def mutate_once(self, old: str, new: str) -> str:
        self.assertEqual(
            self.workflow.count(old), 1, f"mutation target is not unique: {old!r}"
        )
        return self.workflow.replace(old, new, 1)

    def test_npm_audit_is_captured_after_install_and_checked_by_policy(self) -> None:
        install = self.workflow.index(
            "      - name: Install Node tool dependencies from the committed lockfile"
        )
        capture = self.workflow.index("      - name: Capture npm audit JSON evidence")
        policy = self.workflow.index("      - name: Enforce npm audit policy")
        upload = self.workflow.index("      - name: Upload npm audit evidence")
        self.assertLess(install, capture)
        self.assertLess(capture, policy)
        self.assertLess(policy, upload)

        self.assert_capture_contract(self.workflow)
        self.assert_policy_contract(self.workflow)

    def test_npm_audit_evidence_upload_runs_after_policy_failure(self) -> None:
        self.assert_upload_contract(self.workflow)

    def test_prototype_coverage_runs_on_exact_node_22_after_audit_retention(
        self,
    ) -> None:
        # IMPL-10 (CR-07): re-anchored inside the `prototype-tools` job slice. Indexing
        # `actions/setup-node@v4` over the whole file used to take the *first* occurrence
        # unconditionally; once `markdown-toolkit` gained its own `setup-node` step (this
        # same card), that first occurrence became the wrong job's step, and every
        # assertion below kept passing while silently anchoring on it instead of
        # `prototype-tools`'s own pin. Slicing to the job by its own key first is what
        # makes the anchor track the job it names.
        job_start = self.workflow.index("\n  prototype-tools:\n") + 1
        job = self.workflow[job_start:]
        setup_node = job.index("      - uses: actions/setup-node@v4")
        node_22 = job.index("          node-version: '22'", setup_node)
        upload = job.index("      - name: Upload npm audit evidence")
        coverage = job.index("      - name: Node executable-quality coverage ratchet")
        self.assertLess(setup_node, node_22)
        self.assertLess(node_22, upload)
        self.assertLess(upload, coverage)
        coverage_step = self.step(
            job,
            "Node executable-quality coverage ratchet",
            "Node formatter check",
        )
        self.assertIn("run: npm run test:coverage", coverage_step)

    def test_contract_reddens_every_provenance_regression(self) -> None:
        mutations = (
            (
                "removed exit-status capture",
                "          npm_audit_status=$?\n",
                "",
                self.assert_capture_contract,
            ),
            (
                "reintroduced masked audit failure",
                '          npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"\n',
                '          npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR" || true\n',
                self.assert_capture_contract,
            ),
            (
                "removed stderr provenance argument",
                '            --stderr "$NPM_AUDIT_STDERR" \\\n',
                "",
                self.assert_policy_contract,
            ),
            (
                "removed exit-status provenance argument",
                '            --exit-status "$NPM_AUDIT_STATUS" \\\n',
                "",
                self.assert_policy_contract,
            ),
            (
                "removed status upload",
                "            ${{ runner.temp }}/design-prototype-npm-audit.status\n",
                "",
                self.assert_upload_contract,
            ),
            (
                "reintroduced continue-on-error",
                "      - name: Capture npm audit JSON evidence\n"
                "        working-directory: design-prototype/tools\n"
                "        env:\n",
                "      - name: Capture npm audit JSON evidence\n"
                "        working-directory: design-prototype/tools\n"
                "        continue-on-error: true\n"
                "        env:\n",
                self.assert_capture_contract,
            ),
        )
        for label, old, new, assertion in mutations:
            with self.subTest(regression=label):
                mutated = self.mutate_once(old, new)
                with self.assertRaises(AssertionError):
                    assertion(mutated)


class ScheduledUpdateContractTests(unittest.TestCase):
    """CR-23: a weekly `schedule:` trigger, and a Dependabot manifest covering every
    ecosystem the tracked tree actually has.

    The npm-audit policy gate above only fires on `push`/`pull_request`/
    `workflow_dispatch` — an advisory against unchanged, locked dependencies is silent
    for as long as the repository stays quiet. This class pins both halves of the
    remedy: the workflow now also runs on a schedule, and `.github/dependabot.yml`
    exists and stays in step with the tree rather than being a fixed list someone
    forgot to update.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")
        cls.dependabot = DEPENDABOT.read_text(encoding="utf-8")

    def assert_schedule_contract(self, workflow: str) -> None:
        parsed = yaml.safe_load(workflow)
        # PyYAML 1.1 parses a bare `on:` key as the boolean `True`.
        triggers = parsed[True]
        self.assertIsInstance(triggers, dict)
        for trigger in ("push", "pull_request", "workflow_dispatch", "schedule"):
            self.assertIn(trigger, triggers)

    def assert_dependabot_contract(self, dependabot_text: str) -> None:
        parsed = yaml.safe_load(dependabot_text)
        self.assertEqual(parsed.get("version"), 2)
        updates = parsed.get("updates") or []
        covered = {
            (update.get("package-ecosystem"), update.get("directory"))
            for update in updates
        }
        required = derive_dependency_ecosystems(tracked_repository_paths())
        self.assertTrue(
            required, "no dependency ecosystem derived from the tracked tree"
        )
        missing = required - covered
        self.assertEqual(
            missing,
            set(),
            f".github/dependabot.yml does not cover: {sorted(missing)}",
        )

    def test_workflow_declares_a_schedule_trigger_alongside_the_existing_ones(
        self,
    ) -> None:
        self.assert_schedule_contract(self.workflow)

    def test_dependabot_covers_every_ecosystem_the_tracked_tree_has(self) -> None:
        self.assert_dependabot_contract(self.dependabot)

    def test_removing_the_schedule_trigger_reddens_the_contract(self) -> None:
        old = "  schedule:\n    - cron: '0 6 * * 1'\n"
        self.assertEqual(self.workflow.count(old), 1, f"mutation target: {old!r}")
        mutated = self.workflow.replace(old, "", 1)
        with self.assertRaises(AssertionError):
            self.assert_schedule_contract(mutated)

    def test_dropping_any_one_dependabot_entry_reddens_the_contract(self) -> None:
        entries = DEPENDABOT_UPDATE_ENTRY.findall(self.dependabot)
        self.assertTrue(entries, "no `- package-ecosystem:` entry found to sweep")
        for entry in entries:
            with self.subTest(entry=entry.splitlines()[0]):
                self.assertEqual(
                    self.dependabot.count(entry), 1, f"mutation target: {entry!r}"
                )
                mutated = self.dependabot.replace(entry, "", 1)
                with self.assertRaises(AssertionError):
                    self.assert_dependabot_contract(mutated)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
