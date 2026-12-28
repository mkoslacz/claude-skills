from __future__ import annotations

import ast
import importlib.util
import re
import sys
import unittest
from pathlib import Path

from tests.gate_scope import (
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
)
from tests.test_skill_behaviour import (
    CONDITION_MARKERS,
    invocation_files,
    mandatory_references,
    skill_files,
)


ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "references" / "review-cycle-phase-contract.py"
SPEC = importlib.util.spec_from_file_location(
    "review_cycle_phase_contract", CONTRACT_PATH
)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import machinery failure
    raise RuntimeError(f"cannot load {CONTRACT_PATH}")
CONTRACT = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CONTRACT
SPEC.loader.exec_module(CONTRACT)


SOURCE = "docs/audits/source.md"
SOURCE_OP_01 = f"{SOURCE}#OP-01"
ENTRY_PROJECTION = "docs/audits/merged.md"
GUIDE = "docs/impl-guides/guide.md"
REFERENCE = ROOT / "references" / "prototype-delivery-phase-machine.md"
REVIEW_CYCLE_SKILL = ROOT / "review-cycle" / "SKILL.md"
DIVERGENT_LEDGER_DISPATCH = ROOT / "references" / "divergent-ledger-dispatch.md"
GOAL_LOOP_REFERENCE = ROOT / "references" / "goal-loop.md"
START_IMPL_SKILL = ROOT / "start-impl" / "SKILL.md"
WORKER_PROTOCOL = ROOT / "references" / "worker-execution-protocol.md"
MANDATORY_PHASE_FIELDS = (
    "entry_projection",
    "root_sources",
    "work_source",
    "effect_source",
    "outcome_pending",
    "effect_queue",
    "current_effect_source",
    "closure_guide",
    "current_guide",
    "pending_implementation_attempt",
    "latest_impl_report",
    "verification_chain_head",
    "repair_cards",
    "invocation_interface_cards",
    "target_open_refs",
    "O(n)",
    "left(n)",
    "entered(n)",
    "target_subset",
    "entering_ref_accounting",
    "severity_floor",
    "delivery_round",
)


class CycleAContinuationDocumentationTests(unittest.TestCase):
    """The divergent-ledger route must be visible where dispatch actually occurs."""

    @staticmethod
    def _section(text: str, heading: str) -> str:
        start = text.index(heading)
        candidates = (
            index
            for marker in ("\n## ", "\n### ")
            if (index := text.find(marker, start + len(heading))) != -1
        )
        end = min(candidates, default=len(text))
        return text[start:end]

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_review_cycle_cites_the_moved_reference_conditionally_in_its_section(
        self,
    ) -> None:
        skill = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        heading = "### Divergent blocked ledger"

        def conditional_citations(text: str) -> list[str]:
            surface = self._section(text, heading)
            return [
                line.strip()
                for line in surface.splitlines()
                if "references/divergent-ledger-dispatch.md" in line
                and set(re.findall(r"\w+", line.casefold())) & CONDITION_MARKERS
            ]

        citations = conditional_citations(skill)
        self.assertEqual(len(citations), 1)
        citation = citations[0]
        self.assertNotIn("divergent-ledger-dispatch.md", mandatory_references(skill))
        self.assertFalse(
            any(
                path.resolve() == DIVERGENT_LEDGER_DISPATCH.resolve()
                for skill_name in skill_files()
                for path in invocation_files(skill_name)
            )
        )

        without_citation = skill.replace(citation, "", 1)
        self.assertFalse(conditional_citations(without_citation))


