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
names the effort a model-only launch call inherits instead of passing it silently.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any


if __package__ in {None, ""}:  # `python3 tools/launch_preconditions.py`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

_OWNER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:@/-]*$")
_ADVISORY_SECTION = re.compile(
    r"^## Advisory calibration\b.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL
)
_DELEGATED_CALIBRATION_SECTION = re.compile(
    r"^### Delegated Codex CLI calibration\b.*?(?=^### |^## |\Z)",
    re.MULTILINE | re.DOTALL,
)
_MODEL_AT_EFFORT = re.compile(r"^\s*([A-Z][A-Za-z0-9.-]*)\s+at\b")
_CALIBRATION_MODEL_ID = re.compile(r"`(gpt-[A-Za-z0-9.-]+)`")

RUNTIME_EXECUTION_CONTRACT = (
    Path(__file__).resolve().parents[1] / "references/runtime-execution.md"
)

# Minimum observed working CLI; the adapter records both version observations.
MINIMUM_CODEX_VERSION = (0, 153, 3)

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

# The launch precondition has one optional-by-input step.  Omitting its input is
# still a decision, so it uses the same explicit ``--skip STEP=REASON`` grammar
# as the wave closer instead of treating argparse's empty-list default as proof
# that admission was unnecessary.
ADMISSION_STEP = "admission"
ADMISSION_MISSING = (
    "admission collection missing: pass --admission-collection PATH or "
    "--skip admission=REASON"
)


