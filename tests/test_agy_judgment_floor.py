"""The `antigravity` judgment floor (OP-03): `gemini-4-neon-xhigh` only.

Exact values at each place the floor is enforced, each through the function that
place calls: the route and its ladder (`tools/launch_preconditions.py`), preflight
and a new admission (`tools/protected_runtime_record.py`, in-process and through
its `preflight_launch` and `_cli` entry points), the launch plan before its
`swarm add` (`tools/agy_models.py`), and the terminal owner's reading
(`tools/terminal_owner.py`). G-440-Q3 refuses by name when the floor ID is
unlisted; G-440-Q4 admits no other line, effort or `claude-*` ID agy lists.
"""

from __future__ import annotations

import hashlib
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from tests.test_agy_models import LIVE_LISTING
from tests.test_agy_routes import admit_verifier, verifier_launch
from tools import agy_models, terminal_owner, wave_driver
from tools.launch_preconditions import (
    RUNTIME_EXECUTION_CONTRACT,
    judgment_pairs_at_or_above,
    resolve_judgment_route,
)
from tools.protected_runtime_record import (
    JudgmentRefusal,
    ProtectedAdmissionError,
    _admit_judgment_pair,
    _cli,
    _require_judgment_floor,
    preflight_launch,
)

ROOT = Path(__file__).resolve().parents[1]
FLOOR_ID = "gemini-4-neon-xhigh"
FLOOR_PAIR = (FLOOR_ID, "xhigh")
#: A contract before the `antigravity` row, as `implementation_authorship` retains one.
HISTORICAL_CONTRACT = "ac83fe0d087a945a6fe96ba6f4a0c1573eb563ef"
WITHOUT_FLOOR = LIVE_LISTING.replace(FLOOR_ID + "\t", "retired\t")
REFUSED_OWNERS = (
    ("gemini-4-neon-high", "high"),
    ("gemini-4-carbon-high", "high"),
    ("gemini-4-hydrogen-xhigh", "xhigh"),
    ("claude-opus-5-5-high", "high"),
)


def contract() -> str:
    return RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")


class Scratch(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name).resolve()

    def listing(self, text: str, name: str = "agy-models.txt") -> str:
        path = self.directory / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def context(self, catalogue: str) -> dict[str, Any]:
        return {
            "execution_runtime": "antigravity",
            "catalogue": catalogue,
            "protected_dispatch": {"envelope": {}},
        }


def call(model: str, effort: str) -> dict[str, Any]:
    return {"runtime": "antigravity", "selectors": {"model": model, "effort": effort}}


def outcome(action: Any) -> str | None:
    try:
        action()
    except (JudgmentRefusal, ProtectedAdmissionError) as error:
        return f"{type(error).__name__}: {error}"
    return None


