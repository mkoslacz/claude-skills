"""IMPL-10 (CR-07) and IMPL-29 (OP-01): the Node runtime contract the Python suite enforces.

The Python suite shells out to bare `node` in four subprocess sites across two test
modules, reached while `markdown-toolkit` — the CI job that runs the Python suite — pinned
no Node version at all; only the unrelated `prototype-tools` job did. One of the four sites
was not even bare: it prepended a hardcoded `/opt/homebrew/opt/node@22/bin` that does not
exist on this machine, so the prepend silently resolved ambient `node` regardless. This
module pins the repair: the workflow now sets up Node 22 for `markdown-toolkit` too, and
`tests/node_runtime.py` makes the precondition self-enforcing rather than aspirational.

IMPL-29 then split the one constraint that was doing two jobs. The native-coverage ratchet
keeps exactly one measurement major, because V8 branch counters drift between majors; the
Python suite's shell-outs measure no branch counter and resolve against a supported *set*
agreeing with the floor `design-prototype/tools/package.json` declares. The assertions
below are therefore invariants between the two constraints — the set is non-empty, the
measurement major is a single value inside it, and the set admits a major the coverage
path still refuses — rather than a literal repeated from the constants they read.
"""

from __future__ import annotations

import ast
import json
import re
import unittest
from pathlib import Path
from unittest import mock

import yaml

from tests import node_runtime
from tests.node_runtime import (
    SUPPORTED_NODE_MAJORS,
    node_major,
    resolve_supported_node,
)


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"
COVERAGE_RUNNER = (
    ROOT / "design-prototype" / "tools" / "quality" / "run-node-coverage.js"
)
TOOLS_MANIFEST = ROOT / "design-prototype" / "tools" / "package.json"
NODE_SHELLING_MODULES = (
    ROOT / "tests" / "test_design_prototype_product_contract.py",
    ROOT / "tests" / "test_prototype_delivery_handoff_contract.py",
)
BARE_NODE_ARGV = re.compile(r'"node",')
RESOLVER_IMPORT = re.compile(r"from tests\.node_runtime import (\w+)")
HOMEBREW_NODE_22_PATH = "/opt/homebrew/opt/node@22"

# The coverage measurement major is read out of the runner that owns it rather than
# restated here, so this module cannot drift from the value the ratchet enforces.
MEASUREMENT_MAJOR_ASSIGNMENT = re.compile(r"const COVERAGE_MEASUREMENT_MAJOR = (\d+);")
MEASUREMENT_EQUALITY = "nodeMajor(version) === COVERAGE_MEASUREMENT_MAJOR"
COVERAGE_REFUSAL_CODE = "NODE_COVERAGE_RUNTIME_UNSUPPORTED"
ENGINES_FLOOR = re.compile(r">=\s*(\d+)")

# Two majors no supported set may quietly admit: one below the declared floor, and one
# above it that is nonetheless end-of-life. The second is the whole reason the supported
# set is enumerated instead of derived from the floor by arithmetic.
UNSUPPORTED_BELOW_FLOOR = 20
UNSUPPORTED_EOL_ABOVE_FLOOR = 25

# The suffix every named supported-major constant in `tests/node_runtime.py` carries.
NAMED_MAJOR_SUFFIX = "_REQUIRED_NODE_MAJOR"


def declared_engines_floor() -> int:
    declared = json.loads(TOOLS_MANIFEST.read_text(encoding="utf-8"))["engines"]["node"]
    match = ENGINES_FLOOR.search(declared)
    assert match is not None, f"engines.node {declared!r} declares no floor"
    return int(match.group(1))


