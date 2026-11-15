#!/usr/bin/env python3
"""Re-record current context measurements without rewriting their retained history.

The test module owns measurement semantics. Historical Markdown is materialized as
inert input to those same readers; no historical Python or Markdown command runs.
Round/guide labels annotate stdout only, not the fixture's frozen provenance.
"""

from __future__ import annotations

import argparse
import ast
import copy
import importlib
import io
import json
import re
import subprocess
import sys
import tempfile
import tokenize
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, cast

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = "tests/fixtures/skill-behaviour/context-budget.json"
FAMILIES = "tests/fixtures/skill-behaviour/families.json"
MODULE = "tests/test_skill_behaviour.py"
OUTPUTS = (FIXTURE, MODULE, "CLAUDE.md")
HISTORY = "FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY"
RECEIPT = "flow_speed_remeasurement"
CURRENT_REMEASURE = "current_remeasure"
MEASURED_AT_COMMIT = "measured_at_commit"
DELIVERY_FIGURES = ("mandatory_path_bytes", "distinct_bytes")
COMPONENT_CLAIM = re.compile(r"`([^`]+)`\s*[+-][\d,]+ B \(([\d,]+) -> ([\d,]+)\)")


class Behaviour(Protocol):
    """Explicit strict-mypy boundary to the test-owned measurement API."""

    ROOT: Path
    REFERENCES: Path
    FIXTURES: Path
    PROVENANCE_COMMIT: re.Pattern[str]

    def invocation_files(self, skill: str) -> list[Path]: ...
    def invocation_bytes(self, skill: str) -> int: ...
    def load_fixture(self, name: str) -> dict[str, Any]: ...
    def mandated_delivery_round(self) -> dict[str, Any]: ...
    def canonical_flow_speed_context_rationale(
        self, family: str, record: dict[str, Any]
    ) -> str: ...
    def green_control_context_remeasurement_defects(
        self, budget: dict[str, Any]
    ) -> list[str]: ...
    def fixture_provenance_defects(self, budget: dict[str, Any]) -> list[str]: ...
    def mandated_delivery_round_defects(self, budget: dict[str, Any]) -> list[str]: ...
    def headroom_acknowledgement_defects(self, budget: dict[str, Any]) -> list[str]: ...
    def headroom_rule_defects(self, budget: dict[str, Any]) -> list[str]: ...
    def recorded_ceiling_defects(self, budget: dict[str, Any]) -> list[str]: ...


class Ledger(Protocol):
    CONTEXT_LEDGER_CLAIM: re.Pattern[str]

    def context_ledger_defects(self, root: Path) -> list[str]: ...
    def section_body(self, text: str, heading: str) -> str: ...


# Import the installed/current readers, never code from --since or --root.
sys.path.insert(0, str(ROOT))
BEHAVIOUR = cast(Behaviour, importlib.import_module("tests.test_skill_behaviour"))
LEDGER = cast(Ledger, importlib.import_module("tests.test_version_consistency"))


@contextmanager
def reader_at(root: Path) -> Iterator[None]:
    previous = BEHAVIOUR.ROOT, BEHAVIOUR.REFERENCES, BEHAVIOUR.FIXTURES
    BEHAVIOUR.ROOT = root
    BEHAVIOUR.REFERENCES = root / "references"
    BEHAVIOUR.FIXTURES = root / "tests/fixtures/skill-behaviour"
    try:
        yield
    finally:
        BEHAVIOUR.ROOT, BEHAVIOUR.REFERENCES, BEHAVIOUR.FIXTURES = previous


def git(root: Path, *args: str, data: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", *args],
        cwd=root,
        input=data,
        capture_output=True,
        check=True,
        timeout=30,
    ).stdout


@dataclass
class Measurement:
    maxima: dict[str, tuple[int, str]]
    paths: dict[str, dict[str, int]]


@dataclass(frozen=True)
class ProvenanceApplyResult:
    """One explicit provenance pass and whether its output is final."""

    changed_paths: list[str]
    state: str
    verified: bool
    head: str
    next_action: str | None


def measure(root: Path) -> Measurement:
    with reader_at(root):
        families = BEHAVIOUR.load_fixture("families.json")["families"]
        sizes = {
            skill: BEHAVIOUR.invocation_bytes(skill)
            for family in families.values()
            for skill in family["skills"]
        }
        paths = {
            skill: {
                path.relative_to(root).as_posix(): len(path.read_bytes())
                for path in BEHAVIOUR.invocation_files(skill)
            }
            for skill in sizes
        }
    return Measurement(
        {
            family: max((sizes[skill], skill) for skill in spec["skills"])
            for family, spec in families.items()
        },
        paths,
    )


