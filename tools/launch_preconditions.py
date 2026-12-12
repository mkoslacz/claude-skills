#!/usr/bin/env python3
"""Make `references/runtime-execution.md`'s three launch preconditions executable.

CR-57 (v11): the `## Mandatory HEAD precondition` and the `## Shared working
directory` rule 1 ("Declare disjoint ownership before launch... No path appears in
two lists") were enforced by nothing but prose. This tool checks all three for an
existing shared/sequential workspace in the orchestrator's pre-dispatch run:

1. **Disjoint ownership** — no path is claimed by more than one agent's declared
   file list.
2. **The base commit** — that existing workspace already sits on the expected base.
   This is a comparison only: any mismatch stops without changing HEAD, the index
   or the working tree. The orchestrator provisions an exact-base checkout. Isolated agent
   workspaces do not exist before launch; their prompts carry the copied post-launch
   HEAD/recovery block instead of routing through this pre-dispatch tool.
3. **Admission freshness** — every collection named by `--admission-collection`
   still reaches the checkout's own HEAD (`OP-01`). `round_close.py report` renders
   and commits the round's report as one atomic step, so a collection admitted
   before that commit is stale by the time a verifier launches and the verifier
   refuses on it — measured at 380,061 tokens across two refused launches, against
   the second this check costs. The refusal is `round_evidence.py`'s own, read here
   instead of after the launch is paid for. An absent collection refuses unless
   `--skip admission=REASON` records why this launch has no admission input.

Every breach class is derived from the supplied input, never counted or named
literally, the same shape `tools/skill_payload_budget.py::stale_exemptions` uses:
compute the offending set, report it sorted, and let its size speak for itself.

The `rung` subcommand is the Claude twin of the Codex probe resolver: it turns a
cardless agent's task class into exact launch arguments before launch, reading the
class row of `## Task-class routing policy` and the advisory Claude column, and
refuses an effort-bearing model on an interface without an explicit effort selector.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple


if __package__ in {None, ""}:  # `python3 tools/launch_preconditions.py`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from tools.protected_runtime_record import (
        LaunchCalibration,
        LaunchCalibrationRequest,
    )

_OWNER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:@/-]*$")
_ADVISORY_SECTION = re.compile(
    r"^## Advisory calibration\b.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL
)
_DELEGATED_CALIBRATION_SECTION = re.compile(
    r"^### Delegated Codex CLI calibration\b.*?(?=^### |^## |\Z)",
    re.MULTILINE | re.DOTALL,
)
_JUDGMENT_ROUTING_SECTION = re.compile(
    r"^## Independent judgment routing[ \t]*$.*?(?=^## |\Z)",
    re.MULTILINE | re.DOTALL,
)
_MODEL_AT_EFFORT = re.compile(r"^\s*([A-Z][A-Za-z0-9.-]*)\s+at\b")
_CODEX_MODEL_ID_IN_ARM = re.compile(r"\b(gpt-\d+(?:\.\d+)*-[a-z]+)\b")
_CODEX_EFFORT_ORDER = ("low", "medium", "high", "xhigh", "max", "ultra", "persistent")
_CALIBRATION_MODEL_ID = re.compile(r"`(gpt-[A-Za-z0-9.-]+)`")
_CODEX_MODEL_ID = re.compile(r"gpt-(\d+(?:\.\d+)*)-([a-z]+)")

RUNTIME_EXECUTION_CONTRACT = (
    Path(__file__).resolve().parents[1] / "references/runtime-execution.md"
)

# Minimum observed working CLI; the adapter records both version observations.
MINIMUM_CODEX_VERSION = (0, 153, 3)
# A whole codex-cli SemVer: core, optional prerelease, optional build. Identities
# compare as whole strings; group 4 is the prerelease, which precedes its release.
CODEX_VERSION = r"(\d+)\.(\d+)\.(\d+)(-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?"

# Keep the fast-path bound that catches a genuinely wedged version probe, but do
# not treat one scheduler-starved window as proof that Codex is unavailable.
# Callers can lower or raise the base for their own envelope; the one retry is
# wider and the persistent-hang path remains bounded.
CODEX_VERSION_PROBE_TIMEOUT_SECONDS = 10.0
CODEX_VERSION_PROBE_RETRY_FACTOR = 2.0

_MULTI_AGENT_CONFIG = "features.multi_agent=true"

# `references/runtime-execution.md` `## Delegated execution` routes a probe — a
# question, a smoke turn, a child-thread check — to the `economy` task class and
# pins its sandbox. These three names are that rule's resolver half: the pair comes
# from `resolve_codex_pair`, never from a literal model typed into a recipe.
PROBE_TASK_CLASS = "probe"
PROBE_TASK_CLASS_TIER = "economy"
PROBE_SANDBOX = "read-only"
VERIFICATION_TASK_CLASS = "verification"
VERIFICATION_SANDBOX = "read-only"
GUIDELESS_TASK_CLASSES = frozenset({PROBE_TASK_CLASS, VERIFICATION_TASK_CLASS})
# A fast-tier Codex model (Luna) runs the auxiliary classes at `high`, not its
# strongest effort: the `economy` row and the cardless classes below, whose route
# is `standard/default`. A `standard` card keeps the strongest accepted effort.
FAST_TIER_EFFORT = "high"
FAST_TIER_AUXILIARY_TASK_CLASSES = frozenset({"coordination", "research and drafting"})

# The launch precondition has one optional-by-input step.  Omitting its input is
# still a decision, so it uses the same explicit ``--skip STEP=REASON`` grammar
# as the wave closer instead of treating argparse's empty-list default as proof
# that admission was unnecessary.
ADMISSION_STEP = "admission"
ADMISSION_MISSING = (
    "admission collection missing: pass --admission-collection PATH or "
    "--skip admission=REASON"
)


class DelegatedPairUnresolved(ValueError):
    """The advisory table or live catalogue offers no such pair: unavailable, not malformed."""


def _delegated_pair_unresolved(reason: str) -> DelegatedPairUnresolved:
    return DelegatedPairUnresolved(f"DELEGATED_PAIR_UNRESOLVED: {reason}")


def parse_skip_declarations(
    declarations: Sequence[str], *, allowed_steps: Sequence[str]
) -> dict[str, str]:
    """Validate repeatable ``STEP=REASON`` declarations against a closed vocabulary.

    The first ``=`` separates the step from the operator's reason, so reasons may
    themselves contain ``=``.  Empty, duplicate, and unknown declarations are
    rejected as a group before a caller performs any work.
    """

    allowed = frozenset(allowed_steps)
    parsed: dict[str, str] = {}
    for declaration in declarations:
        step, separator, reason = declaration.partition("=")
        step = step.strip()
        reason = reason.strip()
        if not separator or not step or not reason:
            raise ValueError(
                "SKIP_DECLARATION_INVALID: expected --skip STEP=REASON with "
                "a non-empty step and reason"
            )
        if step not in allowed:
            choices = ", ".join(sorted(allowed))
            raise ValueError(f"SKIP_STEP_UNKNOWN: {step!r}; expected one of: {choices}")
        if step in parsed:
            raise ValueError(f"SKIP_STEP_DUPLICATE: {step!r}")
        parsed[step] = reason
    return parsed


def delegated_multi_agent_enabled(argv: Sequence[str]) -> bool:
    """Read the two supported Codex feature-enable argv shapes."""

    for index, argument in enumerate(argv):
        if (
            argument == "--enable"
            and index + 1 < len(argv)
            and argv[index + 1] == "multi_agent"
        ):
            return True
        if argument == "--enable=multi_agent":
            return True
        if argument in {"-c", "--config"} and index + 1 < len(argv):
            value = argv[index + 1]
        elif argument.startswith(("-c=", "--config=")):
            value = argument.split("=", 1)[1]
        else:
            continue
        if value.replace(" ", "").casefold() == _MULTI_AGENT_CONFIG:
            return True
    return False


def require_delegated_children_binding(
    argv: Sequence[str], *, adapter_reads_child_threads: bool
) -> bool:
    """Refuse multi-agent execution unless its child rollouts are reachable."""

    enabled = delegated_multi_agent_enabled(argv)
    if enabled and not adapter_reads_child_threads:
        raise ValueError(
            "DELEGATED_CHILDREN_UNREADABLE: multi_agent is enabled but this "
            "launch route cannot bind child rollout paths"
        )
    return enabled


def _markdown_cells(line: str) -> tuple[str, ...] | None:
    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return None
    return tuple(cell.strip() for cell in stripped[1:-1].split("|"))


#: The judgment ladder, weakest first, derived from the two orderings it rests on. A
#: floor admits its own rung and every stronger one; `standard/default` is no rung
#: because the floor table refuses it as a minimum.
JUDGMENT_TIERS = ("standard", "high")
JUDGMENT_PROFILES = ("default", "promoted")
JUDGMENT_LADDER = tuple(
    route
    for route in itertools.product(JUDGMENT_TIERS, JUDGMENT_PROFILES)
    if route != ("standard", "default")
)


def judgment_strength(route: tuple[str, str]) -> tuple[int, int]:
    """The one ordering of `tier/profile` routes every judgment consumer compares by."""

    return JUDGMENT_TIERS.index(route[0]), JUDGMENT_PROFILES.index(route[1])


def judgment_tiers(envelope: Mapping[str, Any], default: str) -> list[Any]:
    """Every tier field a protected envelope names; its floor is the strongest of them."""

    fields = ("required_reasoning_tier", "reasoning_tier")
    return [envelope[field] for field in fields if field in envelope] or [default]


def _calibrated_profile(runtime: str, tier: str, profile: str, contract: str) -> str:
    """A `promoted` profile on the top tier the column lists once resolves to that rung.

    The package Start profile picks a rung inside a tier. The top tier the runtime's
    advisory column lists once (Claude `high`) has no second rung to start on and no
    stronger tier above it, so the floor takes the rung it has instead of naming one no
    launch can resolve. A lower tier lacking its promoted rung is never lowered: it
    stays unresolved and the launch refuses. A contract with no readable advisory
    column leaves the route as asked, and so does `antigravity`, which has none.
    """

    if runtime == "antigravity" or profile != "promoted" or tier != JUDGMENT_TIERS[-1]:
        return profile
    try:
        if runtime == "claude-code":
            rungs = len(advisory_claude_column(contract).get(tier, ()))
        else:
            rungs = len(_advisory_codex_routes(contract).get(tier, ()))
    except ValueError:
        return profile
    return "default" if rungs == 1 else profile


def resolve_judgment_route(
    runtime: str,
    tier: str,
    profile: str,
    contract: str | None = None,
) -> tuple[str, str]:
    """Apply the independent judgment floor without inheriting a parent model.

    Both the task's required rung and the runtime's Markdown floor constrain the
    result, which names only a rung the runtime's calibration column defines. This
    resolves only protected judgment; implementation and mechanical execution keep
    their own routes and never call this function.
    """

    def refuse(detail: str) -> ValueError:
        return ValueError(f"JUDGMENT_ROUTE_UNRESOLVED: {detail}")

    runtime = "claude-code" if runtime == "claude" else runtime
    # `antigravity` is optional so a retained contract without its row still reads.
    runtimes = {"claude-code", "codex"}
    known = runtimes | {"antigravity"}
    if (
        runtime not in known
        or tier not in JUDGMENT_TIERS
        or profile not in JUDGMENT_PROFILES
    ):
        raise refuse(f"invalid protected route {runtime!r} {tier!r}/{profile!r}")
    if contract is None:
        try:
            contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
        except OSError as error:
            raise refuse("runtime contract is unreadable") from error
    sections = _JUDGMENT_ROUTING_SECTION.findall(contract)
    if len(sections) != 1:
        raise refuse("runtime contract has no unique independent judgment section")
    rows = [
        cells
        for line in sections[0].splitlines()
        if (cells := _markdown_cells(line)) is not None
    ]
    if (
        len(rows) < 2
        or rows[0] != ("Runtime", "Minimum tier", "Minimum profile")
        or len(rows[1]) != 3
        or any(re.fullmatch(r":?-{3,}:?", cell) is None for cell in rows[1])
    ):
        raise refuse("independent judgment table header is invalid")
    floors: dict[str, tuple[str, str]] = {}
    for row in rows[2:]:
        if len(row) != 3 or any(
            re.fullmatch(r"`[a-z][a-z-]*`", cell) is None for cell in row
        ):
            raise refuse("independent judgment table row is invalid")
        name, minimum_tier, minimum_profile = (cell[1:-1] for cell in row)
        if (
            name not in known
            or name in floors
            or minimum_tier not in JUDGMENT_TIERS
            or minimum_profile not in JUDGMENT_PROFILES
            or (minimum_tier, minimum_profile) == ("standard", "default")
        ):
            raise refuse("independent judgment table floor is invalid or ambiguous")
        floors[name] = (minimum_tier, minimum_profile)
    if not runtimes <= floors.keys():
        raise refuse("independent judgment table must name each runtime once")
    if runtime not in floors:
        raise refuse(f"independent judgment table names no {runtime!r} floor")
    route = max((tier, profile), floors[runtime], key=judgment_strength)
    return route[0], _calibrated_profile(runtime, *route, contract)


def _calibration_model_ids(contract: str) -> tuple[str, ...]:
    """Every catalogue identifier the dated delegated calibration names."""

    sections = _DELEGATED_CALIBRATION_SECTION.findall(contract)
    if len(sections) != 1:
        raise _delegated_pair_unresolved(
            "runtime contract has no unique delegated calibration section"
        )
    return tuple(dict.fromkeys(_CALIBRATION_MODEL_ID.findall(sections[0])))


def _calibration_model_id(contract: str, family_prefix: str, display_name: str) -> str:
    """Bind one advisory display name to its own catalogue identifier.

    The table header names the model family (`GPT-6`) and its cells name variants
    (`Sol`, `Astra`). Restrict the identifier lookup to that family so a retained
    historical catalogue entry such as `gpt-5.6-sol` cannot shadow `gpt-6.1-sol`.
    Minor releases belong to the same major family as its column header.
    """

    suffix = display_name.casefold()
    family_version = tuple(
        int(part) for part in family_prefix.removeprefix("gpt-").split(".")
    )
    matches = [
        model
        for model in _calibration_model_ids(contract)
        if (parsed := codex_line_version(model)) is not None
        and parsed[1][: len(family_version)] == family_version
        and parsed[0] == suffix
    ]
    if len(matches) != 1:
        raise _delegated_pair_unresolved(
            f"delegated calibration names no unique model for {display_name!r}"
        )
    return matches[0]


def codex_line_version(model: str) -> tuple[str, tuple[int, ...]] | None:
    """Read `gpt-<version>-<line>` as its line and numeric version, or ``None``.

    The version is dotted and orders by component (`5.6` < `6` < `6.1` < `7`);
    exactly one line token follows it, so `gpt-7-sol-mini`, `gpt-reserve` and
    `gpt-5.5` are releases of no line. Separate from the Claude reader.
    """

    match = _CODEX_MODEL_ID.fullmatch(model)
    if match is None:
        return None
    version, line = match.groups()
    return line, tuple(int(part) for part in version.split("."))


def _newest_offered(minimum: str, offered: Iterable[object]) -> str:
    """The highest-version offered release of *minimum*'s line at or above it.

    *minimum* is the identifier the calibration binds the routed line to. With
    no offered release qualifying, it is returned unchanged, so the caller's
    exact lookup keeps its named refusal; an unreadable minimum is only itself.
    """

    floor = codex_line_version(minimum)
    if floor is None:
        return minimum
    releases = [
        (release[1], model)
        for model in offered
        if isinstance(model, str)
        and (release := codex_line_version(model)) is not None
        and release[0] == floor[0]
        and release[1] >= floor[1]
    ]
    return max(releases)[1] if releases else minimum


def _advisory_codex_routes(contract: str) -> dict[str, tuple[str, ...]]:
    """Read tier/model arms from the advisory table's named GPT family column."""

    sections = _ADVISORY_SECTION.findall(contract)
    if len(sections) != 1:
        raise _delegated_pair_unresolved(
            "runtime contract has no unique Advisory calibration section"
        )
    rows = [
        cells for line in sections[0].splitlines() if (cells := _markdown_cells(line))
    ]
    headers = [
        (index, cells)
        for index, cells in enumerate(rows)
        if cells and cells[0].strip("`*").casefold() == "tier"
    ]
    if len(headers) != 1:
        raise _delegated_pair_unresolved("advisory table has no unique Tier header")
    header_index, header = headers[0]
    columns = [
        (index, match)
        for index, cell in enumerate(header)
        if (
            match := re.search(
                r"\b(gpt-[0-9]+(?:\.[0-9]+)?)\s+family\b", cell.casefold()
            )
        )
    ]
    if len(columns) != 1:
        raise _delegated_pair_unresolved(
            "advisory table has no unique GPT family column"
        )
    column, family_match = columns[0]
    family_prefix = family_match.group(1)
    routes: dict[str, tuple[str, ...]] = {}
    for cells in rows[header_index + 1 :]:
        if len(cells) <= column:
            continue
        tier = cells[0].strip("`*").casefold()
        if not re.fullmatch(r"[a-z][a-z0-9-]*", tier):
            continue
        arms = tuple(part.strip() for part in cells[column].split("→"))
        models = []
        for arm in arms:
            model_match = _MODEL_AT_EFFORT.match(arm)
            if model_match is None:
                raise _delegated_pair_unresolved(
                    f"{family_prefix.upper()} cell for tier {tier!r} has no model arm"
                )
            explicit_ids = _CODEX_MODEL_ID_IN_ARM.findall(arm)
            if explicit_ids:
                parsed = codex_line_version(explicit_ids[0])
                family_version = tuple(
                    int(part) for part in family_prefix.removeprefix("gpt-").split(".")
                )
                if (
                    len(explicit_ids) != 1
                    or parsed is None
                    or parsed[0] != model_match.group(1).casefold()
                    or parsed[1][: len(family_version)] != family_version
                ):
                    raise _delegated_pair_unresolved(
                        f"{family_prefix.upper()} cell for tier {tier!r} has an "
                        "ambiguous or mismatched model identifier"
                    )
                models.append(explicit_ids[0])
            elif models and (
                previous := codex_line_version(models[-1])
            ) is not None and previous[0] == model_match.group(1).casefold():
                models.append(models[-1])
            else:
                models.append(
                    _calibration_model_id(contract, family_prefix, model_match.group(1))
                )
        if tier in routes:
            raise _delegated_pair_unresolved(
                f"advisory table names tier {tier!r} more than once"
            )
        routes[tier] = tuple(models)
    if not routes:
        raise _delegated_pair_unresolved("advisory table has no tier rows")
    return routes


