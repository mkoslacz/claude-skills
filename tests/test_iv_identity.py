"""Exact historical carry identity and future carry projection, on a synthetic chain.

The chain is three verification reports of one guide, written here in a few lines
each: the second and third re-emit every earlier finding as an explicit historical
copy ("Carried from `<predecessor>#IV-nn`") beside one new finding of their own.
"""

from __future__ import annotations

from copy import deepcopy
import unittest

from tests.support import load_guard
from tools import report_preflight, round_close


GUARD = load_guard("iv_identity_guard")
GUIDE = "docs/impl-guides/alpha-impl-guide-20260101-0900.md"
CARDS = (f"{GUIDE}#IMPL-1", f"{GUIDE}#IMPL-2")
STAMPS = ("20260102-0900", "20260103-0900", "20260104-0900")
# (identifier, card, location): report `n` adds finding `n + 1` (two in the first).
SUBJECTS = (
    ("IV-01", "IMPL-1", "`src/a.py`"),
    ("IV-02", "IMPL-2", "`src/b.py`"),
    ("IV-03", "IMPL-1", "`src/c.py`"),
    ("IV-04", "IMPL-2", "`src/d.py`"),
)


def report_path(index: int) -> str:
    return f"{GUIDE[:-3]}-verify-report-{STAMPS[index]}.md"


def report_text(index: int) -> str:
    """Verification report `index` of the synthetic chain, as Markdown."""

    lines = [
        "# Implementation Verification Report",
        "",
        "## Verification moment",
        f"- **Impl guide:** `{GUIDE}`",
    ]
    if index:
        lines.append(
            f"- **Previous verification-chain head:** `{report_path(index - 1)}`"
        )
    lines += [
        "",
        "## Card verification",
        "| Card | Outcome | Evidence |",
        "|---|---|---|",
    ]
    lines += [f"| `{card}` | partial | fixture |" for card in CARDS]
    lines += [
        "",
        "## Findings",
        "| ID | Type | Severity | Source | Location | Problem | Recommendation |",
        "|---|---|---|---|---|---|---|",
    ]
    findings = SUBJECTS[: index + 2]
    for number, (identifier, card, location) in enumerate(findings):
        carried = index and number < index + 1
        problem = (
            f"Carried from `{report_path(index - 1)}#{identifier}`, still open."
            if carried
            else "The reading is off target."
        )
        lines.append(
            f"| {identifier} | Product defect | high | {card} | {location} | "
            f"{problem} | Repair it. |"
        )
    scope = ", ".join([*(f"`{card}`" for card in CARDS), *(f[0] for f in findings)])
    lines += [
        "",
        "## Handoff",
        f"- Source: `{GUIDE}`",
        f"- Scope: {scope}",
        "- State: partial",
        "- Evidence: fixture",
        "- Next: none",
        "",
    ]
    return "\n".join(lines)


def historical_reports():
    return [
        GUARD._artifact_from_text(report_path(index), report_text(index))[0]
        for index in range(len(STAMPS))
    ]


