"""Contract tests for the toolkit's runtime dependencies and install stories.

`references/finding_guard.py` reads Markdown with markdown-it-py rather than with a
scanner of its own, and it reaches past that library's public API to do it: two of its
three imports are module paths under `markdown_it.rules_*`, and the line array comes
from `StateBlock`'s own line marks. That is deliberate and has no fallback — the guard
exits on its first line when the import fails — which makes the private surface a
runtime contract of this repository, not an implementation detail of somebody else's.

An upper pin cannot guard it. A pin bounds a *range*, and the surface may move inside
whatever range the specifier admits, including in a patch release. So `pyproject.toml`
carries the coarse half and this module is the early warning (`IV-06`): it derives the
surface from the guard's own AST, asserts that derivation against a recorded
measurement in both directions, and then resolves every derived name against the
installed library on a real parse.

Deriving rather than listing is the whole point. A test walking a literal list of
attribute names keeps passing after the guard stops reading one of them and says
nothing when it starts reading a new one — CLAUDE.md records six shipped guards that
could not fail, and the recurring shape is a constant nothing checks. Here the constant
is checked against the artifact both ways, and the derivation is asserted non-empty
before the comparison, so emptying the record fails and breaking the derivation fails.

The install half is the same argument applied to prose. README's install block shipped
with no assertion at all — deleting it left the suite green while the implementation
report claimed every addition carried one (`IV-11`) — and it named a bare `pip` that
need not belong to the `python3` the guard resolves from `PATH` (`IV-16`). Both
publishers are read here, compared to each other, and checked against the dependency
`pyproject.toml` actually declares rather than against a name spelled out again.

A third publisher exists and is deliberately not asserted: the guard's own `ImportError`
message in `references/finding_guard.py`, which still names the bare `pip` form. That
file is owned by another workstream in this round, so correcting it here would mean two
agents editing one file; the assertion below should grow a third publisher the moment it
is corrected.
"""

from __future__ import annotations

import ast
import importlib
import importlib.metadata
import inspect
import re
import tomllib
import unittest
from pathlib import Path
from collections.abc import Callable
from typing import Any
from tests.gate_scope import assertion_subject

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "references" / "finding_guard.py"
README = ROOT / "README.md"
INSTALL_SH = ROOT / "install.sh"
PYPROJECT = ROOT / "pyproject.toml"

# The surface as measured at emission, against markdown-it-py 4.2.0 under
# CPython 3.14. Each entry is asserted against the guard's AST in both
# directions below, so this record cannot drift from what the guard reads: a
# trimmed entry fails, and a newly read attribute that nobody recorded fails
# too. `[]` means "an element of that sequence".
RECORDED_IMPORTS = (
    ("markdown_it", "MarkdownIt"),
    ("markdown_it.rules_block.state_block", "StateBlock"),
    ("markdown_it.rules_core", "StateCore"),
)
RECORDED_ACCESS = (
    "MarkdownIt.core",
    "MarkdownIt.core.process",
    "StateBlock.bMarks",
    "StateBlock.eMarks",
    "StateBlock.lineMax",
    "StateCore.env",
    "StateCore.src",
    "StateCore.tokens",
    "StateCore.tokens[].map",
    "StateCore.tokens[].type",
)
# How many positional arguments the guard passes to each constructor. A library
# that keeps an attribute but re-orders or renames a constructor parameter
# breaks the guard just as completely as a deleted attribute would.
RECORDED_ARITY = {"MarkdownIt": 1, "StateCore": 3, "StateBlock": 4}

# A document exercising every root the guard builds: a heading (a token with a
# `map`), a fence (the block type the guard asks about), and prose.
SAMPLE = "# heading\n\nprose\n\n```\nquoted\n```\n"

VERSION_CLAUSE = re.compile(r"^(?P<op>===|==|!=|<=|>=|~=|<|>)\s*(?P<version>.+)$")
NUMERIC_RELEASE = re.compile(r"^\d+(?:\.\d+)*")
# The interpreter install.sh probes for the dependency. Whatever that command
# resolves is the interpreter the published install instruction must target,
# which is the substance of `IV-16` — not the literal string `python3`.
INSTALL_SH_PROBE = re.compile(
    r'if\s+!\s+(?P<interpreter>\S+)\s+-c\s+"import markdown_it"'
)
INSTALL_SH_PUBLISHED = re.compile(r'install it:\s*(?P<command>[^"]+?)\s*"')
PIP_INSTALL = re.compile(r"\bpip install\b")


