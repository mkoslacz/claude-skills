"""A gate reader is an editable test module, so a card's overlap with one is declared.

`references/review-lifecycle.md` states the coupling; this module reads it, and reads
the plan-time `**Gate reader:**` declaration the rule requires.

`tools/lifecycle_gate_dispatch.py` runs this module as a whole gate reader on the gate
`StagedRole.GUIDE_PACKAGE` already selects, so a guide is admitted only after the reader
that would refuse it has run. What keeps a guide-scope defect from blocking an unrelated
staged role is this module's own declared gate classes: the staged gate selects the
guide-admission class, which reads the bound staged subject and skips when it names no
guide.
"""

from __future__ import annotations

import ast
import re
import unittest
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from references import finding_guard
from tests.contract_support import active_instruction_markdown, tracked_markdown_records
from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    STAGED_ARTIFACT_SCOPE,
    WHOLE_TREE_SCOPE,
    gate_scope,
    gate_scope_load_tests,
    gate_scopes_running,
    module_test_cases,
    staged_subject_paths,
)
from tests.test_runtime_execution_contract import (
    GUIDE_BASENAME,
    artifact_target_root,
    tracked_guide_additions,
    tracked_guides_added_after,
)
from tools import lifecycle_gate_dispatch as dispatch

load_tests = gate_scope_load_tests()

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

    A gate may name MORE THAN ONE module — round 12's `IMPL-5` split the two heaviest
    readers into sibling shards and both names now sit in one `argv` — so every module
    after `unittest` is mapped, not just the last. Reading only `argv[-1]` silently
    dropped the retained module from the reader set, which is not a smaller subject but
    a different one: measured, it took the pre-rule violation control from 78 to 57.
    """
    table = dispatch.GATE_COMMANDS if commands is None else commands
    modules: dict[str, str] = {}
    for gate, command in table.items():
        value = str(getattr(gate, "value", gate))
        if not value.startswith("markdown-"):
            continue
        argv = [str(part) for part in command.argv]
        start = argv.index("unittest") + 1 if "unittest" in argv else len(argv) - 1
        for dotted in argv[start:]:
            if not dotted.startswith("tests."):
                continue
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


def guide_admission_subjects(staged: Iterable[str]) -> list[str]:
    """Only implementation-guide paths can make the qualified hook decide."""
    return sorted(path for path in staged if GUIDE_BASENAME.search(Path(path).name))


# OP-03 (`docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md
# #OP-03`, decision `D5-A`): this reader had never been a staged-role gate when the
# boundary was recorded, so no "first commit the staged gate ran it" exists to
# derive; a hardcoded round base is the load-bearing pattern
# `tests/test_report_content_contract.py`'s own `WHOLE_TREE_SCOPE`-only classes already
# use (see that module's `PROBE_COVERAGE_RULE_COMMIT`). This exact round's own guide
# (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-
# guide-20260906-1410.md`) itself carries four scope-declaration mismatches in cards
# this reader does not own (`IMPL-4`, `IMPL-8`, `IMPL-10`, `IMPL-11`); the guide cannot
# be edited, so — exactly the shape `IV-02` of `…-2234-verify-report-20260904-0305.md`
# first named for the v6 guide — it is counted as pre-rule baseline rather than
# repaired in place. Every guide committed at or before this commit is pre-rule; one
# committed or staged after it must comply.
#
# Round 11 note: this comment used to cite `tests/test_report_content_contract.py`'s
# `PROBE_COVERAGE_RULE_COMMIT` as a sibling `WHOLE_TREE_SCOPE`-only class. That citation
# is retired — `IV-02` measured the misdeclaration and `MisdeclaredCorpusSweepTests`
# below now refuses it. The hardcoded-round-base pattern stands here on its own reason:
# this module was not in `GATE_COMMANDS` at that boundary, so no staged gate ran it
# whatever its tests declared. Round 14's `OP-03` put it in that table; the boundary it
# records is a fact about the past and does not move with that.
GATE_READER_SCOPE_RULE_COMMIT = "850d8bc866b777468df3af0d2b086d93711d4351"
# Measured at that base over `tracked_guide_additions()`. Floors, not equalities: the
# pre-rule set is frozen (a guide committed today can never be an ancestor of
# `GATE_READER_SCOPE_RULE_COMMIT`), the same reasoning `test_report_content_contract`'s
# own `PRE_RULE_*_FLOOR` constants record.
PRE_RULE_GATE_READER_SCOPE_REPORT_FLOOR = 117
PRE_RULE_GATE_READER_SCOPE_VIOLATION_FLOOR = 78


def boundary_commit() -> str:
    """The rule's own adding commit, named so a caller need not import the constant.

    `IV-02` (`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-
    report-20260904-0305.md#IV-02`) read this module through a function of this exact
    name; the module was rewritten since and the name never carried forward. Restored
    as a thin accessor over the one value that already governs the pre/post split,
    `GATE_READER_SCOPE_RULE_COMMIT`, so the two can never disagree.
    """

    return GATE_READER_SCOPE_RULE_COMMIT


# IMPL-70 (`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-
# guide-20260906-2147.md#IMPL-70`), source `IV-02` above: the v6 guide predates this
# rule, is immutable, and carries 15 scope-declaration defects with no legal repair —
# exactly the per-guide-ceiling shape `tests/fixtures/runtime-execution/guide-plan-
# defect-baseline.json` already sanctions for other immutable guides. Recorded here,
# not in that shared fixture, because this card's own `#### Scope` names only this
# module. A ceiling, not an equality: `reader_blocked_roles()` is derived from the
# live `GATE_COMMANDS` table, so a future reader addition or removal may change the
# live count for this fixed, already-committed guide without this card's fault; what
# must never happen silently is that count growing past what was measured here.
#
# The round-12 guide itself (the guide `IMPL-70` is one card of) is measured here to
# carry 28 of the same defect, across cards this card does not own and a guide this
# card cannot edit — the identical shape IV-02 first named for v6, recurring in the
# very package that repairs it. Recorded rather than silenced, for the same reason.
GATE_READER_SCOPE_DEFECT_CEILING: dict[str, int] = {
    "docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md": 15,
    # 28 when the reader set was read as seven modules (one per gate); 32 once
    # `gate_reader_modules` maps every module a gate names, which round 12's own shard
    # split made two of them; 35 once round 14's `OP-03` made THIS module the tenth
    # reader, which three of that guide's cards scope without declaring; 37 once
    # `docs/audits/pragmatic-review-report-v73.md#CR-01` split the second report-reader
    # shard into `tests/test_report_content_contract_3.py`, which that guide's `IMPL-5`
    # and `IMPL-9` scope without declaring. The guide is immutable and its text never
    # changed each time: the measured subject grew, so the ceiling moves with the
    # measurement and with this reason beside it.
    "docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md": 37,
    # The round-13 guide, measured at its own commit: 10 of the identical defect, across
    # ten cards whose `#### Scope` names a gate reader and whose header carries no
    # `**Gate reader:**` field. This is the THIRD occurrence of one shape — v6 15,
    # round 12 32, round 13 10 — and the cause is the same every time: the guide
    # renderer emits `**Reasoning tier:**` and `**Test baseline:**` and has never
    # emitted this field, so every guide it writes carries the defect in proportion to
    # how many of its cards touch a gate reader. The guide is committed and immutable,
    # so it has no legal repair; what is repairable is the renderer, and that is
    # `F-56`, queued for round 14 because this round's own guide is already sealed.
    # A ceiling, not an equality, for the same reason the entry above states.
    "docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md": 10,
}


@gate_scope(WHOLE_TREE_SCOPE)
class ImmutableGuideDefectCeilingTests(unittest.TestCase):
    """A pre-rule guide's known defect count is a recorded ceiling, not silence.

    `whole-tree`: the subject is a fixed dict of already-committed, immutable guides.
    Staging a file cannot add a member or change one's bytes, so this class can say
    nothing about a staged artifact.

    Unlike `LiveSweepTests.test_the_pre_rule_corpus_is_excluded_and_would_have_failed`,
    which floors the *aggregate* pre-rule corpus, this binds one *named* immutable
    guide to its own exact measurement, so a regression that inflates just this
    guide's count is visible by name rather than absorbed into the aggregate floor.
    """

    def test_the_v6_guide_stays_within_its_recorded_ceiling(self) -> None:
        readers = reader_blocked_roles()
        for guide, ceiling in GATE_READER_SCOPE_DEFECT_CEILING.items():
            path = ROOT / guide
            if not path.is_file():
                self.skipTest(f"{guide} is not present in this checkout")
            defects = gate_reader_scope_defects(
                path.read_text(encoding="utf-8"), readers
            )
            with self.subTest(guide=guide):
                self.assertLessEqual(
                    len(defects),
                    ceiling,
                    f"{guide} now carries {len(defects)} scope-declaration "
                    f"defect(s), above its recorded ceiling of {ceiling} — a live "
                    "reader change inflated a fixed, immutable guide's count",
                )


def _module_for(gate_value: str, readers: Iterable[str]) -> str:
    table = gate_reader_modules()
    for module in readers:
        if table[module] == gate_value:
            return module
    raise AssertionError(f"no reader module for {gate_value}")


@gate_scope(WHOLE_TREE_SCOPE)
class DerivedSubjectTests(unittest.TestCase):
    """`whole-tree`: the subject is the dispatcher's own table and this derivation."""

    def test_the_reader_set_is_derived_from_the_dispatcher_table(self) -> None:
        # Seven `markdown-*` gates, eleven modules: round 12's `IMPL-5` split the finding
        # and report readers into sibling shards, round 14's `OP-03` added this module
        # beside the runtime reader and v73's `CR-01` gave the report reader a third
        # shard, so three gates name more than one module and the subject is
        # per-module and never per-gate.
        modules = gate_reader_modules()
        self.assertEqual(len(modules), 11)
        self.assertEqual(len(set(modules.values())), 7)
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
        self.assertEqual(len(gate_reader_modules(substitute)), 12)
        self.assertIn("tests/test_extra_reader.py", gate_reader_modules(substitute))

    def test_every_reader_blocks_at_least_one_staged_role(self) -> None:
        # Built across the two separately loaded `GateId` classes: the dispatcher's
        # members are not the guard's, so identity keying would empty every set.
        blocked = reader_blocked_roles()
        self.assertEqual(len(blocked), 11)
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

    def test_this_module_is_a_reader_narrowed_by_its_own_declared_classes(self) -> None:
        # The two halves of `OP-03`'s second sentence, asserted together: the guide
        # gate runs this module, and what keeps it off an unrelated staged role is the
        # declaration rather than a narrower `argv`. Every class whose tests the staged
        # gate can select is named, so declaring a synthetic-fixture class
        # `staged-artifact` reddens here instead of quietly widening the staged gate.
        self.assertEqual(gate_reader_modules().get(SELF), "markdown-runtime-reader")
        staged = {
            case.id().rsplit(".", 2)[-2]
            for case in module_test_cases(__name__)
            if STAGED_ARTIFACT_SCOPE in gate_scopes_running(case)
        }
        self.assertEqual(
            staged,
            {"StagedGuideAdmissionTests", "LiveSweepTests", "ContractTextTests"},
        )

    def test_an_unrelated_staged_role_is_not_a_guide_admission_subject(self) -> None:
        self.assertEqual(
            guide_admission_subjects(
                ["docs/impl-guides/example-impl-report-20260907-1700.md"]
            ),
            [],
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class StagedGuideAdmissionTests(unittest.TestCase):
    """The staged gate's own class: it reads guides and no other staged role.

    `staged-artifact`: the subject is the bound staged set itself, read from the
    dispatcher's validated `--path` overlay rather than re-derived from Git, so it
    still speaks when no work tree derivation is available. A staged subject naming no
    guide leaves nothing to assert and skips, which is what keeps a guide-scope defect
    from blocking an implementation, verification or documentation staging.
    """

    def test_staged_guides_declare_gate_readers(self) -> None:
        staged = staged_subject_paths()
        if staged is None:
            self.skipTest("no staged subject is bound to the guide-admission reader")
        guides = guide_admission_subjects(staged)
        if not guides:
            self.skipTest(
                f"staged subject {sorted(staged)} contains no implementation guide"
            )
        readers = reader_blocked_roles()
        # Round 29 (`…-20260910-0900-flow-enforcement.md#OP-03`, F-136): the staged
        # subject lives in the repository the dispatcher bound, which is this toolkit's
        # own checkout only when no `LIFECYCLE_GATE_TARGET_ROOT` is set. Reading it from
        # `ROOT` refused every correct foreign guide as "unreadable" — the false red
        # that mirrors the false green the creation-owner sweep had.
        target = artifact_target_root()
        defects: list[str] = []
        for guide in guides:
            path = target / guide
            if not path.is_file():
                defects.append(f"{guide}: staged guide is unreadable")
                continue
            defects.extend(
                f"{guide}: {defect}"
                for defect in gate_reader_scope_defects(
                    path.read_text(encoding="utf-8"), readers
                )
            )
        self.assertEqual(defects, [])


@gate_scope(WHOLE_TREE_SCOPE)
class PlannerTemplateTests(unittest.TestCase):
    """`whole-tree`: the subject is one fixed planner file, never the staged set."""

    def test_the_card_template_emits_its_derived_gate_reader_field(self) -> None:
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        card_format = planner.split("## IMPLEMENTATION CARD FORMAT", 1)[1].split(
            "## New Patterns This Guide Introduces", 1
        )[0]
        self.assertEqual(card_format.count("**Gate reader:**"), 2, card_format)
        instruction, template = card_format.split("```markdown", 1)
        self.assertIn("final `#### Scope`", instruction)
        self.assertIn("`GATE_COMMANDS`", instruction)
        self.assertIn("omit the row when", instruction)
        self.assertEqual(template.count("**Gate reader:**"), 1, template)


def _card(scope: str, field: str = "") -> str:
    declaration = f"{field}\n" if field else ""
    return (
        "### IMPL-01: a card\n\n"
        f"{declaration}"
        "#### Context\n\nprose\n\n"
        f"#### Scope\n- Files: {scope}\n\n"
        "#### Definition of Done\n- [ ] done\n"
    )


@gate_scope(WHOLE_TREE_SCOPE)
class ScopeReconciliationTests(unittest.TestCase):
    """`whole-tree`: every subject here is a synthetic `_card(...)` fixture."""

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
        self.assertEqual(
            set(self.readers[self.finding]),
            {
                "documentation",
                "guide-goal-plan",
                "implementation",
                "outcome-decision-merge",
                "retained-evidence",
                "source",
                "verification",
            },
        )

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
    """Declared per method: the three tests below have three different subjects."""

    def guides(self) -> tuple[list[str], list[str]] | None:
        """Post-rule and pre-rule guide-shaped paths, or `None` if ungrounded."""
        additions = tracked_guide_additions()
        if additions is None:
            return None
        post = tracked_guides_added_after(GATE_READER_SCOPE_RULE_COMMIT, additions)
        if post is None:
            return None
        pre = sorted(set(additions) - set(post))
        return post, pre

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_post_rule_subject_is_clean(self) -> None:
        # `corpus-sweep`: the subject is a set of live tracked paths that this test
        # runs the rule over. It is not narrowed to the staged subject, and does not
        # need to be — `tracked_guide_additions()` already carries the staged-new arm,
        # so the staged guide is IN this subject, and every other member is a committed
        # guide the whole-tree gate keeps green. Three committed post-rule guides is
        # also the whole cost of not narrowing.
        #
        # A post-rule guide named in `GATE_READER_SCOPE_DEFECT_CEILING` is excluded
        # here, the same way the pre-rule corpus is: it is already committed and
        # immutable, so a defect inside it has no legal repair. Its own count is
        # bound, not ignored — `ImmutableGuideDefectCeilingTests` enforces the
        # ceiling — so this exclusion cannot silently grow to cover an unbounded
        # guide.
        guides = self.guides()
        if guides is None:
            self.skipTest("no Git work tree; cannot bound the subject")
        post, _ = guides
        readers = reader_blocked_roles()
        defects: list[str] = []
        for guide in post:
            if guide in GATE_READER_SCOPE_DEFECT_CEILING:
                continue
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

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_is_excluded_and_would_have_failed(self) -> None:
        # `whole-tree`: the pre-rule set is frozen by construction, so a staged path can
        # never join it and these floors are a property of the reader, not of any staged
        # artifact — the boundary `sweeping_the_whole_corpus()` states for floors that
        # sit inside a narrowed sweep, reached here by the declaration instead.
        #
        # Non-vacuity and the boundary gate in one measurement, taken from real
        # artifacts: the pre-rule set is frozen by construction (a guide committed
        # today can never be an ancestor of `GATE_READER_SCOPE_RULE_COMMIT`), so it
        # is a stable control — ungated, this sweep would redden on 78 immutable
        # guides with no legal repair available.
        guides = self.guides()
        if guides is None:
            self.skipTest("no Git work tree; cannot bound the subject")
        _, pre = guides
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_GATE_READER_SCOPE_REPORT_FLOOR,
            f"the pre-rule guide corpus holds {len(pre)}, below the "
            f"{PRE_RULE_GATE_READER_SCOPE_REPORT_FLOOR} measured; that set cannot "
            "shrink legally",
        )
        readers = reader_blocked_roles()
        violating = 0
        for guide in pre:
            path = ROOT / guide
            if not path.is_file():
                continue
            if gate_reader_scope_defects(path.read_text(encoding="utf-8"), readers):
                violating += 1
        self.assertGreaterEqual(
            violating,
            PRE_RULE_GATE_READER_SCOPE_VIOLATION_FLOOR,
            f"only {violating} pre-rule guide(s) would fail the scope-declaration "
            f"rule, below the {PRE_RULE_GATE_READER_SCOPE_VIOLATION_FLOOR} measured "
            "— the rule or the boundary has moved and this guard is reading nothing",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_fixture_guide_reddens_the_same_sweep(self) -> None:
        # `whole-tree`: a synthetic `_card(...)` fixture, not a tracked path.
        readers = reader_blocked_roles()
        module = _module_for("markdown-runtime-reader", readers)
        self.assertEqual(len(gate_reader_scope_defects(_card(module), readers)), 1)


# --- IV-02: a sweep over live tracked paths may not be declared `whole-tree` ----------
#
# `IV-02` (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-
# impl-guide-20260906-1410-verify-report-20260906-1707.md`) measured four classes in
# `tests/test_report_content_contract.py` carrying a
# `test_the_committed_corpus_is_scoped_at_the_rule_commit` whose subject is
# `tracked_report_corpus(...)` — a set of live tracked paths, the textbook
# `corpus-sweep` class — yet each declared `@gate_scope(WHOLE_TREE_SCOPE)`.
# `SCOPE_GATES[WHOLE_TREE_SCOPE]` is `{whole-tree}`, so the staged gate never ran them
# over the artifact being staged. The measured cost was `IV-01`: round 10's own
# implementation report passed its staged gate and then reddened the whole tree
# permanently, on a committed and therefore unrepairable artifact.
#
# The reader below is the class-level guard. Its subject is every `tests/test_*.py`,
# read by AST — never executed and never imported, so a module that is red or slow is
# still read. Membership is derived from two properties of a test's own body, both of
# which must hold:
#
#   corpus helper    the body directly calls one of `CORPUS_SUBJECT_HELPERS` — the
#                    derivations whose value is a set of live tracked repository paths.
#   rule predicate   the body directly calls a `*_errors` / `*_defects` function — this
#                    repository's naming convention for "apply the rule to a subject".
#
# Both together are what "the subject is a tracked-path set" means operationally: a test
# that derives the corpus *and* runs the rule over it can speak about one staged
# artifact, so the staged gate must run it. Either alone is deliberately not enough, and
# that is what keeps the reader from over-reaching onto its neighbours. A test that
# derives the corpus to assert a property of the *reader* — `SettledSubjectGateTests`'
# blinded-parser controls, `ProbeResultsTableInImplementationReportsTests`'
# boundary-minimality check — runs no rule predicate and stays legitimately
# `whole-tree`. Measured over the tree this rule landed in: exactly the four `IV-02`
# named matched before the repair, and nothing else in 59 modules.
#
# Only a *direct* call in the test's own body counts. A derivation reached through a
# helper method (`self.reports()`, `self.guides()`) is invisible here on purpose: the
# declaration is a statement about that test, and inferring across call boundaries is
# the substring-heuristic failure `tests/gate_scope.py` records in `gate_scope`'s own
# docstring.
CORPUS_SUBJECT_HELPERS = frozenset(
    {
        "tracked_report_corpus",
        "tracked_guide_additions",
        "tracked_guide_texts",
        "tracked_markdown_records",
    }
)
RULE_PREDICATE_SUFFIXES = ("_errors", "_defects")
WHOLE_TREE_DECLARATION = "WHOLE_TREE_SCOPE"


def _declared_scope_names(
    node: ast.ClassDef | ast.FunctionDef,
) -> tuple[str, ...] | None:
    """The `gate_scope(...)` argument names on one node, or `None` if it declares none.

    The decorator's arguments are read as written — a bare name, a dotted attribute or
    a string literal — because this reader parses source and never imports it.
    """
    for decorator in node.decorator_list:
        if not isinstance(decorator, ast.Call):
            continue
        func = decorator.func
        name = getattr(func, "id", None) or getattr(func, "attr", None)
        if name != "gate_scope":
            continue
        declared: list[str] = []
        for argument in decorator.args:
            if isinstance(argument, ast.Name):
                declared.append(argument.id)
            elif isinstance(argument, ast.Attribute):
                declared.append(argument.attr)
            elif isinstance(argument, ast.Constant) and isinstance(argument.value, str):
                declared.append(argument.value)
        return tuple(declared)
    return None


def _called_names(node: ast.AST) -> set[str]:
    """Every plain function name called directly inside `node`."""
    called: set[str] = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            name = getattr(child.func, "id", None)
            if isinstance(name, str):
                called.add(name)
    return called


def misdeclared_corpus_sweeps(source: str, *, module: str) -> list[str]:
    """One defect per test declared `whole-tree` whose subject is a tracked-path set.

    `module` names the file in the defect text so a failure is actionable without
    re-deriving where it came from.
    """
    defects: list[str] = []
    tree = ast.parse(source)
    for klass in ast.walk(tree):
        if not isinstance(klass, ast.ClassDef):
            continue
        class_scope = _declared_scope_names(klass)
        for member in klass.body:
            if not isinstance(member, ast.FunctionDef):
                continue
            if not member.name.startswith("test"):
                continue
            declared = _declared_scope_names(member)
            if declared is None:
                declared = class_scope
            if declared is None or WHOLE_TREE_DECLARATION not in declared:
                continue
            called = _called_names(member)
            corpus = sorted(called & CORPUS_SUBJECT_HELPERS)
            predicates = sorted(
                name for name in called if name.endswith(RULE_PREDICATE_SUFFIXES)
            )
            if not corpus or not predicates:
                continue
            defects.append(
                f"{module}::{klass.name}::{member.name} declares "
                f"{WHOLE_TREE_DECLARATION} but its subject is a set of live tracked "
                f"paths ({', '.join(corpus)}) that it runs a rule over "
                f"({', '.join(predicates)}); the staged gate therefore never applies "
                "it to the artifact being staged — declare CORPUS_SWEEP_SCOPE"
            )
    return defects


@gate_scope(WHOLE_TREE_SCOPE)
class MisdeclaredCorpusSweepTests(unittest.TestCase):
    """A tracked-path subject belongs to `corpus-sweep`, never to `whole-tree`.

    `whole-tree`: three synthetic fixtures and one AST sweep over `tests/test_*.py`.
    That last subject is source this gate never stages — `markdown-runtime-reader` runs
    for Markdown roles, never for `executable` — so it cannot speak about a staged path.
    """

    FIXTURE = (
        "@gate_scope(WHOLE_TREE_SCOPE)\n"
        "class InheritedTests(unittest.TestCase):\n"
        "    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self):\n"
        "        post, pre = tracked_report_corpus(RULE_COMMIT)\n"
        "        assert not [t for _r, t in post if installation_field_errors(t)]\n"
        "\n\n"
        "class DeclaredPerMethodTests(unittest.TestCase):\n"
        "    @gate_scope(WHOLE_TREE_SCOPE)\n"
        "    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self):\n"
        "        post, pre = tracked_report_corpus(RULE_COMMIT)\n"
        "        guides = tracked_guide_texts()\n"
        "        assert not [t for _r, t in post if probe_coverage_errors(t)]\n"
        "        assert not [t for _r, t in post if dod_figure_errors(t)]\n"
        "\n"
        "    @gate_scope(WHOLE_TREE_SCOPE)\n"
        "    def test_a_second_misdeclared_sweep(self):\n"
        "        post, pre = tracked_report_corpus(RULE_COMMIT)\n"
        "        assert not [t for _r, t in post if whole_tree_reading_errors(t)]\n"
        "\n"
        "    @gate_scope(WHOLE_TREE_SCOPE)\n"
        "    def test_a_fourth_misdeclared_sweep(self):\n"
        "        post, pre = tracked_report_corpus(RULE_COMMIT)\n"
        "        assert not [t for _r, t in post if reported_artifact_errors(t)]\n"
    )

    def test_a_fixture_module_carrying_the_base_declarations_is_flagged(self) -> None:
        # The fixture reproduces the four declarations `IV-02` measured at the base:
        # one inherited from its class, three declared on the method.
        defects = misdeclared_corpus_sweeps(
            self.FIXTURE, module="tests/test_fixture.py"
        )
        self.assertEqual(len(defects), 4, defects)
        for defect in defects:
            self.assertIn("tests/test_fixture.py", defect)
            self.assertIn("CORPUS_SWEEP_SCOPE", defect)
            self.assertIn("tracked_report_corpus", defect)
        self.assertIn("InheritedTests", defects[0])
        self.assertIn("probe_coverage_errors", defects[1])

    def test_the_correct_declaration_and_the_two_halves_alone_are_clean(self) -> None:
        # Three negative controls, each removing exactly one of the three conditions.
        corrected = self.FIXTURE.replace("WHOLE_TREE_SCOPE", "CORPUS_SWEEP_SCOPE")
        self.assertEqual(
            misdeclared_corpus_sweeps(corrected, module="tests/test_fixture.py"), []
        )
        reader_only = (
            "class ReaderTests(unittest.TestCase):\n"
            "    @gate_scope(WHOLE_TREE_SCOPE)\n"
            "    def test_the_boundary_cannot_drift(self):\n"
            "        post, pre = tracked_report_corpus(RULE_COMMIT)\n"
            "        assert len(pre) >= FLOOR\n"
        )
        self.assertEqual(
            misdeclared_corpus_sweeps(reader_only, module="tests/test_fixture.py"), []
        )
        fixture_subject = (
            "class FixtureTests(unittest.TestCase):\n"
            "    @gate_scope(WHOLE_TREE_SCOPE)\n"
            "    def test_a_synthetic_report_fails(self):\n"
            "        assert installation_field_errors(self.report())\n"
        )
        self.assertEqual(
            misdeclared_corpus_sweeps(fixture_subject, module="tests/test_fixture.py"),
            [],
        )

    def test_a_method_declaration_overrides_its_class(self) -> None:
        source = (
            "@gate_scope(WHOLE_TREE_SCOPE)\n"
            "class Mixed(unittest.TestCase):\n"
            "    @gate_scope(CORPUS_SWEEP_SCOPE)\n"
            "    def test_declared_correctly(self):\n"
            "        post, pre = tracked_report_corpus(RULE_COMMIT)\n"
            "        assert not [t for _r, t in post if installation_field_errors(t)]\n"
        )
        self.assertEqual(
            misdeclared_corpus_sweeps(source, module="tests/test_fixture.py"), []
        )

    def test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths(
        self,
    ) -> None:
        modules = sorted((ROOT / "tests").glob("test_*.py"))
        self.assertGreater(len(modules), 20, "the sweep found suspiciously few modules")
        defects: list[str] = []
        for module in modules:
            defects.extend(
                misdeclared_corpus_sweeps(
                    module.read_text(encoding="utf-8"),
                    module=module.relative_to(ROOT).as_posix(),
                )
            )
        self.assertEqual(defects, [])


@gate_scope(WHOLE_TREE_SCOPE)
class ContractTextTests(unittest.TestCase):
    """`whole-tree` by default: one fixed reference file. The sweep declares itself."""

    def setUp(self) -> None:
        self.text = LIFECYCLE.read_text(encoding="utf-8")

    def test_the_binding_clause_is_present_on_one_physical_line(self) -> None:
        # A Markdown soft wrap between the two phrases reads as zero: the source's own
        # pattern forbids a newline between them.
        self.assertTrue(BINDING.search(self.text))

    def test_the_rule_names_the_route_out_and_the_plan_time_field(self) -> None:
        for phrase in ("**Gate reader:**", "park", "direct commit", "restoration"):
            self.assertIn(phrase, self.text)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_rule_has_exactly_one_home(self) -> None:
        # `corpus-sweep`: the subject is every active instruction Markdown file, and a
        # staged one adding a second home is exactly what this must refuse before the
        # commit rather than after it.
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
