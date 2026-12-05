from __future__ import annotations

import ast
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools import round_evidence

from tests import test_wave_driver as base

ROOT = Path(__file__).resolve().parents[1]
CLASS_HISTORY_SEEDS = (
    {
        "commit": "8ddb7818c3601f1a1c1b0af4481942dd7591798c",
        "paths": ("tools/wave_driver.py",),
        "sites": ("tools/wave_driver.py:5438", "tools/wave_driver.py:9750"),
    },
    {
        "commit": "7b6457621556d425e898d0c02e82b8887eda0c63",
        "paths": ("tools/wave_driver.py",),
        "sites": ("tools/wave_driver.py:5477", "tools/wave_driver.py:9790"),
    },
)


def class_history_sites(root: Path) -> list[str]:
    sites: list[str] = []
    for path in sorted((root / "tools").glob("*.py")):
        relative = path.relative_to(root).as_posix()
        if relative == "tools/round_evidence.py":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for function in tree.body:
            if not isinstance(function, ast.FunctionDef):
                continue
            if "gap_collection" in {
                getattr(call.func, "attr", getattr(call.func, "id", ""))
                for call in ast.walk(function)
                if isinstance(call, ast.Call)
            }:
                sites.append(f"{relative}:{function.lineno}")
    return sites


def _collection(
    path: Path,
    bases: tuple[str, ...],
    reached: str,
    *,
    receipts: tuple[dict[str, str], ...] = (),
) -> Path:
    path.write_text(
        json.dumps(
            {
                "manifest": {
                    "workers": [{"owner": "integration", "role": "integration"}]
                },
                "terminal_records": [
                    {"expected_base": base_commit} for base_commit in bases
                ],
                "receipts": [
                    {
                        "owner": "integration",
                        "expected_base": bases[0],
                        "final_head": reached,
                    },
                    *receipts,
                ],
            }
        ),
        encoding="utf-8",
    )
    return path


class GapCensusTests(unittest.TestCase):
    def test_sweep_finds_no_gap_deriver_outside_the_owner(self) -> None:
        self.assertEqual([], class_history_sites(ROOT))

    def test_census_reports_its_historical_sites(self) -> None:
        for seed in CLASS_HISTORY_SEEDS:
            with (
                self.subTest(commit=seed["commit"]),
                tempfile.TemporaryDirectory() as temporary,
            ):
                root = Path(temporary)
                for path in seed["paths"]:
                    historical = subprocess.run(
                        ["git", "show", f"{seed['commit']}:{path}"],
                        cwd=ROOT,
                        capture_output=True,
                        check=True,
                    ).stdout
                    target = root / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(historical)
                self.assertEqual(list(seed["sites"]), class_history_sites(root))


class RoundGapsTests(base.GitFixture):
    def test_single_base_round_keeps_its_no_gap_result(self) -> None:
        first = _collection(self.directory / "first.json", (self.base,), self.base)
        second = _collection(self.directory / "second.json", (self.base,), self.base)
        output = self.directory / "single-base-gaps"

        result = round_evidence.round_gaps(
            self.root,
            (first, second),
            self.base,
            (first, second),
            guide=base.GUIDE_PATH,
            wave=1,
            output=output,
            error_prefix="WAVE_DRIVER_OUTCOME",
            include_trailing_gap=True,
        )

        self.assertEqual([first, second], result)
        self.assertEqual([], list(output.glob("collection-*.json")))

    def test_inner_range_moves_past_a_receipt_covered_span_once(self) -> None:
        def commit(path: str, message: str) -> str:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(message + "\n", encoding="utf-8")
            base.git(self.root, "add", "--", path)
            base.git(self.root, "commit", "--quiet", "--message", message)
            return base.git(self.root, "rev-parse", "HEAD")

        prior = commit("docs/cycle-state/prior.md", "prior reach")
        covered = commit("src/recovered.py", "receipt covered writer bytes")
        end = commit("docs/cycle-state/inner.md", "inner lifecycle range")
        first = _collection(self.directory / "first.json", (self.base,), prior)
        second = self.directory / "second.json"
        second.write_text(
            json.dumps(
                {
                    "manifest": {
                        "workers": [
                            {"owner": "integration", "role": "integration"},
                            {"owner": "writer:recovered", "role": "writer"},
                        ]
                    },
                    "terminal_records": [
                        {"expected_base": prior},
                        {"expected_base": end},
                    ],
                    "receipts": [
                        {"owner": "integration", "final_head": end},
                        {
                            "owner": "writer:recovered",
                            "expected_base": prior,
                            "final_head": covered,
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        output = self.directory / "round-gaps"

        result = round_evidence.round_gaps(
            self.root,
            (first, second),
            end,
            (first, second),
            guide=base.GUIDE_PATH,
            wave=1,
            output=output,
            error_prefix="WAVE_DRIVER_OUTCOME",
            include_trailing_gap=True,
        )

        gap = output / "collection-outcome-gap-4.json"
        self.assertEqual([first, gap.resolve(), second], result)
        captured = json.loads(gap.read_text(encoding="utf-8"))
        self.assertEqual(
            ["docs/cycle-state/inner.md"],
            captured["terminal_records"][0]["actual_changed_paths"],
        )

    def test_verify_inner_range_moves_past_a_receipt_covered_span_once(self) -> None:
        def commit(path: str, message: str) -> str:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(message + "\n", encoding="utf-8")
            base.git(self.root, "add", "--", path)
            base.git(self.root, "commit", "--quiet", "--message", message)
            return base.git(self.root, "rev-parse", "HEAD")

        prior = commit("docs/cycle-state/prior.md", "prior reach")
        covered = commit("src/recovered.py", "receipt covered writer bytes")
        end = commit("docs/cycle-state/inner.md", "inner lifecycle range")
        first = _collection(self.directory / "verify-first.json", (self.base,), prior)
        second = self.directory / "verify-second.json"
        second.write_text(
            json.dumps(
                {
                    "manifest": {
                        "workers": [
                            {"owner": "integration", "role": "integration"},
                            {"owner": "writer:recovered", "role": "writer"},
                        ]
                    },
                    "terminal_records": [
                        {"expected_base": prior},
                        {"expected_base": end},
                    ],
                    "receipts": [
                        {"owner": "integration", "final_head": end},
                        {
                            "owner": "writer:recovered",
                            "expected_base": prior,
                            "final_head": covered,
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        output = self.directory / "verify-round-gaps"

        result = round_evidence.round_gaps(
            self.root,
            (first, second),
            end,
            (first, second),
            guide=base.GUIDE_PATH,
            wave=1,
            output=output,
            error_prefix="WAVE_DRIVER_VERIFY",
            attempt_base=self.base,
            include_trailing_gap=False,
        )

        gap = output / f"collection-within-collection-1-{end[:12]}.json"
        self.assertEqual([first, gap.resolve(), second], result)
        captured = json.loads(gap.read_text(encoding="utf-8"))
        self.assertEqual(
            ["docs/cycle-state/inner.md"],
            captured["terminal_records"][0]["actual_changed_paths"],
        )


if __name__ == "__main__":
    unittest.main()
