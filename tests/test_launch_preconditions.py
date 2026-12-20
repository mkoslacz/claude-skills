from __future__ import annotations

import ast
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
import tomllib
from contextlib import chdir, redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

from markdown_it import MarkdownIt

import tools.launch_preconditions as launch_preconditions
from tools import context_packet, round_close, round_evidence, wave_driver
from tools.launch_preconditions import (
    head_sha,
    main,
    overlapping_paths,
    ownership_errors,
    ownership_union,
    parse_ownership,
    parse_skip_declarations,
    resolve_head,
    resolves_to_commit,
)

from tests.claude_model_fixture import retained_calibration, write_cache
from tools.refusal_route import next_step


def is_clean(root: Path) -> bool:
    return launch_preconditions._git(root, "status", "--porcelain").stdout.strip() == ""


def is_ancestor(root: Path, candidate: str, target: str) -> bool:
    return (
        launch_preconditions._git(
            root, "merge-base", "--is-ancestor", candidate, target
        ).returncode
        == 0
    )


ROOT = Path(__file__).resolve().parents[1]
TOOL_PATH = ROOT / "tools" / "launch_preconditions.py"
CODEX_LAUNCHER_TEST_TIMEOUT_SECONDS = (
    launch_preconditions.CODEX_VERSION_PROBE_TIMEOUT_SECONDS
    * (1 + launch_preconditions.CODEX_VERSION_PROBE_RETRY_FACTOR)
    + 5
)


def model_catalogue_fixture() -> dict[str, object]:
    full = ["low", "medium", "high", "xhigh", "max", "ultra"]
    through_max = full[:-1]
    through_xhigh = full[:-2]

    def row(model: str, efforts: list[str]) -> dict[str, object]:
        return {
            "model": model,
            "supportedReasoningEfforts": [
                {"reasoningEffort": effort} for effort in efforts
            ],
        }

    return {
        "data": [
            row("gpt-6.3-astra", full + ["persistent"]),
            row("gpt-6.2-sol", full + ["ultra"]),
            row("gpt-6.1-terra", full + ["ultra"]),
            row("gpt-6-astra", full),
            row("gpt-6.1-sol", full),
            row("gpt-6-sol", full),
            row("gpt-6-luna", through_max),
            row("gpt-5.6-sol", full),
            row("gpt-5.6-terra", full),
            row("gpt-5.6-luna", through_max),
            row("gpt-5.5", through_xhigh),
            row("gpt-5.4-mini", through_xhigh),
            row("gpt-5.3-codex-spark", through_xhigh),
        ],
        "nextCursor": None,
    }


def _expected_pair_from_table(
    tier: str, profile: str, catalogue: dict[str, object], contract: str
) -> tuple[str, str]:
    section = contract.split("## Advisory calibration", 1)[1].split("\n## ", 1)[0]
    rows = [
        [cell.strip() for cell in line.strip()[1:-1].split("|")]
        for line in section.splitlines()
        if line.strip().startswith("|") and line.strip().endswith("|")
    ]
    header = next(row for row in rows if row[0].strip("`*") == "Tier")
    column = next(index for index, cell in enumerate(header) if "GPT-6 family" in cell)
    family = re.search(r"(gpt-[\d.]+) family", header[column], re.IGNORECASE).group(1)
    row = next(item for item in rows if item[0].strip("`*") == tier)
    arms = row[column].split("→")
    arm = arms[1] if profile == "promoted" else arms[0]
    display_name = re.match(r"\s*([A-Z][A-Za-z0-9.-]*)\s+at\b", arm).group(1)
    data = catalogue["data"]
    assert isinstance(data, list)
    model = next(
        item["model"]
        for item in data
        if re.match(rf"{re.escape(family.casefold())}(?:\.\d+)*-", item["model"])
        and item["model"].rsplit("-", 1)[-1] == display_name.casefold()
    )
    model_row = next(item for item in data if item["model"] == model)
    efforts = [e["reasoningEffort"] for e in model_row["supportedReasoningEfforts"]]
    calibrated = re.search(r"\bat `([^`]+)`", arm)
    if calibrated:
        return model, calibrated.group(1)
    if "at `high` when offered" in arm and "high" in efforts:
        return model, "high"
    return model, efforts[-1]


class ModuleContractTests(unittest.TestCase):
    def test_docstring_scopes_pre_dispatch_to_existing_workspaces(self) -> None:
        doc = " ".join((launch_preconditions.__doc__ or "").split())
        self.assertIn("existing shared/sequential workspace", doc)
        self.assertIn("Isolated agent workspaces do not exist before launch", doc)
        self.assertIn("copied post-launch HEAD/recovery block", doc)
        self.assertNotIn("every agent's workspace already sits", doc)


def retained_catalogue():
    listing = model_catalogue_fixture()
    listing["data"] = [
        row
        for row in listing["data"]
        if row["model"] not in {"gpt-6.1-terra", "gpt-6.2-sol", "gpt-6.3-astra"}
    ]
    return listing


class CodexPairResolverTests(unittest.TestCase):
    @staticmethod
    def retained_fast_tier_catalogues(
        luna_efforts: list[str], luna: str = "gpt-6-luna"
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        """A CLI `model/list` and a native file naming Luna, Sol and Astra."""

        models = {
            luna: luna_efforts,
            "gpt-6.1-sol": ["high", "ultra"],
            "gpt-6-astra": ["high", "ultra"],
        }
        cli = {
            "data": [
                {
                    "model": model,
                    "supportedReasoningEfforts": [
                        {"reasoningEffort": effort} for effort in efforts
                    ],
                }
                for model, efforts in models.items()
            ],
            "nextCursor": None,
        }
        native = {"schema": "codex-native-capabilities-v1", "models": models}
        return cli, native

    def test_economy_and_the_probe_class_resolve_luna_at_high_on_both_transports(
        self,
    ) -> None:
        retained_calibration(self)
        efforts = ["low", "medium", "high", "xhigh", "max"]
        for transport, catalogue in zip(
            ("cli", "native"), self.retained_fast_tier_catalogues(efforts), strict=True
        ):
            for tier in ("economy", launch_preconditions.PROBE_TASK_CLASS):
                with self.subTest(transport=transport, tier=tier):
                    self.assertEqual(
                        launch_preconditions.resolve_codex_pair(
                            tier, "default", catalogue, transport=transport
                        ),
                        ("gpt-6-luna", "high"),
                    )

    def test_standard_keeps_the_strongest_effort_and_never_the_fast_tier_one(
        self,
    ) -> None:
        retained_calibration(self)
        efforts = ["low", "medium", "high", "xhigh", "max"]
        for transport, catalogue in zip(
            ("cli", "native"), self.retained_fast_tier_catalogues(efforts), strict=True
        ):
            with self.subTest(transport=transport):
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "standard", "default", catalogue, transport=transport
                    ),
                    ("gpt-6-luna", "max"),
                )
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "standard", "promoted", catalogue, transport=transport
                    ),
                    ("gpt-6.1-sol", "ultra"),
                )

    def test_a_luna_without_high_resolves_economy_at_its_strongest_effort(
        self,
    ) -> None:
        retained_calibration(self)
        for transport, catalogue in zip(
            ("cli", "native"),
            self.retained_fast_tier_catalogues(["low", "medium"]),
            strict=True,
        ):
            with self.subTest(transport=transport):
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "economy", "default", catalogue, transport=transport
                    ),
                    ("gpt-6-luna", "medium"),
                )

    def test_a_newer_luna_release_resolves_at_high_and_a_non_luna_row_does_not(
        self,
    ) -> None:
        retained_calibration(self)
        efforts = ["low", "high", "max"]
        for transport, catalogue in zip(
            ("cli", "native"),
            self.retained_fast_tier_catalogues(efforts, luna="gpt-6.1-luna"),
            strict=True,
        ):
            with self.subTest(transport=transport):
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "economy", "default", catalogue, transport=transport
                    ),
                    ("gpt-6.1-luna", "high"),
                )
        # A contract routing `economy` to a model outside the fast tier keeps that
        # model's strongest accepted effort.
        contract = _live_contract()
        lines = contract.splitlines()
        index = next(
            i for i, line in enumerate(lines) if line.startswith("| `economy` |")
        )
        cells = lines[index].split("|")
        cells[3] = " Sol at its strongest accepted effort (6.1; $2/$10) "
        lines[index] = "|".join(cells)
        cli, _ = self.retained_fast_tier_catalogues(["low", "high", "max"])
        self.assertEqual(
            launch_preconditions.resolve_codex_pair(
                "economy", "default", cli, contract="\n".join(lines) + "\n"
            ),
            ("gpt-6.1-sol", "ultra"),
        )

    def test_sol_61_minimum_refuses_older_sol_on_both_transports(self) -> None:
        retained_calibration(self)
        for transport, catalogue in zip(
            ("cli", "native"),
            CodexNewestLineReleaseTests.catalogues(("gpt-6-sol",)),
            strict=True,
        ):
            with (
                self.subTest(transport=transport),
                self.assertRaisesRegex(
                    ValueError, "DELEGATED_PAIR_UNRESOLVED.*gpt-6.1-sol"
                ),
            ):
                launch_preconditions.resolve_codex_pair(
                    "high", "default", catalogue, transport=transport
                )
        self.assertEqual(
            launch_preconditions.resolve_codex_pair(
                "high", "default", retained_catalogue()
            ),
            ("gpt-6.1-sol", "ultra"),
        )

    def test_the_last_catalogue_effort_is_the_strongest_accepted_one(self) -> None:
        retained_calibration(self)
        catalogue = retained_catalogue()
        data = catalogue["data"]
        assert isinstance(data, list)
        sol = next(row for row in data if row["model"] == "gpt-6.1-sol")
        sol["supportedReasoningEfforts"] = sol["supportedReasoningEfforts"][:-1]
        self.assertEqual(
            launch_preconditions.resolve_codex_pair("high", "default", catalogue),
            ("gpt-6.1-sol", "max"),
        )

    def test_astra_63_minimum_refuses_older_astra_on_both_transports(self) -> None:
        for transport, catalogue in zip(
            ("cli", "native"),
            CodexNewestLineReleaseTests.catalogues(("gpt-6-astra",)),
            strict=True,
        ):
            with (
                self.subTest(transport=transport),
                self.assertRaisesRegex(
                    ValueError, "DELEGATED_PAIR_UNRESOLVED.*gpt-6.3-astra"
                ),
            ):
                launch_preconditions.resolve_codex_pair(
                    "high", "default", catalogue, transport=transport
                )
        self.assertEqual(
            launch_preconditions.resolve_codex_pair(
                "high", "default", model_catalogue_fixture()
            ),
            ("gpt-6.3-astra", "high"),
        )

    def test_every_tier_profile_pair_is_read_from_the_advisory_table(self) -> None:
        catalogue = model_catalogue_fixture()
        contract = launch_preconditions.RUNTIME_EXECUTION_CONTRACT.read_text()
        cases = (
            ("high", "default", ("gpt-6.3-astra", "high")),
            ("high", "promoted", ("gpt-6.3-astra", "xhigh")),
            ("standard", "default", ("gpt-6.2-sol", "low")),
            ("standard", "promoted", ("gpt-6.2-sol", "medium")),
            ("economy", "default", ("gpt-6.1-terra", "low")),
        )
        for tier, profile, expected in cases:
            with self.subTest(tier=tier, profile=profile):
                self.assertEqual(
                    _expected_pair_from_table(tier, profile, catalogue, contract),
                    expected,
                )
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(tier, profile, catalogue),
                    expected,
                )

    def test_effort_order_does_not_change_the_calibrated_pair(self) -> None:
        catalogue = model_catalogue_fixture()
        data = catalogue["data"]
        assert isinstance(data, list)
        sol = next(row for row in data if row["model"] == "gpt-6.2-sol")
        sol["supportedReasoningEfforts"].reverse()
        self.assertEqual(
            launch_preconditions.resolve_codex_pair("standard", "default", catalogue),
            ("gpt-6.2-sol", "low"),
        )

    def test_newest_release_must_offer_the_exact_calibrated_effort(self) -> None:
        catalogue = model_catalogue_fixture()
        row = next(item for item in catalogue["data"] if item["model"] == "gpt-6.2-sol")
        row["supportedReasoningEfforts"] = [
            item
            for item in row["supportedReasoningEfforts"]
            if item["reasoningEffort"] != "low"
        ]
        with self.assertRaisesRegex(ValueError, "calibrated effort 'low'"):
            launch_preconditions.resolve_codex_pair("standard", "default", catalogue)

    def test_a_table_model_absent_from_the_catalogue_refuses_by_name(self) -> None:
        catalogue = model_catalogue_fixture()
        data = catalogue["data"]
        assert isinstance(data, list)
        catalogue["data"] = [row for row in data if row["model"] != "gpt-6.3-astra"]
        with self.assertRaisesRegex(ValueError, "DELEGATED_PAIR_UNRESOLVED.*astra"):
            launch_preconditions.resolve_codex_pair("high", "default", catalogue)

    def test_high_promoted_rung_refuses_if_astra_is_absent(self) -> None:
        catalogue = model_catalogue_fixture()
        astra = next(
            row for row in catalogue["data"] if row["model"] == "gpt-6.3-astra"
        )
        astra["supportedReasoningEfforts"] = [
            item
            for item in astra["supportedReasoningEfforts"]
            if item["reasoningEffort"] != "xhigh"
        ]
        with self.assertRaisesRegex(ValueError, "calibrated effort 'xhigh'"):
            launch_preconditions.resolve_codex_pair("high", "promoted", catalogue)
        self.assertEqual(
            launch_preconditions.resolve_codex_pair("high", "default", catalogue),
            ("gpt-6.3-astra", "high"),
        )

    def test_the_probe_task_class_resolves_the_economy_row(self) -> None:
        # OP-01: a probe had a sandbox and no tier, so its pair was whatever the
        # recipe typed — measured as `gpt-5.4-mini`/`low` across this cycle. The
        # class now resolves through the same table every card does.
        catalogue = model_catalogue_fixture()
        self.assertEqual(
            launch_preconditions.resolve_codex_pair(
                launch_preconditions.PROBE_TASK_CLASS, "default", catalogue
            ),
            launch_preconditions.resolve_codex_pair("economy", "default", catalogue),
        )
        self.assertEqual(
            launch_preconditions.probe_launch_coordinates(catalogue),
            ("gpt-6.1-terra", "low", "read-only"),
        )

    @staticmethod
    def fast_tier_catalogues(
        terra_efforts: list[str], terra: str = "gpt-6.1-terra"
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        """A CLI `model/list` and native file for the calibrated current pairs."""

        models = {
            terra: terra_efforts,
            "gpt-6.2-sol": ["low", "medium", "high", "ultra"],
            "gpt-6.3-astra": ["low", "high", "xhigh", "max", "ultra"],
        }
        cli = {
            "data": [
                {
                    "model": model,
                    "supportedReasoningEfforts": [
                        {"reasoningEffort": effort} for effort in efforts
                    ],
                }
                for model, efforts in models.items()
            ],
            "nextCursor": None,
        }
        native = {"schema": "codex-native-capabilities-v1", "models": models}
        return cli, native

    def test_economy_and_probe_resolve_terra_low_on_both_transports(
        self,
    ) -> None:
        efforts = ["low", "medium", "high", "xhigh", "max", "ultra"]
        for transport, catalogue in zip(
            ("cli", "native"), self.fast_tier_catalogues(efforts), strict=True
        ):
            for tier in ("economy", launch_preconditions.PROBE_TASK_CLASS):
                with self.subTest(transport=transport, tier=tier):
                    self.assertEqual(
                        launch_preconditions.resolve_codex_pair(
                            tier, "default", catalogue, transport=transport
                        ),
                        ("gpt-6.1-terra", "low"),
                    )

    def test_standard_uses_its_exact_default_and_promoted_pairs(
        self,
    ) -> None:
        efforts = ["low", "medium", "high", "xhigh", "max", "ultra"]
        for transport, catalogue in zip(
            ("cli", "native"), self.fast_tier_catalogues(efforts), strict=True
        ):
            with self.subTest(transport=transport):
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "standard", "default", catalogue, transport=transport
                    ),
                    ("gpt-6.2-sol", "low"),
                )
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "standard", "promoted", catalogue, transport=transport
                    ),
                    ("gpt-6.2-sol", "medium"),
                )

    def test_economy_refuses_when_terra_lacks_the_exact_effort(
        self,
    ) -> None:
        for transport, catalogue in zip(
            ("cli", "native"),
            self.fast_tier_catalogues(["medium", "high"]),
            strict=True,
        ):
            with (
                self.subTest(transport=transport),
                self.assertRaisesRegex(ValueError, "calibrated effort 'low'"),
            ):
                launch_preconditions.resolve_codex_pair(
                    "economy", "default", catalogue, transport=transport
                )

    def test_newest_terra_release_is_selected_before_effort_validation(
        self,
    ) -> None:
        efforts = ["low", "medium", "high"]
        for transport, catalogue in zip(
            ("cli", "native"),
            self.fast_tier_catalogues(efforts, terra="gpt-6.2-terra"),
            strict=True,
        ):
            with self.subTest(transport=transport):
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "economy", "default", catalogue, transport=transport
                    ),
                    ("gpt-6.2-terra", "low"),
                )

    def test_a_probe_coordinate_may_only_agree_with_the_resolver(self) -> None:
        catalogue = model_catalogue_fixture()
        resolved = launch_preconditions.probe_launch_coordinates(catalogue)
        for field, value in (
            ("model", "gpt-5.4-mini"),
            ("effort", "medium"),
        ):
            with (
                self.subTest(field=field),
                self.assertRaisesRegex(ValueError, "DELEGATED_PAIR_DISAGREES"),
            ):
                launch_preconditions.probe_launch_coordinates(
                    catalogue, **{field: value}
                )
        with self.assertRaisesRegex(ValueError, "DELEGATED_SANDBOX_DISAGREES"):
            launch_preconditions.probe_launch_coordinates(
                catalogue, sandbox="workspace-write"
            )
        self.assertEqual(
            launch_preconditions.probe_launch_coordinates(
                catalogue,
                model=resolved[0],
                effort=resolved[1],
                sandbox=resolved[2],
            ),
            resolved,
        )

    def test_a_catalogue_without_the_economy_model_refuses_the_probe_by_name(
        self,
    ) -> None:
        catalogue = model_catalogue_fixture()
        data = catalogue["data"]
        assert isinstance(data, list)
        catalogue["data"] = [row for row in data if row["model"] != "gpt-6.1-terra"]
        with self.assertRaisesRegex(ValueError, "DELEGATED_PAIR_UNRESOLVED.*terra"):
            launch_preconditions.probe_launch_coordinates(catalogue)

    def test_mutating_one_advisory_cell_moves_the_resolver(self) -> None:
        contract = launch_preconditions.RUNTIME_EXECUTION_CONTRACT.read_text()
        lines = contract.splitlines()
        row_index = next(
            index for index, line in enumerate(lines) if line.startswith("| `high` |")
        )
        cells = lines[row_index].split("|")
        header = next(line for line in lines if line.startswith("| Tier |")).split("|")
        column = next(
            index for index, cell in enumerate(header) if "GPT-6 family" in cell
        )
        row_index = next(
            index
            for index, line in enumerate(lines)
            if line.startswith("| `standard` |")
        )
        cells = lines[row_index].split("|")
        self.assertIn("Sol at", cells[column])
        cells[column] = (
            cells[column]
            .replace("Sol at", "Terra at", 1)
            .replace("gpt-6.2-sol", "gpt-6.1-terra")
        )
        lines[row_index] = "|".join(cells)
        with tempfile.TemporaryDirectory() as directory:
            mutated = Path(directory) / "runtime-execution.md"
            mutated.write_text("\n".join(lines) + "\n")
            with patch.object(
                launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", mutated
            ):
                self.assertEqual(
                    launch_preconditions.resolve_codex_pair(
                        "standard", "default", model_catalogue_fixture()
                    ),
                    ("gpt-6.1-terra", "low"),
                )