def measure_commit(root: Path, commit: str) -> Measurement:
    """Read only the pinned measurement inputs with two bounded Git calls."""
    names = git(root, "ls-tree", "-rz", "--name-only", commit).split(b"\0")
    paths = [
        name.decode("utf-8")
        for name in names
        if re.fullmatch(rb"[^/]+/SKILL\.md|references/[^/]+\.md", name)
        or name == FAMILIES.encode()
    ]
    raw = io.BytesIO(
        git(
            root,
            "cat-file",
            "--batch",
            data="".join(f"{commit}:{path}\n" for path in paths).encode(),
        )
    )
    with tempfile.TemporaryDirectory(prefix="context-budget-inputs-") as directory:
        snapshot = Path(directory)
        for path in paths:
            header = raw.readline().split()
            if len(header) != 3 or header[1] != b"blob":
                raise ValueError(f"--since {commit}: unreadable input {path}")
            payload = raw.read(int(header[2]))
            if raw.read(1) != b"\n":
                raise ValueError(f"--since {commit}: truncated input {path}")
            target = snapshot / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        return measure(snapshot)


def literal_span(text: str, name: str = HISTORY) -> tuple[int, int]:
    """Find one anchored assignment and match braces as tokens, not family names."""
    anchors = list(re.finditer(rf"^{re.escape(name)}\s*:[^\n=]+ = (\{{)", text, re.M))
    if len(anchors) != 1:
        raise ValueError(f"{MODULE}: expected one {name} literal, found {len(anchors)}")
    start = anchors[0].start(1)
    suffix = text[start:]
    lines = suffix.splitlines(keepends=True)
    depth = 0
    for token in tokenize.generate_tokens(io.StringIO(suffix).readline):
        if token.type == tokenize.OP:
            depth += (token.string == "{") - (token.string == "}")
            if depth == 0:
                row, column = token.end
                return start, start + sum(map(len, lines[: row - 1])) + column
    raise ValueError(f"{MODULE}: unclosed {name} literal")


def policy_defects(budget: dict[str, Any]) -> list[str]:
    return [
        *BEHAVIOUR.recorded_ceiling_defects(budget),
        *BEHAVIOUR.headroom_rule_defects(budget),
        *BEHAVIOUR.headroom_acknowledgement_defects(budget),
    ]


def component_claims(entry: str) -> dict[str, tuple[int, int]]:
    """Parse the newest `current_remeasure` entry's `path +N B (from -> to)` claims.

    Entries are separated by the field's own `||` convention, built here as
    `chr(124) * 2` rather than typed, so a claim's literal path text can itself
    contain a bar without splitting the field on the wrong boundary.
    """
    newest = entry.split(chr(124) * 2)[-1]
    return {
        path: (int(before.replace(",", "")), int(after.replace(",", "")))
        for path, before, after in COMPONENT_CLAIM.findall(newest)
    }


def _bytes_at(measurement: Measurement, path: str) -> int:
    for skill_paths in measurement.paths.values():
        if path in skill_paths:
            return skill_paths[path]
    return 0


def narrative_component_defects(root: Path, budget: dict[str, Any]) -> list[str]:
    """Re-derive the newest `current_remeasure` entry's component arithmetic.

    `fixture_provenance_defects` checks the provenance commit, the skill count and
    the ceilings in force; nothing anywhere re-derives the byte figures inside the
    entry itself, so a claim can credit the wrong file (`F-89`) while every gate
    stays green. Each claim is checked against the real bytes at the commit
    `measured_at_commit` names and at the commit that last touched `FIXTURE`
    before it. A reference shared by more than one family's own maximum skill is
    additionally required to appear as a claim when its own measured delta is
    non-zero — the half that would have caught the round-18 entry crediting
    `impl-guide/SKILL.md` while calling `references/review-lifecycle.md`, read by
    every family, unchanged.
    """
    commits = set(
        BEHAVIOUR.PROVENANCE_COMMIT.findall(str(budget.get(MEASURED_AT_COMMIT) or ""))
    )
    if len(commits) != 1:
        return []  # fixture_provenance_defects already names this
    commit = commits.pop()
    try:
        predecessor = (
            git(root, "log", "-n", "1", "--format=%H", f"{commit}^", "--", FIXTURE)
            .decode()
            .strip()
        )
    except subprocess.CalledProcessError:
        return [f"{CURRENT_REMEASURE}: {commit[:7]} has no resolvable parent"]
    if not predecessor:
        return [f"{CURRENT_REMEASURE}: no commit touched {FIXTURE} before {commit[:7]}"]
    before, after = measure_commit(root, predecessor), measure_commit(root, commit)

    claims = component_claims(str(budget.get(CURRENT_REMEASURE) or ""))
    defects: list[str] = []
    for path, (claimed_before, claimed_after) in sorted(claims.items()):
        measured = _bytes_at(before, path), _bytes_at(after, path)
        if (claimed_before, claimed_after) != measured:
            defects.append(
                f"{CURRENT_REMEASURE}: {path} claims {claimed_before:,} -> "
                f"{claimed_after:,} B; measured {measured[0]:,} -> {measured[1]:,} B "
                f"at {commit[:7]}"
            )

    sharing: dict[str, int] = {}
    for spec in budget["families"].values():
        for path in after.paths.get(spec["measured_max_skill"], {}):
            sharing[path] = sharing.get(path, 0) + 1
    for path, families_reading_it in sorted(sharing.items()):
        if families_reading_it < 2 or path in claims:
            continue
        delta = _bytes_at(after, path) - _bytes_at(before, path)
        if delta:
            defects.append(
                f"{CURRENT_REMEASURE}: {path} moved {delta:+,} B between "
                f"{predecessor[:7]} and {commit[:7]}, on {families_reading_it} "
                "families' own mandatory path, and the newest entry names it nowhere"
            )
    return defects