# --- deriving the private surface from the guard -----------------------------


def _dotted(node: ast.expr) -> tuple[str, tuple[str, ...]] | None:
    """Flatten `a.b.c` into its base name and the attribute path read off it."""
    path: list[str] = []
    current: ast.expr = node
    while isinstance(current, ast.Attribute):
        path.append(current.attr)
        current = current.value
    if not isinstance(current, ast.Name):
        return None
    return current.id, tuple(reversed(path))


def guard_imports(tree: ast.Module) -> set[tuple[str, str]]:
    """Every name the guard imports out of the `markdown_it` package."""
    return {
        ((node.module or ""), alias.name)
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        and (node.module or "").split(".")[0] == "markdown_it"
        for alias in node.names
    }


def _roots(
    tree: ast.Module, imported: set[str]
) -> tuple[dict[str, str], dict[str, int]]:
    """Local names bound to a markdown-it object, and the arity of each call.

    Two bindings count. A direct construction (`state = StateCore(...)`) names the
    class it came from; a loop over an attribute of an already-tracked object
    (`for token in state.tokens`) names the element position it walks, so the
    attributes read off the loop variable are attributed to the sequence rather
    than lost.
    """
    roots: dict[str, str] = {}
    arity: dict[str, int] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Call):
            continue
        function = node.value.func
        if not isinstance(function, ast.Name) or function.id not in imported:
            continue
        arity[function.id] = len(node.value.args)
        for target in node.targets:
            if isinstance(target, ast.Name):
                roots[target.id] = function.id
    for node in ast.walk(tree):
        if not isinstance(node, ast.For) or not isinstance(node.target, ast.Name):
            continue
        walked = _dotted(node.iter) if isinstance(node.iter, ast.Attribute) else None
        if walked and walked[0] in roots:
            roots[node.target.id] = f"{roots[walked[0]]}.{'.'.join(walked[1])}[]"
    return roots, arity


def guard_access(tree: ast.Module, imported: set[str]) -> set[str]:
    """Every attribute chain the guard reads off a markdown-it object."""
    roots, _ = _roots(tree, imported)
    reads: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Attribute):
            continue
        flattened = _dotted(node)
        if flattened and flattened[0] in roots:
            reads.add(f"{roots[flattened[0]]}.{'.'.join(flattened[1])}")
    return reads


def guard_arity(tree: ast.Module, imported: set[str]) -> dict[str, int]:
    return _roots(tree, imported)[1]


def guard_tree() -> ast.Module:
    return ast.parse(GUARD.read_text(encoding="utf-8"))


# --- resolving that surface against the installed library --------------------


def live_classes(imports: set[tuple[str, str]]) -> dict[str, Any]:
    """Import every derived name, by the module path the guard itself uses."""
    resolved: dict[str, Any] = {}
    for module_path, name in sorted(imports):
        module = importlib.import_module(module_path)
        resolved[name] = getattr(module, name)
    return resolved


def live_roots(classes: dict[str, Any]) -> dict[str, Any]:
    """Build the objects the guard builds, so the chains are walked for real.

    This harness necessarily uses part of the surface under test to construct
    the state at all. That is not a blind spot: a break there raises here, and a
    raised harness is a failed test naming the attribute that moved.
    """
    parser = classes["MarkdownIt"]("commonmark")
    state = classes["StateCore"](SAMPLE, parser, {})
    parser.core.process(state)
    block = classes["StateBlock"](state.src, parser, state.env, [])
    return {"MarkdownIt": parser, "StateCore": state, "StateBlock": block}


def walk_chain(roots: dict[str, Any], chain: str) -> tuple[bool, str]:
    """Resolve one recorded chain, reporting the exact step that stopped resolving."""
    root, _, rest = chain.partition(".")
    if root not in roots:
        return False, f"{chain}: no live object for root {root!r}"
    current = roots[root]
    walked = root
    for step in rest.split("."):
        name = step[:-2] if step.endswith("[]") else step
        if not hasattr(current, name):
            return False, f"{chain}: {walked} has no attribute {name!r}"
        current = getattr(current, name)
        walked = f"{walked}.{name}"
        if step.endswith("[]"):
            if not current:
                return False, f"{chain}: {walked} is empty, so no element to read"
            current = current[0]
            walked = f"{walked}[0]"
    return True, walked


