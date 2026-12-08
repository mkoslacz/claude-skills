"""The new-layout roots cell and the parallel-verification cells of `tests.test_admission_parity_e2e_5`.

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`: split off
by TestCase; the retained module's cells are reached by attribute, never imported by name.
"""

from __future__ import annotations

import unittest

from tests import test_admission_parity_e2e_5 as parity
from tests import test_delivery_flow_e2e as base


class NewRootsTests(parity.RootsCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_ledger_init_names_both_root_lists_and_the_side_resume_reads(self) -> None:
        self.exercise_roots()


class LegacyParallelVerificationTests(parity.ParallelVerificationCell):
    def test_a_parallel_verification_is_refused_where_resume_and_observe_agree(
        self,
    ) -> None:
        self.exercise_parallel_verification("legacy_parallel_verification")


class NewParallelVerificationTests(parity.ParallelVerificationCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_parallel_verification_is_refused_where_resume_and_observe_agree(
        self,
    ) -> None:
        self.exercise_parallel_verification("new_parallel_verification")


if __name__ == "__main__":
    unittest.main()