def component_clause(
    before: Measurement, live: Measurement, skills: frozenset[str] | None = None
) -> str:
    """Render every real mandatory-path byte change as a `path +N B (from -> to)`
    claim, so a regenerated `current_remeasure` entry states arithmetic measured
    rather than typed."""
    # `_bytes_at` scans every skill's path set, which is what
    # `narrative_component_defects` uses to re-derive these same claims. Reading
    # `before` under one skill instead reports 0 for a file that already existed
    # and merely was not on *that* skill's mandatory path yet — exactly what
    # round 27's `references/artifact-roots.md` did, rendering `0 -> 2,011`
    # against a measured `1,834 -> 2,011` and making `apply` refuse its own
    # output for ever. The generator and its checker must read alike.
    # Only a skill that carries some family's maximum can explain a family's
    # movement, and `narrative_component_defects` checks every claim against
    # that maximum skill's own path. Claiming a non-maximum member's growth —
    # `conversion-review/SKILL.md` under `experience`, whose maximum is
    # `legal-review` — is refused there as `off legal-review's path` (`F-127`).
    sizes: dict[str, tuple[int, int]] = {}
    for skill, current_paths in live.paths.items():
        if skills is not None and skill not in skills:
            continue
        previous_paths = before.paths.get(skill, {})
        for path in current_paths.keys() | previous_paths.keys():
            # Membership stays per-skill, so a claim is only ever made about a
            # path on that skill's own mandatory list. Only the `was` size falls
            # back to the all-skills lookup `narrative_component_defects` uses,
            # and only where this skill did not read the path before: the file
            # may already have existed under another skill, and reporting 0 for
            # it is what made `apply` refuse its own output for ever.
            now = current_paths.get(path, 0)
            was = (
                previous_paths[path]
                if path in previous_paths
                else _bytes_at(before, path)
            )
            if was != now:
                sizes[path] = (was, now)
    return "; ".join(
        f"`{path}` {now - was:+,} B ({was:,} -> {now:,})"
        for path, (was, now) in sorted(sizes.items())
    )


def head_commit(root: Path) -> str | None:
    """Current `HEAD`, or `None` where it does not resolve (no commit yet —
    every managed-probe/test sandbox here, not just an edge case)."""
    try:
        return git(root, "rev-parse", "HEAD").decode().strip()
    except subprocess.CalledProcessError:
        return None


def provenance_matches_head(root: Path, budget: dict[str, Any]) -> bool:
    """True only once `measured_at_commit` already names the current `HEAD`.

    This is the precondition `regenerate_current_remeasure` was already built
    on — the wave head a human sets it to before running `apply`, exactly as
    round 18's own provenance did before its own follow-up commit renamed it
    to the integration commit.
    """
    head = head_commit(root)
    if head is None:
        return False
    commits = set(
        BEHAVIOUR.PROVENANCE_COMMIT.findall(str(budget.get(MEASURED_AT_COMMIT) or ""))
    )
    return commits == {head}


def _is_measurement_input(path: str) -> bool:
    """Whether one repository path contributes bytes or family membership."""
    parts = Path(path).parts
    return path == FAMILIES or (
        len(parts) == 2
        and (
            parts[1] == "SKILL.md"
            or (parts[0] == "references" and parts[1].endswith(".md"))
        )
    )


