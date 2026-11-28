from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import layout_census


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/layout_census.py"


def entry(
    directory: str,
    direct_files: int,
    triggers: list[str],
    features: dict[str, int],
    unkeyed: int,
) -> dict[str, object]:
    return {
        "directory": directory,
        "direct_files": direct_files,
        "triggers": triggers,
        "features": features,
        "unkeyed": unkeyed,
    }


class LayoutCensusTests(unittest.TestCase):
    def test_flat_and_grouped_views(self) -> None:
        features = [
            "booking",
            "hotel",
            "search",
            "payment",
            "profile",
            "review",
            "offer",
            "map",
            "login",
            "cart",
        ]
        roles = [
            "list",
            "detail",
            "edit",
            "card",
            "header",
            "footer",
            "empty",
            "error",
            "loading",
            "summary",
        ]
        flat = [
            f"lib/views/{feature}_{role}_view.dart"
            for feature in features
            for role in roles
        ]
        self.assertEqual(
            layout_census.census(flat),
            {
                "flat": [
                    entry(
                        "lib/views",
                        100,
                        ["keys", "size"],
                        dict.fromkeys(sorted(features), 10),
                        0,
                    )
                ]
            },
        )
        grouped = [
            f"lib/views/{feature}/{feature}_{role}_view.dart"
            for feature in features
            for role in roles
        ]
        self.assertEqual(layout_census.census(grouped), {"flat": []})

    def test_small_feature_families_and_role_only_names(self) -> None:
        small = [
            "lib/views/booking_list_view.dart",
            "lib/views/booking_detail_view.dart",
            "lib/views/booking_edit_view.dart",
            "lib/views/hotel_list_view.dart",
            "lib/views/hotel_detail_view.dart",
        ]
        self.assertEqual(layout_census.census(small), {"flat": []})
        self.assertEqual(
            layout_census.census(small + ["lib/views/hotel_edit_view.dart"]),
            {
                "flat": [
                    entry(
                        "lib/views",
                        6,
                        ["keys"],
                        {"booking": 3, "hotel": 3},
                        0,
                    )
                ]
            },
        )

        one_feature = [
            f"lib/views/booking_step{index}_view.dart" for index in range(1, 20)
        ]
        self.assertEqual(layout_census.census(one_feature), {"flat": []})

        shared = [
            f"lib/widgets/{name}_widget.dart"
            for name in (
                "avatar",
                "badge",
                "banner",
                "checkbox",
                "chip",
                "dialog",
                "divider",
                "dropdown",
                "icon",
                "loader",
                "menu",
                "modal",
                "rating",
            )
        ] + [
            f"lib/widgets/{name}.dart"
            for name in (
                "app_bar",
                "app_card",
                "app_button",
                "date_picker",
                "date_range",
                "date_label",
            )
        ]
        self.assertEqual(layout_census.census(shared), {"flat": []})

        no_prefix = [f"lib/views/view{index}.dart" for index in range(1, 20)]
        self.assertEqual(layout_census.census(no_prefix), {"flat": []})

        role_only = [
            "lib/views/booking_list_view.dart",
            "lib/views/booking_detail_view.dart",
            "lib/views/booking_edit_view.dart",
            "lib/views/view.dart",
            "lib/views/view.g.dart",
            "lib/views/view.freezed.dart",
        ]
        self.assertEqual(layout_census.census(role_only), {"flat": []})

    def test_unique_names_size_boundary_and_subdirectory(self) -> None:
        unique_25 = [
            f"lib/views/{chr(97 + index // 26)}{chr(97 + index % 26)}_view.dart"
            for index in range(25)
        ]
        feature_names = [
            f"{chr(97 + index // 26)}{chr(97 + index % 26)}" for index in range(25)
        ]
        self.assertEqual(
            layout_census.census(unique_25),
            {
                "flat": [
                    entry(
                        "lib/views",
                        25,
                        ["size"],
                        dict.fromkeys(sorted(feature_names), 1),
                        0,
                    )
                ]
            },
        )

        unique_19 = unique_25[:19]
        self.assertEqual(layout_census.census(unique_19), {"flat": []})
        self.assertEqual(
            layout_census.census(unique_19 + ["lib/views/zz_view.dart"]),
            {
                "flat": [
                    entry(
                        "lib/views",
                        20,
                        ["size"],
                        dict.fromkeys(sorted(feature_names[:19] + ["zz"]), 1),
                        0,
                    )
                ]
            },
        )
        unique_25_subdir = unique_25 + ["lib/views/shared/divider.dart"]
        self.assertEqual(layout_census.census(unique_25_subdir), {"flat": []})

    def test_widget_prefix_and_role_suffix(self) -> None:
        widget_prefix = [
            f"lib/widgets/widget_{feature}_{role}.dart"
            for feature in ("booking", "hotel")
            for role in ("card", "list", "header")
        ]
        self.assertEqual(
            layout_census.census(widget_prefix),
            {
                "flat": [
                    entry(
                        "lib/widgets",
                        6,
                        ["keys"],
                        {"booking": 3, "hotel": 3},
                        0,
                    )
                ]
            },
        )

    def test_name_keys(self) -> None:
        names = [
            "widget_booking_card.dart",
            "booking_screen.dart",
            "ScreenBooking.kt",
            "BookingListFragment.kt",
            "booking-list.component.ts",
            "booking_view_model.dart",
            "screen.dart",
            "view12.dart",
            ".gitignore",
        ]
        self.assertEqual(
            [layout_census.name_key(name) for name in names],
            [
                "booking",
                "booking",
                "booking",
                "booking",
                "booking",
                "booking",
                None,
                None,
                None,
            ],
        )
        self.assertEqual(
            sorted(layout_census.ROLE_WORDS),
            [
                "activity",
                "component",
                "container",
                "controller",
                "fragment",
                "model",
                "page",
                "presenter",
                "screen",
                "test",
                "view",
                "widget",
            ],
        )

    def test_empty_input(self) -> None:
        self.assertEqual(layout_census.census([]), {"flat": []})

    def test_script_mode_reads_paths_without_repository_pythonpath(self) -> None:
        paths = [
            f"lib/views/{chr(97 + index // 26)}{chr(97 + index % 26)}_view.dart"
            for index in range(25)
        ]
        environment = os.environ.copy()
        root = ROOT.resolve()
        pythonpath = [
            value
            for value in environment.get("PYTHONPATH", "").split(os.pathsep)
            if value and Path(value).resolve() != root
        ]
        if pythonpath:
            environment["PYTHONPATH"] = os.pathsep.join(pythonpath)
        else:
            environment.pop("PYTHONPATH", None)
        with tempfile.TemporaryDirectory() as working_directory:
            result = subprocess.run(
                [sys.executable, str(TOOL)],
                input="\n".join(paths) + "\n",
                cwd=working_directory,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
        feature_names = [
            f"{chr(97 + index // 26)}{chr(97 + index % 26)}" for index in range(25)
        ]
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "flat": [
                    entry(
                        "lib/views",
                        25,
                        ["size"],
                        dict.fromkeys(sorted(feature_names), 1),
                        0,
                    )
                ]
            },
        )


if __name__ == "__main__":
    unittest.main()
