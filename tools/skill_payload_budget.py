#!/usr/bin/env python3
"""Measure every skill's invocation payload and enforce its byte budget.

Every profile reports a deterministic static view: SKILL.md bytes plus each
distinct directly cited shared Markdown reference. Start-impl additionally
reports the real byte size of its fixture-compiled structured worker brief.
That brief is the dispatch payload, not a whole guide or source report.

Transition records remain documentary rather than waivers. A raw hard-cap
breach is nonzero until the skill body itself fits the cap.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any


DEFAULT_HARD_CAP_BYTES = 88_000
START_IMPL_KERNEL_CAP_BYTES = 35_000
START_IMPL_KERNEL_PATH = Path("start-impl/SKILL.md")
MAX_TRANSITION_DAYS = 90
ACTIVE_ROOT_CAUSE_CASE = "case_b3950697f0ba9e5ae9611c8f"
POLICY_RELATIVE_PATH = Path("references/skill-byte-budget-exceptions.json")
REFERENCE_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_./-])references/([A-Za-z0-9][A-Za-z0-9_.-]*\.md)"
)


@dataclass(frozen=True)
class SkillProfile:
    """One dynamically discovered skill and its deterministic static profile."""

    path: str
    raw_bytes: int
    reference_paths: tuple[str, ...]
    reference_bytes: int
    compiled_bytes: int
    compiled_brief_bytes: int | None


@dataclass(frozen=True)
class ExceptionRecord:
    """A validated, time-bounded transition record for one oversized skill."""

    skill: str
    owner: str
    maximum_bytes: int
    expires_on: date
    remediation: str


@dataclass(frozen=True)
class BudgetReport:
    """The complete, renderable result of one payload-budget run."""

    hard_cap_bytes: int
    profiles: tuple[SkillProfile, ...]
    exceptions: dict[str, ExceptionRecord]
    shared_payloads: dict[str, tuple[str, ...]]
    duplicate_payloads: dict[str, tuple[str, ...]]
    violations: tuple[str, ...]

    @property
    def passes(self) -> bool:
        """Return whether no policy, duplicate, or hard-cap condition failed."""

        return not self.violations


def repository_root(value: str | Path) -> Path:
    """Return a resolved repository root without accepting a missing directory."""

    root = Path(value).resolve()
    if not root.is_dir():
        raise ValueError(f"repository root is not a directory: {root}")
    return root


def discover_skills(root: Path) -> tuple[Path, ...]:
    """Discover all top-level skills from the filesystem in stable order."""

    return tuple(sorted(root.glob("*/SKILL.md"), key=lambda path: path.as_posix()))


def cited_reference_paths(root: Path, skill_path: Path) -> tuple[str, ...]:
    """Return each direct shared-reference path cited by one skill, once.

    The expression intentionally recognizes only top-level shared references.
    It does not follow arbitrary Markdown links or a skill's ``references``
    symlink, because either behaviour would make the profile depend on a host
    checkout's symlink mode rather than the repository's actual payload.
    """

    text = skill_path.read_text(encoding="utf-8")
    paths = sorted({f"references/{match}" for match in REFERENCE_PATTERN.findall(text)})
    missing = [path for path in paths if not root.joinpath(path).is_file()]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(
            f"{skill_path.relative_to(root)} cites missing shared reference(s): {joined}"
        )
    return tuple(paths)


def file_digest(path: Path) -> str:
    """Return an exact SHA-256 digest for duplicate-payload detection."""

    return hashlib.sha256(path.read_bytes()).hexdigest()


def compiled_worker_brief_bytes(root: Path, skill_path: Path) -> int | None:
    """Measure start-impl's real fixture-based worker payload, if applicable."""

    if skill_path.parent.name != "start-impl":
        return None
    tool_path = root / "start-impl" / "tools" / "execution_contract.py"
    fixture_path = root / "references" / "start-impl-worker-brief-fixture.json"
    if not tool_path.is_file() or not fixture_path.is_file():
        raise ValueError(
            "start-impl must provide execution_contract.py and a worker brief fixture"
        )
    spec = importlib.util.spec_from_file_location(
        "start_impl_execution_contract", tool_path
    )
    if spec is None or spec.loader is None:
        raise ValueError("could not load start-impl execution contract")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    request = json.loads(fixture_path.read_text(encoding="utf-8"))
    brief = module.compile_worker_brief(request)
    return module.worker_brief_bytes(brief)