def dirty_measurement_inputs(root: Path) -> list[str]:
    """Tracked and untracked measurement inputs that differ from ``HEAD``.

    Provenance may only name a committed tree whose measured inputs are the live
    inputs. Other worktree state is outside that claim: in particular an operator's
    concurrent ``CLAUDE.md`` edit and a staged implementation guide remain admissible.
    """
    tracked = git(
        root, "diff", "--name-only", "--no-renames", "-z", "HEAD", "--"
    ).split(b"\0")
    untracked = git(
        root, "ls-files", "--others", "--exclude-standard", "-z", "--"
    ).split(b"\0")
    return sorted(
        {
            raw.decode("utf-8")
            for raw in (*tracked, *untracked)
            if raw and _is_measurement_input(raw.decode("utf-8"))
        }
    )


def _paths_differ_from_head(root: Path, paths: tuple[str, ...]) -> bool:
    result = subprocess.run(
        ["git", "diff", "--quiet", "HEAD", "--", *paths],
        cwd=root,
        capture_output=True,
        check=False,
        timeout=30,
    )
    if result.returncode not in (0, 1):
        raise subprocess.CalledProcessError(
            result.returncode, result.args, output=result.stdout, stderr=result.stderr
        )
    return result.returncode == 1


def _budget_at_commit(root: Path, commit: str) -> dict[str, Any]:
    return cast(
        dict[str, Any],
        json.loads(git(root, "show", f"{commit}:{FIXTURE}").decode("utf-8")),
    )


def _fixture_commit_before(root: Path, commit: str) -> str:
    try:
        previous = (
            git(root, "log", "-n", "1", "--format=%H", f"{commit}^", "--", FIXTURE)
            .decode()
            .strip()
        )
    except subprocess.CalledProcessError as error:
        raise Refusal(f"{commit[:7]} has no resolvable parent") from error
    if not previous:
        raise Refusal(f"no commit touched {FIXTURE} before {commit[:7]}")
    return previous


def _recorded_maxima(budget: dict[str, Any]) -> dict[str, tuple[int, str]]:
    return {
        family: (spec["measured_max_bytes"], spec["measured_max_skill"])
        for family, spec in budget["families"].items()
    }


def _recorded_ceilings(budget: dict[str, Any]) -> dict[str, int]:
    return {
        family: spec["ceiling_bytes"] for family, spec in budget["families"].items()
    }


def _installed_skills_at_commit(root: Path, commit: str) -> int:
    paths = git(root, "ls-tree", "-r", "--name-only", commit).decode().splitlines()
    return sum(
        1
        for path in paths
        if len(Path(path).parts) == 2 and Path(path).name == "SKILL.md"
    )


def _provenance_verification_defects(
    root: Path, budget: dict[str, Any], live: Measurement
) -> list[str]:
    defects = check(root, live)
    with reader_at(root):
        defects.extend(BEHAVIOUR.fixture_provenance_defects(budget))
    return defects


def _advanced_provenance_budget(
    root: Path, budget: dict[str, Any], head: str
) -> dict[str, Any]:
    """Advance the pair to a commit that already carries the recorded maxima.

    The window is Git-derived: the previous commit touching the fixture through the
    committed ``head``. One changed mandatory input is a valid measurement window;
    an empty window cannot establish new provenance.
    """
    previous = _fixture_commit_before(root, head)
    previous_budget = _budget_at_commit(root, previous)
    if _recorded_ceilings(previous_budget) != _recorded_ceilings(budget):
        raise Refusal(
            "--advance-provenance cannot ratify a ceiling change; the previous "
            "fixture commit and current HEAD must carry identical ceilings"
        )
    before = measure_commit(root, previous)
    measured = measure_commit(root, head)
    if measured.maxima != _recorded_maxima(budget):
        raise Refusal(
            f"current HEAD {head[:7]} does not carry the fixture's recorded maxima; "
            "commit the interim context-budget outputs first"
        )
    maximum_skills = frozenset(skill for _, skill in measured.maxima.values())
    clause = component_clause(before, measured, maximum_skills)
    claims = component_claims(clause)
    movers = [path for path, (was, now) in claims.items() if was != now]
    if not movers:
        raise Refusal(
            "--advance-provenance requires at least one measured mandatory-path "
            f"mover in the actual {previous[:7]}..{head[:7]} Git window; found "
            f"{len(movers)}"
        )

    date = git(root, "show", "-s", "--format=%cs", head).decode().strip()
    installed = _installed_skills_at_commit(root, head)
    entry = (
        f"{date} tool-owned context remeasurement from {previous} to {head}: {clause}"
    )
    updated = copy.deepcopy(budget)
    updated[MEASURED_AT_COMMIT] = (
        f"{date} context budget measured on the committed tree of {head} — "
        f"{installed} installed skills. This commit already carries the recorded "
        "maxima and unchanged ceilings; the newest current_remeasure entry derives "
        "its complete component window from Git."
    )
    retained = str(updated.get(CURRENT_REMEASURE) or "").rstrip()
    updated[CURRENT_REMEASURE] = f"{retained}  ||  {entry}" if retained else entry
    return updated