# --- reading the declared dependency and the published install command --------


def declared_dependencies() -> list[str]:
    config = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    return list(config["project"]["dependencies"])


def declared_dev_dependencies() -> list[str]:
    config = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    return list(config["project"]["optional-dependencies"]["dev"])


def requirement_named(requirements: list[str], expected: str) -> str:
    matches = [
        requirement
        for requirement in requirements
        if split_requirement(requirement)[0].lower().replace("_", "-")
        == expected.lower().replace("_", "-")
    ]
    if len(matches) != 1:
        raise AssertionError(f"expected one {expected} requirement, got {matches}")
    return matches[0]


def split_requirement(requirement: str) -> tuple[str, tuple[tuple[str, str], ...]]:
    """Split `name>=3,<5` into its distribution name and version clauses.

    Hand-rolled because `packaging` is not a dependency of this repository, and
    deliberately narrow: an unrecognised shape raises instead of parsing to an
    empty clause list, which would let a specifier pass every check below by
    being unreadable rather than by being right.
    """
    if ";" in requirement or "[" in requirement:
        raise ValueError(f"unsupported requirement shape: {requirement!r}")
    match = re.match(r"^(?P<name>[A-Za-z0-9._-]+)\s*(?P<rest>.*)$", requirement.strip())
    if match is None:
        raise ValueError(f"unparseable requirement: {requirement!r}")
    clauses: list[tuple[str, str]] = []
    for piece in match.group("rest").split(","):
        piece = piece.strip()
        if not piece:
            continue
        clause = VERSION_CLAUSE.match(piece)
        if clause is None:
            raise ValueError(f"unparseable version clause {piece!r} in {requirement!r}")
        clauses.append((clause.group("op"), clause.group("version").strip()))
    return match.group("name"), tuple(clauses)


def release(version: str) -> tuple[int, ...]:
    match = NUMERIC_RELEASE.match(version)
    if match is None:
        raise ValueError(f"no numeric release in version {version!r}")
    return tuple(int(part) for part in match.group(0).split("."))


def satisfies(version: str, clauses: tuple[tuple[str, str], ...]) -> list[str]:
    """Return the clauses `version` violates; an unsupported operator raises."""
    installed = release(version)
    violated: list[str] = []
    for operator, bound in clauses:
        limit = release(bound)
        width = max(len(installed), len(limit))
        left = installed + (0,) * (width - len(installed))
        right = limit + (0,) * (width - len(limit))
        if operator == ">=":
            ok = left >= right
        elif operator == ">":
            ok = left > right
        elif operator == "<=":
            ok = left <= right
        elif operator == "<":
            ok = left < right
        elif operator == "==":
            ok = left == right
        elif operator == "!=":
            ok = left != right
        else:
            raise ValueError(f"unsupported version operator {operator!r}")
        if not ok:
            violated.append(f"{operator}{bound}")
    return violated


def installed_version(distribution: str, module_name: str) -> str:
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        # A vendored copy has no distribution metadata but still reports its own
        # version, and the question here is which code is imported.
        return str(importlib.import_module(module_name).__version__)