def _advisory_codex_efforts(contract: str) -> dict[str, tuple[str | None, ...]]:
    """Read exact effort tokens in the Codex cells; old strongest-effort rows stay readable."""

    sections = _ADVISORY_SECTION.findall(contract)
    if len(sections) != 1:
        raise _delegated_pair_unresolved(
            "runtime contract has no unique Advisory calibration section"
        )
    rows = [
        cells for line in sections[0].splitlines() if (cells := _markdown_cells(line))
    ]
    headers = [
        (index, cells)
        for index, cells in enumerate(rows)
        if cells and cells[0].strip("`*").casefold() == "tier"
    ]
    if len(headers) != 1:
        raise _delegated_pair_unresolved("advisory table has no unique Tier header")
    header_index, header = headers[0]
    columns = [
        index
        for index, cell in enumerate(header)
        if re.search(r"\bgpt-[0-9]+(?:\.[0-9]+)?\s+family\b", cell.casefold())
    ]
    if len(columns) != 1:
        raise _delegated_pair_unresolved(
            "advisory table has no unique GPT family column"
        )
    column = columns[0]
    efforts: dict[str, tuple[str | None, ...]] = {}
    for cells in rows[header_index + 1 :]:
        if len(cells) <= column:
            continue
        tier = cells[0].strip("`*").casefold()
        if not re.fullmatch(r"[a-z][a-z0-9-]*", tier):
            continue
        efforts[tier] = tuple(
            match.group(1)
            if "else" not in arm.casefold()
            and (match := re.search(r"\bat\s+`([^`]+)`", arm))
            else None
            for arm in cells[column].split("→")
        )
    if not efforts:
        raise _delegated_pair_unresolved("advisory table has no tier rows")
    return efforts


# --- the advisory Claude column --------------------------------------------------------

#: The advisory table's Claude column has one parser, shared by every reader of it:
#: `tools/wave_driver.py::advisory_claude_routes` projects card-wave launch pairs
#: from it, and `rung` below resolves a cardless agent's launch from it.  One arm of
#: a cell is a family and its version, then either the efforts it is read at or the
#: contract's own mark that the model takes no effort at all.  No listed arm carries
#: that mark today, and only enumeration evidence proves a launched model effortless.
CLAUDE_COLUMN = "claude family"
EFFORTLESS_ARM_MARK = "no `effort` parameter"
_CLAUDE_ARM = re.compile(r"([A-Z][A-Za-z]*)\s+(\d[\d.]*)")
_CLAUDE_ARM_EFFORTS = re.compile(r"\s+at\s+(`[a-z]+`(?:/`[a-z]+`)*)")
_CLAUDE_ALTERNATIVE = re.compile(r"\s+(?:—\s+)?or\s+(?=[A-Z])")
_BACKTICKED = re.compile(r"`([^`]+)`")
#: A dated snapshot (`-20251001`): an 8-digit final component, never a minor
#: version, and it orders nothing. `_claude_arm` and `claude_model` share it.
_CLAUDE_SNAPSHOT = r"-(\d{8})"
_CLAUDE_MODEL_ID = re.compile(
    rf"claude-([a-z]+)-(\d+)(?:-(?!\d{{8}}\Z)(\d+))?(?:{_CLAUDE_SNAPSHOT})?"
)


class AdvisoryTableError(ValueError):
    """The advisory calibration table cannot be read as a Claude column."""


@dataclass(frozen=True)
class ClaudeArm:
    """One listed combination: the canonical model id and the efforts it is read at.

    ``efforts`` is empty exactly when the table marks the model as taking no
    effort parameter; an arm naming neither an effort nor that mark is never
    built, so an empty tuple is always the table's own statement.
    """

    model: str
    efforts: tuple[str, ...]

    @property
    def effort(self) -> str | None:
        return self.efforts[0] if self.efforts else None


#: A rung's listed alternatives, first-listed first; ``None`` marks one the
#: column's grammar cannot read, so a reader that needs it refuses by name.
ClaudeRung = tuple[ClaudeArm | None, ...]


def _claude_arm(text: str) -> ClaudeArm | None:
    stripped = text.strip()
    head = _CLAUDE_ARM.match(stripped)
    if head is None:
        return None
    family, version = head.groups()
    model = f"claude-{family.casefold()}-{version.replace('.', '-')}"
    # A cell may name the exact transcript identifier (`claude-haiku-4-5-20251001`,
    # a dated snapshot); it must extend the family and version the arm spells.
    named = [
        token for token in _BACKTICKED.findall(stripped) if token.startswith("claude-")
    ]
    if len(named) > 1 or (
        named
        and named[0] != model
        and re.fullmatch(re.escape(model) + _CLAUDE_SNAPSHOT, named[0]) is None
    ):
        return None
    if named:
        model = named[0]
    efforts = _CLAUDE_ARM_EFFORTS.match(stripped, head.end())
    if efforts is not None:
        return ClaudeArm(model, tuple(_BACKTICKED.findall(efforts.group(1))))
    if EFFORTLESS_ARM_MARK in stripped:
        return ClaudeArm(model, ())
    return None


def advisory_claude_column(contract: str) -> dict[str, tuple[ClaudeRung, ...]]:
    """Every tier's ordered rungs, each with its listed alternatives, in table order.

    A cell's `→` separates ordered rungs (the `default` rung, then the `promoted`
    one); an `or` inside a rung separates within-row alternatives.  The model half
    is the canonical identifier (`claude-opus-5-5`) a launch passes; no alias is
    ever launched.
    """

    sections = _ADVISORY_SECTION.findall(contract)
    if len(sections) != 1:
        raise AdvisoryTableError(
            "the runtime contract has no unique advisory calibration section"
        )
    rows = [
        cells for line in sections[0].splitlines() if (cells := _markdown_cells(line))
    ]
    headers = [
        (index, cells)
        for index, cells in enumerate(rows)
        if cells and cells[0].strip("`*").casefold() == "tier"
    ]
    if len(headers) != 1:
        raise AdvisoryTableError("the advisory table has no unique Tier header")
    header_index, header = headers[0]
    columns = [
        index for index, cell in enumerate(header) if CLAUDE_COLUMN in cell.casefold()
    ]
    if len(columns) != 1:
        raise AdvisoryTableError(
            "the advisory table has no unique Claude family column"
        )
    column = columns[0]
    tiers: dict[str, tuple[ClaudeRung, ...]] = {}
    for cells in rows[header_index + 1 :]:
        if len(cells) <= column:
            continue
        name = cells[0].strip("`*").casefold()
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            continue
        if name in tiers:
            raise AdvisoryTableError(f"the advisory table names tier {name!r} twice")
        tiers[name] = tuple(
            tuple(
                _claude_arm(alternative)
                for alternative in _CLAUDE_ALTERNATIVE.split(rung.strip())
            )
            for rung in cells[column].split("→")
        )
    if not tiers:
        raise AdvisoryTableError("the advisory table has no tier rows")
    return tiers


class ClaudeModel(NamedTuple):
    """A canonical Claude identifier read as its family, version and snapshot."""

    family: str
    version: tuple[int, int]
    snapshot: str | None


def claude_model(model: str) -> ClaudeModel | None:
    """Read `claude-<line>-<major>[-<minor>][-<YYYYMMDD>]`, or ``None``.

    The family is the line token; the version is ``(major, minor)`` as integers,
    a missing minor reading 0; an 8-digit tail is the snapshot. Anything else --
    an alias, `claude-3-5-sonnet-…`, a Codex id, a suffixed id -- has no identity.
    """

    match = _CLAUDE_MODEL_ID.fullmatch(model)
    if match is None:
        return None
    family, major, minor, snapshot = match.groups()
    return ClaudeModel(family, (int(major), int(minor or 0)), snapshot)


def model_at_or_above(model: str, minimum: str) -> bool:
    """Whether *model* meets a listed or declared *minimum* as its family minimum.

    The one predicate every Claude agreement site reads: the identical string,
    or a `claude_model` release of the same family at an equal or newer version.
    A string outside that grammar agrees only when exactly equal, so a Codex
    model or a fixture name keeps exact comparison; the effort stays the caller's.
    """

    if model == minimum:
        return True
    launched, listed = claude_model(model), claude_model(minimum)
    return (
        launched is not None
        and listed is not None
        and launched.family == listed.family
        and launched.version >= listed.version
    )


def codex_grant_models() -> tuple[str, ...]:
    """Return the default plus every model named by the live advisory table."""

    try:
        contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
    except OSError as error:
        raise _delegated_pair_unresolved(
            f"cannot read {RUNTIME_EXECUTION_CONTRACT}"
        ) from error
    sections = _DELEGATED_CALIBRATION_SECTION.findall(contract)
    defaults = (
        re.findall(
            r"The current catalogue default is\s+`([^`]+)`", sections[0]
        )
        if len(sections) == 1
        else []
    )
    if len(sections) == 1 and not defaults:
        defaults = re.findall(
            r"`([^`]+)`\s*\(the\s+catalogue\s+default\)", sections[0]
        )
    if len(defaults) != 1:
        raise _delegated_pair_unresolved(
            "delegated calibration names no unique catalogue default"
        )
    ordered = [defaults[0]]
    for models in _advisory_codex_routes(contract).values():
        for model in models:
            if model not in ordered:
                ordered.append(model)
    return tuple(ordered)


def fast_tier_effort(model: str, offered: Sequence[str], strongest: str) -> str:
    """`high` for a fast-tier model whose catalogue offers it, else *strongest*."""

    from tools.workflow_codex import _is_fast_tier_default_model

    if FAST_TIER_EFFORT in offered and _is_fast_tier_default_model(model):
        return FAST_TIER_EFFORT
    return strongest


def resolve_codex_pair(
    tier: str,
    profile: str,
    catalogue: Mapping[str, Any],
    *,
    transport: str = "cli",
    contract: str | None = None,
    auxiliary: bool = False,
) -> tuple[str, str]:
    """Resolve one plan tier/profile through the contract and live catalogue.

    ``contract`` is the runtime contract's text when the caller already holds
    it, so one resolution reads one table; omitted, the shipped file is read.
    The calibrated identifier is its line's minimum: the newest release of that
    line the catalogue offers at or above it is selected (`codex_line_version`).
    Current rows bind an exact effort, which is required on that newest release.
    Historical rows without an exact effort retain their former strongest-effort
    behavior. Auxiliary cardless classes use the economy pair when it is explicit.
    """

    if contract is None:
        try:
            contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
        except OSError as error:
            raise _delegated_pair_unresolved(
                f"cannot read {RUNTIME_EXECUTION_CONTRACT}"
            ) from error
    routes = _advisory_codex_routes(contract)
    effort_routes = _advisory_codex_efforts(contract)
    route_tier = PROBE_TASK_CLASS_TIER if tier == PROBE_TASK_CLASS else tier
    auxiliary = auxiliary or tier in (PROBE_TASK_CLASS, PROBE_TASK_CLASS_TIER)
    selected_tier = route_tier
    if auxiliary and effort_routes.get("economy", (None,))[0] is not None:
        selected_tier = "economy"
    arms = routes.get(selected_tier)
    if arms is None:
        raise _delegated_pair_unresolved(f"advisory table names no tier {tier!r}")
    if profile == "default":
        arm_index = 0
        model = arms[arm_index]
    elif profile == "promoted" and len(arms) == 2:
        arm_index = 1
        model = arms[arm_index]
    else:
        raise _delegated_pair_unresolved(
            f"tier {tier!r} has no unambiguous {profile!r} arm"
        )
    calibrated_efforts = effort_routes.get(selected_tier, ())
    calibrated_effort = (
        calibrated_efforts[arm_index]
        if arm_index < len(calibrated_efforts)
        else None
    )

    if not isinstance(catalogue, Mapping):
        raise _delegated_pair_unresolved("catalogue is unreadable")
    if transport == "native":
        if catalogue.get("schema") != "codex-native-capabilities-v1":
            raise _delegated_pair_unresolved(
                "native tool catalogue required; model/list is not native evidence"
            )
        models = catalogue.get("models")
        if isinstance(models, Mapping):
            model = _newest_offered(model, models)
        efforts = models.get(model) if isinstance(models, Mapping) else None
        if (
            not isinstance(efforts, list)
            or not efforts
            or any(not isinstance(e, str) or not e for e in efforts)
        ):
            raise _delegated_pair_unresolved(
                f"advisory model {model!r} has no accepted effort on native transport"
            )
        if calibrated_effort is not None:
            if calibrated_effort not in efforts:
                raise _delegated_pair_unresolved(
                    f"advisory model {model!r} does not offer calibrated effort "
                    f"{calibrated_effort!r} on native transport"
                )
            return model, calibrated_effort
        return model, fast_tier_effort(model, efforts, efforts[-1]) if auxiliary else efforts[-1]
    if transport != "cli" or catalogue.get("schema") == "codex-native-capabilities-v1":
        raise _delegated_pair_unresolved(
            "CLI model/list required; native availability is not CLI evidence"
        )
    if not isinstance(catalogue, Mapping):
        raise _delegated_pair_unresolved("model/list is unreadable")
    result = catalogue.get("result", catalogue)
    if not isinstance(result, Mapping) or result.get("nextCursor") is not None:
        raise _delegated_pair_unresolved("model/list is incomplete")
    rows = result.get("data")
    if not isinstance(rows, list) or any(not isinstance(row, Mapping) for row in rows):
        raise _delegated_pair_unresolved("model/list is unreadable")
    model = _newest_offered(model, (row.get("model") for row in rows))
    matches = [row for row in rows if row.get("model") == model]
    if len(matches) != 1:
        raise _delegated_pair_unresolved(
            f"advisory model {model!r} is not uniquely present in model/list"
        )
    efforts = matches[0].get("supportedReasoningEfforts")
    if not isinstance(efforts, list) or not efforts:
        raise _delegated_pair_unresolved(
            f"advisory model {model!r} has no accepted effort"
        )
    offered = [
        item.get("reasoningEffort")
        for item in efforts
        if isinstance(item, Mapping)
        and isinstance(item.get("reasoningEffort"), str)
        and item.get("reasoningEffort")
    ]
    if calibrated_effort is not None:
        if calibrated_effort not in offered:
            raise _delegated_pair_unresolved(
                f"advisory model {model!r} does not offer calibrated effort "
                f"{calibrated_effort!r} on CLI transport"
            )
        return model, calibrated_effort
    if not offered:
        raise _delegated_pair_unresolved(
            f"advisory model {model!r} has no readable strongest effort"
        )
    effort = fast_tier_effort(model, offered, offered[-1]) if auxiliary else offered[-1]
    return model, effort


