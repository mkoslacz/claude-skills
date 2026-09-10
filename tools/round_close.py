#!/usr/bin/env python3
"""Close one delivery round from the inputs that round already generated.

``tools/codex_wave.py close`` owns the writer half of a wave.  This tool owns the
orchestrator's half, which was a scratch script rewritten every round until now:
integrate the wave, render the implementation report from a facts file and take it
through the staged-role gate, append the stage-table row, write the ledger's
``O(n)`` observation, retain the round's generated inputs in the repository, and
replay the phase machine over those registers.

Every step is its own ``subprocess.run`` whose exit status is read, never a shell
chain whose exit nobody sees; the first failing step stops the run and is named in
the refusal.  A step whose result is already in the tree — a writer commit already
picked, a stage row already present, an observation already written — is reported
``done`` and skipped rather than repeated.  Nothing here keeps a state store: every
invocation re-derives its facts from Git, the guide, the registers and the caller's
own generated inputs.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
FULL_SHA = re.compile(r"[0-9a-f]{40}\Z")
#: One `finding_guard.py open` row: the ref is the backticked fourth cell.
OPEN_ROW = re.compile(r"^\|[^|]*\|[^|]*\|[^|]*\|\s*`([^`|]+)`\s*\|")
LEDGER_HEADER = "| Iter |"
STAGE_HEADER = "| Lifecycle (guide) |"
STAGE_COLUMNS = ("Lifecycle (guide)", "impl", "impl-verify", "outcome-review")
# The durable receipt is the one-line status member of the rendered display. A
# narrative Progress cell may contain the same numbers but cannot satisfy this shape.
PROGRESS_STATUS_LINE = re.compile(r"\*\*ELI5:\*\* \S.*")
CYCLE_PLAN_LINE = re.compile(r"^\*\*Cycle plan:\*\* `([^`]+)`$", re.MULTILINE)
#: The evidence retention admits the round's own small generated inputs and
#: nothing else: a rollout transcript is `.jsonl`, a worktree is a directory,
#: and neither is a generated round input.
RETAINED_SUFFIXES = frozenset({".json", ".txt", ".md"})
RETAINED_BYTE_LIMIT = 256 * 1024
EVIDENCE_ROOT = Path("docs") / "cycle-state" / "evidence"
#: The wave's own integration capture owner, and the only owner this module names.
#: It is a threaded argument rather than a literal at the call site because a round
#: takes more than one capture and two captures sharing an owner are refused as
#: `writer {owner!r} is admitted by more than one collection` (`OP-01`).
INTEGRATION_CAPTURE_OWNER = "orchestrator:integration"
#: The report render's own capture owner.  A round takes the wave's integration
#: capture *and* the report's, and `collect_receipts` refuses two receipts sharing
#: an owner (`duplicate terminal worker receipt`), so the report's default must be
#: a different string from `INTEGRATION_CAPTURE_OWNER` rather than the same literal
#: typed twice (`OP-01`).
REPORT_CAPTURE_OWNER = "orchestrator:report"
#: The dispatcher argument the report's capture owner travels on.  `report` renders
#: and commits in one call, and the capture is taken inside that commit by
#: `tools/lifecycle_gate_dispatch.py`, so the owner can only reach it as a forwarded
#: argument.
DISPATCH_CAPTURE_OWNER_FLAG = "--capture-owner"
REPORT_TEMPLATE_MARKER = "```markdown\n# Implementation Report"
SUMMARY_BULLET = re.compile(r"^- \*\*(?P<label>[^*]+):\*\* ")
CARD_HEADING = re.compile(r"^### (IMPL-\d+):", re.MULTILINE)
#: One card's whole section, heading to the next card heading (or end of guide).
CARD_BLOCK = re.compile(
    r"^### (IMPL-\d+):.*?(?=\n### IMPL-\d+:|\Z)", re.MULTILINE | re.DOTALL
)
#: A card's `#### Scope` → `- Files:` value, verbatim.
SCOPE_FILES_LINE = re.compile(r"^- Files:\s*(.+?)\s*$", re.MULTILINE)
#: An evidence cell's own assertion about a card's Scope, e.g. ``Scope `Files: none```.
SCOPE_EVIDENCE_CLAIM = re.compile(r"Scope `Files:\s*([^`]*)`")
#: The Summary label naming the round's own delivered commit — the tree an evidence
#: cell's copied reading must belong to (`OP-06`).
RESULT_COMMIT_LABEL = "Result commit"
#: A backticked commit span inside an evidence cell or the `Result commit` label's
#: own value. 7-to-40 hex chars, the same shape `whole_tree_reading_errors` in
#: `tests/test_report_content_contract.py` already reads a measurement commit with.
READING_COMMIT_SPAN = re.compile(r"`([0-9a-f]{7,40})`")
CARD_WALK_HEADING = "## Card walk"
HANDOFF_HEADING = "## Handoff"
#: The Handoff block's own `- Source:` line, captured raw so an extra
#: comma-joined item (the measured mistake) is visible rather than swallowed.
HANDOFF_SOURCE_LINE = re.compile(r"^- Source: (.+)$")
#: The report's standalone `**Source:**` line — guide path plus previous-chain-head.
STANDALONE_SOURCE_LINE = re.compile(r"^\*\*Source:\*\* (.+)$", re.MULTILINE)
SOURCE_CELL_ITEM = re.compile(r"`([^`]*)`")
#: A stage-table status cell's bounded shape (`references/continuous-mode.md:42`):
#: `**owed**`, `**in flight**`, or one exact `done — \`path\``, never a narrative.
STAGE_STATUS_SHAPE = re.compile(r"^(\*\*owed\*\*|\*\*in flight\*\*|done — `[^`]+`)$")


class RoundCloseError(ValueError):
    """One step of the round's close cannot be established from its own inputs."""


def canonical_json(value: object) -> str:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    )


