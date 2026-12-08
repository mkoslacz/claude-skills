"""The new-layout agy chain and the admission-first refusal of `tests.test_agy_delivery_e2e`.

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`: split off
by TestCase; the retained module's fixtures are reached by attribute, never imported by name.
"""

from __future__ import annotations

import json
import unittest

from tests import test_agy_delivery_e2e as agy
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base


class LegacyAgyAdmissionFirstTests(agy.AgyRefusalFixture):
    def test_the_admission_first_payload_blocks_the_verifier(self) -> None:
        """Negative control: the payload before IV-01's repair reproduces the live block."""
        path = "agy_admission_first"
        implementation, head, verification = self.launched_verifier(path)
        out = self.judgment_out["verifier"]
        self.admission_first(out)
        self.refused_verification(implementation, path, (2, "posted [blocked]"))
        self.assertEqual(
            (
                "wave driver: WAVE_DRIVER_AGY_ADMISSION: member 'verifier' posted "
                f"[blocked]: {json.dumps(agy.PRE_ADMISSION_DEADLOCK)}; publication refused",
                head,
                False,
                False,
            ),
            (
                self.refused,
                base.git(self.root, "rev-parse", "HEAD"),
                (self.root / verification).exists(),
                (out / "agy-admission.json").exists(),
            ),
        )


class NewAgyChainTests(agy.AgyDeliveryFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = chain.THREE_CARD_PACKAGE

    def test_agy(self) -> None:
        self.agy_chain("new_agy")


if __name__ == "__main__":
    unittest.main()