def judgment_pairs_at_or_above(
    runtime: str,
    floor: tuple[str, str],
    contract: str,
    *,
    catalogue: Mapping[str, Any] | str | None = None,
    transport: str = "cli",
) -> list[tuple[str, str]]:
    """Every launch pair the runtime's calibration offers at or above ``floor``.

    The one ladder preflight, the Codex launch and the terminal owner share. The first
    two pass today's resolved floor; the terminal owner passes the floor a retained
    owner was launched under, so reading history never applies new policy. A Claude
    rung lists every combination its advisory cell names; a Codex rung is the one pair
    ``resolve_codex_pair`` resolves against the live ``catalogue``. A Codex rung the
    catalogue cannot offer adds nothing, so the caller sees an empty set and refuses
    naming the floor; any other failure propagates under its own name.

    An `antigravity` rung, at every rung, is the one judgment ID `agy_models`
    resolves (G-440-Q4), offered only when ``catalogue`` — the text of an
    `agy models` listing — lists it (G-440-Q3); its effort is the ID's own suffix.

    Each Claude pair is a listed family minimum: a caller admits a model through
    `model_at_or_above` and an effort by equality, never by membership, so a
    newer release of a listed family needs no table edit and no second parser.
    """

    runtime = "claude-code" if runtime == "claude" else runtime
    if floor not in JUDGMENT_LADDER:
        raise ValueError(
            f"JUDGMENT_ROUTE_UNRESOLVED: {floor[0]}/{floor[1]} is no judgment rung"
        )
    if runtime == "codex" and not isinstance(catalogue, Mapping):
        raise ValueError(
            "JUDGMENT_ROUTE_UNRESOLVED: a Codex ladder needs its catalogue"
        )
    if runtime == "antigravity":
        if not isinstance(catalogue, str):
            raise ValueError(
                "JUDGMENT_ROUTE_UNRESOLVED: an Antigravity ladder needs its "
                "`agy models` listing"
            )
        from tools import agy_models

        agy_id = agy_models.resolve(*agy_models.JUDGMENT_PAIR)
        if agy_id not in agy_models.live_ids(catalogue):
            return []
        return [(agy_id, agy_id.rsplit("-", 1)[1])]
    if runtime not in ("claude-code", "codex"):
        raise ValueError(f"JUDGMENT_ROUTE_UNRESOLVED: invalid runtime {runtime!r}")
    if runtime == "codex":
        _advisory_codex_routes(contract)  # a corrupt table is not an unavailable rung
    pairs: list[tuple[str, str]] = []
    for tier, profile in JUDGMENT_LADDER[JUDGMENT_LADDER.index(floor) :]:
        if runtime == "claude-code":
            rungs = advisory_claude_column(contract).get(tier, ())
            index = JUDGMENT_PROFILES.index(profile)
            if len(rungs) > index:
                pairs.extend(
                    (arm.model, effort)
                    for arm in rungs[index]
                    if arm is not None
                    for effort in arm.efforts
                )
            continue
        assert isinstance(catalogue, Mapping)
        try:
            pairs.append(
                resolve_codex_pair(
                    tier, profile, catalogue, transport=transport, contract=contract
                )
            )
        except DelegatedPairUnresolved:
            continue
    return pairs


def argv_flag_value(argv: Sequence[str], flag: str) -> str | None:
    """Read one `--flag value` or `--flag=value` argument, or None."""

    for index, argument in enumerate(argv):
        if argument == flag and index + 1 < len(argv):
            return argv[index + 1]
        if argument.startswith(f"{flag}="):
            return argument.split("=", 1)[1]
    return None


def argv_effort(argv: Sequence[str]) -> str | None:
    """Read the effort a `codex exec` argv pins, whichever selector spells it."""

    for index, argument in enumerate(argv):
        if argument in {"-c", "--config"} and index + 1 < len(argv):
            value = argv[index + 1]
        elif argument.startswith(("-c=", "--config=")):
            value = argument.split("=", 1)[1]
        else:
            continue
        if value.startswith("model_reasoning_effort="):
            return value.split("=", 1)[1].strip("\"'")
    return None


def probe_launch_coordinates(
    catalogue: Mapping[str, Any],
    *,
    model: str | None = None,
    effort: str | None = None,
    sandbox: str | None = None,
) -> tuple[str, str, str]:
    """Resolve a probe's model, effort and sandbox from the live catalogue.

    A typed coordinate is never a second source of truth: it may only agree with
    what the resolver answers, and a disagreement refuses under the same name
    `round_evidence.declare` uses for the identical conflict.
    """

    resolved_model, resolved_effort = resolve_codex_pair(
        PROBE_TASK_CLASS, "default", catalogue
    )
    if (model is not None and model != resolved_model) or (
        effort is not None and effort != resolved_effort
    ):
        raise ValueError(
            "DELEGATED_PAIR_DISAGREES: probe pins "
            f"{model or resolved_model}/{effort or resolved_effort} against resolved "
            f"{resolved_model}/{resolved_effort}"
        )
    if sandbox is not None and sandbox != PROBE_SANDBOX:
        raise ValueError(
            f"DELEGATED_SANDBOX_DISAGREES: a probe pins --sandbox {PROBE_SANDBOX}, "
            f"not {sandbox!r}"
        )
    return resolved_model, resolved_effort, PROBE_SANDBOX


def launch_context_catalogue(context: Path | None) -> Mapping[str, Any]:
    """Read this dispatch's complete `model/list` through the launch context."""

    if context is None:
        raise ValueError("CODEX_LAUNCH_CONTEXT_REQUIRED: pass --launch-context JSON")
    catalogue = json.loads(
        Path(json.loads(context.read_text())["catalogue"]).read_text()
    )
    if not isinstance(catalogue, Mapping):
        raise _delegated_pair_unresolved("model/list is unreadable")
    return catalogue


def probe_exec_command(command: Sequence[str], context: Path | None) -> list[str]:
    """Complete a `codex exec` probe argv from the resolver, never from a recipe.

    The resolved selectors are spliced in directly after the `exec` verb rather
    than appended, so they never land behind the prompt positional.
    """

    model, effort, sandbox = probe_launch_coordinates(
        launch_context_catalogue(context),
        model=argv_flag_value(command, "--model"),
        effort=argv_effort(command),
        sandbox=argv_flag_value(command, "--sandbox"),
    )
    resolved: list[str] = []
    if argv_flag_value(command, "--model") is None:
        resolved += ["--model", model]
    if argv_flag_value(command, "--sandbox") is None:
        resolved += ["--sandbox", sandbox]
    if argv_effort(command) is None:
        resolved += ["-c", f"model_reasoning_effort={effort}"]
    at = 1 if command[:1] == ["exec"] else 0
    return [*command[:at], *resolved, *command[at:]]


def codex_preflight(
    version: str, catalogue: Mapping[str, Any], model: str, effort: str
) -> None:
    """Check the resolved pair against this dispatch's complete model/list result.

    No agent is launched here. ``resolve_codex_pair`` owns table calibration;
    this validator uses the active account catalogue, never a remembered list.
    """
    label = f"DELEGATED_MODEL_UNREACHABLE: model {model!r} on {version.strip() or 'unknown codex-cli'}"
    match = re.fullmatch(f"codex-cli {CODEX_VERSION}", version.strip())
    if match is None or (*map(int, match.groups()[:3]), not match[4]) < (
        *MINIMUM_CODEX_VERSION,
        True,
    ):
        minimum = ".".join(map(str, MINIMUM_CODEX_VERSION))
        raise ValueError(f"{label}: requires codex-cli {minimum} or newer")
    if not isinstance(catalogue, Mapping) or not model or not effort:
        raise ValueError(f"{label}: model/list or resolved pair is unreadable")
    result = catalogue.get("result", catalogue)
    if not isinstance(result, Mapping) or result.get("nextCursor") is not None:
        raise ValueError(f"{label}: model/list is incomplete")
    rows = result.get("data")
    if not isinstance(rows, list) or any(not isinstance(row, Mapping) for row in rows):
        raise ValueError(f"{label}: model/list is unreadable")
    matches = [row for row in rows if row.get("model") == model]
    if len(matches) != 1:
        raise ValueError(
            f"{label}: resolved model is not uniquely available to this account"
        )
    efforts = matches[0].get("supportedReasoningEfforts", [])
    if not isinstance(efforts, list) or effort not in {
        row.get("reasoningEffort") for row in efforts if isinstance(row, Mapping)
    }:
        raise ValueError(f"{label}: resolved effort {effort!r} is unavailable")


# --- Codex CLI/app-server launch calibration -------------------------------------------
#
# Two plan tiers may resolve to one pair (`standard/default` and `economy/default` both
# name Luna at its strongest effort). `tier_honouring` accepts that collapse only for a
# row whose tier this section re-derives from launch evidence: the rollout Codex wrote
# for that exact launch, the catalogue the launch call named, and the contract. The
# declaration is orchestrator-written and editable, so its typed `calibration` selects
# nothing by itself: it is honoured only when the launched prompt the rollout records
# ends with that object's digest (`bind_launch_calibration`, written by `codex_wave`).
# Otherwise every toolkit contract the prompt's protocol digest admits must agree. Only
# toolkit commits made no later than the rollout's first event are candidates. No text
# field grants anything.

#: The toolkit whose history anchors a launch's contract; a reader passes another root
#: only to read a fixture toolkit.
TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
WORKER_PROTOCOL_PATH = "references/worker-execution-protocol.md"
RUNTIME_CONTRACT_PATH = "references/runtime-execution.md"
CODEX_LAUNCH_CALIBRATION_SCHEMA = "codex-launch-calibration-v1"
#: The launch calls every declaring launcher writes beside its declaration.
LAUNCH_CALLS_NAME = "calls.json"
_PROMPT_PROTOCOL_DIGEST = re.compile(
    r"\AWorker protocol: references/worker-execution-protocol\.md\n"
    r"Resolved toolkit: [^\n]*\n"
    r"Worker protocol SHA256: sha256:([0-9a-f]{64})\n"
)
_OBJECT_ID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
_THREAD_CLIENT = "codex_thread.py"
_APP_SERVER_FLAGS = ("--cd", "--model", "--effort", "--prompt")
EXEC_ROUTE_REFUSAL = (
    "exec route: `tools/codex exec` replaces itself with `codex exec` and writes no "
    "result manifest, and `codex exec` takes its prompt positionally or from stdin, so "
    "no runtime-written rollout is bound to this declaration's argv"
)
#: The typed calibration object's fields, exactly; every value is text.
CALIBRATION_FIELDS = (
    "schema",
    "tier",
    "profile",
    "model",
    "effort",
    "contract_blob",
    "catalogue_sha256",
)
#: The one line `codex_wave` appends to each agent's launched prompt, after the
#: generated brief and one blank line: the SHA-256 of that agent's canonical
#: calibration object. Codex records the prompt it received in the rollout, so the
#: digest is runtime-written bytes that an edit of the declaration cannot follow.
LAUNCH_CALIBRATION_LINE = (
    "Launch calibration SHA256: sha256:{digest} (launch evidence the orchestrator's "
    "tier check re-reads; it asks nothing of you)\n"
)
_LINE_HEAD, _LINE_TAIL = LAUNCH_CALIBRATION_LINE.split("{digest}")
_BOUND_CALIBRATION = re.compile(
    "\n\n" + re.escape(_LINE_HEAD) + "([0-9a-f]{64})" + re.escape(_LINE_TAIL) + r"\Z"
)


class _CalibrationRefused(ValueError):
    """One launch-evidence fact is missing or disagrees; the row stays uncalibrated."""


def launch_calibration_digest(calibration: Mapping[str, str]) -> str:
    """SHA-256 of the calibration object's canonical JSON (sorted, compact, ASCII)."""

    canonical = json.dumps(
        dict(calibration), sort_keys=True, separators=(",", ":"), ensure_ascii=True
    )
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def bind_launch_calibration(prompt: str, calibration: Mapping[str, str]) -> str:
    """The launched prompt: the generated brief, a blank line, the binding line."""

    if not prompt.endswith("\n"):
        raise ValueError("a generated brief ends with a newline before its binding")
    return (
        prompt
        + "\n"
        + LAUNCH_CALIBRATION_LINE.format(digest=launch_calibration_digest(calibration))
    )


def split_launch_calibration(prompt: object) -> tuple[str, str] | None:
    """The brief and the bound calibration digest, or ``None`` for an unbound prompt."""

    if not isinstance(prompt, str):
        return None
    match = _BOUND_CALIBRATION.search(prompt)
    if match is None:
        return None
    return prompt[: match.start() + 1], match.group(1)


def unbind_launch_calibration(
    argv: Sequence[object], calibration: object
) -> list[object]:
    """*argv* with its ``--prompt`` binding removed, once it binds *calibration*.

    A declaring reader admits the generated brief, never a suffix: a prompt that
    ends with a binding line must bind exactly the calibration object the
    declaration itself records for that launch, and the brief before it is what
    the caller then validates. An unbound prompt is returned unchanged.
    """

    arguments = list(argv)
    if "--prompt" not in arguments:
        return arguments
    index = arguments.index("--prompt") + 1
    split = split_launch_calibration(
        arguments[index] if index < len(arguments) else None
    )
    if split is None:
        return arguments
    brief, digest = split
    if (
        not isinstance(calibration, Mapping)
        or launch_calibration_digest(calibration) != digest
    ):
        raise ValueError(
            f"LAUNCH_CALIBRATION_UNBOUND: the launched prompt binds calibration "
            f"sha256:{digest[:12]}, not the calibration this declaration records"
        )
    arguments[index] = brief
    return arguments