def profile_skills(root: Path) -> tuple[SkillProfile, ...]:
    """Build raw and static-compiled byte profiles for every discovered skill."""

    profiles: list[SkillProfile] = []
    for skill_path in discover_skills(root):
        reference_paths = cited_reference_paths(root, skill_path)
        reference_bytes = sum(
            root.joinpath(path).stat().st_size for path in reference_paths
        )
        raw_bytes = skill_path.stat().st_size
        profiles.append(
            SkillProfile(
                path=skill_path.relative_to(root).as_posix(),
                raw_bytes=raw_bytes,
                reference_paths=reference_paths,
                reference_bytes=reference_bytes,
                compiled_bytes=raw_bytes + reference_bytes,
                compiled_brief_bytes=compiled_worker_brief_bytes(root, skill_path),
            )
        )
    return tuple(profiles)


def load_policy(
    root: Path, policy_path: Path | None
) -> tuple[int, list[dict[str, Any]], list[str]]:
    """Load the JSON transition schema while returning user-fixable violations."""

    path = policy_path or root / POLICY_RELATIVE_PATH
    if not path.is_file():
        try:
            display_path = path.relative_to(root)
        except ValueError:
            display_path = path
        return (
            DEFAULT_HARD_CAP_BYTES,
            [],
            [f"missing policy file: {display_path}"],
        )
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return DEFAULT_HARD_CAP_BYTES, [], [f"invalid policy JSON: {error.msg}"]
    if not isinstance(loaded, dict):
        return DEFAULT_HARD_CAP_BYTES, [], ["policy root must be a JSON object"]

    violations: list[str] = []
    allowed_keys = {"schema_version", "hard_cap_bytes", "exceptions"}
    unexpected = sorted(set(loaded) - allowed_keys)
    if unexpected:
        violations.append(f"policy has unknown key(s): {', '.join(unexpected)}")
    if loaded.get("schema_version") != 1:
        violations.append("policy schema_version must be 1")

    hard_cap = loaded.get("hard_cap_bytes", DEFAULT_HARD_CAP_BYTES)
    if not isinstance(hard_cap, int) or isinstance(hard_cap, bool) or hard_cap <= 0:
        violations.append("policy hard_cap_bytes must be a positive integer")
        hard_cap = DEFAULT_HARD_CAP_BYTES

    exceptions = loaded.get("exceptions", [])
    if not isinstance(exceptions, list):
        violations.append("policy exceptions must be an array")
        exceptions = []
    records: list[dict[str, Any]] = []
    for index, item in enumerate(exceptions):
        if isinstance(item, dict):
            records.append(item)
        else:
            violations.append(f"exception at index {index} must be a JSON object")
    return hard_cap, records, violations


