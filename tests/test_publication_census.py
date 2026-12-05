from __future__ import annotations

import ast
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASS_HISTORY_SEEDS = (
    {
        "commit": "7b6457621556d425e898d0c02e82b8887eda0c63",
        "paths": ("tools/wave_driver.py",),
        "sites": ("tools/wave_driver.py:199", "tools/wave_driver.py:207"),
    },
)


def class_history_sites(root: Path) -> list[str]:
    path = "tools/wave_driver.py"
    tree = ast.parse((root / path).read_text(encoding="utf-8"))
    return [
        f"{path}:{node.lineno}"
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            getattr(target, "id", "").endswith("_PUBLICATION")
            for target in node.targets
        )
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
        and "artifact" not in node.value.value
    ]


class PublicationCensusTests(unittest.TestCase):
    def test_publication_contract_has_no_missing_artifact_path(self) -> None:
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


if __name__ == "__main__":
    unittest.main()