class ContractShapeTests(unittest.TestCase):
    def test_delivery_round_contract_is_one_attempt_not_a_wave_or_ledger_tick(
        self,
    ) -> None:
        phase_reference = " ".join(REFERENCE.read_text(encoding="utf-8").split())
        review_cycle = " ".join(REVIEW_CYCLE_SKILL.read_text(encoding="utf-8").split())
        goal_loop = " ".join(GOAL_LOOP_REFERENCE.read_text(encoding="utf-8").split())
        start_impl = " ".join(START_IMPL_SKILL.read_text(encoding="utf-8").split())

        self.assertEqual(CONTRACT.DEFAULT_ROUND_BOUND, 5)
        self.assertIn("## Delivery-round boundary", phase_reference)
        self.assertIn(
            "counts one executable `/start-impl` attempt ending in its fresh independent",
            phase_reference,
        )
        self.assertIn(
            "the bound fires before implementation attempt `N + 1`",
            phase_reference,
        )
        self.assertIn(
            "plan-selected positive integer `N` is cycle-wide",
            review_cycle,
        )
        self.assertIn(
            "each dirty exact repair `/start-impl` → verify",
            review_cycle,
        )
        self.assertIn(
            "every dirty exact repair → fresh verify is the next",
            goal_loop,
        )
        self.assertIn("plan-selected positive bound `N`", goal_loop)
        self.assertIn(
            "selected numeric `N` and its numeric `N + 1`",
            goal_loop,
        )
        self.assertIn("dla próby {N + 1} po {N}-tym verify", goal_loop)
        recovery = (
            "PROCEED at expected HEAD: native shared writers need start-native PASS, others CLEAN; "
            "otherwise STOP. Never run Git recovery or discard work."
        )
        self.assertIn(recovery, WORKER_PROTOCOL.read_text(encoding="utf-8"))
        self.assertIn("tools/context_packet.py full-prefix", start_impl)
        collapsed_start = " ".join(start_impl.split())
        self.assertIn("emit", collapsed_start)
        self.assertIn("unchanged", collapsed_start)

    def test_target_iv_replan_gate_is_wired_through_operator_docs(self) -> None:
        documents = (
            (REVIEW_CYCLE_SKILL, "Cumulatively dirty cards take precedence"),
            (
                GOAL_LOOP_REFERENCE,
                "Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs",
            ),
            (
                START_IMPL_SKILL,
                "While measured dirty cards remain, repair the exact same-guide selection first",
            ),
        )
        for document, required in documents:
            with self.subTest(document=document.name):
                self.assertIn(
                    required,
                    " ".join(document.read_text(encoding="utf-8").split()),
                )

    def test_delivery_round_identity_mutations_redden_subject_branch_contract(
        self,
    ) -> None:
        """A round is one subject/branch attempt, never a scheduling-unit counter."""

        source = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        subject_identity = (
            "one executable implementation → fresh independent\n"
            "verification attempt for one admitted topic/subject/branch"
        )
        non_equivalence = (
            "It is **not** a counter of guides, steps, workstreams, phases, guide execution waves, outcomes,\n"
            "or `O(n)` observations."
        )
        dirty_repair = "each dirty exact repair `/start-impl` → verify"

        def has_explicit_identity(document: str) -> bool:
            return (
                subject_identity in document
                and non_equivalence in document
                and dirty_repair in document
            )

        self.assertTrue(has_explicit_identity(source))
        for mutation, old, new in (
            (
                "workstream-in-place-of-subject",
                subject_identity,
                "one implementation workstream",
            ),
            (
                "counter-in-place-of-non-equivalence",
                non_equivalence,
                "It is a counter of steps.",
            ),
            (
                "ledger-observation-omitted",
                "or `O(n)` observations.",
                "",
            ),
            (
                "dirty-repair-no-longer-counts",
                dirty_repair,
                "each dirty exact repair stays in the previous attempt",
            ),
        ):
            with self.subTest(mutation=mutation):
                self.assertEqual(
                    source.count(old), 1, f"mutation target is not unique: {old!r}"
                )
                mutated = source.replace(old, new, 1)
                self.assertFalse(has_explicit_identity(mutated))

    def test_module_has_no_persistence_surface(self) -> None:
        source = CONTRACT_PATH.read_text(encoding="utf-8")
        for forbidden in (
            "write_text(",
            "write_bytes(",
            "json.dump(",
            "pickle.dump(",
            "sqlite3",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_every_phase_printout_carries_all_pointers_sets_and_costs(self) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        start = text.index("## Mandatory phase printout")
        end = text.index("## Conformance phases", start)
        printout = text[start:end]
        collapsed = " ".join(printout.split())

        for field in MANDATORY_PHASE_FIELDS:
            with self.subTest(field=field):
                self.assertIn(f"{field}:", printout)
        self.assertIn("For a live run use the fields from `resume`", collapsed)
        self.assertIn("Legacy refs remain visible", collapsed)
        self.assertIn("never become target cards", collapsed)

    def test_the_printout_bounds_o_n_and_states_its_equivalence(self) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        start = text.index("## Mandatory phase printout")
        end = text.index("## Conformance phases", start)
        printout = text[start:end]
        block = printout.split("```text", 1)[1].split("```", 1)[0]
        fields = {
            line.split(":", 1)[0].strip(): line.split(":", 1)[1].strip()
            for line in block.splitlines()
            if ":" in line
        }
        self.assertEqual(len(fields), len(MANDATORY_PHASE_FIELDS))
        open_set_field = fields["O(n)"]
        self.assertFalse(open_set_field.startswith("["))
        self.assertRegex(open_set_field, r"(?i)\bdigest\b")
        self.assertRegex(open_set_field, r"(?i)\bcardinality\b")
        self.assertRegex(open_set_field, r"(?i)global")
        # The two deltas stay full literal enumerations; the reconstruction needs them.
        for delta in ("left(n)", "entered(n)"):
            with self.subTest(field=delta):
                self.assertTrue(fields[delta].startswith("["))
                self.assertRegex(fields[delta], r"(?i)\ball\b")

        paragraph = printout.split("```", 2)[2].strip().split("\n\n", 1)[0]
        self.assertEqual(
            "`O(n)` is printed as a bounded stand-in — one SHA-256 digest over the "
            "canonically ordered (sorted) open refs, plus its cardinality — while "
            "`left(n)` and `entered(n)` stay full literal enumerations: the "
            "reconstruction needs the deltas and the round's own work bounds them. "
            "The stored `O(n-1)` minus the printed `left(n)` plus the printed "
            "`entered(n)` re-derives `O(n)` exactly. `round_close.py resume` checks "
            "each ledger row's printed digest against its retained snapshot. "
            "Cardinality alone never satisfies the check, because two distinct "
            "same-size sets carry different digests.",
            " ".join(paragraph.split()),
        )

    def test_projection_is_legal_initial_work_but_never_a_singleton_root(self) -> None:
        initial = CONTRACT.PhasePointers(
            entry_projection=ENTRY_PROJECTION,
            root_sources=(SOURCE,),
            work_source=ENTRY_PROJECTION,
            effect_source=None,
            closure_guide=GUIDE,
            current_guide=GUIDE,
            outcome_pending=(SOURCE,),
            target_open_refs=frozenset({SOURCE_OP_01}),
            global_open_set=frozenset({SOURCE_OP_01}),
            target_subset=frozenset({SOURCE_OP_01}),
        )
        self.assertEqual(initial.work_source, ENTRY_PROJECTION)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "projection is not a root"
        ):
            CONTRACT.PhasePointers(
                entry_projection=ENTRY_PROJECTION,
                root_sources=(ENTRY_PROJECTION,),
                work_source=ENTRY_PROJECTION,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(ENTRY_PROJECTION,),
                target_open_refs=frozenset({f"{ENTRY_PROJECTION}#OP-01"}),
                global_open_set=frozenset({f"{ENTRY_PROJECTION}#OP-01"}),
                target_subset=frozenset({f"{ENTRY_PROJECTION}#OP-01"}),
            )

    def test_the_phase_contract_performs_no_io(self) -> None:
        """The recorded measurement, re-run: a later I/O import fails here."""

        tree = ast.parse(CONTRACT_PATH.read_text(encoding="utf-8"))
        imported: set[str] = set()
        pathlib_names: set[str] = set()
        opened: list[str] = []
        attributes: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module is not None:
                    imported.add(node.module.split(".")[0])
                if node.module == "pathlib":
                    pathlib_names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id == "open":
                    opened.append(node.func.id)
            elif isinstance(node, ast.Attribute):
                attributes.add(node.attr)
        self.assertEqual(imported & {"os", "subprocess", "glob", "shutil", "io"}, set())
        self.assertEqual(pathlib_names, {"PurePosixPath"})
        self.assertEqual(opened, [])
        self.assertEqual(attributes & {"read_text", "write_text", "open"}, set())