def read_runtime_contract(toolkit_root: Path | None = None) -> str:
    """Read the runtime contract's exact bytes once, as the text every reader shares."""

    path = (
        RUNTIME_EXECUTION_CONTRACT
        if toolkit_root is None
        else toolkit_root / RUNTIME_CONTRACT_PATH
    )
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise _delegated_pair_unresolved(f"cannot read {path}") from error


def git_blob_oid(data: bytes, toolkit_root: Path | None = None) -> str:
    """The Git blob id of *data*, as `git hash-object` computes it in the toolkit."""

    result = subprocess.run(
        ["git", "hash-object", "--stdin"],
        cwd=toolkit_root or TOOLKIT_ROOT,
        input=data,
        capture_output=True,
        check=False,
        timeout=30,
    )
    oid = result.stdout.decode("ascii", "replace").strip()
    if result.returncode or not _OBJECT_ID.fullmatch(oid):
        raise _delegated_pair_unresolved("git hash-object cannot name the contract")
    return oid


def codex_launch_calibration(
    *,
    tier: str,
    profile: str,
    model: str,
    effort: str,
    contract: str,
    catalogue: bytes,
    toolkit_root: Path | None = None,
) -> dict[str, str]:
    """The typed evidence a declaration records for one contract-derived pair."""

    return {
        "schema": CODEX_LAUNCH_CALIBRATION_SCHEMA,
        "tier": tier,
        "profile": profile,
        "model": model,
        "effort": effort,
        "contract_blob": git_blob_oid(contract.encode("utf-8"), toolkit_root),
        "catalogue_sha256": hashlib.sha256(catalogue).hexdigest(),
    }