def installed_distribution_version(name: str) -> str | None:
    """The installed version of `name`, or `None` when it is not installed."""
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def classify_dev_pins(
    requirements: list[str],
    installed: Callable[[str], str | None],
) -> tuple[list[str], list[str]]:
    """Split declared `==` dev pins into drifted ones and absent ones.

    Pure and host-independent by construction: the only source of installed
    versions is the injected `installed` lookup, which returns `None` for a
    package that is not present. That is the whole point of the extraction
    (`EFF-01`). The comparison used to live inline in the live-host test, where
    both of its branches were host state: on a host whose pins all match, the
    test passed without exercising the comparison at all, so inverting the
    comparison left the suite green and no third party could decide from the
    tree that the check existed. Driven through a stub lookup below, the same
    inversion reddens a named test on any host.

    A requirement that is not a single `==` clause, and an empty subject set,
    are rejected by name rather than classified: neither is a drift, and
    silently reporting one as a mismatch would fabricate host state that does
    not exist.
    """
    if not requirements:
        raise ValueError(
            "DEV_DEPENDENCY_SUBJECT_EMPTY: the manifest-derived dev dependency "
            "subject set is empty; there is no toolchain contract to check"
        )
    mismatches: list[str] = []
    missing: list[str] = []
    for requirement in requirements:
        name, clauses = split_requirement(requirement)
        if len(clauses) != 1 or clauses[0][0] != "==":
            raise ValueError(
                f"DEV_DEPENDENCY_NOT_EXACT: {name} must use one == pin, "
                f"got {list(clauses)}"
            )
        pin = clauses[0][1]
        found = installed(name)
        if found is None:
            missing.append(f"{name}=={pin}")
        elif found != pin:
            mismatches.append(f"{name} is pinned to {pin} but {found} is installed")
    return mismatches, missing


def readme_install_block() -> list[str]:
    """The fenced block under README's `## Installation` heading."""
    lines = README.read_text(encoding="utf-8").splitlines()
    start = lines.index("## Installation")
    fences = [
        index
        for index, line in enumerate(lines[start:], start)
        if line.startswith("```")
    ]
    return lines[fences[0] + 1 : fences[1]]


def published_commands() -> dict[str, str]:
    """The install command each publisher prints, keyed by the file printing it."""
    commands: dict[str, str] = {}
    block = [
        line.strip() for line in readme_install_block() if PIP_INSTALL.search(line)
    ]
    if len(block) == 1:
        commands["README.md"] = block[0]
    install_sh = INSTALL_SH.read_text(encoding="utf-8")
    published = INSTALL_SH_PUBLISHED.findall(install_sh)
    if len(published) == 1:
        commands["install.sh"] = published[0].strip()
    # The third publisher, and the one that matters most: the guard's own
    # ImportError message is read at the single moment the guard will not start.
    # It shipped naming a bare `pip` while the other two named the interpreter,
    # so an operator following the instruction they were actually shown landed
    # in the failure the instruction exists to end.
    guard_lines = [
        line.strip().strip('",')
        for line in GUARD.read_text(encoding="utf-8").splitlines()
        if PIP_INSTALL.search(line) and not line.lstrip().startswith("#")
    ]
    if len(guard_lines) == 1:
        commands["finding_guard.py"] = guard_lines[0].split("Install it with: ")[-1]
    return commands


