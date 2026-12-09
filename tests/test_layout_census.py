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
            f"lib/views/booking_step{index}_view.dart" for index in range(1, 15)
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

        no_prefix = [f"lib/views/view{index}.dart" for index in range(1, 15)]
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
        self.assertEqual(
            layout_census.census(unique_25),
            {
                "flat": [
                    entry(
                        "lib/views",
                        25,
                        ["size"],
                        {},
                        25,
                    )
                ]
            },
        )

        unique_14 = unique_25[:14]
        self.assertEqual(layout_census.census(unique_14), {"flat": []})
        self.assertEqual(
            layout_census.census(unique_14 + ["lib/views/zz_view.dart"]),
            {
                "flat": [
                    entry(
                        "lib/views",
                        15,
                        ["size"],
                        {},
                        15,
                    )
                ]
            },
        )
        unique_25_subdir = unique_25 + ["lib/views/shared/divider.dart"]
        self.assertEqual(layout_census.census(unique_25_subdir), {"flat": []})

    def test_fifteen_direct_files_trigger_size(self) -> None:
        unique = [f"lib/views/{chr(97 + index)}a_view.dart" for index in range(15)]
        self.assertEqual(layout_census.census(unique[:14]), {"flat": []})
        self.assertEqual(
            layout_census.census(unique),
            {"flat": [entry("lib/views", 15, ["size"], {}, 15)]},
        )
        self.assertEqual(
            layout_census.census(unique + ["lib/views/shared/divider.dart"]),
            {"flat": []},
        )

    def test_role_prefixed_and_suffixed_cross_stack_families(self) -> None:
        stacks = {
            "Sources": [
                f"Sources/{role}_{feature}.swift"
                for feature in ("shortcut", "hotkey")
                for role in ("manager", "service", "store")
            ],
            "app/src": [
                f"app/src/{feature}{role}.kt"
                for feature in ("Shortcut", "Hotkey")
                for role in ("ViewModel", "Repository", "Adapter")
            ],
            "web/src": [
                path
                for feature in ("shortcut", "hotkey")
                for path in (
                    f"web/src/{feature}Store.ts",
                    f"web/src/{feature}.service.ts",
                    f"web/src/{feature}Handler.ts",
                )
            ],
        }
        for directory, paths in stacks.items():
            with self.subTest(directory=directory):
                self.assertEqual(
                    layout_census.census(paths),
                    {
                        "flat": [
                            entry(
                                directory,
                                6,
                                ["keys"],
                                {"hotkey": 3, "shortcut": 3},
                                0,
                            )
                        ]
                    },
                )
        self.assertIsNone(layout_census.name_key("store_manager.swift"))
        self.assertEqual(layout_census.name_key("BookingViewModel.kt"), "booking")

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
                "adapter",
                "client",
                "component",
                "container",
                "controller",
                "coordinator",
                "fragment",
                "handler",
                "helper",
                "hook",
                "manager",
                "model",
                "page",
                "presenter",
                "provider",
                "repository",
                "router",
                "screen",
                "service",
                "state",
                "store",
                "test",
                "util",
                "view",
                "viewmodel",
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
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "flat": [
                    entry(
                        "lib/views",
                        25,
                        ["size"],
                        {},
                        25,
                    )
                ]
            },
        )


class LifecycleDocAndCatchAllTests(unittest.TestCase):
    LIFECYCLE_PREFIXES = (
        "docs/plumbrule",
        "docs/cycle-state",
        "docs/audits",
        "docs/impl-guides",
        "docs/specs",
        "docs/learnings",
    )

    def test_lifecycle_documents_are_not_counted(self) -> None:
        for prefix in self.LIFECYCLE_PREFIXES:
            with self.subTest(prefix=prefix):
                paths = [f"{prefix}/g{index}.md" for index in range(16)]
                self.assertEqual(layout_census.census(paths), {"flat": []})

    def test_nested_lifecycle_documents_are_not_counted(self) -> None:
        paths = [f"docs/specs/nested/s{index}.md" for index in range(16)]
        self.assertEqual(layout_census.census(paths), {"flat": []})

    def test_non_lifecycle_docs_still_flag_size(self) -> None:
        paths = [f"docs/guides/{chr(97 + index)}x.md" for index in range(16)]
        self.assertEqual(
            layout_census.census(paths),
            {"flat": [entry("docs/guides", 16, ["size"], {}, 16)]},
        )

    def test_ten_files_in_catch_all_leaf_flag_catch_all(self) -> None:
        ten = [f"Sources/App/Core/{chr(97 + index)}x.swift" for index in range(10)]
        self.assertEqual(
            layout_census.census(ten),
            {"flat": [entry("Sources/App/Core", 10, ["catch-all"], {}, 10)]},
        )

    def test_nine_files_in_catch_all_leaf_do_not_flag(self) -> None:
        nine = [f"Sources/App/Core/{chr(97 + index)}x.swift" for index in range(9)]
        self.assertEqual(layout_census.census(nine), {"flat": []})

    def test_catch_all_name_is_case_insensitive(self) -> None:
        ten = [f"Sources/COMMON/{chr(97 + index)}x.swift" for index in range(10)]
        self.assertEqual(
            layout_census.census(ten),
            {"flat": [entry("Sources/COMMON", 10, ["catch-all"], {}, 10)]},
        )

    def test_catch_all_directory_with_subdirectory_is_not_flagged(self) -> None:
        paths = [f"Utils/File{index}.ts" for index in range(10)]
        paths.append("Utils/sub/helper.ts")
        self.assertEqual(layout_census.census(paths), {"flat": []})

    def test_fourteen_files_in_views_stay_clean(self) -> None:
        paths = [f"lib/views/v{index}_view.dart" for index in range(14)]
        self.assertEqual(layout_census.census(paths), {"flat": []})

    def test_size_and_catch_all_triggers_both_listed(self) -> None:
        paths = [f"lib/shared/{chr(97 + index)}x.dart" for index in range(15)]
        self.assertEqual(
            layout_census.census(paths),
            {"flat": [entry("lib/shared", 15, ["size", "catch-all"], {}, 15)]},
        )

    def test_constants(self) -> None:
        self.assertEqual(layout_census.SIZE_TRIGGER_FILES, 15)
        self.assertEqual(layout_census.CATCH_ALL_TRIGGER_FILES, 10)
        self.assertEqual(
            sorted(layout_census.CATCH_ALL_DIRS),
            [
                "common",
                "core",
                "helper",
                "helpers",
                "lib",
                "misc",
                "shared",
                "util",
                "utils",
            ],
        )

    def test_script_mode_lifecycle_paths_print_empty_flat(self) -> None:
        paths = [f"docs/plumbrule/impl-guides/g{index}.md" for index in range(16)]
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
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"flat": []})


if __name__ == "__main__":
    unittest.main()
