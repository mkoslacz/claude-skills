"""Contract test for the `/goal` condition-string length bound — IMPL-7.

`docs/audits/operator-findings-20260806-1540.md#OP-01`: this toolkit correctly
inherits `/goal`'s 4,000-character condition bound — `references/goal-loop.md` states
it twice (`:11`, `:88`) and `review-cycle/SKILL.md` cites that reference seven times —
but nothing measured it. `grep -rn "4000" tests/` returned zero matches, so an overrun
was discovered by the operator, at their terminal, after the planning round that
produced it had already finished (the measured case: `Goal condition is limited to
4000 characters (got 8306)`, `docs/impl-guides/review-cycle-delivery-20260806-1542.md:15`).

This file is that measurement. It is also this guide's new pattern (`…-impl-guide-
20260806-2039.md`, "New Patterns This Guide Introduces"): **a published template is
measured against the ceiling it must fit, at authoring time**, not against a future
emission nobody can see before `/goal` refuses it.

**The bound is the harness's, not this repository's, and it can change without any
commit here.** `GOAL_CONDITION_CHAR_BOUND` below is not invented — it is the same
figure `references/goal-loop.md` already states at `:11` and `:88`.
`test_goal_loop_reference_states_the_bound_the_constant_carries` ties the two together
so a harness change that updates the reference but not this constant (or vice versa)
fails loudly instead of drifting apart. A reader who learns `/goal`'s own limit moved
updates both lines in that file and this one constant, together.

**Characters, not bytes.** The condition string is Polish operator-facing output
(`references/polish-output-profile.md`), and `/goal` counts the string it is handed,
not its UTF-8 encoding — a diacritic such as `ą` or `ł` costs one *character* and two
*bytes*. Every length in this file is `len()` on a Python `str`, which counts code
points (== characters here, since this repository's Markdown ships NFC), never
`len(x.encode())`.
"""

from __future__ import annotations

import copy
import hashlib
import io
import posixpath
import re
import subprocess
import tarfile
import tempfile
import unittest
from collections.abc import Mapping
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path, PurePosixPath
from typing import ClassVar
from urllib.parse import unquote

from markdown_it import MarkdownIt

from tests.contract_support import (
    ROOT,
    active_instruction_markdown,
    contains_vendor_model,
    markdown_blocks,
    section_body,
    tracked_markdown_records,
)
from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    PROSE_CONTRACT_SUBJECT,
    STAGED_ARTIFACT_SCOPE,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
    gate_scope_load_tests,
    staged_subject_paths,
    sweeping_the_whole_corpus,
)
from tests.support import load_guard
from tools import context_packet
from tools.protected_runtime_record import canonical_json

GUARD = load_guard("finding_guard_goal_loop_contract")

# IMPL-6 (`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`):
# this module opts into the shared declared-class gate-scope mechanism in one line.
# With no selector bound (`tools/concurrent_test_run.py` sets none), this returns the
# standard suite untouched — every test below still runs, exactly as it does today.
load_tests = gate_scope_load_tests()

GOAL_LOOP_REFERENCE = ROOT / "references" / "goal-loop.md"
#: `cycle_complete` exactly as `round_close.py resume` prints it, in compact canonical
#: JSON: the only form the Goal evaluator's exact match can see.
PRINTED_CYCLE_COMPLETE = canonical_json({"cycle_complete": True})[1:-1]
REVIEW_CYCLE_SKILL = ROOT / "review-cycle" / "SKILL.md"
PROTOTYPE_PHASE_REFERENCE = ROOT / "references" / "prototype-delivery-phase-machine.md"

# Provenance: `/goal <condition>` itself enforces this ceiling; it is a property of the
# harness, not of this repository. `references/goal-loop.md` is where the toolkit
# states it — twice, matched by BOUND_WORDING below rather than restated as a second
# magic number here with no link back to the first.
GOAL_CONDITION_CHAR_BOUND = 4000

# Anchored on "char", not on the bare digits: `design-prototype/SKILL.md` legitimately
# says "a 4000px-tall prototype page" about viewport height, a different subject that a
# bare `"4000" in text` sweep would misread as a second home for this bound.
BOUND_WORDING = re.compile(r"4,?000\s*char", re.IGNORECASE)

GOAL_DOC_PATTERN = re.compile(r"docs/impl-guides/[^/]+-goal\.md$")

# IV-04: the artifact class that actually overran the bound is an *emitted*
# condition string, not the published template — this is its home on disk
# (`docs/impl-guides/review-cycle-delivery-20260806-1542-goal-condition.txt` is the
# one committed example). Matched against every tracked path rather than by a
# `*.md`-only lister, because these are `.txt`.
GOAL_CONDITION_ARTIFACT_PATTERN = re.compile(
    r"docs/impl-guides/[^/]+-goal-condition\.txt\Z"
)
GOAL_PACKAGE_PATH = re.compile(r"docs/impl-guides/[^/]+\.md\Z")
FIRST_GUIDE_PATH = re.compile(r"docs/impl-guides/[^/]*-impl-guide[^/]*\.md\Z")
PARENT_CYCLE_PATH = re.compile(r"docs/impl-guides/review-cycle-[^/]+\.md\Z")
BC_ID = re.compile(r"BC-(\d+)")

SEVERITY_FLOORS = frozenset({"critical", "medium", "low"})
START_PROFILES = frozenset({"default", "promoted"})
STANDALONE_PARENT_CYCLE = "none — standalone goal"
STANDALONE_PARENT_CYCLE_SURFACES = frozenset(
    {"goal doc", "guide", "first guide", "current guide"}
)

GOAL_PACKAGE_ATTRIBUTES = (
    "goal_doc",
    "first_guide",
    "parent_cycle",
    "severity_floor",
    "start_profile",
)
GOAL_PACKAGE_LABELS = {
    "goal_doc": "Goal doc",
    "first_guide": "First guide",
    "parent_cycle": "Parent cycle",
    "severity_floor": "Severity floor",
    "start_profile": "Start profile",
}
GOAL_PACKAGE_MISMATCH_VALUES = {
    "goal_doc": "docs/impl-guides/forked-goal.md",
    "first_guide": "docs/impl-guides/forked-first-impl-guide.md",
    "parent_cycle": "docs/impl-guides/review-cycle-forked-parent.md",
    "severity_floor": "critical",
    "start_profile": "default",
}
SECOND_GENERATION_SURFACES = (
    "goal doc",
    "first guide",
    "parent cycle",
    "current guide",
    "implementation report",
    "verification report",
)
FIRST_GENERATION_SURFACES = ("goal doc", "first guide", "parent cycle")

# The instructions render these values, rather than merely naming their labels. A
# wrong placeholder is a package fork disguised as a template edit, so each one is
# pinned before the rendered Markdown is fed through the same tuple resolver as an
# emitted package.
GOAL_PACKAGE_TEMPLATE_VALUES = {
    "goal doc": {
        "goal_doc": "{this exact goal-doc path}",
        "first_guide": "{path to the iteration-0 impl-guide}",
        "parent_cycle": "{exact Review Cycle plan path | none — standalone goal}",
        "severity_floor": "{critical | medium | low}",
        "start_profile": "{default | promoted, copied from the first guide}",
    },
    "guide": {
        "goal_doc": "{exact stable goal-doc path; in-loop guides only}",
        "first_guide": "{exact iteration-0 guide path; in-loop guides only}",
        "parent_cycle": (
            "{exact Review Cycle plan path | none — standalone goal; "
            "in-loop guides only}"
        ),
        "severity_floor": "{critical | medium | low}",
        "start_profile": "{default | promoted}",
    },
    "implementation report": {
        "goal_doc": "{exact Goal doc | none}",
        "first_guide": "{exact First guide | none}",
        "parent_cycle": "{exact Parent cycle | none}",
        "severity_floor": "{exact package floor}",
        "start_profile": "{exact package profile}",
    },
    "verification report": {
        "goal_doc": "{exact Goal doc | none}",
        "first_guide": "{exact First guide | none}",
        "parent_cycle": "{exact Parent cycle | none}",
        "severity_floor": "{exact package floor}",
        "start_profile": "{exact package profile}",
    },
    "parent cycle": {
        "goal_doc": "{exact stable goal-doc path}",
        "first_guide": "{exact iteration-0 guide path}",
        "parent_cycle": "{this exact cycle-plan path}",
        "severity_floor": "{critical | medium | low}",
        "start_profile": "{default | promoted}",
    },
}


@dataclass(frozen=True)
class GoalPackageIdentity:
    goal_doc: str
    first_guide: str
    parent_cycle: str
    severity_floor: str
    start_profile: str


class GoalPackageResolutionBlocked(ValueError):
    """A second-generation artifact cannot prove one stable Goal package."""


LCR_LEGACY_PACKAGE_PATHS = {
    "goal doc": (
        "docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-"
        "20260816-1155-goal.md"
    ),
    "first guide": (
        "docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-"
        "20260816-1155.md"
    ),
    "parent cycle": "docs/impl-guides/review-cycle-delivery-20260816-1155.md",
}
LCR_SUCCESSOR_PACKAGE_PATHS = {
    "goal doc": (
        "docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-"
        "20260816-1314-goal.md"
    ),
    "first guide": (
        "docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-"
        "20260816-1314.md"
    ),
    "parent cycle": "docs/impl-guides/review-cycle-delivery-20260816-1314.md",
}
LCR_SUCCESSOR_OPEN_SET_BASELINE_PATH = (
    "docs/impl-guides/review-cycle-delivery-20260816-1314-open-set.md"
)
LCR_SUCCESSOR_OPEN_SET_EMISSION_COMMIT = "4b446a4f5b4cfde3659894067f4c9e663336f371"
LCR_SUCCESSOR_OPEN_SET_SHA256 = (
    "d6bfefe5115e6d276ab69f5764f7e875bd19fc3d618c51954a1c9a7b6d17094c"
)
MIGRATION_PREDECESSOR_ROW = re.compile(
    r"^(?:(?:[-+*]|\d+[.)])\s+)?\*\*Migration predecessor:\*\*\s+(.+?)\s*$",
    re.MULTILINE,
)
MIGRATION_ACTIVE_STATE_ROWS = (
    "**Migration state:** active successor; predecessor is unattempted and never executable",
    "**Status:** active successor; predecessor package superseded before any attempt",
)


def _open_refs_at_commit(commit: str) -> list[str]:
    """Reconstruct the emitted ordered open set from one immutable Git tree."""
    archive = subprocess.run(
        [
            "git",
            "archive",
            "--format=tar",
            commit,
            "docs/audits",
            "docs/impl-guides",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    with tempfile.TemporaryDirectory(prefix="goal-loop-open-set-") as directory:
        historical_root = Path(directory)
        with tarfile.open(fileobj=io.BytesIO(archive.stdout), mode="r:") as snapshot:
            snapshot.extractall(historical_root, filter="data")
        analysis = GUARD.analyze(historical_root)
        if analysis.errors:
            raise AssertionError(
                "canonical emission tree failed lifecycle parsing: "
                + "; ".join(sorted(analysis.errors))
            )
        return [finding for _state, finding, _evidence in GUARD.open_findings(analysis)]


def _migration_surface(path: str, markdown: str) -> str:
    if path.endswith("-goal.md") or markdown.startswith("# Goal —"):
        return "goal doc"
    if path.rsplit("/", maxsplit=1)[-1].startswith(
        "review-cycle-"
    ) or markdown.startswith("# Cycle plan —"):
        return "parent cycle"
    return "first guide"


ATTEMPT_MARKDOWN_PATH = re.compile(
    r"(?<![A-Za-z0-9_])((?:\.{1,2}/)?(?:[A-Za-z0-9_.%~-]+/)*[A-Za-z0-9_.%~-]+\.md)(?:#[A-Za-z0-9_-]+)?"
)
ATTEMPT_REPORT_HEADING = re.compile(
    r"^\s*#\s+Implementation(?: Verification)? Report\b", re.MULTILINE
)


def _canonical_attempt_path(destination: str, *, report_path: str) -> str | None:
    """Resolve a Markdown destination to the repository identity it names.

    Historical attempt reports use both repository-relative ``docs/...`` forms
    and same-directory Markdown links. Treat ``./docs/...`` as an explicit
    repository spelling; otherwise resolve a relative destination against the
    report directory. External and non-Markdown destinations are not guide
    identity evidence.
    """

    target = unquote(destination.strip())
    if not target or "://" in target or target.startswith("/"):
        return None
    if "#" in target:
        target = target.split("#", maxsplit=1)[0]
    if not target.endswith(".md"):
        return None
    if target.startswith("./docs/"):
        candidate = target[2:]
    elif target.startswith("docs/"):
        candidate = target
    else:
        candidate = f"{PurePosixPath(report_path).parent.as_posix()}/{target}"
    canonical = posixpath.normpath(candidate)
    return canonical if canonical.startswith("docs/") else None


@cache
def _parsed_markdown_link_destinations(markdown: str) -> frozenset[str]:
    """The immutable parse result `_markdown_link_destinations` hands out copies of.

    The parse is pure in its single hashable argument, so identical artifact
    text always yields identical destinations and the CommonMark parse is worth
    doing exactly once per distinct text. A `frozenset` is what gets retained:
    a caller can never reach into the cache and corrupt a later answer.
    """

    destinations = set()
    for token in MarkdownIt("commonmark").parse(markdown):
        for child in token.children or ():
            if child.type != "link_open":
                continue
            if isinstance(href := child.attrGet("href"), str):
                destinations.add(href)
    return frozenset(destinations)


def _markdown_link_destinations(markdown: str) -> set[str]:
    """Destinations after CommonMark unescapes punctuation and HTML entities."""
    return set(_parsed_markdown_link_destinations(markdown))


def _attempt_report_legacy_guide_links(
    path: str, markdown: str, legacy_guides: set[str]
) -> set[str]:
    """Fail closed on any canonical legacy-guide link in an attempt artifact."""
    filename = path.rsplit("/", maxsplit=1)[-1]
    is_attempt_report = (
        "-impl-report-" in filename
        or "-verify-report-" in filename
        or ATTEMPT_REPORT_HEADING.search(markdown) is not None
    )
    if not is_attempt_report:
        return set()
    destinations = {
        match.group(1) for match in ATTEMPT_MARKDOWN_PATH.finditer(markdown)
    } | _markdown_link_destinations(markdown)
    resolved_paths = {
        resolved
        for destination in destinations
        if (resolved := _canonical_attempt_path(destination, report_path=path))
        is not None
    }
    return {
        legacy_guide for legacy_guide in legacy_guides if legacy_guide in resolved_paths
    }


def _migration_legacy_first_guides(predecessors: set[str]) -> set[str]:
    """The one guide member of a three-root migration predecessor package."""
    return {
        predecessor
        for predecessor in predecessors
        if not GOAL_DOC_PATTERN.fullmatch(predecessor)
        and not PARENT_CYCLE_PATH.fullmatch(predecessor)
    }


def _require_unique_active_migration_successors(
    artifacts: Mapping[str, str],
) -> dict[str, set[GoalPackageIdentity]]:
    """Fail closed when any immutable predecessor has two active successor packages.

    Each predecessor path is a key, rather than the rendered three-path row as one
    opaque key. A later artifact therefore cannot evade the guard by dropping one
    legacy path while still claiming to replace another member of the old package.
    """
    paths_by_predecessor: dict[str, dict[GoalPackageIdentity, set[str]]] = {}
    legacy_first_guides: set[str] = set()
    for path, markdown in artifacts.items():
        predecessor_rows = MIGRATION_PREDECESSOR_ROW.findall(markdown)
        if not predecessor_rows:
            continue
        if len(predecessor_rows) != 1:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: {path} must carry exactly one Migration predecessor row"
            )
        active_states = [
            state for state in MIGRATION_ACTIVE_STATE_ROWS if state in markdown
        ]
        if len(active_states) != 1:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: {path} must declare exactly one active successor state"
            )
        predecessors = re.findall(r"`([^`]+)`", predecessor_rows[0])
        if len(predecessors) != 3 or len(set(predecessors)) != 3:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: {path} must name exactly three distinct migration predecessors"
            )
        legacy_first_guides.update(_migration_legacy_first_guides(set(predecessors)))
        surface = _migration_surface(path, markdown)
        identity = _read_goal_package_identity(markdown, surface=surface)
        self_identity_attribute = {
            "goal doc": "goal_doc",
            "first guide": "first_guide",
            "parent cycle": "parent_cycle",
        }[surface]
        if getattr(identity, self_identity_attribute) != path:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: active successor root surface does not self-identify: {path}"
            )
        for predecessor in predecessors:
            paths_by_predecessor.setdefault(predecessor, {}).setdefault(
                identity, set()
            ).add(path)

    for path, markdown in artifacts.items():
        attempted_legacy_guides = _attempt_report_legacy_guide_links(
            path, markdown, legacy_first_guides
        )
        if attempted_legacy_guides:
            raise GoalPackageResolutionBlocked(
                "BLOCKED: legacy first guide has implementation or verification evidence: "
                f"{path} names {', '.join(sorted(attempted_legacy_guides))}"
            )

    successors_by_predecessor: dict[str, set[GoalPackageIdentity]] = {}
    for predecessor, packages in paths_by_predecessor.items():
        if len(packages) != 1:
            raise GoalPackageResolutionBlocked(
                "BLOCKED: Migration predecessor has multiple active successor packages: "
                f"{predecessor}"
            )
        identity, root_paths = next(iter(packages.items()))
        expected_root_paths = {
            identity.goal_doc,
            identity.first_guide,
            identity.parent_cycle,
        }
        if root_paths != expected_root_paths:
            raise GoalPackageResolutionBlocked(
                "BLOCKED: active successor package must contain exactly its three root "
                f"surfaces for migration predecessor: {predecessor}"
            )
        successors_by_predecessor[predecessor] = {identity}
    return successors_by_predecessor