class PrivateSurfaceTests(unittest.TestCase):
    """`IV-06`: the guard's private markdown-it surface, derived and resolved."""

    def setUp(self) -> None:
        self.tree = guard_tree()
        self.imports = guard_imports(self.tree)
        self.imported = {name for _, name in self.imports}

    def test_the_recorded_imports_are_exactly_the_guard_s_imports(self) -> None:
        """Both directions, so neither half can go stale silently.

        A dropped import means the recorded surface is wider than the guard's and
        the extra entry is guarding nothing; a new import means the guard reaches
        somewhere nobody resolved against the installed library. The non-empty
        assertion is what stops the pair passing with both sides emptied.
        """
        self.assertTrue(
            self.imports,
            "the AST derivation found no markdown_it import at all — that is a "
            "broken derivation, not a guard with nothing to check",
        )
        self.assertEqual(set(RECORDED_IMPORTS), self.imports)

    def test_the_recorded_attribute_reads_are_exactly_the_guard_s(self) -> None:
        """The same contract for attribute chains, including the token loop.

        `StateCore.tokens[].type` is reached through a loop variable rather than
        off a constructed object, and it is as private as `bMarks`: a derivation
        that only followed direct bindings would silently omit it.
        """
        derived = guard_access(self.tree, self.imported)
        self.assertTrue(
            derived,
            "the AST derivation found no attribute read on any markdown_it "
            "object — the derivation is broken",
        )
        self.assertEqual(set(RECORDED_ACCESS), derived)

    def test_the_recorded_arity_is_exactly_what_the_guard_passes(self) -> None:
        derived = guard_arity(self.tree, self.imported)
        self.assertTrue(derived, "no markdown_it construction found in the guard")
        self.assertEqual(RECORDED_ARITY, derived)

    def test_every_imported_name_resolves_in_the_installed_library(self) -> None:
        """Two of the three are module paths under `rules_*`, which is the risk."""
        for module_path, name in sorted(self.imports):
            with self.subTest(name=f"{module_path}.{name}"):
                module = importlib.import_module(module_path)
                self.assertTrue(
                    hasattr(module, name),
                    f"{module_path} no longer exports {name!r}; the guard imports "
                    f"it at module scope and exits on its first line without it",
                )

    def test_every_attribute_the_guard_reads_resolves_on_a_live_parse(self) -> None:
        """The early warning the version ceiling cannot give.

        Resolution is done on real objects built the way `_read_markdown` builds
        them, so an attribute that survives as a name but stops being populated
        by the core pipeline is still visible here.
        """
        classes = live_classes(self.imports)
        roots = live_roots(classes)
        version = installed_version("markdown-it-py", "markdown_it")
        for chain in sorted(guard_access(self.tree, self.imported)):
            with self.subTest(chain=chain):
                resolved, detail = walk_chain(roots, chain)
                self.assertTrue(resolved, f"markdown-it-py {version}: {detail}")

    def test_every_constructor_accepts_the_positional_arity_the_guard_passes(
        self,
    ) -> None:
        """A moved parameter breaks the guard as completely as a deleted attribute."""
        classes = live_classes(self.imports)
        for name, count in sorted(guard_arity(self.tree, self.imported).items()):
            with self.subTest(constructor=name):
                signature = inspect.signature(classes[name])
                try:
                    signature.bind(*[None] * count)
                except TypeError as mismatch:
                    self.fail(
                        f"{name}{signature} no longer accepts the {count} "
                        f"positional argument(s) the guard passes: {mismatch}"
                    )

    def test_the_guard_state_carries_the_line_marks_the_guard_indexes(self) -> None:
        """`bMarks`/`eMarks`/`lineMax` must agree, not merely exist.

        The line array is built by slicing `src` between the two mark arrays for
        every index below `lineMax`. Attributes that resolve while disagreeing on
        length would give the guard a truncated document with no error at all,
        which is the failure a pure `hasattr` sweep cannot see.

        The oracle splits on `\\n` rather than with `str.splitlines()`, and not
        only to keep the retired line model out of this file: `SAMPLE` is plain
        ASCII, so the two agree here, and splitting on the character CommonMark
        actually breaks on says what is being asserted.
        """
        classes = live_classes(self.imports)
        block = live_roots(classes)["StateBlock"]
        self.assertGreaterEqual(len(block.bMarks), block.lineMax)
        self.assertGreaterEqual(len(block.eMarks), block.lineMax)
        rebuilt = [
            SAMPLE[block.bMarks[index] : block.eMarks[index]]
            for index in range(block.lineMax)
        ]
        self.assertEqual(SAMPLE.rstrip("\n").split("\n"), rebuilt)