def _delegated_pair_unresolved(reason: str) -> ValueError:
    return ValueError(f"DELEGATED_PAIR_UNRESOLVED: {reason}")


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
    historical catalogue entry such as `gpt-5.6-sol` cannot shadow `gpt-6-sol`.
    """

    suffix = display_name.casefold()
    matches = [
        model
        for model in _calibration_model_ids(contract)
        if model.startswith(f"{family_prefix}-") and model.rsplit("-", 1)[-1] == suffix
    ]
    if len(matches) != 1:
        raise _delegated_pair_unresolved(
            f"delegated calibration names no unique model for {display_name!r}"
        )
    return matches[0]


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


# --- the advisory Claude column --------------------------------------------------------

#: The advisory table's Claude column has one parser, shared by every reader of it:
#: `tools/wave_driver.py::advisory_claude_routes` projects card-wave launch pairs
#: from it, and `rung` below resolves a cardless agent's launch from it.  One arm of
#: a cell is a family and its version, then either the efforts it is read at or the
#: contract's own mark that the model takes no effort at all — the `economy` row's
#: first-listed arm, which both readers carry with no effort half.
CLAUDE_COLUMN = "claude family"
EFFORTLESS_ARM_MARK = "no `effort` parameter"
_CLAUDE_ARM = re.compile(r"([A-Z][A-Za-z]*)\s+(\d[\d.]*)")
_CLAUDE_ARM_EFFORTS = re.compile(r"\s+at\s+(`[a-z]+`(?:/`[a-z]+`)*)")
_CLAUDE_ALTERNATIVE = re.compile(r"\s+(?:—\s+)?or\s+(?=[A-Z])")
_BACKTICKED = re.compile(r"`([^`]+)`")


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
        and re.fullmatch(re.escape(model) + r"-\d{8}", named[0]) is None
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
    is the canonical transcript identifier (`claude-opus-5-5`), never the alias a
    launch tool is handed.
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
        re.findall(r"`([^`]+)`\s*\(the\s+catalogue\s+default\)", sections[0])
        if len(sections) == 1
        else []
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


def resolve_codex_pair(
    tier: str,
    profile: str,
    catalogue: Mapping[str, Any],
    *,
    transport: str = "cli",
    contract: str | None = None,
) -> tuple[str, str]:
    """Resolve one plan tier/profile through the contract and live catalogue.

    ``contract`` is the runtime contract's text when the caller already holds
    it, so one resolution reads one table; omitted, the shipped file is read.
    """

    if contract is None:
        try:
            contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
        except OSError as error:
            raise _delegated_pair_unresolved(
                f"cannot read {RUNTIME_EXECUTION_CONTRACT}"
            ) from error
    routes = _advisory_codex_routes(contract)
    arms = routes.get(PROBE_TASK_CLASS_TIER if tier == PROBE_TASK_CLASS else tier)
    if arms is None:
        raise _delegated_pair_unresolved(f"advisory table names no tier {tier!r}")
    if profile == "default":
        model = arms[0]
    elif profile == "promoted" and len(arms) == 2:
        model = arms[1]
    else:
        raise _delegated_pair_unresolved(
            f"tier {tier!r} has no unambiguous {profile!r} arm"
        )

    if not isinstance(catalogue, Mapping):
        raise _delegated_pair_unresolved("catalogue is unreadable")
    if transport == "native":
        if catalogue.get("schema") != "codex-native-capabilities-v1":
            raise _delegated_pair_unresolved(
                "native tool catalogue required; model/list is not native evidence"
            )
        models = catalogue.get("models")
        efforts = models.get(model) if isinstance(models, Mapping) else None
        if (
            not isinstance(efforts, list)
            or not efforts
            or any(not isinstance(e, str) or not e for e in efforts)
        ):
            raise _delegated_pair_unresolved(
                f"advisory model {model!r} has no accepted effort on native transport"
            )
        return model, efforts[-1]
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
    last = efforts[-1]
    effort = last.get("reasoningEffort") if isinstance(last, Mapping) else None
    if not isinstance(effort, str) or not effort:
        raise _delegated_pair_unresolved(
            f"advisory model {model!r} has no readable strongest effort"
        )
    return model, effort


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
    match = re.fullmatch(r"codex-cli (\d+)\.(\d+)\.(\d+)", version.strip())
    if match is None or tuple(map(int, match.groups())) < MINIMUM_CODEX_VERSION:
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


def codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()


CODEX_BINARY_ENVIRONMENT = "PLUMBRULE_CODEX_BINARY"


def resolved_codex_path() -> Path:
    """Select the newest installed CLI, independently of stale daemon state.

    PATH may still begin with the standalone installer's old symlink after npm
    updates Codex. Compare every unique executable candidate with that managed
    install; version ties retain PATH order. An explicit deployment pin refuses
    if absent and never silently selects another installation.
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
    for path in paths:
        path = path.expanduser().resolve()
        if path == wrapper or path in candidates or not path.is_file():
            continue
        if not os.access(path, os.X_OK):
            continue
        try:
            version = installed_codex_version(path)
        except (OSError, ValueError):
            continue
        match = re.fullmatch(r"codex-cli (\d+)\.(\d+)\.(\d+)", version)
        if match is not None:
            candidates[path] = tuple(map(int, match.groups()))
    if not candidates:
        raise ValueError("CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation")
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
    from tools.round_evidence import git

    request = metadata["protected_dispatch"]
    root = Path(request["root"])
    guard = report_preflight._guard()
    reports = []
    for path in request["source_paths"]:
        if not path.endswith(".md"):
            continue
        text = git(root, "show", f"{request['expected_base']}:{path}").decode("utf-8")
        artifact, _ = guard._artifact_from_text(path, text)
        if (
            artifact.results
            or guard._named_lifecycle_role(path) == guard.StagedRole.IMPLEMENTATION
        ):
            reports.append((path, text))
    if not reports:
        from tools.inner_redispatch import protected_hunt

        protected_hunt(metadata, reserve=reserve_hunt)
        return
    if len(reports) != 1:
        raise ValueError(
            "BEFORE_VERIFIER: source tuple must name one current implementation report"
        )
    path, text = reports[0]
    errors = report_preflight.source_errors(text, "implementation")
    if errors:
        raise ValueError("BEFORE_VERIFIER: " + "; ".join(errors))
    source_guide = report_preflight._field(
        report_preflight._section(report_preflight._visible(text), "## Summary"),
        "Source guide",
    )
    assert source_guide is not None  # source_errors established the repeated binding
    guide = guard._canonical_artifact_path(source_guide.strip("`"))
    if guide not in {
        guard._canonical_artifact_path(source) for source in request["source_paths"]
    }:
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
        text, root=root, artifact_path=path, readiness=ready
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
    """Whether the advisory Claude column lists *model* only as taking no effort.

    The table's own mark is the only source, never a model list written here: a
    model the column never names, or names with an effort anywhere, is not
    effortless, so a missing effort on it stays missing information.
    """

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
        if arm is not None and arm.model == model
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
    task_class: str, routes: Sequence[ClassRoute], variant: str | None
) -> ClassRoute:
    """The route this agent takes; a row naming several needs `--variant`.

    A role or a condition is the orchestrator's knowledge of the agent, never
    the resolver's guess: taking a row's first route would run an owner as its
    runner, or an architecture redesign at the ordinary planning rung.
    """

    if len(routes) == 1 and variant in (None, routes[0].variant):
        return routes[0]
    offered = " or ".join(
        f"--variant {route.variant} (`{route.tier}/{route.profile}`, "
        f"`{route.authority}`" + (f", for {route.when})" if route.when else ")")
        for route in routes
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
    """Every `tier/profile` rung listing `(model, effort)` among its combinations."""

    return [
        f"{tier}/{profile}"
        for tier, rungs in column.items()
        for profile, alternatives in zip(profiles, rungs, strict=False)
        if any(
            arm is not None and arm.model == model and effort in arm.efforts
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
) -> dict[str, Any]:
    """The `cardless-rung-v1` record, or a `ValueError` naming the refusal.

    A Claude agent resolves from the advisory Claude column; a Codex agent from
    the same row's route through ``resolve_codex_pair`` over the live catalogue
    ``catalogue`` names. A row naming several routes resolves the one
    ``variant`` selects.

    ``selectors`` is what Step 1's live enumeration found the chosen launch call
    carrying.  Where it carries no effort and the resolved model takes one, the
    agent inherits the orchestrating session's live effort: that pair is named and
    matched against the calibrated rungs. A stronger rung is refused unless the
    uplift is accepted with a reason; a weaker one is always refused; a pair no
    rung places is refused, and only a non-`final` launch may accept it by name.
    """

    from tools import tier_honouring, wave_driver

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
    route = _select_route(task_class, routes, variant)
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
    baseline = [f"{tier}/{profile}"]
    if operator_pair is not None:
        model, separator, effort = operator_pair.rpartition(":")
        if not separator or not model or not effort:
            raise _rung_refusal(
                "RUNG_OPERATOR_PAIR", f"expected MODEL:EFFORT, not {operator_pair!r}"
            )
        arm: ClaudeArm | None = ClaudeArm(model, (effort,))
        placed = _calibrated_rungs(column, profiles, model, effort)
        meets_route(placed, f"{model}/{effort}")
        baseline = placed or baseline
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
    try:
        alias = wave_driver.harness_alias(arm.model)
    except ValueError as error:
        raise _rung_refusal(
            "RUNG_OPERATOR_PAIR",
            f"{arm.model!r} is not a canonical Claude runtime identifier",
        ) from error
    carries_effort = selectors == "model,effort"
    arguments = {"model": alias}
    if arm.effort is not None and carries_effort:
        arguments["effort"] = arm.effort
    record: dict[str, Any] = {
        "schema": CARDLESS_RUNG_SCHEMA,
        "task_class": task_class,
        "authority": authority,
        "tier": tier,
        "profile": profile,
        "runtime": runtime,
        "selectors": selectors.split(","),
        "source": "contract" if operator_pair is None else "operator",
        "resolved": {"model": arm.model, "effort": arm.effort},
        "arguments": arguments,
        **chosen,
    }
    if operator_pair is not None or alternative:
        record["reason"] = reason
    if alternative:
        record["alternative"] = True
    if arm.effort is None or carries_effort:
        return record
    if session_effort is None or not session_effort.strip():
        raise _rung_refusal(
            "RUNG_EFFORT_UNCARRIED",
            f"{arm.model} resolves at `{arm.effort}`, but {INTERFACE_LIMITATION}; "
            "pass the session's live effort as --session-effort (ask the operator "
            "when it cannot be observed) or launch on a call carrying an effort",
        )
    actual = _calibrated_rungs(column, profiles, arm.model, session_effort)
    floor = max(strength(rung) for rung in baseline)
    stronger = [label for label in actual if strength(label) > floor]
    record.update(
        interface_limitation=INTERFACE_LIMITATION,
        inherited_effort=session_effort,
        actual_pair={"model": arm.model, "effort": session_effort},
        actual_equals=actual,
    )
    if stronger:
        if accept_uplift is None:
            raise _rung_refusal(
                "RUNG_UPLIFT",
                f"{task_class!r} resolves to {', '.join(baseline)} "
                f"{arm.model}/{arm.effort}, but a model-only call inherits the "
                f"session effort: actual {arm.model}/{session_effort} equals "
                f"{', '.join(stronger)}, a stronger calibrated rung; launch on a "
                "call carrying the effort, or pass --accept-uplift REASON",
            )
        record["uplift_accepted"] = accept_uplift
    elif session_effort == arm.effort or any(
        strength(label) == floor for label in actual
    ):
        pass
    elif weaker := [label for label in actual if strength(label) < floor]:
        raise _rung_refusal(
            "RUNG_EFFORT_BELOW",
            f"{task_class!r} resolves to {', '.join(baseline)} "
            f"{arm.model}/{arm.effort}, but a model-only call inherits the session "
            f"effort: actual {arm.model}/{session_effort} equals {', '.join(weaker)}, "
            "a weaker calibrated rung; launch on a call carrying the effort",
        )
    else:
        # No calibrated rung places this pair, so the resolver cannot tell an
        # uplift from a launch below its route. A `final` route never runs below
        # itself; an evidence-only or advisory launch signs nothing, so its
        # operator may accept the inherited pair by name.
        if authority == "final" or accept_uplift is None:
            remedy = (
                ", and a `final` route never runs below itself; launch on a call "
                "carrying the effort"
                if authority == "final"
                else "; launch on a call carrying the effort, or pass "
                "--accept-uplift REASON"
            )
            raise _rung_refusal(
                "RUNG_EFFORT_INHERITED",
                f"{task_class!r} resolves to {', '.join(baseline)} "
                f"{arm.model}/{arm.effort}, but a model-only call inherits the "
                f"session effort: actual {arm.model}/{session_effort} is no "
                f"calibrated rung, so it may be above or below the route{remedy}",
            )
        record["inherited_accepted"] = accept_uplift
    return record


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
            route.tier, route.profile, listing, transport=transport, contract=contract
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
        # Codex calibration is a model per tier/profile at its strongest effort.
        placed = []
        for rung_tier, models in _advisory_codex_routes(contract).items():
            for rung_profile, candidate in zip(
                tier_honouring.PROFILE_WORDS, models, strict=False
            ):
                if candidate == model and (model, effort) == resolve_codex_pair(
                    rung_tier,
                    rung_profile,
                    listing,
                    transport=transport,
                    contract=contract,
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
        help=(
            "codex only: `codex-preflight` output or native spawn_agent "
            "capabilities the pair is resolved against"
        ),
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
        help="record an explicit operator directive instead of the contract's pair",
    )
    override.add_argument(
        "--alternative",
        action="store_true",
        help="launch the rung's second-listed combination instead of its first",
    )
    parser.add_argument("--reason", help="why --operator-pair or --alternative is used")
    parser.add_argument(
        "--accept-uplift",
        metavar="REASON",
        help=(
            "admit an inherited pair that equals a stronger calibrated rung, or on "
            "a non-final launch one no calibrated rung places"
        ),
    )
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


if __name__ == "__main__":
    raise SystemExit(main())