def parse_exception(
    root: Path,
    raw: dict[str, Any],
    *,
    today: date,
    hard_cap_bytes: int,
) -> tuple[ExceptionRecord | None, list[str]]:
    """Validate one exception as a bounded, remediable transition record."""

    required = {"skill", "owner", "maximum_bytes", "expires_on", "remediation"}
    violations: list[str] = []
    missing = sorted(required - set(raw))
    unexpected = sorted(set(raw) - required)
    label = str(raw.get("skill", "<missing skill>"))
    if missing:
        violations.append(
            f"exception {label}: missing required field(s): {', '.join(missing)}"
        )
    if unexpected:
        violations.append(
            f"exception {label}: unknown field(s): {', '.join(unexpected)}"
        )
    if missing:
        return None, violations

    skill = raw["skill"]
    owner = raw["owner"]
    maximum = raw["maximum_bytes"]
    expiry_raw = raw["expires_on"]
    remediation = raw["remediation"]
    if not isinstance(skill, str) or not skill.strip():
        violations.append("exception skill must be a non-empty string")
    elif skill == START_IMPL_KERNEL_PATH.parent.name:
        violations.append(
            "exception start-impl: overflow exceptions are forbidden because the "
            "start-impl kernel cap is non-waivable"
        )
    if not isinstance(owner, str) or not owner.strip():
        violations.append(f"exception {label}: owner must be a non-empty string")
    if (
        not isinstance(maximum, int)
        or isinstance(maximum, bool)
        or maximum <= hard_cap_bytes
    ):
        violations.append(
            f"exception {label}: maximum_bytes must be an integer above the hard cap ({hard_cap_bytes})"
        )
    if not isinstance(expiry_raw, str):
        violations.append(f"exception {label}: expires_on must be an ISO date")
        expiry = None
    else:
        try:
            expiry = date.fromisoformat(expiry_raw)
        except ValueError:
            violations.append(f"exception {label}: expires_on must be an ISO date")
            expiry = None
    if expiry is not None and expiry <= today:
        violations.append(
            f"exception {label}: expires_on is expired ({expiry.isoformat()})"
        )
    if expiry is not None and expiry > today + timedelta(days=MAX_TRANSITION_DAYS):
        violations.append(
            f"exception {label}: expires_on exceeds the {MAX_TRANSITION_DAYS}-day transition limit"
        )
    if not isinstance(remediation, str) or not remediation.strip():
        violations.append(
            f"exception {label}: remediation must be a non-empty repository path"
        )
    else:
        remediation_path = remediation.split("#", 1)[0]
        candidate = root / remediation_path
        candidate_in_root = candidate.resolve().is_relative_to(root)
        if (
            Path(remediation_path).is_absolute()
            or ".." in Path(remediation_path).parts
            or not remediation_path
            or not candidate_in_root
            or not candidate.is_file()
        ):
            violations.append(
                f"exception {label}: remediation must name an existing repository file"
            )
    if violations:
        return None, violations
    assert expiry is not None
    return (
        ExceptionRecord(
            skill=skill,
            owner=owner,
            maximum_bytes=maximum,
            expires_on=expiry,
            remediation=remediation,
        ),
        [],
    )


def shared_payload_inventory(
    profiles: Iterable[SkillProfile],
) -> dict[str, tuple[str, ...]]:
    """Map every reference consumed by multiple skill profiles to its consumers."""

    consumers: defaultdict[str, list[str]] = defaultdict(list)
    for profile in profiles:
        for path in profile.reference_paths:
            consumers[path].append(profile.path)
    return {
        path: tuple(sorted(names))
        for path, names in sorted(consumers.items())
        if len(names) > 1
    }


def duplicate_payloads(
    root: Path, profiles: Iterable[SkillProfile]
) -> dict[str, tuple[str, ...]]:
    """Find duplicated distinct direct payload files within individual skills.

    Reusing one named shared reference across skills is intentional and belongs
    in the inventory.  Two different direct reference files with byte-identical
    content inside one compiled profile inflate that profile and are rejected.
    """

    duplicates: dict[str, tuple[str, ...]] = {}
    for profile in profiles:
        by_digest: defaultdict[str, list[str]] = defaultdict(list)
        for reference in profile.reference_paths:
            path = root / reference
            if path.stat().st_size:
                by_digest[file_digest(path)].append(reference)
        for references in by_digest.values():
            if len(references) > 1:
                duplicates[profile.path] = tuple(sorted(references))
    return duplicates


