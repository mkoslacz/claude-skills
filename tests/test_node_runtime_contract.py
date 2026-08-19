"""IMPL-10 (CR-07): pin Node 22 for the Python suite's Node shell-outs.

The Python suite shells out to bare `node` in four subprocess sites across two test
modules, reached while `markdown-toolkit` — the CI job that runs the Python suite — pinned
no Node version at all; only the unrelated `prototype-tools` job did. One of the four sites
was not even bare: it prepended a hardcoded `/opt/homebrew/opt/node@22/bin` that does not
exist on this machine, so the prepend silently resolved ambient `node` regardless. This
module pins the repair: the workflow now sets up Node 22 for `markdown-toolkit` too, and
`tests/node_runtime.py` makes the precondition self-enforcing rather than aspirational.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from unittest import mock

import yaml

from tests.node_runtime import REQUIRED_NODE_MAJOR, node_major, resolve_node_22


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"
NODE_SHELLING_MODULES = (
    ROOT / "tests" / "test_design_prototype_product_contract.py",
    ROOT / "tests" / "test_prototype_delivery_handoff_contract.py",
)
BARE_NODE_ARGV = re.compile(r'"node",')
HOMEBREW_NODE_22_PATH = "/opt/homebrew/opt/node@22"


class NodeMajorParserTests(unittest.TestCase):
    """The parser table CLAUDE.md's Node-22 precondition depends on."""

    def test_parses_a_leading_v_and_a_bare_major(self) -> None:
        cases = {
            "v22.1.0": 22,
            "v26.0.0": 26,
            "22": 22,
            "": None,
            "not a version": None,
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(node_major(raw), expected)

    def test_tolerates_surrounding_whitespace(self) -> None:
        self.assertEqual(node_major("  v22.4.1\n"), 22)


class ResolveNode22Tests(unittest.TestCase):
    """The skip-off-major resolver, exercised through its injection seam."""

    def test_skips_when_node_is_absent(self) -> None:
        with (
            mock.patch("tests.node_runtime.shutil.which", return_value=None),
            self.assertRaises(unittest.SkipTest),
        ):
            resolve_node_22()

    def test_fails_off_major_22_naming_the_resolved_major(self) -> None:
        with mock.patch(
            "tests.node_runtime.shutil.which", return_value="/usr/bin/node"
        ):
            try:
                resolve_node_22(version_output="v26.0.0")
            except AssertionError as failure:
                self.assertIn("NODE_RUNTIME_WRONG_MAJOR", str(failure))
                self.assertIn("26", str(failure))
            else:
                self.fail("resolve_node_22 did not fail off major 22")

    def test_returns_the_executable_on_major_22(self) -> None:
        with mock.patch(
            "tests.node_runtime.shutil.which", return_value="/usr/bin/node"
        ):
            self.assertEqual(resolve_node_22(version_output="v22.9.0"), "/usr/bin/node")

    def test_an_explicit_node_path_skips_the_which_lookup(self) -> None:
        with mock.patch("tests.node_runtime.shutil.which") as which:
            resolved = resolve_node_22(
                version_output="v22.0.0", node_path="/custom/node"
            )
            which.assert_not_called()
        self.assertEqual(resolved, "/custom/node")

    def test_a_real_node_on_path_resolves_skips_or_fails_but_never_an_unrelated_exception(
        self,
    ) -> None:
        # Non-vacuity in the live-tree direction: the un-injected path (a real
        # `subprocess.run(["node", "--version"], ...)`) must reach exactly one of the
        # three documented outcomes — a returned executable, a skip when `node` is
        # altogether absent, or a failure naming the wrong major — never an unrelated
        # exception.
        try:
            executable = resolve_node_22()
        except unittest.SkipTest as skip:
            self.assertTrue(str(skip).startswith("NODE_RUNTIME_ABSENT"))
        except AssertionError as failure:
            self.assertTrue(str(failure).startswith("NODE_RUNTIME_WRONG_MAJOR"))
        else:
            self.assertTrue(Path(executable).name.startswith("node"))


class NodeShellOutSitesTests(unittest.TestCase):
    """Every Node-shelling Python module routes through the shared resolver."""

    def test_neither_module_contains_a_bare_node_argv_literal(self) -> None:
        for path in NODE_SHELLING_MODULES:
            with self.subTest(module=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(
                    text,
                    BARE_NODE_ARGV,
                    f"{path.name} still spawns an unresolved bare 'node' argv",
                )
                self.assertIn(
                    "from tests.node_runtime import resolve_node_22",
                    text,
                    f"{path.name} does not route through the shared resolver",
                )

    def test_the_hardcoded_homebrew_prepend_is_gone(self) -> None:
        text = (
            ROOT / "tests" / "test_prototype_delivery_handoff_contract.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn(HOMEBREW_NODE_22_PATH, text)


class WorkflowNodePinTests(unittest.TestCase):
    """`markdown-toolkit` pins Node 22, read from a parsed per-job steps map."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.jobs: dict[str, object] = yaml.safe_load(
            WORKFLOW.read_text(encoding="utf-8")
        )["jobs"]

    def _setup_node_steps(self, job_name: str) -> list[dict[str, object]]:
        steps = self.jobs[job_name]["steps"]
        return [
            step
            for step in steps
            if isinstance(step, dict) and "setup-node" in str(step.get("uses", ""))
        ]

    def test_markdown_toolkit_pins_node_22(self) -> None:
        setup_steps = self._setup_node_steps("markdown-toolkit")
        self.assertEqual(
            len(setup_steps),
            1,
            "markdown-toolkit must declare exactly one actions/setup-node@v4 step",
        )
        self.assertEqual(
            setup_steps[0]["with"]["node-version"],
            "22",
        )

    def test_prototype_tools_still_pins_node_22(self) -> None:
        # Non-regression: the pre-existing job's own pin, read the same parsed way.
        setup_steps = self._setup_node_steps("prototype-tools")
        self.assertEqual(len(setup_steps), 1)
        self.assertEqual(setup_steps[0]["with"]["node-version"], "22")


class JobTimeoutBoundTests(unittest.TestCase):
    """CR-49: every job carries `timeout-minutes` so a hung `npm ci`, a wedged `git`
    inside the guard, or a spinning Node test cannot hold `ubuntu-latest`'s 6-hour
    default. Read from the same parsed per-job map `WorkflowNodePinTests` uses, so a
    job renamed or added there is covered here without a second parse.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.jobs: dict[str, object] = yaml.safe_load(
            WORKFLOW.read_text(encoding="utf-8")
        )["jobs"]

    def _unbounded_jobs(self, jobs: dict[str, object]) -> list[str]:
        return sorted(
            name
            for name, config in jobs.items()
            if not isinstance(config, dict)
            or not isinstance(config.get("timeout-minutes"), int)
            or isinstance(config.get("timeout-minutes"), bool)
            or config["timeout-minutes"] <= 0
        )

    def test_every_job_carries_a_positive_timeout_minutes(self) -> None:
        unbounded = self._unbounded_jobs(self.jobs)
        self.assertEqual(
            unbounded, [], f"jobs without a positive timeout-minutes: {unbounded}"
        )

    def test_removing_a_jobs_timeout_minutes_reddens_the_contract(self) -> None:
        for job_name in sorted(self.jobs):
            with self.subTest(job=job_name):
                mutated = {
                    name: (
                        {k: v for k, v in config.items() if k != "timeout-minutes"}
                        if name == job_name
                        else config
                    )
                    for name, config in self.jobs.items()
                }
                self.assertIn(job_name, self._unbounded_jobs(mutated))


class RequiredMajorConstantTests(unittest.TestCase):
    def test_required_major_matches_the_documented_precondition(self) -> None:
        self.assertEqual(REQUIRED_NODE_MAJOR, 22)


if __name__ == "__main__":
    unittest.main()