def regenerate_current_remeasure(
    root: Path, budget: dict[str, Any], before: Measurement, live: Measurement
) -> str:
    """Append this round's own component clause, derived from measurement.

    Only once `measured_at_commit` already names the current `HEAD` does
    `before` (this round's own starting point) correspond to what that field
    will describe once this round's own commit exists. Anywhere else (no
    commit yet, as in every sandbox here, or a provenance still describing an
    older round) the field is left exactly as it already reads, same as every
    round before this one recorded it by hand.
    """
    entry = str(budget.get(CURRENT_REMEASURE) or "")
    if before.maxima == live.maxima:
        return entry
    if not provenance_matches_head(root, budget):
        return entry
    # The LIVE maxima, not the recorded ones: after a handover the family's
    # maximum changes hands, and `narrative_component_defects` checks each
    # claim against the skill that holds it *now*. Scoping by the recorded
    # maximum keeps the outgoing skill's own growth in the clause and the
    # guard then refuses it as `off <new maximum>'s path` (`F-127`).
    maxima = frozenset(skill for _, skill in live.maxima.values())
    clause = component_clause(before, live, maxima)
    return f"{entry.rstrip()}  ||  {clause}" if clause else entry


def check(root: Path, live: Measurement | None = None) -> list[str]:
    live = live or measure(root)
    with reader_at(root):
        budget = BEHAVIOUR.load_fixture("context-budget.json")
        defects = policy_defects(budget)
        defects.extend(narrative_component_defects(root, budget))
        for family, (size, skill) in live.maxima.items():
            spec = budget["families"][family]
            for field, value in (
                ("measured_max_bytes", size),
                ("measured_max_skill", skill),
            ):
                if spec[field] != value:
                    defects.append(
                        f"{family}.{field}: recorded {spec[field]!r}, live {value!r}"
                    )
        defects.extend(BEHAVIOUR.green_control_context_remeasurement_defects(budget))
        defects.extend(BEHAVIOUR.mandated_delivery_round_defects(budget))
    text = (root / MODULE).read_text(encoding="utf-8")
    start, end = literal_span(text)
    expected = {family: spec[RECEIPT] for family, spec in budget["families"].items()}
    if ast.literal_eval(text[start:end]) != expected:
        defects.append(f"{MODULE}.{HISTORY}: differs from fixture.{RECEIPT}")
    defects.extend(LEDGER.context_ledger_defects(root))
    return defects


class Refusal(ValueError):
    pass