class RouteTests(unittest.TestCase):
    def test_the_antigravity_row_resolves_and_the_other_rows_are_unchanged(
        self,
    ) -> None:
        self.assertEqual(
            [
                resolve_judgment_route("antigravity", "standard", "promoted"),
                resolve_judgment_route("antigravity", "standard", "default"),
                resolve_judgment_route("antigravity", "high", "promoted"),
                resolve_judgment_route("codex", "high", "default"),
                resolve_judgment_route("claude-code", "standard", "promoted"),
            ],
            [
                ("high", "default"),
                ("high", "default"),
                ("high", "promoted"),
                ("high", "default"),
                ("standard", "promoted"),
            ],
        )

    def test_a_contract_without_the_row_keeps_its_two_routes_and_refuses_antigravity(
        self,
    ) -> None:
        retained = subprocess.run(
            ["git", "show", f"{HISTORICAL_CONTRACT}:references/runtime-execution.md"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        self.assertEqual(
            resolve_judgment_route("claude-code", "standard", "promoted", retained),
            ("standard", "promoted"),
        )
        with self.assertRaises(ValueError) as refused:
            resolve_judgment_route("antigravity", "high", "default", retained)
        self.assertEqual(
            str(refused.exception),
            "JUDGMENT_ROUTE_UNRESOLVED: independent judgment table names no "
            "'antigravity' floor",
        )


class LadderTests(unittest.TestCase):
    def test_every_rung_at_or_above_the_floor_offers_only_the_floor_id(self) -> None:
        self.assertEqual(
            [
                judgment_pairs_at_or_above(
                    "antigravity", rung, contract(), catalogue=LIVE_LISTING
                )
                for rung in (("standard", "promoted"), ("high", "default"))
            ],
            [[FLOOR_PAIR], [FLOOR_PAIR]],
        )

    def test_a_listing_without_the_floor_id_offers_nothing(self) -> None:
        header_only = "Fetching available models...\n"
        self.assertEqual(
            [
                judgment_pairs_at_or_above(
                    "antigravity", ("high", "default"), contract(), catalogue=listing
                )
                for listing in (WITHOUT_FLOOR, header_only)
            ],
            [[], []],
        )

    def test_membership_is_by_the_id_field_never_the_label(self) -> None:
        relabelled = LIVE_LISTING.replace(
            "Gemini 4 Neon (XHigh)", "Something else entirely"
        )
        self.assertEqual(
            judgment_pairs_at_or_above(
                "antigravity", ("high", "default"), contract(), catalogue=relabelled
            ),
            [FLOOR_PAIR],
        )

    def test_a_missing_listing_refuses_by_name(self) -> None:
        for catalogue in (None, {"data": []}):
            with (
                self.subTest(catalogue=catalogue),
                self.assertRaises(ValueError) as refused,
            ):
                judgment_pairs_at_or_above(
                    "antigravity", ("high", "default"), contract(), catalogue=catalogue
                )
            self.assertEqual(
                str(refused.exception),
                "JUDGMENT_ROUTE_UNRESOLVED: an Antigravity ladder needs its "
                "`agy models` listing",
            )


class PreflightAndAdmissionTests(Scratch):
    def test_only_the_floor_id_is_admitted_at_both_places(self) -> None:
        context = self.context(self.listing(LIVE_LISTING))
        rows = [
            (
                pair,
                outcome(lambda pair=pair: _admit_judgment_pair(call(*pair), context)),
                outcome(
                    lambda pair=pair: _require_judgment_floor(
                        "antigravity", *pair, context
                    )
                ),
            )
            for pair in (FLOOR_PAIR, *REFUSED_OWNERS)
        ]
        self.assertEqual(
            rows,
            [(FLOOR_PAIR, None, None)]
            + [
                (
                    (model, effort),
                    "JudgmentRefusal: protected judgment launch pair is unavailable "
                    f"or below the required floor high/default: {model}/{effort} is "
                    f"not one of {FLOOR_ID}/xhigh",
                    "ProtectedAdmissionError: native verifier pair "
                    f"{model}/{effort} is below the protected judgment floor "
                    f"high/default: expected one of {FLOOR_ID}/xhigh",
                )
                for model, effort in REFUSED_OWNERS
            ],
        )

    def test_an_unlisted_floor_id_refuses_naming_the_floor(self) -> None:
        context = self.context(self.listing(WITHOUT_FLOOR))
        self.assertEqual(
            (
                outcome(lambda: _admit_judgment_pair(call(*FLOOR_PAIR), context)),
                outcome(
                    lambda: _require_judgment_floor("antigravity", *FLOOR_PAIR, context)
                ),
            ),
            (
                "JudgmentRefusal: protected judgment launch pair is unavailable or "
                f"below the required floor high/default: {FLOOR_ID}/xhigh is not one "
                "of none",
                f"ProtectedAdmissionError: native verifier pair {FLOOR_ID}/xhigh is "
                "below the protected judgment floor high/default: expected one of none",
            ),
        )

    def test_a_codex_catalogue_is_no_agy_listing(self) -> None:
        path = self.listing(json.dumps({"data": [], "nextCursor": None}), "list.json")
        context = self.context(path)
        refusal = f"AGY_LISTING_NOT_AGY: {path} is a JSON catalogue, not an `agy models` listing"
        self.assertEqual(
            (
                outcome(lambda: _admit_judgment_pair(call(*FLOOR_PAIR), context)),
                outcome(
                    lambda: _require_judgment_floor("antigravity", *FLOOR_PAIR, context)
                ),
            ),
            (
                "JudgmentRefusal: protected judgment launch catalogue is unreadable: "
                + refusal,
                "ProtectedAdmissionError: protected judgment floor is unreadable: "
                + refusal,
            ),
        )

    def test_a_new_admission_without_a_listing_refuses_by_name(self) -> None:
        self.assertEqual(
            outcome(lambda: _require_judgment_floor("antigravity", *FLOOR_PAIR, {})),
            "ProtectedAdmissionError: new Antigravity admission names no catalogue: "
            "pass --launch-context or --dispatch-calls",
        )


BELOW_FLOOR = ("gemini-4-neon-high", "high")
PREFLIGHT_BELOW = (
    "protected judgment launch pair is unavailable or below the required floor "
    f"high/default: gemini-4-neon-high/high is not one of {FLOOR_ID}/xhigh"
)


class EntryPointFloorTests(Scratch):
    """`preflight_launch` and `_cli` on an `antigravity` call, at and below the floor."""

    def inventory(self, model: str, effort: str) -> dict[str, Any]:
        listing = Path(self.listing(LIVE_LISTING))
        return {
            "launch_calls": [
                wave_driver.agy_judgment_launch_call(model, effort, listing)
            ]
        }

    def test_preflight_launch_reads_ready_at_the_floor_and_blocked_below(self) -> None:
        self.assertEqual(
            [
                (
                    result["status"],
                    result.get("reason"),
                    result.get("handoff", {}).get("missing_admission_coordinate"),
                )
                for result in (
                    preflight_launch(self.inventory(*pair))
                    for pair in (FLOOR_PAIR, BELOW_FLOOR)
                )
            ],
            [("ready", None, None), ("blocked", PREFLIGHT_BELOW, "accepted_model")],
        )

    def test_the_preflight_cli_reads_ready_at_the_floor_and_blocked_below(
        self,
    ) -> None:
        rows = []
        for pair in (FLOOR_PAIR, BELOW_FLOOR):
            path = self.directory / f"{pair[1]}-inventory.json"
            path.write_text(json.dumps(self.inventory(*pair)), encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = _cli(["--preflight", str(path)])
            result = json.loads(out.getvalue())
            rows.append((code, result["status"], result.get("reason")))
        self.assertEqual(rows, [(0, "ready", None), (0, "blocked", PREFLIGHT_BELOW)])

    def test_the_admission_cli_admits_the_floor_and_refuses_below_it(self) -> None:
        launch = verifier_launch(self.directory)
        code, out, err = admit_verifier(launch, self.directory / "floor", FLOOR_ID)
        receipt = json.loads(out)["direct_launch_receipt"] if code == 0 else {}
        below = admit_verifier(launch, self.directory / "below", BELOW_FLOOR[0])
        self.assertEqual(
            (
                (0, "", FLOOR_ID, "xhigh"),
                (
                    1,
                    "",
                    "BLOCKED: native verifier pair gemini-4-neon-high/high is below "
                    "the protected judgment floor high/default: expected one of "
                    f"{FLOOR_ID}/xhigh\n",
                ),
            ),
            (
                (
                    code,
                    err,
                    receipt.get("accepted_model"),
                    receipt.get("accepted_effort"),
                ),
                below,
            ),
        )


class PlanTests(Scratch):
    def plan(self, listing: str, extra: dict[str, str]) -> tuple[int, str, bool]:
        brief = self.directory / "owner.brief.txt"
        brief.write_text("brief for owner\n", encoding="utf-8")
        members = self.directory / "members.json"
        members.write_text(
            json.dumps(
                [
                    {
                        "name": "owner",
                        "claude": {"model": "claude-opus-5-5", "effort": "high"},
                        "tier": "high",
                        "brief": {
                            "path": str(brief),
                            "sha256": hashlib.sha256(brief.read_bytes()).hexdigest(),
                        },
                        "workspace": "inherit",
                        **extra,
                    }
                ]
            ),
            encoding="utf-8",
        )
        out = self.directory / "plan.json"
        stderr = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(stderr):
            code = agy_models.main(
                [
                    "plan",
                    "--role",
                    "verifier",
                    "--run",
                    "run-1",
                    "--base",
                    "0" * 40,
                    "--models-file",
                    self.listing(listing),
                    "--members",
                    str(members),
                    "--out",
                    str(out),
                ]
            )
        return code, stderr.getvalue(), out.exists()

    def test_a_judgment_plan_refuses_before_writing_a_file(self) -> None:
        self.assertEqual(
            [
                self.plan(WITHOUT_FLOOR, {}),
                self.plan(LIVE_LISTING, {"model": "gemini-4-neon-high"}),
            ],
            [
                (
                    1,
                    "agy models: AGY_MODEL_ABSENT: line 'neon' at effort 'xhigh' "
                    f"({FLOOR_ID}) is not in the live `agy models` listing\n",
                    False,
                ),
                (
                    1,
                    "agy models: AGY_JUDGMENT_FLOOR: gemini-4-neon-high is below the "
                    f"judgment floor high/default; it admits only {FLOOR_ID}\n",
                    False,
                ),
            ],
        )

    def test_the_floor_id_requested_or_not_is_the_plan_model(self) -> None:
        self.assertEqual(
            [self.plan(LIVE_LISTING, extra)[:2] for extra in ({}, {"model": FLOOR_ID})],
            [(0, ""), (0, "")],
        )
        self.assertEqual(agy_models.judgment_model(LIVE_LISTING, FLOOR_ID), FLOOR_ID)


class TerminalOwnerTests(Scratch):
    def metadata(self, runtime: str = "antigravity") -> dict[str, Any]:
        return {
            "execution_runtime": runtime,
            "catalogue": self.listing(LIVE_LISTING),
        }

    @staticmethod
    def machine(profile: str) -> Any:
        return SimpleNamespace(
            terminal_package_context=SimpleNamespace(start_profile=profile)
        )

    def test_each_family_reads_its_own_ladder(self) -> None:
        self.assertEqual(
            [
                terminal_owner._floor_runtime({"execution_runtime": runtime})
                for runtime in ("antigravity", "codex", "claude", "claude-code")
            ],
            ["antigravity", "codex", "claude-code", "claude-code"],
        )

    def test_a_retained_agy_owner_is_read_at_the_floor_id(self) -> None:
        metadata = self.metadata()
        self.assertEqual(
            [
                (
                    profile,
                    pair,
                    terminal_owner._launched_pair_allowed(
                        metadata, self.machine(profile), pair
                    ),
                )
                for profile in ("default", "promoted")
                for pair in (FLOOR_PAIR, ("gemini-4-neon-high", "high"))
            ],
            [
                ("default", FLOOR_PAIR, True),
                ("default", ("gemini-4-neon-high", "high"), False),
                ("promoted", FLOOR_PAIR, True),
                ("promoted", ("gemini-4-neon-high", "high"), False),
            ],
        )

    def test_a_new_agy_terminal_owner_resolves_to_the_floor_id(self) -> None:
        metadata = self.metadata()
        self.assertEqual(
            [
                terminal_owner._resolved_pair(metadata, self.machine(profile))
                for profile in ("default", "promoted")
            ],
            [FLOOR_PAIR, FLOOR_PAIR],
        )
        metadata["catalogue"] = self.listing(WITHOUT_FLOOR, "without.txt")
        with self.assertRaises(ValueError) as refused:
            terminal_owner._resolved_pair(metadata, self.machine("default"))
        self.assertEqual(
            str(refused.exception),
            "terminal owner: no Antigravity judgment owner at the floor "
            "high/default in the recorded `agy models` listing",
        )


if __name__ == "__main__":
    unittest.main()
