from __future__ import annotations

import ast
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASS_HISTORY_SEEDS = (
    {
        "commit": "6d283044292625596d32db881f31dc3f924d122b",
        "paths": (
            "tools/inner_redispatch.py",
            "tools/round_close.py",
            "tools/round_evidence.py",
            "tools/wave_driver.py",
        ),
        "sites": (
            "tools/inner_redispatch.py:1610",
            "tools/round_close.py:6184",
            "tools/round_evidence.py:3495",
            "tools/round_evidence.py:3544",
            "tools/wave_driver.py:9175",
        ),
    },
)

# A chain replay: every call of these three names must carry the operator's
# budget approvals, or a raised bound is refused where `resume` accepts it.
REPLAYS = frozenset({"resume_machine", "replay_chain", "repair_preflight"})
APPENDED_CALL = "repair_preflight(root, guide, verification, ledger, None, [])"


def class_history_sites(root: Path) -> list[str]:
    sites: list[str] = []
    for directory in ("tools", "references"):
        for path in sorted((root / directory).glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            relative = path.relative_to(root).as_posix()
            sites.extend(
                f"{relative}:{node.lineno}"
                for node in ast.walk(tree)
                if isinstance(node, ast.Call)
                and getattr(node.func, "attr", getattr(node.func, "id", "")) in REPLAYS
                and "budget_amendments" not in {key.arg for key in node.keywords}
            )
    return sorted(sites)


def sites_of(source: str) -> list[str]:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        (root / "tools").mkdir()
        (root / "tools" / "sample.py").write_text(source, encoding="utf-8")
        return class_history_sites(root)


class BudgetReplayCensusTests(unittest.TestCase):
    def test_sweep_finds_no_replay_without_budget_approvals(self) -> None:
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

    def test_every_supported_shape_is_reported_without_and_not_with_the_keyword(
        self,
    ) -> None:
        for callee in REPLAYS:
            for qualified in (callee, f"module.{callee}"):
                with self.subTest(callee=qualified):
                    self.assertEqual(
                        ["tools/sample.py:1"], sites_of(f"{qualified}(root, guide)\n")
                    )
                    self.assertEqual(
                        [],
                        sites_of(
                            f"{qualified}(root, guide, budget_amendments=approvals)\n"
                        ),
                    )

    def test_approvals_hidden_in_kwargs_are_reported(self) -> None:
        self.assertEqual(
            ["tools/sample.py:1"], sites_of("resume_machine(root, **options)\n")
        )

    def test_a_call_to_another_name_is_not_a_replay(self) -> None:
        self.assertEqual([], sites_of("chain_closing_evidence(root, guide)\n"))

    def test_an_appended_replay_is_reported_at_its_line(self) -> None:
        live = (ROOT / "tools" / "round_evidence.py").read_text(encoding="utf-8")
        source = live.rstrip("\n") + "\n" + APPENDED_CALL + "\n"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "tools").mkdir()
            (root / "tools" / "round_evidence.py").write_text(source, encoding="utf-8")
            self.assertEqual(
                [f"tools/round_evidence.py:{source.count(chr(10))}"],
                class_history_sites(root),
            )


if __name__ == "__main__":
    unittest.main()