#: Catalogue-shaped fixture carries the current calibration's three model lines.
LIVE_CODEX_IDS = (
    "gpt-6.3-astra",
    "gpt-6.2-sol",
    "gpt-6.1-terra",
    "gpt-reserve",
    "gpt-6-astra",
    "gpt-6.1-sol",
    "gpt-6-luna",
    "gpt-5.6-sol",
    "gpt-5.6-terra",
    "gpt-5.6-luna",
    "gpt-5.5",
    "codex-auto-review",
)


class CodexNewestLineReleaseTests(unittest.TestCase):
    """OP-06: a calibrated Codex id is its line's minimum on both transports.

    The newest offered release of the routed line at or above it is selected.
    Future same-line versions are synthetic; no availability claim is made.
    """

    NOT_OFFERED = (
        "DELEGATED_PAIR_UNRESOLVED: advisory model 'gpt-6.3-astra' is not uniquely "
        "present in model/list",
        "DELEGATED_PAIR_UNRESOLVED: advisory model 'gpt-6.3-astra' has no accepted "
        "effort on native transport",
    )

    @staticmethod
    def catalogues(ids: tuple[str, ...]) -> tuple[dict[str, Any], dict[str, Any]]:
        """Today's shape of a CLI `model/list` and a native capabilities file."""

        efforts = ["low", "medium", "high", "xhigh"]
        cli = {
            "data": [
                {
                    "model": model,
                    "supportedReasoningEfforts": [
                        {"reasoningEffort": effort} for effort in efforts
                    ],
                }
                for model in ids
            ],
            "nextCursor": None,
        }
        native = {
            "schema": "codex-native-capabilities-v1",
            "models": {model: list(efforts) for model in ids},
        }
        return cli, native

    def resolve(
        self, tier: str, ids: tuple[str, ...], contract: str | None = None
    ) -> tuple[str, str]:
        """The id each transport selects at `tier/default`, or its named refusal."""

        selected: list[str] = []
        for transport, catalogue in zip(
            ("cli", "native"), self.catalogues(ids), strict=True
        ):
            try:
                model, effort = launch_preconditions.resolve_codex_pair(
                    tier,
                    "default",
                    catalogue,
                    transport=transport,
                    contract=_live_contract() if contract is None else contract,
                )
            except launch_preconditions.DelegatedPairUnresolved as refusal:
                selected.append(str(refusal))
            else:
                self.assertEqual(
                    effort, {"high": "high", "standard": "low", "economy": "low"}[tier]
                )
                selected.append(model)
        return selected[0], selected[1]

    def test_the_newest_offered_release_of_the_routed_line_is_selected(self) -> None:
        for tier, added, expected in (
            ("high", "gpt-6.4-astra", "gpt-6.4-astra"),
            ("standard", "gpt-6.3-sol", "gpt-6.3-sol"),
            ("economy", "gpt-6.2-terra", "gpt-6.2-terra"),
            ("high", "gpt-6.9-astra", "gpt-6.9-astra"),
        ):
            with self.subTest(added=added):
                self.assertEqual(
                    self.resolve(tier, (*LIVE_CODEX_IDS, added)), (expected,) * 2
                )
        self.assertEqual(self.resolve("high", LIVE_CODEX_IDS), ("gpt-6.3-astra",) * 2)

    def test_the_resolver_selects_no_release_outside_the_line_or_below_it(
        self,
    ) -> None:
        for label, ids in (
            ("an older version", ("gpt-5.6-astra", "gpt-5.6-luna", "gpt-5.5")),
            ("another line", ("gpt-7-terra", "gpt-6.2-sol", "codex-auto-review")),
            ("outside the grammar", ("gpt-7-astra-mini", "gpt-reserve", "gpt-7.astra")),
        ):
            with self.subTest(never=label):
                self.assertEqual(self.resolve("high", ids), self.NOT_OFFERED)
        # A further token after the line is a variant, never the line's release.
        self.assertEqual(
            self.resolve("high", (*LIVE_CODEX_IDS, "gpt-7-astra-mini")),
            ("gpt-6.3-astra",) * 2,
        )
        # A line the calibration lists no identifier for resolves nothing, even
        # though the live catalogue may offer Luna.
        terra = _live_contract().replace("Terra at `low`", "Luna at `low`")
        self.assertEqual(
            self.resolve("economy", (*LIVE_CODEX_IDS, "gpt-7-terra"), terra),
            (
                "DELEGATED_PAIR_UNRESOLVED: delegated calibration names no unique "
                "model for 'Luna'",
            )
            * 2,
        )

    def test_a_version_orders_numerically_component_by_component(self) -> None:
        self.assertEqual(
            self.resolve("high", (*LIVE_CODEX_IDS, "gpt-6.9-astra", "gpt-6.10-astra")),
            ("gpt-6.10-astra",) * 2,
        )
        read = launch_preconditions.codex_line_version
        ordered = ("gpt-5.6-astra", "gpt-6-astra", "gpt-6.3-astra", "gpt-7-astra")
        self.assertEqual(
            [read(model) for model in ordered],
            [("astra", (5, 6)), ("astra", (6,)), ("astra", (6, 3)), ("astra", (7,))],
        )
        versions = [read(model)[1] for model in ordered]
        self.assertEqual(versions, sorted(versions))
        for model in ("gpt-7-sol-mini", "gpt-reserve", "gpt-5.5", "claude-opus-6"):
            with self.subTest(model=model):
                self.assertIsNone(read(model))

    def test_the_protected_codex_floor_admits_only_the_newest_release_of_each_line(
        self,
    ) -> None:
        from tools import protected_codex

        ids = (*LIVE_CODEX_IDS, "gpt-6.1-sol", "gpt-7-astra")
        for transport, catalogue in zip(
            ("cli", "native"), self.catalogues(ids), strict=True
        ):
            with self.subTest(transport=transport):
                for profile, expected in (
                    ("default", [("gpt-7-astra", "high"), ("gpt-7-astra", "xhigh")]),
                    ("promoted", [("gpt-7-astra", "xhigh")]),
                ):
                    self.assertEqual(
                        launch_preconditions.judgment_pairs_at_or_above(
                            "codex",
                            ("high", profile),
                            _live_contract(),
                            catalogue=catalogue,
                            transport=transport,
                        ),
                        expected,
                    )
        catalogue = {
            "runtime": {"version": "codex-cli 0.157.1"},
            **self.catalogues(ids)[0],
        }
        metadata = {"protected_dispatch": {"envelope": {}}}
        self.assertEqual(
            protected_codex.protected_pair(metadata, catalogue, None, None),
            ("gpt-7-astra", "high"),
        )
        # Only a released Sol 6.1 or a newer Astra meets the floor; Astra stays the
        # pair a promoted-profile route resolves.
        self.assertEqual(
            protected_codex.protected_pair(metadata, catalogue, "gpt-7-astra", "high"),
            ("gpt-7-astra", "high"),
        )
        for model in ("gpt-6.2-sol", "gpt-6.1-terra"):
            with (
                self.subTest(refused=model),
                self.assertRaisesRegex(ValueError, "PROTECTED_REASONING_FLOOR: "),
            ):
                protected_codex.protected_pair(metadata, catalogue, model, "high")

    def test_the_grants_and_the_judgment_ladder_stay_the_tables_own(self) -> None:
        self.assertEqual(
            launch_preconditions.codex_grant_models(),
            ("gpt-6.3-astra", "gpt-6.2-sol", "gpt-6.1-terra"),
        )
        self.assertEqual(
            launch_preconditions.resolve_judgment_route("codex", "high", "default"),
            ("high", "default"),
        )
        self.assertEqual(
            launch_preconditions.resolve_judgment_route("codex", "high", "promoted"),
            ("high", "promoted"),
        )


# --- the cardless rung ---------------------------------------------------------------
#
# Defect C (2026-09-28): three read-only Asystent evidence helpers were launched as
# `Agent(model: "sonnet")` from an xhigh session and ran claude-sonnet-5/xhigh — the
# calibrated standard/default pair, one tier above the `economy` their class resolves
# to — and nothing disclosed it. The expectations below are read from the live
# contract by this module's own small reader, never typed as a model table.

EVIDENCE_CLASS = "mechanical evidence gathering"
#: Measured: every parent and helper assistant record of that session carried xhigh.
ASYSTENT_SESSION_EFFORT = "xhigh"
#: The DIX operator directive, recorded at its guide's header.
DIX_DIRECTIVE = "Każde agent() w workflow: model 'claude-opus-5-5', effort 'max'."
EFFORTLESS_MARK = "**no `effort` parameter; do not send effort**"


def _live_contract() -> str:
    return launch_preconditions.RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")


def _routing_cell(contract: str, task_class: str) -> str:
    section = contract.split("## Task-class routing policy", 1)[1].split("\n## ", 1)[0]
    return next(
        line.split("|")[2].strip()
        for line in section.splitlines()
        if line.startswith(f"| {task_class} |")
    )


def _routing_row(contract: str, task_class: str) -> tuple[str, str, str]:
    """`(tier, profile, authority)` exactly as the class's routing cell spells them."""

    route, authority = re.findall(r"`([^`]+)`", _routing_cell(contract, task_class))[:2]
    tier, _, profile = route.partition("/")
    return tier, profile or "default", authority


def _claude_cell(contract: str, tier: str) -> str:
    """The advisory Claude cell of one tier row, as written."""

    lines = contract.splitlines()
    header = next(line for line in lines if line.startswith("| Tier |")).split("|")
    column = next(index for index, cell in enumerate(header) if "Claude family" in cell)
    row = next(line for line in lines if line.startswith(f"| `{tier}` |"))
    return row.split("|")[column].strip()


def _claude_combination(
    contract: str, tier: str, rung: int = 0, alternative: int = 0
) -> tuple[str, str | None]:
    """One listed Claude combination as the advisory cell spells it."""

    cell = _claude_cell(contract, tier)
    text = re.split(r" (?:— )?or (?=[A-Z])", cell.split("→")[rung].strip())[alternative]
    head = re.match(r"([A-Z][a-z]+) ([\d.]+)( at `([a-z]+)`)?", text)
    assert head is not None, text
    family, version, _, effort = head.groups()
    # A cell that names the exact transcript id (a dated snapshot) is read as named.
    named = re.findall(r"`(claude-[a-z0-9-]+)`", text)
    return (
        named[0] if named else f"claude-{family.lower()}-{version.replace('.', '-')}"
    ), effort


def _with_claude_cell(contract: str, tier: str, cell: str) -> str:
    """*contract* with one tier's Claude cell rewritten, every other byte kept."""

    old = _claude_cell(contract, tier)
    row = next(
        line for line in contract.splitlines() if line.startswith(f"| `{tier}` |")
    )
    return contract.replace(row, row.replace(f" {old} ", f" {cell} ", 1), 1)


def _canonical(model: str) -> str:
    return model


class ClaudeFamilyReaderTests(unittest.TestCase):
    """OP-01: one family/version reader; a listed Claude model is a family minimum.

    `claude-sonnet-5-6` and `claude-opus-6` are not-yet-released identifiers (B-05):
    they are placed with no edit to any file, fixture or table.
    """

    def test_the_reader_parses_the_grammar_and_nothing_else(self) -> None:
        reader = launch_preconditions.claude_model
        for model, expected in (
            ("claude-sonnet-4-20250514", ("sonnet", (4, 0), "20250514")),
            ("claude-haiku-4-5-20251001", ("haiku", (4, 5), "20251001")),
            ("claude-opus-6", ("opus", (6, 0), None)),
            ("claude-opus-5-10", ("opus", (5, 10), None)),
        ):
            with self.subTest(model=model):
                self.assertEqual(reader(model), expected)
        for model in (
            "sonnet",
            "gpt-6.1-sol",
            "claude-3-5-sonnet-20241022",
            "claude-sonnet-5-5[1m]",
            "claude-opus-5-5-mini",
            "Claude-opus-5-5",
        ):
            with self.subTest(model=model):
                self.assertIsNone(reader(model))

    def test_a_model_meets_its_family_minimum_at_an_equal_or_newer_version(
        self,
    ) -> None:
        meets = launch_preconditions.model_at_or_above
        for model, minimum, expected in (
            ("claude-sonnet-5-6", "claude-sonnet-5-5", True),
            ("claude-opus-6", "claude-opus-5-5", True),
            ("claude-opus-5-10", "claude-opus-5-9", True),
            ("claude-haiku-4-5", "claude-haiku-4-5-20251001", True),
            ("claude-sonnet-5", "claude-sonnet-5-5", False),
            ("claude-sonnet-4-20250514", "claude-sonnet-4-6", False),
            ("claude-opus-5-5", "claude-sonnet-5-5", False),
            ("sonnet", "claude-sonnet-5-5", False),
            ("claude-sonnet-5-5[1m]", "claude-sonnet-5-5", False),
            ("gpt-6.1-sol", "gpt-6.1-sol", True),
            ("gpt-6.1-sol", "gpt-6-sol", False),
        ):
            with self.subTest(model=model, minimum=minimum):
                self.assertIs(meets(model, minimum), expected)

    def test_the_cardless_rung_places_a_newer_release_where_its_minimum_sits(
        self,
    ) -> None:
        from tools import tier_honouring

        column = launch_preconditions.advisory_claude_column(_live_contract())
        rungs = launch_preconditions._calibrated_rungs
        listed = rungs(
            column, tier_honouring.PROFILE_WORDS, "claude-sonnet-5-5", "high"
        )
        self.assertEqual(listed, ["standard/default"])
        self.assertEqual(
            rungs(column, tier_honouring.PROFILE_WORDS, "claude-sonnet-5-6", "high"),
            listed,
        )
        self.assertEqual(
            rungs(column, tier_honouring.PROFILE_WORDS, "claude-sonnet-5", "high"), []
        )
        self.assertEqual(
            rungs(column, tier_honouring.PROFILE_WORDS, "claude-sonnet-5-5", "xhigh"),
            [],
        )
        self.assertEqual(
            rungs(column, tier_honouring.PROFILE_WORDS, "claude-opus-6", "xhigh"),
            ["high/promoted"],
        )
        self.assertEqual(
            rungs(column, tier_honouring.PROFILE_WORDS, "claude-opus-6", "high"),
            ["high/default", "standard/promoted"],
        )
        self.assertEqual(
            rungs(column, tier_honouring.PROFILE_WORDS, "claude-opus-6", "max"), []
        )

    def test_a_newer_release_never_inherits_an_effortless_arms_interface(self) -> None:
        effortless = launch_preconditions.advisory_model_takes_no_effort
        contract = _with_claude_cell(
            _live_contract(),
            "economy",
            "Haiku 4.5 (`claude-haiku-4-5-20251001`) — **no `effort` parameter**",
        )
        self.assertTrue(effortless("claude-haiku-4-5-20251001", contract))
        self.assertFalse(effortless("claude-haiku-5-5", contract))
        self.assertFalse(effortless("claude-haiku-4"))
        self.assertFalse(effortless("claude-opus-6"))