def updated_budget(
    budget: dict[str, Any], before: Measurement, live: Measurement, allow_handover: bool
) -> dict[str, Any]:
    updated = copy.deepcopy(budget)
    for family, spec in updated["families"].items():
        recorded = spec["measured_max_bytes"], spec["measured_max_skill"]
        old = before.maxima.get(family)
        size, skill = live.maxima[family]
        if old != recorded:
            raise Refusal(
                f"{family}: --since maximum {old!r}; recorded maximum {recorded!r}"
            )
        if skill != recorded[1] and not allow_handover:
            raise Refusal(
                f"{family}: handover {recorded[1]} ({recorded[0]:,} B) -> "
                f"{skill} ({size:,} B) requires --allow-handover"
            )
        record = spec[RECEIPT]
        components = record["component_deltas"]
        current_paths = live.paths[skill]
        # The recorded receipt describes the maximum that held the family when it
        # was written, so its components are validated against *that* skill's own
        # path. On a handover the incoming skill has never read them, and checking
        # the outgoing receipt against the incoming path refuses a receipt that was
        # correct when recorded — `F-127`, measured as `conversion-review/SKILL.md
        # (+554 B) off legal-review's path` while `legal-review` was taking over.
        # A receipt spanning several handovers carries components of every skill
        # that held the maximum while it was open, each named by a handover label.
        handover_label = (
            rf"the {re.escape(family)} maximum changing hands from "
            r"([a-z0-9-]+) to ([a-z0-9-]+)"
        )
        holders = [recorded[1]] + [
            skill_name
            for label in components
            if (named := re.fullmatch(handover_label, label))
            for skill_name in named.groups()
        ]
        recorded_paths = {
            path: size
            for holder in reversed(holders)
            for path, size in live.paths.get(holder, {}).items()
        } or current_paths
        for path, delta in components.items():
            handover = re.fullmatch(handover_label, path)
            if not handover and path not in recorded_paths:
                raise Refusal(
                    f"{family}: component {path} ({delta:+,} B) off {recorded[1]}'s "
                    f"path ({recorded_paths.get(path, 0)} B); maxima "
                    f"{recorded[0]:,} -> {size:,} B"
                )
        previous_paths = before.paths.get(skill, {})
        for path in sorted(previous_paths.keys() | current_paths.keys()):
            delta = current_paths.get(path, 0) - previous_paths.get(path, 0)
            if delta:
                if path not in current_paths:
                    raise Refusal(
                        f"{family}: component {path} off {skill}'s path "
                        f"({previous_paths[path]:,} -> 0 B)"
                    )
                components[path] = components.get(path, 0) + delta
        if skill != recorded[1]:
            label = f"the {family} maximum changing hands from {recorded[1]} to {skill}"
            components[label] = (
                components.get(label, 0) + sum(previous_paths.values()) - recorded[0]
            )
        spec["measured_max_bytes"], spec["measured_max_skill"] = size, skill
        # A receipt that already records a handover names its two ends; a later
        # handover moves the current end, and one back to the receipt's starting
        # skill leaves no handover to name.
        if skill != recorded[1] and "previous_measured_max_skill" in record:
            if record["previous_measured_max_skill"] == skill:
                del record["previous_measured_max_skill"]
                record.pop("current_measured_max_skill", None)
            else:
                record["current_measured_max_skill"] = skill
        # An acknowledgement already bound to the previous measured maximum
        # keeps its authored explanation; only its current figures move. Missing
        # or unrelated stale acknowledgements still fail the ordinary policy gate.
        acknowledgement = spec.get("headroom_acknowledgement")
        if isinstance(acknowledgement, str) and size != recorded[0]:
            match = re.match(
                r"^(\s*)(\d{1,3}(?:,\d{3})*) B\b(?:(\s+\()\d+(?:\.\d+)?%)?",
                acknowledgement,
            )
            ceiling = spec["ceiling_bytes"]
            if match and int(match.group(2).replace(",", "")) == ceiling - recorded[0]:
                headroom = ceiling - size
                prefix = f"{match.group(1)}{headroom:,} B"
                if match.group(3):
                    prefix += f"{match.group(3)}{headroom / ceiling:.2%}"
                spec["headroom_acknowledgement"] = (
                    prefix + acknowledgement[match.end() :]
                )
        record["current_measured_max_bytes"] = size
        record["delta_bytes"] = size - record["previous_measured_max_bytes"]
        if sum(components.values()) != record["delta_bytes"]:
            raise Refusal(
                f"{family}: component_deltas sum {sum(components.values()):,} B; "
                f"delta_bytes {record['delta_bytes']:,} B"
            )
        spec[f"{RECEIPT}_rationale"] = BEHAVIOUR.canonical_flow_speed_context_rationale(
            family, record
        )
    defects = policy_defects(updated)
    if defects:
        raise Refusal("\n".join(defects))
    return updated


def render_module(text: str, budget: dict[str, Any]) -> str:
    start, end = literal_span(text)
    history = {family: spec[RECEIPT] for family, spec in budget["families"].items()}
    if ast.literal_eval(text[start:end]) == history:
        return text
    # JSON emits no magic trailing commas. Let the repository's pinned formatter
    # choose the stable Python layout, including its small inline dictionaries.
    emitted = (
        text[:start].splitlines()[-1]
        + json.dumps(history, indent=4, ensure_ascii=True)
        + "\n"
    )
    # Keep the module's grouped integer spelling, including every previous_* value.
    emitted = tokenize.untokenize(
        (
            token.type,
            f"{int(token.string):_}" if token.type == tokenize.NUMBER else token.string,
        )
        for token in tokenize.generate_tokens(io.StringIO(emitted).readline)
    )
    formatted: str = subprocess.run(
        [sys.executable, "-m", "ruff", "format", "--stdin-filename", MODULE, "-"],
        cwd=ROOT,
        input=emitted,
        text=True,
        capture_output=True,
        check=True,
        timeout=30,
    ).stdout
    left, right = literal_span(formatted)
    return text[:start] + formatted[left:right] + text[end:]


def render_ledger(text: str, budget: dict[str, Any]) -> str:
    region = LEDGER.section_body(text, "## Current state")
    start = text.index("## Current state\n") + len("## Current state\n")
    end = start + len(region) + 1
    for match in reversed(list(LEDGER.CONTEXT_LEDGER_CLAIM.finditer(text, start, end))):
        value = budget["families"][match.group(1)]["measured_max_bytes"]
        text = text[: match.start(2)] + f"{value:,}" + text[match.end(2) :]
    return text


