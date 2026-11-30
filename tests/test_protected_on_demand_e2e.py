"""Protected launch cells: a Claude verifier reads on demand and returns a draft path.

`docs/audits/pragmatic-review-report-v156.md#CR-01`. A consumer's round 1 (szallas,
16.12.54: 18 cards over 11 waves, 40 writers) launched its protected verifier with
`protected-dispatch-request-v1`, which binds every original to be read in full —
1,295,980 B of guide, implementation report and source review report — and with a
publication that returned the whole report inline, admission record included
(255,974 B). The verifier stopped `BLOCKED` before reading a card.

Each cell drives one round through prepare, close-round --final, the report route
and `launch-verify`, then runs the launch's own `read_source_command` as a real
subprocess: a bound original whole, and one finding of the source report by ID.
This module holds the legacy layout; `_2` holds layout `new`. The fixture is reached
through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
from pathlib import Path

from tests import test_delivery_flow_e2e as base
from tools import context_packet, wave_driver


class ProtectedOnDemandLaunchCell(base.DeliveryFlowFixture):
    def exercise_launch(self, path: str) -> None:
        waves = sorted({card.wave for card in self.package_cards})
        run_ids = tuple(f"{path}-run-{wave}" for wave in waves)
        for index, (wave, run_id) in enumerate(zip(waves, run_ids, strict=True)):
            self.prepare(path, run_id, wave=wave)
            self.writer_commits(run_id)
            closed = self.close_round(path, run_id, wave, final=index == len(waves) - 1)
            self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_ids[-1])
        cards = tuple(card.card for card in self.package_cards)
        implementation = self.stub_implementation_report(
            path,
            run_ids,
            cards=cards,
            wave_status="wave 1: blocked — the fixture closes this wave before final "
            "integration; wave 2: 0 (marker present, log 13B)",
        )
        launched = self.launch_verify(
            path,
            implementation,
            collections=tuple(self.records / run / "collect.json" for run in run_ids),
            cards=cards,
            wave=max(waves),
        )
        out = self.records / f"verify-{path}"
        context = json.loads((out / "launch-context.json").read_text(encoding="utf-8"))
        request = context["protected_dispatch"]
        envelope = request["envelope"]
        binding = json.loads((out / "binding.json").read_text(encoding="utf-8"))
        bound = {row["path"]: row["bytes"] for row in binding["source_tuple"]}
        readings = []
        for source, selector in ((self.guide, None), (self.source, "OP-01")):
            argv = shlex.split(envelope["read_source_command"])
            argv += ["--source", source]
            if selector is not None:
                argv += ["--selector", selector]
            completed = subprocess.run(
                argv,
                cwd=Path(envelope["verifier_scratch"]),
                env=base.child_environment(dict(os.environ)),
                check=False,
                capture_output=True,
            )
            header = completed.stdout.split(b"\n", 1)[0]
            reading = json.loads(header) if completed.returncode == 0 else {}
            readings.append(
                (
                    completed.returncode,
                    reading.get("decision"),
                    sorted({row["path"] for row in reading.get("ranges", [])}),
                )
            )
        self.assertEqual(
            (
                "ok",
                context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA,
                [
                    (0, "full-read", [self.guide]),
                    (0, "selected-original", [self.source]),
                ],
                str(out / "verifier" / wave_driver.REPORT_DRAFT_NAME),
                envelope["report_draft"],
                True,
            ),
            (
                launched["status"],
                request["schema"],
                readings,
                envelope["report_draft"],
                launched["launch"]["report_draft"],
                Path(envelope["verifier_scratch"]).is_dir() and self.guide in bound,
            ),
        )


class LegacyProtectedOnDemandLaunchTests(ProtectedOnDemandLaunchCell):
    def test_a_claude_verifier_reads_on_demand_and_returns_a_draft_path(self) -> None:
        self.exercise_launch("legacy_on_demand")
