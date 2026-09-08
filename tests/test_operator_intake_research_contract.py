"""Contract tests for research-before-OP conversational intake."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from typing import Any, cast
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "references" / "operator-intake-research.md"
ENTRY_PATH = ROOT / "references" / "review-cycle-change-entry.md"
IMPL_GUIDE_PATH = ROOT / "impl-guide" / "SKILL.md"
ROUTING_PATH = ROOT / "tests" / "fixtures" / "skill-behaviour" / "routing-briefs.json"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def normalized(text: str) -> str:
    return " ".join(text.split())


def section(text: str, heading: str) -> str:
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line.strip() == heading]
    if len(starts) != 1:
        raise AssertionError(f"expected one {heading!r}, found {len(starts)}")
    start = starts[0]
    level = len(heading) - len(heading.lstrip("#"))
    end = len(lines)
    for index in range(start + 1, len(lines)):
        match = re.match(r"^(#+)\s", lines[index])
        if match and len(match.group(1)) <= level:
            end = index
            break
    return "\n".join(lines[start:end])


def fixture() -> dict[str, Any]:
    return cast(dict[str, Any], json.loads(read(ROUTING_PATH)))


class OperatorIntakeResearchContractTests(unittest.TestCase):
    def assert_impl_guide_conversation_dispatch(self) -> None:
        """Exercise the actual consumer, not only the shared reference's claim.

        The runnable surface here is Markdown instruction order.  The assertions bind the
        `conversation` call site to the same intake reference that the Review Cycle change-entry
        uses and make direct OP creation unreachable until the intake has cleared.
        """
        route = section(read(IMPL_GUIDE_PATH), "### Step 1: Parse the source report")
        intake = "`references/operator-intake-research.md`"
        # The save destination resolves through `references/artifact-roots.md` rather than
        # naming the legacy root, so the ordering is pinned on the resolved form. The
        # `before_clear` assertion above still forbids the bare legacy literal.
        direct_op = "save\n   `{audit-directory}/operator-findings-YYYYMMDD-HHMM.md`"

        self.assertIn(
            "For `conversation` or a loose description in chat, **MUST** first read and complete",
            route,
        )
        self.assertIn(intake, route)
        self.assertIn(
            "before allocating an operator-findings report path,\n   deriving a finding, or writing an `OP-nn` row",
            route,
        )
        self.assertIn("If any material intake gate remains open", route)
        self.assertIn("stop without an artifact", route)
        self.assertIn("Only after that intake clears", route)
        self.assertIn("one matching execution-preview row", route)
        self.assertIn(
            "The conversational intake dispatch\n   is not a way to re-research an exact existing report, guide, or validated package route.",
            route,
        )
        before_clear = route[: route.index("Only after that intake clears")]
        self.assertNotIn("docs/audits/operator-findings-", before_clear)
        self.assertLess(
            route.index(intake), route.index("Only after that intake clears")
        )
        self.assertLess(
            route.index("Only after that intake clears"), route.index(direct_op)
        )

    def test_dispatch_is_conditional_mandatory_and_precedes_emission(self) -> None:
        contract = normalized(
            section(read(CONTRACT_PATH), "## Mandatory conditional dispatch")
        )
        entry = normalized(section(read(ENTRY_PATH), "## Mandatory researched intake"))

        self.assertIn("`impl-guide` received `conversation`", contract)
        self.assertIn("Review Cycle selected `capability` or `direct-change`", contract)
        self.assertIn("Both callers **MUST** complete this contract", contract)
        self.assertIn("before allocating an operator-findings report path", contract)
        self.assertIn("Do not load it for an exact active report or guide", contract)
        self.assertIn("This reference emits nothing itself", contract)

        self.assertIn("**MUST** read and complete", entry)
        self.assertIn("`references/operator-intake-research.md`", entry)
        self.assertIn("before deriving or minting any source finding", entry)
        self.assertIn("not used for `delivery`", entry)
        self.assertIn("stops without an artifact", entry)

    def test_impl_guide_conversation_consumes_the_shared_intake_before_op_emission(
        self,
    ) -> None:
        self.assert_impl_guide_conversation_dispatch()

    def test_impl_guide_conversation_dispatch_mutations_fail_closed(self) -> None:
        original_read = read
        mutations = (
            (
                "remove the consumer dispatch",
                "For `conversation` or a loose description in chat, **MUST** first read and complete\n   `references/operator-intake-research.md`",
                "For `conversation`, begin planning immediately",
            ),
            (
                "let loose chat bypass the shared intake",
                "For `conversation` or a loose description in chat, **MUST** first read and complete",
                "For `conversation`, **MUST** first read and complete",
            ),
            (
                "permit direct OP creation before intake",
                "Only after that intake clears, save",
                "Save immediately before the intake clears",
            ),
            (
                "place an OP path before the cleared intake",
                "`references/operator-intake-research.md` before allocating",
                "`docs/audits/operator-findings-YYYYMMDD-HHMM.md`\n   `references/operator-intake-research.md` before allocating",
            ),
            (
                "turn an intake gate into an artifact-emitting path",
                "stop without an artifact",
                "emit a partial operator-findings artifact",
            ),
        )

        for name, old, new in mutations:
            with self.subTest(mutation=name):
                self.assertIn(old, original_read(IMPL_GUIDE_PATH))

                def mutated_read(
                    path: Path,
                    *,
                    needle: str = old,
                    replacement: str = new,
                ) -> str:
                    text = original_read(path)
                    if path == IMPL_GUIDE_PATH:
                        return text.replace(needle, replacement, 1)
                    return text

                with (
                    mock.patch(f"{__name__}.read", side_effect=mutated_read),
                    self.assertRaises(AssertionError),
                ):
                    self.assert_impl_guide_conversation_dispatch()

    def test_brief_and_ledger_identities_are_stable_and_hypotheses_stay_labeled(
        self,
    ) -> None:
        brief = normalized(
            section(read(CONTRACT_PATH), "## Preserve the operator brief")
        )
        ledger = normalized(
            section(read(CONTRACT_PATH), "## Evidence order and ledgers")
        )

        self.assertIn("source order and assign `B-01`, `B-02`, ...", brief)
        self.assertIn("requirement losslessly in source order", brief)
        self.assertIn(
            "Never reorder, renumber, merge, deduplicate, or reuse IDs", brief
        )
        self.assertIn("later requirement receives the next unused number", brief)
        self.assertIn("faithful repository-facing English rendering", brief)
        self.assertIn(
            "translation never becomes permission to summarize away meaning", brief
        )
        self.assertIn("never silently dropped", brief)

        for header in ("Evidence ID", "Conflict ID", "Assumption ID"):
            with self.subTest(header=header):
                self.assertIn(header, ledger)
        for identity in ("E-01", "C-01", "A-01"):
            with self.subTest(identity=identity):
                self.assertIn(identity, ledger)
        self.assertIn("stable, append-only IDs in discovery order", ledger)
        self.assertIn("Model knowledge never receives `observed` status", ledger)
        self.assertIn("may not support a finding by itself", ledger)
        self.assertIn("stop at `G-EVIDENCE`", ledger)

    def test_web_use_or_skip_is_a_deterministic_material_decision(self) -> None:
        web = normalized(section(read(CONTRACT_PATH), "## Deterministic web decision"))

        self.assertRegex(
            web,
            re.compile(
                r"web_required = operator_requested OR \(material_claim_unresolved "
                r"AND \(unstable OR externally_governed OR high_stakes\) "
                r"AND no_current_authoritative_evidence\)"
            ),
        )
        self.assertIn("record `Web: use`", web)
        self.assertIn("current primary or official sources", web)
        self.assertIn("stop at `G-WEB`", web)
        self.assertIn("record `Web: skip`", web)
        self.assertIn(
            "decisive local, supplied-reference, or canonical evidence IDs", web
        )
        self.assertIn("instruction to browse selects `use`", web)
        self.assertIn("generic desire to be thorough does not select `use`", web)

    def test_material_gates_stop_without_partial_findings(self) -> None:
        gates = section(read(CONTRACT_PATH), "## Material gates")
        gate_ids = set(re.findall(r"^\| `(G-[A-Z]+)` \|", gates, re.MULTILINE))

        self.assertEqual(
            gate_ids,
            {
                "G-TARGET",
                "G-ACCEPTANCE",
                "G-REFERENCE",
                "G-INJECTION",
                "G-CONFLICT",
                "G-EVIDENCE",
                "G-WEB",
                "G-DECISION",
            },
        )
        gates_flat = normalized(gates)
        self.assertIn("Stop before creating a report or OP row", gates_flat)
        self.assertIn("surface the exact quote and source", gates_flat)
        self.assertIn("ask the smallest question that selects one", gates_flat)
        self.assertIn("Do not emit a partial set of findings", gates_flat)
        self.assertIn("status `non-material`", gates_flat)

    def test_report_trace_runs_from_brief_through_execution_preview(self) -> None:
        contract = read(CONTRACT_PATH)
        report = normalized(
            section(contract, "## One ordinary report after the gates clear")
        )
        ordered_headings = (
            "1. `## Brief coverage`",
            "2. `## Research evidence`",
            "3. `## Conflicts`",
            "4. `## Assumptions`",
            "5. `## Gate decisions`",
            "6. `## Findings`",
            "7. `## Expected effects`",
            "8. `## Execution preview`",
            "9. `## Handoff`",
        )
        positions = [report.find(heading) for heading in ordered_headings]

        self.assertNotIn(-1, positions)
        self.assertEqual(positions, sorted(positions))
        self.assertIn(
            "B-nn -> E-nn -> OP-nn -> exact report path#OP-nn expected-effect row",
            report,
        )
        self.assertIn("-> OP-nn execution-preview row", report)
        self.assertIn("every actionable `B-nn`", report)
        self.assertIn("every emitted `OP-nn` to at least one observed row", report)
        self.assertIn("exactly one ordinary row per `OP-nn`", report)
        self.assertIn(
            "Finding | What changes | How success is checked | Evidence / assumption | Out of scope",
            report,
        )
        self.assertIn("no `IMPL-nn` is minted here", report)
        self.assertIn("`What will be done`", report)
        self.assertIn("one-for-one, in finding order", report)
        self.assertIn("exact operator-findings report", report)

    def test_no_generic_research_bypass_or_second_lifecycle_store(self) -> None:
        contract = normalized(read(CONTRACT_PATH))

        self.assertIn("There is no generic research bypass", contract)
        self.assertIn("never skip named/local reconciliation", contract)
        self.assertIn("Create exactly one ordinary operator-findings report", contract)
        self.assertIn("This reference emits nothing itself", contract)
        self.assertIn(
            "Intake `B/E/C/A/G` identities never enter Handoff Scope", contract
        )
        self.assertIn("Keep no sidecar, draft ledger, receipt, registry", contract)

    def test_decision_examples_cover_all_required_intake_cases(self) -> None:
        examples = section(read(CONTRACT_PATH), "## Decision examples")
        cases = set(re.findall(r"^\| `([a-z-]+)` \|", examples, re.MULTILINE))

        self.assertEqual(
            cases,
            {
                "local-only",
                "required-web",
                "supplied-reference",
                "injection",
                "missing-decision",
                "polish-bullets",
            },
        )
        self.assertIn("`Web: skip`", examples)
        self.assertIn("`Web: use`", examples)
        self.assertIn("`G-REFERENCE`", examples)
        self.assertIn("`G-INJECTION`", examples)
        self.assertIn("`G-DECISION`", examples)
        self.assertIn("print `What will be done`", examples)

    def test_polish_bullet_fixture_routes_to_existing_entry_and_owes_preview(
        self,
    ) -> None:
        cases = {case.get("contract"): case for case in fixture()["briefs"]}
        case = cases["researched-intake-pl"]

        self.assertEqual(case["expected"], ["impl-guide"])
        self.assertEqual(case["brief"].count("\n- "), 2)
        self.assertFalse(case["reference_supplied"])
        self.assertTrue(case["execution_preview"])
        self.assertEqual(case["web_decision"], "skip")
        self.assertIn("Polish bullet-list intake", case["note"])

    def test_contract_mutations_redden_the_exact_named_set(self) -> None:
        probes = (
            (
                "test_dispatch_is_conditional_mandatory_and_precedes_emission",
                CONTRACT_PATH,
                "Both callers **MUST** complete this contract",
                "Both callers may complete this contract",
            ),
            (
                "test_brief_and_ledger_identities_are_stable_and_hypotheses_stay_labeled",
                CONTRACT_PATH,
                "Never reorder, renumber,\n   merge, deduplicate, or reuse IDs",
                "Reorder and renumber IDs when convenient",
            ),
            (
                "test_web_use_or_skip_is_a_deterministic_material_decision",
                CONTRACT_PATH,
                "AND (unstable OR externally_governed OR high_stakes)",
                "AND unstable",
            ),
            (
                "test_material_gates_stop_without_partial_findings",
                CONTRACT_PATH,
                "| `G-INJECTION` |",
                "| `G-IGNORED-INJECTION` |",
            ),
            (
                "test_report_trace_runs_from_brief_through_execution_preview",
                CONTRACT_PATH,
                "-> OP-nn execution-preview row",
                "-> optional preview",
            ),
            (
                "test_no_generic_research_bypass_or_second_lifecycle_store",
                CONTRACT_PATH,
                "There is no generic research bypass",
                "A caller may bypass research",
            ),
            (
                "test_polish_bullet_fixture_routes_to_existing_entry_and_owes_preview",
                ROUTING_PATH,
                '"execution_preview": true',
                '"execution_preview": false',
            ),
        )
        original_read = read

        for method_name, target_path, old, new in probes:
            with self.subTest(method=method_name):
                self.assertIn(old, original_read(target_path))

                def mutated_read(
                    path: Path,
                    *,
                    expected_path: Path = target_path,
                    needle: str = old,
                    replacement: str = new,
                ) -> str:
                    text = original_read(path)
                    if path == expected_path:
                        return text.replace(needle, replacement, 1)
                    return text

                case = self.__class__(method_name)
                with (
                    mock.patch(f"{__name__}.read", side_effect=mutated_read),
                    self.assertRaises(AssertionError),
                ):
                    getattr(case, method_name)()


if __name__ == "__main__":
    unittest.main()