def _toolkit_git(root: Path, *arguments: str, stdin: bytes = b"") -> bytes:
    try:
        result = subprocess.run(
            ["git", *arguments],
            cwd=root,
            input=stdin,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise _CalibrationRefused(
            f"cannot read the toolkit history at {root}: git {arguments[0]}: {error}"
        ) from error
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise _CalibrationRefused(
            f"cannot read the toolkit history at {root}: git {arguments[0]}: {detail}"
        )
    return result.stdout


@functools.lru_cache(maxsize=32)
def _contract_candidates_at(
    root: str, head: str, digest: str
) -> tuple[tuple[tuple[str, int, str], ...], tuple[tuple[str, str], ...]]:
    """Commits whose worker protocol hashes to *digest*, and their contracts.

    Each matching commit comes with its committer timestamp and contract blob, so a
    reader bounds the set by a launch instant without a second history read. One
    `rev-list --timestamp`, one `--batch-check` over both paths at every commit,
    and one `--batch` read of each distinct protocol blob (hashed once) and each
    candidate contract blob. Keyed by *head*, so a new commit is a new key, never a
    stale hit; the launch bound is applied outside the cache.
    """

    toolkit = Path(root)
    listed = _toolkit_git(toolkit, "rev-list", "--timestamp", head)
    stamped: list[tuple[str, int]] = []
    try:
        for line in listed.splitlines():
            stamp, commit = line.decode("ascii").split()
            stamped.append((commit, int(stamp)))
    except ValueError as error:
        raise _CalibrationRefused(
            f"git rev-list --timestamp output is unreadable: {error}"
        ) from error
    stamps = dict(stamped)
    commits = [commit for commit, _ in stamped]
    listing = "".join(
        f"{commit}:{WORKER_PROTOCOL_PATH}\n{commit}:{RUNTIME_CONTRACT_PATH}\n"
        for commit in commits
    )
    lines = (
        _toolkit_git(toolkit, "cat-file", "--batch-check", stdin=listing.encode())
        .decode()
        .splitlines()
    )
    if len(lines) != 2 * len(commits):
        raise _CalibrationRefused("git cat-file listed a different number of objects")

    def blob(line: str) -> str | None:
        fields = line.split()
        return fields[0] if len(fields) == 3 and fields[1] == "blob" else None

    protocols = {commit: blob(lines[2 * i]) for i, commit in enumerate(commits)}
    contracts = {commit: blob(lines[2 * i + 1]) for i, commit in enumerate(commits)}
    protocol_blobs = sorted({oid for oid in protocols.values() if oid})
    digests = {
        oid: hashlib.sha256(body).hexdigest()
        for oid, body in _blob_bodies(toolkit, protocol_blobs).items()
    }
    matching = tuple(
        (commit, stamps[commit], str(contracts[commit]))
        for commit in commits
        if (oid := protocols[commit]) is not None
        and digests.get(oid) == digest
        and contracts[commit] is not None
    )
    wanted = list(dict.fromkeys(contract for _, _, contract in matching))
    bodies = _blob_bodies(toolkit, wanted)
    try:
        texts = tuple((oid, bodies[oid].decode("utf-8")) for oid in wanted)
    except (KeyError, UnicodeDecodeError) as error:
        raise _CalibrationRefused(
            f"a toolkit contract is unreadable or not UTF-8: {error}"
        ) from error
    return matching, texts


def _blob_bodies(root: Path, oids: Sequence[str]) -> dict[str, bytes]:
    if not oids:
        return {}
    data = _toolkit_git(
        root, "cat-file", "--batch", stdin="".join(f"{oid}\n" for oid in oids).encode()
    )
    bodies: dict[str, bytes] = {}
    position = 0
    try:
        for _ in oids:
            end = data.index(b"\n", position)
            oid, kind, size = data[position:end].decode().split()
            if kind != "blob":
                raise _CalibrationRefused(f"toolkit object {oid} is not a blob")
            start = end + 1
            bodies[oid] = data[start : start + int(size)]
            position = start + int(size) + 1
    except (ValueError, UnicodeDecodeError) as error:
        if isinstance(error, _CalibrationRefused):
            raise
        raise _CalibrationRefused(
            f"git cat-file output is unreadable: {error}"
        ) from error
    return bodies


def contract_candidates(
    toolkit_root: Path, digest: str, launched_at: datetime
) -> tuple[tuple[str, ...], dict[str, str]]:
    """Toolkit commits carrying worker protocol *digest* made by *launched_at*.

    A commit whose committer date is later than the launch cannot have produced
    it, so it is no candidate: a later routing edit that keeps the protocol can
    neither grant nor revoke an earlier launch's calibration. Committer dates are
    whole seconds, so ``date <= floor(launched_at)`` is exactly "not later than".
    Returns the kept commits and their distinct contracts, blob id to text.
    """

    head = _toolkit_git(toolkit_root, "rev-parse", "--verify", "HEAD").decode().strip()
    matching, texts = _contract_candidates_at(str(toolkit_root.resolve()), head, digest)
    bound = math.floor(launched_at.timestamp())
    kept = [
        (commit, contract) for commit, stamp, contract in matching if stamp <= bound
    ]
    wanted = {contract for _, contract in kept}
    return (
        tuple(commit for commit, _ in kept),
        {oid: text for oid, text in texts if oid in wanted},
    )


def _thread_client_flags(argv: object) -> dict[str, str]:
    """The declared thread-client argv as flag/value pairs, refusing any other shape."""

    if (
        not isinstance(argv, list)
        or len(argv) < 2
        or not all(isinstance(argument, str) for argument in argv)
    ):
        raise _CalibrationRefused("the declaration's launcher argv is not a list")
    if Path(argv[1]).name != _THREAD_CLIENT:
        raise _CalibrationRefused(f"the launcher argv does not run {_THREAD_CLIENT}")
    pairs = argv[2:]
    if len(pairs) % 2:
        raise _CalibrationRefused("the launcher argv is not flag/value pairs")
    flags: dict[str, str] = {}
    for flag, value in zip(pairs[::2], pairs[1::2], strict=True):
        if not flag.startswith("-") or flag in flags:
            raise _CalibrationRefused(
                f"the launcher argv repeats or misplaces {flag!r}"
            )
        flags[flag] = value
    for flag in _APP_SERVER_FLAGS:
        if flag not in flags:
            raise _CalibrationRefused(f"the launcher argv names no {flag}")
    return flags


def _launch_call(
    request: LaunchCalibrationRequest, agent: object, argv: object
) -> tuple[str, Path, Mapping[str, Any]]:
    """The calls.json entry this declaration launched: base, catalogue and retry proof."""

    from tools.tier_honouring import normalise_card

    path = request.declaration.parent / LAUNCH_CALLS_NAME
    try:
        calls = json.loads(path.read_bytes().decode("utf-8"))
    except RecursionError as error:
        raise _CalibrationRefused(
            f"cannot read {LAUNCH_CALLS_NAME} beside the declaration: "
            "JSON nested too deeply"
        ) from error
    except (OSError, ValueError) as error:
        # ValueError: malformed JSON, and bytes that are not UTF-8.
        raise _CalibrationRefused(
            f"cannot read {LAUNCH_CALLS_NAME} beside the declaration: {error}"
        ) from error
    named = (
        [
            call
            for call in calls
            if isinstance(call, Mapping) and call.get("agent") == agent
        ]
        if isinstance(calls, list)
        else []
    )
    if len(named) != 1:
        raise _CalibrationRefused(
            f"{LAUNCH_CALLS_NAME} names {agent} {len(named)} times, not once"
        )
    call = named[0]
    launcher = call.get("launcher")
    if (
        call.get("argv") != argv
        or not isinstance(launcher, Mapping)
        or launcher.get("argv") != argv
    ):
        raise _CalibrationRefused(
            f"{LAUNCH_CALLS_NAME} argv for {agent} is not the declaration's launcher argv"
        )
    if Path(str(call.get("record"))).name != request.record.name:
        raise _CalibrationRefused(
            f"{LAUNCH_CALLS_NAME} names record {call.get('record')!r} for {agent}, "
            f"not {request.record.name}"
        )
    dispatch = call.get("writer_dispatch")
    scope = dispatch.get("test_scope") if isinstance(dispatch, Mapping) else None
    cards = scope.get("cards") if isinstance(scope, Mapping) else None
    if not isinstance(cards, list) or not all(isinstance(card, str) for card in cards):
        raise _CalibrationRefused(f"{LAUNCH_CALLS_NAME} records no cards for {agent}")
    recorded = sorted(normalise_card(card) for card in cards)
    if recorded != sorted(request.cards):
        raise _CalibrationRefused(
            f"the plan assigns {agent} {', '.join(sorted(request.cards)) or 'no card'}, "
            f"but {LAUNCH_CALLS_NAME} records {', '.join(recorded) or 'no card'}"
        )
    assert isinstance(dispatch, Mapping)
    base = dispatch.get("base")
    catalogue = call.get("catalogue")
    if not isinstance(base, str) or not _OBJECT_ID.fullmatch(base):
        raise _CalibrationRefused(
            f"{LAUNCH_CALLS_NAME} names no writer base for {agent}"
        )
    if not isinstance(catalogue, str) or not catalogue:
        raise _CalibrationRefused(f"{LAUNCH_CALLS_NAME} names no catalogue for {agent}")
    return base, Path(catalogue), call


def _bound_rollout(
    record: Path,
) -> tuple[Mapping[str, Any], list[Mapping[str, Any]]]:
    """The launcher's result manifest and the one rollout Codex wrote for it."""

    from tools import protected_runtime_record as native

    try:
        rows = native._records(record)
        manifest = native._codex_result_manifest(rows)
    except native.ProtectedAdmissionError as error:
        raise _CalibrationRefused(str(error)) from error
    except UnicodeDecodeError as error:
        raise _CalibrationRefused(f"the launch record is not UTF-8: {error}") from error
    if len(rows) != 1 or manifest is None:
        raise _CalibrationRefused(
            "the record is not a launcher result manifest (threadId, path, "
            "children) binding a runtime-written rollout"
        )
    if manifest.get("children") != []:
        raise _CalibrationRefused(
            "the result manifest names child threads; a writer launch is one thread"
        )
    try:
        groups = native._codex_bound_rollouts(rows)
    except native.ProtectedAdmissionError as error:
        raise _CalibrationRefused(str(error)) from error
    except UnicodeDecodeError as error:
        raise _CalibrationRefused(f"the rollout is not UTF-8: {error}") from error
    return manifest, groups[0]


def _launched_prompts(rollout: Sequence[Mapping[str, Any]]) -> list[str]:
    """The user prompts the runtime says it received, in its own event shapes."""

    prompts: list[str] = []
    for row in rollout:
        payload = row.get("payload")
        if row.get("type") != "event_msg" or not isinstance(payload, Mapping):
            continue
        item = payload.get("item")
        if (
            payload.get("type") == "item_completed"
            and isinstance(item, Mapping)
            and item.get("type") == "UserMessage"
            and isinstance(item.get("content"), list)
        ):
            prompts.append(
                "".join(
                    str(part.get("text", ""))
                    for part in item["content"]
                    if isinstance(part, Mapping) and part.get("type") == "text"
                )
            )
    if prompts:
        return prompts
    return [
        str(row["payload"]["message"])
        for row in rollout
        if row.get("type") == "event_msg"
        and isinstance(row.get("payload"), Mapping)
        and row["payload"].get("type") == "user_message"
        and isinstance(row["payload"].get("message"), str)
    ]


def _context_pairs(payload: Mapping[str, Any]) -> set[tuple[str, str]]:
    """Every model and effort one turn_context states, in each place it states one."""

    settings = payload.get("collaboration_mode")
    settings = settings.get("settings") if isinstance(settings, Mapping) else None
    stated: set[tuple[str, str]] = set()
    for key, value in (
        ("model", payload.get("model")),
        ("effort", payload.get("effort")),
        ("model", settings.get("model") if isinstance(settings, Mapping) else None),
        (
            "effort",
            settings.get("reasoning_effort") if isinstance(settings, Mapping) else None,
        ),
    ):
        if value is None:
            continue
        if not isinstance(value, str):
            raise _CalibrationRefused(f"a turn_context states a non-text {key}")
        stated.add((key, value))
    return stated


def _rollout_launch(
    manifest: Mapping[str, Any],
    rollout: Sequence[Mapping[str, Any]],
    *,
    flags: Mapping[str, str],
    base: str,
    declared_at: datetime,
    declared: tuple[str, str],
) -> tuple[str, datetime]:
    """Bind the rollout to the declared argv; return its prompt and first instant.

    The first event is Codex's own session start: the launch instant a toolkit
    commit must not postdate to be a candidate for the launch's contract.
    """

    from tools import protected_runtime_record as native

    metas = [row for row in rollout if row.get("type") == "session_meta"]
    meta = metas[0].get("payload") if len(metas) == 1 else None
    if not isinstance(meta, Mapping):
        raise _CalibrationRefused("the rollout carries no single session_meta")
    if meta.get("cwd") != flags["--cd"]:
        raise _CalibrationRefused(
            f"the rollout ran in {meta.get('cwd')!r}, not the declared --cd "
            f"{flags['--cd']!r}"
        )
    git = meta.get("git")
    commit = git.get("commit_hash") if isinstance(git, Mapping) else None
    if commit != base:
        raise _CalibrationRefused(
            f"the rollout started at commit {commit!r}, not the writer base {base} "
            f"{LAUNCH_CALLS_NAME} names"
        )
    first = native._instant(rollout[0].get("timestamp"))
    if first is None or first <= declared_at:
        raise _CalibrationRefused(
            "the rollout's first event is not later than the declaration's declared_at"
        )
    prompts = _launched_prompts(rollout)
    if len(prompts) != 1:
        raise _CalibrationRefused(
            f"the rollout carries {len(prompts)} launched user prompts, not one"
        )
    if prompts[0] != flags["--prompt"]:
        raise _CalibrationRefused(
            "the rollout's launched prompt is not byte-equal to the declared --prompt"
        )
    started = [
        row["payload"].get("turn_id")
        for row in rollout
        if row.get("type") == "event_msg"
        and isinstance(row.get("payload"), Mapping)
        and row["payload"].get("type") == "task_started"
    ]
    if not all(isinstance(turn, str) for turn in started):
        raise _CalibrationRefused("a task_started event names no text turn id")
    turns = set(started)
    if len(turns) != 1:
        raise _CalibrationRefused(f"the rollout ran {len(turns)} turns, not one")
    (turn,) = turns
    named = manifest.get("turnId")
    if named is not None and named != turn:
        raise _CalibrationRefused(
            f"the manifest names turn {named!r}, the rollout {turn!r}"
        )
    contexts = [row for row in rollout if row.get("type") == "turn_context"]
    if not contexts:
        raise _CalibrationRefused("the rollout carries no turn_context")
    expected = {("model", declared[0]), ("effort", declared[1])}
    for row in contexts:
        payload = row.get("payload")
        context_turn = payload.get("turn_id") if isinstance(payload, Mapping) else None
        if not isinstance(payload, Mapping) or (
            context_turn is not None
            and context_turn != turn
            and not (
                isinstance(context_turn, str)
                and context_turn.startswith("auto-compact-")
            )
        ):
            raise _CalibrationRefused("a turn_context belongs to another turn")
        stated = _context_pairs(payload)
        if stated != expected:
            launched = ", ".join(f"{key}={value}" for key, value in sorted(stated))
            raise _CalibrationRefused(
                f"a turn_context launched {launched or 'no pair'}, not the declared "
                f"model={declared[0]} effort={declared[1]}"
            )
    return prompts[0], first


def _codex_launch_proof(request: LaunchCalibrationRequest, toolkit_root: Path) -> str:
    entry = request.entry
    agent = entry.get("agent")
    launcher = entry.get("launcher")
    if not isinstance(launcher, Mapping):
        raise _CalibrationRefused("the declaration entry carries no launcher")
    if launcher.get("route") == "exec" and launcher.get("workflow_executor"):
        from tools.workflow_codex import exec_flags

        try:
            flags = exec_flags(launcher)
        except (OSError, ValueError, KeyError) as error:
            raise _CalibrationRefused(str(error)) from error
    elif launcher.get("route") == "exec":
        raise _CalibrationRefused(EXEC_ROUTE_REFUSAL)
    elif launcher.get("route") != "app-server":
        raise _CalibrationRefused(
            f"launcher route {launcher.get('route')!r} is not the app-server route"
        )
    else:
        flags = _thread_client_flags(launcher.get("argv"))
    argv = launcher.get("argv")

    stated = (entry.get("assigned_tier"), entry.get("start_profile"))
    if stated != (request.tier, request.profile):
        raise _CalibrationRefused(
            f"the declaration states {stated[0]}/{stated[1]}, the plan assigns "
            f"{request.tier}/{request.profile}"
        )
    model, effort = entry.get("declared_model"), entry.get("declared_effort")
    if not isinstance(model, str) or not isinstance(effort, str):
        raise _CalibrationRefused("the declaration states no model/effort pair")
    declared = (model, effort)
    if declared != (flags["--model"], flags["--effort"]):
        raise _CalibrationRefused(
            f"the declared {model}/{effort} is not the launcher argv's "
            f"{flags['--model']}/{flags['--effort']}"
        )
    guide = request.declared_guide
    if (
        request.guide is None
        or not isinstance(guide, str)
        or not Path(guide).is_absolute()
        or Path(guide).resolve() != request.guide.resolve()
    ):
        raise _CalibrationRefused(
            f"the declaration's guide {guide!r} does not resolve to the checked "
            f"guide {str(request.guide) if request.guide else None!r}"
        )

    base, catalogue_path, launch_call = _launch_call(request, agent, argv)
    manifest, rollout = _bound_rollout(request.record)
    prompt, launched_at = _rollout_launch(
        manifest,
        rollout,
        flags=flags,
        base=base,
        declared_at=request.declared_at,
        declared=declared,
    )

    anchor = _PROMPT_PROTOCOL_DIGEST.match(prompt)
    if anchor is None:
        raise _CalibrationRefused(
            "the launched prompt carries no leading worker-protocol digest"
        )
    digest = anchor.group(1)
    split = split_launch_calibration(prompt)
    bound = split[1] if split is not None else None
    calibration = _typed_calibration(entry.get("calibration"))
    if calibration is not None:
        for key, value in (
            ("schema", CODEX_LAUNCH_CALIBRATION_SCHEMA),
            ("tier", request.tier),
            ("profile", request.profile),
            ("model", model),
            ("effort", effort),
        ):
            if calibration[key] != value:
                raise _CalibrationRefused(
                    f"the calibration's {key} {calibration[key]!r} is not {value!r}"
                )
        if bound is not None and launch_calibration_digest(calibration) != bound:
            raise _CalibrationRefused(
                "the declaration's calibration is not the one its launched prompt "
                f"binds (sha256:{bound[:12]})"
            )
    elif bound is not None:
        raise _CalibrationRefused(
            f"the launched prompt binds calibration sha256:{bound[:12]}, but the "
            "declaration entry carries none"
        )

    commits, contracts = contract_candidates(toolkit_root, digest, launched_at)
    if not contracts:
        raise _CalibrationRefused(
            f"no toolkit commit up to the launch carries worker protocol "
            f"sha256:{digest[:12]}"
        )

    try:
        catalogue_bytes = catalogue_path.read_bytes()
        catalogue = json.loads(catalogue_bytes.decode("utf-8"))
    except RecursionError as error:
        raise _CalibrationRefused(
            f"cannot read the catalogue {catalogue_path}: JSON nested too deeply"
        ) from error
    except (OSError, ValueError) as error:
        # ValueError: malformed JSON, and bytes that are not UTF-8.
        raise _CalibrationRefused(
            f"cannot read the catalogue {catalogue_path}: {error}"
        ) from error
    if not isinstance(catalogue, Mapping):
        raise _CalibrationRefused(f"the catalogue {catalogue_path} is not an object")
    catalogue_digest = hashlib.sha256(catalogue_bytes).hexdigest()
    if calibration is not None:
        # Bound, these are the launch's own facts; unbound, a typed object is only
        # a consistency check, and an inconsistent one is refused by name.
        if calibration["contract_blob"] not in contracts:
            raise _CalibrationRefused(
                f"contract_blob {calibration['contract_blob']!r} is not the runtime "
                "contract at any toolkit commit up to the launch whose worker "
                f"protocol hashes to sha256:{digest[:12]}"
            )
        if calibration["catalogue_sha256"] != catalogue_digest:
            raise _CalibrationRefused(
                f"the catalogue {catalogue_path} no longer hashes to the "
                f"{'prompt-bound' if bound is not None else 'declared'} "
                "catalogue_sha256"
            )
    if calibration is not None and bound is not None:
        readings = {
            calibration["contract_blob"]: contracts[calibration["contract_blob"]]
        }
    else:
        result = catalogue.get("result", catalogue)
        if not isinstance(result, Mapping) or result.get("nextCursor") is not None:
            raise _CalibrationRefused(f"the catalogue {catalogue_path} is incomplete")
        try:
            modified = datetime.fromtimestamp(catalogue_path.stat().st_mtime, UTC)
        except OSError as error:
            raise _CalibrationRefused(
                f"cannot read the catalogue {catalogue_path}: {error}"
            ) from error
        if modified > request.declared_at:
            raise _CalibrationRefused(
                f"the catalogue {catalogue_path} was modified after declared_at"
            )
        readings = contracts

    resolved: dict[str, tuple[str, str]] = {}
    retry = launch_call.get("routing_retry")
    for blob, text in readings.items():
        try:
            if retry is not None:
                from tools.delegated_routing import codex_retry

                retry_tier, retry_profile, model, effort = codex_retry(
                    tier=request.tier,
                    profile=request.profile,
                    cards=request.cards,
                    retry=retry,
                    catalogue=catalogue,
                    contract=text,
                )
                if (retry_tier, retry_profile) != (request.tier, request.profile):
                    raise ValueError("retry changed its assigned tier/profile metadata")
                resolved[blob] = (model, effort)
            else:
                resolved[blob] = resolve_codex_pair(
                    request.tier,
                    request.profile,
                    catalogue,
                    transport="cli",
                    contract=text,
                )
        except ValueError as error:
            raise _CalibrationRefused(
                f"contract {blob[:12]} cannot resolve {request.tier}/{request.profile}: "
                f"{error}"
            ) from error
    pairs = set(resolved.values())
    if len(pairs) != 1:
        raise _CalibrationRefused(
            f"the {len(resolved)} candidate contracts disagree on "
            f"{request.tier}/{request.profile}: "
            + ", ".join(f"{blob[:12]}->{m}/{e}" for blob, (m, e) in resolved.items())
        )
    (pair,) = pairs
    if pair != declared:
        raise _CalibrationRefused(
            f"the contract resolves {request.tier}/{request.profile} to "
            f"{pair[0]}/{pair[1]}, not the declared and launched {model}/{effort}"
        )
    if calibration is not None and bound is not None:
        return (
            f"calibrated: {request.tier}/{request.profile} -> {model}/{effort} under "
            f"contract {next(iter(readings))[:12]} (one of {len(contracts)} at "
            f"{len(commits)} commits up to the launch carrying worker protocol "
            f"sha256:{digest[:12]}); contract and catalogue "
            f"sha256:{catalogue_digest[:12]} bound in the launched prompt"
        )
    gap = (
        "legacy"
        if calibration is None
        else "typed calibration not bound in the launched prompt, read as legacy"
    )
    return (
        f"calibrated ({gap}: catalogue not digest-bound; contract by "
        f"protocol-digest unanimity over {len(commits)} commits/"
        f"{len(readings)} contracts up to the launch): "
        f"{request.tier}/{request.profile} -> {model}/{effort}"
    )


def _typed_calibration(value: object) -> dict[str, str] | None:
    """The declaration's typed calibration object, or ``None`` when it has none."""

    if value is None:
        return None
    if not isinstance(value, Mapping):
        raise _CalibrationRefused("the declaration's calibration is not an object")
    fields = sorted(str(key) for key in value)
    if fields != sorted(CALIBRATION_FIELDS):
        raise _CalibrationRefused(
            f"the declaration's calibration carries {', '.join(fields) or 'no field'}, "
            f"not exactly {', '.join(CALIBRATION_FIELDS)}"
        )
    for key in CALIBRATION_FIELDS:
        if not isinstance(value[key], str):
            raise _CalibrationRefused(
                f"the declaration's calibration {key} is not text"
            )
    return {key: value[key] for key in CALIBRATION_FIELDS}


def verify_codex_launch_calibration(
    request: LaunchCalibrationRequest, *, toolkit_root: Path | None = None
) -> LaunchCalibration:
    """Return the plan's tier/profile only when the launch evidence re-derives it.

    The rule, for one CLI/app-server Codex row:

    1. **Launch identity** from the rollout the launcher's result manifest binds
       (its ``session_meta.id`` is the manifest ``threadId``): the rollout ``cwd`` is
       the argv ``--cd``; its one launched user prompt is byte-equal to the argv
       ``--prompt``; it ran exactly one turn, and every ``turn_context`` states the
       declared model and effort, which are the argv ``--model``/``--effort``; its
       first event is later than ``declared_at``; it started at the writer base the
       ``calls.json`` entry names.
    2. **Guide and cards**: the declaration's guide resolves to the checked guide;
       the ``calls.json`` entry beside the declaration carries the same argv as the
       declaration entry, the same record, and exactly the plan agent's cards; the
       declaration's tier and profile are the plan's.
    3. **Contract anchor**: the worker-protocol digest leading the launched prompt
       selects every toolkit commit up to the launch (committer date not later than
       the rollout's first event) whose protocol hashes to it; their runtime
       contracts are the candidates.
    4. **Binding**: a typed ``calibration`` is honoured only when the launched
       prompt ends with its digest (:func:`bind_launch_calibration`): then its
       contract must be a candidate, the catalogue must hash to its digest, and
       that one contract resolves. Otherwise the entry is read as legacy: every
       candidate must resolve identically, from a complete catalogue not modified
       after ``declared_at``; a typed object present without the binding must
       still agree with every checkable fact, or it is refused by name.
    5. **Re-resolution**: ``resolve_codex_pair`` under that contract (those
       contracts) and that catalogue gives the declared, launched pair.

    Malformed evidence of any shape is a named refusal, never an exception.
    *toolkit_root* defaults to the running toolkit and names a fixture toolkit only.
    """

    root = toolkit_root if toolkit_root is not None else TOOLKIT_ROOT
    try:
        note = _codex_launch_proof(request, root)
    except _CalibrationRefused as error:
        return None, f"calibration refused: {error}"
    except (
        AttributeError,
        LookupError,
        OSError,
        RecursionError,
        TypeError,
        ValueError,
    ) as error:
        # A shape no named check anticipated still refuses, and says what it was.
        return None, (
            f"calibration refused: unreadable launch evidence: "
            f"{type(error).__name__}: {error}"
        )
    return (request.tier, request.profile), note


def codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()


CODEX_BINARY_ENVIRONMENT = "PLUMBRULE_CODEX_BINARY"


def resolved_codex_path() -> Path:
    """Select the newest installed CLI, independently of stale daemon state.

    PATH may still begin with the standalone installer's old symlink after npm
    updates Codex. Compare every unique executable candidate with that managed
    install; version ties retain PATH order. An explicit deployment pin refuses
    if absent and never silently selects another installation. Only a release
    is selected unpinned; a prerelease runs only when the pin names it.
    """
    explicit = os.environ.get(CODEX_BINARY_ENVIRONMENT)
    if explicit:
        path = Path(explicit).expanduser().resolve()
        if not path.is_file() or not os.access(path, os.X_OK):
            raise ValueError(
                f"CODEX_RUNTIME_UNAVAILABLE: configured binary absent: {path}"
            )
        return path
    wrapper = Path(__file__).with_name("codex").resolve()
    paths = [
        Path(directory) / "codex"
        for directory in os.environ.get("PATH", "").split(os.pathsep)
        if directory
    ]
    paths.append(codex_home() / "packages/standalone/current/bin/codex")
    candidates: dict[Path, tuple[int, ...]] = {}
    unreadable: list[str] = []
    for path in paths:
        path = path.expanduser().resolve()
        if path == wrapper or path in candidates or not path.is_file():
            continue
        if not os.access(path, os.X_OK):
            continue
        try:
            version = installed_codex_version(path)
        except (OSError, ValueError) as error:
            unreadable.append(f"{path}: {error}")
            continue
        match = re.fullmatch(r"codex-cli (\d+)\.(\d+)\.(\d+)", version)
        if match is not None:
            candidates[path] = tuple(map(int, match.groups()))
    if not candidates:
        raise ValueError(
            "CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation"
            + "".join(f"; {reason}" for reason in unreadable)
        )
    return max(candidates, key=lambda path: candidates[path])


def installed_codex_version(
    executable: Path | None = None,
    *,
    probe_timeout: float = CODEX_VERSION_PROBE_TIMEOUT_SECONDS,
) -> str:
    executable = resolved_codex_path() if executable is None else executable.resolve()
    if probe_timeout <= 0:
        raise ValueError(
            "DELEGATED_MODEL_UNREACHABLE: codex-cli version probe timeout "
            "must be positive"
        )
    timeouts = (probe_timeout, probe_timeout * CODEX_VERSION_PROBE_RETRY_FACTOR)
    result: subprocess.CompletedProcess[str] | None = None
    for attempt, timeout in enumerate(timeouts, start=1):
        try:
            result = subprocess.run(
                [str(executable), "--version"],
                capture_output=True,
                text=True,
                check=False,
                timeout=timeout,
            )
            break
        except subprocess.TimeoutExpired as error:
            if attempt == len(timeouts):
                raise ValueError(
                    "DELEGATED_MODEL_UNREACHABLE: installed codex-cli version "
                    f"probe timed out after {len(timeouts)} attempts"
                ) from error
    assert result is not None
    if result.returncode:
        raise ValueError(
            "DELEGATED_MODEL_UNREACHABLE: installed codex-cli version is unreadable"
            f" (exit {result.returncode}: "
            f"{next(iter(result.stderr.splitlines()), '').strip() or 'no stderr'})"
        )
    return result.stdout.strip()


def installed_cli_observation(executable: Path, version: str) -> dict[str, Any]:
    """The launched file observation, distinct from a running server's identity."""
    executable = executable.resolve()
    stat = executable.stat()
    return {
        "schema": "plumbrule-installed-cli-v1",
        "binary": str(executable),
        "version": version,
        "file_identity": [stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns],
    }


def require_installed_cli_observation(recorded: Mapping[str, Any]) -> None:
    """Admit a nonstandard launcher name only through exact executable evidence."""
    observation = recorded.get("installed_cli")
    binary = Path(recorded["binary"])
    if (
        not isinstance(observation, Mapping)
        or observation.get("schema") != "plumbrule-installed-cli-v1"
        or observation.get("binary") != str(binary.resolve())
        or observation.get("version") != recorded.get("version")
        or installed_cli_observation(binary, str(recorded["version"])) != observation
        or installed_codex_version(binary) != recorded["version"]
    ):
        raise ValueError("CODEX_LAUNCHER_IDENTITY: installed CLI observation differs")


def require_protected_launch_context(
    context: Path, orchestrator_runtime: str | None, *, execution_runtime: str
) -> Mapping[str, Any]:
    """Admit the protected host/role before any task payload is opened."""

    from tools.round_evidence import admit_capability

    metadata = json.loads(context.read_text())
    if not isinstance(metadata, Mapping):
        raise TypeError("launch context must be an object")
    if metadata.get("guide") is not None or metadata.get("task_class") != (
        VERIFICATION_TASK_CLASS
    ):
        raise ValueError(
            "PROTECTED_VERIFIER_CONTEXT: verification names no guide, wave or worker"
        )
    declared_host = metadata.get("orchestrator_runtime")
    declared_execution = metadata.get("execution_runtime")
    if orchestrator_runtime is None:
        raise ValueError(
            "ORCHESTRATOR_RUNTIME_REQUIRED: verification needs an explicit host runtime"
        )
    if declared_host != orchestrator_runtime:
        raise ValueError(
            "ORCHESTRATOR_RUNTIME_MISMATCH: launch argv and context differ"
        )
    if declared_execution != execution_runtime:
        raise ValueError(
            "CODEX_EXECUTION_RUNTIME_MISMATCH: codex_thread requires "
            f"execution_runtime {execution_runtime!r}"
        )
    admit_capability(
        declared_execution,
        VERIFICATION_TASK_CLASS,
        orchestrator_runtime=declared_host,
    )
    record_path = Path(metadata["record"])
    if record_path.exists():
        raise ValueError(
            f"CODEX_NATIVE_RECORD_EXISTS: verifier record already exists at {record_path}"
        )
    return metadata


def assert_verifier_readiness(
    metadata: Mapping[str, Any], *, reserve_hunt: bool = False
) -> None:
    """Require existing report readiness before an implementation verdict dispatch.

    The protected source tuple identifies the implementation report. Other
    protected work (reviews/outcome reading) carries no such source and keeps its
    existing route. This checks the original report mechanically, never runs a
    probe or substitutes a semantic verdict.
    """
    if "historical_reader_adjudication" in metadata:
        from tools.reader_adjudications import validate_historical_context

        validate_historical_context(dict(metadata))
        return
    if "terminal_owner" in metadata:
        from tools.terminal_owner import validate_context

        validate_context(dict(metadata))
        return
    from tools import report_preflight
    from tools.lifecycle_paths import (
        blob_at,
        canonical_ref,
        committed_physical_path,
    )

    request = metadata["protected_dispatch"]
    root = Path(request["root"])
    guard = report_preflight._guard()
    reports = []
    for path in request["source_paths"]:
        if not path.endswith(".md"):
            continue
        base = request["expected_base"]
        physical = committed_physical_path(root, base, path)
        text = blob_at(root, base, physical).decode("utf-8")
        artifact, _ = guard._artifact_from_text(path, text)
        if (
            artifact.results
            or guard._named_lifecycle_role(path) == guard.StagedRole.IMPLEMENTATION
        ):
            reports.append((path, physical, text))
    if not reports:
        from tools.inner_redispatch import protected_hunt

        protected_hunt(metadata, reserve=reserve_hunt)
        return
    if len(reports) != 1:
        raise ValueError(
            "BEFORE_VERIFIER: source tuple must name one current implementation report"
        )
    path, physical, text = reports[0]
    errors = report_preflight.source_errors(text, "implementation")
    if errors:
        raise ValueError("BEFORE_VERIFIER: " + "; ".join(errors))
    source_guide = report_preflight._field(
        report_preflight._section(report_preflight._visible(text), "## Summary"),
        "Source guide",
    )
    assert source_guide is not None  # source_errors established the repeated binding
    guide = canonical_ref(source_guide.strip("`"))
    if guide not in {canonical_ref(source) for source in request["source_paths"]}:
        raise ValueError(
            "BEFORE_VERIFIER: implementation Source guide is absent from protected source tuple"
        )
    artifact, _ = guard._artifact_from_text(path, text)
    if any(ref.rpartition("#")[0] != guide for ref in artifact.results):
        raise ValueError(
            "BEFORE_VERIFIER: Card results refer to another implementation guide"
        )
    ready_path = metadata.get("before_verifier")
    if not isinstance(ready_path, str) or not ready_path:
        raise ValueError(
            "BEFORE_VERIFIER: implementation verification needs before_verifier readiness path"
        )
    ready = json.loads(Path(ready_path).read_text(encoding="utf-8"))
    if (
        not isinstance(ready, Mapping)
        or ready.get("admitted_head") != request["expected_base"]
    ):
        raise ValueError(
            "BEFORE_VERIFIER: readiness head differs from protected dispatch"
        )
    errors = report_preflight.verifier_readiness_errors(
        text, root=root, artifact_path=physical, readiness=ready
    )
    if errors:
        raise ValueError("BEFORE_VERIFIER: " + "; ".join(errors))
    from tools.inner_redispatch import protected_hunt

    protected_hunt(metadata, reserve=reserve_hunt)


def record_launch(
    context: Path,
    argv: list[str],
    *,
    route: str,
    fallback: str | None = None,
    degradation_reason: str | None = None,
    task_class: str | None = None,
    orchestrator_runtime: str | None = None,
    dispatch_payload_binding: Mapping[str, Any] | None = None,
    runtime_identity: Mapping[str, Any] | None = None,
    catalogue: Mapping[str, Any] | None = None,
) -> None:
    """Record the argv this process dispatches, then declare before dispatch.

    Context names guide, wave, agent, record, catalogue, calls and output paths.
    It supplies identities only; selectors and the binary observation come from
    this launcher. The files are the existing ephemeral round inputs, not a store.

    Probe and verification contexts name no guide or wave, carry their closed
    provenance role, and never declare a worker. Verification additionally binds
    the declared orchestrator runtime to this Codex execution runtime before any
    launch. A context naming no inventory has one allocated beside it, and the
    call names the path it was written to.
    """
    from tools.round_evidence import declare, launch_pair, read_calls

    metadata = json.loads(context.read_text())
    if not isinstance(metadata, Mapping):
        raise TypeError("launch context must be an object")
    guide = metadata.get("guide")
    named = metadata.get("calls")
    declared_class = metadata.get("task_class")
    guideless = guide is None and declared_class in GUIDELESS_TASK_CLASSES
    if guide is None and not guideless:
        raise KeyError("guide")
    if guide is not None and (
        declared_class == VERIFICATION_TASK_CLASS
        or task_class == VERIFICATION_TASK_CLASS
    ):
        raise ValueError(
            "PROTECTED_VERIFIER_CONTEXT: verification names no guide, wave or worker"
        )
    if guideless and task_class != declared_class:
        raise ValueError(
            "CODEX_TASK_CLASS_MISMATCH: launch argv and guide-less context differ"
        )
    if declared_class == VERIFICATION_TASK_CLASS:
        require_protected_launch_context(
            context, orchestrator_runtime, execution_runtime="codex"
        )
    if runtime_identity is None:
        binary = resolved_codex_path()
        version = installed_codex_version(binary)
    else:
        from tools.codex_runtime import require_catalogue_runtime

        if catalogue is None:
            raise ValueError("CODEX_CATALOGUE_RUNTIME: live catalogue required")
        require_catalogue_runtime(catalogue, runtime_identity)
        binary = Path(runtime_identity["binary"])
        version = str(runtime_identity["version"])
        Path(metadata["catalogue"]).write_text(
            json.dumps(catalogue, indent=2) + "\n", encoding="utf-8"
        )
    launcher: dict[str, Any] = {
        "argv": argv,
        "route": route,
        "binary": str(binary),
        "version": version,
        "fallback": fallback,
    }
    if runtime_identity is not None:
        launcher["execution_runtime"] = dict(runtime_identity)
    else:
        launcher["installed_cli"] = installed_cli_observation(binary, version)
    if runtime_identity is None and route == "app-server":
        launcher["execution_runtime"] = {
            "transport": "existing-daemon",
            "version": None,
        }
    call: dict[str, Any] = {
        "runtime": "codex",
        "record": metadata["record"],
        "catalogue": metadata["catalogue"],
        "argv": argv,
        "launcher": launcher,
    }
    if not guideless:
        call["agent"] = metadata["agent"]
        call["writer_dispatch"] = metadata.get("writer_dispatch")
        call["execution_budget"] = metadata.get("execution_budget")
        for field in (
            "routing_override",
            "executor_choice",
            "cycle_invocation",
            "orchestrator_runtime",
        ):
            if field in metadata:
                call[field] = metadata[field]
    if degradation_reason is not None:
        call["degradation_reason"] = degradation_reason
        launcher["degradation_reason"] = degradation_reason
    if guideless:
        call["provenance"] = declared_class
        call["model"], call["effort"] = launch_pair(call)
    if declared_class == VERIFICATION_TASK_CLASS:
        call["orchestrator_runtime"] = orchestrator_runtime
        call["execution_runtime"] = "codex"
        if dispatch_payload_binding is not None:
            call["dispatch_payload_binding"] = dict(dispatch_payload_binding)
        catalogue = json.loads(Path(metadata["catalogue"]).read_text())
        if not isinstance(catalogue, Mapping):
            raise ValueError("model/list is unreadable")
        model, effort = launch_pair(call)
        codex_preflight(version, catalogue, model, effort)
    calls_path: Path
    mode: str
    if named is None:
        # Allocated exclusively beside the context, the guarantee the `x` mode
        # below gives a named path: a probe recipe carries no inventory path of
        # its own, and a pre-created one would refuse the launch.
        handle, allocated = tempfile.mkstemp(
            prefix="launch-calls-", suffix=".json", dir=context.parent
        )
        os.close(handle)
        calls_path, mode = Path(allocated), "w"
    else:
        calls_path, mode = Path(named), "x"
    if guideless:
        call["calls"] = str(calls_path)
    with calls_path.open(mode, encoding="utf-8") as stream:
        json.dump([call], stream, indent=2)
        stream.write("\n")
    if guideless:
        read_calls(calls_path)
        return
    assert isinstance(guide, str)
    declare(
        Path(guide),
        metadata["wave"],
        read_calls(calls_path),
        Path(metadata["output"]),
        metadata.get("cards"),
        verification=metadata.get("verification"),
        measurement_repairs=metadata.get("measurement_repairs"),
        attempt_context=(
            Path(metadata["attempt_context"])
            if metadata.get("attempt_context") is not None
            else None
        ),
    )


def codex_launcher_main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--launch-context", type=Path)
    parser.add_argument("--degradation-reason")
    parser.add_argument("--task-class", choices=(PROBE_TASK_CLASS,))
    args, command = parser.parse_known_args(argv)
    try:
        require_delegated_children_binding(command, adapter_reads_child_threads=False)
        if args.task_class == PROBE_TASK_CLASS:
            command = probe_exec_command(command, args.launch_context)
        binary = resolved_codex_path()
        executed = [str(binary), *command]
        if command[:1] == ["exec"]:
            if args.launch_context is None:
                raise ValueError(
                    "CODEX_LAUNCH_CONTEXT_REQUIRED: pass --launch-context JSON"
                )
            record_launch(
                args.launch_context,
                executed,
                route="exec",
                degradation_reason=args.degradation_reason,
                task_class=args.task_class,
            )
        os.execv(str(binary), executed)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.TimeoutExpired,
    ) as error:
        print(f"delegated launch blocked: {error}", file=sys.stderr)
        return 1


