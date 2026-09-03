"""One home for the toolkit version: version.txt, CHANGELOG.md, and CLAUDE.md must agree,
and AGENTS.md must never carry its own literal copy of the number (CR-07).

The same "one fact, several copies" shape covers the quality-gate command block, which is
duplicated across CLAUDE.md, AGENTS.md, README.md and the CI workflow. IMPL-22 had to move a
coverage flag and two floors through all four; the card asserted this module already proved
those copies agree, and it did not — only the semver was covered. That gap is the silent-loss
class this repository keeps paying for, so the guard below is derived from the invariant
(every documented copy is the same block, and CI runs those same commands) rather than from
the copies that happen to match today.

A third instance of the same "fact its own tooling contradicts" class (`IV-01`): `CLAUDE.md`
named `test_quality_gate_blocks_agree` as the guard requiring the three gate blocks
byte-identical, but no test of that name exists anywhere in the repository — the real guard
is `test_every_documented_gate_block_copy_is_identical`, just above. `CLAUDE.md` is injected
as the binding instruction file for every session, so a stale name here is not a doc nit; an
agent told to reason about the guard greps, finds nothing, and may conclude it is absent. The
guard below generalises the fix into a check derived from the files themselves — every
`test_*` identifier named in a code span in `CLAUDE.md`, `AGENTS.md` and `README.md` must
resolve to a test actually defined under `tests/` — so the next drift is a red suite instead
of a wrong instruction.
"""

from __future__ import annotations

import ast
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.contract_support import section_body
from tools.skill_payload_budget import TARGET_BYTES, TARGET_EXEMPTIONS


ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"\b\d+\.\d+\.\d+\b")
CHANGELOG_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\] - ", re.MULTILINE)
CLAUDE_CURRENT_VERSION = re.compile(r"^- Version: `(\d+\.\d+\.\d+)`\.$", re.MULTILINE)

GATE_DOCS = ("CLAUDE.md", "AGENTS.md", "README.md")
# The gate fence is still selected by the command that runs the suite under
# coverage — `GATE_RUNNER` starts one child per test module and every child is its
# own `coverage run --branch`, which is what `CONCURRENT_RUNNER_DISCLOSURE` states
# inside the block. Selection stays content-based rather than positional, and a
# second `coverage run` fence in any doc is still the assertion below rather than
# a diff.
GATE_ANCHOR = "coverage run"
# One home for the runner path: the published block, the workflow step and the
# regressions below all read it from here.
GATE_RUNNER = "tools/concurrent_test_run.py"
DISPATCHER = ROOT / "tools" / "lifecycle_gate_dispatch.py"
BASH_FENCE = re.compile(r"^```bash\n(.*?)^```", re.MULTILINE | re.DOTALL)
# Both shapes the workflow uses to run a published Python gate command: the
# coverage floors, and the concurrent suite runner that feeds them. Widening this
# is what keeps the runner step bound to the docs — a command the pattern does not
# match is a command no copy has to publish.
WORKFLOW_RUN = re.compile(
    rf"^\s*run: (python (?:-m coverage|{re.escape(GATE_RUNNER)})[^\n]*)$",
    re.MULTILINE,
)
TOOLS_README = ROOT / "design-prototype" / "tools" / "README.md"
NODE_22_COVERAGE_PRECONDITION = (
    "# Node.js 22 must be selected on PATH for comparable native coverage."
)
NODE_22_RUNNER_PRECONDITION = "# Node 22 must be on PATH: this suite shells out to node and refuses any other major."
# IMPL-37 (`docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-06`): the
# block's Node half named three runtime preconditions and its Python half none, while the
# same block runs eleven `python3` commands and four coverage floors. Asserted the same way
# as the Node preconditions above: presence in every copy, an ordering index assertion
# against the first Python gate command, and a removal mutation row.
# IMPL-32 (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-15`):
# the second line used to end "clear both before running", and following it literally on a host
# whose project virtualenv is empty makes the block's own lossless guard unrunnable — the ambient
# `PYTHONPATH` is what supplies `markdown_it`. The diagnosis was right and the imperative was
# unconditional, so it now carries its own verify-and-restore step. The whole thing stays one
# constant: the three copies are compared byte-for-byte, so a conditional in two of them is a
# red run rather than a host-specific trap.
PYTHON_RUNTIME_PRECONDITION = (
    "# Python 3.12+ (pyproject's requires-python) must resolve first, with the pinned "
    "ruff and coverage installed for it.\n"
    "# An inherited VIRTUAL_ENV or PYTHONPATH from another project silently swaps that "
    "interpreter: clear both, then\n"
    '# confirm `python3 -c "import markdown_it, coverage"` still resolves and restore '
    "them if it does not — where the\n"
    "# project virtualenv is empty, that inherited PYTHONPATH is what supplies "
    "markdown_it, coverage, ruff and mypy."
)
# IMPL-09 (`docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-03`):
# the documented block never said `npm run test` on Node 22 spawns a second, nested
# full-suite run through `runCoveragePackageCommand` — the exact configuration the docs
# mandate is the one that can hang. Asserted the same way as
# `NODE_22_COVERAGE_PRECONDITION` just above: presence in every block, an ordering index
# assertion, and a removal mutation row.
NESTED_COVERAGE_DISCLOSURE = (
    "# On Node 22 this command spawns a nested full-suite coverage run bounded at "
    "300000 ms; every other major skips it."
)
# What replaced the single-process `unittest discover` run. It is the block's own
# statement of where `coverage run` went: into one child per test module. Asserted
# rather than left as decoration, because `GATE_ANCHOR` selects the fence by it.
CONCURRENT_RUNNER_DISCLOSURE = (
    "# One process per test module, each its own coverage run --branch, combined "
    "into one dataset."
)

# Instruction files injected as binding context every session; a `test_*` name they name
# in a code span but that resolves to nothing is a wrong instruction, not a doc nit (IV-01).
INSTRUCTION_DOCS = ("CLAUDE.md", "AGENTS.md", "README.md")
CODE_SPAN_TEST_NAME = re.compile(r"`(test_[a-z0-9_]+)`")
DEFINED_TEST_NAME = re.compile(r"^\s*def (test_[a-z0-9_]+)", re.MULTILINE)