def apply(
    root: Path,
    since: str | None,
    allow_handover: bool,
    *,
    allow_pending_provenance: bool = False,
) -> list[str]:
    with (root / FIXTURE).open(encoding="utf-8") as stream:
        budget = json.load(stream)
    since = (
        since or git(root, "log", "-1", "--format=%H", "--", FIXTURE).decode().strip()
    )
    commit = git(root, "rev-parse", "--verify", f"{since}^{{commit}}").decode().strip()
    before, live = measure_commit(root, commit), measure(root)
    # IV-02: a moved maximum with a known-stale (not merely unknowable)
    # provenance is exactly what left round 19's `measured_at_commit` naming
    # round 18's wave head while all four families' `measured_max_bytes` had
    # already moved past it. Refuse only where `HEAD` actually resolves and
    # disagrees — never where it cannot resolve at all, as in every managed
    # probe or test sandbox here, which `regenerate_current_remeasure`
    # already treats the same way for its own narrative.
    if (
        before.maxima != live.maxima
        and head_commit(root) is not None
        and not provenance_matches_head(root, budget)
        and not allow_pending_provenance
    ):
        raise Refusal(
            f"{MEASURED_AT_COMMIT} does not name the current HEAD; refusing to "
            "move measured_max_bytes while leaving that provenance line stale "
            "(IV-02) — advance it to the wave head first"
        )
    updated = updated_budget(budget, before, live, allow_handover)
    updated[CURRENT_REMEASURE] = (
        str(budget.get(CURRENT_REMEASURE) or "")
        if allow_pending_provenance
        else regenerate_current_remeasure(root, budget, before, live)
    )
    with reader_at(root):
        delivery = BEHAVIOUR.mandated_delivery_round()
        for field in DELIVERY_FIGURES:
            updated["mandated_delivery_round"][field] = delivery[field]
        # A changed chain or a stale historical receipt needs an author, not bookkeeping.
        defects = [
            *BEHAVIOUR.green_control_context_remeasurement_defects(updated),
            *BEHAVIOUR.mandated_delivery_round_defects(updated),
        ]
    if defects:
        raise Refusal("\n".join(defects))
    originals = {path: (root / path).read_bytes() for path in OUTPUTS}
    proposed = {
        FIXTURE: (json.dumps(updated, indent=2, ensure_ascii=True) + "\n").encode(),
        MODULE: render_module(originals[MODULE].decode(), updated).encode(),
        "CLAUDE.md": render_ledger(originals["CLAUDE.md"].decode(), updated).encode(),
    }
    # Validate the ledger against the proposed fixture before any source write.
    with tempfile.TemporaryDirectory(prefix="context-budget-ledger-") as directory:
        scratch = Path(directory)
        for path in (FIXTURE, "CLAUDE.md"):
            (scratch / path).parent.mkdir(parents=True, exist_ok=True)
            (scratch / path).write_bytes(proposed[path])
        defects = LEDGER.context_ledger_defects(scratch)
    if defects:
        raise Refusal("\n".join(defects))
    changed = [path for path in OUTPUTS if originals[path] != proposed[path]]
    try:
        for path in changed:
            (root / path).write_bytes(proposed[path])
        defects = check(root, live)
        if defects:
            raise Refusal("self-check: " + "\n".join(defects))
    except Exception:
        for path in changed:
            (root / path).write_bytes(originals[path])
        raise
    return changed