def run_step(step: str, argv: Sequence[str], *, cwd: Path | None = None) -> str:
    """Run one step as its own command and read its own exit status.

    A compound command's status says nothing about the step inside it, so every
    caller passes an exact argument vector here and gets either that step's stdout
    or a refusal naming the step, its exit code and its stderr.
    """

    result = subprocess.run(
        list(argv),
        cwd=None if cwd is None else str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise RoundCloseError(f"{step}: exit {result.returncode}: {detail}")
    return result.stdout


def git(root: Path, step: str, *arguments: str) -> str:
    return run_step(step, ["git", "-C", str(root), *arguments]).strip()


def _python() -> str:
    return str(Path(sys.executable).resolve())


def _require_sha(value: str, *, label: str) -> str:
    if FULL_SHA.fullmatch(value) is None:
        raise RoundCloseError(f"{label} must be one full lowercase commit SHA")
    return value


def _require_capture_owner(value: str) -> str:
    """The report's capture owner, refused before anything is written.

    One collection admits one receipt per owner, so the report's owner cannot be
    the wave's: `collect_receipts` appends ``duplicate terminal worker receipt``
    and `merge_collections` refuses ``writer ... is admitted by more than one
    collection``, both only once the launch they block has been paid for.
    """

    if not value or value.strip() != value or any(c.isspace() for c in value):
        raise RoundCloseError(
            "report --capture-owner must be one non-empty token without whitespace"
        )
    if value == INTEGRATION_CAPTURE_OWNER:
        raise RoundCloseError(
            f"report --capture-owner {value!r} is the wave's integration owner; a "
            "round takes both captures and one collection admits one receipt per "
            f"owner, so the report's owner must differ (default {REPORT_CAPTURE_OWNER!r})"
        )
    return value


def _is_ancestor(root: Path, commit: str, head: str) -> bool:
    result = subprocess.run(
        ["git", "-C", str(root), "merge-base", "--is-ancestor", commit, head],
        capture_output=True,
        check=False,
    )
    if result.returncode not in {0, 1}:
        raise RoundCloseError(
            "integrate/ancestry: exit "
            f"{result.returncode}: {result.stderr.decode(errors='replace').strip()}"
        )
    return result.returncode == 0


def _already_applied(root: Path, writer: str, head: str) -> bool:
    """True when this writer's patch is already on the primary checkout.

    A cherry-pick onto a HEAD that is not the writer's own parent mints a new
    commit, so the writer's producing commit does not become an ancestor of HEAD
    and ancestry cannot answer this. ``git cherry`` compares patch ids: it prints
    ``+`` for a commit HEAD has not got, ``-`` for one it already carries under
    another identity, and nothing at all when HEAD already reaches the writer.
    That is what makes a second pass over an integrated wave report every pick
    ``done`` instead of picking it twice.
    """

    lines = [
        line
        for line in git(root, "integrate/applied", "cherry", head, writer).splitlines()
        if line.strip()
    ]
    return all(line.startswith("-") for line in lines)


def _write_exclusive(path: Path, text: str, *, step: str) -> None:
    """Write one generated artifact via a temporary sibling, never over a stale one.

    A stale file left by an earlier attempt is one of the failures this tool
    exists to stop, so the content is written to a temporary path first and
    only linked into `path` once complete; the link is exclusive (it fails
    rather than replacing an existing file) and its refusal names the path.
    """

    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp"
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(text)
        try:
            os.link(temp_path, path)
        except FileExistsError as error:
            raise RoundCloseError(f"{step}: {path} already exists") from error
    finally:
        temp_path.unlink(missing_ok=True)


def integrate(
    *,
    root: Path,
    base: str,
    writers: Sequence[str],
    message_file: Path | None,
    capture_base: str | None,
    capture_output: Path | None,
    capture_owner: str = INTEGRATION_CAPTURE_OWNER,
) -> dict[str, Any]:
    """Cherry-pick the writers in order, commit the integrator, take its capture.

    The primary checkout must still be at the wave base before the first pick, so a
    commit that landed between cutting a writer's workspace and integrating it is
    named as the intruder it is rather than as a writer defect, and the picks run on
    a clean checkout so the integrator stages its own bytes only afterwards.  A
    writer whose patch HEAD already carries, and an integration commit whose index is
    empty, are both reported ``done`` instead of repeated — which is what makes the
    two passes of an ordinary round idempotent.
    """

    root = root.resolve()
    _require_sha(base, label="integrate --base")
    for writer in writers:
        _require_sha(writer, label="integrate --writer")
    head = git(root, "integrate/head", "rev-parse", "HEAD")
    steps: list[dict[str, Any]] = []
    pending = [writer for writer in writers if not _already_applied(root, writer, head)]
    if pending and head != base:
        raise RoundCloseError(
            f"integrate/base: HEAD {head} is not the wave base {base}; nothing may "
            "land on the primary checkout between cutting a writer's workspace and "
            "integrating its bytes"
        )
    if pending and git(root, "integrate/status", "status", "--porcelain"):
        raise RoundCloseError(
            "integrate/dirty: the primary checkout must be clean while writer commits "
            "are still being picked; stage the integrator's own bytes afterwards"
        )
    if not pending and not _is_ancestor(root, base, head):
        raise RoundCloseError(
            f"integrate/base: HEAD {head} does not contain the wave base {base}"
        )
    for writer in writers:
        if writer not in pending:
            steps.append({"step": "cherry-pick", "writer": writer, "state": "done"})
            continue
        git(root, f"integrate/cherry-pick {writer}", "cherry-pick", writer)
        steps.append({"step": "cherry-pick", "writer": writer, "state": "picked"})
    integration_base = git(root, "integrate/head", "rev-parse", "HEAD")
    integration_commit: str | None = None
    if message_file is not None:
        staged = subprocess.run(
            ["git", "-C", str(root), "diff", "--cached", "--quiet"],
            capture_output=True,
            check=False,
        )
        if staged.returncode == 0:
            steps.append({"step": "integration-commit", "state": "done"})
        elif staged.returncode == 1:
            git(
                root,
                "integrate/commit",
                "commit",
                "--quiet",
                "--file",
                str(message_file.resolve()),
            )
            integration_commit = git(root, "integrate/head", "rev-parse", "HEAD")
            steps.append(
                {
                    "step": "integration-commit",
                    "state": "committed",
                    "commit": integration_commit,
                }
            )
        else:
            raise RoundCloseError(
                f"integrate/index: exit {staged.returncode}: "
                f"{staged.stderr.decode(errors='replace').strip()}"
            )
    capture: dict[str, Any] | None = None
    if capture_output is not None:
        if capture_output.exists():
            steps.append({"step": "integration-capture", "state": "done"})
        else:
            expected = capture_base or integration_base
            _require_sha(expected, label="integrate --capture-base")
            stdout = run_step(
                "integrate/capture",
                [
                    _python(),
                    str(TOOLKIT_ROOT / "tools" / "round_evidence.py"),
                    "capture",
                    "--root",
                    str(root),
                    "--expected-base",
                    expected,
                    "--integration-owner",
                    capture_owner,
                ],
            )
            _write_exclusive(capture_output, stdout, step="integrate/capture")
            capture = dict(json.loads(stdout))
            steps.append(
                {
                    "step": "integration-capture",
                    "state": "captured",
                    "expected_base": expected,
                    "owner": capture_owner,
                    "output": str(capture_output),
                }
            )
    return {
        "schema": "round-close-integrate-v1",
        "root": str(root),
        "base": base,
        "writers": list(writers),
        "head": git(root, "integrate/head", "rev-parse", "HEAD"),
        "integration_base": integration_base,
        "integration_commit": integration_commit,
        "capture": capture,
        "steps": steps,
    }


def report_template(skill: Path) -> str:
    """The implementation-report template `start-impl/SKILL.md` publishes."""

    text = skill.read_text(encoding="utf-8")
    try:
        start = text.index(REPORT_TEMPLATE_MARKER)
    except ValueError as error:
        raise RoundCloseError(
            f"report/template: {skill} publishes no implementation-report template"
        ) from error
    body = text[start + len("```markdown\n") :]
    try:
        return body[: body.index("\n```")]
    except ValueError as error:
        raise RoundCloseError(
            f"report/template: {skill}'s report template is unterminated"
        ) from error


def template_shape(template: str) -> tuple[list[str], list[str]]:
    """The template's Summary bullet labels and its sections after Card results."""

    labels: list[str] = []
    sections: list[str] = []
    in_summary = False
    for line in template.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            in_summary = heading == "Summary"
            if heading not in {"Summary", "Card results"}:
                sections.append(heading)
            continue
        match = SUMMARY_BULLET.match(line)
        if in_summary and match is not None:
            labels.append(match.group("label"))
    return labels, sections


def guide_cards(guide: Path) -> frozenset[str]:
    return frozenset(CARD_HEADING.findall(guide.read_text(encoding="utf-8")))


def guide_scope_files(guide_text: str) -> dict[str, str]:
    """Each carded `IMPL-nn`'s own `#### Scope` → `- Files:` value, verbatim.

    A report's evidence cell must never assert a `` Scope `Files: …` `` the
    guide itself does not carry (IV-03): this is the guide's own value to check
    that assertion against, read fresh rather than trusted from prose.
    """

    scopes: dict[str, str] = {}
    for match in CARD_BLOCK.finditer(guide_text):
        section = match.group(0)
        start = section.find("#### Scope")
        if start == -1:
            continue
        files = SCOPE_FILES_LINE.search(section[start:])
        if files is not None:
            scopes[match.group(1)] = files.group(1).strip()
    return scopes


def render_report(template: str, guide: Path, facts: Mapping[str, Any]) -> str:
    """Render one implementation report from the shipped template and the facts.

    The template supplies the shape — the Summary labels in their published order
    and every section heading — so a template edit moves this renderer with it.
    The facts supply the values, and a label or section the facts do not cover is a
    refusal rather than an empty cell nobody notices.
    """

    labels, sections = template_shape(template)
    summary = facts.get("summary")
    if not isinstance(summary, dict):
        raise RoundCloseError("report/facts: `summary` must be an object of labels")
    missing = [label for label in labels if label not in summary]
    if missing:
        raise RoundCloseError(f"report/facts: no value for {', '.join(missing)}")
    unknown = sorted(set(summary) - set(labels))
    if unknown:
        raise RoundCloseError(
            f"report/facts: {', '.join(unknown)} names no template label"
        )
    cards = facts.get("cards")
    if not isinstance(cards, list) or not cards:
        raise RoundCloseError("report/facts: `cards` must be a non-empty list")
    carried = guide_cards(guide)
    scope_files = guide_scope_files(guide.read_text(encoding="utf-8"))
    rows: list[str] = []
    for entry in cards:
        card = str(entry["card"])
        identity = card.rpartition("#")[2]
        if identity not in carried:
            raise RoundCloseError(
                f"report/cards: {card} names a card {guide} does not carry"
            )
        evidence = str(entry["evidence"])
        claim = SCOPE_EVIDENCE_CLAIM.search(evidence)
        actual = scope_files.get(identity)
        if claim is not None and actual is not None:
            claimed = claim.group(1).strip()
            claims_no_files = claimed.lower().startswith("none")
            guide_names_files = not actual.lower().startswith("none")
            if claims_no_files == guide_names_files:
                raise RoundCloseError(
                    f"report/cards: {card} evidence asserts Scope `Files: "
                    f"{claimed}` but the guide's own `#### Scope` names `Files: "
                    f"{actual}`"
                )
        open_brace, close_brace = evidence.find("{"), evidence.rfind("}")
        if open_brace > -1 and close_brace <= open_brace:
            # OP-01/F-88: an opening brace with no closing one is a cell cut
            # mid-reading, and the commit-naming branch below skips it — so
            # truncating a defective cell further used to be the cheapest way
            # to pass. It is a refusal in its own right.
            raise RoundCloseError(
                f"report/cards: {card} evidence quotes an unterminated mapping "
                "literal — the cell opens `{` and never closes it, so the "
                "reading it copies is cut mid-token and records nothing"
            )
        if (
            open_brace > -1
            and close_brace > open_brace
            and evidence != evidence.rstrip()
        ):
            # IV-01: the mapping literal closes, but the cell itself still ends
            # in trailing whitespace — the row template below adds exactly one
            # separator space of its own, so this is the residue an upstream
            # fixed-budget elision leaves and a completed cell never has.
            raise RoundCloseError(
                f"report/cards: {card} evidence closes its mapping literal but "
                "the cell itself ends in trailing whitespace, the residue of an "
                "upstream cut, so the reading it copies is truncated"
            )
        if open_brace > -1 and close_brace > open_brace:
            named_match = READING_COMMIT_SPAN.search(evidence)
            named = named_match.group(1) if named_match is not None else None
            declared_match = READING_COMMIT_SPAN.search(
                str(summary.get(RESULT_COMMIT_LABEL, ""))
            )
            declared = declared_match.group(1) if declared_match is not None else None
            if (
                named is None
                or declared is None
                or not (declared.startswith(named) or named.startswith(declared))
            ):
                raise RoundCloseError(
                    f"report/cards: {card} evidence quotes a mapping literal but "
                    f"names {'no commit' if named is None else f'`{named}`'}, not "
                    "this report's own "
                    f"`{RESULT_COMMIT_LABEL}` "
                    f"{'(no commit named there either)' if declared is None else f'`{declared}`'}"
                )
        rows.append(f"| `{card}` | {entry['outcome']} | {evidence} |")
    bodies = facts.get("sections")
    if not isinstance(bodies, dict):
        raise RoundCloseError("report/facts: `sections` must be an object of headings")
    absent = [heading for heading in sections if heading not in bodies]
    if absent:
        raise RoundCloseError(f"report/facts: no body for {', '.join(absent)}")
    stray = sorted(set(bodies) - set(sections))
    if stray:
        raise RoundCloseError(
            f"report/facts: {', '.join(stray)} names no template section"
        )
    lines = [
        f"# Implementation Report — {facts['title']}",
        "",
        f"**Delivery round:** {facts['delivery_round']}",
        f"**Source:** {facts['source']}",
        "",
        "## Summary",
    ]
    lines.extend(f"- **{label}:** {summary[label]}" for label in labels)
    lines.extend(
        [
            "",
            "## Card results",
            "",
            "| Card | Outcome | Evidence |",
            "|------|---------|----------|",
            *rows,
        ]
    )
    for heading in sections:
        lines.extend(["", f"## {heading}", "", str(bodies[heading]).rstrip("\n")])
    return "\n".join(lines).rstrip("\n") + "\n"


def _section_body_lines(lines: Sequence[str], heading: str) -> list[str]:
    """The lines of one `## heading` section, heading excluded, next `## ` excluded."""

    try:
        start = lines.index(heading) + 1
    except ValueError:
        return []
    end = start
    while end < len(lines) and not lines[end].startswith("## "):
        end += 1
    return list(lines[start:end])


def _leading_table_header(lines: Sequence[str]) -> str | None:
    """The section's first non-blank line, if it opens a Markdown table."""

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        return stripped if stripped.startswith("|") else None
    return None


def _handoff_source(lines: Sequence[str]) -> str | None:
    """The Handoff block's `- Source:` value, verbatim and untrimmed of extras.

    Captures the whole remainder of the line rather than one backtick pair, so
    a comma-joined second item — the measured mistake — stays visible to the
    equality check below instead of being silently unmatched.
    """

    for line in lines:
        match = HANDOFF_SOURCE_LINE.match(line.strip())
        if match is not None:
            return match.group(1).strip()
    return None


def _guide_alone(source_cell: str) -> str | None:
    match = SOURCE_CELL_ITEM.search(source_cell)
    return match.group(1) if match is not None else None


def validate_facts_shapes(template: str, rendered: str) -> None:
    """Refuse two pinned-shape defects before anything is written to disk.

    Both cost a full ~90s gate cycle to discover the slow way (`OP-20`, `E-20`,
    measured five times in one hour): the `## Card walk` table header must
    match the template's own header exactly (an ASCII ``to`` in place of ``→``
    is the measured mistake), and the Handoff `- Source:` line must equal the
    standalone `**Source:**`'s guide alone, never the whole comma-joined line.
    """

    template_lines = template.splitlines()
    rendered_lines = rendered.splitlines()

    wanted_header = _leading_table_header(
        _section_body_lines(template_lines, CARD_WALK_HEADING)
    )
    got_header = _leading_table_header(
        _section_body_lines(rendered_lines, CARD_WALK_HEADING)
    )
    if (
        wanted_header is not None
        and got_header is not None
        and got_header != wanted_header
    ):
        raise RoundCloseError(
            f"report/facts: `{CARD_WALK_HEADING}` header {got_header!r} must "
            f"match the template's own {wanted_header!r}"
        )

    handoff_source = _handoff_source(
        _section_body_lines(rendered_lines, HANDOFF_HEADING)
    )
    if handoff_source is not None:
        standalone_match = STANDALONE_SOURCE_LINE.search(rendered)
        standalone = standalone_match.group(1) if standalone_match is not None else None
        guide_alone = _guide_alone(standalone) if standalone is not None else None
        if guide_alone is not None:
            wanted_source = f"`{guide_alone}`"
            if handoff_source != wanted_source:
                raise RoundCloseError(
                    f"report/facts: Handoff `- Source:` {handoff_source} must "
                    f"equal the standalone `**Source:**`'s guide alone "
                    f"{wanted_source}, not the whole line `{standalone}`"
                )


def _restore_refused_write(root: Path, relative: str, output: Path) -> None:
    """Leave the index and working tree exactly as `report` found them.

    A gate that refuses after this tool staged its own output would otherwise
    leave the index carrying a file the next attempt's exclusive write refuses
    to overwrite — measured five times in one hour as `OP-20`/`E-20`. Restore
    the index entry `report/stage` added and remove the file it wrote.
    """

    subprocess.run(
        ["git", "-C", str(root), "restore", "--staged", "--", relative],
        capture_output=True,
        check=False,
    )
    output.unlink(missing_ok=True)


def dispatcher_forwards_capture_owner(dispatcher: Path | None = None) -> bool:
    """Whether `tools/lifecycle_gate_dispatch.py` registers the owner argument.

    Read by AST off the shipped module rather than by substring, so a mention in a
    comment or a docstring is not mistaken for a registered option.  `report` cannot
    take its own capture — the dispatcher takes it inside the commit `--then-commit`
    makes — so the owner is forwarded only where the dispatcher accepts it, and the
    caller is told in the result when it is not.
    """

    path = dispatcher or TOOLKIT_ROOT / "tools" / "lifecycle_gate_dispatch.py"
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return False
    return any(
        isinstance(node, ast.Constant) and node.value == DISPATCH_CAPTURE_OWNER_FLAG
        for node in ast.walk(tree)
    )


def report(
    *,
    root: Path,
    guide: Path,
    facts_file: Path,
    output: Path,
    message_file: Path,
    capture_base: str,
    capture_output: Path,
    skill: Path,
    capture_owner: str = REPORT_CAPTURE_OWNER,
) -> dict[str, Any]:
    """Validate before writing, write and stage, then run the report's own gate.

    A refused run — the local pre-validation below or the staged-role gate
    itself — leaves the index and working tree exactly as it found them:
    nothing is staged and no partial output survives to block the next
    attempt's exclusive write (`OP-20`/`E-20`).

    The capture the gate takes inside its own commit is owned by ``capture_owner``,
    which must differ from the wave's `INTEGRATION_CAPTURE_OWNER`: a round takes
    both captures, and `collect_receipts` refuses the second as a duplicate while
    `merge_collections` refuses it as ``writer ... is admitted by more than one
    collection`` — after the launch it blocks has already been paid for (`OP-01`).
    """

    root = root.resolve()
    _require_sha(capture_base, label="report --capture-base")
    _require_capture_owner(capture_owner)
    if not message_file.exists():
        raise RoundCloseError(f"report/message-file: {message_file} does not exist")
    if not output.resolve().is_relative_to(root):
        raise RoundCloseError(f"report/write: {output} lies outside {root}")
    relative = output.resolve().relative_to(root).as_posix()
    facts = json.loads(facts_file.read_text(encoding="utf-8"))
    template = report_template(skill)
    rendered = render_report(template, guide, facts)
    validate_facts_shapes(template, rendered)
    forwarded = (
        [DISPATCH_CAPTURE_OWNER_FLAG, capture_owner]
        if dispatcher_forwards_capture_owner()
        else []
    )
    if not forwarded:
        print(
            f"round_close/report: {DISPATCH_CAPTURE_OWNER_FLAG} is not registered by "
            "tools/lifecycle_gate_dispatch.py, so the capture this run commits will "
            f"carry {INTEGRATION_CAPTURE_OWNER!r} rather than {capture_owner!r}; it "
            "collides with the wave's own integration capture and has to be replaced "
            "by a fresh capture under a distinct owner before the round's collection "
            "is merged",
            file=sys.stderr,
        )
    _write_exclusive(output, rendered, step="report/write")
    git(root, "report/stage", "add", "--", relative)
    try:
        gate = run_step(
            "report/gate",
            [
                _python(),
                str(TOOLKIT_ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(root),
                "--path",
                relative,
                "--execute",
                "--then-commit",
                "--message-file",
                str(message_file.resolve()),
                "--capture-base",
                capture_base,
                "--capture-output",
                str(capture_output),
                *forwarded,
            ],
        )
    except RoundCloseError:
        _restore_refused_write(root, relative, output)
        raise
    return {
        "schema": "round-close-report-v1",
        "guide": str(guide),
        "report": relative,
        "cards": [str(entry["card"]) for entry in facts["cards"]],
        "committed_head": gate.strip().splitlines()[-1] if gate.strip() else None,
        "capture_owner": capture_owner,
        "capture_owner_forwarded": bool(forwarded),
        "capture_owner_effective": (
            capture_owner if forwarded else INTEGRATION_CAPTURE_OWNER
        ),
    }


def _register_rows(
    lines: Sequence[str], header: str, *, step: str
) -> tuple[int, int, list[tuple[int, list[str]]]]:
    """Read matching tables plus headerless continuations, excluding other tables.

    The first matching header owns the schema. A blank line ends a block, not the
    register; live cycle registers have later rows separated by narrative sections.
    """

    start = next((i for i, line in enumerate(lines) if line.startswith(header)), None)
    if start is None:
        raise RoundCloseError(
            f"{step}: no table starting {header.strip()} in the register"
        )
    columns = [cell.strip() for cell in lines[start].strip().strip("|").split("|")]
    first_end = start + 1
    rows: list[tuple[int, list[str]]] = []
    index = start
    while index < len(lines):
        if not lines[index].startswith("|"):
            index += 1
            continue
        end = index + 1
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        if index == start:
            first_end = end
        block = [
            [cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in lines[index:end]
        ]
        has_header = len(block) > 1 and all(
            re.fullmatch(r":?-+:?", cell) is not None for cell in block[1]
        )
        if has_header:
            if block[0][0] != columns[0]:
                index = end
                continue
            if block[0] != columns:
                raise RoundCloseError(
                    f"{step}: repeated register header changes its schema"
                )
        offset = 2 if has_header else 0
        for position, row in enumerate(block[offset:], start=index + offset):
            if columns[0] == "Iter" and not row[0].isdigit():
                continue
            rows.append((position, row))
        index = end
    return start, first_end, rows


def _table_bounds(lines: Sequence[str], header: str, *, step: str) -> tuple[int, int]:
    """The canonical header and index just past the register's current row.

    Iteration order is numeric across all matching blocks. Other registers use
    file order. With no rows the first table remains the insertion point.
    """

    start, first_end, rows = _register_rows(lines, header, step=step)
    if not rows:
        return start, first_end
    if lines[start].startswith(LEDGER_HEADER):
        position, _ = max(rows, key=lambda item: int(item[1][0]))
    else:
        position, _ = rows[-1]
    return start, position + 1


def _table_columns(register: Path, header: str, *, step: str) -> tuple[str, ...]:
    """Read the column names from the register's own table header."""

    lines = register.read_text(encoding="utf-8").splitlines()
    start, _ = _table_bounds(lines, header, step=step)
    return tuple(cell.strip() for cell in lines[start].strip().strip("|").split("|"))


def read_progress_cell(ledger: Path) -> str:
    """Read the same newest iteration as replay and reject narrative prose."""

    header = _table_columns(ledger, LEDGER_HEADER, step="read-progress")
    if header.count("Progress") != 1:
        raise RoundCloseError(
            "read-progress: the iteration ledger must have one Progress column"
        )
    row = _last_row(ledger, LEDGER_HEADER, step="read-progress")
    progress = row[header.index("Progress")]
    if PROGRESS_STATUS_LINE.fullmatch(progress) is None:
        raise RoundCloseError(
            "read-progress: the last Progress cell is not the rendered `**ELI5:**` "
            "status line"
        )
    return progress


def _row(cells: Sequence[str], *, step: str) -> str:
    for cell in cells:
        if "|" in cell:
            raise RoundCloseError(f"{step}: a raw bar is not writable in a table cell")
    return "| " + " | ".join(cells) + " |"


def append_row(
    register: Path,
    header: str,
    cells: Sequence[str],
    *,
    identity: int,
    step: str,
) -> dict[str, Any]:
    """Append one row to a register's own table, or report it already present.

    The register's own header decides the row width, so a table that grew a column
    refuses a short row here instead of writing a broken one.
    """

    text = register.read_text(encoding="utf-8")
    lines = text.splitlines()
    start, end = _table_bounds(lines, header, step=step)
    width = len(lines[start].strip().strip("|").split("|"))
    if width != len(cells):
        raise RoundCloseError(
            f"{step}: the register's table has {width} columns, the row has "
            f"{len(cells)}"
        )
    wanted = cells[identity].strip()
    _, _, existing_rows = _register_rows(lines, header, step=step)
    for _, existing in existing_rows:
        if len(existing) == width and existing[identity] == wanted:
            return {"register": str(register), "state": "done", "identity": wanted}
    row = _row(cells, step=step)
    lines.insert(end, row)
    register.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "register": str(register),
        "state": "appended",
        "identity": wanted,
        "row": row,
    }


def open_refs(root: Path) -> tuple[str, ...]:
    """Every open ref `finding_guard.py open` prints, in the order it prints them."""

    stdout = run_step(
        "observe/open",
        [
            _python(),
            str(TOOLKIT_ROOT / "references" / "finding_guard.py"),
            "open",
            "--root",
            str(root),
        ],
    )
    refs = [
        match.group(1)
        for line in stdout.splitlines()
        if (match := OPEN_ROW.match(line)) is not None and "#" in match.group(1)
    ]
    if not refs:
        raise RoundCloseError("observe/open: the guard printed no open finding rows")
    return tuple(refs)


def open_set_digest(refs: Iterable[str]) -> str:
    """The ledger's own `O(n)` digest: sha256 over the sorted refs, one per line.

    Identical by construction to `_open_set_digest` in
    `references/review-cycle-phase-contract.py`; the ledger and the machine compare
    the same value, so the two must agree on the payload byte for byte.
    """

    return hashlib.sha256("\n".join(sorted(refs)).encode("utf-8")).hexdigest()


def _ref_cell(refs: Sequence[str]) -> str:
    return ", ".join(f"`{ref}`" for ref in refs) if refs else "**empty**"


def observe(
    *,
    root: Path,
    ledger: Path,
    iteration: int,
    delivery_round: int,
    phase: str,
    guide: str,
    target_subset: Sequence[str],
    round_cost: str,
    progress: str,
    gate: str,
    terminator: str,
    previous: Path | None,
) -> dict[str, Any]:
    """Write one `O(n)` observation: digest, cardinality, left and entered.

    A missing `--previous` is a refusal at every iteration but the cycle's first
    (`OP-02`): `— (first observation)` is the iteration-0 row's own cell, so
    writing it for an unmeasured movement makes the two indistinguishable — in the
    exact cells the loop's stall terminator reads. Each observation retains its own
    refs snapshot beside the round's evidence, so the next one has a predecessor to
    be given.
    """

    if previous is None and iteration != 0:
        raise RoundCloseError(
            f"observe/previous: iteration {iteration} has no predecessor snapshot; "
            f"round {delivery_round - 1}'s close retained one under "
            f"`{(EVIDENCE_ROOT / f'round-{delivery_round - 1}').as_posix()}/` and "
            "`--previous` must name it. Only iteration 0 may carry "
            "`— (first observation)`, and a movement nobody measured is never it"
        )
    refs = open_refs(root.resolve())
    current = frozenset(refs)
    digest = open_set_digest(current)
    if previous is None:
        prior: frozenset[str] | None = None
        left_cell = entered_cell = "— (first observation)"
        left: list[str] = []
        entered: list[str] = []
    else:
        loaded = json.loads(previous.read_text(encoding="utf-8"))
        prior = frozenset(str(ref) for ref in loaded["refs"])
        left = sorted(prior - current)
        entered = sorted(current - prior)
        left_cell, entered_cell = _ref_cell(left), _ref_cell(entered)
    cells = (
        str(iteration),
        str(delivery_round),
        phase,
        f"`{digest}` · {len(current)}",
        left_cell,
        entered_cell,
        _ref_cell(list(target_subset)),
        f"`{guide}`",
        round_cost,
        progress,
        gate,
        terminator,
    )
    written = append_row(
        ledger, LEDGER_HEADER, cells, identity=0, step="observe/ledger"
    )
    snapshot = {
        "schema": "round-close-open-refs-v1",
        "iteration": iteration,
        "delivery_round": delivery_round,
        "digest": digest,
        "cardinality": len(current),
        "refs": sorted(current),
    }
    retained = (
        root.resolve()
        / EVIDENCE_ROOT
        / f"round-{delivery_round}"
        / f"open-refs-{iteration}.json"
    )
    # Idempotent exactly as the ledger row above is: a re-run of the same
    # observation reports the file it already wrote rather than refusing on it.
    if not retained.exists():
        _write_exclusive(retained, canonical_json(snapshot), step="observe/snapshot")
    return {
        **snapshot,
        "schema": "round-close-observe-v1",
        "left": left,
        "entered": entered,
        "previous_cardinality": None if prior is None else len(prior),
        "snapshot": str(retained),
        "ledger": written,
    }


def _require_stage_status(value: str, *, column: str) -> None:
    """Refuse a status cell before it is ever written to the table.

    The table's own reader (`references/continuous-mode.md:42`) bounds every
    status cell to `**owed**`, `**in flight**`, or one exact `` done — `path` ``
    — never a narrative. A close that skipped this reddened the tree behind a
    green report (`IV-01`, measured as `2f40cdc`); checking it here means a
    close can never write that regression again.
    """

    if STAGE_STATUS_SHAPE.match(value) is None:
        raise RoundCloseError(
            f"stage-row/{column}: {value!r} is not bounded to `**owed**`, "
            "`**in flight**`, or `done — `path``"
        )


def stage_row(
    *,
    stages: Path,
    guide: str,
    implementation: str,
    verification: str,
    outcome: str,
) -> dict[str, Any]:
    """Validate the row's own status cells, then append it or report it present."""

    for column, value in (
        ("impl", implementation),
        ("impl-verify", verification),
        ("outcome-review", outcome),
    ):
        _require_stage_status(value, column=column)
    values = (
        f"`{guide}`",
        implementation,
        verification,
        outcome,
    )
    by_column = dict(zip(STAGE_COLUMNS, values, strict=True))
    columns = _table_columns(stages, STAGE_HEADER, step="stage-row")
    try:
        cells = tuple(by_column[column] for column in columns)
    except KeyError as error:
        raise RoundCloseError(
            f"stage-row: the register's table has unsupported column {error.args[0]!r}"
        ) from error
    written = append_row(
        stages,
        STAGE_HEADER,
        cells,
        identity=0,
        step="stage-row",
    )
    return {"schema": "round-close-stage-row-v1", "guide": guide, "stages": written}


def retain(
    *, root: Path, delivery_round: int, records: Path, files: Sequence[str]
) -> dict[str, Any]:
    """Copy the round's generated inputs into the repository as read-only evidence.

    Small JSON and text only, so a rollout transcript and a worktree stay outside;
    a file above the byte limit and a name that escapes the records directory are
    both refused by name.  A records directory that is gone is retained as an empty
    round with one line saying so, never reconstructed from prose.
    """

    if delivery_round < 1:
        raise RoundCloseError("retain --round must be positive")
    records = records.resolve()
    destination = (root.resolve() / EVIDENCE_ROOT / f"round-{delivery_round}").resolve()
    if files:
        candidates: list[Path] = []
        for name in files:
            candidate = (records / name).resolve()
            if not candidate.is_relative_to(records):
                raise RoundCloseError(
                    f"retain: {name} resolves outside the records directory"
                )
            candidates.append(candidate)
    elif records.is_dir():
        candidates = sorted(item.resolve() for item in records.iterdir())
    else:
        candidates = []
    copied: list[dict[str, Any]] = []
    refused: list[dict[str, str]] = []
    destination.mkdir(parents=True, exist_ok=True)
    for candidate in candidates:
        if not candidate.is_file():
            refused.append({"name": candidate.name, "reason": "not a regular file"})
            continue
        if candidate.suffix not in RETAINED_SUFFIXES:
            refused.append(
                {
                    "name": candidate.name,
                    "reason": f"{candidate.suffix} is not retained",
                }
            )
            continue
        size = candidate.stat().st_size
        if size > RETAINED_BYTE_LIMIT:
            refused.append(
                {
                    "name": candidate.name,
                    "reason": f"{size} bytes is above the {RETAINED_BYTE_LIMIT} limit",
                }
            )
            continue
        shutil.copyfile(candidate, destination / candidate.name)
        copied.append({"name": candidate.name, "bytes": size})
    note = (
        f"Round {delivery_round} generated inputs copied from `{records}`: "
        f"{len(copied)} file(s).\n"
        if records.is_dir()
        else (
            f"Round {delivery_round} retained no generated inputs: `{records}` is "
            "absent at retention time.\n"
        )
    )
    (destination / "RETENTION.md").write_text(note, encoding="utf-8")
    return {
        "schema": "round-close-retain-v1",
        "round": delivery_round,
        "records": str(records),
        "destination": str(destination),
        "copied": copied,
        "refused": refused,
    }


def _phase_contract() -> Any:
    path = TOOLKIT_ROOT / "references" / "review-cycle-phase-contract.py"
    spec = importlib.util.spec_from_file_location("review_cycle_phase_contract", path)
    if spec is None or spec.loader is None:  # pragma: no cover - import machinery
        raise RoundCloseError(f"replay: cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _last_row(register: Path, header: str, *, step: str) -> list[str]:
    lines = register.read_text(encoding="utf-8").splitlines()
    start, end = _table_bounds(lines, header, step=step)
    _, _, rows = _register_rows(lines, header, step=step)
    if not rows:
        raise RoundCloseError(f"{step}: the register's table carries no row")
    row = [cell.strip() for cell in lines[end - 1].strip().strip("|").split("|")]
    width = len(lines[start].strip().strip("|").split("|"))
    if len(row) != width:
        kind = "iteration-ledger" if header == LEDGER_HEADER else "register"
        raise RoundCloseError(f"{step}: the last {kind} row does not match its header")
    return row


def _ledger_spent_rounds(ledger: Path, row: Sequence[str]) -> int:
    columns = _table_columns(ledger, LEDGER_HEADER, step="replay/ledger")
    if columns.count("Delivery round") != 1:
        raise RoundCloseError(
            "replay/ledger: the iteration ledger must have one Delivery round column"
        )
    value = row[columns.index("Delivery round")]
    matched = re.fullmatch(r"(\d+)(?: \(bootstrap\))?", value)
    if matched is None:
        raise RoundCloseError(
            "replay/ledger: latest Delivery round is not a non-negative count"
        )
    return int(matched.group(1))


def _committed_blob(root: Path, head: str, path: str, *, label: str) -> bytes:
    candidate = Path(path)
    if candidate.is_absolute() or ".." in candidate.parts or candidate.suffix != ".md":
        raise RoundCloseError(f"{label}: {path!r} is not a safe Markdown path")
    result = subprocess.run(
        ["git", "-C", str(root), "show", f"{head}:{path}"],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise RoundCloseError(f"{label}: {path} is unavailable at {head}")
    return result.stdout


def committed_ledger_cost(
    ledger: Path,
    *,
    spent_rounds: int,
    package: Mapping[str, Any],
    current_guide: str,
) -> dict[str, Any]:
    """Bind a resumed cost to one unchanged ledger and current package in Git."""

    root = Path(
        run_step(
            "replay/ledger-root",
            ["git", "-C", str(ledger.parent), "rev-parse", "--show-toplevel"],
        ).strip()
    ).resolve()
    resolved = ledger.resolve()
    if not resolved.is_relative_to(root):
        raise RoundCloseError("replay/ledger: ledger lies outside its Git worktree")
    relative = resolved.relative_to(root).as_posix()
    status = run_step(
        "replay/ledger-status",
        [
            "git",
            "-C",
            str(root),
            "status",
            "--porcelain=v1",
            "--untracked-files=all",
            "--",
            relative,
        ],
    )
    if status:
        raise RoundCloseError(
            "replay/ledger: committed ledger path has staged or working-tree changes"
        )
    head = git(root, "replay/ledger-head", "rev-parse", "HEAD")
    _require_sha(head, label="replay ledger HEAD")
    committed = _committed_blob(
        root, head, relative, label="replay/committed-ledger"
    )
    current = ledger.read_bytes()
    if committed != current:
        raise RoundCloseError(
            "replay/ledger: working ledger bytes differ from the committed HEAD blob"
        )
    plan = CYCLE_PLAN_LINE.search(current.decode("utf-8"))
    if plan is None or plan.group(1) != package.get("parent_cycle"):
        raise RoundCloseError(
            "replay/ledger: committed cycle plan differs from the current package parent cycle"
        )
    for field in ("goal_doc", "first_guide", "parent_cycle"):
        _committed_blob(
            root,
            head,
            str(package[field]),
            label=f"replay/current-package-{field}",
        )
    goal = _committed_blob(
        root,
        head,
        str(package["goal_doc"]),
        label="replay/current-package-goal",
    )
    if hashlib.sha256(goal).hexdigest() != package.get("goal_sha256"):
        raise RoundCloseError(
            "replay/current-package: Goal digest differs from the committed blob"
        )
    _committed_blob(
        root, head, current_guide, label="replay/current-package-guide"
    )
    return {
        "ledger_path": relative,
        "ledger_commit": head,
        "ledger_sha256": hashlib.sha256(committed).hexdigest(),
        "spent_rounds": spent_rounds,
    }


def replay(*, facts_file: Path, ledger: Path, stages: Path) -> dict[str, Any]:
    """Rehydrate the phase machine over the registers and print the admission.

    The registers carry what the round already recorded — the guide the stage table
    says is in flight and the last observation the ledger wrote — and the facts file
    carries the package identity and open sets no Markdown cell holds. The current
    scope starts at `O(0)`; a nonzero committed ledger count enters as cost only,
    never as a historical verdict or predecessor head.
    """

    contract = _phase_contract()
    facts = json.loads(facts_file.read_text(encoding="utf-8"))
    pointers = dict(facts["pointers"])
    package = dict(facts["terminal_context"])
    stage_guide = _last_row(stages, STAGE_HEADER, step="replay/stages")[0].strip("`")
    if stage_guide != pointers["current_guide"]:
        raise RoundCloseError(
            f"replay/stages: the stage table's last row names {stage_guide}, the "
            f"facts replay {pointers['current_guide']}"
        )
    previous = _last_row(ledger, LEDGER_HEADER, step="replay/ledger")
    floor = contract.SeverityFloor(pointers["severity_floor"])
    bootstrap = contract.PhasePointers(
        entry_projection=pointers.get("entry_projection"),
        root_sources=tuple(pointers["root_sources"]),
        work_source=pointers["work_source"],
        effect_source=None,
        closure_guide=pointers["closure_guide"],
        current_guide=pointers["current_guide"],
        outcome_pending=tuple(pointers["root_sources"]),
        severity_floor=floor,
        target_open_refs=frozenset(pointers["target_open_refs"]),
        global_open_set=frozenset(pointers["global_open_set"]),
        target_subset=frozenset(pointers["target_open_refs"]),
        round_bound=int(pointers["round_bound"]),
    )
    terminal_context = contract.TerminalPackageContext(
        goal_doc=package["goal_doc"],
        goal_sha256=package["goal_sha256"],
        first_guide=package["first_guide"],
        parent_cycle=package["parent_cycle"],
        entry_guide=package["entry_guide"],
        severity_floor=floor,
        start_profile=package["start_profile"],
        business_criterion_ids=tuple(package["business_criterion_ids"]),
    )
    spent_rounds = _ledger_spent_rounds(ledger, previous)
    committed_cost: dict[str, Any] | None = None
    if spent_rounds:
        committed_cost = committed_ledger_cost(
            ledger,
            spent_rounds=spent_rounds,
            package=package,
            current_guide=pointers["current_guide"],
        )
        identity = contract.ContinuationPackageIdentity(
            goal_doc=package["goal_doc"],
            goal_sha256=package["goal_sha256"],
            first_guide=package["first_guide"],
            parent_cycle=package["parent_cycle"],
            severity_floor=floor,
            start_profile=package["start_profile"],
            business_criterion_ids=tuple(package["business_criterion_ids"]),
        )
        resume_scope = contract.ContinuationResumeScope(
            package_identity=identity,
            resume_guide=pointers["current_guide"],
            resume_roots=tuple(pointers["root_sources"]),
            active_round_bound=int(pointers["round_bound"]),
            resume_cards=frozenset(facts["target_cards"]),
            target_findings=frozenset(facts["target_findings"]),
        )
        machine = contract.DeliveryPhaseMachine.rehydrate_committed_ledger_cost(
            bootstrap_pointers=bootstrap,
            resume_scope=resume_scope,
            evidence=contract.CommittedLedgerCostEvidence(
                resume_scope=resume_scope,
                **committed_cost,
            ),
            terminal_context=terminal_context,
        )
    else:
        machine = contract.DeliveryPhaseMachine(
            pointers=bootstrap,
            target_cards=frozenset(facts["target_cards"]),
            target_findings=frozenset(facts["target_findings"]),
            terminal_context=terminal_context,
        )
    blocked = machine.begin_implementation_attempt(
        guide=pointers["current_guide"],
        attempted_cards=frozenset(facts["attempted_cards"]),
    )
    admission = machine.pointers.pending_implementation_attempt
    return {
        "schema": "round-close-replay-v1",
        "guide": pointers["current_guide"],
        "phase": str(machine.phase),
        "previous_observation": previous[:4],
        "committed_ledger_cost": committed_cost,
        "prior_verdict": "unavailable" if committed_cost is not None else "none",
        "inherited_verification_head": machine.pointers.verification_chain_head,
        "blocked": None if blocked is None else blocked.render(),
        "admission": None
        if admission is None
        else {
            "guide": admission.guide,
            "delivery_round": admission.delivery_round,
            "round_bound": admission.round_bound,
            "attempted_cards": sorted(admission.attempted_cards),
        },
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)

    wave = commands.add_parser("integrate")
    wave.add_argument("--root", type=Path, default=Path.cwd())
    wave.add_argument("--base", required=True)
    wave.add_argument("--writer", action="append", dest="writers", default=[])
    wave.add_argument("--message-file", type=Path)
    wave.add_argument("--capture-base")
    wave.add_argument("--capture-output", type=Path)
    wave.add_argument(
        "--capture-owner",
        default=INTEGRATION_CAPTURE_OWNER,
        help="owner of the wave's integration capture; one owner per collection",
    )

    rendered = commands.add_parser("report")
    rendered.add_argument("--root", type=Path, default=Path.cwd())
    rendered.add_argument("--guide", type=Path, required=True)
    rendered.add_argument("--facts", type=Path, required=True)
    rendered.add_argument("--output", type=Path, required=True)
    rendered.add_argument("--message-file", type=Path, required=True)
    rendered.add_argument("--capture-base", required=True)
    rendered.add_argument("--capture-output", type=Path, required=True)
    rendered.add_argument(
        "--skill", type=Path, default=TOOLKIT_ROOT / "start-impl" / "SKILL.md"
    )
    rendered.add_argument(
        "--capture-owner",
        default=REPORT_CAPTURE_OWNER,
        help=(
            "owner of the capture this render's commit takes; one owner per "
            "collection, so it may not be the wave's integration owner"
        ),
    )

    stage = commands.add_parser("stage-row")
    stage.add_argument("--stages", type=Path, required=True)
    stage.add_argument("--guide", required=True)
    stage.add_argument("--impl", required=True)
    stage.add_argument("--impl-verify", required=True)
    stage.add_argument("--outcome-review", required=True)

    observation = commands.add_parser("observe")
    observation.add_argument("--root", type=Path, default=Path.cwd())
    observation.add_argument("--ledger", type=Path, required=True)
    observation.add_argument("--iter", type=int, required=True)
    observation.add_argument("--delivery-round", type=int, required=True)
    observation.add_argument("--phase", required=True)
    observation.add_argument("--guide", required=True)
    observation.add_argument("--target-subset", action="append", default=[])
    observation.add_argument("--round-cost", required=True)
    observation.add_argument("--progress", required=True)
    observation.add_argument("--gate", required=True)
    observation.add_argument("--terminator", required=True)
    observation.add_argument(
        "--previous",
        type=Path,
        help=(
            "the predecessor observation's retained refs snapshot; every iteration "
            "but 0 must name one, and its absence is refused rather than written "
            "into the ledger as a first observation"
        ),
    )

    retention = commands.add_parser("retain")
    retention.add_argument("--root", type=Path, default=Path.cwd())
    retention.add_argument("--round", type=int, required=True)
    retention.add_argument("--from", dest="records", type=Path, required=True)
    retention.add_argument("--file", action="append", dest="files", default=[])

    rehydration = commands.add_parser("replay")
    rehydration.add_argument("--facts", type=Path, required=True)
    rehydration.add_argument("--ledger", type=Path, required=True)
    rehydration.add_argument("--stages", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "integrate":
            result: dict[str, Any] = integrate(
                root=args.root,
                base=args.base,
                writers=args.writers,
                message_file=args.message_file,
                capture_base=args.capture_base,
                capture_output=args.capture_output,
                capture_owner=args.capture_owner,
            )
        elif args.command == "report":
            result = report(
                root=args.root,
                guide=args.guide,
                facts_file=args.facts,
                output=args.output,
                message_file=args.message_file,
                capture_base=args.capture_base,
                capture_output=args.capture_output,
                skill=args.skill,
                capture_owner=args.capture_owner,
            )
        elif args.command == "stage-row":
            result = stage_row(
                stages=args.stages,
                guide=args.guide,
                implementation=args.impl,
                verification=args.impl_verify,
                outcome=args.outcome_review,
            )
        elif args.command == "observe":
            result = observe(
                root=args.root,
                ledger=args.ledger,
                iteration=args.iter,
                delivery_round=args.delivery_round,
                phase=args.phase,
                guide=args.guide,
                target_subset=args.target_subset,
                round_cost=args.round_cost,
                progress=args.progress,
                gate=args.gate,
                terminator=args.terminator,
                previous=args.previous,
            )
        elif args.command == "retain":
            result = retain(
                root=args.root,
                delivery_round=args.round,
                records=args.records,
                files=args.files,
            )
        else:
            result = replay(
                facts_file=args.facts, ledger=args.ledger, stages=args.stages
            )
    except (RoundCloseError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"round close blocked: {error}", file=sys.stderr)
        return 1
    print(canonical_json(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