# CR-37: each document's skill inventory lives under its own heading. Reading that
# heading's own region (`section_body`, shared with the sibling contract-test family)
# rather than the whole file is the fix for the false negative CR-37 measured: a
# whole-file search for `review-cycle` in CLAUDE.md passed even when its `## Skill
# map` table omitted it, because the substring also occurs in the gate block's
# `review-cycle-phase-contract.py` coverage floor — a mention nowhere near the actual
# inventory.
SKILL_INVENTORY_REGIONS = {
    "README.md": "## Skills",
    "AGENTS.md": "## Skills",
    "CLAUDE.md": "## Skill map",
}
FAMILIES_FIXTURE = ROOT / "tests" / "fixtures" / "skill-behaviour" / "families.json"
PACKAGE_NAME = "plumbrule"
PROJECT_NAME = re.compile(r'^name = "([^"]+)"$', re.MULTILINE)

# IV-14: the same "one fact, several copies" shape for the payload budget. All three gate
# documents described the target's exemption list in prose; the round that added a second
# entry updated two of them and left AGENTS.md asserting "one reviewed exemption
# (`design-prototype`)" while the dict held two, and nothing noticed — `GATE_DOCS` above
# pins the bash fence only, and `tests/test_skill_payload_budget.py` opens no document.
# The region is read with `section_body` for the reason CR-37 measured: a whole-file
# search on AGENTS.md finds `vault-review` in its `## Skills` table, so a whole-file guard
# passes on exactly the defect this exists to catch.
BUDGET_REGIONS = {
    "CLAUDE.md": "## Quality gates",
    "AGENTS.md": "## Quality gates",
    "README.md": "## Development",
}
EXEMPTION_SOURCE_OF_TRUTH = "TARGET_EXEMPTIONS"

# IMPL-19: `.github/workflows/tests.yml` has never produced a job, so the block a
# contributor runs locally is what actually gates a release. `read_gate_blocks` compares the
# bash fence only, so that promise — and the workflow-scoped read command that keeps the
# claim checkable — lived nowhere a test would notice its removal. The subject is the gate
# region's prose for the reason IV-14 measured one level down: `CLAUDE.md`'s `## Current
# state` names both commands, so a whole-file search passes on exactly the defect this
# exists to catch.
RELEASE_GATE_MARKERS = (
    "is the release gate until a `tests.yml` run reports `jobs.total_count > 0`",
    "gh api repos/:owner/:repo/actions/workflows/tests.yml/runs",
    "never whole-account `gh run list`",
)
FENCED_BLOCK = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)

# IMPL-30 (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-08`):
# the payload target is a fourth "one fact, several copies" instance. `TARGET_BYTES` was raised
# 33,000 -> 37,000 at commit 18ede85 and all three gate documents kept publishing 33,000, so a
# reader following the repository's own instruction files concluded four skills were over target
# while the tool exited 0. No test in `tests/` opened either copy. The subject is derived from
# `TARGET_BYTES`, never a literal, so the next raise moves this guard with the constant.
PUBLISHED_TARGET = re.compile(r"target(?: is|:) ([0-9][0-9,]*) bytes")

# IMPL-31 (`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-09`):
# the same shape one level up. `CLAUDE.md`'s `## Current state` publishes the context-family
# ledger in prose, the fixture holds it, and nothing compared them — so the paragraph went on
# asserting ceilings two families' live maxima already exceeded. Both the figures and the commit
# that moved them are bound: the raise commit `CLAUDE.md` names must be the one the fixture's own
# `headroom_rule` names, so the two provenances cannot drift apart either.
CONTEXT_BUDGET_FIXTURE = ("tests", "fixtures", "skill-behaviour", "context-budget.json")
CONTEXT_LEDGER_REGION = "## Current state"
# Soft-wrap tolerant on purpose: the ledger is one Markdown paragraph, so a claim routinely
# straddles a line break and a space-literal pattern would silently stop matching after a reflow.
CONTEXT_LEDGER_CLAIM = re.compile(
    r"`(review|delivery|experience|design|memory)`\s+is\s+([\d,]+)\s+B\s+against\s+a\s+"
    r"([\d,]+)\s+B\s+ceiling"
)
CONTEXT_LEDGER_RAISE = re.compile(
    r"commit\s+`([0-9a-f]{7,40})`\s+raised\s+four\s+family\s+ceilings"
)
# The two families the cutover paragraph is about: deleting their figures must be a defect, not a
# vacuous pass.
CONTEXT_LEDGER_REQUIRED = ("review", "delivery")


def published_target_defects(root: Path, target_bytes: int) -> dict[str, str]:
    """One message per gate document whose published skill-body target is not `target_bytes`.

    Read from the budget region's prose for the reason IV-14 measured: the gate fence inside
    `## Quality gates` carries no target figure, and a whole-file read would pick up any number
    a future section happens to phrase the same way.
    """
    defects: dict[str, str] = {}
    for document in BUDGET_REGIONS:
        region = read_budget_region(root, document)
        published = PUBLISHED_TARGET.findall(region)
        if not published:
            defects[document] = (
                f"{document}: its budget region publishes no skill-body target figure, "
                f"while TARGET_BYTES is {target_bytes:,}"
            )
            continue
        wrong = sorted(
            {
                value
                for value in published
                if int(value.replace(",", "")) != target_bytes
            }
        )
        if wrong:
            defects[document] = (
                f"{document}: its budget region publishes target {', '.join(wrong)} bytes "
                f"while TARGET_BYTES is {target_bytes:,}"
            )
    return defects