class IndependentJudgmentRouteTests(unittest.TestCase):
    CONTRACT = """## Independent judgment routing

| Runtime | Minimum tier | Minimum profile |
|---|---|---|
| `claude-code` | `standard` | `promoted` |
| `codex` | `high` | `default`  |

## Next section
"""

    def test_standard_codex_judgment_uses_high_default_and_sol(self) -> None:
        retained_calibration(self)
        contract = _live_contract()
        route = launch_preconditions.resolve_judgment_route(
            "codex", "standard", "default", contract
        )
        self.assertEqual(("high", "default"), route)
        self.assertEqual(
            ("gpt-6.1-sol", "ultra"),
            launch_preconditions.resolve_codex_pair(
                *route, retained_catalogue(), contract=contract
            ),
        )

    def test_floor_preserves_stronger_work_and_normalizes_claude_canonical(
        self,
    ) -> None:
        for runtime, tier, profile, expected in (
            ("claude", "standard", "default", ("standard", "promoted")),
            ("claude-code", "high", "default", ("high", "default")),
            ("codex", "standard", "default", ("high", "default")),
            ("codex", "high", "default", ("high", "default")),
        ):
            with self.subTest(runtime=runtime, tier=tier, profile=profile):
                self.assertEqual(
                    launch_preconditions.resolve_judgment_route(
                        runtime, tier, profile, self.CONTRACT
                    ),
                    expected,
                )

    def test_standard_codex_judgment_uses_high_default_and_astra(self) -> None:
        contract = _live_contract()
        route = launch_preconditions.resolve_judgment_route(
            "codex", "standard", "default", contract
        )
        self.assertEqual(("high", "default"), route)
        self.assertEqual(
            ("gpt-6.3-astra", "high"),
            launch_preconditions.resolve_codex_pair(
                *route, model_catalogue_fixture(), contract=contract
            ),
        )

    def test_a_promoted_profile_resolves_only_to_a_rung_the_column_defines(
        self,
    ) -> None:
        # LCR-01: a promoted package on a high judged card asked Claude for
        # `high/promoted`, a rung the Claude column lists once, so no pair resolved.
        contract = _live_contract()
        for runtime, tier, profile, expected in (
            ("claude-code", "high", "promoted", ("high", "promoted")),
            ("claude", "high", "promoted", ("high", "promoted")),
            ("claude-code", "high", "default", ("high", "default")),
            ("claude-code", "standard", "promoted", ("standard", "promoted")),
            ("codex", "high", "promoted", ("high", "promoted")),
        ):
            with self.subTest(runtime=runtime, tier=tier, profile=profile):
                self.assertEqual(
                    launch_preconditions.resolve_judgment_route(
                        runtime, tier, profile, contract
                    ),
                    expected,
                )
        # A lower tier lacking its promoted rung is never lowered to its default one,
        # and a contract with no advisory column leaves the route as asked.
        no_second_rung = _with_claude_cell(
            contract, "standard", _claude_cell(contract, "standard").split(" → ")[0]
        )
        self.assertEqual(
            launch_preconditions.resolve_judgment_route(
                "claude-code", "standard", "promoted", no_second_rung
            ),
            ("standard", "promoted"),
        )
        self.assertEqual(
            launch_preconditions.resolve_judgment_route(
                "claude-code", "high", "promoted", self.CONTRACT
            ),
            ("high", "promoted"),
        )

    def test_the_ladder_is_one_ordering_and_one_set_of_pairs_per_floor(self) -> None:
        contract = _live_contract()
        pairs = launch_preconditions.judgment_pairs_at_or_above
        opus = "claude-opus-5-5"
        # standard/promoted and high/default list one pair; the floor names it once.
        high = [(opus, "high"), (opus, "xhigh")]
        self.assertEqual(
            launch_preconditions.JUDGMENT_LADDER,
            (("standard", "promoted"), ("high", "default"), ("high", "promoted")),
        )
        self.assertEqual(
            list(launch_preconditions.JUDGMENT_LADDER),
            sorted(
                launch_preconditions.JUDGMENT_LADDER,
                key=launch_preconditions.judgment_strength,
            ),
        )
        self.assertEqual(
            pairs("claude-code", ("standard", "promoted"), contract),
            high,
        )
        self.assertEqual(pairs("claude", ("high", "default"), contract), high)
        self.assertEqual(
            pairs("claude-code", ("high", "promoted"), contract),
            [("claude-opus-5-5", "xhigh")],
        )
        catalogue = model_catalogue_fixture()
        self.assertEqual(
            pairs("codex", ("high", "default"), contract, catalogue=catalogue),
            [("gpt-6.3-astra", "high"), ("gpt-6.3-astra", "xhigh")],
        )
        self.assertEqual(
            pairs("codex", ("high", "promoted"), contract, catalogue=catalogue),
            [("gpt-6.3-astra", "xhigh")],
        )
        without_astra = {
            **catalogue,
            "data": [
                row
                for row in catalogue["data"]  # type: ignore[attr-defined]
                if row["model"] != "gpt-6.3-astra"
            ],
        }
        self.assertEqual(
            pairs("codex", ("high", "promoted"), contract, catalogue=without_astra), []
        )

    def test_the_ladder_refuses_what_it_cannot_read_under_its_own_name(self) -> None:
        contract = _live_contract()
        pairs = launch_preconditions.judgment_pairs_at_or_above
        for runtime, floor, kwargs, expected in (
            ("claude-code", ("standard", "default"), {}, "no judgment rung"),
            ("codex", ("high", "promoted"), {}, "needs its catalogue"),
            ("gemini", ("high", "promoted"), {}, "invalid runtime 'gemini'"),
        ):
            with (
                self.subTest(runtime=runtime, floor=floor),
                self.assertRaisesRegex(ValueError, expected),
            ):
                pairs(runtime, floor, contract, **kwargs)
        with self.assertRaises(launch_preconditions.AdvisoryTableError):
            pairs("claude-code", ("high", "default"), self.CONTRACT)
        with self.assertRaises(launch_preconditions.DelegatedPairUnresolved):
            pairs(
                "codex",
                ("high", "promoted"),
                self.CONTRACT,
                catalogue=model_catalogue_fixture(),
            )

    def test_a_supplied_codex_routes_table_replaces_the_contract_column(self) -> None:
        routes = {
            "high": (("gpt-6.1-sol", None), ("gpt-6-astra", None)),
            "standard": (("gpt-6-luna", None), ("gpt-6.1-sol", None)),
        }
        catalogue = model_catalogue_fixture()
        catalogue["data"] = [
            row
            for row in catalogue["data"]
            if row["model"] in ("gpt-6.1-sol", "gpt-6-astra", "gpt-6-luna")
        ]
        # No contract is read: an empty one would refuse the advisory table by name.
        self.assertEqual(
            [("gpt-6.1-sol", "ultra"), ("gpt-6-astra", "ultra")],
            launch_preconditions.judgment_pairs_at_or_above(
                "codex", ("high", "default"), "", catalogue=catalogue, routes=routes
            ),
        )
        self.assertEqual(
            ("gpt-6-luna", "max"),
            launch_preconditions.resolve_codex_pair(
                "standard", "default", catalogue, routes=routes
            ),
        )
        with self.assertRaises(launch_preconditions.DelegatedPairUnresolved):
            launch_preconditions.resolve_codex_pair(
                "standard", "default", catalogue, contract=""
            )

    def test_floor_is_read_from_the_supplied_contract(self) -> None:
        changed = self.CONTRACT.replace(
            "| `codex` | `high` | `default`  |",
            "| `codex` | `standard` | `promoted` |",
        )
        self.assertEqual(
            launch_preconditions.resolve_judgment_route(
                "codex", "standard", "default", changed
            ),
            ("standard", "promoted"),
        )

    def test_invalid_or_ambiguous_floors_refuse_instead_of_inheriting(self) -> None:
        codex = "| `codex` | `high` | `default`  |"
        for invalid in (
            "",
            self.CONTRACT + self.CONTRACT,
            self.CONTRACT.replace("Minimum profile", "Profile"),
            self.CONTRACT.replace("|---|---|---|", "|---|---|"),
            self.CONTRACT.replace("|---|---|---|", "|---|bad|---|"),
            self.CONTRACT.replace(codex, codex + "\n" + codex),
            self.CONTRACT.replace(codex, ""),
            self.CONTRACT.replace(codex, "| `codex` | `high` |"),
            self.CONTRACT.replace(codex, codex.replace("`high`", "high")),
            self.CONTRACT.replace(codex, codex.replace("`codex`", "`other`")),
            self.CONTRACT.replace(codex, codex.replace("`high`", "`economy`")),
            self.CONTRACT.replace(codex, codex.replace("`default`", "`auto`")),
            self.CONTRACT.replace(codex, "| `codex` | `standard` | `default` |"),
        ):
            with (
                self.subTest(contract=invalid),
                self.assertRaisesRegex(ValueError, "JUDGMENT_ROUTE_UNRESOLVED"),
            ):
                launch_preconditions.resolve_judgment_route(
                    "codex", "standard", "default", invalid
                )

    def test_invalid_requested_route_refuses(self) -> None:
        for runtime, tier, profile in (
            ("unknown", "high", "promoted"),
            ("codex", "economy", "default"),
            ("codex", "high", "inherited"),
        ):
            with (
                self.subTest(runtime=runtime, tier=tier, profile=profile),
                self.assertRaisesRegex(ValueError, "JUDGMENT_ROUTE_UNRESOLVED"),
            ):
                launch_preconditions.resolve_judgment_route(
                    runtime, tier, profile, self.CONTRACT
                )

    def test_omitted_contract_reads_the_file_and_unreadable_refuses(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runtime.md"
            with patch.object(launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", path):
                with self.assertRaisesRegex(
                    ValueError, "runtime contract is unreadable"
                ):
                    launch_preconditions.resolve_judgment_route(
                        "codex", "standard", "default"
                    )
                path.write_text(self.CONTRACT, encoding="utf-8")
                self.assertEqual(
                    launch_preconditions.resolve_judgment_route(
                        "codex", "standard", "default"
                    ),
                    ("high", "default"),
                )


class CardlessRungTests(unittest.TestCase):
    """`rung`: a cardless agent's Claude launch, resolved before launch from the table."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.catalogue_home = Path(directory.name)
        self.model_catalogue = write_cache(
            self.catalogue_home / ".claude/cache/model-catalog/fixture.json"
        )
        home = patch.dict(
            os.environ, {"CLAUDE_CONFIG_DIR": str(self.catalogue_home / ".claude")}
        )
        home.start()
        self.addCleanup(home.stop)

    def rung(self, *arguments: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["rung", *arguments])
        return code, out.getvalue(), err.getvalue()

    def claude(
        self, task_class: str, selectors: str, *extra: str
    ) -> tuple[int, str, str]:
        return self.rung(
            "--task-class",
            task_class,
            "--runtime",
            "claude-code",
            "--selectors",
            selectors,
            *extra,
        )

    def resolve(self, task_class: str, selectors: str, *extra: str) -> dict[str, Any]:
        code, out, err = self.claude(task_class, selectors, *extra)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.count("\n"), 1, "one canonical line")
        record = json.loads(out)
        self.assertEqual(
            out,
            json.dumps(
                record, ensure_ascii=False, separators=(",", ":"), sort_keys=True
            )
            + "\n",
        )
        return record

    def refuse(self, task_class: str, selectors: str, *extra: str) -> str:
        code, out, err = self.claude(task_class, selectors, *extra)
        self.assertEqual((code, out), (1, ""), "a refusal prints nothing on stdout")
        return err.removesuffix("\n")

    def cardless_row(
        self,
        roles: str,
        model: str,
        effort: str,
        *,
        cards: str = "none",
        status: str = "approved",
    ) -> tuple[Path, tuple[str, str]]:
        """A repository whose register holds one decision row, and the flag naming it."""

        repository = Path(tempfile.mkdtemp(dir=self.catalogue_home))
        (repository / ".git").mkdir()
        register = repository / "docs/cycle-state/decisions.md"
        register.parent.mkdir(parents=True)
        register.write_text(
            "| Decision | Cards | Roles | Model | Effort | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"| D-01 | {cards} | {roles} | {model} | {effort} | Controlled comparison "
            f"| Mateusz | {status} |\n"
        )
        return repository, ("--routing-override", "docs/cycle-state/decisions.md#D-01")

    def test_planning_effort_note_keeps_both_claude_variants_at_max(self) -> None:
        retained_calibration(self)
        contract = _live_contract()
        for variant in ("default", "high"):
            with self.subTest(variant=variant):
                record = launch_preconditions.resolve_cardless_rung(
                    contract,
                    task_class="planning",
                    runtime="claude-code",
                    selectors="model,effort",
                    variant=variant,
                )
                self.assertEqual(
                    record["arguments"],
                    {"model": "claude-opus-5-5", "effort": "max"},
                )

        semantic = launch_preconditions.resolve_cardless_rung(
            contract,
            task_class="semantic review",
            runtime="claude-code",
            selectors="model,effort",
        )
        self.assertEqual(
            semantic["arguments"],
            {"model": "claude-opus-5-5", "effort": "high"},
        )

    def test_planning_effort_note_is_required_for_a_new_claude_rung(self) -> None:
        retained_calibration(self)
        contract = _live_contract()
        without_note = contract.replace("planning effort `max`; ", "", 1)
        self.assertNotEqual(without_note, contract)
        with self.assertRaisesRegex(ValueError, "planning effort"):
            launch_preconditions.resolve_cardless_rung(
                without_note,
                task_class="planning",
                runtime="claude-code",
                selectors="model,effort",
                variant="default",
            )

    def test_codex_planning_variants_match_the_guide_base(self) -> None:
        retained_calibration(self)
        contract = _live_contract()
        base = subprocess.run(
            [
                "git",
                "show",
                "667c1719a47422045763759d7e077bec48920889:references/runtime-execution.md",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        with tempfile.TemporaryDirectory() as directory:
            catalogue = self.codex_catalogue(directory)
            for variant in ("default", "high"):
                with self.subTest(variant=variant):
                    current = launch_preconditions.resolve_cardless_rung(
                        contract,
                        task_class="planning",
                        runtime="codex",
                        selectors="model,effort",
                        variant=variant,
                        catalogue=catalogue,
                    )
                    original = launch_preconditions.resolve_cardless_rung(
                        base,
                        task_class="planning",
                        runtime="codex",
                        selectors="model,effort",
                        variant=variant,
                        catalogue=catalogue,
                    )
                    self.assertEqual(
                        (current["tier"], current["profile"], current["arguments"]),
                        (original["tier"], original["profile"], original["arguments"]),
                    )

    def test_an_evidence_helper_resolves_newest_haiku_with_explicit_low_effort(
        self,
    ) -> None:
        record = self.resolve(EVIDENCE_CLASS, "model,effort")
        self.assertEqual(
            record["arguments"], {"model": "claude-haiku-5-5", "effort": "medium"}
        )
        self.assertEqual(record["resolved"], record["arguments"])
        self.assertEqual(record["model_evidence"]["kind"], "cache")
        self.assertEqual(
            self.refuse(EVIDENCE_CLASS, "model"),
            "ROUTING_EXPLICIT_PAIR_REQUIRED: the launch call carries no effort selector; use an explicit per-agent effort",
        )

    def test_the_asystent_helper_launch_refuses_as_an_uplift(self) -> None:
        for session in ("low", "xhigh", "max"):
            for accepted in ((), ("--accept-uplift", "operator directive")):
                with self.subTest(session=session, accepted=accepted):
                    self.assertEqual(
                        self.refuse(
                            EVIDENCE_CLASS,
                            "model",
                            "--alternative",
                            "--reason",
                            "named",
                            "--session-effort",
                            session,
                            *accepted,
                        ),
                        "ROUTING_EXPLICIT_PAIR_REQUIRED: the launch call carries no effort selector; use an explicit per-agent effort",
                    )

    def test_an_effort_bearing_arm_on_a_model_only_call_needs_the_live_effort(
        self,
    ) -> None:
        self.assertEqual(
            self.refuse(EVIDENCE_CLASS, "model", "--alternative", "--reason", "named"),
            "ROUTING_EXPLICIT_PAIR_REQUIRED: the launch call carries no effort selector; use an explicit per-agent effort",
        )

    def test_an_effort_carrying_call_launches_the_alternative_exactly(self) -> None:
        contract = _live_contract()
        model, effort = _claude_combination(contract, "economy", 0, 1)
        record = self.resolve(
            EVIDENCE_CLASS, "model,effort", "--alternative", "--reason", "named"
        )
        self.assertEqual(record["arguments"], {"model": model, "effort": effort})
        self.assertEqual(record.get("interface_limitation"), None)

    def test_semantic_review_keeps_its_promoted_opus_rung(self) -> None:
        contract = _live_contract()
        tier, profile, authority = _routing_row(contract, "semantic review")
        model, effort = _claude_combination(
            contract, tier, 1 if profile == "promoted" else 0
        )
        self.assertEqual((tier, profile), ("standard", "promoted"))
        record = self.resolve("semantic review", "model,effort")
        self.assertEqual(
            (record["authority"], record["resolved"], record["arguments"]),
            (
                authority,
                {"model": model, "effort": effort},
                {"model": model, "effort": effort},
            ),
        )
        self.assertEqual(
            self.refuse("semantic review", "model", "--session-effort", str(effort)),
            "ROUTING_EXPLICIT_PAIR_REQUIRED: the launch call carries no effort selector; use an explicit per-agent effort",
        )

    def test_protected_and_card_classes_refuse_naming_their_owners(self) -> None:
        contract = _live_contract()
        for task_class in ("independent verification", "outcome measurement"):
            route, authority = re.findall(
                r"`([^`]+)`", _routing_cell(contract, task_class)
            )[:2]
            expected = (
                f"RUNG_CLASS_PROTECTED: {task_class!r} routes `{route}`, `{authority}`, "
                "relative to a rung this resolver cannot see; its launch is admitted "
                "by `tools/protected_runtime_record.py --preflight`"
            )
            with self.subTest(task_class=task_class):
                self.assertEqual(self.refuse(task_class, "model,effort"), expected)
                self.assertEqual(
                    self.refuse(
                        task_class,
                        "model,effort",
                        "--operator-pair",
                        "claude-opus-5-5:max",
                        "--reason",
                        "no override reaches a protected route",
                    ),
                    expected,
                )
        self.assertEqual(
            self.refuse("implementation", "model,effort"),
            "RUNG_CLASS_CARD: 'implementation' follows its card's route; "
            "`tools/wave_driver.py prepare` resolves it from the plan's tier and start "
            "profile",
        )

    def test_every_routing_row_resolves_its_own_route_or_names_its_owner(self) -> None:
        contract = _live_contract()
        section = contract.split("## Task-class routing policy", 1)[1].split(
            "\n## ", 1
        )[0]
        classes = [
            line.split("|")[1].strip()
            for line in section.splitlines()[1:]
            if line.startswith("| ") and not line.startswith("| Task class |")
        ]
        refused = set()
        for task_class in classes:
            with self.subTest(task_class=task_class):
                code, out, err = self.claude(task_class, "model,effort")
                if code:
                    refused.add((task_class, err.split(":", 1)[0]))
                    continue
                record = json.loads(out)
                self.assertEqual(
                    (record["tier"], record["profile"], record["authority"]),
                    _routing_row(contract, task_class),
                )
        # Read off the table by hand, not by the parser under test: `gates` names
        # a runner and an owner route, `planning` a default and two conditional routes.
        self.assertEqual(
            refused,
            {
                ("implementation", "RUNG_CLASS_CARD"),
                ("independent verification", "RUNG_CLASS_PROTECTED"),
                ("outcome measurement", "RUNG_CLASS_PROTECTED"),
                ("gates", "RUNG_VARIANT_REQUIRED"),
                ("planning", "RUNG_VARIANT_REQUIRED"),
            },
        )

    def test_a_row_naming_several_routes_resolves_the_named_variant(self) -> None:
        contract = _live_contract()
        # Read off the two cells by hand, not by the parser under test.
        variants = {
            "planning": {
                "default": ("high", "promoted", "final", None),
                "standard": ("standard", "promoted", "final", "low-only IV replan"),
                "high": (
                    "high",
                    "promoted",
                    "final",
                    "architecture/security/lifecycle redesign",
                ),
            },
            "gates": {
                "runner": ("economy", "default", "evidence-only", None),
                "owner": ("standard", "promoted", "final", None),
            },
        }
        self.assertEqual(
            self.refuse("planning", "model,effort"),
            "RUNG_VARIANT_REQUIRED: 'planning' names 3 routes by role or condition; "
            "pass --variant default (`high/promoted`, `final`) or --variant standard "
            "(`standard/promoted`, `final`, for low-only IV replan) or --variant high "
            "(`high/promoted`, `final`, for architecture/security/lifecycle redesign)",
        )
        self.assertEqual(
            self.refuse("gates", "model,effort"),
            "RUNG_VARIANT_REQUIRED: 'gates' names 2 routes by role or condition; pass "
            "--variant runner (`economy/default`, `evidence-only`) or --variant owner "
            "(`standard/promoted`, `final`)",
        )
        for task_class, named in variants.items():
            for variant, (tier, profile, authority, when) in named.items():
                with self.subTest(task_class=task_class, variant=variant):
                    record = self.resolve(
                        task_class, "model,effort", "--variant", variant
                    )
                    model, effort = _claude_combination(
                        contract, tier, 1 if profile == "promoted" else 0
                    )
                    self.assertEqual(
                        (
                            record["tier"],
                            record["profile"],
                            record["authority"],
                            record["variant"],
                            record.get("condition"),
                            record["resolved"],
                            record["arguments"]["model"],
                        ),
                        (
                            tier,
                            profile,
                            authority,
                            variant,
                            when,
                            {"model": model, "effort": effort},
                            model,
                        ),
                    )
        self.assertEqual(
            self.refuse("planning", "model,effort", "--variant", "owner"),
            "RUNG_VARIANT_UNKNOWN: 'planning' takes --variant default "
            "(`high/promoted`, `final`) or --variant standard "
            "(`standard/promoted`, `final`, for low-only IV replan) or --variant high (`high/promoted`, "
            "`final`, for architecture/security/lifecycle redesign), not 'owner'",
        )
        self.assertEqual(
            self.refuse("semantic review", "model,effort", "--variant", "high"),
            "RUNG_VARIANT_UNKNOWN: 'semantic review' takes --variant default "
            "(`standard/promoted`, `final`), not 'high'",
        )
        # Negative control: the same rows without their role or condition resolve
        # with no variant at all.
        planning = _routing_cell(contract, "planning")
        gates = _routing_cell(contract, "gates")
        plain = contract.replace(planning, planning.split(";", 1)[0] + ".", 1).replace(
            gates, gates.replace("economy runner; ", "", 1), 1
        )
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "runtime-execution.md"
            copy.write_text(plain, encoding="utf-8")
            with patch.object(launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", copy):
                for task_class in ("gates", "planning"):
                    with self.subTest(control=task_class):
                        record = self.resolve(task_class, "model,effort")
                        self.assertEqual(
                            (record["tier"], record["profile"], record["authority"]),
                            (
                                "high" if task_class == "planning" else "standard",
                                "promoted",
                                "final",
                            ),
                        )
                        self.assertIsNone(record.get("variant"))

    def test_planning_uses_calibrated_opus_pairs(self) -> None:
        contract = _live_contract()
        for variant, effort in (
            ("default", "xhigh"),
            ("standard", "high"),
            ("high", "xhigh"),
        ):
            with self.subTest(variant=variant):
                record = launch_preconditions.resolve_cardless_rung(
                    contract,
                    task_class="planning",
                    runtime="claude-code",
                    selectors="model,effort",
                    variant=variant,
                )
                self.assertEqual(
                    record["arguments"],
                    {"model": "claude-opus-5-5", "effort": effort},
                )

        semantic = launch_preconditions.resolve_cardless_rung(
            contract,
            task_class="semantic review",
            runtime="claude-code",
            selectors="model,effort",
        )
        self.assertEqual(
            semantic["arguments"],
            {"model": "claude-opus-5-5", "effort": "high"},
        )

    def test_codex_planning_variants_use_high_promoted(self) -> None:
        contract = _live_contract()
        base = subprocess.run(
            [
                "git",
                "show",
                "667c1719a47422045763759d7e077bec48920889:references/runtime-execution.md",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        with tempfile.TemporaryDirectory() as directory:
            catalogue = self.codex_catalogue(directory)
            for variant in ("default", "high"):
                with self.subTest(variant=variant):
                    current = launch_preconditions.resolve_cardless_rung(
                        contract,
                        task_class="planning",
                        runtime="codex",
                        selectors="model,effort",
                        variant=variant,
                        catalogue=catalogue,
                    )
                    original = launch_preconditions.resolve_cardless_rung(
                        base,
                        task_class="planning",
                        runtime="codex",
                        selectors="model,effort",
                        variant=variant,
                        catalogue=catalogue,
                    )
                    self.assertEqual(
                        (current["tier"], current["profile"]),
                        ("high", "promoted"),
                    )
                    self.assertNotEqual(
                        (current["tier"], current["profile"], current["arguments"]),
                        (original["tier"], original["profile"], original["arguments"]),
                    )

    def test_a_codex_variant_refusal_names_the_floor_resolved_routes(self) -> None:
        # Codex advertises the standard selector at its final-action floor.
        contract = _live_contract()
        for variant, expected in (
            (
                None,
                "RUNG_VARIANT_REQUIRED: 'planning' names 3 routes by role or "
                "condition; pass --variant default (`high/promoted`, `final`) or "
                "--variant standard (`high/default`, `final`, for low-only IV replan) or "
                "--variant high (`high/promoted`, `final`, for "
                "architecture/security/lifecycle redesign)",
            ),
            (
                "owner",
                "RUNG_VARIANT_UNKNOWN: 'planning' takes --variant default "
                "(`high/promoted`, `final`) or --variant standard "
                "(`high/default`, `final`, for low-only IV replan) or --variant high (`high/promoted`, "
                "`final`, for architecture/security/lifecycle redesign), not 'owner'",
            ),
        ):
            with self.subTest(variant=variant):
                with self.assertRaises(ValueError) as refusal:
                    launch_preconditions.resolve_cardless_rung(
                        contract,
                        task_class="planning",
                        runtime="codex",
                        selectors="model,effort",
                        variant=variant,
                    )
                self.assertEqual(str(refusal.exception), expected)

    def test_a_claude_rung_applies_the_handed_judgment_floor(self) -> None:
        # LCR-14: only Codex exercised the floor, so a recalibrated Claude floor would
        # have silently missed every cardless planning, review and synthesis launch.
        contract = _live_contract()
        floor = "| `claude-code` | `standard` | `promoted` |"
        handed = contract.replace(floor, "| `claude-code` | `high` | `default` |", 1)
        self.assertNotEqual(handed, contract)

        def resolved(text: str) -> tuple[str, str, str, str | None]:
            record = launch_preconditions.resolve_cardless_rung(
                text,
                task_class="semantic review",
                runtime="claude-code",
                selectors="model,effort",
            )
            return (
                record["tier"],
                record["profile"],
                record["resolved"]["model"],
                record["resolved"]["effort"],
            )

        model, effort = _claude_combination(contract, "high")
        self.assertEqual(resolved(handed), ("high", "default", model, effort))
        standard, promoted = (
            _claude_combination(contract, "standard", rung) for rung in (0, 1)
        )
        self.assertEqual(resolved(contract), ("standard", "promoted", *promoted))
        self.assertNotEqual(standard, promoted)

    def test_the_documented_planner_command_runs_as_written(self) -> None:
        # LCR-21: the one rung command judgment-routing.md documents omitted the
        # parser's required `--runtime` and `--selectors` and exited 2.
        text = (ROOT / "references" / "judgment-routing.md").read_text(encoding="utf-8")
        spans = [
            child.content
            for token in MarkdownIt().parse(text)
            if token.type == "inline"
            for child in token.children or []
            if child.type == "code_inline"
            and "launch_preconditions.py rung" in child.content
        ]
        self.assertEqual(len(spans), 1, spans)
        argv = shlex.split(spans[0])
        self.assertEqual(argv[:2], ["launch_preconditions.py", "rung"])
        code, out, err = self.rung(*argv[2:])
        self.assertEqual((code, err), (0, ""))
        record = json.loads(out)
        self.assertEqual(
            (record["schema"], record["task_class"], record["variant"]),
            ("cardless-rung-v1", "planning", "default"),
        )

    def test_a_route_no_grammar_reads_is_refused_rather_than_dropped(self) -> None:
        contract = _live_contract()
        planning = _routing_cell(contract, "planning")
        for cell in (
            "`standard/promoted`, `final`; `high` when the change is architectural.",
            "`high` for architecture redesign; `standard/promoted`, `final`.",
        ):
            with self.subTest(cell=cell):
                clause = next(
                    part.strip() for part in cell.split(";") if "`high`" in part
                )
                with tempfile.TemporaryDirectory() as directory:
                    copy = Path(directory) / "runtime-execution.md"
                    copy.write_text(contract.replace(planning, cell, 1), "utf-8")
                    with patch.object(
                        launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", copy
                    ):
                        self.assertEqual(
                            self.refuse("planning", "model,effort"),
                            "RUNG_UNPARSEABLE: the routing row 'planning' names a "
                            f"route this resolver cannot read: {clause!r}",
                        )

    def test_a_cell_names_only_its_own_model_or_a_dated_snapshot_of_it(self) -> None:
        arm = launch_preconditions._claude_arm
        self.assertEqual(
            [
                arm(
                    "Haiku 4.5 ($1/$5; `claude-haiku-4-5-20251001`) — **no `effort` parameter**"
                ),
                arm("Opus 5.5 at `max` (`claude-opus-5-5`)"),
                arm(
                    "Haiku 4.5 (`claude-haiku-4-5-latest`) — **no `effort` parameter**"
                ),
                arm("Opus 5 at `max` (`claude-opus-5-5`)"),
            ],
            [
                launch_preconditions.ClaudeArm("claude-haiku-4-5-20251001", ()),
                launch_preconditions.ClaudeArm("claude-opus-5-5", ("max",)),
                None,
                None,
            ],
        )

    def test_an_operator_pair_never_takes_a_final_route_below_itself(self) -> None:
        contract = _live_contract()
        high_model, high_effort = _claude_combination(contract, "high", 1)
        standard_model, standard_effort = _claude_combination(contract, "standard")
        directive = ("--reason", "architecture redesign")
        repository, override = self.cardless_row("planning", high_model, high_effort)
        with chdir(repository):
            record = self.resolve(
                "planning",
                "model,effort",
                "--variant",
                "high",
                "--operator-pair",
                f"{high_model}:{high_effort}",
                *directive,
                *override,
            )
        self.assertEqual(
            (record["source"], record["tier"], record["resolved"]),
            ("operator", "high", {"model": high_model, "effort": high_effort}),
        )
        self.assertEqual(
            self.refuse(
                "planning",
                "model,effort",
                "--variant",
                "high",
                "--operator-pair",
                f"{standard_model}:{standard_effort}",
                *directive,
            ),
            "RUNG_OPERATOR_BELOW: 'planning' is `final` at high/promoted; "
            f"{standard_model}/{standard_effort} equals standard/default, below that "
            "route",
        )
        self.assertEqual(
            self.refuse(
                "semantic review",
                "model,effort",
                "--operator-pair",
                f"{high_model}:max",
                *directive,
            ),
            "RUNG_OPERATOR_UNPLACED: 'semantic review' is `final` at "
            f"standard/promoted, and {high_model}/max is no calibrated rung, so "
            "nothing shows it meets that route",
        )
        # A non-final route records the operator's pair either way.
        economy_model, economy_effort = _claude_combination(contract, "economy", 0, 1)
        repository, override = self.cardless_row(
            EVIDENCE_CLASS, economy_model, economy_effort
        )
        with chdir(repository):
            self.assertEqual(
                self.resolve(
                    EVIDENCE_CLASS,
                    "model,effort",
                    "--operator-pair",
                    f"{economy_model}:{economy_effort}",
                    *directive,
                    *override,
                )["source"],
                "operator",
            )

    def codex_catalogue(self, directory: str) -> Path:
        path = Path(directory) / "codex-preflight.json"
        path.write_text(
            json.dumps(
                {
                    "status": "ready",
                    "version": "codex-cli 0.157.1",
                    "catalogue": model_catalogue_fixture(),
                    "model_turns_started": 0,
                }
            ),
            encoding="utf-8",
        )
        return path

    def test_a_codex_rung_reads_the_contract_it_is_handed_not_the_file(self) -> None:
        # A handed calibration must govern both the resolved pair and placement
        # of an explicit operator pair; reading the shipped file would ignore it.
        live = _live_contract()
        astra = "Astra at `high` (`gpt-6.3-astra`; `default`)"
        handed = live.replace(astra, "Sol at `low` (`gpt-6.2-sol`; `default`)", 1)
        self.assertNotEqual(handed, live)
        catalogue_data = model_catalogue_fixture()
        with tempfile.TemporaryDirectory() as directory:
            catalogue = self.codex_catalogue(directory)
            for contract, resolved in (
                (live, "gpt-6.3-astra"),
                (handed, "gpt-6.2-sol"),
            ):
                with self.subTest(resolved=resolved):
                    record = launch_preconditions.resolve_cardless_rung(
                        contract,
                        task_class="semantic review",
                        runtime="codex",
                        selectors="model,effort",
                        catalogue=catalogue,
                    )
                    self.assertEqual(
                        (
                            record["tier"],
                            record["profile"],
                            record["resolved"]["model"],
                        ),
                        ("high", "default", resolved),
                    )
                    self.assertEqual(
                        record["resolved"]["model"],
                        launch_preconditions.resolve_codex_pair(
                            "high", "default", catalogue_data, contract=contract
                        )[0],
                    )
            # A higher Sol effort is placed on the handed high/default route, but
            # remains below the shipped high/default floor at standard/promoted.
            for contract, expected_source in ((handed, "operator"), (live, None)):
                with self.subTest(placement="handed" if expected_source else "file"):
                    arguments: dict[str, Any] = {
                        "task_class": "semantic review",
                        "runtime": "codex",
                        "selectors": "model,effort",
                        "catalogue": catalogue,
                        "operator_pair": "gpt-6.2-sol:medium",
                        "reason": "named",
                    }
                    if expected_source:
                        self.assertEqual(
                            expected_source,
                            launch_preconditions.resolve_cardless_rung(
                                contract, **arguments
                            )["source"],
                        )
                    else:
                        with self.assertRaisesRegex(ValueError, "RUNG_OPERATOR_BELOW"):
                            launch_preconditions.resolve_cardless_rung(
                                contract, **arguments
                            )
        # Omitting the contract still reads the shipped file.
        self.assertEqual(
            "gpt-6.2-sol",
            launch_preconditions.resolve_codex_pair(
                "standard", "promoted", catalogue_data
            )[0],
        )

    def test_an_operator_pair_is_placed_by_the_fast_tier_rule(self) -> None:
        # A higher effort on the economy or standard model keeps that row's
        # placement, so a final high judgment still refuses it.
        contract = _live_contract()
        with tempfile.TemporaryDirectory() as directory:
            catalogue = self.codex_catalogue(directory)
            for pair, placed in (
                ("gpt-6.1-terra:ultra", "economy/default"),
                ("gpt-6.2-sol:medium", "standard/default, standard/promoted"),
            ):
                with (
                    self.subTest(pair=pair),
                    self.assertRaisesRegex(
                        ValueError,
                        f"RUNG_OPERATOR_BELOW.*{pair.replace(':', '/')} equals {placed}",
                    ),
                ):
                    launch_preconditions.resolve_cardless_rung(
                        contract,
                        task_class="semantic review",
                        runtime="codex",
                        selectors="model,effort",
                        catalogue=catalogue,
                        operator_pair=pair,
                        reason="named",
                    )

    def test_codex_higher_effort_override_keeps_approval_and_role_floor_checks(
        self,
    ) -> None:
        catalogue = self.catalogue_home / "codex.json"
        catalogue.write_text(
            json.dumps(
                {
                    "status": "ready",
                    "version": "codex-cli 0.177.3",
                    "catalogue": model_catalogue_fixture(),
                }
            ),
            encoding="utf-8",
        )
        args = (
            "--task-class",
            "semantic review",
            "--runtime",
            "codex",
            "--selectors",
            "model,effort",
            "--catalogue",
            str(catalogue),
            "--operator-pair",
            "gpt-6.3-astra:max",
            "--reason",
            "approved higher effort",
        )
        self.assertIn("ROUTING_OVERRIDE_REQUIRED", self.rung(*args)[2])

        repository, override = self.cardless_row(
            "semantic review", "gpt-6.3-astra", "max"
        )
        with chdir(repository):
            code, out, err = self.rung(*args, *override)
        self.assertEqual((code, err), (0, ""))
        record = json.loads(out)
        self.assertEqual(record["source"], "operator")
        self.assertEqual(
            record["resolved"], {"model": "gpt-6.3-astra", "effort": "max"}
        )

        below_repository, below_override = self.cardless_row(
            "semantic review", "gpt-6.2-sol", "medium"
        )
        below_index = args.index("gpt-6.3-astra:max")
        below = (
            *args[:below_index],
            "gpt-6.2-sol:medium",
            *args[below_index + 1 :],
        )
        with chdir(below_repository):
            _code, _out, refusal = self.rung(*below, *below_override)
        self.assertIn("RUNG_OPERATOR_BELOW", refusal)

    def test_a_codex_agent_resolves_its_row_through_the_live_catalogue(self) -> None:
        contract = _live_contract()
        with tempfile.TemporaryDirectory() as directory:
            catalogue = self.codex_catalogue(directory)
            for task_class, variant, tier, profile in (
                (EVIDENCE_CLASS, None, "economy", "default"),
                ("coordination", None, "standard", "default"),
                ("research and drafting", None, "standard", "default"),
                ("planning", "default", "high", "promoted"),
                ("planning", "standard", "high", "default"),
                ("planning", "high", "high", "promoted"),
                ("semantic review", None, "high", "default"),
                ("synthesis/integration", None, "high", "default"),
                ("gates", "owner", "high", "default"),
                ("gates", "runner", "economy", "default"),
            ):
                with self.subTest(task_class=task_class, variant=variant):
                    model, effort = _expected_pair_from_table(
                        tier, profile, model_catalogue_fixture(), contract
                    )
                    if (
                        task_class
                        in launch_preconditions.FAST_TIER_AUXILIARY_TASK_CLASSES
                    ):
                        model, effort = _expected_pair_from_table(
                            "economy", "default", model_catalogue_fixture(), contract
                        )
                    code, out, err = self.rung(
                        "--task-class",
                        task_class,
                        "--runtime",
                        "codex",
                        "--selectors",
                        "model,effort",
                        "--catalogue",
                        str(catalogue),
                        *(("--variant", variant) if variant else ()),
                    )
                    self.assertEqual((code, err), (0, ""))
                    record = json.loads(out)
                    self.assertEqual(
                        (
                            record["runtime"],
                            record["transport"],
                            record["tier"],
                            record["arguments"],
                            record["dispatch_recheck"],
                        ),
                        (
                            "codex",
                            "cli",
                            tier,
                            {"model": model, "reasoning_effort": effort},
                            ["codex-preflight", "--model", model, "--effort", effort],
                        ),
                    )
            base = ("--task-class", EVIDENCE_CLASS, "--runtime", "codex")
            unversioned = Path(directory) / "unversioned.json"
            unversioned.write_text(
                json.dumps({"status": "ready", "catalogue": model_catalogue_fixture()}),
                encoding="utf-8",
            )
            for arguments, expected in (
                (
                    (*base, "--selectors", "model,effort"),
                    "RUNG_CATALOGUE: a Codex agent resolves against its live "
                    "catalogue: pass --catalogue with `launch_preconditions.py "
                    "codex-preflight` output (CLI) or the host's native spawn_agent "
                    "capabilities (native)",
                ),
                (
                    (*base, "--selectors", "model", "--catalogue", str(catalogue)),
                    "RUNG_SELECTORS: a Codex launch pins its model and reasoning "
                    "effort; pass --selectors model,effort",
                ),
                (
                    (
                        *base,
                        "--selectors",
                        "model,effort",
                        "--catalogue",
                        str(catalogue),
                        "--session-effort",
                        "max",
                    ),
                    "RUNG_SELECTORS: --session-effort and --accept-uplift describe a "
                    "Claude model-only call; a Codex launch pins its own effort",
                ),
                (
                    (
                        *base,
                        "--selectors",
                        "model,effort",
                        "--catalogue",
                        str(unversioned),
                    ),
                    "DELEGATED_MODEL_UNREACHABLE: model 'gpt-6.1-terra' on unknown "
                    "codex-cli: requires codex-cli 0.153.3 or newer",
                ),
                (
                    (
                        *base,
                        "--selectors",
                        "model,effort",
                        "--catalogue",
                        str(catalogue),
                        "--operator-pair",
                        "gpt-6.1-terra:persistent",
                        "--reason",
                        "operator",
                    ),
                    "DELEGATED_MODEL_UNREACHABLE: model 'gpt-6.1-terra' on codex-cli "
                    "0.157.1: resolved effort 'persistent' is unavailable",
                ),
            ):
                with self.subTest(arguments=arguments):
                    self.assertEqual(self.rung(*arguments), (1, "", expected + "\n"))

    def test_explicit_judgment_pair_does_not_inherit_a_cheaper_parent_effort(
        self,
    ) -> None:
        low = self.resolve("semantic review", "model,effort", "--session-effort", "low")
        high = self.resolve(
            "semantic review", "model,effort", "--session-effort", "max"
        )
        self.assertEqual(
            {k: v for k, v in low.items() if k != "model_evidence"},
            {k: v for k, v in high.items() if k != "model_evidence"},
        )
        # Session effort stays independent of the exact calibrated dispatch pair.
        self.assertEqual(
            low["arguments"], {"model": "claude-opus-5-5", "effort": "high"}
        )
        self.assertEqual(
            low["resolved"], {"model": "claude-opus-5-5", "effort": "high"}
        )

    def test_model_only_judgment_uses_agent_alias_without_lowering_its_effort(
        self,
    ) -> None:
        for task_class, variant in (
            ("planning", ("--variant", "default")),
            ("semantic review", ()),
        ):
            with self.subTest(task_class=task_class):
                self.assertEqual(
                    self.refuse(
                        task_class, "model", "--session-effort", "xhigh", *variant
                    ),
                    "ROUTING_EXPLICIT_PAIR_REQUIRED: the launch call carries no effort selector; use an explicit per-agent effort",
                )
                workflow = self.resolve(task_class, "model,effort", *variant)
                self.assertEqual(
                    workflow["arguments"],
                    {
                        "model": "claude-opus-5-5",
                        "effort": "xhigh" if task_class == "planning" else "high",
                    },
                )

    def test_unavailable_judgment_model_refuses_while_cheap_evidence_still_resolves(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.codex_catalogue(directory)
            data = json.loads(path.read_text(encoding="utf-8"))
            data["catalogue"]["data"] = [
                row
                for row in data["catalogue"]["data"]
                if row["model"] != "gpt-6.3-astra"
            ]
            path.write_text(json.dumps(data), encoding="utf-8")
            kwargs: dict[str, Any] = {
                "runtime": "codex",
                "selectors": "model,effort",
                "catalogue": path,
            }
            # A catalogue without Astra refuses the judgment route by name.
            with self.assertRaisesRegex(
                ValueError, "gpt-6.3-astra.*not uniquely present"
            ):
                launch_preconditions.resolve_cardless_rung(
                    _live_contract(), task_class="semantic review", **kwargs
                )
            record = launch_preconditions.resolve_cardless_rung(
                _live_contract(), task_class=EVIDENCE_CLASS, **kwargs
            )
            self.assertEqual(record["resolved"]["model"], "gpt-6.1-terra")
            self.assertEqual(record["authority"], "evidence-only")

    def test_explicit_cheaper_judgment_pair_cannot_bypass_the_floor(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            catalogue = self.codex_catalogue(directory)
            for pair, refusal in (
                ("gpt-6.1-terra:high", "RUNG_OPERATOR_BELOW"),
                ("gpt-6.2-sol:high", "RUNG_OPERATOR_BELOW"),
            ):
                with (
                    self.subTest(pair=pair),
                    self.assertRaisesRegex(ValueError, refusal),
                ):
                    launch_preconditions.resolve_cardless_rung(
                        _live_contract(),
                        task_class="semantic review",
                        runtime="codex",
                        selectors="model,effort",
                        catalogue=catalogue,
                        operator_pair=pair,
                        reason="same cheap model as the coordinating parent",
                    )
            # The high/default calibrated pair meets the floor.
            placed = launch_preconditions.resolve_cardless_rung(
                _live_contract(),
                task_class="semantic review",
                runtime="codex",
                selectors="model,effort",
                catalogue=catalogue,
                operator_pair="gpt-6.3-astra:high",
                reason="named",
            )
            self.assertEqual("operator", placed["source"])

    def test_an_inherited_effort_no_rung_places_is_refused_by_authority(self) -> None:
        for role in (EVIDENCE_CLASS, "semantic review"):
            alternative = (
                ("--alternative", "--reason", "named") if role == EVIDENCE_CLASS else ()
            )
            for extra in ((), ("--accept-uplift", "operator directive")):
                with self.subTest(role=role, extra=extra):
                    self.assertEqual(
                        self.refuse(
                            role,
                            "model",
                            "--session-effort",
                            "low",
                            *alternative,
                            *extra,
                        ),
                        "ROUTING_EXPLICIT_PAIR_REQUIRED: the launch call carries no effort selector; use an explicit per-agent effort",
                    )

    def test_an_inherited_effort_on_a_weaker_rung_is_always_refused(self) -> None:
        contract = _live_contract()
        model, effort = _claude_combination(contract, "standard")
        weak_model, weak_effort = _claude_combination(contract, "economy", 0, 1)
        self.assertEqual(model, weak_model)
        evidence = _routing_cell(contract, EVIDENCE_CLASS)
        # A class routed at standard/default, which no live row is.
        raised = contract.replace(
            evidence, evidence.replace("`economy`", "`standard`", 1), 1
        )
        expected = "ROUTING_EXPLICIT_PAIR_REQUIRED: the launch call carries no effort selector; use an explicit per-agent effort"
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "runtime-execution.md"
            copy.write_text(raised, encoding="utf-8")
            with patch.object(launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", copy):
                for extra in ((), ("--accept-uplift", "cheaper")):
                    with self.subTest(extra=extra):
                        self.assertEqual(
                            self.refuse(
                                EVIDENCE_CLASS,
                                "model",
                                "--session-effort",
                                str(weak_effort),
                                *extra,
                            ),
                            expected,
                        )

    def test_a_free_text_operator_pair_needs_a_decision_row(self) -> None:
        contract = _live_contract()
        tier, profile, authority = _routing_row(contract, EVIDENCE_CLASS)
        pair = ("--operator-pair", "claude-opus-5-5:max", "--reason", DIX_DIRECTIVE)
        self.assertEqual(
            self.refuse(EVIDENCE_CLASS, "model,effort", *pair),
            "ROUTING_OVERRIDE_REQUIRED: --operator-pair needs --routing-override "
            "path#decision-id; a reason is not a decision",
        )
        scope = (
            "ROUTING_OVERRIDE_SCOPE: cardless act, task class or requested pair differs"
        )
        for row, refusal in (
            ({"roles": "semantic review"}, scope),
            ({"cards": "IMPL-1"}, scope),
            ({"effort": "xhigh"}, scope),
            (
                {"status": "pending"},
                "ROUTING_OVERRIDE_INVALID: operator approval required",
            ),
        ):
            fields = {
                "roles": EVIDENCE_CLASS,
                "model": "claude-opus-5-5",
                "effort": "max",
                **row,
            }
            repository, override = self.cardless_row(**fields)
            with self.subTest(row=row), chdir(repository):
                self.assertEqual(
                    self.refuse(EVIDENCE_CLASS, "model,effort", *pair, *override),
                    refusal,
                )
        repository, override = self.cardless_row(
            f"semantic review, {EVIDENCE_CLASS}", "claude-opus-5-5", "max"
        )
        with chdir(repository):
            resolved = self.resolve(EVIDENCE_CLASS, "model,effort", *pair, *override)
            self.assertEqual(
                self.refuse(EVIDENCE_CLASS, "model,effort", *override),
                "ROUTING_OVERRIDE_INVALID: --routing-override requires --operator-pair",
            )
        self.assertEqual(resolved.pop("model_evidence")["kind"], "cache")
        bound = resolved.pop("routing_override")
        self.assertEqual(
            (bound["reference"], len(bound["sha256"])),
            ("docs/cycle-state/decisions.md#D-01", 64),
        )
        self.assertEqual(
            resolved,
            {
                "schema": "cardless-rung-v1",
                "task_class": EVIDENCE_CLASS,
                "authority": authority,
                "tier": tier,
                "profile": profile,
                "runtime": "claude-code",
                "selectors": ["model", "effort"],
                "source": "operator",
                "resolved": {"model": "claude-opus-5-5", "effort": "max"},
                "arguments": {"model": "claude-opus-5-5", "effort": "max"},
                "reason": DIX_DIRECTIVE,
            },
        )
        cases = (
            (
                ("--operator-pair", "claude-opus-5-5:max"),
                "RUNG_REASON_REQUIRED: --operator-pair needs --reason naming why",
            ),
            (
                ("--operator-pair", "claude-opus-5-5:max", "--reason", "  "),
                "RUNG_REASON_REQUIRED: --operator-pair needs --reason naming why",
            ),
            (
                ("--alternative",),
                "RUNG_REASON_REQUIRED: --alternative needs --reason naming why",
            ),
            (
                ("--operator-pair", "claude-opus-5-5", "--reason", "x"),
                "RUNG_OPERATOR_PAIR: expected MODEL:EFFORT, not 'claude-opus-5-5'",
            ),
            (
                ("--operator-pair", "opus:max", "--reason", "x"),
                "CLAUDE_MODEL_ALIAS_REFUSED: resolved model must be a canonical ID, got 'opus'",
            ),
            (
                ("--accept-uplift", " "),
                "RUNG_REASON_REQUIRED: --accept-uplift needs a non-empty reason",
            ),
        )
        for extra, expected in cases:
            with self.subTest(extra=extra):
                self.assertEqual(
                    self.refuse(EVIDENCE_CLASS, "model,effort", *extra), expected
                )

    def test_the_operator_pair_and_the_alternative_are_one_choice(self) -> None:
        with self.assertRaises(SystemExit) as usage, redirect_stderr(io.StringIO()):
            self.claude(
                EVIDENCE_CLASS,
                "model",
                "--alternative",
                "--operator-pair",
                "claude-opus-5-5:max",
                "--reason",
                "x",
            )
        self.assertEqual(usage.exception.code, 2)

    def test_other_runtimes_selectors_and_classes_refuse_by_name(self) -> None:
        contract = _live_contract()
        rows = ", ".join(
            repr(name)
            for name in (
                line.split("|")[1].strip()
                for line in contract.split("## Task-class routing policy", 1)[1]
                .split("\n## ", 1)[0]
                .splitlines()
                if line.startswith("| ")
                and not line.startswith(("| Task class |", "|---"))
            )
        )
        cases = (
            (
                (
                    "--task-class",
                    EVIDENCE_CLASS,
                    "--runtime",
                    "codex",
                    "--selectors",
                    "model",
                ),
                "RUNG_SELECTORS: a Codex launch pins its model and reasoning effort; "
                "pass --selectors model,effort",
            ),
            (
                (
                    "--task-class",
                    EVIDENCE_CLASS,
                    "--runtime",
                    "other",
                    "--selectors",
                    "model",
                ),
                "RUNG_RUNTIME: the advisory table has no column for runtime 'other'; "
                "Step 2 resolves it to the strongest available option and records the "
                "degradation",
            ),
            (
                (
                    "--task-class",
                    EVIDENCE_CLASS,
                    "--runtime",
                    "claude-code",
                    "--selectors",
                    "effort",
                ),
                "RUNG_SELECTORS: expected one of model, model,effort",
            ),
            (
                (
                    "--task-class",
                    "evidence",
                    "--runtime",
                    "claude-code",
                    "--selectors",
                    "model",
                ),
                "RUNG_CLASS_UNKNOWN: 'evidence' is not exactly one row of the task-class "
                f"routing policy; its rows are {rows}",
            ),
            (
                (
                    "--task-class",
                    "Task class",
                    "--runtime",
                    "claude-code",
                    "--selectors",
                    "model",
                ),
                "RUNG_CLASS_UNKNOWN: 'Task class' is not exactly one row of the "
                f"task-class routing policy; its rows are {rows}",
            ),
            (
                (
                    "--task-class",
                    "semantic review",
                    "--runtime",
                    "claude-code",
                    "--selectors",
                    "model",
                    "--alternative",
                    "--reason",
                    "x",
                ),
                "RUNG_ALTERNATIVE: standard/promoted lists no second combination to pick",
            ),
        )
        for arguments, expected in cases:
            with self.subTest(arguments=arguments):
                self.assertEqual(self.rung(*arguments), (1, "", expected + "\n"))

    def test_the_resolver_reads_the_table_it_is_handed(self) -> None:
        # Negative control: rewrite the economy cell on a copy of the contract and the
        # resolution moves with it, so the live answer above is read, not typed.
        contract = _live_contract()
        effortless, effortful = _claude_cell(contract, "economy").split(" or ")
        swapped = _with_claude_cell(contract, "economy", f"{effortful} or {effortless}")
        unmarked = _with_claude_cell(
            contract,
            "economy",
            f"{effortless.replace(' at `medium`', '')} — or {effortful}",
        )
        self.assertNotEqual(unmarked, contract)
        model, effort = _claude_combination(swapped, "economy")
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "runtime-execution.md"
            with patch.object(launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", copy):
                copy.write_text(swapped, encoding="utf-8")
                record = self.resolve(EVIDENCE_CLASS, "model,effort")
                self.assertEqual(
                    (record["resolved"], record["arguments"]),
                    (
                        {"model": model, "effort": effort},
                        {"model": model, "effort": effort},
                    ),
                )
                copy.write_text(unmarked, encoding="utf-8")
                self.assertEqual(
                    self.refuse(EVIDENCE_CLASS, "model"),
                    "RUNG_UNPARSEABLE: the economy/default combination names neither "
                    "an effort nor 'no `effort` parameter'",
                )
                copy.write_text(
                    contract.replace("## Advisory calibration", "## Advisory notes", 1),
                    encoding="utf-8",
                )
                self.assertEqual(
                    self.refuse(EVIDENCE_CLASS, "model"),
                    "RUNG_UNPARSEABLE: the runtime contract has no unique advisory "
                    "calibration section",
                )
            missing = Path(directory) / "absent.md"
            with patch.object(
                launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", missing
            ):
                self.assertEqual(
                    self.refuse(EVIDENCE_CLASS, "model"),
                    f"RUNG_UNPARSEABLE: [Errno 2] No such file or directory: {str(missing)!r}",
                )
        # The card-wave projection reads the same mark: without it the economy arm
        # is unreadable, so the tier resolves to no pair instead of a guessed one.
        self.assertEqual(
            (
                wave_driver.advisory_claude_routes(contract)["economy"],
                wave_driver.advisory_claude_routes(unmarked)["economy"],
            ),
            ((_claude_combination(contract, "economy"),), ()),
        )

    def test_an_unreadable_routing_row_refuses_instead_of_guessing(self) -> None:
        contract = _live_contract()
        evidence = _routing_cell(contract, EVIDENCE_CLASS)
        standard = _claude_cell(contract, "standard")
        cases = (
            (
                contract.replace("## Task-class routing policy", "## Task classes", 1),
                EVIDENCE_CLASS,
                "RUNG_UNPARSEABLE: the runtime contract has no unique task-class "
                "routing policy section",
            ),
            (
                contract.replace(evidence, evidence.replace("`", ""), 1),
                EVIDENCE_CLASS,
                f"RUNG_UNPARSEABLE: the routing row {EVIDENCE_CLASS!r} names no "
                "backticked route and authority",
            ),
            (
                contract.replace(
                    evidence, evidence.replace("`economy`", "`Economy!`"), 1
                ),
                EVIDENCE_CLASS,
                f"RUNG_UNPARSEABLE: the routing row {EVIDENCE_CLASS!r} names no tier in "
                "`Economy!`",
            ),
            (
                _with_claude_cell(contract, "standard", standard.split(" → ")[0]),
                "semantic review",
                "RUNG_UNPARSEABLE: the advisory Claude column names no 'promoted' rung "
                "for tier 'standard'",
            ),
        )
        for mutated, task_class, expected in cases:
            with self.subTest(expected=expected):
                self.assertNotEqual(mutated, contract)
                with self.assertRaises(ValueError) as refusal:
                    launch_preconditions.resolve_cardless_rung(
                        mutated,
                        task_class=task_class,
                        runtime="claude-code",
                        selectors="model,effort",
                    )
                self.assertEqual(str(refusal.exception), expected)

    def test_the_shared_column_parser_reads_every_arm_shape_and_names_faults(
        self,
    ) -> None:
        table = (
            "## Advisory calibration\n\n"
            "| Tier | Claude family | Other family |\n"
            "|---|---|---|\n"
            "| `high` | Opus 5.5 at `max` (`x`) or Fable 5 at `xhigh`/`high` | a |\n"
            "| `standard` | Sonnet 5 at `xhigh` → Opus 5.5 at `xhigh` | b |\n"
            "| `economy` | Haiku 4.5 ($1/$5) — **no `effort` parameter; sending one "
            "errors** — or Sonnet 5 at `low` | c |\n"
            "| `short` |\n"
            "| `blank` | to be measured | d |\n"
        )
        arm = launch_preconditions.ClaudeArm
        self.assertEqual(
            launch_preconditions.advisory_claude_column(table),
            {
                "high": (
                    (
                        arm("claude-opus-5-5", ("max",)),
                        arm("claude-fable-5", ("xhigh", "high")),
                    ),
                ),
                "standard": (
                    (arm("claude-sonnet-5", ("xhigh",)),),
                    (arm("claude-opus-5-5", ("xhigh",)),),
                ),
                "economy": (
                    (arm("claude-haiku-4-5", ()), arm("claude-sonnet-5", ("low",))),
                ),
                "blank": ((None,),),
            },
        )
        # The card-wave projection keeps first-listed arms, an effortless one with
        # no effort half, and stops at an arm its grammar cannot read.
        self.assertEqual(
            wave_driver.advisory_claude_routes(table),
            {
                "high": (("claude-opus-5-5", "max"),),
                "standard": (
                    ("claude-sonnet-5", "xhigh"),
                    ("claude-opus-5-5", "xhigh"),
                ),
                "economy": (("claude-haiku-4-5", None),),
                "blank": (),
            },
        )
        header = "| Tier | Claude family | Other family |\n|---|---|---|\n"
        faults = (
            (
                table.replace("## Advisory calibration", "## Advisory notes"),
                "the runtime contract has no unique advisory calibration section",
            ),
            (
                table.replace("| Tier |", "| Rung |"),
                "the advisory table has no unique Tier header",
            ),
            (
                table.replace("Claude family", "Other models"),
                "the advisory table has no unique Claude family column",
            ),
            (
                table + "| `high` | Opus 5.5 at `max` | e |\n",
                "the advisory table names tier 'high' twice",
            ),
            (
                "## Advisory calibration\n\n" + header,
                "the advisory table has no tier rows",
            ),
        )
        for text, expected in faults:
            with self.subTest(expected=expected):
                with self.assertRaises(
                    launch_preconditions.AdvisoryTableError
                ) as fault:
                    launch_preconditions.advisory_claude_column(text)
                self.assertEqual(str(fault.exception), expected)
                with self.assertRaises(wave_driver.WaveDriverError) as card:
                    wave_driver.advisory_claude_routes(text)
                self.assertEqual(
                    str(card.exception), f"WAVE_DRIVER_TIER: {expected}; {next_step()}"
                )

    def test_a_rung_outside_the_plan_tier_words_is_never_ranked(self) -> None:
        contract = (
            "## Task-class routing policy\n\n"
            "| Task class | Minimum route, authority, capability |\n"
            "|---|---|\n"
            "| helper | `turbo`, `evidence-only`; fixture. |\n\n"
            "## Advisory calibration\n\n"
            "| Tier | Claude family |\n"
            "|---|---|\n"
            "| `turbo` | Sonnet 5 at `low` |\n"
        )
        with self.assertRaises(ValueError) as refusal:
            launch_preconditions.resolve_cardless_rung(
                contract,
                task_class="helper",
                runtime="claude-code",
                selectors="model",
                session_effort="low",
            )
        # The routing row itself is refused before any rung could be ranked.
        self.assertEqual(
            str(refusal.exception),
            "RUNG_UNPARSEABLE: the routing row 'helper' names no tier in `turbo`",
        )

    def test_the_card_wave_projection_carries_every_first_arm(self) -> None:
        contract = _live_contract()
        self.assertEqual(
            wave_driver.advisory_claude_routes(contract),
            {
                "high": (
                    _claude_combination(contract, "high"),
                    _claude_combination(contract, "high", 1),
                ),
                "standard": (
                    _claude_combination(contract, "standard", 0),
                    _claude_combination(contract, "standard", 1),
                ),
                # Project the first economy arm.
                "economy": (_claude_combination(contract, "economy"),),
            },
        )
        self.assertEqual(
            _claude_combination(contract, "economy"),
            wave_driver.resolve_launch_pair("economy", "default", toolkit=ROOT),
        )
        self.assertEqual(_claude_combination(contract, "economy")[1], "medium")
        with self.assertRaises(wave_driver.WaveDriverError) as missing:
            wave_driver.advisory_claude_routes(
                contract.replace("## Advisory calibration", "## Advisory notes", 1)
            )
        self.assertEqual(
            str(missing.exception),
            "WAVE_DRIVER_TIER: the runtime contract has no unique advisory "
            f"calibration section; {next_step()}",
        )

    def test_the_live_standard_rungs_launch_sonnet_high_then_opus_high(self) -> None:
        self.assertEqual(
            wave_driver.resolve_launch_pair("standard", "default", toolkit=ROOT),
            ("claude-sonnet-5-5", "high"),
        )
        self.assertEqual(
            wave_driver.resolve_launch_pair("standard", "promoted", toolkit=ROOT),
            ("claude-opus-5-5", "high"),
        )

    def test_the_shipped_entry_point_resolves_and_writes_no_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(TOOL_PATH),
                    "rung",
                    "--task-class",
                    EVIDENCE_CLASS,
                    "--runtime",
                    "claude-code",
                    "--selectors",
                    "model,effort",
                    "--catalogue",
                    str(self.model_catalogue),
                ],
                cwd=directory,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            self.assertEqual(sorted(os.listdir(directory)), [])
        record = json.loads(result.stdout)
        self.assertEqual(
            (record["schema"], record["arguments"]),
            (
                "cardless-rung-v1",
                {
                    "model": _claude_combination(_live_contract(), "economy")[0],
                    "effort": "medium",
                },
            ),
        )


def launch_fixture(directory: Path, reasoning: str = "high") -> tuple[Path, Path]:
    """No account access: a standalone fixture only reports version or argv."""
    from tools import inner_redispatch

    binary = directory / "packages/standalone/current/bin/codex"
    binary.parent.mkdir(parents=True)
    binary.write_text(
        f"#!{sys.executable}\nimport json,sys\n"
        "print('codex-cli 0.153.4' if sys.argv[1:] == ['--version'] else json.dumps(sys.argv))\n"
    )
    binary.chmod(0o755)
    guide = directory / "guide.md"
    guide.write_text(
        "**Start profile:** default\n\n### IMPL-3: Fixture writer\n\n#### Scope\n- Files: `a.py`\n\n## Execution plan\n\n"
        "### Guide execution wave 1 (sequential)\n"
        "- **Agent 1 — Workstream B: fixture** — IMPL-3 — files: `a.py` — complexity: L — "
        f"reasoning: {reasoning}\n"
    )
    budget = {
        "record": "execution.md",
        "feedback": "initial",
        "kind": "planned",
        "cycle": 0,
        "dispatch": "fixture-batch-1",
    }
    _init_repo(directory)
    (directory / "execution.md").write_text("# Execution\n\nSource guide: `guide.md`\n")
    _git(directory, "add", "guide.md", "execution.md")
    _git(directory, "commit", "-q", "-m", "fixture execution plan")
    # The wave base is the reservation commit, which every writer starts from.
    base = inner_redispatch.admit(
        root=directory, guide=guide, wave=1, agents=["Agent 1"], request=budget
    )["commit"]
    brief = directory / "writer-brief.txt"
    agent = wave_driver.read_wave_agents(guide.read_text(), 1)[0]
    brief.write_text(
        wave_driver.render_brief(
            guide_path=guide.resolve(),
            guide=guide.read_text(),
            wave=1,
            base=base,
            agent=agent,
            prefix=context_packet.full_worker_prefix().decode(),
            brief=brief,
        )
    )
    catalogue = directory / "models.json"
    catalogue.write_text(json.dumps(model_catalogue_fixture()))
    context = directory / "context.json"
    context.write_text(
        json.dumps(
            {
                "agent": "Agent 1",
                "writer_dispatch": wave_driver.writer_dispatch(agent, brief, base),
                "execution_budget": budget,
                "guide": str(guide),
                "wave": 1,
                "record": "native.jsonl",
                "catalogue": str(catalogue),
                "calls": str(directory / "calls.json"),
                "output": str(directory / "tier-resolution.json"),
            }
        )
    )
    return binary.resolve(), context


def probe_launch_fixture(directory: Path) -> tuple[Path, Path]:
    """The guide-less probe context: no guide, no wave, no pre-named inventory.

    `launch_fixture`'s context is a guide wave's. This one is what a question or a
    read-only listing launches with, and the difference is the whole of IMPL-3: it
    names the probe class instead of a guide, so there is no wave to declare against
    and no inventory path typed in advance for the recorder to open.
    """
    binary, context = launch_fixture(directory, reasoning="economy")
    metadata = json.loads(context.read_text())
    context.write_text(
        json.dumps(
            {
                "task_class": launch_preconditions.PROBE_TASK_CLASS,
                "record": metadata["record"],
                "catalogue": metadata["catalogue"],
            }
        )
    )
    return binary, context


def verifier_launch_fixture(
    directory: Path,
    *,
    orchestrator_runtime: str = "codex",
    execution_runtime: str = "codex",
    committed_guide: str = "docs/impl-guides/guide.md",
) -> tuple[Path, Path]:
    """A guide-less protected context with distinct host/execution identities.

    `committed_guide` is where the guide is committed; the protected source tuple
    always names its canonical identity, as `launch-verify` writes it.
    """

    binary, context = launch_fixture(directory, reasoning="high")
    metadata = json.loads(context.read_text())
    target = directory / "protected-target"
    target.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=target, check=True)
    subprocess.run(
        ["git", "config", "user.email", "protected@example.invalid"],
        cwd=target,
        check=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "Protected Fixture"],
        cwd=target,
        check=True,
    )
    sources = ("docs/impl-guides/guide.md", "implementation-report.md")
    for source in (committed_guide, sources[1]):
        (target / source).parent.mkdir(parents=True, exist_ok=True)
        (target / source).write_text(f"# {source}\n", encoding="utf-8")
    subprocess.run(
        ["git", "add", "--", committed_guide, sources[1]], cwd=target, check=True
    )
    subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture"],
        cwd=target,
        check=True,
    )
    expected_base = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=target,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    (target / "implementation-report.md").write_text(
        (
            "# Implementation Report\n\n"
            "**Source:** `docs/impl-guides/guide.md`, `none`\n\n"
            "## Summary\n"
            "- **Source guide:** `docs/impl-guides/guide.md`\n"
            "- **Previous verification-chain head:** `none`\n\n"
            "## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-1` | implemented | fixture reading |\n\n"
            "## Handoff\n"
            "- Source: `docs/impl-guides/guide.md`\n"
        ).replace("docs/impl-guides/guide.md", committed_guide),
        encoding="utf-8",
    )
    subprocess.run(
        ["git", "add", "--", "implementation-report.md"], cwd=target, check=True
    )
    subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "implementation"],
        cwd=target,
        check=True,
    )
    admitted = head_sha(target)
    native = directory / "implementation-native.jsonl"
    native.write_text(
        "\n".join(
            json.dumps(row)
            for row in (
                {
                    "type": "session_meta",
                    "timestamp": "2026-09-20T10:00:00Z",
                    "payload": {"session_id": "fixture:writer"},
                },
                {"type": "event_msg", "payload": {"type": "task_complete"}},
            )
        )
    )
    capture = round_evidence.capture(
        target, expected_base, agent="Agent 1", runtime="codex", record=native
    )
    collection = round_evidence.generate_round(
        target,
        FIXTURE_GUIDE.replace("code/", "implementation-report.md"),
        1,
        [capture],
        admitted,
    )
    readiness = directory / "before-verifier.json"
    readiness.write_text(
        json.dumps(
            {
                "admitted_head": admitted,
                "collection": collection,
                "required_readings": [],
            }
        )
    )
    expected_base = admitted
    protected_dispatch = {
        "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
        "root": str(target.resolve()),
        "toolkit_root": str(ROOT),
        "expected_base": expected_base,
        "source_paths": list(sources),
        "envelope": {
            "task_class": launch_preconditions.VERIFICATION_TASK_CLASS,
            "orchestrator_runtime": orchestrator_runtime,
        },
        "instruction": "Verify the fixture after protected admission.",
    }
    context.write_text(
        json.dumps(
            {
                "task_class": launch_preconditions.VERIFICATION_TASK_CLASS,
                "orchestrator_runtime": orchestrator_runtime,
                "execution_runtime": execution_runtime,
                "record": str(directory / "verifier-native.jsonl"),
                "catalogue": metadata["catalogue"],
                "calls": str(directory / "verifier-calls.json"),
                "protected_dispatch": protected_dispatch,
                "before_verifier": str(readiness),
            }
        )
    )
    payload, binding = context_packet.protected_payload(protected_dispatch)
    (directory / "verifier-prompt.txt").write_bytes(payload)
    (directory / "verifier-payload-binding.json").write_text(
        json.dumps(binding, sort_keys=True) + "\n", encoding="utf-8"
    )
    return binary, context


class CodexVersionProbeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.executable = Path("fixture-codex").resolve()
        self.command = [str(self.executable), "--version"]

    def test_one_expired_attempt_retries_with_a_wider_configurable_bound(
        self,
    ) -> None:
        with patch.object(
            launch_preconditions.subprocess,
            "run",
            side_effect=(
                subprocess.TimeoutExpired(self.command, 1.0),
                subprocess.CompletedProcess(self.command, 0, "codex-cli 9.9.9\n", ""),
            ),
        ) as run:
            self.assertEqual(
                launch_preconditions.installed_codex_version(
                    self.executable, probe_timeout=1.0
                ),
                "codex-cli 9.9.9",
            )

        self.assertEqual(run.call_count, 2)
        self.assertEqual(
            [call.kwargs["timeout"] for call in run.call_args_list], [1.0, 2.0]
        )

    def test_two_expired_attempts_are_still_a_named_failure(self) -> None:
        with (
            patch.object(
                launch_preconditions.subprocess,
                "run",
                side_effect=(
                    subprocess.TimeoutExpired(self.command, 1.0),
                    subprocess.TimeoutExpired(self.command, 2.0),
                ),
            ) as run,
            self.assertRaisesRegex(
                ValueError,
                "DELEGATED_MODEL_UNREACHABLE.*timed out after 2 attempts",
            ) as raised,
        ):
            launch_preconditions.installed_codex_version(
                self.executable, probe_timeout=1.0
            )

        self.assertEqual(run.call_count, 2)
        self.assertIsInstance(raised.exception.__cause__, subprocess.TimeoutExpired)

    def test_a_nonzero_probe_result_fails_without_retry(self) -> None:
        result = subprocess.CompletedProcess(self.command, 1, "", "unavailable")
        with (
            patch.object(
                launch_preconditions.subprocess, "run", return_value=result
            ) as run,
            self.assertRaisesRegex(ValueError, "DELEGATED_MODEL_UNREACHABLE"),
        ):
            launch_preconditions.installed_codex_version(
                self.executable, probe_timeout=1.0
            )
        run.assert_called_once()

    def test_a_nonpositive_configured_bound_is_refused_before_the_probe(self) -> None:
        with (
            patch.object(launch_preconditions.subprocess, "run") as run,
            self.assertRaisesRegex(ValueError, "probe timeout must be positive"),
        ):
            launch_preconditions.installed_codex_version(
                self.executable, probe_timeout=0.0
            )
        run.assert_not_called()


class ManagedCodexLauncherTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.binary, self.context = launch_fixture(self.directory)
        self.environment = patch.dict(
            os.environ,
            {
                "CODEX_HOME": str(self.directory),
                "PLUMBRULE_CODEX_BINARY": str(
                    self.directory / "packages/standalone/current/bin/codex"
                ),
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_launcher_and_preflight_resolve_the_same_executable(self) -> None:
        self.assertEqual(launch_preconditions.resolved_codex_path(), self.binary)
        self.assertEqual(
            launch_preconditions.installed_codex_version(), "codex-cli 0.153.4"
        )
        with patch.object(launch_preconditions.os, "execv") as execute:
            launch_preconditions.codex_launcher_main(["--version"])
        execute.assert_called_once_with(
            str(self.binary), [str(self.binary), "--version"]
        )

    def test_installed_bin_wrapper_on_path_never_recurses(self) -> None:
        install = self.directory / "installed"
        bin_dir = install / "bin"
        tools_dir = install / "tools"
        bin_dir.mkdir(parents=True)
        tools_dir.mkdir(parents=True)
        wrapper = bin_dir / "codex"
        wrapper.write_bytes((ROOT / "tools/codex").read_bytes())
        wrapper.chmod(0o755)
        (tools_dir / "__init__.py").write_bytes(
            (ROOT / "tools/__init__.py").read_bytes()
        )
        (tools_dir / "launch_preconditions.py").write_bytes(
            (ROOT / "tools/launch_preconditions.py").read_bytes()
        )
        env = {
            **os.environ,
            "PATH": os.pathsep.join(
                [
                    str(bin_dir),
                    str(self.binary.parent),
                    str(Path(sys.executable).parent),
                    "/usr/bin",
                    "/bin",
                ]
            ),
        }
        env.pop(launch_preconditions.CODEX_BINARY_ENVIRONMENT, None)
        result = subprocess.run(
            [str(wrapper), "--version"],
            capture_output=True,
            text=True,
            env=env,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "codex-cli 0.153.4")

    def test_launcher_refuses_recursive_version_probe(self) -> None:
        with (
            patch.dict(os.environ, {launch_preconditions._CODEX_PROBE_ENV: "1"}),
            patch("sys.stderr", new=io.StringIO()) as stderr,
        ):
            self.assertEqual(launch_preconditions.codex_launcher_main(["--version"]), 1)
        self.assertIn("CODEX_LAUNCHER_RECURSION", stderr.getvalue())

    def test_home_default_and_codex_home_override(self) -> None:
        with (
            patch.dict(os.environ, {"CODEX_HOME": ""}),
            patch.object(Path, "home", return_value=self.directory),
        ):
            self.assertEqual(
                launch_preconditions.codex_home(), (self.directory / ".codex").resolve()
            )
        self.assertEqual(launch_preconditions.codex_home(), self.directory.resolve())

    def test_absent_explicit_install_refuses_without_path_fallback(self) -> None:
        self.binary.unlink()
        result = subprocess.run(
            [str(ROOT / "tools/codex"), "--version"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn(
            f"CODEX_RUNTIME_UNAVAILABLE: configured binary absent: {self.binary}",
            result.stderr,
        )

    def test_a_multi_agent_launch_is_refused_by_name(self) -> None:
        base = [
            "exec",
            "--model",
            "gpt-6.1-sol",
            "--sandbox",
            "read-only",
            "-c",
            "model_reasoning_effort=ultra",
        ]
        for feature in (
            ["--enable", "multi_agent"],
            ["-c", "features.multi_agent=true"],
        ):
            with self.subTest(feature=feature):
                result = subprocess.run(
                    [
                        str(ROOT / "tools/codex"),
                        *base,
                        *feature,
                        "fixture prompt",
                        "--launch-context",
                        str(self.context),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn("DELEGATED_CHILDREN_UNREADABLE", result.stderr)
                self.assertIn("multi_agent", result.stderr)
        self.assertFalse((self.directory / "calls.json").exists())
        self.assertFalse((self.directory / "tier-resolution.json").exists())

    def test_a_probe_launch_completes_its_pair_from_the_live_catalogue(self) -> None:
        # OP-01: `--task-class probe` resolves the `economy` pair and pins the
        # read-only sandbox, so the argv the launcher dispatches and records carries
        # coordinates nobody typed.
        from tools import round_evidence

        directory = Path(tempfile.mkdtemp(dir=self.directory))
        binary, context = launch_fixture(directory, reasoning="economy")
        with patch.dict(
            os.environ,
            {
                "CODEX_HOME": str(directory),
                "PLUMBRULE_CODEX_BINARY": str(
                    directory / "packages/standalone/current/bin/codex"
                ),
            },
        ):
            result = subprocess.run(
                [
                    str(ROOT / "tools/codex"),
                    "exec",
                    "--cd",
                    ".",
                    "--task-class",
                    "probe",
                    "--launch-context",
                    str(context),
                    (directory / "writer-brief.txt").read_text(),
                ],
                capture_output=True,
                text=True,
                timeout=CODEX_LAUNCHER_TEST_TIMEOUT_SECONDS,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        executed = json.loads(result.stdout)
        # The resolved selectors follow the `exec` verb, never the prompt positional.
        self.assertEqual(
            executed,
            [
                str(binary),
                "exec",
                "--model",
                "gpt-6.1-terra",
                "--sandbox",
                "read-only",
                "-c",
                "model_reasoning_effort=low",
                "--cd",
                ".",
                (directory / "writer-brief.txt").read_text(),
            ],
        )
        call = round_evidence.read_calls(directory / "calls.json")[0]
        self.assertEqual(call["argv"], executed)
        self.assertEqual(round_evidence.launch_pair(call), ("gpt-6.1-terra", "low"))
        declaration = json.loads((directory / "tier-resolution.json").read_text())
        self.assertEqual(
            declaration["agents"][0]["resolution_reason"],
            "resolved: gpt-6.1-terra/low from economy/default",
        )

    def test_a_probe_launch_refuses_a_typed_model_that_disagrees(self) -> None:
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = launch_fixture(directory, reasoning="economy")
        with patch.dict(
            os.environ,
            {
                "CODEX_HOME": str(directory),
                "PLUMBRULE_CODEX_BINARY": str(
                    directory / "packages/standalone/current/bin/codex"
                ),
            },
        ):
            result = subprocess.run(
                [
                    str(ROOT / "tools/codex"),
                    "exec",
                    "--cd",
                    ".",
                    "--model",
                    "gpt-5.4-mini",
                    "--task-class",
                    "probe",
                    "--launch-context",
                    str(context),
                    (directory / "writer-brief.txt").read_text(),
                ],
                capture_output=True,
                text=True,
                timeout=15,
            )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.strip(),
            "delegated launch blocked: DELEGATED_PAIR_DISAGREES: probe pins "
            "gpt-5.4-mini/low against resolved gpt-6.1-terra/low",
        )
        self.assertFalse((directory / "calls.json").exists())

    def probe_exec(
        self, directory: Path, context: Path
    ) -> subprocess.CompletedProcess[str]:
        with patch.dict(
            os.environ,
            {
                "CODEX_HOME": str(directory),
                "PLUMBRULE_CODEX_BINARY": str(
                    directory / "packages/standalone/current/bin/codex"
                ),
            },
        ):
            return subprocess.run(
                [
                    str(ROOT / "tools/codex"),
                    "exec",
                    "--cd",
                    ".",
                    "--task-class",
                    "probe",
                    "--launch-context",
                    str(context),
                    (directory / "writer-brief.txt").read_text(),
                ],
                capture_output=True,
                text=True,
                timeout=CODEX_LAUNCHER_TEST_TIMEOUT_SECONDS,
            )

    def test_a_guide_less_probe_context_records_a_probe_and_declares_no_wave(
        self,
    ) -> None:
        # IMPL-3 (…-0836) / OP-03, the third attempt at this subject. `record_launch`
        # indexed `metadata["calls"]` and `metadata["guide"]` and then declared against
        # a wave's agent lines, so a question with no guide behind it was refused three
        # times before the binary ran. It now allocates its own inventory beside the
        # context, records the call as a probe, and declares nothing.
        from tools import round_evidence

        directory = Path(tempfile.mkdtemp(dir=self.directory))
        binary, context = probe_launch_fixture(directory)
        result = self.probe_exec(directory, context)
        self.assertEqual(result.returncode, 0, result.stderr)
        executed = json.loads(result.stdout)
        self.assertEqual(executed[0], str(binary))
        inventories = sorted(directory.glob("launch-calls-*.json"))
        self.assertEqual(len(inventories), 1)
        call = round_evidence.read_calls(inventories[0])[0]
        self.assertEqual(call["argv"], executed)
        self.assertEqual(call["provenance"], launch_preconditions.PROBE_TASK_CLASS)
        self.assertEqual((call["model"], call["effort"]), ("gpt-6.1-terra", "low"))
        self.assertEqual(call["calls"], str(inventories[0]))
        self.assertEqual(round_evidence.launch_pair(call), ("gpt-6.1-terra", "low"))
        self.assertFalse((directory / "tier-resolution.json").exists())

    def test_a_same_host_verifier_records_no_worker_declaration(self) -> None:
        from tools import round_evidence

        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = verifier_launch_fixture(directory)
        command = [
            sys.executable,
            str(ROOT / "tools/codex_thread.py"),
            "--model",
            "gpt-6.1-sol",
            "--effort",
            "ultra",
        ]
        with patch.dict(
            os.environ,
            {
                "CODEX_HOME": str(directory),
                "PLUMBRULE_CODEX_BINARY": str(
                    directory / "packages/standalone/current/bin/codex"
                ),
            },
        ):
            launch_preconditions.record_launch(
                context,
                command,
                route="app-server",
                task_class=launch_preconditions.VERIFICATION_TASK_CLASS,
                orchestrator_runtime="codex",
            )
        calls = round_evidence.read_calls(directory / "verifier-calls.json")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["provenance"], "verification")
        self.assertEqual(calls[0]["orchestrator_runtime"], "codex")
        self.assertEqual(calls[0]["execution_runtime"], "codex")
        self.assertEqual(set(calls[0]).intersection({"agent"}), set())
        self.assertFalse((directory / "tier-resolution.json").exists())

    def test_report_readiness_keeps_other_protected_routes_and_binds_current_head(
        self,
    ) -> None:
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = verifier_launch_fixture(directory)
        metadata = json.loads(context.read_text())
        launch_preconditions.assert_verifier_readiness(metadata)
        readiness = Path(metadata["before_verifier"])
        ready = json.loads(readiness.read_text())
        ready["admitted_head"] = "0" * 40
        readiness.write_text(json.dumps(ready))
        with self.assertRaisesRegex(ValueError, "readiness head differs"):
            launch_preconditions.assert_verifier_readiness(metadata)
        metadata.pop("before_verifier")
        metadata["protected_dispatch"]["source_paths"] = ["docs/impl-guides/guide.md"]
        launch_preconditions.assert_verifier_readiness(metadata)

    def test_report_readiness_reads_a_canonical_tuple_under_docs_plumbrule(
        self,
    ) -> None:
        # asystent-2 on 16.8.0: launch-verify binds canonical `docs/impl-guides/…`
        # identities, while the repository commits its artifacts under
        # `docs/plumbrule/`, so `git show base:path` refused at `preflight`.
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = verifier_launch_fixture(
            directory, committed_guide="docs/plumbrule/impl-guides/guide.md"
        )
        metadata = json.loads(context.read_text())
        self.assertEqual(
            ["docs/impl-guides/guide.md", "implementation-report.md"],
            metadata["protected_dispatch"]["source_paths"],
        )
        launch_preconditions.assert_verifier_readiness(metadata)

    def test_protected_report_readiness_binds_card_guide_to_source_and_dispatch(
        self,
    ) -> None:
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = verifier_launch_fixture(directory)
        metadata = json.loads(context.read_text())
        metadata["protected_dispatch"]["source_paths"] = ["implementation-report.md"]
        with self.assertRaisesRegex(
            ValueError, "Source guide is absent from protected source tuple"
        ):
            launch_preconditions.assert_verifier_readiness(metadata)
        metadata = json.loads(context.read_text())
        root = Path(metadata["protected_dispatch"]["root"])
        original = (root / "implementation-report.md").read_text()
        for before, after, diagnostic in (
            ("**Source:**", "**Unbound source:**", "standalone Source tuple"),
            (
                "docs/impl-guides/guide.md#IMPL-1",
                "docs/impl-guides/foreign.md#IMPL-1",
                "another implementation guide",
            ),
        ):
            with self.subTest(diagnostic=diagnostic):
                head = _commit(
                    root, "implementation-report.md", original.replace(before, after)
                )
                metadata["protected_dispatch"]["expected_base"] = head
                with self.assertRaisesRegex(ValueError, diagnostic):
                    launch_preconditions.assert_verifier_readiness(metadata)

    def test_a_cross_host_verifier_refuses_before_recording_a_call(self) -> None:
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = verifier_launch_fixture(directory, orchestrator_runtime="claude")
        with (
            patch.dict(
                os.environ,
                {
                    "CODEX_HOME": str(directory),
                    "PLUMBRULE_CODEX_BINARY": str(
                        directory / "packages/standalone/current/bin/codex"
                    ),
                },
            ),
            self.assertRaisesRegex(
                round_evidence.RoundEvidenceError,
                "CAPABILITY_NOT_DELEGABLE.*execution runtime 'codex'.*'claude'",
            ),
        ):
            launch_preconditions.record_launch(
                context,
                [
                    sys.executable,
                    str(ROOT / "tools/codex_thread.py"),
                    "--model",
                    "gpt-6.1-sol",
                    "--effort",
                    "ultra",
                ],
                route="app-server",
                task_class=launch_preconditions.VERIFICATION_TASK_CLASS,
                orchestrator_runtime="claude",
            )
        self.assertFalse((directory / "verifier-calls.json").exists())
        self.assertFalse((directory / "verifier-native.jsonl").exists())

    def test_a_guide_context_naming_the_probe_class_still_declares_its_wave(
        self,
    ) -> None:
        # The guide, never the task class, decides whether `declare` runs: a context
        # that names both keeps the wave path it had before this card.
        from tools import round_evidence

        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = launch_fixture(directory, reasoning="economy")
        metadata = json.loads(context.read_text())
        metadata["task_class"] = launch_preconditions.PROBE_TASK_CLASS
        context.write_text(json.dumps(metadata))
        result = self.probe_exec(directory, context)
        self.assertEqual(result.returncode, 0, result.stderr)
        call = round_evidence.read_calls(directory / "calls.json")[0]
        self.assertNotIn("provenance", call)
        self.assertEqual(sorted(directory.glob("launch-calls-*.json")), [])
        declaration = json.loads((directory / "tier-resolution.json").read_text())
        self.assertEqual(
            declaration["agents"][0]["resolution_reason"],
            "resolved: gpt-6.1-terra/low from economy/default",
        )

    def test_a_context_with_neither_guide_nor_probe_class_is_still_refused(
        self,
    ) -> None:
        # Only the probe class buys the guide-less branch; a context that simply lost
        # its guide refuses under the same name it always did, before any file is made.
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = launch_fixture(directory, reasoning="economy")
        metadata = json.loads(context.read_text())
        del metadata["guide"]
        context.write_text(json.dumps(metadata))
        result = self.probe_exec(directory, context)
        self.assertEqual(result.returncode, 1)
        self.assertIn("guide", result.stderr)
        self.assertFalse((directory / "calls.json").exists())
        self.assertEqual(sorted(directory.glob("launch-calls-*.json")), [])

    def test_a_named_inventory_that_already_exists_still_refuses_the_launch(
        self,
    ) -> None:
        # The allocation is only for a context that names no inventory; a named path
        # keeps its exclusive mode, so a pre-created file refuses rather than being
        # overwritten by the launch that would have declared against it.
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        _, context = launch_fixture(directory, reasoning="economy")
        (directory / "calls.json").write_text("[]")
        result = self.probe_exec(directory, context)
        self.assertEqual(result.returncode, 1)
        self.assertIn("File exists", result.stderr)
        self.assertEqual((directory / "calls.json").read_text(), "[]")

    def test_multi_agent_argv_reader_accepts_only_feature_positions(self) -> None:
        for argv in (
            ["exec", "--enable", "multi_agent", "prompt"],
            ["exec", "--enable=multi_agent", "prompt"],
            ["exec", "-c", "features.multi_agent = true", "prompt"],
            ["exec", "--config=features.multi_agent=true", "prompt"],
        ):
            with self.subTest(argv=argv):
                self.assertTrue(
                    launch_preconditions.delegated_multi_agent_enabled(argv)
                )
        self.assertFalse(
            launch_preconditions.delegated_multi_agent_enabled(
                ["exec", "prompt mentions --enable multi_agent"]
            )
        )

    def test_exec_records_exact_dispatched_argv_and_declares_before_dispatch(
        self,
    ) -> None:
        self.exec_records()

    def test_exec_preserves_and_revalidates_cycle_executor_context(self) -> None:
        self.exec_records(executor_act=True)

    def exec_records(self, *, executor_act: bool = False) -> None:
        from tools import round_evidence

        invocation = "claude-code:0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d"
        if executor_act:
            register = self.directory / "docs/cycle-state/decisions.md"
            register.parent.mkdir(parents=True)
            register.write_text(
                "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| E-01 | {invocation} | codex | all | Explicit executor | Mateusz | approved |\n"
            )
            metadata = json.loads(self.context.read_text())
            metadata.update(
                executor_choice="docs/cycle-state/decisions.md#E-01",
                cycle_invocation=invocation,
                orchestrator_runtime="claude",
            )
            self.context.write_text(json.dumps(metadata))
        command = [
            "exec",
            "--cd",
            ".",
            "--model",
            "gpt-6.3-astra",
            "--sandbox",
            "workspace-write",
            "-c",
            "model_reasoning_effort=high",
            (self.directory / "writer-brief.txt").read_text(),
        ]
        result = subprocess.run(
            [
                str(ROOT / "tools/codex"),
                *command,
                "--launch-context",
                str(self.context),
            ],
            capture_output=True,
            text=True,
            timeout=CODEX_LAUNCHER_TEST_TIMEOUT_SECONDS,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        executed = json.loads(result.stdout)
        call = round_evidence.read_calls(self.directory / "calls.json")[0]
        self.assertEqual(executed, [str(self.binary), *command])
        self.assertEqual(call["argv"], executed)
        declaration = json.loads((self.directory / "tier-resolution.json").read_text())
        if executor_act:
            self.assertEqual(call["cycle_invocation"], invocation)
            self.assertEqual(
                declaration["agents"][0]["executor_choice"]["reference"],
                "docs/cycle-state/decisions.md#E-01",
            )
        self.assertEqual(declaration["agents"][0]["launcher"]["argv"], executed)
        self.assertEqual(
            declaration["agents"][0]["launcher"]["version"], "codex-cli 0.153.4"
        )
        self.assertEqual(
            declaration["agents"][0]["resolution_reason"],
            "resolved: gpt-6.3-astra/high from high/default",
        )
        # The exec route declares the same typed evidence the app-server route
        # does: `declare` owns it, whichever launcher called it. The prompt here is
        # the positional last argument, which is why a reader cannot bind an exec
        # rollout to this argv the way it binds an app-server `--prompt`.
        catalogue = Path(json.loads(self.context.read_text())["catalogue"])
        self.assertEqual(
            declaration["agents"][0]["calibration"],
            {
                "schema": launch_preconditions.CODEX_LAUNCH_CALIBRATION_SCHEMA,
                "tier": "high",
                "profile": "default",
                "model": "gpt-6.3-astra",
                "effort": "high",
                "contract_blob": launch_preconditions.git_blob_oid(
                    launch_preconditions.RUNTIME_EXECUTION_CONTRACT.read_bytes()
                ),
                "catalogue_sha256": hashlib.sha256(catalogue.read_bytes()).hexdigest(),
            },
        )

    def test_exec_consumes_and_records_a_degradation_reason_verbatim(self) -> None:
        from tools import round_evidence

        command = [
            "exec",
            "--cd",
            ".",
            "--model",
            "gpt-6-astra",
            "--sandbox",
            "workspace-write",
            "-c",
            "model_reasoning_effort=xhigh",
            (self.directory / "writer-brief.txt").read_text(),
        ]
        reason = "grant absent for sol"
        register = self.directory / "docs/cycle-state/decisions.md"
        register.parent.mkdir(parents=True)
        register.write_text(
            "| Decision | Guide | Cards | Roles | Model | Effort | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            "| D-01 | guide.md | IMPL-3 | implementation | gpt-6-astra | xhigh | grant absent for sol | Mateusz | approved |\n"
        )
        metadata = json.loads(self.context.read_text())
        metadata["routing_override"] = "docs/cycle-state/decisions.md#D-01"
        self.context.write_text(json.dumps(metadata))
        result = subprocess.run(
            [
                str(ROOT / "tools/codex"),
                *command,
                "--degradation-reason",
                reason,
                "--launch-context",
                str(self.context),
            ],
            capture_output=True,
            text=True,
            timeout=CODEX_LAUNCHER_TEST_TIMEOUT_SECONDS,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        executed = json.loads(result.stdout)
        self.assertEqual(executed, [str(self.binary), *command])
        call = round_evidence.read_calls(self.directory / "calls.json")[0]
        self.assertEqual(call["degradation_reason"], reason)
        self.assertEqual(call["routing_override"], "docs/cycle-state/decisions.md#D-01")
        declaration = json.loads((self.directory / "tier-resolution.json").read_text())
        self.assertEqual(
            declaration["agents"][0]["resolution_reason"], f"degraded: {reason}"
        )

    def test_thread_client_passes_the_degradation_reason_to_the_record(self) -> None:
        from tools import codex_thread

        log = self.directory / "thread.log"
        context = self.directory / "thread-context.json"
        # `record_launch` is patched; a context naming no guide retains no writer
        # record, so the client's own reading of it changes nothing here.
        context.write_text("{}")
        client = MagicMock()
        argv = [
            "--cd",
            ".",
            "--model",
            "gpt-6.1-sol",
            "--sandbox",
            "workspace-write",
            "--effort",
            "ultra",
            "--degradation-reason",
            "capacity limited",
            "--prompt",
            "work",
            "--log",
            str(log),
            "--launch-context",
            str(context),
        ]
        with (
            patch.object(codex_thread, "AppServer", return_value=client),
            patch.object(codex_thread, "control_socket", return_value=Path("socket")),
            patch.object(codex_thread, "record_launch") as record,
            patch.object(
                codex_thread,
                "run_thread",
                return_value=({"threadId": "one", "status": "completed"}, 0),
            ),
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(codex_thread.main(argv), 0)
        record.assert_called_once_with(
            context,
            [sys.executable, str(Path(codex_thread.__file__).resolve()), *argv],
            route="app-server",
            degradation_reason="capacity limited",
            task_class=None,
            orchestrator_runtime=None,
        )

    def test_thread_client_binds_both_multi_agent_argv_shapes(self) -> None:
        from tools import codex_thread

        # A guide-less context: `record_launch` is patched, so no writer record.
        (self.directory / "thread-context.json").write_text("{}")
        for index, feature in enumerate(
            (
                ["--enable", "multi_agent"],
                ["-c", "features.multi_agent=true"],
            )
        ):
            with self.subTest(feature=feature):
                argv = [
                    "--cd",
                    ".",
                    "--model",
                    "gpt-6.1-sol",
                    "--sandbox",
                    "workspace-write",
                    "--effort",
                    "ultra",
                    *feature,
                    "--prompt",
                    "work",
                    "--log",
                    str(self.directory / f"thread-{index}.log"),
                    "--launch-context",
                    str(self.directory / "thread-context.json"),
                ]
                client = MagicMock()
                with (
                    patch.object(codex_thread, "AppServer", return_value=client),
                    patch.object(
                        codex_thread, "control_socket", return_value=Path("socket")
                    ),
                    patch.object(codex_thread, "record_launch"),
                    patch.object(
                        codex_thread,
                        "run_thread",
                        return_value=(
                            {"threadId": "one", "status": "completed"},
                            0,
                        ),
                    ) as run_thread,
                    redirect_stdout(io.StringIO()),
                ):
                    self.assertEqual(codex_thread.main(argv), 0)
                self.assertTrue(run_thread.call_args.kwargs["multi_agent"])

    def test_missing_context_or_unpinned_pair_prevents_exec(self) -> None:
        for argv in (["exec"], ["exec", "--launch-context", str(self.context)]):
            with (
                patch.object(launch_preconditions.os, "execv") as execute,
                redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(launch_preconditions.codex_launcher_main(argv), 1)
                execute.assert_not_called()

    def test_declare_cli_refuses_unrecorded_or_changed_argv(self) -> None:
        from tools import round_evidence

        metadata = json.loads(self.context.read_text())
        command = [
            str(self.binary),
            "exec",
            "--model",
            "model-a",
            "-c",
            "model_reasoning_effort=high",
        ]
        base = {
            "agent": "Agent 1",
            "execution_budget": metadata["execution_budget"],
            "writer_dispatch": metadata["writer_dispatch"],
            "runtime": "codex",
            "record": "native.jsonl",
            "catalogue": metadata["catalogue"],
            "argv": command,
        }
        for recorded in (
            None,
            {
                "argv": command + ["changed"],
                "binary": str(self.binary),
                "version": "codex-cli 0.153.4",
                "route": "exec",
            },
        ):
            call = dict(base)
            if recorded is not None:
                call["launcher"] = recorded
            Path(metadata["calls"]).write_text(json.dumps([call]))
            err = io.StringIO()
            with redirect_stderr(err):
                self.assertEqual(
                    round_evidence.main(
                        [
                            "declare",
                            "--guide",
                            metadata["guide"],
                            "--wave",
                            "1",
                            "--calls",
                            metadata["calls"],
                            "--output",
                            metadata["output"],
                        ]
                    ),
                    1,
                )
            self.assertIn("launcher's own recorded argv", err.getvalue())
            self.assertFalse(Path(metadata["output"]).exists())

    def test_extensionless_launcher_is_in_both_python_gates(self) -> None:
        config = tomllib.loads((ROOT / "pyproject.toml").read_text())
        self.assertIn("tools/codex", config["tool"]["ruff"]["extend-include"])
        self.assertIn("tools/codex", config["tool"]["mypy"]["files"])


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"git {args} failed: {result.stderr}"
    return result


def _init_repo(repo: Path) -> None:
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "probe@example.com")
    _git(repo, "config", "user.name", "Probe")
    _git(repo, "config", "commit.gpgsign", "false")


def _commit(repo: Path, filename: str, content: str) -> str:
    (repo / filename).write_text(content, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", f"add {filename}")
    return head_sha(repo)


class OverlappingPathsTests(unittest.TestCase):
    """No literal count, no hardcoded agent name — the offending set is derived
    from whatever ownership dict the caller supplies."""

    def test_disjoint_ownership_finds_no_overlap(self) -> None:
        ownership = {"A": ["a.py", "b.py"], "B": ["c.py"], "C": []}
        self.assertEqual(overlapping_paths(ownership), {})

    def test_a_shared_path_is_reported_with_every_claiming_agent(self) -> None:
        ownership = {"A": ["shared.py", "a.py"], "B": ["shared.py"]}
        self.assertEqual(overlapping_paths(ownership), {"shared.py": ["A", "B"]})

    def test_a_path_claimed_by_three_agents_names_all_three(self) -> None:
        ownership = {"A": ["x"], "B": ["x"], "C": ["x", "y"]}
        self.assertEqual(overlapping_paths(ownership), {"x": ["A", "B", "C"]})

    def test_dropping_one_owner_from_a_shared_path_clears_the_overlap(self) -> None:
        """Non-vacuity: the overlap must actually track which agents claim a path,
        not just whether the path appears more than once in the raw structure."""
        ownership = {"A": ["shared.py"], "B": ["shared.py"]}
        self.assertNotEqual(overlapping_paths(ownership), {})
        narrowed = {"A": ["shared.py"], "B": []}
        self.assertEqual(overlapping_paths(narrowed), {})


class ParseOwnershipTests(unittest.TestCase):
    def test_one_group_per_agent(self) -> None:
        groups = [["A", "a.py", "b.py"], ["B", "c.py"]]
        self.assertEqual(
            parse_ownership(groups), {"A": ["a.py", "b.py"], "B": ["c.py"]}
        )

    def test_an_agent_with_no_paths_is_still_recorded(self) -> None:
        self.assertEqual(parse_ownership([["A"]]), {"A": []})

    def test_a_repeated_agent_accumulates_rather_than_overwrites(self) -> None:
        groups = [["A", "a.py"], ["A", "b.py"]]
        self.assertEqual(parse_ownership(groups), {"A": ["a.py", "b.py"]})

    def test_an_empty_group_list_yields_no_agents(self) -> None:
        self.assertEqual(parse_ownership([]), {})

    def test_an_empty_group_within_the_list_is_skipped_not_erroring(self) -> None:
        """Defensive: argparse's own `nargs="+"` never produces this shape from the
        CLI, but `parse_ownership` is called directly by tests too, so an empty
        group inside the list must not raise on the `agent, *paths = group`
        unpack."""
        self.assertEqual(parse_ownership([[], ["A", "x"]]), {"A": ["x"]})

    def test_ownership_union_is_global_and_exact(self) -> None:
        self.assertEqual(
            ownership_union({"A": ["a.py", "deleted.py"], "B": ["b.py"]}),
            {"a.py", "deleted.py", "b.py"},
        )

    def test_malformed_or_duplicate_owned_paths_are_rejected(self) -> None:
        errors = ownership_errors(
            {"bad owner": ["a.py", "a.py"], "A": ["../escape.py"]}
        )
        self.assertTrue(any("invalid owner" in error for error in errors))
        self.assertTrue(any("duplicate owned path" in error for error in errors))
        self.assertTrue(any("repository-relative" in error for error in errors))


class HeadResolutionTests(unittest.TestCase):
    """The read-only HEAD comparison, against real repositories built per test."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "repo"
        _init_repo(self.repo)

    def test_a_matching_head_needs_no_recovery(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        self.assertTrue(resolves_to_commit(self.repo, head))
        final_head, note = resolve_head(self.repo, head)
        self.assertEqual(final_head, head)
        self.assertIsNone(note)

    def test_a_well_formed_but_absent_sha_does_not_resolve(self) -> None:
        _commit(self.repo, "a.txt", "a")
        self.assertFalse(resolves_to_commit(self.repo, "0" * 40))

    def test_a_clean_ancestor_tree_reports_mismatch_without_writing(self) -> None:
        first = _commit(self.repo, "a.txt", "a")
        second = _commit(self.repo, "b.txt", "b")
        _git(self.repo, "checkout", "-q", first)
        self.assertEqual(head_sha(self.repo), first)
        before_tree = _git(self.repo, "write-tree").stdout
        before_status = _git(self.repo, "status", "--porcelain").stdout
        final_head, note = resolve_head(self.repo, second)
        self.assertEqual(final_head, first)
        self.assertIsNotNone(note)
        assert note is not None
        self.assertIn(first, note)
        self.assertIn(second, note)
        self.assertIn("base mismatch", note)
        self.assertEqual(head_sha(self.repo), first)
        self.assertEqual(_git(self.repo, "write-tree").stdout, before_tree)
        self.assertEqual(_git(self.repo, "status", "--porcelain").stdout, before_status)
        self.assertFalse((self.repo / ".git" / "ORIG_HEAD").exists())
        self.assertFalse((self.repo / "b.txt").exists())

    def test_a_dirty_ancestor_tree_does_not_auto_recover(self) -> None:
        first = _commit(self.repo, "a.txt", "a")
        second = _commit(self.repo, "b.txt", "b")
        _git(self.repo, "checkout", "-q", first)
        (self.repo / "a.txt").write_text("uncommitted edit", encoding="utf-8")
        self.assertFalse(is_clean(self.repo))
        final_head, note = resolve_head(self.repo, second)
        self.assertEqual(final_head, first)
        self.assertEqual(note, f"base mismatch: expected {second}, HEAD is {first}")
        self.assertEqual((self.repo / "a.txt").read_text(), "uncommitted edit")
        self.assertNotEqual(final_head, second)

    def test_a_divergent_tree_does_not_auto_recover(self) -> None:
        _commit(self.repo, "a.txt", "a")
        divergent_head = head_sha(self.repo)
        _git(self.repo, "checkout", "-q", "--orphan", "other")
        (self.repo / "c.txt").write_text("c", encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", "unrelated root")
        expected_base = head_sha(self.repo)
        self.assertFalse(is_ancestor(self.repo, expected_base, divergent_head))
        self.assertFalse(is_ancestor(self.repo, divergent_head, expected_base))
        final_head, note = resolve_head(self.repo, divergent_head)
        self.assertEqual(final_head, expected_base)
        self.assertIn("base mismatch", note or "")
        self.assertNotEqual(final_head, divergent_head)


class MainCliInProcessTests(unittest.TestCase):
    """`main()` called directly with an argv list — the in-process harness."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "repo"
        _init_repo(self.repo)

    def run_main(
        self, argv: list[str], *, excuse_admission: bool = True
    ) -> tuple[int, str, str]:
        if (
            excuse_admission
            and "--admission-collection" not in argv
            and "--skip" not in argv
        ):
            argv = [
                *argv,
                "--skip",
                "admission=fixture exercises another launch precondition",
            ]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_exits_zero_on_a_matching_head_and_disjoint_ownership(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        code, _, err = self.run_main(
            [
                "--expected-base",
                head,
                "--root",
                str(self.repo),
                "--owner",
                "A",
                "a.py",
                "--owner",
                "B",
                "b.py",
            ]
        )
        self.assertEqual(code, 0, err)
        self.assertIn("admission skipped", err)
        self.assertIn("fixture exercises another launch precondition", err)

    def test_missing_admission_refuses_even_when_every_other_precondition_passes(
        self,
    ) -> None:
        head = _commit(self.repo, "a.txt", "a")
        code, _, err = self.run_main(
            ["--expected-base", head, "--root", str(self.repo)],
            excuse_admission=False,
        )
        self.assertEqual(code, 1)
        self.assertIn("admission collection missing", err)
        self.assertIn("--skip admission=REASON", err)

    def test_skip_parser_rejects_empty_duplicate_and_unknown_declarations(self) -> None:
        cases = (
            ([""], "SKIP_DECLARATION_INVALID"),
            (["admission"], "SKIP_DECLARATION_INVALID"),
            (["admission="], "SKIP_DECLARATION_INVALID"),
            (["unknown=reason"], "SKIP_STEP_UNKNOWN"),
            (["admission=one", "admission=two"], "SKIP_STEP_DUPLICATE"),
        )
        for declarations, diagnostic in cases:
            with (
                self.subTest(declarations=declarations),
                self.assertRaisesRegex(ValueError, diagnostic),
            ):
                parse_skip_declarations(
                    declarations,
                    allowed_steps=(launch_preconditions.ADMISSION_STEP,),
                )

    def test_malformed_skip_refuses_before_reading_git_or_admission(self) -> None:
        with (
            patch.object(launch_preconditions, "resolves_to_commit") as resolves,
            patch.object(launch_preconditions, "admission_breaches") as admission,
        ):
            code, _, err = self.run_main(
                [
                    "--expected-base",
                    "0" * 40,
                    "--root",
                    str(self.repo),
                    "--skip",
                    "unknown=reason",
                ],
                excuse_admission=False,
            )
        self.assertEqual(code, 1)
        self.assertIn("SKIP_STEP_UNKNOWN", err)
        resolves.assert_not_called()
        admission.assert_not_called()

    def test_exits_nonzero_and_names_the_offending_path_on_overlap(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        code, _, err = self.run_main(
            [
                "--expected-base",
                head,
                "--root",
                str(self.repo),
                "--owner",
                "A",
                "shared.py",
                "--owner",
                "B",
                "shared.py",
            ]
        )
        self.assertEqual(code, 1)
        self.assertIn("ownership overlap", err)
        self.assertIn("shared.py", err)
        self.assertIn("A", err)
        self.assertIn("B", err)

    def test_exits_nonzero_and_names_both_shas_on_a_divergent_mismatch(self) -> None:
        expected_base = _commit(self.repo, "a.txt", "a")
        _git(self.repo, "checkout", "-q", "--orphan", "other")
        actual_head = _commit(self.repo, "b.txt", "b")
        self.assertTrue(resolves_to_commit(self.repo, expected_base))
        self.assertFalse(is_ancestor(self.repo, actual_head, expected_base))
        code, _, err = self.run_main(
            ["--expected-base", expected_base, "--root", str(self.repo)]
        )
        self.assertEqual(code, 1)
        self.assertIn("base mismatch", err)
        self.assertIn(expected_base, err)
        self.assertIn(actual_head, err)
        self.assertNotIn("does not resolve to a commit", err)

    def test_exits_nonzero_with_a_distinct_unresolvable_base_diagnostic(self) -> None:
        actual_head = _commit(self.repo, "a.txt", "a")
        absent_base = "0" * 40
        code, _, err = self.run_main(
            ["--expected-base", absent_base, "--root", str(self.repo)]
        )
        self.assertEqual(code, 1)
        self.assertIn("expected base does not resolve to a commit", err)
        self.assertIn(absent_base, err)
        self.assertNotIn("base mismatch", err)
        self.assertNotIn(actual_head, err)

    def test_an_ancestor_mismatch_refuses_without_moving_head(
        self,
    ) -> None:
        first = _commit(self.repo, "a.txt", "a")
        second = _commit(self.repo, "b.txt", "b")
        _git(self.repo, "checkout", "-q", first)
        code, _, err = self.run_main(
            ["--expected-base", second, "--root", str(self.repo)]
        )
        self.assertEqual(code, 1, err)
        self.assertIn("base mismatch", err)
        self.assertIn(first, err)
        self.assertIn(second, err)
        self.assertEqual(head_sha(self.repo), first)


class ShippedEntryPointSubprocessTests(unittest.TestCase):
    """Proves the entry point Claude Code will actually invoke runs as shipped —
    not only the functions it imports."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "repo"
        _init_repo(self.repo)

    def test_the_module_runs_as_a_real_subprocess_and_exits_zero(self) -> None:
        head = _commit(self.repo, "a.txt", "a")
        result = subprocess.run(
            [
                sys.executable,
                str(TOOL_PATH),
                "--expected-base",
                head,
                "--root",
                str(self.repo),
                "--skip",
                "admission=subprocess fixture has no preceding collection",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_module_runs_as_a_real_subprocess_and_rejects_an_unresolvable_base(
        self,
    ) -> None:
        _commit(self.repo, "a.txt", "a")
        bogus_base = "1" * 40
        result = subprocess.run(
            [
                sys.executable,
                str(TOOL_PATH),
                "--expected-base",
                bogus_base,
                "--root",
                str(self.repo),
                "--skip",
                "admission=subprocess fixture has no preceding collection",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("expected base does not resolve to a commit", result.stderr)
        self.assertNotIn("base mismatch", result.stderr)

    def test_the_module_runs_as_a_real_subprocess_and_names_a_divergent_mismatch(
        self,
    ) -> None:
        expected_base = _commit(self.repo, "a.txt", "a")
        _git(self.repo, "checkout", "-q", "--orphan", "other")
        actual_head = _commit(self.repo, "b.txt", "b")
        result = subprocess.run(
            [
                sys.executable,
                str(TOOL_PATH),
                "--expected-base",
                expected_base,
                "--root",
                str(self.repo),
                "--skip",
                "admission=subprocess fixture has no preceding collection",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("base mismatch", result.stderr)
        self.assertIn(expected_base, result.stderr)
        self.assertIn(actual_head, result.stderr)


FIXTURE_GUIDE = (
    "**Start profile:** default\n\n## Execution plan\n\n"
    "### Guide execution wave 1 (parallel)\n"
    "- **Agent 1 — Workstream X: fixture** — IMPL-1 — files: `code/` — "
    "complexity: M — reasoning: high\n"
)


class AdmissionFreshnessTests(unittest.TestCase):
    """The third precondition, against a real round: the collection this launch is
    admitted from still reaches the checkout's own HEAD.

    `OP-01`: `round_close.py report` renders and commits the round's report as one
    atomic step, so the probe an operator runs before rendering answers for a commit
    the render then replaces. Round 15 paid 380,061 tokens across two refused
    launches to learn that; this class is the same refusal, read before the launch.
    """

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the admission precondition drives real git")

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.directory = Path(self._tmp.name)
        self.repo = self.directory / "repo"
        _init_repo(self.repo)
        self.base = _commit(self.repo, "base.txt", "base\n")
        self.collection = self.directory / "collected.json"
        self.admitted = self._produce_one_round()

    def native(self, owner: str = "worker:A") -> Path:
        """One codex rollout naming a single terminal writer."""

        path = self.directory / f"{owner.replace(':', '-')}.jsonl"
        path.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": "2026-09-08T00:00:00Z",
                        "payload": {"session_id": owner},
                    },
                    {"type": "event_msg", "payload": {"type": "task_complete"}},
                )
            ),
            encoding="utf-8",
        )
        return path

    def _produce_one_round(self) -> str:
        """One writer's own commit plus the integrator's, collected as a round."""

        workspace = self.directory / "writer"
        _git(self.repo, "worktree", "add", "--detach", str(workspace), self.base)
        (workspace / "code").mkdir()
        (workspace / "code" / "a.py").write_text("# writer\n", encoding="utf-8")
        writer = round_evidence.capture(
            workspace,
            self.base,
            agent="Agent 1",
            runtime="codex",
            record=self.native(),
        )
        _git(workspace, "add", "--", "code")
        _git(workspace, "commit", "-qm", "verbatim writer output")
        produced = head_sha(workspace)
        _git(self.repo, "merge", "--ff-only", produced)
        admitted = _commit(self.repo, "code/a.py", "# integrator repair\n")
        integration = round_evidence.capture(
            self.repo,
            produced,
            integration_owner=round_close.INTEGRATION_CAPTURE_OWNER,
        )
        collected = round_evidence.generate_round(
            self.repo, FIXTURE_GUIDE, 1, [writer, integration], admitted
        )
        self.collection.write_text(json.dumps(collected), encoding="utf-8")
        return admitted

    def run_main(self, *extra: str) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(
                [
                    "--expected-base",
                    head_sha(self.repo),
                    "--root",
                    str(self.repo),
                    *extra,
                ]
            )
        return code, err.getvalue()

    def test_a_collection_that_still_reaches_head_admits_the_launch(self) -> None:
        self.assertEqual(head_sha(self.repo), self.admitted)
        code, err = self.run_main("--admission-collection", str(self.collection))
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")

    def test_the_admission_reader_treats_an_empty_collection_list_as_a_breach(
        self,
    ) -> None:
        self.assertEqual(
            launch_preconditions.admission_breaches(self.repo, []),
            [launch_preconditions.ADMISSION_MISSING],
        )

    def test_a_stale_admission_refuses_the_launch_naming_the_writer_union(self) -> None:
        """The round-15 shape exactly: the report is committed after the collection
        was taken, so the admitted diff carries one path more than the writer union.
        """

        _commit(self.repo, "report.md", "the round's own report\n")
        self.assertNotEqual(head_sha(self.repo), self.admitted)
        code, err = self.run_main("--admission-collection", str(self.collection))
        self.assertEqual(code, 1)
        self.assertIn("admission is stale", err)
        self.assertIn("writer union", err)
        self.assertNotIn("base mismatch", err)
        self.assertNotIn("ownership overlap", err)

    def test_an_unreadable_collection_refuses_rather_than_admitting_the_launch(
        self,
    ) -> None:
        absent = self.directory / "never-collected.json"
        code, err = self.run_main("--admission-collection", str(absent))
        self.assertEqual(code, 1)
        self.assertIn("admission is stale", err)
        self.assertIn(str(absent), err)

    def test_naming_no_collection_refuses_instead_of_silently_passing(self) -> None:
        code, err = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("admission collection missing", err)
        self.assertIn("--skip admission=REASON", err)

    def test_a_reasoned_admission_skip_is_accepted_and_reported(self) -> None:
        reason = "this launch is the first round and has no predecessor"
        code, err = self.run_main("--skip", f"admission={reason}")
        self.assertEqual(code, 0, err)
        self.assertIn("admission skipped", err)
        self.assertIn(reason, err)

    def test_a_skip_never_excuses_a_stale_supplied_collection(self) -> None:
        _commit(self.repo, "report.md", "the round's own report\n")
        reason = "operator believed admission was unnecessary"
        code, err = self.run_main(
            "--admission-collection",
            str(self.collection),
            "--skip",
            f"admission={reason}",
        )
        self.assertEqual(code, 1)
        self.assertIn("admission is stale", err)
        self.assertNotIn("admission skipped", err)
        self.assertNotIn(reason, err)


class RoundCloseCaptureOwnerTests(unittest.TestCase):
    """`OP-01`'s second half: a round takes more than one capture, and two captures
    sharing an owner are refused as `writer ... is admitted by more than one
    collection` only after the launch they block has been paid for. The wave's
    owner is therefore a threaded argument with one named default, never a literal
    typed at the capture call site — read here by AST off the shipped module, so
    re-hardcoding it reddens by name."""

    def module(self) -> ast.Module:
        return ast.parse(
            (ROOT / "tools" / "round_close.py").read_text(encoding="utf-8")
        )

    def test_the_wave_owner_is_named_once_and_only_as_the_shared_default(self) -> None:
        owner = round_close.INTEGRATION_CAPTURE_OWNER
        literals = [
            node
            for node in ast.walk(self.module())
            if isinstance(node, ast.Constant) and node.value == owner
        ]
        self.assertEqual(
            1,
            len(literals),
            f"{owner!r} belongs to INTEGRATION_CAPTURE_OWNER alone",
        )

    def test_the_capture_call_site_passes_the_argument_and_not_a_literal(self) -> None:
        integrate = next(
            node
            for node in ast.walk(self.module())
            if isinstance(node, ast.FunctionDef) and node.name == "integrate"
        )
        flags = [
            element
            for call in ast.walk(integrate)
            if isinstance(call, ast.List)
            for index, element in enumerate(call.elts)
            if index
            and isinstance(previous := call.elts[index - 1], ast.Constant)
            and previous.value == "--integration-owner"
        ]
        self.assertTrue(flags, "integrate takes at least one capture")
        for flag in flags:
            self.assertIsInstance(
                flag,
                ast.Name,
                "every capture owner is a name, never a literal",
            )
        self.assertEqual(
            1,
            [flag.id for flag in flags].count("capture_owner"),
            "the integration capture's owner reaches it as the parameter",
        )

    def test_the_wave_default_keeps_the_owner_the_wave_path_already_had(self) -> None:
        parser = round_close._parser()
        integrate = parser.parse_args(["integrate", "--base", "0" * 40])
        self.assertEqual(round_close.INTEGRATION_CAPTURE_OWNER, integrate.capture_owner)

    def report_arguments(self) -> list[str]:
        return [
            "report",
            "--guide",
            "guide.md",
            "--facts",
            "facts.json",
            "--output",
            "report.md",
            "--message-file",
            "message.txt",
            "--capture-base",
            "0" * 40,
            "--capture-output",
            "capture.json",
        ]

    def test_the_two_capture_sites_of_one_round_emit_distinct_owners(self) -> None:
        """The card's own third test: a round takes the wave's integration capture
        *and* the report's, one collection admits one receipt per owner, so the two
        defaults may never be the same string. Re-hardcoding either literal reddens
        here by name rather than at the launch the duplicate blocks."""
        parser = round_close._parser()
        wave = parser.parse_args(["integrate", "--base", "0" * 40]).capture_owner
        rendered = parser.parse_args(self.report_arguments()).capture_owner
        self.assertEqual(round_close.INTEGRATION_CAPTURE_OWNER, wave)
        self.assertEqual(round_close.REPORT_CAPTURE_OWNER, rendered)
        self.assertNotEqual(
            wave,
            rendered,
            "both round-close capture sites would mint one colliding owner",
        )

    def test_the_report_refuses_the_owner_the_wave_capture_already_holds(self) -> None:
        with self.assertRaises(round_close.RoundCloseError) as refusal:
            round_close._require_capture_owner(round_close.INTEGRATION_CAPTURE_OWNER)
        self.assertIn(round_close.INTEGRATION_CAPTURE_OWNER, str(refusal.exception))
        self.assertIn(round_close.REPORT_CAPTURE_OWNER, str(refusal.exception))
        self.assertEqual(
            round_close.REPORT_CAPTURE_OWNER,
            round_close._require_capture_owner(round_close.REPORT_CAPTURE_OWNER),
        )

    def test_an_empty_or_spaced_report_owner_is_refused_before_anything_is_written(
        self,
    ) -> None:
        for value in ("", " ", "orchestrator report", " orchestrator:report"):
            with (
                self.subTest(owner=value),
                self.assertRaises(round_close.RoundCloseError),
            ):
                round_close._require_capture_owner(value)

    def test_the_report_owner_reaches_the_gate_as_the_argument_it_was_given(
        self,
    ) -> None:
        """`report` cannot take its own capture — the dispatcher takes it inside the
        commit `--then-commit` makes — so the owner has to travel as a forwarded
        argument, and the run says so in its own result when the dispatcher does not
        yet register the flag."""
        report = next(
            node
            for node in ast.walk(self.module())
            if isinstance(node, ast.FunctionDef) and node.name == "report"
        )
        self.assertEqual(
            [],
            [
                node
                for node in ast.walk(report)
                if isinstance(node, ast.Constant)
                and node.value == round_close.DISPATCH_CAPTURE_OWNER_FLAG
            ],
            "the dispatcher flag reaches the gate as the constant, never as a literal",
        )
        forwarded = [
            node
            for node in ast.walk(report)
            if isinstance(node, ast.List)
            and [element.id for element in node.elts if isinstance(element, ast.Name)]
            == ["DISPATCH_CAPTURE_OWNER_FLAG", "capture_owner"]
        ]
        self.assertEqual(
            1, len(forwarded), "one flag/owner pair, built from the two names"
        )
        starred = [
            node
            for call in ast.walk(report)
            if isinstance(call, ast.List)
            for node in call.elts
            if isinstance(node, ast.Starred)
        ]
        self.assertTrue(starred, "the owner argument is spliced into the gate's argv")

    def test_the_forwarding_is_read_off_the_dispatchers_own_registered_options(
        self,
    ) -> None:
        """AST, never a substring: a dispatcher that only mentions the flag in a
        comment or a docstring does not accept it, and forwarding it there would
        refuse the whole render with `unrecognized arguments`."""
        with tempfile.TemporaryDirectory() as directory:
            mentioned = Path(directory) / "mentioned.py"
            mentioned.write_text(
                f'"""A docstring naming {round_close.DISPATCH_CAPTURE_OWNER_FLAG}."""\n'
                f"# and a comment naming {round_close.DISPATCH_CAPTURE_OWNER_FLAG}\n",
                encoding="utf-8",
            )
            self.assertFalse(round_close.dispatcher_forwards_capture_owner(mentioned))
            registered = Path(directory) / "registered.py"
            registered.write_text(
                "import argparse\n"
                "parser = argparse.ArgumentParser()\n"
                f"parser.add_argument({round_close.DISPATCH_CAPTURE_OWNER_FLAG!r})\n",
                encoding="utf-8",
            )
            self.assertTrue(round_close.dispatcher_forwards_capture_owner(registered))
            self.assertFalse(
                round_close.dispatcher_forwards_capture_owner(
                    Path(directory) / "absent.py"
                )
            )


if __name__ == "__main__":
    unittest.main()