def named_supported_majors() -> dict[str, int]:
    """Every module-level `*_REQUIRED_NODE_MAJOR = <int>` constant the resolver defines.

    IV-24(A): the resolver's own comment claims that building `SUPPORTED_NODE_MAJORS` from
    the named constants "keeps the two from ever disagreeing" — but nothing checked it, so
    dropping a constant from the set display narrowed the resolver while every test stayed
    green and the published reader, which matched the *definitions*, kept reporting the
    wider set. Read by AST rather than by regular expression so a reformatted assignment
    still resolves.
    """
    source = Path(node_runtime.__file__).read_text(encoding="utf-8")
    named: dict[str, int] = {}
    for statement in ast.parse(source).body:
        if not isinstance(statement, ast.Assign):
            continue
        value = statement.value
        if not isinstance(value, ast.Constant) or not isinstance(value.value, int):
            continue
        if isinstance(value.value, bool):
            continue
        for target in statement.targets:
            if isinstance(target, ast.Name) and target.id.endswith(NAMED_MAJOR_SUFFIX):
                named[target.id] = value.value
    return named


def resolver_identifiers() -> set[str]:
    """Every identifier `tests/node_runtime.py` defines, imports, or binds.

    IMPL-29 DoD 3 ("no identifier in the changed code encodes a version number in its
    name") was measured by inspection and nothing held it: `resolve_node_22` survived as
    an alias beside the renamed resolver. Read by AST so a name reintroduced in any
    binding position — assignment, `def`, `class`, parameter, import alias — is seen.
    """
    source = Path(node_runtime.__file__).read_text(encoding="utf-8")
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.arg):
            names.add(node.arg)
        elif isinstance(node, ast.alias):
            names.add(node.asname or node.name)
    return names


def coverage_measurement_major() -> int:
    match = MEASUREMENT_MAJOR_ASSIGNMENT.search(
        COVERAGE_RUNNER.read_text(encoding="utf-8")
    )
    assert match is not None, f"{COVERAGE_RUNNER.name} declares no measurement major"
    return int(match.group(1))


class NodeMajorParserTests(unittest.TestCase):
    """The parser table the Node precondition depends on."""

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