def advisory_model_takes_no_effort(model: str, contract: str | None = None) -> bool:
    """Read an exact historical model's no-effort mark, never inherit it by family."""

    try:
        text = (
            contract
            if contract is not None
            else RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
        )
        column = advisory_claude_column(text)
    except (OSError, AdvisoryTableError):
        return False
    arms = [
        arm
        for rungs in column.values()
        for alternatives in rungs
        for arm in alternatives
        if arm is not None and model == arm.model
    ]
    return bool(arms) and all(not arm.efforts for arm in arms)


# --- the cardless rung ----------------------------------------------------------------

#: `references/runtime-execution.md` Step 2 resolves a rung per launched agent from
#: its task class, whether or not a card names it.  `rung` is that resolution as
#: code for the Claude runtime: the class's minimum route comes from the routing
#: table's own row and the launch pair from the advisory Claude column through
#: `advisory_claude_column`, so no model is ever typed here.  It reads, prints one
#: `cardless-rung-v1` line and writes no file.
CARDLESS_RUNG_SCHEMA = "cardless-rung-v1"
RUNG_RUNTIME = "claude-code"
CODEX_RUNG_RUNTIME = "codex"
RUNG_SELECTORS = ("model", "model,effort")
INTERFACE_LIMITATION = "the launch call carries no effort selector"
_TASK_CLASS_SECTION = re.compile(
    r"^## Task-class routing policy\b.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL
)
#: A routing cell's route and authority: two adjacent backticked values.  A route
#: written as `max(...)` depends on another launch's judged or measured rung; a
#: cell opening with the card route has no route of its own.
_CLASS_ROUTE = re.compile(r"`([^`]+)`,\s*`([^`]+)`")
_NEUTRAL_ROUTE = re.compile(r"([a-z][a-z0-9-]*)(?:/([a-z][a-z0-9-]*))?")
_RELATIVE_ROUTE_PREFIX = "max("
_CARD_ROUTE_CELL = "card route"


def _rung_refusal(code: str, detail: str) -> ValueError:
    return ValueError(f"{code}: {detail}")


@dataclass(frozen=True)
class ClassRoute:
    """One route a `## Task-class routing policy` row names.

    ``variant`` is ``default`` for a row's plain route, the role word a route is
    qualified by (`owner`, `runner`), or the tier of a conditional route; ``when``
    carries that condition's own words.
    """

    variant: str
    tier: str
    profile: str
    authority: str
    when: str | None = None


#: A conditional clause: `` `high` for architecture/security/lifecycle redesign``.
_CONDITIONAL_CLAUSE = re.compile(r"`([^`]+)` for (.+?)\.?")
#: A role clause written with a bare tier word: ``economy runner``.
_BARE_ROLE_CLAUSE = re.compile(r"([a-z]+) ([a-z]+)\.?")
#: "Economy never signs ... gate meaning": an economy route the row qualifies by
#: role but gives no authority collects mechanics and owns no verdict.
_ECONOMY_AUTHORITY = "evidence-only"