def context_ledger_defects(root: Path) -> list[str]:
    """Every disagreement between `CLAUDE.md`'s context ledger and the budget fixture."""
    fixture = json.loads(
        root.joinpath(*CONTEXT_BUDGET_FIXTURE).read_text(encoding="utf-8")
    )
    families = fixture["families"]
    region = section_body(
        (root / "CLAUDE.md").read_text(encoding="utf-8"), CONTEXT_LEDGER_REGION
    )
    claimed = {
        name: (maximum, ceiling)
        for name, maximum, ceiling in CONTEXT_LEDGER_CLAIM.findall(region)
    }
    defects: list[str] = [
        f"CLAUDE.md: its context ledger publishes no figures for `{name}`"
        for name in CONTEXT_LEDGER_REQUIRED
        if name not in claimed
    ]
    for name, (maximum, ceiling) in sorted(claimed.items()):
        live = families[name]
        if int(maximum.replace(",", "")) != live["measured_max_bytes"]:
            defects.append(
                f"CLAUDE.md: `{name}` maximum {maximum} B, fixture "
                f"{live['measured_max_bytes']:,} B"
            )
        if int(ceiling.replace(",", "")) != live["ceiling_bytes"]:
            defects.append(
                f"CLAUDE.md: `{name}` ceiling {ceiling} B, fixture "
                f"{live['ceiling_bytes']:,} B"
            )
    raised = CONTEXT_LEDGER_RAISE.search(region)
    if raised is None:
        defects.append(
            "CLAUDE.md: its context ledger names no commit for the ceiling raise"
        )
    elif raised.group(1) not in fixture["headroom_rule"]:
        defects.append(
            f"CLAUDE.md: it names ceiling-raise commit {raised.group(1)}, which the "
            "fixture's headroom_rule does not"
        )
    return defects


def read_budget_region(root: Path, document: str) -> str:
    """The budget region's PROSE — the section body with its fenced blocks removed.

    Measured by `PROBE-C4b`: `## Quality gates` contains the gate command block, and that
    block runs `cd design-prototype/tools`. A region search that keeps the fence therefore
    finds the skill name `design-prototype` in every one of these documents whatever their
    prose says, so a document naming the wrong exemption passed. That is CR-37's
    whole-file false negative one level down — the mention is inside the right heading and
    still nowhere near the claim.
    """
    text = (root / document).read_text(encoding="utf-8")
    return FENCED_BLOCK.sub("", section_body(text, BUDGET_REGIONS[document]))


def budget_region_defects(root: Path, exemptions: set[str]) -> dict[str, str]:
    """One message per gate document whose budget region is neither complete nor deferring.

    Two ways to be right, because both are honest: name every live exemption, or name the
    dict that holds them and stop restating the list. The subject set is derived from
    `TARGET_EXEMPTIONS` itself, so an entry added or removed later moves this guard with
    it — never a literal count, which is the regression smell that produced IV-14.
    """
    defects: dict[str, str] = {}
    for document in BUDGET_REGIONS:
        region = read_budget_region(root, document)
        if EXEMPTION_SOURCE_OF_TRUTH in region:
            continue
        missing = sorted(name for name in exemptions if name not in region)
        if missing:
            defects[document] = (
                f"{document}: its budget region neither names "
                f"{EXEMPTION_SOURCE_OF_TRUTH} as the source of truth nor names the live "
                f"exemption(s) {missing}"
            )
    return defects


def release_gate_defects(root: Path) -> dict[str, str]:
    """One message per gate document whose own gate region omits a release-gate marker.

    Per document rather than by identity of one copy: the three regions are not compared to
    each other anywhere in this module's prose guards, so deleting the paragraph from
    `README.md` alone must be reported as `README.md` and not absorbed by its two siblings.
    """
    defects: dict[str, str] = {}
    for document in BUDGET_REGIONS:
        region = read_budget_region(root, document)
        missing = [marker for marker in RELEASE_GATE_MARKERS if marker not in region]
        if missing:
            defects[document] = (
                f"{document}: its gate region omits the release-gate statement(s) {missing}"
            )
    return defects


def read_discovered_skills(root: Path) -> set[str]:
    """Every skill directory name the repository actually has, derived rather than
    hand-maintained: one entry per `*/SKILL.md`."""
    return {p.parent.name for p in sorted(root.glob("*/SKILL.md"))}


def read_skill_inventory_region(root: Path, document: str) -> str:
    text = (root / document).read_text(encoding="utf-8")
    return section_body(text, SKILL_INVENTORY_REGIONS[document])


def fixture_group_labels() -> frozenset[str]:
    """The public inventory vocabulary, derived from the one family fixture."""
    fixture = json.loads(FAMILIES_FIXTURE.read_text(encoding="utf-8"))
    return frozenset({*fixture["families"], "unassigned"})


def documented_group_labels(root: Path, document: str) -> frozenset[str]:
    """Read a document inventory's Group column without looking outside its region."""
    lines = read_skill_inventory_region(root, document).splitlines()
    try:
        start = next(
            index for index, line in enumerate(lines) if line.startswith("| Group |")
        )
    except StopIteration:
        return frozenset()
    labels: set[str] = set()
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if cells:
            labels.add(cells[0])
    return frozenset(labels)


def group_label_defects(
    root: Path, expected: frozenset[str]
) -> dict[str, frozenset[str]]:
    """Return every inventory whose shown group set drifts from the fixture."""
    return {
        document: documented_group_labels(root, document)
        for document in SKILL_INVENTORY_REGIONS
        if documented_group_labels(root, document) != expected
    }


def package_identities(root: Path) -> dict[str, str]:
    """Read the three public H1s and the distribution identity as one observable."""
    identities = {
        document: (root / document)
        .read_text(encoding="utf-8")
        .splitlines()[0]
        .lstrip("# ")
        .strip()
        for document in ("README.md", "AGENTS.md", "CLAUDE.md")
    }
    match = PROJECT_NAME.search((root / "pyproject.toml").read_text(encoding="utf-8"))
    if match is None:
        raise AssertionError("pyproject.toml has no [project] name")
    identities["pyproject.toml"] = match.group(1)
    return identities