def analyse(
    root_value: str | Path,
    *,
    policy_path: Path | None = None,
    today: date | None = None,
) -> BudgetReport:
    """Return a full deterministic budget report without writing to the tree."""

    root = repository_root(root_value)
    effective_today = today or date.today()
    profiles = profile_skills(root)
    hard_cap, raw_exceptions, violations = load_policy(root, policy_path)
    exceptions: dict[str, ExceptionRecord] = {}
    for raw in raw_exceptions:
        record, errors = parse_exception(
            root,
            raw,
            today=effective_today,
            hard_cap_bytes=hard_cap,
        )
        violations.extend(errors)
        if record is None:
            continue
        if record.skill in exceptions:
            violations.append(f"duplicate exception for skill: {record.skill}")
        else:
            exceptions[record.skill] = record

    profiles_by_name = {Path(profile.path).parent.name: profile for profile in profiles}
    for skill, exception in sorted(exceptions.items()):
        profile = profiles_by_name.get(skill)
        if profile is None:
            violations.append(f"exception {skill}: skill is not discovered")
            continue
        if profile.raw_bytes <= hard_cap:
            violations.append(
                f"exception {skill}: no longer needed because raw bytes are within the hard cap"
            )
        if profile.raw_bytes > exception.maximum_bytes:
            violations.append(
                f"exception {skill}: maximum_bytes is stale ({exception.maximum_bytes} < {profile.raw_bytes})"
            )

    for profile in profiles:
        if profile.raw_bytes > hard_cap:
            transition = exceptions.get(Path(profile.path).parent.name)
            status = (
                "no documented transition"
                if transition is None
                else (
                    f"documented transition owned by {transition.owner}, expires {transition.expires_on.isoformat()}; not waived"
                )
            )
            violations.append(
                f"hard-cap breach: {profile.path} is {profile.raw_bytes} bytes > {hard_cap} ({status})"
            )

    start_impl_profile = next(
        (
            profile
            for profile in profiles
            if profile.path == START_IMPL_KERNEL_PATH.as_posix()
        ),
        None,
    )
    if (
        start_impl_profile is not None
        and start_impl_profile.raw_bytes > START_IMPL_KERNEL_CAP_BYTES
    ):
        violations.append(
            "start-impl kernel-cap breach: "
            f"{start_impl_profile.path} is {start_impl_profile.raw_bytes} bytes > "
            f"{START_IMPL_KERNEL_CAP_BYTES} (non-waivable)"
        )

    duplicates = duplicate_payloads(root, profiles)
    for skill_path, references in sorted(duplicates.items()):
        violations.append(
            f"duplicate compiled payloads: {skill_path} includes byte-identical direct references {', '.join(references)}"
        )
    return BudgetReport(
        hard_cap_bytes=hard_cap,
        profiles=profiles,
        exceptions=exceptions,
        shared_payloads=shared_payload_inventory(profiles),
        duplicate_payloads=duplicates,
        violations=tuple(sorted(violations)),
    )


def render_text(report: BudgetReport) -> str:
    """Render a stable human-readable terminal report."""

    lines = [
        f"Skill payload budget: {'PASS' if report.passes else 'FAIL'}",
        f"Raw hard cap: {report.hard_cap_bytes} bytes",
        "Start-impl kernel cap: "
        f"{START_IMPL_KERNEL_CAP_BYTES} bytes ({START_IMPL_KERNEL_PATH.as_posix()}; "
        "no transition exception).",
        "Static profile = SKILL.md bytes + each distinct directly cited references/*.md payload.",
        "Compiled worker brief is measured from start-impl's fixture when available.",
        "",
        "skill | raw bytes | reference bytes | static bytes | compiled brief bytes | transition",
        "--- | ---: | ---: | ---: | ---: | ---",
    ]
    for profile in report.profiles:
        exception = report.exceptions.get(Path(profile.path).parent.name)
        transition = "-"
        if exception is not None:
            transition = f"{exception.owner}; max {exception.maximum_bytes}; expires {exception.expires_on.isoformat()}"
        brief = (
            "-"
            if profile.compiled_brief_bytes is None
            else str(profile.compiled_brief_bytes)
        )
        lines.append(
            f"{profile.path} | {profile.raw_bytes} | {profile.reference_bytes} | "
            f"{profile.compiled_bytes} | {brief} | {transition}"
        )
    lines.extend(_render_payload_sections(report, markdown=False))
    return "\n".join(lines)