def _task_class_routes(contract: str, task_class: str) -> tuple[ClassRoute, ...]:
    """Every route one row of `## Task-class routing policy` names, in row order."""

    from tools import tier_honouring

    sections = _TASK_CLASS_SECTION.findall(contract)
    if len(sections) != 1:
        raise _rung_refusal(
            "RUNG_UNPARSEABLE",
            "the runtime contract has no unique task-class routing policy section",
        )
    rows = [
        cells
        for line in sections[0].splitlines()
        if (cells := _markdown_cells(line)) and len(cells) >= 2
    ]
    body = [cells for cells in rows[1:] if not set(cells[0]) <= {"-", ":"}]
    matches = [cells for cells in body if cells[0] == task_class]
    if len(matches) != 1:
        known = ", ".join(repr(cells[0]) for cells in body)
        raise _rung_refusal(
            "RUNG_CLASS_UNKNOWN",
            f"{task_class!r} is not exactly one row of the task-class routing "
            f"policy; its rows are {known}",
        )
    cell = matches[0][1]
    route = _CLASS_ROUTE.search(cell)
    if route is None:
        if cell.startswith(_CARD_ROUTE_CELL):
            raise _rung_refusal(
                "RUNG_CLASS_CARD",
                f"{task_class!r} follows its card's route; "
                "`tools/wave_driver.py prepare` resolves it from the plan's tier "
                "and start profile",
            )
        raise _rung_refusal(
            "RUNG_UNPARSEABLE",
            f"the routing row {task_class!r} names no backticked route and authority",
        )
    neutral, authority = route.groups()
    if neutral.startswith(_RELATIVE_ROUTE_PREFIX):
        raise _rung_refusal(
            "RUNG_CLASS_PROTECTED",
            f"{task_class!r} routes `{neutral}`, `{authority}`, relative to a rung "
            "this resolver cannot see; its launch is admitted by "
            "`tools/protected_runtime_record.py --preflight`",
        )

    def shape(value: str) -> tuple[str, str]:
        match = _NEUTRAL_ROUTE.fullmatch(value)
        if match is None or match.group(1) not in tier_honouring.TIER_WORDS:
            raise _rung_refusal(
                "RUNG_UNPARSEABLE",
                f"the routing row {task_class!r} names no tier in `{value}`",
            )
        return match.group(1), match.group(2) or "default"

    routes: list[ClassRoute] = []
    for clause in (part.strip() for part in cell.split(";")):
        pair = _CLASS_ROUTE.match(clause)
        if pair is not None:
            role = re.fullmatch(r"\s+([a-z]+)", clause[pair.end() :])
            routes.append(
                ClassRoute(
                    role.group(1) if role else "default",
                    *shape(pair.group(1)),
                    pair.group(2),
                )
            )
            continue
        condition = _CONDITIONAL_CLAUSE.fullmatch(clause)
        if condition is not None and routes:
            tier, profile = shape(condition.group(1))
            routes.append(
                ClassRoute(tier, tier, profile, routes[0].authority, condition.group(2))
            )
            continue
        bare = _BARE_ROLE_CLAUSE.fullmatch(clause)
        if bare is not None and bare.group(1) == "economy":
            routes.append(
                ClassRoute(bare.group(2), "economy", "default", _ECONOMY_AUTHORITY)
            )
            continue
        # Prose may follow a route; a clause naming a route none of the three
        # grammars reads would otherwise vanish and leave one route standing.
        if "`" in clause or clause.split(" ", 1)[0] in tier_honouring.TIER_WORDS:
            raise _rung_refusal(
                "RUNG_UNPARSEABLE",
                f"the routing row {task_class!r} names a route this resolver cannot "
                f"read: {clause!r}",
            )
    names = [candidate.variant for candidate in routes]
    if len(set(names)) != len(names):
        raise _rung_refusal(
            "RUNG_UNPARSEABLE",
            f"the routing row {task_class!r} names one variant twice: {names}",
        )
    return tuple(routes)


def _select_route(
    task_class: str,
    routes: Sequence[ClassRoute],
    variant: str | None,
    floored: Callable[[ClassRoute], ClassRoute],
) -> ClassRoute:
    """The route this agent takes; a row naming several needs `--variant`.

    A role or a condition is the orchestrator's knowledge of the agent, never
    the resolver's guess: taking a row's first route would run an owner as its
    runner, or an architecture redesign at the ordinary planning rung. A refusal
    offers each `final` route as ``floored`` maps it, so it is advertised at the
    rung it will launch on, never at the pre-floor one.
    """

    if len(routes) == 1 and variant in (None, routes[0].variant):
        return routes[0]
    advertised = [
        floored(route) if route.authority == "final" else route for route in routes
    ]
    offered = " or ".join(
        f"--variant {route.variant} (`{at.tier}/{at.profile}`, `{at.authority}`"
        + (f", for {at.when})" if at.when else ")")
        for route, at in zip(routes, advertised, strict=True)
    )
    if variant is None:
        raise _rung_refusal(
            "RUNG_VARIANT_REQUIRED",
            f"{task_class!r} names {len(routes)} routes by role or condition; pass "
            f"{offered}",
        )
    chosen = [route for route in routes if route.variant == variant]
    if not chosen:
        raise _rung_refusal(
            "RUNG_VARIANT_UNKNOWN", f"{task_class!r} takes {offered}, not {variant!r}"
        )
    return chosen[0]


def _calibrated_rungs(
    column: Mapping[str, Sequence[ClaudeRung]],
    profiles: Sequence[str],
    model: str,
    effort: str,
) -> list[str]:
    """Every `tier/profile` rung listing `(model, effort)` among its combinations.

    A listed model is its family minimum, so a newer release is placed where it is.
    """

    return [
        f"{tier}/{profile}"
        for tier, rungs in column.items()
        for profile, alternatives in zip(profiles, rungs, strict=False)
        if any(
            arm is not None
            and model_at_or_above(model, arm.model)
            and effort in arm.efforts
            for arm in alternatives
        )
    ]


def resolve_cardless_rung(
    contract: str,
    *,
    task_class: str,
    runtime: str,
    selectors: str,
    session_effort: str | None = None,
    operator_pair: str | None = None,
    alternative: bool = False,
    reason: str | None = None,
    accept_uplift: str | None = None,
    variant: str | None = None,
    catalogue: Path | None = None,
    claude_probes: Path | None = None,
) -> dict[str, Any]:
    """The `cardless-rung-v1` record, or a `ValueError` naming the refusal.

    A Claude agent resolves from the advisory Claude column; a Codex agent from
    the same row's route through ``resolve_codex_pair`` over the live catalogue
    ``catalogue`` names. A row naming several routes resolves the one
    ``variant`` selects.

    ``selectors`` is what Step 1's live enumeration found. Delegated routing
    authority refuses an effort-bearing model on a model-only interface; a
    session value or an accepted uplift cannot substitute for a selector.
    """

    from tools import tier_honouring, claude_models

    if runtime not in (RUNG_RUNTIME, CODEX_RUNG_RUNTIME):
        raise _rung_refusal(
            "RUNG_RUNTIME",
            f"the advisory table has no column for runtime {runtime!r}; Step 2 "
            "resolves it to the strongest available option and records the "
            "degradation",
        )
    if selectors not in RUNG_SELECTORS:
        raise _rung_refusal(
            "RUNG_SELECTORS", f"expected one of {', '.join(RUNG_SELECTORS)}"
        )
    routes = _task_class_routes(contract, task_class)

    def floored(candidate: ClassRoute) -> ClassRoute:
        tier, profile = resolve_judgment_route(
            runtime, candidate.tier, candidate.profile, contract
        )
        return replace(candidate, tier=tier, profile=profile)

    route = _select_route(task_class, routes, variant, floored)
    if route.authority == "final":
        route = floored(route)
    tier, profile, authority = route.tier, route.profile, route.authority
    chosen = (
        {"variant": route.variant, **({"condition": route.when} if route.when else {})}
        if len(routes) > 1
        else {}
    )
    for flag, value in (
        ("--operator-pair", operator_pair),
        ("--alternative", True if alternative else None),
    ):
        if value is not None and not (reason or "").strip():
            raise _rung_refusal(
                "RUNG_REASON_REQUIRED", f"{flag} needs --reason naming why"
            )
    if accept_uplift is not None and not accept_uplift.strip():
        raise _rung_refusal(
            "RUNG_REASON_REQUIRED", "--accept-uplift needs a non-empty reason"
        )
    profiles = tier_honouring.PROFILE_WORDS

    def strength(label: str) -> tuple[int, int]:
        rung_tier, _, rung_profile = label.partition("/")
        if rung_tier not in tier_honouring.TIER_WORDS:
            raise _rung_refusal(
                "RUNG_UNPARSEABLE", f"tier {rung_tier!r} is not a plan tier word"
            )
        return (
            tier_honouring.TIER_WORDS.index(rung_tier),
            profiles.index(rung_profile),
        )

    def meets_route(placed: Sequence[str], pair: str) -> None:
        """A `final` route never takes an operator pair below or beside it."""

        if authority != "final":
            return
        if not placed:
            raise _rung_refusal(
                "RUNG_OPERATOR_UNPLACED",
                f"{task_class!r} is `final` at {tier}/{profile}, and {pair} is no "
                "calibrated rung, so nothing shows it meets that route",
            )
        if max(strength(label) for label in placed) < strength(f"{tier}/{profile}"):
            raise _rung_refusal(
                "RUNG_OPERATOR_BELOW",
                f"{task_class!r} is `final` at {tier}/{profile}; {pair} equals "
                f"{', '.join(placed)}, below that route",
            )

    if runtime == CODEX_RUNG_RUNTIME:
        if session_effort is not None or accept_uplift is not None:
            raise _rung_refusal(
                "RUNG_SELECTORS",
                "--session-effort and --accept-uplift describe a Claude model-only "
                "call; a Codex launch pins its own effort",
            )
        return _codex_rung(
            contract,
            task_class=task_class,
            route=route,
            chosen=chosen,
            selectors=selectors,
            catalogue=catalogue,
            operator_pair=operator_pair,
            alternative=alternative,
            reason=reason,
            meets_route=meets_route,
        )
    try:
        column = advisory_claude_column(contract)
    except AdvisoryTableError as error:
        raise _rung_refusal("RUNG_UNPARSEABLE", str(error)) from error
    rungs = column.get(tier, ())
    if profile not in profiles or len(rungs) <= profiles.index(profile):
        raise _rung_refusal(
            "RUNG_UNPARSEABLE",
            f"the advisory Claude column names no {profile!r} rung for tier {tier!r}",
        )
    alternatives = rungs[profiles.index(profile)]
    if operator_pair is not None:
        model, separator, effort = operator_pair.rpartition(":")
        if not separator or not model or not effort:
            raise _rung_refusal(
                "RUNG_OPERATOR_PAIR", f"expected MODEL:EFFORT, not {operator_pair!r}"
            )
        arm: ClaudeArm | None = ClaudeArm(model, (effort,))
        placed = _calibrated_rungs(column, profiles, model, effort)
        meets_route(placed, f"{model}/{effort}")
    else:
        index = 1 if alternative else 0
        if len(alternatives) <= index:
            raise _rung_refusal(
                "RUNG_ALTERNATIVE",
                f"{tier}/{profile} lists no second combination to pick",
            )
        arm = alternatives[index]
    if arm is None:
        raise _rung_refusal(
            "RUNG_UNPARSEABLE",
            f"the {tier}/{profile} combination names neither an effort nor "
            f"{EFFORTLESS_ARM_MARK!r}",
        )
    claude_models.canonical(arm.model)
    carries_effort = selectors == "model,effort"
    if arm.effort is not None and not carries_effort:
        raise _rung_refusal(
            "ROUTING_EXPLICIT_PAIR_REQUIRED",
            "the launch call carries no effort selector; use an explicit per-agent effort",
        )
    evidence = claude_models.capture(catalogue, claude_probes)
    if operator_pair is not None:
        claude_models.require_pair(arm.model, arm.effort, evidence)
        resolved_model, resolved_effort = arm.model, arm.effort
    else:
        resolved_model, resolved_effort = claude_models.resolve(
            arm.model, arm.effort, evidence
        )
    arguments = {"model": resolved_model}
    if resolved_effort is not None:
        arguments["effort"] = resolved_effort
    record: dict[str, Any] = {
        "schema": CARDLESS_RUNG_SCHEMA,
        "task_class": task_class,
        "authority": authority,
        "tier": tier,
        "profile": profile,
        "runtime": runtime,
        "selectors": selectors.split(","),
        "source": "contract" if operator_pair is None else "operator",
        "resolved": {"model": resolved_model, "effort": resolved_effort},
        "model_evidence": evidence,
        "arguments": arguments,
        **chosen,
    }
    if operator_pair is not None or alternative:
        record["reason"] = reason
    if alternative:
        record["alternative"] = True
    if arm.effort is None or carries_effort:
        return record
    raise _rung_refusal(
        "ROUTING_EXPLICIT_PAIR_REQUIRED",
        "the launch call carries no effort selector; use an explicit per-agent effort",
    )


