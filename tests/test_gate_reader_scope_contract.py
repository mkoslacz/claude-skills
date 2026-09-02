"""A gate reader is an editable test module, so a card's overlap with one is declared.

`references/review-lifecycle.md` states the coupling; this module reads it, and reads
the plan-time `**Gate reader:**` declaration the rule requires.

Deliberately absent from `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS`: this
module is not a gate reader, so `derive_staged_gate_plan` can never select it and
reddening it blocks no staged role — which is what lets the round that repairs it commit
its own guide, implementation report and verification report.
"""

from __future__ import annotations

import re
import subprocess
import unittest
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from references import finding_guard
from tests.contract_support import active_instruction_markdown, tracked_markdown_records
from tests.test_runtime_execution_contract import tracked_guides_added_after
from tools import lifecycle_gate_dispatch as dispatch

ROOT = Path(__file__).resolve().parents[1]
LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
SELF = "tests/test_gate_reader_scope_contract.py"

# The source finding's own `Read how` pattern, so the reference is measured by the
# expression that recorded the effect rather than by a paraphrase of it.
BINDING = re.compile(
    r"gate reader[^.\n]{0,120}staged role"
    r"|staged role[^.\n]{0,120}gate reader"
    r"|a card that edits a gate reader",
    re.I,
)

CARD_HEADING = re.compile(r"^### (IMPL-\d+)\b", re.M)
SECTION = re.compile(r"^#### ", re.M)
GATE_FIELD = re.compile(r"^\s*\**Gate reader:\**(.*)$", re.M | re.I)
TEST_PATH = re.compile(r"tests/[A-Za-z0-9_./-]*")

# `unknown` and `ambiguous` are fallback classifications for input whose role could not
# be read, not roles an author stages an artifact into; `executable` runs no Markdown
# reader at all.  Excluded by member, so a new substantive role joins automatically.
_FALLBACK_ROLES = (
    finding_guard.StagedRole.UNKNOWN,
    finding_guard.StagedRole.AMBIGUOUS,
)


def gate_reader_modules(commands: Mapping[Any, Any] | None = None) -> dict[str, str]:
    """Map each `markdown-*` gate's test module path to that gate's ID value.

    Derived from the dispatcher's own table: an eighth `markdown-*` entry changes the
    subject with no edit here.
    """
    table = dispatch.GATE_COMMANDS if commands is None else commands
    modules: dict[str, str] = {}
    for gate, command in table.items():
        value = str(getattr(gate, "value", gate))
        if not value.startswith("markdown-"):
            continue
        dotted = str(command.argv[-1])
        modules[dotted.replace(".", "/") + ".py"] = value
    return modules


def reader_blocked_roles(
    commands: Mapping[Any, Any] | None = None,
    role_gates: Mapping[Any, Any] | None = None,
) -> dict[str, list[str]]:
    """Map each reader module to the staged roles a red reader blocks.

    Keyed by the gate ID's **string value**: the dispatcher executes the guard a second
    time under its own `sys.modules` key, so its `GateId` members are different class
    objects from the guard's.  An identity-keyed mapping yields an empty role set for
    every reader — a silent false green.
    """
    gates: Mapping[Any, Any] = (
        finding_guard._ROLE_GATES if role_gates is None else role_gates
    )
    modules = gate_reader_modules(commands)
    blocked: dict[str, list[str]] = {}
    for module, gate_value in modules.items():
        roles = [
            str(getattr(role, "value", role))
            for role, selected in gates.items()
            if role not in _FALLBACK_ROLES
            and gate_value in {str(getattr(g, "value", g)) for g in selected}
        ]
        blocked[module] = sorted(roles)
    return blocked


def _named_test_paths(body: str) -> set[str]:
    return {match.rstrip(".,;`") for match in TEST_PATH.findall(body)}


def _card_blocks(text: str) -> list[tuple[str, str]]:
    matches = list(CARD_HEADING.finditer(text))
    blocks = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        blocks.append((match.group(1), text[match.start() : end]))
    return blocks