def read_documented_test_names(root: Path) -> set[str]:
    """Every `test_*` identifier named in a code span across the three instruction files.

    Code-span-only by construction, matching `IV-01`'s own read-how command: a prose
    mention outside backticks names nothing and is deliberately not a subject here.
    """
    names: set[str] = set()
    for name in INSTRUCTION_DOCS:
        text = (root / name).read_text(encoding="utf-8")
        names.update(CODE_SPAN_TEST_NAME.findall(text))
    return names


def read_defined_test_names(root: Path) -> set[str]:
    """Every `test_*` function defined under `tests/` — the Python suite this module
    lives in.

    A name that instead lives under `design-prototype/tools/test/` (the Node suite) is
    scoped out by construction, not by omission: the three instruction files document the
    Python gate commands alongside this suite, so `tests/` is the resolution scope this
    guard makes explicit rather than the Node-side test tree.
    """
    names: set[str] = set()
    for path in sorted((root / "tests").rglob("*.py")):
        names.update(DEFINED_TEST_NAME.findall(path.read_text(encoding="utf-8")))
    return names


def read_gate_blocks(root: Path) -> dict[str, str]:
    """Return {file: the bash fence holding the quality-gate block} for every doc copy.

    Selects the fence by content (the one running coverage), not by position, so a doc
    growing another bash fence above it does not silently change what is compared.
    """
    blocks: dict[str, str] = {}
    for name in GATE_DOCS:
        fences = [
            fence
            for fence in BASH_FENCE.findall((root / name).read_text(encoding="utf-8"))
            if GATE_ANCHOR in fence
        ]
        assert len(fences) == 1, (
            f"{name}: expected exactly one gate fence, got {len(fences)}"
        )
        blocks[name] = fences[0]
    return blocks


def dispatcher_gate_contract(source: str) -> tuple[frozenset[str], str]:
    """Read the dispatcher block's floor set and suite-entry class structurally."""
    tree = ast.parse(source)
    block = next(
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "_PYTHON_BLOCK"
            for target in node.targets
        )
    )
    assert isinstance(block, ast.Tuple)
    commands = [element for element in block.elts if isinstance(element, ast.Call)]
    assert commands
    strings = [
        node.value
        for node in ast.walk(commands[0].args[0])
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    ]
    entry = (
        "concurrent-runner"
        if any(GATE_RUNNER.rsplit("/", 1)[-1] in value for value in strings)
        else "serial-unittest-discover"
        if "discover" in strings
        else "other"
    )
    floors = frozenset(
        value
        for command in commands
        for node in ast.walk(command.args[0])
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value.startswith("--include=")
        for value in (node.value.split("=", 1)[1],)
    )
    return floors, entry


def read_version_sources(root: Path) -> dict[str, str]:
    """Return {source label: version} for every copy this repo keeps in sync.

    Reads whatever the three files currently say — nothing here is a hardcoded
    expectation, so a future version bump never has to touch this function.
    """
    sources: dict[str, str] = {
        "version.txt": (root / "version.txt").read_text(encoding="utf-8").strip()
    }

    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    changelog_match = CHANGELOG_HEADING.search(changelog)
    assert changelog_match, "CHANGELOG.md: no '## [x.y.z] - date' heading found"
    sources["CHANGELOG.md (newest entry)"] = changelog_match.group(1)

    claude_md = (root / "CLAUDE.md").read_text(encoding="utf-8")
    claude_match = CLAUDE_CURRENT_VERSION.search(claude_md)
    assert claude_match, "CLAUDE.md: no '- Version: `x.y.z`.' line under Current state"
    sources["CLAUDE.md (Current state)"] = claude_match.group(1)

    return sources


def write_version_fixture(
    root: Path, *, version_txt: str, changelog_version: str, claude_version: str
) -> None:
    (root / "version.txt").write_text(f"{version_txt}\n", encoding="utf-8")
    (root / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        f"## [{changelog_version}] - 2026-08-03\n\n### Changed\n- fixture entry\n\n"
        "## [1.0.0] - 2026-01-01\n\n### Added\n- older fixture entry\n",
        encoding="utf-8",
    )
    (root / "CLAUDE.md").write_text(
        f"## Current state\n\n- Version: `{claude_version}`.\n- other fact.\n",
        encoding="utf-8",
    )