def render_markdown(report: BudgetReport) -> str:
    """Render a Markdown fragment that review reports can include verbatim."""

    lines = [
        "## Skill payload budget",
        "",
        f"**Gate status:** {'PASS' if report.passes else 'FAIL'} — raw hard cap: `{report.hard_cap_bytes}` bytes.",
        "**Start-impl kernel cap:** "
        f"`{START_IMPL_KERNEL_CAP_BYTES}` raw bytes for "
        f"`{START_IMPL_KERNEL_PATH.as_posix()}`; it cannot use a transition exception.",
        "Static profile is `SKILL.md` plus each distinct directly cited `references/*.md` file. Start-impl also reports its real fixture-compiled worker brief.",
        "",
        "| Skill | Raw bytes | Reference bytes | Static bytes | Compiled brief bytes | Transition |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for profile in report.profiles:
        exception = report.exceptions.get(Path(profile.path).parent.name)
        transition = "—"
        if exception is not None:
            transition = f"{exception.owner}; max `{exception.maximum_bytes}`; expires `{exception.expires_on.isoformat()}`"
        brief = (
            "—"
            if profile.compiled_brief_bytes is None
            else str(profile.compiled_brief_bytes)
        )
        lines.append(
            f"| `{profile.path}` | {profile.raw_bytes} | {profile.reference_bytes} | "
            f"{profile.compiled_bytes} | {brief} | {transition} |"
        )
    lines.extend(_render_payload_sections(report, markdown=True))
    return "\n".join(lines)


def _render_payload_sections(report: BudgetReport, *, markdown: bool) -> list[str]:
    """Render shared, duplicate, and failure facts in either supported format."""

    lines = ["", "Shared payload inventory:"]
    if report.shared_payloads:
        for path, consumers in report.shared_payloads.items():
            joined = ", ".join(consumers)
            prefix = "- " if markdown else "- "
            lines.append(
                f"{prefix}`{path}` ×{len(consumers)}: {joined}"
                if markdown
                else f"{prefix}{path} ×{len(consumers)}: {joined}"
            )
    else:
        lines.append("- none")

    lines.extend(["", "Violations:"])
    if report.violations:
        lines.extend(f"- {violation}" for violation in report.violations)
    else:
        lines.append("- none")
    active_case = f"Active source-bound root-cause case: `{ACTIVE_ROOT_CAUSE_CASE}`."
    if not markdown:
        active_case = active_case.replace("`", "")
    lines.extend(
        [
            "",
            active_case,
            "A valid transition record documents ownership only; it never turns a hard-cap breach green.",
        ]
    )
    return lines


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    """Parse a deliberately small, CI-callable command line."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", default=".", help="repository root (default: current directory)"
    )
    parser.add_argument(
        "--policy",
        type=Path,
        help="override policy JSON path; useful for focused fixtures",
    )
    parser.add_argument(
        "--format",
        choices=("text", "markdown", "json"),
        default="text",
        help="report format (default: text)",
    )
    parser.add_argument(
        "--today",
        type=date.fromisoformat,
        help="ISO date override for deterministic fixtures",
    )
    return parser.parse_args(argv)


def render_json(report: BudgetReport) -> str:
    """Render a structured counterpart for scripts without hiding violations."""

    value = {
        "status": "pass" if report.passes else "fail",
        "hard_cap_bytes": report.hard_cap_bytes,
        "start_impl_kernel_cap_bytes": START_IMPL_KERNEL_CAP_BYTES,
        "start_impl_kernel_path": START_IMPL_KERNEL_PATH.as_posix(),
        "active_root_cause_case": ACTIVE_ROOT_CAUSE_CASE,
        "profiles": [
            {
                "path": profile.path,
                "raw_bytes": profile.raw_bytes,
                "reference_paths": list(profile.reference_paths),
                "reference_bytes": profile.reference_bytes,
                "compiled_bytes": profile.compiled_bytes,
                "compiled_brief_bytes": profile.compiled_brief_bytes,
            }
            for profile in report.profiles
        ],
        "shared_payloads": {
            path: list(consumers) for path, consumers in report.shared_payloads.items()
        },
        "violations": list(report.violations),
    }
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    """Print the full report and fail closed when any enforcement fact fails."""

    args = parse_args(argv or sys.argv[1:])
    try:
        report = analyse(args.root, policy_path=args.policy, today=args.today)
    except ValueError as error:
        print(f"Skill payload budget: FAIL\n- {error}", file=sys.stderr)
        return 2
    rendered = {
        "text": render_text,
        "markdown": render_markdown,
        "json": render_json,
    }[args.format](report)
    print(rendered, end="" if rendered.endswith("\n") else "\n")
    return 0 if report.passes else 1


if __name__ == "__main__":
    raise SystemExit(main())
