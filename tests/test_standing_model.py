"""`tools/standing_model.py`: the operator's one choice of a Claude family."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager, redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from tests.claude_model_fixture import write_cache
from tools import (
    delegated_routing,
    implementation_authorship,
    launch_preconditions,
    standing_model as subject,
    wave_driver,
)


@contextmanager
def chosen(setting: object) -> Iterator[Path]:
    """A host whose operator wrote ``setting`` as the `delivery` namespace."""
    with tempfile.TemporaryDirectory() as directory:
        config = Path(directory) / "plumbrule" / "config.json"
        config.parent.mkdir()
        config.write_text(json.dumps({"delivery": setting}), encoding="utf-8")
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": directory}):
            os.environ.pop(subject.DISABLE, None)
            yield Path(directory)


class StandingModelTests(unittest.TestCase):
    CONTRACT = launch_preconditions.read_runtime_contract()

    def test_the_setting_is_read_and_a_wrong_one_only_warns(self) -> None:
        for setting, family, warned in (
            ({"claude_model": "opus"}, "opus", False),
            ({}, None, False),
            (None, None, False),
            ({"claude_model": "claude-opus-5-6"}, None, True),
            ("opus", None, True),
        ):
            with self.subTest(setting), chosen(setting):
                said = StringIO()
                with redirect_stderr(said):
                    self.assertEqual(family, subject.family())
                self.assertEqual(warned, said.getvalue().startswith("WARNING"))
        with tempfile.TemporaryDirectory() as bare, chosen({}):
            os.environ["XDG_CONFIG_HOME"] = bare
            self.assertIsNone(subject.family())

    def test_a_family_takes_its_first_rung_at_or_above_the_agent_s(self) -> None:
        opus = "claude-opus-5-6"
        for tier, profile, family, expected in (
            ("economy", "default", "opus", (opus, "high")),
            ("standard", "default", "opus", (opus, "high")),
            ("high", "promoted", "opus", (opus, "xhigh")),
            ("high", "default", "sonnet", None),
            ("standard", "default", "fable", None),
        ):
            with self.subTest(tier=tier, profile=profile, family=family):
                self.assertEqual(
                    expected, subject.pair(self.CONTRACT, family, tier, profile)
                )

    def test_a_recorded_choice_admits_its_own_family_at_the_agent_s_rung_only(
        self,
    ) -> None:
        def ask(model: str, effort: str, tier: str = "standard") -> object:
            return delegated_routing.validate_request(
                guide=Path("guide.md"),
                cards=["IMPL-1"],
                tier=tier,
                profile="default",
                model=model,
                effort=effort,
                call={"routing_override": subject.reference("opus")},
                contract=self.CONTRACT,
            )

        proof = ask("claude-opus-5-6", "high")
        assert isinstance(proof, dict)
        self.assertEqual(
            subject.proof(subject.reference("opus")), proof["routing_override"]
        )
        for model, effort, tier in (
            ("claude-sonnet-5-6", "high", "standard"),
            ("claude-opus-5-6", "medium", "high"),
        ):
            with (
                self.subTest(model=model, effort=effort),
                self.assertRaisesRegex(
                    delegated_routing.RoutingRefusal, "ROUTING_OVERRIDE_SCOPE"
                ),
            ):
                ask(model, effort, tier)

    def test_the_report_s_author_and_the_verifier_take_the_choice(self) -> None:
        with chosen({"claude_model": "opus"}) as home:
            cache = write_cache(home / "catalogue.json")
            routes = [
                implementation_authorship.resolve_route(
                    "signer",
                    "claude-code",
                    catalogue=cache,
                    outcomes={"IMPL-1": "implemented"},
                    standing=standing,
                )
                for standing in (False, True)
            ]
            for tier, effort in (("standard", "high"), ("high", "xhigh")):
                fields = dict.fromkeys(
                    ("reasoning_tier", "required_reasoning_tier"), tier
                )
                self.assertEqual(
                    effort, wave_driver.standing_effort("opus", "", fields)
                )
                self.assertEqual(
                    "max", wave_driver.standing_effort("opus", "max", fields)
                )
        with (
            chosen({"claude_model": "sonnet"}),
            self.assertRaises(wave_driver.WaveDriverError) as refused,
        ):
            wave_driver.standing_effort("sonnet", "", fields)
        code, _, said = str(refused.exception).partition(": ")
        self.assertEqual("STANDING_MODEL_BELOW_ROLE", code)
        self.assertEqual(1, said.count("pass --model opus --effort xhigh;"))
        self.assertEqual(
            {"model": "claude-opus-5-6", "effort": "high"}, routes[1]["resolved"]
        )
        self.assertNotEqual(routes[0]["resolved"], routes[1]["resolved"])
        self.assertEqual(subject.reference("opus"), routes[1]["reason"])


if __name__ == "__main__":
    unittest.main()
