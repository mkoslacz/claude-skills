from __future__ import annotations

import shlex
import sys
from pathlib import Path
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tests.test_wave_driver import make_gate_gitlink, pinned_gate_script
from tools import wave_driver

PROVENANCE = identity("docs/audits/pragmatic-review-report-v166.md#CR-03")
GITLINK_PROVENANCE = identity(
    "docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03"
)
GITLINK = "vendor/gate input"
CARDS = ("IMPL-1", "IMPL-2")


class WaveCloseReachCell(base.DeliveryFlowFixture):
    package_cards = (
        base.FixtureCard("IMPL-1", "OP-01", 1, wave_driver.GATE_DEPTH_OWNER),
        base.FixtureCard("IMPL-2", "OP-02", 2, "src/b.py"),
    )

    @classmethod
    def setUpClass(cls) -> None:
        original = base._fixture_package

        def fixture_package(
            root: Path, artifact_root: str, cards: tuple[base.FixtureCard, ...]
        ) -> None:
            original(root, artifact_root, cards)
            cls.gitlink_revision = make_gate_gitlink(root / GITLINK)
            (root / "mypy.ini").write_text("[mypy]\nfiles = tools\n", encoding="utf-8")
            (root / "tools").mkdir(exist_ok=True)
            (root / "tests").mkdir(exist_ok=True)
            (root / "tools" / "__init__.py").write_text("", encoding="utf-8")
            (root / "tools" / "gate_depth.py").write_text(
                'def depth() -> str:\n    return "ready"\n', encoding="utf-8"
            )
            (root / "tests" / "__init__.py").write_text("", encoding="utf-8")
            (root / "tests" / "test_gate_depth_consumer.py").write_text(
                "import unittest\n\n"
                "from tools import gate_depth\n\n\n"
                "class GateDepthConsumerTests(unittest.TestCase):\n"
                "    def test_depth(self) -> None:\n"
                '        self.assertIn(gate_depth.depth(), {"ready", "repaired"})\n',
                encoding="utf-8",
            )

        with patch.object(base, "_fixture_package", fixture_package):
            super().setUpClass()

    def exercise_wave_close_reach(self, path: str) -> None:
        base.git(
            self.root,
            "clone",
            "--shared",
            str(self.base_repository / GITLINK),
            str(self.root / GITLINK),
        )
        first_run, second_run = f"{path}-wave-1", f"{path}-wave-2"
        self.prepare(path, first_run, wave=1)
        self.writer_commits(first_run)
        refused = self.step(
            path,
            "close-round",
            "wave_driver.py",
            "close-round",
            "1",
            first_run,
            "--gate-command",
            "python3 -m unittest discover",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(base.ROOT),
            "--skip",
            "retain=fixture writer did not launch a Workflow",
            refusal=(1, ""),
        )
        self.assertEqual("failed", refused["status"])
        self.assertEqual("reach-default", refused["failed_step"])
        failed_reach = next(
            step for step in refused["steps"] if step["step"] == "reach-default"
        )
        self.assertEqual("failed", failed_reach["status"])
        self.assertIn("tests.test_gate_depth_consumer", failed_reach["detail"])
        self.assertIn("default", failed_reach["detail"])
        self.assertFalse((self.records / second_run / "launch-input.json").exists())
        self.assertNotIn(" prepare ", f" {refused['next_command']} ")

        gate_depth = self.root / "tools" / "gate_depth.py"
        gate_depth.write_text(
            'def depth() -> str:\n    return "repaired"\n', encoding="utf-8"
        )
        base.git(self.root, "add", "--", "tools/gate_depth.py")
        base.git(
            self.root,
            "commit",
            "--quiet",
            "--message",
            "fixture repair [IMPL-1]",
        )
        repaired = self.close_round(path, first_run, 1)
        self.assertEqual("ok", repaired["status"])
        self.assertTrue(repaired["next_command"].startswith("python3 "))
        self.assertIn(" prepare ", f" {repaired['next_command']} ")

        self.prepare(path, second_run, wave=2)
        self.writer_commits(second_run)
        nested_value = self.root / GITLINK / "value"
        pinned_value = nested_value.read_bytes()
        nested_value.write_text("edited host bytes", encoding="utf-8")
        final = self.step(
            path,
            "close-round-final",
            "wave_driver.py",
            "close-round",
            "2",
            second_run,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(base.ROOT),
            "--skip",
            "retain=fixture writer did not launch a Workflow",
            "--final",
            "--no-context-budget",
            "--gate-overlay",
            GITLINK,
            "--gate-command",
            shlex.join(
                [
                    sys.executable,
                    "-c",
                    pinned_gate_script(GITLINK, self.gitlink_revision),
                ]
            ),
        )
        self.assertEqual([GITLINK], final["gate_overlays"])
        target_log = self.records / second_run / "close-round" / "target-gate.log"
        self.assertIn("observed pinned overlay", target_log.read_text())
        self.assertEqual("ok", final["status"])
        self.assertEqual("edited host bytes", nested_value.read_text())
        nested_value.write_bytes(pinned_value)
        self.retain_final_writer_captures(second_run)
        collections = tuple(
            self.records / run / "collect.json" for run in (first_run, second_run)
        )
        implementation = self.stub_implementation_report(
            path,
            (first_run, second_run),
            cards=CARDS,
            wave_status=(
                "wave 1: 0 (marker present, log 13B); "
                "wave 2: 0 (marker present, log 13B)"
            ),
        )
        launched = self.launch_verify(
            path, implementation, collections=collections, cards=CARDS, wave=2
        )
        self.assertEqual(
            ("ok", "launch-verify"),
            (launched["status"], launched["command"]),
        )
        verification = self._verification_report(
            implementation,
            card_outcomes=dict.fromkeys(CARDS, "verified"),
            log_path=path,
        )
        observed = self.observe_verify(path)
        self.commit_observation(observed)
        resumed = self.resume(path, verification)
        self.assertEqual(("verify clean", []), (resumed["phase"], resumed["dirty"]))
        outcome = self.launch_outcome(
            path, verification, collections=collections, include_ledger=False
        )
        self.assertEqual(
            ("ok", "launch-outcome"),
            (outcome["status"], outcome["command"]),
        )
        completed = self.finish_closing_outcome(
            path, verification, collections, observed
        )
        self.assertIs(completed.get("cycle_complete"), True)


class LegacyWaveCloseReachChainTests(WaveCloseReachCell):
    def test_wave_close_reach(self) -> None:
        cell = next(
            item
            for item in chain.CHAIN_MATRIX
            if (item.layout, item.shape) == ("legacy", "wave-close-reach")
        )
        self.assertEqual((PROVENANCE, GITLINK_PROVENANCE), cell.provenance)
        self.exercise_wave_close_reach("legacy_wave_close_reach")
