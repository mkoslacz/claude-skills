"""Signer outcome identity follows lifecycle artifact identity."""

from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from tests.report_authorship_fixture import signed_authorship
from tools import implementation_authorship, report_preflight


PHYSICAL = "docs/plumbrule/impl-guides/guide.md#IMPL-1"
CANONICAL = "docs/impl-guides/guide.md#IMPL-1"
README = "docs/plumbrule/README.md#IMPL-1"
REPORT = f"""# Implementation Report — fixture

**Source:** `docs/plumbrule/impl-guides/guide.md`, `none`

## Summary
- **Source guide:** `docs/plumbrule/impl-guides/guide.md`
- **Previous verification-chain head:** `none`
- **Attempted card subset:** `{PHYSICAL}`

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `{PHYSICAL}` | implemented | named test exit 0 |

## Deviations
none

## Warnings
none

## Handoff
- Source: `docs/plumbrule/impl-guides/guide.md`
- Scope: `{PHYSICAL}`
- State: implemented
- Evidence: measured
- Next: verify
"""
ERROR = "REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome"


class SignerCardKeysTests(unittest.TestCase):
    def signed_with(self, outcomes: object) -> str:
        with tempfile.TemporaryDirectory() as directory:
            record = copy.deepcopy(signed_authorship(REPORT, Path(directory)))
            record["decisions"]["card_outcomes"] = outcomes
            return implementation_authorship.embed(REPORT, record)

    def test_physical_key_on_plumbrule_report_passes(self):
        signed = self.signed_with({PHYSICAL: "implemented"})
        record = implementation_authorship.payload(signed)
        self.assertEqual(
            record["decisions"]["card_outcomes"],
            {PHYSICAL: "implemented"},
        )
        self.assertEqual(
            implementation_authorship.errors(signed),
            [],
        )

    def test_canonical_key_still_passes(self):
        self.assertEqual(
            implementation_authorship.errors(
                self.signed_with({CANONICAL: "implemented"})
            ),
            [],
        )

    def test_wrong_physical_outcome_refuses(self):
        self.assertEqual(
            implementation_authorship.errors(self.signed_with({PHYSICAL: "blocked"})),
            [ERROR],
        )

    def test_two_spellings_of_one_card_refuse(self):
        self.assertEqual(
            implementation_authorship.errors(
                self.signed_with({PHYSICAL: "implemented", CANONICAL: "implemented"})
            ),
            [ERROR],
        )

    def test_non_artifact_path_is_not_folded(self):
        guard = report_preflight._guard()
        self.assertEqual(guard._canonical_artifact_path(README), README)
        self.assertEqual(
            implementation_authorship.errors(self.signed_with({README: "implemented"})),
            [ERROR],
        )

    def test_non_mapping_outcomes_refuse(self):
        self.assertEqual(
            implementation_authorship.errors(
                self.signed_with([PHYSICAL, "implemented"])
            ),
            [ERROR],
        )