class DeclaredDependencyTests(unittest.TestCase):
    """`IV-06`: the declared range, and its agreement with the running one."""

    def setUp(self) -> None:
        self.dependencies = declared_dependencies()

    def test_the_runtime_dependency_list_names_both_production_parsers(
        self,
    ) -> None:
        names = {
            split_requirement(requirement)[0].lower().replace("_", "-")
            for requirement in self.dependencies
        }
        self.assertEqual({"markdown-it-py", "pyyaml"}, names)

    def test_the_dependency_carries_a_ceiling(self) -> None:
        """`IV-06`: unbounded above, on every skill's mandatory path, with no fallback."""
        for requirement in self.dependencies:
            name, clauses = split_requirement(requirement)
            with self.subTest(name=name):
                self.assertTrue(clauses, f"{name} declares no version bound at all")
                upper = [clause for clause in clauses if clause[0] in {"<", "<=", "=="}]
                self.assertTrue(
                    upper,
                    f"{name} is bounded below but not above: {clauses}. A major release "
                    "may move the parser surface this repository relies on",
                )

    def test_the_installed_version_satisfies_the_declared_range(self) -> None:
        """A ceiling excluding the version that runs the suite is not a ceiling.

        This is what stops the bound being tightened to a number nobody runs:
        the range is compared against the interpreter executing this test, not
        against a version recorded in prose.
        """
        modules = {"markdown-it-py": "markdown_it", "pyyaml": "yaml"}
        for requirement in self.dependencies:
            name, clauses = split_requirement(requirement)
            normalized = name.lower().replace("_", "-")
            version = installed_version(name, modules[normalized])
            violated = satisfies(version, clauses)
            with self.subTest(name=name):
                self.assertEqual(
                    [],
                    violated,
                    f"installed {name} {version} violates its own declared bound(s) "
                    f"{violated}; the suite is being run against a version "
                    "pyproject.toml says is unsupported",
                )

    @assertion_subject("prose-contract")
    def test_pyyaml_is_imported_by_the_production_session_reader(self) -> None:
        reader = ROOT / "brain-memory" / "setup" / "session_quality.py"
        source = reader.read_text(encoding="utf-8")
        imports = {
            node.names[0].name
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Import) and node.names
        }
        self.assertIn("yaml", imports)
        requirement_named(self.dependencies, "PyYAML")

    def test_the_installed_dev_tools_match_the_declared_exact_pins(self) -> None:
        """The gate must use the exact dev toolchain declared by the manifest.

        Host-dependent by nature and unchanged in behaviour: it fails on a real
        drift and skips when the toolchain is absent. What decides whether the
        comparison itself is right is `DevPinClassificationTests` below, which
        drives the same `classify_dev_pins` with a stub lookup.
        """
        requirements = declared_dev_dependencies()
        self.assertTrue(
            requirements,
            "the manifest-derived dev dependency subject set is empty; "
            "there is no toolchain contract to check",
        )
        mismatches, missing = classify_dev_pins(
            requirements, installed_distribution_version
        )
        if mismatches:
            self.fail("DEV_DEPENDENCY_MISMATCH: " + "; ".join(mismatches))
        if missing:
            self.skipTest("DEV_DEPENDENCY_MISSING: " + ", ".join(sorted(missing)))


class DevPinClassificationTests(unittest.TestCase):
    """`EFF-01`: the dev-pin comparison, decidable from the tree on any host.

    Every assertion here drives `classify_dev_pins` with a stub lookup, so none
    of them consults the host and none of them can skip. Inverting the
    comparison inside `classify_dev_pins` reddens this class whether or not the
    declared toolchain is installed, which is the reading the live-host test
    above cannot give.
    """

    def test_a_matching_pin_is_neither_a_mismatch_nor_missing(self) -> None:
        self.assertEqual(
            ([], []),
            classify_dev_pins(["ruff==0.16.0"], {"ruff": "0.16.0"}.get),
        )

    def test_a_drifted_pin_is_one_mismatch_naming_both_versions(self) -> None:
        mismatches, missing = classify_dev_pins(
            ["ruff==0.16.0"], {"ruff": "0.16.2"}.get
        )
        self.assertEqual([], missing)
        self.assertEqual(1, len(mismatches), mismatches)
        for subject in ("ruff", "0.16.0", "0.16.2"):
            with self.subTest(subject=subject):
                self.assertIn(subject, mismatches[0])

    def test_an_absent_package_is_missing_and_never_a_mismatch(self) -> None:
        """A host without the toolchain must not report a fabricated drift."""
        self.assertEqual(
            ([], ["ruff==0.16.0"]),
            classify_dev_pins(["ruff==0.16.0"], lambda name: None),
        )

    def test_absent_and_drifted_packages_stay_in_their_own_lists(self) -> None:
        mismatches, missing = classify_dev_pins(
            ["ruff==0.16.0", "mypy==2.3.0"],
            {"ruff": "0.16.2"}.get,
        )
        self.assertEqual(["mypy==2.3.0"], missing)
        self.assertEqual(1, len(mismatches), mismatches)
        self.assertIn("ruff", mismatches[0])

    def test_a_requirement_with_two_clauses_is_rejected_by_name(self) -> None:
        """Not exact, so not classifiable: naming it beats calling it a drift."""
        with self.assertRaises(ValueError) as rejected:
            classify_dev_pins(["ruff>=0.16,<0.17"], {"ruff": "0.16.2"}.get)
        self.assertIn("DEV_DEPENDENCY_NOT_EXACT", str(rejected.exception))
        self.assertIn("ruff", str(rejected.exception))

    def test_an_empty_subject_set_is_rejected_rather_than_vacuously_clean(
        self,
    ) -> None:
        """An empty `dev` list would otherwise return `([], [])` and read clean."""
        with self.assertRaises(ValueError) as rejected:
            classify_dev_pins([], {"ruff": "0.16.0"}.get)
        self.assertIn("empty", str(rejected.exception))