class VersionConsistencyTests(unittest.TestCase):
    def assert_documented_gate_contract(self, block: str) -> None:
        self.assertNotIn("|| true", block)
        self.assertNotIn("continue-on-error", block)
        for line in (
            'npm_audit_evidence_dir="$(mktemp -d)"',
            'NPM_AUDIT_RAW="${npm_audit_evidence_dir}/audit.raw.json"',
            'NPM_AUDIT_STDERR="${npm_audit_evidence_dir}/audit.stderr.log"',
            'NPM_AUDIT_STATUS="${npm_audit_evidence_dir}/audit.status"',
            'NPM_AUDIT_NORMALIZED="${npm_audit_evidence_dir}/audit.normalized.json"',
            "set +e",
            'npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"',
            "npm_audit_status=$?",
            "set -e",
            'printf \'%d\\n\' "$npm_audit_status" > "$NPM_AUDIT_STATUS"',
            'node quality/check-npm-audit.js "$NPM_AUDIT_RAW" \\\n'
            '  --stderr "$NPM_AUDIT_STDERR" \\\n'
            '  --exit-status "$NPM_AUDIT_STATUS" \\\n'
            '  --normalized-output "$NPM_AUDIT_NORMALIZED"',
            PYTHON_RUNTIME_PRECONDITION,
            NODE_22_RUNNER_PRECONDITION,
            NODE_22_COVERAGE_PRECONDITION,
            "npm run test:coverage",
            NESTED_COVERAGE_DISCLOSURE,
            CONCURRENT_RUNNER_DISCLOSURE,
            f"python3 {GATE_RUNNER}",
        ):
            self.assertIn(line, block)

        # The other half of the cutover. Publishing both invocations would run the
        # whole suite twice, and publishing the serial one alone silently restores
        # the single-process gate this replaced, so its absence is asserted rather
        # than left to whoever notices the wall clock.
        self.assertNotIn("-m unittest discover", block)

        capture = block.index(
            'npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"'
        )
        status = block.index("npm_audit_status=$?")
        canonical_status = block.index(
            'printf \'%d\\n\' "$npm_audit_status" > "$NPM_AUDIT_STATUS"'
        )
        checker = block.index('node quality/check-npm-audit.js "$NPM_AUDIT_RAW"')
        disable_errexit = block.index("set +e")
        enable_errexit = block.index("set -e")
        nested_disclosure = block.index(NESTED_COVERAGE_DISCLOSURE)
        test_run = block.index("npm run test\n")
        node_precondition = block.index(NODE_22_COVERAGE_PRECONDITION)
        python_precondition = block.index(PYTHON_RUNTIME_PRECONDITION)
        python_runner = block.index(f"python3 {GATE_RUNNER}")
        coverage = block.index("npm run test:coverage")
        self.assertLess(disable_errexit, capture)
        self.assertLess(capture, status)
        self.assertLess(status, enable_errexit)
        self.assertLess(enable_errexit, canonical_status)
        self.assertLess(canonical_status, checker)
        self.assertLess(nested_disclosure, test_run)
        self.assertLess(node_precondition, coverage)
        self.assertLess(python_precondition, python_runner)
        self.assertNotIn("/opt/homebrew", block)
        self.assertNotIn("node@22/bin", block)

    def test_version_copies_agree_on_the_live_tree(self) -> None:
        sources = read_version_sources(ROOT)
        self.assertEqual(
            len(set(sources.values())), 1, f"version copies disagree: {sources}"
        )

    def test_agents_md_names_no_literal_toolkit_semver(self) -> None:
        # The invariant is the absence itself ("one home for the fact"), not
        # today's value — AGENTS.md must point at version.txt instead.
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, SEMVER)

    def test_documents_and_project_have_one_package_identity(self) -> None:
        identities = package_identities(ROOT)
        self.assertEqual(
            set(identities.values()),
            {PACKAGE_NAME},
            f"package identities diverge: {identities}",
        )

    def test_a_drifted_copy_fails_naming_the_divergent_file(self) -> None:
        baseline = {
            "version_txt": "1.2.3",
            "changelog_version": "1.2.3",
            "claude_version": "1.2.3",
        }
        for divergent_label in (
            "version.txt",
            "CHANGELOG.md (newest entry)",
            "CLAUDE.md (Current state)",
        ):
            with self.subTest(divergent=divergent_label):
                values = dict(baseline)
                values[
                    {
                        "version.txt": "version_txt",
                        "CHANGELOG.md (newest entry)": "changelog_version",
                        "CLAUDE.md (Current state)": "claude_version",
                    }[divergent_label]
                ] = "9.9.9"
                with TemporaryDirectory() as directory:
                    root = Path(directory)
                    write_version_fixture(root, **values)
                    sources = read_version_sources(root)
                    self.assertGreater(len(set(sources.values())), 1)
                    self.assertEqual(sources[divergent_label], "9.9.9")

    def test_every_documented_gate_block_copy_is_identical(self) -> None:
        blocks = read_gate_blocks(ROOT)
        distinct = set(blocks.values())
        self.assertEqual(
            len(distinct),
            1,
            "quality-gate block copies disagree: "
            + ", ".join(sorted(blocks))
            + " are not byte-identical",
        )

    def test_dispatcher_gate_contract_reddens_floor_and_runner_drift(self) -> None:
        published = read_gate_blocks(ROOT)["CLAUDE.md"]
        published_floors = frozenset(re.findall(r"--include='([^']+)'", published))
        published_contract = (published_floors, "concurrent-runner")
        dispatcher_source = DISPATCHER.read_text(encoding="utf-8")

        def assert_bound(source: str) -> None:
            self.assertEqual(dispatcher_gate_contract(source), published_contract)

        assert_bound(dispatcher_source)

        mutations = (
            (
                "dropped dispatcher floor",
                '"--include=references/learning_report_guard.py",\n',
                "",
            ),
            (
                "restored serial dispatcher entry",
                'str(ROOT / "tools" / "concurrent_test_run.py")',
                '"unittest", "discover"',
            ),
        )
        for label, old, new in mutations:
            with self.subTest(regression=label):
                self.assertEqual(dispatcher_source.count(old), 1)
                mutated = dispatcher_source.replace(old, new, 1)
                with self.assertRaises(AssertionError):
                    assert_bound(mutated)

    def test_every_documented_gate_is_fail_closed_and_names_node_22(self) -> None:
        for name, block in read_gate_blocks(ROOT).items():
            with self.subTest(document=name):
                self.assert_documented_gate_contract(block)

    def test_every_discovered_skill_is_named_in_each_documents_inventory_region(
        self,
    ) -> None:
        # CR-37: README.md's `## Skills` table omitted `review-cycle` while AGENTS.md
        # and CLAUDE.md both carried it. The subject set is derived (never a literal
        # count, per CLAUDE.md's own rule about a regression smell), so a 21st skill
        # added later is covered here the moment it exists.
        skills = read_discovered_skills(ROOT)
        self.assertTrue(skills, "no skill discovered via */SKILL.md")
        for document in SKILL_INVENTORY_REGIONS:
            with self.subTest(document=document):
                region = read_skill_inventory_region(ROOT, document)
                missing = {name for name in skills if name not in region}
                self.assertEqual(
                    missing,
                    set(),
                    f"{document}: {sorted(missing)} missing from its skill-inventory "
                    "region",
                )

    def test_every_documented_skill_group_is_derived_from_families_fixture(
        self,
    ) -> None:
        expected = fixture_group_labels()
        self.assertTrue(expected, "families fixture exposes no group labels")
        self.assertEqual(
            group_label_defects(ROOT, expected),
            {},
            "documented skill groups drift from tests/fixtures/skill-behaviour/families.json",
        )

    def test_a_drifted_document_group_label_is_detected(self) -> None:
        expected = fixture_group_labels()
        removed = sorted(expected)[0]
        for divergent in SKILL_INVENTORY_REGIONS:
            with self.subTest(divergent=divergent), TemporaryDirectory() as directory:
                root = Path(directory)
                for document, heading in SKILL_INVENTORY_REGIONS.items():
                    labels = set(expected)
                    if document == divergent:
                        labels.remove(removed)
                        labels.add("not-a-fixture-group")
                    rows = "\n".join(
                        f"| {label} | `example-{index}` | purpose |"
                        for index, label in enumerate(sorted(labels), start=1)
                    )
                    (root / document).write_text(
                        "# doc\n\n"
                        f"{heading}\n\n"
                        "| Group | Skill | Purpose |\n"
                        "|---|---|---|\n"
                        f"{rows}\n\n## Next\n\nmore\n",
                        encoding="utf-8",
                    )
                self.assertEqual(
                    set(group_label_defects(root, expected)),
                    {divergent},
                    f"{divergent} group drift was not isolated",
                )

    def test_a_name_only_outside_the_inventory_region_is_not_credited(self) -> None:
        # The false negative CR-37 measured, reproduced directly: a name present
        # only *outside* the heading's own region (mirroring
        # `review-cycle-phase-contract.py` inside CLAUDE.md's gate block) must not
        # satisfy the region reader, or the whole-file bug is still there under a
        # narrower disguise.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            omitted = "review-cycle"
            for document, heading in SKILL_INVENTORY_REGIONS.items():
                (root / document).write_text(
                    f"# doc\n\n{heading}\n\n`kickstart`, `impl-guide`\n\n"
                    f"## Elsewhere\n\nsee `{omitted}-phase-contract.py`\n",
                    encoding="utf-8",
                )
            for document in SKILL_INVENTORY_REGIONS:
                with self.subTest(document=document):
                    region = read_skill_inventory_region(root, document)
                    self.assertNotIn(omitted, region)

    def test_a_skill_missing_from_one_documents_region_is_detected(self) -> None:
        # Paired non-vacuity: each document in turn drops one derived skill name from
        # its own region, and the reader must report exactly that omission.
        skills = read_discovered_skills(ROOT)
        omitted = sorted(skills)[0]
        for divergent in SKILL_INVENTORY_REGIONS:
            with self.subTest(divergent=divergent), TemporaryDirectory() as directory:
                root = Path(directory)
                for document, heading in SKILL_INVENTORY_REGIONS.items():
                    present = skills - ({omitted} if document == divergent else set())
                    body = ", ".join(f"`{name}`" for name in sorted(present))
                    (root / document).write_text(
                        f"# doc\n\n{heading}\n\n{body}\n\n## Next\n\nmore\n",
                        encoding="utf-8",
                    )
                region = read_skill_inventory_region(root, divergent)
                missing = {name for name in skills if name not in region}
                self.assertEqual(missing, {omitted})

    def test_every_gate_document_budget_region_is_current(self) -> None:
        # IV-14: AGENTS.md said "one reviewed exemption (`design-prototype`)" while the
        # dict held two. The subject is derived from `TARGET_EXEMPTIONS`, so this cannot
        # be satisfied by a count that happens to be right today.
        exemptions = set(TARGET_EXEMPTIONS)
        self.assertTrue(exemptions, "no exemption entry; the sweep is vacuous")
        self.assertEqual(
            budget_region_defects(ROOT, exemptions),
            {},
            "a gate document's budget region is stale against TARGET_EXEMPTIONS",
        )

    def test_a_live_entry_missing_from_one_documents_budget_region_is_detected(
        self,
    ) -> None:
        # Paired non-vacuity: each document in turn drops one live entry from a region
        # that does not defer, and exactly that document must be reported.
        exemptions = set(TARGET_EXEMPTIONS)
        omitted = sorted(exemptions)[0]
        for divergent in BUDGET_REGIONS:
            with self.subTest(divergent=divergent), TemporaryDirectory() as directory:
                root = Path(directory)
                for document, heading in BUDGET_REGIONS.items():
                    present = exemptions - (
                        {omitted} if document == divergent else set()
                    )
                    body = ", ".join(f"`{name}`" for name in sorted(present))
                    (root / document).write_text(
                        f"# doc\n\n{heading}\n\nexempt: {body}\n\n## Next\n\nmore\n",
                        encoding="utf-8",
                    )
                self.assertEqual(
                    sorted(budget_region_defects(root, exemptions)), [divergent]
                )

    def test_an_entry_named_only_outside_the_budget_region_is_not_credited(
        self,
    ) -> None:
        # The false negative this card exists to close, reproduced: on the real AGENTS.md
        # a whole-file search finds every live entry, because `## Skills` names the review
        # skills. Only the region may satisfy the check.
        exemptions = set(TARGET_EXEMPTIONS)
        named = sorted(exemptions)[0]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for document, heading in BUDGET_REGIONS.items():
                (root / document).write_text(
                    f"# doc\n\n## Skills\n\n`{named}`\n\n{heading}\n\n"
                    "the target has exemptions\n",
                    encoding="utf-8",
                )
            self.assertEqual(
                sorted(budget_region_defects(root, exemptions)),
                sorted(BUDGET_REGIONS),
                "a name outside the budget region must not satisfy the check",
            )

    def test_every_gate_document_publishes_the_live_payload_target(self) -> None:
        self.assertEqual(published_target_defects(ROOT, TARGET_BYTES), {})

    def test_a_document_left_at_the_old_payload_target_is_detected(self) -> None:
        # The exact IV-08 shape: the constant moves, one document does not.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for document in BUDGET_REGIONS:
                (root / document).write_text(
                    (ROOT / document).read_text(encoding="utf-8"), encoding="utf-8"
                )
            stale = root / "AGENTS.md"
            stale.write_text(
                stale.read_text(encoding="utf-8").replace(
                    f"{TARGET_BYTES:,} bytes", "33,000 bytes"
                ),
                encoding="utf-8",
            )
            defects = published_target_defects(root, TARGET_BYTES)
            self.assertEqual(set(defects), {"AGENTS.md"})
            self.assertIn("33,000", defects["AGENTS.md"])
            self.assertIn(f"{TARGET_BYTES:,}", defects["AGENTS.md"])

    def test_a_document_publishing_no_payload_target_is_detected(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for document in BUDGET_REGIONS:
                (root / document).write_text(
                    (ROOT / document).read_text(encoding="utf-8"), encoding="utf-8"
                )
            silent = root / "README.md"
            silent.write_text(
                silent.read_text(encoding="utf-8").replace(
                    f"target is {TARGET_BYTES:,} bytes", "target is generous"
                ),
                encoding="utf-8",
            )
            defects = published_target_defects(root, TARGET_BYTES)
            self.assertEqual(set(defects), {"README.md"})

    def test_the_context_ledger_agrees_with_the_budget_fixture(self) -> None:
        self.assertEqual(context_ledger_defects(ROOT), [])

    def test_a_moved_fixture_ceiling_reddens_the_context_ledger(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "CLAUDE.md").write_text(
                (ROOT / "CLAUDE.md").read_text(encoding="utf-8"), encoding="utf-8"
            )
            fixture_path = root.joinpath(*CONTEXT_BUDGET_FIXTURE)
            fixture_path.parent.mkdir(parents=True, exist_ok=True)
            fixture = json.loads(
                ROOT.joinpath(*CONTEXT_BUDGET_FIXTURE).read_text(encoding="utf-8")
            )
            moved = fixture["families"]["review"]["ceiling_bytes"] + 1_000
            fixture["families"]["review"]["ceiling_bytes"] = moved
            fixture_path.write_text(json.dumps(fixture), encoding="utf-8")
            defects = context_ledger_defects(root)
            self.assertEqual(len(defects), 1, defects)
            self.assertIn("`review` ceiling", defects[0])
            self.assertIn(f"{moved:,}", defects[0])

    def test_a_ledger_naming_another_raise_commit_is_detected(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            fixture_path = root.joinpath(*CONTEXT_BUDGET_FIXTURE)
            fixture_path.parent.mkdir(parents=True, exist_ok=True)
            fixture_path.write_text(
                ROOT.joinpath(*CONTEXT_BUDGET_FIXTURE).read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
            named = CONTEXT_LEDGER_RAISE.search(claude)
            assert named is not None
            (root / "CLAUDE.md").write_text(
                claude.replace(named.group(1), "0" * len(named.group(1)), 1),
                encoding="utf-8",
            )
            defects = context_ledger_defects(root)
            # Membership rather than a length: this fixture is the live one, so a
            # concurrent figure defect would otherwise turn a real detection into a
            # count mismatch and hide which half actually fired.
            self.assertTrue(
                any("headroom_rule does not" in defect for defect in defects), defects
            )

    def test_every_gate_document_states_the_release_gate(self) -> None:
        # CR-01: no `tests.yml` run has ever produced a job, and none of the three
        # documents a contributor reads said so. Green local gates are the release gate
        # until that changes, and this is the test that reddens when the statement goes.
        self.assertEqual(
            release_gate_defects(ROOT),
            {},
            "a gate document's region no longer states the release gate",
        )

    def test_a_document_missing_the_release_gate_statement_is_detected(self) -> None:
        # Paired non-vacuity: each document in turn drops one marker, and exactly that
        # document must be reported — the `README.md`-alone deletion the identity test on
        # the bash fence cannot see, because the statement is prose outside the fence.
        for divergent in BUDGET_REGIONS:
            for dropped in RELEASE_GATE_MARKERS:
                with (
                    self.subTest(divergent=divergent, dropped=dropped),
                    TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    for document, heading in BUDGET_REGIONS.items():
                        present = [
                            marker
                            for marker in RELEASE_GATE_MARKERS
                            if not (document == divergent and marker == dropped)
                        ]
                        body = "\n".join(present)
                        (root / document).write_text(
                            f"# doc\n\n{heading}\n\n{body}\n\n## Next\n\nmore\n",
                            encoding="utf-8",
                        )
                    self.assertEqual(
                        sorted(release_gate_defects(root)),
                        [divergent],
                        f"dropping {dropped} from {divergent} must name that document",
                    )

    def test_a_release_gate_statement_outside_the_gate_region_is_not_credited(
        self,
    ) -> None:
        # The real-tree false negative reproduced: `CLAUDE.md` already carries both
        # commands under `## Current state`, so only the gate region may satisfy this.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            named = "\n".join(RELEASE_GATE_MARKERS)
            for document, heading in BUDGET_REGIONS.items():
                (root / document).write_text(
                    f"# doc\n\n## Current state\n\n{named}\n\n{heading}\n\n"
                    "run the gate block\n",
                    encoding="utf-8",
                )
            self.assertEqual(
                sorted(release_gate_defects(root)),
                sorted(BUDGET_REGIONS),
                "a statement outside the gate region must not satisfy the check",
            )

    def test_tools_readme_separates_general_support_from_native_coverage(self) -> None:
        text = TOOLS_README.read_text(encoding="utf-8")
        self.assertIn("The tools generally support Node.js **>= 22**.", text)
        self.assertIn("select **Node.js 22 exactly** on `PATH`", text)
        self.assertIn("`NODE_COVERAGE_RUNTIME_UNSUPPORTED`", text)
        self.assertIn(
            "before allocating evidence or starting the\nchild test process", text
        )
        self.assertIn("unsupported-runtime error is deliberate", text)

    def test_ci_runs_the_coverage_commands_the_docs_publish(self) -> None:
        # The workflow is the fourth copy, but it is not byte-identical by construction:
        # CI calls `python`, the docs call `python3`. The invariant is that the commands
        # themselves match, so compare after normalising only the interpreter name.
        workflow = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
        ci_commands = WORKFLOW_RUN.findall(workflow)
        self.assertTrue(ci_commands, "workflow runs no coverage command")
        documented = read_gate_blocks(ROOT)["CLAUDE.md"]
        for command in ci_commands:
            with self.subTest(command=command):
                self.assertIn(
                    command.replace("python ", "python3 ", 1),
                    documented,
                    f"CI runs a coverage command the docs do not publish: {command}",
                )

    def test_ci_starts_the_suite_through_the_published_concurrent_runner(self) -> None:
        # Non-vacuity for the widened pattern above: it can only bind the runner
        # step to the docs while a runner step exists. A workflow that went back to
        # starting the suite some other way would match nothing, publish nothing,
        # and pass the check above in silence.
        workflow = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
        runner_commands = [
            command
            for command in WORKFLOW_RUN.findall(workflow)
            if GATE_RUNNER in command
        ]
        self.assertTrue(
            runner_commands,
            f"the workflow never starts the suite through {GATE_RUNNER}",
        )
        documented = read_gate_blocks(ROOT)["CLAUDE.md"]
        for command in runner_commands:
            with self.subTest(command=command):
                self.assertIn(command.replace("python ", "python3 ", 1), documented)

    def test_a_drifted_gate_block_copy_is_detected(self) -> None:
        # Non-vacuity, derived from the rule rather than from today's matching copies:
        # each doc in turn is given a different floor and must be caught.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            block = (
                "```bash\npython3 -m coverage run --branch -m unittest discover\n```\n"
            )
            for divergent in GATE_DOCS:
                with self.subTest(divergent=divergent):
                    for name in GATE_DOCS:
                        text = (
                            block
                            if name != divergent
                            else block.replace("--branch", "")
                        )
                        (root / name).write_text(f"# doc\n\n{text}", encoding="utf-8")
                    self.assertGreater(len(set(read_gate_blocks(root).values())), 1)

    def test_documented_gate_contract_reddens_provenance_and_runtime_regressions(
        self,
    ) -> None:
        block = read_gate_blocks(ROOT)["CLAUDE.md"]
        mutations = (
            ("removed status capture", "npm_audit_status=$?\n", ""),
            (
                "removed stderr provenance argument",
                '  --stderr "$NPM_AUDIT_STDERR" \\\n',
                "",
            ),
            (
                "removed status provenance argument",
                '  --exit-status "$NPM_AUDIT_STATUS" \\\n',
                "",
            ),
            (
                "reintroduced masked audit failure",
                'npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"\n',
                'npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR" || true\n',
            ),
            (
                "removed runner Node 22 precondition",
                f"{NODE_22_RUNNER_PRECONDITION}\n",
                "",
            ),
            (
                "removed Python runtime precondition",
                f"{PYTHON_RUNTIME_PRECONDITION}\n",
                "",
            ),
            ("removed Node 22 precondition", f"{NODE_22_COVERAGE_PRECONDITION}\n", ""),
            (
                "removed nested coverage disclosure",
                f"{NESTED_COVERAGE_DISCLOSURE}\n",
                "",
            ),
            ("removed concurrent suite runner", f"python3 {GATE_RUNNER}\n", ""),
            (
                "removed concurrent runner disclosure",
                f"{CONCURRENT_RUNNER_DISCLOSURE}\n",
                "",
            ),
            (
                "reintroduced the serial single-process suite run",
                f"python3 {GATE_RUNNER}\n",
                "python3 -m coverage run --branch -m unittest discover -s tests -t .\n",
            ),
        )
        for label, old, new in mutations:
            with self.subTest(regression=label):
                self.assertEqual(block.count(old), 1, f"mutation target: {old!r}")
                mutated = block.replace(old, new, 1)
                with self.assertRaises(AssertionError):
                    self.assert_documented_gate_contract(mutated)

    def test_matching_copies_pass_in_a_temp_tree(self) -> None:
        # Non-vacuity in the other direction: the check must not always fail.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            write_version_fixture(
                root,
                version_txt="1.2.3",
                changelog_version="1.2.3",
                claude_version="1.2.3",
            )
            sources = read_version_sources(root)
            self.assertEqual(len(set(sources.values())), 1)

    def test_every_documented_test_name_resolves_to_a_defined_test(self) -> None:
        # IV-01: a `test_*` name in a binding instruction file that resolves to nothing
        # is a wrong instruction, not a doc nit. Both sides are derived from the live
        # tree — nothing here is a hardcoded name or a literal count.
        named = read_documented_test_names(ROOT)
        defined = read_defined_test_names(ROOT)
        unresolved = named - defined
        self.assertEqual(
            unresolved,
            set(),
            "instruction files name a test that resolves to nothing under tests/: "
            + ", ".join(sorted(unresolved)),
        )

    def test_a_documented_test_name_that_resolves_to_nothing_is_detected(self) -> None:
        # Non-vacuity probe, derived from the rule rather than from today's matching
        # names: each instruction file in turn is given one name that exists nowhere
        # under a fixture `tests/`, and the guard must catch it.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests" / "test_example.py").write_text(
                "def test_real_thing() -> None:\n    pass\n", encoding="utf-8"
            )
            for divergent in INSTRUCTION_DOCS:
                with self.subTest(divergent=divergent):
                    for name in INSTRUCTION_DOCS:
                        text = "# doc\n\nSee `test_real_thing`.\n"
                        if name == divergent:
                            text += "Also see `test_this_does_not_exist`.\n"
                        (root / name).write_text(text, encoding="utf-8")
                    unresolved = read_documented_test_names(
                        root
                    ) - read_defined_test_names(root)
                    self.assertEqual(unresolved, {"test_this_does_not_exist"})

    def test_documented_test_names_all_resolve_in_a_matching_fixture(self) -> None:
        # Non-vacuity in the other direction: the check must not always fail.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests" / "test_example.py").write_text(
                "def test_real_thing() -> None:\n    pass\n", encoding="utf-8"
            )
            for name in INSTRUCTION_DOCS:
                (root / name).write_text(
                    "# doc\n\nSee `test_real_thing`.\n", encoding="utf-8"
                )
            unresolved = read_documented_test_names(root) - read_defined_test_names(
                root
            )
            self.assertEqual(unresolved, set())


if __name__ == "__main__":
    unittest.main()