class ResolveSupportedNodeTests(unittest.TestCase):
    """The resolver, exercised through its injection seam."""

    def test_skips_when_node_is_absent(self) -> None:
        with (
            mock.patch("tests.node_runtime.shutil.which", return_value=None),
            self.assertRaises(unittest.SkipTest) as raised,
        ):
            resolve_supported_node()
        message = str(raised.exception)
        self.assertTrue(message.startswith("NODE_RUNTIME_ABSENT"))
        # The skip names absence, not a version: a digit here would mean the
        # off-platform branch had started reporting a major it never resolved.
        self.assertFalse(any(character.isdigit() for character in message), message)

    def test_fails_on_a_present_but_unsupported_major_naming_it(self) -> None:
        with mock.patch(
            "tests.node_runtime.shutil.which", return_value="/usr/bin/node"
        ):
            try:
                resolve_supported_node(
                    version_output=f"v{UNSUPPORTED_EOL_ABOVE_FLOOR}.0.0"
                )
            except AssertionError as failure:
                self.assertIn("NODE_RUNTIME_WRONG_MAJOR", str(failure))
                self.assertIn(str(UNSUPPORTED_EOL_ABOVE_FLOOR), str(failure))
            else:
                self.fail("the resolver admitted an unsupported major")

    def test_an_end_of_life_major_above_the_floor_is_not_admitted(self) -> None:
        # A floor would admit this one purely for being numerically above it, which is
        # why the supported set is enumerated rather than derived.
        self.assertGreater(UNSUPPORTED_EOL_ABOVE_FLOOR, declared_engines_floor())
        self.assertNotIn(UNSUPPORTED_EOL_ABOVE_FLOOR, SUPPORTED_NODE_MAJORS)

    def test_a_major_below_the_declared_floor_is_not_admitted(self) -> None:
        self.assertLess(UNSUPPORTED_BELOW_FLOOR, declared_engines_floor())
        with (
            mock.patch("tests.node_runtime.shutil.which", return_value="/usr/bin/node"),
            self.assertRaises(AssertionError) as raised,
        ):
            resolve_supported_node(version_output=f"v{UNSUPPORTED_BELOW_FLOOR}.9.9")
        self.assertIn("NODE_RUNTIME_WRONG_MAJOR", str(raised.exception))

    def test_an_unparseable_version_is_unsupported_rather_than_accepted(self) -> None:
        with (
            mock.patch("tests.node_runtime.shutil.which", return_value="/usr/bin/node"),
            self.assertRaises(AssertionError) as raised,
        ):
            resolve_supported_node(version_output="not a version")
        self.assertIn("NODE_RUNTIME_WRONG_MAJOR", str(raised.exception))
        self.assertIn("None", str(raised.exception))

    def test_the_unsupported_major_path_fails_rather_than_skips(self) -> None:
        # IV-24(B): converting the resolver's `AssertionError` to `unittest.SkipTest` left
        # this module printing `OK (skipped=3)` — every test that reached the unsupported
        # branch became a skip, so nothing falsified the fail-not-skip rule the module
        # docstring states. This test is deliberately outside that set: it catches
        # `SkipTest` itself and turns it into a failure, so the mutation reddens the module
        # instead of silencing it.
        with mock.patch(
            "tests.node_runtime.shutil.which", return_value="/usr/bin/node"
        ):
            try:
                resolve_supported_node(
                    version_output=f"v{UNSUPPORTED_EOL_ABOVE_FLOOR}.0.0"
                )
            except unittest.SkipTest as skipped:
                self.fail(
                    f"the unsupported-major path skipped instead of failing: {skipped}"
                )
            except AssertionError as failure:
                self.assertIn("NODE_RUNTIME_WRONG_MAJOR", str(failure))
            else:
                self.fail("the resolver admitted an unsupported major")

    def test_returns_the_executable_on_every_supported_major(self) -> None:
        for major in sorted(SUPPORTED_NODE_MAJORS):
            with (
                self.subTest(major=major),
                mock.patch(
                    "tests.node_runtime.shutil.which", return_value="/usr/bin/node"
                ),
            ):
                self.assertEqual(
                    resolve_supported_node(version_output=f"v{major}.0.0"),
                    "/usr/bin/node",
                )

    def test_an_explicit_node_path_skips_the_which_lookup(self) -> None:
        with mock.patch("tests.node_runtime.shutil.which") as which:
            resolved = resolve_supported_node(
                version_output=f"v{min(SUPPORTED_NODE_MAJORS)}.0.0",
                node_path="/custom/node",
            )
            which.assert_not_called()
        self.assertEqual(resolved, "/custom/node")

    def test_a_real_node_on_path_resolves_skips_or_fails_but_never_an_unrelated_exception(
        self,
    ) -> None:
        # Non-vacuity in the live-tree direction: the un-injected path (a real
        # `subprocess.run(["node", "--version"], ...)`) must reach exactly one of the
        # three documented outcomes — a returned executable, a skip when `node` is
        # altogether absent, or a failure naming the unsupported major — never an
        # unrelated exception.
        try:
            executable = resolve_supported_node()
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
                imported = RESOLVER_IMPORT.search(text)
                self.assertIsNotNone(
                    imported,
                    f"{path.name} does not route through the shared resolver",
                )
                assert imported is not None
                name = imported.group(1)
                # Resolved against the module rather than against a hardcoded name, so
                # the assertion survives the resolver being renamed and still fails if
                # a module imports something `tests/node_runtime.py` does not export.
                self.assertTrue(
                    callable(getattr(node_runtime, name, None)),
                    f"{path.name} imports {name!r}, which is not a resolver",
                )
                self.assertIn(
                    f"{name}()",
                    text,
                    f"{path.name} imports {name!r} without calling it",
                )

    def test_the_hardcoded_homebrew_prepend_is_gone(self) -> None:
        text = (
            ROOT / "tests" / "test_prototype_delivery_handoff_contract.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn(HOMEBREW_NODE_22_PATH, text)


class WorkflowNodePinTests(unittest.TestCase):
    """`markdown-toolkit` pins Node 22, read from a parsed per-job steps map.

    A CI pin is reproducibility, not a support policy: it names one exact major so two
    runs of the same commit measure the same thing, and it stays correct under a
    supported set wider than itself.
    """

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


class SupportedSetAndMeasurementMajorTests(unittest.TestCase):
    """The invariants between the two constraints IMPL-29 separated.

    None of these restates the supported set's contents as a literal. The set is read
    from the resolver, the measurement major from the runner that enforces it, and the
    floor from the manifest that declares it, so each assertion fails when the artifact
    it reads moves rather than when this file goes stale.
    """

    def test_the_supported_set_is_non_empty(self) -> None:
        self.assertTrue(SUPPORTED_NODE_MAJORS)
        for major in SUPPORTED_NODE_MAJORS:
            self.assertIsInstance(major, int)

    def test_the_supported_set_equals_the_named_constants_it_is_built_from(
        self,
    ) -> None:
        # IV-24(A): this is the assertion that reddens when a named constant is dropped
        # from the `frozenset` display. `sorted(SUPPORTED_NODE_MAJORS)` — the resolver's
        # own object, which the re-anchored published reader prints — is the left side, so
        # the reading and the assertion cannot disagree about what the gate accepts.
        named = named_supported_majors()
        self.assertGreater(
            len(named), 1, "the resolver must name each supported major separately"
        )
        self.assertEqual(
            sorted(SUPPORTED_NODE_MAJORS),
            sorted(set(named.values())),
            "a named major is defined but not admitted (or vice versa): "
            f"constants {named}",
        )

    def test_the_measurement_major_is_a_member_of_the_supported_set(self) -> None:
        self.assertIn(coverage_measurement_major(), SUPPORTED_NODE_MAJORS)

    def test_the_coverage_path_names_exactly_one_measurement_major(self) -> None:
        source = COVERAGE_RUNNER.read_text(encoding="utf-8")
        self.assertEqual(
            len(MEASUREMENT_MAJOR_ASSIGNMENT.findall(source)),
            1,
            "the coverage measurement contract must name exactly one major",
        )
        self.assertIn(MEASUREMENT_EQUALITY, source)
        self.assertIn(COVERAGE_REFUSAL_CODE, source)

    def test_the_supported_set_admits_a_major_the_coverage_path_refuses(self) -> None:
        # Membership in the supported set does not admit a major to the ratchet; if it
        # did, the split this card made would have collapsed back into one constraint.
        self.assertTrue(
            SUPPORTED_NODE_MAJORS - {coverage_measurement_major()},
            "the supported set adds nothing beyond the measurement major",
        )

    def test_the_supported_set_agrees_with_the_declared_engines_floor(self) -> None:
        floor = declared_engines_floor()
        self.assertEqual(min(SUPPORTED_NODE_MAJORS), floor)
        for major in sorted(SUPPORTED_NODE_MAJORS):
            with self.subTest(major=major):
                self.assertGreaterEqual(major, floor)


class ResolverNamingTests(unittest.TestCase):
    """No identifier in the resolver module encodes a version number.

    The two Node-shelling modules can only import a name this module exports —
    `NodeShellOutSitesTests.test_neither_module_contains_a_bare_node_argv_literal`
    resolves the imported name against `node_runtime` — so forbidding the name here is
    what keeps a version-encoding resolver from coming back at either call site.
    """

    def test_no_defined_identifier_carries_a_version_number(self) -> None:
        offending = sorted(
            name
            for name in resolver_identifiers()
            if any(character.isdigit() for character in name)
        )
        self.assertEqual(
            offending,
            [],
            "identifiers encoding a version number: "
            f"{offending} — the majors are values the module reads, not names it carries",
        )


if __name__ == "__main__":
    unittest.main()