class ExactRefTests(unittest.TestCase):
    def test_a_comma_joined_identity_names_its_value(self) -> None:
        value = "docs/audits/a.md#CR-01,docs/audits/b.md#CR-02"

        with self.assertRaises(CONTRACT.EvidenceViolation) as caught:
            CONTRACT._exact_ref(value)

        self.assertEqual(
            str(caught.exception),
            "identity path of 'docs/audits/a.md#CR-01,docs/audits/b.md#CR-02' "
            "must be one exact Markdown path",
        )
        exact = "docs/audits/a.md#CR-01"
        self.assertEqual(CONTRACT._exact_ref(exact), exact)

        with self.assertRaises(CONTRACT.EvidenceViolation) as caught:
            CONTRACT._normalise_ref_set(
                {value}, boundary="public input", label="sources"
            )
        self.assertIn(value, str(caught.exception))


@gate_scope(WHOLE_TREE_SCOPE)
class LedgerTerminatorVocabularyTests(unittest.TestCase):
    def test_the_vocabulary_is_none_then_success_then_every_stop_reason(self) -> None:
        expected = (
            "none",
            CONTRACT.Phase.SUCCESS.value,
            *(reason.value for reason in CONTRACT.StopReason),
        )
        self.assertEqual(CONTRACT.LEDGER_TERMINATORS, expected)
        self.assertEqual(len(set(expected)), len(expected))

    def test_a_value_one_character_off_is_outside_the_vocabulary(self) -> None:
        for admitted in CONTRACT.LEDGER_TERMINATORS:
            for near in (
                admitted.upper(),
                f" {admitted}",
                f"{admitted} ",
                admitted[:-1],
            ):
                with self.subTest(admitted=admitted, near=near):
                    self.assertNotIn(near, CONTRACT.LEDGER_TERMINATORS)


if __name__ == "__main__":
    unittest.main()
