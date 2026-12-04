"""Exercise the refusal route in the legacy-layout chain through terminal."""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_attempt_identity_chain_e2e as attempt
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import LayoutFinder, identity
from tests.claude_model_fixture import write_cache
from tools import inner_redispatch

OP_03 = identity("docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03")
OP_05 = identity("docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05")
EFF_01 = identity(
    "docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01"
)
PROVENANCE = (OP_03, OP_05, EFF_01)
EXPECTED_CYCLE_REFUSAL = (
    "INNER_REDISPATCH: extra passes must retain consecutive cycle identities: "
    "cycle 3 requested, cycle 1 used; the lawful cycle is cycle 1 for another wave "
    "of this attempt, or cycle 2 for the next attempt of this (guide, feedback) pair; "
    "Next: python3 <resolved-toolkit>/tools/wave_driver.py prepare "
    "<guide> <wave> <base> "
    "--execution-budget <request with cycle 1 or 2>"
)
EXPECTED_MODEL_REFUSAL = (
    "CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run "
    "`python3 <resolved-toolkit>/tools/claude_models.py refresh` or "
    "`python3 <resolved-toolkit>/tools/claude_models.py record-probes "
    "--workflow-dir <dir>`"
)


def new_layout_selected() -> bool:
    return any(isinstance(finder, LayoutFinder) for finder in sys.meta_path)