def _scope_body(block: str) -> str:
    start = block.find("#### Scope")
    if start < 0:
        return ""
    tail = block[start + len("#### Scope") :]
    following = SECTION.search(tail)
    return tail[: following.start()] if following else tail


def gate_reader_scope_defects(text: str, readers: Mapping[str, list[str]]) -> list[str]:
    """One defect per card whose scope and `**Gate reader:**` field disagree.

    A bare `tests/` scope names every reader beneath it, so a directory-shaped scope
    cannot launder the declaration; a non-reader module under `tests/` names none.
    """
    defects: list[str] = []
    for card_id, block in _card_blocks(text):
        named = _named_test_paths(_scope_body(block))
        in_scope = set(readers) if {"tests", "tests/"} & named else named & set(readers)
        declared: set[str] = set()
        for field in GATE_FIELD.findall(block):
            declared |= _named_test_paths(field) & set(readers)
        defects.extend(
            f"{card_id}: `#### Scope` names gate reader {module}, which blocks "
            f"staged roles {', '.join(readers[module])}, but no `**Gate reader:**` "
            "field declares it"
            for module in sorted(in_scope - declared)
        )
        defects.extend(
            f"{card_id}: `**Gate reader:**` declares {module}, which blocks staged "
            f"roles {', '.join(readers[module])}, but `#### Scope` names no such "
            "module"
            for module in sorted(declared - in_scope)
        )
    return defects


def boundary_commit() -> str | None:
    """This module's own earliest adding commit, or None while it is uncommitted."""
    result = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--diff-filter=A", "--format=%H", "--", SELF],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        return None
    commits = result.stdout.split()
    return commits[-1] if commits else None


def _module_for(gate_value: str, readers: Iterable[str]) -> str:
    table = gate_reader_modules()
    for module in readers:
        if table[module] == gate_value:
            return module
    raise AssertionError(f"no reader module for {gate_value}")


class DerivedSubjectTests(unittest.TestCase):
    def test_the_reader_set_is_derived_from_the_dispatcher_table(self) -> None:
        modules = gate_reader_modules()
        self.assertEqual(len(modules), 7)
        for module in modules:
            self.assertTrue((ROOT / module).is_file(), module)

    def test_an_eighth_markdown_gate_changes_the_subject_with_no_edit_here(
        self,
    ) -> None:
        extra_gate = type("Gate", (), {"value": "markdown-extra-reader"})()
        extra_command = type(
            "Command",
            (),
            {"argv": ("python3", "-m", "unittest", "tests.test_extra_reader")},
        )()
        substitute: dict[object, object] = dict(dispatch.GATE_COMMANDS)
        substitute[extra_gate] = extra_command
        self.assertEqual(len(gate_reader_modules(substitute)), 8)
        self.assertIn("tests/test_extra_reader.py", gate_reader_modules(substitute))

    def test_every_reader_blocks_at_least_one_staged_role(self) -> None:
        # Built across the two separately loaded `GateId` classes: the dispatcher's
        # members are not the guard's, so identity keying would empty every set.
        blocked = reader_blocked_roles()
        self.assertEqual(len(blocked), 7)
        for module, roles in blocked.items():
            self.assertTrue(roles, f"{module} resolved no staged role")

    def test_the_finding_reader_blocks_every_substantive_role(self) -> None:
        blocked = reader_blocked_roles()
        module = _module_for("markdown-finding-reader", blocked)
        self.assertEqual(
            blocked[module],
            sorted(
                str(role.value)
                for role in finding_guard.StagedRole
                if role not in _FALLBACK_ROLES
                and role is not finding_guard.StagedRole.EXECUTABLE
            ),
        )


def _card(scope: str, field: str = "") -> str:
    declaration = f"{field}\n" if field else ""
    return (
        "### IMPL-01: a card\n\n"
        f"{declaration}"
        "#### Context\n\nprose\n\n"
        f"#### Scope\n- Files: {scope}\n\n"
        "#### Definition of Done\n- [ ] done\n"
    )


class ScopeReconciliationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.readers = reader_blocked_roles()
        self.finding = _module_for("markdown-finding-reader", self.readers)
        self.runtime = _module_for("markdown-runtime-reader", self.readers)

    def test_an_undeclared_reader_in_scope_is_one_defect_naming_every_role(
        self,
    ) -> None:
        defects = gate_reader_scope_defects(_card(self.finding), self.readers)
        self.assertEqual(len(defects), 1)
        self.assertIn("IMPL-01", defects[0])
        self.assertIn(self.finding, defects[0])
        for role in self.readers[self.finding]:
            self.assertIn(role, defects[0])
        self.assertEqual(len(self.readers[self.finding]), 6)

    def test_a_declared_reader_yields_no_defect_with_or_without_backticks(self) -> None:
        for field in (
            f"**Gate reader:** {self.finding}",
            f"**Gate reader:** `{self.finding}`",
        ):
            with self.subTest(field=field):
                self.assertEqual(
                    gate_reader_scope_defects(_card(self.finding, field), self.readers),
                    [],
                )

    def test_a_declaration_nothing_backs_is_a_defect(self) -> None:
        card = _card(
            "references/review-lifecycle.md", f"**Gate reader:** {self.finding}"
        )
        defects = gate_reader_scope_defects(card, self.readers)
        self.assertEqual(len(defects), 1)
        self.assertIn("names no such module", defects[0])

    def test_a_partial_declaration_names_the_missing_module(self) -> None:
        card = _card(
            f"{self.finding}, {self.runtime}", f"**Gate reader:** {self.finding}"
        )
        defects = gate_reader_scope_defects(card, self.readers)
        self.assertEqual(len(defects), 1)
        self.assertIn(self.runtime, defects[0])
        self.assertNotIn("names no such module", defects[0])

    def test_a_bare_directory_scope_flags_every_reader_beneath_it(self) -> None:
        defects = gate_reader_scope_defects(_card("tests/"), self.readers)
        self.assertEqual(len(defects), len(self.readers))

    def test_a_non_reader_test_module_is_not_flagged(self) -> None:
        self.assertEqual(
            gate_reader_scope_defects(
                _card("tests/test_skill_behaviour.py"), self.readers
            ),
            [],
        )


class LiveSweepTests(unittest.TestCase):
    def test_the_subject_is_bounded_by_this_modules_own_adding_commit(self) -> None:
        boundary = boundary_commit()
        if boundary is None:
            self.skipTest("this module has no adding commit yet; the subject is empty")
        subjects = tracked_guides_added_after(boundary)
        if subjects is None:
            self.skipTest("no Git work tree; cannot bound the subject")
        readers = reader_blocked_roles()
        defects: list[str] = []
        for guide in subjects:
            path = ROOT / guide
            if not path.is_file():
                continue
            defects.extend(
                f"{guide}: {defect}"
                for defect in gate_reader_scope_defects(
                    path.read_text(encoding="utf-8"), readers
                )
            )
        self.assertEqual(defects, [])

    def test_a_fixture_guide_reddens_the_same_sweep(self) -> None:
        readers = reader_blocked_roles()
        module = _module_for("markdown-runtime-reader", readers)
        self.assertEqual(len(gate_reader_scope_defects(_card(module), readers)), 1)


class ContractTextTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = LIFECYCLE.read_text(encoding="utf-8")

    def test_the_binding_clause_is_present_on_one_physical_line(self) -> None:
        # A Markdown soft wrap between the two phrases reads as zero: the source's own
        # pattern forbids a newline between them.
        self.assertTrue(BINDING.search(self.text))

    def test_the_rule_names_the_route_out_and_the_plan_time_field(self) -> None:
        for phrase in ("**Gate reader:**", "park", "direct commit", "restoration"):
            self.assertIn(phrase, self.text)

    def test_the_rule_has_exactly_one_home(self) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            if BINDING.search(path.read_text(encoding="utf-8"))
        )
        self.assertEqual(homes, ["references/review-lifecycle.md"])


if __name__ == "__main__":
    unittest.main()