def apply_with_provenance(root: Path, allow_handover: bool) -> ProvenanceApplyResult:
    """Run one explicit pass of the two-commit provenance transition.

    Pass one measures a clean code ``HEAD`` and writes the normal three outputs while
    deliberately retaining the old provenance pair. Those bytes are interim and are
    never described as verified. Once their commit exists, pass two can name that
    actual commit, derive its predecessor window, update only the provenance pair, and
    run every ordinary writer check plus the fixture's provenance reader.
    """
    head = head_commit(root)
    if head is None:
        raise Refusal(
            "--advance-provenance requires a repository with a committed HEAD"
        )
    dirty = dirty_measurement_inputs(root)
    if dirty:
        raise Refusal(
            "--advance-provenance requires every measurement input committed at "
            f"HEAD; dirty inputs: {', '.join(dirty)}"
        )

    with (root / FIXTURE).open(encoding="utf-8") as stream:
        budget = cast(dict[str, Any], json.load(stream))
    live = measure(root)
    with reader_at(root):
        delivery = BEHAVIOUR.mandated_delivery_round()
    recorded_round = budget.get("mandated_delivery_round")
    # A mandatory-path edit off every family maximum's path moves only the round;
    # `apply` re-records it exactly as it does beside a moved maximum.
    round_moved = isinstance(recorded_round, dict) and any(
        recorded_round.get(field) != delivery[field] for field in DELIVERY_FIGURES
    )
    if _recorded_maxima(budget) != live.maxima or round_moved:
        changed = apply(
            root,
            None,
            allow_handover,
            allow_pending_provenance=True,
        )
        if not changed:
            raise Refusal(
                "--advance-provenance found moved maxima or a moved mandated "
                "delivery round but produced no interim context-budget outputs"
            )
        return ProvenanceApplyResult(
            changed,
            "interim_requires_output_commit",
            False,
            head,
            "Commit the changed context-budget outputs, then rerun apply "
            "--advance-provenance to derive and verify their committed HEAD.",
        )

    ordinary_defects = check(root, live)
    if ordinary_defects:
        raise Refusal("\n".join(ordinary_defects))
    with reader_at(root):
        provenance_defects = BEHAVIOUR.fixture_provenance_defects(budget)
    if not provenance_defects:
        return ProvenanceApplyResult([], "final_verified", True, head, None)

    if _paths_differ_from_head(root, (FIXTURE, MODULE)):
        raise Refusal(
            "the interim fixture and module mirror differ from HEAD; commit the "
            "context-budget outputs before the final --advance-provenance pass"
        )
    head_budget = _budget_at_commit(root, head)
    if _recorded_maxima(head_budget) != _recorded_maxima(budget) or _recorded_ceilings(
        head_budget
    ) != _recorded_ceilings(budget):
        raise Refusal(
            f"current HEAD {head[:7]} does not carry the working fixture's maxima "
            "and ceilings; commit the interim context-budget outputs first"
        )

    updated = _advanced_provenance_budget(root, budget, head)
    original = (root / FIXTURE).read_bytes()
    proposed = (json.dumps(updated, indent=2, ensure_ascii=True) + "\n").encode()
    changed = [] if proposed == original else [FIXTURE]
    try:
        if changed:
            (root / FIXTURE).write_bytes(proposed)
        defects = _provenance_verification_defects(root, updated, live)
        if defects:
            raise Refusal("self-check: " + "\n".join(defects))
    except Exception:
        if changed:
            (root / FIXTURE).write_bytes(original)
        raise
    return ProvenanceApplyResult(changed, "final_verified", True, head, None)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "apply"))
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--since", help="Increment from this commit; default: fixture's last commit"
    )
    parser.add_argument("--allow-handover", action="store_true")
    parser.add_argument(
        "--advance-provenance",
        action="store_true",
        help=(
            "run the explicit two-pass provenance transition; derives HEAD and its "
            "fixture window from Git, so it cannot be combined with --since"
        ),
    )
    parser.add_argument("--round-label", help="Round annotation in stdout only")
    parser.add_argument("--guide", help="Guide annotation in stdout only")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    changed: list[str] = []
    provenance: ProvenanceApplyResult | None = None
    try:
        if args.advance_provenance and args.command != "apply":
            raise Refusal("--advance-provenance is only valid with apply")
        if args.advance_provenance and args.since is not None:
            raise Refusal(
                "--advance-provenance derives HEAD and the previous fixture commit "
                "from Git; do not combine it with --since"
            )
        if args.command == "apply":
            if args.advance_provenance:
                provenance = apply_with_provenance(
                    args.root.resolve(), args.allow_handover
                )
                changed = provenance.changed_paths
            else:
                changed = apply(args.root.resolve(), args.since, args.allow_handover)
            defects: list[str] = []
        else:
            defects = check(args.root.resolve())
        status = 1 if defects else 0
    except (
        ValueError,
        SyntaxError,
        tokenize.TokenError,
        KeyError,
        TypeError,
        OSError,
        AssertionError,
        subprocess.SubprocessError,
    ) as error:
        defects = [str(error)]
        status = 2 if args.command == "apply" else 1
    result = {
        "command": args.command,
        "exit_status": status,
        "changed_paths": changed,
        "defects": defects,
    }
    if args.advance_provenance:
        result["provenance"] = (
            {
                "state": provenance.state,
                "verified": provenance.verified,
                "head": provenance.head,
                "next_action": provenance.next_action,
            }
            if provenance is not None
            else {
                "state": "refused",
                "verified": False,
                "head": None,
                "next_action": None,
            }
        )
    if args.round_label or args.guide:
        result.update(round_label=args.round_label, guide=args.guide)
    if args.json:
        print(json.dumps(result, indent=2))
    elif defects:
        print("\n".join(defects), file=sys.stderr)
    elif provenance is not None and not provenance.verified:
        print(
            "context budget: interim outputs written; provenance is not verified. "
            + str(provenance.next_action)
        )
    elif provenance is not None:
        print(f"context budget: provenance verified; {len(changed)} files changed")
    else:
        print(f"context budget: {args.command} OK; {len(changed)} files changed")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