class RefusalRouteChainCell(attempt.AttemptIdentityChainCell):
    def setUp(self) -> None:
        super().setUp()
        self.claude_config_dir = self.directory / "claude-config"
        self.enterContext(
            patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(self.claude_config_dir)})
        )
        self._model_recipe_route_checked = False

    def refuse_other_context(
        self,
        _path: str,
        _verification: str,
        _first_context: Path,
        _other_context: Path,
    ) -> None:
        return None

    def refuse_skipped_cycle(
        self,
        run_id: str,
        *,
        wave: int,
        cards: str | None,
        guide: str | None,
        verification: str,
        attempt_context: Path,
    ) -> int:
        if cards is None:
            raise AssertionError("the refused wave must name its cards")

        first_wave_id = run_id.removesuffix("-wave-2") + "-wave-1"
        first_wave_rows = [
            row
            for row in inner_redispatch._rows(
                (self.root / self.ledger).read_text(encoding="utf-8")
            )
            if row[7] == first_wave_id
        ]
        self.assertEqual(1, len(first_wave_rows))
        self.assertEqual(
            ("repair", "1"), (first_wave_rows[0][4], first_wave_rows[0][3])
        )

        refused = self.dispatch(
            f"{run_id}-cycle-3",
            guide or self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 3},
            "--cards",
            cards,
            "--verification",
            verification,
            "--attempt-context",
            str(attempt_context),
            wave=str(wave),
        )
        self.assertEqual(2, refused.returncode)
        message = self.reason(refused, "wave driver: ")
        self.assertEqual(EXPECTED_CYCLE_REFUSAL, message)
        lawful_cycles = re.search(r"<request with cycle (\d+) or (\d+)>$", message)
        self.assertIsNotNone(lawful_cycles)
        assert lawful_cycles is not None
        self.assertEqual(("1", "2"), lawful_cycles.groups())
        return int(lawful_cycles.group(1))

    def _catalogue_free_prepare_args(
        self,
        run_id: str,
        *,
        wave: int,
        cards: str | None,
        guide: str | None,
        verification: str | None,
        measurement_repairs: str | None,
        attempt_context: Path | None,
    ) -> list[str]:
        budget = self.directory / f"{run_id}-execution-budget.json"
        repair = verification is not None
        budget.write_text(
            json.dumps(
                {
                    "record": self.ledger,
                    "feedback": verification or "initial",
                    "kind": "repair" if repair else "planned",
                    "cycle": 1 if repair else 0,
                    "dispatch": run_id,
                }
            ),
            encoding="utf-8",
        )
        args = [
            "prepare",
            guide or self.guide,
            str(wave),
            base.git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--run-id",
            run_id,
            "--toolkit",
            str(base.ROOT),
            "--execution-budget",
            str(budget),
            "--install-command",
            "none",
            "--json",
        ]
        if cards is not None:
            args.extend(["--cards", cards])
        if verification is not None:
            args.extend(["--verification", verification])
        if measurement_repairs is not None:
            args.extend(["--measurement-repairs", measurement_repairs])
        if attempt_context is not None:
            args.extend(["--attempt-context", str(attempt_context)])
        return args

    def _exercise_model_recipe_route(
        self,
        path: str,
        run_id: str,
        *,
        wave: int,
        cards: str | None,
        guide: str | None,
        verification: str | None,
        measurement_repairs: str | None,
        environment: dict[str, str] | None,
        attempt_context: Path | None,
    ) -> dict[str, Any]:
        self.assertEqual(False, (self.root / "tools").exists())
        cache_directory = self.claude_config_dir / "cache" / "model-catalog"
        stale_catalogue = write_cache(cache_directory / "stale.json", now=0)
        stale_bytes = stale_catalogue.read_bytes()
        fresh_source = write_cache(self.directory / "fresh-model-catalogue.json")
        args = self._catalogue_free_prepare_args(
            run_id,
            wave=wave,
            cards=cards,
            guide=guide,
            verification=verification,
            measurement_repairs=measurement_repairs,
            attempt_context=attempt_context,
        )

        refused = self.tool("wave_driver.py", *args)
        self.assertEqual(
            (2, EXPECTED_MODEL_REFUSAL),
            (refused.returncode, self.reason(refused, "wave driver: ")),
        )

        refused_environment = base.child_environment(None)
        refused_environment["PATH"] = os.pathsep.join(
            [
                str(Path(sys.executable).parent),
                *refused_environment["PATH"].split(os.pathsep),
            ]
        )
        relative_recipe = subprocess.run(
            ["python3", "tools/claude_models.py", "refresh"],
            cwd=self.root,
            env=refused_environment,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(2, relative_recipe.returncode)
        self.assertEqual(stale_bytes, stale_catalogue.read_bytes())
        self.assertEqual([stale_catalogue], sorted(cache_directory.glob("*.json")))
        still_refused = self.tool("wave_driver.py", *args)
        self.assertEqual(
            (2, EXPECTED_MODEL_REFUSAL),
            (still_refused.returncode, self.reason(still_refused, "wave driver: ")),
        )

        printed_refresh = self.reason(refused, "wave driver: ").split("`")[1]
        route = shlex.split(
            printed_refresh.replace("<resolved-toolkit>", str(base.ROOT))
        )
        standin_directory = self.directory / "refresh-bin"
        standin_directory.mkdir()
        call_log = self.directory / "claude-calls.jsonl"
        refreshed_catalogue = cache_directory / "refreshed.json"
        standin = standin_directory / "claude"
        standin.write_text(
            "#!/bin/sh\n"
            + f"printf '%s\\n' \"$*\" >> {shlex.quote(str(call_log))}\n"
            + f"cp {shlex.quote(str(fresh_source))} "
            + f"{shlex.quote(str(refreshed_catalogue))}\n",
            encoding="utf-8",
        )
        standin.chmod(0o755)
        route_environment = base.child_environment(None)
        route_path = [
            str(standin_directory),
            str(Path(sys.executable).parent),
            *[entry for entry in route_environment["PATH"].split(os.pathsep) if entry],
        ]
        route_environment["PATH"] = os.pathsep.join(route_path)
        refreshed = subprocess.run(
            route,
            cwd=self.root,
            env=route_environment,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, refreshed.returncode)
        self.assertEqual(1, len(call_log.read_text(encoding="utf-8").splitlines()))
        self.assertEqual(
            sorted([stale_catalogue, refreshed_catalogue]),
            sorted(cache_directory.glob("*.json")),
        )

        admitted = self.step(
            path, "prepare", "wave_driver.py", *args, environment=environment
        )
        self.assertEqual("ok", admitted["status"])
        return admitted

    def prepare(
        self,
        path: str,
        run_id: str,
        *,
        wave: int = 1,
        cards: str | None = None,
        guide: str | None = None,
        verification: str | None = None,
        measurement_repairs: str | None = None,
        environment: dict[str, str] | None = None,
        attempt_context: Path | None = None,
    ) -> dict[str, Any]:
        lawful_cycle = None
        if wave == 1 and not self._model_recipe_route_checked:
            self._model_recipe_route_checked = True
            return self._exercise_model_recipe_route(
                path,
                run_id,
                wave=wave,
                cards=cards,
                guide=guide,
                verification=verification,
                measurement_repairs=measurement_repairs,
                environment=environment,
                attempt_context=attempt_context,
            )
        if wave == 2 and verification is not None:
            if attempt_context is None:
                raise AssertionError("the refused wave must use repair-preflight")
            lawful_cycle = self.refuse_skipped_cycle(
                run_id,
                wave=wave,
                cards=cards,
                guide=guide,
                verification=verification,
                attempt_context=attempt_context,
            )

        prepared = super().prepare(
            path,
            run_id,
            wave=wave,
            cards=cards,
            guide=guide,
            verification=verification,
            measurement_repairs=measurement_repairs,
            environment=environment,
            attempt_context=attempt_context,
        )
        if lawful_cycle is not None:
            budget = json.loads(
                (self.directory / f"{run_id}-execution-budget.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(lawful_cycle, budget["cycle"])
        return prepared


class LegacyRefusalRouteChainTests(RefusalRouteChainCell):
    artifact_root = base.LEGACY_ROOT

    def test_refusal_route(self) -> None:
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("legacy", "refusal-route")
        )
        self.assertEqual(PROVENANCE, cell.provenance)
        self.assertEqual(chain.THROUGH_TERMINAL, cell.steps)
        self.exercise_attempt("legacy_refusal_route_chain")


class NewRefusalRouteChainTests(RefusalRouteChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    @classmethod
    def setUpClass(cls) -> None:
        if new_layout_selected():
            # The import hook already moves every legacy spelling under the new
            # root, so a second, explicit new root would be moved twice.
            raise unittest.SkipTest("the new cell names its root; the hook moves none")
        super().setUpClass()

    def test_refusal_route(self) -> None:
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("new", "refusal-route")
        )
        self.assertEqual(PROVENANCE, cell.provenance)
        self.assertEqual(chain.THROUGH_TERMINAL, cell.steps)
        self.exercise_attempt("new_refusal_route_chain")
