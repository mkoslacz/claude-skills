"""Census flat repository directories by file-name families."""

import json
from collections import Counter, defaultdict
from collections.abc import Iterable
from pathlib import PurePosixPath
import sys
from typing import TypedDict


# Fifteen direct files is OP-05 (B-05), replacing D5-A's twenty (G-371), which missed
# fifteen- to nineteen-file flat directories. Three occurrences follows
# references/worker-execution-protocol.md, ### Step 3 ("3+ occurrences"); two
# feature keys is "several", and the half share is the G-372 (5) coordinator default.
SIZE_TRIGGER_FILES = 15
# OP-02 (B-7): a leaf directory named as a dumping ground that holds ten direct files is a
# catch-all; a lifecycle document prefix is never a flat role directory.
CATCH_ALL_TRIGGER_FILES = 10
CATCH_ALL_DIRS = (
    "common",
    "core",
    "helper",
    "helpers",
    "lib",
    "misc",
    "shared",
    "util",
    "utils",
)
LIFECYCLE_PREFIXES = (
    "docs/plumbrule/",
    "docs/cycle-state/",
    "docs/audits/",
    "docs/impl-guides/",
    "docs/specs/",
    "docs/learnings/",
)
KEY_TRIGGER_MINIMUM_FILES_PER_FEATURE = 3
KEY_TRIGGER_MINIMUM_FEATURES = 2
KEY_TRIGGER_MINIMUM_SHARE = 0.5
# C-05's common role suffixes and prefixes (D6-A, G-372 (7)); OP-05 (B-05) adds the
# cross-stack family words that left role-prefixed names with no key.
ROLE_WORDS = (
    "screen",
    "page",
    "view",
    "widget",
    "component",
    "fragment",
    "activity",
    "controller",
    "presenter",
    "model",
    "container",
    "test",
    "adapter",
    "client",
    "coordinator",
    "handler",
    "helper",
    "hook",
    "manager",
    "provider",
    "repository",
    "router",
    "service",
    "state",
    "store",
    "util",
    "viewmodel",
)


class FlatDirectory(TypedDict):
    directory: str
    direct_files: int
    triggers: list[str]
    features: dict[str, int]
    unkeyed: int


def _name_words(stem: str) -> list[str]:
    words: list[str] = []
    word = ""

    def finish() -> None:
        nonlocal word
        if word:
            words.append(word.lower())
            word = ""

    for index, character in enumerate(stem):
        if not character.isalnum():
            finish()
            continue
        if word:
            previous = word[-1]
            next_character = stem[index + 1] if index + 1 < len(stem) else ""
            if (
                previous.isdigit() != character.isdigit()
                or previous.islower()
                and character.isupper()
                or previous.isupper()
                and character.isupper()
                and next_character.islower()
            ):
                finish()
        word += character
    finish()
    return words


def name_key(basename: str) -> str | None:
    """Return the first non-numeric name word after dropping edge role words."""
    words = _name_words(basename.split(".", 1)[0])
    while words and words[0] in ROLE_WORDS:
        words.pop(0)
    while words and words[-1] in ROLE_WORDS:
        words.pop()
    return next((word for word in words if not word.isdigit()), None)


def census(paths: Iterable[str]) -> dict[str, list[FlatDirectory]]:
    """Return the qualifying directories and their direct-file name counts."""
    direct: dict[str, list[str]] = defaultdict(list)
    for path in paths:
        if path and not path.startswith(LIFECYCLE_PREFIXES):
            direct[PurePosixPath(path).parent.as_posix()].append(
                PurePosixPath(path).name
            )

    directories_with_subdirectories: set[str] = set()
    for directory in direct:
        parent = PurePosixPath(directory)
        while parent != PurePosixPath("."):
            parent = parent.parent
            directories_with_subdirectories.add(parent.as_posix())

    flat: list[FlatDirectory] = []
    for directory in sorted(direct):
        filenames = direct[directory]
        feature_counts: Counter[str] = Counter()
        for filename in filenames:
            key = name_key(filename)
            if key is not None:
                feature_counts[key] += 1

        features = dict(
            sorted(
                (key, count)
                for key, count in feature_counts.items()
                if count >= KEY_TRIGGER_MINIMUM_FILES_PER_FEATURE
            )
        )
        feature_files = sum(features.values())
        unkeyed = len(filenames) - feature_files
        triggers: list[str] = []
        if (
            len(features) >= KEY_TRIGGER_MINIMUM_FEATURES
            and feature_files / len(filenames) >= KEY_TRIGGER_MINIMUM_SHARE
        ):
            triggers.append("keys")
        if (
            len(filenames) >= SIZE_TRIGGER_FILES
            and directory not in directories_with_subdirectories
        ):
            triggers.append("size")
        if (
            len(filenames) >= CATCH_ALL_TRIGGER_FILES
            and directory not in directories_with_subdirectories
            and PurePosixPath(directory).name.lower() in CATCH_ALL_DIRS
        ):
            triggers.append("catch-all")
        if triggers:
            flat.append(
                {
                    "directory": directory,
                    "direct_files": len(filenames),
                    "triggers": triggers,
                    "features": features,
                    "unkeyed": unkeyed,
                }
            )
    return {"flat": flat}


def main() -> int:
    paths = []
    for line in sys.stdin:
        path = line.rstrip("\r\n")
        if path:
            paths.append(path)
    print(json.dumps(census(paths)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