class InstallInstructionTests(unittest.TestCase):
    """`IV-11` and `IV-16`: what the install instruction says, and to which Python."""

    def setUp(self) -> None:
        self.install_sh = INSTALL_SH.read_text(encoding="utf-8")
        self.dependency = split_requirement(
            requirement_named(declared_dependencies(), "markdown-it-py")
        )[0]
        probes = INSTALL_SH_PROBE.findall(self.install_sh)
        self.assertEqual(
            1,
            len(probes),
            "install.sh must probe the interpreter for the dependency exactly "
            f"once; found {probes}",
        )
        self.interpreter = probes[0]

    def test_readme_publishes_an_install_command_for_the_declared_dependency(
        self,
    ) -> None:
        """`IV-11`: this block shipped with no assertion, so deleting it was free.

        The dependency is read out of `pyproject.toml` rather than spelled again,
        so renaming or replacing the declared package makes README stale here
        instead of quietly leaving an instruction for a package nobody depends on.
        """
        commands = published_commands()
        self.assertIn(
            "README.md",
            commands,
            "README's ## Installation block must contain exactly one "
            "`pip install` line naming the runtime dependency",
        )
        self.assertIn(self.dependency, commands["README.md"])

    def test_the_published_command_targets_the_interpreter_install_sh_probes(
        self,
    ) -> None:
        """`IV-16`: a bare `pip` need not belong to that interpreter.

        Measured on this checkout: `pip install markdown-it-py` succeeds and
        `python3 -c "import markdown_it"` still fails, so an operator follows the
        documented instruction exactly and the guard will not start. The prefix
        is derived from install.sh's own probe, so changing the interpreter it
        checks forces both published commands to follow.
        """
        expected = f"{self.interpreter} -m pip install"
        for publisher, command in sorted(published_commands().items()):
            with self.subTest(publisher=publisher):
                self.assertTrue(
                    command.startswith(expected),
                    f"{publisher} publishes {command!r}, which does not install "
                    f"into the interpreter install.sh probes ({expected!r})",
                )

    def test_every_publisher_of_the_install_command_agrees(self) -> None:
        """Three publishers, one instruction; a reader who follows any of them
        must land in the same place.

        Written as two publishers and shipped that way, which is how the third
        survived: `references/finding_guard.py`'s ImportError message still named
        a bare `pip` after `IV-16` moved the other two to `python3 -m pip`. The
        set is asserted so a fourth publisher cannot appear unnoticed either.
        """
        commands = published_commands()
        self.assertEqual(
            {"README.md", "install.sh", "finding_guard.py"},
            set(commands),
            f"every publisher must carry exactly one install command: {commands}",
        )
        self.assertEqual(
            {"python3 -m pip install markdown-it-py"},
            set(commands.values()),
            f"the published commands disagree: {commands}",
        )

    def test_readme_says_why_the_dependency_is_a_runtime_dependency(self) -> None:
        """The second half of `IV-11`: the paragraph beside the block had no guard
        either.

        It carries the reason the install step exists — a runtime dependency with
        no fallback, whose absence stops the guard on its first line — and that is
        the part a reader needs to know before deciding to skip the line. Its
        subjects are the guard's real filename and the script that warns, both
        checked to exist so a rename cannot leave the text pointing at nothing.
        """
        text = README.read_text(encoding="utf-8")
        self.assertTrue(GUARD.is_file())
        self.assertTrue(INSTALL_SH.is_file())
        installation = text.split("## Installation", 1)
        self.assertEqual(2, len(installation), "README has no ## Installation section")
        section = installation[1].split("\n## ", 1)[0]
        for subject in (GUARD.name, INSTALL_SH.name, self.dependency, "runtime"):
            with self.subTest(subject=subject):
                self.assertIn(subject, section)


if __name__ == "__main__":
    unittest.main()