def _codex_rung(
    contract: str,
    *,
    task_class: str,
    route: ClassRoute,
    chosen: Mapping[str, str],
    selectors: str,
    catalogue: Path | None,
    operator_pair: str | None,
    alternative: bool,
    reason: str | None,
    meets_route: Any,
) -> dict[str, Any]:
    """A Codex agent's rung: the row's route through ``resolve_codex_pair``.

    The catalogue is the live evidence `resolve_codex_pair` already requires: the
    `codex-preflight` output (CLI transport) or the host's native `spawn_agent`
    capabilities (native transport). A Codex launch always pins its effort.
    """

    from tools import codex_native, tier_honouring

    if selectors != "model,effort":
        raise _rung_refusal(
            "RUNG_SELECTORS",
            "a Codex launch pins its model and reasoning effort; pass "
            "--selectors model,effort",
        )
    if alternative:
        raise _rung_refusal(
            "RUNG_ALTERNATIVE",
            "a Codex rung resolves its profile's arm through the live catalogue; "
            "there is no second combination to pick",
        )
    if catalogue is None:
        raise _rung_refusal(
            "RUNG_CATALOGUE",
            "a Codex agent resolves against its live catalogue: pass --catalogue "
            "with `launch_preconditions.py codex-preflight` output (CLI) or the "
            "host's native spawn_agent capabilities (native)",
        )
    try:
        data = json.loads(catalogue.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise _rung_refusal("RUNG_CATALOGUE", f"unreadable: {error}") from error
    version = ""
    listing: Any
    if isinstance(data, Mapping) and data.get("schema") == codex_native.SCHEMA:
        transport, listing = "native", codex_native.capabilities(catalogue)
    elif isinstance(data, Mapping) and data.get("status") == "ready":
        transport, listing = "cli", data.get("catalogue")
        version = str(data.get("version") or "")
    else:
        raise _rung_refusal(
            "RUNG_CATALOGUE",
            "expected `codex-preflight` output or native spawn_agent capabilities",
        )
    if not isinstance(listing, Mapping):
        raise _rung_refusal("RUNG_CATALOGUE", "the catalogue is unreadable")
    source = "contract"
    if operator_pair is None:
        model, effort = resolve_codex_pair(
            route.tier,
            route.profile,
            listing,
            transport=transport,
            contract=contract,
            auxiliary=task_class in FAST_TIER_AUXILIARY_TASK_CLASSES,
        )
        if transport == "cli":
            # The same availability and minimum-version check a launch runs.
            codex_preflight(version, listing, model, effort)
    else:
        model, separator, effort = operator_pair.rpartition(":")
        if not separator or not model or not effort:
            raise _rung_refusal(
                "RUNG_OPERATOR_PAIR", f"expected MODEL:EFFORT, not {operator_pair!r}"
            )
        if transport == "native":
            efforts = listing.get("models", {}).get(model)
            if not isinstance(efforts, list) or effort not in efforts:
                raise _rung_refusal(
                    "RUNG_OPERATOR_PAIR",
                    f"{model}/{effort} is not offered by the native catalogue",
                )
        else:
            codex_preflight(version, listing, model, effort)
        # A structured override may raise a calibrated pair's effort, but only
        # after live capability and the cardless role floor both validate it.
        placed = []
        for rung_tier, models in _advisory_codex_routes(contract).items():
            for rung_profile, candidate in zip(
                tier_honouring.PROFILE_WORDS, models, strict=False
            ):
                routed_model, routed_effort = resolve_codex_pair(
                    rung_tier,
                    rung_profile,
                    listing,
                    transport=transport,
                    contract=contract,
                )
                if (
                    routed_model == model
                    and effort in _CODEX_EFFORT_ORDER
                    and routed_effort in _CODEX_EFFORT_ORDER
                    and _CODEX_EFFORT_ORDER.index(effort)
                    >= _CODEX_EFFORT_ORDER.index(routed_effort)
                ):
                    placed.append(f"{rung_tier}/{rung_profile}")
        meets_route(placed, f"{model}/{effort}")
        source = "operator"
    record: dict[str, Any] = {
        "schema": CARDLESS_RUNG_SCHEMA,
        "task_class": task_class,
        "authority": route.authority,
        "tier": route.tier,
        "profile": route.profile,
        "runtime": CODEX_RUNG_RUNTIME,
        "transport": transport,
        "selectors": selectors.split(","),
        "source": source,
        "resolved": {"model": model, "effort": effort},
        "arguments": {"model": model, "reasoning_effort": effort},
        **chosen,
    }
    if operator_pair is not None:
        record["reason"] = reason
    if transport == "cli":
        # Availability is re-read live immediately before dispatch.
        record["dispatch_recheck"] = [
            "codex-preflight",
            "--model",
            model,
            "--effort",
            effort,
        ]
    return record


def _rung_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="launch_preconditions.py rung",
        description=(
            "Resolve a cardless agent's Claude or Codex launch from its task class "
            "before launch; prints one cardless-rung-v1 JSON line and writes no file."
        ),
    )
    parser.add_argument(
        "--task-class",
        required=True,
        help="the exact row name of `## Task-class routing policy`",
    )
    parser.add_argument(
        "--runtime",
        required=True,
        help=f"the execution runtime: {RUNG_RUNTIME} or {CODEX_RUNG_RUNTIME}",
    )
    parser.add_argument(
        "--variant",
        help=(
            "which route a row naming several takes: its role (`runner`, `owner`) "
            "or its condition (`high`), or `default` for the row's plain route"
        ),
    )
    parser.add_argument(
        "--catalogue",
        type=Path,
        help=("Claude Code cache JSON, or Codex preflight/native capabilities"),
    )
    parser.add_argument(
        "--selectors",
        required=True,
        help=(
            "the per-agent selectors Step 1's live enumeration found on the chosen "
            f"launch call: {' or '.join(RUNG_SELECTORS)}"
        ),
    )
    parser.add_argument(
        "--session-effort",
        help="the orchestrating session's live effort, inherited by a model-only call",
    )
    override = parser.add_mutually_exclusive_group()
    override.add_argument(
        "--operator-pair",
        metavar="MODEL:EFFORT",
        help="launch the pair an approved --routing-override row names",
    )
    override.add_argument(
        "--alternative",
        action="store_true",
        help="launch the rung's second-listed combination instead of its first",
    )
    parser.add_argument("--reason", help="why --operator-pair or --alternative is used")
    parser.add_argument(
        "--routing-override",
        metavar="PATH#DECISION",
        help=(
            "the approved decision row (Cards `none`, Roles naming the task class) "
            "that authorizes --operator-pair, relative to the working directory's "
            "repository"
        ),
    )
    parser.add_argument(
        "--accept-uplift",
        metavar="REASON",
        help=(
            "admit an inherited pair that equals a stronger calibrated rung, or on "
            "a non-final launch one no calibrated rung places"
        ),
    )
    parser.add_argument("--claude-probes", type=Path)
    args = parser.parse_args(argv)
    try:
        record = resolve_cardless_rung(
            RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8"),
            task_class=args.task_class,
            runtime=args.runtime,
            selectors=args.selectors,
            session_effort=args.session_effort,
            operator_pair=args.operator_pair,
            alternative=args.alternative,
            reason=args.reason,
            accept_uplift=args.accept_uplift,
            variant=args.variant,
            catalogue=args.catalogue,
            claude_probes=args.claude_probes,
        )
        if args.operator_pair is not None:
            # A reason is text; only an approved cardless decision row is authority.
            from tools.delegated_routing import cardless_override_proof

            record["routing_override"] = cardless_override_proof(
                anchor=Path.cwd(),
                task_class=args.task_class,
                model=record["resolved"]["model"],
                effort=record["resolved"]["effort"],
                reference=args.routing_override,
            )
        elif args.routing_override is not None:
            raise ValueError(
                "ROUTING_OVERRIDE_INVALID: --routing-override requires --operator-pair"
            )
    except OSError as error:
        print(f"RUNG_UNPARSEABLE: {error}", file=sys.stderr)
        return 1
    except ValueError as refusal:
        print(refusal, file=sys.stderr)
        return 1
    print(json.dumps(record, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
    return 0


def _codex_preflight_main(argv: list[str]) -> int:
    from contextlib import closing

    from tools.codex_runtime import FreshAppServer, require_catalogue_runtime

    parser = argparse.ArgumentParser(prog="launch_preconditions.py codex-preflight")
    parser.add_argument(
        "--catalogue",
        type=Path,
        help="optional prior catalogue; a bound installation must match, availability is always queried live",
    )
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", required=True)
    args = parser.parse_args(argv)
    try:
        expected: Mapping[str, Any] | None = None
        if args.catalogue is not None:
            supplied = json.loads(args.catalogue.read_text())
            if not isinstance(supplied, Mapping):
                raise ValueError(
                    "CODEX_CATALOGUE_RUNTIME: supplied catalogue is unreadable"
                )
            if "runtime" in supplied:
                expected = supplied["runtime"]
                if not isinstance(expected, Mapping):
                    raise ValueError(
                        "CODEX_CATALOGUE_RUNTIME: supplied binding is unreadable"
                    )
                require_catalogue_runtime(supplied, expected)
        executable = resolved_codex_path()
        with closing(FreshAppServer(executable, 30)) as client:
            client.initialize()
            runtime = client.runtime_identity()
            if expected is not None and any(
                expected.get(field) != runtime[field]
                for field in ("binary", "version", "server_version")
            ):
                raise ValueError(
                    "CODEX_CATALOGUE_RUNTIME: supplied catalogue names another installation"
                )
            catalogue = client.collect_catalogue()
            require_catalogue_runtime(catalogue, runtime)
            codex_preflight(runtime["version"], catalogue, args.model, args.effort)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(
            f"delegated preflight blocked before launch: model {args.model!r}: {error}",
            file=sys.stderr,
        )
        return 1
    print(
        json.dumps(
            {
                "status": "ready",
                "version": runtime["version"],
                "binary": str(executable),
                "runtime": runtime,
                "catalogue": catalogue,
                "availability_source": "fresh model/list from the selected executable",
                "dispatch_requires_fresh_recheck": True,
                "model_turns_started": 0,
                "model": args.model,
                "effort": args.effort,
            }
        )
    )
    return 0


def ownership_union(ownership: dict[str, list[str]]) -> set[str]:
    """Return the exact set of paths claimed by a launch manifest."""

    return {path for paths in ownership.values() for path in paths}


def ownership_errors(ownership: dict[str, list[str]]) -> list[str]:
    """Validate owner/path identities before a worker can be dispatched.

    This is intentionally a small mechanical boundary.  Worker completion owns
    the later comparison with Git's changed-path inventory; this function only
    rejects malformed identities and duplicate claims that would make that
    comparison ambiguous.
    """

    errors: list[str] = []
    for owner, paths in ownership.items():
        if not _OWNER.fullmatch(owner):
            errors.append(f"invalid owner identity: {owner!r}")
        seen: set[str] = set()
        for path in paths:
            if not path or "\\" in path or "\x00" in path:
                errors.append(f"invalid owned path for {owner!r}: {path!r}")
            if Path(path).is_absolute() or any(
                part in {"", ".", ".."} for part in path.split("/")
            ):
                errors.append(f"owned path is not repository-relative: {path!r}")
            if path in seen:
                errors.append(f"duplicate owned path for {owner!r}: {path!r}")
            seen.add(path)
    return sorted(set(errors))


def overlapping_paths(ownership: dict[str, list[str]]) -> dict[str, list[str]]:
    """{path: [claiming agents]} for every path more than one agent declares.

    Derived from the supplied ownership dict alone — no agent name and no count
    is hardcoded anywhere in this function, so it has no opinion on how many
    agents a launch actually uses.
    """
    claimants: dict[str, list[str]] = defaultdict(list)
    for agent, paths in ownership.items():
        for path in paths:
            claimants[path].append(agent)
    return {
        path: sorted(agents) for path, agents in claimants.items() if len(agents) > 1
    }


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def head_sha(root: Path) -> str:
    return _git(root, "rev-parse", "HEAD").stdout.strip()


def is_clean(root: Path) -> bool:
    return _git(root, "status", "--porcelain").stdout.strip() == ""


def is_ancestor(root: Path, candidate: str, target: str) -> bool:
    return _git(root, "merge-base", "--is-ancestor", candidate, target).returncode == 0


def resolves_to_commit(root: Path, revision: str) -> bool:
    """Whether ``revision`` resolves to a commit object in ``root``.

    ``git rev-parse --verify`` is deliberately insufficient here: a well-formed
    40-hex string is accepted syntactically even when the repository has no such
    object. Peeling through ``^{commit}`` makes object existence and type part of
    the precondition.
    """
    return _git(root, "cat-file", "-e", f"{revision}^{{commit}}").returncode == 0


def resolve_head(root: Path, expected_base: str) -> tuple[str, str | None]:
    """Return the observed HEAD and its mismatch, without mutating the checkout."""
    actual = head_sha(root)
    if actual == expected_base:
        return actual, None
    return actual, f"base mismatch: expected {expected_base}, HEAD is {actual}"


def admission_breaches(root: Path, collections: Sequence[Path]) -> list[str]:
    """Every reason the round's own collection no longer reaches this checkout.

    The probe is `round_evidence.py`'s own `admitted_probe`, handed the HEAD this
    tool reads for itself rather than a HEAD the caller typed: a `--head` a caller
    supplies is what made the round-15 probe answer for a commit the report was
    about to replace. Any refusal — a stale writer union, an ownership refusal, a
    collection file that cannot be read at all — is a breach, so the launch is
    refused rather than admitted by an unreadable input.

    `tools/round_evidence.py` imports this module, so the import stays inside the
    call: at module level the two would be a cycle.
    """

    if not collections:
        return [ADMISSION_MISSING]
    from tools import round_evidence

    try:
        collected = [
            json.loads(path.read_text(encoding="utf-8")) for path in collections
        ]
        round_evidence.admitted_probe(root, collected, head_sha(root))
    except (OSError, ValueError, KeyError, TypeError) as refusal:
        return [f"admission is stale: {refusal}"]
    return []


def parse_ownership(groups: list[list[str]]) -> dict[str, list[str]]:
    """{agent: [paths...]} from repeated `--owner AGENT PATH [PATH ...]` groups.

    A repeated agent name accumulates rather than overwrites, so two `--owner`
    invocations for the same agent are additive, never a silent last-wins drop.
    """
    ownership: dict[str, list[str]] = defaultdict(list)
    for group in groups:
        if not group:
            continue
        agent, *paths = group
        ownership[agent].extend(paths)
    return dict(ownership)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "codex-preflight":
        return _codex_preflight_main(argv[1:])
    if argv and argv[0] == "rung":
        return _rung_main(argv[1:])
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog="subcommands: `codex-preflight`, `rung` (each takes --help)",
    )
    parser.add_argument(
        "--expected-base", required=True, help="the commit every agent must start on"
    )
    parser.add_argument(
        "--owner",
        nargs="+",
        action="append",
        default=[],
        metavar=("AGENT", "PATH"),
        help="one agent name followed by every path it owns; repeat per agent",
    )
    parser.add_argument(
        "--admission-collection",
        type=Path,
        action="append",
        default=[],
        metavar="PATH",
        help=(
            "a `round_evidence.py collect` output this launch is admitted from; "
            "repeat per collection, and the launch is refused while any of them no "
            "longer reaches the checkout's HEAD"
        ),
    )
    parser.add_argument(
        "--skip",
        action="append",
        default=[],
        metavar="STEP=REASON",
        help=(
            "explicitly excuse an omitted mandatory step; the only launch "
            "precondition step is 'admission'"
        ),
    )
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)

    try:
        skips = parse_skip_declarations(args.skip, allowed_steps=(ADMISSION_STEP,))
    except ValueError as refusal:
        print(refusal, file=sys.stderr)
        return 1

    breaches = 0

    ownership = parse_ownership(args.owner)
    for ownership_error in ownership_errors(ownership):
        print(ownership_error, file=sys.stderr)
        breaches += 1
    overlaps = overlapping_paths(ownership)
    for path in sorted(overlaps):
        print(
            f"ownership overlap: {path!r} is claimed by more than one agent: "
            f"{', '.join(overlaps[path])}",
            file=sys.stderr,
        )
        breaches += 1

    if not resolves_to_commit(args.root, args.expected_base):
        print(
            f"expected base does not resolve to a commit: {args.expected_base}",
            file=sys.stderr,
        )
        breaches += 1
    else:
        final_head, mismatch = resolve_head(args.root, args.expected_base)
        if final_head != args.expected_base:
            print(mismatch, file=sys.stderr)
            breaches += 1

    # Both checks observe the same checkout; neither repairs or moves it.  A
    # supplied collection always wins over a skip declaration: ``--skip`` may
    # explain an omission, but may never suppress a fully supplied check.
    if args.admission_collection:
        for breach in admission_breaches(args.root, args.admission_collection):
            print(breach, file=sys.stderr)
            breaches += 1
    elif ADMISSION_STEP in skips:
        print(f"admission skipped: {skips[ADMISSION_STEP]}", file=sys.stderr)
    else:
        print(ADMISSION_MISSING, file=sys.stderr)
        breaches += 1

    return 1 if breaches else 0


def validate_resolution_model(
    runtime: object, entry: Mapping[str, Any], *, at: float | None = None
) -> None:
    """Check retained runtime evidence without consulting today's host catalogue."""
    if runtime not in {None, "claude", "claude-code"}:
        return
    from tools import claude_models

    model = entry.get("declared_model")
    if model in {"haiku", "sonnet", "opus", "fable"}:
        claude_models.canonical(model)
    if "model_evidence" in entry:
        claude_models.require_pair(
            str(model), entry.get("declared_effort"), entry["model_evidence"], at=at
        )


def resolution_takes_no_effort(entry: Mapping[str, Any]) -> bool:
    from tools import claude_models

    if "model_evidence" not in entry:
        return False
    return claude_models.models(entry["model_evidence"]).get(
        str(entry.get("declared_model"))
    ) == (None,)


if __name__ == "__main__":
    raise SystemExit(main())