MIGRATION_PREDECESSOR_MARKER = "**Migration predecessor:**"


def goal_sweep_corpus(staged: frozenset[str] | None) -> dict[str, str]:
    """The `docs/impl-guides/*.md` texts the successor sweep judges, by path.

    Whole with no staged subject; narrowed to the pinned LCR roots plus every
    staged `docs/impl-guides/*.md` path otherwise (see the IMPL-6 note where the
    sweep calls this).
    """
    if staged is None:
        candidate_paths = sorted((ROOT / "docs" / "impl-guides").glob("*.md"))
    else:
        required = set(LCR_LEGACY_PACKAGE_PATHS.values()) | set(
            LCR_SUCCESSOR_PACKAGE_PATHS.values()
        )
        wanted = {
            record
            for record in staged
            if record.startswith("docs/impl-guides/") and record.endswith(".md")
        } | required
        candidate_paths = sorted(
            ROOT / record for record in wanted if (ROOT / record).is_file()
        )
    return {
        path.relative_to(ROOT).as_posix(): path.read_text(encoding="utf-8")
        for path in candidate_paths
    }


def migration_verdict(artifacts: Mapping[str, str]) -> str:
    """The successor reader's verdict over `artifacts`: `admitted`, or its refusal."""
    try:
        _require_unique_active_migration_successors(artifacts)
    except GoalPackageResolutionBlocked as refusal:
        return str(refusal)
    return "admitted"


def _goal_package_labels(surface: str) -> dict[str, str]:
    labels = dict(GOAL_PACKAGE_LABELS)
    if surface in {"guide", "first guide", "current guide"}:
        # Guides call the cycle-wide severity floor their `Severity filter`; every
        # other package surface calls the same value `Severity floor`.
        labels["severity_floor"] = "Severity filter"
    return labels


def _is_canonical_impl_guides_path(value: str) -> bool:
    """Accept one normalized, repository-relative Markdown path under impl-guides.

    The resolver works from text that can name future artifacts, so existence is not a
    parsing precondition. It does require a single normal path segment below the
    repository-owned directory: an absolute path, traversal, extra directory, slash
    normalization, or non-Markdown target is not a package identity.
    """
    if not GOAL_PACKAGE_PATH.fullmatch(value) or "\\" in value:
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and path.as_posix() == value
        and path.parts[:2] == ("docs", "impl-guides")
        and len(path.parts) == 3
    )


def _validate_goal_package_value(value: str, *, attribute: str, surface: str) -> None:
    """Reject values that agree textually but cannot identify a legal package root."""
    label = GOAL_PACKAGE_LABELS[attribute]
    if attribute == "severity_floor":
        if value not in SEVERITY_FLOORS:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: {surface} has invalid {label} {value!r}; expected one of "
                "critical, medium, low"
            )
        return
    if attribute == "start_profile":
        if value not in START_PROFILES:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: {surface} has invalid {label} {value!r}; expected one of "
                "default, promoted"
            )
        return

    if attribute == "parent_cycle" and value == STANDALONE_PARENT_CYCLE:
        if surface in STANDALONE_PARENT_CYCLE_SURFACES:
            return
        raise GoalPackageResolutionBlocked(
            f"BLOCKED: {surface} may not use the standalone {label} sentinel"
        )

    if not _is_canonical_impl_guides_path(value):
        raise GoalPackageResolutionBlocked(
            f"BLOCKED: {surface} has invalid {label} path {value!r}; expected a "
            "normalized repository-relative docs/impl-guides/*.md path"
        )
    if attribute == "goal_doc" and not GOAL_DOC_PATTERN.fullmatch(value):
        raise GoalPackageResolutionBlocked(
            f"BLOCKED: {surface} has invalid {label} path {value!r}; expected a "
            "docs/impl-guides/*-goal.md path"
        )
    if attribute == "first_guide" and not FIRST_GUIDE_PATH.fullmatch(value):
        raise GoalPackageResolutionBlocked(
            f"BLOCKED: {surface} has invalid {label} path {value!r}; expected an "
            "iteration-0 impl-guide path"
        )
    if attribute == "parent_cycle" and not PARENT_CYCLE_PATH.fullmatch(value):
        raise GoalPackageResolutionBlocked(
            f"BLOCKED: {surface} has invalid {label} path {value!r}; expected a "
            "review-cycle plan path"
        )


def _read_goal_package_identity(markdown: str, *, surface: str) -> GoalPackageIdentity:
    values: dict[str, str] = {}
    labels = _goal_package_labels(surface)
    for attribute in GOAL_PACKAGE_ATTRIBUTES:
        label = labels[attribute]
        matches = re.findall(
            rf"^(?:-\s+)?\*\*{re.escape(label)}:\*\*\s+(.+?)\s*$",
            markdown,
            re.MULTILINE,
        )
        canonical_label = GOAL_PACKAGE_LABELS[attribute]
        if len(matches) != 1:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: {surface} must carry exactly one {canonical_label} value"
            )
        value = matches[0].strip()
        if value.startswith("`") and value.endswith("`"):
            value = value[1:-1]
        if not value:
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: {surface} has an empty {canonical_label} value"
            )
        _validate_goal_package_value(value, attribute=attribute, surface=surface)
        values[attribute] = value
    return GoalPackageIdentity(
        goal_doc=values["goal_doc"],
        first_guide=values["first_guide"],
        parent_cycle=values["parent_cycle"],
        severity_floor=values["severity_floor"],
        start_profile=values["start_profile"],
    )


def _render_goal_package_identity(
    identity: GoalPackageIdentity, *, surface: str, generation: str
) -> str:
    labels = _goal_package_labels(surface)
    lines = [f"# {generation} second-generation {surface}", ""]
    for attribute in GOAL_PACKAGE_ATTRIBUTES:
        value = getattr(identity, attribute)
        if attribute in {"goal_doc", "first_guide", "parent_cycle"}:
            value = f"`{value}`"
        prefix = "- " if surface.endswith("report") else ""
        lines.append(f"{prefix}**{labels[attribute]}:** {value}")
    return "\n".join(lines)


def _replace_goal_package_value(
    markdown: str,
    *,
    surface: str,
    attribute: str,
    previous: str,
    replacement: str,
) -> str:
    """Mutate one rendered metadata row without changing any other package evidence."""
    label = _goal_package_labels(surface)[attribute]
    previous_rendered = (
        f"`{previous}`"
        if attribute in {"goal_doc", "first_guide", "parent_cycle"}
        else previous
    )
    replacement_rendered = (
        f"`{replacement}`"
        if attribute in {"goal_doc", "first_guide", "parent_cycle"}
        else replacement
    )
    row = re.compile(
        rf"^((?:-\s+)?\*\*{re.escape(label)}:\*\*\s+)"
        rf"{re.escape(previous_rendered)}\s*$",
        re.MULTILINE,
    )
    rewritten, count = row.subn(
        lambda match: f"{match.group(1)}{replacement_rendered}", markdown, count=1
    )
    if count != 1:
        raise AssertionError(
            f"could not mutate one {label} row on {surface}: {previous!r}"
        )
    return rewritten


def _second_generation_artifacts(
    identity: GoalPackageIdentity, *, generation: str
) -> dict[str, str]:
    return {
        surface: _render_goal_package_identity(
            identity, surface=surface, generation=generation
        )
        for surface in SECOND_GENERATION_SURFACES
    }


def _resolve_goal_package_surfaces(
    artifacts: Mapping[str, str], *, surfaces: tuple[str, ...]
) -> GoalPackageIdentity:
    missing_surfaces = set(surfaces) - set(artifacts)
    if missing_surfaces:
        raise GoalPackageResolutionBlocked(
            "BLOCKED: incomplete Goal package surfaces: "
            + ", ".join(sorted(missing_surfaces))
        )
    parsed = {
        surface: _read_goal_package_identity(artifacts[surface], surface=surface)
        for surface in surfaces
    }
    for attribute in GOAL_PACKAGE_ATTRIBUTES:
        values = {getattr(identity, attribute) for identity in parsed.values()}
        if len(values) != 1:
            label = GOAL_PACKAGE_LABELS[attribute]
            raise GoalPackageResolutionBlocked(
                f"BLOCKED: Goal package {label} values disagree"
            )
    return parsed[surfaces[0]]


def _resolve_second_generation_goal_package(
    artifacts: Mapping[str, str],
) -> GoalPackageIdentity:
    return _resolve_goal_package_surfaces(
        artifacts, surfaces=SECOND_GENERATION_SURFACES
    )


def _render_template_goal_package(
    markdown: str, *, surface: str, identity: GoalPackageIdentity
) -> str:
    """Materialize one instruction template and reject a semantic placeholder drift."""
    template_values = GOAL_PACKAGE_TEMPLATE_VALUES[surface]
    labels = _goal_package_labels(surface)
    rendered = markdown
    for attribute in GOAL_PACKAGE_ATTRIBUTES:
        label = labels[attribute]
        placeholder = template_values[attribute]
        marker = f"**{label}:** {placeholder}"
        if rendered.count(marker) != 1:
            raise GoalPackageResolutionBlocked(
                "BLOCKED: "
                f"{surface} template must carry exactly one {GOAL_PACKAGE_LABELS[attribute]} "
                "placeholder"
            )
        rendered = rendered.replace(
            marker,
            f"**{label}:** {getattr(identity, attribute)}",
            1,
        )
    return rendered


def _guide_template_as_emission(markdown: str) -> str:
    """Turn Step 6's documented literal rows into the guide they prescribe."""
    emitted_lines: list[str] = []
    for line in markdown.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("- `**") and stripped.endswith("`"):
            stripped = stripped[3:-1]
        emitted_lines.append(stripped)
    return "\n".join(emitted_lines)


def _fenced_block_after_heading(markdown: str, heading_text: str) -> str:
    """The first fenced block's raw content following the named `##` heading.

    Located through the CommonMark parser `references/finding_guard.py` already
    trusts (`GUARD.PRESET`), never a hardcoded line range: this repository owns no
    rule about what a fence is, and a line range breaks the moment prose above the
    heading changes.
    """
    tokens = MarkdownIt(GUARD.PRESET).parse(markdown)
    after_heading = False
    for index, token in enumerate(tokens):
        if (
            token.type == "heading_open"
            and token.tag == "h2"
            and tokens[index + 1].content == heading_text
        ):
            after_heading = True
            continue
        if not after_heading:
            continue
        if token.type == "heading_open" and token.tag == "h2":
            break
        if token.type == "fence":
            return token.content
    raise AssertionError(f"no fenced block follows the {heading_text!r} heading")


def _tracked_goal_docs() -> list[str] | None:
    """Tracked `docs/impl-guides/*-goal.md` paths, or None with no Git work tree.

    The subject set a worst-case substitution is derived from — never a list of
    filenames someone remembers to update. A goal-doc committed next month with a
    longer path or a wider `BC-n` becomes the new worst case the moment it exists,
    with no edit owed here (this repository's most-recorded guard defect is exactly
    the opposite: a sweep that only ever names the files that happen to be short
    today).
    """
    records = tracked_markdown_records()
    if records is None:
        return None
    return [record for record in records if GOAL_DOC_PATTERN.fullmatch(record)]


