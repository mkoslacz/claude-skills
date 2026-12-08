"""The new-layout cell of `tests.test_source_reports_admission_e2e`, split off by TestCase.

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`: the
retained module's `SourceReportsAdmissionCell` is reached by attribute, never imported by name.
"""

from __future__ import annotations

import unittest

from tests import test_delivery_flow_e2e as base
from tests import test_source_reports_admission_e2e as admission


class NewSourceReportsAdmissionTests(admission.SourceReportsAdmissionCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_every_admission_point_refuses_the_consumer_source_reports(self) -> None:
        self.exercise("new_source_reports_admission")


if __name__ == "__main__":
    unittest.main()
