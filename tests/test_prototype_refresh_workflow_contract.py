"""Structural contract for the shipped Pages-publishing template.

`design-prototype/templates/prototype-refresh.yml` is copied byte-for-byte into
every prototype `design-prototype` generates, so its architecture *is* the
skill's architecture (`docs/audits/operator-findings-20260806-2119.md#OP-04`).
Before this module nothing in the repository parsed it: the only prior
reference, `tests/test_design_prototype_stakeholder_loop.py`, read it as text
for assertions a substring match happens to satisfy -- which is also how an
earlier version of that same test pinned the defect this template used to
carry instead of guarding against it. A substring match cannot express "no
write permission survives, however the mapping is spelled", because YAML
permits the same fact several ways: `contents: write`, `contents: 'write'`, a
job-level override, or the `write-all` shorthand. Every assertion below
therefore walks the parsed structure rather than the file's bytes, with two
exceptions kept deliberately literal because the literal *is* the contract:
the `environment: github-pages` name and the exact include-list entries that
must reach the published package.

`yaml.safe_load` is the one new dependency this module needs, added to
`[project.optional-dependencies] dev` in `pyproject.toml` -- test-only, never
a runtime one; see the comment beside that entry for the full reasoning, and
`tests/test_dependency_contract.py::DeclaredDependencyTests::test_the_runtime_dependency_list_is_the_single_one_this_story_covers`
for the guard that keeps it that way.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any

import yaml

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = REPOSITORY_ROOT / "design-prototype" / "templates" / "prototype-refresh.yml"

# GitHub Actions' own shorthand permission values. A scalar `permissions:
# write-all` (or `read-all`) grants that level to every scope at once, so a
# scope-specific check must expand it rather than only ever reading a mapping.
_SHORTHAND_LEVELS = {"write-all": "write", "read-all": "read"}

GIT_MUTATION = re.compile(r"\bgit\s+(commit|push)\b")

# A Pages package must never copy these directories.  `comments` is here for
# the same reason as build dependencies: comment dumps contain reviewer PII,
# even though comments.config*.json is intentionally publishable.
_FORBIDDEN_PACKAGE_ROOTS = (".git", "tools", "node_modules", "research", "comments")


def _trigger_keys(data: dict[Any, Any]) -> list[Any]:
    """PyYAML's default (1.1) resolver reads a bare `on:` key as the boolean
    `True`, not the string `"on"` -- a gotcha this contract must not repeat by
    only ever looking up ``data["on"]``."""
    return [key for key in data if key is True or key == "on"]


def _permission_for_scope(node: Any, scope: str) -> str | None:
    """The permission level `node` grants to `scope`, however it is spelled."""
    if node is None:
        return None
    if isinstance(node, str):
        return _SHORTHAND_LEVELS.get(node.strip().lower())
    if isinstance(node, dict):
        for key, value in node.items():
            if str(key).strip().lower() == scope:
                return str(value).strip().lower()
    return None


def _effective_permission(data: dict[str, Any], job: Any, scope: str) -> str | None:
    """A job's permission for `scope`: its own block if it names the scope,
    otherwise the workflow-level block -- the same merge GitHub itself does."""
    if isinstance(job, dict):
        job_level = _permission_for_scope(job.get("permissions"), scope)
        if job_level is not None:
            return job_level
    return _permission_for_scope(data.get("permissions"), scope)


def _action_name(uses: Any) -> str | None:
    """`actions/deploy-pages@v4` -> `actions/deploy-pages`, version-pin agnostic."""
    if not isinstance(uses, str):
        return None
    return uses.split("@", 1)[0]


def _steps(job: Any) -> list[dict[str, Any]]:
    if not isinstance(job, dict):
        return []
    steps = job.get("steps")
    if not isinstance(steps, list):
        return []
    return [step for step in steps if isinstance(step, dict)]


def _declared_include_entries(data: dict[str, Any]) -> list[tuple[str, str]]:
    """Every ``(job_id, entry)`` pair from any ``env`` value shaped like an
    explicit list of package entries: a YAML sequence of strings, or a
    multi-line string block. That *shape* -- not a fixed variable name like
    ``PACKAGE_INCLUDE``, and not a fixed step name or index -- is what an
    explicit include list is, whichever step assembles it and whatever it is
    called; a single-line scalar such as ``CHROME_PATH: /usr/bin/...`` has
    neither shape and is correctly left out.
    """
    jobs = data.get("jobs")
    if not isinstance(jobs, dict):
        return []
    entries: list[tuple[str, str]] = []
    for job_id, job in jobs.items():
        for step in _steps(job):
            env = step.get("env")
            if not isinstance(env, dict):
                continue
            for value in env.values():
                if isinstance(value, list):
                    entries.extend(
                        (job_id, str(item).strip())
                        for item in value
                        if str(item).strip()
                    )
                elif isinstance(value, str) and "\n" in value:
                    entries.extend(
                        (job_id, line.strip())
                        for line in value.splitlines()
                        if line.strip()
                    )
    return entries


def _package_assembly_run(data: dict[str, Any]) -> str:
    """Return the shell body that assembles the Pages artifact.

    The package guard is about the artifact the workflow can actually make,
    not whether an include declaration looks harmless in isolation.  Reusing
    the shipped body keeps its Bash glob settings and recursive-copy behavior
    in the assertion.
    """
    for job in data.get("jobs", {}).values():
        for step in _steps(job):
            env = step.get("env")
            run = step.get("run")
            if (
                isinstance(env, dict)
                and "PACKAGE_INCLUDE" in env
                and isinstance(run, str)
            ):
                return run
    raise AssertionError("no package-assembly step declares PACKAGE_INCLUDE")


def _forbidden_paths_the_package_can_contain(run: str, entries: list[str]) -> set[str]:
    """Execute the shipped assembler on sentinel paths and return escapes.

    The fixture deliberately contains the sensitive paths a prototype root can
    carry.  A passing result means the actual shell expansion and `cp -R` in
    the workflow cannot place any sentinel directory in the Pages artifact.
    """
    with tempfile.TemporaryDirectory() as temporary_directory:
        fixture_root = Path(temporary_directory) / "prototype"
        package_directory = Path(temporary_directory) / "pages-package"
        fixture_root.mkdir()

        for relative_path in (
            ".git/HEAD",
            "tools/node_modules/reviewer-record.json",
            "node_modules/installed-package.json",
            "research/interview-notes.md",
            "comments/dump.md",
            "assets/logo.svg",
            "docs/usecases.md",
            "docs/usecases/index.html",
            "index.html",
            "screen.css",
            "screen.js",
            "design.fig",
            "preview-home.png",
            "comments.config.json",
            "changelog.json",
            "usecases.built.json",
        ):
            path = fixture_root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("sentinel", encoding="utf-8")

        completed = subprocess.run(
            ["bash", "-c", run],
            cwd=fixture_root,
            check=False,
            capture_output=True,
            env={
                **os.environ,
                "PACKAGE_DIR": str(package_directory),
                "PACKAGE_INCLUDE": "\n".join(entries),
            },
            text=True,
        )
        if completed.returncode:
            raise AssertionError(
                "the package assembly step did not run against the sentinel fixture:\n"
                f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
            )

        return {
            root
            for root in _FORBIDDEN_PACKAGE_ROOTS
            if (package_directory / root).exists()
        }


class PrototypeRefreshWorkflowContractTests(unittest.TestCase):
    """`OP-04`: the shipped Pages-publishing template gets its first parser."""

    def setUp(self) -> None:
        self.raw = WORKFLOW.read_text(encoding="utf-8")

    def _data(self) -> dict[str, Any]:
        """DoD 1: a parse failure is a test failure naming the template path,
        for every test in this module rather than only the one that names
        parsing explicitly."""
        try:
            parsed = yaml.safe_load(self.raw)
        except yaml.YAMLError as error:
            self.fail(f"{WORKFLOW} is not parseable YAML: {error}")
        self.assertIsInstance(
            parsed, dict, f"{WORKFLOW} did not parse to a top-level mapping"
        )
        return parsed

    def test_the_template_is_parseable_yaml_with_one_trigger_and_named_jobs(
        self,
    ) -> None:
        data = self._data()
        trigger_keys = _trigger_keys(data)
        self.assertEqual(
            1,
            len(trigger_keys),
            f"expected exactly one trigger block, found keys {trigger_keys!r} "
            "(PyYAML reads a bare 'on:' as the boolean True)",
        )
        trigger = data[trigger_keys[0]]
        self.assertIsInstance(
            trigger, dict, "the trigger block must be a mapping of event names"
        )
        jobs = data.get("jobs")
        self.assertIsInstance(
            jobs, dict, "'jobs' must be a mapping of job id to job definition"
        )
        self.assertTrue(jobs, "the workflow declares no jobs")
        for job_id, job in jobs.items():
            with self.subTest(job=job_id):
                self.assertIsInstance(job, dict, f"job {job_id!r} must be a mapping")
                self.assertIsInstance(
                    job.get("steps"), list, f"job {job_id!r} has no steps list"
                )

    def test_no_job_grants_write_access_to_repository_contents(self) -> None:
        data = self._data()
        jobs = data.get("jobs", {})
        self.assertTrue(jobs, "the workflow declares no jobs")
        for job_id, job in jobs.items():
            with self.subTest(job=job_id):
                effective = _effective_permission(data, job, "contents")
                job_permissions = (
                    job.get("permissions") if isinstance(job, dict) else None
                )
                self.assertNotEqual(
                    "write",
                    effective,
                    f"job {job_id!r} has effective 'contents' permission "
                    f"'write' (workflow level {data.get('permissions')!r}, "
                    f"job level {job_permissions!r})",
                )

    def test_no_step_in_any_job_runs_git_commit_or_git_push(self) -> None:
        data = self._data()
        jobs = data.get("jobs", {})
        self.assertTrue(jobs, "the workflow declares no jobs")
        violations: list[str] = []
        for job_id, job in jobs.items():
            for index, step in enumerate(_steps(job)):
                run = step.get("run")
                if not isinstance(run, str):
                    continue
                match = GIT_MUTATION.search(run)
                if match:
                    name = step.get("name", "<unnamed step>")
                    violations.append(f"{job_id}[{index}] ({name}): {match.group(0)!r}")
        self.assertEqual(
            [], violations, f"a step still mutates the repository: {violations}"
        )

    def test_the_publish_job_uses_the_official_pages_actions_and_environment(
        self,
    ) -> None:
        data = self._data()
        jobs = data.get("jobs", {})
        self.assertTrue(jobs, "the workflow declares no jobs")

        used_actions = {
            _action_name(step.get("uses"))
            for job in jobs.values()
            for step in _steps(job)
            if step.get("uses")
        }
        self.assertIn("actions/upload-pages-artifact", used_actions)
        self.assertIn("actions/deploy-pages", used_actions)

        deploying_jobs = [
            job_id
            for job_id, job in jobs.items()
            if any(
                _action_name(step.get("uses")) == "actions/deploy-pages"
                for step in _steps(job)
            )
        ]
        self.assertTrue(deploying_jobs, "no job runs actions/deploy-pages")
        for job_id in deploying_jobs:
            with self.subTest(job=job_id):
                environment = jobs[job_id].get("environment")
                name = (
                    environment.get("name")
                    if isinstance(environment, dict)
                    else environment
                )
                self.assertEqual(
                    "github-pages",
                    name,
                    f"job {job_id!r} runs actions/deploy-pages without "
                    "environment: github-pages",
                )

        for scope in ("pages", "id-token"):
            with self.subTest(scope=scope):
                self.assertEqual(
                    "write",
                    _permission_for_scope(data.get("permissions"), scope),
                    f"the workflow's permissions do not grant {scope}: write",
                )

    def test_the_published_package_cannot_include_forbidden_paths(self) -> None:
        data = self._data()
        pairs = _declared_include_entries(data)
        entries = [entry for _, entry in pairs]
        self.assertTrue(
            entries,
            "no step declares an explicit list of package entries anywhere "
            "in the workflow",
        )

        assembly_run = _package_assembly_run(data)
        self.assertEqual(
            set(),
            _forbidden_paths_the_package_can_contain(assembly_run, entries),
            "the declared include list can copy a forbidden path into the Pages package",
        )

        for dangerous_entry in ("**", ".", "*"):
            with self.subTest(entry=dangerous_entry):
                self.assertTrue(
                    _forbidden_paths_the_package_can_contain(
                        assembly_run, ["index.html", dangerous_entry]
                    ),
                    f"the sentinel fixture did not prove that {dangerous_entry!r} "
                    "can copy a forbidden path",
                )

        required = (
            "*.fig",
            "*.fig.contract.json",
            "changelog.json",
            "usecases.built.json",
            "implementation-spec.built.json",
            "implementation-tests.built.json",
            "prototype-package-history.json",
            "docs/usecases.md",
            "docs/usecases",
            "docs/implementation-spec.md",
        )
        for name in required:
            with self.subTest(required=name):
                self.assertIn(
                    name, entries, f"no declared include entry names {name!r}"
                )

    def test_contract_views_are_regenerated_once_before_package_assembly(self) -> None:
        data = self._data()
        jobs = data.get("jobs", {})
        build = jobs.get("build")
        self.assertIsInstance(build, dict)
        steps = _steps(build)
        refresh_indexes = [
            index
            for index, step in enumerate(steps)
            if step.get("run") == "node tools/refresh.js"
        ]
        package_indexes = [
            index
            for index, step in enumerate(steps)
            if isinstance(step.get("env"), dict) and "PACKAGE_INCLUDE" in step["env"]
        ]
        self.assertEqual(1, len(refresh_indexes))
        self.assertEqual(1, len(package_indexes))
        self.assertLess(refresh_indexes[0], package_indexes[0])

        entries = [entry for _, entry in _declared_include_entries(data)]
        for contract_view in (
            "usecases.built.json",
            "implementation-spec.built.json",
            "implementation-tests.built.json",
            "prototype-package-history.json",
            "docs/usecases.md",
            "docs/implementation-spec.md",
            "*.fig.contract.json",
        ):
            with self.subTest(contract_view=contract_view):
                self.assertIn(contract_view, entries)

    def test_the_generated_fig_reaches_the_published_package(self) -> None:
        data = self._data()
        jobs = data.get("jobs", {})
        fig_pattern = re.compile(r"(?i)\.fig$")

        packaging_jobs = {
            job_id
            for job_id, entry in _declared_include_entries(data)
            if fig_pattern.search(entry)
        }
        self.assertTrue(
            packaging_jobs, "no declared include entry names a '.fig' artifact"
        )

        upload_jobs = {
            job_id
            for job_id, job in jobs.items()
            if any(
                _action_name(step.get("uses")) == "actions/upload-pages-artifact"
                for step in _steps(job)
            )
        }
        self.assertTrue(upload_jobs, "no job uploads a Pages artifact")

        self.assertTrue(
            packaging_jobs & upload_jobs,
            f".fig is declared in job(s) {sorted(packaging_jobs)} but the "
            f"Pages artifact is uploaded from job(s) {sorted(upload_jobs)} -- "
            "the .fig is not proven to reach the published package",
        )


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