def _tracked_goal_condition_artifacts() -> list[str] | None:
    """Tracked emitted `docs/impl-guides/*-goal-condition.txt` paths, or None with no
    Git work tree.

    IV-04: `tracked_markdown_records()` runs `git ls-files -z -- '*.md'`, so it
    cannot supply this `.txt` subject set — bolting this class onto it either finds
    nothing (a silent pass) or forces widening a helper five other modules depend
    on. This repeats that helper's own `-z` shape instead (never line splitting;
    CLAUDE.md documents why: a space or non-ASCII path is silently mangled),
    against every tracked path, filtered by a compiled path pattern — the
    `_tracked_goal_docs` shape above. Derived, not listed: an emitted artifact
    committed next month becomes the new subject the moment it exists, with no
    edit owed here.
    """
    listed = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", "docs/impl-guides/*"],
        check=False,
        capture_output=True,
        text=True,
    )
    if listed.returncode:
        return None
    records = [record for record in listed.stdout.split("\0") if record]
    return [
        record for record in records if GOAL_CONDITION_ARTIFACT_PATTERN.search(record)
    ]


def _worst_case_substitutions(goal_docs: list[str]) -> dict[str, str]:
    longest_path = max(goal_docs, key=len)

    max_bc = 0
    for record in goal_docs:
        text = (ROOT / record).read_text(encoding="utf-8")
        for match in BC_ID.finditer(text):
            max_bc = max(max_bc, int(match.group(1)))
    if not max_bc:
        raise AssertionError(
            "no BC-n business-acceptance-criterion id in any tracked goal-doc"
        )

    return {
        "{GOAL-DOC PATH}": longest_path,
        "{BC-1..BC-n}": f"BC-1..BC-{max_bc}",
        # Price a non-default two-digit plan and the literal next attempt rather
        # than silently reintroducing the old fixed five-round wording.
        "{N}": "12",
        "{N + 1}": "13",
    }


class GoalConditionLengthContractTests(unittest.TestCase):
    """IMPL-7 — the published condition-string template, measured against its ceiling."""

    goal_loop_text: ClassVar[str]
    template: ClassVar[str]

    @classmethod
    def setUpClass(cls) -> None:
        cls.goal_loop_text = GOAL_LOOP_REFERENCE.read_text(encoding="utf-8")
        cls.template = _fenced_block_after_heading(
            cls.goal_loop_text, "Condition-string template"
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_filled_condition_template_stays_under_the_bound(self) -> None:
        # IMPL-6: the worst case is a MAX over every tracked goal-doc, not a
        # per-artifact reading — narrowing it to one staged doc would silently
        # understate the true worst case (this repository's recorded guard-defect
        # shape). This floor stays ungated, exactly like the report-reader's own
        # `sweeping_the_whole_corpus()`-guarded floors: it runs whole in the
        # whole-tree gate and is skipped, worded, in the staged gate.
        if not sweeping_the_whole_corpus():
            self.skipTest(
                "the worst-case substitution is a MAX over the whole tracked "
                "goal-doc corpus and cannot be narrowed to one staged artifact "
                "without understating it; this floor runs in the whole-tree gate"
            )
        goal_docs = _tracked_goal_docs()
        if not goal_docs:
            self.skipTest("no tracked goal-doc to derive worst-case substitutions from")
        substitutions = _worst_case_substitutions(goal_docs)
        filled = self.template
        for placeholder, value in substitutions.items():
            filled = filled.replace(placeholder, value)
        leftover = re.findall(r"\{[^}]*\}", filled)
        self.assertEqual(
            leftover,
            [],
            f"the template gained a placeholder this test does not fill: {leftover}",
        )
        self.assertIn("card/non-converging subject/paperwork gate,", filled)
        self.assertNotIn("binarną pętlę", filled)
        self.assertLess(
            len(filled),
            GOAL_CONDITION_CHAR_BOUND,
            f"the filled condition string is {len(filled)} chars against a "
            f"{GOAL_CONDITION_CHAR_BOUND}-char bound, substituting {substitutions!r}. "
            "A template this close to (or over) the ceiling is the finding landing, "
            "not a reason to loosen the substitution — record the measured figure.",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bloated_filled_template_is_caught(self) -> None:
        """Control case, entirely in memory: proves the assertion above can fail, so
        it is not this repository's recorded guard-defect shape 2 (a sweep that only
        ever sees already-clean subjects). `references/goal-loop.md` on disk is never
        touched — this pads a copy of the fence content held in a local variable."""
        bloated = self.template + ("padding " * 600)
        for placeholder, value in {
            "{GOAL-DOC PATH}": "x" * 200,
            "{BC-1..BC-n}": "BC-1..BC-99",
            "{N}": "5",
            "{N + 1}": "6",
            "{K}": "2",
        }.items():
            bloated = bloated.replace(placeholder, value)
        self.assertGreater(len(bloated), GOAL_CONDITION_CHAR_BOUND)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_tracked_goal_condition_artifacts_stay_under_the_bound(self) -> None:
        """IV-04: the class the finding named — an *emitted* condition string, not
        the template above. `grep -rn "goal-condition" tests/` returned zero
        matches before this test existed; this is that sweep."""
        artifacts = _tracked_goal_condition_artifacts()
        if artifacts is None:
            self.skipTest(
                "no Git work tree; cannot enumerate emitted goal-condition artifacts"
            )
        # IMPL-6: the "pattern still matches" floor is a property of the sweep
        # itself, so it stays ungated (whole-tree only); the per-artifact loop
        # below is narrowed to the bound staged subject.
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(artifacts),
                0,
                "no tracked docs/impl-guides/*-goal-condition.txt artifact found — a "
                "pattern that quietly stopped matching must fail here, not pass on "
                "nothing",
            )
        staged = staged_subject_paths()
        if staged is not None:
            artifacts = [record for record in artifacts if record in staged]
            if not artifacts:
                self.skipTest(
                    f"staged subject {sorted(staged)} names no tracked "
                    "docs/impl-guides/*-goal-condition.txt artifact this sweep can "
                    "speak about"
                )
        for record in artifacts:
            text = (ROOT / record).read_text(encoding="utf-8")
            self.assertLess(
                len(text),
                GOAL_CONDITION_CHAR_BOUND,
                f"{record} is {len(text)} chars against the "
                f"{GOAL_CONDITION_CHAR_BOUND}-char bound `/goal` enforces on the "
                "emitted condition string",
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bloated_tracked_artifact_would_be_caught(self) -> None:
        """Control case, entirely in memory: proves the sweep above is capable of
        failing on an oversized *emitted* condition string, not only on the
        template — this repository's recorded guard-defect shape 2 is a sweep that
        only ever sees already-clean subjects. No committed artifact under `docs/`
        is read-modified; this pads a copy of the template held in a local
        variable, exactly as `test_a_bloated_filled_template_is_caught` does above."""
        bloated = self.template + ("padding " * 600)
        self.assertGreater(len(bloated), GOAL_CONDITION_CHAR_BOUND)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_char_bound_has_exactly_one_home(self) -> None:
        # OP-01: `grep -rn "4000" tests/` returned zero matches, and
        # `review-cycle/SKILL.md` states the number nowhere despite citing the
        # reference seven times — correct, because a second literal is a second thing
        # to drift. This is the sweep that would catch a second one appearing anywhere
        # in the active instructions; same shape, same exclusions (`tests/`, `docs/`,
        # `CHANGELOG.md`) as the uplift, effort and probe-concurrency one-home sweeps
        # in tests/test_runtime_execution_contract.py.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        staged = staged_subject_paths()
        if staged is None:
            self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        else:
            # IMPL-6: narrowed to the staged subject, by exact record. The "at
            # least 20 files" floor is a property of the whole corpus and is
            # skipped here rather than asserted against a one-file subject.
            paths = [
                path for path in paths if path.relative_to(ROOT).as_posix() in staged
            ]
            if not paths:
                self.skipTest(
                    f"staged subject {sorted(staged)} names no active-instruction "
                    "markdown this sweep can speak about"
                )
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            if BOUND_WORDING.search(path.read_text(encoding="utf-8"))
        )
        if staged is None:
            self.assertEqual(homes, ["references/goal-loop.md"])
        else:
            # Narrowed to a subset of the corpus, so the reference's own absence
            # from a one-file subject is not itself a defect — only a home this
            # bound does not expect is.
            unexpected_homes = [
                home for home in homes if home != "references/goal-loop.md"
            ]
            self.assertEqual(
                unexpected_homes,
                [],
                f"the char bound's wording appears in {unexpected_homes}, which is "
                "not references/goal-loop.md",
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_goal_loop_reference_states_the_bound_the_constant_carries(self) -> None:
        # Provenance, both ways: this constant is not invented, and a harness change
        # that updates the reference but not this file (or the reverse) fails loudly
        # here instead of drifting apart silently.
        self.assertEqual(
            len(BOUND_WORDING.findall(self.goal_loop_text)),
            2,
            "references/goal-loop.md is expected to state the bound twice (:11, :88); "
            "a different count means either the harness's own limit changed and this "
            f"file's {GOAL_CONDITION_CHAR_BOUND} constant is now stale, or the "
            "reference dropped one of its two statements",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_review_cycle_states_the_reason_without_the_number(self) -> None:
        text = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        self.assertNotRegex(
            text,
            BOUND_WORDING,
            "review-cycle/SKILL.md restates the literal bound; citing "
            "references/goal-loop.md is the correct inheritance and a second literal "
            "is a second thing to drift "
            "(docs/audits/operator-findings-20260806-1540.md#OP-01)",
        )
        collapsed = " ".join(text.split())
        self.assertRegex(
            collapsed,
            re.compile(
                r"(whole pipeline|more content than|carries.{0,40}than).{0,160}"
                r"(ceiling|same bound|bound that reference)",
                re.IGNORECASE,
            ),
            "review-cycle/SKILL.md should say, in its own words, why its condition "
            "string is the sharper case against the same ceiling goal-loop.md "
            "states — a reason, not a number",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_impl_guide_goal_summary_keeps_outcome_after_cumulative_clean(self) -> None:
        planner = " ".join(
            (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "optional scoped outcome on each current verification's explicitly "
            "verified subset alongside repair",
            planner,
        )
        self.assertRegex(
            planner,
            re.compile(
                r"cumulative clean.{0,80}fresh closing outcome-review"
                r".{0,80}business-verify"
            ),
        )
        self.assertLess(
            planner.index("fresh impl-verify"), planner.index("cumulative clean")
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_goal_profile_is_recorded_and_preserved_without_inference(self) -> None:
        self.assertIn(
            "**Start profile:** {default | promoted, copied from the first guide}",
            self.goal_loop_text,
        )
        collapsed = " ".join(self.goal_loop_text.split())
        self.assertIn(
            "Every `/impl-guide` IV, EFF, or full re-plan copies this Goal doc, First "
            "guide, Parent cycle, severity floor, and Start profile onto the new guide",
            collapsed,
        )
        condition_match = re.search(
            r"Re-plan przez /impl-guide kopiuje [^.]+\.", self.template
        )
        self.assertIsNotNone(condition_match)
        assert condition_match is not None
        condition_sentence = condition_match.group(0)
        identity_clause, profile_clause = condition_sentence.split(";", 1)
        for identity_field in (
            "goal_doc",
            "first_guide",
            "parent_cycle",
            "severity_floor",
            "start_profile",
        ):
            with self.subTest(condition_field=identity_field):
                self.assertEqual(identity_clause.count(identity_field), 1)
        self.assertIn(
            "--runtime-profile promoted tylko gdy start_profile=promoted",
            profile_clause,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_second_generation_verification_resume_resolves_original_goal_package(
        self,
    ) -> None:
        planner_text = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        templates = {
            "goal doc": _fenced_block_after_heading(
                self.goal_loop_text, "Goal-doc template"
            ),
            "guide": section_body(planner_text, "### Step 6: Save and display"),
            "implementation report": next(
                block
                for block in markdown_blocks(ROOT / "start-impl" / "SKILL.md")
                if "# Implementation Report" in block
            ),
            "verification report": next(
                block
                for block in markdown_blocks(ROOT / "impl-verify" / "SKILL.md")
                if "# Implementation Verification Report" in block
            ),
            "parent cycle": next(
                block
                for block in markdown_blocks(REVIEW_CYCLE_SKILL)
                if "# Cycle plan" in block
            ),
        }
        expected_labels = {
            surface: tuple(_goal_package_labels(surface).values())
            for surface in templates
        }
        for surface, body in templates.items():
            with self.subTest(surface=surface):
                for label in expected_labels[surface]:
                    self.assertIn(f"**{label}:**", body)

        stable_identity = GoalPackageIdentity(
            goal_doc="docs/impl-guides/original-impl-guide-goal.md",
            first_guide="docs/impl-guides/original-impl-guide.md",
            parent_cycle="docs/impl-guides/review-cycle-delivery-original.md",
            severity_floor="medium",
            start_profile="promoted",
        )
        rendered_templates = {
            surface: _render_template_goal_package(
                body, surface=surface, identity=stable_identity
            )
            for surface, body in templates.items()
        }
        rendered_guide = _guide_template_as_emission(rendered_templates["guide"])
        rendered_second_generation = {
            "goal doc": rendered_templates["goal doc"],
            "first guide": rendered_guide,
            "parent cycle": rendered_templates["parent cycle"],
            "current guide": rendered_guide,
            "implementation report": rendered_templates["implementation report"],
            "verification report": rendered_templates["verification report"],
        }
        self.assertEqual(
            _resolve_second_generation_goal_package(rendered_second_generation),
            stable_identity,
        )

        # A unanimous tuple is not proof of a valid tuple: every value has a closed
        # vocabulary or a repository-owned path grammar before equality is considered.
        invalid_unanimous_values = {
            "goal_doc": "../outside-goal.md",
            "first_guide": "docs/impl-guides/not-a-guide.md",
            "parent_cycle": "docs/impl-guides/not-a-review-cycle.md",
            "severity_floor": "urgent",
            "start_profile": "standard",
        }
        for attribute, invalid_value in invalid_unanimous_values.items():
            invalid_identity = replace(stable_identity, **{attribute: invalid_value})
            invalid_artifacts = _second_generation_artifacts(
                invalid_identity, generation="invalid unanimous tuple"
            )
            with (
                self.subTest(
                    invalid_unanimous_attribute=GOAL_PACKAGE_LABELS[attribute],
                    invalid_value=invalid_value,
                ),
                self.assertRaisesRegex(
                    GoalPackageResolutionBlocked,
                    rf"BLOCKED:.*{re.escape(GOAL_PACKAGE_LABELS[attribute])}",
                ),
            ):
                _resolve_second_generation_goal_package(invalid_artifacts)

        standalone_identity = replace(
            stable_identity, parent_cycle=STANDALONE_PARENT_CYCLE
        )
        for surface in STANDALONE_PARENT_CYCLE_SURFACES:
            with self.subTest(standalone_parent_surface=surface):
                self.assertEqual(
                    _read_goal_package_identity(
                        _render_goal_package_identity(
                            standalone_identity,
                            surface=surface,
                            generation="standalone",
                        ),
                        surface=surface,
                    ).parent_cycle,
                    STANDALONE_PARENT_CYCLE,
                )
        for surface in ("parent cycle", "implementation report", "verification report"):
            with (
                self.subTest(rejected_standalone_parent_surface=surface),
                self.assertRaisesRegex(
                    GoalPackageResolutionBlocked,
                    r"BLOCKED:.*standalone Parent cycle sentinel",
                ),
            ):
                _read_goal_package_identity(
                    _render_goal_package_identity(
                        standalone_identity,
                        surface=surface,
                        generation="invalid standalone sentinel",
                    ),
                    surface=surface,
                )

        wrong_goal_doc_placeholder = templates["goal doc"].replace(
            "**Goal doc:** {this exact goal-doc path}",
            "**Goal doc:** {path to the iteration-0 impl-guide}",
            1,
        )
        with self.assertRaisesRegex(
            GoalPackageResolutionBlocked,
            r"BLOCKED: goal doc template.*Goal doc placeholder",
        ):
            _render_template_goal_package(
                wrong_goal_doc_placeholder,
                surface="goal doc",
                identity=stable_identity,
            )

        wrong_tuple_wording = templates["verification report"].replace(
            "**Start profile:** {exact package profile}",
            "**Start profile:** {package profile}",
            1,
        )
        with self.assertRaisesRegex(
            GoalPackageResolutionBlocked,
            r"BLOCKED: verification report template.*Start profile placeholder",
        ):
            _render_template_goal_package(
                wrong_tuple_wording,
                surface="verification report",
                identity=stable_identity,
            )

        wrong_rendered_tuple = dict(rendered_second_generation)
        wrong_rendered_tuple["implementation report"] = wrong_rendered_tuple[
            "implementation report"
        ].replace(
            stable_identity.goal_doc,
            GOAL_PACKAGE_MISMATCH_VALUES["goal_doc"],
            1,
        )
        with self.assertRaisesRegex(
            GoalPackageResolutionBlocked,
            r"BLOCKED: Goal package Goal doc values disagree",
        ):
            _resolve_second_generation_goal_package(wrong_rendered_tuple)

        for generation in ("IV", "EFF", "full"):
            artifacts = _second_generation_artifacts(
                stable_identity, generation=generation
            )
            with self.subTest(generation=generation, case="equal"):
                self.assertEqual(
                    _resolve_second_generation_goal_package(artifacts),
                    stable_identity,
                )

            for surface in SECOND_GENERATION_SURFACES:
                for attribute in GOAL_PACKAGE_ATTRIBUTES:
                    mismatched_identity = replace(
                        stable_identity,
                        **{attribute: GOAL_PACKAGE_MISMATCH_VALUES[attribute]},
                    )
                    mismatched_artifacts = dict(artifacts)
                    mismatched_artifacts[surface] = _render_goal_package_identity(
                        mismatched_identity,
                        surface=surface,
                        generation=generation,
                    )
                    with (
                        self.subTest(
                            generation=generation,
                            surface=surface,
                            mismatch=GOAL_PACKAGE_LABELS[attribute],
                        ),
                        self.assertRaisesRegex(
                            GoalPackageResolutionBlocked,
                            rf"BLOCKED:.*{re.escape(GOAL_PACKAGE_LABELS[attribute])}",
                        ),
                    ):
                        _resolve_second_generation_goal_package(mismatched_artifacts)

        planner = " ".join(
            (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        loop = " ".join(self.goal_loop_text.split())
        self.assertIn("five-value identity", planner)
        self.assertIn("copied byte-for-byte by a verification report", planner)
        self.assertIn(
            "The parent plan proves the stable package and never needs to pre-name later guides",
            loop,
        )
        self.assertIn(
            "A second-generation guide/report missing or disagreeing on any identity field "
            "is `BLOCKED`",
            loop,
        )
        self.assertIn(
            "Goal doc, First guide, Parent cycle, Severity floor, and Start profile",
            loop,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_unattempted_lcr_package_has_an_explicit_canonical_successor(self) -> None:
        """LCR-05: repair package shape by reissuing, never rewriting 11:55 history."""
        goal_loop = " ".join(self.goal_loop_text.split())
        planner = " ".join(
            (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        verifier = " ".join(
            (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        for obligation in (
            "Legacy unattempted-package migration",
            "has **no** implementation or verification report naming it",
            "one minute-stamped successor **guide, Goal doc, and parent cycle plan**",
            "Do not edit, delete, overlay, or silently discover around the predecessor",
            "replacement would create competing card histories",
        ):
            with self.subTest(obligation=obligation):
                self.assertIn(obligation, goal_loop)
        self.assertIn("explicit `goal-loop.md` migration", planner)
        self.assertIn(
            "If an attempted package has malformed metadata, read `references/package-intake.md`",
            executor,
        )
        self.assertIn("replay must pass before execution", executor)
        self.assertIn(
            "only a successor migration may replace an unattempted legacy package",
            verifier,
        )

        expected = GoalPackageIdentity(
            goal_doc=LCR_SUCCESSOR_PACKAGE_PATHS["goal doc"],
            first_guide=LCR_SUCCESSOR_PACKAGE_PATHS["first guide"],
            parent_cycle=LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"],
            severity_floor="low",
            start_profile="default",
        )
        successor = {
            surface: (ROOT / path).read_text(encoding="utf-8")
            for surface, path in LCR_SUCCESSOR_PACKAGE_PATHS.items()
        }
        self.assertEqual(
            _resolve_goal_package_surfaces(
                successor, surfaces=FIRST_GENERATION_SURFACES
            ),
            expected,
        )
        successor_card_sources = re.findall(
            r"^\*\*Source:\*\*\s+`([^`]+#LCR-\d+)`\s*$",
            successor["first guide"],
            re.MULTILINE,
        )
        expected_card_sources = {
            f"docs/audits/latest-changes-review-20260816-0922.md#LCR-{number:02d}"
            for number in range(1, 12)
        }
        self.assertEqual(set(successor_card_sources), expected_card_sources)
        self.assertEqual(
            len(successor_card_sources),
            len(expected_card_sources),
            "the successor guide must carry each original LCR source exactly once",
        )
        for surface, text in successor.items():
            with self.subTest(surface=surface):
                self.assertEqual(text.count("**Migration predecessor:**"), 1)
                for legacy_path in LCR_LEGACY_PACKAGE_PATHS.values():
                    self.assertIn(f"`{legacy_path}`", text)
                state_row = (
                    "**Status:** active successor; predecessor package superseded before any attempt"
                    if surface == "parent cycle"
                    else "**Migration state:** active successor; predecessor is unattempted and never executable"
                )
                self.assertIn(state_row, text)

        legacy = {
            surface: (ROOT / path).read_text(encoding="utf-8")
            for surface, path in LCR_LEGACY_PACKAGE_PATHS.items()
        }
        with self.assertRaisesRegex(
            GoalPackageResolutionBlocked,
            r"BLOCKED: .* must carry exactly one (Goal doc|First guide|Parent cycle) value",
        ):
            _resolve_goal_package_surfaces(legacy, surfaces=FIRST_GENERATION_SURFACES)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_lcr_successor_execution_plan_has_single_tier_waves_and_serial_handoff(
        self,
    ) -> None:
        """The active guide cannot reintroduce a mixed runtime wave or unsafe ownership."""
        guide = (ROOT / LCR_SUCCESSOR_PACKAGE_PATHS["first guide"]).read_text(
            encoding="utf-8"
        )
        plan = section_body(guide, "## Execution plan")

        table_rows = re.findall(
            r"^\|\s*(\d+)\s*\|\s*[^|]+\|\s*[^|]+\|\s*[^|]+\|\s*"
            r"(economy|standard|high)\s*\|\s*(default|promoted)\s*\|",
            plan,
            re.MULTILINE,
        )
        wave_assignments = {
            int(wave): (tier, profile) for wave, tier, profile in table_rows
        }
        self.assertEqual(len(table_rows), len(wave_assignments))
        self.assertEqual(
            wave_assignments,
            {
                1: ("standard", "default"),
                2: ("high", "default"),
                3: ("high", "default"),
                4: ("high", "default"),
            },
        )

        workstreams_by_wave: dict[int, list[str]] = {}
        current_wave: int | None = None
        current_workstream: list[str] | None = None

        def flush_workstream() -> None:
            nonlocal current_workstream
            if current_wave is not None and current_workstream is not None:
                workstreams_by_wave.setdefault(current_wave, []).append(
                    " ".join(current_workstream)
                )
            current_workstream = None

        for line in plan.splitlines():
            if heading := re.match(r"^### Guide execution wave (\d+)\b", line):
                flush_workstream()
                current_wave = int(heading.group(1))
            elif line.startswith(("- **Agent ", "- **Orchestrator ")):
                flush_workstream()
                current_workstream = [line.strip()]
            elif (
                current_workstream is not None
                and line.startswith("  ")
                and line.strip()
            ):
                current_workstream.append(line.strip())
            else:
                flush_workstream()
        flush_workstream()

        expected_workstreams = {
            "A": (
                "launched",
                2,
                "IMPL-01",
                "high",
                frozenset(
                    {
                        "references/review-cycle-phase-contract.py",
                        "references/prototype-delivery-phase-machine.md",
                        "tests/test_review_cycle_phase_contract.py",
                    }
                ),
            ),
            "B": (
                "orchestrator",
                3,
                "IMPL-02",
                "high",
                frozenset(
                    {
                        "AGENTS.md",
                        "CLAUDE.md",
                        "impl-guide/SKILL.md",
                        "impl-verify/SKILL.md",
                        "references/goal-loop.md",
                        "references/review-cycle-change-entry.md",
                        "references/runtime-execution.md",
                        "review-cycle/SKILL.md",
                        "start-impl/SKILL.md",
                        "tests/test_goal_loop_contract.py",
                        "tests/test_review_cycle_change_brief_contract.py",
                        "tests/test_runtime_execution_contract.py",
                    }
                ),
            ),
            "C": (
                "launched",
                1,
                "IMPL-03",
                "standard",
                frozenset(
                    {
                        "tests/contract_support.py",
                        "tests/test_report_content_contract.py",
                        "tests/test_runtime_execution_contract.py",
                    }
                ),
            ),
            "D": (
                "launched",
                1,
                "IMPL-04",
                "standard",
                frozenset(
                    {
                        "tests/fixtures/skill-behaviour/context-budget.json",
                        "tests/fixtures/skill-behaviour/families.json",
                        "tests/fixtures/skill-behaviour/routing-briefs.json",
                        "tests/test_skill_behaviour.py",
                        "tests/test_skill_payload_budget.py",
                        "tools/skill_payload_budget.py",
                    }
                ),
            ),
        }
        actual_workstreams: dict[str, tuple[str, int, str, str, frozenset[str]]] = {}
        entry_pattern = re.compile(
            r"^- \*\*((?:Agent \d+)|Orchestrator) — Workstream ([A-D]):.*?\*\* — "
            r"(IMPL-\d+) — files: (.*?) — complexity: [SML] — reasoning: "
            r"(economy|standard|high)( — execution: orchestrator-owned sequential)?$"
        )
        for wave, workstreams in workstreams_by_wave.items():
            for workstream_entry in workstreams:
                match = entry_pattern.match(workstream_entry)
                self.assertIsNotNone(match, workstream_entry)
                assert match is not None
                actor, workstream, card, file_list, tier, execution = match.groups()
                actor_kind = "orchestrator" if actor == "Orchestrator" else "launched"
                paths = frozenset(re.findall(r"`([^`]+)`", file_list))
                self.assertTrue(paths, f"Workstream {workstream} has no owned paths")
                self.assertTrue(
                    all("*" not in path for path in paths),
                    f"Workstream {workstream} uses a non-exact file pattern",
                )
                self.assertEqual(
                    execution,
                    " — execution: orchestrator-owned sequential"
                    if actor_kind == "orchestrator"
                    else None,
                )
                actual_workstreams[workstream] = (
                    actor_kind,
                    wave,
                    card,
                    tier,
                    paths,
                )

        self.assertEqual(actual_workstreams, expected_workstreams)
        for workstream, (_, wave, _, tier, _) in actual_workstreams.items():
            with self.subTest(workstream=workstream):
                self.assertEqual((tier, "default"), wave_assignments[wave])

        paths_by_wave: dict[int, set[str]] = {}
        path_owners: dict[str, set[str]] = {}
        for workstream, (_, wave, _, _, paths) in actual_workstreams.items():
            overlap = paths_by_wave.setdefault(wave, set()) & paths
            self.assertEqual(
                overlap,
                set(),
                f"concurrent wave {wave} has overlapping ownership: {overlap}",
            )
            paths_by_wave[wave].update(paths)
            for path in paths:
                path_owners.setdefault(path, set()).add(workstream)

        self.assertEqual(
            {path: owners for path, owners in path_owners.items() if len(owners) > 1},
            {"tests/test_runtime_execution_contract.py": {"B", "C"}},
        )
        self.assertLess(actual_workstreams["C"][1], actual_workstreams["B"][1])

        reserved_paths = {"AGENTS.md", "CLAUDE.md"}
        self.assertEqual(actual_workstreams["B"][0], "orchestrator")
        self.assertTrue(reserved_paths <= actual_workstreams["B"][-1])
        for workstream, (actor, _, _, _, paths) in actual_workstreams.items():
            if actor == "launched":
                with self.subTest(launched_workstream=workstream):
                    self.assertEqual(reserved_paths & paths, set())

        self.assertIn("one deliberate serial handoff", plan)
        self.assertIn("orchestrator-owned and sequential, never a launched agent", plan)
        self.assertIn("It is never owned by two live agents.", " ".join(plan.split()))

        shared_directory = section_body(
            (ROOT / "references/runtime-execution.md").read_text(encoding="utf-8"),
            "## Shared working directory",
        )
        for path in reserved_paths:
            with self.subTest(shared_directory_reserved_path=path):
                self.assertIn(f"`{path}`", shared_directory)

        parent_plan = (ROOT / LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"]).read_text(
            encoding="utf-8"
        )
        self.assertIn("`2 + 3 = 5` sessions", parent_plan)
        self.assertIn("orchestrator-owned IMPL-02", parent_plan)
        self.assertIn("three launched card workstreams", parent_plan)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_lcr_successor_run_plan_has_one_activated_direct_driver_package(
        self,
    ) -> None:
        """The executable successor cannot degrade into a metadata-only plan."""
        plan_path = ROOT / LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"]
        plan = plan_path.read_text(encoding="utf-8")
        activation = section_body(plan, "## Goal package and activation")
        required_sections = (
            "## Scope",
            "## Steps",
            "## Runtime checkpoints",
            "## Delivery phase snapshot",
            "## Goal package and activation",
            "## Termination",
            "## Open set at emission",
            "## Operator gates",
            "## Cost",
            "## Iteration ledger — one row per open-set observation, printed into the reply as it runs",
        )
        for heading in required_sections:
            with self.subTest(heading=heading):
                self.assertEqual(plan.count(heading), 1)

        self.assertIn("**Execution mode:** run", plan)
        self.assertIn("**Loop driver:** direct phase driver", plan)
        self.assertIn("**Goal loop available:** no", plan)
        self.assertIn(
            "Review Cycle **activates the direct phase driver\nnow**", activation
        )
        self.assertIn("without another\noperator prompt", activation)
        matches = re.findall(
            r"^~~~text\n(.*?)^~~~$", activation, re.MULTILINE | re.DOTALL
        )
        self.assertEqual(
            len(matches), 1, "the successor plan needs one exact condition"
        )
        condition = matches[0]
        self.assertLess(len(condition), GOAL_CONDITION_CHAR_BOUND)
        self.assertNotRegex(condition, re.compile(r"\{[^}]+\}"))
        for token in (
            "Goal jest niedostępny",
            "bezpośredni phase driver",
            LCR_SUCCESSOR_PACKAGE_PATHS["goal doc"],
            LCR_SUCCESSOR_PACKAGE_PATHS["first guide"],
            LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"],
            "references/prototype-delivery-phase-machine.md",
            "references/review-cycle-phase-contract.py",
            "begin_implementation_attempt",
            "/start-impl",
            "/impl-verify <current-guide> <exact-impl-report>",
            "references/untrusted-content.md",
            "O(n)",
            "left(n)",
            "entered(n)",
            "/outcome-review",
            "BC-1..BC-4",
            "state=success",
            "state=BLOCKED",
            "proposed decision row (`rejected`, `discharged` lub `landed`)",
            "version bump",
            "scope change",
            "decision-needed card",
            "recurrence/non-convergence",
        ):
            with self.subTest(condition_token=token):
                self.assertIn(token, condition)

        exact_target_refs = [
            f"docs/audits/latest-changes-review-20260816-0922.md#LCR-{number:02d}"
            for number in range(1, 12)
        ]
        snapshot = section_body(plan, "## Delivery phase snapshot")
        self.assertIn("O(0): exact ordered 213-ref output", snapshot)
        self.assertIn("left(0): []", snapshot)
        self.assertIn("entered(0): []", snapshot)
        for ref in exact_target_refs:
            with self.subTest(snapshot_ref=ref):
                self.assertIn(ref, snapshot)

        # IMPL-6: 636 files live under docs/impl-guides/ at this writing, and
        # re-globbing and re-reading all of them on every staged-gate dispatch is
        # exactly the whole-corpus cost this guide exists to remove. The pinned
        # LCR legacy and successor roots below are always required — the
        # assertions that follow depend on them being present in the corpus fed
        # to `_require_unique_active_migration_successors` — so when a staged
        # subject is bound, the corpus this test reads narrows to exactly those
        # required roots plus whatever `docs/impl-guides/*.md` path was staged,
        # never the full directory. This still exercises the real check a newly
        # staged guide is judged by: if the staged file's own "**Migration
        # predecessor:**" row conflicted with one of the pinned predecessors
        # below, `_require_unique_active_migration_successors` would raise here,
        # unguarded, exactly as it does today over the full corpus.
        all_impl_guide_artifacts = goal_sweep_corpus(staged_subject_paths())
        migration_artifacts = {
            path: markdown
            for path, markdown in all_impl_guide_artifacts.items()
            if MIGRATION_PREDECESSOR_MARKER in markdown
        }
        successors = _require_unique_active_migration_successors(
            all_impl_guide_artifacts
        )
        expected_identity = GoalPackageIdentity(
            goal_doc=LCR_SUCCESSOR_PACKAGE_PATHS["goal doc"],
            first_guide=LCR_SUCCESSOR_PACKAGE_PATHS["first guide"],
            parent_cycle=LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"],
            severity_floor="low",
            start_profile="default",
        )
        for predecessor in LCR_LEGACY_PACKAGE_PATHS.values():
            with self.subTest(predecessor=predecessor):
                self.assertEqual(successors[predecessor], {expected_identity})

        # These are the real successor roots, copied in memory. Making every surface
        # agree on an invalid value must still block before a migration can activate.
        for attribute, invalid_value in {
            "goal_doc": "../outside-goal.md",
            "first_guide": "docs/impl-guides/not-a-guide.md",
            "parent_cycle": STANDALONE_PARENT_CYCLE,
            "severity_floor": "urgent",
            "start_profile": "standard",
        }.items():
            invalid_migration = {
                path: (
                    _replace_goal_package_value(
                        markdown,
                        surface=_migration_surface(path, markdown),
                        attribute=attribute,
                        previous=getattr(expected_identity, attribute),
                        replacement=invalid_value,
                    )
                    if path in migration_artifacts
                    else markdown
                )
                for path, markdown in all_impl_guide_artifacts.items()
            }
            with (
                self.subTest(
                    migration_invalid_attribute=GOAL_PACKAGE_LABELS[attribute],
                    migration_invalid_value=invalid_value,
                ),
                self.assertRaisesRegex(
                    GoalPackageResolutionBlocked,
                    rf"BLOCKED:.*{re.escape(GOAL_PACKAGE_LABELS[attribute])}",
                ),
            ):
                _require_unique_active_migration_successors(invalid_migration)

        legacy_guide = LCR_LEGACY_PACKAGE_PATHS["first guide"]
        legacy_guide_name = PurePosixPath(legacy_guide).name
        encoded_legacy_guide_name = legacy_guide_name.replace("-", "%2D")
        escaped_legacy_guide = legacy_guide.replace("-", r"\-")
        entity_legacy_guide = legacy_guide.replace("/", "&#x2F;").replace("-", "&#45;")
        for report_path, report_markdown in {
            "docs/impl-guides/synthetic-legacy-impl-report-20260816-1315.md": (
                "# Implementation Report — synthetic legacy attempt\n\n"
                f"- **Source guide:** `{legacy_guide}`\n"
            ),
            "docs/impl-guides/synthetic-legacy-verify-report-20260816-1315.md": (
                "# Implementation Verification Report — synthetic legacy attempt\n\n"
                f"- **Impl guides:** `{legacy_guide}`, `docs/impl-guides/other-impl-guide.md`\n"
            ),
            "docs/impl-guides/synthetic-relative-legacy-impl-report-20260816-1315.md": (
                "# Implementation Report — synthetic legacy attempt\n\n"
                f"- **Source guide:** [legacy](./{legacy_guide})\n"
            ),
            "docs/impl-guides/synthetic-basename-legacy-verify-report-20260816-1315.md": (
                "# Implementation Verification Report — synthetic legacy attempt\n\n"
                f"- **Impl guides:** [legacy]({legacy_guide_name})\n"
            ),
            "docs/impl-guides/synthetic-frontmatter-legacy-attempt.md": (
                "---\nkind: synthetic\n---\n\n"
                "  # Implementation Report — synthetic legacy attempt\n\n"
                f"- **Source guide:** [legacy](./{encoded_legacy_guide_name})\n"
            ),
            "docs/impl-guides/synthetic-escaped-link-legacy-attempt.md": (
                "# Implementation Report — synthetic legacy attempt\n\n"
                f"- **Source guide:** [legacy]({escaped_legacy_guide})\n"
            ),
            "docs/impl-guides/synthetic-entity-link-legacy-attempt.md": (
                "# Implementation Report — synthetic legacy attempt\n\n"
                f"- **Source guide:** [legacy]({entity_legacy_guide})\n"
            ),
        }.items():
            attempted_legacy_artifacts = dict(all_impl_guide_artifacts)
            attempted_legacy_artifacts[report_path] = report_markdown
            with (
                self.subTest(legacy_attempt_report=report_path),
                self.assertRaisesRegex(
                    GoalPackageResolutionBlocked,
                    r"BLOCKED: legacy first guide has implementation or verification evidence",
                ),
            ):
                _require_unique_active_migration_successors(attempted_legacy_artifacts)

        duplicate_identity = replace(
            expected_identity,
            goal_doc="docs/impl-guides/duplicate-successor-goal.md",
            first_guide="docs/impl-guides/duplicate-successor-impl-guide.md",
            parent_cycle="docs/impl-guides/review-cycle-delivery-20260816-1315.md",
        )
        duplicate_artifacts = dict(all_impl_guide_artifacts)
        predecessor_row = ", ".join(
            f"`{path}`" for path in LCR_LEGACY_PACKAGE_PATHS.values()
        )
        for surface, root_path in {
            "goal doc": duplicate_identity.goal_doc,
            "first guide": duplicate_identity.first_guide,
            "parent cycle": duplicate_identity.parent_cycle,
        }.items():
            state_row = (
                "**Status:** active successor; predecessor package superseded before any attempt"
                if surface == "parent cycle"
                else "**Migration state:** active successor; predecessor is unattempted and never executable"
            )
            duplicate_artifacts[root_path] = (
                _render_goal_package_identity(
                    duplicate_identity, surface=surface, generation="duplicate"
                )
                + f"\n**Migration predecessor:** {predecessor_row}\n{state_row}\n"
            )
        with self.assertRaisesRegex(
            GoalPackageResolutionBlocked,
            r"BLOCKED: Migration predecessor has multiple active successor packages",
        ):
            _require_unique_active_migration_successors(duplicate_artifacts)

        for marker in ("-", "*", "+", "1.", "1)"):
            listed_duplicate_artifacts = dict(duplicate_artifacts)
            for root_path in {
                duplicate_identity.goal_doc,
                duplicate_identity.first_guide,
                duplicate_identity.parent_cycle,
            }:
                listed_duplicate_artifacts[root_path] = listed_duplicate_artifacts[
                    root_path
                ].replace(
                    "**Migration predecessor:",
                    f"{marker} **Migration predecessor:",
                    1,
                )
            with (
                self.subTest(migration_predecessor_list_marker=marker),
                self.assertRaisesRegex(
                    GoalPackageResolutionBlocked,
                    r"BLOCKED: Migration predecessor has multiple active successor packages",
                ),
            ):
                _require_unique_active_migration_successors(listed_duplicate_artifacts)

        same_tuple_clone = dict(all_impl_guide_artifacts)
        cloned_parent_path = "docs/impl-guides/review-cycle-delivery-20260816-1315.md"
        same_tuple_clone[cloned_parent_path] = (
            _render_goal_package_identity(
                expected_identity, surface="parent cycle", generation="same-tuple clone"
            )
            + f"\n**Migration predecessor:** {predecessor_row}\n"
            "**Status:** active successor; predecessor package superseded before any attempt\n"
        )
        with self.assertRaisesRegex(
            GoalPackageResolutionBlocked,
            r"BLOCKED: active successor root surface does not self-identify",
        ):
            _require_unique_active_migration_successors(same_tuple_clone)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_only_the_pinned_lcr_roots_carry_a_migration_predecessor_row(
        self,
    ) -> None:
        """The condition under which the narrowed sweep judges a new path as the
        whole sweep does (OP-01 of `…-1616-verifier-gate-reuse-effect.md`).

        Another artifact can move a path's verdict only through a Migration
        predecessor row: the rows supply the legacy first guides an attempt report
        may not name and the predecessors a second successor may not claim. The
        narrowed read holds every pinned root, so while no other artifact carries a
        row the two reads judge any new path alike. Checked per path, so the staged
        gate refuses the first artifact that would break it.
        """
        pinned = set(LCR_LEGACY_PACKAGE_PATHS.values()) | set(
            LCR_SUCCESSOR_PACKAGE_PATHS.values()
        )
        carriers = {
            path
            for path, markdown in goal_sweep_corpus(staged_subject_paths()).items()
            if MIGRATION_PREDECESSOR_MARKER in markdown
        }
        self.assertEqual(set(), carriers - pinned)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_narrowed_sweep_judges_a_new_report_as_the_whole_sweep_does(
        self,
    ) -> None:
        """OP-01: the report roles run the successor sweep staged and narrowed; for a
        new report path its verdict over the narrowed read equals the whole one."""
        report = (
            "docs/impl-guides/new-impl-guide-20991231-2359-impl-report-20991231-2359.md"
        )
        whole = goal_sweep_corpus(None)
        narrowed = goal_sweep_corpus(frozenset({report}))
        self.assertLess(len(narrowed), len(whole))
        legacy = LCR_LEGACY_PACKAGE_PATHS["first guide"]
        verdicts = {}
        for label, text in {
            "clean": (
                "# Implementation Report — new\n\n- **Source guide:** "
                "`docs/impl-guides/new-impl-guide-20991231-2359.md`\n"
            ),
            "naming the legacy first guide": (
                f"# Implementation Report — new\n\n- **Source guide:** `{legacy}`\n"
            ),
        }.items():
            readings = [
                migration_verdict({**corpus, report: text})
                for corpus in (whole, narrowed)
            ]
            with self.subTest(report=label):
                self.assertEqual(readings[0], readings[1])
            verdicts[label] = readings[0]
        # The reading discriminates: the two reports are not judged alike.
        self.assertEqual(
            {
                "clean": "admitted",
                "naming the legacy first guide": "BLOCKED: legacy first guide has "
                f"implementation or verification evidence: {report} names {legacy}",
            },
            verdicts,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_parent_review_cycle_activates_goal_without_a_second_user_prompt(
        self,
    ) -> None:
        collapsed = " ".join(self.goal_loop_text.split())
        planner = " ".join(
            (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        cycle = " ".join(REVIEW_CYCLE_SKILL.read_text(encoding="utf-8").split())

        self.assertIn("a parent Review Cycle `run` consumes and activates", collapsed)
        self.assertIn(
            "setting it starts a turn immediately, no separate prompt", collapsed
        )
        self.assertIn(
            "Never turn a `run` request into copy/paste instructions", collapsed
        )
        self.assertIn("return the exact package to the parent", planner)
        self.assertIn("`run` activates Goal or drives phases directly", cycle)
        self.assertIn("Goal is unavailable", cycle)
        self.assertIn(
            "Invoke `/impl-guide ... --goal` in both modes and on every host", cycle
        )
        self.assertIn(
            "when Goal is available or use it as the direct phase-driver directive otherwise",
            cycle,
        )
        for obligation in (
            "launch a separate no-history agent",
            "its exact invocation and paths",
            "`references/untrusted-content.md`",
            "a ban on passing implementation reasoning",
            "end `BLOCKED` rather than weakening independence",
        ):
            with self.subTest(obligation=obligation):
                self.assertIn(obligation, collapsed)

        activation_payload = " ".join(self.template.split())
        for obligation in (
            "no-history agent",
            "exact invocation/paths",
            "references/untrusted-content.md",
            "implementation reasoning",
            "brak fresh execution kończy BLOCKED",
        ):
            with self.subTest(activation_obligation=obligation):
                self.assertIn(obligation, activation_payload)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_full_pipeline_condition_carries_the_closing_code_rereview(self) -> None:
        collapsed = " ".join(self.goal_loop_text.split())
        activation_payload = " ".join(self.template.split())
        self.assertIn(
            "**Review Cycle pipeline:** {none | full | delivery | capability | direct-change}",
            self.goal_loop_text,
        )
        self.assertIn("For `full`, construct the oracle", collapsed)
        self.assertIn("fresh no-history `/redo-code-review`", collapsed)
        self.assertIn("requires_closing_reaudit=True", collapsed)
        self.assertIn("/impl-guide {exact redo report} {floor}{PROFILE}", collapsed)
        self.assertIn("accept_full_reaudit", collapsed)
        self.assertNotIn("re-enter the same guide", collapsed)
        self.assertIn("Gdy pipeline=full", activation_payload)
        self.assertIn("fresh /redo-code-review", activation_payload)
        self.assertIn("pozostaw oracle w outcome", activation_payload)
        self.assertIn("/impl-guide <exact-redo-report>", activation_payload)
        self.assertIn("accept_full_reaudit", activation_payload)
        self.assertIn("dopiero wtedy state=success", activation_payload)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_review_cycle_goal_directive_carries_per_turn_multi_agent_opt_in(
        self,
    ) -> None:
        collapsed = " ".join(self.template.split())
        runtime = " ".join(
            (ROOT / "references" / "runtime-execution.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn("jawna aktywacja przez operatora", collapsed)
        self.assertIn("samo wygenerowanie condition nie zezwala", collapsed)
        self.assertIn(
            "later explicit operator activation is a new run request", runtime
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_phase_delivery_dispatch_keeps_bootstrap_and_blocked_state_visible(
        self,
    ) -> None:
        collapsed = " ".join(self.goal_loop_text.split())
        self.assertIn(
            "**MUST** read and dispatch to "
            "`references/prototype-delivery-phase-machine.md`",
            collapsed,
        )
        for obligation in (
            "active invocations",
            "complete durable phase/terminal evidence",
            "blocked ledger",
            "never changes the delivery state to SUCCESS",
        ):
            with self.subTest(obligation=obligation):
                self.assertIn(obligation, collapsed)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_filled_delivery_condition_delegates_every_transition_to_phase_machine(
        self,
    ) -> None:
        # IMPL-6: same MAX-over-the-whole-corpus shape as
        # `test_the_filled_condition_template_stays_under_the_bound` above; see
        # that test for why this cannot be narrowed to one staged goal-doc.
        if not sweeping_the_whole_corpus():
            self.skipTest(
                "the worst-case substitution is a MAX over the whole tracked "
                "goal-doc corpus and cannot be narrowed to one staged artifact "
                "without understating it; this floor runs in the whole-tree gate"
            )
        goal_docs = _tracked_goal_docs()
        if not goal_docs:
            self.skipTest("no tracked goal-doc to derive substitutions from")
        filled = self.template
        for placeholder, value in _worst_case_substitutions(goal_docs).items():
            filled = filled.replace(placeholder, value)
        collapsed = " ".join(filled.split())

        self.assertNotRegex(filled, re.compile(r"ważon|weighted", re.IGNORECASE))
        self.assertIn("references/prototype-delivery-phase-machine.md", filled)
        self.assertIn("references/review-cycle-phase-contract.py", filled)
        self.assertIn(
            "zapisz pełny snapshot, BC, routing/admission, gates, target delta i cost",
            collapsed,
        )
        for field in (
            "artifact_path",
            "artifact_commit",
            "artifact_sha256",
            "target_refs_and_counts",
            "highest_severity_rows",
            "gate_state",
            "cost_vector",
            "next_action",
        ):
            with self.subTest(field=field):
                self.assertIn(field, filled)
        prototype = PROTOTYPE_PHASE_REFERENCE.read_text(encoding="utf-8")
        for phase_field in (
            "entry_projection",
            "root_sources",
            "work_source",
            "effect_source",
            "outcome_pending",
            "effect_queue",
            "current_effect_source",
            "closure_guide",
            "current_guide",
            "latest_impl_report",
            "verification_chain_head",
            "repair_cards",
            "invocation_interface_cards",
            "target_open_refs",
            "target_subset",
            "delivery_round",
        ):
            with self.subTest(prototype_field=phase_field):
                self.assertIn(phase_field, prototype)
        self.assertLess(
            filled.index("clean cumulative verify"),
            filled.index("/outcome-review <current-source> <verification_chain_head>"),
        )
        self.assertLess(
            filled.index("/outcome-review <current-source> <verification_chain_head>"),
            filled.index("zmierzonych roots"),
        )
        self.assertLess(
            filled.index("zmierzonych roots"),
            filled.index("begin_implementation_attempt dla próby"),
        )
        self.assertIn("BLOCKED nigdy nie pasuje do SUCCESS", collapsed)
        self.assertIn("Initial: /start-impl <guide>", collapsed)
        self.assertIn(
            "/start-impl <guide> <repair-IDs> <exact-verify-report>", collapsed
        )
        self.assertIn("/impl-verify <guide> <exact-impl-report>", collapsed)
        # The gate opened on 2026-08-08, so the condition string names each path as
        # an argument. A returning prelude would put the closed branch back into an
        # operator-facing string nobody can correct mid-loop.
        for retired in (
            "Verification feedback:",
            "Implementation report under test:",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, collapsed)


class PackageIntakeTargetFindingsTests(unittest.TestCase):
    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_package_intake_states_the_target_findings_rule_for_uncarded_findings(
        self,
    ) -> None:
        package_intake = " ".join(
            (ROOT / "references/package-intake.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "`facts.json.target_findings` must equal the union of the final guide cards' `Source` refs",
            package_intake,
        )
        self.assertIn(
            "`facts.json.pointers.target_open_refs` must be a subset of `target_findings`",
            package_intake,
        )
        self.assertIn(
            "An uncarded open finding stays only in `global_open_set` until its decision-register row assigns it",
            package_intake,
        )


class LcrOpenSetBaselineContractTests(unittest.TestCase):
    """The emitted delivery plan keeps its exact global O(0), not a count claim."""

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_successor_plan_persists_the_canonical_emission_open_set(self) -> None:
        # IMPL-6: the two live artifacts this test can speak about, so a staged
        # subject naming neither is a worded skip rather than a whole re-read of
        # `_open_refs_at_commit`'s pinned historical commit (unaffected by any
        # currently staged file — it re-derives history, not today's tree).
        relevant_paths = frozenset(
            {
                LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"],
                LCR_SUCCESSOR_OPEN_SET_BASELINE_PATH,
            }
        )
        staged = staged_subject_paths()
        if staged is not None and not (staged & relevant_paths):
            self.skipTest(
                f"staged subject {sorted(staged)} names no O(0) baseline artifact "
                f"this sweep can speak about ({sorted(relevant_paths)})"
            )
        plan = (ROOT / LCR_SUCCESSOR_PACKAGE_PATHS["parent cycle"]).read_text(
            encoding="utf-8"
        )
        baseline = (ROOT / LCR_SUCCESSOR_OPEN_SET_BASELINE_PATH).read_text(
            encoding="utf-8"
        )
        expected_prefix = "\n".join(
            (
                "# O(0) open-set baseline — latest-changes Review Cycle remediation",
                "",
                f"**Cycle plan:** `{LCR_SUCCESSOR_PACKAGE_PATHS['parent cycle']}`",
                "**Emission commit:** "
                f"`{LCR_SUCCESSOR_OPEN_SET_EMISSION_COMMIT}` — validated package anchor",
                "**Command:** `python3 references/finding_guard.py open --root .`",
                "**Canonical form:** one exact `path#ID` finding identity per line, "
                "in the command's order, encoded as UTF-8 with one terminal newline.",
                "**Open ref count:** 213",
                f"**SHA-256:** `{LCR_SUCCESSOR_OPEN_SET_SHA256}` — of the exact "
                "newline-delimited identity payload below",
                "",
                "This companion is the immutable O(0) evidence for the parent Cycle plan. "
                "It records every",
                "global open identity at package emission; no count, prose summary, or "
                "later re-derived state",
                "substitutes for this baseline.",
                "",
                "## Exact O(0) finding identities",
                "",
                "```text",
                "",
            )
        )
        self.assertTrue(
            baseline.startswith(expected_prefix),
            "the baseline metadata and its one raw identity payload must remain exact",
        )
        self.assertTrue(baseline.endswith("```\n"))
        payload = baseline.removeprefix(expected_prefix).removesuffix("```\n")
        self.assertNotEqual(
            payload,
            baseline,
            "the companion must have exactly one fenced identity payload",
        )
        self.assertTrue(payload.endswith("\n"))
        baseline_refs = payload.splitlines()
        canonical_refs = _open_refs_at_commit(LCR_SUCCESSOR_OPEN_SET_EMISSION_COMMIT)

        self.assertEqual(len(baseline_refs), 213)
        self.assertEqual(len(set(baseline_refs)), 213)
        self.assertEqual(baseline_refs, canonical_refs)
        self.assertEqual(
            hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            LCR_SUCCESSOR_OPEN_SET_SHA256,
        )
        self.assertIn(
            "| O(0) baseline | "
            f"`{LCR_SUCCESSOR_OPEN_SET_BASELINE_PATH}`; immutable ordered "
            f"213-ref identity payload with SHA-256 `{LCR_SUCCESSOR_OPEN_SET_SHA256}` |",
            plan,
        )
        self.assertIn(
            "O(0): exact ordered 213-ref output at emission is persisted in "
            f"{LCR_SUCCESSOR_OPEN_SET_BASELINE_PATH}; "
            f"SHA-256={LCR_SUCCESSOR_OPEN_SET_SHA256}",
            plan,
        )


PROTECTED_ADMISSION_FIELDS = (
    "task_class",
    "route",
    "authority",
    "capability",
    "reasoning_tier",
    "required_reasoning_tier",
    "start_profile",
    "resolved_model",
    "resolved_effort",
    "workspace_mode",
    "expected_base",
    "started_head",
    "recovered_head",
    "canonical_cwd",
    "worktree_git_dir",
    "head",
    "head_tree",
    "index_tree",
    "staged_paths",
    "tracked_worktree_diff",
    "untracked_paths",
    "no_history_run_id",
    "no_history_semantic_inputs",
    "mechanical_launch_envelope",
    "writer_terminal_evidence",
    "execution_owner",
    "verdict_owner",
    "fallback",
    "escalation",
)
FULL_PREFIX_COMMAND = (
    "tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>"
)
PROTOCOL_REFERENCE = "references/worker-execution-protocol.md"


def generated_recovery_defects(prefix: str) -> list[str]:
    expected = context_packet.full_worker_prefix(ROOT).decode()
    defects = [] if prefix == expected else ["canonical full-prefix changed"]
    contract = next(
        (
            line
            for line in prefix.splitlines()
            if line.startswith("Recovery contract: ")
        ),
        "",
    )
    requirements = (
        "expected HEAD",
        "native shared writers need start-native PASS",
        "others CLEAN",
        "otherwise STOP",
        "Never run Git recovery or discard work.",
    )
    defects.extend(
        f"generated recovery omits {requirement}"
        for requirement in requirements
        if requirement not in contract
    )
    return defects


def goal_prefix_defects(goal_text: str) -> list[str]:
    condition = _fenced_block_after_heading(goal_text, "Condition-string template")
    instructions = goal_text.split("## Condition-string template", 1)[0]
    defects = []
    for name, text in (
        ("launch instructions", instructions),
        ("Goal condition", condition),
    ):
        collapsed = " ".join(text.split())
        if (
            collapsed.count(FULL_PREFIX_COMMAND) != 1
            or PROTOCOL_REFERENCE not in collapsed
        ):
            defects.append(f"{name} must transport the exact canonical full-prefix")
    return defects


def protected_admission_contract_defects(
    runtime_text: str, actors: Mapping[str, str], goal_text: str
) -> list[str]:
    body = section_body(runtime_text, "## Protected independent admission")
    fences = re.findall(r"```text\n(.*?)\n```", body, re.DOTALL)
    fields = (
        tuple(line.strip() for line in fences[0].splitlines() if line.strip())
        if fences
        else ()
    )
    collapsed = " ".join(body.split())
    defects: list[str] = []
    if fields != PROTECTED_ADMISSION_FIELDS:
        defects.append("protected admission schema is not exact")
    defects.extend(
        f"protected admission omits {fragment}"
        for fragment in (
            "immutable `started_head` equals `expected_base`",
            "a mismatch never reaches admission",
            "`started_head == head == expected_base`",
            "mechanical `recovery_action` is `none`",
            "`head_tree == index_tree`",
            "fresh unique run's semantic inputs exactly equal",
            "separate mechanical envelope",
            "duplicate-free writer of the pinned snapshot is terminal",
            "at least `standard/promoted`",
            "`required_reasoning_tier`, which is derived as the maximum",
            "wrong-actor, or truncated tuple blocks",
            "Closing redo's pre-freeze semantic tuple contains only the current tree and review checklist",
            "prior-audit path/content blocks until fresh findings freeze",
            "direct fresh protected verifier may also execute",
            "evidence-only/economy execution or reuse instead requires a distinct protected verdict owner",
            "Missing/stale capability",
            "`BLOCKED`, never abstention or degradation",
            "no store, registry, sidecar, or cache",
            PROTOCOL_REFERENCE,
        )
        if fragment not in collapsed
    )
    for actor in ("impl-verify", "outcome-review", "redo-code-review"):
        text = actors.get(actor, "")
        defects.extend(
            f"{actor} omits {fragment}"
            for fragment in (
                "references/runtime-execution.md",
                "## Protected independent admission",
                "- **Protected admission:** {complete recomputed",
            )
            if fragment not in text
        )
    goal_collapsed = " ".join(goal_text.split())
    defects.extend(goal_prefix_defects(goal_text))
    defects.extend(
        f"no-history launch omits {fragment}"
        for fragment in (
            "`impl-verify`, each outcome root/effect, and re-audit",
            "tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>",
            PROTOCOL_REFERENCE,
            "semantic input only",
            "If fresh execution is unavailable, end `BLOCKED`",
        )
        if fragment not in goal_collapsed
    )
    defects.extend(
        generated_recovery_defects(context_packet.full_worker_prefix(ROOT).decode())
    )
    return defects


def protected_owner_defects(
    route: str, execution_owner: str, verdict_owner: str
) -> list[str]:
    economy_execution = route in {"economy", "evidence-only", "reuse"}
    if economy_execution and execution_owner == verdict_owner:
        return ["economy evidence executor owns protected verdict"]
    if not execution_owner or not verdict_owner:
        return ["owner missing"]
    return []


def terminal_projection_integration_defects(
    goal_text: str, review_text: str, prototype_text: str
) -> list[str]:
    """Check the active generators, terminal owner, and cheap consumer as one seam."""

    defects: list[str] = []
    try:
        surface = section_body(
            goal_text, "## Durable turn evidence and compact transcript surface"
        )
        condition = _fenced_block_after_heading(goal_text, "Condition-string template")
        terminal = section_body(prototype_text, "## Frozen v1 terminal attestation")
    except (AssertionError, ValueError):
        return ["active Goal/terminal generator section missing"]
    collapsed_surface = " ".join(surface.split())
    collapsed_condition = " ".join(condition.split())
    collapsed_terminal = " ".join(terminal.split())
    collapsed_goal = " ".join(goal_text.split())
    defects.extend(
        f"Goal evaluator contract omits {fragment}"
        for fragment in (
            "cheap mechanical evaluator checks the condition",
            "exact-match the protected frozen-v1 terminal marker and required terminal state, or the `cycle_complete` field `round_close.py resume` prints",
            "protected frozen v1 terminal attestation, or `cycle_complete`, satisfies the evaluator",
            "only when the operator requests one, and a cycle that ends at `cycle_complete` owes none",
        )
        if fragment not in collapsed_goal
    )
    defects.extend(
        f"Goal projection surface omits {fragment}"
        for fragment in (
            "authoritative report or terminal ledger",
            "exactly the eight fields",
            "accumulated full terminal ledger exactly once",
            "direct phase driver passes the sealed expected object and marker to `terminal_goal_handoff`",
            "only its reserved matched line reaches the transcript",
            "never judges prose, BC rows, snapshots, costs, projections, or raw markers",
            "target_refs_and_counts` reports cycle-wide total/open/closed counts",
            "never shrinks to the active IV/EFF/re-review branch",
        )
        if fragment not in collapsed_surface
    )
    defects.extend(
        f"generated Goal condition omits {fragment}"
        for fragment in (
            "artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts",
            "highest_severity_rows, gate_state, cost_vector, next_action",
            "no-history agent",
            "context_packet.py full-prefix --toolkit-root <resolved-toolkit>",
            PROTOCOL_REFERENCE,
            "complete mechanical launch envelope",
            "protected capability kończy BLOCKED",
            "accumulated full terminal ledger dokładnie raz",
            "terminal_goal_handoff(expected, marker, state)",
            "Tylko jego exact matched line spełnia Goal",
            "raw marker nie",
            "BLOCKED nigdy nie pasuje do SUCCESS",
            "na żądanie operatora protected owner mintuje attestation",
            f"Bez żądania wystarczy exact `{PRINTED_CYCLE_COMPLETE}` z round_close.py resume",
        )
        if fragment not in collapsed_condition
    )
    defects.extend(
        f"terminal phase owner omits {fragment}"
        for fragment in (
            "writes exactly one new immutable terminal ledger",
            "Stage-role check and commit that ledger, then digest-read it",
            "No terminal compact output or marker for that terminator",
            "DeliveryPhaseMachine.mint_terminal_attestation` is the only mint",
            "`terminal_goal_handoff(expected, observed_marker, required_state)`",
            "Only a successful call emits the reserved",
            "raw or well-shaped fabricated marker cannot satisfy Goal",
            "BLOCKED can end the binary loop only as BLOCKED",
            "process-local handoff, not a registry, cache, sidecar, or lifecycle artifact",
            "`target_refs` is the immutable cycle-wide union of every admitted OP/IV/EFF/CR identity",
            "`target_open_refs` is the exact terminal open snapshot within the union",
            "this attestation is optional and runs only when the operator requests one",
        )
        if fragment not in collapsed_terminal
    )
    review_collapsed = " ".join(review_text.split())
    defects.extend(
        f"Review Cycle generator omits {fragment}"
        for fragment in (
            "eight-field compact projection after staged-role check, commit, and digest",
            "write the accumulated full ledger exactly once",
            "The protected terminal is an optional attestation, run only when the operator asks for one",
            "An attestation, when requested, follows `references/prototype-delivery-phase-machine.md` → Public terminal-owner driver",
        )
        if fragment not in review_collapsed
    )
    if contains_vendor_model(goal_text):
        defects.append("Goal evaluator names a vendor model")
    return defects


def protected_admission_envelope_defects(
    envelope: Mapping[str, object],
    *,
    prior_run_ids: frozenset[str],
    expected_task_class: str = "independent verification",
    expected_capability: str = "implementation-verification",
    expected_required_reasoning_tier: str = "standard",
    expected_invocation: str = "/impl-verify guide report",
    expected_paths: tuple[str, ...] = ("guide", "report"),
) -> list[str]:
    defects: list[str] = []
    if set(envelope) != set(PROTECTED_ADMISSION_FIELDS):
        defects.append("admission fields mismatch")
    commit = re.compile(r"[0-9a-f]{40}\Z")
    defects.extend(
        f"{field} is not an exact commit"
        for field in ("expected_base", "started_head", "recovered_head", "head")
        if not isinstance(envelope.get(field), str)
        or commit.fullmatch(str(envelope.get(field))) is None
    )
    defects.extend(
        f"{field} is not an exact Git tree"
        for field in ("head_tree", "index_tree")
        if not isinstance(envelope.get(field), str)
        or commit.fullmatch(str(envelope.get(field))) is None
    )
    expected = envelope.get("expected_base")
    if envelope.get("recovered_head") != expected or envelope.get("head") != expected:
        defects.append("recovered/judged HEAD does not equal expected base")
    mechanical = envelope.get("mechanical_launch_envelope")
    mechanical_fields = {
        "expected_base",
        "started_head",
        "recovery_contract",
        "started_clean",
        "ancestor_proven",
        "recovery_action",
        "task_class",
        "route",
        "authority",
        "capability",
        "reasoning_tier",
        "required_reasoning_tier",
        "start_profile",
        "workspace_mode",
        "execution_owner",
        "verdict_owner",
        "fallback",
        "escalation",
    }
    if not isinstance(mechanical, Mapping) or set(mechanical) != mechanical_fields:
        defects.append("mechanical launch envelope missing")
        mechanical = {}
    else:
        defects.extend(
            f"mechanical {field} does not match admission"
            for field in mechanical_fields
            - {
                "recovery_contract",
                "started_clean",
                "ancestor_proven",
                "recovery_action",
            }
            if mechanical.get(field) != envelope.get(field)
        )
    started = envelope.get("started_head")
    if started != expected:
        defects.append("started HEAD does not equal expected base")
    if mechanical.get("recovery_contract") != context_packet.RECOVERY_CONTRACT:
        defects.append("recovery contract mismatch")
    if envelope.get("head_tree") != envelope.get("index_tree"):
        defects.append("index tree is not clean")
    defects.extend(
        f"{field} is not empty"
        for field in ("staged_paths", "tracked_worktree_diff", "untracked_paths")
        if envelope.get(field) not in ((), frozenset())
    )
    for field in ("canonical_cwd", "worktree_git_dir"):
        value = envelope.get(field)
        if (
            not isinstance(value, str)
            or not value.startswith("/")
            or posixpath.normpath(value) != value
        ):
            defects.append(f"{field} is not a canonical absolute path")
    if envelope.get("canonical_cwd") == envelope.get("worktree_git_dir"):
        defects.append("checkout and Git-dir identities collapse")
    if envelope.get("workspace_mode") not in {"isolated", "serialized-shared"}:
        defects.append("workspace mode is not protected")
    if mechanical.get("started_clean") is not True:
        defects.append("started tree was not clean")
    if mechanical.get("ancestor_proven") is not True:
        defects.append("started HEAD ancestry is not proven")
    if mechanical.get("recovery_action") != "none":
        defects.append("recovery action does not match started HEAD")
    run_id = envelope.get("no_history_run_id")
    if not isinstance(run_id, str) or not run_id or run_id in prior_run_ids:
        defects.append("no-history run is not fresh and unique")
    semantic = envelope.get("no_history_semantic_inputs")
    if not isinstance(semantic, Mapping) or set(semantic) != {
        "invocation",
        "paths",
        "untrusted_content",
        "implementation_reasoning",
    }:
        defects.append("no-history semantic inputs mismatch")
    elif (
        semantic.get("untrusted_content") != "references/untrusted-content.md"
        or semantic.get("implementation_reasoning") != "forbidden"
        or not isinstance(semantic.get("invocation"), str)
        or not semantic.get("invocation")
        or not isinstance(semantic.get("paths"), tuple)
        or not semantic.get("paths")
        or any(
            not isinstance(path, str) or not path for path in semantic.get("paths", ())
        )
        or semantic.get("invocation") != expected_invocation
        or semantic.get("paths") != expected_paths
    ):
        defects.append("no-history semantic boundary missing")
    writers = envelope.get("writer_terminal_evidence")
    if not isinstance(writers, tuple) or not writers:
        defects.append("terminal writer evidence missing")
    else:
        owners: list[object] = []
        for writer in writers:
            if not isinstance(writer, Mapping):
                defects.append("terminal writer row malformed")
                continue
            owners.append(writer.get("owner"))
            if (
                not isinstance(writer.get("owner"), str)
                or not writer.get("owner")
                or writer.get("terminal_state") not in {"complete", "blocked"}
                or writer.get("final_head") != expected
                or writer.get("joined") is not True
                or writer.get("workspace_closeout") != "clean"
                or writer.get("owner") == envelope.get("verdict_owner")
            ):
                defects.append("writer is not terminal and independent")
        if len(owners) != len(set(owners)):
            defects.append("writer evidence duplicated")
    if envelope.get("task_class") != expected_task_class:
        defects.append("task class does not match the requested measurement")
    if envelope.get("route") not in {
        "protected-direct",
        "economy",
        "evidence-only",
        "reuse",
    }:
        defects.append("route is not an admitted closed classification")
    if (
        envelope.get("authority") != "final"
        or envelope.get("capability") != expected_capability
    ):
        defects.append("protected authority/capability missing")
    required = envelope.get("required_reasoning_tier")
    actual = envelope.get("reasoning_tier")
    rank = {"standard": 1, "high": 2}
    if required != expected_required_reasoning_tier:
        defects.append("required rung does not match authoritative judged/closing rung")
    if (
        envelope.get("start_profile") not in {"default", "promoted"}
        or actual not in rank
        or required not in rank
        or rank.get(str(actual), -1) < rank.get(str(required), -1)
        or (actual == "standard" and envelope.get("start_profile") != "promoted")
    ):
        defects.append("protected rung is below standard/promoted")
    execution_owner = envelope.get("execution_owner")
    verdict_owner = envelope.get("verdict_owner")
    if (
        not isinstance(execution_owner, str)
        or not execution_owner.strip()
        or not isinstance(verdict_owner, str)
        or not verdict_owner.strip()
    ):
        defects.append("protected owner identity missing")
    else:
        defects.extend(
            protected_owner_defects(
                str(envelope.get("route", "")), execution_owner, verdict_owner
            )
        )
    defects.extend(
        f"{field} missing"
        for field in ("resolved_model", "resolved_effort")
        if not isinstance(envelope.get(field), str) or not envelope.get(field)
    )
    if envelope.get("fallback") != "equivalent protected route only":
        defects.append("fallback may degrade protected work")
    if envelope.get("escalation") != "block when unavailable":
        defects.append("escalation does not block missing protection")
    return defects


class IndependentMeasurementRoutingTests(unittest.TestCase):
    """B6: fresh protected measurement admits exact evidence and no forced runner."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.runtime = (ROOT / "references/runtime-execution.md").read_text(
            encoding="utf-8"
        )
        cls.goal = GOAL_LOOP_REFERENCE.read_text(encoding="utf-8")
        cls.actors = {
            name: (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
            for name in ("impl-verify", "outcome-review", "redo-code-review")
        }
        cls.review = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        cls.prototype = PROTOTYPE_PHASE_REFERENCE.read_text(encoding="utf-8")

    def envelope(self) -> dict[str, object]:
        head = "1" * 40
        return {
            "task_class": "independent verification",
            "route": "protected-direct",
            "authority": "final",
            "capability": "implementation-verification",
            "reasoning_tier": "standard",
            "required_reasoning_tier": "standard",
            "start_profile": "promoted",
            "resolved_model": "runtime-selected-protected-model",
            "resolved_effort": "runtime-selected-protected-effort",
            "workspace_mode": "isolated",
            "expected_base": head,
            "started_head": head,
            "recovered_head": head,
            "canonical_cwd": "/tmp/protected-verifier",
            "worktree_git_dir": "/tmp/protected-verifier/.git",
            "head": head,
            "head_tree": "2" * 40,
            "index_tree": "2" * 40,
            "staged_paths": (),
            "tracked_worktree_diff": (),
            "untracked_paths": (),
            "no_history_run_id": "fresh-verifier-run-1",
            "no_history_semantic_inputs": {
                "invocation": "/impl-verify guide report",
                "paths": ("guide", "report"),
                "untrusted_content": "references/untrusted-content.md",
                "implementation_reasoning": "forbidden",
            },
            "mechanical_launch_envelope": {
                "expected_base": head,
                "started_head": head,
                "started_clean": True,
                "ancestor_proven": True,
                "recovery_action": "none",
                "recovery_contract": context_packet.RECOVERY_CONTRACT,
                "task_class": "independent verification",
                "route": "protected-direct",
                "authority": "final",
                "capability": "implementation-verification",
                "reasoning_tier": "standard",
                "required_reasoning_tier": "standard",
                "start_profile": "promoted",
                "workspace_mode": "isolated",
                "execution_owner": "protected-verifier-1",
                "verdict_owner": "protected-verifier-1",
                "fallback": "equivalent protected route only",
                "escalation": "block when unavailable",
            },
            "writer_terminal_evidence": (
                {
                    "owner": "implementation-writer-1",
                    "terminal_state": "complete",
                    "final_head": head,
                    "joined": True,
                    "workspace_closeout": "clean",
                },
            ),
            "execution_owner": "protected-verifier-1",
            "verdict_owner": "protected-verifier-1",
            "fallback": "equivalent protected route only",
            "escalation": "block when unavailable",
        }

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_independent_measurements_share_one_fail_closed_admission(self) -> None:
        self.assertEqual(
            protected_admission_contract_defects(self.runtime, self.actors, self.goal),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_schema_and_each_actor_wiring_are_mutation_sensitive(self) -> None:
        self.assertEqual(
            protected_admission_contract_defects(self.runtime, self.actors, self.goal),
            [],
        )
        for field in PROTECTED_ADMISSION_FIELDS:
            with self.subTest(field=field):
                mutated = self.runtime.replace(f"\n{field}\n", "\n", 1)
                self.assertNotEqual(mutated, self.runtime)
                self.assertNotEqual(
                    protected_admission_contract_defects(
                        mutated, self.actors, self.goal
                    ),
                    [],
                )
        for actor in self.actors:
            with self.subTest(actor=actor):
                mutated = dict(self.actors)
                mutated[actor] = mutated[actor].replace(
                    "- **Protected admission:** {complete recomputed",
                    "- **Admission omitted:** {complete recomputed",
                    1,
                )
                self.assertNotEqual(mutated, self.actors)
                self.assertTrue(
                    any(
                        defect.startswith(f"{actor} omits")
                        for defect in protected_admission_contract_defects(
                            self.runtime, mutated, self.goal
                        )
                    )
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_direct_protected_execution_needs_no_economy_runner(self) -> None:
        self.assertEqual(
            protected_owner_defects("protected-direct", "verifier-1", "verifier-1"),
            [],
        )
        self.assertEqual(
            protected_owner_defects("economy", "runner-1", "verifier-1"), []
        )
        self.assertNotEqual(
            protected_owner_defects("economy", "verifier-1", "verifier-1"), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_live_envelope_recomputes_every_admission_predicate(self) -> None:
        control = self.envelope()
        self.assertEqual(
            protected_admission_envelope_defects(
                control, prior_run_ids=frozenset({"old-run"})
            ),
            [],
        )
        mutations = {
            "task-class": lambda value: value.update(task_class="banana"),
            "route": lambda value: value.update(route="banana"),
            "workspace": lambda value: value.update(workspace_mode="banana"),
            "checkout-path": lambda value: value.update(canonical_cwd="banana"),
            "git-dir-path": lambda value: value.update(
                worktree_git_dir="/tmp/protected-verifier/../other/.git"
            ),
            "dirty-index": lambda value: value.update(index_tree="3" * 40),
            "non-git-trees": lambda value: value.update(head_tree="x", index_tree="x"),
            "dirty-worktree": lambda value: value.update(
                tracked_worktree_diff=("changed.py",)
            ),
            "stale-run": lambda value: value.update(no_history_run_id="old-run"),
            "semantic-leak": lambda value: value["no_history_semantic_inputs"].update(
                implementation_reasoning="included"
            ),
            "semantic-types": lambda value: value["no_history_semantic_inputs"].update(
                invocation=None, paths=None
            ),
            "semantic-path-omission": lambda value: value[
                "no_history_semantic_inputs"
            ].update(paths=("guide",)),
            "semantic-wrong-actor": lambda value: value[
                "no_history_semantic_inputs"
            ].update(invocation="/latest-changes-review unrelated"),
            "live-writer": lambda value: value["writer_terminal_evidence"][0].update(
                terminal_state="running"
            ),
            "writer-owner": lambda value: value["writer_terminal_evidence"][0].update(
                owner=None
            ),
            "capability": lambda value: value.update(capability="banana"),
            "rung": lambda value: value.update(start_profile="default"),
            "high-profile": lambda value: value.update(
                reasoning_tier="high", start_profile="banana"
            ),
            "economy-owner": lambda value: value.update(route="economy"),
            "unclassified-economy-owner": lambda value: value.update(
                route="economy/local-command-runner"
            ),
            "recovered-head": lambda value: value.update(recovered_head="4" * 40),
            "recovery": lambda value: value["mechanical_launch_envelope"].update(
                recovery_contract="stop always"
            ),
            "mechanical-missing": lambda value: value["mechanical_launch_envelope"].pop(
                "started_clean"
            ),
            "mechanical-leak": lambda value: value["mechanical_launch_envelope"].update(
                implementation_reasoning="leak"
            ),
            "not-clean-at-start": lambda value: value[
                "mechanical_launch_envelope"
            ].update(started_clean=False),
            "clean-ancestor-mismatch": lambda value: (
                value.update(started_head="5" * 40),
                value["mechanical_launch_envelope"].update(
                    started_head="5" * 40,
                    started_clean=True,
                    ancestor_proven=True,
                    recovery_action="none",
                ),
            ),
            "ahead-head-mismatch": lambda value: (
                value.update(started_head="6" * 40),
                value["mechanical_launch_envelope"].update(
                    started_head="6" * 40,
                    ancestor_proven=False,
                    recovery_action="none",
                ),
            ),
            "divergent-head-mismatch": lambda value: (
                value.update(started_head="7" * 40),
                value["mechanical_launch_envelope"].update(
                    started_head="7" * 40,
                    ancestor_proven=False,
                    recovery_action="none",
                ),
            ),
            "wrong-recovery-action": lambda value: value[
                "mechanical_launch_envelope"
            ].update(recovery_action="git reset --hard <base>"),
            "missing-owner": lambda value: (
                value.update(execution_owner=None, verdict_owner=None),
                value["mechanical_launch_envelope"].update(
                    execution_owner=None, verdict_owner=None
                ),
            ),
            "fallback": lambda value: value.update(fallback="degrade to economy"),
        }
        for name, mutation in mutations.items():
            with self.subTest(predicate=name):
                candidate = copy.deepcopy(control)
                mutation(candidate)
                before_read = copy.deepcopy(candidate)
                defects = protected_admission_envelope_defects(
                    candidate, prior_run_ids=frozenset({"old-run"})
                )
                self.assertTrue(defects)
                self.assertEqual(
                    before_read,
                    candidate,
                    "the stop reader changed or discarded the worker's state",
                )
                if name.endswith("head-mismatch") or name == "clean-ancestor-mismatch":
                    self.assertIn("started HEAD does not equal expected base", defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_protected_measurement_class_and_capability_is_exact(self) -> None:
        control = self.envelope()
        cases = (
            (
                "independent verification",
                "implementation-verification",
                "/impl-verify guide report",
                ("guide", "report"),
            ),
            (
                "outcome measurement",
                "outcome-measurement",
                "/outcome-review source closing",
                ("source", "closing"),
            ),
            (
                "semantic review",
                "code-review",
                "/redo-code-review",
                ("current-tree", "references/review-areas.md"),
            ),
        )
        for task_class, capability, invocation, paths in cases:
            candidate = copy.deepcopy(control)
            candidate.update(task_class=task_class, capability=capability)
            candidate["no_history_semantic_inputs"].update(
                invocation=invocation, paths=paths
            )
            candidate["mechanical_launch_envelope"].update(
                task_class=task_class, capability=capability
            )
            with self.subTest(task_class=task_class):
                self.assertEqual(
                    protected_admission_envelope_defects(
                        candidate,
                        prior_run_ids=frozenset(),
                        expected_task_class=task_class,
                        expected_capability=capability,
                        expected_invocation=invocation,
                        expected_paths=paths,
                    ),
                    [],
                )
                candidate["capability"] = "banana"
                self.assertTrue(
                    protected_admission_envelope_defects(
                        candidate,
                        prior_run_ids=frozenset(),
                        expected_task_class=task_class,
                        expected_capability=capability,
                        expected_invocation=invocation,
                        expected_paths=paths,
                    )
                )

                high_required = copy.deepcopy(control)
                high_required.update(
                    task_class=task_class,
                    capability=capability,
                    required_reasoning_tier="high",
                )
                high_required["no_history_semantic_inputs"].update(
                    invocation=invocation, paths=paths
                )
                high_required["mechanical_launch_envelope"].update(
                    task_class=task_class,
                    capability=capability,
                    required_reasoning_tier="high",
                )
                self.assertTrue(
                    protected_admission_envelope_defects(
                        high_required,
                        prior_run_ids=frozenset(),
                        expected_task_class=task_class,
                        expected_capability=capability,
                        expected_required_reasoning_tier="high",
                        expected_invocation=invocation,
                        expected_paths=paths,
                    )
                )
                high_required.update(reasoning_tier="high")
                high_required["mechanical_launch_envelope"].update(
                    reasoning_tier="high"
                )
                self.assertEqual(
                    protected_admission_envelope_defects(
                        high_required,
                        prior_run_ids=frozenset(),
                        expected_task_class=task_class,
                        expected_capability=capability,
                        expected_required_reasoning_tier="high",
                        expected_invocation=invocation,
                        expected_paths=paths,
                    ),
                    [],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_missing_capability_and_recovery_are_explicit_blockers(self) -> None:
        self.assertEqual(
            protected_admission_contract_defects(self.runtime, self.actors, self.goal),
            [],
        )
        for old in ("Missing/stale capability", PROTOCOL_REFERENCE):
            mutated = self.runtime.replace(old, "missing contract", 1)
            self.assertNotEqual(mutated, self.runtime)
            self.assertTrue(
                protected_admission_contract_defects(mutated, self.actors, self.goal)
            )
        prefix = context_packet.full_worker_prefix(ROOT).decode()
        self.assertEqual(generated_recovery_defects(prefix), [])
        for old in (
            "expected HEAD",
            "start-native PASS",
            "others CLEAN",
            "Never run Git recovery or discard work.",
        ):
            changed = prefix.replace(old, "weakened startup")
            self.assertNotEqual(changed, prefix)
            self.assertTrue(generated_recovery_defects(changed))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_goal_launch_requires_the_canonical_full_prefix(self) -> None:
        self.assertEqual(
            protected_admission_contract_defects(self.runtime, self.actors, self.goal),
            [],
        )
        pattern = re.compile(r"\s+".join(map(re.escape, FULL_PREFIX_COMMAND.split())))
        matches = list(pattern.finditer(self.goal))
        self.assertEqual(len(matches), 2)
        for match in matches:
            for replacement in (
                "",
                "tools/context_packet.py prefix --toolkit-root <resolved-toolkit>",
            ):
                changed = (
                    self.goal[: match.start()] + replacement + self.goal[match.end() :]
                )
                self.assertNotEqual(changed, self.goal)
                self.assertTrue(
                    protected_admission_contract_defects(
                        self.runtime, self.actors, changed
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_binary_goal_evaluator_is_mechanical_not_lifecycle_authority(
        self,
    ) -> None:
        self.assertEqual(
            terminal_projection_integration_defects(
                self.goal, self.review, self.prototype
            ),
            [],
        )
        mutations = (
            (
                "goal",
                "cheap mechanical evaluator",
                "cheap semantic lifecycle judge",
            ),
            (
                "goal",
                "accumulated full terminal ledger exactly once",
                "optional terminal summary",
            ),
            (
                "prototype",
                "No terminal\ncompact output or marker for that terminator",
                "Terminal compact output may precede the ledger",
            ),
            (
                "review",
                "write the accumulated full ledger exactly once",
                "write an optional summary",
            ),
            (
                "review",
                "An attestation, when requested, follows",
                "An attestation always follows",
            ),
            (
                "goal",
                "na żądanie operatora protected owner",
                "protected owner",
            ),
            (
                "goal",
                f"`{PRINTED_CYCLE_COMPLETE}`",
                "`cycle_complete: true`",
            ),
        )
        sources = {
            "goal": self.goal,
            "review": self.review,
            "prototype": self.prototype,
        }
        self.assertEqual(
            terminal_projection_integration_defects(
                self.goal, self.review, self.prototype
            ),
            [],
        )
        for owner, old, new in mutations:
            with self.subTest(owner=owner, mutation=old):
                self.assertEqual(sources[owner].count(old), 1)
                changed = dict(sources)
                changed[owner] = changed[owner].replace(old, new, 1)
                self.assertNotEqual(
                    terminal_projection_integration_defects(
                        changed["goal"], changed["review"], changed["prototype"]
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_each_verify_outcome_and_rereview_dispatch_is_no_history_and_strength_bounded(
        self,
    ) -> None:
        self.assertEqual(
            protected_admission_contract_defects(self.runtime, self.actors, self.goal),
            [],
        )
        policy = section_body(self.runtime, "## Task-class routing policy")
        for task_class, floor in (
            (
                "independent verification",
                "max(standard/promoted, strongest judged rung)",
            ),
            (
                "outcome measurement",
                "max(standard/promoted, strongest measured verification rung)",
            ),
            ("semantic review", "standard/promoted"),
        ):
            with self.subTest(task_class=task_class):
                rows = [
                    " ".join(line.split())
                    for line in policy.splitlines()
                    if line.startswith("|") and task_class in line
                ]
                self.assertEqual(len(rows), 1)
                self.assertIn(floor, rows[0].replace("`", ""))
        for task_class, capability, invocation, paths in (
            (
                "independent verification",
                "implementation-verification",
                "/impl-verify guide report",
                ("guide", "report"),
            ),
            (
                "outcome measurement",
                "outcome-measurement",
                "/outcome-review source closing",
                ("source", "closing"),
            ),
            (
                "semantic review",
                "code-review",
                "/redo-code-review",
                ("current-tree", "references/review-areas.md"),
            ),
        ):
            with self.subTest(live_admission=task_class):
                envelope = self.envelope()
                envelope.update(
                    task_class=task_class,
                    capability=capability,
                    required_reasoning_tier="high",
                )
                envelope["no_history_semantic_inputs"].update(
                    invocation=invocation, paths=paths
                )
                envelope["mechanical_launch_envelope"].update(
                    task_class=task_class,
                    capability=capability,
                    required_reasoning_tier="high",
                )
                arguments = {
                    "prior_run_ids": frozenset(),
                    "expected_task_class": task_class,
                    "expected_capability": capability,
                    "expected_required_reasoning_tier": "high",
                    "expected_invocation": invocation,
                    "expected_paths": paths,
                }
                self.assertTrue(
                    protected_admission_envelope_defects(envelope, **arguments)
                )
                envelope.update(reasoning_tier="high")
                envelope["mechanical_launch_envelope"].update(reasoning_tier="high")
                self.assertEqual(
                    protected_admission_envelope_defects(envelope, **arguments), []
                )
                envelope["no_history_semantic_inputs"].update(paths=paths[:-1])
                self.assertTrue(
                    protected_admission_envelope_defects(envelope, **arguments)
                )
                envelope["no_history_semantic_inputs"].update(
                    paths=paths, invocation="/latest-changes-review unrelated"
                )
                self.assertTrue(
                    protected_admission_envelope_defects(envelope, **arguments)
                )
                if task_class == "semantic review":
                    envelope["no_history_semantic_inputs"].update(
                        invocation=invocation,
                        paths=paths + ("previous-audit",),
                    )
                    self.assertTrue(
                        protected_admission_envelope_defects(envelope, **arguments)
                    )
        condition = " ".join(
            _fenced_block_after_heading(self.goal, "Condition-string template").split()
        )
        for actor in ("/impl-verify", "/outcome-review", "/redo-code-review"):
            self.assertIn(actor, condition)
        for fragment in (
            "no-history agent",
            "context_packet.py full-prefix",
            PROTOCOL_REFERENCE,
            "complete mechanical launch envelope",
            "protected capability kończy BLOCKED",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, condition)
                condition_offset = self.goal.index("## Condition-string template")
                raw_fragment = {
                    "complete mechanical launch envelope": (
                        "complete mechanical\nlaunch envelope"
                    ),
                }.get(fragment, fragment)
                mutated = self.goal[:condition_offset] + self.goal[
                    condition_offset:
                ].replace(raw_fragment, "weakened launch", 1)
                self.assertNotEqual(mutated, self.goal)
                self.assertNotEqual(
                    terminal_projection_integration_defects(
                        mutated, self.review, self.prototype
                    ),
                    [],
                )


@gate_scope(WHOLE_TREE_SCOPE)
class MarkdownLinkDestinationCacheTests(unittest.TestCase):
    """IMPL-07: the memoized parse answers identically and hands out no shared state.

    IMPL-6 (`…-0800-gate-readers-run-whole-impl-guide-…md#IMPL-6`): declared
    `whole-tree`, not `corpus-sweep`, on a measured demonstration rather than an
    assertion. All four tests below feed `_markdown_link_destinations` /
    `_parsed_markdown_link_destinations` nothing but literal strings held in
    `MARKDOWN` or typed inline — none reads `ROOT`, a tracked path, or any file
    from disk. Measured: `grep -n "ROOT\\|read_text\\|Path(" ` over this class's
    body returns nothing. A staged artifact's content therefore cannot change
    what any of these four tests assert — mutating a real tracked file, staged
    or not, leaves every one of them byte-for-byte the same, because none of
    them ever looks at one. The card's own escape hatch for this class
    ("unless you can show their verdict cannot change when a file is staged —
    and if you show that, record the demonstration rather than asserting it")
    is what authorizes this declaration; the class name still carries the
    corpus-shaped subject (link destinations across tracked Markdown) that
    `_markdown_link_destinations` computes for *other*, real, live callers
    elsewhere in this module — this class merely unit-tests the memoization
    primitive those callers share, with synthetic input.
    """

    MARKDOWN: ClassVar[str] = (
        "See [guide](docs/impl-guides/a.md) and [report](./docs/audits/b.md).\n"
    )

    def test_equal_text_yields_equal_destinations_across_calls(self) -> None:
        # A separately built, equal string: the cache must key on value, so two
        # artifacts whose text is identical share one parse regardless of path.
        rebuilt = "".join(self.MARKDOWN)
        self.assertIsNot(rebuilt, self.MARKDOWN)
        first = _markdown_link_destinations(self.MARKDOWN)
        second = _markdown_link_destinations(rebuilt)
        self.assertEqual(first, second)
        self.assertEqual(first, {"docs/impl-guides/a.md", "./docs/audits/b.md"})

    def test_mutating_a_result_cannot_corrupt_a_later_call(self) -> None:
        first = _markdown_link_destinations(self.MARKDOWN)
        first.add("docs/audits/injected.md")
        first.discard("docs/impl-guides/a.md")
        self.assertEqual(
            _markdown_link_destinations(self.MARKDOWN),
            {"docs/impl-guides/a.md", "./docs/audits/b.md"},
        )

    def test_distinct_text_is_parsed_on_its_own_terms(self) -> None:
        self.assertEqual(
            _markdown_link_destinations("[x](docs/audits/c.md)"),
            {"docs/audits/c.md"},
        )
        self.assertEqual(_markdown_link_destinations(""), set())

    def test_the_retained_parse_result_is_immutable(self) -> None:
        self.assertIsInstance(
            _parsed_markdown_link_destinations(self.MARKDOWN), frozenset
        )


@gate_scope(WHOLE_TREE_SCOPE)
class MechanicalTerminalAttestationTests(unittest.TestCase):
    """B6: Goal's cheap evaluator can only match a protected frozen v1 marker.

    IMPL-6: every test here either mints/mutates a synthetic terminal
    attestation via `tests.test_review_cycle_phase_contract`'s own fixture
    machinery, or (`test_active_generators_persist_full_evidence_before_
    compact_terminal_output`) duplicates a direct check already covered as
    `staged-artifact` by `IndependentMeasurementRoutingTests.
    test_the_binary_goal_evaluator_is_mechanical_not_lifecycle_authority`
    (same `terminal_projection_integration_defects(self.goal, self.review,
    self.prototype)` call) before mutating in-memory copies. No signal is lost
    by keeping this class off the staged path.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.goal = GOAL_LOOP_REFERENCE.read_text(encoding="utf-8")
        cls.review = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        cls.prototype = PROTOTYPE_PHASE_REFERENCE.read_text(encoding="utf-8")

    def test_active_generators_persist_full_evidence_before_compact_terminal_output(
        self,
    ) -> None:
        self.assertEqual(
            terminal_projection_integration_defects(
                self.goal, self.review, self.prototype
            ),
            [],
        )
        mutated = self.goal.replace(
            "full terminal ledger dokładnie raz",
            "chat summary only",
            1,
        )
        self.assertNotEqual(
            terminal_projection_integration_defects(
                mutated, self.review, self.prototype
            ),
            [],
        )
        branch_local = self.prototype.replace(
            "`target_refs` is the immutable cycle-wide union",
            "`target_refs` is the current branch-local set",
            1,
        )
        self.assertNotEqual(
            terminal_projection_integration_defects(
                self.goal, self.review, branch_local
            ),
            [],
        )

    def test_success_marker_is_exact_and_nested_digest_tamper_reddens(self) -> None:
        from tests import test_review_cycle_phase_contract as phase_tests

        helper = phase_tests.TerminalAttestationContractTests()
        subject = helper.successful_machine()
        attestation = subject.mint_terminal_attestation(helper.evidence(subject))
        contract = phase_tests.CONTRACT

        self.assertTrue(
            contract.match_terminal_attestation(attestation, attestation.marker)
        )
        matched_line = contract.terminal_goal_handoff(attestation, attestation.marker)
        self.assertIsInstance(matched_line, str)
        self.assertNotEqual(matched_line, attestation.marker)
        self.assertIsNone(
            contract.terminal_goal_handoff(
                attestation, f"{attestation.marker}-fabricated"
            )
        )
        self.assertFalse(
            contract.match_terminal_attestation(
                attestation, f"{attestation.marker}-fabricated"
            )
        )
        marker = attestation.marker
        object.__setattr__(attestation.evidence.reports[0], "sha256", "f" * 64)
        self.assertFalse(contract.match_terminal_attestation(attestation, marker))

    def test_red_success_evidence_rejects_and_blocked_never_matches_success(
        self,
    ) -> None:
        from tests import test_review_cycle_phase_contract as phase_tests

        helper = phase_tests.TerminalAttestationContractTests()
        success = helper.successful_machine()
        with self.assertRaises(phase_tests.CONTRACT.EvidenceViolation):
            success.mint_terminal_attestation(
                helper.evidence(success, criterion_passed=False)
            )

        blocked = phase_tests.machine()
        blocked.stop(
            phase_tests.CONTRACT.StopReason.OPERATOR_GATE,
            triggering_evidence="operator decision is still required",
            next_action="obtain the operator decision",
        )
        blocked.admit_terminal_owner(helper.protected_owner(blocked))
        attestation = blocked.mint_terminal_attestation(
            helper.evidence(
                blocked,
                report_paths=(phase_tests.SOURCE,),
                criterion_passed=False,
                gate_results=(False, False, False),
            )
        )
        self.assertFalse(
            phase_tests.CONTRACT.match_terminal_attestation(
                attestation, attestation.marker
            )
        )
        self.assertTrue(
            phase_tests.CONTRACT.match_terminal_attestation(
                attestation,
                attestation.marker,
                required_state=phase_tests.CONTRACT.Phase.BLOCKED,
            )
        )