class IVIdentityTests(unittest.TestCase):
    def test_holistic_carry_requires_explicit_original_subject_and_predecessor(self):
        source_path = "docs/impl-guides/first-verify-report.md"
        guide = "docs/impl-guides/guide.md"
        source_text = (
            "## Findings\n| ID | Type | Source | Location |\n|---|---|---|---|\n"
            "| IV-01 | Regression | holistic | tests/ |\n"
        )
        handoff = "\n## Handoff\n- Source: none\n- Scope: IV-01\n- State: reviewed\n- Evidence: fixture\n- Next: none\n"
        source_text += handoff
        ref = f"{source_path}#IV-01"
        carry_text = (
            f"- **Previous verification-chain head:** `{source_path}`\n"
            f"## Carried target IVs\n| Finding | Card |\n|---|---|\n| `{ref}` | holistic |\n"
        )
        carry_text += handoff
        origin = GUARD._artifact_from_text(source_path, source_text)[0]
        carry = GUARD._artifact_from_text(
            "docs/impl-guides/next-verify-report.md", carry_text
        )[0]
        self.assertFalse(carry.errors)
        self.assertEqual(carry.carried_ivs, {ref: frozenset()})
        self.assertEqual(GUARD.finding_identity_aliases([origin, carry])[1], [])
        self.assertEqual(
            round_close._verification_ivs(GUARD, source_text, source_path, guide),
            {ref: frozenset()},
        )
        for invalid in ("", "unknown", "holistic / IMPL-1"):
            with self.subTest(invalid=invalid):
                changed_text = source_text.replace("| holistic |", f"| {invalid} |")
                changed = GUARD._artifact_from_text(source_path, changed_text)[0]
                self.assertTrue(GUARD.finding_identity_aliases([changed, carry])[1])
                with self.assertRaisesRegex(
                    round_close.RoundCloseError, "names no target card"
                ):
                    round_close._verification_ivs(
                        GUARD, changed_text, source_path, guide
                    )
        for invalid in ("", "unknown", "holistic / IMPL-1"):
            broken = GUARD._artifact_from_text(
                carry.path, carry_text.replace("| holistic |", f"| {invalid} |")
            )[0]
            self.assertTrue(broken.errors)
        with self.assertRaisesRegex(round_close.RoundCloseError, "mixes holistic"):
            round_close._verification_ivs(
                GUARD, source_text.replace("tests/", "IMPL-1"), source_path, guide
            )
        carry.verifications[f"{guide}#IMPL-1"] = "verified"
        self.assertTrue(GUARD.finding_identity_aliases([origin, carry])[1])
        carry.verifications.clear()
        carry.previous_verification = "docs/impl-guides/foreign-verify-report.md"
        self.assertTrue(GUARD.finding_identity_aliases([origin, carry])[1])

    def test_reemitting_historical_copies_is_refused_before_publication(self):
        errors = report_preflight.draft_errors(
            report_text(2), artifact_path=report_path(2), role="verification"
        )
        self.assertEqual(
            errors.count(
                "new reports must use ## Carried target IVs with original refs; do not re-emit old findings"
            ),
            1,
        )

    def test_three_rounds_preserve_original_tasks_and_all_occurrences(self):
        artifacts = historical_reports()
        aliases, errors = GUARD.finding_identity_aliases(artifacts)
        self.assertEqual(errors, [])
        analysis = GUARD.Analysis(artifacts, [], finding_aliases=aliases)
        self.assertEqual([len(report.findings) for report in artifacts], [2, 3, 4])
        self.assertEqual(len(aliases), 5)
        self.assertEqual(len(analysis.findings), 4)
        self.assertEqual(len(GUARD.open_findings(analysis)), 4)
        self.assertEqual(
            analysis.canonical_finding(f"{artifacts[2].ref_path}#IV-01"),
            f"{artifacts[0].ref_path}#IV-01",
        )
        self.assertEqual(
            analysis.canonical_finding(f"{artifacts[2].ref_path}#IV-03"),
            f"{artifacts[1].ref_path}#IV-03",
        )

    def test_same_number_in_independent_report_is_not_a_carry(self):
        artifacts = historical_reports()
        unrelated = deepcopy(artifacts[0])
        unrelated.path = "docs/impl-guides/unrelated-verify-report.md"
        artifacts.append(unrelated)
        aliases, errors = GUARD.finding_identity_aliases(artifacts)
        self.assertEqual(errors, [])
        analysis = GUARD.Analysis(artifacts, [], finding_aliases=aliases)
        self.assertEqual(len(analysis.findings), 6)
        unrelated_ref = f"{unrelated.path}#IV-01"
        self.assertEqual(analysis.canonical_finding(unrelated_ref), unrelated_ref)

    def test_foreign_predecessor_changed_card_subject_and_cycle_are_refused(self):
        for mutation in ("predecessor", "card", "location", "missing", "cycle"):
            with self.subTest(mutation=mutation):
                artifacts = historical_reports()
                report = artifacts[1]
                if mutation == "predecessor":
                    report.previous_verification = artifacts[2].ref_path
                elif mutation in {"card", "location"}:
                    subject = list(report.finding_subjects["IV-01"])
                    subject[1 if mutation == "card" else 2] = "foreign"
                    report.finding_subjects["IV-01"] = tuple(subject)
                elif mutation == "missing":
                    report.finding_carries["IV-01"] = f"{artifacts[0].ref_path}#IV-99"
                else:
                    artifacts[0].previous_verification = report.ref_path
                    artifacts[0].finding_carries["IV-01"] = f"{report.ref_path}#IV-01"
                _aliases, errors = GUARD.finding_identity_aliases(artifacts)
                self.assertTrue(errors)

    def test_planning_an_occurrence_closes_only_after_independent_verification(self):
        artifacts = historical_reports()
        aliases, _ = GUARD.finding_identity_aliases(artifacts)
        original = f"{artifacts[0].ref_path}#IV-01"
        occurrence = f"{artifacts[2].ref_path}#IV-01"
        guide = GUARD.Artifact(
            "docs/impl-guides/fix.md",
            handoff=dict.fromkeys(GUARD.HANDOFF_FIELDS, "none"),
        )
        card = "docs/impl-guides/fix.md#IMPL-1"
        guide.cards = [GUARD.Card(card, (occurrence,))]
        artifacts.append(guide)
        analysis = GUARD.Analysis(artifacts, [], finding_aliases=aliases)
        self.assertEqual(analysis.cards[card].sources, (original,))
        guide.results[card] = "implemented"
        self.assertIn(original, {ref for _, ref, _ in GUARD.open_findings(analysis)})
        guide.verifications[card] = "partial"
        self.assertIn(original, {ref for _, ref, _ in GUARD.open_findings(analysis)})
        verification = GUARD.Artifact(
            "docs/impl-guides/fix-verify-report.md",
            handoff=dict.fromkeys(GUARD.HANDOFF_FIELDS, "none"),
        )
        verification.verifications[card] = "verified"
        artifacts.append(verification)
        self.assertNotIn(original, {ref for _, ref, _ in GUARD.open_findings(analysis)})
        self.assertEqual(len(GUARD.closed_findings(analysis)), 1)

    def test_next_report_carries_original_refs_without_backlog_growth(self):
        artifacts = historical_reports()
        aliases, _ = GUARD.finding_identity_aliases(artifacts)
        head = artifacts[-1]
        originals = {
            aliases.get(
                f"{head.ref_path}#{identifier}", f"{head.ref_path}#{identifier}"
            ): GUARD.finding_target_cards(head, identifier)
            for identifier in head.findings
        }
        carry_rows = "\n".join(
            f"| `{ref}` | " + ", ".join(f"`{card}`" for card in sorted(cards)) + " |"
            for ref, cards in originals.items()
        )
        outcomes = "\n".join(
            f"| `{card}` | not checked | retained |" for card in head.verifications
        )
        text = (
            f"# Verification\n- **Previous verification-chain head:** `{head.path}`\n"
            f"## Carried target IVs\n| Finding | Card |\n|---|---|\n{carry_rows}\n"
            f"## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n{outcomes}\n"
            "## Handoff\n- Source: none\n- Scope: "
            + ", ".join(f"`{ref}`" for ref in (*head.verifications, *originals))
            + "\n- State: partial\n- Evidence: isolated future-format test\n- Next: none\n"
        )
        future, _ = GUARD._artifact_from_text(
            "docs/impl-guides/test-only-next-verify-report.md", text
        )
        artifacts.append(future)
        aliases, errors = GUARD.finding_identity_aliases(artifacts)
        self.assertEqual(errors, [])
        self.assertEqual(GUARD._validate_scope(future), [])
        analysis = GUARD.Analysis(artifacts, [], finding_aliases=aliases)
        self.assertEqual(len(GUARD.open_findings(analysis)), 4)
        self.assertEqual(
            round_close._verification_ivs(GUARD, text, future.path, GUIDE, aliases),
            originals,
        )
        successor_text = text.replace(f"`{head.path}`", f"`{future.path}`")
        successor, _ = GUARD._artifact_from_text(
            "docs/impl-guides/test-only-second-verify-report.md", successor_text
        )
        artifacts.append(successor)
        next_aliases, errors = GUARD.finding_identity_aliases(artifacts)
        self.assertEqual(errors, [])
        self.assertEqual(
            len(
                GUARD.open_findings(
                    GUARD.Analysis(artifacts, [], finding_aliases=next_aliases)
                )
            ),
            len(originals),
        )
        # Re-own one carried original on a card its original row never named.
        carried = next(iter(originals))
        future.carried_ivs[carried] = frozenset(
            {
                next(
                    card
                    for card in head.verifications
                    if card not in originals[carried]
                )
            }
        )
        self.assertTrue(GUARD.finding_identity_aliases(artifacts)[1])


if __name__ == "__main__":
    unittest.main()
